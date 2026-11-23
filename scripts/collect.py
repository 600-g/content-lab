"""콘텐츠랩 v4.0 메인 진입점.

URL → 스크랩 → Gemini 분석 → (중복 합병) → SKILL.md → 글로벌+mirror 설치 → Notion 등록

모든 단계 실패는 **한글 사유 + 우회 안내** 형태로 결과 JSON에 포함.
한 단계가 실패해도 다른 단계는 계속 시도 (부분 성공 허용).
"""
from __future__ import annotations

import argparse
import json
import logging
import os
import re
import sys
from pathlib import Path

try:
    from dotenv import load_dotenv
    project_root = Path(__file__).resolve().parents[1]
    load_dotenv(project_root / ".env")
except ImportError:
    pass

from scripts.scraper import scrape, detect_source
# 분석에 들어갈 최소 본문 길이 — 스크래퍼 폴백 트리거와 같은 기준을 쓴다 (SCRAPER_MIN_TEXT_LEN 로 조정).
from scripts.scraper.router import MIN_TEXT_LEN
from scripts.scraper import plain_text
from scripts.analyzer import analyze
from scripts.analyzer.prompt import BENCHMARK_NOTE_MAX, BENCHMARK_SLUG_SUFFIX
from scripts.analyzer.claude_cli import call_claude_json
from scripts.analyzer.merger import merge_with_existing
from scripts.skill_builder import render_skill_md, install_skill, mirror_skill
from scripts.skill_builder.installer import find_existing_by_url, find_global_by_slug, find_mirror_by_slug
from scripts.notion_client import register_skill, check_duplicate, curate_after_register


def setup_logging(level: str = "INFO") -> None:
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%H:%M:%S",
    )


def _humanize_scrape_error(scrape_res) -> tuple[str, str]:
    """스크랩 실패 사유를 한글로 변환 + 우회 가이드."""
    err = scrape_res.error or ""
    src = scrape_res.source_type
    if "yt-dlp" in err:
        if "Sign in" in err or "login" in err.lower():
            return ("로그인 필요한 콘텐츠 — 비공개 또는 연령 제한.",
                    "공개 영상으로 다시 시도하거나 캡션/설명을 직접 텍스트로 입력")
        return ("yt-dlp 실패 — 일부 SNS는 봇 차단 강화 중.",
                "Cloudflare MCP(firecrawl)로 우회 시도 또는 다른 URL 사용")
    if "playwright" in err.lower() or "chromium" in err.lower():
        return ("브라우저 엔진 미설치 또는 실행 실패.",
                "터미널에서 `cd ~/Developer/my-company/content-lab && ./venv/bin/playwright install chromium`")
    if "empty body" in err or "빈" in err:
        return (f"{src.upper()} 페이지에서 본문을 추출하지 못했습니다.",
                "로그인 벽 또는 JS heavy 페이지일 가능성. 다른 URL 또는 모바일 버전 시도")
    if "404" in err or "private" in err.lower():
        return ("페이지가 없거나 비공개입니다.", "URL 재확인 또는 공개 페이지로 변경")
    if "timeout" in err.lower() or "TimeoutExpired" in err:
        return ("페이지 로딩 시간 초과 (45초).", "느린 사이트 또는 네트워크 이슈. 1-2분 후 재시도")
    return (f"스크랩 실패 ({src}) — {err[:200]}",
            "URL 확인 후 재시도. 지속 시 다른 출처 또는 텍스트 직접 입력")


def _min_text_len(*, is_paste: bool, media_added: int) -> int:
    """분석에 들어갈 최소 본문 길이.

    스크랩용 500 은 '렌더 실패로 껍데기만 잡힘' 방어다. 붙여넣기(사람이 고른 본문)와
    미디어 이해가 실제로 영상/슬라이드를 읽어 붙인 본문에는 그 위험이 없으므로 200 을 쓴다
    (실사고 2026-09-13: 릴스 캡션 260 + 전사 209 = 469자가 500 게이트에 걸려 분석 생략).
    미디어 단계가 돌았어도 한 글자도 못 읽었으면(media_added=0) 스크랩 기준 그대로.
    """
    if is_paste or media_added > 0:
        return plain_text.TEXT_MIN_LEN
    return MIN_TEXT_LEN


def _short_text_hint(scrape_res) -> str:
    """본문 부족의 출처별 우회 안내 — 사용자가 다음에 뭘 하면 되는지까지."""
    url = (scrape_res.url or "").lower()
    src = scrape_res.source_type
    if "chatgpt.com" in url or "chat.openai.com" in url:
        # 예전엔 "노션에 붙여넣고 그 공개 URL 로 등록" 을 권했지만, 이제 중간 단계 없이
        # 텍스트 탭에 바로 넣으면 된다.
        return "ChatGPT 공유·GPT 링크는 로그인 벽이라 본문 수집이 구조적으로 불가능합니다."
    if src == "notion":
        return ("노션이라면 [Share] → [Publish to web] 이 켜져 있는지 확인 후 재시도해 주세요. "
                "공개 상태인데 반복되면 잠시 후 다시 시도하면 대개 풀립니다.")
    if src in ("instagram", "tiktok", "twitter"):
        return "SNS는 로그인 벽이 강합니다. 캡션을 직접 텍스트로 옮겨 등록해 주세요."
    return "다른 URL(모바일 버전·원문 링크)로 시도하거나, 본문을 직접 텍스트로 옮겨 등록해 주세요."


