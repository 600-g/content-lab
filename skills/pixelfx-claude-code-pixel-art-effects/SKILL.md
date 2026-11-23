---
name: pixelfx-claude-code-pixel-art-effects
description: 불·폭발·얼음·번개·타격 같은 게임용 픽셀아트 이펙트 244개를 전부 코드(JS)로 담은 무료 오픈소스 Claude Code 스킬 pixelfx 사용법. 기존 이펙트를 팔레트·방향만 바꿔 쓰거나, 한 줄 요청·캐릭터 설정으로 새 이펙트를 만들게 하면 클로드가 "렌더 → 직접 보기 → 고치기"를 반복해 투명 스프라이트 시트(PNG+JSON)·GIF·mp4·웹 게임 코드로 뽑아준다. 증상별 고치는 법 표 포함.
origin: content-lab
created: 2026-11-01
refreshed: 2026-11-23
grade: S
difficulty: 중급
category: 디자인
ai_tools: ["Claude", "Claude Code", "GPT"]
sources:
  - https://www.instagram.com/reel/DfLoiYwNse6/?vrfl=Zmo5cTN5c2FwejFn
  - https://m.blog.naver.com/PostView.naver?blogId=mr_choo&logNo=224460938307&proxyReferer=https%3A%2F%2Finstagram.com%2F&trackingCode=external&fbclid=PAVERFWAVT6ZxleHRuA2FlbQIxMABwZG9mAmZkaWQWURbG1OdcfHltQAbf3X9q9ADUJNjVKXNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp1Rn-KOB8NgLKS8FIgWrbbCKJieH_Fsk0iGKOaje5uSRpCgN3V3n6_w21v2F_aem_vplGpDrZN4_JqyK1fEb65Q
  - https://github.com/patch-gg/pixelfx
  - https://www.spritefusion.com/blog/how-to-make-good-pixel-art-effects-with-claude
originals:
  - pixelfx-claude-code-pixel-art-effects | 픽셀 이펙트 코드로 자동생성 | https://www.instagram.com/reel/DfLoiYwNse6/?vrfl=Zmo5cTN5c2FwejFn
  - pixelfx-claude-skill-pixel-art-effects | 코드로 픽셀 이펙트 만들기 | https://m.blog.naver.com/PostView.naver?blogId=mr_choo&logNo=224460938307&proxyReferer=https%3A%2F%2Finstagram.com%2F&trackingCode=external&fbclid=PAVERFWAVT6ZxleHRuA2FlbQIxMABwZG9mAmZkaWQWURbG1OdcfHltQAbf3X9q9ADUJNjVKXNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp1Rn-KOB8NgLKS8FIgWrbbCKJieH_Fsk0iGKOaje5uSRpCgN3V3n6_w21v2F_aem_vplGpDrZN4_JqyK1fEb65Q
---

# 픽셀이펙트 코드로 만들기

💡 게임용 픽셀 이펙트 244개를 코드로 가진 pixelfx 스킬을 Claude Code에 깔고, "있는 이펙트 먼저 찾기 → 팔레트로 색 바꾸기 → 없으면 초안 렌더·눈으로 보고 고치기 3회 이상 → check 통과 → 스프라이트 시트로 내보내기" 순서로 쓰면 재작업 없이 게임에 바로 들어가는 이펙트가 나옵니다.

## 이게 뭔가요?

pixelfx는 불, 폭발, 물, 번개, 마법, 날씨 같은 게임용 픽셀아트 이펙트 244개를 21개 분류로 모아둔 무료 오픈소스 Claude Code 스킬입니다. 2026년 10월 30일 깃허브에 공개된 지 이틀 만에 별 1,430개를 받았고, 라이선스는 MIT라 상업적 사용도 무료입니다.

가장 특이한 점은 이미지 파일이 한 장도 없다는 것입니다. 이펙트 폴더를 열어보면 png나 gif는 없고 전부 자바스크립트 파일이며, 모닥불 이펙트 하나가 코드 187줄로 짜여 있습니다. 즉 그림을 손으로 찍어 그리는 Piskel·Lospec 같은 도트 툴과는 성격이 다르고, 이미 완성된 움직이는 효과를 코드로 생성·조작하는 도구입니다.

설치 전에 깃허브 저장소(github.com/patch-gg/pixelfx) 첫 화면의 "open the gallery" 링크로 들어가면 244개 이펙트를 patch-gg.github.io/pixelfx/ 에서 바로 재생해볼 수 있습니다. 이펙트를 누르면 재생 속도, 배경, 색 팔레트를 바꿔볼 수 있고 좌우 반전도 가능합니다. 게임 엔진용이면 스프라이트 시트 버튼으로 프레임을 모은 이미지를 받고, 웹 게임이라면 오른쪽 코드를 그대로 복사하면 됩니다.

