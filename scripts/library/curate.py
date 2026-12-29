"""스킬 라이브러리 격주 큐레이션 (v5.6) — 낡은 스킬을 현재 모델·도구 기준으로 최신화하거나 보관한다.

사용자 원칙 (2026-10-10): 계속 스킬을 넣으니 구버전(옛 모델 정리 등)이 쌓인다. 현재 버전·모델 기준으로
도움이 되는 것만 라이브러리에 두고 나머지는 보관(archive)해서 최신 상태를 유지한다. 1~2주 간격. 전부 자동.

동작 (한 번 실행):
  1. 판정 대상 고르기 — 마지막 판정 후 COOLDOWN_DAYS 지났거나 본문이 바뀐 스킬, 오래된 것부터 MAX_JUDGE 건
  2. Claude(`claude -p --json-schema`, regrade 와 같은 격리 호출) 가 BATCH_SIZE 건씩 묶어 판정
       current  — 그대로
       refresh  — 구세대 전용 절차가 있어 지금 따라 하면 안 됨 → Claude 가 본문을 현재 기준으로 고쳐 씀
       archive  — 재현 불가·폐지·다른 스킬이 완전히 덮음 (confidence high 만) → skills_archive/ 로 이동
       review   — 애매함 → 손대지 않고 보고에만
     기준은 `curate_reference.md` (현재/구세대 모델 목록·판정 원칙) — 모델이 바뀌면 그 파일만 고친다.
  3. 적용 — 백업(logs/backup_curate_<date>/) → mirror + 글로벌(origin: content-lab 만) → 임베딩 갱신/삭제
  4. 결과 logs/curate_<date>.jsonl + logs/curate_state.json(슬러그별 마지막 판정) + Web Push 요약

안전장치: dry-run 기본 · archive 상한(MAX_ARCHIVE) · refresh 검사(validate_refresh: 슬러그·출처·길이·제목)
실패 시 미적용 · 호출 간 sleep(119 가드 10분 150K 아래) · Claude 한도/비활성이면 그 배치는 건너뜀.

    venv/bin/python -m scripts.library.curate                      # 판정만 (dry-run)
    venv/bin/python -m scripts.library.curate --apply              # 적용 (launchd com.doogeun.skill-curate 가 매주 월 04:30)
    venv/bin/python -m scripts.library.curate --apply --only a,b --force
    venv/bin/python -m scripts.library.curate --restore <slug>     # 보관 → 라이브러리 복귀
    venv/bin/python -m scripts.library.curate --backfill-created   # created: 없는 스킬에 git 최초 커밋일 기록 (1회)
"""
from __future__ import annotations

import argparse
import datetime as _dt
import hashlib
import json
import logging
import os
import re
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Optional

from scripts.analyzer import claude_cli
from scripts.analyzer.gemini import _extract_json
from scripts.library.index import ARCHIVE_DIR, MIRROR_DIR
from scripts.skill_builder.installer import _global_skills_dir, normalize_url, should_install_globally

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parents[2]
REFERENCE_PATH = Path(__file__).resolve().parent / "curate_reference.md"
STATE_PATH = PROJECT_ROOT / "logs" / "curate_state.json"

BATCH_SIZE = 5
BODY_CAP = 3500            # 판정 프롬프트의 스킬당 본문 상한 (refresh 는 전문)
COOLDOWN_DAYS = 14
MAX_JUDGE = 40             # 한 번 실행에 판정할 스킬 상한 — 매주 돌면 2주에 전체가 한 바퀴
MAX_ARCHIVE = 5
MAX_REFRESH = 6
SLEEP_SECONDS = 90.0       # 호출 간 대기 — 호출당 ~15-20k 토큰 · 119 가드 임계 150K/10분 아래
REFRESH_TIMEOUT = 420
MIN_REFRESH_RATIO = 0.5    # 재작성 본문이 원본의 절반 미만이면 거부

VERDICTS = ("current", "refresh", "archive", "review")
CONFIDENCES = ("high", "medium", "low")

JUDGE_SCHEMA: dict = {
    "type": "object",
    "properties": {
        "items": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "slug": {"type": "string"},
                    "verdict": {"type": "string", "enum": list(VERDICTS)},
                    "confidence": {"type": "string", "enum": list(CONFIDENCES)},
                    "reason": {"type": "string"},
                    "outdated_items": {"type": "array", "items": {"type": "string"}},
                },
                "required": ["slug", "verdict", "confidence", "reason", "outdated_items"],
            },
        }
    },
    "required": ["items"],
}

REFRESH_SCHEMA: dict = {
    "type": "object",
    "properties": {
        "skill_md": {"type": "string", "description": "frontmatter 포함 SKILL.md 전문"},
        "changes": {"type": "array", "items": {"type": "string"}, "description": "바꾼 점 한 줄씩"},
    },
    "required": ["skill_md", "changes"],
}

_FM_RE = re.compile(r"^---\n(.*?)\n---\n?(.*)$", re.S)
_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


