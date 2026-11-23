---
name: ghibli-mecha-anime-html-prompt
description: 영상 생성 AI 없이 Claude 가 짠 코드로 움직이는 장면을 만드는 법 — 초장문 영어 프롬프트 하나로 지브리풍 로봇이 날아오르는 단일 HTML 애니메이션을 받거나, Claude Code 에 line-art-animation 스킬을 깔고 "서울 풍경을 선 그림으로, 경복궁, 남산타워, 한강, 낮에서 밤으로" 한 줄로 도시 랜드마크 라인아트(SVG/TypeScript)를 만든다. 내 장면으로 바꾸는 변수 템플릿·공통 출력 규칙·증상별 수정 문장, 그리고 코드로 그리는 장면·도시·지도 스킬 6종 선택 표를 함께 담았다.
origin: content-lab
created: 2026-11-03
refreshed: 2026-11-23
grade: S
difficulty: 중급
category: 디자인
ai_tools: ["Claude", "Claude Code"]
sources:
  - https://aitrend-library.pages.dev/g/moss-keeper/?mcp_token=eyJwaWQiOjMyMjA1NzAsInNpZCI6NTA4NDg1Njk0LCJheCI6ImZlNzYxZDBhYmZlZjczNDhiNDQyYTlkNWYzNjZlZjdjIiwidHMiOjE3OTM2NzgzNjgsImV4cCI6MTc5NjA5NzU2OH0.ZDE1XOsPNwfA8-hgAOwWvd-B2kDJWQEgbzlmCmHEtKQ&fbclid=PAVERFWAVWO3NleHRuA2FlbQIxMABwZG9mAmZkaWQWURja_RsodvQPWTqRnHKnz5yvE_bTz3NydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp0TzdSrVqZITmLMOttkNqjiPneDbcF5nrcs1oFHBGVtvRXiGGBt2fCvjhmZ-_aem_ox-ac1U-wBbhnTVx9PNfpw
  - https://m.blog.naver.com/PostView.naver?blogId=mr_choo&logNo=224473857451&proxyReferer=https%3A%2F%2Finstagram.com%2F&trackingCode=external&fbclid=PAVERFWAViVsNleHRuA2FlbQIxMABwZG9mAmZkaWQWUSE_8YZGd1tqoQNpEG490uzxCpso63NydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp020_m7VavA2C7nj31x20znuAJmB4XT0rYIg6GrS-Lcw6YGIKowwzd0flG_P_aem_tIb276CkDr9gx_0BI_aE8w
originals:
  - ghibli-mecha-anime-html-prompt | 지브리풍 로봇 애니 코드생성 | https://aitrend-library.pages.dev/g/moss-keeper/?mcp_token=eyJwaWQiOjMyMjA1NzAsInNpZCI6NTA4NDg1Njk0LCJheCI6ImZlNzYxZDBhYmZlZjczNDhiNDQyYTlkNWYzNjZlZjdjIiwidHMiOjE3OTM2NzgzNjgsImV4cCI6MTc5NjA5NzU2OH0.ZDE1XOsPNwfA8-hgAOwWvd-B2kDJWQEgbzlmCmHEtKQ&fbclid=PAVERFWAVWO3NleHRuA2FlbQIxMABwZG9mAmZkaWQWURja_RsodvQPWTqRnHKnz5yvE_bTz3NydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp0TzdSrVqZITmLMOttkNqjiPneDbcF5nrcs1oFHBGVtvRXiGGBt2fCvjhmZ-_aem_ox-ac1U-wBbhnTVx9PNfpw
  - line-art-animation-claude-skill | 선그림 애니메이션 한줄로 생성 | https://m.blog.naver.com/PostView.naver?blogId=mr_choo&logNo=224473857451&proxyReferer=https%3A%2F%2Finstagram.com%2F&trackingCode=external&fbclid=PAVERFWAViVsNleHRuA2FlbQIxMABwZG9mAmZkaWQWUSE_8YZGd1tqoQNpEG490uzxCpso63NydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp020_m7VavA2C7nj31x20znuAJmB4XT0rYIg6GrS-Lcw6YGIKowwzd0flG_P_aem_tIb276CkDr9gx_0BI_aE8w
---

# 코드로 지브리풍 애니 만들기

💡 영상 AI 없이 **Claude 가 짠 코드**로 움직이는 장면을 만든다 — 초장문 영어 프롬프트 하나로 **지브리풍 로봇 HTML 애니**를, Claude Code 스킬 한 줄로 **도시 랜드마크 선그림 애니**를. 코드로 그리는 장면·도시·지도 스킬 6종의 시작점.

## 이게 뭔가요?

둘 다 영상 생성 AI(Runway, Vidu 등)를 전혀 쓰지 않고, **Claude가 짠 코드**로 애니메이션을 그려내는 방법입니다. 결과물은 영상 파일이 아니라 브라우저에서 바로 재생되는 코드(HTML 또는 SVG/TypeScript)입니다.

