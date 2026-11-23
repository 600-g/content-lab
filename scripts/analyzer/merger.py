"""기존 SKILL.md + 신규 분석 결과 → Gemini로 합병해 더 풍부한 단일 스킬 생성.

스펙: 단순 덮어쓰기 X. 자산화 = 누적 정제.
- 출처 URL은 누적 (리스트)
- 본문 풍부화 (중복 문장은 제거, 누락된 통찰 보강)
- 등급/카테고리 재평가
- collected_at 은 최초 등록일 유지, last_updated_at 갱신
"""
from __future__ import annotations

import datetime
import logging
import os
import re
from pathlib import Path
from typing import TYPE_CHECKING

from .claude_cli import call_claude_json, MERGE_SCHEMA
from .gemini import (
    AnalysisResult, _extract_json, _validate,
    MODEL_PRIMARY, MODEL_FALLBACK, call_gemma_json,
    _quota_should_skip, _quota_increment, _is_429, _gemini_gen_config,
    _UNSUPPORTED_MODELS, _is_thinking_config_reject,
)
from .prompt import CATEGORIES, CATEGORY_GUIDE, GRADES, TARGETS

MIN_MERGED_BODY = 1000  # 합병 결과 본문 최소 길이 — 미달 시 Gemma 보강 1회

if TYPE_CHECKING:
    pass

logger = logging.getLogger(__name__)


def _parse_existing_skill_md(path: Path) -> dict:
    """기존 SKILL.md 파일에서 본문 + 메타 추출."""
    text = path.read_text(encoding="utf-8")
    # 프론트매터 추출
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.DOTALL)
    fm_text = m.group(1) if m else ""
    body = m.group(2).strip() if m else text

    meta: dict = {}
    for line in fm_text.splitlines():
        line = line.strip()
        if line.startswith("name:"):
            meta["name"] = line.split(":", 1)[1].strip()
        elif line.startswith("description:"):
            meta["description"] = line.split(":", 1)[1].strip()
        elif line.startswith("- ") and "source_url" in fm_text:
            pass
    # source_urls 다중 추출 — v2.4 md_generator 는 `sources:` 로 씀 (v1은 source_url/source_urls).
    # 세 키 모두 매칭. 캡처 텍스트에서 http 로 시작하는 라인만 URL 로 채택.
    urls_m = re.search(
        r"^(?:sources|source_urls?):\s*(.+?)(?=\n\w|\n---|\Z)",  # \Z — MULTILINE 의 $ 는 첫 줄 끝에 걸려 첫 URL 만 읽었다
        fm_text,
        re.DOTALL | re.MULTILINE,
    )
    urls: list[str] = []
    if urls_m:
        raw = urls_m.group(1)
        for ln in raw.splitlines():
            s = ln.strip().lstrip("-").strip().strip('"').strip("'")
            if s.startswith("http"):
                urls.append(s)
        if not urls:
            s = raw.strip().strip('"').strip("'")
            if s.startswith("http"):
                urls.append(s)
    meta["source_urls"] = urls

    cat_m = re.search(r'category:\s*"?([^"\n]+)"?', fm_text)
    if cat_m:
        meta["category"] = cat_m.group(1).strip()
    grade_m = re.search(r'grade:\s*"?([SABC])"?', fm_text)
    if grade_m:
        meta["grade"] = grade_m.group(1)
    collected_m = re.search(r'collected_at:\s*"?(\d{4}-\d{2}-\d{2})"?', fm_text)
    if collected_m:
        meta["collected_at"] = collected_m.group(1)
    created_m = re.search(r'^created:\s*"?(\d{4}-\d{2}-\d{2})"?', fm_text, re.M)
    if created_m:
        meta["created"] = created_m.group(1)   # v5.6 — 합병 결과가 등록일을 잃지 않게 (md_generator 가 _created 로 받는다)

    meta["body"] = body
    return meta


MERGE_BODY_CAP_CLAUDE = 20000   # Claude 는 긴 컨텍스트 — 합병의 목적이 "둘 다 보존" 이라 원문을 통째로
MERGE_BODY_CAP_LOCAL = 4000     # Gemini/Gemma 컨텍스트 절약 (기존 8000 자는 24k+ 토큰)


