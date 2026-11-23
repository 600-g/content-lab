---
name: claude-code-replica-skill-app-cloning
description: 이 스킬은 **Claude Code**에 레플리카 스킬 11개를 설치해서 유료 앱을 화면 분석부터 실배포까지 **/replica-recon → /replica-deploy** 순서로 단계별 복제하는 스킬입니다.
origin: content-lab
created: 2026-10-10
grade: S
difficulty: 중급
category: 개발
ai_tools: ["Claude", "Claude Code"]
sources:
  - https://shimteamjjang.vercel.app/clone?fbclid=PAVERFWAU2B8RleHRuA2FlbQIxMABwZG9mAmZkaWQWUP87wl5BWM2Z0lyusvQsNW7reXSSknNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp_KxBN0CtRypIajtq7j26D0xmTgdH3GnBKstXmdcE3k5c47Cb49T9OJ2i3Pm_aem_gu7pzoRIA4HazPso4Y0QFA
---

# 클로드 코드로 앱 복제하기

💡 이 스킬은 **Claude Code**에 레플리카 스킬 11개를 설치해서 유료 앱을 화면 분석부터 실배포까지 **/replica-recon → /replica-deploy** 순서로 단계별 복제하는 스킬입니다.

## 이게 뭔가요?

돈 주고 쓰던 앱을 그대로 베끼는 게 아니라, 그 앱이 "어떻게 만들어져 있는지"를 뜯어보고 내 버전으로 처음부터 다시 쌓아 올리는 11개 명령어 세트입니다. `Jakeschincariol/replica-skill` 저장소를 Claude Code에 설치하면 화면 구조 분석, 기술 스택 결정, 디자인 리스킨, 화면 재구현, 백엔드 연결, 테스트, 원본과의 차이 비교, 사용자 불만 분석, 브랜딩 교체, 런칭 카피 작성, 배포 전 최종 점검까지 한 사이클이 명령어로 쪼개져 있습니다.

핵심은 **원본 코드를 복사하는 게 아니라 원본의 구조·흐름·기능을 분석해서 새로 설계**한다는 점입니다. 그래서 `/replica-diff`로 저작권·기능 누락을 체크하고, `/replica-deploy`에서 원래 앱의 이름·색이 남아 있으면 배포를 막는 안전장치가 들어 있습니다.

💰 유료 필요: Claude Code (Claude Max 또는 Pro 구독)
✅ 무료 대안: 없음 — 이 스킬은 Claude Code 전용으로 설계되어 다른 도구로 대체 불가

## 따라하기

1. **Claude Code를 켠다** — 터미널에서 `claude` 실행
2. **설치 명령 붙여넣기** — 아래 두 줄을 그대로 입력

```
https://github.com/Jakeschincariol/replica-skill
install skill
```

   한국어로 "스킬 설치해"라고 입력해도 동일하게 동작합니다. 2026-10-09 기준 직접 테스트해 보니 저장소를 받아 11개 스킬을 `~/.claude/skills/`에 설치했습니다.

3. **아래 11개 명령어를 순서대로 사용**한다 (용도는 표 참고)

| 명령 | 하는 일 |
|---|---|
| `/replica-recon` | 앱을 뜯어봐요. 화면·흐름(뭘 누르면 어디로 가나)·데이터 구조·기능 목록. 여기에 앱 주소를 넣고 시작 |
| `/replica-architect` | 무엇으로 만들지(기술·데이터베이스·API) 정해요 |
| `/replica-design` | 색·글꼴·간격·버튼 모양을 내 것으로 다시 만들어요 |
| `/replica-build` | 화면을 하나씩 다시 만들어요 |
| `/replica-backend` | 로그인·결제·이메일 같은 뒤쪽 기능을 붙여요 |
| `/replica-test` | 모든 흐름을 눌러 보며 버그를 잡아요 |
| `/replica-diff` | 원래 앱과 비교해 얼마나 같은지, 뭐가 빠졌는지 알려줘요 |
| `/replica-entrepreneur` | 실제 사용자 리뷰에서 제일 싫어하는 것을 뽑아 고칠 목록과 내 앱의 내세울 점으로 만들어요 |
| `/replica-brand` | 이름·색·로고 방향을 내 것으로 바꾸고 원래 앱 흔적을 찾아요 |
| `/replica-launch` | 소개 페이지·가격·앱스토어 문구를 써요 |
| `/replica-deploy` | 점검을 통과하면 내 도메인에 올려요. 원래 앱 이름·색이 남아 있으면 여기서 멈춰요 |

