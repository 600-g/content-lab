---
name: sprite-gen-2d-sprite-atlas
description: 2D 게임 캐릭터 스프라이트를 두 갈래로 뽑는 스킬. 그림 한 장을 넣으면 AI 생성 모델이 대기·걷기·공격 행을 만들고 배경을 진짜 투명으로 따서 아틀라스(sprite-sheet-alpha.png + manifest.json)까지 굽는 sprite-gen, 그림 없이 Claude Code가 코드(.px.js)로 도트를 직접 그려 스프라이트·시트(+JSON)·GIF를 만드는 claude-pxl. 복붙 요청 템플릿·기준 그림 조건·증상별 고치는 법 포함.
origin: content-lab
created: 2026-10-23
refreshed: 2026-11-23
grade: A
difficulty: 중급
category: 디자인
ai_tools: ["Claude", "Claude Code", "Codex"]
sources:
  - https://www.instagram.com/reel/Detfv5qNfNY/?vrfl=ZG82Ym5xNWVlNm5l
  - https://github.com/aldegad/sprite-gen
  - https://www.instagram.com/reel/De1Jav5NGKy/?vrfl=bnZubXVtcWZnZGdv
  - https://github.com/crsolver/claude-pxl
originals:
  - sprite-gen-2d-sprite-atlas | 그림 한 장으로 게임 스프라이트 뽑기 | https://www.instagram.com/reel/Detfv5qNfNY/?vrfl=ZG82Ym5xNWVlNm5l https://github.com/aldegad/sprite-gen
  - claude-pxl-pixel-art-skill | 코드로 픽셀아트 그리기 | https://www.instagram.com/reel/De1Jav5NGKy/?vrfl=bnZubXVtcWZnZGdv
---

# 스프라이트 아틀라스 만들기

💡 캐릭터 그림이 있으면 sprite-gen(그림 1장 → AI가 동작 행 생성 → 투명 프레임 → 아틀라스+manifest), 그림이 없으면 claude-pxl(Claude Code가 .px.js 코드로 도트를 그리고 미리보기를 보며 고침)로 게임 엔진에 바로 넣는 스프라이트 시트와 JSON을 뽑습니다.

## 이게 뭔가요?

2D 게임에서 제일 손이 많이 가는 작업이 캐릭터 동작 그림이다. 대기·걷기·공격마다 프레임을 그리고, 배경을 지우고, 시트에 배치하고, 좌표표를 만들어야 한다. 이 작업을 자동화하는 오픈소스 도구가 두 갈래로 나와 있다. 하나는 **그림 한 장을 넣으면 AI 생성 모델이 동작별 행을 채워주는 파이프라인(sprite-gen)**이고, 다른 하나는 **Claude Code가 아예 코드로 픽셀아트를 그려내는 DSL과 스킬(claude-pxl)**이다. 둘 다 최종적으로는 게임 엔진에 바로 넣을 수 있는 스프라이트 시트 + 좌표/메타데이터(JSON)를 뽑아낸다는 점은 같지만, 시작점과 작업 방식이 완전히 다르다.

**sprite-gen**(aldegad/sprite-gen, Apache 2.0, 깃허브 스타 약 2,900개·2026-10-20 기준)은 기준 그림 1장(`base.png`)을 넣으면 상태별(대기·걷기·달리기·공격 등) 동작 행을 생성하고, 배경을 투명화하고, 프레임을 추출해 런타임 **아틀라스(sprite-sheet + manifest.json)**까지 만들어주는 파이썬 CLI 겸 Codex·Claude Code 스킬이다. 걷기·달리기 같은 반복 동작은 영상 모델로 투명 루프도 만든다. 그림을 그리는 모델은 바꿔 끼울 수 있는데, 기본은 **codex(ChatGPT 로그인)**이고 Grok·OpenAI API·Claude(`pixel-draw`)도 고를 수 있다.

