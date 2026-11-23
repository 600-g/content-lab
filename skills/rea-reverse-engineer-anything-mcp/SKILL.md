---
name: rea-reverse-engineer-anything-mcp
description: **REA**는 네이티브 바이너리, JS/Electron 앱, .NET, 웹사이트, APK 등을 AI 에이전트(Claude Code, Cursor, Codex 등)에 **MCP**로 연결해 역공학하는 오픈소스 도구다. 다른 앱의 기능을 코드 없이 분석하고 증거와 함께 설명받아 내 프로젝트에 재현할 수 있다.
origin: content-lab
created: 2026-10-15
grade: A
difficulty: 고급
category: 개발
ai_tools: ["Claude", "Claude Code", "Cursor", "Codex"]
sources:
  - https://github.com/morluto/rea?fbclid=PAVERFWAU9OY9leHRuA2FlbQIxMABwZG9mAmZkaWQWUQU0zuMurtOjaye3NCzI71I2XTLBdHNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp8a00wrDukbF7hrcxR3sAzsqP-pp0nCmtksBoX0ymalUYa2KP9ugLlkEpk1V_aem_p4SSqSN6-O0AK7L27EtSAg
---

# AI 에이전트로 앱 역공학하기

💡 **REA**는 네이티브 바이너리, JS/Electron 앱, .NET, 웹사이트, APK 등을 AI 에이전트(Claude Code, Cursor, Codex 등)에 **MCP**로 연결해 역공학하는 오픈소스 도구다. 다른 앱의 기능을 코드 없이 분석하고 증거와 함께 설명받아 내 프로젝트에 재현할 수 있다.

## 이게 뭔가요?

**REA (Reverse Engineer Anything)** 는 "다른 앱에서 본 기능을 내 프로젝트에도 넣고 싶을 때" 쓰는 역공학 전용 **MCP(Model Context Protocol)** 서버다. Claude Code, Codex, Cursor, Gemini CLI, Grok Build 등 로컬 MCP를 지원하는 AI 에이전트에 연결하면, 에이전트가 소스코드 없이도 타깃 앱을 뜯어보고 "어떻게 동작하는지"를 증거(코드 조각, 참조, 한계점)와 함께 설명해준다.

지원 범위가 매우 넓다: 네이티브 바이너리(Hopper/Ghidra/IDA 필요), JavaScript/Electron 앱, .NET 어셈블리, Android APK, Flutter 앱, 웹사이트, 저장된 네트워크 캡처(HAR/SAZ), SQLite DB, WASM, EVM 바이트코드, 펌웨어, 패킷 캡처까지 하나의 MCP로 다룬다. 모든 분석은 **로컬에서 실행**되며, 에이전트가 받는 것은 분석 결과(툴 콜 결과)뿐이고 그 이후 처리는 사용 중인 모델 제공사의 데이터 정책을 따른다.

- 💰 유료 필요: 네이티브 바이너리 심층 분석 시 IDA Pro/Hex-Rays, JEB 등 상용 디컴파일러 라이선스 (REA는 라이선스를 제공하지 않음, 직접 구매 필요)
- ✅ 무료 대안: Ghidra(무료), Hopper(설정 중 승인하면 자동 설치 가능)로 네이티브 분석 가능. JavaScript/.NET/APK/웹사이트 분석은 네이티브 엔진 없이 **완전 무료**로 가능

## 따라하기

1. **Node.js 설치 확인** (22.x ≥22.19, 24.x ≥24.11, 또는 26+) 및 npm이 있는지 확인한다.

2. **에이전트에 REA 등록**: 터미널에서 아래 명령을 실행한다.

```bash
npx rea-agents setup
```

사용할 에이전트(Claude Code, Codex, Cursor, Gemini CLI, Grok Build 등)를 선택하고, 제안된 변경사항을 검토 후 승인한다. 기존 설정은 백업되고, MCP 서버와 워크플로 지침이 함께 설치된다. **완료 후 에이전트를 재시작**해야 한다.

3. **에이전트에게 분석을 요청**한다. 예시 프롬프트:

```text
Understand how search works in the Notes app, show me the evidence, and build a
similar feature for my project.
```

`Notes`를 분석하고 싶은 타깃 앱 이름으로, `search`를 궁금한 기능으로 바꿔서 쓰면 된다.

4. **터미널에서 직접 쓰고 싶다면** (예: 추출된 JavaScript/Electron 앱 디렉토리나 ASAR 분석):

```bash
npx -y rea-agents@latest analyze-javascript-application /absolute/path/to/app --json
```

결과에는 모듈, import, Electron 경계 및 그 증거가 포함된다. Windows라면 경로를 `"D:/apps/example"` 형태로 바꿔서 입력한다.

