---
name: godot-bevy-game-dev-agentic-skills
description: **Game Dev Agentic Skills(GDAS)** 는 고도(Godot 4.7+)·베비(Bevy 0.20+) 엔진용 에이전트 스킬 184개 묶음이다. `npx skills add` 로 엔진 허브 하나나 필요한 도메인 스킬만 골라 Claude Code 에 깔고, 장르 설계도(플랫포머·로그라이크·타워디펜스 등 27종)로 게임 뼈대를 잡는다.
origin: content-lab
created: 2026-10-23
grade: S
difficulty: 중급
category: 개발
ai_tools: ["Claude", "Claude Code"]
sources:
  - https://www.instagram.com/reel/Detfv5qNfNY/?vrfl=ZG82Ym5xNWVlNm5l
  - https://github.com/thedivergentai/Game-Dev-Agentic-Skills
---

# 고도·베비 게임 스킬 골라 깔기

💡 **Game Dev Agentic Skills(GDAS)** 는 고도(Godot 4.7+)·베비(Bevy 0.20+) 엔진용 에이전트 스킬 184개 묶음이다. `npx skills add` 로 엔진 허브 하나나 필요한 도메인 스킬만 골라 Claude Code 에 깔고, 장르 설계도(플랫포머·로그라이크·타워디펜스 등 27종)로 게임 뼈대를 잡는다.

## 이게 뭔가요?

AI 에게 고도 코드를 시키면 옛 버전(Godot 3) 문법이나 엔진에 안 맞는 구조를 섞어 내는 일이 잦다. GDAS 는 엔진별로 검증된 패턴을 스킬로 담아 두고, 에이전트가 그 기준으로 코드를 쓰게 만드는 "장기 기억" 라이브러리다.

- **Godot 4.7+**: 허브 `godot-master` + 도메인 스킬 99개 + 페르소나·워크플로·제작 스크립트
- **Bevy 0.20+**: 허브 `bevy-master` + 도메인 스킬 82개, 장르 스킬 25개
- **고도 장르 설계도 27종**
  - 액션·전투: action-rpg, fighting, platformer, shooter, shooter-fps
  - 전략: moba, rts, tower-defense
  - 탐험: metroidvania, open-world, roguelike, survival
  - 서사·퍼즐: card-game, educational, horror, puzzle, visual-novel, romance
  - 시뮬·소셜: battle-royale, idle-clicker, party, racing, rhythm, sandbox, simulation, sports, stealth
- **고도 페르소나 3인**: Analyst(`godot-analyst`, 구조 점수·인증) → Auditor(`godot-auditor`, 금지 목록·아키텍처 감사) → Builder(`godot-builder`, 헤드리스 CLI 로 씬 생성·빌드)

라이선스 LGPL-3.0, 깃허브 스타 약 870개(2026-10-20 기준). 스킬 자체는 무료다.

💰 유료 필요: 스킬을 돌릴 Claude Code 구독(Pro·Max)
✅ 무료 대안: 스킬 파일은 무료 공개라 다른 에이전트(`-a <agent>`)에도 설치할 수 있다

## 따라하기

### 1. 원칙 먼저 — 하나만 깐다

README 가 "Instant No-No" 라고 부르는 것이 `--all` 이다. 184개를 다 깔면 메타데이터만 약 15,000토큰이 매 세션 실려 컨텍스트가 터진다("Context Storm"). **엔진 허브 하나** 또는 **도메인 스킬 몇 개** 중 하나만 고른다("Power of One"). 허브와 도메인 스킬을 같이 깔지 않는다. 고도 허브는 약 15k 토큰, 도메인 스킬은 하나에 2~5k 토큰이다.

### 2. 설치 (`npx skills` CLI)