4. **처음엔 앱 전체가 아니라 기능 하나만** — 내가 매일 쓰는 기능 하나(예: 일정 잡기)를 골라서 `/replica-recon` → `/replica-build` 두 단계만 먼저 돌려 본다
5. 전체 복제를 할 생각이 없는 앱이라도 `/replica-entrepreneur`만 따로 돌려서 그 앱 사용자들이 뭘 싫어하는지 정리해 볼 수 있다

## 활용 예시

- 매달 구독료를 내던 일정관리 앱이 있을 때 → `/replica-recon [앱 URL]`로 화면·흐름을 분석 → `/replica-build`로 "일정 추가" 화면 하나만 먼저 재구현 → 핵심 기능이 돌아가는지 확인 후 나머지 화면 확장
- 경쟁 서비스를 만들기 전 리서치가 필요할 때 → 복제할 생각 없이 `/replica-entrepreneur`만 실행 → 그 앱의 실제 사용자 리뷰에서 불만 포인트를 뽑아 내 제품 기획에 반영
- 복제본을 실제로 출시하기 전 → `/replica-diff`로 원본과 기능·디자인 차이를 점검하고 `/replica-brand`로 이름·색·로고를 교체 → `/replica-deploy` 실행 시 원본 흔적이 남아 있으면 자동으로 배포가 중단되는지 확인

## 💡 아이디어

- 사이드 프로젝트로 특정 유료 SaaS의 핵심 기능 하나만 복제해서 더 저렴한 대체 서비스로 출시하는 방식의 MVP 검증 루트로 활용 가능
- `/replica-entrepreneur` 단독 실행만으로도 경쟁사 리뷰 분석 리포트를 뽑아낼 수 있어, 복제 목적이 아니더라도 시장 조사 도구로 재사용 가능

## 주의사항

- 앱 전체를 한 번에 복제하려 하면 범위가 커져 실패하기 쉽다 — 매일 쓰는 기능 하나부터 `/replica-recon` → `/replica-build`로 시작할 것
- `/replica-deploy` 단계에서 원래 앱의 이름·색이 남아 있으면 배포가 자동으로 멈춘다 — 이 경고가 뜨면 `/replica-brand`를 다시 돌려야 한다
- 저작권·상표 문제는 코드 복사가 아니어도 로고·이름·색상 등 브랜드 요소를 그대로 쓰면 발생할 수 있으니 `/replica-diff`와 `/replica-brand` 결과를 반드시 확인할 것

## 출처

- [https://shimteamjjang.vercel.app/clone?fbclid=PAVERFWAU2B8RleHRuA2FlbQIxMABwZG9mAmZkaWQWUP87wl5BWM2Z0lyusvQsNW7reXSSknNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp_KxBN0CtRypIajtq7j26D0xmTgdH3GnBKstXmdcE3k5c47Cb49T9OJ2i3Pm_aem_gu7pzoRIA4HazPso4Y0QFA](https://shimteamjjang.vercel.app/clone?fbclid=PAVERFWAU2B8RleHRuA2FlbQIxMABwZG9mAmZkaWQWUP87wl5BWM2Z0lyusvQsNW7reXSSknNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp_KxBN0CtRypIajtq7j26D0xmTgdH3GnBKstXmdcE3k5c47Cb49T9OJ2i3Pm_aem_gu7pzoRIA4HazPso4Y0QFA)
