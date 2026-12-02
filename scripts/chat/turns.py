"""채팅 턴 레지스트리 — 백그라운드 실행 + 이벤트 버퍼.

클라이언트(SSE)가 끊겨도 턴은 끝까지 가고 history 에 남는다. 이벤트는 턴별 메모리 버퍼에
쌓고, 스트림/재접속(GET turn/<id>?after=n)은 버퍼를 흘려 줄 뿐이다.
- 동시 턴 상한(기본 2), 같은 대화(conv_id) 중복 금지 (409 + 진행 중 turn_id 반환)
- 완료 후 10분 보관. 턴이 20초 이상 걸렸거나 아무도 붙어 있지 않을 때 완료 푸시 1건.
- 취소는 협조적: 다음 이벤트 emit 시점에 TurnCancelled(BaseException) 이 올라온다.
  (Exception 이 아니라서 provider 폴백 루프에 삼켜지지 않는다.) 도구 없이 도는 provider 는
  이벤트가 없어 취소가 마지막 턴 끝까지 지연될 수 있다.
"""
from __future__ import annotations

import logging
import secrets
import threading
import time
from dataclasses import dataclass, field
from typing import Any, Callable, Optional

logger = logging.getLogger(__name__)

RUNNING, DONE, ERROR, CANCELLED = "running", "done", "error", "cancelled"
FINAL_TYPES = ("done", "error", "cancelled")
PUSH_MIN_SECONDS = 20
KEEP_SECONDS = 600
MAX_ACTIVE = 2
MAX_EVENTS = 800


class TurnCancelled(BaseException):
    """턴 취소 신호. BaseException 인 이유: chat_turn 의 `except Exception` 폴백을 통과하기 위해."""


class BusyError(Exception):
    def __init__(self, message: str, turn_id: Optional[str] = None):
        super().__init__(message)
        self.turn_id = turn_id


def _thread_spawn(fn: Callable[[], None]) -> None:
    threading.Thread(target=fn, daemon=True, name="chat-turn").start()


def _default_notify(title: str, body: str, url: str, tag: str) -> None:
    from scripts import push
    push.send_push(title, body, url=url, tag=tag)


@dataclass
class _Turn:
    id: str
    conv_id: Optional[str]
    started: float
    status: str = RUNNING
    finished: Optional[float] = None
    events: list = field(default_factory=list)
    first_seq: int = 1
    seq: int = 0
    cancel: threading.Event = field(default_factory=threading.Event)
    attached: int = 0


