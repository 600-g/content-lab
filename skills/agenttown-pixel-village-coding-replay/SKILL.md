---
name: agenttown-pixel-village-coding-replay
description: **Claude Code**나 **Codex**로 코딩한 세션 기록을 **픽셀아트 마을 영상**으로 재생해주는 무료 오픈소스 도구 **agenttown**을 설치·실행하는 스킬입니다.
origin: content-lab
created: 2026-10-23
grade: S
difficulty: 초급
category: 개발
ai_tools: ["Claude", "Claude Code", "Codex"]
sources:
  - https://resonant-frog-df5.notion.site/agenttown-AI-4013a1a3234381febd01ea30c5c9a31b?pvs=149
---

# AI 코딩 세션 마을로 재생

💡 **Claude Code**나 **Codex**로 코딩한 세션 기록을 **픽셀아트 마을 영상**으로 재생해주는 무료 오픈소스 도구 **agenttown**을 설치·실행하는 스킬입니다.

## 이게 뭔가요?

agenttown은 Claude Code나 Codex가 코딩한 세션 기록(.jsonl)을 읽어서 픽셀아트 마을 영상으로 다시 틀어주는 무료 오픈소스 도구입니다. 릴스에서 흔히 보이는 그 영상, 프롬프트 하나만 복붙하면 내 컴퓨터에서 바로 볼 수 있어요.

AI가 코딩 세션에서 한 일이 마을 안에서 다음처럼 바뀌어 보입니다.

| AI가 한 일 | 마을에서 보이는 모습 |
|---|---|
| 파일을 읽음 | 캐릭터가 건물로 걸어가고 건물에 불이 들어와요 🔍 |
| 파일을 만들거나 수정함 | 공사 비계가 올라가고 건물이 한 층 높아져요 🔨 |
| 폴더 | 동네(블록)로 묶여요 |
| 테스트 실패 ❌ | 마지막에 고친 건물에 불이 나요 🔥 |
| 테스트 통과 ✅ | 마을 전체에 불꽃놀이 🎆 |
| 서브에이전트 사용 | 일꾼이 한 명 더 나와서 도와줘요 👷 |

건물에 마우스를 올리면 어떤 파일인지, 몇 번 수정됐는지도 볼 수 있어요. 전부 내 컴퓨터 안에서만 돌아가고, 업로드되는 것도 분석 추적도 없습니다.

준비물은 **Claude Code** 또는 **Codex** 둘 중 하나면 충분합니다. Node.js 같은 실행 환경은 AI가 알아서 확인하고 깔아줍니다.
- Claude Code: https://docs.anthropic.com/en/docs/claude-code
- Codex CLI: https://github.com/openai/codex
- Cursor, Gemini CLI는 아직 지원 안 됩니다 (README 기준 "준비 중")

✅ 무료: 완전 오픈소스이며 설치부터 실행까지 전부 무료입니다.

## 따라하기

1. **Claude Code나 Codex를 열어요**
   아무 폴더에서나 평소처럼 켜면 됩니다.

2. **아래 프롬프트를 그대로 복붙해요**

```
agenttown(https://github.com/barood-labs/agenttown)을 내 컴퓨터에서 실행해줘.
1. node -v 로 Node.js 버전을 확인해줘. 18 이상이어야 해.
2. 없거나 18보다 낮으면 nodejs.org의 LTS 버전을 내 운영체제(Mac/Windows)에 맞게 설치해줘. 설치 전에 나한테 먼저 물어봐줘.
3. 설치가 끝나면 아래 명령어를 백그라운드로 실행해줘. (계속 켜져 있는 서버라서 기다리면 안 끝나)
npx -y @barood-labs/agenttown --watch
4. 브라우저가 자동으로 안 열리면, 터미널에 찍힌 http://127.0.0.1:... 주소를 나한테 알려줘.
```

3. **이렇게 보여요**
   브라우저에 픽셀 마을이 열리고, 가장 최근 세션(방금 그 대화)이 마을로 지어져요. `--watch`는 라이브 모드라서, 켜둔 채로 AI한테 일을 더 시키면 건물이 실시간으로 올라가요. 새 세션을 시작하면 그쪽으로 자동으로 넘어가고요.

