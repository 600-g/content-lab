---
name: ai-pixel-art-no-retry-formula
description: 이 스킬은 **자리표 이미지 → 고정 프롬프트 블록 → 색 목록 고정 → 파이썬 후처리 → QA 검사**를 거쳐 AI 픽셀 그림을 재시도 거의 없이 뽑아내는 7단계 제작 공식입니다. 어떤 이미지 AI에도 쓰는 복붙 프롬프트 템플릿과, 자리표 생성·배경 투명화·격자 축소·팔레트 고정·외톨이 제거·외곽선·프레임 정렬·수치 검사를 한 번에 하는 파이썬 스크립트를 담았습니다.
origin: content-lab
created: 2026-10-30
refreshed: 2026-11-23
grade: A
difficulty: 중급
category: 디자인
ai_tools: ["도구무관"]
sources:
  - https://www.instagram.com/reel/De-4wK2B1bP/?psln=ZG1zbTRmaXlzeWEx
---

# AI 픽셀 그림 재시도 없이 뽑기

💡 이 스킬은 **자리표 이미지 → 고정 프롬프트 블록 → 색 목록 고정 → 파이썬 후처리 → QA 검사**를 거쳐 AI 픽셀 그림을 재시도 거의 없이 뽑아내는 7단계 제작 공식입니다.

## 이게 뭔가요?

인디 게임 개발자나 1인 개발자가 AI로 픽셀 아트 캐릭터·소품·타일 시트를 만들 때 가장 큰 문제는 **재시도 비용**입니다. 색이 팔레트 밖으로 튀거나, 캐릭터 시트마다 격자가 안 맞거나, 외곽선이 매번 다르게 나오면 크레딧만 소모되고 게임에 바로 못 씁니다.

이 공식은 그 재시도를 줄이기 위해 "AI에게 매번 똑같은 조건을 주는" 방식입니다. 핵심은 ① 빈 자리표(placeholder) 이미지를 코드로 미리 만들어 크레딧 0으로 뼈대를 잡고, ② 고정된 프롬프트 블록을 재사용하고, ③ 색상 팔레트를 글자 그대로 못 박고, ④ 생성 후 파이썬으로 색과 외곽선을 교정하고, ⑤ 수치 기준으로 통과한 것만 게임에 쓰는 것입니다.

이미지 생성 자체는 Midjourney, Leonardo AI, Stable Diffusion, ComfyUI 등 어떤 AI 이미지 도구든 적용 가능합니다. 파이썬 후처리는 PIL/Pillow 같은 기본 라이브러리로 충분합니다.

이 공식이 효과가 있는 이유는 이미지 AI의 약점이 "매번 조금씩 다르게 그린다"는 데 있기 때문입니다. 프롬프트·색·격자를 고정해도 AI 결과는 완벽하게 같지 않으므로, **AI에게는 방향만 맞추게 하고 마지막 정확도(팔레트·격자·외곽선·정렬)는 코드가 강제**하는 분업이 핵심입니다. 그래서 재시도 대신 후처리로 고칩니다.

✅ 무료 대안: 이미지 생성은 Leonardo AI 무료 크레딧이나 로컬 Stable Diffusion/ComfyUI로 가능. 파이썬 후처리는 완전 무료.

## 따라하기

### 먼저: 게임용 도트, 어떤 방법을 언제 쓰나

| 만들 것 | 맞는 방법 | 스킬(슬러그) |
|---|---|---|
| ChatGPT·Midjourney·Leonardo·Stable Diffusion 같은 **이미지 AI로** 캐릭터·소품·타일·아이콘을 뽑되 팔레트·격자·외곽선을 매번 똑같이 | 고정 프롬프트 블록 + 파이썬 후처리 + 수치 검사 | **이 문서** |
| 이미 있는 **캐릭터 그림 1장**으로 대기·걷기·공격 프레임과 아틀라스 | AI 생성 파이프라인 sprite-gen | `sprite-gen-2d-sprite-atlas` (방법 A) |
| 그림 없이 **Claude Code에게 말로** 캐릭터·타일·장면 도트를 코드로 그리게 | 코드로 그리는 DSL claude-pxl | `sprite-gen-2d-sprite-atlas` (방법 B) |
| 불·폭발·얼음·타격 같은 **움직이는 이펙트** | 코드 이펙트 라이브러리 pixelfx | `pixelfx-claude-code-pixel-art-effects` |

