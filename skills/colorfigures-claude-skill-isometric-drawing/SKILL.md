---
name: colorfigures-claude-skill-isometric-drawing
description: **Colorfigures** 는 "자판기 그려줘" 같은 한 줄 요청으로 펜으로 그린 듯한 **입체(isometric) 일러스트**를 버튼이 실제로 눌리고 360° 돌려 보고 속까지 비춰 볼 수 있는 **단일 HTML 파일**로 만들어 주는 Claude·Codex 스킬이다. 터미널 한 줄로 설치하고 `/colorfigures` 로 부른다. 공식 추천 프롬프트 원문 6개, 사물을 바꿔 넣는 [변수] 템플릿, 안 불릴 때·모양이 틀릴 때 고치는 문장을 담았다.
origin: content-lab
created: 2026-10-22
refreshed: 2026-11-23
grade: S
difficulty: 초급
category: 디자인
ai_tools: ["Claude", "Claude Code", "Codex"]
sources:
  - https://www.instagram.com/reel/Dex99L0g2Sz/?srtk=dDRzMHZzdXJ0c2t2
  - https://april-zhu.com/colorfigures
---

# 한 줄로 입체 손그림 뽑기

💡 **Colorfigures** 는 "자판기 그려줘" 같은 한 줄 요청으로 펜으로 그린 듯한 **입체(isometric) 일러스트**를 버튼이 실제로 눌리고 360° 돌려 볼 수 있는 **단일 HTML 파일**로 만들어 주는 Claude·Codex 스킬이다. 터미널 한 줄로 설치하고 `/colorfigures` 로 부른다.

## 이게 뭔가요?

April Zhu 가 만든 AI 코딩 도구용 스킬이다. 일상 사물을 말로 설명하면 손으로 잉크 선을 그은 듯한 입체 그림을 만들고, 그 안의 버튼·레버·다이얼이 화면에서 실제로 작동한다. 그림은 한 바퀴 돌려 볼 수 있고, 기계류는 **속이 비치는 투시 보기**로 내부 부품까지 보여 준다.

- **계보**: Tolga Cohce 의 `iso-figure`(MIT) → April Zhu 의 조명 효과판 `ISO-GLOW`(MIT) → 손그림판 **Colorfigures**(MIT). 투시 기법은 Ryan 의 `Anatomy`(MIT)를 따랐다
- **파일**: `SKILL.md`, `README.md`, `LICENSE`, `assets/`, `scripts/` — 약 220KB 의 텍스트 파일. 설치는 파일 복사뿐이다
- **결과물 권리**: 만든 그림은 상업적 이용을 포함해 사용자 것

💰 유료 필요: 그림 1장에 약 20만~40만 토큰이 든다. Claude 구독이면 사용량 한도에서 차감되고(Max 권장), API 로 쓰면 토큰당 과금된다
✅ 무료 대안: 스킬 자체는 무료(MIT). 무료 플랜은 토큰 소모 때문에 중간에 끊기기 쉽다

## 따라하기

### 어디서 쓰나

| 쓰는 도구 | 설치 | 부르는 법 | 비고 |
|---|---|---|---|
| Claude Code | 아래 1번 터미널 한 줄 | `/colorfigures` 또는 사물 설명 | 공식 측정 기준 환경 |
| Codex | 아래 1번 Codex 한 줄 | `$colorfigures` | |
| Claude.ai 웹·앱 | `colorfigures.skill` 업로드 | 사물 설명 | 스킬 기능이 있는 플랜 |
| Gemini CLI | `~/.gemini/skills` 에 설치(공식 FAQ 에 경로 언급) | 사물 설명 | 순차 배포 중 |

다른 코드 그림 방식(구조 분해 도해·도시 선그림·스타일별 루프·동네 게임 맵)과 비교하려면 `ghibli-mecha-anime-html-prompt` 의 선택 표를 본다. 사람·동물·식물이면 이 스킬보다 그쪽이 맞다.

### 1. 설치 — 쓰는 도구에 맞는 한 줄

**Claude Code** (터미널):

```bash
mkdir -p ~/.claude/skills && curl -fsSL https://april-zhu.com/colorfigures/colorfigures.tar.gz | tar -xz -C ~/.claude/skills
```

Claude Code 를 재시작한다. 수동 설치는 압축을 풀어 `colorfigures` 폴더를 `~/.claude/skills` 나 프로젝트의 `.claude/skills` 에 넣으면 된다.

**Codex**:

```bash
mkdir -p ~/.codex/skills && curl -fsSL https://april-zhu.com/colorfigures/colorfigures.tar.gz | tar -xz -C ~/.codex/skills
```

Codex 를 재시작한다.

**설치 확인** (공식 FAQ): 아래를 쳐서 `SKILL.md`, `README.md`, `LICENSE`, `assets`, `scripts` 가 보이면 정상이다.

```bash
ls ~/.claude/skills/colorfigures
```

(Codex 는 `~/.codex/skills/colorfigures`, Gemini CLI 는 `~/.gemini/skills/colorfigures`)

**Claude.ai (웹·앱)**: 공식 페이지에서 `colorfigures.skill` 을 받아 설정 → Capabilities → Skills 에 업로드하고 켠다(스킬 기능이 포함된 플랜 필요).

### 2. 그리기

Claude Code 에서는 사물을 설명하거나 `/colorfigures` 를 입력한다. Codex 에서는 `$colorfigures`.

```
/colorfigures 동전 투입구와 손잡이가 있는 뽑기 기계 그려줘
```

### 공식 추천 프롬프트 (원문 그대로)

