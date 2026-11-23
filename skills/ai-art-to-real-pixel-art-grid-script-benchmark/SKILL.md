---
name: ai-art-to-real-pixel-art-grid-script-benchmark
description: 이 스킬은 AI가 그린 "픽셀아트처럼 보이는" 그림을 **Claude Code로 작성한 스크립트**로 실제 격자(그리드)에 맞춘 진짜 도트 그래픽으로 변환하는 과정을 재현하는 벤치마킹 스킬입니다.
origin: content-lab
kind: benchmark
created: 2026-11-23
grade: A
difficulty: 중급
category: 디자인
ai_tools: ["Claude", "Claude Code", "Codex"]
sources:
  - https://www.instagram.com/reel/DgD8eo3pjlb/?evlk=NTI3c3JzOGQ5MjBj
---

# AI그림을 진짜 도트로 변환

💡 이 스킬은 AI가 그린 "픽셀아트처럼 보이는" 그림을 **Claude Code로 작성한 스크립트**로 실제 격자(그리드)에 맞춘 진짜 도트 그래픽으로 변환하는 과정을 재현하는 벤치마킹 스킬입니다.

## 이게 뭔가요?

### 질문에 대한 답
이번 릴스는 **Claude Code로 작성한 로컬 스크립트**가 맞습니다. 캡션에 "So I had Claude Code write a small script that snaps them to a real pixel grid!" 라고 직접 언급되어 있습니다. 다만 영상 속 자막은 "First, Codex draws a reference sheet" 라고 해서, 캐릭터 레퍼런스 **그림을 그리는 단계**에는 Codex(또는 그런 이름으로 불리는 도구)를, **그 그림을 진짜 도트로 변환하는 스크립트 작성**에는 Claude Code를 쓴 것으로 보입니다. 즉 "픽셀 스킬 = 클로드코드 스킬"이라는 사용자의 추측은 절반만 맞습니다 — 변환 스크립트 작성 쪽은 Claude Code가 맞지만, 이게 Anthropic의 공식 "Skills"(SKILL.md로 패키징된 재사용 가능 모듈) 기능을 쓴 것이라는 증거는 원본에 없습니다. 단순히 Claude Code에게 "스크립트 하나 짜 달라"고 시킨 일회성 작업일 가능성이 높습니다.

**GitHub 공개 여부**: 이번 세션에는 웹/GitHub 검색 도구가 연결되어 있지 않아 실제 검색을 수행하지 못했습니다. 릴스 영상·캡션 어디에도 저장소 링크, QR코드, "오픈소스로 공개했다" 같은 언급이 전혀 없으므로, 현재로서는 공개된 GitHub 저장소가 있다는 근거를 찾을 수 없습니다. 직접 원문 URL(인스타그램 프로필 @ddanjit.games의 다른 게시물·바이오 링크)을 확인해 보시는 걸 권장합니다.

### 쓰인 도구·기법 추정

| 요소 | 도구·모델·스킬·기법 | 판단 | 근거 |
|---|---|---|---|
| 캐릭터 레퍼런스 시트 생성 | "Codex"로 자막에 표기된 이미지 생성 AI 또는 에이전트 | 확실(이름 언급) | 영상 00:03 자막 "First, Codex draws a reference sheet." |
| 픽셀 그리드 스냅 스크립트 작성 | Claude Code | 확실(캡션 직접 언급) | 캡션 "I had Claude Code write a small script that snaps them to a real pixel grid!" |
| 색상 팔레트 제한 로직 (36색 팔레트, 캐릭터당 12색 이하) | 커스텀 이미지 처리 스크립트 (Python + Pillow 류, 추정) | 추정 | 자막 "36-color palette / 12 colors max" — 구체적 라이브러리명은 공개 안 됨 |
| 애니메이션 프레임 처리 | 동일 스크립트를 프레임별로 반복 적용 (추정) | 추정 | 자막 "Animations too, frame by frame" |
| 공개 GitHub 저장소 | 확인 불가 | 추정 "없음에 가까움" | 영상/캡션에 레포 링크·GitHub 언급·QR코드 전혀 없음, 이번 세션 검색 도구 미연결로 추가 확인도 불가 |

참고로 "Codex"는 보통 OpenAI의 코드 생성 모델을 가리키는 이름이라, 이미지를 그리는 용도로 쓰였다는 건 다소 특이합니다. 제작자가 이름을 느슨하게 쓴 것일 수도 있고, 이미지 생성 모델을 호출하는 자체 에이전트에 그 이름을 붙였을 수도 있습니다 — 원본만으로는 확정할 수 없습니다.

## 따라하기

재현 절차는 크게 3단계(캐릭터 시트 생성 → 도트 그리드 변환 스크립트 작성 → 수동 보정)입니다.

1. **캐릭터 레퍼런스 시트 만들기** — 이미지 생성 AI에 아래 프롬프트를 원문 그대로 입력합니다. (원본 캡션에 공개된 실제 프롬프트)

```
Draw a character sheet on a magenta background, one character per box
```

   마젠타(핑크) 배경을 쓰는 이유는 크로마키처럼 나중에 배경을 자동으로 제거하기 쉽기 때문입니다.

