---
name: claude-work-automation-prompt-pack
description: Claude를 활용한 업무 자동화의 핵심 전략을 제공합니다. 하나의 범용 프롬프트로 자료 조사, 문서 작성, 코드 수정 등 복잡한 업무를 끝까지 맡기고, 이와 함께 업무 정의부터 실행, 보고, 오류 처리, 지속 관리까지 8단계로 나눠 체계적으로 자동화를 구축하는 방법을 안내합니다. Claude의 Projects, Memory, Code 등 다양한 기능을 활용한 실전 프롬프트 예시도 포함되어 있습니다.
origin: content-lab
created: 2026-10-17
grade: S
difficulty: 중급
category: 자동화
ai_tools: ["Claude", "Claude Code"]
sources:
  - https://adu-claude-work-guide.vercel.app/?fbclid=PAVERFWAVAEvBleHRuA2FlbQIxMABwZG9mAmZkaWQWUQfQhhJRzxmL1ymgxBRnt1o13Ea6cXNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp0ECqlZFaieZu_ZHSVsVoTXELpJqc-n8T5Lu_HciKakZVQQaVPXapKYNAP4Z_aem_WYVwIry-NbrPhGcGYTaqKQ
  - https://every-ai-guides.vercel.app/posts/claude-automation-prompts-8?from=dm&fbclid=PAVERFWAVRH89leHRuA2FlbQIxMABwZG9mAmZkaWQWURSX6R21reM9Drhq0j7CpvsdFNe8THNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp2aOk3vmflGaEO9ZIv_Yp1Cq-fHg47zghhH8zTbUQXLIO1mn-oP3PdlMcibq_aem_lX2kGCitJD7nR8UcrHmbVQ
originals:
  - claude-work-automation-prompt-pack | 클로드에 업무 통째로 맡기기 | https://adu-claude-work-guide.vercel.app/?fbclid=PAVERFWAVAEvBleHRuA2FlbQIxMABwZG9mAmZkaWQWUQfQhhJRzxmL1ymgxBRnt1o13Ea6cXNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp0ECqlZFaieZu_ZHSVsVoTXELpJqc-n8T5Lu_HciKakZVQQaVPXapKYNAP4Z_aem_WYVwIry-NbrPhGcGYTaqKQ
  - claude-task-automation-8-prompts | 클로드 8단계 업무 자동화 프롬프트 | https://every-ai-guides.vercel.app/posts/claude-automation-prompts-8?from=dm&fbclid=PAVERFWAVRH89leHRuA2FlbQIxMABwZG9mAmZkaWQWURSX6R21reM9Drhq0j7CpvsdFNe8THNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp2aOk3vmflGaEO9ZIv_Yp1Cq-fHg47zghhH8zTbUQXLIO1mn-oP3PdlMcibq_aem_lX2kGCitJD7nR8UcrHmbVQ
---

# 클로드 업무 자동화 완전 정복

## 이게 뭔가요?
ADU가 2026.10.17 기준으로 정리한 Claude 업무 자동화 가이드입니다. 이 스킬은 Claude에게 여러 단계가 필요한 업무를 끝까지 맡기고 체계적으로 관리하는 두 가지 핵심 접근법을 제시합니다.

**1. 범용 업무 실행·검수 프롬프트:** 자료 조사, 문서 작성, 파일 정리, 코드 수정 등 복합적인 작업을 Claude에게 '계획 설명'이 아닌 '실제 완성'까지 맡기는 범용 프롬프트입니다. 대괄호 6칸만 채워 쓰는 강력한 템플릿과 8가지 실행 규칙을 포함합니다.

**2. 8단계 업무 자동화 구축 프롬프트:** '이거 자동화해줘' 식의 단편적인 명령을 넘어, 업무 정의부터 시작 조건 설정, 자료 수집, 실행, 보고서 작성, 오류 처리, 사람의 개입 최소화, 주기적 점검에 이르는 자동화의 전 과정을 8가지 명확한 역할로 나누어 순서대로 구축하는 방법을 제공합니다.