하나는 숲속에서 잠들어 있던 거대 로봇이 하늘로 날아오르는 81초짜리 지브리풍 2D 애니메이션입니다. AI 연구자 @chetaslua가 2026년 11월 2일 X(트위터)에 소개했고, 초장문 영어 프롬프트 하나를 Claude에 그대로 붙여넣어 단일 자체완결형 HTML 파일을 받는 방식입니다. 제작자는 같은 프롬프트를 지금 쓸 수 있는 **Opus 5.5**에 넣으면 품질이 떨어지고, 이전 모델 **Fable 5.1**에서는 더 나쁘다고 덧붙였습니다. ⚠️ 'Fable 5.1'은 앤트로픽이 아직 공식 발표하지 않은 모델명으로, 제작자 개인 테스트에 따른 주장(2026년 11월 2일 기준)이며 공식 벤치마크가 아닙니다.

다른 하나는 JDhruv14가 11월 10일 공개한 MIT 라이선스 **Claude Code 스킬** line-art-animation입니다. 공개 다음 날 기준 깃허브 별 333개를 받았습니다. 얇은 펜 선으로 사람이 걷고, 바람이 불고, 창에 불이 켜지고, 낮에서 밤으로 바뀌는 장면을 그림 파일 없이 **SVG와 TypeScript 코드**로만 그려냅니다. 코드라서 확대해도 선이 깨지지 않고, 브라우저에서 마우스를 움직이면 바람이 되는 인터랙션도 들어갑니다. 저장소에는 일본 골목을 낮 장면으로 그린 원본 예제가 들어 있습니다. 실행은 Claude Code 안에서 스킬을 불러와 자연어 한 줄을 입력하는 방식이며, 결과물은 영상이 아니라 Vite 기반 웹 화면입니다.

💰 유료 필요: 두 방법 모두 Claude Pro/Max 또는 Opus 계열 구독이 필요합니다. 지브리 프롬프트는 제작자가 Opus 5.5 기준으로 테스트했고, line-art-animation은 Claude Code 장시간 작업(약 30분)이 필요해 Pro/Max가 요구됩니다.
✅ 무료 대안: 뚜렷한 무료 대안은 없습니다. 긴 컨텍스트와 코드 생성 품질이 받쳐줘야 하므로 Gemini나 GPT로 시도해볼 수는 있지만, 제작자가 검증한 것은 Claude 계열뿐입니다.

## 따라하기

### 0. 코드로 그리는 장면·도시·지도 — 어떤 스킬을 쓰나

만들고 싶은 결과물에 맞는 스킬을 먼저 고른다. 모두 "Claude 에게 코드로 그림·애니메이션을 만들게 하기" 이고, 결과는 브라우저나 터미널에서 바로 돈다.

| 만들고 싶은 것 | 쓸 스킬 | 어디서 | 걸리는 시간 감 |
|---|---|---|---|
| 지브리풍 명장면 하나(손그림 2D 애니 느낌) | 이 문서 방법 A | Claude 채팅(아티팩트) 또는 Claude Code | 한 번 생성 + 여러 번 수정 |
| 도시·골목 풍경 선그림, 낮→밤, 걷는 사람 | 이 문서 방법 B (`line-art-animation`) | Claude Code | 실측 1회 약 30분 |
| 같은 장면을 스타일 10종으로(픽셀·칠판·네온·PS2·신스웨이브…) 3초 루프 | `claude-plane-animation-style-prompts` | Claude 채팅(아티팩트) | 짧음 |
| 자판기·주전자 같은 **기계 사물** 입체 손그림, 버튼이 눌리고 360° 회전 | `colorfigures-claude-skill-isometric-drawing` | Claude Code·Codex·claude.ai 스킬 | 15~30분 |
| 구조·원리 **분해 도해**(힌지 단면, 엔진 분해도) | `claude-anatomy-isometric-diagram-skill` | Claude Code | 수 분~수 시간(부품 수에 비례) |
| 터미널에서 도는 글자(ASCII) 3D 애니 | `claude-code-christmas-tree-ascii-art` | Claude Code | 짧음 |
| **실제 동네 데이터**로 게임 맵 같은 클릭 지도 | `neighborhood-pixel-game-map` | Claude 채팅 → Claude Code | 데이터 준비에 비례 |

### 공통 출력 규칙 — 어느 프롬프트 끝에든 붙이는 블록

코드 그림이 실패하는 지점(빈 화면, 버벅임, 화면 잘림, 수정할 때마다 색이 바뀜)은 대부분 출력 규칙을 안 줘서 생긴다. 아래 블록을 프롬프트 맨 끝에 붙이고 `[대괄호]`만 바꾼다. 원문 프롬프트에 이미 같은 지시가 있으면 그 줄은 빼도 된다.

```
[출력 규칙]
- 결과는 HTML 파일 하나. 외부 이미지·폰트 파일 없이 전부 코드로 그려. 라이브러리가 꼭 필요하면 CDN 1개만, 버전 숫자를 고정해서.
- 화면 비율은 [가로:세로] 고정. 창 크기에 맞춰 비율 유지한 채 축소하고 남는 곳은 [여백 색]. devicePixelRatio 를 반영해 선이 흐리지 않게.
- 움직임은 requestAnimationFrame 루프 하나로, 경과 시간(초) 기준으로 계산해서 컴퓨터 속도와 상관없이 같은 빠르기로. 탭이 안 보이면 멈춰.
- 화면에 동시에 그리는 입자·오브젝트는 합쳐서 [최대 개수]개 이하.
- 색은 파일 맨 위에 팔레트 상수로 모아 이름과 한글 설명을 달고, 그 밖의 색은 쓰지 마.
- 다 만들면 스스로 점검해: 콘솔 오류 0개, 루프 끝과 처음이 끊김 없이 이어지는지, 폭 390px 화면에서도 안 잘리는지.
```