def _merge_prompt(existing: dict, new_result: AnalysisResult, new_body_full: str, cap: int) -> str:
    """v2.3 합병 prompt — body_md 단일 필드, 새 헤딩 강제, 1500자 이상. cap 은 프로바이더별 본문 상한."""
    return f"""너는 두근컴퍼니의 AI 스킬 큐레이터다.

같은 주제·같은 목적의 기존 스킬과 신규 분석이 들어왔다. **두 출처의 모든 핵심 정보를 보존**하면서, 처음부터 한 사람이
한 문서로 설계해 쓴 것처럼 **새로 합성한** 단일 스킬을 만들어라. 이어붙이기가 아니라 재구성이다.

[기존 스킬 — {existing.get('collected_at','?')} 수집]
- 슬러그: {existing.get('name','?')}
- 카테고리: {existing.get('category','?')}
- 등급: {existing.get('grade','?')}
- 본문:
{existing.get('body','')[:cap]}

[신규 분석 — 오늘 추가]
- 슬러그(제안): {new_result.skill_name}
- 카테고리(제안): {new_result.category}
- 등급(제안): {new_result.grade}
- callout: {new_result.callout or new_result.tldr}
- 본문:
{new_body_full[:cap]}

[🚨 최우선 규칙]
1. **코드/프롬프트/명령어 절대 요약 금지** — 둘 중 하나에 있던 것은 합병 본문에도 반드시 보존
2. **본문 body_md 최소 1500자** — 추상 요약 가득한 짧은 결과는 실패로 간주
3. **빈 출처 없음** — 두 출처를 다 흡수했을 때 자연스러운 분량이 나와야 함

[합병 규칙]
0. **합성이지 이어붙이기가 아니다** — "여기에 더해", "또 다른 출처에서는", "합병", "기존 스킬/신규" 같은 흔적 금지.
   겹치는 설명·단계는 하나로 합치고, 방법이 여러 개면 따라하기 맨 앞에 "어떤 방법을 언제 쓰나" 선택 표를 두고 ### 로 나눈다.
   흩어진 주의사항은 한곳에, 서로 모순되면 버전·날짜를 밝혀 정리. 원문에 없는 사실·URL·가격은 지어내지 않는다.
1. 중복 문장 제거, 누락된 통찰 통합.
2. 등급은 더 정확한 것 택. 카테고리는 두 제안 중 고르지 말고 합친 결과물을 아래 기준으로 다시 고른다:
{CATEGORY_GUIDE}
3. 슬러그는 **기존 그대로** 유지.
4. body_md 구조 — 새 v2.3 헤딩만 사용:
   ## 이게 뭔가요?  /  ## 따라하기  /  ## 활용 예시  /  ## 💡 아이디어 (선택)  /  ## 주의사항 (선택)
5. 옛 헤딩 금지: "두근컴퍼니 적용", "두근 환경", "핵심 패턴", "적용 단계", "How it works", "Steps".
6. callout 별도 필드 (1~2문장, body_md 안에 또 박지 말 것).
7. 출처는 body_md 안에 박지 말 것 (md_generator 가 자동 추가).

[응답 — JSON only, 코드블록 펜스 없이]
{{
  "skill_name": "{existing.get('name', new_result.skill_name)}",
  "skill_title_ko": "8-15자 동사형 한국어 제목 (이모지 X)",
  "callout": "이 스킬이 뭔지 1~2문장. 핵심 키워드 **굵게**",
  "category": "프롬프트/자동화/콘텐츠/디자인/개발/업무/기타 중 1",
  "grade": "S/A/B/C",
  "grade_reason": "재평가 사유 1줄",
  "targets": ["적용대상"],
  "summary": "통합된 2-3줄 요약",
  "when_to_use": "통합된 트리거 조건",
  "memo": "통합된 적용 메모",
  "ai_tools": ["통합된 도구 14종 중 일치"],
  "tags": ["통합된 태그 5개 이내"],
  "difficulty": "초급/중급/고급",
  "body_md": "## 이게 뭔가요?\\n... (1500자 이상, 코드/프롬프트 전문 보존, 위 v2.3 헤딩만)"
}}
"""


