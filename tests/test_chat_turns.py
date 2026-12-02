"""scripts.chat.turns — 백그라운드 턴 버퍼 · 재접속 커서 · 취소 · 동시성 · 푸시 조건.

네트워크 0 · 디스크 부작용 0. 스레드 대신 동기 spawn, 시각·푸시는 주입.
"""
from __future__ import annotations

import unittest

from scripts.chat import turns


class _Clock:
    def __init__(self):
        self.t = 1000.0

    def __call__(self):
        return self.t


def _ok_chat(text, *, on_event, **kw):
    on_event({"type": "status", "text": "생각 중…"})
    on_event({"type": "delta", "text": "답"})
    return {"ok": True, "reply": "답", "tool_calls": [], "provider": "claude_cli"}


class TurnRegistryTest(unittest.TestCase):
    def setUp(self):
        self.clock = _Clock()
        self.pushes: list = []
        self.pending: list = []
        self.reg = turns.TurnRegistry(
            now=self.clock, spawn=lambda fn: fn(),
            notify=lambda *a: self.pushes.append(a),
        )

    def _start(self, chat=_ok_chat, conv="c1", **kw):
        return self.reg.start("hi", model_text="hi", session_token=None,
                              conv_id=conv, chat_fn=chat, **kw)

    def test_events_are_sequenced_and_replayable_after_cursor(self):
        tid = self._start()
        snap = self.reg.snapshot(tid, 0)
        self.assertEqual(snap["status"], "done")
        self.assertEqual([e["seq"] for e in snap["events"]], [1, 2, 3])
        self.assertEqual(snap["events"][-1]["type"], "done")
        tail = self.reg.snapshot(tid, 2)
        self.assertEqual([e["type"] for e in tail["events"]], ["done"])
        self.assertFalse(tail["truncated"])

    def test_error_result_becomes_error_event(self):
        tid = self._start(chat=lambda t, **kw: {"ok": False, "error": "한도", "hint": "잠시 후"})
        snap = self.reg.snapshot(tid, 0)
        self.assertEqual(snap["status"], "error")
        self.assertEqual(snap["events"][-1]["message"], "한도")

    def test_exception_in_chat_becomes_error_not_crash(self):
        def boom(t, **kw):
            raise RuntimeError("폭발")
        tid = self._start(chat=boom)
        self.assertEqual(self.reg.snapshot(tid, 0)["status"], "error")

    def test_cancel_is_cooperative_and_base_exception_escapes_provider_loop(self):
        seen = {}

        def chat(text, *, on_event, **kw):
            try:
                on_event({"type": "status", "text": "1"})
                on_event({"type": "status", "text": "2"})   # 취소 후 여기서 TurnCancelled
            except Exception:  # noqa: BLE001  — provider 폴백 루프의 패턴 그대로
                seen["swallowed"] = True
                return {"ok": False, "error": "폴백"}
            return {"ok": True, "reply": "x"}

        self.reg._spawn = lambda fn: self.pending.append(fn)
        tid = self._start(chat=chat)
        self.assertTrue(self.reg.cancel(tid))
        self.pending.pop()()
        snap = self.reg.snapshot(tid, 0)
        self.assertEqual(snap["status"], "cancelled")
        self.assertNotIn("swallowed", seen)
        self.assertFalse(self.reg.cancel(tid))

    def test_same_conversation_is_busy_with_running_turn_id(self):
        self.reg._spawn = lambda fn: self.pending.append(fn)
        first = self._start(conv="dup")
        with self.assertRaises(turns.BusyError) as cm:
            self._start(conv="dup")
        self.assertEqual(cm.exception.turn_id, first)

    def test_max_active_turns_enforced(self):
        self.reg._spawn = lambda fn: self.pending.append(fn)
        self._start(conv="a")
        self._start(conv="b")
        with self.assertRaises(turns.BusyError):
            self._start(conv="c")

    def test_buffer_trims_and_marks_truncated(self):
        reg = turns.TurnRegistry(now=self.clock, spawn=lambda fn: fn(),
                                 notify=lambda *a: None, max_events=2)
        tid = reg.start("hi", model_text="hi", session_token=None, conv_id=None,
                        chat_fn=_ok_chat)
        snap = reg.snapshot(tid, 0)
        self.assertEqual(len(snap["events"]), 2)
        self.assertTrue(snap["truncated"])

    def test_push_when_nobody_attached(self):
        self._start()
        self.assertEqual(len(self.pushes), 1)
        title, body, url, tag = self.pushes[0]
        self.assertEqual(url, "/#chat=resume")

    def test_no_push_for_fast_turn_with_client_attached(self):
        self.reg._spawn = lambda fn: self.pending.append(fn)
        tid = self._start(conv="fast")
        self.reg.attach(tid)
        self.pending.pop()()
        self.assertEqual(self.pushes, [])
        self.reg.detach(tid)

    def test_push_for_slow_turn_even_when_attached(self):
        def slow(t, **kw):
            self.clock.t += 25
            return {"ok": True, "reply": "느림"}
        self.reg._spawn = lambda fn: self.pending.append(fn)
        tid = self._start(chat=slow, conv="slow")
        self.reg.attach(tid)
        self.pending.pop()()
        self.assertEqual(len(self.pushes), 1)

    def test_push_failure_is_swallowed(self):
        def bad_notify(*a):
            raise OSError("구독 없음")
        reg = turns.TurnRegistry(now=self.clock, spawn=lambda fn: fn(), notify=bad_notify)
        tid = reg.start("hi", model_text="hi", session_token=None, conv_id=None, chat_fn=_ok_chat)
        self.assertEqual(reg.snapshot(tid, 0)["status"], "done")

    def test_finished_turn_expires_after_keep_window(self):
        tid = self._start()
        self.clock.t += turns.KEEP_SECONDS + 1
        self.assertIsNone(self.reg.snapshot(tid, 0))

    def test_running_turn_is_not_collected(self):
        self.reg._spawn = lambda fn: self.pending.append(fn)
        tid = self._start()
        self.clock.t += turns.KEEP_SECONDS * 10
        self.assertIsNotNone(self.reg.snapshot(tid, 0))

    def test_wait_returns_immediately_when_finished(self):
        tid = self._start()
        snap = self.reg.wait(tid, 99, timeout=5)
        self.assertEqual(snap["status"], "done")
        self.assertEqual(snap["events"], [])


if __name__ == "__main__":
    unittest.main()
