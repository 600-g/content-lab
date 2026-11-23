---
name: claude-harvey-sales-agent-setup
description: **하비(Harvey)**는 내 컴퓨터에서 15분마다 깨어나 업체를 찾고 사이트를 읽어 **영업 메일 초안**을 쓰고 답장까지 이어가는 오픈소스 **클로드 코드** 기반 영업 에이전트입니다.
origin: content-lab
created: 2026-10-24
grade: A
difficulty: 고급
category: 자동화
ai_tools: ["Claude", "Claude Code"]
sources:
  - https://lazyowen.com/guides/claude-harvey-sales-agent?fbclid=PAVERFWAVJAedleHRuA2FlbQIxMABwZG9mAmZkaWQWUQ5EBvpQ12iyX9I_9FYpmAmODU77L3NydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp7cFBupmv7dRELGgBWcIVHq_Wfl1sB07IGThrtmglJ_JwZQDS6EEC0oAqgez_aem_Dwu_GM-L3BSi9KlYF2E_BA
---

# 하비로 영업메일 자동화

💡 **하비(Harvey)**는 내 컴퓨터에서 15분마다 깨어나 업체를 찾고 사이트를 읽어 **영업 메일 초안**을 쓰고 답장까지 이어가는 오픈소스 **클로드 코드** 기반 영업 에이전트입니다.

## 이게 뭔가요?

하비(Harvey)는 "어떤 업체에 무슨 말로 연락할지"부터 막막한 고객 유치 문제를 대신 풀어주는 자율 영업 에이전트입니다. 내가 파는 상품과 원하는 고객만 알려주면, 업체 사이트를 읽어 조건에 맞는 곳을 고르고, 그 사이트에서 실제로 본 사실 하나로 영업 메일 초안을 쓰고, 답장이 오면 미팅 쪽으로 대화를 이어갑니다. 메일 규칙과 예시가 전부 영어 기준이라 해외 업체 대상 영업에 가장 잘 맞습니다.

클라우드 서비스가 아니라 **내 컴퓨터에서 도는 프로그램**이며, GitHub 스타 2,000개가 넘는 오픈소스입니다(제작자: GitHub 계정 ethanplusai, 앤트로픽 공식 도구 아님, MIT 라이선스). 메일 쓰기와 답장 판단의 "두뇌" 역할은 **클로드 코드(Claude Code)**가 맡고, 이미 쓰는 구독 사용량에서 처리되므로 별도 API 요금이 없습니다.

필요한 환경: 맥 또는 리눅스, 파이썬 3.11 이상(이 자료는 3.13 기준), 로그인한 클로드 코드, Gmail·마이크로소프트 365·SMTP 중 하나의 메일함.

💰 유료 필요: Claude Pro/Max 구독(메일 작성·답장 판단에 사용량 소모), 발송용 보조 도메인 구입비, Google Workspace 메일함(월 7달러부터), 주소 검증 키(Reoon 월 600건·ZeroBounce 월 100건 무료 한도 초과 시 유료)
✅ 무료 대안: 업체 찾기 기본 소스인 OpenStreetMap은 무료, 사이트 읽기(홈페이지·robots.txt·sitemap.xml·팀/채용 페이지)는 모델 호출 없이 무료

## 따라하기

### STEP 1. 준비물 확인 (3분)

파이썬과 클로드 코드 버전을 먼저 확인해 설치가 중간에 멈추지 않게 합니다.

```
python3 --version
claude --version
```

성공하면 `Python 3.13`으로 시작하는 버전과, 숫자 뒤에 `(Claude Code)`가 붙은 버전이 보입니다.

- 파이썬이 없다고 나오면: 맥 기본 파이썬은 3.9라 하비가 돌지 않습니다. 홈브루가 있다면 `brew install python@3.13`으로 설치하세요.
- 클로드 코드가 오래됐다면: STEP 2의 `harvey status --check`에서 Brain 줄이 `present`로 끝나지 않으면 `claude update`를 실행하세요.
- 로그인이 안 돼 있다면: `claude`를 한 번 실행해 Pro 또는 Max 구독 계정으로 로그인하세요.

### STEP 2. 하비 설치 (5분)

다른 프로그램과 섞이지 않도록 전용 가상 환경(`.venv`)에 설치합니다. 터미널을 새로 열 때마다 `source .venv/bin/activate`로 켜야 합니다.

