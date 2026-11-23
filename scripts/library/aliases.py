"""검색 별칭 사전 — 한글 표기·줄임말·영문을 하나의 정규 토큰으로 묶는다.

왜: 카탈로그에서 "클로드 한도" 를 치면 본문에 "Claude Code 한도" 가 있어도 안 떴다 (부분문자열
매칭). 서버 BM25 도 "클로드" 와 "claude" 를 다른 토큰으로 봤다. 색인과 질의 양쪽에서 같은 표를
써서 변형이 어느 쪽에 있어도 만난다.

- 키 = 정규 토큰(영문 소문자). 값 = 그 토큰으로 접히는 표기들 (대소문자 무시).
- 한 표기가 두 토큰으로 펼쳐질 수 있다 (예: 클코 → claude + code) — 값에 공백으로 적는다.
- 카탈로그 JS 는 같은 표를 `alias_json()` 으로 받아 쓴다 (단일 진실 — JS 에 베끼지 않는다).
- 고유명사·도구명·흔한 기술 용어만. 일반 명사(개발, 방법 …)는 넣지 않는다 — 과매칭.
"""
from __future__ import annotations

import json
import re

ALIAS_GROUPS: dict[str, tuple[str, ...]] = {
    # AI 모델 · 회사
    "claude": ("클로드", "끌로드", "클로디", "anthropic", "앤트로픽", "앤스로픽"),
    "chatgpt": ("gpt", "지피티", "챗지피티", "쳇지피티", "챗gpt", "openai", "오픈ai", "오픈에이아이"),
    "gemini": ("제미나이", "제미니", "재미나이", "쩨미나이", "google ai", "구글ai"),
    "gemma": ("젬마",),
    "opus": ("오퍼스",),
    "sonnet": ("소넷", "쏘넷"),
    "haiku": ("하이쿠",),
    "codex": ("코덱스",),
    "cursor": ("커서",),
    "copilot": ("코파일럿", "코파일롯"),
    "ollama": ("올라마",),
    "llama": ("라마",),
    "deepseek": ("딥시크",),
    "perplexity": ("퍼플렉시티",),
    "midjourney": ("미드저니",),
    "comfyui": ("콤피", "컴피", "콤피ui", "컴피ui", "comfy"),
    "higgsfield": ("힉스필드",),
    # Claude Code 용어
    "claude code": ("클코", "클로드코드"),
    "code": ("코드",),
    "mcp": ("엠씨피", "커넥터", "connector"),
    "skill": ("스킬",),
    "agent": ("에이전트", "에이젠트"),
    "subagent": ("서브에이전트", "sub agent", "sub-agent"),
    "hook": ("훅", "후크"),
    "plugin": ("플러그인",),
    "workflow": ("워크플로우", "워크플로", "워크플로우는"),
    "prompt": ("프롬프트", "프롬트", "프롬"),
    "token": ("토큰",),
    "context": ("컨텍스트", "콘텍스트", "맥락"),
    "limit": ("한도", "리밋", "quota", "쿼터", "rate limit"),
    "free": ("무료", "공짜", "0원"),
    "unlimited": ("무제한",),
    "cost": ("비용", "요금", "과금"),
    "automation": ("자동화", "자동"),
    "terminal": ("터미널",),
    "cli": ("씨엘아이",),
    "api": ("에이피아이",),
    # 플랫폼 · 서비스
    "notion": ("노션",),
    "youtube": ("유튜브", "유투브", "youtube shorts"),
    "shorts": ("쇼츠",),
    "reels": ("릴스",),
    "instagram": ("인스타", "인스타그램", "인스타그람", "insta", "ig"),
    "tiktok": ("틱톡",),
    "threads": ("스레드", "쓰레드"),
    "facebook": ("페이스북", "페북", "meta"),
    "twitter": ("트위터", "x.com", "엑스"),
    "linkedin": ("링크드인",),
    "github": ("깃허브", "깃헙"),
    "git": ("깃",),
    "slack": ("슬랙",),
    "discord": ("디스코드", "디코"),
    "telegram": ("텔레그램", "텔레",),
    "kakao": ("카카오", "카톡", "카카오톡"),
    "naver": ("네이버",),
    "google": ("구글",),
    "gmail": ("지메일",),
    "drive": ("드라이브",),
    "sheets": ("스프레드시트", "시트", "google sheets"),
    "excel": ("엑셀",),
    "powerpoint": ("파워포인트", "피피티", "ppt", "pptx", "슬라이드", "slides"),
    "pdf": ("피디에프",),
    "figma": ("피그마",),
    "canva": ("캔바",),
    "zapier": ("재피어", "자피어"),
    "n8n": ("엔에이트엔",),
    "make": ("메이크",),
    "supabase": ("수파베이스", "슈파베이스"),
    "vercel": ("버셀", "벌셀"),
    "cloudflare": ("클라우드플레어", "클플"),
    "firebase": ("파이어베이스",),
    "docker": ("도커",),
    "oracle": ("오라클",),
    "aws": ("아마존 웹", "아마존웹"),
    # 언어 · 프레임워크 · OS
    "python": ("파이썬", "파이선"),
    "javascript": ("자바스크립트", "js"),
    "typescript": ("타입스크립트", "ts"),
    "nodejs": ("노드", "node", "node.js"),
    "react": ("리액트",),
    "nextjs": ("넥스트", "next.js", "next"),
    "flutter": ("플러터",),
    "swift": ("스위프트",),
    "mac": ("맥", "macos", "맥북", "맥미니", "mac mini", "macbook"),
    "windows": ("윈도우", "윈도", "윈도즈", "윈도우즈"),
    "linux": ("리눅스",),
    "iphone": ("아이폰",),
    "ios": ("아이오에스",),
    "android": ("안드로이드", "안드"),
    "menubar": ("메뉴바", "menu bar"),
    # 콘텐츠 · 산출물
    "video": ("영상", "동영상", "비디오"),
    "image": ("이미지", "그림", "사진", "photo"),
    "voice": ("음성", "보이스", "목소리", "tts", "audio"),
    "music": ("음악",),
    "thumbnail": ("썸네일", "섬네일"),
    "poster": ("포스터",),
    "blog": ("블로그",),
    "newsletter": ("뉴스레터",),
    "marketing": ("마케팅",),
    "ads": ("광고", "ad"),
    "translate": ("번역", "translation"),
    "summary": ("요약", "summarize"),
    "coding": ("코딩", "바이브코딩", "vibe coding", "바이브 코딩"),
    "website": ("웹사이트", "홈페이지", "사이트", "web site"),
    "app": ("앱", "어플", "application"),
    "game": ("게임",),
    "trading": ("트레이딩", "매매", "주식", "코인", "stock", "crypto"),
    "research": ("리서치", "조사"),
    "design": ("디자인",),
    "ui": ("유아이",),
    "crawl": ("크롤링", "스크래핑", "scrape", "scraping", "crawling"),
}

