---
name: claude-code-day-trader-skill-stock-simulation
description: 클로드/클로드 코드에 까는 무료 투자 스킬 묶음 두 종을 함께 쓰면, 매수 전 종목별 익절·손절 확률 시뮬레이션과 매일 아침 시장 전체 체력·업종 추세 점검을 모두 무료 공개 데이터로 처리할 수 있다.
origin: content-lab
created: 2026-10-28
grade: S
difficulty: 중급
category: 업무
ai_tools: ["Claude", "Claude Code"]
sources:
  - https://bangpro.ai.kr/guide/research-04?fbclid=PAVERFWAVO4ttleHRuA2FlbQIxMABwZG9mAmZkaWQWURKDH68r8fp_ms8GyHLHwlhCYJNK_HNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp8h--dNa5fl9tCALjTGxLXt14zDDQQ9XsxxEjrFTX1Bz231EMDwspDhNPcvG_aem_Es5vzDe5uZ7kxG_POat6FA#s1
  - https://sdk-kim-builds.com/guides/claude-trading-skills-market-check/?utm_source=instagram&utm_medium=dm&utm_campaign=claude-trading-skills-market-check&utm_content=dot_move&fbclid=PAVERFWAVs2I5leHRuA2FlbQIxMABwZG9mAmZkaWQWUSl6ixczP2QLaMGWdXp0--RHfoy4k3NydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp3X9rqCd7cAr1l1jeyHACaGifBB2RKIrxD-ecqkhowPxTH47XcZVMsDCSzxw_aem_ukZwpgTa8ticCpcvmxk5BQ
originals:
  - claude-code-day-trader-skill-stock-simulation | 매수 전 승률 시뮬레이션하기 | https://bangpro.ai.kr/guide/research-04?fbclid=PAVERFWAVO4ttleHRuA2FlbQIxMABwZG9mAmZkaWQWURKDH68r8fp_ms8GyHLHwlhCYJNK_HNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp8h--dNa5fl9tCALjTGxLXt14zDDQQ9XsxxEjrFTX1Bz231EMDwspDhNPcvG_aem_Es5vzDe5uZ7kxG_POat6FA#s1
  - claude-trading-skills-market-check | 미국장 매일 점검하기 | https://sdk-kim-builds.com/guides/claude-trading-skills-market-check/?utm_source=instagram&utm_medium=dm&utm_campaign=claude-trading-skills-market-check&utm_content=dot_move&fbclid=PAVERFWAVs2I5leHRuA2FlbQIxMABwZG9mAmZkaWQWUSl6ixczP2QLaMGWdXp0--RHfoy4k3NydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp3X9rqCd7cAr1l1jeyHACaGifBB2RKIrxD-ecqkhowPxTH47XcZVMsDCSzxw_aem_ukZwpgTa8ticCpcvmxk5BQ
---

# 매수 전 승률 시장 점검하기

## 이게 뭔가요?

해외 개발자들이 깃허브에 무료로 공개한 **클로드/클로드 코드용 주식 투자 스킬** 묶음이 두 가지 있다. 둘 다 API 키나 회원가입 없이 야후 파이낸스, 나스닥, 미국 증권거래위원회(SEC), 미국 하원 공시 같은 무료 공개 데이터만 쓰며, MIT 라이선스로 배포된다.

**day-trader-skill**(Jakeschincariol, 총 11개 스킬)은 미국 주식 약 5,900개 종목의 차트를 스캔하고, 미국 하원의원들의 주식거래 공시를 추적하고, 매수 전에 그날 남은 장을 1만 번 시뮬레이션해서 익절·손절 확률을 알려주는 "타임머신" 기능까지 포함한다. 미국 주식 데이터를 실시간으로 직접 받아와야 하므로 브라우저용 클로드가 아니라 PC의 **클로드 코드**에서만 쓸 수 있다.

**claude-trading-skills**(tradermonty, 2026년 11월 20일 기준 깃허브 스타 약 7천 개, 총 74개 스킬)은 시장 전체의 체력을 점검하는 용도다. 만든 사람이 직접 밝힌 대로 이 스킬은 매매 신호나 수익 보장 서비스가 아니라, 시장 체력 점검·리스크 관리·매매 기록을 체계적으로 하도록 도와주는 점검표다. 74개 중 유료 데이터 키 없이 바로 돌아가는 건 5개뿐이다.

- `market-breadth-analyzer` — 시장 체력 점수 (공개 데이터)
- `uptrend-analyzer` — 상승 추세를 탄 업종 비율 (공개 데이터)
- `position-sizer` — 한 번에 얼마나 살지 계산
- `trader-memory-core` — 매매 일지
- `signal-postmortem` — 끝난 매매 복기

