"""카탈로그(게시판) / 게시글 상세 페이지의 정적 부분 — CSS · JS 엔진 · 페이지 골격 · 내비.

디자인: 맥박(MacBox) 컨셉 — 회색 바탕 + 흰 카드, 라이트/다크는 시스템 설정을 따른다.
- 토큰은 `static/tokens.css` 가 단일 진실이다. 모듈 로드 시 1회 읽어 `<style nonce>` 안에 인라인한다
  (CSP `default-src 'none'` 이라 외부 CSS 를 못 붙인다). 여기엔 팔레트 사본이 없다.
- 내비(사이드바 · 폰 탭 바)는 `nav_html(active)` 하나가 만들고 catalog·skill 페이지가 같이 쓴다.
  항목·경로는 docs/design-macbox.md 표가 단일 진실.
- 구조/필터 엔진(CATALOG_JS · PAGE_JS)은 픽셀 시절 그대로 — DOM id·class 훅을 바꾸지 말 것.
"""
from __future__ import annotations

import re
from pathlib import Path

TOKENS_PATH = Path(__file__).resolve().parents[2] / "static" / "tokens.css"

FONT_LINKS = (
    '<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>'
    '<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/'
    'dist/web/variable/pretendardvariable-dynamic-subset.min.css">'
)

CSP = (
    "default-src 'none'; "
    "style-src 'unsafe-inline' https://cdn.jsdelivr.net; "
    "font-src https://cdn.jsdelivr.net; "
    "img-src 'self' data:; "
    "manifest-src 'self'; "
    "connect-src 'self'; "          # 카탈로그 검색이 /api/library/search 를 fetch 한다 (default-src 'none' 이라 명시 필수)
    "script-src 'nonce-{nonce}'; "
    "base-uri 'none'; form-action 'none'"
)

# theme-color 는 시스템 설정을 따른다 — 상태바 색이 바탕색과 맞게 (블러·반투명 금지 규약과 짝)
THEME_META = (
    '<meta name="theme-color" media="(prefers-color-scheme: light)" content="#f5f5f7">'
    '<meta name="theme-color" media="(prefers-color-scheme: dark)" content="#1c1c1e">'
)


def _minify_css(css: str) -> str:
    """주석 제거 + 공백 압축. 토큰 블록을 컴팩트 표기(`--safe-top:env(safe-area-inset-top,0px)`)로 맞춘다."""
    s = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"\s*([{};,:])\s*", r"\1", s)
    return s.replace(";}", "}")


def _load_tokens(path: Path = TOKENS_PATH) -> str:
    """static/tokens.css 를 읽어 인라인용 문자열로. 없으면 명확한 예외 (조용히 빈 스타일 금지)."""
    try:
        raw = Path(path).read_text(encoding="utf-8")
    except FileNotFoundError as e:
        raise RuntimeError(
            f"디자인 토큰 파일이 없습니다: {path} — static/tokens.css 가 카탈로그 스타일의 단일 진실입니다."
        ) from e
    return _minify_css(raw)


TOKENS_CSS = _load_tokens()

# 내비 타일 색 — docs/design-macbox.md 표 값. tokens.css 에 --tile-* 변수가 없어 여기 한 곳에 모은다.
TILE_COLORS = {
    "collect": "#007aff", "catalog": "#34c759", "archive": "#ff9500",
    "connect": "#5856d6", "settings": "#8e8e93", "more": "#8e8e93",
}
NAV_TILE_CSS = "".join(f".t-{k}{{background:{v}}}" for k, v in TILE_COLORS.items()) + (
    ".brand-mark{background:linear-gradient(135deg,#007aff,#5856d6)}"
)