4. **예전 세션을 보고 싶을 때**
   AI한테 이렇게 말하면 됩니다.
```
agenttown --list 로 최근 세션 목록 보여주고, 3번을 --pick 3 으로 재생해줘
```

5. **직접 하고 싶다면 (설치 없이)**
   아무것도 설치하기 싫다면, 웹 데모에 세션 기록 파일(.jsonl)을 끌어다 놓기만 해도 됩니다.
   https://barood-labs.github.io/agenttown/

## 활용 예시

- Claude Code로 큰 리팩토링 세션을 끝낸 뒤 agenttown을 켜면 → 수정한 파일 수만큼 건물이 올라가고, 테스트가 통과했다면 마을 전체에 불꽃놀이가 터지는 영상이 나와요.
- 여러 세션 작업 중 원하는 세션만 보고 싶을 때 → "agenttown --list 로 최근 세션 목록 보여주고, 3번을 --pick 3 으로 재생해줘"라고 입력하면 해당 세션만 골라서 재생해줘요.
- 재생 화면의 Export GIF / Export WebM 버튼으로 바로 영상을 저장해서, 코딩 과정을 SNS나 포트폴리오용 콘텐츠로 공유할 수 있어요.

## 💡 아이디어

- AI 코딩 과정을 "눈으로 보는" 콘텐츠로 만들어 유튜브 쇼츠·릴스 소재로 활용할 수 있어요.
- 비슷한 목적의 오픈소스 도구들도 같이 써보면 좋아요.
  - **Coucou** (데스크톱 앱, Mac 노치/Windows·Linux 화면 상단): Claude Code, Codex가 지금 뭘 읽고 고치는지 노치에 작은 캐릭터로 실시간 표시, 권한 승인도 거기서 바로 처리
  - **Agent Flow** (VS Code 확장/웹앱): Claude Code·Codex가 어떤 순서로 도구를 쓰고 서브에이전트를 부르는지 노드 그래프로 보여주는 "분석용" 도구
  - **Agent Arcade** (VS Code/Cursor 확장): 세션 하나하나가 픽셀아트 사무실 속 캐릭터가 되어 타이핑·이동·협업하는 모습을 보여주는 "사무실" 버전

## 주의사항

- **"No sessions found"**가 뜨면 기록이 없거나 다른 위치에 있는 경우예요. 원래 기록 위치는 다음과 같습니다.

| 도구 | 기록 위치 |
|---|---|
| Claude Code | ~/.claude/projects/<프로젝트>/*.jsonl |
| Codex | ~/.codex/sessions/YYYY/MM/DD/rollout-*.jsonl |

  설정 폴더를 옮겨 쓰는 경우 agenttown은 `CLAUDE_CONFIG_DIR` / `CODEX_HOME` 환경변수를 따라갑니다.
- **엉뚱한 세션이 재생되면** 기본값이 "가장 최근에 수정된 세션"이기 때문이에요. AI한테 `--list`로 목록을 보여달라고 하고 `--pick 번호`로 고르면 됩니다.
- **테스트가 실패했는데 불이 안 나면**, agenttown이 `npm test`, `pytest`, `vitest`, `jest`, `cargo test`, `go test` 같은 명령어 이름으로 테스트를 인식하고 종료 코드로 성공/실패를 판단하기 때문이에요. 다른 방식으로 테스트를 돌리면 인식이 안 될 수 있어요.
- **영상으로 공유할 때 주의**: Export GIF/WebM으로 바로 저장할 수 있지만, 건물 이름엔 파일 경로가, 기록엔 코드와 프롬프트가 그대로 들어가요. 회사 프로젝트 세션은 공유 전에 꼭 내용을 확인하세요.

## 출처

- [https://resonant-frog-df5.notion.site/agenttown-AI-4013a1a3234381febd01ea30c5c9a31b?pvs=149](https://resonant-frog-df5.notion.site/agenttown-AI-4013a1a3234381febd01ea30c5c9a31b?pvs=149)
