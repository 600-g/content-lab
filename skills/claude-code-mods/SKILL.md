---
name: claude-code-mods
description: 게임에 Mod를 깔듯, **Claude Code**의 화면, 기능, 명령어, 행동 방식을 직접 바꾸는 **개조 기능**입니다. 도구 실행·권한 확인·프롬프트 전송 같은 **이벤트**에 끼어드는 작은 TypeScript 함수이고, 개발자가 아니어도 말로 설명만으로 제작 가능합니다.
origin: content-lab
created: 2026-10-08
grade: S
difficulty: 초급
category: 개발
ai_tools: ["Claude", "Claude Code"]
sources:
  - https://cactus-tank-78c.notion.site/trenddalkak-Claude-Code-Mods-Mods-3f1fc9a2be9580c0b5ede0fe2a3d33ff?pvs=149
  - https://app.notion.com/p/mods-3fa06e6723208158821acada51042db0?pvs=39
originals:
  - claude-code-mods | Claude Code를 내 입맛대로 개조하기 | https://cactus-tank-78c.notion.site/trenddalkak-Claude-Code-Mods-Mods-3f1fc9a2be9580c0b5ede0fe2a3d33ff?pvs=149
  - claude-code-mods-event-hooks | 클로드코드 동작 mod로 가로채기 | https://app.notion.com/p/mods-3fa06e6723208158821acada51042db0?pvs=39
---

# Claude Code를 내 입맛대로 개조하기

💡 게임에 Mod를 깔듯, **Claude Code**의 화면, 기능, 명령어, 행동 방식을 직접 바꾸는 **개조 기능**입니다. 도구 실행·권한 확인·프롬프트 전송 같은 **이벤트**에 끼어드는 작은 TypeScript 함수이고, 개발자가 아니어도 말로 설명만으로 제작 가능합니다.

## 이게 뭔가요?
Claude Code Mods는 Claude Code의 사용자 인터페이스(UI), 기능, 명령어, 그리고 AI의 행동 방식을 사용자가 원하는 대로 변경하거나 추가할 수 있게 해주는 기능입니다. 게임에서 모드(Modification)를 설치하여 게임 플레이를 커스터마이징하는 것처럼, Claude Code의 작동 방식을 자신의 필요와 취향에 맞게 조절할 수 있습니다. 이 기능의 가장 큰 장점은 개발자가 아니더라도 쉽게 사용할 수 있다는 점입니다. 복잡한 API나 TypeScript, Mod 구조에 대한 지식이 없어도, 원하는 변경 사항을 자연어로 Claude Code에게 설명하면 AI가 직접 Mod를 제작해 줍니다. Claude Code를 실행할 수 있는 환경만 있다면 누구나 접근 가능하며, 이를 통해 Claude Code의 경험을 개인화할 수 있습니다.

### 작동 원리 — 이벤트에 끼어드는 함수

앤트로픽이 2026년 10월 초 추가한 기능으로, 공식 설명은 "Claude Code 가 동작하는 방식을 바꾸는 작은 TypeScript 함수"입니다. Claude Code 안에서는 도구 실행, 권한 확인, 프롬프트 전송, 화면 그리기 같은 모든 동작이 하나하나 **이벤트**로 일어나고, mod 는 그 이벤트의 **앞이나 뒤에서 추가로 실행**되거나 **이벤트 자체를 대신**합니다.

| 구분 | 스킬(Skill) | Mod |
|---|---|---|
| 바꾸는 대상 | Claude 가 **일하는 법**(지식·절차) | Claude Code **프로그램 자체의 동작** |
| 형태 | `SKILL.md` 문서 | TypeScript 함수 (플러그인으로 저장) |
| 실행 시점 | Claude 가 필요하다고 판단할 때 | 해당 이벤트가 일어날 때마다 자동 |

mod 로 할 수 있는 일:

