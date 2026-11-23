---
name: atticus-mac-voice-assistant-setup
description: 이 스킬은 macOS 26 이상에서 **Claude** 기반 오픈소스 음성 비서 **아티커스(Atticus)**를 설치하고, 단축키를 누른 채 영어로 말해 앱 실행·창 이동·파일 검색을 자동으로 수행하도록 세팅하는 스킬입니다.
origin: content-lab
created: 2026-11-02
grade: A
difficulty: 중급
category: 자동화
ai_tools: ["Claude", "Claude Code"]
sources:
  - https://lazyowen.com/guides/atticus-mac-voice-assistant-setup?fbclid=PAVERFWAVUUHdleHRuA2FlbQIxMABwZG9mAmZkaWQWURYs0n3rRE8hXw1NFLB_dZgyUarAqHNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp2gkK4qXkS9PhNYr2TANco6CLaEsEjjbLazUt021a8zrK7q76-g-ry54JtEd_aem_dS4nmrwSVU5g-iWMuatOpg
---

# 아티커스로 음성 맥 제어하기

💡 이 스킬은 macOS 26 이상에서 **Claude** 기반 오픈소스 음성 비서 **아티커스(Atticus)**를 설치하고, 단축키를 누른 채 영어로 말해 앱 실행·창 이동·파일 검색을 자동으로 수행하도록 세팅하는 스킬입니다.

## 이게 뭔가요?

**아티커스(Atticus)**는 맥용 자비스를 표방하는 **무료 오픈소스(MIT 라이선스)** 음성 비서 앱입니다. 단축키를 누른 채 영어로 한마디 말하면 앱을 열고, 창을 옮기고, 파일을 찾아 주는 식으로 맥을 손이 아니라 말로 제어하게 해 줍니다.

작동 방식은 **Claude Code**를 거쳐 AI 모델에 명령을 전달하는 구조입니다. 기본 연결 방식은 **Claude Pro 또는 Max 구독 + Claude Code**이며, 대신 Devin(데빈)·Pi(파이) 같은 다른 AI 서비스나 내 맥에서 직접 돌리는 로컬 모델로도 연결할 수 있습니다.

- 💰 유료 필요: Claude Pro 또는 Max 구독 (기본 AI 연결 방식)
- ✅ 무료 대안: 원문에 따르면 Devin·Pi, 또는 **로컬 모델**(예: Ollama 류)로 연결하면 별도 구독 없이도 사용 가능하다고 언급됨. 단, 로컬 모델 연결 시에도 Claude Code 자체는 설치되어 있어야 합니다.

용어 정리:
- **클로드 코드(Claude Code)**: 앤트로픽이 만든 AI 코딩 도구. 아티커스는 이 도구를 거쳐 Claude를 사용합니다.
- **커맨드라인 도구**: 앱을 만들 때 필요한 애플 기본 개발 도구.
- **터미널**: 글자로 명령을 입력해 맥을 다루는 기본 앱.

## 따라하기

1. **사전 준비물 확인**
   - macOS 버전: 사과 메뉴 → "이 Mac에 관하여"에서 **macOS 26 이상**인지 확인
   - AI 연결 준비: 기본은 **Claude Pro 또는 Max 구독 + Claude Code**. 대안으로 Devin, Pi, 또는 로컬 모델 사용 가능
   - **애플 커맨드라인 도구**: 설치돼 있지 않으면 다음 단계에서 자동으로 설치 창이 뜸

2. **클로드 코드 먼저 설치**
   - 클로드 코드가 아직 없다면 반드시 먼저 설치합니다.
   - 로컬 모델로 연결할 계획이라도 클로드 코드는 필요합니다.

3. **터미널 열기**
   - `⌘ command` + `space` 를 눌러 스팟라이트를 열고 "터미널"을 검색해 실행

4. **설치 명령 실행**
   - 원문 가이드에서는 "터미널에서 실행:" 바로 아래에 맥 버전을 확인하고 아티커스를 내려받아 앱으로 만든 뒤 바로 여는 명령 한 줄을 붙여넣으라고 안내하지만, 해당 명령어 원문 텍스트는 이메일 등록 후 공개되는 유료 구간에 있어 이 소스에는 노출되어 있지 않습니다. 붙여넣은 뒤 `return` 을 누르면 설치가 진행되고, 끝나면 아티커스 셋업 창이 저절로 열립니다.
   - 명령어가 필요하면 공식 가이드(lazyowen.com)에서 이메일 등록 후 전체 명령어를 받아야 합니다.