채운 예시: `[가로:세로]` → `16:9`, `[여백 색]` → `#0b0f1a`, `[최대 개수]` → `300`.

### 수정 요청할 때 쓰는 문장 (모든 코드 그림 공통)

| 하고 싶은 것 | 그대로 쓰는 한 줄 |
|---|---|
| 한 군데만 고치기 | `지금 버전에서 [고칠 부분]만 바꾸고 나머지 코드·색·타이밍은 그대로 둬.` |
| 망가지기 전으로 | `방금 수정은 취소하고 바로 전 버전으로 되돌린 다음, [원하는 변화]만 다시 해줘.` |
| 여러 개를 한 번에 | `아래 3가지를 한 번에 고쳐줘: 1) [..] 2) [..] 3) [..]. 고친 뒤 각각 어디를 바꿨는지 한 줄씩 알려줘.` |
| 응답이 중간에 끊김 | `이어서 써줘. 끊긴 함수의 처음부터 다시 쓰고, 이미 쓴 앞부분은 반복하지 마.` |
| 너무 무거움 | `파일 크기와 연산을 줄여줘: 이미지 데이터(base64) 대신 코드로 그리고, 화면 밖 요소는 그리지 마.` |

**저장·공유**: Claude 채팅이면 아티팩트의 코드를 복사하거나 내려받아 `장면이름.html` 로 저장한 뒤 브라우저로 연다. Claude Code 면 만든 파일 경로를 물어보고(`방금 만든 파일 경로와 여는 방법 알려줘`) 그대로 연다. 영상이 필요하면 화면 녹화(맥 Cmd+Shift+5)가 가장 빠르다.

### 방법 A·B 중 고르기

| 상황 | 추천 방법 |
|---|---|
| 지브리풍 로봇이 등장하는 단일 명장면 하나만, 영어 프롬프트 그대로 복사해서 바로 결과를 보고 싶을 때 | 방법 A: 초장문 프롬프트 복사 |
| 여러 장소·랜드마크·인물을 조합한 장면, 낮밤 전환이나 마우스 인터랙션까지 필요할 때 | 방법 B: Claude Code 스킬 설치 |

### 방법 A: 지브리풍 로봇 HTML 프롬프트

1. 아래 **영어 원문 프롬프트**를 한 글자도 바꾸지 말고 통째로 복사합니다. (한국어 번역은 이해를 돕기 위한 것으로, 실제로 Claude에 넣을 때는 영어 원문을 쓰세요.)
2. Claude(가능하면 Opus 계열)의 대화창에 그대로 붙여넣습니다.
3. Claude가 돌려주는 결과물은 단일 HTML 파일입니다. 이 파일을 로컬에 저장하고 브라우저로 직접 엽니다.
4. 프롬프트 맨 끝에 있는 지시대로, Claude는 완성 전에 "아무 프레임이나 골라 정지 화면으로 확인하고, 2D 애니처럼 안 보이면 계속 고치라"는 요구를 받습니다. 한 번에 만족스럽지 않으면 "지금 프레임이 3D처럼 보인다, 더 다듬어 달라" 같은 식으로 이어서 요청하세요.
5. (옵션) 직접 돌려보지 않고 결과만 먼저 확인하고 싶다면, 제작자가 공개한 깃허브 저장소에서 완성본을 열어볼 수 있습니다. README는 바로 읽히지만 index.html은 약 48MB라 깃허브 화면에 내용이 보이지 않으므로, 실제로 재생해보려면 파일을 다운로드해 로컬에서 열어야 합니다. 와이파이 환경을 권장합니다.

**영어 원문 프롬프트 (그대로 복사해서 사용)**

