# aiskillbox 디자인 = 맥박(MacBox) 컨셉 (2026-12-02)

기준: `~/Developer/guard-app/src/styles/{tokens,app,web}.css` — 같은 값을 `static/tokens.css`(단일 진실)로 가져왔다. 픽셀·네온·Galmuri·도트그리드·스캔라인·하드섀도·글로우 전부 폐기.

## 원칙
- 라이트/다크는 시스템(`prefers-color-scheme`)을 따른다. 색·반경·간격은 **tokens.css 변수만** 쓴다(하드코딩 hex 금지, 등급 뱃지 포함).
- 차가운 회색 바탕(`--page`) 위에 흰 카드(`--surface`, 반경 `--r-l`, `0.5px solid var(--card-line)`, `--shadow`). 본문 14px, `letter-spacing:-0.01em`, 글꼴 `--font`(Pretendard 우선).
- 흐린 회색 금지: 그룹 제목은 `--ink-2` 700, 보조글은 최소 `--ink-3`. 게이지·트랙은 `--track`.
- **상단 blur·반투명 금지.** `.status-cover` 는 불투명 `var(--page)`. topbar 도 불투명 `var(--page)`.
- 버튼: 기본=`--btn-bg`+`--shadow-btn` 반경 `--r-s` 높이 36(폰 44), 주 버튼=`--accent` 배경 `--accent-ink` 글자. 칩/뱃지: `--mute-bg` 또는 의미색 `--ok-bg/--warn-bg/--crit-bg` + `-ink`.
- 입력: 높이 36(폰 44, 16px), `--line-strong` 테두리, 포커스 `--accent`.
- 세그먼트(링크/텍스트/벤치마킹 탭): 회색 트랙 `--mute-bg` 안에 선택 칸만 `--surface`+`--shadow-btn`.
- 모달/시트: `--surface` + `--shadow-pop`, 반경 `--r-l`.
- 이모지 아이콘 대신 **색 타일**(24px 둥근 사각, 흰 글리프/이모지 허용) — 맥박 `.nav-item .tile`.
- 등급: S `--grade-s`, A `--grade-a`, B `--grade-b`, C `--grade-c` (뱃지는 연한 배경 + 진한 글자).

## 내비 지도 (모든 화면 공통)
| 항목 | 경로 | 타일색 |
|---|---|---|
| 수집 | `/` | `#007aff` |
| 도서관 | `/catalog` | `#34c759` |
| 보관함 | `/archive` | `#ff9500` |
| MCP 연결 | `/connect` | `#5856d6` |
| 설정 (메인 `/` 에서만 모달) | `/#settings` | `#8e8e93` |

- **데스크톱(폭 > 720px)**: 왼쪽 사이드바 216px(`--sidebar`) = 브랜드(핑크 그라데이션 마크 대신 `#007aff→#5856d6` 그라데이션 마크 + "aiskillbox") + 위 항목들 + 아래 상태 카드(헬스 요약). 본문은 `.main > .topbar(h1 22px) + .content`.
- **폰(폭 ≤ 720px)**: 사이드바 → 아래 고정 탭 바 4칸: 수집 · 도서관 · MCP · **더보기**. 더보기 = 보관함·최근 수집·상태·설정을 담은 목록 페이지(오른쪽에서 밀려 들어오는 push-in, 왼쪽 위 ‹ 뒤로). 메인 `/` 에서는 `/#more` 로 열린다; 카탈로그·게시글·보관함·연결 화면의 더보기는 `/#more` 링크.
- 게시글(`/skill/<slug>`)은 폰에서 탭 바 대신 push-in 상세처럼: 톱바 ‹ 뒤로(`data-back` 3곳 이상 유지).
- 같은 내비 마크업은 Jinja(index)와 Python(catalog_template)에 각각 있다 — 항목·경로·타일색은 이 표가 단일 진실, 바꾸면 양쪽을 같이.

## 지켜야 할 기존 규약 (테스트가 문자열로 잡는다)
- viewport `maximum-scale=1, user-scalable=no, viewport-fit=cover`, `--safe-top:env(safe-area-inset-top,0px)`(공백 없이), `padding:calc(10px + var(--safe-top))`, `top:var(--topbar-h)`(JS 가 실측), `data-back` ≥3, `class="chip-link back-chip"`, `class="fabs"`, `class="post-end"`.
- `[hidden]{display:none !important}`, `?v={{ build_id }}` 캐시 무효화, 카탈로그 CSP(nonce, default-src 'none' — 외부 CSS/폰트 `<link>` 는 `FONT_LINKS` 가 허용하는 것만, 토큰은 tokens.css 를 읽어 인라인).
- `<meta name="theme-color">` 는 둘: `#f5f5f7`(light) / `#1c1c1e`(dark) 를 `media="(prefers-color-scheme: …)"` 로. `apple-mobile-web-app-status-bar-style` = default.
- `oauth_consent.html` 의 "읽기 전용" 고지 문구는 그대로.
