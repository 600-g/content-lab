---
name: digimon-pose-derive
description: 자세 프레임이 4장뿐인 도트(타임 스트레인저 등)를 원본 디지몬(DMC·웹디)들의 자세 패턴 규칙에 맞춰 걷기·서기·화남·공격·먹기·거절·수면·아픔 12자세 시트로 새로 찍어내는 파이썬 스크립트와 규칙표. 원본 시트가 없는 종에만 쓴다.
origin: content-lab
created: 2026-11-15
grade: A
category: 디자인
difficulty: 중급
ai_tools: ["Claude", "Claude Code"]
sources:
  - 600-g/ts-ref derived/derive.py (2026-10-17, 600g 승인)
  - 600-g/digipet tools/derive_poses.py · docs/skills/sprite-pose-derive.md
---

# 디지몬 도트 12자세 파생 (4프레임 → DMC 12자세)

## 이게 뭔가요?

도트가 4프레임(대기 2장·공격 1장·웅크림 1장)밖에 없는 디지몬을 바탕화면 펫·다마고치에 넣으려면 걷기·먹기·수면·아픔 같은 자세가 더 필요하다. 이 스킬은 원본 디지몬 시트(디지털 몬스터 COLOR·웹디 12프레임)의 자세 패턴을 규칙으로 뽑아, 4프레임만으로 12자세 시트를 **새로 그리지 않고 변형만으로** 만든다. DigiPet 에서 타임 스트레인저 도트 43종에 적용해 600g 이 승인한 방식이다.

![원본 4프레임 | 파생 12프레임](preview.png)

## 언제 쓰나요?
- 원본 시트가 없는 종을 로스터에 넣을 때만. 원본 시트가 있으면 반드시 원본을 쓴다.
- 입력: 가로 4프레임 스트립(기본 16×16). f0 대기1 · f1 대기2 · f2 공격/입 벌림 · f3 웅크림.

## 규칙표 (출력 12프레임 = DMC 배열)
| # | 자세 | 만드는 법 |
|---|---|---|
| 0·1 | 걷기 | f0, f1 |
| 2 | 서기 | f0 |
| 3 | 화남 | f2 |
| 4 | 공격 | f2 를 앞(왼쪽)으로 1px |
| 5·6 | 먹기 | f2(입 벌림) → f0 을 발 고정·위 1줄 눌림(씹기) |
| 7 | 거절(사망은 회색) | f0 좌우 반전 |
| 8·9 | 수면 | f3 1줄 눌림 / f3, 둘 다 밝기 55% |
| 10·11 | 아픔 | f3 채도 25% + 초록(90,150,90) 25%, 11 은 아래로 1px |

- 방향 통일: 원본(DMC)은 왼쪽을 본다. f2 무게중심이 f0 보다 오른쪽으로 0.15px 넘게 쏠리면 4프레임 전부 좌우 반전 후 파생.
- 크기 변형은 NEAREST 만, 색 변형은 알파 유지. 새 픽셀을 그려 넣지 않는다.

행동 프로필(게임에서 프레임 순서):
```json
{"angry":[3,0,3,1],"attack":[1,4],"battleWalking":[0,1],"dead":[7],"eating":[5,6],"happy":[2,0,2,1],
 "hatching":[0,1],"hatchingFinal":[2],"refuse":[7,0],"sick":[10,11],"sleeping":[8,9],"standing":[2],
 "training":[1,4],"walking":[0,1,0,1,0,1,0,1,2]}
```

## 스크립트
`python3 derive_poses.py strip.png out.png --json meta.json` (`--fw 16`, `--no-mirror`)