```
Create a 2D anime scene for the web. It must look completely like real Japanese anime, as if it were taken directly from a finished theatrical anime film. This is traditional-looking, hand-drawn 2D anime, not a 3D animation, a moving illustration, or a stylized web graphic.
Deliver the final result as a single, self-contained HTML file. Use any tools, libraries, references, guides, literally anything etc.
Use Studio Ghibli films as the art style reference for the design, line work, painted backgrounds, color, and atmosphere. Create an original giant robot as the main character. No people appear in the scene. Use any tools or techniques you want, including 3D, as long as the final result looks 100% like hand-drawn 2D anime.
SCENE
At sunrise, mist hangs over an abandoned forest. A giant robot has knelt here for so long that moss, wildflowers, and old trees have grown over its body. A small bird lands on its shoulder as the first ray of sunlight reaches its weathered face. Deep inside its chest, a faint light flickers on. The ground trembles and birds burst from the treetops. With a deep, creaking groan, the robot slowly rises as soil, vines, and leaves pour from its armor. It lifts its head toward a gap in the canopy. The engines ignite, sending a great ring of wind across the forest. The robot tears into the golden sky, leaving a curving trail of light and mist as leaves spiral down through the sunbeams.
ANIME QUALITY STANDARD
Every frame must look as if it was drawn by professional anime animators and painted by master background artists for a finished theatrical film.
Robot: A hand-drawn anime mecha that feels heavy, ancient, and full of personality, with cel-colored forms, chipped paint, rust, moss, and believable weathering. Keep it on-model from every angle, and let its posture and glowing eyes express emotion.
Line art: Confident, delicate, hand-inked anime line work with subtle variation in thickness and pressure.
Coloring: Traditional anime cel coloring with clean color areas, simple hard-edged shadows, and a soft, natural palette.
Backgrounds: Richly detailed, hand-painted anime backgrounds in a gouache style, with visible brushwork, natural color variation, layered foliage, and real depth.
Lighting: Golden sunrise light, colorful shadows, glowing mist, and soft atmosphere that unite the robot and background.
Animation: Authentic hand-drawn anime timing with real weight, strong key poses, natural holds, and overlapping movement in vines, grass, leaves, birds, and falling debris. The robot should rise slowly and feel massive, then launch with explosive power.
Direction: Cinematic anime shots, beautiful composition, thoughtful staging, and pacing that starts quietly, builds tension, and ends in a soaring climax.
IT MUST NOT LOOK LIKE
- 3D: No plastic materials, CGI shading, visible polygons, game-engine lighting, or computer-perfect perspective.
- SVG or vector art: No simple geometric shapes, perfect curves, uniform outlines, flat corporate illustration, or basic gradients.
- Web animation: No sliding layers, constant bobbing, floating parts, smooth software easing, or puppet-like joint rotation.
You are free to change any part of the prompt, if it would result, in better results.
- AI art: No warped shapes, melted details, flickering, or changing robot designs.
- Non-anime art: No Western cartoon designs, realistic rendering, soft painterly shading on the robot, or generic digital illustration.
- Amateur work: No stiff poses, empty backgrounds, repeated trees, muddy colors, clip art, placeholders, or unfinished details.
The result should feel awe-inspiring, nostalgic, and full of wonder, like the moment an old forgotten dream comes back to life. Before finishing, inspect random frames as still images. If any frame does not look completely like real 2D anime, keep improving it. Do not stop until every frame could pass as a still from a theatrical anime film.
```

**한국어 번역 (이해용 — 실제 입력은 위 영어 원문)**

```
웹용 2D 애니메이션 장면을 만들어. 완성된 극장판 일본 애니메이션에서 그대로 가져온 것처럼 보여야 해. 3D 애니메이션이나 움직이는 일러스트, 웹 그래픽이 아니라 손으로 그린 전통 2D 애니메이션이야. 결과물은 다른 파일 없이 혼자 열리는 HTML 파일 하나로 줘. 도구·라이브러리·참고 자료 등 무엇이든 써도 돼. 디자인·선·배경·색·분위기는 스튜디오 지브리 영화를 화풍 참고로 삼아. 주인공은 새로 만든 거대 로봇이고, 사람은 나오지 않아. 3D를 포함해 어떤 기법을 써도 되지만, 결과는 100% 손그림 2D 애니처럼 보여야 해.
[장면] 해 뜰 무렵, 버려진 숲에 안개가 깔려 있어. 거대 로봇이 너무 오래 무릎을 꿇고 있어서 몸 위로 이끼와 들꽃, 오래된 나무가 자랐어. 첫 햇살이 낡은 얼굴에 닿을 때 작은 새가 어깨에 내려앉아. 가슴 깊은 곳에서 희미한 빛이 깜박이며 켜져. 땅이 흔들리고 새들이 나무 위에서 한꺼번에 날아올라. 로봇은 낮고 삐걱이는 소리를 내며 천천히 일어서고, 몸에서 흙과 덩굴, 나뭇잎이 쏟아져. 숲 지붕 사이 틈을 향해 고개를 들어. 엔진이 켜지며 숲 전체로 거대한 바람의 고리가 퍼져. 로봇은 빛과 안개의 곡선을 남기며 금빛 하늘로 치솟고, 햇살 사이로 나뭇잎이 빙글빙글 떨어져.
[애니 품질 기준] 모든 프레임이 프로 애니메이터가 그리고 배경 장인이 칠한 극장판 장면처럼 보여야 해.
· 로봇: 무겁고 오래되고 개성 있는 손그림 메카. 셀 채색, 벗겨진 페인트, 녹, 이끼, 자연스러운 낡음. 어느 각도에서나 같은 디자인을 유지하고, 자세와 빛나는 눈으로 감정을 표현해.
· 선: 자신감 있고 섬세한 손그림 선, 굵기와 힘이 살짝씩 달라지게.
· 채색: 전통 애니 셀 채색, 깔끔한 색 면, 단순하고 또렷한 그림자, 부드럽고 자연스러운 색감.
· 배경: 과슈풍으로 손으로 칠한 풍부한 배경, 붓 자국과 자연스러운 색 변화, 겹겹의 수풀, 진짜 깊이감.
· 빛: 금빛 일출, 색이 있는 그림자, 빛나는 안개, 로봇과 배경을 하나로 묶는 부드러운 공기.
· 움직임: 무게가 느껴지는 손그림 애니 타이밍, 확실한 키포즈, 자연스러운 멈춤, 덩굴·풀·잎·새·떨어지는 파편의 겹치는 움직임. 천천히 무겁게 일어나다가 폭발적으로 날아올라.
· 연출: 영화 같은 애니 컷, 아름다운 구도, 조용히 시작해 긴장을 쌓고 하늘로 솟는 절정으로 끝나는 흐름.
[이렇게 보이면 안 돼]
· 3D: 플라스틱 질감, CG 음영, 보이는 폴리곤, 게임 엔진 조명, 컴퓨터처럼 완벽한 원근
· SVG·벡터: 단순 도형, 완벽한 곡선, 일정한 외곽선, 납작한 기업 일러스트, 기본 그라데이션
· 웹 애니메이션: 미끄러지는 레이어, 계속 둥실거림, 떠다니는 부품, 매끈한 소프트웨어식 가속, 인형 같은 관절 회전
(더 좋은 결과가 나온다면 프롬프트 어느 부분이든 바꿔도 돼.)
· AI 그림: 뒤틀린 형태, 녹아내린 디테일, 깜박임, 바뀌는 로봇 디자인
· 애니가 아닌 그림: 서양 카툰 디자인, 실사 렌더링, 로봇에 부드러운 회화풍 음영, 흔한 디지털 일러스트
· 아마추어 작업: 뻣뻣한 자세, 빈 배경, 반복되는 나무, 탁한 색, 클립아트, 자리표시, 덜 된 디테일
결과는 경이롭고 그립고 신비로워야 해. 오래 잊혔던 꿈이 다시 살아나는 순간처럼. 끝내기 전에 아무 프레임이나 골라 정지 화면으로 확인해. 진짜 2D 애니처럼 보이지 않는 프레임이 있으면 계속 고쳐. 모든 프레임이 극장판 애니의 한 장면으로 통할 때까지 멈추지 마.
```