공식 README가 이 도구를 만든 이유로 드는 문제가 곧 AI 스프라이트의 대표 실패 지점이다 — 이미지 모델에 "스프라이트 시트"를 달라고 하면 프레임마다 얼굴이 바뀌고, 배경이 깨끗하게 안 빠지고, 포즈가 겹치거나 격자에서 밀리고, 엔진이 읽을 수 없는 PNG 한 장이 나온다. sprite-gen은 행 단위로 생성을 몰아가며 캐릭터 정체성을 고정하고, 크로마 배경을 진짜 알파로 바꾸고(가장자리 색 번짐 없이), 포즈마다 투명 프레임을 잘라 `manifest.json.frame_layout`(프레임 사각형 절대좌표·상태별 fps·반복 여부)이 붙은 아틀라스로 굽는다. 도트 그림은 피사체 전체에 격자 하나를 재서 모든 컷을 그 격자에 맞춘다(README의 Backbone Lattice).

**claude-pxl**(crsolver/claude-pxl, MIT, 생성 8일·누적 ★379·최근 7일 포크 19)은 픽셀아트를 코드로 그리는 작은 JavaScript DSL "pxl"과, 이를 활용하는 Claude Code 에이전트 스킬 "pxl-pixel-art"를 함께 담은 레포다. 레포 이름에 claude가 들어가 있지만 Anthropic이 아니라 개인 개발자 crsolver가 만들었다. Claude Code가 그림을 `.px.js` 코드 파일로 작성하고 pxl 빌드 명령으로 실행하면, 스프라이트·스프라이트 시트(+JSON)·장면 PNG·GIF가 결과물로 나온다. 테스트에서는 서로 다른 요청 12개를 각각 1회씩, 총 12번 직접 실행했고 12번 모두 성공했다(1회당 1.3~2.9분, 0.24~0.59달러, Claude Opus 5.5 기준 12회 합계 5.25달러).

💰 유료 필요: sprite-gen에서 API 키로 부르는 공급자(`openai`, `XAI_API_KEY`)는 호출당 과금되고, 효과음(`sound`)은 ElevenLabs 키가 필요하다. claude-pxl은 pxl DSL 자체는 무료 오픈소스지만 이를 호출하는 Claude Code 실행 비용(API 비용)이 따로 든다.
✅ 무료 대안: sprite-gen의 기본 공급자 **codex**는 ChatGPT 계정 로그인으로 돌아간다(무료 계정도 로그인 가능, 사용량 한도 안에서). 키 과금 호출은 CLI가 보내기 전에 stderr로 먼저 알려준다.

## 따라하기

### 먼저: 게임용 도트, 어떤 방법을 언제 쓰나

| 만들 것 | 맞는 방법 | 스킬(슬러그) |
|---|---|---|
| 이미 있는 **캐릭터 그림 1장**으로 대기·걷기·공격 프레임과 아틀라스 | AI 생성 파이프라인 sprite-gen | **이 문서** 방법 A |
| 그림 없이 **말로 설명해서** 캐릭터·아이템·타일·장면 도트 | 코드로 그리는 DSL claude-pxl | **이 문서** 방법 B |
| 불·폭발·얼음·베기·타격 같은 **움직이는 이펙트** | 코드 이펙트 라이브러리 pixelfx | `pixelfx-claude-code-pixel-art-effects` |
| ChatGPT·Midjourney 같은 **이미지 AI로** 뽑되 팔레트·격자·외곽선을 매번 똑같이 | 고정 프롬프트 블록 + 파이썬 후처리 + 수치 검사 | `ai-pixel-art-no-retry-formula` |

이 문서 안에서 어떤 방법을 언제 쓰나:

| 상황 | 방법 |
|---|---|
| 캐릭터 그림이 이미 있고, 그 그림을 기준으로 대기·걷기·공격 등 동작별 애니메이션 프레임이 필요하다 | 방법 A: sprite-gen |
| 그림 없이 Claude Code에게 말로 설명해서 처음부터 픽셀아트를 그리게 하고 싶다 | 방법 B: claude-pxl |

기준 그림이 없지만 sprite-gen의 동작 생성을 쓰고 싶다면, claude-pxl이나 `ai-pixel-art-no-retry-formula` 방식으로 정면/옆모습 1장을 먼저 만들고 그것을 `base.png` 로 넣으면 됩니다.

### 방법 A: 그림 한 장 → 아틀라스 (sprite-gen)

**1. 준비물**