설치 후 `harvey status --check`로 하비-클로드 연결을 확인합니다. 성공하면 맨 아래 `Brain:` 줄에 `Claude CLI isolation flags present`가 보입니다. 같은 화면의 `Postal address: MISSING`은 STEP 5에서 채웁니다.

- 설치가 어렵다면: harvey 폴더에서 `claude`를 실행하고 첫 메시지로 `set up Harvey for me`라고 보내세요. 저장소 안내 파일이 클로드 코드를 설치 도우미로 바꿔 빠진 것만 차례로 채웁니다.
- `command not found: harvey`가 나오면 `source .venv/bin/activate`를 먼저 실행하세요.

### STEP 3. 내 상품 가르치기 (5분)

하비가 무엇을 파는지 알도록 내 상품 사이트를 읽혀 상품 지식 파일을 만듭니다. 이 명령은 클로드를 부르므로 구독 사용량이 조금 나갑니다.

```
❌ 상품 소개가 없는 블로그 글 하나의 주소를 넣는 것
✅ 상품, 가격, 고객 사례가 이어진 홈페이지 주소를 넣는 것
```

학습이 끝나면 아래 두 파일이 만들어지거나 갱신됩니다(둘 다 내 컴퓨터에만 남고 GitHub에서 제외됨):

| 파일 | 담기는 것 |
|---|---|
| `harvey.local.yaml` | 상품, 고객층(icp), 회사 정보 |
| `skills/product_knowledge.md` | 상품 장점, 가격, 해결하는 문제 |

`open -e harvey.local.yaml`로 열어 `icp:` 아래를 내 고객에 맞게 고치세요. 줄 앞의 들여쓰기는 그대로 두고 값만 바꿔야 합니다.

- **industries(업종)**: 무료 소스는 가게가 있는 업종만 찾습니다. 치과(dentist), 변호사(lawyer), 배관(plumb), 냉난방(hvac) 같은 단어를 쓰세요.
- **geography(지역)**: 기본값은 United States. "Austin, TX" 처럼 도시로 좁히세요.
- **메일 언어**: 메일 규칙과 예시가 영어 기준이라 해외 업체에 영어로 보내는 영업에 가장 잘 맞습니다.

### STEP 4. 고객 신호 고르고 업체 찾기 (5분)

어떤 업체를 좋은 고객으로 볼지 "신호"를 확정하고, 그 기준으로 업체 목록을 모읍니다. 신호는 하비가 업체에서 찾아내는 사실입니다("온라인 예약이 없다", "블로그가 멈췄다", "구글 광고를 돌린다" 등). 신호는 23가지이고, 확정하기 전에는 하나도 모으지 않습니다.

```
❌ harvey signals --confirm all 로 유료 신호까지 한꺼번에 켜는 것
✅ 무료 신호만 먼저 켜고, 검색 순위(SERP_RANK) 같은 유료 신호는 필요할 때 이름으로 하나씩 켜는 것
```

확인하면 `Signals — 0 confirmed, 23 awaiting you, 0 off`가 보이고, 쿼리 목록과 `Estimated cost: $0.0000 (cap: $1.00)`가 나오면 무료 소스로 찾는다는 뜻입니다. 처음엔 5곳만 모아 `DISCOVER — 5 results across 1 queries`를 확인하고, 업체 사이트를 읽혀 신호를 채우면 `Read … sites → … observations (free)`가 나옵니다.

- `Nothing to profile.`: 읽을 사이트가 없다는 뜻. 무료 지도 데이터 업체는 웹사이트 칸이 비어 있는 경우가 많고, 이 업체들에는 `NO_WEBSITE` 신호가 붙습니다.
- `OpenStreetMap has no category for 'SaaS'`: 업종 단어를 STEP 3의 가게 업종으로 바꾸세요.
- `502 Bad Gateway`: 무료 공공 서버가 붐비는 것. 몇 분 뒤 같은 명령을 다시 실행하세요.
- 더 많은 업체가 필요하면 `harvey discover --providers`로 유료 소스 가격을 비교하세요.

웹사이트를 만들어 파는 경우 내 상품이 바로 해결하는 신호를 기준으로 고르세요. 첫 후보는 `NO_WEBSITE`(웹사이트 없음), 그다음은 `NO_ONLINE_BOOKING`(온라인 예약 없음), `BLOG_STALE`(멈춘 블로그)입니다.

### STEP 5. 메일함 연결하고 첫 초안 승인하기 (10분)