'프롬프트를 바꿔도 된다'는 문장이 목록 중간에 끼어 있는 것은 제작자 원문 순서 그대로입니다.

**어디서 쓰나**: Claude 채팅(claude.ai·데스크톱 앱)에 붙여넣으면 아티팩트로 바로 재생된다. 마지막 문장("아무 프레임이나 정지 화면으로 확인")을 실제로 하게 하려면 **Claude Code** 가 낫다 — 브라우저를 띄워 프레임을 찍어 볼 수 있기 때문이다. Claude Code 에서는 프롬프트 뒤에 아래 한 줄을 덧붙인다.

```
Save it as [파일이름].html. To inspect frames, open it in headless Chrome, capture stills at [0s, 10s, 30s, 60s], look at them, and fix what does not look like 2D anime.
```

채운 예시: `[파일이름]` → `moss-robot`, `[0s, 10s, 30s, 60s]` 는 그대로.

**내 장면으로 바꾸는 템플릿** — 위 원문의 구조(SCENE → ANIME QUALITY STANDARD → IT MUST NOT LOOK LIKE)를 그대로 두고 장면만 갈아 끼운다. `ANIME QUALITY STANDARD` 와 `IT MUST NOT LOOK LIKE` 두 블록은 원문에서 **통째로 복사해 붙인다**(로봇 관련 줄만 주인공에 맞게 바꾼다).

```
Create a 2D anime scene for the web. It must look completely like real Japanese anime, as if it were taken directly from a finished theatrical anime film. This is traditional-looking, hand-drawn 2D anime, not a 3D animation, a moving illustration, or a stylized web graphic.
Deliver the final result as a single, self-contained HTML file.
Use [화풍 참고] as the art style reference for the design, line work, painted backgrounds, color, and atmosphere. Create an original [주인공] as the main character. [등장 제한, 예: No people appear in the scene.]
SCENE
[시간·장소·날씨 1문장]. [주인공의 처음 상태 1문장]. [작은 계기 1문장]. [긴장이 쌓이는 움직임 1~2문장]. [절정 장면 1~2문장]. [마지막 여운 1문장].
ANIME QUALITY STANDARD
(원문 블록 그대로 — Robot: 줄만 [주인공] 묘사로 교체)
IT MUST NOT LOOK LIKE
(원문 블록 그대로)
The result should feel [느낌 3단어]. Before finishing, inspect random frames as still images. If any frame does not look completely like real 2D anime, keep improving it.
```

채운 예시(활용 예시의 "거대 고래 · 심해"):

```
Use Studio Ghibli films as the art style reference ... Create an original giant whale as the main character. No people appear in the scene.
SCENE
At dusk, light filters down into a quiet deep-sea canyon. A giant whale has rested on the seabed so long that coral and sea anemones have grown over its back. A small glowing fish swims past its eye. The whale's eye slowly opens and sand billows up around its fins. It pushes off the seabed, shedding coral fragments and clouds of silt, and rises toward the faint light above. It breaks through the surface into the evening sky as spray scatters like stars.
```

**결과가 이상할 때**

