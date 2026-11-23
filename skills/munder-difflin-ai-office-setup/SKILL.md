---
name: munder-difflin-ai-office-setup
description: **먼더 디플린(Munder Difflin)** 은 Claude Code·Codex·Antigravity·Gemini CLI 같은 터미널 코딩 에이전트를 픽셀 사무실 화면에 '직원'으로 앉히고, 팀장 **마이클**에게 목표 한 줄만 주면 조사·개발·리뷰·테스트로 나눠 맡기는 MIT 오픈소스 데스크톱 앱이다. 설치·첫 설정·직원 추가·예산 장치, 설치 없이 claude.ai 에서 띄우는 프롬프트판까지 다룬다.
origin: content-lab
created: 2026-10-14
grade: S
difficulty: 중급
category: 자동화
ai_tools: ["Claude", "Claude Code", "Codex", "Gemini", "Ollama"]
sources:
  - https://lazyowen.com/guides/munder-difflin-ai-office-setup?fbclid=PAVERFWAU7Lk9leHRuA2FlbQIxMABwZG9mAmZkaWQWUQMCkGtY4Pe36kkUYLfRbMjvET9NknNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp_Wh6IxgMdcwhiLP6n-OzbdBmzW4qpTJgixx7U5-AWw9R4LBWKx_VfG7OpLI_aem_QVbVZwZXHxmsdRWIWe3YvQ
  - https://www.instagram.com/p/De6O45Rj6KK/?img_index=2&xtok=bnV4djNqemZibXI4
  - https://every-ai-guides.vercel.app/posts/ai-pixel-office-free?from=dm&post=s21&fbclid=PAVERFWAVLFG5leHRuA2FlbQIxMABwZG9mAmZkaWQWUQ8uWSuYb2N4hgzT1mGkv6gAW5CJg3NydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp1agY8dj9zT042-EJpirJmu0_qZ5Fv6k41Bpobxkfd-k_98oKZGiu02shC0h_aem_QLmlS6WmPO7i06fYfLMA8w
  - https://github.com/HarnessMD/munder-difflin
originals:
  - munder-difflin-ai-office-setup | AI 오피스 통째로 고용하기 | https://lazyowen.com/guides/munder-difflin-ai-office-setup?fbclid=PAVERFWAU7Lk9leHRuA2FlbQIxMABwZG9mAmZkaWQWUQMCkGtY4Pe36kkUYLfRbMjvET9NknNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp_Wh6IxgMdcwhiLP6n-OzbdBmzW4qpTJgixx7U5-AWw9R4LBWKx_VfG7OpLI_aem_QVbVZwZXHxmsdRWIWe3YvQ
  - munder-difflin-multi-agent-office | 에이전트 팀 꾸려 일 맡기기 | https://lazyowen.com/guides/munder-difflin-ai-office-setup?fbclid=PAVERFWAU8lmdleHRuA2FlbQIxMABwZG9mAmZkaWQWUQSmZBHx9KwpPy3exPJ9NRYmnXZ2D3NydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABpwPxRe-vucig_iOz4YoYUDL-WBAHUKkFRu4uxJj742KIMurFLYictVMDLdIx_aem_Pfl2VcQv3DswnB0MNfb3fg
  - munder-difflin-pixel-office-agent-manager | 여러 코딩 에이전트 한 화면 관제 | https://www.instagram.com/p/De6O45Rj6KK/?img_index=2&xtok=bnV4djNqemZibXI4
  - munder-difflin-ai-pixel-office | AI 직원에게 업무 나눠주기 | https://every-ai-guides.vercel.app/posts/ai-pixel-office-free?from=dm&post=s21&fbclid=PAVERFWAVLFG5leHRuA2FlbQIxMABwZG9mAmZkaWQWUQ8uWSuYb2N4hgzT1mGkv6gAW5CJg3NydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp1agY8dj9zT042-EJpirJmu0_qZ5Fv6k41Bpobxkfd-k_98oKZGiu02shC0h_aem_QLmlS6WmPO7i06fYfLMA8w
---