- Python **3.11 이상** (`venv`·`ensurepip`가 되는 파이썬. 3.10은 지원 종료, CI는 3.14)
- 그림 공급자 로그인: `codex` 로그인(기본) 또는 `grok` 로그인 / `XAI_API_KEY`
- 영상 루프를 쓸 때만: `ffmpeg`, `img2webp`
- 걷기·달리기 루프 이음새 보정을 쓸 때만: RIFE (`sprite-gen rife install`)

**기준 그림(`base.png`) 조건** — 결과 품질의 대부분이 여기서 갈립니다(일반적으로 검증된 요령).

- 캐릭터 **1명, 전신**, 발끝까지 잘리지 않게. 무기·망토 같은 소품도 화면 안에.
- 배경은 **단색**(흰색이나 마젠타·초록 같은 크로마 색). 그림자·바닥·배경 소품이 없을수록 투명 처리가 깨끗합니다.
- 옆모습 동작이면 **옆모습 그림**을, 정면 동작이면 정면 그림을 넣습니다. 방향은 아래 `--facing` 으로 요청합니다.
- 한쪽에만 있는 물건(시계·머리핀 등)이 있으면 아래 `--handed` 옵션을 씁니다.

**2. 설치**

```bash
git clone https://github.com/aldegad/sprite-gen.git
cd sprite-gen
python3 -m venv .venv && source .venv/bin/activate
pip install -e .
sprite-gen --help
```

Codex 스킬로 설치하려면:

```bash
python3 ~/.codex/skills/.system/skill-installer/scripts/install-skill-from-github.py \
  --repo aldegad/sprite-gen --path . --name sprite-gen
```

Claude Code에서는 저장소의 `SKILL.md`가 에이전트 작업 순서·검사 관문을 담고 있다. 저장소 폴더를 `~/.claude/skills/sprite-gen`으로 두거나, 프로젝트에서 "sprite-gen의 SKILL.md를 읽고 따라 해줘"라고 시키면 된다.

**2-1. Claude Code·Codex에 맡기는 요청 템플릿**

어디서: sprite-gen 저장소를 연 Claude Code 또는 Codex. 입력 조건: 위 조건을 맞춘 기준 그림 1장, 필요한 동작 목록. 공식 README 기준으로 에이전트는 접근 권한을 확인하고, 빠진 공급자·동작 선택만 물은 뒤 기존 파이프라인을 돌려 파일을 넘겨줍니다.

```
sprite-gen 의 SKILL.md 를 읽고 그 순서와 검사 관문대로 해 줘.
- 기준 그림: [파일 경로, 예: art/hero_side.png]
- 캐릭터 id: [영문 id]
- 필요한 동작: [idle, walk, run, jump, attack 중 필요한 것]
- 방식: [A 아틀라스 행(prepare→gen-set→extract→compose-atlas) / B 영상 루프(video-set)]
- 방향: [옆모습이면 --facing right 또는 left]
- 공급자: [codex(기본) / grok] — API 키 과금 공급자는 쓰기 전에 나한테 먼저 물어봐.
- 끝나면 상태별 GIF와 contact 시트로 동작을 직접 보여 주고, 걷기·달리기는 motion QA 결과를 알려 줘.
- 엔진: [Phaser / Godot / Aseprite / Flame] 용으로 내보내 줘.
```

채운 예시:

```
sprite-gen 의 SKILL.md 를 읽고 그 순서와 검사 관문대로 해 줘.
- 기준 그림: art/knight_side.png
- 캐릭터 id: knight
- 필요한 동작: idle, walk, attack
- 방식: A 아틀라스 행(prepare→gen-set→extract→compose-atlas)
- 방향: 옆모습이라 --facing right
- 공급자: codex(기본) — API 키 과금 공급자는 쓰기 전에 나한테 먼저 물어봐.
- 끝나면 상태별 GIF와 contact 시트로 동작을 직접 보여 주고, 걷기·달리기는 motion QA 결과를 알려 줘.
- 엔진: Phaser 용으로 내보내 줘.
```

**3. 파이프라인 — 그림 1장 → 아틀라스**