이 문서의 방법은 "이미지 AI가 그린 그림"을 게임 규격으로 맞추는 데 가장 강합니다. 이 문서로 만든 캐릭터 1장을 sprite-gen의 `base.png` 로 넣어 동작 행을 뽑거나, 여기서 정한 팔레트 헥스 목록을 pixelfx `palette` 에 넣어 이펙트 색을 맞출 수 있습니다.

### 준비 — 어디서, 무엇이 필요한가

- **이미지 생성**: 참고 이미지(자리표)를 함께 넣을 수 있는 이미지 AI 아무거나. 참고 이미지를 못 넣는 도구라면 1단계는 건너뛰고 2~4단계 프롬프트만 씁니다.
- **후처리**: 파이썬 3 + Pillow (`pip install pillow`). 아래 `pixelfix.py` 하나로 1·6·7단계를 처리합니다. Claude Code가 있다면 "이 스크립트를 pixelfix.py 로 저장하고 아래 명령을 돌려 줘"라고 시켜도 됩니다.
- **미리 정할 3가지**: ① 한 칸(프레임)의 최종 크기(예: 32x32) ② 프레임 수와 배치(예: 걷기 4프레임 가로 1줄) ③ 팔레트 헥스 목록. 이 셋이 고정되어야 재시도가 줄어듭니다.

### 7단계 공식 (원문)

1. **자리표 그림부터 만든다 (크레딧 0)**
   AI를 호출하기 전에 코드로 연회색 상자 + 발 위치를 나타내는 선만 있는 placeholder 이미지를 먼저 생성합니다. 이 단계는 AI 크레딧을 전혀 쓰지 않고, 이후 모든 생성물의 캔버스·비율·격자 기준이 됩니다.

2. **고정 프롬프트 블록을 만든다**
   매번 같은 4개 항목으로 구성된 프롬프트 블록을 재사용합니다.
   ```
   [STYLE] 그림체
   [OUTLINE] 외곽선
   [VIEW] 시점
   [BACKGROUND] 배경
   ```
   각 괄호 안에 프로젝트에 맞는 구체적인 설명(예: "16비트 레트로 RPG 그림체", "2px 검정 외곽선", "쿼터뷰 45도", "투명 배경")을 채워 넣고, 이후 모든 생성 요청에 이 블록을 그대로 복붙합니다.

3. **'이 색만 써' 목록을 글자 그대로 붙인다**
   팔레트를 헥스코드로 고정해서 프롬프트에 그대로 붙여 넣습니다. 원본 영상에 나온 실제 주인공 시트 색상 예시는 다음과 같습니다.
   ```
   #000E0B
   #2D302A
   #585C52
   #8E9185
   #2E3F28
   #5E6E3F
   #1C1E1A
   #41453D
   #72766A
   #1E2A1D
   #435634
   #8A9158
   ```
   이 목록을 "이 색만 써"라는 지시와 함께 그대로 붙여서, AI가 임의의 색을 섞어 쓰지 못하게 막습니다.

4. **금지어를 적는다**
   프롬프트 끝에 금지 항목을 명시합니다: 글자, 로고, 붉은 십자. (게임 내 저작권·오해 유발 요소를 사전에 차단)

5. **캐릭터는 2번 호출한다**
   - 1차 호출: 캐릭터 기본 생성
   - 2차 호출: "같은 격자로 정리해 줘"라고 요청해 1차 결과물을 동일한 그리드에 재배치
   한 번에 완성형을 요구하지 않고, 생성과 정렬을 분리해서 요청하는 것이 핵심입니다.

6. **파이썬으로 후처리한다**
   생성된 이미지를 다음 세 가지 기준으로 코드로 교정합니다.
   - 색 고정: 팔레트 외 색상을 가장 가까운 지정 색으로 스냅
   - 외톨이 픽셀 제거: 주변과 색이 다른 1px짜리 노이즈 픽셀 삭제
   - 외곽선 다시 그리기: 윤곽선을 지정된 두께·색으로 재생성