# 위 안내들이 전부 "직접 텍스트로 옮겨 등록" 을 가리키므로, 실제 그 경로가 있다는 걸
# 사용자에게 같은 화면에서 알려준다 (예전엔 안내만 하고 입력 수단이 없었다).
PASTE_FALLBACK_HINT = "화면의 [✍️ 텍스트] 탭에 본문을 그대로 붙여넣으면 스크랩 없이 바로 스킬로 만들어집니다."


def _humanize_analyze_error(analysis) -> tuple[str, str]:
    err = (analysis.error or "").lower()
    if "모든 llm 호출 실패" in err:
        return ("AI 분석 실패 — Claude·Gemini·Gemma 모두 응답이 없습니다.",
                "터미널에서 `claude -p ok` 로그인 확인 · .env GEMINI_API_KEY · `ollama list` 순으로 점검")
    if "gemini_api_key" in err or "미설정" in err:
        return ("Gemini API 키가 .env에 없습니다.",
                "https://aistudio.google.com/apikey 에서 발급 → .env GEMINI_API_KEY")
    if "quota" in err or "429" in err or "limit" in err:
        return ("Gemini 무료 한도 (일 1500회) 초과.", "자정 (PST) 리셋. 또는 다른 API 키")
    if "404" in err or "not found" in err:
        return ("Gemini 모델을 찾을 수 없습니다.", "google-generativeai 업그레이드 (pip install -U)")
    if "permission" in err or "403" in err:
        return ("Gemini API 키 권한 없음.", "API 키 재발급 또는 결제 정보 확인")
    return (f"AI 분석 실패 — {analysis.error[:200] if analysis.error else 'unknown'}",
            "1분 후 재시도. 지속 시 .env 확인")


# LLM 이 스킬명 생성에 실패했을 때 흘러나오는 무의미 슬러그. 서로 무관한 콘텐츠가 같은 이름을
# 받아 한 스킬로 합쳐지는 사고의 근원이라 합병 후보에서 영구 제외한다.
GENERIC_SLUGS = {
    "untitled-skill", "untitled", "unnamed-skill", "unnamed",
    "unknown-skill", "unknown", "new-skill", "skill", "ai-skill", "no-title",
}


_SAME_SCHEMA = {
    "type": "object",
    "properties": {"same": {"type": "boolean"}, "reason": {"type": "string"}},
    "required": ["same", "reason"],
}


def _confirm_semantic_merge(analysis, slug: str, cand_path: Path, log) -> bool:
    """의미 dedup 후보를 LLM 으로 최종 확인 (v4.4.5).

    전수 페어 계측 결과 임베딩 점수만으로는 '실질 동일 스킬'(0.94~0.96)과
    '같은 주제·다른 스킬'(0.91~0.94)이 안 갈림 → 임계값 통과 후 LLM 으로
    같은 스킬인지 yes/no 확정. v5.3 부터 Claude 우선, 없으면 Gemma. 실패/불확실 시 보수적으로 신규 등록.
    """
    try:
        from scripts.analyzer.gemini import call_gemma_json, _extract_json
        text = cand_path.read_text(encoding="utf-8", errors="replace")
        m = re.search(r"^description:\s*(.+)$", text, re.MULTILINE)
        cand_desc = m.group(1).strip() if m else ""
        m = re.search(r"^# (.+)$", text, re.MULTILINE)
        cand_title = m.group(1).strip() if m else slug
        m = re.search(r"^category:\s*(.+)$", text, re.MULTILINE)
        cand_cat = m.group(1).strip() if m else "?"
        new_desc = (getattr(analysis, "callout", "") or getattr(analysis, "summary", "") or "")
        new_cat = getattr(analysis, "category", "") or "?"
        # 사용자 원칙 (2026-09-16 → 2026-10-05 확장): 중복·겹침·목적이 같으면 하나의 문서로 합성. 목적·결과물이 다르면 분리.
        prompt = (
            "두 AI 스킬 문서를 '한 문서로 합성해야 하는지' 판정하라.\n"
            "합성 대상 = 다루는 대상(도구·기능)이 같거나, 대상이 달라도 독자가 이루려는 목적이 같아 "
            "한 문서 안에서 방법별 절로 비교·선택하는 편이 더 유용한 관계. 합성은 둘을 재구성해 하나로 새로 쓰는 것이라 "
            "정보는 사라지지 않는다. 같은 주제·같은 목적을 다른 출처로 또 받는 경우가 흔하고, 그때는 하나로 합치는 것이 원칙이다 "
            "(사용자 지시 2026-10-05: 중복·겹침·목적이 같으면 하나의 문서로 고도화).\n"
            f"[기존] ({cand_cat}) {cand_title} — {cand_desc[:400]}\n"
            f"[신규] ({new_cat}) {analysis.skill_title_ko} — {new_desc[:400]}\n"
            "판정 기준:\n"
            "- 제목과 표현이 달라도 다루는 대상(도구·기능)과 목표가 같으면 same=true. "
            "같은 자료를 다르게 요약한 경우가 흔하므로 문구 차이는 근거가 못 된다.\n"
            "- 목적이 같으면 도구가 달라도 same=true (예: 같은 목적의 무료 모델 우회 방법 2가지, 같은 AI 비서 구축의 규모별 방법). "
            "목적·결과물이 다르면 같은 도구를 써도 same=false (예: Claude 로 웹사이트 만들기 vs Claude 로 투자 분석).\n"
            "- '포괄적 vs 특정 기능' 같은 서술 범위 차이만으로 판단하지 말고 핵심 대상이나 목적이 같은지를 봐라.\n"
            "- 괄호 안은 카테고리다. 카테고리가 같으면 합치는 쪽으로, 다르면 같은 대상이나 같은 목적이 분명할 때만 same=true.\n"
            'JSON only: {"same": true, "reason": "1줄"}'
        )
        raw = call_claude_json(prompt, schema=_SAME_SCHEMA)
        if not raw:
            raw = call_gemma_json(prompt) or ""
        if not raw:
            log.warning("의미 dedup LLM 확인 불가 (Claude·Gemma 모두 응답 없음) — 보수적으로 신규 처리")
            return False
        data = _extract_json(raw)
        same = bool(data.get("same"))
        log.info("의미 dedup LLM 확인: %s → same=%s (%s)", slug, same, str(data.get("reason", ""))[:80])
        return same
    except Exception as e:  # noqa: BLE001
        log.warning("의미 dedup LLM 확인 실패 (%s) — 보수적으로 신규 처리", e)
        return False