# ── 공통 (토큰 + 레이아웃 · 내비 · 톱바 · 버튼 · 칩 · 뱃지) ──────────
BASE_BODY_CSS = r"""
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
html{-webkit-text-size-adjust:100%;background:var(--page)}
body{margin:0;font-family:var(--font);background:var(--page);color:var(--ink);font-size:14px;line-height:1.6;letter-spacing:-.01em;-webkit-font-smoothing:antialiased;min-height:100dvh}
a{color:inherit}
h1,h2,h3{margin:0}
.hidden{display:none !important}

/* iOS 상태바 블러 방지 — 맨 위 불투명 띠. 모바일·standalone 에서만 (데스크톱은 사이드바 색과 섞이지 않게 숨긴다) */
.status-cover{display:none;position:fixed;top:0;left:0;right:0;height:max(6px,env(safe-area-inset-top));background:var(--page);z-index:2147483000;pointer-events:none}
@media (display-mode:standalone),(display-mode:fullscreen),(max-width:720px){.status-cover{display:block}}

/* 레이아웃: 데스크톱 = 사이드바 + 본문, 폰 = 본문 + 아래 탭 바 */
.app{display:grid;grid-template-columns:216px minmax(0,1fr);min-height:100dvh}
.main{min-width:0;display:flex;flex-direction:column}
.sidebar{position:sticky;top:0;height:100dvh;overflow-y:auto;background:var(--sidebar);padding:calc(18px + var(--safe-top)) 12px 16px;display:flex;flex-direction:column;gap:2px;border-right:.5px solid var(--card-line)}
.side-brand{display:flex;align-items:center;gap:9px;padding:4px 10px 14px;text-decoration:none;font-weight:700;font-size:15px;letter-spacing:-.02em}
.brand-mark{width:24px;height:24px;border-radius:7px;display:grid;place-items:center;font-size:13px;flex:none;color:var(--accent-ink)}
.nav-item{display:flex;align-items:center;gap:10px;height:34px;padding:0 10px;border-radius:var(--r-s);color:var(--ink-2);text-decoration:none;font-size:14px;font-weight:550}
.nav-item:hover{background:var(--mute-bg)}
.nav-item[aria-current="page"]{background:var(--accent);color:var(--accent-ink);font-weight:600}
.tile{width:24px;height:24px;border-radius:7px;display:grid;place-items:center;color:var(--accent-ink);font-size:12px;flex:none}
.tabbar{display:none}
.main .topbar{position:sticky;top:0;z-index:50;display:flex;align-items:center;gap:10px;min-height:52px;background:var(--page);padding:calc(10px + var(--safe-top)) calc(20px + var(--safe-right)) 10px calc(20px + var(--safe-left));border-bottom:.5px solid var(--line)}
.tb-title{flex:1;min-width:0;font-size:22px;font-weight:700;letter-spacing:-.03em;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.tb-spacer{display:none}
.topbar-actions{display:flex;gap:8px;align-items:center}
.content{--gut:20px;width:100%;max-width:1180px;margin:0 auto;padding:18px var(--gut) 0;min-width:0;padding-left:calc(var(--gut) + var(--safe-left));padding-right:calc(var(--gut) + var(--safe-right))}

/* 버튼 · 칩 · 뱃지 */
.btn{display:inline-flex;align-items:center;justify-content:center;gap:6px;height:36px;padding:0 14px;background:var(--btn-bg);color:var(--ink);border:0;border-radius:var(--r-s);box-shadow:var(--shadow-btn);font:inherit;font-size:13.5px;font-weight:600;cursor:pointer;text-decoration:none;white-space:nowrap;touch-action:manipulation}
.btn:active{opacity:.7}
.btn.primary{background:var(--accent);color:var(--accent-ink)}
.btn.done{background:var(--ok-bg);color:var(--ok-ink)}
.chip-link{display:inline-flex;align-items:center;gap:4px;height:34px;padding:0 12px;border-radius:var(--r-s);background:var(--btn-bg);color:var(--accent);font-size:14px;font-weight:600;text-decoration:none;box-shadow:var(--shadow-btn);touch-action:manipulation;white-space:nowrap}
.tag{display:inline-flex;align-items:center;height:22px;padding:0 8px;border-radius:var(--r-s);background:var(--mute-bg);color:var(--ink-2);font-size:12px;font-weight:550}
.grade{display:inline-flex;align-items:center;height:20px;padding:0 7px;border-radius:var(--r-s);font-size:11.5px;font-weight:700;background:var(--mute-bg);color:var(--ink-2)}
/* 등급: 연한 배경 + 진한 글자. 색은 --grade-* 에서 섞는다 (C 도 같은 규칙 — 흐린 회색 글자 금지) */
.g-S{background:color-mix(in srgb,var(--grade-s) 15%,var(--surface));color:color-mix(in srgb,var(--grade-s) 55%,var(--ink))}
.g-A{background:color-mix(in srgb,var(--grade-a) 15%,var(--surface));color:color-mix(in srgb,var(--grade-a) 55%,var(--ink))}
.g-B{background:color-mix(in srgb,var(--grade-b) 15%,var(--surface));color:color-mix(in srgb,var(--grade-b) 55%,var(--ink))}
.g-C{background:color-mix(in srgb,var(--grade-c) 15%,var(--surface));color:color-mix(in srgb,var(--grade-c) 55%,var(--ink))}
.src{display:inline-flex;align-items:center;height:20px;padding:0 7px;border-radius:var(--r-s);font-size:11.5px;font-weight:600;background:var(--mute-bg);color:var(--ink-2)}
.s-youtube{background:var(--crit-bg);color:var(--crit-ink)}
.s-notion{background:var(--mute-bg);color:var(--ink-2)}
.s-github{background:var(--surface-2);color:var(--ink)}
.s-instagram{background:var(--warn-bg);color:var(--warn-ink)}
.s-web{background:var(--ok-bg);color:var(--ok-ink)}
.s-tiktok,.s-twitter,.s-text{background:var(--accent-soft);color:var(--accent)}
.date{font-size:12px;color:var(--ink-3);font-variant-numeric:tabular-nums}

#toast{position:fixed;left:50%;bottom:calc(24px + var(--safe-bottom));transform:translate(-50%,20px);z-index:80;background:var(--ink);color:var(--page);font-weight:600;font-size:13px;padding:10px 16px;border-radius:var(--r-m);opacity:0;pointer-events:none;transition:.22s;box-shadow:var(--shadow-pop);max-width:92vw;text-align:center}
#toast.on{opacity:1;transform:translate(-50%,0)}

@media (max-width:720px){
  .app{grid-template-columns:minmax(0,1fr)}
  .sidebar{display:none}
  .tabbar{display:flex;position:fixed;left:0;right:0;bottom:0;z-index:60;background:var(--sidebar);border-top:.5px solid var(--card-line);padding:6px calc(8px + var(--safe-right)) calc(6px + var(--safe-bottom)) calc(8px + var(--safe-left))}
  .tab{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;min-height:50px;color:var(--ink-3);text-decoration:none;font-size:11px;font-weight:550}
  .tab[aria-current="page"]{color:var(--accent);font-weight:650}
  .tab .tg{width:26px;height:26px;border-radius:8px;display:grid;place-items:center;font-size:15px;color:var(--ink-3)}
  .tab[aria-current="page"] .tg{color:var(--accent)}
  body.catalog{padding-bottom:calc(72px + var(--safe-bottom))}
  .main .topbar{min-height:50px;padding:calc(8px + var(--safe-top)) calc(16px + var(--safe-right)) 8px calc(16px + var(--safe-left))}
  .tb-title{font-size:17px;text-align:center}
  .tb-spacer{display:block;width:64px;flex:none}
  .topbar-actions{display:none}
  .content{--gut:16px;padding-top:14px}
  .btn{height:44px}
  .chip-link{height:40px}
}
"""

NAV_SIDE = (
    ("collect", "수집", "/", "＋"),
    ("catalog", "도서관", "/catalog", "📚"),
    ("archive", "안 쓰는 스킬", "/archive", "🗄"),
    ("connect", "MCP 연결", "/connect", "🔌"),
    ("settings", "설정", "/#settings", "⚙"),
)
NAV_TAB = (
    ("collect", "수집", "/", "＋"),
    ("catalog", "도서관", "/catalog", "📚"),
    ("connect", "MCP", "/connect", "🔌"),
    ("more", "더보기", "/#more", "⋯"),
)
# 보관함·설정은 폰에서 '더보기' 아래에 있다 — 탭 바에서는 더보기가 켜진다
_TAB_OF = {"archive": "more", "settings": "more"}


def _cur(on: bool) -> str:
    return ' aria-current="page"' if on else ""


def nav_html(active: str) -> str:
    """사이드바 + 폰 탭 바 마크업. 현재 페이지에 aria-current="page" 를 단다. 모르는 키는 예외."""
    valid = {k for k, *_ in NAV_SIDE} | {"more"}
    if active not in valid:
        raise ValueError(f"unknown nav key: {active!r}")
    side = "".join(
        f'<a class="nav-item" href="{href}"{_cur(key == active)}>'
        f'<span class="tile t-{key}" aria-hidden="true">{glyph}</span><span>{label}</span></a>'
        for key, label, href, glyph in NAV_SIDE
    )
    tab_active = _TAB_OF.get(active, active)
    tab = "".join(
        f'<a class="tab" href="{href}"{_cur(key == tab_active)}>'
        f'<span class="tg" aria-hidden="true">{glyph}</span><span>{label}</span></a>'
        for key, label, href, glyph in NAV_TAB
    )
    return (
        '<aside class="sidebar" aria-label="사이드바">'
        '<a class="side-brand" href="/"><span class="brand-mark" aria-hidden="true">🧠</span>aiskillbox</a>'
        f'<nav class="nav" aria-label="메뉴">{side}</nav>'
        '</aside>'
        f'<nav class="tabbar" aria-label="하단 메뉴">{tab}</nav>'
    )