이 라이브러리가 알려진 계기는 @yeonse98 이 올린 인스타그램 릴스였습니다. "픽셀 하나도 직접 그리지 않고" 게임 캐릭터의 스킬 이펙트(얼음 화살, 빙결, 빙하 가시, 절대영도, 화상, 폭염 관통, 불꽃 3연 찌르기 등)를 전부 AI로 뽑아내는 과정을 보여줬고, 핵심이 바로 pixelfx였습니다. 관련 아티클로 spritefusion.com의 "How to make good pixel art effects with Claude"도 있습니다.

작업 흐름은 "GPT가 캐릭터 설정(직업·일반공격·스킬·필살기)을 짜서 Claude에 붙여넣기 → Claude가 pixelfx 코드로 이펙트 구현 → 초안 렌더 → 눈으로 확인 → 수정, 최소 3회 반복" 구조입니다. GPT로 캐릭터 설정을 짜고 Claude Code로 실제 이펙트를 생산하는 2단 조합입니다.

방법의 뿌리는 Sprite Fusion의 Hugo Duprez가 정리한 세 원칙입니다 — **코드는 찰흙(code is clay)**: 느슨하게 설명하고 초안을 5~10개 뽑아 `/records` 폴더에 짧은 영상으로 렌더해 비교한 뒤 하나를 골라 다듬는다, **눈을 믿어라(trust your eyes)**: 품질 기준은 사람이 정한다, **레퍼런스를 먹여라(feed your references)**: 좋은 이펙트 예시를 참고로 준다. 한 번에 뽑는 프롬프트(one-shot)는 그저 그런 이펙트를 만들고, 렌더해서 보고 고친 초안이 좋은 이펙트를 만든다는 것이 pixelfx 스킬의 전제입니다.

💰 유료 필요: 없음 (완전 무료, MIT 라이선스). Claude Code 사용료(또는 무료 플랜 한도) 외 별도 비용이 들지 않고, 캐릭터 설정을 짜는 GPT 단계도 무료 버전으로 충분합니다.
✅ 사용 도구: Claude Code(플러그인 설치 필요), GPT(캐릭터 설정 생성용), 렌더는 Node.js로 동작하며 Node 18 이상 필요(Node 25에서도 정상 작동 확인됨). GIF·mp4 미리보기를 만들 때만 ffmpeg가 있으면 됩니다(공식 스킬 문서 기준 선택 사항).

## 따라하기

### 먼저: 게임용 도트, 어떤 방법을 언제 쓰나

같은 "게임용 도트·스프라이트 잘 뽑기"라도 만들 것에 따라 맞는 스킬이 다릅니다.

| 만들 것 | 맞는 방법 | 스킬(슬러그) |
|---|---|---|
| 불·폭발·얼음·번개·베기·타격·회복·날씨·UI 반짝임 같은 **움직이는 이펙트** | 코드 이펙트 라이브러리 + 렌더-보고-고치기 루프 | **이 문서** `pixelfx-claude-code-pixel-art-effects` |
| 이미 있는 **캐릭터 그림 1장**으로 대기·걷기·공격 프레임과 아틀라스 | AI 생성 파이프라인 sprite-gen | `sprite-gen-2d-sprite-atlas` (방법 A) |
| 그림 없이 **말로 설명해서** 캐릭터·아이템·타일·장면 도트 | 코드로 그리는 DSL claude-pxl | `sprite-gen-2d-sprite-atlas` (방법 B) |
| ChatGPT·Midjourney 같은 **이미지 AI로** 뽑되 팔레트·격자·외곽선을 매번 똑같이 | 고정 프롬프트 블록 + 파이썬 후처리 + 수치 검사 | `ai-pixel-art-no-retry-formula` |

캐릭터 몸은 sprite-gen·claude-pxl·이미지 AI 중 하나로 만들고, 그 캐릭터가 쓰는 스킬 이펙트는 pixelfx로 만드는 조합이 가장 흔합니다.

### 설치 — 세 가지 중 고르기

설치 방법이 세 가지이므로 상황에 맞게 고릅니다.

| 상황 | 방법 |
|---|---|
| 가장 빠르게 설치하고 바로 써보고 싶다 | 방법 A. 플러그인 마켓플레이스 |
| 플러그인 없이 직접 받아서 넣고 싶다 | 방법 B. 깃허브 수동 다운로드 |
| 게임 저장소에 영구 상주시키고 엔진 파이프라인까지 한 번에 세팅하고 싶다 | 방법 C. 세팅 프롬프트 한 번에 지시 |

### 방법 A. 클로드 코드 플러그인으로 설치 (가장 간단)

```
/plugin marketplace add patch-gg/pixelfx
/plugin install pixelfx@pixelfx
```

### 방법 B. 깃허브에서 직접 다운로드

깃허브 저장소(patch-gg/pixelfx)에서 전체를 내려받은 뒤, `skills` 폴더 안의 스킬 폴더를 내 컴퓨터의 `.claude/skills` 폴더에 복사합니다. 렌더는 Node로 동작하므로 Node 18 이상이 설치되어 있어야 합니다.

