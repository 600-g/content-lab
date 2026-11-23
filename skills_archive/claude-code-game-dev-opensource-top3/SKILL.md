---
name: claude-code-game-dev-opensource-top3
description: 이 스킬은 **클로드 코드**로 게임을 만들 때 쓸 수 있는 오픈소스 3종(스튜디오 조직화·스프라이트 생성·고도 엔진 스킬)을 깃허브 스타 수 기준으로 정리한 스킬입니다.
origin: content-lab
created: 2026-10-22
archived: 2026-10-23
archive_reason: "오픈소스 3종 묶음을 목적별 3개 문서로 분리: claude-code-game-studios-template · sprite-gen-2d-sprite-atlas · godot-bevy-game-dev-agentic-skills"
grade: C
difficulty: 중급
category: 개발
ai_tools: ["Claude", "Claude Code", "GPT"]
sources:
  - https://www.instagram.com/reel/Detfv5qNfNY/?vrfl=ZG82Ym5xNWVlNm5l
---

# 게임 개발 오픈소스 모아보기

💡 이 스킬은 **클로드 코드**로 게임을 만들 때 쓸 수 있는 오픈소스 3종(스튜디오 조직화·스프라이트 생성·고도 엔진 스킬)을 깃허브 스타 수 기준으로 정리한 스킬입니다.

## 이게 뭔가요?

이 스킬은 **클로드 코드**로 게임을 만들 때 쓸 수 있는 오픈소스 프로젝트 3개를 깃허브 스타 수 기준으로 소개합니다. 게임 기획·개발·QA를 나눠 맡는 에이전트 조직화 도구, 그림 1장으로 2D 스프라이트를 뽑는 도구, 고도(Godot)·베비(Bevy) 엔진 전용 스킬 모음까지 서로 다른 역할을 하는 세 프로젝트를 한 번에 비교할 수 있습니다.

소개 기준일은 2026년 10월 20일이며, 별 수는 이 시점 기준입니다. 세 프로젝트 모두 **무료 공개 오픈소스**로 깃허브에서 바로 클론해 쓸 수 있습니다.

✅ 무료 대안: 세 프로젝트 모두 오픈소스라 결제 없이 클론·설치만으로 사용 가능합니다. (sprite-gen의 이미지 생성 단계는 ChatGPT 무료 계정으로도 로그인 가능)

## 따라하기

### 1. Claude Code Game Studios — 클로드를 게임 스튜디오로
- 저장소: `github.com/Donchitos/Claude-Code-Game-Studios`
- 스타: ★26,913 / 라이선스: MIT / 생성: 2026-02-12
- 공식 소개(About):
```
Turn Claude Code into a full game dev studio - 49 AI agents, 72 workflow skills, and a complete coordination system mirroring real studio hierarchy.
```
- 구조: 클로드 코드 하나를 실제 게임 스튜디오 조직처럼 운영합니다. README 기준 **에이전트 49명**, **스킬(슬래시 명령) 74개**가 기획·개발·QA·출시 점검 역할을 나눠 맡습니다.
  - TIER 1 (디렉터): creative-director, technical-director, producer
  - TIER 2 (부서장): game-designer, lead-programmer, art-director, audio-director, narrative-director, qa-lead
  - TIER 3 (전문가): gameplay-programmer, level-designer, sound-designer, writer, qa-tester 등
- README에 실린 공식 실험: 기획 문서를 30개 쓴 쪽과 1개만 쓴 쪽을 비교했을 때, 문서를 더 많이 쓴 쪽이 게임 품질이 더 낫지는 않았습니다. 즉 문서 분량보다 역할 구조가 중요하다는 뜻입니다.
- 쓰는 시점: 게임을 기획부터 출시 점검까지 혼자서 끝까지 만들어 보고 싶을 때.

