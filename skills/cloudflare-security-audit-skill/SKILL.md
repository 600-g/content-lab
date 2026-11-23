---
name: cloudflare-security-audit-skill
description: **security-audit**(클라우드플레어, MIT)은 코딩 에이전트를 보안 감사관으로 바꾸는 스킬이다. `npx skills add` 한 줄로 깔고 "security audit this codebase"라고 하면 정찰→헌팅→반박 검증→구조화 기록→독립 재검증→보고서 6단계로 돌아, **검증된 취약점만** `REPORT.md`·`findings.json` 으로 남긴다.
origin: content-lab
created: 2026-10-24
grade: S
difficulty: 중급
category: 개발
ai_tools: ["Claude Code", "Codex", "Cursor"]
sources:
  - https://yeongseon.kr/archive/3d8d86104de2801eb0c7fc59e09a6344.html?fbclid=PAVERFWAUlrntleHRuA2FlbQIxMABwZG9mAmZkaWQWUPMGrgd2AmXWvAKPDrWRqt2sU1003nNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp2bqxqhYJw5zRrbt5RoIvH0b3ff_pK_a8_FKxBaHgBg0Rq8T-g5s0q7tKqIb_aem_1DQmyJyVTQ9sw_LU83Zg3Q
  - https://github.com/cloudflare/security-audit-skill
  - https://blog.cloudflare.com/build-your-own-vulnerability-harness
---

# 코드베이스 보안 감사 한 줄로 돌리기

💡 **security-audit**(클라우드플레어, MIT)은 코딩 에이전트를 보안 감사관으로 바꾸는 스킬이다. `npx skills add` 한 줄로 깔고 "security audit this codebase"라고 하면 정찰→헌팅→반박 검증→구조화 기록→독립 재검증→보고서 6단계로 돌아, **검증된 취약점만** `REPORT.md`·`findings.json` 으로 남긴다.

## 이게 뭔가요?

클라우드플레어가 사내 취약점 탐지 시스템의 출발점이 된 스킬을 공개한 것이다(블로그 "Build your own vulnerability harness"). AI 에게 "보안 점검해줘"라고만 하면 그럴듯한 오탐이 쏟아지는데, 이 스킬은 **찾은 에이전트와 검증하는 에이전트를 분리**해 반박에서 살아남은 것만 확정한다.

| 단계 | 하는 일 | 산출물 |
|---|---|---|
| 1. 정찰 | 구조·신뢰 경계·입력 지점 지도 | `architecture.md`, `coverage-ledger.json` |
| 2. 헌팅 | 격리된 헌터들이 커버리지 단위별로 공격 시도, 비평가가 빈틈 지적 | 후보 목록 |
| 3. 후보 검증 | 새 검증자가 각 후보를 **반박**하려 시도 | — |
| 4. 구조화 | `confirmed` / `needs_validation` / `rejected` 기록, 스키마 검증 | `findings.json` |
| 5. 독립 재검증 | 다른 에이전트가 소스 근거를 다시 확인 | — |
| 6. 보고 | 검증된 기록에서 보고서 생성 | `REPORT.md`, `FINDINGS-DETAIL.md`, `NEEDS-VALIDATION.md` |

공격 유형 문서가 영역별로 들어 있다: 웹 프로토콜·인증, 클라이언트(DOM·프로토타입 오염), **AI·LLM(프롬프트 인젝션·도구 남용)**, 공급망·릴리스, 클라우드·IaC, RPC·메시징, 자원 고갈, 테넌트 격리, 데스크톱·모바일·로컬 IPC, 메모리 안전성.

깃허브 스타 약 42,000개(2026-10 확인).

💰 유료 필요: 병렬 서브에이전트를 많이 띄우므로 사용량이 크다. Claude Code 라면 Max 권장
✅ 무료 대안: 스킬 자체는 MIT 무료

## 따라하기

### 1. 준비물