def _gemini_merge(prompt: str) -> tuple[str, str, str]:
    """Gemini 1-2단계. 반환 (raw_text, provider, 실패 사유). SDK/키 없음은 사유만 남기고 다음 단계로."""
    try:
        import google.generativeai as genai
    except ImportError:
        return "", "", "google-generativeai 미설치"
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return "", "", "GEMINI_API_KEY 없음"
    genai.configure(api_key=api_key)
    last_err = ""
    for model_name in (MODEL_PRIMARY, MODEL_FALLBACK):
        if _quota_should_skip(model_name):
            logger.info("Gemini merge %s quota 임계 — 스킵", model_name)
            last_err = last_err or f"{model_name}: quota 임계"
            continue
        if model_name in _UNSUPPORTED_MODELS:
            logger.info("Gemini merge %s — SDK 비호환으로 세션 내 비활성 상태", model_name)
            continue
        try:
            model = genai.GenerativeModel(model_name, generation_config=_gemini_gen_config())
            resp = model.generate_content(prompt)
            raw_text = resp.text or ""
            _quota_increment(model_name)
            if raw_text:
                return raw_text, model_name, ""
            last_err = f"{model_name}: 빈 응답"
        except Exception as e:  # noqa: BLE001
            logger.warning("Gemini merge %s 실패: %s", model_name, e)
            last_err = f"{model_name}: {e}"
            if _is_429(e):
                _quota_increment(model_name, hit_429=True)
            elif _is_thinking_config_reject(e):
                _UNSUPPORTED_MODELS.add(model_name)
                logger.warning("%s thinking_config 미지원 — 세션 내 비활성", model_name)
    return "", "", last_err or "사용 가능 모델 없음"