```python
import sys, json, argparse
from PIL import Image, ImageOps, ImageEnhance

# 우리 게임(Pet.A) 행동 → 시트 프레임 번호 (웹디 DMC 12프레임 프로필과 동일)
PROF = {"angry":[3,0,3,1],"attack":[1,4],"battleWalking":[0,1],"dead":[7],"eating":[5,6],"happy":[2,0,2,1],
        "hatching":[0,1],"hatchingFinal":[2],"refuse":[7,0],"sick":[10,11],"sleeping":[8,9],"standing":[2],
        "training":[1,4],"walking":[0,1,0,1,0,1,0,1,2]}

def frames(strip, fw):
    s = Image.open(strip).convert('RGBA'); n = s.width // fw
    if n < 4: sys.exit(f'프레임이 4개 미만({n})')
    return [s.crop((i*fw, 0, i*fw+fw, s.height)) for i in range(4)]

def cx(im):                       # 불투명 픽셀 무게중심 x
    a = im.getchannel('A'); pts = [(x, y) for x in range(im.width) for y in range(im.height) if a.getpixel((x, y)) > 0]
    return sum(x for x, _ in pts) / (len(pts) or 1)

def shift(im, dx, dy=0):          # 프레임 안에서 dx,dy 픽셀 이동(잘림 허용)
    o = Image.new('RGBA', im.size); o.alpha_composite(im, (max(dx,0), max(dy,0)), (max(-dx,0), max(-dy,0))); return o

def squash(im, k=1):              # 발 고정, 위에서 k줄 눌림 — 씹기·숨쉬기
    bb = im.getbbox() or (0, 0, im.width, im.height); h = bb[3]-bb[1]
    c = im.crop(bb).resize((bb[2]-bb[0], max(1, h-k)), Image.NEAREST)
    o = Image.new('RGBA', im.size); o.alpha_composite(c, (bb[0], bb[3]-c.height)); return o

def tone(im, f):                  # 알파 유지한 채 색만 변환
    r, g, b, a = im.split(); o = f(Image.merge('RGB', (r, g, b))).convert('RGBA'); o.putalpha(a); return o
dark = lambda im: tone(im, lambda x: ImageEnhance.Brightness(x).enhance(.55))                       # 수면: 55% 밝기
sick = lambda im: tone(im, lambda x: Image.blend(ImageEnhance.Color(x).enhance(.25), Image.new('RGB', x.size, (90,150,90)), .25))  # 아픔: 채도 25% + 초록 25%

def derive(strip, fw=16, detect_mirror=True):
    f = frames(strip, fw)
    right = detect_mirror and (cx(f[2]) - cx(f[0]) > 0.15)   # 공격 프레임이 오른쪽으로 쏠리면 오른쪽을 보는 원본
    if right: f = [ImageOps.mirror(x) for x in f]            # 기준 = 왼쪽 보기(DMC)
    fwd = -1                                                  # 앞(왼쪽)으로 1px
    seq = [f[0], f[1], f[0],                 # 0·1 걷기, 2 서기
           f[2],                             # 3 화남
           shift(f[2], fwd),                 # 4 공격(앞으로 1px)
           f[2], squash(f[0]),               # 5·6 먹기(입 벌림 → 씹기)
           ImageOps.mirror(f[0]),            # 7 거절(고개 돌림) — 사망은 7 을 회색 톤으로(dead_tone)
           dark(squash(f[3], 1)), dark(f[3]),  # 8·9 수면(숨쉬기)
           sick(f[3]), sick(shift(f[3], 0, 1))]  # 10·11 아픔(1px 들썩)
    fh = f[0].height
    sh = Image.new('RGBA', (fw*12, fh))
    for i, x in enumerate(seq): sh.alpha_composite(x, (i*fw, 0))
    return sh, {'fw': fw, 'fh': fh, 'n': 12, 'mirrored': right, 'prof': PROF, 'dead_tone': 'gray'}

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('strip'); ap.add_argument('out')
    ap.add_argument('--fw', type=int, default=16); ap.add_argument('--json'); ap.add_argument('--no-mirror', action='store_true')
    a = ap.parse_args()
    sh, meta = derive(a.strip, a.fw, not a.no_mirror); sh.save(a.out)
    if a.json: json.dump(meta, open(a.json, 'w'), ensure_ascii=False, indent=1)
    print(a.out, sh.size, 'mirrored' if meta['mirrored'] else '')
```

## 검수
원본 4프레임 | 파생 12프레임을 ×4 확대해 한 장에 붙여, 바닥선이 맞는지·공격이 1px 나갔는지·수면/아픔 톤이 다른 원본 종과 비슷한지 본다. 규칙을 바꿀 땐 샘플을 먼저 보여 주고 승인받는다.