공식 페이지의 "Try these prompts" 원문이다. 한 줄씩 복사해 붙여넣으면 된다. 한국어로 바꿔 써도 된다.

```
a gumball machine where I can put in a coin and turn the crank
```
```
a record player: put on a record, drop the needle and it plays
```
```
a kettle that boils and clicks off by itself — show how it knows when to stop
```
```
how does a toaster know when to pop? make it a Colorfigure
```
```
a bike pump filling a tyre, with a see-through valve
```
```
a parcel locker wall: type a code and the right door pops open
```

### 내 사물로 바꾸는 템플릿

원문 프롬프트들은 모두 **사물 + 사용자가 하는 동작 + 그 결과**(+ 투시로 보고 싶은 부분)로 되어 있다. 이 틀을 지키면 "눌러 보는" 그림이 나온다.

```
/colorfigures [사물]: [내가 하는 동작] 하면 [일어나는 일]. 투시 보기에서 [안에서 보고 싶은 부품]이 움직이게. 라벨은 [언어]로.
```

채운 예시:

```
/colorfigures 캡슐 커피 머신: 캡슐을 넣고 버튼을 누르면 컵에 커피가 내려와. 투시 보기에서 펌프와 히터가 움직이게. 라벨은 한국어로.
```

### 3. 결과 열기

작업이 끝나면 HTML 파일이 생긴다. 브라우저로 열어 버튼을 눌러 보고, 그림을 돌려 보고, 투시 보기를 켜 본다. 같은 채팅에서 이어서 고치면("손잡이를 빨간색으로", "라벨 한글로") 처음보다 빠르다. 모든 그림에는 몸통 색 견본(tomato·mustard·mint·cobalt·blush)과 손그림 흔들림(wobble) 슬라이더가 들어 있어 색은 화면에서 바로 바꿔 볼 수도 있다.

### 4. 결과가 이상할 때

| 증상 | 덧붙일 한 줄 |
|---|---|
| 스킬이 안 불리고 평범한 그림이 나온다 | 도구를 재시작한 뒤 `use the colorfigures skill to draw [사물]` (공식 FAQ 문장) |
| 버튼을 눌러도 아무 일이 없다 | `[버튼 이름]을 누르면 [일어나는 일]이 실제로 움직이게 연결해줘.` |
| 투시 보기 속 부품이 실제와 다르다 | `실제 [사물]의 작동 원리대로 [부품1]→[부품2] 순서로 움직이게 투시 보기를 고쳐줘.` |
| 라벨이 영어다 / 겹친다 | `라벨을 한국어로 바꾸고, 겹치는 라벨은 바깥으로 빼서 선으로 이어줘.` |
| 문이·레버가 덜 열린다 | 공식 예: `make the door open further` → `[부품]이 더 크게 움직이게 해줘.` |
| 기능을 하나 더 넣고 싶다 | 공식 예: `add a coin return` → `[새 부품]을 추가해줘.` |
| 한도가 금방 찬다 | 한 장에 20만~40만 토큰이다. 부품 수를 줄여 `부품 [10]개 이내로 단순하게` 요청하거나 한 채팅에서 이어 고친다(이어 고치기가 훨씬 적게 든다). |

**저장·공유**: 결과는 HTML 파일 하나다. 그대로 보내거나 웹에 올리면 되고, 추적·계정·외부 요청이 없다(공식 FAQ). 게시할 때는 Colorfigures 출처 표기를 부탁하고 있다.

## 활용 예시

공식 페이지의 추천 프롬프트:

- 동전 투입구와 크랭크가 있는 **뽑기 기계**
- 스스로 꺼지는 **전기 주전자**
- **턴테이블**(레코드 플레이어)
- 언제 튀어 오를지 아는 원리를 설명하는 **토스터**
- 밸브가 비치는 **자전거 펌프**
- **택배 보관함 벽**

쓰임새:

- **제품 설명 페이지**: 자사 기기의 버튼별 기능을 눌러 보며 이해하는 인터랙티브 도해
- **교육 자료**: 토스터·주전자 투시 보기로 "안에서 무슨 일이 일어나는지" 수업
- **포트폴리오·블로그 삽화**: HTML 한 파일이라 그대로 임베드
- 실측 예: 라벨 붙은 부품 약 20개짜리 주차 미터기 — 약 15분, 23만 토큰

## 주의사항

- **1장에 15~30분, 20만~40만 토큰.** 즉석 작업용이 아니다. 여러 장을 연달아 뽑으면 한도가 빨리 찬다
- **기계·기기류 전용 화풍**이다. 사람·동물·식물처럼 말랑한 대상은 맞지 않는다
- 독립 앱이 아니다. 맞는 사물을 요청할 때만 쓰이므로, 안 불리면 도구를 재시작하고 스킬 이름(`/colorfigures`)을 직접 부른다
- Gemini 스킬 지원은 아직 순차 배포 중, ChatGPT 업무 계정 업로드는 관리자 승인이 필요할 수 있다
- 수치는 공식 페이지 기준(2026-10 확인, 2026-11-23 재확인)
- 결과물은 상업적 이용 가능(MIT)이지만, 게시할 때 Colorfigures 출처 표기를 요청한다. 스킬 자체를 공유·개작할 땐 라이선스와 표기를 유지한다

## 출처

- [https://www.instagram.com/reel/Dex99L0g2Sz/?srtk=dDRzMHZzdXJ0c2t2](https://www.instagram.com/reel/Dex99L0g2Sz/?srtk=dDRzMHZzdXJ0c2t2)
- [https://april-zhu.com/colorfigures](https://april-zhu.com/colorfigures)