# ── frontmatter 헬퍼 (regrade 와 같은 규약 — 줄 단위 패치, 나머지는 건드리지 않는다) ──

def fm_get(fm: str, key: str) -> str:
    m = re.search(rf"^{re.escape(key)}:\s*(.*)$", fm, re.M)
    return m.group(1).strip().strip('"') if m else ""


def fm_set(text: str, key: str, value: str, *, after: str = "origin") -> str:
    """frontmatter 의 key 를 교체, 없으면 `after:` 줄 뒤(없으면 끝)에 삽입. frontmatter 없으면 그대로."""
    m = _FM_RE.match(text)
    if not m:
        return text
    lines = m.group(1).split("\n")
    for i, ln in enumerate(lines):
        if ln.startswith(f"{key}:"):
            lines[i] = f"{key}: {value}"
            break
    else:
        pos = len(lines)
        for i, ln in enumerate(lines):
            if ln.startswith(f"{after}:"):
                pos = i + 1
                break
        lines.insert(pos, f"{key}: {value}")
    return "---\n" + "\n".join(lines) + "\n---\n" + m.group(2)


def fm_del(text: str, key: str) -> str:
    m = _FM_RE.match(text)
    if not m:
        return text
    lines = [ln for ln in m.group(1).split("\n") if not ln.startswith(f"{key}:")]
    return "---\n" + "\n".join(lines) + "\n---\n" + m.group(2)


def _fm_sources(fm: str) -> list[str]:
    m = re.search(r"^sources:\s*(.*?)(?=\n\w|\Z)", fm, re.S | re.M)
    if not m:
        return []
    return [ln.strip().lstrip("-").strip().strip('"') for ln in m.group(1).splitlines()
            if ln.strip().lstrip("-").strip().startswith(("http", "paste://"))]


# ── 문서 모델 ───────────────────────────────────────────────────

@dataclass
class SkillDoc:
    slug: str
    path: Path
    text: str
    title: str = ""
    description: str = ""
    created: str = ""
    grade: str = ""
    category: str = ""
    origin: str = ""
    sources: list[str] = field(default_factory=list)
    body: str = ""

    @property
    def digest(self) -> str:
        return hashlib.sha1(self.text.encode("utf-8")).hexdigest()[:12]


def load_skill(path: Path) -> SkillDoc:
    path = Path(path)
    text = path.read_text(encoding="utf-8", errors="replace")
    m = _FM_RE.match(text)
    fm, body = (m.group(1), m.group(2)) if m else ("", text)
    t = re.search(r"^# (.+)$", body, re.M)
    return SkillDoc(
        slug=path.parent.name, path=path, text=text,
        title=(t.group(1).strip() if t else path.parent.name),
        description=fm_get(fm, "description"), created=fm_get(fm, "created"),
        grade=fm_get(fm, "grade").upper(), category=fm_get(fm, "category"),
        origin=fm_get(fm, "origin"), sources=_fm_sources(fm), body=body.strip(),
    )


def load_all(mirror_dir: Path | str = MIRROR_DIR) -> list[SkillDoc]:
    return [load_skill(p) for p in sorted(Path(mirror_dir).glob("*/SKILL.md"))]


# ── 상태 (슬러그별 마지막 판정) ──────────────────────────────────

def load_state(path: Path | str = STATE_PATH) -> dict:
    p = Path(path)
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) and isinstance(data.get("skills"), dict) else {"skills": {}}
    except (OSError, ValueError):
        return {"skills": {}}


def save_state(state: dict, path: Path | str = STATE_PATH) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(p)


def select_due(
    docs: list[SkillDoc], state: dict, *, now: Optional[_dt.date] = None, force: bool = False,
    cooldown_days: int = COOLDOWN_DAYS, max_judge: int = MAX_JUDGE,
) -> list[SkillDoc]:
    """판정이 필요한 스킬 — 처음 보는 것 · 본문이 바뀐 것 · 쿨다운이 지난 것. 오래 안 본 것부터, 상한까지."""
    today = now or _dt.date.today()
    rows: list[tuple[str, SkillDoc]] = []
    for d in docs:
        st = (state.get("skills") or {}).get(d.slug) or {}
        last = str(st.get("judged") or "")
        if force or not last or st.get("hash") != d.digest:
            rows.append(("0000-00-00", d))
            continue
        try:
            age = (today - _dt.date.fromisoformat(last)).days
        except ValueError:
            age = cooldown_days
        if age >= cooldown_days:
            rows.append((last, d))
    rows.sort(key=lambda x: (x[0], x[1].slug))
    return [d for _, d in rows[:max(0, max_judge)]]


# ── 판정 ────────────────────────────────────────────────────────

def load_reference(path: Path | str = REFERENCE_PATH) -> str:
    try:
        return Path(path).read_text(encoding="utf-8").strip()
    except OSError:
        return "기준 시트 없음 — 일반 상식으로 판정하되 archive 는 내리지 말 것."


