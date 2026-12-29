"""scripts.library.merge_draft — 초안 → 사람 확인 → 반영 → 되돌리기 (Claude 호출은 주입, 임시 폴더만)."""
from __future__ import annotations

import datetime as dt
import json
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

from flask import Flask

from scripts.analyzer import embedder
from scripts.library import curate as cu
from scripts.library import librarian as lb
from scripts.library import merge_draft as md
from scripts.library import routes as lib_routes

KEY = "a-one|b-two"


def text(slug, grade="A", src=None, words=100, title=None):
    return (f"---\nname: {slug}\ndescription: 설명\norigin: content-lab\ncreated: 2026-10-01\ngrade: {grade}\ncategory: 개발\n"
            f'ai_tools: ["Claude"]\nsources:\n' + "".join(f"  - {u}\n" for u in (src or [f"https://example.com/{slug}"]))
            + f"---\n\n# {title or slug}\n\n💡 한 줄\n\n## 이게 뭔가요?\n" + "내용 " * words + "\n")


class MergeDraftTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        r = Path(tmp.name)
        self.mirror, self.archive, self.glob, self.root = r / "skills", r / "archive", r / "global", r / "logs"
        self.state, self.drafts = r / "state.json", r / "drafts"
        for name in ("get_or_embed", "invalidate"):
            p = mock.patch.object(embedder, name, return_value=None)
            p.start()
            self.addCleanup(p.stop)
        self.put("a-one", "B")
        self.put("b-two", "A")
        self.calls = []

    def put(self, slug, grade="A", **k):
        p = self.mirror / slug / "SKILL.md"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text(slug, grade, **k), encoding="utf-8")
        return p

    def good(self, prompt, **k):
        self.calls.append(prompt)
        return json.dumps({"skill_md": text("b-two", src=["https://example.com/a-one", "https://example.com/b-two"], title="합친 글"),
                           "from_a": ["가"], "from_b": ["나"], "dropped": []}, ensure_ascii=False)

    def start(self, call=None, key=KEY):
        return md.start(key, mirror_dir=self.mirror, draft_dir=self.drafts, state_path=self.state, call=call or self.good, background=False)

    def read(self):
        return md.read(KEY, mirror_dir=self.mirror, draft_dir=self.drafts)

    def apply(self):
        return md.apply(KEY, mirror_dir=self.mirror, archive_dir=self.archive, global_dir=self.glob, draft_dir=self.drafts,
                        state_path=self.state, backup_root=self.root)

    def undo(self):
        return md.undo(KEY, mirror_dir=self.mirror, archive_dir=self.archive, global_dir=self.glob, state_path=self.state)

    def now(self):
        return {p.parent.name: p.read_text(encoding="utf-8") for p in self.mirror.glob("*/SKILL.md")}

    def test_draft_changes_nothing_then_apply_then_undo(self):
        before = self.now()
        self.assertTrue(self.start()[0])
        self.assertEqual(self.now(), before)
        d = self.read()
        self.assertEqual((d["status"], d["keeper"], d["from_a"]), ("ready", "b-two", ["가"]))   # 등급 높은 쪽 이름이 남는다
        self.assertIn("https://example.com/a-one", self.calls[0])
        self.assertTrue(self.apply()[0])
        self.assertEqual(list(self.now()), ["b-two"])
        self.assertIn("합친 글", self.now()["b-two"])
        self.assertIn("b-two 스킬로 합침", (self.archive / "a-one" / "SKILL.md").read_text(encoding="utf-8"))
        self.assertIn(KEY, lb.merged_list(self.state))
        self.assertTrue(self.undo()[0])
        self.assertEqual(self.now(), before)
        self.assertEqual(lb.merged_list(self.state), {})
        self.assertEqual(lb.todo({"same": [{"a": "a-one", "b": "b-two", "score": 0.95}]}, mirror_dir=self.mirror,
                                 state_path=self.state, curate_state=self.state.parent / "none.json"), [])

    def test_global_copy_follows_and_returns(self):
        g = self.glob / "a-one" / "SKILL.md"
        g.parent.mkdir(parents=True)
        g.write_text(text("a-one", "B"), encoding="utf-8")
        self.start()
        self.assertTrue(self.apply()[0])
        self.assertEqual([p.name for p in self.glob.iterdir()], ["b-two"])
        self.assertTrue(self.undo()[0])
        self.assertFalse((self.glob / "b-two").exists())

    def test_bad_drafts_are_refused(self):
        short = lambda p, **k: json.dumps({"skill_md": text("b-two", src=["https://example.com/a-one", "https://example.com/b-two"], words=5),  # noqa: E731
                                           "from_a": [], "from_b": [], "dropped": []})
        nosrc = lambda p, **k: json.dumps({"skill_md": text("b-two"), "from_a": [], "from_b": [], "dropped": []})  # noqa: E731

        def boom(p, **k):
            raise RuntimeError("x")
        for call in (short, nosrc, boom, lambda p, **k: None, lambda p, **k: "글"):
            self.state.unlink(missing_ok=True)
            self.assertTrue(self.start(call)[0])
            self.assertEqual(self.read()["status"], "failed")
            self.assertFalse(self.apply()[0])
        self.assertEqual(len(self.now()), 2)
        self.assertFalse(self.archive.exists())

    def test_changed_source_cancel_and_daily_limit(self):
        self.start()
        md.cancel(KEY, mirror_dir=self.mirror, draft_dir=self.drafts)
        self.assertEqual(self.read()["status"], "none")
        self.start()
        self.put("a-one", "B", words=120)
        self.assertEqual(self.read()["status"], "none")
        self.assertFalse(self.apply()[0])
        for _ in range(md.DAILY_MAX - 2):
            self.assertTrue(self.start()[0])
        ok, msg = self.start()
        self.assertFalse(ok)
        self.assertIn("오늘은", msg)
        self.assertEqual(len(self.calls), md.DAILY_MAX)

    def test_never_overwrites_and_refuses_late_undo(self):
        (self.archive / "a-one").mkdir(parents=True)
        self.start()
        self.assertFalse(self.apply()[0])
        (self.archive / "a-one").rmdir()
        self.assertTrue(self.apply()[0])
        self.put("b-two", words=300)
        self.assertFalse(self.undo()[0])
        self.assertEqual(list(self.now()), ["b-two"])

    def test_failed_apply_leaves_originals(self):
        self.start()
        before = self.now()
        with mock.patch.object(md.cs, "apply_synthesized", return_value={"ok": False}):
            self.assertFalse(self.apply()[0])
        self.assertEqual(self.now(), before)
        self.assertFalse((self.archive / "a-one").exists())

    def daily(self, day, vec, hour=7):
        pushed = []
        out = md.daily(now=dt.datetime(2027, 1, day, hour), mirror_dir=self.mirror, draft_dir=self.drafts, state_path=self.state,
                       vectors=lambda: vec, call=self.good, push=lambda *a, **k: pushed.append(a))
        return out, pushed

    def test_daily_only_when_new_and_once(self):
        vec = {"a-one": {"vec": [1.0, 0.0]}, "b-two": {"vec": [1.0, 0.01]}, "c-new": {"vec": [0.0, 1.0]}}
        zero = {"new": 0, "found": 0, "drafts": 0}
        self.assertEqual(self.daily(1, vec, hour=3), (None, []))
        self.assertEqual(self.daily(1, vec), (zero, []))            # 처음은 기준만
        self.assertEqual(self.daily(1, vec), (None, []))            # 하루 한 번
        self.assertEqual(self.daily(2, vec), (zero, []))            # 새 스킬 없음
        self.put("c-new")
        self.assertEqual(self.daily(3, vec)[0], {"new": 1, "found": 0, "drafts": 0})   # 새것과 상관없는 옛 쌍은 안 건드린다
        self.assertEqual(self.calls, [])

    def test_daily_prepares_draft_but_changes_nothing(self):
        b = self.mirror / "b-two" / "SKILL.md"
        body = b.read_text(encoding="utf-8")
        b.unlink()
        vec = {"a-one": {"vec": [1.0, 0.0]}, "b-two": {"vec": [1.0, 0.01]}}
        self.daily(1, vec)
        b.write_text(body, encoding="utf-8")
        before = self.now()
        out, pushed = self.daily(2, vec)
        self.assertEqual(out, {"new": 1, "found": 1, "drafts": 1})
        self.assertEqual(len(pushed), 1)
        self.assertEqual(self.now(), before)
        self.assertEqual(self.read()["status"], "ready")
        self.assertEqual([t["key"] for t in lb.todo(None, mirror_dir=self.mirror, state_path=self.state,
                                                    curate_state=self.state.parent / "none.json")], [KEY])
        self.assertEqual(self.daily(3, vec)[0]["new"], 0)
        self.assertEqual(len(self.calls), 1)

    def test_bad_keys(self):
        for key in ("a-one", "a-one|a-one", "../x|a-one", "a-one|none", ""):
            self.assertFalse(self.start(key=key)[0], key)
        self.assertEqual(self.calls, [])

    def test_many_run_in_order_one_at_a_time(self):
        for s in ("c-x", "d-x", "e-x"):
            self.put(s)
        opts = dict(mirror_dir=self.mirror, draft_dir=self.drafts)
        keys = [KEY, "c-x|d-x", "d-x|e-x"]
        gate, seen, running = threading.Event(), [], []

        def slow(prompt, **k):
            running.append(1)
            self.assertEqual(len(running), 1)       # 동시에 둘이 돌지 않는다
            gate.wait(5)
            seen.append(prompt.split("[A]\n---\nname: ")[1].split("\n")[0])
            running.pop()
            return None
        for k in keys + [KEY]:                       # 같은 것을 또 눌러도 한 번
            self.assertTrue(md.start(k, state_path=self.state, call=slow, **opts)[0])
        for _ in range(100):
            if md.read(KEY, **opts)["status"] == "working":
                break
            time.sleep(0.02)
        self.assertEqual(md.read(KEY, **opts)["status"], "working")
        self.assertEqual(md.read(keys[2], **opts), {"status": "waiting", "ahead": 2})
        self.assertFalse(md.cancel(KEY, state_path=self.state, **opts)[0])
        self.assertTrue(md.cancel(keys[2], state_path=self.state, **opts)[0])
        self.assertEqual(md.read(keys[2], **opts)["status"], "none")
        self.assertEqual(lb._read(self.state, {})["merges"]["n"], 2)
        gate.set()
        md._drain()
        self.assertEqual(seen, ["a-one", "c-x"])
        self.assertEqual(md._QUEUE, [])

    def test_waiting_after_restart_can_be_pressed_again(self):
        lb._write(md._path(KEY, self.drafts), {"key": KEY, "status": "waiting", "digests": []})
        self.assertEqual(self.read()["status"], "failed")
        self.assertTrue(self.start()[0])
        self.assertEqual(self.read()["status"], "ready")

    def test_routes_and_page_words(self):
        app = Flask(__name__)
        lib_routes.register_library_routes(app, embed_fn=lambda q: None, vectors_loader=lambda: {})
        c = app.test_client()
        with mock.patch.object(md, "read", return_value={"status": "failed", "message": "음", "why": ["속"]}), \
             mock.patch.object(md, "start", return_value=(True, "읽는 중")) as start:
            self.assertEqual(c.get("/api/librarian/draft?key=" + KEY).get_json()["draft"], {"status": "failed", "message": "음"})
            self.assertTrue(c.post("/api/librarian/act", json={"action": "merge", "key": KEY}).get_json()["ok"])
            start.assert_called_once_with(KEY)
        from scripts import auth_routes
        self.assertFalse(auth_routes._user_allowed("/api/librarian/draft"))
        docs = {d.slug: d for d in cu.load_all(self.mirror)}
        page = lb.render_page(None, [{"key": KEY, "kind": "same", "reason": "", "skills": [{"slug": s, "title": d.title} for s, d in docs.items()]}],
                              {"x|y": {"keeper": "x", "absorbed": "y"}})
        for word in ("하나로 합치기", "둘 다 쓰기", "「a-one」만 쓰기", "합친 스킬 1개"):
            self.assertIn(word, page)
        self.assertNotIn("보관", page)


if __name__ == "__main__":
    unittest.main()
