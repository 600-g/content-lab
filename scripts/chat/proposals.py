"""SKILL.md 수정 제안 저장소 — 채팅이 제안 → 사람이 diff 를 보고 [적용].

- propose 는 디스크의 SKILL.md 를 건드리지 않는다 (제안 JSON 만 쓴다).
- apply 는 PIN 세션 확인(라우트) 후 tools._t_edit_skill_md 경로로만 쓴다 (백업 포함).
- 제안 시점의 base_hash(미러 파일 sha256)와 적용 시점 해시가 다르면 409.
- logs/chat_proposals.json: mtime_ns 재로드 (gotcha 41), 최대 30건, 24h 만료.
"""
from __future__ import annotations

import difflib
import hashlib
import json
import logging
import os
import secrets
import threading
import time
from pathlib import Path
from typing import Any, Callable

from scripts.library.index import is_valid_slug

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PROPOSALS_PATH = PROJECT_ROOT / "logs" / "chat_proposals.json"
MAX_PROPOSALS = 30
TTL_SECONDS = 24 * 3600
MAX_DIFF_LINES = 400
MAX_CONTENT_CHARS = 200_000
MAX_SUMMARY_CHARS = 300

_LOCK = threading.RLock()
_CACHE: dict[str, Any] = {"key": None, "data": {}}


class ProposalError(ValueError):
    """제안 생성 실패 — 사용자에게 그대로 보여줄 한글 사유."""


def file_hash(path: Path) -> str | None:
    if not path.is_file():
        return None
    return hashlib.sha256(path.read_bytes()).hexdigest()


def make_diff(slug: str, old: str, new: str) -> tuple[str, int, int]:
    """unified diff 문자열 + 추가/삭제 줄 수. 400줄 넘으면 잘림 표기."""
    raw = list(difflib.unified_diff(
        old.splitlines(), new.splitlines(),
        fromfile=f"{slug}/SKILL.md (현재)", tofile=f"{slug}/SKILL.md (제안)", lineterm="",
    ))
    added = sum(1 for ln in raw if ln.startswith("+") and not ln.startswith("+++"))
    removed = sum(1 for ln in raw if ln.startswith("-") and not ln.startswith("---"))
    if len(raw) > MAX_DIFF_LINES:
        raw = raw[:MAX_DIFF_LINES] + [f"… (나머지 {len(raw) - MAX_DIFF_LINES}줄 생략)"]
    return "\n".join(raw), added, removed


def _prune(data: dict, now: float) -> dict:
    return {k: v for k, v in data.items() if now - float(v.get("created", 0)) <= TTL_SECONDS}


def _read(path: Path, now: float) -> dict:
    """반드시 _LOCK 안. mtime_ns 가 바뀐 때만 디스크를 다시 읽는다."""
    try:
        st = path.stat()
    except FileNotFoundError:
        return {}
    key = (str(path), st.st_mtime_ns)
    if _CACHE["key"] != key:
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
            data = raw if isinstance(raw, dict) else {}
        except Exception as e:  # noqa: BLE001
            logger.warning("chat_proposals.json 읽기 실패 — 빈 목록으로: %s", e)
            data = {}
        _CACHE.update(key=key, data=data)
    return _prune(dict(_CACHE["data"]), now)