def build_judge_prompt(batch: list[SkillDoc], reference: str) -> str:
    blocks = []
    for d in batch:
        blocks.append(
            f"### {d.slug}\n제목: {d.title}\n설명: {d.description}\n등록일: {d.created or '-'} · 등급 {d.grade or '-'} · {d.category or '-'}\n"
            f"본문(앞 {BODY_CAP}자):\n{d.body[:BODY_CAP]}\n"
        )
    return (
        "너는 AI 스킬 라이브러리 큐레이터다. 아래 스킬들이 **지금(기준 시트의 기준일) 그대로 따라 해도 되는지** 판정하라.\n\n"
        f"[기준 시트]\n{reference}\n\n"
        "[판정값]\n"
        "- current: 지금도 유효. 모델 이름이 옛것이어도 절차가 그대로 통하면 current\n"
        "- refresh: 핵심 절차·명령·설정이 구세대 전용이라 그대로 하면 안 된다. outdated_items 에 낡은 문장/항목을 구체적으로 적는다\n"
        "- archive: 서비스 종료·기능 폐지로 재현 불가, 또는 일회성 프로모션 만료, 또는 명백히 다른 스킬이 더 최신으로 완전히 덮음. "
        "confidence 가 high 가 아니면 archive 를 내리지 말 것\n"
        "- review: 판단이 애매함 (사람이 봐야 함)\n\n"
        "[원칙] 길이·품질이 아니라 '현재성' 만 본다. 등급은 바꾸지 않는다. 모르는 사실은 추측하지 말고 review.\n\n"
        "[스킬 목록]\n" + "\n".join(blocks) +
        "\n[응답] items 배열에 스킬마다 {slug, verdict, confidence, reason(한국어 한 줄), outdated_items[]}. 목록의 slug 전부."
    )


def parse_judgement(raw: Optional[str], expected: set[str]) -> dict[str, dict]:
    """응답 → {slug: {verdict, confidence, reason, outdated_items}}. 게이트: archive 는 high 만, refresh low → review."""
    if not raw:
        return {}
    try:
        data = _extract_json(raw)
    except Exception:  # noqa: BLE001
        return {}
    out: dict[str, dict] = {}
    for it in (data.get("items") or []) if isinstance(data, dict) else []:
        if not isinstance(it, dict):
            continue
        slug = str(it.get("slug") or "").strip()
        if slug not in expected:
            continue
        verdict = str(it.get("verdict") or "").strip().lower()
        conf = str(it.get("confidence") or "").strip().lower()
        if verdict not in VERDICTS:
            verdict = "review"
        if conf not in CONFIDENCES:
            conf = "low"
        if verdict == "archive" and conf != "high":
            verdict = "review"
        if verdict == "refresh" and conf == "low":
            verdict = "review"
        items = [str(x).strip() for x in (it.get("outdated_items") or []) if str(x).strip()]
        out[slug] = {
            "verdict": verdict, "confidence": conf,
            "reason": str(it.get("reason") or "").strip(), "outdated_items": items[:12],
        }
    return out


# ── refresh (본문 재작성) ────────────────────────────────────────

def build_refresh_prompt(doc: SkillDoc, judgement: dict, reference: str) -> str:
    items = "\n".join(f"- {x}" for x in judgement.get("outdated_items") or []) or "- (판정 사유 참고)"
    return (
        "너는 AI 스킬 라이브러리 큐레이터다. 아래 SKILL.md 를 **현재 기준으로 최신화**해 전문을 다시 써라.\n\n"
        f"[기준 시트]\n{reference}\n\n"
        f"[낡은 항목 — 판정 사유: {judgement.get('reason', '')}]\n{items}\n\n"
        "[규칙]\n"
        "1. frontmatter 는 그대로 두되(name·origin·created·grade·category·ai_tools·sources·originals 전부 유지) "
        "description 만 내용이 바뀌면 고친다. 새 키를 추가하지 않는다\n"
        "2. 제목(# ), 💡 한 줄, 소제목 구조와 `## 출처` 절은 유지. 출처 URL 은 하나도 빼지 않는다\n"
        "3. 구세대 전용 문장·명령·모델명만 현재 기준으로 바꾸고, 바꾼 자리엔 '(2026-10 기준)' 처럼 시점을 적는다\n"
        "4. 모르는 사실은 지어내지 말고 그 문장을 지운다. 유효한 절차·예시·주의사항은 전부 보존한다\n"
        "5. '합병됨'·'업데이트됨' 같은 메타 표시를 본문에 넣지 않는다\n\n"
        f"[원문]\n{doc.text}\n\n"
        "[응답] skill_md 에 완성된 SKILL.md 전문, changes 에 바꾼 점 한 줄씩."
    )


def parse_refresh(raw: Optional[str]) -> tuple[str, list[str]]:
    if not raw:
        return "", []
    try:
        data = _extract_json(raw)
    except Exception:  # noqa: BLE001
        return "", []
    if not isinstance(data, dict):
        return "", []
    md = str(data.get("skill_md") or "")
    changes = [str(x).strip() for x in (data.get("changes") or []) if str(x).strip()]
    return md.strip() + ("\n" if md.strip() else ""), changes