- 화면에 나만의 패널·띠·버튼·알림 띄우기
- 프롬프트가 모델에 전달되기 **전에** 내용 고치기
- 도구 실행을 막거나, 고치거나, 다시 시키기
- Claude 가 결과를 읽기 **전에** 비밀번호·개인정보 가리기
- 다른 세션에 메시지 보내기
- 요청마다 쓸 모델 바꾸기

Mods는 기본적으로 활성화되어 있어 별도의 설정 없이 바로 사용할 수 있습니다. Claude Code의 버전은 `claude --version` 명령어로 확인할 수 있으며, 2.1.287 이상의 버전을 권장합니다.

## 따라하기

### 1. 처음 Mod 만들기
1.  `claude` 명령어를 입력하여 Claude Code를 실행합니다.
2.  `claude --version` 명령어로 Claude Code 버전을 확인합니다 (2.1.287 이상 권장).
3.  원하는 Mod 기능을 말로 설명합니다. (예: "현재 컨텍스트 사용량을 프롬프트 위에 보여주는 Mod 만들어줘. 현재 사용 비율, 사용한 토큰 수, 최근 12번 요청의 변화를 그래프로 같이 보여줘.")
4.  Claude가 "hot reload" 허용 여부를 물으면 "허용"을 선택합니다. Mod가 즉시 화면에 적용됩니다.
5.  "색 바꿔줘", "80% 넘으면 빨간색으로" 와 같이 자연어로 계속 수정 요청을 할 수 있습니다.

### 2. 만든 Mod 계속 사용하기
즉석에서 만든 Mod는 현재 세션에서만 유효합니다. Mod를 영구적으로 사용하려면 Plugin 형태로 저장해야 합니다.

1.  `claude --plugin-dir ./token-weather` 와 같이 Plugin 디렉토리를 지정합니다.
2.  Plugin Marketplace를 통해 배포하거나 설치할 수 있습니다.
    *   `/plugin marketplace add your-org/my-mods`
    *   `/plugin install token-weather@my-mods`
    *   `/reload-plugins` 명령어로 Plugin을 다시 로드합니다.

### 3. 남이 만든 Mod 설치 시 주의사항
Mod는 단순한 테마 파일이 아니라 Claude Code와 동일한 컴퓨터 접근 권한으로 실행될 수 있는 코드입니다. 따라서 설치 전에 반드시 검사해야 합니다.

1.  **설치 전 검사:**
    `claude plugin validate ./mod-folder` 명령어를 사용하여 Mod 폴더를 검증합니다.
    이를 통해 어떤 Event를 감지하는지, 어떤 API를 사용하는지, 어떤 State를 읽고 쓰는지 등을 확인할 수 있습니다.

2.  **안전 모드 실행:**
    문제가 발생하거나 의심스러운 Mod의 경우, `--safe-mode` 옵션을 사용하여 사용자 설정을 끄고 실행할 수 있습니다.
    `claude --safe-mode`

**설치 전 확인 사항:**
*   **해도 되는 것:**
    *   공식 Anthropic 예제 Mod 사용
    *   공개된 GitHub Repository와 소스 코드 확인
    *   신뢰할 수 있는 제작자 또는 Repository의 Mod 사용
    *   설치 전 `validate` 명령어 실행
*   **하지 말 것:**
    *   출처가 불분명한 Mod 설치
    *   코드 비공개 파일을 무작정 실행
    *   API Key 접근 여부 확인 없이 설치
    *   SNS 영상만 보고 바로 설치

### 4. 내가 만든 Mod 공유하기
자신이 만든 Mod는 Plugin 형태로 배포하여 공유할 수 있습니다. GitHub Repository에 Marketplace 파일을 포함시키면 다른 사용자들이 쉽게 설치할 수 있으며, Claude Directory에 제출하는 것도 가능합니다.

