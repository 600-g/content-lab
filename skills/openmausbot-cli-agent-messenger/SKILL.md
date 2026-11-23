---
name: openmausbot-cli-agent-messenger
description: **OpenMausBot**은 이미 로그인해 둔 claude·codex·grok **CLI**를 텔레그램 같은 메신저 UI 하나로 묶어, 봇마다 채팅으로 작업을 맡기는 오픈소스 앱이다.
origin: content-lab
created: 2026-11-02
grade: C
difficulty: 중급
category: 자동화
ai_tools: ["Claude", "Codex"]
sources:
  - https://www.instagram.com/p/DfO6IOsD9SG/?vrfl=emZ4dWYyZndwOTE0
---

# CLI 에이전트 메신저로 묶기

💡 **OpenMausBot**은 이미 로그인해 둔 claude·codex·grok **CLI**를 텔레그램 같은 메신저 UI 하나로 묶어, 봇마다 채팅으로 작업을 맡기는 오픈소스 앱이다.

## 이게 뭔가요?

Claude와 Codex를 창마다 따로 열어 두고 오가며 일을 시키다 지친 사람들을 위한 앱이다. **OpenMausBot**은 이미 설치·로그인해 둔 claude·codex·grok CLI 위에서 돌아가므로 새 구독이 필요 없고, 봇 하나하나가 실제 에이전트로 동작한다. GitHub에서 1.1만 스타를 받은 오픈소스 프로젝트(milind-soni/OpenMausBot)이며 Apache-2.0 라이선스로 공개되어 있다.

좌측 목록에 봇을 추가하면 각 봇마다 성격과 모델을 따로 지정할 수 있고, 대화 도중에도 모델을 바꿀 수 있다. 우측 패널에서 봇이 작업할 컴퓨터(클라우드 리눅스 데스크톱 또는 로컬 VM)를 붙이면 봇이 일하는 화면을 실시간으로 지켜볼 수 있다. 셸 명령 실행이나 파일 수정이 필요한 순간에는 채팅 안에 승인 카드가 떠서 허용·거부를 먼저 물어본다.

💰 유료 필요: 클라우드 컴퓨터(Boat)는 체험 기간이 끝나면 유료, 앱 연동(Composio)도 별도 키가 필요하다.
✅ 무료 대안: 우측 패널 "Runs on" 에서 Cloud box 대신 **This Mac**을 선택하면 로컬 VM으로 무료로 돌릴 수 있다.

## 따라하기

1. claude·codex·grok CLI 중 하나 이상을 미리 설치하고 로그인해 둔다 (기존 계정 그대로 사용 가능, 새 구독 불필요)
2. GitHub 공식 릴리스(github.com/milind-soni/OpenMausBot)에서 맥·윈도우·우분투용 설치 파일을 받는다
3. 앱을 실행하고 좌측 봇 목록에서 새 봇을 만들어 이름·성격·모델을 지정한다 (예: Atlas = Claude Haiku 4.5, Emaily = Claude Sonnet 5)
4. 우측 **Computer** 패널에서 "Runs on"을 Cloud box(유료) / This Mac(무료) / Off 중 하나로 고른다
5. 필요하면 Automations · Plugins 탭에서 Composio 연동 키를 입력해 외부 앱을 연결한다
6. 채팅창에 메시지를 입력해 작업을 맡긴다 — 셸 명령이나 파일 수정이 필요하면 승인 카드가 뜨고, 허용/거부를 누르거나 제시된 옵션을 고르면 이어서 진행된다
7. Routines 기능으로 반복 작업을 스케줄에 올려 자동 실행시킬 수 있다

## 활용 예시

**예시 1 — Atlas 봇에게 도구 호출을 맡기는 대화 (공식 스크린샷 원문)**

```
(사용자) Use the ask_user tool to ask me which city I want
the weather for, with options Tokyo, Berlin, and Lisbon.

✓ ToolSearch
✓ mcp__ogb__ask_user

Your bot has a question
Which city would you like the weather for?
A Tokyo
B Berlin
C Lisbon
```

→ "Lisbon"을 선택하면 다음과 같이 응답한다:

```
You chose Lisbon! I'd get the weather for you, but I don't
have a weather API tool available right now. Is there
something else I can help you with?
```

**예시 2 — Brody 봇에게 데이터 분석을 맡긴 결과 (공식 스크린샷 원문)**

```
fills the biggest gap — the original map is c. 2021 and
misses the entire AI wave.
OpenAI, Anthropic, Databricks, Scale AI, Anysphere (Cursor),
Coinbase, Affirm, Allbirds, AngelList are all now in, plus
VC firms like Accel and 500 Global.

Columns: Company · Source · Category · Market Cap ($B) ·
Cap as of · City · Coord precision · Latitude · Longitude ·
Website · Founded · Employees · Industry · Description.
Sheets: Companies, Summary, and a Notes sheet documenting
provenance and caveats.

Four things to know before you use it:
- Coordinates differ in precision by source. The original
148 have exact HQ coords; the new rows only have city-level
coords. There's a Coord precision column so you can filter.
If you map these as-is, 287 SF companies will stack on one
pin.
- Market cap is nearly useless as a cross-row comparison.
Wikidata has it for only ~21 companies and the dates are
wildly inconsistent — Nvidia is $4.75T as of Feb 2026,
Airbnb $76.5B as of Feb 2023. I kept the Cap as of column
so every figure is self-documenting. Don't sort by this.
- The notability filter cuts both ways. Requiring ≥4
sitelinks keeps out junk but also drops newer private
startups with thin Wikipedia coverage — Figma is missing,
for instance. If you want that, the fix is a
funding-database source, which is where paid APIs come in.
- Defunct companies are included. Wikidata doesn't flag
these consistently, so Alexa Internet, Adscape, and
Cromemco sit alongside live ones.

I did the reverse of what you might expect on filtering: my
first two attempts pulled 2,289 and 2,236 rows, but they
were contaminated — one of my city IDs was St. Petersburg,
Russia, which dragged in oil refineries, and the unfiltered
set included counties, sports teams, and the Black Panther
Party. The 977 is after cleaning that out.

If you can approve web search on the next turn, the
highest-value follow-up is refreshing market caps to
current figures and adding the private-startup valuations
Wikidata lacks.
```

**예시 3 — Emaily 봇의 온보딩 질문 (공식 스크린샷 원문)**

```
Hey — I'm your new bot. Nice to meet you.

What do you mostly want help with?
Pick whatever's closest; we can always expand from there.
A Work & projects
B Writing & research
C Life admin
D A bit of everything
Type your own answer
```

## 주의사항

- claude·codex·grok CLI 중 최소 하나는 사전에 설치·로그인해 둬야 앱이 동작한다
- 클라우드 컴퓨터(Boat)는 체험 기간이 끝나면 유료 전환된다
- 앱 연결(Composio)과 클라우드 컴퓨터(Boat) 모두 각자 발급받은 키를 README 안내대로 직접 입력해야 사용 가능하다
- README 기준으로 대화 기록과 API 키는 외부 서버가 아닌 내 컴퓨터에 저장된다

## 출처

- [https://www.instagram.com/p/DfO6IOsD9SG/?vrfl=emZ4dWYyZndwOTE0](https://www.instagram.com/p/DfO6IOsD9SG/?vrfl=emZ4dWYyZndwOTE0)