def validate_refresh(doc: SkillDoc, new_md: str) -> list[str]:
    """재작성본 검사 — 문제 목록(빈 리스트면 통과). 슬러그·출처·제목·길이·합병 흔적."""
    problems: list[str] = []
    m = _FM_RE.match(new_md)
    if not m:
        return ["frontmatter 없음"]
    fm, body = m.group(1), m.group(2)
    if fm_get(fm, "name") != doc.slug:
        problems.append(f"name 이 {doc.slug} 가 아님: {fm_get(fm, 'name')!r}")
    if not fm_get(fm, "description"):
        problems.append("description 비어 있음")
    have = {normalize_url(u) for u in _fm_sources(fm)}
    missing = [u for u in doc.sources if normalize_url(u) not in have]
    if missing:
        problems.append(f"출처 누락 {len(missing)}건: {missing[:3]}")
    if not re.search(r"^# \S", body, re.M):
        problems.append("제목(# ) 없음")
    prose = re.sub(r"```.*?```", "", body, flags=re.S)
    if "합병됨" in prose or "업데이트됨" in prose:
        problems.append("메타 표시가 본문에 남아 있음")
    if len(body.strip()) < MIN_REFRESH_RATIO * len(doc.body):
        problems.append(f"본문이 원본의 {int(MIN_REFRESH_RATIO * 100)}% 미만 ({len(body.strip())}/{len(doc.body)}자)")
    return problems


def _is_lab_global(gp: Path) -> bool:
    try:
        return gp.exists() and "origin: content-lab" in gp.read_text(encoding="utf-8", errors="replace")[:800]
    except OSError:
        return False


def _backup(src_dir: Path, backup_dir: Optional[Path], name: str) -> None:
    if backup_dir and src_dir.exists():
        shutil.copytree(src_dir, backup_dir / name, dirs_exist_ok=True)


def apply_refresh(
    doc: SkillDoc, new_md: str, *, global_dir: Path | str | None = None,
    backup_dir: Path | str | None = None, today: Optional[str] = None,
) -> dict:
    """mirror + 글로벌(origin content-lab 사본만) 교체. created 보존 · refreshed 기록."""
    gdir = Path(global_dir) if global_dir is not None else _global_skills_dir()
    bdir = Path(backup_dir) if backup_dir else None
    day = today or _dt.date.today().isoformat()
    md = new_md
    m = _FM_RE.match(md)
    if m and not fm_get(m.group(1), "created") and doc.created:
        md = fm_set(md, "created", doc.created)
    md = fm_set(md, "refreshed", day, after="created")
    _backup(doc.path.parent, bdir, doc.slug)
    doc.path.write_text(md, encoding="utf-8")
    gp = gdir / doc.slug / "SKILL.md"
    wrote_global = False
    if _is_lab_global(gp):
        _backup(gp.parent, bdir, f"global__{doc.slug}")
        gp.write_text(md, encoding="utf-8")
        wrote_global = True
    return {"slug": doc.slug, "refreshed": day, "global": wrote_global, "chars": len(md)}


# ── archive / restore ──────────────────────────────────────────

def archive_skill(
    doc: SkillDoc, reason: str, *, archive_dir: Path | str = ARCHIVE_DIR,
    global_dir: Path | str | None = None, backup_dir: Path | str | None = None, today: Optional[str] = None,
) -> dict:
    """skills/<slug> → skills_archive/<slug> 이동 + frontmatter archived/archive_reason. 글로벌 사본은 제거(백업 후)."""
    adir = Path(archive_dir)
    gdir = Path(global_dir) if global_dir is not None else _global_skills_dir()
    bdir = Path(backup_dir) if backup_dir else None
    day = today or _dt.date.today().isoformat()
    src_dir = doc.path.parent
    dst_dir = adir / doc.slug
    if dst_dir.exists():
        shutil.rmtree(dst_dir)
    adir.mkdir(parents=True, exist_ok=True)
    _backup(src_dir, bdir, doc.slug)
    md = fm_set(doc.text, "archived", day, after="created")
    md = fm_set(md, "archive_reason", json.dumps(reason.strip() or "현재 기준으로 활용도 낮음", ensure_ascii=False),
                after="archived")
    shutil.move(str(src_dir), str(dst_dir))
    (dst_dir / "SKILL.md").write_text(md, encoding="utf-8")
    gp = gdir / doc.slug / "SKILL.md"
    removed_global = False
    if _is_lab_global(gp):
        _backup(gp.parent, bdir, f"global__{doc.slug}")
        shutil.rmtree(gp.parent, ignore_errors=True)
        removed_global = True
    return {"slug": doc.slug, "archived": day, "reason": reason, "global_removed": removed_global,
            "path": str(dst_dir / "SKILL.md")}