### 5. Claude.dev 활용하기
앤트로픽은 Claude 개발자들을 위한 새로운 공간인 `Claude.dev`를 공개했습니다. 이곳에서는 실제 Claude 개발팀이 AI를 활용하는 방식, Claude Code 및 API 사용법, Skills, 컨텍스트 엔지니어링, 에이전트 워크플로, Opus 5.5 활용법 등 실제 개발 과정에서 얻은 노하우와 내부 개발 사례를 공유합니다. "Claude.ai를 2주 만에 3배 빠르게 만든 방법", "Claude Code 팀이 Skills를 사용하는 방법"과 같은 글을 참고할 수 있습니다.

## 활용 예시

### 첫 Mod: Token Weather (공식 예제)

**프롬프트:**
```
Make me a Claude Code mod called token-weather: a live forecast of my context window, shown in the band above the prompt.
```

**한국어 설명:**
```
현재 컨텍스트 사용량을 프롬프트 위에 보여주는 Mod 만들어줘. 현재 사용 비율, 사용한 토큰 수, 최근 12번 요청의 변화를 그래프로 같이 보여줘.
```

### 만든 Mod 수정하기

*   **색 변경:** "색 좀 바꿔줘"
*   **경고 표시:** "70%부터 경고 표시해줘"
*   **추가 정보:** "오른쪽에 예상 비용도 추가해줘"

### 아이디어 프롬프트 8가지

1.  **Git Branch 표시:**
    ```
    현재 git branch 이름을 프롬프트 위에 항상 표시하는 Claude Code Mod 만들어줘.
    ```

2.  **Context 사용량 그래프:**
    ```
    현재 컨텍스트 사용량을 프롬프트 위에 그래프로 표시해줘. 사용 비율과 최근 12번의 변화를 같이 보여줘.
    ```

3.  **Tool 사용 횟수:**
    ```
    현재 세션에서 Claude가 각 Tool을 몇 번 사용했는지 실시간으로 보여주는 Mod 만들어줘.
    ```

4.  **위험 명령 재확인:**
    ```
    파일 삭제, git reset, force push, 배포처럼 위험할 수 있는 명령은 실행하기 전에 나한테 한 번 더 확인받는 Mod 만들어줘.
    ```

5.  **작업 상태 캐릭터:**
    ```
    Claude가 현재 하고 있는 작업을 보고 읽는 중, 코딩 중, 검색 중, 수정 중 상태에 따라 작은 캐릭터 애니메이션으로 표시하는 Mod 만들어줘.
    ```

6.  **이미지 바로 보기:**
    ```
    Claude Code에 이미지를 붙여넣으면 프롬프트 위에서 해당 이미지를 바로 확인할 수 있는 Image Viewer Mod 만들어줘.
    ```

7.  **Focus Timer:**
    ```
    Claude가 긴 작업을 시작하면 작업 시간을 측정하고 작업이 끝났을 때 알림을 보내주는 Focus Timer Mod 만들어줘.
    ```

8.  **Cost Meter:**
    ```
    현재 Claude Code 세션에서 사용한 토큰과 예상 비용을 프롬프트 위에 실시간으로 표시하는 Mod 만들어줘.
    ```

### 이벤트를 가로채는 활용 3가지

*   **민감정보 가리기:** "도구가 파일을 읽을 때마다 결과에서 API 키나 비밀번호 패턴을 가려줘" → 도구 실행 **뒤** 이벤트에 끼어들어 Claude 가 읽기 전에 마스킹합니다.
*   **모델 자동 전환:** "간단한 작업은 가벼운 모델로, 복잡한 리팩터링은 큰 모델로 자동 전환해줘" → 요청마다 프롬프트를 보고 사용할 모델을 바꿉니다.
*   **위험 명령 승인 패널:** "위험한 명령을 실행하기 전에 화면에 확인 알림을 띄워줘" → 도구 실행 **앞** 이벤트를 가로채 승인 전까지 실행을 막습니다 (공식 예제 Blast Radius 와 같은 원리).

### 추천 Mods — Anthropic 공식 3개

