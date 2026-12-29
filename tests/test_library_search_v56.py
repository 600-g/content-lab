"""v5.6 검색 개선 — 별칭 확장(한글↔영문) · 정렬(recent/updated) · created 인덱싱 · 보관함 라우트 (네트워크 0)."""
from __future__ import annotations

import os
import shutil
import time
import unittest
from pathlib import Path

from flask import Flask

from tests.fixtures import SKILLS, make_mirror, render_skill_md

from scripts.library import aliases
from scripts.library import index as lib_index
from scripts.library import routes as lib_routes
from scripts.library import search as lib_search
from scripts.library.catalog import render_catalog


class AliasTest(unittest.TestCase):
    def test_korean_variant_folds_to_canonical(self):
        self.assertIn("claude", aliases.expand("클로드"))
        self.assertIn("chatgpt", aliases.expand("지피티"))
        self.assertEqual(aliases.expand("nothing-here"), ())

    def test_two_token_phrase_expands(self):
        out = aliases.expand_all(["클로드", "코드"])
        self.assertIn("claude", out)
        self.assertIn("code", out)

    def test_tokenize_meets_across_languages(self):
        q = set(lib_search.tokenize("클로드 한도"))
        doc = set(lib_search.tokenize("Claude Code rate limit 가이드"))
        self.assertTrue(q & doc & {"claude", "limit"})

    def test_alias_json_is_valid_and_has_korean_keys(self):
        import json
        table = json.loads(aliases.alias_json())
        self.assertIn("클로드", table)
        self.assertEqual(table["클로드"], ["claude"])


class CreatedAndSortTest(unittest.TestCase):
    def setUp(self):
        skills = dict(SKILLS)
        self.root = make_mirror(skills)
        # created 를 직접 박아 등록일 ≠ mtime 상황을 만든다
        p = self.root / "notion-mcp-setup" / "SKILL.md"
        p.write_text(p.read_text(encoding="utf-8").replace("origin: content-lab", "origin: content-lab\ncreated: 2026-01-05"),
                     encoding="utf-8")
        p = self.root / "stock-analysis-prompts" / "SKILL.md"
        p.write_text(p.read_text(encoding="utf-8").replace("origin: content-lab", "origin: content-lab\ncreated: 2026-09-30"),
                     encoding="utf-8")
        t = time.time() - 5
        os.utime(p, (t, t))
        p = self.root / "instagram-reels-script-automation" / "SKILL.md"
        p.write_text(p.read_text(encoding="utf-8").replace("origin: content-lab", "origin: content-lab\ncreated: 2026-07-01"),
                     encoding="utf-8")

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def test_created_parsed_and_falls_back_to_mtime(self):
        idx = lib_index.load_index(self.root)
        self.assertEqual(idx.get("notion-mcp-setup").created, "2026-01-05")
        rec = idx.get("legacy-no-meta")
        self.assertEqual(rec.created, "")
        self.assertEqual(rec.created_date, rec.updated_date)
        self.assertEqual(rec.meta()["created"], rec.updated_date)

    def test_bad_date_ignored(self):
        p = self.root / "legacy-no-meta" / "SKILL.md"
        p.write_text(p.read_text(encoding="utf-8").replace("origin: content-lab", "origin: content-lab\ncreated: 어제"),
                     encoding="utf-8")
        idx = lib_index.load_index(self.root)
        self.assertEqual(idx.get("legacy-no-meta").created, "")

    def test_filter_sort_recent_puts_newest_created_first(self):
        idx = lib_index.load_index(self.root)
        recent = idx.filter(sort="recent")
        # created 없는 legacy 는 mtime(오늘) 폴백이라 맨 앞, 그 뒤는 created 내림차순
        self.assertEqual([r.slug for r in recent],
                         ["legacy-no-meta", "stock-analysis-prompts", "instagram-reels-script-automation", "notion-mcp-setup"])
        default = idx.filter()
        self.assertEqual([r.slug for r in default], sorted(r.slug for r in default))

    def test_search_sort_reorders_top_k_only(self):
        idx = lib_index.load_index(self.root)
        rel = lib_search.search("프롬프트", k=2, mode="keyword", index=idx)
        rec = lib_search.search("프롬프트", k=2, mode="keyword", sort="recent", index=idx)
        self.assertEqual(rec["sort"], "recent")
        self.assertEqual({r["slug"] for r in rel["results"]}, {r["slug"] for r in rec["results"]})
        dates = [r["created"] for r in rec["results"]]
        self.assertEqual(dates, sorted(dates, reverse=True))

    def test_unknown_sort_falls_back_to_relevance(self):
        idx = lib_index.load_index(self.root)
        res = lib_search.search("프롬프트", mode="keyword", sort="zzz", index=idx)
        self.assertEqual(res["sort"], "relevance")