def restore_skill(
    slug: str, *, mirror_dir: Path | str = MIRROR_DIR, archive_dir: Path | str = ARCHIVE_DIR,
    global_dir: Path | str | None = None,
) -> dict:
    """보관 → 라이브러리 복귀. archived 필드 제거, 전역 설치 정책에 맞으면 글로벌에도 복원."""
    mdir, adir = Path(mirror_dir), Path(archive_dir)
    gdir = Path(global_dir) if global_dir is not None else _global_skills_dir()
    src = adir / slug
    if not (src / "SKILL.md").exists():
        return {"ok": False, "reason": f"보관함에 없음: {slug}"}
    if (mdir / slug).exists():
        return {"ok": False, "reason": f"라이브러리에 같은 슬러그가 이미 있음: {slug}"}
    text = (src / "SKILL.md").read_text(encoding="utf-8", errors="replace")
    text = fm_del(fm_del(text, "archived"), "archive_reason")
    mdir.mkdir(parents=True, exist_ok=True)
    shutil.move(str(src), str(mdir / slug))
    (mdir / slug / "SKILL.md").write_text(text, encoding="utf-8")
    doc = load_skill(mdir / slug / "SKILL.md")
    installed = False
    if doc.origin == "content-lab" and should_install_globally(doc.grade, doc.category):
        (gdir / slug).mkdir(parents=True, exist_ok=True)
        (gdir / slug / "SKILL.md").write_text(text, encoding="utf-8")
        installed = True
    return {"ok": True, "slug": slug, "global_installed": installed}


# ── 임베딩 (best-effort — 실패해도 큐레이션은 완료) ───────────────

def _reembed(slug: str, md_text: str) -> None:
    try:
        from scripts import config_store
        from scripts.analyzer import embedder
        from scripts.analyzer.dedup_finder import _component_text
        from scripts.library.index import parse_frontmatter
        meta, body = parse_frontmatter(md_text)
        t = re.search(r"^# (.+)$", body, re.M)
        c = re.search(r"^💡\s*(.+?)\s*$", body, re.M)
        like = {
            "skill_title_ko": t.group(1).strip() if t else slug,
            "callout": (c.group(1).strip() if c else str(meta.get("description") or "")),
            "ai_tools": meta.get("ai_tools") or [], "category": meta.get("category") or "",
        }
        comp = config_store.get("dedup.components", ["callout", "ai_tools", "category"])
        embedder.invalidate([slug])
        text = _component_text(like, comp)
        if text:
            embedder.get_or_embed(slug, text)
    except Exception as e:  # noqa: BLE001
        logger.warning("임베딩 갱신 실패 (%s): %s", slug, e)


def _unembed(slug: str) -> None:
    try:
        from scripts.analyzer import embedder
        embedder.invalidate([slug])
    except Exception as e:  # noqa: BLE001
        logger.warning("임베딩 삭제 실패 (%s): %s", slug, e)


# ── 실행 ────────────────────────────────────────────────────────