5. **CLI를 상시 사용하려면** 전역 설치한다.

```bash
npm install --global rea-agents
rea --help
```

6. **네이티브 바이너리 분석**을 하려면 먼저 Hopper, Ghidra, IDA 중 하나의 분석 엔진(provider)을 설정해야 한다. 대형 바이너리의 경우 시작 타임아웃을 아래 환경변수로 늘릴 수 있다.

```bash
REA_GHIDRA_STARTUP_TIMEOUT_MS=120000
REA_HOPPER_STARTUP_TIMEOUT_MS=120000
```

7. **업데이트**는 아래처럼 한다 (REA는 변화가 빨라 자주 업데이트 필요).

```bash
rea update
```

npx로 설치했다면:

```bash
npx rea-agents@latest setup
```

Bun 사용자는 `bunx rea-agents@latest`로 동일하게 쓸 수 있다 (Bun 1.2.17 이상 필요).

## 활용 예시

- **경쟁 앱 기능 분석**: "Notion 클립보드 기능이 내 Electron 앱 복붙보다 자연스러운데, 어떻게 구현했는지 보여주고 내 프로젝트에도 적용해줘" → 에이전트가 렌더러의 클립보드 API를 찾아 preload·IPC를 거쳐 메인 프로세스까지 추적하고, 리치 클립보드 포맷을 분석해서 재현 코드를 제안한다.
- **레거시 게임 로직 복원**: 오래된 DOS 게임(16비트)의 탄막 패턴 계산 로직을 Ghidra로 뜯어서 원본 어셈블리를 현대적인 C++로 재구현 — 실제로 원본 PC-98 게임의 고정/추적 탄막 각도 계산을 복원한 사례가 공개되어 있다.
- **내 APK의 숨은 동작 점검**: Android APK를 JADX + JDK로 분석해 매니페스트 선언, 디컴파일된 메서드, 참조 관계를 받아보고 보안/개인정보 관련 동작을 점검한다.

지원 대상(일부)은 다음과 같다:

| 타깃 | 반환 정보 | 필요 조건 |
| --- | --- | --- |
| 네이티브 바이너리 | 유사코드, 어셈블리, 문자열, 심볼, 호출/참조 | Hopper, Ghidra 또는 IDA |
| JavaScript/Electron | 모듈, import, 소스맵, 라우트, IPC, 네이티브 애드온 관계 | Node.js, npm |
| 웹사이트 | 페이지 구조, 스크립트, 네트워크 관찰, 스크린샷 | Chrome 계열 브라우저 |
| Android APK | 매니페스트, 클래스, 디컴파일 메서드, 참조 | Headless JADX + 전체 JDK |
| .NET 어셈블리 | 메타데이터, CIL 명령어, 네이티브 의존성, 빌드 비교 | 없음(정적 분석만) |

## 주의사항

- IDA Pro/Hex-Rays, Hopper, JEB 등 **상용 도구는 반드시 정식 라이선스로 구매**해야 한다. REA는 라이선스, 키, 활성화 권한을 일절 제공하지 않으며, 크랙·탈취한 키 사용은 허용되지 않는다.
- REA는 **합법적 연구, 교육, 상호운용성, 소프트웨어 보존, 그리고 본인이 소유하거나 분석 권한이 있는 소프트웨어 분석**을 위한 도구다. 무단 분석에 대한 책임은 사용자에게 있다.
- Linux에서 Ghidra·JADX·펌웨어 도구나 정적 JS/Electron 분석을 쓰려면 `PATH`에 procps 호환 `ps`가 필요하다 (프로세스 소유권 확인용).
- 정적 분석(JavaScript, .NET)은 앱을 실행하지 않지만, 런타임 캡처 기능은 사용자 권한으로 타깃을 실제로 실행/상호작용하므로 가이드의 영향 범위를 먼저 확인해야 한다.

## 출처

- [https://github.com/morluto/rea?fbclid=PAVERFWAU9OY9leHRuA2FlbQIxMABwZG9mAmZkaWQWUQU0zuMurtOjaye3NCzI71I2XTLBdHNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp8a00wrDukbF7hrcxR3sAzsqP-pp0nCmtksBoX0ymalUYa2KP9ugLlkEpk1V_aem_p4SSqSN6-O0AK7L27EtSAg](https://github.com/morluto/rea?fbclid=PAVERFWAU9OY9leHRuA2FlbQIxMABwZG9mAmZkaWQWUQU0zuMurtOjaye3NCzI71I2XTLBdHNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp8a00wrDukbF7hrcxR3sAzsqP-pp0nCmtksBoX0ymalUYa2KP9ugLlkEpk1V_aem_p4SSqSN6-O0AK7L27EtSAg)
