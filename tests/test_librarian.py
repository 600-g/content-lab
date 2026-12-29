"""scripts.library.librarian — 새 스킬 알림 · 주간 보고 · 확인 목록 (네트워크 0, 임시 폴더만)."""
from __future__ import annotations

import datetime as dt
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from flask import Flask

from scripts.library import curate as cu
from scripts.library import librarian as lb
from scripts.library import routes as lib_routes


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        r = Path(self.tmp.name)
        self.mirror, self.archive, self.glob = r / "skills", r / "archive", r / "global"
        self.state, self.recent, self.cstate = r / "state.json", r / "recent.json", r / "curate.json"
        self.pushed = []

    def push(self, *a, **k):
        self.pushed.append((a, k))
        return 1

    def add(self, slug, title="", created="2026-01-01", body="본문"):
        p = self.mirror / slug / "SKILL.md"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(f"---\nname: {slug}\norigin: content-lab\ncreated: {created}\ngrade: A\n---\n# {title or slug}\n{body}\n", encoding="utf-8")
        return p

    def check(self):
        return lb.check_new(mirror_dir=self.mirror, state_path=self.state, recent_path=self.recent, push=self.push)

    def act(self, action, key="", slug=""):
        return lb.act(action, key, slug, mirror_dir=self.mirror, archive_dir=self.archive, global_dir=self.glob,
                      state_path=self.state, backup_root=self.archive.parent / "logs", embed=False)

    def todo(self, latest=None):
        return lb.todo(latest, mirror_dir=self.mirror, state_path=self.state, curate_state=self.cstate)

    def review(self, *slugs):
        self.cstate.write_text(json.dumps({"skills": {s: {
            "verdict": "review", "reason": "애매함", "judged": "2026-12-28",
            "hash": cu.load_skill(self.mirror / s / "SKILL.md").digest} for s in slugs}}), encoding="utf-8")


class NewSkillTest(Base):
    def test_first_run_is_baseline_then_tells_once(self):
        self.add("old")
        self.assertEqual(self.check(), [])
        self.add("fresh", "새 스킬")
        self.assertEqual(self.check(), [])          # 한 번 보인 것은 아직 쓰는 중일 수 있다
        self.assertEqual(self.check(), ["fresh"])
        self.assertEqual(self.check(), [])
        self.assertEqual(len(self.pushed), 1)
        self.assertEqual(self.pushed[0][0][1], "새 스킬")
        self.assertEqual(self.pushed[0][1]["url"], "/skill/fresh")

    def test_web_registered_is_not_told_twice(self):
        self.add("old")
        self.check()
        self.add("web")
        self.recent.write_text(json.dumps([{"skill_name": "web"}]), encoding="utf-8")
        self.check()
        self.assertEqual(self.check(), [])
        self.assertEqual(self.pushed, [])

    def test_many_become_one_push_and_failure_is_swallowed(self):
        self.add("old")
        self.check()
        for s in ("a1", "b1", "c1"):
            self.add(s)
        self.check()
        with mock.patch.object(self, "push", side_effect=RuntimeError("x")):
            self.assertEqual(len(self.check()), 3)
        self.assertEqual(self.check(), [])

    def test_vanished_and_restored_skill_is_not_new(self):
        self.add("old")
        self.check()
        self.act("archive", slug="old")
        self.check()
        self.act("restore", slug="old")
        self.check()
        self.assertEqual(self.check(), [])


class WeeklyTest(Base):
    VEC = {"a": {"vec": [1.0, 0.0]}, "b": {"vec": [0.99, 0.05]}, "c": {"vec": [0.0, 1.0]}, "gone": {"vec": [1.0, 0.0]}}

    def test_report_counts_pairs_and_fills_missing(self):
        for s in ("a", "b", "c", "d"):
            self.add(s, created="2026-12-28" if s == "d" else "2026-01-01")
        vec = dict(self.VEC)
        r = lb.build({"refreshed": [{"slug": "a", "title": "가"}], "archived": [], "failed": [{}], "unjudged": ["x"]},
                     {"picks": [1], "skills": {"picks": [1, 2]}}, mirror_dir=self.mirror, vectors=lambda: vec,
                     fill=lambda s, t: vec.__setitem__(s, {"vec": [0.0, 0.0, 1.0]}), today=dt.date(2026, 12, 30))
        self.assertEqual([(p["a"], p["b"]) for p in r["same"]], [("a", "b")])
        self.assertEqual((r["filled"], r["failed"], r["picks"], r["total"]), (1, 2, 3, 4))
        self.assertEqual([n["slug"] for n in r["new"]], ["d"])
        self.assertFalse(r["watch_error"])
        text = lb.summarize(r, 4)
        for word in ("새로 들어옴 1개", "최신화 1개", "새 후보 3개", "확인해 주세요 4개", "못 한 것 2개"):
            self.assertIn(word, text)

    def test_weekly_saves_even_if_push_fails(self):
        path = self.archive.parent / "latest.json"
        with mock.patch.object(lb, "build", return_value={"date": "2026-12-30"}), \
             mock.patch.object(lb, "todo", side_effect=RuntimeError("x")):
            lb.weekly({}, {}, push=self.push, latest_path=path)
        self.assertEqual(json.loads(path.read_text(encoding="utf-8"))["date"], "2026-12-30")

    def args(self, **k):
        return mock.Mock(**{"apply": True, "only": "", "no_push": False, "no_watch": False, **k})

    def test_curate_hook(self):
        with mock.patch.object(lb, "weekly", return_value={"same": [], "filled": 0}) as w:
            self.assertTrue(cu._maybe_librarian(self.args(), {}, None))
            self.assertFalse(cu._maybe_librarian(self.args(only="x"), {}, None))
            self.assertFalse(cu._maybe_librarian(self.args(apply=False), {}, None))
        self.assertEqual(w.call_count, 1)
        with mock.patch.object(lb, "weekly", side_effect=RuntimeError("x")):
            self.assertFalse(cu._maybe_librarian(self.args(), {}, None))

    def test_held_skill_is_not_archived(self):
        self.add("a")
        docs = cu.load_all(self.mirror)
        self.assertTrue(self.act("keep", key="a")[0])
        held = lb.held(docs, self.state)
        self.assertEqual(held, {"a"})
        verdict = {"a": {"verdict": "archive", "confidence": "high", "reason": "낡음", "outdated_items": []}}
        for h, left in ((held, True), (set(), False)):
            with mock.patch.object(cu, "parse_judgement", return_value=verdict):
                cu.run(docs, call=lambda *a, **k: "{}", apply=True, reference="r", archive_dir=self.archive,
                       global_dir=self.glob, embed=False, held=h)
            self.assertEqual((self.mirror / "a").exists(), left)


