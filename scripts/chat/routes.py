"""채팅용 Flask 엔드포인트. app.py 가 register_chat_routes(app) 으로 등록.

턴은 TurnRegistry(백그라운드 스레드)가 돌리고, SSE 는 그 버퍼를 흘려 줄 뿐이다.
주입 kwargs 는 테스트용 — 기본값은 전부 런타임 모듈 속성을 그때그때 조회한다(monkeypatch 가능).
"""
from __future__ import annotations

import json
import logging
import re

from flask import Response, jsonify, request, stream_with_context

from scripts.chat import engine, history, proposals, safety, target, tools, turns
from scripts.chat.turns import BusyError, RUNNING, TurnRegistry, is_final

logger = logging.getLogger(__name__)

PING_SECONDS = 10
_TURN_ID_RE = re.compile(r"^[0-9a-f]{12}$")
_PROPOSAL_ID_RE = re.compile(r"^[A-Za-z0-9_-]{6,40}$")


def _default_index(**kwargs):
    from scripts.library.index import get_index
    return get_index(**kwargs)


def _sse(ev: dict) -> str:
    return "data: " + json.dumps(ev, ensure_ascii=False) + "\n\n"


def _token_from(data: dict) -> str | None:
    return (request.headers.get("X-Session-Token") or request.args.get("session_token")
            or data.get("session_token") or None)


