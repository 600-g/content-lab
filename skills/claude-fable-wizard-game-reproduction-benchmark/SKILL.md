---
name: claude-fable-wizard-game-reproduction-benchmark
description: 이 스킬은 **Claude Fable 5.2** 에게 7개의 순차 프롬프트를 입력해 하루 만에 완성한 브라우저 1인칭 마법사 게임(Three.js) 데모를 그대로 재현하고, 완성된 데모를 스튜디오·브랜드에 판매 제안하는 과정까지 벤치마킹하는 스킬입니다.
origin: content-lab
kind: benchmark
created: 2026-11-23
grade: S
difficulty: 중급
category: 개발
ai_tools: ["Claude"]
sources:
  - https://www.instagram.com/p/DfxdhxUEaDD/?cnvx=dXp1a2xxZ3R5bmhn
---

# 클로드로 마법사게임 재현

💡 이 스킬은 **Claude Fable 5.2** 에게 7개의 순차 프롬프트를 입력해 하루 만에 완성한 브라우저 1인칭 마법사 게임(Three.js) 데모를 그대로 재현하고, 완성된 데모를 스튜디오·브랜드에 판매 제안하는 과정까지 벤치마킹하는 스킬입니다.

## 이게 뭔가요?

### 질문에 대한 답
번역해서 적용해도 효율이 떨어지지 않으려면, **프롬프트 전체를 한국어로 기계번역하지 말고 기술 용어(Three.js, HTML, CDN, WASD 같은 라이브러리명·코드 용어·키 입력)는 영어 그대로 남기고 지시문(동작·조건·목표)만 한국어로 옮기는 것**이 핵심입니다. Claude 는 영어 학습 비중이 높아 "CDN 링크로 Three.js 를 불러와라" 같은 기술 지시는 원문 그대로 둘 때 코드 생성 정확도가 가장 높고, 반대로 "sway(흔들리다)", "pile up(쌓이다)" 같은 묘사 표현은 한국어로 옮겨도 의미 손실이 거의 없습니다. 아래 7개 프롬프트는 영어 원문과 한국어 번역을 함께 제공하니, 실제로 쓸 때는 **영어 원문을 우선 시도**하고 결과가 기대와 다르면 한국어 번역본으로 다시 시도해 비교해보는 방식을 권장합니다.

이 게시물은 Instagram 계정 @godofprompt 가 올린 캐러셀(9슬라이드)로, Claude Fable 5.2 에게 순서대로 7개 프롬프트를 입력해 브라우저에서 바로 실행되는 1인칭 마법사 게임(7개 스펠, 약 1,800개로 부서지는 물리 오브젝트)을 하루 만에 완성한 과정을 보여줍니다. 💰 유료 필요: Claude Max (Fable 5.2 모델 접근) / ✅ 무료 대안: Gemini, ChatGPT 무료 티어로 동일 프롬프트를 시도할 수 있으나 Three.js 코드 생성의 완성도·일관성은 차이가 있을 수 있습니다(추정).

### 쓰인 도구·기법 추정
| 요소 | 도구·모델·스킬·기법 | 판단 | 근거 |
|---|---|---|---|
| AI 모델 | Claude (Fable 5.2) | 확실 | 게시물 본문과 영상 자막에 "Claude Fable 5.2" 가 직접 명시됨 |
| 게임 라이브러리 | Three.js (CDN 로드) | 확실 | 2번째 프롬프트 원문에 "Three.js loaded from a CDN link" 명시 |
| 3D 에셋 제작 방식 | 모델링 파일 없이 코드로 메쉬·텍스처·조명 생성 | 확실 | "No 3D model files and no image files: every mesh, texture and light is made in code" 명시 |
| 사운드 | 오디오 파일 없이 코드로 생성한 사운드 | 확실 | 3번째 프롬프트의 "Make the sound with code, no sound files" 명시 |
| 물리 연산 | 외부 물리 엔진 없이 자체 작성한 낙하·충돌·누적 로직 | 확실 | 4번째 프롬프트의 "Write simple physics in code" 명시, Cannon.js 등 외부 엔진명은 언급 없음 |
| 디버깅 방식 | 스크린샷 업로드 → Claude 가 비평가 역할로 피드백 → 수정 반복 | 확실 | 6번째 프롬프트에 "[upload]" 와 "Look at it like a game critic" 명시 |
| 콘텐츠 포맷 | 인스타그램 릴스 영상 + 9슬라이드 캐러셀 | 확실 | 슬라이드 번호가 02/09~09/09로 매겨진 캐러셀 게시물 구조 |

