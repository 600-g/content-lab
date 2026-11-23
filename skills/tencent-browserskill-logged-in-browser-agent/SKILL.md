---
name: tencent-browserskill-logged-in-browser-agent
description: **BrowserSkill**(텐센트, MIT)은 Claude Code·Codex·Cursor 같은 AI 에이전트가 **내가 이미 로그인해 둔 크롬·엣지**로 웹페이지 읽기·폼 입력·긴 스크린샷·느린 요청 추적을 하게 해 주는 `bsk` CLI + 브라우저 확장이다. 작업은 따로 뜨는 **에이전트 창**에서 돌아가 내 작업을 방해하지 않는다.
origin: content-lab
created: 2026-10-24
grade: A
difficulty: 중급
category: 자동화
ai_tools: ["Claude Code", "Codex", "Cursor"]
sources:
  - https://yeongseon.kr/archive/3d8d86104de2801eb0c7fc59e09a6344.html?fbclid=PAVERFWAUlrntleHRuA2FlbQIxMABwZG9mAmZkaWQWUPMGrgd2AmXWvAKPDrWRqt2sU1003nNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp2bqxqhYJw5zRrbt5RoIvH0b3ff_pK_a8_FKxBaHgBg0Rq8T-g5s0q7tKqIb_aem_1DQmyJyVTQ9sw_LU83Zg3Q
  - https://github.com/Tencent/BrowserSkill
---

# 로그인된 내 브라우저를 AI에게 맡기기

💡 **BrowserSkill**(텐센트, MIT)은 Claude Code·Codex·Cursor 같은 AI 에이전트가 **내가 이미 로그인해 둔 크롬·엣지**로 웹페이지 읽기·폼 입력·긴 스크린샷·느린 요청 추적을 하게 해 주는 `bsk` CLI + 브라우저 확장이다. 작업은 따로 뜨는 **에이전트 창**에서 돌아가 내 작업을 방해하지 않는다.

## 이게 뭔가요?

헤드리스 브라우저 자동화는 사내 위키·관리자 페이지처럼 로그인이 필요한 곳에서 막힌다. BrowserSkill은 평소 쓰는 브라우저의 로그인 상태를 그대로 빌려 쓴다. 구성은 세 가지다.

| 구성 | 역할 |
|---|---|
| `bsk` CLI (데몬 포함) | 에이전트가 셸에서 부르는 명령. macOS(애플 실리콘·인텔)·Linux·Windows |
| 브라우저 확장 | 크롬·엣지(Chromium 125+)에 설치. CLI 와 로컬 연결 |
| 스킬 `browser-skill` | 에이전트에게 사용법을 가르치는 파일. `bsk install-skill` 로 설치 |

할 수 있는 일:

- 로그인된 계정으로 문서 읽기·사내 검색·폼 작성
- 페이지 텍스트·컨트롤 확인, 클릭·입력, 탭 관리, 화면/전체 페이지 스크린샷, 파일 업·다운로드
- **웹 디버깅**: 동작과 네트워크 요청·응답 본문·콘솔·화면 변화를 연결해 느린 API·중복 요청을 찾고, 요청 재생으로 가설 검증
- 표·목록을 열 이름 포함 JSON/CSV 로 추출, 탭 하나를 무음 MP4 로 녹화, 요소가 나타날 때까지 대기
- 서버의 에이전트와 내 컴퓨터의 브라우저를 짝지어 원격으로도 사용

깃허브 스타 약 9,500개, 최신 CLI `cli-v0.3.3`(2026-10 확인).

✅ 무료: MIT 오픈소스. 쓰는 에이전트의 구독만 있으면 된다

## 따라하기

### 1. 에이전트에게 설치 맡기기 (가장 쉬움)

Claude Code 에 그대로 붙여 넣는다.

```text
Set up browser-skill on this machine by following https://raw.githubusercontent.com/Tencent/BrowserSkill/main/AGENT_INSTALL.md
```