| 증상 | 덧붙일 한 줄 |
|---|---|
| 3D·CG 처럼 매끈하다 | `Frames still look like CGI. Use flat cel colors with one hard-edged shadow tone, hand-inked outlines with varying width, and no smooth gradients on the character.` |
| 배경이 단색·그라데이션뿐이다 | `The background is empty. Paint layered foliage and terrain with visible brush texture in at least [4] depth layers.` |
| 컷마다 주인공 모양이 바뀐다 | `Draw the [주인공] with a single function used in every shot, so the design stays on-model. Only pose and camera change.` |
| 움직임이 둥실둥실 웹 애니 같다 | `Replace smooth easing with anime timing: strong key poses, holds, and fewer in-between frames (animate on twos).` |
| 파일이 너무 커서 안 열린다(원문 완성본은 약 48MB) | `Keep the file under [10]MB: draw everything procedurally instead of embedding images as base64.` |
| 길어서 응답이 끊긴다 | `Continue exactly where you stopped. Rewrite the unfinished function from its start; do not repeat earlier code.` |
| 빈 화면 | `The page is blank. Check the browser console errors and fix them. Do not rely on external CDNs.` |

### 방법 B: line-art-animation Claude Code 스킬

1. **스킬 설치** — 컴퓨터 전체에서 쓰려면 아래 경로에 클론합니다.
```
git clone https://github.com/JDhruv14/line-art-animation ~/.claude/skills/line-art-animation
```
프로젝트 폴더 하나에서만 쓰려면 아래 경로에 클론합니다.
```
git clone https://github.com/JDhruv14/line-art-animation .claude/skills/line-art-animation
```

2. **원본 예제 바로 확인하기** (선택) — 받은 폴더 안에서 아래 두 줄을 실행합니다. Node 22.18 이상이 필요합니다. 열린 화면에서 해와 달을 마우스로 끌면 시간이 바뀝니다.
```
npm install
npm run dev
```

3. **빈 프로젝트 폴더에서 Claude Code 실행** — 스킬이 설치된 빈 폴더에서 Claude Code를 열고 한 줄만 입력합니다. 실제로 사용한 프롬프트 원문입니다.
```
서울 풍경을 선 그림으로, 경복궁, 남산타워, 한강, 낮에서 밤으로
```
README에 나온 공식 예시 톤은 장소·인물·소품까지 구체적으로 적는 방식입니다.
```
새벽 빵집에서 쟁반을 든 제빵사, 오븐 김, 창가의 고양이
```
위 서울 요청처럼 장소 세 곳과 시간 흐름만 던져도 나머지는 스킬이 채웁니다.

4. **낮밤 길이 조절하기** (선택) — 생성된 화면 주소 뒤에 아래처럼 붙이면 하루 길이를 30초로 줄여서 빨리 확인할 수 있습니다.
```
?day=30
```

5. **내 도시로 바꾸는 템플릿** — 장소 세 곳 + 시간 흐름이 기본이고, 인물·소품을 더 적을수록 원하는 장면에 가까워진다.
```
[도시/동네] 풍경을 선 그림으로, [랜드마크1], [랜드마크2], [랜드마크3], [시간 흐름]. 사람: [인물 2~3종]. 소품: [움직이는 것 2~3개]
```
채운 예시:
```
부산 풍경을 선 그림으로, 광안대교, 해운대 해변, 감천문화마을, 낮에서 밤으로. 사람: 산책하는 노부부, 자전거 탄 학생. 소품: 갈매기, 파도, 켜지는 다리 조명
```
처음부터 전부 만들게 하기보다, 스킬 규칙대로 **한 구석이나 인물 하나를 먼저 보여 달라고 해서 승인한 뒤** 나머지를 채우게 하면 수정이 줄어든다.
```
먼저 [랜드마크1] 한 구석만 그려서 보여줘. 내가 괜찮다고 하면 나머지를 이어서 만들어.
```

6. **결과가 이상할 때** — 원문 실측에서 Claude 가 스스로 고친 세 군데가 대표 증상이다.

| 증상 | 덧붙일 한 줄 |
|---|---|
| 밤 조명이 티가 안 난다 | `밤 처마·창문 조명을 더 확실한 주황으로, 해 진 뒤에만 켜지게 해줘.` |
| 성곽·담장 선이 끊겨 보인다 | `[대상]의 끊어진 선을 이어진 선 하나로 다시 그려줘.` |
| 옷·치마가 기둥처럼 좁다 | `[인물]의 [옷]을 종 모양으로 넓히고 걸음에 따라 폭이 열리고 닫히게 해줘.` |
| 걸을 때 발이 미끄러진다 | `디딘 발은 걸음 속도만큼만 움직이게 해서 땅에서 미끄러지지 않게 해줘.` |
| 랜드마크가 엉뚱하게 생겼다 | `[랜드마크]는 [특징 2~3개, 예: 둥근 전망대·가는 기둥]이 보이게 다시 그려줘.` |
| 화면을 직접 확인 안 했다 | `헤드리스 크롬으로 정오·해질녘·자정 프레임을 찍어 확대해 보고, 이상한 곳을 고친 뒤 무엇을 고쳤는지 알려줘.` |
| 영상 파일이 필요하다 | `이 화면을 [30]초 mp4 로 녹화하는 스크립트를 만들어줘.` (ffmpeg·Chrome 필요) |

## 활용 예시