def run(
    docs: list[SkillDoc],
    *,
    call: Callable[..., Optional[str]] = claude_cli.call_claude_json,
    apply: bool = False,
    state: Optional[dict] = None,
    reference: Optional[str] = None,
    archive_dir: Path | str = ARCHIVE_DIR,
    global_dir: Path | str | None = None,
    backup_dir: Path | str | None = None,
    batch_size: int = BATCH_SIZE,
    max_archive: int = MAX_ARCHIVE,
    max_refresh: int = MAX_REFRESH,
    sleep_seconds: float = 0.0,
    today: Optional[str] = None,
    embed: bool = True,
    held: set[str] | frozenset[str] = frozenset(),
) -> dict:
    """판정 → (apply 면) refresh/archive 적용. 보고 dict 반환. state 는 제자리 갱신(판정된 것만)."""
    day = today or _dt.date.today().isoformat()
    ref = reference if reference is not None else load_reference()
    state = state if state is not None else {"skills": {}}
    report: dict = {"date": day, "apply": apply, "judged": [], "refreshed": [], "archived": [],
                    "review": [], "failed": [], "unjudged": []}
    judgements: dict[str, dict] = {}
    batches = [docs[i:i + max(1, batch_size)] for i in range(0, len(docs), max(1, batch_size))]
    for n, batch in enumerate(batches, 1):
        raw = call(build_judge_prompt(batch, ref), schema=JUDGE_SCHEMA)
        got = parse_judgement(raw, {d.slug for d in batch}) if raw else {}
        if not got:
            logger.warning("판정 배치 %d/%d 응답 없음 (Claude 비활성·한도·파싱 실패) — 건너뜀", n, len(batches))
        for d in batch:
            j = got.get(d.slug)
            if not j:
                report["unjudged"].append(d.slug)
                continue
            judgements[d.slug] = j
            report["judged"].append({"slug": d.slug, "title": d.title, **j})
            state["skills"][d.slug] = {"judged": day, "verdict": j["verdict"], "hash": d.digest,
                                       "reason": j["reason"][:200]}
            if j["verdict"] == "review":
                report["review"].append({"slug": d.slug, "title": d.title, "reason": j["reason"]})
        if sleep_seconds and n < len(batches):
            time.sleep(sleep_seconds)

    by_slug = {d.slug: d for d in docs}
    n_arch = n_ref = 0
    for slug, j in judgements.items():
        d = by_slug[slug]
        if j["verdict"] == "archive":
            if slug in held:   # 사람이 그대로 두라고 한 것
                continue
            if n_arch >= max_archive:
                report["review"].append({"slug": slug, "title": d.title, "reason": f"archive 상한({max_archive}) 초과 — 다음 회차"})
                continue
            n_arch += 1
            if apply:
                try:
                    res = archive_skill(d, j["reason"], archive_dir=archive_dir, global_dir=global_dir,
                                        backup_dir=backup_dir, today=day)
                    if embed:
                        _unembed(slug)
                    report["archived"].append({**res, "title": d.title})
                except Exception as e:  # noqa: BLE001
                    logger.exception("archive 실패 %s", slug)
                    report["failed"].append({"slug": slug, "stage": "archive", "error": str(e)})
            else:
                report["archived"].append({"slug": slug, "title": d.title, "reason": j["reason"], "dry_run": True})
        elif j["verdict"] == "refresh":
            if n_ref >= max_refresh:
                report["review"].append({"slug": slug, "title": d.title, "reason": f"refresh 상한({max_refresh}) 초과 — 다음 회차"})
                state["skills"].pop(slug, None)   # 다음 회차에 다시 판정되게
                continue
            n_ref += 1
            if not apply:
                report["refreshed"].append({"slug": slug, "title": d.title, "reason": j["reason"],
                                            "outdated_items": j["outdated_items"], "dry_run": True})
                continue
            if sleep_seconds:
                time.sleep(sleep_seconds)
            raw = call(build_refresh_prompt(d, j, ref), schema=REFRESH_SCHEMA, timeout=REFRESH_TIMEOUT)
            new_md, changes = parse_refresh(raw)
            problems = validate_refresh(d, new_md) if new_md else ["재작성 응답 없음"]
            if problems:
                logger.warning("refresh 거부 %s: %s", slug, problems)
                report["failed"].append({"slug": slug, "stage": "refresh", "error": "; ".join(problems)})
                state["skills"].pop(slug, None)
                continue
            try:
                res = apply_refresh(d, new_md, global_dir=global_dir, backup_dir=backup_dir, today=day)
                if embed:
                    _reembed(slug, new_md)
                report["refreshed"].append({**res, "title": d.title, "changes": changes[:8]})
                state["skills"][slug]["hash"] = hashlib.sha1(
                    (d.path.read_text(encoding="utf-8", errors="replace")).encode("utf-8")).hexdigest()[:12]
            except Exception as e:  # noqa: BLE001
                logger.exception("refresh 적용 실패 %s", slug)
                report["failed"].append({"slug": slug, "stage": "refresh", "error": str(e)})
    return report


def summarize(report: dict) -> str:
    """사람이 읽는 요약 (푸시 본문·터미널 공용)."""
    n = len(report["judged"])
    cur = sum(1 for j in report["judged"] if j["verdict"] == "current")
    parts = [f"판정 {n}건 (유효 {cur})"]
    if report["refreshed"]:
        parts.append("최신화 " + ", ".join(r["slug"] for r in report["refreshed"]))
    if report["archived"]:
        parts.append("보관 " + ", ".join(r["slug"] for r in report["archived"]))
    if report["review"]:
        parts.append(f"검토 필요 {len(report['review'])}건")
    if report["failed"]:
        parts.append(f"실패 {len(report['failed'])}건")
    if report["unjudged"]:
        parts.append(f"미판정 {len(report['unjudged'])}건")
    return " · ".join(parts)


def notify(report: dict) -> int:
    """Web Push 요약 — 적용 모드에서 변화나 검토 항목이 있을 때만."""
    if not report.get("apply"):
        return 0
    if not (report["refreshed"] or report["archived"] or report["review"] or report["failed"]):
        return 0
    try:
        from scripts.push import send_push
        return send_push("📚 스킬 큐레이션", summarize(report), url="/catalog", tag="curate")
    except Exception as e:  # noqa: BLE001
        logger.warning("푸시 실패: %s", e)
        return 0


def write_report(report: dict, path: Path | str) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(report, ensure_ascii=False) + "\n")


# ── created 백필 (1회) ─────────────────────────────────────────

def git_first_commit_date(path: Path, repo_root: Path = PROJECT_ROOT) -> str:
    """파일을 처음 추가한 커밋의 날짜 (YYYY-MM-DD). 미추적·실패면 빈 문자열."""
    try:
        out = subprocess.run(
            ["git", "-C", str(repo_root), "log", "--diff-filter=A", "--follow", "--format=%ad", "--date=short",
             "--", str(path)],
            capture_output=True, text=True, timeout=20, check=False,
        ).stdout.strip().splitlines()
    except (OSError, subprocess.SubprocessError):
        return ""
    return out[-1].strip() if out and _DATE_RE.match(out[-1].strip()) else ""