# ── 카탈로그(게시판 목록) ────────────────────────────────────────
CATALOG_CSS = r"""
.hero{padding:4px 0 14px}
.kicker{font-size:12px;color:var(--ink-3);font-weight:600}
.tagline{color:var(--ink-2);max-width:760px;margin:6px 0 0;font-size:14px}
.tagline b{color:var(--ink);font-weight:650}
.tagline code{font-family:var(--mono);font-size:12.5px;background:var(--mute-bg);border-radius:5px;padding:1px 5px}
.metrics{display:flex;gap:10px;flex-wrap:wrap;margin-top:14px}
.metric{background:var(--surface);border:.5px solid var(--card-line);border-radius:var(--r-m);box-shadow:var(--shadow);padding:10px 14px;min-width:112px}
.metric .v{font-size:20px;font-weight:700;letter-spacing:-.02em;font-variant-numeric:tabular-nums}
.metric .l{font-size:12px;color:var(--ink-3);margin-top:2px}

/* 필터바 — 톱바 바로 아래 고정, 불투명 */
.bar{position:sticky;top:var(--topbar-h);z-index:40;background:var(--page);padding:10px 0;margin:0 calc(-1 * var(--gut));padding-left:var(--gut);padding-right:var(--gut);margin-bottom:16px}
.barin{display:flex;flex-direction:column;gap:8px}
.search{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
#q{flex:1;min-width:180px;height:36px;background:var(--surface);border:.5px solid var(--line-strong);color:var(--ink);border-radius:var(--r-s);padding:0 12px;font:inherit;font-size:14px;outline:none}
#q::placeholder{color:var(--ink-3)}
#q:focus{border-color:var(--accent);outline:2px solid color-mix(in srgb,var(--accent) 35%,transparent);outline-offset:0}
.count{font-size:12.5px;color:var(--ink-3);white-space:nowrap}
.count b{color:var(--ink);font-weight:650}
/* 세그먼트 — 회색 트랙 안에 선택 칸만 흰색 + 그림자 */
.sorts,.views{display:inline-flex;background:var(--mute-bg);border-radius:9px;padding:2px;gap:2px;flex:none}
.sbtn,.vbtn{border:0;background:transparent;height:28px;padding:0 11px;border-radius:7px;color:var(--ink-2);font:inherit;font-size:13px;font-weight:550;cursor:pointer;white-space:nowrap}
.sbtn.on,.vbtn.on{background:var(--surface);color:var(--ink);box-shadow:var(--shadow-btn)}
.fbtn{display:none;align-items:center;gap:4px;height:36px;padding:0 12px;border:0;border-radius:var(--r-s);background:var(--btn-bg);color:var(--ink);box-shadow:var(--shadow-btn);font:inherit;font-size:13px;font-weight:600;cursor:pointer;white-space:nowrap;touch-action:manipulation}
.fbtn.active{background:var(--accent);color:var(--accent-ink)}
.fbtn .fnum{font-variant-numeric:tabular-nums}
.filters{display:flex;flex-direction:column;gap:8px}
.chips{display:flex;gap:6px;flex-wrap:wrap;align-items:center}
.chips .lbl{font-size:12px;color:var(--ink-3);font-weight:600;min-width:56px;margin-right:2px}
/* 칩 — 회색 칩, 선택은 악센트 */
.schip,.chip,.gchip,.tchip{height:28px;padding:0 11px;border:0;border-radius:14px;background:var(--mute-bg);color:var(--ink-2);font:inherit;font-size:12.5px;font-weight:550;cursor:pointer;user-select:none;white-space:nowrap}
.schip:hover,.chip:hover,.gchip:hover,.tchip:hover{color:var(--ink)}
.schip.on,.chip.on,.gchip.on,.tchip.on{background:var(--accent);color:var(--accent-ink)}

/* 섹션 */
.domain{margin:0 0 30px}
.dhead{display:flex;align-items:baseline;gap:8px;padding-bottom:8px;border-bottom:.5px solid var(--line)}
.dhead .num{font-size:12px;color:var(--ink-3);font-weight:600;font-variant-numeric:tabular-nums}
.dhead h2{font-size:17px;font-weight:700;letter-spacing:-.02em}
.dhead .cnt{margin-left:auto;font-size:12.5px;color:var(--ink-3);font-variant-numeric:tabular-nums}
.dblurb{color:var(--ink-3);font-size:12.5px;margin:6px 0 12px}
.sub{margin:0 0 16px}
.sub .shead{font-size:12px;font-weight:700;color:var(--ink-2);margin:0 0 8px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:12px}

/* 카드 — 흰 바탕, 0.5px 테두리, --r-l */
.card{background:var(--surface);border:.5px solid var(--card-line);border-radius:var(--r-l);box-shadow:var(--shadow);padding:14px 16px;display:flex;flex-direction:column;gap:7px;position:relative;min-width:0;scroll-margin-top:calc(var(--topbar-h) + var(--bar-h) + 14px);animation:rise .3s both;animation-delay:calc(var(--i,0)*14ms)}
@keyframes rise{from{opacity:0;transform:translateY(6px)} to{opacity:1;transform:none}}
.card.flash{outline:2px solid var(--accent);outline-offset:1px}
.chead{display:flex;align-items:center;gap:6px;flex-wrap:wrap}
.chead .date{margin-left:auto}
.card h3{font-size:15px;font-weight:650;line-height:1.4;letter-spacing:-.02em;margin-top:2px}
.card h3 .tlink{text-decoration:none}
.card h3 .tlink:hover{color:var(--accent)}
.desc{font-size:13px;color:var(--ink-2);margin:0;line-height:1.55}
.cmeta{font-size:12px;color:var(--ink-3);margin:0;word-break:break-all}
.acts{display:flex;gap:7px;margin-top:auto;padding-top:8px}
.chead .sem,.chead .arch,.chead .new{display:inline-flex;align-items:center;height:20px;padding:0 7px;border-radius:var(--r-s);font-size:11.5px;font-weight:700}
.chead .sem{background:var(--accent-soft);color:var(--accent)}
.chead .arch{background:var(--warn-bg);color:var(--warn-ink)}
.chead .new{background:var(--crit-bg);color:var(--crit-ink)}
.creason{font-size:12.5px;color:var(--warn-ink);margin:0;line-height:1.5}

/* 목록(게시판) 보기 — 한 장짜리 표 같은 흰 카드 */
body.view-list .grid{display:flex;flex-direction:column;gap:0;background:var(--surface);border:.5px solid var(--card-line);border-radius:var(--r-l);box-shadow:var(--shadow);overflow:hidden}
body.view-list .card{flex-direction:row;align-items:center;gap:10px;padding:10px 14px;border-radius:0;border:0;border-bottom:.5px solid var(--line);box-shadow:none;animation:none}
body.view-list .card:last-child{border-bottom:0}
body.view-list .chead{order:1;flex:0 0 auto;gap:5px}
body.view-list .chead .date{display:none}
body.view-list .card h3{order:2;flex:1;min-width:0;margin:0;font-size:14px;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
body.view-list .desc{display:none}
body.view-list .cmeta{order:3;display:none}
body.view-list .acts{order:4;margin:0;padding:0;flex:0 0 auto}
body.view-list .acts .btn{height:28px;padding:0 10px;font-size:12px;box-shadow:none}
body.view-list .acts .btn.primary{display:none}
body.view-list .sub .shead{margin-bottom:6px}
@media(min-width:721px){
  body.view-list .card::after{content:attr(data-date);order:5;font-size:12px;color:var(--ink-3);flex:0 0 84px;text-align:right;font-variant-numeric:tabular-nums}
}

.empty{margin:56px auto;text-align:center;color:var(--ink-3)}
.empty h3{color:var(--ink);font-size:16px}

/* 검색·정렬 결과 — 카테고리 섹션 대신 평면 목록 */
.results{margin:0 0 30px}
.results .rhead{display:flex;align-items:baseline;gap:10px;padding-bottom:8px;border-bottom:.5px solid var(--line);margin-bottom:12px}
.results .rhead h2{font-size:16px;font-weight:700;margin:0}
.results .rhead .rnote{margin-left:auto;font-size:12px;color:var(--ink-3)}
.results .rhead .rnote.live{color:var(--accent)}
.foot{margin:24px 0 0;padding:14px 0 0;border-top:.5px solid var(--line);color:var(--ink-3);font-size:13px;display:flex;gap:10px;flex-wrap:wrap;align-items:center}
.foot a{color:var(--accent)}
.notice{background:var(--warn-bg);color:var(--warn-ink);border-radius:var(--r-m);padding:12px 14px;margin:14px 0;font-size:13.5px;line-height:1.6}
.notice b{font-weight:700}

@media(max-width:720px){
  .grid{grid-template-columns:1fr}
  .kicker{font-size:11.5px}
  .tagline{font-size:13px}
  .fbtn{display:inline-flex}
  /* 기본은 접힘 — [필터] 로 펼친다 */
  .filters{display:none}
  .filters.open{display:flex}
  #q{height:44px;font-size:16px}
  .sbtn,.vbtn{height:36px;padding:0 10px}
  .schip,.chip,.gchip,.tchip{height:34px;padding:0 12px;font-size:12.5px}
  .metrics .metric{flex:1;min-width:0;padding:9px 12px}
  body.view-list .card{padding:12px 10px}
  body.view-list .card h3 .tlink{display:block;padding:4px 0}
}
@media(max-width:560px){
  .search{flex-wrap:wrap}
  #q{flex:1 1 100%}
  .views{margin-left:auto}
}
@media(min-width:721px){
  /* 데스크톱: 플로팅 버튼이 사이드바 위에 겹치지 않게 본문 왼쪽으로 */
  .fabs{left:calc(216px + 14px)}
}
"""