# AI 직원 사무실로 에이전트 부리기

💡 **먼더 디플린(Munder Difflin)** 은 Claude Code·Codex·Antigravity·Gemini CLI 같은 터미널 코딩 에이전트를 픽셀 사무실 화면에 '직원'으로 앉히고, 팀장 **마이클**에게 목표 한 줄만 주면 조사·개발·리뷰·테스트로 나눠 맡기는 MIT 오픈소스 데스크톱 앱이다. 설치·첫 설정·직원 추가·예산 장치, 설치 없이 claude.ai 에서 띄우는 프롬프트판까지 다룬다.

## 이게 뭔가요?

에이전트 창을 여러 개 띄워 오가며 일을 시키는 대신, 전부 한 화면의 '사무실'에 모은다. 터미널 하나가 책상에 앉은 직원 하나가 되고, 일하면 캐릭터가 움직이고, 서로 일을 넘기면 봉투가 날아간다. 책상을 누르면 그 직원의 터미널이 실시간으로 열려 직접 입력할 수도 있다.

- **챗봇이 아니다.** 앱 안에 AI 모델이 없다. 이미 깔린 Claude Code·Codex 같은 에이전트를 '엔진'으로 감싸는 조율 레이어다
- **지시는 한 번, 일은 여럿이.** 팀장(기본 Michael)에게만 말하면 팀장이 일을 쪼개 직원에게 나눈다. 돈이 드는 일·지우는 일은 실행 전에 승인을 받는다
- **직원마다 기억이 남는다.** 앱을 껐다 켜도 배운 내용을 이어 간다
- 시트콤 '오피스'의 회사명 패러디. 캐릭터는 Michael·Jim·Pam·Dwight·Kevin·Angela·Oscar 등 15명. NBC 와 공식 관계는 없다
- 관리 HarnessMD, MIT(픽셀 아트워크는 별도 라이선스), 깃허브 스타 약 9,000개, 최신 v0.5.5(2026-10 확인). 맥(애플 실리콘·인텔 공용)·윈도·리눅스

| 지금 쓰는 것 | 엔진으로 고를 것 |
|---|---|
| Claude Pro·Max 구독 | Claude Code (앱 기본값) |
| ChatGPT Plus·Pro 구독 | Codex |
| 구독 없음 | Antigravity (구글 계정, 명령어 `agy`) 또는 Ollama·LM Studio·vLLM 로컬 모델 |
| AI 회사 API 키 | OpenCode |

💰 유료 필요: 앱은 무료지만 직원이 쓰는 엔진은 그 엔진의 구독·API 사용량을 그대로 쓴다. 직원이 많을수록 한도가 빨리 찬다. 앱의 Pro(연 150달러)는 할 일·받은 편지함·회의 기록·받아쓰기 화면만 더한다 — 사무실 지도·직원·기억·예산은 무료판(Classic)에 있다
✅ 무료 대안: Antigravity 나 로컬 모델(Ollama 등)을 엔진으로 쓰거나, 아래 '설치 없이 체험' 프롬프트를 claude.ai 무료 계정에 붙여 넣는다

## 따라하기

| 상황 | 방법 |
|---|---|
| 실제 에이전트를 사무실에 모아 운영 | STEP 1~6 |
| 설치 없이 분위기만 체험 | 'claude.ai 프롬프트판' |

### STEP 1. 엔진 설치하고 **로그인까지** (5분)

쓰는 구독에 맞는 엔진 **하나만** 먼저 깐다. 터미널(맥: Cmd+Space → 터미널 / 윈도: 시작 → PowerShell)에 붙여 넣는다.

맥·리눅스:

```bash
# Claude Code
curl -fsSL https://claude.ai/install.sh | bash
# Codex
curl -fsSL https://chatgpt.com/codex/install.sh | sh
# Antigravity
curl -fsSL https://antigravity.google/cli/install.sh | bash
```

윈도 PowerShell:

```powershell
# Claude Code
irm https://claude.ai/install.ps1 | iex
# Codex
powershell -ExecutionPolicy ByPass -c "irm https://chatgpt.com/codex/install.ps1 | iex"
# Antigravity
irm https://antigravity.google/cli/install.ps1 | iex
```