주요 AI 도구로는 **Claude** 자체와 **Claude Code**가 활용되며, 실행 도구로는 **Apps Script**, **Zapier** 등이 함께 제시됩니다. 작업 폴더나 파일을 다루는 요청은 **Claude Code**나 데스크톱 앱처럼 실제로 파일에 접근할 수 있는 환경에서 시작해야 합니다. 일부 기능(Artifacts 데이터 저장, Claude in Chrome, 예약 작업, Zapier 고급 기능)은 💰 **유료 플랜이 필요**할 수 있습니다. ✅ 무료로 쓸 수 있는 기능은 일반 웹 채팅의 Projects/Memory/Artifacts 생성, Zapier의 무료 티어, Apps Script 등이 있습니다. 유료 전용 기능이 필요한 항목은 각 섹션에 표시했습니다.

## 따라하기
Claude를 활용한 업무 자동화는 크게 두 가지 방식으로 접근할 수 있습니다. 복합적인 단일 업무를 한 번에 맡기려면 범용 실행·검수 프롬프트를, 반복적인 업무 프로세스를 체계적으로 구축하려면 8단계 가이드를 따르세요.

### 1. 복잡한 업무를 한 번에 맡기는 범용 실행·검수 프롬프트
아래 프롬프트의 대괄호 6칸을 내 업무에 맞게 채우고, 작업할 자료와 함께 Claude에 넣으세요. 이 프롬프트는 자료를 읽고 결과물을 만든 뒤 검수하고 수정하는 과정까지 요청합니다. 중간에 멈춰도 `checks.md`(완료 기준별 확인)와 `progress.md`(현재 상태·다음 행동)가 남아 이어갈 수 있습니다.

```
당신은 요청받은 일을 실제 결과물로 완성하는 실행 담당자입니다.
아래 요청을 읽고 자료 확인부터 작업, 검수, 필요한 수정까지 진행하세요. 계획이나 방법 설명만으로 끝내지 마세요.

[내가 맡길 일]
여기에 끝내고 싶은 일을 적으세요.

[사용할 자료]
첨부 파일, 작업 폴더 또는 참고 링크를 적으세요.

[받고 싶은 결과]
결과물의 내용, 파일 형식, 저장 위치를 적으세요.

[완료 기준]
결과물에서 반드시 확인할 조건을 적으세요.

[작업 범위]
읽거나 수정해도 되는 대상과 그대로 보존할 대상을 적으세요.

[중단 조건과 한도]
반드시 물어봐야 할 상황과 허용한 실행 범위·비용 한도를 적으세요.

작업은 다음 규칙에 따라 진행하세요.

1. 먼저 현재 상태를 확인하세요.
제공한 자료와 기존 결과물을 읽고 적용할 작업 규칙을 확인하세요. 필요한 파일과 도구에 실제로 접근할 수 있는지 확인하세요. 결과에 중요한 정보가 빠졌으면 질문하고, 그 정보 없이 진행할 수 있는 부분은 계속하세요.

2. 완료 기준을 검사 항목으로 바꾸세요.
각 조건을 어떻게 확인할지 정하세요. 보기 좋은 결과만으로 완료라고 판단하지 말고 실제 내용과 동작을 확인하세요.

3. 작은 단위로 실행하고 결과를 확인하세요.
관련된 기존 절차나 Skill이 있으면 활용하세요. 한 단계씩 작업한 뒤 확인하고 다음 단계로 넘어가세요. 요청 범위 안의 일상적인 선택은 직접 판단하되 결과에 영향을 준 가정은 기록하세요.

4. 실패를 발견하면 원인을 확인하고 수정하세요.
잘된 부분과 기존 작업은 보존하세요. 실패한 시도도 기록하고 새로운 근거 없이 같은 시도를 반복하지 마세요. 검사를 통과하려고 원래의 완료 기준을 낮추지 마세요.

5. 작업 범위와 권한을 지키세요.
원본을 덮어쓰기 전에 복구할 방법을 마련하세요. 외부 발송, 공개, 삭제, 결제는 명시적으로 허용된 범위에서만 진행하세요. 도구가 없거나 권한이 부족하면 실행한 것처럼 말하지 말고 필요한 조건을 알려 주세요.

6. 완성한 결과를 한 번 더 검토하세요.
만드는 과정과 검토하는 과정을 나누세요. 저장한 파일을 다시 열거나 실제 사용 경로를 실행해 확인하세요. 확인하지 못한 부분은 통과로 표시하지 마세요.

7. 중간에 끊겨도 이어갈 수 있게 남기세요.
의미 있는 작업이 끝날 때마다 완성한 것, 결과 위치, 남은 문제, 다음 행동을 기록하세요. 다시 시작할 때는 기록만 믿지 말고 실제 파일 상태도 확인하세요.

8. 실제로 확인한 내용으로 마무리하세요.
최종 결과물과 함께 완료 기준별 확인 결과, 수정한 문제, 미해결 항목을 알려 주세요. 한도나 장애 때문에 끝내지 못했다면 어디까지 했고 무엇이 남았는지 정확히 적으세요.
```
파일을 저장할 수 있는 환경이면 결과물 옆에 checks.md와 progress.md를 남기세요.
checks.md에는 완료 기준별 확인 방법과 결과를, progress.md에는 현재 상태와 다음 행동을 적으세요.
파일을 만들 수 없는 환경이면 같은 내용을 대화에 남기세요.
프롬프트로 모델·권한·실행 한도가 바뀌었다고 말하지 마세요. 사용량이나 절감 효과는 실제 측정한 값이 있을 때만 보고하세요.

