---
name: craft-anything-ai-app-clone
description: 이 스킬은 웹사이트 주소나 내 컴퓨터 프로그램을 넣으면 **Craft Anything**이 화면을 보고 비슷하게 따라 만든 뒤 원하는 대로 **색상·레이아웃을 바꿔 주는** 무료 복제 앱 사용법입니다.
origin: content-lab
created: 2026-11-16
grade: S
difficulty: 중급
category: 개발
ai_tools: ["Claude", "Claude Code"]
sources:
  - https://moodmode.ai/column/craft-anything-copy-app-guide?fbclid=PAVERFWAVmscZleHRuA2FlbQIxMABwZG9mAmZkaWQWUSRaRM5XN98OP4NXgsaAv55CJARQiXNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABpyG4JgXwuDI2Ke-t5LQrAyezIDNZAMf8Ui34lyQUZ7hwkTxbHqfDBORuAxTb_aem_WweVNVpqzTl76cJqZPzCCg
---

# 웹·앱 화면을 AI로 복제

💡 이 스킬은 웹사이트 주소나 내 컴퓨터 프로그램을 넣으면 **Craft Anything**이 화면을 보고 비슷하게 따라 만든 뒤 원하는 대로 **색상·레이아웃을 바꿔 주는** 무료 복제 앱 사용법입니다.

## 이게 뭔가요?

**Craft Anything**은 웹사이트 주소나 내 컴퓨터에 있는 프로그램을 입력하면, AI가 화면 구성을 분석해서 비슷하게 따라 만든 뒤 내가 원하는 대로 색상이나 동작을 바꿔 주는 무료 앱입니다. 아직 초기 시험(early access) 버전이라 작업 중간에 멈추는 경우가 있을 수 있어요.

설치와 실행은 직접 터미널을 다루지 않아도 됩니다. **클로드 데스크탑 앱의 Code 탭**처럼 내 컴퓨터 파일을 읽고 쓸 수 있는 AI에게 설치 요청 프롬프트를 그대로 넘기면, AI가 공식 설치 안내를 읽고 자동으로 설치해 줍니다. 현재는 **클로드 연결을 먼저 지원**하며, 앱 자체는 무료지만 연결하는 AI(클로드 등)의 이용 조건과 비용은 별도로 적용됩니다.

💰 유료 필요: 설치를 맡기는 AI가 클로드 Max 같은 유료 플랜이면 더 안정적으로 동작
✅ 무료 대안: 클로드 무료 플랜이나 파일 접근이 가능한 다른 무료 AI 도구로도 설치 요청 가능 (공식 지원은 클로드 기준)

## 따라하기

### 1. 설치는 AI에게 맡기세요

클로드 데스크탑 앱의 Code 탭처럼 내 컴퓨터 파일을 다룰 수 있는 AI에게 아래 요청을 그대로 붙여 넣으세요.

```
https://github.com/storytold/craft-anything
공식 설치 안내를 읽고 내 컴퓨터에 맞게 설치해 줘. 먼저 공식 앱 설치 파일과 만들기에 필요한 AI 연결 상태를 확인해 줘. 결제나 로그인, 비밀번호 입력이 필요하면 멈추고 알려 줘. 설치 뒤 앱을 열고 내가 소유하거나 사용 허락받은 주소로 시험해서 결과까지 확인해 줘. 기존 파일은 지우지 마.
```

AI가 설치 파일과 AI 연결 상태를 먼저 확인하고, 결제·로그인·비밀번호 입력이 필요한 단계가 나오면 멈추고 알려주도록 설계된 프롬프트입니다. 기존 파일을 지우지 않도록 명시했기 때문에 안전하게 맡길 수 있어요.

### 2. 웹사이트나 프로그램을 고르세요

- 웹사이트를 복제하려면 **주소(URL)**를 넣습니다.
- 내 컴퓨터 프로그램을 복제하려면 **앱을 선택**합니다.
- 바꾸고 싶은 점을 짧은 문장으로 적고 시작합니다.

예를 들어 계산기 앱을 고른 뒤 아래처럼 요청할 수 있습니다.

```
연산 버튼은 보라색, 숫자 버튼은 민트색으로 바꾸고 브라우저에서 실행되게 해 줘.
```

### 3. 결과는 직접 눌러 보세요

진행 순서는 **살펴보기 → 만들기 → 비교 → 완성**입니다. 앱이 원본과 비교해 자동으로 점수를 매겨 주지만, 점수만 믿지 말고 직접 메뉴와 버튼을 눌러서 실제로 동작하는지 확인해야 합니다. 처음 실행 시 브라우저를 못 찾고 멈추는 경우가 있는데, 이때는 설정의 **엔진** 항목에서 브라우저 경로를 직접 지정하면 해결됩니다.

## 활용 예시

- **네이버 첫 화면 복제**: 주소를 넣으면 검색창과 메뉴가 있는 화면이 그대로 재현됨 → 사진과 로고 영역은 빈 칸으로 대체됨 → 앱이 자체 평가한 원본 대비 일치율은 약 66%
- **맥 계산기 색상 변경**: "연산 버튼은 보라색, 숫자 버튼은 민트색으로 바꾸고 브라우저에서 실행되게 해 줘"라고 요청 → 보라색·민트색 버튼으로 바뀐 계산기가 브라우저에서 실제로 동작 → 7×8을 눌렀을 때 56이 정상적으로 출력됨

## 주의사항

- 개인용·학습용으로만 사용하세요. 다른 회사 서비스를 그대로 베껴서 공개하거나 판매하면 안 됩니다.
- 따라 만든 화면은 겉모양과 버튼 동작까지만 재현됩니다. 검색·로그인 같은 실제 서버 기능은 연결되지 않습니다.
- 앱 자체는 무료지만 연결하는 AI(클로드 등)의 이용 조건과 비용은 별도로 적용되며, 현재는 클로드 연결을 먼저 지원합니다.
- 내가 소유하거나 사용 허락을 받은 주소에서만 시험하세요.

## 출처

- [https://moodmode.ai/column/craft-anything-copy-app-guide?fbclid=PAVERFWAVmscZleHRuA2FlbQIxMABwZG9mAmZkaWQWUSRaRM5XN98OP4NXgsaAv55CJARQiXNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABpyG4JgXwuDI2Ke-t5LQrAyezIDNZAMf8Ui34lyQUZ7hwkTxbHqfDBORuAxTb_aem_WweVNVpqzTl76cJqZPzCCg](https://moodmode.ai/column/craft-anything-copy-app-guide?fbclid=PAVERFWAVmscZleHRuA2FlbQIxMABwZG9mAmZkaWQWUSRaRM5XN98OP4NXgsaAv55CJARQiXNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABpyG4JgXwuDI2Ke-t5LQrAyezIDNZAMf8Ui34lyQUZ7hwkTxbHqfDBORuAxTb_aem_WweVNVpqzTl76cJqZPzCCg)