def merge_with_existing(
    existing_path: Path,
    new_result: AnalysisResult,
    new_source_url: str,
    new_source_type: str,
) -> AnalysisResult:
    """기존 SKILL.md + 신규 분석을 LLM 으로 합병 — v5.2: Claude(구독) → Gemini → Gemma.

    합병 결과가 곧 최종본이라 analyze() 와 같은 순서를 지킨다 (여기만 Gemma 면 품질이 다시 떨어진다).
    실패 시 신규 결과 그대로 반환 (덮어쓰기 효과). 결과 .provider 에 어느 LLM 이 합병했는지 남긴다.
    """
    existing = _parse_existing_skill_md(existing_path)

    # 출처 URL 누적 — 정규화 비교 (fbclid/utm 만 다른 같은 URL 이 중복 누적되지 않게)
    from scripts.skill_builder.installer import normalize_url
    existing_urls = existing.get("source_urls") or []
    seen_norm = {normalize_url(u) for u in existing_urls}
    if normalize_url(new_source_url) not in seen_norm:
        merged_urls = existing_urls + [new_source_url]
    else:
        merged_urls = existing_urls

    # 합병 prompt 는 프로바이더별 본문 cap 이 다르다 — Claude 는 통째로, Gemini/Gemma 는 4000자
    new_body_full = (new_result.raw.get("body_md") or new_result.body_content or "")
    prompt = _merge_prompt(existing, new_result, new_body_full, MERGE_BODY_CAP_CLAUDE)

    last_err: Exception | None = None
    raw_text: str = ""
    provider: str = ""

    # 0단계: Claude 구독 — 성공하면 Gemini 쿼터를 안 쓴다
    claude_text = call_claude_json(prompt, schema=MERGE_SCHEMA)
    if claude_text:
        raw_text, provider = claude_text, "claude"

    # 1-2단계: Gemini cloud — quota 임계 도달 모델은 스킵, 429 시 카운터 마킹. 본문 cap 4000 으로 재구성
    if not raw_text:
        prompt = _merge_prompt(existing, new_result, new_body_full, MERGE_BODY_CAP_LOCAL)
        raw_text, provider, gem_err = _gemini_merge(prompt)
        if gem_err:
            last_err = RuntimeError(gem_err)

    # 3단계: Gemma 4 로컬 폴백
    if not raw_text:
        logger.info("Claude·Gemini merge 사용 불가 → Gemma 4 로컬")
        raw_text = call_gemma_json(prompt) or ""
        provider = "gemma" if raw_text else ""

    if raw_text:
        try:
            data = _extract_json(raw_text)
            # 기존 슬러그 강제
            data["skill_name"] = existing.get("name", new_result.skill_name)
            data = _validate(data)

            # 합병 본문이 너무 짧으면 Gemma 보강 재요청 1회 — body_md 우선, fallback 으로 body_content
            # len=0(빈 응답)도 포함 — opt-in 트리거가 못 잡으면 본문이 완전히 비어버림
            cur_body = (data.get("body_md") or data.get("body_content") or "").strip()
            if len(cur_body) < MIN_MERGED_BODY:
                logger.info("합병 본문 %d자 — 보강 재요청 (%s)", len(cur_body), provider)
                boost_prompt = (
                    prompt
                    + "\n\n[직전 합병 본문이 너무 짧음 — 두 출처의 누락된 통찰을 모두 살려 "
                    f"최소 {MIN_MERGED_BODY + 500}자 이상 풍부하게 다시 작성. "
                    "코드/명령어/링크는 보존. JSON 만 출력]\n"
                    + "\n[직전 본문]\n" + cur_body[:3000]
                )
                boost_text = ""
                if provider == "claude":
                    boost_text = call_claude_json(boost_prompt, schema=MERGE_SCHEMA) or ""
                if not boost_text:
                    boost_text = call_gemma_json(
                        boost_prompt, num_predict=8192, temperature=0.4
                    ) or ""
                if boost_text:
                    try:
                        data3 = _extract_json(boost_text)
                        data3["skill_name"] = data["skill_name"]
                        data3 = _validate(data3)
                        new_body = (data3.get("body_md") or data3.get("body_content") or "").strip()
                        if len(new_body) > max(len(cur_body) + 200, 800):
                            # 본문만 교체. 메타(카테고리/등급/슬러그)는 1차 합병 유지
                            data["body_md"] = new_body
                            data["body_content"] = new_body
                            logger.info("합병 보강 채택: %d자 → %d자", len(cur_body), len(new_body))
                    except Exception as e:  # noqa: BLE001
                        logger.warning("합병 보강 응답 파싱 실패 — 원본 유지: %s", e)

            merged = AnalysisResult(
                skill_name=data["skill_name"],
                skill_title_ko=data["skill_title_ko"],
                category=data["category"],
                grade=data["grade"],
                grade_reason=data["grade_reason"],
                targets=data["targets"],
                summary=data["summary"],
                when_to_use=data["when_to_use"],
                memo=data["memo"],
                ai_tools=data.get("ai_tools", []),
                tags=data.get("tags", []),
                difficulty=data.get("difficulty", "중급"),
                body_md=data.get("body_md", ""),
                body_content=data["body_content"],
                raw=data,
                provider=provider,
            )
            # merged 결과에 누적된 source_urls 정보를 raw로 전달
            merged.raw["_merged_source_urls"] = merged_urls
            merged.raw["_merged_collected_at"] = existing.get("collected_at") or datetime.date.today().isoformat()
            merged.raw["_is_merged"] = True
            if existing.get("created"):
                merged.raw["_created"] = existing["created"]
            try:  # 원본 목록 이어가기 — 기존 문서의 원본들 + 이번에 들어온 신규 1건
                from scripts.skill_builder.originals import originals_of, make_entry, merge_lists
                merged.raw["_originals"] = merge_lists(
                    originals_of(Path(existing_path)),
                    [make_entry(new_result.skill_name, new_result.skill_title_ko,
                                list(new_result.raw.get("_source_urls") or []) or [new_source_url])])
            except Exception as e:  # noqa: BLE001
                logger.warning("원본 목록 계산 실패 (합병 자체는 진행): %s", e)
            logger.info("스킬 합병 완료: %s (출처 %d→%d, provider=%s)", merged.skill_name, len(existing_urls), len(merged_urls), provider)
            return merged
        except Exception as e:  # noqa: BLE001
            logger.warning("합병 JSON 파싱 실패: %s", e)
            last_err = e

    logger.warning("합병 실패 (모든 LLM 시도 끝), 신규 결과 사용: %s", last_err)
    return new_result
