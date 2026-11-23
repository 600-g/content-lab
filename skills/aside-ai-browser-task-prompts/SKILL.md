---
name: aside-ai-browser-task-prompts
description: 이 스킬은 AI 브라우저 **어사이드(Aside)**에 구독 정리·예매·청구서 수집·세금계산서 발급·반복 루틴 같은 실제 업무를 그대로 복붙해서 시켜보는 스킬입니다.
origin: content-lab
created: 2026-11-02
grade: S
difficulty: 중급
category: 자동화
ai_tools: []
sources:
  - https://aitrend-library.pages.dev/g/aside-work-prompts/?mcp_token=eyJwaWQiOjMyMjA1NzAsInNpZCI6NTA4NDg1Njk0LCJheCI6ImNhOGEyNjc1MTcxMzJjODViZWZiYzVkNzg4YmI1ZjVjIiwidHMiOjE3OTM1ODgyNDEsImV4cCI6MTc5NjAwNzQ0MX0.jzxslZcMRMRizCfVmopPfz7-pZz5bTtvyy0nbd1UU8I&fbclid=PAVERFWAVU22dleHRuA2FlbQIxMABwZG9mAmZkaWQWURdnRyPs2qzbUcL4_F3pf19cJA8gnnNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABpz9Tsz-ZJU5zWVP6zUBWVQLxdmTMjuG5YB09jk16qNTcXk812cpdwTOK4Okg_aem_UoBPRLrYOSgHFNJ6e5imiw
---

# 어사이드에 업무 10개 위임

💡 이 스킬은 AI 브라우저 **어사이드(Aside)**에 구독 정리·예매·청구서 수집·세금계산서 발급·반복 루틴 같은 실제 업무를 그대로 복붙해서 시켜보는 스킬입니다.

## 이게 뭔가요?
어사이드(Aside)는 크롬과 똑같이 생긴 웹브라우저지만, 안에 들어있는 AI가 내가 로그인해 둔 사이트를 직접 열고 클릭하고 입력까지 해주는 **AI 에이전트 브라우저**입니다. 질문에 답만 주는 챗봇과 달리 카드사 명세서를 읽고 해지 페이지까지 직접 찾아가는 식으로, "실행"까지 맡길 수 있다는 점이 다릅니다.

이 스킬은 어사이드를 설치한 직후 바로 시켜볼 수 있는 업무 문장 10개(구독 정리·환불 요청, 기차표·식당 예약, 청구서 모으기, 세금계산서 발급 보조, 주간 보고·계정 반응 정리·메일 답장 초안 루틴)와, 세금계산서 발급을 돕는 외부 스킬 hometax-doum 설치 방법을 정리한 것입니다.

💰 유료 필요: 루틴 무제한·사용량 3배·메신저 원격 조작을 쓰려면 Pro(월 20달러)
✅ 무료 대안: 무료 플랜도 월 500크레딧 + 루틴 3개까지 제공, 쓰던 챗GPT Plus·Pro나 클로드 Pro·Max 구독을 연결해서 쓸 수도 있음

- aside.com/download 에서 맥(macOS 15.0 이상) 또는 윈도우용으로 설치
- hometax-doum 은 엘비즈파트너스가 무료로 공개한 외부 스킬(세금계산서 발급 보조), Python 3.10 이상 필요

## 따라하기

### STEP 1 설치하고 안전하게 맞춰 두기
1. 컴퓨터에서 aside.com/download 를 열고 내 컴퓨터에 맞는 파일을 내려받아 설치합니다.
2. 처음 켜면 쓰던 브라우저의 방문 기록·쿠키·북마크를 가져올 수 있습니다. 쿠키를 가져오면 크롬에서 로그인해 둔 사이트가 어사이드에서도 로그인된 채로 열립니다.
3. 일을 맡길 사이트(카드사·코레일·홈택스 등)에 어사이드 안에서 한 번 직접 로그인해 둡니다.
4. 권한은 세 가지 중에서 고릅니다: **Read only**(읽기만) · **Guard**(허락한 폴더에서만 일하고 다른 폴더는 먼저 물어봄) · **Full access**(컴퓨터 전체). 처음엔 Read only나 Guard로 시작하세요.
5. 비밀번호는 AI에게 보이지 않고 사이트 칸에 바로 채워집니다. 설정 › Passwords › Access policy for AI agents 에서 **While unlocked**(잠금 해제 중에만)를 고르면, 비밀번호 금고 잠금을 풀었을 때만 AI가 로그인 정보를 씁니다.
6. 은행·회사 관리자 계정처럼 실수가 크게 번지는 곳은 익숙해진 뒤에 맡기세요.

일을 맡기는 곳은 두 군데입니다.
- **사이드 패널**: 지금 보고 있는 페이지 옆에서 부탁 (예: 상품 페이지를 연 채 "반품 조건만 정리해 줘")
- **새 작업**: 여러 사이트를 오가는 일을 맡김. 시작 전에 모드·권한·작업 폴더·모델을 고를 수 있음