### 2. sprite-gen — 그림 한 장으로 스프라이트 시트 뽑기
- 저장소: `github.com/aldegad/sprite-gen`
- 스타: ★2,930 / 라이선스: Apache 2.0 / 생성: 2026-05-12
- 공식 소개(About):
```
Generate clean 2D game sprites & animation atlases - component-row pipeline: state rows, alpha cleanup, frame extraction, runtime atlases. Codex/Claude skill.
```
- 기능: 원본 그림 1장을 넣으면 배경이 투명한 스프라이트 시트와 끊김 없이 반복되는 동작(애니메이션) 프레임을 자동으로 뽑아줍니다. 파이프라인 순서는 상태별 행(state rows) 분리 → 알파(배경) 정리 → 프레임 추출 → 런타임 아틀라스 생성입니다.
- 💰 유료 필요: 그림 생성 단계에서 codex(ChatGPT) 또는 grok 로그인이 필요합니다.
- ✅ 무료 대안: ChatGPT 무료 계정으로도 codex 로그인이 가능합니다.
- 쓰는 시점: 2D 게임 캐릭터의 걷기·공격 같은 동작 스프라이트가 필요할 때.

### 3. Game-Dev Agentic Skills — 고도(Godot)·베비(Bevy) 전용 스킬 모음
- 저장소: `github.com/thedivergentai/Game-Dev-Agentic-Skills`
- 스타: ★870 / 라이선스: LGPL-3.0 / 생성: 2026-02-07
- 공식 소개(About):
```
Multi-engine long-term memory for game AI agents. Deep Godot 4.7+ (99 skills, 27 genre blueprints) + Bevy docs-first parity - audited patterns, persona orchestration (Analyst-Auditor Builder), production-grade engineering.
```
- 구성: 고도(Godot) 4.7+ 전용 스킬 99개, 장르별 설계도(genre blueprint) 27개, 베비(Bevy) 엔진 지원까지 합쳐 전체 184개 스킬이 들어 있습니다.
- 장르별 설계도 예시:
  - 플랫폼(`godot-genre-platformer`): 코요테 타임 점프, 버퍼 입력 등 게임 필감
  - 격투(`godot-genre-fighting`): 프레임 데이터, 히트박스 룰셋
  - 로그라이크(`godot-genre-roguelike`): 절차적 생성, 영구 사망, 시드 난수
  - 타워 디펜스(`godot-genre-tower-defense`): 웨이브 스폰, 타겟 우선순위
  - 카드 게임(`godot-genre-card-game`): 덱 관리, 효과 처리, 랜드 배치
  - 액션 RPG(`godot-genre-action-rpg`): 전리품, 스킬 트리, 스탯, 전투
- README 안내: 184개 스킬을 한꺼번에 설치하지 말고, 만들려는 게임에 필요한 것만 하나씩 골라 설치하라고 권장합니다.
- 쓰는 시점: 고도(Godot) 엔진으로 게임을 만들 때.

## 활용 예시
- 혼자서 작은 게임을 처음부터 끝까지 만들고 싶다면 → **Claude Code Game Studios**를 클론해 creative-director부터 역할을 하나씩 호출
- 그림만 그렸는데 걷기 동작 스프라이트가 필요하다면 → 원본 그림 1장을 **sprite-gen**에 넣고 codex 로그인 후 스프라이트 시트 생성
- 고도(Godot)로 로그라이크 게임을 만든다면 → **Game-Dev Agentic Skills**에서 `godot-genre-roguelike` 설계도만 골라 설치

## 주의사항
- Claude Code Game Studios는 문서(기획서)를 많이 쓴다고 게임 품질이 좋아지지 않는다는 점이 README 공식 실험으로 확인됐습니다. 문서 분량보다 구조·역할 분담이 중요합니다.
- Game-Dev Agentic Skills는 전체 184개 스킬을 한꺼번에 설치하지 말고 필요한 것만 골라 설치해야 합니다.
- sprite-gen은 그림 생성 자체는 하지 않고, codex(ChatGPT) 또는 grok 로그인이 있어야 그림→스프라이트 변환이 동작합니다.
- 별 수는 2026년 10월 20일 기준이며 이후 바뀔 수 있습니다.

## 출처

- [https://www.instagram.com/reel/Detfv5qNfNY/?vrfl=ZG82Ym5xNWVlNm5l](https://www.instagram.com/reel/Detfv5qNfNY/?vrfl=ZG82Ym5xNWVlNm5l)