# ── 게시글 상세 ─────────────────────────────────────────────────
PAGE_CSS = r"""
.post{max-width:780px;margin:0 auto;min-width:0;overflow-wrap:anywhere;padding:6px 0 calc(40px + var(--safe-bottom))}
.post h1{font-size:clamp(22px,3.6vw,30px);line-height:1.28;font-weight:750;letter-spacing:-.03em;margin:0 0 10px}
.pmeta{display:flex;align-items:center;gap:6px;flex-wrap:wrap;margin-bottom:12px}
.pmeta .date{margin-left:2px}
.slugline{font-family:var(--mono);font-size:12px;color:var(--ink-2);background:var(--surface);border:.5px solid var(--card-line);border-radius:var(--r-s);padding:6px 10px;margin:0 0 12px;word-break:break-all}
.pacts{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:14px}
.callout{background:var(--accent-soft);color:var(--ink);border-radius:var(--r-m);padding:12px 14px;margin:0 0 14px;font-size:14px}
/* 본문 카드 — 마크다운 결과를 흰 카드 안에서 읽기 좋게 */
.sheet{background:var(--surface);border:.5px solid var(--card-line);border-radius:var(--r-l);box-shadow:var(--shadow);padding:22px 24px;min-width:0}
.md{font-size:15px;line-height:1.75;color:var(--ink);min-width:0;overflow-wrap:anywhere}
.md h2{font-size:19px;font-weight:700;margin:28px 0 10px;padding-bottom:6px;border-bottom:.5px solid var(--line);letter-spacing:-.02em}
.md h2:first-child{margin-top:0}
.md h3{font-size:16px;font-weight:650;margin:20px 0 8px}
.md h4{font-size:15px;font-weight:650;margin:16px 0 6px}
.md p{margin:0 0 14px}
.md strong{font-weight:650}
.md ul,.md ol{padding-left:22px;margin:0 0 14px}
.md li{margin:4px 0}
.md blockquote{margin:0 0 14px;padding:4px 14px;border-left:3px solid var(--line-strong);color:var(--ink-2)}
.md code{font-family:var(--mono);font-size:13px;background:var(--mute-bg);border-radius:5px;padding:1px 5px;overflow-wrap:anywhere;word-break:break-word}
.md pre{max-width:100%;overflow-x:auto;-webkit-overflow-scrolling:touch;background:var(--page);border:.5px solid var(--line);border-radius:var(--r-m);padding:12px 14px;font-size:13px;line-height:1.6;margin:0 0 16px}
.md pre code{background:transparent;border:0;padding:0;overflow-wrap:normal;word-break:normal;white-space:pre}
.md table{display:block;overflow-x:auto;border-collapse:collapse;width:100%;font-size:13.5px;margin:0 0 16px}
.md th,.md td{border:.5px solid var(--line-strong);padding:7px 10px;text-align:left;vertical-align:top}
.md th{background:var(--surface-2);font-weight:650}
.md a{color:var(--accent)}
.md hr{border:0;border-top:.5px solid var(--line);margin:22px 0}
.psec{margin-top:18px;background:var(--surface);border:.5px solid var(--card-line);border-radius:var(--r-l);padding:16px 18px}
.psec h2{font-size:13px;font-weight:700;color:var(--ink-2);margin:0 0 8px}
.srcs a{color:var(--accent);font-size:13px;word-break:break-all;display:block;margin:5px 0}
.related{list-style:none;padding:0;margin:0}
.related li{border-bottom:.5px solid var(--line)}
.related li:last-child{border-bottom:0}
.related a{display:flex;align-items:center;gap:8px;min-height:40px;text-decoration:none;font-size:14px;color:var(--ink)}
.related a:hover{color:var(--accent)}
.related .rt{flex:1;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.post-end{display:flex;gap:8px;margin-top:22px}
.post-end .btn{flex:1;min-height:44px}
/* 스크롤 내려가면 뜨는 플로팅 뒤로가기 */
.fabs{position:fixed;z-index:60;left:calc(14px + var(--safe-left));right:calc(14px + var(--safe-right));bottom:calc(14px + var(--safe-bottom));display:flex;justify-content:space-between;pointer-events:none;opacity:0;transform:translateY(14px);transition:opacity .18s,transform .18s}
.fabs.on{opacity:1;transform:none}
.fabs.on > *{pointer-events:auto}
.fab{display:inline-flex;align-items:center;justify-content:center;gap:6px;min-height:44px;padding:0 16px;border-radius:999px;border:0;text-decoration:none;cursor:pointer;font:inherit;font-size:14px;font-weight:600;background:var(--accent);color:var(--accent-ink);box-shadow:var(--shadow-btn);touch-action:manipulation}
.fab.ghost{background:var(--btn-bg);color:var(--ink)}
.fab:active{opacity:.7}
@media(max-width:720px){
  /* 폰 게시글 = 목록에서 밀고 들어온 상세 화면 — 탭 바 없이 톱바 ‹ 로 돌아간다 */
  body.detail{padding-bottom:0}
  body.detail .tabbar{display:none}
  .content{padding-top:0}
  .main .topbar{margin:0 calc(-1 * var(--gut))}
  .sheet{padding:18px 16px;border-radius:var(--r-m)}
  .md{font-size:15px}
  body.detail .content{animation:pushin .28s ease both}
  @media (prefers-reduced-motion:reduce){body.detail .content{animation:none}}
}
@keyframes pushin{from{transform:translateX(28px);opacity:.5} to{transform:none;opacity:1}}
@media(min-width:721px){
  .fabs{left:calc(216px + 14px)}
}
"""

