"""대상 스킬 채팅 — 대상 검증 · 첫 턴 SKILL.md 주입 · 대화 키.

대화 키는 `skill:<slug>` 로 대상마다 따로 두며, claude CLI `--resume` 세션 키(engine.CLI_SESSIONS)가 된다.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any, Callable

from scripts.library.index import is_valid_slug, redact_secrets

MAX_BODY_CHARS = 12_000


class TargetError(ValueError):
    """대상 형식·슬러그 오류 — 400 으로 돌려준다."""


def parse(target: Any) -> str | None:
    """None/빈 값이면 대상 없음. kind 가 skill 이 아니면 TargetError."""
    if target in (None, "", {}):
        return None
    if not isinstance(target, dict) or target.get("kind") != "skill":
        raise TargetError("대상은 {\"kind\":\"skill\",\"slug\":\"...\"} 형식만 지원해요")
    slug = target.get("slug")
    if not isinstance(slug, str):
        raise TargetError("대상 slug 가 없어요")
    return slug


def conv_key(slug: str) -> str:
    return f"skill:{slug}"


def validate(slug: str, *, index_fn: Callable[[], Any]) -> None:
    """slug 형식 + 라이브러리 인덱스 실존 확인. 경로 문자는 is_valid_slug 가 거부."""
    if not is_valid_slug(slug):
        raise TargetError("잘못된 슬러그입니다")
    known = {r.slug for r in index_fn().records}
    if slug not in known:
        raise TargetError(f"라이브러리에 없는 스킬: {slug}")


def build_context(slug: str, text: str, *, mirror_dir: Path) -> str:
    """첫 턴에만 붙는 대상 안내 + 비밀 마스킹된 SKILL.md (최대 12k자, 잘리면 표기)."""
    body = redact_secrets((Path(mirror_dir) / slug / "SKILL.md").read_text(encoding="utf-8"))
    note = ""
    if len(body) > MAX_BODY_CHARS:
        note = f"\n…(본문 {len(body)}자 중 앞 {MAX_BODY_CHARS}자만 실었어요 — 잘렸음)"
        body = body[:MAX_BODY_CHARS]
    return (
        f"[현재 대상] 스킬 slug=`{slug}` (게시글 /skill/{slug}). "
        "이 대화의 첫 턴이라 SKILL.md 본문을 함께 싣는다.\n"
        "본문 수정은 반드시 propose_skill_edit 도구로만 제안한다. 직접 적용하지 마라 "
        "(사람이 diff 를 보고 적용한다).\n"
        f"<<<SKILL.md\n{body}{note}\nSKILL.md>>>\n\n[사용자] {text}"
    )