지브리 프롬프트 쪽에서는 이 구조(SCENE → ANIME QUALITY STANDARD → IT MUST NOT LOOK LIKE)를 그대로 유지한 채 캐릭터와 배경만 바꿔서("거대 로봇" → "거대 고래", "숲" → "심해") 다른 지브리풍 2D 장면을 생성할 수 있고, "IT MUST NOT LOOK LIKE" 네거티브 체크리스트 부분만 떼어서 다른 애니메이션/일러스트 프롬프트에 붙여 3D·벡터·AI 그림처럼 보이는 것을 막는 가드레일로 재사용할 수 있습니다. 완성본 HTML 파일의 코드를 열어 Claude가 실제로 어떤 방식(Canvas, SVG, WebGL 등)으로 2D 애니메이션 느낌을 구현했는지 분석해 다른 웹 애니메이션 작업에 참고할 수도 있습니다.

line-art-animation 쪽의 **서울 버전 실측 결과** — 빈 프로젝트 폴더에서 3번 단계의 한 줄을 그대로 쳤을 때, 시작과 끝 기록으로 잰 소요 시간은 1,816초(약 30분 16초)였습니다. 생성된 코드는 파일 7개, 총 1,495줄이었고 광화문 담장과 해태상, 한강 아치교와 유람선, 한복 입은 여인과 수문군까지 전부 새로 그려졌습니다. Claude Code는 저장소에 들어 있던 일본 마을 예제 코드를 먼저 읽고 공용 lib 폴더를 재사용했습니다.

| 구분 | 원본 일본 마을 예제 | 서울로 새로 시킨 결과 |
|---|---|---|
| 코드 줄 수 | 1,690줄 (파일 7개) | 1,495줄 (파일 7개) |
| 걸린 시간 | 설치 후 npm run dev로 바로 | 1,816초 (약 30분) |
| 등장 인물 | 마을 사람, 고양이, 뱃사공 | 한복 여인, 선비, 수문군, 방패연 날리는 아이 |
| 낮밤 | 해와 달을 끌어 시간 조절 | 같은 방식으로 동작 |

작업 순서는 스킬을 불러와 구조를 읽고 → Vite+TypeScript 프로젝트 세팅 → 하늘·산·남산타워, 광화문·담장, 한강·다리·유람선, 사람들을 모듈별로 짜서 main.ts에서 합치기 → 타입 검사 통과 → 헤드리스 크롬으로 프레임을 찍어 확대 검증, 순서였습니다. 이는 SKILL.md에 적힌 검증 순서와 동일합니다.

작업 중 혼자 화면을 열어 본 횟수는 실행 기록으로 12번이었고, 그중 세 군데를 직접 고쳤습니다. 밤 처마 조명을 더 확실한 주황으로 바꾸고, 남산 성곽에서 끊어져 보이던 선을 이어진 선으로 고치고, 기둥처럼 좁았던 한복 치마를 종 모양으로 넓혔습니다. 최종 보고에는 타입 검사와 빌드를 통과했고 하루 한 바퀴를 돌려도 오류가 없었다고 적혀 있었습니다.

**SKILL.md에 명시된 동작 규칙** — 걸음이 자연스러운 이유는, 디딘 발이 걸음 속도만큼만 움직여서 땅에서 미끄러지지 않고, 옷은 다리를 먼저 풀어 놓고 그 위에 입히기 때문에 치마폭이 걸음을 따라 열리고 닫히기 때문입니다. 낮밤은 하루를 0에서 1 사이 숫자 하나로 표현합니다. 0이 자정, 0.5가 정오, 0.75가 해질녘이고, 이 값 하나로 하늘 색·종이 색·불빛이 동시에 바뀝니다. 남산타워도 해가 지면 조명이 켜지는 식으로 같은 규칙이 적용됩니다.

## 💡 아이디어

- 블로그·소개 페이지 상단에 움직이는 선그림 일러스트로 넣기 (영상 대신 웹 임베드)
- 지역 소개 콘텐츠용으로 도시별 랜드마크 조합을 바꿔가며 여러 장면 생성
- 스킬 규칙상 처음에 인물 한 명이나 한 구석만 보여주고 승인받은 뒤 나머지를 만들게 되어 있으므로, 결과를 다듬고 싶을 땐 한 번에 다 시키지 말고 단계를 나눠 요청하는 편이 결과물 품질에 유리

## 주의사항

- 모델에 따라 결과 품질 차이가 매우 큽니다. 지브리 프롬프트 제작자는 같은 프롬프트를 Opus 5.5에 넣으면 품질이 떨어지고, Fable 5.1에서는 더 나쁘다고 밝혔는데, 둘 다 공식 벤치마크가 아니라 제작자 개인 테스트 결과입니다. 'Fable 5.1'은 2026년 11월 2일 기준 앤트로픽의 공식 발표 모델명이 아니므로 그대로 믿지 말고 참고만 하세요.
- 지브리 완성본 index.html은 약 48MB로 용량이 큽니다. 모바일 데이터보다 와이파이에서 열어보는 것을 권장하며, 깃허브 저장소에서는 용량 때문에 미리보기 화면에 내용이 표시되지 않으니 실제로 재생해보려면 파일을 받아 로컬 브라우저에서 직접 열어야 합니다.
- line-art-animation은 1회 실행 기록 기준이라 30분이 항상 보장되지는 않고, 같은 요청을 다시 해도 다른 그림이 나올 수 있습니다.
- line-art-animation 결과물은 영상이 아니라 브라우저에서 도는 웹 화면(Vite 구조)이며, 영상으로 뽑으려면 따로 요청해야 하고 ffmpeg와 Chrome이 필요합니다.
- line-art-animation은 확대해 보면 사람 얼굴이 없고 선이 단순한 편이라 사실적인 그림을 기대하면 맞지 않고, 영상 편집 툴에서 컷을 하나하나 다듬는 작업에는 코드 기반 특성상 맞지 않습니다.