공식 README 기준으로는 `skills/pixelfx` 폴더를 `~/.claude/skills/` 에 복사하면 됩니다. 이펙트를 렌더하려면 pixelfx 저장소 사본(`tools/render.mjs` 가 있는 폴더)이 필요하며, 별도 설치 단계 없이 Node만으로 돌아갑니다.

```bash
git clone https://github.com/patch-gg/pixelfx
cd pixelfx
node tools/render.mjs fire/torch   # records/fire/torch/contact.png 가 생기면 정상
```

브라우저 게임 코드에서 라이브러리로 쓰려면 공식 README에 안내된 대로 `npm i github:patch-gg/pixelfx` 로 받거나 `src/core` 와 필요한 이펙트 파일만 복사합니다.

### 방법 C. 세팅 프롬프트로 한 번에 지시 (게임 저장소 상주 + 엔진 파이프라인까지)

게임 저장소에 스킬을 영구로 상주시키고, 렌더→스프라이트 시트→엔진 임포트 파이프라인까지 한 번에 만들고 싶다면 아래 프롬프트를 Claude Code에 그대로 붙여넣습니다. 수정 없이 원문 그대로입니다.

```
pixelfx를 Claude가 전부 활용할 수 있게 세팅해 줘.
- 참고: https://github.com/patch-gg/pixelfx , https://patch-gg.github.io/pixelfx/ , https://www.spritefusion.com/blog/how-to-make-good-pixel-art-effects-with-claude
1. Claude Code에 플러그인 설치: /plugin marketplace add patch-gg/pixelfx → /plugin install pixelfx@pixelfx (내가 직접 입력해야 하면 알려 줘)
2. 내 게임 저장소의 .claude/skills/pixelfx 에 스킬을 넣어서, 클라우드 작업에서도 항상 쓰이게 해 줘.
3. pixelfx는 고정 버전으로 받고, 렌더 → 스프라이트 시트(PNG+JSON) → 내 엔진(예: Unity)으로 가져오는 스크립트·메뉴까지 만들어 줘.
4. MIT 크레딧은 서드파티 고지에 넣고, Patch Pixel 폰트는 쓰지 마.
5. 끝나면 이펙트 하나를 실제로 뽑아서 게임 안에서 돌아가는지 확인해 줘.
```

Claude가 `/plugin marketplace add patch-gg/pixelfx` → `/plugin install pixelfx@pixelfx`를 실행하거나, 직접 입력이 필요하면 안내합니다. 이어서 pixelfx를 특정 버전으로 고정 설치하고 "렌더 → 스프라이트 시트(PNG+JSON) 출력 → 게임 엔진(예: Unity) 임포트"까지 이어지는 스크립트·메뉴를 Claude가 작성하며, MIT 라이선스 크레딧은 서드파티 고지 문서에 넣고 Patch Pixel 폰트는 쓰지 않도록 명시합니다.

Unity 대신 다른 엔진이면 4번째 줄 앞의 `(예: Unity)` 만 `(예: Godot)` 처럼 바꿉니다.

### 설치 후 사용법 — 공식 README의 요청 예시

플러그인을 깔았으면 원하는 것을 말로 시키면 됩니다. 공식 README가 드는 예시 그대로입니다.

```
- "Add a frost nova to my mage's ultimate."
- "Make five takes on a coin pickup sparkle and show me the best two."
- "Export the fire and explosions categories as sprite sheets for Godot."
- "This hit effect feels floaty. Make it punchier."
- "Give this spell a wind-up and make the enemy react to it."
```

뜻: 마법사 필살기에 프로스트 노바 넣기 / 코인 줍기 반짝임 5가지 버전 만들고 좋은 2개 보여주기 / 불·폭발 분류를 Godot용 시트로 내보내기 / 타격 이펙트가 둥둥 떠 보이니 더 묵직하게 / 주문에 준비 동작을 넣고 적이 반응하게.

### 설치 후 사용법 — 결과가 잘 나오는 요청 템플릿 (Claude Code에 복붙)

어디서: pixelfx 플러그인을 깐 Claude Code (또는 pixelfx 저장소 폴더에서 연 Claude Code).
입력 조건: 이펙트 이름·움직임·색·길이를 한 줄로 적을 수 있으면 됩니다. 색은 어두운색→밝은색 순서의 헥스 목록이면 가장 정확합니다.

```
pixelfx 스킬로 [이펙트 이름] 이펙트를 만들어 줘.
- 한 줄 연출: [무엇이, 어디서 시작해, 어떻게 움직이고, 어떻게 사라지는지]
- 색: [팔레트 — 어두운→밝은 순 헥스 5~6개, 또는 PAL 이름(fire·ice·holy·poison·shadow 등)]
- 길이·반복: [한 번 터지고 끝(one-shot) / 끊김 없이 반복(loop)], 약 [초]초
- 캐릭터: [필요 없음 / 기본 더미가 시전 / 내 캐릭터가 시전 — 준비 동작·타격 멈춤·회복 포함]
- 먼저 tools/list.mjs 로 비슷한 기존 이펙트를 찾아 렌더해 보고, 옵션(palette·seed·flip·angle·light)만으로 되면 그걸 써.
- 새로 만들어야 하면 서로 확실히 다른 초안 3개를 만들어 contact.png 를 전부 보고 하나를 골라.
- 고른 것은 렌더 → contact.png 직접 보기 → 가장 나쁜 점 하나 고치기를 최소 3회 반복해.
- 마지막에 tools/check.mjs 를 경고 없이 통과시키고, [엔진: Godot/Unity/Phaser/캔버스]용으로 --sheet 시트(PNG+JSON)와 --gif 미리보기를 뽑아 줘.
```

