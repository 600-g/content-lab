---
name: claude-watch-youtube-video-skill
description: 이 스킬은 유튜브 영상이나 로컬 영상 파일을 **장면 사진과 자막**으로 변환해 클로드에게 건네주는 **watch** 플러그인입니다. 클로드 코드에서 `/watch` 명령으로 영상 내용을 시간대별로 질문하고 답을 받을 수 있습니다.
origin: content-lab
created: 2026-11-15
grade: S
difficulty: 중급
category: 개발
ai_tools: ["Claude", "Claude Code", "Gemini"]
sources:
  - https://dasikyeo.com/guides/claude-video-watch-skill?fbclid=PAVERFWAVmm1BleHRuA2FlbQIxMABwZG9mAmZkaWQWUSQ-B_GBtu9KeVilpa9Iswks_gDH-HNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp9I86RDbyzXm13oPt0N_q9ZWOEkg5jHI46rBjTrYtyVVbAv_1Y9CjvJ054hY_aem_ND-q4jo7BT1AjOEmvN224Q
---

# 유튜브 영상 클로드에게 보여주기

💡 이 스킬은 유튜브 영상이나 로컬 영상 파일을 **장면 사진과 자막**으로 변환해 클로드에게 건네주는 **watch** 플러그인입니다. 클로드 코드에서 `/watch` 명령으로 영상 내용을 시간대별로 질문하고 답을 받을 수 있습니다.

## 이게 뭔가요?

클로드는 기본적으로 영상을 직접 볼 수 없어요. **watch**는 이 한계를 채워주는 무료 오픈소스 플러그인(MIT 라이선스)으로, 유튜브 주소나 내 컴퓨터에 있는 영상 파일을 주면 시간이 찍힌 장면 사진과 자막을 뽑아 클로드에게 건네줍니다. 클로드는 이 자료를 보고 질문에 답하는 방식이에요.

영상을 보는 방법은 두 가지로 나뉩니다.

- **제미나이로 보기**: 무료 Google AI Studio 키를 넣으면 구글의 영상 모델이 그림과 소리를 통째로 보고 시간이 찍힌 답을 돌려줍니다. 유튜브 주소라면 따로 설치할 게 없지만, 대신 영상이 구글 서버로 넘어간다는 점을 기억하세요.
- **내 컴퓨터에서 보기**: API 키 없이 FFmpeg와 yt-dlp로 장면 사진과 자막을 직접 추출합니다. 비공개 영상이거나 외부로 내보내고 싶지 않은 영상이면 이 방식을 씁니다.

watch는 **클로드 코드에서만** 동작해요. 데스크톱 앱의 Code 탭, VS Code, 터미널이 여기에 포함되고, 일반 클로드 채팅창과 Cowork에서는 작동하지 않는다고 공식 README에 명시되어 있습니다.

💰 유료 필요: 클로드 코드(유료 요금제 또는 Console API 계정)
✅ 무료 대안: watch 플러그인 자체는 무료(MIT). 영상을 보는 방식도 무료 Google AI Studio 키(제미나이) 또는 키 없는 로컬 분석(FFmpeg+yt-dlp) 중 선택 가능

## 따라하기

### 1. watch 플러그인 설치 — 데스크톱 앱(Code 탭)

1. 왼쪽 메뉴에서 **Customize**를 누르고 **Plugins**를 고릅니다.
2. **Add** → **Add marketplace** → **Add from a repository**를 누릅니다.
3. **URL** 칸에 아래 주소를 붙여넣고 **Sync**를 누릅니다.

```
https://github.com/bradautomates/claude-video
```

4. 추가된 목록에서 **Watch**를 찾아 설치합니다. 목록만 추가하고 설치를 안 하면 쓸 수 없습니다.

### 2. watch 플러그인 설치 — 터미널 / VS Code

입력창에 아래 두 줄을 하나씩 넣습니다.

```
/plugin marketplace add bradautomates/claude-video
/plugin install watch@claude-video
```

안내 문구가 나오면 따라 하고, 그래도 안 보이면 새 세션을 엽니다. 공식 문서 기준으로 이미 열린 세션에서는 아래 명령으로 바로 불러올 수도 있습니다.

```
/reload-plugins
```

설치가 성공하면 입력창에 `/watch`를 쳤을 때 `/watch:watch`가 자동완성 목록에 뜹니다.

### 3. 로컬 분석용 도구 설치 (선택)

내 컴퓨터에서 보는 방식을 쓰려면 Python 3.10 이상, FFmpeg, yt-dlp가 필요하고, 유튜브 영상을 다룰 때는 Deno도 있어야 합니다. Python은 python.org에서 따로 설치하고, 윈도우에서는 공식 README에 나온 아래 명령을 씁니다.