2. **박스 분리 + 도트 변환 스크립트 요청** — Claude Code(또는 ChatGPT/GPT, Gemini 등)에 아래 프롬프트를 입력해 스크립트를 받습니다. (원본 캡션에 공개된 실제 프롬프트)

```
Write a script that cuts each box out and turns it into real pixel art with my palette
```

3. **스크립트 직접 구현(재현용 예시 코드 — 원본 비공개, 직접 작성)** — 원본은 실제 스크립트 코드를 공개하지 않았으므로, 같은 결과를 내기 위한 예시 구조는 다음과 같이 작성해볼 수 있습니다.

```python
from PIL import Image

def snap_to_pixel_grid(input_path, output_path, grid_size=16, palette=None):
    img = Image.open(input_path).convert("RGB")

    # 1. 마젠타 배경 제거 (크로마키)
    pixels = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b = pixels[x, y]
            if r > 200 and g < 80 and b > 200:  # 마젠타 근사값
                pixels[x, y] = (0, 0, 0)  # 또는 투명 처리

    # 2. 실제 도트 그리드로 다운샘플 (grid_size x grid_size 칸)
    small = img.resize((grid_size, grid_size), Image.NEAREST)

    # 3. 팔레트 제한 (예: 12색 이하로 양자화)
    if palette:
        pal_img = Image.new("P", (1, 1))
        pal_img.putpalette(palette)
        small = small.quantize(palette=pal_img)

    # 4. 원래 크기로 다시 확대해서 진짜 도트처럼 보이게
    result = small.resize((w, h), Image.NEAREST)
    result.save(output_path)
```

   핵심 아이디어는 "확대 → 다운샘플 → 재확대"로 픽셀 크기를 강제로 균일하게 맞추는 것(Nearest Neighbor 리샘플링)과, `quantize()` 같은 함수로 전체 색상 수를 제한하는 것입니다.

4. **애니메이션은 프레임별로 반복** — 캐릭터 애니메이션이 필요하면 각 프레임 이미지에 2~3번 과정을 똑같이 반복 적용합니다.

5. **수동 보정** — 제작자도 "I still fix some by hand"라고 밝혔듯, 자동 변환 결과를 100% 신뢰하지 말고 눈·손가락 끝 등 디테일이 깨진 부분은 직접 포토샵/Aseprite 등으로 다듬습니다.

## 활용 예시

- **인디게임 캐릭터 스프라이트 제작**: AI로 캐릭터 레퍼런스 시트를 그리고 → Claude Code로 변환 스크립트를 짜서 → 60장 이상의 일관된 도트 스프라이트를 빠르게 뽑아낼 수 있습니다.
- **유튜브/블로그 썸네일용 도트 캐릭터**: 매번 디자이너 없이 AI 그림 + 자동 변환 스크립트로 일관된 픽셀아트 스타일의 썸네일 캐릭터를 만들 수 있습니다.
- **브랜드 로고/아이콘 도트화**: 이미 있는 로고 이미지를 같은 방식(그리드 다운샘플 + 팔레트 제한)으로 레트로 게임풍 아이콘으로 변환할 수 있습니다.

## 💡 아이디어

### 대체 도구

| 단계 | 💰 유료 | ✅ 무료 대안 |
|---|---|---|
| 캐릭터 레퍼런스 시트 생성 | Midjourney | Bing Image Creator, Leonardo AI(무료 크레딧), Stable Diffusion(로컬) |
| 변환 스크립트 작성 | Claude Code(Claude Max 구독) | ChatGPT/GPT, Gemini, Gemma4(Ollama 로컬)로도 동일한 Python 스크립트 요청 가능 |
| 스크립트 실행 환경 | - | 로컬 Python(무료) |

Claude Code 구독이 없어도, 위 2단계 프롬프트를 ChatGPT나 Gemini에 그대로 넣어 Python 스크립트를 받고, 로컬에서 Pillow로 직접 실행하면 거의 동일한 결과를 얻을 수 있습니다.

## 주의사항

- **"Codex"의 정체는 불확실합니다.** 일반적으로 Codex는 코드 생성 모델이지 이미지 생성 도구가 아닙니다. 영상 자막의 표기를 그대로 믿기보다, 실제로는 다른 이미지 생성 모델을 그렇게 부른 것일 가능성을 열어두세요.
- **GitHub 공개 저장소는 확인되지 않았습니다.** 검색 도구 미연결로 직접 확인하지 못했으니, 원본 인스타그램 계정(@ddanjit.games)의 프로필 링크나 다른 게시물을 직접 확인해보는 것을 권장합니다.
- **AI 생성 이미지 기반 게임 아트의 저작권/상업적 이용 가능성**은 사용한 이미지 생성 도구의 약관에 따라 다릅니다. 상업 출시 전 반드시 이용 약관을 확인하세요.
- 자동 변환 결과는 완벽하지 않습니다 — 제작자 본인도 일부를 손으로 보정한다고 밝혔으므로, 전부 자동화될 것으로 기대하지 마세요.

## 출처

- [https://www.instagram.com/reel/DgD8eo3pjlb/?evlk=NTI3c3JzOGQ5MjBj](https://www.instagram.com/reel/DgD8eo3pjlb/?evlk=NTI3c3JzOGQ5MjBj)