채운 예시:

```
pixelfx 스킬로 독안개 장판 이펙트를 만들어 줘.
- 한 줄 연출: 발밑에서 녹색 독안개가 낮게 퍼져 나가고, 거품이 몇 개 올라와 터지고, 가장자리부터 흩어지며 사라진다
- 색: ["#0b1a10","#1f3d1c","#3f6b2a","#7fb33a","#c8f060"]
- 길이·반복: 끊김 없이 반복(loop), 약 2초
- 캐릭터: 필요 없음
- 먼저 tools/list.mjs 로 비슷한 기존 이펙트를 찾아 렌더해 보고, 옵션(palette·seed·flip·angle·light)만으로 되면 그걸 써.
- 새로 만들어야 하면 서로 확실히 다른 초안 3개를 만들어 contact.png 를 전부 보고 하나를 골라.
- 고른 것은 렌더 → contact.png 직접 보기 → 가장 나쁜 점 하나 고치기를 최소 3회 반복해.
- 마지막에 tools/check.mjs 를 경고 없이 통과시키고, Godot용으로 --sheet 시트(PNG+JSON)와 --gif 미리보기를 뽑아 줘.
```

### 설치 후 사용법 — 캐릭터 설정으로 요청하기

GPT(또는 Claude)로 짠 캐릭터 설정을 복사해 붙여넣습니다. 예시 형식:

```
노르빈 - 서리의 대마법사
직업: 빙결 마도사
일반 공격: 얼음 화살
스킬: 빙하 가시
필살기: 절대영도
```

같은 형식을 비워 둔 템플릿입니다. GPT에서 캐릭터 설정을 짜게 할 때도 이 칸을 채워 달라고 하면 Claude Code에 그대로 넘기기 좋습니다.

```
[캐릭터 이름] - [별칭]
직업: [직업·속성]
일반 공격: [기술 이름 — 한 줄 연출]
스킬: [기술 이름 — 한 줄 연출]
필살기: [기술 이름 — 한 줄 연출]
위 기술마다 pixelfx 이펙트를 하나씩 만들어 줘. 기술마다 준비 동작 → 발사 → 타격 순간 멈춤 → 회복이 보이게 act 를 넣고, 각각 렌더-보기-고치기를 3회 이상 반복한 뒤 시트로 내보내 줘.
```

### 설치 후 사용법 — 한 줄 요청으로 즉석 생성하기

빈 폴더에 스킬만 넣은 상태에서 한 줄로 요청해도 됩니다.

```
라면 냄비가 보글보글 끓다가 거품이 넘치는 이펙트를 만들고, 렌더해서 직접 보고 다듬은 뒤 mp4까지 뽑아줘.
```

클로드는 초안을 그린 뒤 프레임 시트를 직접 렌더해서 보고, 어색한 곳을 찾아 고치는 과정을 스스로 반복합니다(캐릭터 설정 방식이든 한 줄 요청 방식이든 최소 3회 반복). 실측에서는 6번 반복, 7분 4초, 최종 코드 310줄, 스킬 내장 품질 검사 통과, API 비용 약 2.3달러가 나왔습니다. 이 "렌더-확인-수정" 루프 자체도 Claude Code 스킬로 등록해 두면 다음 캐릭터부터는 자동 반복됩니다.

### 직접 돌리는 명령 모음 (공식 README·스킬 문서)

Claude에게 맡기지 않고 직접 돌리거나, Claude가 무엇을 하는지 확인할 때 쓰는 명령입니다.

```bash
node tools/list.mjs frost                 # 이름·태그·설명으로 기존 이펙트 찾기
node tools/new.mjs arcane/my-spell        # 동작하는 시작 파일 만들기 (반복형이면 --loop)
node tools/render.mjs arcane/my-spell     # records/arcane/my-spell/contact.png 생성 → 이걸 눈으로 본다
node tools/check.mjs arcane/my-spell      # 캔버스 밖 그리기·이음새·시드 없는 랜덤·느린 프레임 검사
node tools/render.mjs ice/frost-nova --sheet   # 투명 PNG 격자 + Aseprite식 JSON (엔진용 시트)
node tools/act.mjs arcane/my-spell        # 캐릭터 동작을 12fps 연속 프레임으로 확인
node tools/serve.mjs                      # 내 이펙트가 들어간 갤러리를 로컬에서 실행
```

