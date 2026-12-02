"""scripts.chat.routes — SSE · 턴 재접속 · 대상 검증 · 제안 적용 게이트 (Flask test client).

네트워크 0 · 디스크 부작용 0: chat_fn 은 전부 스텁(실제 engine.chat_turn 호출 금지 — 과금·history 기록 방지),
제안 저장소·미러 디렉터리·세션 검사는 전부 주입/패치한다.
"""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from flask import Flask

from scripts.chat import engine, proposals, routes, safety, tools, turns

SKILL_V1 = "---\nslug: demo-skill\n---\n# Demo\n\n본문 첫 줄\n"
SKILL_V2 = "---\nslug: demo-skill\n---\n# Demo\n\n본문 고친 줄\n"


def _stub_chat_done(text, *, session_token=None, conv_id=None, on_event=None, model_text=None):
    on_event({"type": "status", "text": "생각 중…"})
    on_event({"type": "delta", "text": "안녕"})
    return {"ok": True, "reply": "안녕", "tool_calls": [], "provider": "claude_cli"}


class _Base(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        root = Path(self._tmp.name)
        self.mirror = root / "mirror"
        (self.mirror / "demo-skill").mkdir(parents=True)
        (self.mirror / "demo-skill" / "SKILL.md").write_text(SKILL_V1, encoding="utf-8")
        self.props_path = root / "chat_proposals.json"
        self.pending: list = []
        self.calls: list = []
        self.notified: list = []
        self.refreshed: list = []
        self.registry = turns.TurnRegistry(
            spawn=lambda fn: self.pending.append(fn),   # 기본: 실행 보류 (테스트가 직접 돌린다)
            notify=lambda *a: self.notified.append(a),
        )
        self.index = SimpleNamespace(records=[SimpleNamespace(slug="demo-skill")])
        self.app = Flask(__name__)
        routes.register_chat_routes(
            self.app,
            turns_registry=self.registry,
            index_fn=lambda **kw: self.index,
            proposals_path=self.props_path,
            mirror_dir_fn=lambda: self.mirror,
            chat_fn=self._chat,
            edit_fn=lambda slug, content: {"ok": True, "backup": "x"},
        )
        self.client = self.app.test_client()
        self.chat_impl = _stub_chat_done

    def tearDown(self):
        self._tmp.cleanup()

    def _chat(self, text, **kw):
        self.calls.append({"text": text, **kw})
        return self.chat_impl(text, **kw)

    def _run_pending(self):
        while self.pending:
            self.pending.pop(0)()

    @staticmethod
    def _events(body: bytes) -> list[dict]:
        out = []
        for block in body.decode("utf-8").split("\n\n"):
            if block.startswith("data:"):
                out.append(json.loads(block[5:].strip()))
        return out


class ChatStreamRouteTest(_Base):
    def _sync(self):
        self.registry._spawn = lambda fn: fn()   # 턴을 요청 안에서 끝까지 돌린다

    def test_stream_emits_turn_id_then_events(self):
        self._sync()
        r = self.client.post("/api/chat/stream", json={"text": "hi", "conv_id": "c1"})
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.mimetype.startswith("text/event-stream"))
        self.assertEqual(r.headers.get("X-Accel-Buffering"), "no")
        body = r.get_data()
        self.assertTrue(body.startswith(b": open"))
        evs = self._events(body)
        self.assertEqual(evs[0]["type"], "turn")
        self.assertRegex(evs[0]["id"], r"^[0-9a-f]{12}$")
        self.assertEqual([e["type"] for e in evs[1:]], ["status", "delta", "done"])
        self.assertTrue(all("seq" in e for e in evs[1:]))

    def test_conv_id_and_token_passed_through(self):
        self._sync()
        r = self.client.post("/api/chat/stream",
                             json={"text": "안녕", "session_token": "tok", "conv_id": "abc"})
        r.get_data()
        self.assertEqual(self.calls[0]["conv_id"], "abc")
        self.assertEqual(self.calls[0]["session_token"], "tok")
        self.assertEqual(self.calls[0]["model_text"], "안녕")

    def test_busy_same_conversation_returns_409_with_turn_id(self):
        r1 = self.client.post("/api/chat/stream", json={"text": "a", "conv_id": "same"})
        self.assertEqual(r1.status_code, 200)   # 스트림 생성 — 턴은 보류 상태로 running
        r2 = self.client.post("/api/chat/message", json={"text": "b", "conv_id": "same"})
        self.assertEqual(r2.status_code, 409)
        body = r2.get_json()
        self.assertFalse(body["ok"])
        self.assertTrue(body["turn_id"])

    def test_target_unknown_slug_is_400(self):
        r = self.client.post("/api/chat/stream", json={
            "text": "hi", "target": {"kind": "skill", "slug": "nope"}})
        self.assertEqual(r.status_code, 400)
        self.assertEqual(self.pending, [])

    def test_target_traversal_is_400(self):
        r = self.client.post("/api/chat/stream", json={
            "text": "hi", "target": {"kind": "skill", "slug": "../../etc"}})
        self.assertEqual(r.status_code, 400)

    def test_target_sets_conv_key_and_primes_first_turn_only(self):
        self._sync()
        self.client.post("/api/chat/stream", json={
            "text": "고쳐줘", "target": {"kind": "skill", "slug": "demo-skill"}}).get_data()
        first = self.calls[0]
        self.assertEqual(first["conv_id"], "skill:demo-skill")
        self.assertIn("[현재 대상]", first["model_text"])
        self.assertIn("본문 첫 줄", first["model_text"])
        self.assertTrue(first["model_text"].endswith("[사용자] 고쳐줘"))
        self.assertEqual(first["text"], "고쳐줘")           # 기록·길이 검사는 원문 기준
        # 같은 대화에 세션이 살아 있으면 두 번째 턴에는 본문을 다시 싣지 않는다
        with mock.patch.object(engine, "_conv_sid", return_value="sid-1"):
            self.client.post("/api/chat/stream", json={
                "text": "다음", "target": {"kind": "skill", "slug": "demo-skill"}}).get_data()
        self.assertEqual(self.calls[1]["model_text"], "다음")

    def test_turn_get_replays_after_cursor(self):
        self._sync()
        body = self.client.post("/api/chat/stream", json={"text": "hi"}).get_data()
        tid = self._events(body)[0]["id"]
        r = self.client.get(f"/api/chat/turn/{tid}?after=2")
        self.assertEqual(r.status_code, 200)
        j = r.get_json()
        self.assertEqual(j["status"], "done")
        self.assertTrue(all(e["seq"] > 2 for e in j["events"]))
        self.assertEqual(j["events"][-1]["type"], "done")

    def test_turn_get_rejects_bad_or_unknown_id(self):
        self.assertEqual(self.client.get("/api/chat/turn/../../x").status_code, 404)
        self.assertEqual(self.client.get("/api/chat/turn/abcdefabcdef").status_code, 404)

    def test_cancel_turn_emits_cancelled(self):
        def slow(text, *, on_event, **kw):
            on_event({"type": "status", "text": "생각 중…"})   # 여기서 취소 신호가 올라온다
            return {"ok": True, "reply": "never"}
        self.chat_impl = slow
        r = self.client.post("/api/chat/stream", json={"text": "hi"})
        self.assertEqual(r.status_code, 200)
        tid = next(iter(self.registry._turns))
        self.assertEqual(self.client.post(f"/api/chat/turn/{tid}/cancel").status_code, 200)
        self._run_pending()
        snap = self.registry.snapshot(tid, 0)
        self.assertEqual(snap["status"], "cancelled")
        self.assertEqual(snap["events"][-1]["type"], "cancelled")
        self.assertEqual(self.client.post(f"/api/chat/turn/{tid}/cancel").status_code, 404)