```
winget install --id Gyan.FFmpeg --exact
winget install --id yt-dlp.yt-dlp --exact
winget install --id DenoLand.Deno --exact
```

뭐가 빠졌는지 모르겠으면 클로드에게 아래 문장을 그대로 맡기면 됩니다.

```
Use the watch skill's bundled setup.py to check dependencies in this session.
Tell me which tools are missing and help me install them here.
```

### 4. 첫 영상 보여주기

watch를 처음 부르면 영상을 보는 방법을 물어봅니다. 제미나이를 고르면 키를 받는 주소(aistudio.google.com/apikey)를 알려줍니다. 키는 채팅창에 바로 붙여넣거나, 클로드가 열어주는 설정 파일(`~/.config/watch/.env`)의 `GEMINI_API_KEY=` 뒤에 직접 붙여넣고 저장하면 됩니다. 키 없이 로컬 분석으로 가려면 `local`을 고릅니다.

설정이 끝나면 영상 주소와 질문을 함께 넣습니다. 아래에서 꺾쇠(`< >`) 안의 내용만 실제 영상 주소와 질문으로 바꾸세요.

```
/watch <유튜브 영상 주소> <이 영상에서 가르치는 방법을 단계별로, 시간과 함께 정리해 줘>
```

성공하면 시간이 찍힌 요약이 나옵니다. 제미나이로 봤다면 `Answer (from Gemini)` 아래에 답이 붙어 옵니다.

### 5. 긴 영상은 구간을 잘라서 보기

10분 아래 영상이거나 구간을 좁혀 줄 때 가장 정확하다고 README에 적혀 있습니다. 긴 강의는 필요한 부분만 잘라서 보여주세요.

```
/watch <유튜브 영상 주소> --start <12:30> --end <25:00>
```

## 활용 예시

- 유튜브에 올라온 10분짜리 툴 사용법 강의 주소를 `/watch` 명령에 넣고 "이 영상에서 가르치는 방법을 단계별로, 시간과 함께 정리해 줘"라고 물으면 → 클로드가 시간대별 단계 요약을 돌려줍니다.
- 1시간짜리 컨퍼런스 영상 중 12분 30초~25분 구간만 다루고 싶다면 `--start 12:30 --end 25:00` 옵션을 붙여서 → 해당 구간만 정확하게 분석된 답을 받습니다.
- 외부로 내보내고 싶지 않은 사내 교육 영상이라면 설정 단계에서 `local`을 선택해 → API 키 없이 FFmpeg·yt-dlp만으로 로컬에서 장면 사진과 자막을 추출합니다.

## 주의사항

- watch는 **클로드 코드에서만** 동작합니다. 일반 클로드 채팅창이나 Cowork에서는 설치해도 작동하지 않습니다.
- 제미나이로 보는 방식은 영상이 구글 서버로 전송됩니다. 비공개 영상이나 외부 반출이 꺼려지는 영상은 `local` 방식을 쓰세요.
- 유튜브 영상을 로컬 방식으로 분석하려면 Python, FFmpeg, yt-dlp 외에 Deno도 추가로 필요합니다.
- 긴 영상을 통째로 넣으면 정확도가 떨어질 수 있으니 `--start`/`--end` 옵션으로 구간을 좁히는 것이 좋습니다.
- 이 가이드의 원문 중 "영상 하나를 스킬로 저장하기", "강의 종류별 활용 프롬프트", "영상 여러 개 쌓기" 부분은 이메일 등록 후에만 열리는 콘텐츠로 잠겨 있어 이번 수집에는 포함하지 못했습니다.

## 출처

- [https://dasikyeo.com/guides/claude-video-watch-skill?fbclid=PAVERFWAVmm1BleHRuA2FlbQIxMABwZG9mAmZkaWQWUSQ-B_GBtu9KeVilpa9Iswks_gDH-HNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp9I86RDbyzXm13oPt0N_q9ZWOEkg5jHI46rBjTrYtyVVbAv_1Y9CjvJ054hY_aem_ND-q4jo7BT1AjOEmvN224Q](https://dasikyeo.com/guides/claude-video-watch-skill?fbclid=PAVERFWAVmm1BleHRuA2FlbQIxMABwZG9mAmZkaWQWUSQ-B_GBtu9KeVilpa9Iswks_gDH-HNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp9I86RDbyzXm13oPt0N_q9ZWOEkg5jHI46rBjTrYtyVVbAv_1Y9CjvJ054hY_aem_ND-q4jo7BT1AjOEmvN224Q)