### 2. 체계적인 업무 자동화를 위한 8단계 프롬프트 가이드
일상적인 반복 업무를 자동화하는 8가지 핵심 단계를 순서대로 따라해 보세요. 각 단계마다 필요한 프롬프트와 지침이 제공됩니다. 01~03단계에서는 자동화할 업무를 명확히 정의하고, 04~06단계에서는 실제 자동화를 구축하며, 07~08단계에서는 관리 및 확장을 다룹니다.

#### 2.1. 반복 업무를 파악하고 자동화할 대상을 선정한다 (Workflow Mapper)
자신이 반복적으로 수행하는 업무를 파악하고 자동화할 대상을 선정합니다. [직무]와 [업무 목록]을 상세하게 기입하세요. 업무 목록은 "매주 월요일 매출 시트 정리", "문의 메일 분류"처럼 한 줄에 하나씩 작성합니다. 아래 "반복 업무 정리 표" 양식을 참고하여 클로드에 입력하면 더욱 효과적으로 업무를 분류하고 자동화 우선순위를 정할 수 있습니다.
```
너는 반복 업무를 정리하는 Workflow Mapper야. 내 일은 [직무]이고, 매주 반복하는 업무는 [업무 목록]이야. 업무를 표로 정리하고 자동화할 3개를 골라줘。
- 표: 업무 · 걸리는 시간 · 쓰는 도구 · 입력 · 결과물
- 자동화했을 때 아끼는 시간이 큰 순서로 3개
- 고른 업무마다 이유 한 줄
```
**성공 시:** 업무별 시간·도구·입력·결과물 표와 자동화할 업무 3개가 나옵니다.

#### 2.2. 자동화 시작 조건을 명확히 정한다 (Trigger Designer)
1단계에서 선택한 자동화할 업무 중 하나를 정하여 시작 조건을 명확히 합니다. 처음부터 여러 업무를 엮지 않고 하나에 집중하는 것이 중요합니다. [쓰는 도구]에는 Gmail, 구글 시트, 노션 등 실제로 사용하는 도구를 명시합니다.
```
너는 자동화 시작 조건을 정하는 Trigger Designer야. 자동화할 업무는 앞에서 고른 [업무 1개]이고, 쓰는 도구는 [쓰는 도구]야. 이 업무가 언제 시작돼야 하는지 정해줘。
- 정해진 시각 · 새 메일 · 새 파일 · 폼 응답 중 맞는 것 하나
- 시작 조건 한 줄, 건너뛸 조건 한 줄
- [쓰는 도구]에서 설정하는 위치
```
**성공 시:** 시작 방식 1개와 시작 조건·건너뛸 조건, 도구에서 설정할 위치가 나옵니다.

#### 2.3. 흩어진 자료를 한곳에 모으는 단계를 만든다 (Data Collector)
자동화에 필요한 자료가 어디에 흩어져 있는지 모두 적습니다. 파일 이름 규칙을 미리 정해두면 다음 단계에서 코드를 더 간결하게 만들 수 있습니다. 특히, 빠진 값이 있어도 자동화가 멈추지 않고 표시만 하도록 하는 것이 중요합니다.
```
너는 흩어진 자료를 모으는 Data Collector야. [업무]에 필요한 자료가 [메일·시트·드라이브]에 흩어져 있어. 매번 자료를 한곳에 모으는 단계를 짜줘。
- 매번 가져올 항목 목록
- 저장할 위치와 파일 이름 규칙(예시 이름 1개)
- 빠진 값이 있으면 멈추지 말고 목록에 표시만
- 단계는 번호 순서로
```
**성공 시:** 가져올 항목, 저장 위치, 파일 이름 규칙과 단계 목록이 나옵니다.