def backfill_created(
    mirror_dir: Path | str = MIRROR_DIR, *, global_dir: Path | str | None = None,
    repo_root: Path = PROJECT_ROOT, date_fn: Optional[Callable[[Path], str]] = None,
) -> list[dict]:
    """created: 가 없는 SKILL.md 에 git 최초 커밋일(없으면 mtime 날짜)을 기록. mirror + 글로벌 사본. 멱등."""
    gdir = Path(global_dir) if global_dir is not None else _global_skills_dir()
    date_of = date_fn or (lambda p: git_first_commit_date(p, repo_root))
    rows = []
    for p in sorted(Path(mirror_dir).glob("*/SKILL.md")):
        text = p.read_text(encoding="utf-8", errors="replace")
        m = _FM_RE.match(text)
        if not m or fm_get(m.group(1), "created"):
            continue
        day = date_of(p) or _dt.date.fromtimestamp(p.stat().st_mtime).isoformat()
        new = fm_set(text, "created", day)
        st = p.stat()
        p.write_text(new, encoding="utf-8")
        os.utime(p, (st.st_atime, st.st_mtime))   # 백필은 내용 수정이 아니다 — '최근 갱신' 정렬을 흔들지 않게
        gp = gdir / p.parent.name / "SKILL.md"
        if _is_lab_global(gp):
            gt = gp.read_text(encoding="utf-8", errors="replace")
            if not fm_get((_FM_RE.match(gt) or m).group(1), "created"):
                gst = gp.stat()
                gp.write_text(fm_set(gt, "created", day), encoding="utf-8")
                os.utime(gp, (gst.st_atime, gst.st_mtime))
        rows.append({"slug": p.parent.name, "created": day})
    return rows


# ── CLI ──────────────────────────────────────────────────────────

def _load_env() -> None:
    """임베딩 갱신에 GEMINI 키가 필요하다 — regrade/consolidate 가 .env 를 안 읽어 생긴 함정(gotcha 53) 재발 방지."""
    try:
        from dotenv import load_dotenv
        load_dotenv(PROJECT_ROOT / ".env")
    except Exception:  # noqa: BLE001
        pass


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="스킬 라이브러리 격주 큐레이션 (현재 기준 최신화 · 보관)")
    ap.add_argument("--apply", action="store_true", help="적용 (기본 dry-run)")
    ap.add_argument("--only", default="", help="쉼표로 구분한 슬러그만")
    ap.add_argument("--force", action="store_true", help="쿨다운 무시 — 전부 다시 판정")
    ap.add_argument("--batch-size", type=int, default=BATCH_SIZE)
    ap.add_argument("--max-judge", type=int, default=MAX_JUDGE)
    ap.add_argument("--max-archive", type=int, default=MAX_ARCHIVE)
    ap.add_argument("--max-refresh", type=int, default=MAX_REFRESH)
    ap.add_argument("--sleep", type=float, default=SLEEP_SECONDS, help="호출 사이 대기(초) — 119 가드 임계 아래 유지")
    ap.add_argument("--reference", default=str(REFERENCE_PATH))
    ap.add_argument("--state", default=str(STATE_PATH))
    ap.add_argument("--report", default=str(PROJECT_ROOT / "logs" / f"curate_{_dt.date.today():%Y%m%d}.jsonl"))
    ap.add_argument("--no-push", action="store_true")
    ap.add_argument("--no-category-pass", action="store_true", help="--apply 끝의 최근 등록분 카테고리 재점검을 건너뜀")
    ap.add_argument("--no-watch", action="store_true", help="--apply 끝의 새 자료 확인을 건너뜀")
    ap.add_argument("--restore", metavar="SLUG", help="보관함에서 라이브러리로 되살리기")
    ap.add_argument("--backfill-created", action="store_true", help="created: 없는 스킬에 git 최초 커밋일 기록")
    args = ap.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s", datefmt="%H:%M:%S")
    _load_env()

    if args.restore:
        res = restore_skill(args.restore)
        print(json.dumps(res, ensure_ascii=False))
        if res.get("ok"):
            _reembed(args.restore, (MIRROR_DIR / args.restore / "SKILL.md").read_text(encoding="utf-8"))
        return 0 if res.get("ok") else 1
    if args.backfill_created:
        rows = backfill_created()
        for r in rows:
            print(f"{r['slug']:52s} created: {r['created']}")
        print(f"\n백필 {len(rows)}건")
        return 0

    docs = load_all()
    state = load_state(args.state)
    if args.only:
        keep = {s.strip() for s in args.only.split(",") if s.strip()}
        docs = [d for d in docs if d.slug in keep]
        due = docs
    else:
        due = select_due(docs, state, force=args.force, max_judge=args.max_judge)
    print(f"대상 {len(due)}/{len(docs)}건 · {'적용' if args.apply else 'dry-run'} · 기준 {args.reference}")
    if not due:
        print("판정할 스킬 없음 (전부 쿨다운 안)")
        _maybe_category_pass(args)
        _maybe_librarian(args, {}, _maybe_watch(args))
        return 0
    day = _dt.date.today().isoformat()
    backup_dir = PROJECT_ROOT / "logs" / f"backup_curate_{day.replace('-', '')}" if args.apply else None
    report = run(
        due, apply=args.apply, state=state, reference=load_reference(args.reference),
        backup_dir=backup_dir, batch_size=args.batch_size, max_archive=args.max_archive,
        max_refresh=args.max_refresh, sleep_seconds=args.sleep, today=day, held=_held(due),
    )
    save_state(state, args.state)
    write_report(report, args.report)
    for j in report["judged"]:
        print(f"{j['slug']:48s} {j['verdict']:8s} {j['confidence']:6s} {j['reason'][:70]}")
    for r in report["refreshed"]:
        print(f"  ✍️ 최신화 {r['slug']}" + (" (dry-run)" if r.get("dry_run") else f" — {len(r.get('changes') or [])}곳"))
    for r in report["archived"]:
        print(f"  📦 보관 {r['slug']}" + (" (dry-run)" if r.get("dry_run") else "") + f" — {r.get('reason', '')[:80]}")
    for r in report["failed"]:
        print(f"  ❌ {r['stage']} {r['slug']} — {r['error'][:120]}")
    print("\n" + summarize(report))
    if not args.no_push and args.only:   # 전체 실행은 사서 주간 보고 한 건으로 알린다
        notify(report)
    _maybe_category_pass(args)
    if not _maybe_librarian(args, report, _maybe_watch(args)) and not args.no_push and not args.only:
        notify(report)   # 사서 보고가 실패하면 예전 알림이라도
    return 0