class ActTest(Base):
    def test_keep_until_body_changes(self):
        self.add("a")
        self.review("a")
        self.assertEqual([t["key"] for t in self.todo()], ["a"])
        self.assertTrue(self.act("keep", key="a")[0])
        self.assertEqual(self.todo(), [])
        self.add("a", body="바뀐 본문")
        self.review("a")
        self.assertEqual(len(self.todo()), 1)

    def test_archive_backs_up_and_restores(self):
        self.add("a")
        self.add("b")
        latest = {"same": [{"a": "a", "b": "b", "score": 0.95}]}
        self.assertEqual(self.todo(latest)[0]["key"], "a|b")
        self.assertTrue(self.act("archive", key="a|b", slug="b")[0])
        self.assertTrue((self.archive / "b" / "SKILL.md").exists())
        self.assertTrue(list((self.archive.parent / "logs").glob("backup_librarian_*/b/SKILL.md")))
        self.assertEqual(self.todo(latest), [])
        self.assertTrue(self.act("restore", slug="b")[0])
        self.assertTrue((self.mirror / "b" / "SKILL.md").exists())
        self.assertEqual(lb.held(cu.load_all(self.mirror), self.state), {"b"})
        self.assertFalse(self.act("restore", slug="b")[0])

    def test_archive_never_overwrites_and_bad_input_is_refused(self):
        self.add("a")
        (self.archive / "a").mkdir(parents=True)
        (self.archive / "a" / "SKILL.md").write_text("먼저 있던 것", encoding="utf-8")
        self.assertFalse(self.act("archive", slug="a")[0])
        self.assertEqual((self.archive / "a" / "SKILL.md").read_text(encoding="utf-8"), "먼저 있던 것")
        self.assertTrue((self.mirror / "a").exists())
        for bad in (("archive", "", "../a"), ("keep", "a|b|c", ""), ("keep", "", ""), ("drop", "a", ""), ("archive", "", "none")):
            self.assertFalse(self.act(*bad)[0], bad)


class PageTest(Base):
    def test_page_escapes_and_empty(self):
        self.assertIn("아직 주간 보고가 없어요", lb.render_page(None, []))
        self.add("a", "<script>x</script>")
        self.review("a")
        page = lb.render_page(None, self.todo())
        self.assertNotIn("<script>x", page)
        self.assertIn('data-act="keep"', page)

    def test_routes(self):
        app = Flask(__name__)
        lib_routes.register_library_routes(app, embed_fn=lambda q: None, vectors_loader=lambda: {})
        c = app.test_client()
        with mock.patch.object(lb, "load_latest", return_value=None), mock.patch.object(lb, "todo", return_value=[]), \
             mock.patch.object(lb, "act", return_value=(True, "보관했어요")) as act:
            self.assertEqual(c.get("/librarian").status_code, 200)
            self.assertEqual(c.get("/api/library/librarian").get_json(), {"ok": True, "date": None, "todo": 0})
            self.assertEqual(c.post("/api/librarian/act", data={"action": "archive", "slug": "a"}).status_code, 400)
            act.assert_not_called()
            self.assertTrue(c.post("/api/librarian/act", json={"action": "archive", "slug": "a"}).get_json()["ok"])
        from scripts import auth_routes
        self.assertFalse(auth_routes._user_allowed("/librarian"))
        self.assertFalse(auth_routes._user_allowed("/api/librarian/act"))


if __name__ == "__main__":
    unittest.main()