#### 2.4. 반복 작업을 실행 파일 형태로 만든다 (Task Automator)
앞서 정의한 단계를 실제로 실행 가능한 형태로 만듭니다. [Claude Code·Apps Script·Zapier] 중 현재 사용하고 있거나 사용할 도구를 선택합니다. 실제 데이터 대신 [샘플 파일]로 먼저 테스트하여 결과가 올바른지 확인한 후 실제 자료로 전환하는 것이 좋습니다.
```
너는 정한 단계를 실제로 돌아가게 만드는 Task Automator야. 실행 도구는 [Claude Code·Apps Script·Zapier] 중 하나야. 앞에서 정한 단계가 이 도구로 실행되게 만들어줘。
- 단계마다 무엇을 읽고 무엇을 쓰는지 한 줄씩
- 실제 데이터 대신 [샘플 파일]로 먼저 실행
- 실행 결과를 보여주기
```
**성공 시:** 선택한 도구에 맞는 실행 파일 또는 설정 순서와, 샘플 파일로 돌린 결과가 나옵니다.

#### 2.5. 간결하게 핵심만 담은 보고서를 받는다 (Report Writer)
자동화된 업무의 결과를 간결하게 보고받을 수 있도록 보고서 형식을 정의합니다. 결정해야 할 중요한 내용만 상단에 배치하고, 상세한 기록은 하단에 배치하여 3분 안에 내용을 파악할 수 있도록 합니다. [메신저·메일]에는 슬랙, 카카오톡, Gmail 등 보고서를 받을 채널을 적습니다. 아래 "아침 보고서 양식"을 참고하세요.
```
너는 아침 보고서를 쓰는 Report Writer야. 보고서는 [메신저·메일]로 받을 거야. 밤사이 처리한 결과를 아침에 3분 안에 읽을 보고서로 만들어줘。
- 맨 위: 처리 건수 · 실패 건수
- 그 아래: 내가 결정할 일 3개
- 맨 아래: 자세한 기록
- [메신저·메일]로 보낼 형식에 맞추기
```
**성공 시:** 처리·실패 건수, 결정할 일 3개, 기록 순서로 된 보고서 형식이 나옵니다.

#### 2.6. 오류 발생 시 자동으로 처리하게 한다 (Error Handler)
자동화는 시간이 지나면서 로그인 만료, 파일 없음 등 다양한 이유로 멈출 수 있습니다. 각 오류 유형에 따라 '다시 시도', '건너뛰기', '알리기' 중 하나의 처리 방법을 정해두어 자동화의 안정성을 높입니다. [알림 받을 곳]에는 오류 발생 시 알림을 받을 채널을 지정합니다.
```
너는 자동화 오류를 처리하는 Error Handler야. 알림은 [알림 받을 곳]으로 받을 거야. 이 자동화가 실패하는 경우마다 처리 방법을 정해줘。
- 표: 오류(로그인 만료 · 파일 없음 · 형식 오류 · 시간 초과) · 처리(다시 시도 / 건너뛰기 / 알리기) · 이유
- 같은 오류가 3번 나면 멈추고 [알림 받을 곳]으로 알리기
```
**성공 시:** 오류 4종별 처리 방법과 3번 연속 오류 시 알림 설정이 나옵니다.

#### 2.7. 사람의 승인이 필요한 단계를 설정한다 (Approval Gate)
자동화 과정 중 민감하거나 중요한 단계(예: 결제, 고객 메일 발송, 파일 삭제)는 사람이 직접 확인하고 승인하도록 설정합니다. 이러한 단계에서는 자동 실행 대신 초안만 생성하도록 하고, 최종 승인은 [승인 받을 곳]에서 이루어지도록 합니다. 나머지 단계는 끝까지 자동으로 실행됩니다.
```
너는 위험한 단계를 막는 Approval Gate야. 승인은 [승인 받을 곳]에서 할 거야. 이 자동화에서 사람이 확인할 단계를 골라 바꿔줘。
- 돈이 나가거나, 고객에게 보내지거나, 지워지는 단계를 모두 찾기
- 그 단계는 실행하지 말고 초안만 만들어 [승인 받을 곳]에 올리기
- 나머지는 끝까지 자동으로
- 바꾼 단계 목록을 마지막에 정리
```
**성공 시:** 승인이 필요한 단계 목록과, 해당 단계를 초안으로 바꾼 자동화 흐름이 나옵니다.

