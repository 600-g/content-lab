---
name: claude-codex-watcher-loop
description: **claude-codex-loop** 는 **Claude Code** 가 마일스톤을 수행하고 **Codex** 가 한 시간마다 결과·근거를 대조한 뒤 다음 지시를 딱 하나만 보내는 감독 루프를, 목표·성공 기준·정지 조건(라운드·시간·무진전 횟수)을 고정한 채 며칠씩 무인으로 돌리는 오픈소스 Codex 스킬이다.
origin: content-lab
created: 2026-10-23
grade: A
difficulty: 고급
category: 자동화
ai_tools: ["Claude", "Claude Code", "Codex"]
sources:
  - https://www.instagram.com/reel/Dey7xyaAI1K/?obrf=MWMyMXRobzR0cDJnaA==
  - https://github.com/ajogalekar/claude-codex-loop
---

# 코덱스로 클로드 코드 밤새 감독

💡 **claude-codex-loop** 는 **Claude Code** 가 마일스톤을 수행하고 **Codex** 가 한 시간마다 결과·근거를 대조한 뒤 다음 지시를 딱 하나만 보내는 감독 루프를, 목표·성공 기준·정지 조건(라운드·시간·무진전 횟수)을 고정한 채 며칠씩 무인으로 돌리는 오픈소스 Codex 스킬이다.

## 이게 뭔가요?

계산화학자 Ash Jogalekar(X: @curiouswavefn)가 과학 계산을 사람 없이 사흘 동안 돌린 방법을 MIT 라이선스로 공개한 것이다. 핵심은 **일하는 AI 와 감시하는 AI 를 분리**한 것.

```
Claude Code ─ 마일스톤 수행 ─▶ 결과·로그·주장
     ▲                              │
     │ 다음 지시 1개                 ▼ (매시간)
   Codex ◀── 증거 대조(reconcile) ── 감시 파일 해시 비교
     │
     └─ 성공 기준 충족 → 종료 / 라운드·시간·무진전 한도 → 정지
```

- 한 사람이 밤새 "잘 되고 있나" 확인하는 일을 Codex 가 대신한다
- Codex 는 지시를 **한 번에 하나만** 보낸다 — 여러 개를 묶으면 무엇 때문에 진전/실패했는지 추적이 끊긴다
- 설정은 **실행 시작 때 고정**된다. 중간에 설정 파일을 고쳐도 진행 중인 실행엔 반영되지 않는다(성공 기준이 몰래 바뀌는 것을 막는 장치)

💰 유료 필요: Claude Code(Claude Pro·Max)와 Codex(ChatGPT Plus·Pro) 두 구독이 동시에 돈다
✅ 무료 대안: 원 저장소 자동화는 그대로 못 쓰지만, 같은 원리(목표 고정·지시 1개·3종 정지 조건)는 Claude Code 의 `/loop`·`/goal` 이나 두 번째 Claude 세션을 감독자로 두는 방식으로 흉내 낼 수 있다

## 따라하기

### 1. 준비물 (데스크톱 워크플로)

- **같은 채팅 안에서 예약 실행**을 할 수 있는 Codex (매시간 깨우기용)
- Claude 앱 화면을 조작할 수 있는 **컴퓨터 사용(computer use)** 기능
- 로그인된 Claude Code 세션과 Codex 세션
- macOS 또는 Linux, Python 3.10 이상
- 로컬 호스트와 데스크톱 앱을 **켜 둔 채로** 유지

저장소는 이 도구들을 설치해 주지 않고, API 러너를 붙이거나 로그인·승인을 우회하지도 않는다.

### 2. 스킬 설치 (Codex 쪽만)

```bash
git clone https://github.com/ajogalekar/claude-codex-loop.git
cd claude-codex-loop
mkdir -p "$HOME/.agents/skills"
ln -s "$PWD" "$HOME/.agents/skills/claude-codex-loop"
python3 -m unittest discover -s tests -v     # 동작 확인
```

클라이언트에 따라 `~/.codex/skills` 를 쓰기도 한다. 같은 이름의 기존 스킬은 덮어쓰지 않는다. **Claude 쪽엔 설치할 필요가 없다.**