```bash
sprite-gen prepare --out-dir run1 --character-id hero --base-image base.png
sprite-gen gen-set --run-dir run1 --provider codex
sprite-gen extract --run-dir run1
sprite-gen compose-atlas --run-dir run1
sprite-gen curation --run-dir run1        # 선택: 프레임 골라내기
```

`run1/`에 `sprite-sheet-alpha.png`와 `manifest.json`이 생긴다.

`curation` 웹뷰에서는 프레임을 비교·제외·살짝 옮기고, 루프를 실시간으로 보면서 고른 뒤 굽습니다(README: 생성이 끝내 못 맞추는 마지막 10%를 위한 단계). 대기 포즈에는 **Breathe**(숨쉬기 늘림·줄임)를 구워 넣을 수 있습니다. 엔진은 격자를 추측하지 말고 `manifest.json.frame_layout` 의 사각형을 그대로 읽게 합니다.

**4. 파이프라인 — 그림 1장 → 투명 반복 동작**

```bash
sprite-gen video-set --base side=still.png --states idle,walk,run,jump,attack --out-dir set/
```

상태마다 영상 생성 → 프레임 추출 → 루프 정리를 한 번에 돌린다. 결과 목록은 `set/table.md`. 방향(오른쪽 보기 등)은 프롬프트로 요청한다.

```bash
sprite-gen gen --ref image.png --facing right
```

공식 README의 방향·손잡이 관련 옵션입니다.

```bash
sprite-gen gen --direction side --facing left --handed "the black smartwatch=left wrist"
```

- `video-set` 은 `--facing right|left` 를 캔버스 배치와 클립 프롬프트에 같이 씁니다. 방향 감지기는 기본이 기록만(`--facing-fix none`) 하고, 높은 확신으로도 틀릴 수 있습니다.
- 보정은 직접 켭니다: `--facing-fix mirror`(좌우 반전) 또는 `gen --facing-fix regen`(다시 생성). 켜기 전에 정지 그림을 먼저 확인합니다.
- `video-set --facing right,left --handed …` 는 옆·대각 방향을 각자의 정지 그림으로 양쪽 다 찍고, `sprite-gen handed-check` 는 색으로 표시한 물건이 프레임마다 맞는 쪽에 있는지 검사합니다.

**5. 그 밖의 도구**

| 묶음 | 명령 | 용도 |
|---|---|---|
| C 유틸 | `cutout` `slice-sheet` `ui-kit` `unpack-atlas` | 배경 따기, 기존 시트 자르기, UI 조각, 아틀라스 풀기 |
| D 후처리 | `recolor` `compose-layers` `export-*` | 색 변형, 장비 레이어 합성, 엔진별 내보내기 |
| E 에셋 | `background-tile` `shadow` `inspect-motion` | 배경 타일, 그림자, 동작 점검 |
| S 장면 | `scene-render` `scene-inspect` | 장면 미리보기(선택) |

공식 README에 있는 실제 명령 형태입니다. 다른 도구(이미지 AI·claude-pxl 등)로 만든 그림에도 그대로 쓸 수 있습니다.

```bash
sprite-gen cutout icon.png --white-check              # white/ivory → matte, magenta/green → chroma engine
sprite-gen slice-sheet --sheet sheet.png --chroma-key magenta --grid 3x2   # multi-figure sheet → per-cell cuts
sprite-gen unpack-atlas --atlas sheet.png             # finished atlas → curator-ready run (or --pngs-dir folder/)
```

```bash
sprite-gen recolor-palette --base <run>/sprite-sheet-alpha.png --out palette.draft.json
sprite-gen recolor --run-dir <run> --spec recolor.spec.json      # → <run>/variants/
sprite-gen export-aseprite --run-dir <run>                       # Aseprite JSON for Phaser / Flame
```

```bash
sprite-gen background-tile --source background.png --period 512 --overlap 32 --out tile.png
sprite-gen shadow --source walk.strip.json --out-dir shadows/
sprite-gen inspect-motion --source walk.strip.json --out motion.json
```

codex를 못 쓸 때(로그인 안 됨·사용량 소진) 넘어갈 공급자를 미리 저장해 두려면:

```bash
sprite-gen defaults save --codex-unavailable grok
```

### 방법 B: 코드로 그리는 픽셀아트 (claude-pxl)