나머지 종목 찾기, 실적·경제 일정 스킬은 FMP 데이터 키가 필요하다(무료 등급 하루 250회 호출 제공).

💰 유료 필요: day-trader-skill은 클로드 코드(클로드 Pro 이상 요금제) + 파이썬 3.8 이상이 있어야 동작한다.
✅ 무료 대안: claude-trading-skills의 무료 5종은 **클로드 앱(웹)** 무료 플랜에서도 스킬 업로드만으로 동일하게 쓸 수 있다.

## 따라하기

**어떤 방법을 언제 쓰나**

| 하고 싶은 일 | 패키지 | 실행 환경 |
|---|---|---|
| 매수 전 종목별 익절·손절 확률 시뮬레이션, 차트 스캔, 국회의원 거래 추적 | day-trader-skill (11종) | 클로드 코드 전용 |
| 매일 아침 시장 체력·업종 추세 점검, 매매 일지/복기 | claude-trading-skills (무료 5종) | 클로드 앱(웹) 또는 클로드 코드 |

### day-trader-skill로 매수 전 승률 시뮬레이션하기 — 클로드 코드

1. **준비물 확인**
   - PC에 클로드 코드 설치, 클로드 유료 요금제(Pro 이상) 필요
   - 파이썬 3.8 이상 필요. 없으면 클로드 코드에게 "파이썬 3.8 이상 설치해 줘"라고 요청하면 된다
   - API 키나 회원가입은 불필요. 야후 파이낸스, 나스닥, SEC, 미국 하원 공시 등 무료 공개 데이터만 사용한다

2. **스킬 설치 (한 번만)**
클로드 코드에 아래 두 줄을 한 줄씩 붙여넣는다.
```
/plugin marketplace add Jakeschincariol/day-trader-skill
/plugin install day-trader-skill@day-trader-skill
```
명령어 입력이 어렵다면 "day-trader-skill 플러그인 설치해 줘"라고 말해도 된다. 공시를 읽는 스킬(실적 분석, 공시 뉴스)은 SEC 규칙상 이름과 이메일을 등록해야 하므로, 클로드 코드가 요청하면 본인 이름과 이메일을 입력한다.
성공 확인: /trader-scanner 같은 명령어가 목록에 보이면 된다.

3. **차트 스캐너로 오를 자리 찾기 (/trader-scanner)**
   - 미국 주식 약 5,900개 차트를 훑어서 개장 후 15분 고점을 뚫은 종목, 깃발형 패턴, 과매도 반등 같은 신호를 골라준다.
   - 미국장은 한국 시간 기준 밤 11시 30분~새벽 6시다(미국 서머타임 기간엔 한 시간 빨라짐). 장 시작 전에 돌리려면 클로드 코드에 "/trader-scanner 로 오늘 미국장 후보 종목 찾아줘"처럼 요청한다.
   - 찾은 종목은 뉴스·공시 요약 스킬로 왜 움직이는지까지 같이 확인할 수 있다.
   - 성공 확인: 후보 종목 목록이 출력됨

4. **펠로시 트래커로 국회의원 거래 보기**
   - 미국 국회의원은 주식을 사고팔면 45일 안에 신고해야 한다. 이 스킬은 미국 하원 공시가 올라오면 바로 읽어서 누가, 무엇을, 얼마나 샀는지 정리해 준다.
   - 공시는 거래 후 최대 45일 늦게 올라오고 금액도 구간으로만 표시된다. 내부 정보가 아니라 공개 자료라는 점을 유의한다.
   - 성공 확인: 의원 이름·종목·매수/매도·금액이 표로 출력됨

5. **타임머신으로 매수 전 1만 번 시뮬레이션**
   - 가장 핵심적인 기능이다. 사려는 종목과 매수가·손절가·목표가를 입력하면, 해당 종목의 최근 60일 실제 5분봉 데이터로 남은 장을 1만 번 시뮬레이션해서 목표가에 먼저 도달할 확률과 손절가에 먼저 도달할 확률을 계산해 준다.
   - 같은 매매 조건이 과거에 몇 번 나왔는지, 그때 결과가 어땠는지도 함께 보여준다.
   - 먼저 매도 계획(매수가·손절가·목표가)을 정하고, 그다음 타임머신 스킬을 실행해 시뮬레이션 결과를 받는다.
   - 성공 확인: 익절 확률과 손절 확률이 숫자로 출력됨

