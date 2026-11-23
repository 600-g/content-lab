---
name: raycasting-ai-prompt-game-dev
description: 게임 개발에서 **레이캐스팅**(Raycasting) 개념을 AI 코딩 프롬프트에 정확히 녹이는 스킬이다. "선을 쏴서 뭐에 맞는지 묻는다"는 개념을 프롬프트에 넣으면 AI가 바로 실행 가능한 충돌 감지 코드를 생성한다.
origin: content-lab
created: 2026-11-02
grade: S
difficulty: 중급
category: 개발
ai_tools: ["도구무관"]
sources:
  - https://gamedev-cheatsheet.com/?fbclid=PAVERFWAVVJlVleHRuA2FlbQIxMABwZG9mAmZkaWQWURfgoS8BhnaY2diTHHJmXYnWV3VPG3NydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp4_1mg-eNyEGQ7EQJaiTgBWoux8D8-SCU-8XhNZ3WDC-rXeEULAvCVo5BV6g_aem_MsX9Uz53Sju-Qq8mDfiGDQ
---

# 레이캐스트로 충돌 감지하기

💡 게임 개발에서 **레이캐스팅**(Raycasting) 개념을 AI 코딩 프롬프트에 정확히 녹이는 스킬이다. "선을 쏴서 뭐에 맞는지 묻는다"는 개념을 프롬프트에 넣으면 AI가 바로 실행 가능한 충돌 감지 코드를 생성한다.

## 이게 뭔가요?

**레이캐스팅**(Raycasting)은 "선에게 무엇에 맞았는지 물어보는" 기법이다. 한 점에서 특정 방향으로 보이지 않는 선(ray)을 쏘아서, 그 선이 처음으로 닿는 물체를 찾아내는 방식이다.

레이캐스트의 결과값에는 세 가지 핵심 정보가 담긴다.
- **충돌 지점**(hit point) — 선이 물체에 맞은 정확한 좌표
- **거리**(distance) — 시작점부터 충돌 지점까지의 거리
- **표면 법선**(surface normal) — 충돌한 표면이 바라보는 방향 벡터

게임에서는 이 레이캐스트를 다음과 같은 상황에 쓴다.
- 히트스캔 총기 (총알이 즉시 도달하는 슈팅 게임의 명중 판정)
- 시야 판정 (라인 오브 사이트, 적이 플레이어를 볼 수 있는지 체크)
- 마우스 피킹 (화면의 커서 위치로 3D 공간의 물체를 선택)
- 바닥 체크 (캐릭터가 땅에 붙어있는지 확인)

Unity, Unreal, Godot 등 게임 엔진을 다루는 코딩 중 **Claude Code, Cursor, Codex, GPT** 등 AI 코딩 도구에 "레이캐스트"라는 정확한 용어와 그 구성 요소(시작점, 방향, 최대 거리, 레이어 마스크, 충돌 결과)를 명시해서 프롬프트를 작성하면, AI가 모호하게 짐작하지 않고 정확한 충돌 감지 로직을 바로 작성해준다.

## 따라하기

1. 레이캐스트가 필요한 상황을 정의한다 — 예: 총기 발사, 시야 체크, 바닥 감지 등
2. 아래 프롬프트 템플릿을 AI 코딩 도구(Claude Code, Cursor, Codex, GPT 등)에 그대로 입력한다.

```
Use a raycast for hit detection: cast from the muzzle along the aim direction with a max distance of 100 units and a layer mask that skips the shooter, take the closest hit, and use its point and surface normal to place the impact effect.
```

3. 프롬프트의 각 요소를 자신의 상황에 맞게 바꾼다.
   - `muzzle` (시작점) → 총구, 카메라, 캐릭터 발밑 등 원하는 시작 위치
   - `aim direction` (방향) → 조준 방향, 캐릭터 시야 방향, 아래 방향(바닥 체크) 등
   - `max distance of 100 units` (최대 거리) → 게임 스케일에 맞는 값으로 조정
   - `layer mask that skips the shooter` (레이어 마스크) → 쏘는 주체 자신을 충돌 대상에서 제외하는 설정
   - `closest hit` (가장 가까운 충돌) → 여러 물체를 뚫고 지나가야 하면 전체 히트 리스트 요청으로 변경
   - `point and surface normal` (충돌 지점·표면 법선) → 이펙트 배치, 데칼 회전 등에 활용할 결과값

4. AI가 생성한 코드에서 레이어 마스크 설정이 실제 프로젝트의 레이어 이름과 일치하는지 확인한다.

## 활용 예시

- **FPS 총기 명중 판정**: "총구에서 조준 방향으로 100유닛까지 레이캐스트를 쏘고, 쏘는 사람은 제외하고, 가장 가까운 충돌점에 탄착 이펙트를 표면 법선 방향으로 띄워줘" → AI가 즉시 Unity C# 또는 Unreal Blueprint/C++ 코드로 변환해준다.
- **AI 적 시야 판정**: "적 캐릭터의 눈 위치에서 플레이어 방향으로 레이캐스트를 쏘고, 장애물에 막히면 플레이어를 못 본 것으로 처리해줘" → 시야 차단(line of sight) 로직을 바로 생성.
- **캐릭터 바닥 체크**: "캐릭터 발밑에서 아래 방향으로 짧은 레이캐스트를 쏘고, 땅 레이어에 맞으면 isGrounded를 true로 설정해줘" → 점프/착지 판정 코드 생성.

## 주의사항

- 레이어 마스크를 지정하지 않으면 자기 자신의 콜라이더에 레이캐스트가 맞아 오작동할 수 있다 — 프롬프트에 항상 "쏘는 주체를 제외"하는 조건을 넣는다.
- 최대 거리를 명시하지 않으면 AI가 임의의 값(무한대 또는 너무 짧은 값)을 넣을 수 있으니 게임 스케일에 맞는 구체적인 수치를 프롬프트에 넣는다.

## 출처

- [https://gamedev-cheatsheet.com/?fbclid=PAVERFWAVVJlVleHRuA2FlbQIxMABwZG9mAmZkaWQWURfgoS8BhnaY2diTHHJmXYnWV3VPG3NydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp4_1mg-eNyEGQ7EQJaiTgBWoux8D8-SCU-8XhNZ3WDC-rXeEULAvCVo5BV6g_aem_MsX9Uz53Sju-Qq8mDfiGDQ](https://gamedev-cheatsheet.com/?fbclid=PAVERFWAVVJlVleHRuA2FlbQIxMABwZG9mAmZkaWQWURfgoS8BhnaY2diTHHJmXYnWV3VPG3NydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp4_1mg-eNyEGQ7EQJaiTgBWoux8D8-SCU-8XhNZ3WDC-rXeEULAvCVo5BV6g_aem_MsX9Uz53Sju-Qq8mDfiGDQ)