**1. 사전 준비** — git과 Node.js 22.18 이상이 설치되어 있어야 한다. npm install은 필요 없다.

```bash
node --version  # 22.18 이상 확인
```

**2. 프로젝트 스킬 폴더에 설치** — README에 안내된 프로젝트용 설치 명령으로 테스트했다.

```bash
git clone https://github.com/crsolver/claude-pxl.git .claude/skills/pxl-pixel-art
```

(README에는 전역 설치(`~/.claude/skills`)와 clone 없이 `npx github:`로 바로 실행하는 방법도 안내되어 있지만, 테스트에서는 시도하지 않았다.)

README에 적힌 그 두 명령은 아래와 같다(테스트되지 않은 경로).

```sh
# all projects
git clone https://github.com/crsolver/claude-pxl.git ~/.claude/skills/pxl-pixel-art
```

```sh
npx github:crsolver/claude-pxl build art.px.js
```

Codex·Cursor 같은 다른 에이전트는 README 안내대로 `SKILL.md` 를 가리키고 CLI가 `node <pxl 경로>/bin/pxl.js` 라고 알려주면 된다.

**3. Claude Code에서 자연어로 요청** — 스킬 이름을 직접 언급하지 않아도 Claude가 맥락을 보고 스스로 pxl-pixel-art 스킬을 불러 쓴 사례가 있었다. 다만 표본이 1회뿐이고, 전체 스킬이 20개뿐인 비대화형 테스트 환경 기준이라 일반화하기는 어렵다.

**3-1. 결과가 잘 나오는 요청 템플릿 (Claude Code에 복붙)**

원문 테스트의 프롬프트 전문은 공개되지 않았으므로(주의사항 참고), 아래는 claude-pxl 공식 `SKILL.md` 의 작업 순서(쓰기 → `--only` 빌드 → 미리보기 보기 → 작게 고치기)와 습관 규칙을 요청문으로 옮긴 템플릿이다. 스킬을 확실히 쓰게 하려고 이름을 넣었다.

어디서: claude-pxl을 설치한 Claude Code. 입력 조건: 무엇을(캐릭터/아이템/타일/장면), 몇 픽셀로, 몇 프레임으로 만들지 정해 두면 됩니다.

```
pxl-pixel-art 스킬로 [무엇: 캐릭터/아이템/타일/장면 — 한 줄 설명]을 그려 줘.
- 크기: [가로]x[세로] 픽셀, 시점: [정면 / 옆모습 / 3/4 탑다운]
- 팔레트: [내장 팔레트 이름(pico8·sweetie16·endesga32 등) 또는 헥스 목록], 재질마다 2~4단계 명암만
- 외곽선: [outline 색 키, 예: k(가장 어두운 색)] — 외곽선은 손으로 그리지 말고 outline 옵션으로
- 좌우 대칭이면 왼쪽 절반만 쓰고 mx 로 뒤집어
- 애니메이션: [없음 / 동작 이름 + 프레임 수 + fps]
- 변형: [색만 바꾼 버전이 필요하면 base + swap 으로]
- 결과: [스프라이트 PNG / sheet(+JSON) / 장면 PNG / GIF]
- 작업 중엔 --only 로 지금 그리는 것만 빌드하고, out/_preview/ 미리보기를 직접 열어 보고, 어색한 곳을 작은 수정으로 고쳐 다시 빌드하기를 최소 2번 반복해.
- 벽·바닥에 의미 없는 noise 점을 뿌리지 마.
```

채운 예시:

```
pxl-pixel-art 스킬로 걷는 슬라임 몬스터를 그려 줘.
- 크기: 24x24 픽셀, 시점: 옆모습
- 팔레트: sweetie16, 재질마다 2~4단계 명암만
- 외곽선: k — 외곽선은 손으로 그리지 말고 outline 옵션으로
- 좌우 대칭이면 왼쪽 절반만 쓰고 mx 로 뒤집어
- 애니메이션: 통통 튀며 걷기 6프레임, 10fps
- 변형: 빨간 슬라임·파란 슬라임을 base + swap 으로
- 결과: sheet(+JSON)와 GIF
- 작업 중엔 --only 로 지금 그리는 것만 빌드하고, out/_preview/ 미리보기를 직접 열어 보고, 어색한 곳을 작은 수정으로 고쳐 다시 빌드하기를 최소 2번 반복해.
- 벽·바닥에 의미 없는 noise 점을 뿌리지 마.
```