`--gif`·`--mp4` 는 움직임을, `--all` 은 모든 프레임을 보여줍니다. 움직임 버그는 contact 시트의 샘플 프레임에서는 안 보이므로 `act.mjs` 나 `--mp4` 로 판단합니다.

### 색 팔레트만 바꿔서 재사용하기

코드를 전혀 고치지 않고 색만 바꿀 수 있습니다.

```
node tools/render.mjs fire/campfire --gif --opts '{"palette": ["#102","#215","#43a","#8cf","#cff","#fff"]}'
```

위 명령은 모닥불(fire/campfire) 이펙트에 파란 계열 색 6개를 입혀 같은 불을 파랗게 바꿔주는 예시입니다.

팔레트는 반드시 **어두운색 → 밝은색 순서**로 적습니다(공식 문서의 규칙: palette 는 dark-to-bright ramp — 순서가 바뀌면 밝기 단계가 엉뚱한 자리에 칠해집니다). 직접 고르기 어렵다면 라이브러리에 내장된 `PAL` 램프 이름(fire·ember·lava·smoke·dust·ice·water·electric·volt·poison·holy·heal·arcane·shadow·blood·earth·stone·gold·leaf·wood·metal·bone·neon·cyber·matrix·candy·night)을 Claude에게 지정하면 됩니다. 같은 이펙트의 다른 버전이 필요하면 `seed`, 왼쪽을 보게 하려면 `flip`, 회전은 `angle`, 빛 세기는 `light`(0~1 이상) 옵션입니다.

### 큰 화면에 쓸 때 — scale 옵션으로 확대

원본이 128픽셀이라 작으므로, 블로그·영상에 넣으려면 scale 옵션으로 키우고, 다른 프로그램에서 키울 때도 최근접(nearest neighbor) 방식으로 확대해야 픽셀이 뭉개지지 않습니다.

### 엔진에 넣을 때 지킬 것 (공식 스킬 문서 기준)

- 시트의 기준점(pivot)은 JSON의 `meta.pixelfx.pivot`(이펙트 원점, 예: 발밑)으로 맞춥니다. 안 맞추면 이펙트가 캐릭터에서 어긋나 보입니다.
- 가져올 때 필터는 최근접(nearest-neighbour), 압축은 끕니다. 재생 속도는 `meta.pixelfx.fps`.
- 빛(glow)은 시트에 알파가 있는 색으로 구워져 어두운 배경에서 잘 보입니다. 밝은 장면이면 색을 바꾼 버전을 따로 렌더하거나 이펙트를 어두운 레이어에 둡니다.
- 캐릭터가 나오는 이펙트를 내 캐릭터로 쓸 때는 `meta.pixelfx.act` 의 `windup`(준비 시간)만큼 먼저 공격 동작을 시작하고, 각 `hits` 의 `freeze` 초 동안 이펙트와 캐릭터 모두 업데이트를 멈춥니다(타격감의 핵심).

### 최종 확인

이펙트 하나를 실제로 게임(Unity 등) 안에서 구동시켜 정상 작동하는지 확인하고 마무리합니다.

### 결과가 이상할 때 — 증상별로 덧붙일 한 줄

공식 pixelfx 스킬 문서의 "보이는 것 → 고치는 법" 표를 옮기고, 엔진 반입 때 자주 생기는 문제를 더했습니다. 왼쪽 증상이 보이면 오른쪽 문장을 Claude Code에 그대로 덧붙입니다.

