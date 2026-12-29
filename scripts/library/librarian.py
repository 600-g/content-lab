"""스킬박스 사서 (2026-12-30, 사용자 요청 "도서관에 서기가 필요하다").

하는 일
  1) 새로 들어온 스킬 알림 — 웹 등록은 app.py 가 이미 알리므로, 그 밖의 길(명령줄 수집·폴더에 직접 만든 것)만. AI 안 씀.
  2) 주간 보고 한 건 — 월요일 curate(최신화·보관) + watch(새 후보) 결과를 모아 푸시도 하나로. 빠진 겹침 비교 값도 채운다.
     안 쓴 스킬 추천도 여기서 일주일에 한 번(사용자 12-30) — 두 달 동안 꺼낸 기록이 없는 것 중 3개, 이미 추천한 것은 맨 뒤로. 치우지는 않는다.
  3) 확인 목록(/librarian, 관리자만) — 애매해서 쌓인 것·서로 겹쳐 보이는 것. 사람이 [계속 쓰기]·[그만 쓰기]·[하나로 합치기]를 누른다.
혼자 하지 않는 일: 합치기(사람이 누르고, 초안을 보고, 다시 눌러야 반영 — merge_draft.py)·지우기.
"그만 쓰기"는 skills_archive/ 로 옮기는 것이고 언제든 되돌린다.

파일을 나눠 쓴다(서로 덮어쓰지 않게): librarian_state.json = 서버(app.py)만, librarian_latest.json = 주간 작업만.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import html
import json
import logging
import math
import sys
import threading
from operator import mul
from pathlib import Path
from typing import Callable, Optional

from scripts.library import curate as cu
from scripts.library.index import is_valid_slug

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parents[2]
STATE_PATH = PROJECT_ROOT / "logs" / "librarian_state.json"
LATEST_PATH = PROJECT_ROOT / "logs" / "librarian_latest.json"
RECENT_PATH = PROJECT_ROOT / "logs" / "recent.json"

CHECK_SECONDS = 300      # 새 스킬 확인 간격 — 두 번 연속 보여야 알린다(등록 작업이 쓰는 중일 수 있다)
SAME_SCORE = 0.91        # 이 이상 비슷하면 "겹쳐 보여요"
MAX_SAME = 20
MAX_FILL = 10            # 한 주에 채우는 비교 값(무료 임베딩 호출) 상한
NEW_DAYS = 7
UNUSED_DAYS = 60
SUGGEST = 3

_LOCK = threading.RLock()


def _read(path: Path | str, default):
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        return data if isinstance(data, type(default)) else default
    except (OSError, ValueError):
        return default


def _write(path: Path | str, data) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(p)


# ── 1) 새 스킬 알림 ─────────────────────────────────────────────

def check_new(*, mirror_dir: Path | str = cu.MIRROR_DIR, state_path: Path | str = STATE_PATH,
              recent_path: Path | str = RECENT_PATH, push: Optional[Callable[..., int]] = None) -> list[str]:
    """새로 보인 스킬 중 아직 알리지 않은 것을 한 번 알린다. 처음 실행은 지금 있는 것을 기준으로 적기만 한다."""
    with _LOCK:
        now = {p.parent.name for p in Path(mirror_dir).glob("*/SKILL.md")}
        state = _read(state_path, {})
        if not isinstance(state.get("known"), list):
            _write(state_path, {**state, "known": sorted(now), "pending": []})
            return []
        known, waiting = set(state["known"]), set(state.get("pending") or [])
        fresh = now - known
        ready, pending = fresh & waiting, fresh - waiting
        if not ready and pending == waiting:
            return []
        told = {r.get("skill_name") for r in _read(recent_path, []) if isinstance(r, dict)}
        # known 에서 빼지 않는다 — 보관했다 되돌린 스킬을 새것으로 다시 알리지 않게
        _write(state_path, {**state, "known": sorted(known | ready), "pending": sorted(pending)})
    out = sorted(ready - told)
    if out:
        titles = [cu.load_skill(Path(mirror_dir) / s / "SKILL.md").title for s in out]
        body = titles[0] if len(out) == 1 else f"{titles[0]} 외 {len(out) - 1}개"
        try:
            if push is None:
                from scripts.push import send_push as push
            push("새 스킬이 들어왔어요", body[:120], url=f"/skill/{out[0]}" if len(out) == 1 else "/catalog", tag="skill-new")
        except Exception as e:  # noqa: BLE001 — 알림 실패로 확인이 멈추지 않게
            logger.warning("새 스킬 알림 실패: %s", e)
    return out


def start(interval: float = CHECK_SECONDS) -> threading.Thread:
    """서버 안에서 도는 확인. 켜지고 나서 첫 간격이 지난 뒤부터 본다."""
    stop = threading.Event()

    def loop() -> None:
        while not stop.wait(interval):
            try:
                check_new()
            except Exception:  # noqa: BLE001
                logger.exception("새 스킬 확인 실패")
            try:
                from scripts.library import merge_draft
                merge_draft.daily()   # 하루 한 번, 새 스킬이 있을 때만
            except Exception:  # noqa: BLE001
                logger.exception("하루 정리 실패")
    t = threading.Thread(target=loop, daemon=True, name="librarian")
    t.stop = stop  # type: ignore[attr-defined]
    t.start()
    return t


# ── 2) 주간 보고 ────────────────────────────────────────────────

def same_pairs(vectors: dict[str, dict], slugs: set[str], least: float = SAME_SCORE, limit: int = MAX_SAME) -> list[dict]:
    """저장된 비교 값끼리만 견준다(모델 호출 0)."""
    rows = []
    for s in sorted(slugs):
        v = (vectors.get(s) or {}).get("vec")
        n = math.sqrt(sum(map(mul, v, v))) if v else 0
        if n:
            rows.append((s, [x / n for x in v]))
    out = []
    for i, (a, va) in enumerate(rows):
        for b, vb in rows[i + 1:]:
            if len(va) == len(vb):
                score = sum(map(mul, va, vb))
                if score >= least:
                    out.append({"a": a, "b": b, "score": round(score, 3)})
    return sorted(out, key=lambda p: -p["score"])[:limit]


def build(curate_report: Optional[dict] = None, watch_report: Optional[dict] = None, *,
          mirror_dir: Path | str = cu.MIRROR_DIR, vectors: Optional[Callable[[], dict]] = None,
          fill: Optional[Callable[[str, str], None]] = None, today: Optional[_dt.date] = None) -> dict:
    today = today or _dt.date.today()
    docs = {d.slug: d for d in cu.load_all(mirror_dir)}
    if vectors is None:
        from scripts.analyzer import embedder
        vectors = embedder.all_cached
    vecs = vectors()
    missing = [s for s in sorted(docs) if not (vecs.get(s) or {}).get("vec")]
    if fill and missing:
        for s in missing[:MAX_FILL]:
            fill(s, docs[s].text)
        vecs = vectors()
    since = (today - _dt.timedelta(days=NEW_DAYS)).isoformat()
    cr, sk = curate_report or {}, (watch_report or {}).get("skills") or {}
    pick = lambda rows: [{"slug": r["slug"], "title": r.get("title") or r["slug"], "reason": str(r.get("reason") or "")[:200]}  # noqa: E731
                         for r in rows or [] if not r.get("dry_run")]
    return {
        "date": today.isoformat(), "total": len(docs),
        "new": [{"slug": d.slug, "title": d.title} for d in docs.values() if d.created > since],
        "refreshed": pick(cr.get("refreshed")), "archived": pick(cr.get("archived")),
        "failed": len(cr.get("failed") or []) + len(cr.get("unjudged") or []),
        "watch_error": bool(sk.get("error")) or (curate_report is not None and watch_report is None),
        "filled": sum(1 for s in missing if (vecs.get(s) or {}).get("vec")),
        "same": same_pairs(vecs, set(docs)),
        "picks": len(sk.get("picks") or []) + len((watch_report or {}).get("picks") or []),
    }


def suggest(previous: Optional[dict] = None, *, mirror_dir: Path | str = cu.MIRROR_DIR, usage_path: Optional[Path | str] = None,
            curate_state: Path | str = cu.STATE_PATH, today: Optional[_dt.date] = None) -> dict:
    """두 달 동안 꺼낸 기록이 없는 스킬과 그중 이번 주 추천(등급 높은 것부터, 되도록 분류를 섞어서). AI 안 씀."""
    from scripts.library import usage
    today = today or _dt.date.today()
    since = (today - _dt.timedelta(days=UNUSED_DAYS)).isoformat()
    young = (today - _dt.timedelta(days=NEW_DAYS)).isoformat()
    used = usage.last_used(usage_path)
    asking = {s for s, st in (cu.load_state(curate_state).get("skills") or {}).items() if st.get("verdict") == "review"}
    unused = [d for d in cu.load_all(mirror_dir) if used.get(d.slug, "") < since and d.created <= young]
    told = {s: day for s, day in ((previous or {}).get("suggested") or {}).items()}
    pool = sorted((d for d in unused if d.slug not in asking and d.grade in ("S", "A", "B")), key=lambda d: d.created, reverse=True)
    pool.sort(key=lambda d: (told.get(d.slug, ""), "SAB".index(d.grade)))
    picks: list = []
    for d in pool:                       # 1차: 분류가 겹치지 않게
        if len(picks) < SUGGEST and d.category not in {x.category for x in picks} and told.get(d.slug, "") == told.get(pool[0].slug, ""):
            picks.append(d)
    picks += [d for d in pool if d not in picks][:SUGGEST - len(picks)]
    return {"suggest": [{"slug": d.slug, "title": d.title, "reason": d.description.replace("**", "").replace("`", "")[:200]} for d in picks],
            "unused": [{"slug": d.slug, "title": d.title} for d in sorted(unused, key=lambda d: d.title)],
            "suggested": {**told, **{d.slug: today.isoformat() for d in picks}}}


def _digests(docs: dict, *slugs: str) -> str:
    return "+".join(docs[s].digest for s in slugs)


def _keep(state_path: Path | str, key: str, digest: str) -> None:
    state = _read(state_path, {})
    _write(state_path, {**state, "keep": {**(state.get("keep") or {}), key: digest}})


def held(docs: list, state_path: Path | str = STATE_PATH) -> set[str]:
    """사람이 그대로 두라고 했거나 되살린 스킬(본문이 그때 그대로인 것) — 주간 작업이 보관하지 않는다."""
    keep = _read(state_path, {}).get("keep") or {}
    return {d.slug for d in docs if keep.get(d.slug) == d.digest}


def todo(latest: Optional[dict], *, mirror_dir: Path | str = cu.MIRROR_DIR, state_path: Path | str = STATE_PATH,
         curate_state: Path | str = cu.STATE_PATH) -> list[dict]:
    """사람이 볼 것. 「계속 쓰기」한 것은 본문이 바뀔 때까지 다시 나오지 않는다."""
    docs = {d.slug: d for d in cu.load_all(mirror_dir)}
    state = _read(state_path, {})
    keep = state.get("keep") or {}
    out = []
    pairs = {(p["a"], p["b"]): p for p in ((latest or {}).get("same") or []) + (state.get("same") or [])}
    for (a, b), p in pairs.items():
        if a in docs and b in docs and keep.get(f"{a}|{b}") != _digests(docs, a, b):
            out.append({"key": f"{a}|{b}", "kind": "same", "score": p["score"],
                        "skills": [{"slug": s, "title": docs[s].title} for s in (a, b)],
                        "reason": "서로 많이 비슷해요. 둘 다 필요한지 봐 주세요."})
    for slug, st in sorted((cu.load_state(curate_state).get("skills") or {}).items()):
        if st.get("verdict") == "review" and slug in docs and st.get("hash") == docs[slug].digest \
                and keep.get(slug) != _digests(docs, slug):
            out.append({"key": slug, "kind": "review", "skills": [{"slug": slug, "title": docs[slug].title}],
                        "reason": str(st.get("reason") or "")})
    return out


def summarize(report: dict, waiting: int) -> str:
    parts = [f"{label} {len(report[k])}개" for k, label in (("new", "새로 들어옴"), ("refreshed", "최신화"), ("archived", "그만 쓰게 됨")) if report[k]]
    if report["picks"]:
        parts.append(f"새 후보 {report['picks']}개")
    if report.get("suggest"):
        parts.append(f"안 써 본 스킬 추천 {len(report['suggest'])}개")
    if waiting:
        parts.append(f"정해 주세요 {waiting}개")
    if report["failed"]:
        parts.append(f"못 한 것 {report['failed']}개")
    if report["watch_error"]:
        parts.append("새 후보 찾기 실패")
    return " · ".join(parts) or "이번 주에는 바뀐 것이 없어요"


def weekly(curate_report: Optional[dict], watch_report: Optional[dict], *, push: Optional[Callable[..., int]] = None,
           notify: bool = True, latest_path: Path | str = LATEST_PATH) -> dict:
    """curate --apply 전체 실행의 맨 끝. 저장이 먼저, 알림은 나중(알림이 실패해도 보고는 남는다)."""
    report = build(curate_report, watch_report, fill=cu._reembed)
    try:
        report.update(suggest(load_latest(latest_path)))
    except Exception:  # noqa: BLE001 — 추천이 안 돼도 보고는 나간다
        logger.exception("안 쓴 스킬 추천 실패")
    _write(latest_path, report)
    if notify:
        try:
            if push is None:
                from scripts.push import send_push as push
            push("사서 주간 보고", summarize(report, len(todo(report))), url="/librarian", tag="librarian")
        except Exception as e:  # noqa: BLE001
            logger.warning("주간 보고 알림 실패: %s", e)
    return report


# ── 3) 확인 목록에서 누른 것 ────────────────────────────────────

def act(action: str, key: str, slug: str = "", *, mirror_dir: Path | str = cu.MIRROR_DIR,
        archive_dir: Path | str = cu.ARCHIVE_DIR, global_dir: Path | str | None = None,
        state_path: Path | str = STATE_PATH, backup_root: Path | str = PROJECT_ROOT / "logs",
        embed: bool = True) -> tuple[bool, str]:
    """keep = 계속 쓰기, archive = 그만 쓰기(백업 뒤 옮김), restore = 다시 쓰기. (성공, 사람에게 보일 말)"""
    slugs = [s for s in ([slug] if action in ("archive", "restore") else key.split("|"))]
    if not 1 <= len(slugs) <= 2 or not all(isinstance(s, str) and is_valid_slug(s) for s in slugs):
        return False, "스킬 이름이 올바르지 않아요"
    with _LOCK:
        if action == "restore":
            res = cu.restore_skill(slugs[0], mirror_dir=mirror_dir, archive_dir=archive_dir, global_dir=global_dir)
            if not res.get("ok"):
                return False, "다시 쓰지 못했어요. 이미 쓰고 있거나 글이 없어요"
            doc = cu.load_skill(Path(mirror_dir) / slugs[0] / "SKILL.md")
            if embed:
                cu._reembed(doc.slug, doc.text)
            _keep(state_path, doc.slug, doc.digest)   # 사람이 되살린 것을 다음 주에 다시 보관하지 않게
            return True, "다시 써요"
        paths = [Path(mirror_dir) / s / "SKILL.md" for s in slugs]
        if not all(p.exists() for p in paths):
            return False, "이미 없는 스킬이에요. 화면을 새로 열어 주세요"
        docs = {s: cu.load_skill(p) for s, p in zip(slugs, paths)}
        if action == "keep":
            _keep(state_path, key, _digests(docs, *slugs))
            return True, "둘 다 쓸게요" if len(slugs) == 2 else "계속 쓸게요"
        if action == "archive":
            if (Path(archive_dir) / slugs[0]).exists():   # archive_skill 은 같은 이름을 덮어쓴다 — 사람이 볼 때까지 멈춘다
                return False, "안 쓰는 스킬에 같은 이름이 이미 있어서 멈췄어요"
            day = _dt.date.today().strftime("%Y%m%d")
            cu.archive_skill(docs[slugs[0]], "사서 화면에서 직접 그만 쓰기로 함", archive_dir=archive_dir, global_dir=global_dir,
                             backup_dir=Path(backup_root) / f"backup_librarian_{day}")
            if embed:
                cu._unembed(slugs[0])
            return True, "이제 안 써요. 글은 남아 있어요"
    return False, "모르는 동작이에요"


# ── 화면 (/librarian) ───────────────────────────────────────────

def load_latest(path: Path | str = LATEST_PATH) -> Optional[dict]:
    return _read(path, {}) or None


def merged_list(path: Path | str = STATE_PATH) -> dict:
    return _read(path, {}).get("merged") or {}


def brief(latest: Optional[dict], waiting: int) -> dict:
    """다른 화면(두근컴퍼니)이 읽는 요약. 스킬 제목까지만."""
    if not latest:
        return {"ok": True, "date": None, "todo": waiting}
    names = lambda k: [r["title"] for r in latest[k]][:20]  # noqa: E731
    return {"ok": True, "date": latest["date"], "total": latest["total"], "new": names("new"), "refreshed": names("refreshed"),
            "archived": names("archived"), "picks": latest["picks"], "failed": latest["failed"], "todo": waiting}


def render_page(latest: Optional[dict], items: list[dict], merged: Optional[dict] = None) -> str:
    e = lambda s: html.escape(str(s or ""), quote=True)  # noqa: E731
    link = lambda s, base="/skill/": f'<a href="{base}{e(s["slug"])}">{e(s["title"])}</a>'  # noqa: E731

    def btn(act_: str, label: str, key: str = "", slug: str = "", main: bool = False) -> str:
        return (f'<button type="button"{" class=main" if main else ""} data-act="{act_}" data-key="{e(key)}" data-slug="{e(slug)}">'
                f'{e(label)}</button>')

    def card(it: dict) -> str:
        key, sk = it["key"], it["skills"]
        if it["kind"] == "review":
            s = sk[0]
            return (f"<li><div>{link(s)}</div><details><summary>왜 물어보나요?</summary><p>{e(it['reason'])}</p></details>"
                    f"{btn('keep', '계속 쓰기', key, main=True)}{btn('archive', '그만 쓰기', key, s['slug'])}</li>")
        one = "".join(f"<div>{btn('archive', '「' + s['title'] + '」만 쓰기', key, other['slug'])}</div>"
                      for s, other in ((sk[0], sk[1]), (sk[1], sk[0])))
        return (f'<li data-pair="{e(key)}"><div>{link(sk[0])}</div><div>{link(sk[1])}</div><div class="ask">'
                f"{btn('merge', '하나로 합치기', key, main=True)}{btn('keep', '둘 다 쓰기', key)}"
                f"<details><summary>하나만 쓰기</summary>{one}</details></div><div class=\"draft\" aria-live=\"polite\"></div></li>")

    def part(title: str, rows: list[dict], row: Callable[[dict], str]) -> str:
        return f"<details><summary>{title} {len(rows)}개</summary><ul>{''.join(row(r) for r in rows)}</ul></details>" if rows else ""
    head = "아직 주간 보고가 없어요. 월요일 새벽에 처음 써요."
    done = ""
    if latest:
        head = f"{e(latest['date'])} · 스킬 {int(latest['total'])}개 · {e(summarize(latest, len(items)))}"
        done = (part("새로 들어온 스킬", latest["new"], lambda r: f"<li>{link(r)}</li>")
                + part("최신화한 스킬", latest["refreshed"], lambda r: f"<li>{link(r)}</li>")
                + part("그만 쓰게 된 스킬", latest["archived"],
                       lambda r: f"<li>{link(r, '/archive#')}<p>{e(r['reason'])}</p>{btn('restore', '다시 쓰기', '', r['slug'])}</li>"))
    done += part("합친 스킬", [{**m, "key": k} for k, m in (merged or {}).items()],
                 lambda m: f"<li><a href=\"/skill/{e(m['keeper'])}\">{e(m['keeper'])}</a><p>{e(m['absorbed'])} 글을 여기에 합쳤어요.</p>"
                           f"{btn('undo', '되돌리기', m['key'])}</li>")
    tips = ""
    if latest and latest.get("suggest"):
        rows = "".join(f"<li><div>{link(r)}</div><p>{e(r['reason'])}</p>{btn('archive', '그만 쓰기', r['slug'], r['slug'])}</li>" for r in latest["suggest"])
        tips = (f"<h2>이런 스킬도 있어요</h2><p>최근 두 달 동안 쓴 기록이 없는 스킬이에요. 매주 다른 것을 골라 드려요.</p><ul>{rows}</ul>"
                + part("쓴 기록이 없는 스킬 모두 보기", latest.get("unused") or [], lambda r: f"<li>{link(r)}</li>"))
    same = [i for i in items if i["kind"] == "same"]
    review = [i for i in items if i["kind"] == "review"]
    every = f'<button type="button" class="main" id="all">{len(same)}쌍 모두 합친 글 만들기</button><p id="allsay" role="status"></p>' if len(same) > 1 else ""
    asks = "".join(f"<h2>{t}</h2><p>{hint}</p>{extra}<ul>{''.join(map(card, rows))}</ul>" for t, hint, extra, rows in (
        ("비슷한 스킬", "합치기를 누르면 둘의 핵심을 모은 글을 먼저 보여 드려요. 여러 개를 눌러 두면 차례대로 해요.", every, same),
        ("계속 쓸지 정할 스킬", "그만 쓰면 검색과 추천에서 빠져요. 글은 남아 있어 언제든 다시 쓸 수 있어요.", "", review)) if rows) or "<p>정할 것이 없어요.</p>"
    return PAGE.replace("__HEAD__", head).replace("__DONE__", done).replace("__TIPS__", tips).replace("__ASKS__", asks)


PAGE = """<!doctype html><html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>사서</title>
<link rel="stylesheet" href="/static/tokens.css"><style>
body{font-family:-apple-system,"Apple SD Gothic Neo",sans-serif;max-width:640px;margin:0 auto;padding:24px 16px;line-height:1.5}
ul{list-style:none;padding:0}li{border:1px solid #8884;border-radius:12px;padding:14px;margin:12px 0;overflow-wrap:anywhere}
h2{font-size:1.1rem;margin:28px 0 0}h3{font-size:1rem;margin:14px 0 0}summary{cursor:pointer;min-height:44px;line-height:44px}
li a{font-weight:600;color:inherit}p{margin:6px 0}
button{margin:10px 8px 0 0;min-height:44px;padding:8px 16px;border-radius:10px;border:1px solid #8886;font:inherit;cursor:pointer;text-align:left}
button.main{font-weight:700;border:2px solid currentColor}
.draft ul{margin:4px 0;padding-left:18px;list-style:disc}.draft li{border:0;padding:0;margin:4px 0}
.draft pre{white-space:pre-wrap;font:inherit;font-size:.9rem;max-height:60vh;overflow:auto;border:1px solid #8884;border-radius:8px;padding:12px}
</style></head><body><a href="/">← 처음으로</a><h1>사서</h1><p>__HEAD__</p>__DONE__<p><a href="/watch">새 스킬 후보 보기</a></p>__TIPS____ASKS__<script>
function make(tag,text){const x=document.createElement(tag);if(text!==undefined)x.textContent=text;return x}
function button(act,label,key,slug,main){const b=make('button',label);b.type='button';b.dataset.act=act;b.dataset.key=key||'';b.dataset.slug=slug||'';if(main)b.className='main';return b}
function say(li,text){let p=li.querySelector('.say');if(!p){p=make('p');p.className='say';p.setAttribute('role','status');li.appendChild(p)}p.textContent=text}
function show(li,d){
const box=li.querySelector('.draft'),ask=li.querySelector('.ask'),key=li.dataset.pair;box.textContent='';
ask.hidden=d.status==='waiting'||d.status==='working'||d.status==='ready';
if(d.status==='waiting'){box.append(make('p',d.ahead?'앞에 '+d.ahead+'개 있어요. 차례가 되면 합쳐요. 화면을 닫아도 돼요.':'곧 시작해요.'),button('cancel','합치지 않기',key));setTimeout(function(){look(li)},5000);return}
if(d.status==='working'){box.append(make('p','두 글을 읽고 합치는 중이에요. 몇 분 걸려요. 화면을 닫아도 돼요.'));setTimeout(function(){look(li)},5000);return}
if(d.status==='failed'){box.append(make('p',d.message));return}
if(d.status!=='ready')return;
const names=Array.from(li.querySelectorAll(':scope > div > a')).map(function(a){return a.textContent});
box.append(make('h3','이렇게 합치려고 해요'));
[['「'+names[0]+'」에서 살린 것',d.from_a],['「'+names[1]+'」에서 살린 것',d.from_b],['뺀 것',d.dropped]].forEach(function(r){
if(!r[1].length)return;box.append(make('p',r[0]));const u=make('ul');r[1].forEach(function(x){u.append(make('li',x))});box.append(u)});
const more=make('details');more.append(make('summary','합친 글 전체 보기'),make('pre',d.md));
box.append(more,button('apply','이대로 합치기',key,'',true),button('cancel','합치지 않기',key))}
async function look(li){try{const r=await fetch('/api/librarian/draft?key='+encodeURIComponent(li.dataset.pair));const d=await r.json();if(r.ok)show(li,d.draft);else setTimeout(function(){look(li)},15000)}
catch(err){setTimeout(function(){look(li)},15000)}}
document.querySelectorAll('li[data-pair]').forEach(look);
const every=document.getElementById('all');
if(every)every.addEventListener('click',async function(){
const out=document.getElementById('allsay');let n=0,stop='';every.disabled=true;out.textContent='';
for(const li of document.querySelectorAll('li[data-pair]')){
const ask=li.querySelector('.ask');if(!ask||ask.hidden)continue;
try{const r=await fetch('/api/librarian/act',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({action:'merge',key:li.dataset.pair})});
const d=await r.json();if(!d.ok){stop=d.error;break}n++;say(li,'');look(li)}catch(err){stop='연결이 안 돼요. 다시 눌러 주세요';break}}
every.disabled=false;out.textContent=((n?n+'쌍을 차례대로 합칠게요. 화면을 닫아도 돼요. ':'')+stop)||'더 만들 것이 없어요'});
document.addEventListener('click',async function(ev){
const b=ev.target.closest('button[data-act]');if(!b)return;
const act=b.dataset.act,key=b.dataset.key,slug=b.dataset.slug,li=b.closest('li'),all=li.querySelectorAll('button');
all.forEach(function(x){x.disabled=true});
let msg='연결이 안 돼요. 다시 눌러 주세요',ok=false;
try{const r=await fetch('/api/librarian/act',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({action:act,key:key,slug:slug})});
const d=await r.json();ok=!!d.ok;msg=d.message||d.error||msg}catch(err){}
all.forEach(function(x){x.disabled=false});
if(ok&&act==='merge'){say(li,'');look(li);return}
if(ok&&act==='cancel'){say(li,msg);show(li,{status:'none'});return}
say(li,msg);if(!ok)return;
li.querySelectorAll('.ask,.draft').forEach(function(x){x.remove()});li.querySelectorAll('button').forEach(function(x){x.remove()});
if(act==='archive')li.append(button('restore','다시 쓰기','',slug));
if(act==='apply')li.append(button('undo','되돌리기',key));
});
</script></body></html>"""


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="스킬박스 사서 — 지금 상태로 보고를 만든다 (AI 호출 없음, 알림 없음)")
    ap.add_argument("--apply", action="store_true", help="첫 보고를 저장 (이미 있으면 두지 않고, 기본은 보기만)")
    ap.add_argument("--suggest", action="store_true", help="지금 보고에 이번 주 추천이 없으면 넣는다 (다음부터는 월요일마다)")
    args = ap.parse_args(argv)
    if args.suggest:
        latest = load_latest()
        if not latest or latest.get("suggest"):
            print("주간 보고가 없거나 이미 추천이 있어 그대로 둡니다")
            return 0
        latest.update(suggest(latest))
        _write(LATEST_PATH, latest)
        print(f"기록 없음 {len(latest['unused'])}개, 추천: " + ", ".join(r["slug"] for r in latest["suggest"]))
        return 0
    report = build()
    print(summarize(report, len(todo(report))))
    for p in report["same"]:
        print(f"  겹침 {p['score']} {p['a']} ↔ {p['b']}")
    if args.apply:
        if LATEST_PATH.exists():
            print("이미 주간 보고가 있어 그대로 둡니다")
        else:
            _write(LATEST_PATH, report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
