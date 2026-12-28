"""scripts.library.watch — 새 자료 알림. 네트워크 0 · 디스크 부작용 0 (가져오기·모델·검색 전부 가짜)."""
from __future__ import annotations

import datetime as _dt
import json
import re
import unittest

from scripts.library import watch

DAY = _dt.date(2026, 12, 28)
SITE = ({"name": "a.kr", "sitemap": "https://a.kr/s.xml", "path": r"^/posts/.+"},)


def sm(*rows):
    return "<urlset>" + "".join(f"<url><loc>https://a.kr/{p}</loc><lastmod>{d}</lastmod></url>" for p, d in rows) + "</urlset>"


def getter(xml, opened=None):
    def get(url):
        if url.endswith("s.xml"):
            return xml
        if opened is not None:
            opened.append(url)
        return f'<title>글 {url[-1]}</title><meta name="description" content="설명 &amp; 글">'
    return get


def scorer(score=9, dup=""):
    def call(prompt):
        return json.dumps({"items": [{"n": int(n), "score": score, "reason": "좋음", "dup": dup} for n in re.findall(r"^\[(\d+)\]", prompt, re.M)]})
    return call


def go(state, xml, call=None, **kw):
    kw.setdefault("known", set())
    kw.setdefault("sites", SITE)
    kw.setdefault("get", getter(xml))
    return watch.run(state, call=call or scorer(), similar=lambda t: [{"slug": "old", "title": "옛것"}], today=DAY, gap=0, **kw)


class WatchTest(unittest.TestCase):
    def test_first_run_only_records(self):
        st = {"seen": {}}
        r = go(st, sm(("posts/1", "2026-12-27"), ("about", "2026-12-27")))
        self.assertEqual((r["looked"], r["picks"]), (0, []))
        self.assertEqual(st["seen"]["a.kr"], ["https://a.kr/posts/1"])

    def test_only_unseen_even_if_dates_move(self):
        st = {"seen": {"a.kr": ["https://a.kr/posts/1"]}}
        r = go(st, sm(("posts/1", "2026-12-28"), ("posts/2", "")))
        self.assertEqual([p["url"] for p in r["picks"]], ["https://a.kr/posts/2"])
        self.assertEqual(go(st, sm(("posts/1", ""), ("posts/2", "")))["looked"], 0)

    def test_known_source_and_duplicate_are_not_picked(self):
        st = {"seen": {"a.kr": []}}
        r = go(st, sm(("posts/1", ""), ("posts/2", "")), call=scorer(9, "old"), known={"https://a.kr/posts/1"})
        self.assertEqual((r["looked"], r["picks"]), (1, []))

    def test_made_up_duplicate_slug_is_ignored(self):
        self.assertEqual(len(go({"seen": {"a.kr": []}}, sm(("posts/1", "")), call=scorer(9, "없는-스킬"))["picks"]), 1)

    def test_caps(self):
        st = {"seen": {"a.kr": []}}
        r = go(st, sm(*[(f"posts/{i}", "") for i in range(130)]))
        self.assertEqual((r["looked"], r["left"], len(r["picks"])), (100, 30, 5))
        self.assertEqual(len(st["seen"]["a.kr"]), 100)
        self.assertIn("다음 주", watch.summarize(r))

    def test_model_failure_keeps_items_for_next_week(self):
        for bad in (None, "글이 아님", "[]", '{"items":[{"n":"x"}]}'):
            st = {"seen": {"a.kr": []}}
            r = go(st, sm(("posts/1", "")), call=lambda p, b=bad: b)
            self.assertEqual((r["unjudged"], r["picks"], st["seen"]["a.kr"]), (1, [], []))

    def test_low_score_is_not_picked_and_failed_site_is_reported(self):
        self.assertEqual(go({"seen": {"a.kr": []}}, sm(("posts/1", "")), call=scorer(5))["picks"], [])
        r = go({"seen": {"a.kr": ["https://a.kr/posts/1"]}}, "")
        self.assertEqual(r["failed"], ["a.kr"])

    def test_blocked_site_pages_are_never_opened(self):
        opened = []
        go({"seen": {"a.kr": []}}, "", get=getter(sm(("posts/new-tip", "")), opened), sites=({**SITE[0], "read": False},))
        self.assertEqual(opened, [])

    def test_page_escapes_titles(self):
        p = {"site": "a", "url": 'https://a.kr/"><script>x', "title": "<img src=x onerror=1>", "desc": "", "score": 9, "reason": "<b>"}
        rep = {"date": "2026-12-28", "looked": 1, "left": 0, "unjudged": 0, "failed": [], "picks": [p, {**p, "url": "javascript:1"}]}
        out = watch.render_page(rep)
        self.assertNotIn("<img", out)
        self.assertNotIn('"><script>x', out)
        self.assertNotIn("javascript:1", out)
        self.assertIn("아직", watch.render_page(None))


if __name__ == "__main__":
    unittest.main()