class ArchiveRoutesTest(unittest.TestCase):
    def setUp(self):
        self.root = make_mirror()
        self.archive = make_mirror({
            "old-gpt4-tricks": {
                "title": "GPT-4 플러그인 활용법",
                "description": "폐지된 ChatGPT 플러그인 시스템 가이드",
                "category": "프롬프트", "grade": "C", "difficulty": "초급", "ai_tools": ["ChatGPT"],
                "sources": ["https://example.com/old"],
                "body": "## 이게 뭔가요?\n\n플러그인 스토어에서…\n",
            },
        })
        p = self.archive / "old-gpt4-tricks" / "SKILL.md"
        p.write_text(p.read_text(encoding="utf-8").replace(
            "origin: content-lab", 'origin: content-lab\narchived: 2026-10-06\narchive_reason: "ChatGPT 플러그인 폐지"'),
            encoding="utf-8")
        app = Flask(__name__)
        app.config["TESTING"] = True
        lib_routes.register_library_routes(
            app, mirror_root=self.root, archive_root=self.archive, embed_fn=lambda q: None, vectors_loader=lambda: {},
        )
        self.client = app.test_client()

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)
        shutil.rmtree(self.archive, ignore_errors=True)
        lib_index.get_index(self.root, force=True)
        lib_index.get_index(self.archive, force=True)

    def test_archive_api_lists_archived_only(self):
        r = self.client.get("/api/library/archive")
        data = r.get_json()
        self.assertTrue(data["ok"])
        self.assertEqual([x["slug"] for x in data["items"]], ["old-gpt4-tricks"])
        self.assertEqual(data["items"][0]["archived"], "2026-10-06")
        self.assertEqual(data["items"][0]["archive_reason"], "ChatGPT 플러그인 폐지")

    def test_archived_not_in_search_or_list(self):
        self.assertNotIn("old-gpt4-tricks", [x["slug"] for x in self.client.get("/api/library/skills").get_json()["items"]])
        res = self.client.get("/api/library/search?q=플러그인&mode=keyword").get_json()
        self.assertNotIn("old-gpt4-tricks", [x["slug"] for x in res["results"]])

    def test_list_sort_param(self):
        data = self.client.get("/api/library/skills?sort=updated").get_json()
        self.assertEqual(data["sort"], "updated")
        ups = [x["updated"] for x in data["items"]]
        self.assertEqual(ups, sorted(ups, reverse=True))

    def test_archive_page_and_footer_link(self):
        cat = self.client.get("/catalog").get_data(as_text=True)
        self.assertIn('href="/archive"', cat)
        self.assertIn("안 쓰는 스킬 1건", cat)
        self.assertIn('data-aliases="', cat)
        self.assertIn('data-sort="recent"', cat)
        self.assertIn("connect-src 'self'", cat)   # 의미검색 fetch 가 CSP 에 막히지 않게 (실사고: Failed to fetch)
        arch = self.client.get("/archive").get_data(as_text=True)
        self.assertIn("old-gpt4-tricks", arch)
        self.assertIn('data-archive="1"', arch)
        self.assertNotIn("instagram-reels-script-automation", arch)

    def test_archived_skill_page_renders_with_notice(self):
        r = self.client.get("/skill/old-gpt4-tricks")
        self.assertEqual(r.status_code, 200)
        html = r.get_data(as_text=True)
        self.assertIn("<b>안 쓰는 스킬</b>", html)
        self.assertIn('href="/archive"', html)

    def test_catalog_without_archive_has_no_footer(self):
        idx = lib_index.load_index(self.root)
        html = render_catalog(idx, archived_count=0)
        self.assertNotIn('href="/archive">보기 →', html)   # 내비에는 /archive 링크가 항상 있다 — 하단 안내문만 검사
        self.assertIn('data-created=', html)


if __name__ == "__main__":
    unittest.main()