def register_chat_routes(app, *, turns_registry=None, notify=None, index_fn=None,
                         proposals_path=None, now=None, spawn=None, chat_fn=None,
                         edit_fn=None, mirror_dir_fn=None) -> None:
    registry: TurnRegistry = turns_registry or TurnRegistry(now=now, spawn=spawn, notify=notify)
    lib_index = index_fn or _default_index
    run_chat = chat_fn or (lambda *a, **k: engine.chat_turn(*a, **k))
    apply_edit = edit_fn or (lambda slug, content: tools._t_edit_skill_md(slug, content))
    mirror_dir = mirror_dir_fn or (lambda: tools.MIRROR_SKILLS_DIR)

    def _prepare(data: dict, text: str) -> tuple[str | None, str]:
        """대상 검증 → (conv_id, 모델에 보낼 본문). 첫 턴(세션 없음)에만 SKILL.md 를 싣는다."""
        slug = target.parse(data.get("target"))
        if slug is None:
            return (str(data.get("conv_id") or "") or None), text
        target.validate(slug, index_fn=lib_index)
        conv_id = target.conv_key(slug)
        model_text = text
        if engine._conv_sid(conv_id) is None:
            model_text = target.build_context(slug, text, mirror_dir=mirror_dir())
        return conv_id, model_text

    def _start(data: dict, text: str, token: str | None) -> str:
        conv_id, model_text = _prepare(data, text)
        return registry.start(text, model_text=model_text, session_token=token,
                              conv_id=conv_id, chat_fn=run_chat)

    def _busy_response(e: BusyError):
        return jsonify({"ok": False, "error": str(e), "turn_id": e.turn_id}), 409

    @app.route("/api/chat/status", methods=["GET"])
    def chat_status():
        prov = engine.provider()
        return jsonify({
            "ok": True,
            "configured": safety.is_configured(),
            "provider": prov,                       # claude_cli | anthropic | gemini | ollama | none
            "key_present": prov != "none",
            "model_label": engine.model_label(prov),
            "streaming": True,
            "turns": True,                          # 백그라운드 턴 + 재접속 지원
        })

    @app.route("/api/chat/pin", methods=["POST"])
    def chat_pin():
        data = request.get_json(silent=True) or {}
        pin = str(data.get("pin", ""))
        ok, token, reason = safety.verify_pin(pin)
        if not ok:
            return jsonify({"ok": False, "error": reason}), 401
        return jsonify({"ok": True, "session_token": token})

    @app.route("/api/chat/message", methods=["POST"])
    def chat_message():
        data = request.get_json(silent=True) or {}
        text = str(data.get("text", "")).strip()
        if not text:
            return jsonify({"ok": False, "error": "빈 메시지"}), 400
        try:
            tid = _start(data, text, data.get("session_token") or None)
        except target.TargetError as e:
            return jsonify({"ok": False, "error": str(e)}), 400
        except BusyError as e:
            return _busy_response(e)
        final = _await_final(tid)
        if final and final.get("type") == "done":
            return jsonify({"ok": True, "reply": final.get("reply", ""),
                            "tool_calls": final.get("tool_calls") or [],
                            "provider": final.get("provider", ""), "turn_id": tid}), 200
        msg = (final or {}).get("message") or "응답 실패"
        return jsonify({"ok": False, "error": msg, "hint": (final or {}).get("hint", ""),
                        "turn_id": tid}), 500

    def _await_final(tid: str) -> dict | None:
        after, final = 0, None
        while True:
            snap = registry.wait(tid, after, 60)
            if snap is None:
                return final
            for ev in snap["events"]:
                after = ev["seq"]
                if is_final(ev):
                    final = ev
            if snap["status"] != RUNNING:
                return final

    @app.route("/api/chat/stream", methods=["POST"])
    def chat_stream_route():
        """실시간 채팅 — SSE. 첫 이벤트는 {"type":"turn","id"} (재접속용 id).

        턴은 클라이언트와 무관하게 끝까지 돈다. 연결이 끊기면 GET /api/chat/turn/<id>?after=n 으로 이어 받는다.
        """
        data = request.get_json(silent=True) or {}
        text = str(data.get("text", "")).strip()
        if not text:
            return jsonify({"ok": False, "error": "빈 메시지"}), 400
        try:
            tid = _start(data, text, _token_from(data))
        except target.TargetError as e:
            return jsonify({"ok": False, "error": str(e)}), 400
        except BusyError as e:
            return _busy_response(e)

        def gen():
            yield ": open\n\n"          # 프록시(CF 터널) 버퍼링 방지 — 첫 바이트 즉시
            yield _sse({"type": "turn", "id": tid})
            registry.attach(tid)
            after = 0
            try:
                while True:
                    snap = registry.wait(tid, after, PING_SECONDS)
                    if snap is None:
                        break
                    for ev in snap["events"]:
                        after = ev["seq"]
                        yield _sse(ev)
                    if snap["status"] != RUNNING and not snap["events"]:
                        break
                    if not snap["events"]:
                        yield ": ping\n\n"
            except GeneratorExit:       # 클라이언트 연결 끊김 — 턴은 계속 돈다
                raise
            except Exception as e:  # noqa: BLE001
                logger.exception("chat stream 실패")
                yield _sse({"type": "error", "message": str(e)})
            finally:
                registry.detach(tid)

        return Response(
            stream_with_context(gen()),
            mimetype="text/event-stream",
            headers={
                "Cache-Control": "no-cache, no-transform",
                "X-Accel-Buffering": "no",
                "Connection": "keep-alive",
            },
        )

    @app.route("/api/chat/turn/<turn_id>", methods=["GET"])
    def chat_turn_get(turn_id: str):
        """재접속 이어 받기 — after 보다 뒤의 이벤트만."""
        if not _TURN_ID_RE.match(turn_id):
            return jsonify({"ok": False, "error": "턴을 찾을 수 없어요"}), 404
        try:
            after = max(0, int(request.args.get("after", 0)))
        except ValueError:
            after = 0
        snap = registry.snapshot(turn_id, after)
        if snap is None:
            return jsonify({"ok": False, "error": "턴을 찾을 수 없거나 만료됐어요"}), 404
        return jsonify({"ok": True, **snap})

    @app.route("/api/chat/turn/<turn_id>/cancel", methods=["POST"])
    def chat_turn_cancel(turn_id: str):
        ok = _TURN_ID_RE.match(turn_id) is not None and registry.cancel(turn_id)
        return jsonify({"ok": ok, "error": None if ok else "진행 중인 턴이 아니에요"}), (200 if ok else 404)

    @app.route("/api/chat/reset", methods=["POST"])
    def chat_reset():
        """'새 대화' — CLI 세션을 끊어 다음 턴부터 맥락을 새로 시작."""
        data = request.get_json(silent=True) or {}
        conv_id = str(data.get("conv_id") or "") or None
        return jsonify({"ok": True, "cleared": engine.forget_conversation(conv_id)})

    @app.route("/api/chat/history", methods=["GET"])
    def chat_history():
        # PIN 세션 게이트 — 헤더 또는 쿼리로 토큰 전달. 미인증 시 401.
        token = (
            request.headers.get("X-Session-Token")
            or request.args.get("session_token")
            or ""
        )
        if not safety.check_session(token):
            return jsonify({"ok": False, "error": "PIN 세션 필요"}), 401
        try:
            limit = int(request.args.get("limit", 50))
        except Exception:
            limit = 50
        return jsonify({"ok": True, "items": history.tail_history(limit)})

    @app.route("/api/chat/audit", methods=["GET"])
    def chat_audit():
        try:
            limit = int(request.args.get("limit", 50))
        except Exception:
            limit = 50
        return jsonify({"ok": True, "items": history.tail_audit(limit)})

    # ── SKILL.md 수정 제안 (제안 → diff → 사람이 [적용]) ──
    @app.route("/api/chat/proposals/<proposal_id>", methods=["GET"])
    def proposal_get(proposal_id: str):
        if not _PROPOSAL_ID_RE.match(proposal_id):
            return jsonify({"ok": False, "error": "제안을 찾을 수 없어요"}), 404
        item = proposals.get(proposal_id, path=proposals_path)
        if item is None:
            return jsonify({"ok": False, "error": "제안이 없거나 만료됐어요"}), 404
        return jsonify({"ok": True, "proposal": item})

    @app.route("/api/chat/proposals/<proposal_id>/apply", methods=["POST"])
    def proposal_apply(proposal_id: str):
        data = request.get_json(silent=True) or {}
        if not safety.check_session(_token_from(data) or ""):
            return jsonify({"ok": False, "error": "PIN 세션 필요 — PIN 을 입력해 주세요",
                            "need_pin": True}), 401
        if not _PROPOSAL_ID_RE.match(proposal_id):
            return jsonify({"ok": False, "error": "제안을 찾을 수 없어요"}), 404
        try:
            status, body = proposals.apply(
                proposal_id, mirror_dir=mirror_dir(), edit_fn=apply_edit,
                refresh_fn=lambda: lib_index(force=True), path=proposals_path)
        except Exception:  # noqa: BLE001
            logger.exception("제안 적용 실패")
            return jsonify({"ok": False, "error": "적용 중 오류 — 로그를 확인해 주세요"}), 500
        return jsonify(body), status

    @app.route("/api/chat/proposals/<proposal_id>/discard", methods=["POST"])
    def proposal_discard(proposal_id: str):
        if not _PROPOSAL_ID_RE.match(proposal_id):
            return jsonify({"ok": False, "error": "제안을 찾을 수 없어요"}), 404
        ok = proposals.discard(proposal_id, path=proposals_path)
        return jsonify({"ok": ok}), (200 if ok else 404)

    @app.route("/api/fix/status", methods=["GET"])
    def fix_status():
        try:
            from scripts.chat import fixer
            return jsonify(fixer.fix_status(limit=5))
        except Exception as e:  # noqa: BLE001
            logger.warning("fix_status 실패: %s", e)
            return jsonify({"ok": False, "error": str(e)}), 500


def _anthropic_key_present() -> bool:
    import os
    return bool(os.getenv("ANTHROPIC_API_KEY", "").strip())