def _slug_is_benchmark(slug: str) -> bool:
    """`-benchmark` 또는 충돌 회피로 붙은 `-benchmark-2` 꼴."""
    return bool(re.search(re.escape(BENCHMARK_SLUG_SUFFIX) + r"(-\d+)?$", slug or ""))


def _is_benchmark_skill(p) -> bool:
    """SKILL.md 가 벤치마킹 탭 산출물인지 — frontmatter `kind: benchmark` 또는 슬러그 접미사.

    접미사도 보는 이유: 큐레이션 refresh 가 LLM 으로 frontmatter 를 다시 쓰며 kind 줄을 잃어도
    판별이 유지되게 (그 모듈은 이 작업 범위 밖이라 건드리지 않는다).
    """
    try:
        path = Path(p)
        if _slug_is_benchmark(path.parent.name):
            return True
        head = path.read_text(encoding="utf-8", errors="replace")[:1200]
        fm = head.split("\n---", 1)[0] if head.startswith("---") else ""
        return bool(re.search(r"^kind:\s*benchmark\s*$", fm, re.MULTILINE))
    except Exception:  # noqa: BLE001
        return False


def _benchmark_slug(slug: str) -> str:
    """벤치마킹 스킬은 슬러그 끝에 -benchmark — 같은 주제의 일반 스킬과 이름 공간을 나눈다."""
    slug = (slug or "").strip("-") or "untitled-skill"
    return slug if _slug_is_benchmark(slug) else slug + BENCHMARK_SLUG_SUFFIX