# 토큰(인라인) + 공통 본문 CSS + 내비 타일 색
BASE_CSS = TOKENS_CSS + BASE_BODY_CSS + NAV_TILE_CSS

CATALOG_JS = r"""
const cards = [...document.querySelectorAll('.card')];
const cnt = document.getElementById('cnt');
const empty = document.querySelector('.empty');
let src = 'all', dom = null, grade = null, tool = null, q = '', sort = 'default';

/* ── 검색: 서버(search.py)와 같은 토크나이저 + 별칭 사전 ──
   부분문자열 매칭을 버렸다 — "클로드 한도" 가 "Claude Code 한도" 카드에 닿아야 한다.
   별칭 표는 서버 aliases.py 가 JSON 으로 내려준다 (JS 에 베끼지 않는다). */
let ALIASES = {};
try { ALIASES = JSON.parse(document.getElementById('results').dataset.aliases || '{}'); } catch (_) {}
const TOKEN_RE = /[0-9a-z]+|[가-힣]+/g;
const isHangul = t => t.charCodeAt(0) >= 0xAC00 && t.charCodeAt(0) <= 0xD7A3;
function baseTokens(text) { return (text || '').toLowerCase().match(TOKEN_RE) || []; }
function expandTokens(base) {
  const out = base.slice();
  for (const t of base) { const c = ALIASES[t]; if (c) out.push(...c); }
  for (let i = 0; i + 1 < base.length; i++) {
    const c = ALIASES[base[i] + ' ' + base[i + 1]]; if (c) out.push(...c);
  }
  return out;
}
/* words = 단어·정규 토큰 (가중 1) · grams = 한글 2-gram (가중 .3, 조사·어미 흡수용) */
function tokenizeQuery(text) {
  const words = new Set(expandTokens(baseTokens(text)));
  const grams = new Set();
  for (const t of words) if (isHangul(t) && t.length >= 3) for (let i = 0; i + 1 < t.length; i++) grams.add(t.slice(i, i + 2));
  return { words, grams };
}
function tokenSet(text) {
  const s = new Set();
  for (const t of expandTokens(baseTokens(text))) {
    s.add(t);
    if (isHangul(t) && t.length >= 3) for (let i = 0; i + 1 < t.length; i++) s.add(t.slice(i, i + 2));
  }
  return s;
}
const INDEX = new Map();   // card → {title:Set, text:Set, raw:string}
const DF = new Map();      // 토큰 → 들어 있는 카드 수 (희귀한 단어가 더 세게 — 서버 BM25 의 idf 와 같은 생각)
for (const c of cards) {
  const title = c.querySelector('h3')?.textContent || '';
  const ix = { title: tokenSet(title), text: tokenSet(c.dataset.text || ''), raw: (c.dataset.text || '') };
  INDEX.set(c, ix);
  for (const t of ix.text) DF.set(t, (DF.get(t) || 0) + 1);
}
const N_CARDS = Math.max(1, cards.length);
const idf = t => Math.log(1 + N_CARDS / (DF.get(t) || 1));
const MIN_SCORE = 1.5;     // 흔한 단어("방법") 하나로는 안 뜨고, 드문 단어 하나나 흔한 단어 둘이면 뜬다
function scoreCard(c, qt, qnorm) {
  if (!qt.words.size) return 0;
  const ix = INDEX.get(c);
  let s = 0;
  for (const w of qt.words) { const k = idf(w); if (ix.title.has(w)) s += 3 * k; else if (ix.text.has(w)) s += k; }
  for (const g of qt.grams) { const k = idf(g); if (ix.title.has(g)) s += 0.6 * k; else if (ix.text.has(g)) s += 0.3 * k; }
  if (qnorm.length >= 2 && ix.raw.replace(/\s+/g, '').includes(qnorm)) s += 2 * MIN_SCORE;   // 통째로 들어있으면 가산
  return s >= MIN_SCORE ? s : 0;
}

/* ── 의미 검색 합류: 입력이 멈추면 서버 하이브리드 결과를 받아 키워드로 못 잡은 카드를 '관련' 으로 덧붙인다 ── */
const resultsEl = document.getElementById('results');
const rgrid = document.getElementById('rgrid');
const rtitle = document.getElementById('rtitle');
const rnote = document.getElementById('rnote');
const ARCHIVE_MODE = resultsEl && resultsEl.dataset.archive === '1';
const SEM_DELAY = 700;   // 타이핑 중간마다 Gemini 임베딩 쿼터를 쓰지 않게 (v6.0)
let semTimer = null, semFor = '', semHits = [];      // semHits: slug 배열 (서버 순)
let semSeq = 0;
function scheduleSemantic() {
  if (semTimer) clearTimeout(semTimer);
  semHits = []; semFor = '';
  if (ARCHIVE_MODE || !window.fetch || q.length < 2) return;
  const mine = ++semSeq;
  semTimer = setTimeout(async () => {
    const asked = q;
    try {
      if (rnote) { rnote.textContent = '의미검색 중…'; rnote.classList.add('live'); }
      const r = await fetch('/api/library/search?q=' + encodeURIComponent(asked) + '&k=24', { credentials: 'same-origin' });
      if (!r.ok) throw new Error(r.status);
      const d = await r.json();
      if (mine !== semSeq || asked !== q) return;   // 이미 다른 검색어
      semFor = asked;
      semHits = (d.results || []).map(x => x.slug);
      apply(true);
    } catch (_) {
      if (rnote && mine === semSeq) { rnote.textContent = ''; rnote.classList.remove('live'); }
    }
  }, SEM_DELAY);
}

/* 카드의 원래 자리 — 평면 결과 모드에서 꺼냈다가 되돌린다 */
const HOME = new Map();
for (const c of cards) HOME.set(c, { parent: c.parentNode, next: c.nextSibling });
function sendHome() {
  for (const c of cards) {
    const h = HOME.get(c);
    if (c.parentNode !== h.parent) h.parent.insertBefore(c, h.next && h.next.parentNode === h.parent ? h.next : null);
    const tag = c.querySelector('.chead .sem'); if (tag) tag.remove();
  }
}
function dateKey(c) { return sort === 'recent' ? (c.dataset.created || c.dataset.date || '') : (c.dataset.updated || c.dataset.date || ''); }

function passesFilters(c) {
  return (src === 'all' || c.dataset.source === src)
    && (!dom || c.dataset.group === dom)
    && (!grade || c.dataset.grade === grade)
    && (!tool || (' ' + c.dataset.tools + ' ').includes(' ' + tool + ' '));
}

function apply(fromSemantic) {
  const flat = !!q || sort !== 'default';
  if (!flat) {
    sendHome();
    resultsEl.classList.add('hidden');
    let n = 0;
    for (const c of cards) { const ok = passesFilters(c); c.classList.toggle('hidden', !ok); if (ok) n++; }
    const shown = s => [...s.querySelectorAll('.card')].some(c => !c.classList.contains('hidden'));
    for (const s of document.querySelectorAll('.sub')) s.classList.toggle('hidden', !shown(s));
    for (const s of document.querySelectorAll('.domain')) {
      s.classList.toggle('hidden', !shown(s));
      const k = [...s.querySelectorAll('.card')].filter(c => !c.classList.contains('hidden')).length;
      const el = s.querySelector('.dhead .cnt'); if (el) el.textContent = k;
    }
    cnt.textContent = n + '개';
    empty.classList.toggle('hidden', n > 0);
    if (typeof refreshFbtn === 'function') refreshFbtn();
    return;
  }
  /* 평면 모드 — 검색 점수(또는 날짜)순으로 결과 그리드에 모은다 */
  sendHome();
  for (const s of document.querySelectorAll('.domain')) s.classList.add('hidden');
  const qt = q ? tokenizeQuery(q) : null;
  const qnorm = q.replace(/\s+/g, '');
  const rows = [];
  const kwSlugs = new Set();
  for (const c of cards) {
    if (!passesFilters(c)) { c.classList.add('hidden'); continue; }
    if (!q) { rows.push({ c, s: 0, sem: false }); continue; }
    const sc = scoreCard(c, qt, qnorm);
    if (sc > 0) { rows.push({ c, s: sc, sem: false }); kwSlugs.add(c.id); }
    else c.classList.add('hidden');
  }
  if (q && semFor === q && semHits.length) {
    const byId = new Map(cards.map(c => [c.id, c]));
    let rank = 0;
    for (const slug of semHits) {
      const c = byId.get(slug);
      if (!c || kwSlugs.has(slug) || !passesFilters(c)) continue;
      rows.push({ c, s: -(++rank), sem: true });   // 키워드 매치 뒤에, 서버 순서대로
    }
  }
  if (q) rows.sort((a, b) => (b.s - a.s) || (dateKey(b.c).localeCompare(dateKey(a.c))));
  else rows.sort((a, b) => dateKey(b.c).localeCompare(dateKey(a.c)) || a.c.id.localeCompare(b.c.id));
  const frag = document.createDocumentFragment();
  rows.forEach((r, i) => {
    r.c.classList.remove('hidden');
    r.c.style.setProperty('--i', Math.min(i, 24));
    if (r.sem) {
      const tag = document.createElement('span'); tag.className = 'sem'; tag.textContent = '관련';
      r.c.querySelector('.chead')?.insertBefore(tag, r.c.querySelector('.chead .date'));
    }
    frag.appendChild(r.c);
  });
  rgrid.appendChild(frag);
  resultsEl.classList.toggle('hidden', rows.length === 0);
  rtitle.textContent = q ? ('"' + qi.value.trim() + '" 검색 결과') : (sort === 'recent' ? '최신 추가 순' : '최근 갱신 순');
  if (rnote) {
    const semN = rows.filter(r => r.sem).length;
    if (!q) { rnote.textContent = ''; rnote.classList.remove('live'); }
    else if (semFor === q) { rnote.textContent = semN ? ('의미검색 +' + semN) : '의미검색 포함'; rnote.classList.remove('live'); }
    else if (!fromSemantic && !ARCHIVE_MODE && q.length >= 2) { rnote.textContent = '의미검색 중…'; rnote.classList.add('live'); }
    else { rnote.textContent = ''; rnote.classList.remove('live'); }
  }
  cnt.textContent = rows.length + '개';
  empty.classList.toggle('hidden', rows.length > 0);
  if (typeof refreshFbtn === 'function') refreshFbtn();
}

const qi = document.getElementById('q');
qi.addEventListener('input', e => { q = e.target.value.trim().toLowerCase(); scheduleSemantic(); apply(); });
document.addEventListener('keydown', e => {
  if (e.key === '/' && document.activeElement !== qi) { e.preventDefault(); qi.focus(); }
  if (e.key === 'Escape' && document.activeElement === qi) { qi.value = ''; q = ''; scheduleSemantic(); apply(); qi.blur(); }
});
for (const b of document.querySelectorAll('.sbtn')) b.addEventListener('click', () => {
  document.querySelectorAll('.sbtn').forEach(x => x.classList.toggle('on', x === b));
  sort = b.dataset.sort || 'default';
  apply();
});
function toggleGroup(sel, setter) {
  for (const b of document.querySelectorAll(sel)) b.addEventListener('click', () => {
    const was = b.classList.contains('on');
    document.querySelectorAll(sel).forEach(x => x.classList.remove('on'));
    if (was) { setter(null); } else { b.classList.add('on'); setter(b.dataset.dom || b.dataset.grade || b.dataset.tool); }
    apply();
  });
}
for (const b of document.querySelectorAll('.schip')) b.addEventListener('click', () => {
  document.querySelectorAll('.schip').forEach(x => x.classList.remove('on'));
  b.classList.add('on'); src = b.dataset.src; apply();
});
toggleGroup('.chip', v => { dom = v; });
toggleGroup('.gchip', v => { grade = v; });
toggleGroup('.tchip', v => { tool = v; });

/* 보기 전환 (카드 ⇄ 목록) — 선택은 기기에 기억 */
const VIEW_KEY = 'aiskillbox-catalog-view';
function setView(v) {
  document.body.classList.toggle('view-list', v === 'list');
  document.querySelectorAll('.vbtn').forEach(b => b.classList.toggle('on', b.dataset.view === v));
  try { localStorage.setItem(VIEW_KEY, v); } catch (_) {}
}
document.querySelectorAll('.vbtn').forEach(b => b.addEventListener('click', () => setView(b.dataset.view)));
let saved = 'card';
try { saved = localStorage.getItem(VIEW_KEY) || 'card'; } catch (_) {}
setView(saved);

/* 스티키 스택 실측 — 톱바/필터바 높이를 CSS 변수로 (하드코딩 52/48px 제거) */
const topbarEl = document.querySelector('.topbar');
const barEl = document.querySelector('.bar');
function measureSticky() {
  const r = document.documentElement.style;
  if (topbarEl) r.setProperty('--topbar-h', Math.round(topbarEl.getBoundingClientRect().height) + 'px');
  if (barEl) r.setProperty('--bar-h', Math.round(barEl.getBoundingClientRect().height) + 'px');
}
measureSticky();
addEventListener('resize', measureSticky);
addEventListener('orientationchange', () => setTimeout(measureSticky, 220));
if (window.ResizeObserver) {
  const ro = new ResizeObserver(measureSticky);
  if (topbarEl) ro.observe(topbarEl);
  if (barEl) ro.observe(barEl);
}

/* 필터 접기 (모바일) — 첫 화면을 칩 4줄이 먹지 않게 */
const filtersEl = document.getElementById('filters');
const fbtn = document.getElementById('fbtn');
function activeFilterCount() {
  return (src !== 'all' ? 1 : 0) + (dom ? 1 : 0) + (grade ? 1 : 0) + (tool ? 1 : 0);
}
function refreshFbtn() {
  if (!fbtn) return;
  const n = activeFilterCount();
  fbtn.classList.toggle('active', n > 0);
  fbtn.querySelector('.fnum').textContent = n ? ' ' + n : '';
  fbtn.setAttribute('aria-expanded', filtersEl.classList.contains('open') ? 'true' : 'false');
}
if (fbtn && filtersEl) {
  fbtn.addEventListener('click', () => {
    filtersEl.classList.toggle('open');
    refreshFbtn();
    measureSticky();
  });
}

/* 목록 ⇄ 글 왕복 — 검색어·필터·보기·스크롤 위치를 되살린다 (뒤로가기 체감의 핵심) */
const STATE_KEY = 'aiskillbox-catalog-state';
function saveState() {
  try {
    sessionStorage.setItem(STATE_KEY, JSON.stringify({
      q: qi.value, src, dom, grade, tool, sort,
      list: document.body.classList.contains('view-list'),
      y: window.scrollY, open: filtersEl ? filtersEl.classList.contains('open') : false,
    }));
  } catch (_) {}
}
function pressChip(sel, attr, value) {
  if (!value) return;
  for (const b of document.querySelectorAll(sel)) {
    if (b.dataset[attr] === value) b.classList.add('on');
    else b.classList.remove('on');
  }
}
/* 목표 위치까지 여러 프레임에 걸쳐 되돌린다 — 첫 프레임엔 문서가 아직 짧아서
   scrollTo 가 최대 스크롤로 잘린다 (실측: 1635 요청 → 1300 착지). */
function restoreScroll(y, tries) {
  tries = tries === undefined ? 12 : tries;
  window.scrollTo({ top: y, behavior: 'auto' });   // html{scroll-behavior:smooth} 무시 — 복귀는 즉시
  if (tries <= 0 || Math.abs(window.scrollY - y) < 4) return;
  requestAnimationFrame(() => restoreScroll(y, tries - 1));
}
function restoreState() {
  let st = null;
  try { st = JSON.parse(sessionStorage.getItem(STATE_KEY) || 'null'); } catch (_) {}
  if (!st) return false;
  qi.value = st.q || '';
  q = (st.q || '').trim().toLowerCase();
  src = st.src || 'all'; dom = st.dom || null; grade = st.grade || null; tool = st.tool || null;
  sort = st.sort || 'default';
  for (const b of document.querySelectorAll('.sbtn')) b.classList.toggle('on', b.dataset.sort === sort);
  for (const b of document.querySelectorAll('.schip')) b.classList.toggle('on', b.dataset.src === src);
  pressChip('.chip', 'dom', dom);
  pressChip('.gchip', 'grade', grade);
  pressChip('.tchip', 'tool', tool);
  if (filtersEl && st.open) filtersEl.classList.add('open');
  if (q) scheduleSemantic();
  apply();
  refreshFbtn();
  if (typeof st.y === 'number' && st.y > 0 && !location.hash) restoreScroll(st.y);
  return true;
}
addEventListener('pagehide', saveState);
addEventListener('beforeunload', saveState);
for (const a of document.querySelectorAll('.card a')) a.addEventListener('click', saveState);

/* 이전 버전 딥링크(/catalog#slug) 호환 — 해당 글로 스크롤 + 강조 */
function flashFromHash() {
  const slug = decodeURIComponent((location.hash || '').slice(1));
  if (!slug) return;
  const card = document.getElementById(slug);
  if (!card) return;
  card.scrollIntoView({ block: 'center' });
  card.classList.add('flash');
  setTimeout(() => card.classList.remove('flash'), 2600);
}
window.addEventListener('hashchange', flashFromHash);
if (!restoreState()) apply();
flashFromHash();
measureSticky();
"""