CATEGORY_PASS_DAYS = 8      # 매주 월요일 실행 — 지난 한 주(+여유 1일) 등록분
CATEGORY_PASS_SLEEP = 90.0  # 큐레이션과 같은 간격 — 119 가드 아래


def _maybe_category_pass(args) -> None:
    """주간 분류 점검 (2026-11-23). 큐레이션은 '옛 모델 기준인가' 만 보고 카테고리는 안 본다 —
    그래서 수집 때 잘못 붙은 카테고리가 그대로 쌓였다. --apply 전체 실행일 때만, 최근 등록분의
    카테고리를 CATEGORY_DEFS 기준으로 다시 판정해 바꾼다 (등급은 유지)."""
    if not args.apply or args.only or args.no_category_pass:
        return
    from scripts.library import regrade as rg
    try:
        docs = [d for d in rg.load_all() if rg._created_within(d.path, CATEGORY_PASS_DAYS)]
        if not docs:
            print("카테고리 점검: 최근 등록 없음")
            return
        rows = rg.regrade(
            docs, apply=True, recategorize=True, keep_grade=True, sleep_seconds=CATEGORY_PASS_SLEEP,
            report_path=PROJECT_ROOT / "logs" / f"regrade_{_dt.date.today():%Y%m%d}.jsonl",
        )
        moved = [r for r in rows if r["category"] and r["category"] != (r["old_category"] or "")]
        for r in moved:
            print(f"  🗂️ 카테고리 {r['slug']}: {r['old_category'] or '-'} → {r['category']}")
        print(f"카테고리 점검 {len(rows)}건 · 이동 {len(moved)}건")
    except Exception as e:  # noqa: BLE001 — 큐레이션 결과는 이미 저장됐다, 여기 실패로 잡을 죽이지 않는다
        logger.error("카테고리 점검 실패: %s", e)


def _maybe_watch(args) -> Optional[dict]:
    """새 자료 알림 (2026-12-28, 사용자 승인) — 매주 전체 실행 끝에 이어서. 무료 로컬 모델만, 등록은 하지 않는다."""
    if not args.apply or args.only or args.no_watch:
        return None
    try:
        from scripts.library import watch
        found = watch.run_and_save(push=False)
        print("새 자료: " + watch.summarize(found))
        return found
    except Exception as e:  # noqa: BLE001 — 큐레이션 결과는 이미 저장됐다, 여기 실패로 잡을 죽이지 않는다
        logger.error("새 자료 확인 실패: %s", e)
        return None


def _held(docs: list[SkillDoc]) -> set[str]:
    try:
        from scripts.library import librarian
        return librarian.held(docs)
    except Exception as e:  # noqa: BLE001
        logger.warning("그대로 두기 목록을 못 읽음: %s", e)
        return set()


def _maybe_librarian(args, report: dict, found: Optional[dict]) -> bool:
    """사서 주간 보고 (2026-12-30) — 최신화·보관·새 후보를 한 건으로. 보고를 남겼으면 True."""
    if not args.apply or args.only:
        return False
    try:
        from scripts.library import librarian
        done = librarian.weekly(report, {} if args.no_watch else found, notify=not args.no_push)
        print(f"사서 보고: 겹침 {len(done['same'])}쌍 · 비교 값 채움 {done['filled']}건")
        return True
    except Exception as e:  # noqa: BLE001 — 큐레이션 결과는 이미 저장됐다
        logger.error("사서 보고 실패: %s", e)
        return False


if __name__ == "__main__":
    sys.exit(main())