def _write(path: Path, data: dict) -> None:
    """반드시 _LOCK 안. 임시 파일 → 원자적 교체, 소유자만 읽기."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    os.chmod(tmp, 0o600)
    os.replace(tmp, path)
    _CACHE.update(key=(str(path), path.stat().st_mtime_ns), data=dict(data))


def _cap(data: dict) -> dict:
    """가장 오래된 것부터 버려 MAX_PROPOSALS-1 건까지 줄인다 (새 건 1개 자리 확보)."""
    out = dict(data)
    while len(out) >= MAX_PROPOSALS:
        oldest = min(out, key=lambda k: float(out[k].get("created", 0)))
        out.pop(oldest)
    return out


def create(slug: str, new_content: str, summary: str, *, mirror_dir: Path,
           path: Path | None = None, now: float | None = None) -> dict:
    """제안 저장 후 diff 반환. 디스크의 SKILL.md 는 건드리지 않는다."""
    path = path or PROPOSALS_PATH
    now = time.time() if now is None else now
    if not is_valid_slug(slug):
        raise ProposalError("잘못된 슬러그입니다")
    target = Path(mirror_dir) / slug / "SKILL.md"
    if not target.is_file():
        raise ProposalError(f"라이브러리에 없는 스킬: {slug}")
    if not isinstance(new_content, str) or not new_content.strip():
        raise ProposalError("새 본문이 비어 있습니다")
    if len(new_content) > MAX_CONTENT_CHARS:
        raise ProposalError(f"새 본문이 너무 깁니다 (최대 {MAX_CONTENT_CHARS}자)")
    old = target.read_text(encoding="utf-8")
    if old.splitlines() == new_content.splitlines():
        raise ProposalError("줄 단위로 바뀐 내용이 없습니다")
    diff, added, removed = make_diff(slug, old, new_content)
    entry = {
        "id": secrets.token_urlsafe(9),
        "slug": slug,
        "base_hash": file_hash(target),
        "new_content": new_content,
        "summary": (summary or "")[:MAX_SUMMARY_CHARS],
        "diff": diff,
        "added": added,
        "removed": removed,
        "created": now,
    }
    with _LOCK:
        data = _cap(_read(path, now))
        data[entry["id"]] = entry
        _write(path, data)
    return {"ok": True, "proposal_id": entry["id"], "slug": slug,
            "summary": entry["summary"], "diff": diff, "added": added, "removed": removed}


def get(pid: str, *, path: Path | None = None, now: float | None = None) -> dict | None:
    """화면용 요약 — new_content 와 base_hash 는 싣지 않는다."""
    path = path or PROPOSALS_PATH
    now = time.time() if now is None else now
    with _LOCK:
        entry = _read(path, now).get(pid)
    if not entry:
        return None
    return {k: entry[k] for k in ("id", "slug", "summary", "diff", "added", "removed", "created")}


def discard(pid: str, *, path: Path | None = None, now: float | None = None) -> bool:
    path = path or PROPOSALS_PATH
    now = time.time() if now is None else now
    with _LOCK:
        data = _read(path, now)
        if pid not in data:
            return False
        data.pop(pid)
        _write(path, data)
    return True


def apply(pid: str, *, mirror_dir: Path, edit_fn: Callable[[str, str], dict],
          refresh_fn: Callable[[], Any], path: Path | None = None,
          now: float | None = None) -> tuple[int, dict]:
    """(HTTP 상태, 본문). PIN 확인은 라우트 책임. 해시 불일치면 409."""
    path = path or PROPOSALS_PATH
    now = time.time() if now is None else now
    with _LOCK:
        data = _read(path, now)
        entry = data.get(pid)
        if not entry:
            return 404, {"ok": False, "error": "제안이 없거나 만료됐어요 — 다시 요청해 주세요"}
        target = Path(mirror_dir) / entry["slug"] / "SKILL.md"
        if file_hash(target) != entry["base_hash"]:
            return 409, {"ok": False,
                         "error": "그 사이에 스킬이 바뀌었어요 — 다시 제안받아 주세요"}
        res = edit_fn(entry["slug"], entry["new_content"])
        if not res.get("ok"):
            return 422, {"ok": False, "error": str(res.get("error") or "적용 실패")}
        data.pop(pid)
        _write(path, data)
    try:
        refresh_fn()
    except Exception as e:  # noqa: BLE001
        logger.warning("적용 후 인덱스 갱신 실패 (재기동 시 복구): %s", e)
    slug = entry["slug"]
    return 200, {"ok": True, "slug": slug, "page_url": f"/skill/{slug}"}