터미널을 새로 열고 `claude`(또는 `codex`, `agy`)를 **한 번 실행해 브라우저 로그인을 끝낸다.** 입력칸이 뜨면 `/exit` 로 나온다.

❌ 설치만 하고 앱을 연다 → 직원이 켜지자마자 꺼진다
✅ 로그인까지 끝내고 `claude --version` 에 숫자가 나오는 걸 본 뒤 앱을 연다

### STEP 2. 앱 내려받아 설치 (3분)

[github.com/HarnessMD/munder-difflin](https://github.com/HarnessMD/munder-difflin) 의 Releases(또는 harnessmd.com/download)에서 내 OS 파일 하나만 받는다. Node.js·소스 코드는 필요 없다.

| OS | 파일 | 설치 |
|---|---|---|
| 맥 | `…-mac-universal.dmg` | 앱을 응용 프로그램 폴더로 끌어 놓기. 안 열리면 시스템 설정 → 개인정보 보호 및 보안 → 그래도 열기 |
| 윈도 | `…-win-x64-setup.exe` | 실행. SmartScreen 경고면 추가 정보 → 실행. 설치가 막히면 `…-win-x64-portable.exe`(설치 없이 실행) |
| 리눅스 | `…-linux-x86_64.AppImage` | `chmod +x <파일>.AppImage` 후 실행 |

정품 확인이 필요하면 `shasum -a 256 <파일>` 값을 릴리스의 `SHA256SUMS.txt` 와 대조한다.

### STEP 3. 첫 설정 마법사 (5분)

1. "How are you using Munder Difflin?" → **On my own**
2. **Open browser to sign in** 으로 이메일 로그인·가입
3. 작업공간 이름(띄어쓰기 불가)과 **일할 폴더**를 정한다 — 처음엔 **새로 만든 빈 폴더.** 홈 폴더·중요 폴더는 피한다. 개발자가 아니면 **non technical** 을 고르면 용어가 쉬워진다
4. 팀장 이름 **Michael**, 엔진은 STEP 1 에서 깐 것. 옆에 **Installed** 가 보여야 한다. 팀장에게는 쓸 수 있는 가장 좋은 모델을 준다(계획·분배 자리)
5. **Open the workspace** → "Go PRO" 창이 뜨면 **Continue with the free version**

엔진이 "설치 안 됨"으로 나오면 앱을 완전히 껐다 다시 연다 — 앱은 켜질 때만 도구를 찾는다. 설정의 **Prerequisites** 화면에서 준비 상태를 한눈에 본다.

### STEP 4. 예산·자율 범위부터 건다 (2분)

기본값은 묻지 않고 일하는 **Autonomous** 다. 첫 일 전에 바꾼다.

1. 오른쪽 위 톱니바퀴 → **Autonomy & Budgets**
2. 처음엔 'LET AGENTS WORK ON THEIR OWN' 을 **끄고**(파일 변경·명령 실행 전에 먼저 묻는다) 몇 번 지켜본 뒤 켠다
3. **CIRCUIT BREAKER** on, **FLOOR TOKEN BUDGET** 에 전체 한도를 적고 save — 한도를 넘는 직원은 먼저 말리고, 그래도 안 되면 멈춘다

### STEP 5. 마이클에게 첫 일 (10분)

오른쪽 아래 **Message Michael** 칸에 '끝났을 때의 모습'을 또렷하게 적는다.

```text
내 목표: <내 목표>
결과: <최종 결과물>
맥락: <결과를 위한 추가 맥락>
제약: <제약 사항>
```

❌ `내 스타트업 만들어 줘`
✅ `내 자동화 상품 랜딩 페이지를 조사부터 화면, 구현, 테스트까지 끝내고 요약을 보내 줘. 내 결정이 꼭 필요할 때만 물어봐.`

사무실에서 마이클이 일을 쪼개 봉투로 넘기는 게 보인다. 오른쪽 **tasks** 탭에서 누가 무엇을 하는지(TODO·DOING) 본다. 결과물은 직원을 누르고 **IDE** 로 앱 안에서 연다. 되묻기만 반복하면 '결과' 줄을 더 구체적으로 고쳐 다시 보낸다.

### STEP 6. 직원 늘리고 역할 나누기 (10분)

다섯 명에게 같은 일을 시키면 결과도 다섯 번 겹친다. **두세 명**으로 시작한다. 오른쪽 패널 **+ add agent** 의 4칸을 채운다.

| 칸 | 채울 것 |
|---|---|
| 1 IDENTITY | 이름(역할을 한 줄로), 캐릭터, 색 |
| 2 WORKSPACE | 작업 폴더, 격리(isolation), 이전 세션 재개(resume) |
| 3 ENGINE | 엔진(Claude Code·Codex·Gemini CLI·Antigravity·OpenCode·로컬 모델), 모델, 실행 명령 |
| 4 BRIEFING | 소개, 목표 |

`generate one with AI…` 로 자동으로 채우거나 `import hire…` 로 미리 만든 `.json` manifest 를 불러온다. **spawn** 을 눌러야 실제로 생긴다. 기본 역할 4종과 브리핑 예:

- **조사**: `인터넷에서 경쟁사 제품 동향을 조사하고 요약 보고서를 작성해줘.`
- **개발**: 실제로 만든다
- **리뷰**: 만든 것을 점검한다
- **테스트**: 돌려 보고 문제를 찾는다

엔진은 섞어도 된다 — 쉬운 일은 가벼운 엔진·로컬 모델에, 어려운 일은 구독 엔진에.

### 설치 없이 체험 — claude.ai 프롬프트판

claude.ai 새 대화(무료 계정 가능)에 붙여 넣으면 브라우저 안에서 픽셀 사무실·칸반 보드·검수·최종 보고가 도는 아티팩트를 만든다. 〔 〕만 바꾼다.

```text
픽셀 아트 AI 사무실을 아티팩트(HTML 한 파일)로 만들어줘.

[우리 회사]
- 회사 이름: 〔예: 에브리 컴퍼니〕
- 팀장: 〔예: 마이클 — 일을 쪼개서 나눠 주고 결과를 모아 보고함〕
- 직원 4명(이름 — 맡은 일): 〔예: 짐 — 자료 조사 / 팸 — 글쓰기 / 드와이트 — 숫자·표 정리 / 앤젤라 — 검수〕

[화면]
- 위에서 내려다보는 2D 픽셀 사무실. canvas 하나에 그리고 image-rendering: pixelated 로 또렷하게.
- 바닥 타일, 벽, 책상과 모니터, 회의 테이블, 화분, 정수기, 팀장실을 그려 넣어.
- 사람은 16×16 픽셀 캐릭터로 직접 그리고 화면에서는 3배로 키워 또렷하게 보이게(머리·얼굴·셔츠 색을 사람마다 다르게). 걸을 때 두 프레임 걷기 동작.
- 팀장실에 팀장 책상, 큰 방에 직원 책상을 사람 수만큼 놓고 직원마다 자기 책상을 정해. 일할 땐 자기 책상 의자에 앉아 있고, 쪽지를 줄 때만 걸어가.
- 캐릭터 머리 위에 상태 꼬리표: idle(쉬는 중) · starting up(시작) · working(작업 중) · awaiting(검토 대기) · done(끝). 꼬리표·이름·말풍선이 서로 겹치지 않게.
- 오른쪽에 칸반 보드: 할 일 / 하는 중 / 검토 / 끝. 일이 움직이면 카드도 옮겨져.
- 아래에 사무실 로그(누가 누구에게 쪽지를 줬는지 시간순).

[동작]
1. 아래 입력창에 내가 할 일을 한 줄 적고 「맡기기」를 누르면 시작.
2. 팀장이 그 일을 직원 수만큼 작은 일로 쪼개 칸반 「할 일」에 카드로 올려.
3. 팀장이 각 직원 책상까지 걸어가서 쪽지를 건네(말풍선). 직원은 starting up → working.
4. 직원이 일을 끝내면 검수 담당에게 걸어가 결과를 넘겨(awaiting). 검수가 통과시키면 done, 고칠 게 있으면 되돌려 보내.
5. 다 끝나면 팀장이 결과를 한 문서로 모아 화면 오른쪽 「최종 보고」 칸에 보여 줘.
- 직원 카드를 누르면 그 직원이 쓴 결과 전문이 보여.

[실제로 일하게]
- 일을 쪼개는 것, 직원마다 결과를 쓰는 것, 검수 의견, 최종 보고는 window.claude.complete 로 실제로 써 줘. 한국어로.
- 응답은 JSON 으로 받도록 프롬프트를 짜고, 파싱이 실패하면 한 번 다시 물어.
- 직원은 동시에 걸어 다니되, 실제 요청은 한 번에 하나씩 순서대로 보내.
- window.claude.complete 가 없으면 「데모 모드」로 미리 써 둔 예시 결과를 써서 같은 흐름을 보여 줘.

[규칙]
- 외부 이미지·외부 라이브러리 없이 HTML·CSS·JS 한 파일로.
- localStorage 는 쓰지 마.
- 화면 글자는 전부 한국어.
```

멈추면 `진행이 멈췄어. 콘솔 오류를 보고 고쳐줘`, 직원을 늘리려면 `직원 2명 추가해줘: 〔이름 — 맡은 일〕`.

## 활용 예시

**영수증 정리** — 직원 1명이면 충분한 일

```text
문서 폴더 안의 「영수증」 폴더를 열어 줘. PDF를 문서 안에 적힌 날짜 기준으로 연도별 폴더에 나눠 담고, 읽지 못한 파일은 목록으로 알려 줘.
```

**시장 조사** — 직원 3명 분업

```text
「30대 직장인용 단백질 간식」 시장을 조사해 줘. 직원 셋을 뽑아서 하나는 경쟁 제품 10개 가격·특징 표, 하나는 후기에서 불만 5가지, 하나는 둘을 합친 한 장짜리 보고서를 맡겨. 끝나면 보고서 파일 위치를 알려 줘.
```

**매일 아침 브리핑**

```text
매일 아침 9시에 「AI 도구」 새 소식 5개를 모아 한 줄씩 정리해서 briefing 폴더에 날짜 이름으로 저장해 줘. 일을 쪼개서 직원한테 나눠 주고, 나한테는 끝났을 때만 알려 줘.
```

**인스타 콘텐츠**: `마이클, 이번 주 인스타 캐러셀 기획해줘` — 기획·글쓰기·검토 직원 3명으로 조사 → 기획 → 글쓰기 → 편집 → 검수 체인

**코드 정리**: `이 저장소에서 영향이 큰 문제를 찾아 고치고, 테스트한 뒤 바뀐 점을 요약해 줘` — 조사·개발·리뷰·테스트 담당이 나눠 처리

**팀 구성 패턴**

- Claude Code 팀장 + Codex 백엔드 리팩터링 + Gemini CLI 문서 정리
- 민감한 자료는 Ollama·LM Studio 로컬 모델 직원에게만 맡겨 외부 전송을 막는다
- `.json` manifest 를 공유해 다른 PC 에서 `import hire…` 로 같은 팀을 재현한다

더 큰 그림(AI 비서 → 직원팀 → 가상회사)에서 이 앱이 어디에 들어가는지는 `build-your-own-ai-company-advanced` 4단계를 본다.

## 주의사항

- **직원은 내 계정 권한으로 파일을 고치고 명령을 실행한다.** 첫 일은 빈 폴더에서, 자율 모드는 끄고 시작한다
- **예산 장치 없이 밤새 돌리지 않는다.** CIRCUIT BREAKER + FLOOR TOKEN BUDGET. 자리를 비울 때는 컴퓨터를 켠 채로 둬야 한다
- 프롬프트와 직원이 읽은 파일은 고른 AI 서비스로 전송된다. 회사 코드는 사내 보안 규칙부터 확인한다
- 맥에서 마이크·손쉬운 사용 권한을 물을 수 있다(마이크는 음성 지시 voice 버튼용)
- 1.0 이전 버전이라 화면·버튼 이름이 바뀔 수 있다. manifest `.json` 스키마는 공식 저장소에서 확인한다
- 버전·스타 수는 2026-10 기준

| 증상 | 원인 → 할 일 |
|---|---|
| 직원이 켜지자마자 꺼짐 / Sign in needed | 엔진 로그인 안 됨 → 터미널에서 `claude`·`codex`·`agy` 로그인 후 「Setup complete, start agent」 |
| 마법사에 "설치 안 됨" / Installed 안 보임 | 앱이 켜질 때만 스캔 → 앱 완전 종료 후 재실행 |
| 「… is not installed on this computer」 | Install 누르기, 멈추면 Try again |
| 아무 일도 안 일어남 | 오른쪽 Command Center 의 메시지 전달이 일시정지인지 확인 |
| 직원 머리 위 looping | 같은 일 반복·토큰 과소비를 예산 장치가 경고한 것 — 정상 동작. 지시를 좁혀 다시 |
| 사용량이 한꺼번에 빠짐 | 기본 Autonomous → STEP 4 |

## 출처

- [lazyowen.com 가이드](https://lazyowen.com/guides/munder-difflin-ai-office-setup)
- [https://www.instagram.com/p/De6O45Rj6KK/](https://www.instagram.com/p/De6O45Rj6KK/?img_index=2&xtok=bnV4djNqemZibXI4)
- [every-ai-guides 픽셀 오피스](https://every-ai-guides.vercel.app/posts/ai-pixel-office-free)
- [https://github.com/HarnessMD/munder-difflin](https://github.com/HarnessMD/munder-difflin)

### 합쳐진 원본 문서

이 문서는 아래 4개 문서를 하나로 합쳐 새로 정리한 것입니다.

| 원본 문서 | 원래 슬러그 | 원본 출처 |
|---|---|---|
| AI 오피스 통째로 고용하기 | `munder-difflin-ai-office-setup` | [lazyowen.com](https://lazyowen.com/guides/munder-difflin-ai-office-setup?fbclid=PAVERFWAU7Lk9leHRuA2FlbQIxMABwZG9mAmZkaWQWUQMCkGtY4Pe36kkUYLfRbMjvET9NknNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp_Wh6IxgMdcwhiLP6n-OzbdBmzW4qpTJgixx7U5-AWw9R4LBWKx_VfG7OpLI_aem_QVbVZwZXHxmsdRWIWe3YvQ) |
| 에이전트 팀 꾸려 일 맡기기 | `munder-difflin-multi-agent-office` | [lazyowen.com](https://lazyowen.com/guides/munder-difflin-ai-office-setup?fbclid=PAVERFWAU8lmdleHRuA2FlbQIxMABwZG9mAmZkaWQWUQSmZBHx9KwpPy3exPJ9NRYmnXZ2D3NydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABpwPxRe-vucig_iOz4YoYUDL-WBAHUKkFRu4uxJj742KIMurFLYictVMDLdIx_aem_Pfl2VcQv3DswnB0MNfb3fg) |
| 여러 코딩 에이전트 한 화면 관제 | `munder-difflin-pixel-office-agent-manager` | [instagram.com](https://www.instagram.com/p/De6O45Rj6KK/?img_index=2&xtok=bnV4djNqemZibXI4) |
| AI 직원에게 업무 나눠주기 | `munder-difflin-ai-pixel-office` | [every-ai-guides.vercel.app](https://every-ai-guides.vercel.app/posts/ai-pixel-office-free?from=dm&post=s21&fbclid=PAVERFWAVLFG5leHRuA2FlbQIxMABwZG9mAmZkaWQWUQ8uWSuYb2N4hgzT1mGkv6gAW5CJg3NydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp1agY8dj9zT042-EJpirJmu0_qZ5Fv6k41Bpobxkfd-k_98oKZGiu02shC0h_aem_QLmlS6WmPO7i06fYfLMA8w) |