### 3. 시작 프롬프트에 목표·기준·한도를 한 번에

Codex 에 루프를 시작하라고 하면서 아래 세 가지를 같이 준다. Codex 가 이를 실행용 JSON 설정(템플릿 `assets/config.example.json`)으로 저장한다.

| 필드 | 뜻 | 예 |
|---|---|---|
| `goal` | 이루려는 것 | "분자 A 의 결합 에너지 스캔을 끝까지 계산" |
| `success_criteria` | 성공을 선언하기 전에 필요한 **증거** | "모든 각도 결과 파일 + 수렴 로그 + 요약표" |
| `max_rounds` | 최대 라운드 | 48 |
| `max_hours` | 최대 시간 | 72 |
| `max_no_progress_reviews` | 진전 없는 검토 연속 한도 | 3 |

```
claude-codex-loop 스킬로 감독 루프를 시작해줘.
goal: <목표 한 줄>
success_criteria: <성공으로 인정할 증거 목록>
max_rounds: 48, max_hours: 72, max_no_progress_reviews: 3
감시 파일: <결과 파일·로그 경로>
```

그러면 Codex 가 범위를 기록하고 첫 점검(tick)을 한 번 돌린 뒤, 같은 채팅에 **매시간 예약**을 만든다. 설치만으로는 아무것도 시작되지 않는다.

### 4. 운영 규칙

- 성공 기준을 바꾸고 싶으면 진행 중 설정을 고치지 말고, **새 실행을 시작**하고 이전 기록(ledger)은 남겨 둔다
- 실행 상태는 Claude 프로젝트·스킬 저장소 **밖의 별도 감독자 폴더**에 둔다
- 감시 파일 키 이름·검토 주기·시작/정지 명령·로그 경로는 저장소의 `references/setup.md`, `references/protocol.md` 에 있다 — 설치 후 먼저 읽는다
- 아침에 확인할 것: 종료 사유가 **성공**인지 **한도 정지**인지. 한도 정지는 성공이 아니다

## 활용 예시

- **장시간 과학 계산**: Claude Code 가 시뮬레이션을 돌리고, Codex 가 매시간 결과 로그와 중간 산출물을 대조해 "다음 각도 구간 계산" 같은 지시 하나만 보낸다
- **대규모 리팩터링**: 감시 파일을 테스트 결과·빌드 로그로 지정. 해시가 바뀔 때마다 재검토하고, 진전 없는 검토가 3번 연속이면 자동 정지해 사용량 낭비를 막는다
- **밤샘 데이터 파이프라인**: 자기 전에 goal·success_criteria·한도만 정하고, 아침엔 ledger 에서 성공/정지와 마지막 지시만 확인한다

## 주의사항

README 가 직접 밝힌 한계(원문):

```
This is a cooperative workflow with crash recovery.
It cannot establish truth from two model opinions, guarantee exactly-once UI delivery,
sandbox project code, or enforce dollar budgets.
Its drift coverage is limited to configured watched files.
```

- **두 모델이 동의해도 정답이 아니다** — 같은 방향으로 함께 틀릴 수 있다. 성공 기준은 의견이 아니라 파일·수치 같은 증거로 적는다
- UI 로 보내는 지시가 정확히 한 번 전달된다는 보장이 없다(복구 중 중복·누락 가능)
- 프로젝트 코드를 **샌드박스로 격리하지 않는다** — 중요한 폴더에서 돌리지 말 것
- **비용 상한을 강제하지 않는다** — 구독 한도·사용량 알림을 따로 걸어 둔다
- 목표 이탈(drift) 감지는 **설정한 감시 파일에만** 적용된다
- 컴퓨터 사용으로 Claude 앱을 조작하므로 그동안 맥을 다른 용도로 쓰기 어렵다

## 출처

- [https://www.instagram.com/reel/Dey7xyaAI1K/?obrf=MWMyMXRobzR0cDJnaA==](https://www.instagram.com/reel/Dey7xyaAI1K/?obrf=MWMyMXRobzR0cDJnaA==)
- [https://github.com/ajogalekar/claude-codex-loop](https://github.com/ajogalekar/claude-codex-loop)