#### 2.8. 자동화를 매주 점검하고 개선한다 (Ops Monitor)
구축된 자동화를 안정적으로 운영하고 지속적으로 개선하기 위해 주간 점검을 수행합니다. 지난 [기간] 동안의 자동화 실행 기록을 클로드에 입력하고, 성공률, 아낀 시간, 자주 발생한 오류 등을 분석합니다. 이를 바탕으로 다음 주에 자동화할 새로운 업무를 추천받고, 불필요한 단계를 제거하여 효율성을 높입니다. 아래 "자동화 점검 순서"를 참고하세요.
```
너는 자동화를 매주 점검하는 Ops Monitor야. 아래는 지난 [기간] 동안의 자동화 실행 기
```
**성공 시:** 자동화 실행 기록 분석을 바탕으로 다음 주에 자동화할 새로운 업무 추천 및 개선점이 나옵니다.

## 활용 예시
기능 이름을 먼저 고르지 말고, **맡길 일**을 먼저 고르세요. 역할 요청(예: "상담사가 되어 주세요")은 전문 자격을 부여하는 게 아니라 대화 방식을 지정하는 것일 뿐입니다. 아래는 범용 실행·검수 프롬프트 또는 Claude의 특정 기능을 활용한 실전 예시입니다.

### 01. 영수증·화이트보드 재입력
이미지 읽기와 숫자 검산은 따로 요청하세요. 흐린 글자를 추측으로 채우면 표가 깔끔해도 틀릴 수 있습니다. 연습용 영수증 이미지를 새 채팅의 + → Add files or photos로 첨부합니다.
```
첨부한 연습용 영수증 3장을 expense_id, 날짜, 상호, 합계, 확인 필요 열로 정리해 주세요.
각 행에 근거 이미지 파일명을 적어 주세요. 안 보이는 글자나 숫자는 추측하지 말고 확인 필요로 표시하세요.
합계가 읽히는 행만 더하고 계산식을 보여 주세요. 원본 영수증 수와 표의 행 수가 같은지 확인하세요.
표와 CSV 파일을 주세요. 파일 생성이 불가능하면 CSV 내용과 그 이유를 주세요.
```
**결과 확인**: 표의 행 수와 원본 이미지 수가 같은지 대조. **막혔다면**: 내 업무에 적용할 때는 이미지와 열 이름만 바꾸고(예: 배송장 → 주문번호·택배사·송장번호), 읽히지 않는 값 표시 규칙과 원본 대조 규칙은 그대로 둡니다.

### 02. Projects에 업무 배경 모아두기
매번 회사 소개와 문체를 다시 설명하지 않도록, Projects에는 같은 업무에 계속 쓸 자료와 규칙을 모읍니다. Projects에서 프로젝트를 만들고 Files에 문서를 추가한 뒤, 아래를 프로젝트 지침에 넣고 그 프로젝트 안에서 새 대화를 엽니다.
```
이 프로젝트는 작은 온라인 문구점의 고객 안내문을 만드는 작업실입니다.
독자는 처음 주문하는 고객입니다. 짧고 정중한 한국어로 써 주세요.
첨부한 배송·교환 안내만 사실의 근거로 사용하세요. 자료에 없는 배송일이나 보상 조건은 만들지 마세요.
안내문을 만들 때 고객이 할 행동과 문의에 필요한 정보를 분명히 적으세요.
완성 뒤 원문과 다른 조건이 생겼는지 확인하고 미확인 항목을 따로 알려 주세요.
```
**결과 확인**: 새 대화에서 "안내문을 만들기 전에 이 프로젝트의 작성 기준을 요약해 주세요"라고 물어 규칙과 자료가 불리는지 확인. **막혔다면**: 프로젝트 밖 채팅인지 먼저 확인하고, 중요한 규칙은 프로젝트 지침에 넣습니다.

### 03. Memory에 선호·말투 남기기
자주 쓰는 말투와 업무 배경은 메모리에, 주문번호처럼 자주 바뀌는 세부 정보는 작업 자료에 둡니다. 설정에서 메모리 사용 여부와 저장 내용을 먼저 확인하세요.
```
앞으로 답변은 한국어로 해 주세요. 결론을 먼저 쓰고 필요한 행동을 뒤에 적어 주세요.
제 업무는 온라인 문구점 운영입니다. 고객용 문구는 정중하고 짧게 써 주세요.
이 선호를 메모리에 반영할 수 있으면 반영하고 어떤 내용이 저장되는지 알려
```