- 도구 사용·**병렬 서브에이전트**를 지원하는 코딩 에이전트(Claude Code 등)
- Node.js — 검증 스크립트(`validate-findings.cjs`, `validate-coverage-ledger.cjs`)용
- (선택) 대상 코드를 실제로 빌드·실행해 확인하려면 **OS 수준 샌드박스**(외부 네트워크 차단·허용된 경로만 쓰기·자원 제한). 없으면 실행이 필요한 건은 `needs_validation` 으로 남긴다

### 2. 설치

```bash
# 이 프로젝트에만
npx skills add https://github.com/cloudflare/security-audit-skill --skill security-audit

# 모든 프로젝트에서 (사용자 전역)
npx skills add https://github.com/cloudflare/security-audit-skill --skill security-audit --global
```

에이전트 지정·비대화식 옵션은 `npx skills --help`. 설치 후 에이전트를 다시 연다.

### 3. 실행

감사할 저장소에서 에이전트를 열고 말한다.

```text
security audit this codebase
```

```text
find security vulnerabilities in ./src
```

```text
do a security review, output to ~/audits/my-project
```

출력 폴더를 안 정하면 `~/security-audit-skill/<저장소이름>/run-<N>` 에 쌓인다. 대상 저장소 안에는 **git 이 무시하는 폴더를 직접 지정했을 때만** 쓴다.

### 4. 결과 읽기

1. `REPORT.md` — 요약과 확정 취약점
2. `FINDINGS-DETAIL.md` — 소스 추적·재현 근거
3. `NEEDS-VALIDATION.md` — "이 사실 하나만 확인되면 확정" 상태의 건. 사람이 확인할 목록

### 5. 한 번 더 돌리기

같은 저장소에 다시 돌리면 이전 기록을 이어받아 **빈 곳만** 노린다. 공식 테스트에서 1회 실행은 반복 실행 전체 발견의 약 절반만 찾았다. 중요한 코드는 2~3회 돌린다.

## 활용 예시

- **배포 전 점검**: 결제·로그인이 붙은 웹앱을 출시하기 전에 `security audit this codebase` → 확정 건부터 수정
- **AI 기능이 붙은 서비스**: LLM 챗봇·에이전트 도구 연결 코드를 대상으로 프롬프트 인젝션·도구 남용 유형 집중 점검("focus on AI-and-LLM attack classes")
- **질문만 할 때**: "이 업로드 핸들러 경로 조작 위험 있어?"처럼 묻으면 보고서 없이 **안내 모드**로 답한다
- **수정 확인**: 고친 뒤 같은 출력 폴더로 다시 돌려 해당 건이 사라졌는지, 바뀐 코드에서 새 건이 생겼는지 확인
- **원문의 다른 두 도구와 함께**: 브라우저 자동화는 `tencent-browserskill-logged-in-browser-agent`, 사내 문서 검색은 `tencent-weknora-rag-knowledge-base`

## 주의사항

- **남의 코드·서비스에 쓰지 않는다.** 내 저장소나 점검 권한을 받은 대상만
- 확정(`confirmed`)은 실제 경계 실패가 소스로 증명된 것만이다. "다른 방어층이 막고 있는 빈틈"은 취약점이 아니라 강화 메모로 분류된다
- 심각도는 체크리스트 위반이 아니라 **가능성 × 영향**으로 매긴다
- 샌드박스 없이 대상 코드를 실행하게 시키지 않는다 — 감사 대상 코드가 악성일 수도 있다
- 서브에이전트를 많이 띄워 사용량 한도가 빨리 찬다. 큰 저장소는 폴더 단위로 나눠 돌린다
- 스타 수는 2026-10 기준

## 출처

- [원문 소개글 (yeongseon.kr)](https://yeongseon.kr/archive/3d8d86104de2801eb0c7fc59e09a6344.html)
- [https://github.com/cloudflare/security-audit-skill](https://github.com/cloudflare/security-audit-skill)
- [https://blog.cloudflare.com/build-your-own-vulnerability-harness](https://blog.cloudflare.com/build-your-own-vulnerability-harness)