**잘 시키는 공식**: 어디에서 + 무엇을 + 어떤 모양으로 + 하지 말 것

❌ 막연한 부탁: `구독 정리해 줘.`
✅ 잘 시킨 부탁: `[카드사] 지난달 명세서에서 매달 결제되는 구독을 찾아 이름·금액·결제일을 표로 정리해 줘. 해지는 하지 마.`

처음 일주일은 문장 끝에 "하지 마" 한 줄을 꼭 붙이세요. AI가 어디까지 움직이는지 감이 잡힌 뒤에 빼도 늦지 않습니다.

### STEP 2 구독 정리와 환불 요청 — 찾기 → 고르기 → 환불 요청

**01. 구독 찾기** (읽기만 해서 가장 안전한 첫 문장)
```
지난달 [카드사] 명세서에서 매달 결제되는 구독을 찾아서 서비스 이름·금액·결제일을 표로 정리해 줘.
```

**02. 해지할 것 고르기** (표를 받은 같은 대화에서 이어서 전송)
```
표에서 최근 3개월 동안 쓰지 않은 구독은 해지 방법을 찾아 줘. 해지와 환불 요청은 진행하기 전에 나한테 먼저 물어봐.
```

**03. 환불 요청**
```
[서비스 이름] 고객센터 채팅에서 지난달 결제분 환불을 요청해 줘. 답변이 오면 요약해서 알려 줘.
```

✅ 받는 결과: 구독 목록 표 → 해지 방법 → 고객센터 답변 요약
⚠️ 환불 여부는 서비스마다 정책이 다릅니다. AI가 대신 물어봐 줄 뿐 환불이 된다는 뜻은 아닙니다.

### 예매·예약 맡기기 — "결제 직전까지", "표로 보여 줘"로 멈출 지점을 명시

**04. 기차표** (코레일에 로그인해 둔 상태에서 사용)
```
[날짜] 오전 9시쯤 서울에서 부산 가는 KTX를 찾아서 결제 직전까지 진행해 줘. 창가 자리면 좋겠어.
```

**05. 식당** (예약 전에 후보부터 받아 고르기)
```
[날짜] 저녁 7시에 [동네]에서 [인원]명 들어갈 식당을 3곳 찾고, 예약 가능한 시간을 표로 보여 줘.
```

**06. 청구서 모으기** (작업 폴더를 정해 두면 파일이 그 폴더에 저장됨)
```
지난달 청구서를 로그인된 사이트들에서 받아서 «업체-연월» 이름으로 [폴더]에 저장해 줘. 결제나 승인은 하지 마.
```

✅ 받는 결과: 결제 직전 화면 · 식당 후보 표 · 이름이 정리된 청구서 파일

### STEP 3 세금계산서 스킬(hometax-doum) 설치
세금계산서는 어사이드에 원래 들어 있는 기능이 아닙니다. 엘비즈파트너스가 무료로 공개한 외부 스킬 hometax-doum 을 설치하면 맡길 수 있습니다. 스킬은 AI에게 특정 일을 하는 순서를 가르쳐 주는 설명서 묶음입니다.

- AI가 하는 것: 홈택스에서 거래처와 금액을 확인하고 발급 직전까지 칸 채우기
- 내가 하는 것: 공동인증서 인증, 영수·청구 선택, 마지막 "발급" 버튼
- 스킬은 발급 전에 매번 "이 내용으로 세금계산서 발급 진행해도 될까요?"라고 물어봅니다.

준비물: 맥 또는 윈도우 · 어사이드 · 홈택스 계정 · Python 3.10 이상

1. hometax-doum 깃허브에서 초록색 Code 버튼 → Download ZIP 으로 내려받아 압축을 풉니다.
2. 터미널을 엽니다. 맥은 ⌘+스페이스(Spotlight)에서 "터미널" 검색 → 열기, 윈도우는 시작 메뉴에서 "PowerShell" 검색 → 열기.
3. 터미널에서 압축을 푼 폴더로 들어갑니다. 맥은 "cd "(cd 뒤에 한 칸 띄우기)를 입력한 뒤 그 폴더를 터미널 창으로 끌어다 놓고 엔터를 누릅니다.
4. 아래 명령을 한 줄씩 입력하고 엔터를 누릅니다. 첫 줄은 설치할 준비가 됐는지 확인하는 명령입니다.

🍎 맥
```bash
bash install.sh --check
```
```bash
bash install.sh --target-dir ~/.aside/u/0/skills/user
```

🪟 윈도우
```
py -3 install.py --check
```
```
py -3 install.py --target-dir $env:USERPROFILE\.aside\u\0\skills\user
```

**07. 설치 확인 겸 첫 점검** — 어사이드에서 새 대화를 열고 입력
```
홈택스 도움 스킬로 세금계산서 발급 전에 점검해줘.
```
✅ 새 대화에서 홈택스 도움 스킬이 선택되면 설치 끝
❌ 스킬이 선택되지 않으면 → 기존 대화가 아니라 새 대화에서 다시 말해 보세요. 그래도 안 되면 위 명령의 폴더 경로를 그대로 다시 입력하세요.
❌ 공동인증서 목록이 비어 있으면 → 브라우저 설정에서 로컬 네트워크 액세스를 허용해야 할 수 있습니다.