*   **Token Weather:** 컨텍스트 사용량을 프롬프트 위에 실시간으로 보여주며, 현재 Context %, 사용 토큰, 전체 Context Window, 최근 12턴 변화, 직전 턴 증가량을 한눈에 확인할 수 있습니다. Context 사용량이 90% 이상일 때 "↯ Compact soon" 과 같이 표시되어 Compact 시점을 미리 알 수 있습니다.
*   **Blast Radius:** `rm -rf`, `git reset --hard`, `git clean`, `git push --force` 와 같은 위험한 명령어를 실행하기 전에 사용자에게 확인을 요청합니다. 실행하려는 명령어의 영향받는 파일을 보여주고, Proceed/Cancel 선택지를 제공합니다.
*   **Replay Theater:** Claude가 한 턴 동안 변경한 파일들을 순서대로 다시 볼 수 있게 합니다. `/replay` 명령어를 입력하면 Step 1, Step 2... 형태로 변경 사항을 보여주어, 여러 파일을 수정한 경우 내용을 추적하기 용이합니다.

### 추천 Mods — 커뮤니티

*   **Multiplayer Doom:** Claude 작업 대기 중에 다른 사용자와 멀티플레이 게임을 할 수 있습니다. (원본 링크)
*   **Cartoon Spinner:** Claude가 현재 진행 중인 작업(파일 읽기, 코드 작성, 검색, 디버깅 등)을 실시간 작은 만화로 변환하여 보여줍니다. (원본 링크)
*   **ASCII Video Player:** 터미널 내에서 영상과 소리를 재생할 수 있습니다. (원본 링크)
*   **Image Viewer:** 프롬프트에 붙여넣은 이미지를 프롬프트 위에서 바로 확인할 수 있는 Mod입니다. (원본 링크)
*   **md-prompt:** 입력창을 Markdown 에디터처럼 사용할 수 있게 합니다. 입력 중에 제목, Bold, 코드 블록, 문법 하이라이트 등이 바로 적용됩니다. 설치는 `/plugin marketplace add nogu66/md-prompt` 및 `/plugin install md-prompt@nogu66` 명령어를 사용합니다.

## 주의사항

*   **mod 는 샌드박스 없이 돈다.** Claude Code 와 같은 권한으로 내 파일을 읽고 쓰고, 프로그램을 실행하고, 인터넷으로 데이터를 보낼 수 있습니다. 테마 파일이 아니라 실행 코드입니다.
*   남이 만든 mod 는 설치 전에 `claude plugin validate` 로 **어떤 이벤트를 가로채는지, 외부로 데이터를 보내는지** 확인합니다 (위 3번 체크리스트).
*   즉석에서 만든 mod 는 현재 세션에서만 유지됩니다. 계속 쓰려면 플러그인으로 저장합니다.
*   이상하면 `claude --safe-mode` 로 사용자 설정을 끄고 실행해 원인을 분리합니다.

## 출처

- [https://cactus-tank-78c.notion.site/trenddalkak-Claude-Code-Mods-Mods-3f1fc9a2be9580c0b5ede0fe2a3d33ff?pvs=149](https://cactus-tank-78c.notion.site/trenddalkak-Claude-Code-Mods-Mods-3f1fc9a2be9580c0b5ede0fe2a3d33ff?pvs=149)

### 합쳐진 원본 문서

이 문서는 아래 2개 문서를 하나로 합쳐 새로 정리한 것입니다.

| 원본 문서 | 원래 슬러그 | 원본 출처 |
|---|---|---|
| Claude Code를 내 입맛대로 개조하기 | `claude-code-mods` | [cactus-tank-78c.notion.site](https://cactus-tank-78c.notion.site/trenddalkak-Claude-Code-Mods-Mods-3f1fc9a2be9580c0b5ede0fe2a3d33ff?pvs=149) |
| 클로드코드 동작 mod로 가로채기 | `claude-code-mods-event-hooks` | [app.notion.com](https://app.notion.com/p/mods-3fa06e6723208158821acada51042db0?pvs=39) |