class TurnRegistry:
    """register_chat_routes 안에서 만든다 (모듈 싱글턴 금지 — gotcha 44)."""

    def __init__(self, *, max_active: int = MAX_ACTIVE, max_events: int = MAX_EVENTS,
                 now: Optional[Callable[[], float]] = None,
                 spawn: Optional[Callable[[Callable[[], None]], None]] = None,
                 notify: Optional[Callable[[str, str, str, str], None]] = None):
        self._cv = threading.Condition()
        self._turns: dict[str, _Turn] = {}
        self._max_active = max_active
        self._max_events = max_events
        self._now = now or time.time
        self._spawn = spawn or _thread_spawn
        self._notify = notify or _default_notify

    # ── 시작 / 실행 ──────────────────────────────────────
    def start(self, user_text: str, *, model_text: str, session_token: Optional[str],
              conv_id: Optional[str], chat_fn: Callable[..., dict]) -> str:
        with self._cv:
            self._gc_locked()
            running = [t for t in self._turns.values() if t.status == RUNNING]
            if conv_id:
                same = next((t for t in running if t.conv_id == conv_id), None)
                if same is not None:
                    raise BusyError("이 대화는 아직 답변 중이에요", turn_id=same.id)
            if len(running) >= self._max_active:
                raise BusyError("채팅 턴이 가득 찼어요 — 잠시 후 다시 시도해 주세요")
            turn = _Turn(id=secrets.token_hex(6), conv_id=conv_id, started=self._now())
            self._turns[turn.id] = turn
        self._spawn(lambda: self._run(turn, user_text, model_text, session_token, chat_fn))
        return turn.id

    def _run(self, turn: _Turn, user_text: str, model_text: str,
             session_token: Optional[str], chat_fn: Callable[..., dict]) -> None:
        def on_event(ev: dict) -> None:
            if turn.cancel.is_set():
                raise TurnCancelled()
            self._emit(turn, ev)

        try:
            res = chat_fn(user_text, session_token=session_token, conv_id=turn.conv_id,
                          on_event=on_event, model_text=model_text)
            if res.get("ok"):
                self._emit(turn, {"type": "done", "reply": res.get("reply", ""),
                                  "tool_calls": res.get("tool_calls") or [],
                                  "provider": res.get("provider", "")})
                self._finish(turn, DONE)
            else:
                self._emit(turn, {"type": "error", "message": res.get("error", "응답 실패"),
                                  "hint": res.get("hint", "")})
                self._finish(turn, ERROR)
        except TurnCancelled:
            self._emit(turn, {"type": "cancelled"})
            self._finish(turn, CANCELLED)
        except Exception as e:  # noqa: BLE001
            logger.exception("chat turn 실패")
            self._emit(turn, {"type": "error", "message": str(e)})
            self._finish(turn, ERROR)

    def _emit(self, turn: _Turn, ev: dict) -> None:
        with self._cv:
            turn.seq += 1
            turn.events.append({**ev, "seq": turn.seq})
            over = len(turn.events) - self._max_events
            if over > 0:
                del turn.events[:over]
                turn.first_seq = turn.events[0]["seq"]
            self._cv.notify_all()

    def _finish(self, turn: _Turn, status: str) -> None:
        with self._cv:
            turn.status = status
            turn.finished = self._now()
            elapsed = turn.finished - turn.started
            detached = turn.attached == 0
            self._cv.notify_all()
        if status in (DONE, ERROR) and (elapsed >= PUSH_MIN_SECONDS or detached):
            try:
                self._notify("aiskillbox 채팅", "채팅 답변이 도착했어요", "/#chat=resume",
                             f"chat-{turn.id}")
            except Exception as e:  # noqa: BLE001  — 푸시 실패는 삼킨다 (구독 없음 포함)
                logger.info("채팅 완료 푸시 생략: %s", e)

    # ── 조회 / 대기 / 취소 / 부착 ────────────────────────
    def snapshot(self, turn_id: str, after: int = 0) -> Optional[dict]:
        with self._cv:
            self._gc_locked()
            t = self._turns.get(turn_id)
            return None if t is None else self._pack(t, after)

    def wait(self, turn_id: str, after: int, timeout: float) -> Optional[dict]:
        """after 보다 새 이벤트가 생기거나 턴이 끝나면 즉시, 아니면 timeout 까지 기다린다."""
        deadline = time.monotonic() + timeout
        with self._cv:
            while True:
                t = self._turns.get(turn_id)
                if t is None:
                    return None
                if t.seq > after or t.status != RUNNING:
                    return self._pack(t, after)
                left = deadline - time.monotonic()
                if left <= 0:
                    return self._pack(t, after)
                self._cv.wait(left)

    def cancel(self, turn_id: str) -> bool:
        with self._cv:
            t = self._turns.get(turn_id)
            if t is None or t.status != RUNNING:
                return False
            t.cancel.set()
            return True

    def attach(self, turn_id: str) -> None:
        with self._cv:
            t = self._turns.get(turn_id)
            if t is not None:
                t.attached += 1

    def detach(self, turn_id: str) -> None:
        with self._cv:
            t = self._turns.get(turn_id)
            if t is not None:
                t.attached = max(0, t.attached - 1)

    def _pack(self, t: _Turn, after: int) -> dict:
        events = [e for e in t.events if e["seq"] > after]
        return {
            "id": t.id,
            "status": t.status,
            "events": events,
            "last_seq": t.seq,
            "truncated": after + 1 < t.first_seq,
        }

    def _gc_locked(self) -> None:
        now = self._now()
        for tid in [k for k, t in self._turns.items()
                    if t.status != RUNNING and t.finished is not None
                    and now - t.finished > KEEP_SECONDS]:
            self._turns.pop(tid, None)


def is_final(ev: dict) -> bool:
    return ev.get("type") in FINAL_TYPES