## 출처

- [https://aitrend-library.pages.dev/g/moss-keeper/?mcp_token=eyJwaWQiOjMyMjA1NzAsInNpZCI6NTA4NDg1Njk0LCJheCI6ImZlNzYxZDBhYmZlZjczNDhiNDQyYTlkNWYzNjZlZjdjIiwidHMiOjE3OTM2NzgzNjgsImV4cCI6MTc5NjA5NzU2OH0.ZDE1XOsPNwfA8-hgAOwWvd-B2kDJWQEgbzlmCmHEtKQ&fbclid=PAVERFWAVWO3NleHRuA2FlbQIxMABwZG9mAmZkaWQWURja_RsodvQPWTqRnHKnz5yvE_bTz3NydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp0TzdSrVqZITmLMOttkNqjiPneDbcF5nrcs1oFHBGVtvRXiGGBt2fCvjhmZ-_aem_ox-ac1U-wBbhnTVx9PNfpw](https://aitrend-library.pages.dev/g/moss-keeper/?mcp_token=eyJwaWQiOjMyMjA1NzAsInNpZCI6NTA4NDg1Njk0LCJheCI6ImZlNzYxZDBhYmZlZjczNDhiNDQyYTlkNWYzNjZlZjdjIiwidHMiOjE3OTM2NzgzNjgsImV4cCI6MTc5NjA5NzU2OH0.ZDE1XOsPNwfA8-hgAOwWvd-B2kDJWQEgbzlmCmHEtKQ&fbclid=PAVERFWAVWO3NleHRuA2FlbQIxMABwZG9mAmZkaWQWURja_RsodvQPWTqRnHKnz5yvE_bTz3NydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp0TzdSrVqZITmLMOttkNqjiPneDbcF5nrcs1oFHBGVtvRXiGGBt2fCvjhmZ-_aem_ox-ac1U-wBbhnTVx9PNfpw)
- [https://m.blog.naver.com/PostView.naver?blogId=mr_choo&logNo=224473857451&proxyReferer=https%3A%2F%2Finstagram.com%2F&trackingCode=external&fbclid=PAVERFWAViVsNleHRuA2FlbQIxMABwZG9mAmZkaWQWUSE_8YZGd1tqoQNpEG490uzxCpso63NydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp020_m7VavA2C7nj31x20znuAJmB4XT0rYIg6GrS-Lcw6YGIKowwzd0flG_P_aem_tIb276CkDr9gx_0BI_aE8w](https://m.blog.naver.com/PostView.naver?blogId=mr_choo&logNo=224473857451&proxyReferer=https%3A%2F%2Finstagram.com%2F&trackingCode=external&fbclid=PAVERFWAViVsNleHRuA2FlbQIxMABwZG9mAmZkaWQWUSE_8YZGd1tqoQNpEG490uzxCpso63NydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp020_m7VavA2C7nj31x20znuAJmB4XT0rYIg6GrS-Lcw6YGIKowwzd0flG_P_aem_tIb276CkDr9gx_0BI_aE8w)

### 합쳐진 원본 문서

이 문서는 아래 2개 문서를 하나로 합쳐 새로 정리한 것입니다.

| 원본 문서 | 원래 슬러그 | 원본 출처 |
|---|---|---|
| 지브리풍 로봇 애니 코드생성 | `ghibli-mecha-anime-html-prompt` | [aitrend-library.pages.dev](https://aitrend-library.pages.dev/g/moss-keeper/?mcp_token=eyJwaWQiOjMyMjA1NzAsInNpZCI6NTA4NDg1Njk0LCJheCI6ImZlNzYxZDBhYmZlZjczNDhiNDQyYTlkNWYzNjZlZjdjIiwidHMiOjE3OTM2NzgzNjgsImV4cCI6MTc5NjA5NzU2OH0.ZDE1XOsPNwfA8-hgAOwWvd-B2kDJWQEgbzlmCmHEtKQ&fbclid=PAVERFWAVWO3NleHRuA2FlbQIxMABwZG9mAmZkaWQWURja_RsodvQPWTqRnHKnz5yvE_bTz3NydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp0TzdSrVqZITmLMOttkNqjiPneDbcF5nrcs1oFHBGVtvRXiGGBt2fCvjhmZ-_aem_ox-ac1U-wBbhnTVx9PNfpw) |
| 선그림 애니메이션 한줄로 생성 | `line-art-animation-claude-skill` | [m.blog.naver.com](https://m.blog.naver.com/PostView.naver?blogId=mr_choo&logNo=224473857451&proxyReferer=https%3A%2F%2Finstagram.com%2F&trackingCode=external&fbclid=PAVERFWAViVsNleHRuA2FlbQIxMABwZG9mAmZkaWQWUSE_8YZGd1tqoQNpEG490uzxCpso63NydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp020_m7VavA2C7nj31x20znuAJmB4XT0rYIg6GrS-Lcw6YGIKowwzd0flG_P_aem_tIb276CkDr9gx_0BI_aE8w) |