PAGE_JS = r"""
/* ── 뒤로가기 동선 ─────────────────────────────────────────
   목록에서 들어왔으면 history.back() — 카탈로그의 스크롤/필터가 그대로 살아난다.
   직접 링크로 들어왔거나 standalone PWA 첫 화면이면 /catalog 로 이동. */
function cameFromCatalog() {
  try {
    if (!document.referrer) return false;
    const u = new URL(document.referrer);
    return u.origin === location.origin
      && (u.pathname === '/catalog' || u.pathname === '/catalog.html' || u.pathname === '/archive');
  } catch (_) { return false; }
}
function goBack(ev) {
  if (ev) ev.preventDefault();
  const back = (document.querySelector('[data-back]') || {}).getAttribute?.('href') || '/catalog';
  if (cameFromCatalog() && history.length > 1) history.back();
  else location.href = back;
}
for (const el of document.querySelectorAll('[data-back]')) el.addEventListener('click', goBack);

for (const el of [document.getElementById('to-top'), document.getElementById('to-top-fab')]) {
  if (el) el.addEventListener('click', () => window.scrollTo({ top: 0, behavior: 'smooth' }));
}

/* 조금이라도 내려가면 플로팅 [목록]/[위로] 노출 */
const fabs = document.getElementById('fabs');
let _fabTick = false;
function syncFabs() {
  _fabTick = false;
  if (fabs) fabs.classList.toggle('on', window.scrollY > 260);
}
addEventListener('scroll', () => {
  if (_fabTick) return;
  _fabTick = true;
  requestAnimationFrame(syncFabs);
}, { passive: true });
syncFabs();

/* 왼쪽 가장자리 스와이프 → 목록 (PWA 에는 브라우저 뒤로가기 제스처가 없다).
   코드블록/표의 가로 스크롤을 방해하지 않도록 시작 지점을 32px 이내로 제한. */
(function edgeSwipeBack() {
  let sx = null, sy = null, blocked = false;
  addEventListener('touchstart', (e) => {
    if (e.touches.length !== 1) { sx = null; return; }
    const t = e.touches[0];
    if (t.clientX > 32) { sx = null; return; }
    sx = t.clientX; sy = t.clientY;
    blocked = !!(e.target.closest && e.target.closest('pre, table, .md table'));
  }, { passive: true });
  addEventListener('touchend', (e) => {
    if (sx === null || blocked) { sx = null; return; }
    const t = e.changedTouches[0];
    if (t.clientX - sx > 72 && Math.abs(t.clientY - sy) < 56) goBack();
    sx = null;
  }, { passive: true });
})();

const toast = document.getElementById('toast');
let tt;
function showToast(msg) {
  toast.textContent = msg; toast.classList.add('on');
  clearTimeout(tt); tt = setTimeout(() => toast.classList.remove('on'), 2400);
}
async function copyText(text) {
  try { await navigator.clipboard.writeText(text); }
  catch (_) {
    const ta = document.createElement('textarea');
    ta.value = text; ta.style.position = 'fixed'; ta.style.opacity = '0';
    document.body.appendChild(ta); ta.select(); document.execCommand('copy'); ta.remove();
  }
}
document.addEventListener('click', async e => {
  const cp = e.target.closest('#copy-md');
  if (cp) {
    e.preventDefault();
    await copyText(document.getElementById('raw-md').textContent);
    cp.classList.add('done');
    showToast('SKILL.md 전문을 복사했습니다 — 다른 기기면 ~/.claude/skills/<슬러그>/SKILL.md 로 저장');
    setTimeout(() => cp.classList.remove('done'), 2000);
    return;
  }
  const lk = e.target.closest('#copy-link');
  if (lk) {
    e.preventDefault();
    await copyText(location.origin + location.pathname);
    showToast('이 글의 링크를 복사했습니다');
  }
});
"""