class ProposalRouteTest(_Base):
    def _make_proposal(self) -> str:
        res = proposals.create("demo-skill", SKILL_V2, "첫 줄 수정", mirror_dir=self.mirror,
                               path=self.props_path)
        return res["proposal_id"]

    def test_get_proposal_returns_diff_without_body(self):
        pid = self._make_proposal()
        r = self.client.get(f"/api/chat/proposals/{pid}")
        self.assertEqual(r.status_code, 200)
        item = r.get_json()["proposal"]
        self.assertIn("-본문 첫 줄", item["diff"])
        self.assertIn("+본문 고친 줄", item["diff"])
        self.assertNotIn("new_content", item)
        self.assertNotIn("base_hash", item)

    def test_apply_requires_pin_session(self):
        pid = self._make_proposal()
        with mock.patch.object(safety, "check_session", return_value=False):
            r = self.client.post(f"/api/chat/proposals/{pid}/apply", json={})
        self.assertEqual(r.status_code, 401)
        self.assertTrue(r.get_json()["need_pin"])

    def test_apply_with_session_succeeds_and_refreshes_index(self):
        pid = self._make_proposal()
        with mock.patch.object(safety, "check_session", return_value=True):
            r = self.client.post(f"/api/chat/proposals/{pid}/apply", json={"session_token": "t"},
                                 headers={"X-Session-Token": "t"})
        self.assertEqual(r.status_code, 200, r.get_json())
        self.assertEqual(r.get_json()["page_url"], "/skill/demo-skill")
        self.assertEqual(self.client.get(f"/api/chat/proposals/{pid}").status_code, 404)

    def test_apply_after_file_changed_is_409(self):
        pid = self._make_proposal()
        (self.mirror / "demo-skill" / "SKILL.md").write_text(SKILL_V1 + "\n추가\n", encoding="utf-8")
        with mock.patch.object(safety, "check_session", return_value=True):
            r = self.client.post(f"/api/chat/proposals/{pid}/apply", json={},
                                 headers={"X-Session-Token": "t"})
        self.assertEqual(r.status_code, 409)

    def test_apply_unknown_is_404(self):
        with mock.patch.object(safety, "check_session", return_value=True):
            r = self.client.post("/api/chat/proposals/abcdefgh/apply", json={},
                                 headers={"X-Session-Token": "t"})
        self.assertEqual(r.status_code, 404)

    def test_discard_removes_proposal(self):
        pid = self._make_proposal()
        self.assertEqual(self.client.post(f"/api/chat/proposals/{pid}/discard").status_code, 200)
        self.assertEqual(self.client.get(f"/api/chat/proposals/{pid}").status_code, 404)

    def test_skill_file_untouched_by_proposal(self):
        before = (self.mirror / "demo-skill" / "SKILL.md").read_bytes()
        self._make_proposal()
        self.assertEqual((self.mirror / "demo-skill" / "SKILL.md").read_bytes(), before)


class ToolExposureTest(unittest.TestCase):
    def test_edit_skill_md_hidden_from_model_but_propose_visible(self):
        names = {t["name"] for t in tools.anthropic_tools()}
        self.assertNotIn("edit_skill_md", names)
        self.assertIn("propose_skill_edit", names)
        self.assertFalse(tools.REGISTRY["propose_skill_edit"].mutating)
        self.assertIn("edit_skill_md", tools.REGISTRY)   # 코드 경로는 유지

    def test_model_dispatch_rejects_hidden_tool(self):
        log: list = []
        res = engine._dispatch_logged("edit_skill_md",
                                      {"slug": "x", "new_content": "y"}, None, log)
        self.assertFalse(res["ok"])
        self.assertIn("propose_skill_edit", res["error"])
        self.assertEqual(log[0]["args"]["new_content"], "<1자>")


class StaticXssTest(unittest.TestCase):
    def test_chat_js_never_builds_html_from_strings(self):
        js = (Path(__file__).resolve().parents[1] / "static" / "chat.js").read_text(encoding="utf-8")
        for banned in ("innerHTML", "outerHTML", "insertAdjacentHTML", "document.write"):
            self.assertNotIn(banned, js)


if __name__ == "__main__":
    unittest.main()
