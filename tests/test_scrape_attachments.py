"""본문에 걸린 첨부(구글 드라이브 파일·PDF 링크) 따라가기.

실사고 2026-11-15 (yeongseon.kr '직접 써본 떡상 AI 13가지'): 본문은 홍보 글이고 알맹이(13개 도구 판정표)는
본문에 걸린 드라이브 PDF 에 있었다. 수집기가 링크를 따라가지 않아 "목록은 열어보지 않았다" 는 C등급 껍데기가
만들어졌다. 같은 드라이브 주소를 직접 넣으면 4초 만에 4,600자가 읽혔다 — 못 읽은 게 아니라 안 따라간 것.
"""
from __future__ import annotations

import unittest

from scripts.scraper import attachments
from scripts.scraper.router import ScrapeResult

DRIVE = "https://drive.google.com/file/d/1DFrpNwxduizEPxrjeZsDMi9K_COPKelg/view?usp=sharing"
PAGE = "https://example.com/post"


def _res(text: str, url: str = PAGE) -> ScrapeResult:
    return ScrapeResult(url=url, source_type="web", title="글", text=text, meta={})


def _ok_scrape(body: str = "첨부 본문 " * 60):
    calls: list[str] = []

    def fn(url: str) -> ScrapeResult:
        calls.append(url)
        return ScrapeResult(url=url, source_type="web", title="첨부 제목", text=body, meta={})

    return fn, calls


class FindTest(unittest.TestCase):
    def test_finds_drive_file_link(self):
        self.assertEqual(attachments.find_attachment_urls(f"자료: {DRIVE} 참고", PAGE), [DRIVE])

    def test_finds_https_pdf_link_and_strips_trailing_punctuation(self):
        found = attachments.find_attachment_urls("가이드(https://a.example.com/guide.pdf).", PAGE)
        self.assertEqual(found, ["https://a.example.com/guide.pdf"])

    def test_same_drive_file_counted_once(self):
        other = "https://drive.google.com/file/d/1DFrpNwxduizEPxrjeZsDMi9K_COPKelg/view?fbclid=abc"
        self.assertEqual(len(attachments.find_attachment_urls(f"{DRIVE}\n{other}", PAGE)), 1)

    def test_skips_the_page_itself(self):
        self.assertEqual(attachments.find_attachment_urls(f"원문 {DRIVE}", DRIVE), [])

    def test_ignores_ordinary_links_and_plain_http(self):
        text = "https://example.com/about http://a.example.com/x.pdf https://drive.google.com/drive/folders/abc"
        self.assertEqual(attachments.find_attachment_urls(text, PAGE), [])

    def test_limit(self):
        text = " ".join(f"https://a.example.com/{i}.pdf" for i in range(5))
        self.assertEqual(len(attachments.find_attachment_urls(text, PAGE, limit=2)), 2)


class EnrichTest(unittest.TestCase):
    def test_appends_attachment_text_and_reports(self):
        res = _res(f"홍보 글입니다. 자료는 {DRIVE}")
        fn, calls = _ok_scrape()
        out = attachments.enrich(res, scrape_fn=fn)
        self.assertEqual(calls, [DRIVE])
        self.assertIn("첨부 본문", res.text)
        self.assertIn(DRIVE, res.text)
        self.assertTrue(res.text.startswith("홍보 글입니다."))
        self.assertGreater(out["added_chars"], 0)
        self.assertEqual([i["ok"] for i in out["items"]], [True])

    def test_no_links_does_not_call_scraper(self):
        res = _res("링크 없는 글")
        fn, calls = _ok_scrape()
        out = attachments.enrich(res, scrape_fn=fn)
        self.assertEqual((calls, out["added_chars"], out["items"]), ([], 0, []))
        self.assertEqual(res.text, "링크 없는 글")

    def test_failure_is_isolated(self):
        res = _res(f"자료 {DRIVE}")

        def boom(url: str) -> ScrapeResult:
            raise RuntimeError("timeout")

        out = attachments.enrich(res, scrape_fn=boom)
        self.assertEqual(res.text, f"자료 {DRIVE}")
        self.assertEqual(out["added_chars"], 0)
        self.assertFalse(out["items"][0]["ok"])
        self.assertIn("timeout", out["items"][0]["error"])

    def test_too_short_attachment_is_not_appended(self):
        res = _res(f"자료 {DRIVE}")
        fn, _ = _ok_scrape(body="로그인이 필요합니다")
        out = attachments.enrich(res, scrape_fn=fn)
        self.assertEqual(res.text, f"자료 {DRIVE}")
        self.assertFalse(out["items"][0]["ok"])

    def test_long_attachment_is_capped(self):
        res = _res(f"자료 {DRIVE}")
        fn, _ = _ok_scrape(body="가" * 100000)
        out = attachments.enrich(res, scrape_fn=fn, max_chars=1000)
        self.assertLessEqual(out["added_chars"], 1200)

    def test_skipped_scrape_result_is_not_appended(self):
        res = _res(f"자료 {DRIVE}")

        def blocked(url: str) -> ScrapeResult:
            return ScrapeResult(url=url, source_type="web", title="", text="x" * 900, meta={},
                                skip_reason="login_wall")

        out = attachments.enrich(res, scrape_fn=blocked)
        self.assertEqual(out["added_chars"], 0)


if __name__ == "__main__":
    unittest.main()
