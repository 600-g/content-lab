---
name: claude-code-game-studios-template
description: **Claude Code Game Studios**는 클로드 코드 세션 하나를 에이전트 49명·슬래시 명령 74개·훅 15개가 역할을 나눠 맡는 **게임 스튜디오 조직**으로 바꾸는 MIT 템플릿이다. `git clone` 뒤 `/start` 한 번으로 기획→스토리→개발→QA→출시 점검까지 혼자 끝까지 간다.
origin: content-lab
created: 2026-10-23
grade: A
difficulty: 중급
category: 개발
ai_tools: ["Claude", "Claude Code"]
sources:
  - https://www.instagram.com/reel/Detfv5qNfNY/?vrfl=ZG82Ym5xNWVlNm5l
  - https://github.com/Donchitos/Claude-Code-Game-Studios
---

# 클로드 코드를 게임 스튜디오로 쓰기

💡 **Claude Code Game Studios**는 클로드 코드 세션 하나를 에이전트 49명·슬래시 명령 74개·훅 15개가 역할을 나눠 맡는 **게임 스튜디오 조직**으로 바꾸는 MIT 템플릿이다. `git clone` 뒤 `/start` 한 번으로 기획→스토리→개발→QA→출시 점검까지 혼자 끝까지 간다.

## 이게 뭔가요?

게임을 혼자 만들 때 가장 힘든 건 코딩이 아니라 "기획자·프로그래머·아트·QA 역할을 혼자 번갈아 하는 일"이다. 이 템플릿은 그 역할을 클로드 코드 안의 **에이전트**로 쪼개 둔다. 저장소를 클론하면 `.claude/` 폴더에 에이전트 49명, 슬래시 명령(스킬) 74개, 검증 훅 15개, 경로별 코딩 규칙 14개, 문서 템플릿 62개가 이미 들어 있고, `CLAUDE.md`와 `project.yaml`이 전체를 묶는다.

조직은 3단계다.

- **TIER 1 디렉터**: `creative-director` · `technical-director` · `producer` (README 기준 Opus 사용)
- **TIER 2 부서장**: `game-designer` · `lead-programmer` · `art-director` · `audio-director` · `narrative-director` · `qa-lead` · `release-manager` · `localization-lead`
- **TIER 3 전문가**: `gameplay-programmer` · `engine-programmer` · `systems-designer` · `technical-artist` · `ux-designer` · `security-engineer` 등
- 엔진 전담: Godot 4 `godot-specialist` · Unity `unity-specialist` · Unreal 5 `unreal-specialist`

깃허브 스타 약 26,900개(2026-10-20 기준), MIT 라이선스. README는 "잠긴 프레임워크가 아니라 클론해서 고쳐 쓰는 템플릿"이라고 못 박는다. 예제 게임은 들어 있지 않고 조직만 들어 있다.

💰 유료 필요: Claude Code 구동용 Claude Pro·Max (디렉터 3명은 Opus를 쓰므로 토큰 소모가 크다)
✅ 무료 대안: 템플릿 자체는 무료 오픈소스. 토큰을 아끼려면 `/settings modes.rigor=minimal`(기본값) 그대로 두고, 디렉터 호출은 큰 결정에만 쓴다

## 따라하기

### 1. 준비물 확인

- Git
- Claude Code (네이티브 설치 권장, npm 설치도 가능 — Node.js 22 이상)
- **Python 3** — 모든 스킬·훅이 `project.yaml`을 파이썬으로 읽는다. 없으면 설정이 전부 기본값으로 조용히 떨어진다
- Bash — 훅 전부 bash. 맥·리눅스 내장, 윈도는 Git for Windows에 포함
- jq (권장) — 훅 검증용

```bash
npm install -g @anthropic-ai/claude-code   # Claude Code 가 없을 때만
python3 --version
```

### 2. 클론하고 프로젝트 루트에서 열기

```bash
git clone https://github.com/Donchitos/Claude-Code-Game-Studios.git my-game
cd my-game
claude
```

**반드시 `CLAUDE.md`와 `project.yaml`이 있는 루트에서 `claude`를 실행한다.** `src/` 같은 하위 폴더에서 열면 훅·deny 규칙·ask-first 권한 모드가 전부 건너뛰어진다.

### 3. `/start` 로 시작점 고르기

```
/start
```

`/start`가 "아이디어 없음 / 막연한 컨셉 / 설계 명확 / 기존 프로젝트 있음" 중 어디인지 묻고 워크플로로 안내한다. 바로 특정 스킬로 들어가도 된다.

- `/brainstorm` — 아이디어부터 발굴
- `/setup-engine godot 4.7` — 엔진이 정해져 있을 때
- `/project-stage-detect` — 이미 있는 프로젝트 분석

기본(`minimal`) 흐름은 다음 순서다.

```
/start → /setup-engine → /brainstorm (한 장 브리프) → /create-stories → /dev-story ↔ /story-done
```

### 4. 설정 보기·바꾸기