def collect(
    url: str = "",
    *,
    text: str = "",
    title: str = "",
    register_notion: bool = True,
    skip_duplicate: bool = False,
    note: str = "",
) -> dict:
    """전체 파이프라인. 실패 시 한글 사유 + 부분 성공 반환.

    입력은 둘 중 하나:
    - url: 스크랩 대상 링크 (기존 경로)
    - text: 붙여넣은 본문. 스크랩 단계를 건너뛰고 바로 분석으로 간다.
            url 을 같이 주면 그 URL 이 출처로 기록된다 (본문만 손으로 옮긴 경우).
    - note: v5.8 벤치마킹 — url 과 함께 "무슨 도구로 만들었나·어떻게 재현하나" 같은 설명/질문.
            있으면 분석 프롬프트에 '사용자 요청(최우선 관점)' 으로 들어가고, 결과는 `<slug>-benchmark`
            + frontmatter `kind: benchmark`. 중복 사다리는 **관점이 같은 스킬끼리만** 합병한다
            (벤치마킹 ↔ 벤치마킹, 일반 ↔ 일반). 붙여넣기(text)와는 같이 쓰지 않는다.
    """
    log = logging.getLogger("collect")
    is_paste = bool((text or "").strip())
    note = (note or "").strip()[:BENCHMARK_NOTE_MAX]
    is_benchmark = bool(note)
    if is_benchmark and (is_paste or not (url or "").strip()):
        return {
            "url": url, "stages": {}, "ok": False, "partial_ok": False,
            "error_ko": "벤치마킹은 링크(URL)와 설명을 함께 넣어야 합니다 (붙여넣은 텍스트는 지원 안 함).",
            "hint": "🔍 벤치마킹 탭에 분석할 링크와 질문을 넣어 주세요.",
        }
    summary: dict = {
        "url": url,
        "stages": {},
        "ok": False,
        "partial_ok": False,  # 일부 단계만 성공
    }
    if is_benchmark:
        summary["input_kind"] = "benchmark"
        summary["benchmark"] = True

    # ── 1. 스크랩 (붙여넣기 입력이면 생략) ─────────────────────────
    if is_paste:
        scrape_res = plain_text.scrape(text, title=title, origin_url=url)
        url = scrape_res.url  # paste://<hash> 또는 사용자가 준 원본 URL
        source_type = scrape_res.source_type
        summary["url"] = url
        summary["input_kind"] = "paste"
        log.info("[1/5] 텍스트 직접 입력 %d자 — 스크랩 생략", len(scrape_res.text))
        summary["stages"]["scrape"] = {
            "stage": "텍스트 입력",
            "ok": bool(scrape_res.text.strip()),
            "source_type": source_type,
            "title": scrape_res.title,
            "text_length": len(scrape_res.text),
            "skipped_scrape": True,
        }
    else:
        source_type = detect_source(url)
        log.info("[1/5] 스크랩 시작 type=%s", source_type)
        summary["stages"]["scrape"] = {"stage": "스크래핑", "ok": None}
        try:
            scrape_res = scrape(url)
        except Exception as e:  # noqa: BLE001
            log.exception("스크랩 예외")
            summary["stages"]["scrape"] = {
                "stage": "스크래핑", "ok": False,
                "error_ko": f"스크래핑 단계에서 예기치 못한 오류: {e}",
                "hint": "logs/launchd_stderr.log 확인",
            }
            summary["error_ko"] = summary["stages"]["scrape"]["error_ko"]
            summary["hint"] = summary["stages"]["scrape"]["hint"]
            return summary

    # 의도적 사전 차단 (IG 로그인 벽 등) — 실패가 아닌 'skipped' 로 깔끔 종료.
    if getattr(scrape_res, "skip_reason", None):
        summary["stages"]["scrape"] = {
            "stage": "스크래핑",
            "ok": True,
            "source_type": scrape_res.source_type,
            "skipped": True,
            "skip_reason": scrape_res.skip_reason,
        }
        summary["ok"] = True
        summary["skipped"] = True
        summary["skip_kind"] = "blocked"  # UI 배지 구분 — '이미 등록됨' 아님
        summary["message_ko"] = (
            (scrape_res.skip_message_ko or "사전 차단된 URL 입니다.") + " " + PASTE_FALLBACK_HINT
        )
        summary["hint"] = PASTE_FALLBACK_HINT
        return summary

    # ── 1.5 미디어 이해 (릴스·피드 슬라이드·자막 없는 유튜브) ────────
    # 캡션/설명문만으로 스킬이 만들어지던 문제의 해법. 길이 게이트 **앞**에서 돌아야
    # 영상 내용이 더해진 본문으로 500자 판정을 받는다. 실패는 항목별로 격리되고 예외를 내지 않는다.
    media_added = 0
    if not is_paste and scrape_res.ok and (scrape_res.meta or {}).get("media"):
        from scripts.analyzer import media_understand
        n_media = len(scrape_res.meta["media"])
        log.info("[1.5/5] 미디어 이해 시작 — %d건", n_media)
        mres = media_understand.enrich(scrape_res)
        failed = [i for i in mres["items"] if not i["ok"]]
        media_added = int(mres.get("added_chars") or 0)
        summary["stages"]["media"] = {
            "stage": "미디어 이해",
            "ok": mres["ok"],
            "items": len(mres["items"]),
            "added_chars": mres["added_chars"],
            "cached": sum(1 for i in mres["items"] if i.get("cached")),
            "errors": [i["error"] for i in failed][:3],
        }
        log.info("[1.5/5] 미디어 이해 완료 — +%d자, 실패 %d/%d", mres["added_chars"], len(failed), n_media)

    # ── 1.6 첨부 따라가기 (본문에 걸린 드라이브 파일·PDF) ────────
    # '본문은 소개, 알맹이는 첨부' 인 글이 껍데기 스킬이 되던 문제. 실패는 항목별 격리, 예외 없음.
    if not is_paste and scrape_res.ok and (scrape_res.text or "").strip():
        from scripts.scraper import attachments
        ares = attachments.enrich(scrape_res)
        if ares["items"]:
            summary["stages"]["attachments"] = {
                "stage": "첨부 자료",
                "ok": any(i["ok"] for i in ares["items"]),
                "items": len(ares["items"]),
                "added_chars": ares["added_chars"],
                "errors": [i["error"] for i in ares["items"] if not i["ok"]][:3],
            }
            log.info("[1.6/5] 첨부 %d건 — +%d자", len(ares["items"]), ares["added_chars"])

    text_len = len(scrape_res.text or "")
    # 붙여넣기 경로는 위에서 이미 stage 를 채웠다 — 덮어쓰면 '텍스트 입력' 라벨이 날아간다.
    if not is_paste:
        summary["stages"]["scrape"] = {
            "stage": "스크래핑",
            "ok": scrape_res.ok and bool(scrape_res.text.strip()),
            "source_type": scrape_res.source_type,
            "title": scrape_res.title,
            "text_length": text_len,
        }
    if not summary["stages"]["scrape"]["ok"]:
        if is_paste:
            msg_ko, hint = "붙여넣은 텍스트가 비어 있습니다.", "본문을 다시 복사해 붙여넣어 주세요."
        else:
            msg_ko, hint = _humanize_scrape_error(scrape_res)
        summary["stages"]["scrape"]["error_ko"] = msg_ko
        summary["stages"]["scrape"]["hint"] = hint
        summary["error_ko"] = msg_ko
        summary["hint"] = hint
        return summary

    # 본문이 너무 짧으면 LLM 을 부르지 않고 여기서 끝낸다.
    # 예전에는 그대로 분석에 넘겨서 Gemini 가 빈약한 입력으로 등급 C 를 내렸고, 사용자에겐
    # "가치 없는 콘텐츠" 로 표시됐다 — 실제 사유는 로그인 벽/렌더 실패인데 콘텐츠 탓으로 오인됨
    # (실사고 2026-08-13: ChatGPT 공유 링크 106자 → 등급 C). 사유를 정확히 알려주고 쿼터도 아낀다.
    # 붙여넣기는 사람이 의도적으로 넣은 본문이라 '렌더 실패로 껍데기만 잡힘' 위험이 없다.
    # 스크랩용 임계(500)보다 낮은 기준을 쓴다.
    min_len = _min_text_len(is_paste=is_paste, media_added=media_added)
    if text_len < min_len:
        summary["stages"]["scrape"]["ok"] = False
        if is_paste:
            msg_ko = (
                f"붙여넣은 텍스트가 {text_len}자입니다 (분석에 최소 {min_len}자 필요). "
                "핵심 내용이 담긴 본문 전체를 넣어 주세요."
            )
            hint = "제목·본문·예시까지 함께 넣으면 스킬 품질이 올라갑니다."
        else:
            msg_ko = (
                f"본문을 {text_len}자밖에 가져오지 못했습니다 (분석에 최소 {min_len}자 필요). "
                "로그인이 필요한 페이지이거나 JS 렌더링이 끝나기 전 화면만 잡혔을 가능성이 큽니다."
            )
            hint = f"{_short_text_hint(scrape_res)} {PASTE_FALLBACK_HINT}"
        summary["stages"]["scrape"]["error_ko"] = msg_ko
        summary["stages"]["scrape"]["hint"] = hint
        summary["error_ko"] = msg_ko
        summary["hint"] = hint
        log.warning("본문 부족 %d자 (<%d) → 분석 생략", text_len, min_len)
        return summary

    # ── 2. 분석 ────────────────────────────────────────────────────
    log.info("[2/5] AI 분석 시작 (Claude → Gemini → Gemma)")
    summary["stages"]["analyze"] = {"stage": "AI 분석", "ok": None}
    scrape_dict = scrape_res.to_dict()
    if is_benchmark:
        # 원본 meta 를 건드리지 않고 사본에만 싣는다 — build_prompt 가 이 키를 보고 벤치마킹 지시를 붙인다.
        scrape_dict = {**scrape_dict, "meta": {**(scrape_dict.get("meta") or {}), "benchmark_note": note}}
        log.info("[2/5] 벤치마킹 모드 — 사용자 요청 %d자", len(note))
    analysis = analyze(scrape_dict)
    summary["stages"]["analyze"]["ok"] = analysis.ok
    summary["stages"]["analyze"]["provider"] = getattr(analysis, "provider", "")
    summary["stages"]["analyze"]["skill_name"] = analysis.skill_name
    summary["stages"]["analyze"]["grade"] = analysis.grade
    summary["stages"]["analyze"]["category"] = analysis.category
    log.info("[2/5] AI 분석 완료 — provider=%s ok=%s grade=%s",
             getattr(analysis, "provider", "") or "-", analysis.ok, analysis.grade)

    if not analysis.ok:
        msg_ko, hint = _humanize_analyze_error(analysis)
        summary["stages"]["analyze"]["error_ko"] = msg_ko
        summary["stages"]["analyze"]["hint"] = hint
        summary["error_ko"] = msg_ko
        summary["hint"] = hint
        return summary

    if analysis.grade == "C":
        # v5.3: 등급은 활용도이지 소장 가치가 아니다 — C 도 등록한다 (사용자 원칙 2026-09-16:
        # "내가 준 스킬은 어느 정도 다 소장 가치가 있다"). 본문 부족은 위 게이트가 이미 걸렀으므로
        # 여기의 C 는 '읽었는데 따라 할 절차가 없다' 는 뜻 → 참고용 표시만 남기고 파이프라인을 계속 탄다.
        reason = (analysis.grade_reason or "").strip()
        summary["stages"]["analyze"]["note"] = "등급 C — 참고용 (활용도 낮음)" + (f": {reason}" if reason else "")
        log.info("등급 C — 참고용으로 등록 진행: %s", reason[:100])

    if is_benchmark:
        analysis.skill_name = _benchmark_slug(analysis.skill_name)
        analysis.raw["_benchmark"] = True
        summary["stages"]["analyze"]["skill_name"] = analysis.skill_name

    # ── 3. 중복 감지 → 합병 ────────────────────────────────────────
    # v5.8: 벤치마킹과 일반 스킬은 관점이 달라 서로 합병하지 않는다 (같은 URL 이라도).
    # 슬러그 단계(①②③)는 -benchmark 접미사로 이름 공간이 갈려 있고, URL(④)·의미(⑤) 단계는 이 조건으로 거른다.
    def _same_kind(p) -> bool:
        return _is_benchmark_skill(p) == is_benchmark

    def _lab_origin(p) -> bool:
        """SKILL.md 가 content-lab 산출물인지 (frontmatter origin). 수동 설치 스킬 보호용."""
        try:
            return "origin: content-lab" in p.read_text(encoding="utf-8", errors="replace")[:800]
        except Exception:  # noqa: BLE001
            return False

    def _sources_contain(p, target_url: str) -> bool:
        """기존 SKILL.md 의 sources: 에 이 URL 이 이미 있는지 (정규화 비교)."""
        try:
            from scripts.skill_builder.installer import _frontmatter_sources, normalize_url
            srcs = _frontmatter_sources(p.read_text(encoding="utf-8", errors="replace"))
            return normalize_url(target_url) in {normalize_url(u) for u in srcs}
        except Exception:  # noqa: BLE001
            return False

    def _next_free_slug(base: str) -> str:
        n = 2
        while find_global_by_slug(f"{base}-{n}") or find_mirror_by_slug(f"{base}-{n}"):
            n += 1
        return f"{base}-{n}"

    existing = find_global_by_slug(analysis.skill_name)
    if existing and not _lab_origin(existing):
        # 글로벌 ~/.claude/skills/ 의 수동 설치 스킬과 슬러그 충돌 — 합병하면 그 스킬이
        # 파괴되고 Notion 에 엉뚱한 페이지가 생김. 접미사 붙여 신규 슬러그로 회피.
        base = analysis.skill_name
        analysis.skill_name = _next_free_slug(base)
        log.warning("슬러그 충돌: %s 는 content-lab 소유 아님 → %s 로 신규 등록", base, analysis.skill_name)
        existing = None
    if not existing:
        existing = find_mirror_by_slug(analysis.skill_name)

    # 슬러그가 같다는 이유만으로 합병하면 안 된다. LLM 이 서로 다른 콘텐츠에 같은 이름을 붙이는
    # 일이 실제로 있었고 (실사고: 'untitled-skill' 하나에 주식 시장 분석 + Claude 프롬프트 60선이
    # 통째로 합쳐짐), 이 경로는 임계값·임베딩·LLM 게이트를 전부 우회했다.
    # 같은 URL 재수집이면 내용 확인이 불필요하니 그대로 통과시키고, 그 외에는 의미 게이트를 태운다.
    if existing and not _sources_contain(existing, url):
        base = analysis.skill_name
        if base in GENERIC_SLUGS:
            # LLM 이 이름 짓기에 실패했을 때 나오는 무의미 슬러그 — 서로 무관한 콘텐츠가
            # 여기로 전부 빨려 들어간다. 절대 합병 후보로 쓰지 않는다.
            analysis.skill_name = _next_free_slug(base)
            log.warning("범용 슬러그(%s) 합병 차단 → %s 로 신규 등록", base, analysis.skill_name)
            existing = None
        elif not _confirm_semantic_merge(analysis, base, existing, log):
            analysis.skill_name = _next_free_slug(base)
            log.warning("슬러그는 같으나 내용 불일치(%s) → %s 로 신규 등록", base, analysis.skill_name)
            existing = None

    if existing and not _same_kind(existing):
        # 일반 스킬 슬러그가 우연히 -benchmark 로 끝나거나 그 반대 — 관점이 다르면 합병 금지.
        base = analysis.skill_name
        analysis.skill_name = _next_free_slug(base)
        log.warning("관점 불일치(벤치마킹↔일반) 슬러그 %s → %s 로 신규 등록", base, analysis.skill_name)
        existing = None

    if not existing:
        existing = find_existing_by_url(url, accept=_same_kind)
    # 위 두 단계가 모두 미스면 — 의미 임베딩 dedup 시도. 후보가 있으면 그 슬러그의
    # 기존 SKILL.md 경로를 existing 으로 채택.
    semantic_hit: str | None = None
    if not existing:
        try:
            from scripts.analyzer.dedup_finder import find_semantic_candidates
            candidates = find_semantic_candidates(analysis, exclude_slug=analysis.skill_name)
            # 범용 슬러그 스킬은 내용이 뒤섞여 있어 임베딩이 아무 주제에나 가깝게 나온다 —
            # 후보에서 배제하지 않으면 dedup 이 여기로 계속 빨려 들어간다.
            candidates = [c for c in candidates if c.slug not in GENERIC_SLUGS]
            # 벤치마킹 ↔ 일반 교차 합병 금지 (슬러그 접미사로 빠르게, 아래 경로 확인에서 한 번 더)
            candidates = [c for c in candidates
                          if _slug_is_benchmark(c.slug) == is_benchmark]
            if candidates:
                top = candidates[0]
                gp = find_global_by_slug(top.slug)
                if gp and not _lab_origin(gp):
                    gp = None  # 남의 스킬로는 합병 금지 — mirror 쪽만 후보
                cand_path = gp or find_mirror_by_slug(top.slug)
                if cand_path and not _same_kind(cand_path):
                    cand_path = None
                if cand_path and _confirm_semantic_merge(analysis, top.slug, cand_path, log):
                    existing = cand_path
                    semantic_hit = top.slug
                    log.info("의미 dedup 매칭: %s (score=%.3f)", top.slug, top.score)
        except Exception as e:  # noqa: BLE001
            log.warning("의미 dedup 스킵 (%s) — 신규로 진행", e)
    if existing:
        if skip_duplicate:
            summary["stages"]["merge"] = {
                "stage": "중복 처리", "ok": True,
                "action": "스킵 (사용자 옵션)",
                "existing": str(existing),
            }
            summary["ok"] = True
            summary["skipped"] = True
            summary["skip_kind"] = "duplicate"
            summary["message_ko"] = "이미 등록된 스킬 — 스킵 옵션으로 합병 안 함"
            return summary
        try:
            analysis = merge_with_existing(existing, analysis, url, scrape_res.source_type)
            if is_benchmark:
                analysis.raw["_benchmark"] = True   # merger 는 raw 를 새로 만든다 — 표시를 다시 싣는다
            summary["stages"]["merge"] = {
                "stage": "중복 합병", "ok": True,
                "existing": str(existing),
                "source_count": len(analysis.raw.get("_merged_source_urls", [])),
                "match_kind": "semantic" if semantic_hit else "exact",
                "semantic_hit": semantic_hit,
            }
        except Exception as e:  # noqa: BLE001
            log.warning("합병 실패, 신규로 진행: %s", e)
            summary["stages"]["merge"] = {
                "stage": "중복 합병", "ok": False,
                "error_ko": f"합병 실패 — 신규 스킬로 저장: {e}",
                "hint": "기존 SKILL.md 형식이 손상되었을 수 있음",
            }
    else:
        summary["stages"]["merge"] = {"stage": "중복 처리", "ok": True, "action": "신규"}

    # ── 4. SKILL.md 생성 + 설치 ───────────────────────────────────
    try:
        skill_md = render_skill_md(analysis, url, scrape_res.source_type)
        mirror_existed = find_mirror_by_slug(analysis.skill_name) is not None
        global_path, was_new = install_skill(analysis, skill_md)
        mirror_path = mirror_skill(analysis, skill_md)
        if global_path is None:  # 전역 설치 정책 밖 — 신규 여부는 라이브러리 원본 기준
            was_new = not mirror_existed
        summary["stages"]["install"] = {
            "stage": "스킬 파일 저장", "ok": True,
            "global": str(global_path) if global_path else None,  # 전역 설치 정책 밖이면 None
            "mirror": str(mirror_path),
            "new": was_new,
        }
        # 임베딩 캐시 갱신 — 다음 번 신규 스킬 dedup 후보가 되게.
        try:
            from scripts.analyzer.dedup_finder import _component_text
            from scripts.analyzer import embedder as _embedder
            from scripts import config_store as _cfg
            # dedup_finder 의 쿼리 벡터와 반드시 같은 컴포넌트 기준 — 하드코딩 금지
            # (기준이 어긋나면 코사인 점수가 비대칭이 돼 dedup 판정 신뢰도 붕괴).
            components = _cfg.get("dedup.components", ["callout", "ai_tools", "category"])
            text_for_embed = _component_text(analysis, components)
            if text_for_embed:
                _embedder.get_or_embed(analysis.skill_name, text_for_embed)
        except Exception as e:  # noqa: BLE001
            log.warning("임베딩 캐시 갱신 실패: %s", e)
    except Exception as e:  # noqa: BLE001
        log.exception("SKILL.md 저장 실패")
        summary["stages"]["install"] = {
            "stage": "스킬 파일 저장", "ok": False,
            "error_ko": f"파일 저장 실패: {e}",
            "hint": "디스크 권한 또는 경로 문제. ~/.claude/skills/ 확인",
        }
        summary["error_ko"] = summary["stages"]["install"]["error_ko"]
        summary["hint"] = summary["stages"]["install"]["hint"]
        return summary

    # ── 5. Notion 등록 (실패해도 부분 성공으로 진행) ─────────────────
    if register_notion:
        # 새 URL 만으로 조회하면 합병(특히 의미 dedup) 시 기존 페이지를 못 찾아
        # 같은 스킬의 Notion 페이지가 합병마다 하나씩 늘어남 (실사고: 6개 스킬 × 2~6페이지).
        # 누적된 모든 출처 URL 로 조회 + 합병 케이스는 제목 완전 일치 2차 안전망.
        dup_urls = list(analysis.raw.get("_merged_source_urls") or []) + [url]
        existing_page = None
        for u in dup_urls:
            existing_page = check_duplicate(u)
            if existing_page:
                break
        if not existing_page and analysis.raw.get("_is_merged"):
            try:
                from scripts.notion_client.register import find_by_title
                existing_page = find_by_title(analysis.skill_title_ko)
            except Exception as e:  # noqa: BLE001
                log.warning("제목 기반 중복 체크 스킵: %s", e)
        notion_res = register_skill(
            analysis, url, scrape_res.source_type, skill_md,
            existing_page_id=existing_page,
        )
        if notion_res.get("ok"):
            summary["stages"]["notion"] = {
                "stage": "Notion 등록", "ok": True,
                "page_id": notion_res["page_id"],
                "action": notion_res.get("action", ""),
            }
            page_id = notion_res["page_id"]
            clean = page_id.replace("-", "")
            summary["notion_web_url"] = f"https://www.notion.so/{clean}"

            # 자동 큐레이션: 관련 스킬 relation 연결
            try:
                curated = curate_after_register(page_id, analysis)
                if curated.get("related_linked"):
                    summary["stages"]["curate"] = {
                        "stage": "관련 스킬 연결", "ok": True,
                        "linked": curated["related_linked"],
                    }
            except Exception as e:  # noqa: BLE001
                log.warning("자동 큐레이션 실패: %s", e)
        else:
            summary["stages"]["notion"] = {
                "stage": "Notion 등록", "ok": False,
                "error_ko": notion_res.get("error_ko", "알 수 없는 오류"),
                "code": notion_res.get("code", ""),
                "hint": notion_res.get("hint", ""),
            }
    else:
        summary["stages"]["notion"] = {"stage": "Notion 등록", "ok": True, "action": "건너뜀 (옵션)"}

    # ── 최종 판정 ───────────────────────────────────────────────────
    notion_ok = summary["stages"]["notion"]["ok"]
    if notion_ok:
        summary["ok"] = True
        summary["message_ko"] = (
            f"✅ 완료 — {analysis.skill_name} ({analysis.grade}/{analysis.category})"
            + (" 🔀 합병됨" if analysis.raw.get("_is_merged") else "")
        )
    else:
        # 부분 성공 — SKILL.md는 저장됐지만 Notion만 실패
        summary["ok"] = True  # 사용자가 결과 확인하려면 ok:True 줘야 UI가 정상 표시
        summary["partial_ok"] = True
        summary["message_ko"] = (
            f"⚠️ 부분 성공 — 로컬 스킬은 저장됨 ({analysis.skill_name}). "
            f"Notion만 실패: {summary['stages']['notion'].get('error_ko','')}"
        )
        summary["error_ko"] = summary["stages"]["notion"].get("error_ko", "")
        summary["hint"] = summary["stages"]["notion"].get("hint", "")

    summary["skill"] = {
        "name": analysis.skill_name,
        "title": analysis.skill_title_ko,
        "grade": analysis.grade,
        "category": analysis.category,
        "merged": bool(analysis.raw.get("_is_merged")),
        "source_count": len(analysis.raw.get("_merged_source_urls") or [url]),
        "benchmark": is_benchmark,
    }
    # 스킬 라이브러리 — mirror 에 저장된 순간부터 게시판/검색/MCP 에 잡힌다.
    summary["post_url"] = f"/skill/{analysis.skill_name}"          # 사람이 읽는 게시글
    summary["catalog_url"] = f"/catalog#{analysis.skill_name}"     # 구버전 링크 호환

    # Hub 상단 카테고리별 목록 자동 동기화 (best-effort, 실패해도 잡은 성공 처리)
    if register_notion and notion_ok:
        try:
            from scripts import sync_hub
            hub_res = sync_hub.sync(limit_per_column=20, dry_run=False)
            summary["stages"]["hub_sync"] = {
                "stage": "Hub 카테고리 갱신", "ok": bool(hub_res.get("ok")),
                "total_rows": hub_res.get("total_rows"),
            }
        except Exception as e:  # noqa: BLE001
            log.warning("Hub 동기화 실패 (등록 자체는 성공): %s", e)
            summary["stages"]["hub_sync"] = {"stage": "Hub 카테고리 갱신", "ok": False, "error": str(e)}

    return summary


