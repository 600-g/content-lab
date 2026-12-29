"""scripts.library.usage + 사서의 안 쓴 스킬 추천 (임시 폴더만)."""
from __future__ import annotations

import datetime as dt
import json
import tempfile
import unittest
from pathlib import Path

from scripts.library import librarian as lb
from scripts.library import usage

TODAY = dt.date(2027, 1, 4)


class UsageTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.r = Path(tmp.name)
        self.path = self.r / "u.jsonl"

    def put(self, slug, grade="A", category="개발", created="2026-10-01"):
        p = self.r / "skills" / slug / "SKILL.md"
        p.parent.mkdir(parents=True)
        p.write_text(f"---\nname: {slug}\ndescription: {slug} 설명\ncreated: {created}\ngrade: {grade}\ncategory: {category}\n---\n# {slug} 제목\n본문\n", encoding="utf-8")

    def suggest(self, prev=None, today=TODAY):
        return lb.suggest(prev, mirror_dir=self.r / "skills", usage_path=self.path, curate_state=self.r / "c.json", today=today)

    def test_record_and_broken_lines(self):
        self.assertEqual(usage.last_used(self.path), {})
        usage.record("a", "web", path=self.path)
        with self.path.open("a") as f:
            f.write("깨진 줄\n[]\n" + json.dumps({"date": "2020-01-01", "slug": "a"}) + "\n")
        self.assertEqual(usage.last_used(self.path), {"a": dt.date.today().isoformat()})
        usage.record("a", "web", path=self.r)      # 폴더라 못 써도 예외 없음

    def test_import_old_log_once(self):
        log = self.r / "err.log"
        log.write_text('127.0.0.1 - - [21/Dec/2026 07:58:20] "GET /skill/a-1 HTTP/1.1" 200 -\n'
                       '127.0.0.1 - - [22/Dec/2026 07:58:20] "\x1b[36mGET /api/library/skills/a-1?format=raw HTTP/1.1\x1b[0m" 304 -\n'
                       '127.0.0.1 - - [22/Dec/2026 07:58:20] "\x1b[33mGET /skill/none HTTP/1.1\x1b[0m" 404 -\n', encoding="utf-8")
        self.assertEqual(usage.import_log(log, path=self.path), 1)
        self.assertEqual(usage.import_log(log, path=self.path), 0)
        self.assertEqual(usage.last_used(self.path), {"a-1": "2026-12-22"})

    def test_suggest_skips_used_new_asking_and_repeats(self):
        for s, k in {"s1": {"grade": "S"}, "s2": {"grade": "S"}, "a1": {"category": "디자인"}, "a2": {"category": "업무"}, "b1": {"grade": "B"},
                     "c1": {"grade": "C"}, "used": {"grade": "S"}, "new": {"grade": "S", "created": "2027-01-02"}, "ask": {"grade": "S"}}.items():
            self.put(s, **k)
        (self.r / "c.json").write_text(json.dumps({"skills": {"ask": {"verdict": "review"}}}))
        self.path.write_text(json.dumps({"date": "2026-12-20", "slug": "used"}) + "\n" + json.dumps({"date": "2026-09-01", "slug": "s1"}) + "\n")
        one = self.suggest()
        self.assertEqual({r["slug"] for r in one["unused"]}, {"s1", "s2", "a1", "a2", "b1", "c1", "ask"})
        first = [r["slug"] for r in one["suggest"]]
        self.assertEqual(sorted(first), ["a1", "a2", "s1"])          # 등급 먼저, 분류는 섞어서
        two = self.suggest(one, TODAY + dt.timedelta(days=7))
        self.assertEqual({r["slug"] for r in two["suggest"][:2]}, {"s2", "new"})   # 안 한 것부터, 일주일 지난 새 스킬도
        self.assertEqual(self.suggest({}, TODAY)["suggested"], {s: "2027-01-04" for s in first})
        page = lb.render_page({"date": "2027-01-04", "total": 9, "new": [], "refreshed": [], "archived": [], "failed": 0,
                               "watch_error": False, "picks": 0, **one}, [])
        for word in ("이런 스킬도 있어요", "s1 설명", "쓴 기록이 없는 스킬 모두 보기 7개", "안 써 본 스킬 추천 3개"):
            self.assertIn(word, page)


if __name__ == "__main__":
    unittest.main()