_WS_RE = re.compile(r"\s+")

# 표기 → 정규 토큰들 (lower, 공백 정규화). 정규 토큰 자체도 자기 그룹으로 매핑한다.
_LOOKUP: dict[str, tuple[str, ...]] = {}


def _canon_tokens(key: str) -> tuple[str, ...]:
    return tuple(key.lower().split())


def _build() -> None:
    for key, variants in ALIAS_GROUPS.items():
        canon = _canon_tokens(key)
        for v in (key, *variants):
            norm = _WS_RE.sub(" ", v.strip().lower())
            if not norm:
                continue
            _LOOKUP[norm] = canon
            # 공백 없는 표기도 받는다 ("sub agent" ↔ "subagent", "rate limit" ↔ "ratelimit")
            _LOOKUP.setdefault(norm.replace(" ", ""), canon)


_build()


def expand(token: str) -> tuple[str, ...]:
    """토큰 1개 → 추가할 정규 토큰들 (자기 자신은 제외). 매핑 없으면 빈 튜플."""
    canon = _LOOKUP.get(token.lower())
    if not canon:
        return ()
    return tuple(t for t in canon if t != token.lower())


def expand_all(tokens: list[str]) -> list[str]:
    """토큰 목록에 정규 토큰을 덧붙인다 (중복 허용 — BM25 tf 에 반영). 인접 2-토큰 표기도 본다."""
    out = list(tokens)
    for t in tokens:
        out.extend(expand(t))
    for a, b in zip(tokens, tokens[1:]):
        canon = _LOOKUP.get(f"{a} {b}")
        if canon:
            out.extend(c for c in canon if c not in (a, b))
    return out


def alias_json() -> str:
    """카탈로그 JS 용 — {표기: [정규 토큰…]} (정규 토큰 자기 자신 매핑은 제외해 크기를 줄인다)."""
    table = {k: list(v) for k, v in _LOOKUP.items() if tuple(k.split()) != v and (k,) != v}
    return json.dumps(table, ensure_ascii=False, separators=(",", ":"))