7. **검사를 통과한 것만 게임에 쓴다**
   아래 수치 기준을 모두 만족해야 최종 사용합니다.
   - 팔레트 밖 색: 0개
   - 외톨이 픽셀: 전체의 3% 미만
   - 캐릭터 색 수 상한: 16색
   - 큰 소품 색 수 상한: 24색
   - 타일 색 수 상한: 12색
   - 아이콘 색 수 상한: 12색

### 1단계 실행 — 자리표 만들기

아래 `pixelfix.py` 를 저장한 뒤 실행합니다. 칸 수·칸 크기·발 선 위치만 바꾸면 됩니다.

```bash
python pixelfix.py placeholder --cols [프레임 수] --rows [줄 수] --cell [칸 크기 px] --out placeholder.png
# 예: 걷기 4프레임 × 공격 4프레임 = 2줄, 칸 64px
python pixelfix.py placeholder --cols 4 --rows 2 --cell 64 --out placeholder.png
```

칸마다 연회색 상자(몸이 들어갈 자리)와 진회색 발 선이 그려집니다. 이 이미지를 이미지 AI에 참고 이미지로 함께 넣습니다. 이미지 AI에는 작은 이미지보다 큰 이미지가 잘 먹히므로, 최종 칸이 32px이라도 자리표는 칸 64~128px 정도로 크게 만들어 넣고, 나중에 6단계의 `--grid` 로 줄이면 됩니다.

### 2~4단계 실행 — 매번 그대로 붙이는 프롬프트 템플릿

어디서: 이미지 AI(ChatGPT 이미지 생성, Gemini, Midjourney, Leonardo, Stable Diffusion/ComfyUI 등). 원문의 4칸 블록에 색 목록·금지어·격자 지시를 한 덩어리로 묶었습니다. `[대괄호]` 만 바꾸고, 한 프로젝트 안에서는 **블록 전체를 한 글자도 바꾸지 않고** 재사용합니다.

```
[무엇을 그릴지: 캐릭터/소품/타일/아이콘 — 한 줄 설명]

[STYLE] [그림체, 예: 16비트 레트로 RPG 픽셀아트, 안티앨리어싱 없음, 그라데이션 없음, 한 픽셀이 또렷한 정사각형]
[OUTLINE] [외곽선, 예: 1px 검정(#000E0B) 외곽선, 끊김 없이 바깥 테두리 전체]
[VIEW] [시점, 예: 오른쪽을 보는 옆모습 / 쿼터뷰 45도 / 정면]
[BACKGROUND] [배경, 예: 전체 단색 #FF00FF 배경, 그림자·바닥·배경 소품 없음]

이 색만 써(이 목록 밖의 색 금지):
[헥스 목록 — 한 줄에 하나]

격자: 첨부한 자리표 이미지와 똑같은 칸 배치([가로 칸]x[세로 줄], 칸마다 1개)로, 연회색 상자 안에 몸을 넣고 발끝을 진회색 선에 맞춰.
금지: 글자, 로고, 붉은 십자[, 추가 금지어]
```

채운 예시 (원문 영상의 주인공 시트 색상 사용):

```
낡은 군용 코트를 입은 정찰병 주인공, 오른쪽으로 걷는 4프레임

[STYLE] 16비트 레트로 RPG 픽셀아트, 안티앨리어싱 없음, 그라데이션 없음, 한 픽셀이 또렷한 정사각형
[OUTLINE] 1px 검정(#000E0B) 외곽선, 끊김 없이 바깥 테두리 전체
[VIEW] 오른쪽을 보는 옆모습
[BACKGROUND] 전체 단색 #FF00FF 배경, 그림자·바닥·배경 소품 없음

이 색만 써(이 목록 밖의 색 금지):
#000E0B
#2D302A
#585C52
#8E9185
#2E3F28
#5E6E3F
#1C1E1A
#41453D
#72766A
#1E2A1D
#435634
#8A9158

격자: 첨부한 자리표 이미지와 똑같은 칸 배치(4x1, 칸마다 1개)로, 연회색 상자 안에 몸을 넣고 발끝을 진회색 선에 맞춰.
금지: 글자, 로고, 붉은 십자, 워터마크, 테두리 프레임
```