5. **버전 오류 대처**
   - "Atticus needs macOS 26 or later." 메시지가 뜨면 맥 버전이 낮다는 뜻입니다.
   - 커맨드라인 도구 설치 창이 뜨면 "설치"를 누르고, 완료 후 같은 명령을 한 번 더 붙여넣습니다.

6. **셋업 창에서 권한 허용**
   - 셋업 창이 먼저 AI 연결(기본 Claude 구독) 로그인 여부를 확인합니다. 로그인이 안 돼 있으면 여기서 로그인
   - 권한 목록에서 **Microphone(마이크)**, **Speech Recognition(음성 인식)**을 차례로 허용
   - **Accessibility(손쉬운 사용)**는 시스템 설정 → 개인정보 보호 및 보안 → 손쉬운 사용에서 아티커스 스위치를 직접 켜야 함
   - 화면을 보고 답하게 하려면 **Screen Recording**도 허용

7. **첫 음성 명령 테스트**
   - 단축키 `⌃ control` + `⌥ option` + `space` 를 누른 **채로** "Open Calculator"라고 말하고 손을 뗍니다.
   - 계산기가 열리면 세팅이 끝난 것입니다. 이후 아티커스는 메뉴 막대에 상주하며 맥을 켤 때마다 자동 실행됩니다.

## 활용 예시

- 단축키를 누른 채 "Open Calculator"라고 말하기 → 계산기 앱이 열림 (셋업 완료 확인용 첫 테스트)
- 단축키를 누른 채 "Open Safari"라고 말하기 → Safari가 열림 (일반적인 짧은 영어 명령 사용 예)
- "When I say focus mode, close Slack and open my to-do list."라고 한 번 말해 두기 → 이후부터는 "focus mode" 두 단어만 말하면 Slack을 닫고 할 일 목록을 여는 동일한 동작이 실행됨 (나만의 단축어 등록)

## 주의사항

- ❌ 단축키를 한 번 톡 누르고 말하기 / ✅ 단축키를 **누른 채로** 말하고, 말이 끝나면 손 떼기 — 누르는 방식을 혼동하면 명령이 인식되지 않습니다.
- 음성 명령은 **영어로만** 인식됩니다. "Open Safari"처럼 짧은 영어 문장으로 말해야 합니다.
- 반응이 없을 때는 시스템 설정 → 개인정보 보호 및 보안에서 아티커스의 마이크·음성 인식·손쉬운 사용 권한이 켜져 있는지 확인하세요.
- 꾹 누르기가 불편하면 아티커스 설정 → General → Shortcut behavior에서 **Press to toggle**로 바꿀 수 있습니다. 한 번 눌러 시작하고, 다시 눌러 명령을 보냅니다.
- 파일 삭제, 메일 보내기, 결제처럼 되돌리기 어려운 작업은 아티커스가 실행 전에 먼저 확인을 묻습니다.
- 설치 명령어 원문 자체는 이 소스에 공개되어 있지 않으므로, 실제 설치 시에는 공식 가이드에서 이메일 등록 후 전체 명령을 확인해야 합니다.

## 출처

- [https://lazyowen.com/guides/atticus-mac-voice-assistant-setup?fbclid=PAVERFWAVUUHdleHRuA2FlbQIxMABwZG9mAmZkaWQWURYs0n3rRE8hXw1NFLB_dZgyUarAqHNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp2gkK4qXkS9PhNYr2TANco6CLaEsEjjbLazUt021a8zrK7q76-g-ry54JtEd_aem_dS4nmrwSVU5g-iWMuatOpg](https://lazyowen.com/guides/atticus-mac-voice-assistant-setup?fbclid=PAVERFWAVUUHdleHRuA2FlbQIxMABwZG9mAmZkaWQWURYs0n3rRE8hXw1NFLB_dZgyUarAqHNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp2gkK4qXkS9PhNYr2TANco6CLaEsEjjbLazUt021a8zrK7q76-g-ry54JtEd_aem_dS4nmrwSVU5g-iWMuatOpg)