**4. 생성 확인** — Claude가 `.px.js` 파일로 그림을 코드로 작성하고 pxl로 빌드하면 PNG(스프라이트/시트/장면)와 GIF가 생성된다. 12번 모두 빌드 후 확대 미리보기 PNG를 2~4번 열어 확인하는 과정을 거쳤다.

`.px.js` 가 어떻게 생겼는지는 README 예시가 가장 짧다. 왼쪽 절반만 쓰고 뒤집기·자동 외곽선, 한 줄 색 변형, 시트 묶기까지 들어 있다.

```js
pal({ k: "#1b1630", g: "#8ccf63", G: "#4c8a44", w: "#fff6e0", r: "#e2585e", R: "#a63a4c" })

// Write the left half; mirror it and outline it automatically.
sprite("slime", { mx: true, outline: "k" }, `
  ....ggg
  ..ggGGg
  .ggGwGg
  gggkwgg
  GGGGGGG`)
sprite("slime_red", { base: "slime", swap: { g: "r", G: "R" } })   // a recolor in one line

sheet("chars", ["slime*"], { pad: 1 })
```

```sh
node bin/pxl.js build art.px.js
```

```
out/sprites/slime.png  out/sprites/slime_red.png      the art, at 1x
out/chars.png          out/chars.json                 sprite sheet + TexturePacker-style JSON
out/_preview/*.png                                    upscaled previews with a pixel grid
```

README의 명령 전체:

```
pxl build <art.px.js> [--out DIR] [--only a,b] [--scale N] [--no-preview]
pxl serve <art.px.js> [--port 4321] [--out DIR | --no-out] [--no-preview]
pxl ascii <art.px.js> <name>     print an asset as palette keys with x/y rulers
pxl list  <art.px.js>            list assets, groups and sheets with source locations
```

**5. 수정 반복** — 12번 중 11번은 미리보기를 보고 결과를 수정해 다시 빌드했다. 예: 머리와 몸이 구분되지 않아 빵 덩어리처럼 보이던 강아지는 머리를 다시 그렸고, 평상 뒤쪽에 떠 보이던 수박은 평상 가운데로 옮겼다.

픽셀 단위로 정확히 고칠 때는 이미지 대신 `pxl ascii art.px.js <이름>` 으로 팔레트 키와 x/y 눈금을 글자로 보게 하면 더 싸고 정확하다(공식 SKILL.md). 미리보기의 체크무늬는 투명, 격자는 1픽셀마다, 진한 선은 8픽셀마다 그어진다.

**6. 뷰어로 과정 재생(선택)** — README에는 `pxl serve`로 그리는 과정을 단계별로 재생하는 뷰어 기능이 있다. 다만 이번 테스트에서는 Claude가 `pxl serve`를 직접 실행하지 못하도록 막아두었고, 영상 속 뷰어 화면은 테스트 진행자가 결과물을 가지고 별도로 `pxl serve`를 띄워 녹화한 것이다.

### 결과가 이상할 때 — 증상별로 덧붙일 한 줄 / 설정