```
/settings                                  # 전체 설정 확인
/settings modes.review_mode                # 항목 하나 확인
/settings modes.rigor=full                 # project.yaml 에 기록 (팀 공용)
/settings --local modes.review_mode=solo   # project.local.yaml 에 기록 (나만)
```

### 5. 자주 쓰는 명령 묶음

| 단계 | 명령 |
|---|---|
| 온보딩 | `/start` `/help` `/setup-engine` `/adopt` |
| 기획 | `/brainstorm` `/design-system` `/quick-design` |
| 아키텍처 | `/create-architecture` `/architecture-decision` |
| 스토리·스프린트 | `/create-epics` `/create-stories` `/dev-story` `/sprint-plan` `/story-done` |
| 리뷰 | `/design-review` `/code-review` `/gate-check` `/security-audit` |
| QA | `/qa-plan` `/smoke-check` `/regression-suite` |
| 출시 | `/release-checklist` `/launch-checklist` `/hotfix` |
| 팀 호출 | `/team-combat` `/team-narrative` `/team-ui` `/team-release` |

### 6. 폴더 구조 이해하기

```
CLAUDE.md                 # 마스터 설정
project.yaml              # 모드·엔진·리고어 설정
.claude/
  settings.json           # 훅·권한·안전 규칙
  agents/                 # 에이전트 49명
  skills/                 # 슬래시 명령 74개
  hooks/                  # 검증 스크립트
  rules/                  # 경로별 코딩 규칙 14개
  docs/templates/         # 문서 템플릿 62개
src/        assets/       design/      docs/       tests/
tools/      prototypes/   production/  studio-tests/
```

`prototypes/`는 `src/`와 격리된 버리는 실험용, `studio-tests/`는 스킬·에이전트 자체를 검사하는 QA다.

## 활용 예시

- **아이디어만 있을 때**: `/start` → "막연한 컨셉" 선택 → `/brainstorm`이 한 장 브리프를 만든다 → `/setup-engine godot 4.7` → `/create-stories`로 스토리 쪼개기 → `/dev-story`로 하나씩 구현, `/story-done`으로 닫기
- **이미 만들던 게임을 올릴 때**: 저장소를 클론한 뒤 기존 코드를 `src/`에 넣고 `/adopt` 또는 `/project-stage-detect`로 현재 단계를 판정받는다
- **출시 직전**: `/gate-check` → `/security-audit` → `/release-checklist` → `/launch-checklist` 순으로 점검표를 받는다
- **전투 시스템만 집중할 때**: `/team-combat`으로 전투 관련 전문가 묶음을 불러 한 번에 작업시킨다

### README의 "기획서 많이 쓰기" 실험

같은 브리프 하나로 `modes.rigor`를 바꿔 게임 4개를 만들고, 첫 코드 전에 쓴 문서 수를 셌다.

| `modes.rigor` | 첫 코드 전 문서 | 걸린 시간 |
|---|---|---|
| `minimal` | 1 (한 장 브리프) | 0분 |
| `standard` | 30 | 58분 |

넷 다 동작하는 게임이 나왔지만, 블라인드 리뷰와 사람 플레이테스트에서 `standard` 빌드가 **꼴찌**였다. README 결론은 "문서는 추적성을 샀을 뿐 더 좋은 게임을 사지는 못했다"이고, 그래서 `minimal`이 기본값이다. 문서 분량보다 역할 분담 구조가 중요하다.

## 주의사항

- **Python 3 없이 돌리면 설정이 전부 기본값으로 떨어진다** (오류 없이 조용히). 유일한 예외는 Python이 없을 때 커밋 스테이징 JSON을 막는 것
- **하위 폴더에서 열면 훅·권한이 꺼진다.** 항상 프로젝트 루트
- 윈도 10 + Git Bash에서 주로 개발됐고 맥·리눅스도 테스트됨. **데스크톱 알림은 윈도 전용**(`notify.sh`는 다른 OS에서 아무 일도 안 함)
- Git 권한 규칙이 넓어서 커밋 메시지에 "push"·"+" 같은 단어가 들어가면 커밋이 거부될 수 있다. 메시지 표현을 바꾼다
- 이름 없는 에이전트 30명은 세션 모델을 그대로 쓴다. 디렉터 3명은 Opus
- About의 "스킬 72개"와 README의 "74개"가 불일치 — README 쪽이 최신
- `guided`·`autonomous` 모드와 Claude Code 자동 모드는 확인 프롬프트를 줄여 통제력이 떨어진다. 처음엔 기본 모드로
- 스타 수는 2026-10-20 기준

## 출처

- [https://www.instagram.com/reel/Detfv5qNfNY/?vrfl=ZG82Ym5xNWVlNm5l](https://www.instagram.com/reel/Detfv5qNfNY/?vrfl=ZG82Ym5xNWVlNm5l)
- [https://github.com/Donchitos/Claude-Code-Game-Studios](https://github.com/Donchitos/Claude-Code-Game-Studios)