## 주의사항
작업 폴더나 파일을 다루는 요청은 **Claude Code**나 데스크톱 앱처럼 실제로 파일에 접근할 수 있는 환경에서 시작해야 합니다. 일부 기능(Artifacts 데이터 저장, Claude in Chrome, 예약 작업, Zapier 고급 기능)은 💰 **유료 플랜이 필요**합니다. ✅ 무료로 쓸 수 있는 기능은 일반 웹 채팅의 Projects/Memory/Artifacts 생성, Zapier의 무료 티어, Apps Script 등입니다. 프롬프트로 모델·권한·실행 한도가 바뀌었다고 말하지 마세요. 사용량이나 절감 효과는 실제 측정한 값이 있을 때만 보고하세요.

## 출처

- [https://adu-claude-work-guide.vercel.app/?fbclid=PAVERFWAVAEvBleHRuA2FlbQIxMABwZG9mAmZkaWQWUQfQhhJRzxmL1ymgxBRnt1o13Ea6cXNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp0ECqlZFaieZu_ZHSVsVoTXELpJqc-n8T5Lu_HciKakZVQQaVPXapKYNAP4Z_aem_WYVwIry-NbrPhGcGYTaqKQ](https://adu-claude-work-guide.vercel.app/?fbclid=PAVERFWAVAEvBleHRuA2FlbQIxMABwZG9mAmZkaWQWUQfQhhJRzxmL1ymgxBRnt1o13Ea6cXNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp0ECqlZFaieZu_ZHSVsVoTXELpJqc-n8T5Lu_HciKakZVQQaVPXapKYNAP4Z_aem_WYVwIry-NbrPhGcGYTaqKQ)
- [https://every-ai-guides.vercel.app/posts/claude-automation-prompts-8?from=dm&fbclid=PAVERFWAVRH89leHRuA2FlbQIxMABwZG9mAmZkaWQWURSX6R21reM9Drhq0j7CpvsdFNe8THNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp2aOk3vmflGaEO9ZIv_Yp1Cq-fHg47zghhH8zTbUQXLIO1mn-oP3PdlMcibq_aem_lX2kGCitJD7nR8UcrHmbVQ](https://every-ai-guides.vercel.app/posts/claude-automation-prompts-8?from=dm&fbclid=PAVERFWAVRH89leHRuA2FlbQIxMABwZG9mAmZkaWQWURSX6R21reM9Drhq0j7CpvsdFNe8THNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp2aOk3vmflGaEO9ZIv_Yp1Cq-fHg47zghhH8zTbUQXLIO1mn-oP3PdlMcibq_aem_lX2kGCitJD7nR8UcrHmbVQ)

### 합쳐진 원본 문서

이 문서는 아래 2개 문서를 하나로 합쳐 새로 정리한 것입니다.

| 원본 문서 | 원래 슬러그 | 원본 출처 |
|---|---|---|
| 클로드에 업무 통째로 맡기기 | `claude-work-automation-prompt-pack` | [adu-claude-work-guide.vercel.app](https://adu-claude-work-guide.vercel.app/?fbclid=PAVERFWAVAEvBleHRuA2FlbQIxMABwZG9mAmZkaWQWUQfQhhJRzxmL1ymgxBRnt1o13Ea6cXNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp0ECqlZFaieZu_ZHSVsVoTXELpJqc-n8T5Lu_HciKakZVQQaVPXapKYNAP4Z_aem_WYVwIry-NbrPhGcGYTaqKQ) |
| 클로드 8단계 업무 자동화 프롬프트 | `claude-task-automation-8-prompts` | [every-ai-guides.vercel.app](https://every-ai-guides.vercel.app/posts/claude-automation-prompts-8?from=dm&fbclid=PAVERFWAVRH89leHRuA2FlbQIxMABwZG9mAmZkaWQWURSX6R21reM9Drhq0j7CpvsdFNe8THNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp2aOk3vmflGaEO9ZIv_Yp1Cq-fHg47zghhH8zTbUQXLIO1mn-oP3PdlMcibq_aem_lX2kGCitJD7nR8UcrHmbVQ) |