6. **투자금 나누기와 주문 (선택)**
   - /trader-risk 를 쓰면 손절가 기준으로 매수 수량을 계산해 주고, 하루 손실 한도·매매 횟수 같은 자기 규칙을 넘는 주문을 막아준다.
   - 실제 주문(/trader-broker)은 미국 증권사 알파카(Alpaca) 연동이 필요하고 기본값은 모의투자다. 사용자가 "예"라고 확답하기 전에는 어떤 주문도 실제로 나가지 않는다.
   - 처음에는 주문 기능을 쓰지 말고 분석 결과만 받아서 본인의 증권사 앱에서 직접 판단·주문하는 것을 추천한다.
   - 성공 확인: 수량 계산과 규칙 검사 결과가 출력됨

원본 저장소: github.com/Jakeschincariol/day-trader-skill (MIT 라이선스)

### claude-trading-skills로 매일 시장 체력 점검하기 — 클로드 앱(웹) 또는 클로드 코드

#### 방법 1. 클로드 앱(웹)에서 쓰기

1. 스킬 파일 받기 — https://github.com/tradermonty/claude-trading-skills/tree/main/skill-packages 에서 원하는 `.skill` 파일(예: `market-breadth-analyzer.skill`)을 내려받는다.
2. 클로드 설정 > Capabilities 에서 **Code execution and file creation**을 켠다.
3. Customize > Skills 에서 받은 파일을 올리고 켠다.

#### 방법 2. 클로드 코드에서 쓰기

터미널에 아래 명령을 그대로 입력한다.

```
git clone https://github.com/tradermonty/claude-trading-skills
mkdir -p ~/.claude/skills
cp -r claude-trading-skills/skills/market-breadth-analyzer ~/.claude/skills/
cp -r claude-trading-skills/skills/uptrend-analyzer ~/.claude/skills/
```

💰 유료 필요: 클로드 코드는 유료 요금제가 필요하다. ✅ 무료 대안: 요금제가 없다면 방법 1의 클로드 앱(웹) 무료 플랜으로 동일한 스킬을 쓸 수 있다.

#### 질문 예시

스킬을 켠 뒤 클로드에 아래 프롬프트를 그대로 입력한다.

```
market-breadth-analyzer 랑 uptrend-analyzer 로 오늘 미국장 체력 점검해 줘. 점수, 구간, 권장 주식 비중을 한국어로 정리해 줘.
```

원본 저장소: github.com/tradermonty/claude-trading-skills (MIT 라이선스)

## 활용 예시

- "/trader-scanner 로 오늘 미국장 후보 종목 찾아줘, 한국어로 설명해 줘"라고 입력하면 → 개장 후 15분 고점을 뚫은 종목, 깃발형 패턴 종목 목록과 왜 움직였는지 뉴스 요약이 함께 출력된다.
- 테슬라를 매수가·손절가·목표가를 정해 타임머신 스킬에 넣고 돌린 실제 사례(2026년 10월 19일 데이터): 1만 번 시뮬레이션 중 익절 29.4%, 손절 25.5%, 나머지는 장 마감까지 결판이 나지 않음. 과거 59일 중 같은 신호가 33번 나왔고 그중 익절 13번, 손절 15번. 스킬은 이 조건을 "거의 동전 던지기"로 판단했고, 이런 매매를 사기 전에 걸러내는 것이 이 기능의 실질적인 쓸모다.
- "/trader-risk 로 이 종목 손절가 기준 매수 수량 계산해 줘"라고 입력하면 → 하루 손실 한도와 매매 횟수 규칙을 넘지 않는 범위에서 수량이 계산되어 나온다.
- 2026년 11월 20일 아침, "market-breadth-analyzer 랑 uptrend-analyzer 로 오늘 미국장 체력 점검해 줘" 프롬프트를 입력 → 1초 만에 시장 체력 39.5점('약해지는 중'), 상승 추세 업종 0/11이라는 결과를 받았다. 단, 데이터 자체는 11/18일 기준으로 하루 이틀 늦게 갱신된 상태였다.
- 매일 아침 출근 전에 같은 프롬프트를 반복 입력하면, 직접 차트를 돌려볼 필요 없이 그날의 시장 체력 점수와 업종 추세 비율을 바로 확인하는 일일 점검 루틴으로 쓸 수 있다.
- `trader-memory-core`와 `signal-postmortem`을 함께 켜두면, 체력 점수를 확인한 뒤 실제 매매를 매매 일지에 기록하고 나중에 복기까지 같은 스킬 안에서 이어서 처리할 수 있다.
- 두 패키지를 함께 쓰면: 아침에 시장 체력·업종 추세로 "오늘 매매를 할 만한 날인지" 먼저 거르고, 할 만한 날이면 day-trader-skill 타임머신으로 개별 종목 승률까지 확인하는 2단계 점검 루틴이 된다.

## 주의사항