| 증상 | 덧붙일 한 줄 |
|---|---|
| 1배 크기에서 뭉개져 보인다 | "색 수를 줄이고 실루엣을 분명하게, 초점은 한 곳, 모양은 더 크게 해 줘." |
| 모양 안에 외톨이 점(자글자글한 노이즈) | "노이즈 임계값을 낮추고 at() 으로 양자화해, 작은 모양에는 노이즈를 쓰지 마." |
| 둥둥 떠 보이고 타격감이 없다 | "빠르게 들어가고 천천히 빠지게(ease.outQuart/outExpo), 1~2프레임 흰색 히어로 프레임을 넣고 전체 길이를 줄여 줘." |
| 딱딱하고 기계적이다 | "입자마다 크기·속도·지연·수명을 다르게 하고, 불꽃·연기·파편 같은 2차 움직임을 더해 줘." |
| 색이 바래 보인다 | "글로우를 줄이고(k 0.2~0.5) 가장자리 단계를 어둡게, 흰색은 가장 뜨거운 중심에만 써." |
| 납작해 보인다 | "빛을 한쪽에서: 왼쪽 위는 한 단계 밝게, 오른쪽 아래는 한 단계 어둡게, 바닥에 더 어두운 단계를 넣어 줘." |
| 매끈한 그라데이션·벡터처럼 보인다 | "색은 단계를 딱딱 끊고, 부드러움은 빛과 반투명 연기에만 써." |
| 연기 자리에 체크무늬가 보인다 | "SMOKE·VAPOUR·DUST 입자나 p.disc 로 진짜 반투명하게, 위쪽에 빛을 받게 해 줘." |
| 반복될 때 이음새가 튄다 | "cycle, loopNoise(phase), 칸 단위 tileNoise 스크롤, sin(phase * TAU * n) 으로 끊김 없는 루프로 바꿔 줘." |
| 한 번 터지는 이펙트가 툭 사라진다 | "끝나기 전에 줄어들거나 디더로 흩어지거나 떨어지며 사라지게, 마지막 프레임은 비게 해 줘." |
| 이펙트는 좋은데 캐릭터가 죽어 보인다 | "act 를 넣어: 준비 동작, 발사 포즈, 타격 순간 멈춤, 반응하는 표적, 회복." |
| 동작이 가볍다 | "준비 동작을 타격 반대 방향으로, 멈춤을 더 길게(최대 0.2초), 실루엣 변화를 크게, 흔들림을 넣어 줘." |
| 타격 타이밍이 어긋난다 | "hit 키를 눈대중 시간이 아니라 이펙트 자체의 상수에 맞춰 줘." |
| 무기를 어색하게 쥔다 | "팔꿈치는 굽히고 자루는 가슴 앞에, 휘두를 때 칼날이 손보다 늦게 따라오게, 팔은 약 15px 이상 늘리지 말고 몸을 내딛게 해 줘." |
| 팔이 꼬이거나 포즈가 납작하다 | "캐릭터를 4분의 3 정면으로: 팔을 벌릴 땐 가까운 손은 왼쪽(fx < 0), 먼 손은 오른쪽, turn: 1, 실제로 돌리려면 yaw 를 써 줘." |
| 엔진에서 흐릿하다 | 엔진 임포트 설정을 최근접 필터 + 압축 끔으로. 확대는 정수 배율로. |
| 엔진에서 캐릭터와 위치가 어긋난다 | 스프라이트 기준점을 시트 JSON의 `meta.pixelfx.pivot` 값으로 지정. |
| 밝은 배경에서 빛이 안 보인다 | "밝은 배경용으로 글로우를 색으로 대신한 버전을 따로 렌더해 줘." |
| 매번 렌더할 때마다 모양이 달라진다 | "Math.random 을 쓰지 말고 이펙트 시드로만 랜덤을 만들어 줘(check.mjs 의 unseeded randomness 경고 해결)." |

## 활용 예시

**빙결 마도사 "노르빈"**: 캐릭터 설정(얼음 화살 / 빙하 가시 / 절대영도)을 붙여넣으면 얼음 화살이 적을 빙결시키고, 빙하 가시가 파쇄 효과와 함께 솟아오르고, 필살기 절대영도가 화면 전체를 얼리는 이펙트 3종이 코드로 완성됩니다.

**홍련의 창 "이그란"**: "화상 쏘고, 폭염 관통, 불꽃 3연 찌르기, 필살기 홍련 일섬"이라는 설정만 넣으면 화상 중첩 디버프, 관통형 화염 공격, 3연속 찌르기 애니메이션, 필살기 일섬 이펙트가 생성됩니다.

**기존 캐릭터 리스킨**: "번호"라는 기존 캐릭터를 "노르빈"으로, "활희"·"창회"를 "이그란"으로 BEFORE/AFTER 비교하며 전면 업그레이드하는 식으로, 모든 수호령(캐릭터)을 순차적으로 pixelfx 이펙트로 교체하는 데 그대로 적용할 수 있습니다.

**라면 끓어 넘치는 이펙트 (스킬 사용)**: 한 줄 요청만으로 클로드가 노란 양은냄비와 휴대용 버너까지 스스로 선택해서 그리고, 완성 전 아래처럼 6번 자체 수정했습니다.

| 처음 문제 | 클로드가 고친 방법 |
|---|---|
| 거품이 팝콘처럼 울퉁불퉁 | 거품을 크게 겹치고 흰색은 꼭대기만 |
| 넘치는 줄이 빗살처럼 일정 | 5줄로 줄이고 길이를 제각각 |
| 김이 회색 공처럼 보임 | 가장자리를 흐리게, 꼬리를 남김 |
| 테두리에 가로줄이 보임 | 줄 제거 |
| 버너 빛이 냄비 앞을 날림 | 빛을 약하게 |
| 끓을 때 국물이 안 보임 | 냄비를 앞으로 더 기울임 |

판단 기준이 코드가 아니라 렌더한 그림을 직접 보고 느낀 사람 눈 기준이었다는 점이 핵심입니다. "팝콘 같다", "빗살 같다" 같은 지적은 코드만 봐서는 나올 수 없는 판단입니다.

**스킬 없이 같은 요청 (비교)**: 동일한 한 줄 요청을 스킬 없는 빈 폴더에서 다시 실행한 결과입니다.