CLI 설치, 스킬 설치, 연결 점검, 첫 작업까지 진행한다. **브라우저 확장만은 직접** 설치한다: [크롬 웹 스토어](https://chromewebstore.google.com/detail/hhcmgoofomhgciiibhipgmgkgnoenaoi) · [엣지 애드온](https://microsoftedge.microsoft.com/addons/detail/browserskill/emacgiaaaiojkkpkddmmdfhmokgmnikg)

### 2. 직접 설치

```bash
# CLI (macOS / Linux)
curl -fsSL https://raw.githubusercontent.com/Tencent/BrowserSkill/main/install.sh | sh
export PATH="${BSK_INSTALL_DIR:-$HOME/.local/bin}:$PATH"
bsk --version
```

Windows PowerShell 은 `irm https://raw.githubusercontent.com/Tencent/BrowserSkill/main/install.ps1 | iex`.

확장을 설치하고 팝업에서 **로컬 연결을 켠다.** 그다음 스킬을 깐다.

```bash
bsk install-skill                          # 스페이스로 에이전트 선택 → 엔터
bsk install-skill --harness cursor --json  # 비대화식
bsk install-skill --list                   # 지원 대상과 경로
bsk doctor                                 # 연결 점검 — 확장에 Connected 가 떠야 함
```

`bsk doctor` 통과는 연결만 확인한다. **새 에이전트 세션을 열어** `browser-skill` 이 보이는지 따로 확인한다.

### 3. 첫 작업

```text
Use browser-skill to open https://example.com, summarize the page, and end the browser session when finished.
```

슬래시 명령을 지원하는 도구에서는 `/browser-skill` 로도 부른다.

### 4. CLI 로 직접 돌려 보기

```bash
bsk session start --json                       # session_id 를 받아 둔다
bsk navigate https://example.com --session <id>
bsk observe --session <id>
bsk screenshot --session <id> --out example.png
bsk session stop <id>                          # 실패했어도 꼭 종료
```

브라우저가 여러 개 연결돼 있으면 `session start --browser <이름>` 으로 고른다.

## 활용 예시

- **사내 관리자 페이지 정리**: "browser-skill 로 관리자 페이지 주문 목록을 열고 이번 주 환불 건만 CSV 로 뽑아줘" — 로그인 상태 그대로 표를 추출
- **느린 화면 원인 찾기**: "이 페이지 로딩이 느린데, 요청 타이밍을 보고 가장 느린 API 와 중복 호출을 찾아줘" — 요청·응답·콘솔을 증거로 정리
- **긴 페이지 캡처**: 전체 페이지 스크린샷으로 경쟁사 랜딩 페이지 보관
- **작업 녹화**: 폼 작성 과정을 MP4 로 남겨 팀 매뉴얼에 첨부
- **원문의 다른 두 도구와 함께**: 웹 자료 수집은 BrowserSkill, 보안 점검은 `cloudflare-security-audit-skill`, 수집한 문서 검색은 `tencent-weknora-rag-knowledge-base` 로 나눈다. WeKnora 에이전트도 이 확장을 통해 내 브라우저를 조작한다

## 주의사항

- **내 로그인 계정으로 실제 동작한다.** 결제·삭제·발송 같은 되돌릴 수 없는 작업은 지시에 "실행 전에 확인받아"를 넣는다
- 로그인·인증 단계는 사람이 넘겨받아 처리하는 구조다
- 이미 떠 있던 에이전트는 새 PATH 를 모른다 — `bsk` 를 못 찾으면 에이전트를 재시작
- 페이지가 네이티브 팝업을 열면 크롬 창이 잠깐 앞으로 올 수 있다(확장 API 한계)
- 기존 탭은 명시적으로 빌려 쓰고 작업 끝에 돌려준다. 세션을 안 닫으면 빌린 탭이 남는다
- 버전·스타 수는 2026-10 기준

## 출처

- [원문 소개글 (yeongseon.kr)](https://yeongseon.kr/archive/3d8d86104de2801eb0c7fc59e09a6344.html)
- [https://github.com/Tencent/BrowserSkill](https://github.com/Tencent/BrowserSkill)
