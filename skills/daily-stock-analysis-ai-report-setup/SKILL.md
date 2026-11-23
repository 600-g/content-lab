---
name: daily-stock-analysis-ai-report-setup
description: **daily_stock_analysis** GitHub 오픈소스 레포를 포크해 관심 종목을 등록해두면, 정해진 시간에 주가·이동평균선·뉴스·실적을 분석한 **AI 리포트**를 텔레그램·디스코드·메일로 자동 발송받는 스킬입니다.
origin: content-lab
created: 2026-11-12
grade: S
difficulty: 중급
category: 개발
ai_tools: ["Gemini", "GPT", "Claude"]
sources:
  - https://sdk-kim-builds.com/guides/daily-stock-analysis-ai-report/?utm_source=instagram&utm_medium=dm&utm_campaign=daily-stock-analysis-ai-report&utm_content=dot_move&fbclid=PAVERFWAViJTVleHRuA2FlbQIxMABwZG9mAmZkaWQWUSG5lZlczD4ewi5uVzWIE_ZYMMvGe3NydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp2Ym7RmSgNtBYt93mOSlHQMp9zYqbt4RKVAXrGsx_cw8y5zdS12xfzaubVJk_aem_KGoBzgYjcq6GirPLpxmMBA
---

# 관심종목 AI 리포트 자동화

💡 **daily_stock_analysis** GitHub 오픈소스 레포를 포크해 관심 종목을 등록해두면, 정해진 시간에 주가·이동평균선·뉴스·실적을 분석한 **AI 리포트**를 텔레그램·디스코드·메일로 자동 발송받는 스킬입니다.

## 이게 뭔가요?

daily_stock_analysis는 관심 종목을 넣어 두면 정해진 시간에 알아서 분석 리포트를 만들어 보내주는 무료 오픈소스 프로그램입니다. 주가 흐름·이동평균선·뉴스·실적을 모아 점수와 결론(매수/관망/축소)으로 정리해줍니다.

2026년 11월 12일 기준 GitHub 스타 7만 개, 최신 버전 v3.34.0이며 라이선스는 MIT입니다. GitHub Actions라는 공개 CI 환경에서 돌기 때문에 서버를 따로 띄우지 않아도 됩니다.

분석 리포트 생성에는 AI API 하나가 필요합니다. Gemini, OpenAI, Anthropic(Claude) 중 아무거나 하나만 있으면 됩니다.

- 💰 유료 필요: 세 AI 중 어느 것도 무료 크레딧 범위를 넘으면 사용량 요금 발생
- ✅ 무료 대안: Gemini는 무료 티어 한도 내에서 종목 수가 적으면 거의 비용 없이 운영 가능

**준비물**
- GitHub 계정
- AI 키 하나 (Gemini·OpenAI·Claude 중 하나)
- 받아볼 곳 하나 (텔레그램, 디스코드, 메일 중 하나)

## 따라하기

1. **레포 복사하기 (Fork)**
   `https://github.com/ZhuLinsen/daily_stock_analysis` 에 들어가 오른쪽 위 `Fork` 를 누릅니다.

2. **키 넣기 (Secrets)**
   내 복사본에서 `Settings` → `Secrets and variables` → `Actions` → `New repository secret` 로 아래 항목을 추가합니다.

   - AI 키 (하나만 선택):
     ```
     GEMINI_API_KEY
     ```
     또는
     ```
     OPENAI_API_KEY
     ```
     또는
     ```
     ANTHROPIC_API_KEY
     ```

   - 관심 종목 (쉼표로 구분, 코스피는 `.KS`, 코스닥은 `.KQ`):
     ```
     STOCK_LIST=005930.KS,000660.KS,AAPL
     ```

   - 받을 곳 (하나만 선택):
     - 디스코드:
       ```
       DISCORD_WEBHOOK_URL
       ```
     - 텔레그램:
       ```
       TELEGRAM_BOT_TOKEN
       TELEGRAM_CHAT_ID
       ```
     - 메일:
       ```
       EMAIL_SENDER
       EMAIL_PASSWORD
       ```

3. **자동 실행 켜기**
   `Actions` 탭에서 `I understand my workflows, go ahead and enable them` 을 누릅니다.

4. **바로 한 번 돌려보기**
   `Actions` → `Daily Stock Analysis` → `Run workflow` 를 누르면 몇 분 안에 첫 리포트가 옵니다.

5. **받는 시간 바꾸기 (선택)**
   기본값은 평일 저녁 7시(한국 시간)입니다. 아침에 받고 싶으면 `.github/workflows/00-daily-analysis.yml` 의 cron 설정을 수정합니다. cron 시간은 UTC 기준이라 한국 시간에서 9를 빼면 됩니다.

   기본값:
   ```
   cron: '0 10 * * 1-5'
   ```

   아침 8시(한국 시간)로 바꾸려면:
   ```
   cron: '0 23 * * 0-4'
   ```

## 활용 예시

- 삼성전자(005930.KS)·SK하이닉스(000660.KS)·애플(AAPL)을 `STOCK_LIST` 에 등록 → 매일 저녁 7시 디스코드 채널로 3종목 분석 리포트가 자동 도착
- 텔레그램으로 받고 싶을 때 → `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID` 두 개만 등록하면 디스코드 웹훅 없이도 동일하게 작동
- 아침 출근길에 확인하고 싶을 때 → cron을 `'0 23 * * 0-4'` 로 바꾸면 한국 시간 아침 8시에 리포트 수신

## 주의사항

- 실행 자체는 공개 레포의 GitHub Actions라 서버비가 들지 않지만, AI 키 사용량은 쓰는 서비스 요금제에 따라 과금됩니다. 종목 수가 적으면 부담이 크지 않습니다.
- 리포트는 AI가 공개 데이터로 만든 참고 자료일 뿐 투자 권유가 아니며, 무료 데이터 소스는 값이 지연되거나 빠질 수 있습니다. 매매 판단과 책임은 본인에게 있습니다.
- AI 키·받을 곳 항목은 각각 "하나만" 선택해 등록해야 합니다 (여러 개를 동시에 넣는 구조가 아님).

## 출처

- [https://sdk-kim-builds.com/guides/daily-stock-analysis-ai-report/?utm_source=instagram&utm_medium=dm&utm_campaign=daily-stock-analysis-ai-report&utm_content=dot_move&fbclid=PAVERFWAViJTVleHRuA2FlbQIxMABwZG9mAmZkaWQWUSG5lZlczD4ewi5uVzWIE_ZYMMvGe3NydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp2Ym7RmSgNtBYt93mOSlHQMp9zYqbt4RKVAXrGsx_cw8y5zdS12xfzaubVJk_aem_KGoBzgYjcq6GirPLpxmMBA](https://sdk-kim-builds.com/guides/daily-stock-analysis-ai-report/?utm_source=instagram&utm_medium=dm&utm_campaign=daily-stock-analysis-ai-report&utm_content=dot_move&fbclid=PAVERFWAViJTVleHRuA2FlbQIxMABwZG9mAmZkaWQWUSG5lZlczD4ewi5uVzWIE_ZYMMvGe3NydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp2Ym7RmSgNtBYt93mOSlHQMp9zYqbt4RKVAXrGsx_cw8y5zdS12xfzaubVJk_aem_KGoBzgYjcq6GirPLpxmMBA)