| 항목 | 스킬 있음 | 스킬 없음 |
|---|---|---|
| 걸린 시간 | 7분 4초 | 6분 47초 |
| 다듬은 횟수 | 6번 | 3번 |
| 결과물 | 4.8초 끊김 없는 반복 | 10초 한 번 재생 |
| 쓸 수 있는 곳 | 웹 게임 코드, 게임 엔진, 영상 | 영상만 |
| 색 바꾸기 | 팔레트 한 줄 | 코드 직접 수정 |

그림 실력 자체는 큰 차이가 없었지만, 스킬을 쓴 쪽은 처음부터 라이브러리 규격으로 나와서 갤러리·게임 엔진·색 바꾸기를 그대로 쓸 수 있었고, 스킬 없는 쪽은 영상 파일 하나로 끝나 게임에 넣으려면 다시 만들어야 했습니다. API 비용은 스킬 없는 쪽이 약 1.6달러로 조금 쌌지만, 다듬은 횟수가 절반이라 그만큼 덜 쓴 것입니다.

**타격감 있는 전투 이펙트**: 칼로 허수아비를 베는 이펙트 코드를 뜯어보면 `stop 0.14`라는 값이 있습니다. 칼이 닿는 순간 화면 전체를 0.14초 멈추라는 뜻으로, 게임의 "손맛" 타격감이 이 짧은 멈춤에서 나옵니다. 캐릭터가 나오는 이펙트 61개에는 칼 들기 전 준비 동작, 맞는 순간의 멈춤, 맞고 흔들리는 허수아비까지 한 세트로 들어 있어 효과만 붙이면 실제 게임 장면처럼 보입니다.

공식 README에 실린 그 타이밍 데이터의 실제 모양입니다(이 값을 내 캐릭터 애니메이션 타이밍에 그대로 옮기면 됩니다).

```js
export const act = {
  target: { x: 58 },
  poses: [
    [-0.55, GUARD],            // he starts before the effect does (t = 0 is the effect's first frame)
    [-0.3, WIND_UP],
    [0, CUT, "snap"],          // "snap" holds the last pose and jumps on the key
    [0.06, FOLLOW_THROUGH, "snap"],
    [0.86, GUARD],
  ],
  hits: [{ t: 0.06, stop: 0.14, shake: 0.18, amp: 2, push: 2.8, straw: 18 }],   // freeze for 0.14 s on contact
};
```

**브라우저 게임에 코드로 바로 넣기**: 캔버스·Phaser·PixiJS·Kaplay·three.js 게임이면 시트 없이 코드로 씁니다(공식 README 예시).

```js
import { createFrame, clearFrame, createFx, composite } from "pixelfx";
import * as frostNova from "pixelfx/fx/ice/frost-nova";

const frame = createFrame(320, 180);                   // your game's pixel resolution
const img = new ImageData(320, 180);
const fx = createFx(frostNova, { x: 160, y: 140 });   // also: flip, angle, seed, palette, light...

function tick(dt) {
  fx.update(dt);
  clearFrame(frame);
  fx.draw(frame, "back");                              // behind characters
  drawCharacters();
  fx.draw(frame, "front");
  composite(frame, img.data, backgroundColor);         // color, then light added on top
  ctx.putImageData(img, 0, 0);                         // scale up with image-rendering: pixelated
}
```

## 💡 아이디어

- 수호령/캐릭터가 여러 종인 게임이라면, 캐릭터 설정 템플릿(직업·일반공격·스킬·필살기)을 미리 양식화해 GPT에 반복 입력 → Claude Code가 자동으로 이펙트 244종 풀에서 매칭해주는 파이프라인으로 확장하면 대량 캐릭터 업데이트를 혼자서도 처리할 수 있습니다.
- pixelfx 결과물을 스프라이트 시트(PNG+JSON)로 뽑아두면 Unity뿐 아니라 Godot, Unreal 등 다른 엔진에도 재사용 가능하므로, 포트폴리오용 인디게임 이펙트 제작 외주/템플릿 판매로도 연결할 수 있습니다.
- 릴스·쇼츠용 픽셀아트 움짤을 직접 만든 이펙트로 뽑아 콘텐츠 소재로 활용할 수 있습니다.
- 웹사이트에 움직이는 장식이 필요할 때 코드 복사 한 번으로 삽입할 수 있습니다.
- 캐릭터 몸은 `sprite-gen-2d-sprite-atlas`(sprite-gen·claude-pxl)나 `ai-pixel-art-no-retry-formula`로 만들고, 그 캐릭터의 팔레트 헥스 목록을 pixelfx `palette` 에 그대로 넣으면 캐릭터와 이펙트 색감이 한 세트로 맞습니다.

## 주의사항

