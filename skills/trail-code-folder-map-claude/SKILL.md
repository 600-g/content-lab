---
name: trail-code-folder-map-claude
description: 이 스킬은 **Trail-code**(구 Graft)로 프로젝트 폴더 구조를 지도 한 장처럼 정리하고, 반복되는 작업 노하우를 저장해 **클로드 코드**가 파일을 바로 찾고 같은 실수를 반복하지 않게 만드는 스킬입니다.
origin: content-lab
created: 2026-10-29
grade: S
difficulty: 초급
category: 개발
ai_tools: ["Claude", "Claude Code"]
sources:
  - https://drive.google.com/file/d/1ui0DFWdURb6VpgaCmM_AX2-LKTmuDWn4/view?mcp_token=eyJwaWQiOjUwMTI0MzYsInNpZCI6MTEwNTM1MzMzNSwiYXgiOiI4YTdiZmMzMjAwZDgwZDEwMGZlZmRjMmY5NWY2MDgzNyIsInRzIjoxNzkzMjAzOTIxLCJleHAiOjE3OTU2MjMxMjF9.GWCZDzck0ZhKoTA5-SOVnPXRKNbtHrX-dPSWUWHe7sc&fbclid=PAVERFWAVO_idleHRuA2FlbQIxMABwZG9mAmZkaWQWURJ22oV8aKtAm_hmERNaG5peBUsbU3NydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp4aYqTJmkxUWjI-Jh3yIhFnt7KK5dx807vZwrhCrX1BQ7Y_QcxRPCKGlIe91_aem_Q9E8UOENxBZBPPaWXIPImw
---

# 폴더를 지도 한 장으로 정리

💡 이 스킬은 **Trail-code**(구 Graft)로 프로젝트 폴더 구조를 지도 한 장처럼 정리하고, 반복되는 작업 노하우를 저장해 **클로드 코드**가 파일을 바로 찾고 같은 실수를 반복하지 않게 만드는 스킬입니다.

## 이게 뭔가요?

깃허브에서 지금 터지고 있는 AI 에이전트 툴 4개 중 하나가 **Trail-code**(구 Graft)입니다. 이름이 바뀌어도 `graft` 명령어는 그대로 작동하며, 저장소는 `github.com/trailhq/Trail-Code`입니다. 전부 무료 오픈소스이고 클로드 코드에 붙여서 씁니다. 4개 툴을 한눈에 보면 다음과 같습니다.

| 툴 | 한 줄 | 이럴 때 | 라이선스 |
|---|---|---|---|
| **Trail-code** | 폴더 지도 + 작업 노하우 저장 | 클로드가 파일 찾느라 헤맬 때 | MIT |
| Agency Agents | 분야별 AI 직원 약 300명 | 전문가한테 맡기고 싶을 때 | MIT |
| Codebase Memory | 프로젝트 관계도 기억 | 고치다 다른 데가 망가질 때 | MIT |
| OpenMontage | 주제 → 완성 영상 | 영상 제작을 통째로 맡길 때 | AGPL-3.0 |

이 중 **Trail-code**는 내 AI 자동화 폴더를 지도 한 장으로 정리해줘서, 클로드 코드가 바로 찾아갈 수 있게 해주는 툴입니다. 공통 준비물은 **클로드 코드 · Node.js · Git**이며, 없는 게 있으면 클로드 코드한테 "이거 설치돼 있는지 확인하고 없으면 설치해줘"라고 시키면 됩니다. 폴더 지도와 노하우는 전부 내 컴퓨터에만 저장되고 API 키도 필요 없어서 💰 유료 결제가 전혀 필요 없습니다.

코딩 프로젝트가 있다면 Trail-code 또는 Codebase Memory 중 하나부터 시작하는 걸 추천합니다(둘 다 '지도' 역할이라 하나만 써도 충분). 콘텐츠 제작이 목적이면 Agency Agents → OpenMontage 순서로 시작하면 됩니다.

## 따라하기

1. **설치하기** — 터미널에 아래 명령어를 그대로 붙여넣습니다.

```
npm install -g @trailhq/trail-code

trail init
```

   `trail init`을 실행하면 자동으로 다음을 처리합니다.
   - 어떤 AI에 연결할지 묻기
   - 폴더 지도 만들기
   - 노하우 저장 폴더(`.trail`) 만들기
   - 클로드 코드에 연결(MCP·상태표시줄·훅)

   클로드 코드만 연결하고 싶으면 `trail init --agents claude`, 실제로 적용하기 전에 미리보기만 하고 싶으면 `trail init --dry-run`을 씁니다.

   설치는 아래 두 가지 중 편한 걸로 하면 됩니다.
   - 각 명령어를 터미널에 직접 붙여넣기
   - 클로드 코드에 "[깃허브 주소] 이거 설치해줘"라고 말하기 (권한 확인 창이 뜨면 내용 확인 후 허용)

   설치 후엔 **클로드 코드를 재시작**해야 새로 붙인 도구를 인식합니다.