CATALOG_PAGE = """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no, viewport-fit=cover">
<meta http-equiv="Content-Security-Policy" content="{csp}">
<meta name="robots" content="noindex">
<meta name="format-detection" content="telephone=no">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<meta name="apple-mobile-web-app-title" content="aiskillbox">
<meta name="theme-color" media="(prefers-color-scheme: light)" content="#f5f5f7">
<meta name="theme-color" media="(prefers-color-scheme: dark)" content="#1c1c1e">
<link rel="manifest" href="/static/manifest.json">
<link rel="apple-touch-icon" sizes="180x180" href="/static/apple-touch-icon.png">
<title>{title}</title>
{fonts}
<style nonce="{nonce}">{css}</style>
</head>
<body class="catalog">
<!-- iOS 홈 화면 앱의 상태바 블러 방지 띠 (모바일·standalone 에서만 보인다) -->
<div class="status-cover" aria-hidden="true"></div>
<div class="app">
{nav}
<div class="main">
  <header class="topbar">
    <h1 class="tb-title">{h1_a} {h1_b}</h1>
    <div class="topbar-actions"><a class="btn primary" href="/">＋ 수집</a></div>
  </header>

  <div class="content">
    <header class="hero">
      <div class="kicker">두근컴퍼니 · {kicker} · {generated_kst} KST</div>
      <p class="tagline">{tagline}</p>
      <div class="metrics">
        <div class="metric m1"><div class="v">{total}</div><div class="l">등록 스킬</div></div>
        <div class="metric m2"><div class="v">{n_categories}</div><div class="l">카테고리</div></div>
        <div class="metric m3"><div class="v">{last_updated_short}</div><div class="l">마지막 갱신</div></div>
      </div>
    </header>

    <div class="bar"><div class="barin">
      <div class="search">
        <input id="q" placeholder="스킬 검색  ( / 포커스 · Esc 초기화 )" autocomplete="off">
        <button class="fbtn" id="fbtn" type="button" aria-expanded="false" aria-controls="filters">필터<span class="fnum"></span></button>
        <div class="sorts" id="sorts" role="group" aria-label="정렬">
          <button class="sbtn on" data-sort="default">기본</button>
          <button class="sbtn" data-sort="recent">최신 추가</button>
          <button class="sbtn" data-sort="updated">최근 갱신</button>
        </div>
        <div class="views" role="group" aria-label="보기">
          <button class="vbtn" data-view="card">카드</button>
          <button class="vbtn" data-view="list">목록</button>
        </div>
        <span class="count"><b id="cnt">{total}개</b></span>
      </div>
      <div class="filters" id="filters">
        <div class="chips"><span class="lbl">출처</span><button class="schip on" data-src="all">전체</button>{source_chips}</div>
        <div class="chips"><span class="lbl">카테고리</span>{category_chips}</div>
        <div class="chips"><span class="lbl">등급</span>{grade_chips}</div>
        <div class="chips"><span class="lbl">AI 도구</span>{tool_chips}</div>
      </div>
    </div></div>

    <section class="results hidden" id="results" data-archive="{archive_flag}" data-aliases="{alias_json}">
      <div class="rhead"><h2 id="rtitle">검색 결과</h2><span class="rnote" id="rnote"></span></div>
      <div class="grid" id="rgrid"></div>
    </section>
    {sections}
    <div class="empty hidden">
      <h3>조건에 맞는 스킬이 없어요</h3>
      <p>검색어나 필터를 바꿔보세요. (Esc 로 검색 초기화)</p>
    </div>
    {foot_html}
  </div>
</div>
</div>

<script nonce="{nonce}">{js}</script>
</body>
</html>
"""