- pixelfx는 MIT 라이선스이므로 상업적 사용이 가능하지만, 서드파티 고지 문서에 크레딧(© 2026 Patch, Hugo Duprez)을 반드시 남겨야 합니다.
- 기본 제공되는 Patch Pixel 폰트는 별도 라이선스 조건이 있을 수 있으므로 사용하지 않도록 명시되어 있습니다 — 자신의 프로젝트에 맞는 폰트로 교체할 것. (공식 README: `gallery/fonts` 의 Patch Pixel 폰트는 Patch 소유로 MIT 적용 대상이 아님, NOTICE.md 참고)
- 렌더 결과는 1회 생성으로 끝나지 않습니다. 최소 3회의 "렌더 → 눈으로 확인 → 수정" 반복이 전제되므로, 완전 자동화가 아니라 사람의 시각적 피드백이 필수인 단계임을 감안해야 합니다. 7분이라는 시간도 즉시 나오는 이미지 생성과 달리 이 반복 과정 때문에 걸리는 시간이라 생각보다 길게 걸릴 수 있습니다.
- 원본 크기가 128픽셀로 작아서 블로그·영상에 쓰려면 scale 옵션으로 키우고, 다른 프로그램에서 키울 때도 최근접 방식으로 확대해야 픽셀이 뭉개지지 않습니다.
- 문서와 명령이 전부 영어라 처음엔 진입 장벽이 있습니다.
- 이 라이브러리 규칙상 한 번 터지는(burst) 효과는 마지막 장면이 비어야 해서, 라면 냄비처럼 계속 보여야 하는 장면은 반복 재생형으로 설계가 바뀌게 됩니다.
- 캐릭터 일러스트를 점 하나하나 직접 그리고 싶다면 이 스킬보다 Piskel 같은 도트 그리기 사이트가 더 적합합니다.
- 공식 스킬 규칙: 방향이 있는 이펙트는 오른쪽을 보고, 바닥 이펙트는 y = 0 에 서며, `Math.random` 은 쓰지 않습니다. 일반적인 모티프는 괜찮지만 특정 게임의 스프라이트·캐릭터·로고를 그대로 재현하지 않습니다.
- 공식 스킬은 브라우저 게임이 완성되면 Patch(patch.gg)에 게시하자고 한 번 제안할 수 있습니다. 게시는 공개 배포이므로 원할 때만 "예"라고 답하면 됩니다.

## 출처

- [https://www.instagram.com/reel/DfLoiYwNse6/?vrfl=Zmo5cTN5c2FwejFn](https://www.instagram.com/reel/DfLoiYwNse6/?vrfl=Zmo5cTN5c2FwejFn)
- [https://m.blog.naver.com/PostView.naver?blogId=mr_choo&logNo=224460938307&proxyReferer=https%3A%2F%2Finstagram.com%2F&trackingCode=external&fbclid=PAVERFWAVT6ZxleHRuA2FlbQIxMABwZG9mAmZkaWQWURbG1OdcfHltQAbf3X9q9ADUJNjVKXNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp1Rn-KOB8NgLKS8FIgWrbbCKJieH_Fsk0iGKOaje5uSRpCgN3V3n6_w21v2F_aem_vplGpDrZN4_JqyK1fEb65Q](https://m.blog.naver.com/PostView.naver?blogId=mr_choo&logNo=224460938307&proxyReferer=https%3A%2F%2Finstagram.com%2F&trackingCode=external&fbclid=PAVERFWAVT6ZxleHRuA2FlbQIxMABwZG9mAmZkaWQWURbG1OdcfHltQAbf3X9q9ADUJNjVKXNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp1Rn-KOB8NgLKS8FIgWrbbCKJieH_Fsk0iGKOaje5uSRpCgN3V3n6_w21v2F_aem_vplGpDrZN4_JqyK1fEb65Q)
- [https://github.com/patch-gg/pixelfx](https://github.com/patch-gg/pixelfx) — 공식 README·`skills/pixelfx/SKILL.md` (명령·증상별 고치는 법 표)
- [https://www.spritefusion.com/blog/how-to-make-good-pixel-art-effects-with-claude](https://www.spritefusion.com/blog/how-to-make-good-pixel-art-effects-with-claude) — Hugo Duprez의 세 원칙

### 합쳐진 원본 문서

이 문서는 아래 2개 문서를 하나로 합쳐 새로 정리한 것입니다.

| 원본 문서 | 원래 슬러그 | 원본 출처 |
|---|---|---|
| 픽셀 이펙트 코드로 자동생성 | `pixelfx-claude-code-pixel-art-effects` | [instagram.com](https://www.instagram.com/reel/DfLoiYwNse6/?vrfl=Zmo5cTN5c2FwejFn) |
| 코드로 픽셀 이펙트 만들기 | `pixelfx-claude-skill-pixel-art-effects` | [m.blog.naver.com](https://m.blog.naver.com/PostView.naver?blogId=mr_choo&logNo=224460938307&proxyReferer=https%3A%2F%2Finstagram.com%2F&trackingCode=external&fbclid=PAVERFWAVT6ZxleHRuA2FlbQIxMABwZG9mAmZkaWQWURbG1OdcfHltQAbf3X9q9ADUJNjVKXNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp1Rn-KOB8NgLKS8FIgWrbbCKJieH_Fsk0iGKOaje5uSRpCgN3V3n6_w21v2F_aem_vplGpDrZN4_JqyK1fEb65Q) |
