"""어떤 스킬을 언제 꺼내 봤는지 (2026-12-30, 사서가 "안 쓴 스킬"을 추천하려고).

logs/skill_usage.jsonl 에 {날짜, 스킬 이름, 길} 한 줄씩만 덧붙인다. 누가 봤는지·질문 내용은 적지 않는다.
길: web = 게시글 화면, api = /api/library/skills/<이름>(두근컴퍼니 러너·이 맥의 Claude Code), mcp = claude.ai 커넥터, log = 옛 서버 기록에서 옮김.
기록이 없다고 꼭 안 쓴 것은 아니다(커넥터는 이 파일이 생긴 뒤부터만 남는다).
"""
from __future__ import annotations

import argparse
import datetime as _dt
import json
import logging
import re
import sys
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

PATH = Path(__file__).resolve().parents[2] / "logs" / "skill_usage.jsonl"
_LOG_RE = re.compile(r'\[(\d{2}/\w{3}/\d{4}) [\d:]+\] "(?:\x1b\[[\d;]*m)*GET /(?:skill|api/library/skills)/([a-z0-9][a-z0-9._\-]*)[ ?].*?" (?:200|304) ')


def record(slug: str, how: str, *, path: Optional[Path | str] = None) -> None:
    """실패해도 본 요청을 막지 않는다."""
    try:
        p = Path(path or PATH)
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"date": _dt.date.today().isoformat(), "slug": slug, "how": how}) + "\n")
    except Exception as e:  # noqa: BLE001
        logger.warning("사용 기록 실패: %s", e)


def last_used(path: Optional[Path | str] = None) -> dict[str, str]:
    """{스킬 이름: 마지막 날짜}"""
    out: dict[str, str] = {}
    try:
        lines = Path(path or PATH).read_text(encoding="utf-8").splitlines()
    except OSError:
        return out
    for line in lines:
        try:
            r = json.loads(line)
            out[r["slug"]] = max(out.get(r["slug"], ""), r["date"])
        except (ValueError, KeyError, TypeError):
            continue
    return out


def import_log(log: Path | str, *, path: Optional[Path | str] = None) -> int:
    """옛 서버 기록에서 스킬별 마지막 날짜만 옮긴다. 두 번 돌려도 한 번만."""
    p = Path(path or PATH)
    if p.exists() and '"how": "log"' in p.read_text(encoding="utf-8"):
        return 0
    seen: dict[str, str] = {}
    with Path(log).open(encoding="utf-8", errors="replace") as f:
        for line in f:
            m = _LOG_RE.search(line)
            if m:
                day = _dt.datetime.strptime(m.group(1), "%d/%b/%Y").date().isoformat()
                seen[m.group(2)] = max(seen.get(m.group(2), ""), day)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8") as f:
        f.writelines(json.dumps({"date": d, "slug": s, "how": "log"}) + "\n" for s, d in sorted(seen.items()))
    return len(seen)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="옛 서버 기록에서 스킬 사용 날짜 옮기기")
    ap.add_argument("log")
    print(import_log(ap.parse_args().log), "개 옮김")
    sys.exit(0)