`[BACKGROUND]` 에 원문 예시는 "투명 배경"이지만, 대부분의 이미지 AI는 진짜 투명(알파) PNG를 안정적으로 내지 못하고 체크무늬를 그려 넣기도 합니다. 그래서 그림에 쓰지 않는 **단색(마젠타 #FF00FF, 또는 초록 #00FF00)** 배경을 시키고 6단계에서 `--bg-key` 로 투명하게 따는 쪽이 재시도가 적습니다. 팔레트에 비슷한 색이 있으면 다른 키 색을 고릅니다.

### 5단계 실행 — 캐릭터 2번 호출 문구

1차(생성) — 위 템플릿 그대로 + 자리표 첨부.

2차(정렬) — 1차 결과 이미지를 첨부하고 같은 대화에서:

```
방금 그림의 캐릭터 디자인·색·외곽선은 하나도 바꾸지 말고, 첨부한 자리표와 같은 격자([가로 칸]x[세로 줄])로만 다시 정리해 줘.
- 칸마다 캐릭터 1개, 크기는 모든 칸에서 같게
- 발끝은 모든 칸에서 같은 높이의 진회색 선 위에
- 배경은 전체 [키 색, 예: #FF00FF] 단색
- 이 색만 써: [헥스 목록]
```

### 6단계 실행 — 후처리 스크립트 `pixelfix.py`

원문에는 후처리 코드가 공개되지 않아, 원문의 6·7단계 기준을 그대로 구현한 참고 스크립트를 이 문서에서 작성했습니다(Pillow만 사용, 합성 테스트 이미지로 동작 확인). 하는 일: 배경 키 색 → 투명, 큰 덩어리 "가짜 픽셀" → 진짜 1px 격자로 축소, 팔레트 밖 색 → 가장 가까운 지정 색, 외톨이 픽셀 → 주변 색, 바깥 테두리 → 지정 외곽선 색(1px), 칸별 정렬, 수치 검사.

```python
# pixelfix.py — AI 픽셀 그림 후처리 (Pillow 만 필요: pip install pillow)
#   placeholder : 자리표 시트(연회색 상자 + 발 선) 만들기 — AI 에 참고 이미지로 넣는다
#   fix         : 배경 키잉 → 격자 축소 → 팔레트 스냅 → 외톨이 제거 → 외곽선 다시
#   align       : 시트 칸마다 캐릭터를 발 선·가운데에 맞춰 프레임 흔들림 제거
#   check       : 팔레트 밖 색 · 외톨이 비율 · 색 수 상한 검사 (실패 시 종료코드 1)
import argparse, sys
from collections import Counter
from PIL import Image, ImageDraw

LIMITS = {"character": 16, "prop": 24, "tile": 12, "icon": 12}

def hex2rgb(h):
    h = h.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

def load_palette(spec):
    if spec.endswith(".txt"):
        with open(spec, encoding="utf-8") as fh:
            spec = fh.read()
    items = spec.replace(",", " ").split()
    return [hex2rgb(x) for x in items]

def data(img):  # 모든 픽셀 목록 (Pillow 버전 무관)
    px, (w, h) = img.load(), img.size
    return [px[x, y] for y in range(h) for x in range(w)]

def nearest(rgb, pal):
    return min(pal, key=lambda p: (p[0] - rgb[0]) ** 2 + (p[1] - rgb[1]) ** 2 + (p[2] - rgb[2]) ** 2)

def neighbors(px, x, y, w, h):
    for dx, dy in ((-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1)):
        nx, ny = x + dx, y + dy
        if 0 <= nx < w and 0 <= ny < h:
            yield px[nx, ny]

def isolated_list(img):
    px, (w, h) = img.load(), img.size
    out = []
    for y in range(h):
        for x in range(w):
            c = px[x, y]
            if c[3] == 0:
                continue
            nb = list(neighbors(px, x, y, w, h))
            if nb and all(n[:3] != c[:3] or n[3] == 0 for n in nb):
                out.append((x, y))
    return out

def cmd_placeholder(a):
    W, H = a.cols * a.cell, a.rows * a.cell
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0) if a.transparent else (255, 255, 255, 255))
    d = ImageDraw.Draw(img)
    foot = int(a.cell * a.foot)
    bw, bh = int(a.cell * a.box_w), int(a.cell * a.box_h)
    for r in range(a.rows):
        for c in range(a.cols):
            x0, y0 = c * a.cell, r * a.cell
            d.rectangle([x0, y0, x0 + a.cell - 1, y0 + a.cell - 1], outline=(200, 200, 200, 255))
            bx = x0 + (a.cell - bw) // 2
            d.rectangle([bx, y0 + foot - bh, bx + bw - 1, y0 + foot - 1], fill=(210, 210, 210, 255))
            d.line([x0 + 2, y0 + foot, x0 + a.cell - 3, y0 + foot], fill=(120, 120, 120, 255))
    img.save(a.out)
    print(f"자리표 {a.cols}x{a.rows}칸, 칸 {a.cell}px, 발 선 y={foot} → {a.out}")

def cmd_fix(a):
    img = Image.open(a.input).convert("RGBA")
    if a.bg_key:
        key, tol = hex2rgb(a.bg_key), a.bg_tol
        img.putdata([(0, 0, 0, 0) if sum((p[i] - key[i]) ** 2 for i in range(3)) <= tol * tol else p
                     for p in data(img)])
    if a.grid > 1:  # 가짜 픽셀(큰 덩어리) → 진짜 1px 격자. 칸마다 가장 많은 색을 고른다
        w, h = img.size[0] // a.grid, img.size[1] // a.grid
        src, small = img.load(), Image.new("RGBA", (w, h))
        dst = small.load()
        for y in range(h):
            for x in range(w):
                cnt = Counter(src[x * a.grid + i, y * a.grid + j] for i in range(a.grid) for j in range(a.grid))
                opaque = [(n, c) for c, n in cnt.items() if c[3] >= 128]
                dst[x, y] = max(opaque)[1] if sum(n for n, _ in opaque) * 2 >= a.grid * a.grid else (0, 0, 0, 0)
        img = small
    pal = load_palette(a.palette)
    img.putdata([(0, 0, 0, 0) if p[3] < 128 else nearest(p[:3], pal) + (255,) for p in data(img)])
    px, (w, h) = img.load(), img.size
    for x, y in ([] if a.keep_isolated else isolated_list(img)):  # 외톨이 → 주변 최다색(투명 포함)
        px[x, y] = Counter(neighbors(px, x, y, w, h)).most_common(1)[0][0]
    if a.outline:
        oc, edge = hex2rgb(a.outline) + (255,), []
        for y in range(h):
            for x in range(w):
                if px[x, y][3] and any(px[x + dx, y + dy][3] == 0 if 0 <= x + dx < w and 0 <= y + dy < h else False
                                       for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    edge.append((x, y))
        for x, y in edge:
            px[x, y] = oc
    img.save(a.out)
    if a.preview > 1:
        img.resize((w * a.preview, h * a.preview), Image.NEAREST).save(a.out.replace(".png", f"_x{a.preview}.png"))
    print(f"완료 {w}x{h} → {a.out}")

def cmd_align(a):
    img = Image.open(a.input).convert("RGBA")
    cw, ch = (int(v) for v in a.cell.split("x"))
    cols, rows = img.size[0] // cw, img.size[1] // ch
    out = Image.new("RGBA", img.size, (0, 0, 0, 0))
    foot = a.foot if a.foot is not None else ch - 1
    for r in range(rows):
        for c in range(cols):
            cell = img.crop((c * cw, r * ch, (c + 1) * cw, (r + 1) * ch))
            bb = cell.getbbox()
            if not bb:
                continue
            spr = cell.crop(bb)
            x = c * cw + (bb[0] if a.keep_x else (cw - spr.size[0]) // 2)
            y = r * ch + foot + 1 - spr.size[1]
            out.alpha_composite(spr, (x, max(r * ch, y)))
    out.save(a.out)
    print(f"{cols}x{rows}칸 정렬(가운데·발 선 y={foot}) → {a.out}")

def cmd_check(a):
    img = Image.open(a.input).convert("RGBA")
    pal = set(load_palette(a.palette)) if a.palette else None
    colors = Counter(p[:3] for p in data(img) if p[3] >= 128)
    opaque = sum(colors.values()) or 1
    outside = [c for c in colors if pal and c not in pal]
    iso = len(isolated_list(img)) / opaque * 100
    semi = sum(1 for p in data(img) if 0 < p[3] < 255)
    limit = LIMITS[a.kind]
    rows = [("팔레트 밖 색", len(outside) if pal else "건너뜀(--palette 없음)", "0개", not outside),
            ("외톨이 픽셀", f"{iso:.2f}%", "3% 미만", iso < 3),
            (f"색 수({a.kind})", len(colors), f"{limit}색 이하", len(colors) <= limit),
            ("반투명 픽셀", semi, "0개", semi == 0)]
    for name, val, rule, ok in rows:
        print(f"{'통과' if ok else '실패'}  {name}: {val}  (기준 {rule})")
    sys.exit(0 if all(r[3] for r in rows) else 1)

p = argparse.ArgumentParser()
s = p.add_subparsers(dest="cmd", required=True)
q = s.add_parser("placeholder"); q.add_argument("--cols", type=int, default=4); q.add_argument("--rows", type=int, default=1)
q.add_argument("--cell", type=int, default=64); q.add_argument("--foot", type=float, default=0.9)
q.add_argument("--box-w", type=float, default=0.45); q.add_argument("--box-h", type=float, default=0.75)
q.add_argument("--transparent", action="store_true"); q.add_argument("--out", default="placeholder.png")
f = s.add_parser("fix"); f.add_argument("input"); f.add_argument("--palette", required=True)
f.add_argument("--grid", type=int, default=1); f.add_argument("--bg-key"); f.add_argument("--bg-tol", type=int, default=60)
f.add_argument("--outline"); f.add_argument("--keep-isolated", action="store_true"); f.add_argument("--preview", type=int, default=8); f.add_argument("--out", default="fixed.png")
g = s.add_parser("align"); g.add_argument("input"); g.add_argument("--cell", required=True)
g.add_argument("--foot", type=int); g.add_argument("--keep-x", action="store_true"); g.add_argument("--out", default="aligned.png")
c = s.add_parser("check"); c.add_argument("input"); c.add_argument("--palette")
c.add_argument("--kind", choices=list(LIMITS), default="character")
a = p.parse_args()
{"placeholder": cmd_placeholder, "fix": cmd_fix, "align": cmd_align, "check": cmd_check}[a.cmd](a)
```

명령 — `[대괄호]` 만 바꿉니다.

```bash
# 6단계: 후처리 (grid = AI 이미지 한 칸 px ÷ 최종 칸 px, 예: 256 ÷ 32 = 8)
python pixelfix.py fix [AI결과.png] --grid [배율] --bg-key "[키 색]" --palette "[헥스 목록 또는 palette.txt]" --outline "[외곽선 색]" --out fixed.png

# 프레임 흔들림 제거: 칸마다 가운데·발 선에 맞춤
python pixelfix.py align fixed.png --cell [칸 가로]x[칸 세로] --foot [발 선 y] --out aligned.png

# 7단계: 검사 (character / prop / tile / icon)
python pixelfix.py check aligned.png --palette "[헥스 목록 또는 palette.txt]" --kind character
```

채운 예시 (칸 256px로 나온 4프레임 시트 → 32px 칸):

```bash
printf '%s\n' "#000E0B" "#2D302A" "#585C52" "#8E9185" "#2E3F28" "#5E6E3F" "#1C1E1A" "#41453D" "#72766A" "#1E2A1D" "#435634" "#8A9158" > palette.txt
python pixelfix.py fix walk_raw.png --grid 8 --bg-key "#FF00FF" --palette palette.txt --outline "#000E0B" --out walk_fixed.png
python pixelfix.py align walk_fixed.png --cell 32x32 --foot 29 --out walk.png
python pixelfix.py check walk.png --palette palette.txt --kind character
```

`fix` 는 확인용 8배 확대본(`*_x8.png`)도 함께 저장합니다. `check` 는 통과/실패를 항목별로 찍고, 하나라도 실패하면 종료 코드 1을 돌려줍니다(자동화 스크립트에서 걸러내기 쉽게).

### 7단계 실행 — 검사 결과 읽는 법

```
통과  팔레트 밖 색: 0  (기준 0개)
통과  외톨이 픽셀: 0.00%  (기준 3% 미만)
통과  색 수(character): 3  (기준 16색 이하)
통과  반투명 픽셀: 0  (기준 0개)
```

원문 기준 4가지(팔레트 밖 0 · 외톨이 3% 미만 · 종류별 색 수 상한)에, 게임 엔진에서 가장자리 번짐을 만드는 **반투명 픽셀 0개** 검사를 더했습니다. 실패한 항목은 아래 "결과가 이상할 때" 표의 해당 줄로 갑니다.

### 결과가 이상할 때 — 증상별로 덧붙일 한 줄 / 설정

| 증상 | 어디서 고치나 | 덧붙일 한 줄 · 설정 |
|---|---|---|
| 팔레트 밖 색이 많다 | 프롬프트 + 6단계 | 프롬프트에 "이 목록 밖의 색은 한 픽셀도 쓰지 마, 그라데이션·안티앨리어싱 금지" 추가. 남은 건 `fix --palette` 가 스냅 |
| 색 수 상한 초과 | 팔레트 | 팔레트 목록 자체를 상한 이하로 줄인다(캐릭터 16·큰 소품 24·타일 12·아이콘 12). 스냅은 목록 안 색만 쓰므로 목록이 작으면 자동 통과 |
| 가장자리가 흐릿하고 중간색이 낀다 | 프롬프트 + 6단계 | "안티앨리어싱 없음, 가장자리는 계단처럼 딱 끊기게" 추가. `fix --grid` 축소가 칸마다 최다 색을 골라 중간색을 없앤다 |
| 한 픽셀 크기가 들쭉날쭉(가짜 픽셀·믹셀) | 프롬프트 + 6단계 | "모든 픽셀이 같은 크기의 정사각형, [칸 px]x[칸 px] 격자에 정확히 맞게" 추가. `--grid` 는 AI 이미지 칸 크기 ÷ 최종 칸 크기. 나누어떨어지지 않으면 먼저 정수 배가 되게 자른 뒤 실행 |
| 배경이 체크무늬로 그려져 나온다 | 프롬프트 | `[BACKGROUND]` 를 "전체 단색 #FF00FF" 로 바꾸고 6단계 `--bg-key "#FF00FF"` 로 따기 |
| 배경을 땄는데 가장자리에 분홍 테가 남는다 | 6단계 | `--bg-tol` 을 60 → 90 처럼 올린다. 그래도 남으면 `--outline` 으로 바깥 1px을 외곽선 색으로 덮는다 |
| 몸 안쪽 색까지 투명해졌다 | 6단계 | `--bg-tol` 을 낮추거나, 팔레트에서 먼 다른 키 색(#00FF00 등)으로 다시 생성 |
| 외곽선 두께·색이 프레임마다 다르다 | 6단계 | `--outline "[외곽선 색]"` 로 바깥 테두리 1px을 통째로 다시 칠한다 |
| 눈 하이라이트 같은 의도한 1px까지 지워졌다 | 6단계 | `fix ... --keep-isolated` 로 외톨이 제거를 끄고, `check` 의 3% 기준으로만 판정 |
| 프레임마다 캐릭터가 위아래·좌우로 흔들린다(지터) | 5단계 + `align` | 2차 호출로 격자 정리 후 `align --cell [W]x[H] --foot [y]` 로 발 선·가운데 고정 |
| 무기를 뻗는 프레임만 몸이 옆으로 밀린다 | `align` | 가운데 정렬은 무기까지 포함한 폭 기준이라 밀린다 → `align ... --keep-x` 로 세로(발 선)만 맞춘다 |
| 프레임 수·칸 배치가 요청과 다르다 | 1·5단계 | 자리표를 반드시 첨부하고, 2차 호출에 "칸 수 [N]개, [가로]x[세로] 배치, 칸마다 1개" 를 숫자로 다시 적는다 |
| 프레임마다 얼굴·옷이 달라진다 | 5단계 | 1차 결과 1장을 기준으로 2차 호출에서 "디자인·색·외곽선은 하나도 바꾸지 말고 배치만" 을 강조. 그래도 안 되면 기준 1장을 `sprite-gen-2d-sprite-atlas` 의 `base.png` 로 넣어 동작 행을 뽑는다 |
| 글자·로고·서명이 그려진다 | 4단계 | 금지어 줄에 "워터마크, 서명, 테두리 프레임" 추가 |
| 같은 세계관인데 그림체가 흔들린다 | 2단계 | 블록 문구를 프로젝트 내내 한 글자도 바꾸지 않는다. 바꿀 땐 새 프로젝트로 보고 기존 에셋을 다시 검사 |

## 활용 예시

- 인디 게임 1인 개발 중 주인공 걷기/공격 모션 시트가 필요할 때: 자리표 이미지로 격자를 먼저 잡고 → 고정 프롬프트 블록에 "16비트 RPG" 스타일을 채워 → 팔레트 12색을 그대로 붙여서 생성 → 파이썬으로 색·외곽선 교정 → 16색 이하·외톨이 3% 미만 확인 후 게임에 적용.
- 같은 세계관의 몬스터를 여러 장 뽑아야 할 때: 1번~4번 단계의 프롬프트 블록과 색 목록을 재사용하면 몬스터마다 그림체가 흔들리지 않음.
- 타일셋(배경 타일) 제작 시: 색 수 상한을 12색으로 낮춰 적용하고 동일한 QA 기준(팔레트 밖 0, 외톨이 3% 미만)으로 통과분만 선별.
- 타일은 칸 전체가 채워지므로 `fix` 에 `--bg-key`·`--outline` 을 빼고 `--grid`·`--palette` 만 쓴 뒤 `check --kind tile` 로 거릅니다.
- 아이콘 묶음: 자리표를 `--cols 8 --rows 4` 처럼 만들어 32개를 한 장에 뽑고, `fix` → `check --kind icon` 으로 12색 상한을 넘는 아이콘만 다시 뽑습니다.

## 💡 아이디어

- 이 7단계를 체크리스트 형태로 만들어 두면, 매번 새 캐릭터를 만들 때 프롬프트 블록과 색 목록만 교체하고 나머지 절차는 그대로 반복 가능.
- 파이썬 후처리 스크립트(색 고정·외톨이 제거·외곽선 재생성)를 한 번 만들어두면 이후 모든 생성물에 재사용 가능해 작업 시간이 크게 줄어듦.
- `check` 가 종료 코드로 통과/실패를 돌려주므로, 폴더 안 PNG를 전부 검사해 실패한 것만 목록으로 뽑는 반복문을 Claude Code에 짜 달라고 하면 대량 에셋도 한 번에 거를 수 있습니다.
- 여기서 정한 팔레트 헥스 목록을 `pixelfx-claude-code-pixel-art-effects` 의 `palette` 옵션(어두운색→밝은색 순으로 정렬)에 넣으면 캐릭터와 스킬 이펙트 색감이 한 세트로 맞습니다.

## 주의사항

- 원본 영상에 따르면 시트 1장당 약 2.75 크레딧이 소모됩니다. 사용 중인 AI 이미지 생성 도구의 크레딧 정책을 먼저 확인하세요.
- 색상 헥스코드는 영상 속 예시 그대로이며, 실제 프로젝트에서는 자신의 게임 아트 방향에 맞는 팔레트로 교체해야 합니다.
- 금지어(글자·로고·붉은 십자)는 예시이며, 프로젝트 성격에 따라 추가 금지어를 넣는 것이 안전합니다.
- 원문 일부 누락: 원본은 7단계 공식(인스타그램 캡션과 동일)만 공개했고, 영상 속 실제 프롬프트 블록 문구 전문과 후처리 파이썬 코드는 공개되지 않았습니다. 위 프롬프트 템플릿과 `pixelfix.py` 는 원문 단계·기준을 그대로 옮겨 이 문서에서 작성한 것입니다.
- `pixelfix.py` 의 외곽선은 바깥 테두리 1px을 외곽선 색으로 바꾸는 방식이라 캐릭터 크기는 그대로지만 가장 바깥 1px의 원래 색은 사라집니다. 두꺼운 외곽선이나 안쪽 선(팔과 몸 사이 등)은 다시 그리지 않습니다.
- 외톨이 제거는 8방향 이웃이 모두 다른 색인 픽셀을 지우므로, 눈 하이라이트·별빛 같은 의도된 1px 점도 지워질 수 있습니다(`--keep-isolated` 로 끄기).
- 팔레트 스냅은 디더링 없이 가장 가까운 색으로만 바꿉니다. 원본이 팔레트와 너무 다르면 명암이 뭉개지므로, 이 경우엔 스냅이 아니라 프롬프트(3단계)를 먼저 고칩니다.

## 출처

- [https://www.instagram.com/reel/De-4wK2B1bP/?psln=ZG1zbTRmaXlzeWEx](https://www.instagram.com/reel/De-4wK2B1bP/?psln=ZG1zbTRmaXlzeWEx)