```bash
# 고도 허브 하나만
npx skills add thedivergentai/Game-Dev-Agentic-Skills/skills/godot-master -g -a claude-code -y

# 또는 고도 도메인 스킬 하나씩
npx skills add thedivergentai/Game-Dev-Agentic-Skills/skills/godot-characterbody-2d -g -a claude-code -y
npx skills add thedivergentai/Game-Dev-Agentic-Skills/skills/godot-inventory-system -g -a claude-code -y

# 베비
npx skills add thedivergentai/Game-Dev-Agentic-Skills/skills/bevy-master -g -a claude-code -y
npx skills add thedivergentai/Game-Dev-Agentic-Skills/skills/bevy-ecs-composition -g -a claude-code -y
```

`-g` 는 전역(`~/.claude/skills/`), 빼면 프로젝트(`.claude/skills/`)에 깔린다. 확인하고 재시작한다.

```bash
npx skills list -g -a claude-code
```

대부분의 에이전트는 세션 시작 때 스킬을 한 번만 읽으므로 **설치 후 Claude Code 를 다시 연다.**

### 3. CLI 없이 쓰기 (git clone)

```bash
git clone https://github.com/thedivergentai/Game-Dev-Agentic-Skills.git
```

클론한 폴더 안에서 작업할 때만 자동으로 읽힌다. 다른 프로젝트에서는 에이전트에게 `skills_index.json` 에서 필요한 스킬을 찾고 `skills/<이름>/SKILL.md` 를 읽으라고 시킨다. README 는 직접 심볼릭 링크를 걸지 말라고 권한다.

### 4. 장르 설계도로 시작하기

장르 스킬도 필요한 것 하나만 깐다. 예를 들어 로그라이크:

```bash
npx skills add thedivergentai/Game-Dev-Agentic-Skills/skills/godot-genre-roguelike -a claude-code -y
```

그다음 Claude Code 에서:

```
godot-genre-roguelike 스킬 기준으로 Godot 4.7 프로젝트 뼈대를 만들어줘.
절차적 던전 생성, 영구 사망, 시드 고정 난수까지만. 전투는 다음 단계에서.
```

### 5. 페르소나로 검수 돌리기 (고도)

변경 컨셉을 정했으면 `@godot-analyst` 로 구조 점수를 받고, `@godot-auditor` 로 금지 패턴을 걸러낸 뒤, `@godot-builder` 로 헤드리스 빌드를 돌린다.

## 활용 예시

- **플랫포머 손맛 잡기**: `godot-genre-platformer` 로 코요테 타임(발판에서 떨어진 직후에도 잠깐 점프 허용)·입력 버퍼를 넣은 캐릭터 컨트롤러를 만든다
- **격투 게임 판정**: `godot-genre-fighting` 으로 프레임 데이터·히트박스 규칙을 정의한다
- **타워 디펜스**: `godot-genre-tower-defense` 로 웨이브 스폰·타겟 우선순위 시스템을 짠다
- **카드 게임**: `godot-genre-card-game` 으로 덱 관리·효과 처리 구조를 만든다
- **베비(러스트) 입문**: `bevy-master` 만 깔고 "ECS 구조로 2D 탄막 슈팅 기본 루프 만들어줘"
- **조합**: 게임 조직은 `claude-code-game-studios-template`, 엔진 지식은 GDAS, 아트는 `sprite-gen-2d-sprite-atlas` 로 나눠 맡긴다

## 주의사항

- **절대 `--all` 금지**, 허브와 도메인 스킬 동시 설치 금지 — 컨텍스트가 스킬 설명으로 가득 찬다
- **엔진을 섞지 않는다** — 베비 작업을 `godot-builder` 로 보내지 않는다
- 클론만 해서는 다른 폴더에서 자동 로드되지 않는다
- 설치 후 재시작하지 않으면 스킬이 안 보인다
- 스타 수·스킬 개수는 2026-10-20 기준

## 출처

- [https://www.instagram.com/reel/Detfv5qNfNY/?vrfl=ZG82Ym5xNWVlNm5l](https://www.instagram.com/reel/Detfv5qNfNY/?vrfl=ZG82Ym5xNWVlNm5l)
- [https://github.com/thedivergentai/Game-Dev-Agentic-Skills](https://github.com/thedivergentai/Game-Dev-Agentic-Skills)