1. **발송용 메일함 만들기**: 평소 쓰는 도메인 말고 새 보조 도메인에 메일함을 만드세요(예: acme.com 대신 getacme.com). 본 도메인이 스팸으로 찍히면 평소 메일까지 막힙니다. 도메인 판매 업체에서 보조 도메인을 사고, Google Workspace에 가입하며 그 도메인을 연결해 보낼 메일함을 하나 만들고, 관리 콘솔 안내대로 SPF·DKIM·DMARC를 등록합니다. (SPF·DKIM·DMARC는 내 도메인이 보낸 메일이 진짜임을 증명하는 도메인 설정 세 가지입니다. 셋 다 없으면 받는 쪽이 스팸함으로 보냅니다.)

2. **Gmail API 클라이언트 ID·시크릿 받기**: Google Cloud 콘솔에서 새 프로젝트를 만들고 Gmail API를 사용 설정합니다. API 및 서비스 → 사용자 인증 정보 → OAuth 클라이언트 ID 만들기에서 유형을 데스크톱 앱으로 고른 뒤 클라이언트 ID와 보안 비밀번호를 복사해 둡니다.

3. **주소 검증 키 받기**: Reoon이나 ZeroBounce 중 하나에 가입해 API 키를 받습니다. 키가 없으면 찾은 주소가 전부 guess로 남아 한 통도 나가지 않습니다.

4. **값 넣기**: 빈 설정 파일을 만들어 열고, 아래 표의 값을 `=` 바로 뒤에 붙여 넣고 저장합니다.

| 준비물 | 넣는 곳 |
|---|---|
| Gmail API 클라이언트 ID·시크릿 | `.env`의 `GMAIL_CLIENT_ID`, `GMAIL_CLIENT_SECRET` |
| 주소 검증 키(Reoon 또는 ZeroBounce 하나) | `.env`의 `REOON_API_KEY` 또는 `ZEROBOUNCE_API_KEY` |
| 내 우편 주소 | `harvey.local.yaml`의 `compliance.postal_address` |

- `.env`는 이름이 점으로 시작하는 숨김 파일이라 Finder에서는 Cmd+Shift+.을 눌러야 보입니다.
- 우편 주소는 `open -e harvey.local.yaml`로 열어 `compliance:` 아래 `postal_address: ""`의 따옴표 안에 적으세요. 모든 콜드메일 아래에 수신 거부 문장과 이 주소가 붙습니다.
- `.env`의 키는 남에게 보여 주지 마세요.

5. **로그인하고 발송 준비 점검하기**: `.env`를 저장한 뒤 Gmail 로그인을 실행하면 브라우저에 구글 로그인 창이 열리고, 허용하면 `Gmail authorized`가 들어간 줄이 나옵니다. 이어서 `harvey warmup`이 내 도메인의 발송 준비 상태(SPF·DKIM·DMARC, 도메인 나이, 차단 목록)를 점검합니다.

   - 점검에서 FAIL이 나오면 그 항목을 고친 뒤 2~4주 워밍업을 거쳐 보내세요. 첫날부터 많이 보내면 스팸함으로 갑니다.
   - 한국 업체에 보낼 때: 광고성 메일은 받는 사람의 사전 동의가 필요할 수 있습니다. 보내기 전에 KISA 불법스팸대응센터 안내를 확인하세요.

6. **대시보드와 하비 켜기**: 대시보드를 켜면 `Harvey Dashboard running`과 `http://127.0.0.1:5555/#token=…` 형태의 잠금 해제 링크가 나옵니다(토큰은 남에게 보여 주지 마세요). 새 터미널 창을 열어 harvey 폴더에서 가상 환경을 다시 켠 뒤 하비 본체를 켜면 `Harvey is online.`이 나오고, 하비가 하는 일이 시간과 함께 계속 기록됩니다.

   - 답장은 하비가 계속 챙깁니다: 켜 둔 동안 15분마다 답장을 읽어 답장 초안까지 써 두고, 나는 Outbox에서 승인만 하면 됩니다.
   - 24시간 가깝게 돌리려면: 쉬는 시간 기본값이 미국 동부 시간 22~07시입니다. `harvey.local.yaml`의 `usage.quiet_hours`에서 쉬는 시간을 줄이고, 맥이 잠자기에 들어가지 않게 `harvey run` 대신 `caffeinate -i harvey run`으로 켜세요. 노트북 덮개를 닫으면 멈춥니다.
   - 사용량 상한: `max_daily_claude_percent: 80`이 기본이라 구독 사용량의 20%는 내 작업용으로 남겨 둡니다.