## 따라하기

### 준비물
1. Claude.ai 웹 채팅(Claude Max, Fable 5.2 모델 선택) 또는 무료 대안(Gemini/ChatGPT) 접속
2. 매 응답마다 Claude 가 생성하는 HTML 코드를 복사해 로컬에 `index.html` 로 저장하고 브라우저로 열어 테스트할 환경

### PROMPT 1/7 — 기획
**원문(영어, 우선 시도 권장)**
```
You're a game designer. Plan a small first-person wizard game I'll build in the browser with Three.js. Give me: the world (a meadow with flowers, a stone tower, a cottage, a windmill, old ruins, trees), 7 spells with what each one does and its color, how the player moves and aims, and the one moment people will want to record. Keep it small enough to build in a day: one map, no enemies, no menus, just playing with magic.
```
**한국어 번역(참고·비교용 — 기술용어 Three.js 는 영어 유지)**
```
너는 게임 디자이너야. 내가 Three.js 로 브라우저에서 만들 작은 1인칭 마법사 게임을 기획해줘. 다음을 알려줘: 월드 구성(꽃이 핀 초원, 돌탑, 오두막, 풍차, 오래된 유적, 나무들), 7개의 스펠과 각각의 효과·색상, 플레이어의 이동과 조준 방식, 사람들이 녹화하고 싶어할 한 순간. 하루 안에 만들 수 있을 정도로 작게 유지해: 맵 하나, 적 없음, 메뉴 없음, 그냥 마법만 가지고 노는 것.
```

### PROMPT 2/7 — 월드 제작
**원문**
```
Build the world in one HTML file with Three.js loaded from a CDN link. No 3D model files and no image files: every mesh, texture and light is made in code. A bright meadow with tall grass that sways, blue and pink flowers, round trees, a stone tower, a cottage with a red roof and a windmill. Soft sun, long shadows, light fog in the distance. Walk with WASD and look around by dragging the mouse, with a wooden staff in the player's hand.
```
**한국어 번역**
```
하나의 HTML 파일로 월드를 만들어줘. Three.js 는 CDN 링크로 불러오고, 3D 모델 파일이나 이미지 파일은 전혀 쓰지 말고 모든 메쉬·텍스처·조명을 코드로 만들어. 바람에 흔들리는 키 큰 풀, 파란색과 분홍색 꽃, 둥근 나무들이 있는 밝은 초원, 돌탑, 빨간 지붕의 오두막, 풍차를 넣어줘. 부드러운 태양광, 긴 그림자, 저 멀리 옅은 안개도 넣어줘. WASD 로 걷고 마우스를 드래그해서 시야를 돌리며, 플레이어 손에는 나무 지팡이를 들게 해줘.
```

### PROMPT 3/7 — 첫 스펠
**원문**
```
Add a fire spell. When I click, a glowing rune circle appears where I aim, then a big explosion with flames, smoke, sparks and flying debris. The grass around it burns and turns black. Add a small screen shake and a bright flash. Make the sound with code, no sound files. Keep the world exactly as it is. Then tell me the 3 things that still feel weak and how you would fix them.
```
**한국어 번역**
```
불 스펠을 추가해줘. 클릭하면 조준한 위치에 빛나는 룬 서클이 나타난 다음, 불꽃·연기·스파크·날아가는 파편이 있는 큰 폭발이 일어나야 해. 주변 풀은 타서 검게 변해야 하고. 약간의 화면 흔들림과 밝은 플래시도 추가해줘. 사운드는 파일 없이 코드로 만들어줘. 월드는 지금 그대로 유지하고. 그리고 아직 약하게 느껴지는 부분 3가지와 어떻게 고칠지 알려줘.
```