### 덤 — 매일·매주 맡기는 루틴
루틴은 정해진 시간에 어사이드가 스스로 새 작업을 시작하는 예약 기능입니다. 설정 › Routines 에서 만들고 고치고 멈출 수 있습니다.

**08. 주간 보고**
```
매주 월요일 8시에 [대시보드 이름들]에서 지난주 숫자와 화면을 모아 표로 정리해 줘.
```

**09. 계정 반응 정리**
```
매일 9시에 내 [인스타 계정]의 새 팔로워·댓글·좋아요를 정리해서 보고해 줘.
```

**10. 메일 답장 초안**
```
받은편지함에서 아직 답장하지 않은 메일 가운데 오늘 처리할 것만 골라 답장 초안을 써 줘. 보내기 전에 보여 줘.
```

💡 무료 요금제는 루틴을 3개까지 켜 둘 수 있습니다. 가장 귀찮은 일 하나부터 걸어 두세요.
💡 루틴을 만들면 목록에서 "지금 실행"을 한 번 눌러 결과가 원하는 모양인지 먼저 확인하세요.

## 활용 예시
- 카드사 명세서를 열어둔 채 "지난달 [카드사] 명세서에서 매달 결제되는 구독을 찾아서..."를 입력하면 → 서비스 이름·금액·결제일이 표로 정리되고, 이어서 "최근 3개월 안 쓴 구독 해지 방법 찾아줘"를 보내면 해지 전 승인을 물어봄
- 코레일 로그인 상태에서 "[날짜] 오전 9시쯤 서울→부산 KTX 찾아서 결제 직전까지 진행해 줘"를 입력하면 → 결제 버튼 누르기 직전 화면까지 자동으로 진행되고 마지막 결제만 직접 클릭
- hometax-doum 설치 후 새 대화에서 "홈택스 도움 스킬로 세금계산서 발급 전에 점검해줘"를 입력하면 → 거래처·금액 확인 후 발급 직전 칸까지 채워주고 "진행해도 될까요?"를 물어봄

## 주의사항
- 비밀번호·공동인증서 암호·OTP는 AI에게 알려주지 말고, 간편인증 승인도 직접 해야 합니다. 주민번호·계좌번호처럼 필요 없는 정보는 가리고 입력하세요.
- hometax-doum 스킬은 신고 준비를 돕는 참고용 도구일 뿐, 세무대리가 아니므로 최종 발급·신고 책임은 본인에게 있습니다.
- 결제·게시·발송처럼 민감한 단계는 어사이드가 승인을 물어봅니다. 해지 확정처럼 되돌리기 어려운 일은 문장 끝에 "진행하기 전에 나한테 물어봐"를 붙이세요.
- 앞 실행이 끝나지 않았는데 다음 루틴 시간이 오면 그 실행은 건너뛰므로, 실행 간격은 넉넉하게 잡아야 합니다.
- 요금과 기능은 2026년 10월 27일 어사이드 공식 요금표·도움말 기준이므로 바뀔 수 있습니다.

## 출처

- [https://aitrend-library.pages.dev/g/aside-work-prompts/?mcp_token=eyJwaWQiOjMyMjA1NzAsInNpZCI6NTA4NDg1Njk0LCJheCI6ImNhOGEyNjc1MTcxMzJjODViZWZiYzVkNzg4YmI1ZjVjIiwidHMiOjE3OTM1ODgyNDEsImV4cCI6MTc5NjAwNzQ0MX0.jzxslZcMRMRizCfVmopPfz7-pZz5bTtvyy0nbd1UU8I&fbclid=PAVERFWAVU22dleHRuA2FlbQIxMABwZG9mAmZkaWQWURdnRyPs2qzbUcL4_F3pf19cJA8gnnNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABpz9Tsz-ZJU5zWVP6zUBWVQLxdmTMjuG5YB09jk16qNTcXk812cpdwTOK4Okg_aem_UoBPRLrYOSgHFNJ6e5imiw](https://aitrend-library.pages.dev/g/aside-work-prompts/?mcp_token=eyJwaWQiOjMyMjA1NzAsInNpZCI6NTA4NDg1Njk0LCJheCI6ImNhOGEyNjc1MTcxMzJjODViZWZiYzVkNzg4YmI1ZjVjIiwidHMiOjE3OTM1ODgyNDEsImV4cCI6MTc5NjAwNzQ0MX0.jzxslZcMRMRizCfVmopPfz7-pZz5bTtvyy0nbd1UU8I&fbclid=PAVERFWAVU22dleHRuA2FlbQIxMABwZG9mAmZkaWQWURdnRyPs2qzbUcL4_F3pf19cJA8gnnNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABpz9Tsz-ZJU5zWVP6zUBWVQLxdmTMjuG5YB09jk16qNTcXk812cpdwTOK4Okg_aem_UoBPRLrYOSgHFNJ6e5imiw)