def _check_benchmark_args(parser: argparse.ArgumentParser, args: argparse.Namespace) -> None:
    """--benchmark/--note 조합 검증 — 실패면 parser.error (SystemExit 2)."""
    note = (args.note or "").strip()
    if args.benchmark and not note:
        parser.error("--benchmark 에는 --note \"설명/질문\" 이 필요합니다")
    if note:
        if not args.url:
            parser.error("벤치마킹(--note)에는 URL 이 필요합니다")
        if args.text or args.text_file:
            parser.error("벤치마킹(--note)은 --text/--text-file 과 같이 쓸 수 없습니다")
        if len(note) > BENCHMARK_NOTE_MAX:
            parser.error(f"--note 는 최대 {BENCHMARK_NOTE_MAX}자입니다 ({len(note)}자)")
        if not re.match(r"^https?://\S+$", args.url.strip()):
            parser.error("벤치마킹 URL 은 http(s) 링크여야 합니다")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="콘텐츠랩 — URL 또는 붙여넣은 텍스트 → 스킬 자산화 (자동 합병)")
    parser.add_argument("url", nargs="?", default="",
                        help="수집할 URL. --text/--text-file 과 함께 주면 '출처 URL' 로만 기록된다.")
    parser.add_argument("--text", default="", help="본문을 직접 전달 (스크랩 생략). '-' 이면 stdin")
    parser.add_argument("--text-file", default="", help="본문이 담긴 파일 경로 (스크랩 생략)")
    parser.add_argument("--title", default="", help="텍스트 입력 시 제목 지정 (없으면 본문에서 추출)")
    notion_grp = parser.add_mutually_exclusive_group()
    notion_grp.add_argument("--notion", action="store_true", help="Notion 등록 강제 (config 무관)")
    notion_grp.add_argument("--no-notion", action="store_true", help="Notion 등록 생략 (config 무관)")
    parser.add_argument("--benchmark", action="store_true",
                        help="벤치마킹 모드 — URL 의 결과물을 어떤 도구·기법으로 만들었는지 분석해 재현 스킬로 (--note 필수)")
    parser.add_argument("--note", default="",
                        help=f"벤치마킹 설명/질문 (최대 {BENCHMARK_NOTE_MAX}자). 주면 --benchmark 로 간주")
    parser.add_argument("--skip-duplicate", action="store_true")
    parser.add_argument("--log-level", default=os.getenv("LOG_LEVEL", "INFO"))
    args = parser.parse_args(argv)
    _check_benchmark_args(parser, args)

    setup_logging(args.log_level)
    # v4.5: 기본값은 config.json notion.register_on_collect (기본 False — SKILL.md 가 유일한 원본)
    if args.notion:
        register_notion = True
    elif args.no_notion:
        register_notion = False
    else:
        try:
            from scripts import config_store
            register_notion = bool(config_store.get("notion.register_on_collect", False))
        except Exception:  # noqa: BLE001
            register_notion = False
    text = args.text
    if args.text_file:
        text = Path(args.text_file).read_text(encoding="utf-8", errors="replace")
    elif text == "-":
        text = sys.stdin.read()
    if not text and not args.url:
        parser.error("url 또는 --text/--text-file 중 하나는 필요합니다")

    result = collect(
        args.url,
        text=text,
        title=args.title,
        register_notion=register_notion,
        skip_duplicate=args.skip_duplicate,
        note=args.note,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