### PROMPT 4/7 — 물리 연산
**원문**
```
Rebuild the tower, the cottage and the ruins from separate stone blocks and wooden planks, about 1,500 pieces in total. Write simple physics in code so pieces fall, roll and pile up when a spell hits them. The fire explosion should blow the tower apart. Keep it smooth on a normal laptop: let pieces rest once they stop moving and cap how many move at once. Keep everything else exactly the same.
```
**한국어 번역**
```
탑, 오두막, 유적을 각각 분리된 돌 블록과 나무 판자로 다시 만들어줘. 총 약 1,500개의 조각으로. 스펠이 맞으면 조각들이 떨어지고 구르고 쌓이도록 간단한 물리 연산을 코드로 작성해줘. 불 폭발은 탑을 날려버려야 해. 일반 노트북에서도 부드럽게 돌아가도록, 멈춘 조각은 더 이상 계산하지 않게 하고 동시에 움직이는 조각 수에 제한을 둬. 나머지는 지금과 완전히 동일하게 유지해줘.
```

### PROMPT 5/7 — 나머지 스펠
**원문**
```
Add 6 more spells, each with its own color and rune circle: a purple black hole that pulls pieces in and crushes them, a fire tornado that lifts debris, frost that freezes the grass, lightning, a wind blast, and a growth spell that grows flowers and a full tree. Add a spell bar at the top with an icon drawn in code for each one, and number keys 1 to 7 to switch. Keep everything already built the same.
```
**한국어 번역**
```
6개의 스펠을 더 추가해줘. 각각 고유한 색상과 룬 서클을 가져야 해: 조각들을 끌어당겨 짓누르는 보라색 블랙홀, 파편을 들어올리는 불 토네이도, 풀을 얼리는 서리, 번개, 바람 돌풍, 그리고 꽃과 나무를 자라게 하는 성장 스펠. 화면 위쪽에 각 스펠의 아이콘을 코드로 그려 넣은 스펠 바를 추가하고, 숫자키 1~7로 전환할 수 있게 해줘. 지금까지 만든 건 전부 그대로 유지해줘.
```

### PROMPT 6/7 — 디테일 보정
**원문**
```
Here's a screenshot from my game: [upload]. Look at it like a game critic. List the 5 things that look or feel the most fake (colors, light, particles, physics, camera), worst first. Fix only those 5 and keep the rest the same. Add a little camera bob when walking, a staff swing when casting and particles that fade out slowly. Then tell me what you would fix next to make it look like a real game.
```
**한국어 번역**
```
이건 내 게임의 스크린샷이야: [업로드]. 게임 비평가처럼 봐줘. 가장 가짜처럼 보이거나 느껴지는 5가지를(색감, 조명, 파티클, 물리, 카메라) 심한 순서대로 나열해줘. 그 5가지만 고치고 나머지는 그대로 둬. 걸을 때 카메라가 살짝 흔들리는 효과, 스펠 시전 시 지팡이를 휘두르는 동작, 천천히 사라지는 파티클도 추가해줘. 그리고 진짜 게임처럼 보이게 하려면 다음에 뭘 고쳐야 할지 알려줘.
```

### PROMPT 7/7 — 영업 DM
**원문**
```
Write a DM to [the founder] of [indie game studio or brand], who is launching [their game or product]. I built a free playable mini game in their world that runs in any browser: [link]. Open with what they get: a demo their fans can play and share this week. Offer: a full version with their characters, logo and 5 levels for [your price], ready in 10 days. Under 70 words. Then my reply if they say "too expensive."
```
**한국어 번역**
```
[인디 게임 스튜디오 또는 브랜드]의 [대표]에게 보낼 DM을 작성해줘. 그들은 [그들의 게임 또는 제품]을 출시하려고 해. 나는 그들의 세계를 배경으로 어떤 브라우저에서도 바로 실행되는 무료 플레이 가능한 미니 게임을 만들었어: [링크]. 상대가 얻는 것부터 시작해: 팬들이 이번 주에 플레이하고 공유할 수 있는 데모. 제안: [가격]에 그들의 캐릭터·로고·5개 레벨이 들어간 풀버전을 10일 안에 완성해서 제공. 70단어 이내로. 그리고 상대가 "너무 비싸다"고 하면 내가 뭐라고 답할지도 써줘.
```

