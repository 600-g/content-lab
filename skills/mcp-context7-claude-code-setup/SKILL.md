---
name: mcp-context7-claude-code-setup
description: **Claude Code**에 **Context7 MCP**를 설치해 AI가 라이브러리 최신 공식 문서를 찾아 읽고 코드를 짜게 만드는 스킬입니다.
origin: content-lab
created: 2026-11-10
grade: S
difficulty: 초급
category: 개발
ai_tools: ["Claude", "Claude Code"]
sources:
  - https://exclusive-month-fd4.notion.site/MCP-5-413fde2843f0816e91a3f414ff8b0afd?pvs=149
---

# MCP 설치해 최신 문서 참조

💡 **Claude Code**에 **Context7 MCP**를 설치해 AI가 라이브러리 최신 공식 문서를 찾아 읽고 코드를 짜게 만드는 스킬입니다.

## 이게 뭔가요?

MCP(Model Context Protocol)는 Claude Code 같은 AI 코딩 도구에 외부 기능을 플러그인처럼 연결해주는 표준 프로토콜입니다. 이 문서는 릴스에서 소개한 "개발자라면 꼭 깔아야 할 MCP" 중 첫 번째인 **Context7**의 설치법과 사용법을 정리한 것입니다.

Context7은 AI가 코드를 짜기 전에 해당 라이브러리의 **최신 공식 문서**를 직접 찾아 읽게 해주는 MCP입니다. 평소 AI 코딩 도구가 옛날 버전 문법으로 코드를 짜거나, 실제로는 존재하지 않는 함수를 지어내는(hallucination) 문제를 크게 줄여줍니다.

Claude Code 터미널에서 설치하며, Mac과 Windows 모두 동일한 명령어로 설치할 수 있습니다. ✅ 무료 대안: API 키 없이도 바로 사용 가능합니다. 💰 유료 필요: 사용량이 많아 한도에 자주 걸린다면 context7.com에서 무료 API 키를 발급받아 등록하면 사용 한도가 늘어납니다 (키 발급 자체는 무료).

## 따라하기

1. **사전 준비 확인** — 터미널에 아래 명령을 쳐서 버전이 나오는지 확인합니다.

```
node -v
```

```
claude --version
```

2. **설치 명령은 Claude Code 안이 아니라 일반 터미널에서 입력**합니다. `claude mcp add`로 시작하는 명령어들은 모두 터미널(zsh, cmd 등)에 바로 치는 명령어입니다.

3. **설치 범위 선택** — 기본은 현재 폴더(프로젝트)에서만 켜집니다. 모든 프로젝트에서 공통으로 쓰고 싶다면 `--scope user` 옵션을 붙입니다.

4. **윈도우 사용자 주의사항** — WSL이 아니라 그냥 윈도우에서 돌리는 경우, npx로 구동되는 서버는 명령어 앞에 `cmd /c`를 붙여야 합니다. 붙이지 않으면 MCP 목록에는 뜨지만 실제 연결이 안 되고 `Connection closed` 오류가 발생합니다.

5. **Context7 설치** (맥·윈도우 명령어 동일) — 아래 명령어를 터미널에 그대로 붙여넣습니다.

```
claude mcp add --scope user --transport http context7 https://mcp.context7.com/mcp
```

API 키 없이도 바로 동작합니다.

6. **(선택) API 키로 사용 한도 늘리기** — 사용량이 많다면 context7.com에서 무료로 API 키를 받은 뒤, 아래처럼 헤더로 키를 넣어 다시 설치합니다.

```
claude mcp add --scope user --transport http context7 https://mcp.context7.com/mcp --header "CONTEXT7_API_KEY: 여기에_키"
```

7. **(선택) 원클릭 설정** — Node.js 22.13 이상이 설치되어 있다면, 로그인 한 번으로 API 키 발급부터 Claude Code 세팅까지 자동으로 끝내주는 원클릭 명령어도 존재합니다 (원본 자료에 해당 명령어 원문이 포함되어 있지 않아, 이 단계는 context7.com 공식 안내를 확인해 진행하세요).

## 활용 예시

- 새로운 프레임워크나 라이브러리로 코드를 짤 때 Context7 MCP가 켜져 있으면, AI가 학습 데이터에 의존해 옛날 문법을 쓰는 대신 그 라이브러리의 현재 최신 공식 문서를 먼저 읽고 그에 맞는 코드를 작성합니다.
- 두근 환경(Mac mini M4, Claude Code CLI)에서는 `cmd /c` 관련 처리가 필요 없으므로, 위 5번 명령어를 그대로 터미널에 붙여넣기만 하면 바로 연결됩니다.
- Context7 적용 전에는 "이 함수가 실제로 존재하는지" 매번 직접 검증해야 했다면, 적용 후에는 AI가 먼저 공식 문서를 참조하므로 존재하지 않는 함수를 지어내는 빈도가 줄어듭니다.

## 주의사항

- `claude mcp add` 명령어는 반드시 **일반 터미널**에 입력해야 합니다. Claude Code 대화창 안에 입력하면 동작하지 않습니다.
- 윈도우(WSL 아님)에서 `cmd /c`를 빠뜨리면 MCP 목록에는 보이지만 실제로는 `Connection closed` 오류로 연결이 끊어집니다.
- `--scope user`를 붙이지 않으면 설치한 폴더(프로젝트)에서만 MCP가 활성화되므로, 여러 프로젝트에서 공통으로 쓰려면 반드시 이 옵션을 포함해 설치해야 합니다.

## 출처

- [https://exclusive-month-fd4.notion.site/MCP-5-413fde2843f0816e91a3f414ff8b0afd?pvs=149](https://exclusive-month-fd4.notion.site/MCP-5-413fde2843f0816e91a3f414ff8b0afd?pvs=149)
