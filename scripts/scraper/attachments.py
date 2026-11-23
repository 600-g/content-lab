"""본문에 걸린 첨부 자료(구글 드라이브 파일·PDF 링크)를 따라가 본문에 덧붙인다.

'본문은 소개, 알맹이는 첨부' 인 글에서 껍데기 스킬이 만들어지던 문제의 해법.
따라가는 대상은 일부러 좁다 — 드라이브 **파일** 링크와 https 로 끝이 .pdf 인 링크뿐.
일반 링크까지 따라가면 무관한 페이지가 본문에 섞인다 (뒤섞인 스킬은 dedup 의 자석이 된다).

실패는 항목별로 격리하고 예외를 내지 않는다. 한 단계만 따라간다(첨부의 첨부는 보지 않는다).
"""
from __future__ import annotations

import logging
import re
from typing import Callable, Optional

logger = logging.getLogger(__name__)

MAX_ATTACHMENTS = 2
MAX_CHARS = 30000          # 첨부 1건이 본문에 더할 수 있는 상한 — 긴 PDF 가 원문을 묻지 않게
MIN_CHARS = 200            # 이보다 짧으면 로그인 안내·오류 페이지일 가능성이 크다

_URL_RE = re.compile(r"https://[^\s<>\"'`\]\[]+")
_DRIVE_FILE_RE = re.compile(r"^https://drive\.google\.com/(?:file/d/|open\?id=|uc\?(?:[^#]*&)?id=)([\w-]{10,})")
_TRAILING = ".,;:!?)('\"»」』"


def _attachment_key(url: str) -> Optional[str]:
    """첨부로 볼 URL 이면 중복 판정용 키, 아니면 None."""
    m = _DRIVE_FILE_RE.match(url)
    if m:
        return f"drive:{m.group(1)}"
    path = url.split("#", 1)[0].split("?", 1)[0]
    if path.lower().endswith(".pdf"):
        return f"pdf:{path.lower()}"
    return None


def find_attachment_urls(text: str, base_url: str, limit: int = MAX_ATTACHMENTS) -> list[str]:
    """본문에서 첨부 링크를 등장 순서대로 찾는다. 수집 대상 자신과 같은 파일은 뺀다."""
    seen = {_attachment_key(base_url)} - {None}
    found: list[str] = []
    for raw in _URL_RE.findall(text or ""):
        url = raw.rstrip(_TRAILING)
        key = _attachment_key(url)
        if key is None or key in seen:
            continue
        seen.add(key)
        found.append(url)
        if len(found) >= limit:
            break
    return found


def enrich(
    scrape_res,
    scrape_fn: Optional[Callable] = None,
    limit: int = MAX_ATTACHMENTS,
    max_chars: int = MAX_CHARS,
) -> dict:
    """scrape_res.text 뒤에 첨부 본문을 덧붙인다. 반환: {"items": [...], "added_chars": int}."""
    urls = find_attachment_urls(scrape_res.text, scrape_res.url, limit=limit)
    items: list[dict] = []
    added = 0
    if not urls:
        return {"items": items, "added_chars": 0}
    if scrape_fn is None:
        from .router import scrape as scrape_fn  # 순환 import 회피 — 호출 시점에만

    for n, url in enumerate(urls, 1):
        rec = {"url": url, "ok": False, "chars": 0, "error": None}
        items.append(rec)
        try:
            r = scrape_fn(url)
        except Exception as e:  # noqa: BLE001 — 첨부 실패가 원문 수집을 막으면 안 된다
            rec["error"] = f"{type(e).__name__}: {e}"[:200]
            logger.warning("첨부 %d 읽기 실패: %s", n, rec["error"])
            continue
        body = (getattr(r, "text", "") or "").strip()
        if r is None or not getattr(r, "ok", False) or getattr(r, "skip_reason", None):
            rec["error"] = getattr(r, "error", None) or getattr(r, "skip_reason", None) or "읽지 못함"
            continue
        if len(body) < MIN_CHARS:
            rec["error"] = f"본문 {len(body)}자 — 너무 짧아 덧붙이지 않음"
            continue
        if len(body) > max_chars:
            body = body[:max_chars] + "\n…(첨부가 길어 여기서 자름)"
        title = (getattr(r, "title", "") or "").strip()
        block = f"\n\n[첨부 자료 {n}: {title} — {url}]\n{body}"
        scrape_res.text = (scrape_res.text or "") + block
        rec["ok"], rec["chars"] = True, len(block)
        added += len(block)
        logger.info("첨부 %d 덧붙임 — +%d자 (%s)", n, len(block), title[:40])
    return {"items": items, "added_chars": added}