SKILL_PAGE = """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no, viewport-fit=cover">
<meta http-equiv="Content-Security-Policy" content="{csp}">
<meta name="robots" content="noindex">
<meta name="format-detection" content="telephone=no">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<meta name="apple-mobile-web-app-title" content="aiskillbox">
<meta name="theme-color" media="(prefers-color-scheme: light)" content="#f5f5f7">
<meta name="theme-color" media="(prefers-color-scheme: dark)" content="#1c1c1e">
<link rel="manifest" href="/static/manifest.json">
<link rel="apple-touch-icon" sizes="180x180" href="/static/apple-touch-icon.png">
<title>{title} · 두근 스킬 도서관</title>
{fonts}
<style nonce="{nonce}">{css}</style>
</head>
<body class="detail">
<!-- iOS 홈 화면 앱의 상태바 블러 방지 띠 (모바일·standalone 에서만 보인다) -->
<div class="status-cover" aria-hidden="true"></div>
<div class="app">
{nav}
<div class="main">
  <header class="topbar">
    <a class="chip-link back-chip" href="{back_url}" data-back>‹ 목록</a>
    <div class="tb-title">스킬 게시글</div>
    <span class="tb-spacer" aria-hidden="true"></span>
  </header>

  <div class="content">
    <article class="post">
      <h1>{title}</h1>
      <div class="pmeta">{meta_chips}</div>
      <p class="slugline">~/.claude/skills/{slug}/SKILL.md</p>
      <div class="pacts">
        <button class="btn primary" id="copy-md" type="button">SKILL.md 복사</button>
        {origin_button}
        <button class="btn" id="copy-link" type="button">링크 복사</button>
        <a class="btn" href="/#chat=skill:{slug}">💬 채팅으로 고도화</a>
      </div>
      {notice_html}
      {callout}
      <section class="sheet"><div class="md">{body_html}</div></section>

      <section class="psec">
        <h2>원본 출처</h2>
        <div class="srcs">{sources_html}</div>
      </section>
      {related_html}

      <div class="post-end">
        <a class="btn primary" href="{back_url}" data-back>‹ 목록으로</a>
        <button class="btn" id="to-top" type="button">↑ 맨 위로</button>
      </div>
    </article>
  </div>
</div>
</div>

<div class="fabs" id="fabs">
  <a class="fab" href="{back_url}" data-back>‹ 목록</a>
  <button class="fab ghost" type="button" id="to-top-fab" aria-label="맨 위로">↑</button>
</div>

<pre id="raw-md" class="hidden">{raw_md}</pre>
<div id="toast"></div>
<script nonce="{nonce}">{js}</script>
</body>
</html>
"""