- 결과를 한국어로 받고 싶으면 명령어 끝에 "한국어로 설명해 줘"를 붙인다.
- day-trader-skill의 시뮬레이션은 예측이 아니다. 해당 종목의 최근 실제 움직임을 기반으로 만든 확률이라 실적 발표, 큰 뉴스 같은 이벤트는 반영하지 못한다. 타임머신 결과가 동전 던지기 수준(50:50에 가까움)이면 매수하지 않는 것도 좋은 매매 판단이다.
- 공시를 읽는 스킬은 SEC 규칙상 실행 전에 이름과 이메일을 등록해야 한다.
- claude-trading-skills의 공개 데이터는 미국장 마감 후 갱신되어 하루 이틀 늦을 수 있다. 리포트 상단에 찍힌 날짜를 꼭 확인한다.
- claude-trading-skills에서 종목 찾기, 실적·경제 일정 같은 스킬은 FMP 데이터 키가 필요하다(무료 등급 하루 250회).
- 두 스킬 묶음 모두 결과는 판단 보조용이다. 사고팔지는 본인이 정한다. 도구 사용법 안내일 뿐 투자 권유가 아니며, 매매 판단과 손익에 대한 책임은 사용자 본인에게 있다.

## 출처

- [https://bangpro.ai.kr/guide/research-04?fbclid=PAVERFWAVO4ttleHRuA2FlbQIxMABwZG9mAmZkaWQWURKDH68r8fp_ms8GyHLHwlhCYJNK_HNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp8h--dNa5fl9tCALjTGxLXt14zDDQQ9XsxxEjrFTX1Bz231EMDwspDhNPcvG_aem_Es5vzDe5uZ7kxG_POat6FA#s1](https://bangpro.ai.kr/guide/research-04?fbclid=PAVERFWAVO4ttleHRuA2FlbQIxMABwZG9mAmZkaWQWURKDH68r8fp_ms8GyHLHwlhCYJNK_HNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp8h--dNa5fl9tCALjTGxLXt14zDDQQ9XsxxEjrFTX1Bz231EMDwspDhNPcvG_aem_Es5vzDe5uZ7kxG_POat6FA#s1)
- [https://sdk-kim-builds.com/guides/claude-trading-skills-market-check/?utm_source=instagram&utm_medium=dm&utm_campaign=claude-trading-skills-market-check&utm_content=dot_move&fbclid=PAVERFWAVs2I5leHRuA2FlbQIxMABwZG9mAmZkaWQWUSl6ixczP2QLaMGWdXp0--RHfoy4k3NydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp3X9rqCd7cAr1l1jeyHACaGifBB2RKIrxD-ecqkhowPxTH47XcZVMsDCSzxw_aem_ukZwpgTa8ticCpcvmxk5BQ](https://sdk-kim-builds.com/guides/claude-trading-skills-market-check/?utm_source=instagram&utm_medium=dm&utm_campaign=claude-trading-skills-market-check&utm_content=dot_move&fbclid=PAVERFWAVs2I5leHRuA2FlbQIxMABwZG9mAmZkaWQWUSl6ixczP2QLaMGWdXp0--RHfoy4k3NydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp3X9rqCd7cAr1l1jeyHACaGifBB2RKIrxD-ecqkhowPxTH47XcZVMsDCSzxw_aem_ukZwpgTa8ticCpcvmxk5BQ)

### 합쳐진 원본 문서

이 문서는 아래 2개 문서를 하나로 합쳐 새로 정리한 것입니다.

| 원본 문서 | 원래 슬러그 | 원본 출처 |
|---|---|---|
| 매수 전 승률 시뮬레이션하기 | `claude-code-day-trader-skill-stock-simulation` | [bangpro.ai.kr](https://bangpro.ai.kr/guide/research-04?fbclid=PAVERFWAVO4ttleHRuA2FlbQIxMABwZG9mAmZkaWQWURKDH68r8fp_ms8GyHLHwlhCYJNK_HNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp8h--dNa5fl9tCALjTGxLXt14zDDQQ9XsxxEjrFTX1Bz231EMDwspDhNPcvG_aem_Es5vzDe5uZ7kxG_POat6FA#s1) |
| 미국장 매일 점검하기 | `claude-trading-skills-market-check` | [sdk-kim-builds.com](https://sdk-kim-builds.com/guides/claude-trading-skills-market-check/?utm_source=instagram&utm_medium=dm&utm_campaign=claude-trading-skills-market-check&utm_content=dot_move&fbclid=PAVERFWAVs2I5leHRuA2FlbQIxMABwZG9mAmZkaWQWUSl6ixczP2QLaMGWdXp0--RHfoy4k3NydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp3X9rqCd7cAr1l1jeyHACaGifBB2RKIrxD-ecqkhowPxTH47XcZVMsDCSzxw_aem_ukZwpgTa8ticCpcvmxk5BQ) |