2. **구조 파악시키기** — 아래 프롬프트를 클로드 코드에 그대로 입력합니다.

```
이 프로젝트 지도 보고, 주문 엑셀을 정리하는 코드가 어디 있는지랑 그게 어떤 파일들이랑 연결돼 있는지 설명해줘.
```

3. **노하우 저장하기** — 같은 실수를 반복하지 않도록 아래처럼 터미널에서 직접 기록합니다.

```
trail note "상품 사진은 항상 1080×1350으로 저장, 파일명은 상품코드_컬러"
```

## 활용 예시

- 수십 개의 스크립트가 섞인 자동화 폴더에서 "주문 처리 로직이 어디 있냐"고 물으면 → Trail-code가 만든 지도를 참조해 클로드 코드가 정확한 파일과 연결 관계를 바로 짚어줌
- 상품 이미지 규격처럼 매번 까먹는 규칙을 `trail note`로 한 번 저장해두면 → 다음에 같은 작업을 시킬 때 클로드 코드가 그 규칙을 다시 참고해 실수를 줄임
- 처음 합류한 협업자나 다른 AI 에이전트가 프로젝트 구조를 모를 때 → "이 프로젝트 지도 보고 설명해줘" 한 줄로 전체 구조를 빠르게 파악시킬 수 있음

## 주의사항

- 프로젝트 자체 공식 테스트(통제 테스트 162회) 기준으로 응답 시간 60%↓, 비용 32%↓, 도구 호출 46%↓, 정확도는 동일하게 유지됐습니다.
- SWE-bench 50문제 테스트에서는 해결 문제 수가 27개 → 33개로 늘었고, 전체 토큰 23%↓, 소요 시간 32%↓를 기록했습니다.
- 위 수치는 개발팀이 직접 측정한 결과라, 내 프로젝트에서는 다를 수 있으니 참고용으로만 보는 게 좋습니다.
- 폴더 지도와 노하우 데이터는 로컬에만 저장되지만, 설치 후 재시작을 하지 않으면 클로드 코드가 새 도구를 인식하지 못하니 꼭 재시작합니다.

## 출처

- [https://drive.google.com/file/d/1ui0DFWdURb6VpgaCmM_AX2-LKTmuDWn4/view?mcp_token=eyJwaWQiOjUwMTI0MzYsInNpZCI6MTEwNTM1MzMzNSwiYXgiOiI4YTdiZmMzMjAwZDgwZDEwMGZlZmRjMmY5NWY2MDgzNyIsInRzIjoxNzkzMjAzOTIxLCJleHAiOjE3OTU2MjMxMjF9.GWCZDzck0ZhKoTA5-SOVnPXRKNbtHrX-dPSWUWHe7sc&fbclid=PAVERFWAVO_idleHRuA2FlbQIxMABwZG9mAmZkaWQWURJ22oV8aKtAm_hmERNaG5peBUsbU3NydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp4aYqTJmkxUWjI-Jh3yIhFnt7KK5dx807vZwrhCrX1BQ7Y_QcxRPCKGlIe91_aem_Q9E8UOENxBZBPPaWXIPImw](https://drive.google.com/file/d/1ui0DFWdURb6VpgaCmM_AX2-LKTmuDWn4/view?mcp_token=eyJwaWQiOjUwMTI0MzYsInNpZCI6MTEwNTM1MzMzNSwiYXgiOiI4YTdiZmMzMjAwZDgwZDEwMGZlZmRjMmY5NWY2MDgzNyIsInRzIjoxNzkzMjAzOTIxLCJleHAiOjE3OTU2MjMxMjF9.GWCZDzck0ZhKoTA5-SOVnPXRKNbtHrX-dPSWUWHe7sc&fbclid=PAVERFWAVO_idleHRuA2FlbQIxMABwZG9mAmZkaWQWURJ22oV8aKtAm_hmERNaG5peBUsbU3NydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp4aYqTJmkxUWjI-Jh3yIhFnt7KK5dx807vZwrhCrX1BQ7Y_QcxRPCKGlIe91_aem_Q9E8UOENxBZBPPaWXIPImw)