## 활용 예시

- Claude.ai 웹 채팅(Claude Max)에서 7개 프롬프트를 원문 그대로 순서대로 입력 → 매 응답의 HTML 코드를 `index.html` 로 저장해 브라우저로 열어 테스트 → 다음 프롬프트로 이어가면, 원본과 동일한 절차로 브라우저 마법사 게임을 완성할 수 있습니다.
- 영어 원문 입력 후 결과가 기대와 다르면 같은 프롬프트를 한국어 번역본으로 다시 입력해 두 결과를 비교하면, 어떤 표현에서 번역 손실이 생기는지 직접 확인할 수 있습니다.
- ✅ 무료 대안으로 ChatGPT(GPT) 또는 Gemini 에 동일 프롬프트 세트를 적용해보고, Three.js 코드의 완성도·에러율을 Claude 결과와 비교해보는 벤치마크 테스트로 활용할 수 있습니다.

## 💡 아이디어

### 대체 도구
| 구분 | 도구 | 비용 | 비고 |
|---|---|---|---|
| 메인 | Claude (Fable 5.2) | 💰 유료 필요: Claude Max | 원본에서 확인된 모델 |
| 대안 1 | ChatGPT (GPT) | ✅ 무료 대안 | 동일 프롬프트 적용 가능, 코드 완성도는 직접 비교 필요(추정) |
| 대안 2 | Gemini | ✅ 무료 대안 | 동일 프롬프트 적용 가능, 결과 차이 있을 수 있음(추정) |

완성한 데모는 7번째 프롬프트처럼 인디 게임 스튜디오·브랜드 론칭에 맞춘 미니 게임 영업용 포트폴리오로 재활용할 수 있고, 두근컴퍼니의 Claude Code CLI 환경에서는 각 프롬프트를 `.md` 파일로 저장해두고 순서대로 읽어 자동으로 `index.html` 을 생성·수정하는 파이프라인으로 확장할 수 있습니다.

## 주의사항

- 번역의 한계: 기술 용어(Three.js, WASD, CDN, HTML)를 통째로 번역하면 모델이 다른 라이브러리·구현 방식으로 해석할 위험이 있습니다(추정). 번역본은 참고용으로 쓰고, 핵심 기술 지시는 영어 원문을 유지하는 것을 권장합니다.
- 게시물의 "$25,000" 견적은 게시자가 "our estimate" 라고 밝힌 추정치이며 공식 시세가 아닙니다.
- 7번째 프롬프트의 `[the founder]`, `[link]`, `[your price]` 등은 사용자가 직접 채워야 하는 placeholder로, 원문에도 실제 값은 없습니다.
- 6번째 프롬프트의 스크린샷 업로드는 이미지 첨부가 가능한 채팅 환경(Claude.ai 웹)에서만 가능하며, API 전용 환경에서는 별도 처리가 필요합니다.
- 약 1,800개 조각의 물리 연산은 기기 성능에 따라 느려질 수 있어, 원문도 "cap how many move at once" 로 성능 제한 로직을 명시하고 있습니다.
- 실제 브랜드명·캐릭터·로고를 넣어 유료 판매를 제안할 경우 상표권·저작권 이슈가 발생할 수 있으므로, 원문처럼 가상의 placeholder 로 연습한 뒤 실제 계약 전 법적 검토가 필요합니다.

## 출처

- [https://www.instagram.com/p/DfxdhxUEaDD/?cnvx=dXp1a2xxZ3R5bmhn](https://www.instagram.com/p/DfxdhxUEaDD/?cnvx=dXp1a2xxZ3R5bmhn)