대시보드의 Outbox에서 메일을 한 통씩 읽고 키 하나로 정합니다.

- **A**: 승인 → 발송 대기로 넘어갑니다.
- **E**: 수정 → 문장을 고친 뒤 승인합니다.
- **R**: 거절 → 이 메일은 나가지 않습니다.

첫 메일은 상품을 팔지 않고 관찰 하나와 질문 하나로 끝나야 정상입니다.

```
❌ 첫날부터 harvey outbox --approve-all 로 전부 승인하는 것
✅ 첫 문장이 그 업체에서 본 사실인지, 주소가 verified 인지 보고 한 통씩 승인하는 것
```

- **답장**: Conversations에 앞서 보낸 메일과 함께 쌓입니다. 하비가 답장 초안을 쓰면 Outbox에서 같은 방식으로 승인합니다.
- **넘어온 대화**: 계약 요청처럼 하비가 안전하게 답할 수 없는 대화는 맨 위로 옵니다. 직접 이어 가세요.
- **미팅 잡기**: 관심을 보인 답장에는 하비가 구체적인 시간 2~3개를 제안하는 답장 초안을 씁니다. 그 시간이 내 일정과 맞는지 보고 승인하세요.

되돌리기(보내는 것만 바로 멈추기): 실행하면 `Sending paused. Nothing will leave the outbox.`가 보이고 발송이 멈춥니다. 다시 켜려면 `harvey sending resume`, 하비 전체를 끄려면 `harvey run` 창에서 Ctrl+C.

## 활용 예시

- **동네 업종 대상 사이트 제작 영업**: `industries: dentist, plumb, hvac`, `geography: "Austin, TX"`로 설정 → `NO_WEBSITE`, `NO_ONLINE_BOOKING` 신호 켬 → 웹사이트 없는 치과·배관 업체를 자동으로 찾아 "온라인 예약이 없으시네요" 같은 관찰 기반 첫 메일 초안이 Outbox에 쌓임
- **해외 SaaS 영업**: 상품 사이트를 학습시켜 icp를 "스타트업"으로 좁히고, 멈춘 블로그(`BLOG_STALE`)를 신호로 선택 → 영어 3통 시퀀스 초안이 자동 생성되어 검토·승인만 반복
- **답장 자동 응대**: 하비를 켜 둔 채 외출 → 복귀 시 Outbox에 답장 초안과 미팅 시간 제안이 이미 쌓여 있어 A/E/R 키로만 처리

## 주의사항

- 메일은 기본값으로 전부 내 승인을 기다리며, 승인 전에는 아무것도 나가지 않습니다.
- 본 도메인이 아닌 보조 도메인으로 발송해야 하며, SPF·DKIM·DMARC 미설정 시 스팸함으로 직행합니다.
- 주소 검증 키가 없으면 모든 주소가 guess로 남아 발송이 막힙니다.
- 한국 업체 대상 발송은 KISA 불법스팸대응센터 기준상 사전 동의가 필요할 수 있습니다.
- 유료 신호(SERP_RANK 등)를 한꺼번에 켜지 말고 비용을 확인하며 하나씩 켜세요.
- 메일이 너무 세게 나오면 `skills/email_frameworks.md`, 반론 대응이 이상하면 `skills/objection_handling.md`를 고치면 다음 실행부터 바로 반영됩니다.

## 출처

- [https://lazyowen.com/guides/claude-harvey-sales-agent?fbclid=PAVERFWAVJAedleHRuA2FlbQIxMABwZG9mAmZkaWQWUQ5EBvpQ12iyX9I_9FYpmAmODU77L3NydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp7cFBupmv7dRELGgBWcIVHq_Wfl1sB07IGThrtmglJ_JwZQDS6EEC0oAqgez_aem_Dwu_GM-L3BSi9KlYF2E_BA](https://lazyowen.com/guides/claude-harvey-sales-agent?fbclid=PAVERFWAVJAedleHRuA2FlbQIxMABwZG9mAmZkaWQWUQ5EBvpQ12iyX9I_9FYpmAmODU77L3NydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp7cFBupmv7dRELGgBWcIVHq_Wfl1sB07IGThrtmglJ_JwZQDS6EEC0oAqgez_aem_Dwu_GM-L3BSi9KlYF2E_BA)