| 증상 | 방법 | 덧붙일 한 줄 · 설정 |
|---|---|---|
| 프레임마다 얼굴·옷이 바뀐다 | A | 이미지 AI에 시트를 한 번에 달라고 하지 말고 sprite-gen `gen-set` 으로 행 단위 생성. 기준 그림을 더 단순한 단색 배경 전신으로 다시 준비 |
| 배경이 안 빠지거나 가장자리에 색 테가 남는다 | A | 기준 그림 배경을 단색(마젠타·초록 또는 흰색)으로. 이미 있는 그림은 `sprite-gen cutout <파일> --white-check` |
| 왼쪽을 보라고 했는데 오른쪽을 본다 | A | 정지 그림을 확인한 뒤 `--facing-fix mirror` 또는 `gen --facing-fix regen` (기본은 기록만 함) |
| 한쪽에만 있는 물건이 반전되며 반대쪽으로 간다 | A | `--facing left --handed "[물건]=[left/right] [부위]"` 후 `sprite-gen handed-check` |
| 걷기·달리기 루프가 이음새에서 튄다 | A | `sprite-gen rife install` 로 RIFE 설치 후 다시 실행. motion QA 통과 전엔 실험 단계로 취급 |
| `gen` 이 멈추고 종료 코드 75 | A | codex 로그인·사용량 확인, 또는 `sprite-gen defaults save --codex-unavailable grok` |
| 엔진에서 프레임 위치가 어긋난다 | A | 격자를 추측하지 말고 `manifest.json.frame_layout` 사각형을 그대로 읽게 함 / Phaser·Flame 은 `export-aseprite` |
| 색만 다른 적이 필요하다 | A·B | A: `recolor-palette` → `recolor --spec` / B: "base + swap 으로 [색] 변형을 만들어 줘." |
| 머리와 몸이 구분 안 되는 덩어리처럼 보인다 | B | "실루엣을 먼저 잡아: 머리와 몸 사이에 외곽선이나 명암 단계를 넣고, 미리보기를 다시 열어 확인해 줘." |
| 물체가 떠 보인다(바닥에 안 붙음) | B | "물체를 받침면 가운데로 옮기고, shade: true 레이어에 poly 로 바닥 그림자를 깔아 줘." |
| 벽·바닥이 자글자글한 점투성이 | B | "noise 점을 지우고, 표면 무늬는 벽돌 줄·판자 줄·빗물 자국처럼 원인이 있는 곳에만 그려 줘." |
| 좌우가 미묘하게 비대칭 | B | "왼쪽 절반만 쓰고 mx 로 뒤집어." |
| 외곽선 두께가 들쭉날쭉 | B | "외곽선을 손으로 그리지 말고 outline 옵션 하나로 그려 줘." |
| 한 픽셀 단위 수정이 계속 빗나간다 | B | "pxl ascii 로 좌표를 보고 grid(x, y, …) 패치로 고쳐 줘." |
| GIF 움직임이 이상하다(미리보기는 멀쩡) | B | 미리보기는 프레임을 나란히 놓은 것뿐 — GIF를 직접 재생해 확인하고, 문제 프레임 번호를 알려 주며 고치게 함 |

## 활용 예시

- **도트 캐릭터 하나로 플랫포머 주인공 만들기**: `prepare → gen-set → extract → compose-atlas`로 대기·걷기·점프 행을 뽑고, `manifest.json`의 프레임 사각형을 Phaser 애니메이션 정의에 그대로 넣는다
- **같은 캐릭터 색만 바꾼 적 4종**: 아틀라스를 만든 뒤 `recolor`로 `variants/`에 팔레트 변형을 뽑는다
- **일러스트 한 장을 대기 모션으로**: `video-set --states idle`로 숨쉬기 루프를 투명 WebP로 받아 웹 랜딩의 마스코트로 쓴다
- **Claude Code Game Studios와 같이 쓰기**: 스튜디오 템플릿(`claude-code-game-studios-template`)으로 게임 구조를 잡고, 아트 에셋은 sprite-gen으로 채운다
- **고양이 스프라이트를 요청**(claude-pxl) → 기본 그림 외에 **털 색만 바꾼 변형**까지 함께 생성됨
- **타일 3장으로 연못가 길을 요청**(claude-pxl) → 타일맵 형태의 장면이 완성됨
- **걷는 로봇 애니메이션을 요청**(claude-pxl) → 스프라이트 시트와 JSON 메타데이터까지 함께 출력됨
- **비 오는 밤 정류장 장면을 요청**(claude-pxl) → 가로등이 깜빡이는 12~16프레임 반복 GIF로 생성됨
- **한옥 마당 장면을 요청**(claude-pxl) → 반딧불이가 떠다니는 애니메이션 GIF로 생성됨
- **두 방법 잇기**: claude-pxl로 캐릭터 옆모습 1장을 그린 뒤 그 PNG를 sprite-gen `base.png` 로 넣어 걷기·공격 행을 만들고, 그 캐릭터의 기술 이펙트는 `pixelfx-claude-code-pixel-art-effects` 로 붙인다

## 주의사항

- sprite-gen의 걷기·달리기 반복 루프는 실험 단계 — 동작 점검(motion QA)을 통과해야 쓸 만하다. RIFE가 없으면 이음새 보정 없이 찍힌 그대로 잘리고 경고만 뜬다
- sprite-gen의 방향 지정은 보장되지 않는다. `video-set`의 방향 감지는 기본이 기록만 한다. 좌우 반전·재생성은 직접 켜야 하고, 켜기 전에 정지 그림을 먼저 확인한다
- sprite-gen은 codex 로그인이 안 됐거나 사용량이 바닥나면 `gen`이 멈추고 묻는다(종료 코드 75). 대체 공급자를 저장해 두면 그쪽으로 넘어간다
- sprite-gen의 ZCRE 클립(Grok Imagine 1.5)은 끝 프레임이 없어 걷기·달리기·점프만 된다
- sprite-gen 스타 수는 2026-10-20 기준
- sprite-gen의 `inspect-motion` 발 접지 측정은 같은 발 접지 프레임과 발 영역을 정확히 알 때만 믿을 수 있고, 발이 애매하면 '검증 안 됨' 측정값이 나온다(README)
- claude-pxl 테스트에서는 움직이는 결과(GIF)를 실제로 재생해 검증하지 않고, 프레임을 나란히 놓은 미리보기나 첫 프레임만으로 확인했다. GIF를 실전에 쓰려면 직접 재생해 움직임을 검증해야 한다
- claude-pxl 요청 프롬프트는 한국어 또는 영어로 쓴 몇 문장 뒤에 테스트 진행 메모가 붙은 433~858자 분량이었고, 영상·원문 어디에도 프롬프트 전문이 공개되지 않았다. 즉 "복붙하면 바로 되는" 프롬프트가 아니라, 사용자가 원하는 그림을 직접 자연어로 설명해야 한다 (위 3-1 템플릿은 공식 SKILL.md 작업 순서를 옮긴 것이지 원문 테스트 프롬프트가 아니다)
- claude-pxl의 전역 설치(`~/.claude/skills`)와 `npx github:` 방식의 clone 없는 실행은 테스트되지 않았다. 프로젝트 폴더에 clone하는 방식만 검증되었다
- claude-pxl의 `.px.js` 그림 파일은 코드로 실행되는 형식이라, pxl DSL 문법을 어느 정도 이해해야 결과물을 직접 수정하거나 디버깅할 수 있다
- 두 도구 모두 일반 모티프는 괜찮지만, 특정 게임의 캐릭터·스프라이트를 그대로 베끼게 하지 않는다

## 출처

- [https://www.instagram.com/reel/Detfv5qNfNY/?vrfl=ZG82Ym5xNWVlNm5l](https://www.instagram.com/reel/Detfv5qNfNY/?vrfl=ZG82Ym5xNWVlNm5l)
- [https://github.com/aldegad/sprite-gen](https://github.com/aldegad/sprite-gen)
- [https://www.instagram.com/reel/De1Jav5NGKy/?vrfl=bnZubXVtcWZnZGdv](https://www.instagram.com/reel/De1Jav5NGKy/?vrfl=bnZubXVtcWZnZGdv)
- [https://github.com/crsolver/claude-pxl](https://github.com/crsolver/claude-pxl) — README·SKILL.md (설치·명령·DSL 예시·작업 습관)

### 합쳐진 원본 문서

이 문서는 아래 2개 문서를 하나로 합쳐 새로 정리한 것입니다.

| 원본 문서 | 원래 슬러그 | 원본 출처 |
|---|---|---|
| 그림 한 장으로 게임 스프라이트 뽑기 | `sprite-gen-2d-sprite-atlas` | [instagram.com](https://www.instagram.com/reel/Detfv5qNfNY/?vrfl=ZG82Ym5xNWVlNm5l) · [github.com](https://github.com/aldegad/sprite-gen) |
| 코드로 픽셀아트 그리기 | `claude-pxl-pixel-art-skill` | [instagram.com](https://www.instagram.com/reel/De1Jav5NGKy/?vrfl=bnZubXVtcWZnZGdv) |
