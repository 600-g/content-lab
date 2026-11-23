---
name: craft-anything-ai-reverse-engineer-rebuild-benchmark
description: 이 스킬은 웹사이트·앱·게임을 실제 **역공학 엔진**으로 뜯어본 뒤 **Claude Code** 같은 코딩 에이전트가 새 프로젝트를 빌드하고 원본과 **비교·검증**까지 하는 오픈소스 Rust 도구 **Craft Anything**을 재현하는 벤치마킹 스킬입니다.
origin: content-lab
kind: benchmark
created: 2026-11-23
grade: A
difficulty: 고급
category: 개발
ai_tools: ["Claude", "Claude Code", "Codex", "GPT", "Gemini"]
sources:
  - https://github.com/storytold/craft-anything/releases/tag/v0.6.1
---

# 앱·사이트 뜯어보고 AI로 복제

💡 이 스킬은 웹사이트·앱·게임을 실제 **역공학 엔진**으로 뜯어본 뒤 **Claude Code** 같은 코딩 에이전트가 새 프로젝트를 빌드하고 원본과 **비교·검증**까지 하는 오픈소스 Rust 도구 **Craft Anything**을 재현하는 벤치마킹 스킬입니다.

## 이게 뭔가요?

### 질문에 대한 답
Craft Anything은 단순히 "이 사이트 복제해줘" 프롬프트를 던지는 레플리카류 스킬과 다르다. 원본을 **실제로 인스펙션**(스크린샷, 코드, 디스어셈블리, 네트워크 캡처 등 320개 도구)한 뒤, Claude Code 같은 코딩 에이전트가 새 프로젝트를 빌드하고, 결과를 원본과 **3가지 화면 너비로 비교·채점**하고 다시 고치는 4단계(Study → Build → Check → Ready) 루프를 돈다. 두근 라이브러리에 이미 있는 "레플리카/클론 사이트 만들기" 류 스킬과 **목적**(원본처럼 보이는 결과물 만들기)은 겹치지만, 이 스킬은 역공학 엔진 + 검증 루프 + MCP/CLI 연동까지 갖춘 상위 버전이라 단순 중복 삭제보다는 ①교차 링크해서 "더 정확하게 복제하고 싶으면 이걸 써라" 식 상위 참고자료로 걸어두거나, ②기존 레플리카 스킬에 검증 단계가 전혀 없다면 이 스킬의 Study→Check 구조를 흡수해 고도화하는 편이 합리적이다. 다만 이번 세션에는 로컬 `skills/` 폴더를 직접 열어 실제 "레플리카" 스킬 문서 원문과 1:1 대조할 파일 읽기 도구가 연결돼 있지 않았다 — git status에 보이는 `scripts/library/consolidate.py`(최근 커밋 `2ad7b32`에서 "목적이 겹치는 27묶음을 한 문서로 합성"한 바로 그 스크립트)를 돌려 두 문서의 임베딩 유사도를 확인한 뒤 실제 병합 여부를 결정하는 걸 권장한다.

### 쓰인 도구·기법 추정 표

| 요소 | 도구·모델·기법 | 판단 | 근거 |
|---|---|---|---|
| 핵심 엔진 | Pure Rust 자체 구현 디스어셈블러·디컴파일러·역공학 엔진(300여 개 툴) | 확실 | README "Under the hood" 섹션에 "pure-Rust reverse-engineering engine with 320 tools"로 직접 명시 |
| 빌드 에이전트 | Claude Code (1순위 지원), Codex(미검증 어댑터), GitHub Copilot CLI, Grok(xAI), Gemini CLI/Qwen Code/opencode/goose/Hermes/Maki/Devin(ACP) | 확실 | "AI" 섹션에 각 에이전트 이름과 연동 방식(ACP, `copilot login`, `grok login`)이 그대로 적혀 있음 |
| 추가 리버싱 도구 | Ghidra (설치 시 연동) | 확실 | "Deep mode uses them all, and Ghidra when it's installed"로 명시 |
| 검증 방식 | 원본 대비 스크린샷/레이아웃 비교(화면폭 3단계), 게임은 자체 self-test | 확실 | "Check" 단계 설명과 스크린샷 캡션에 직접 서술 |
| 배포 형태 | 데스크톱 앱(egui) + CLI + MCP 서버 + WebAssembly 브라우저 뷰어 | 확실 | "It powers the desktop app (egui), the CLI and the MCP server, and parts of it run in the browser as WebAssembly" |
| 생성 보강 | 이미지/3D 모델 생성(opt-in, 사용자 자신의 fal.ai 키) | 확실 | Status 섹션 "generated pictures and 3D models (opt-in, your own fal.ai key)" |
| 검수 체계 | SonarCloud 코드 스캔, CodeRabbit PR 리뷰 | 확실 | README 상단 배지에 명시 |

## 따라하기

실제로 이 엔진을 써서 "뜯어보고 복제" 흐름을 재현하는 절차다. 명령어는 원문 README에 있는 그대로다.

1. **사전 요구사항 확인** — Rust 1.97 이상 필요(`rustup update`). Debian/Ubuntu에서 데스크톱 앱을 쓰려면 아래 패키지도 설치한다.
```sh
sudo apt-get install build-essential libxkbcommon-dev libxkbcommon-x11-0 libwayland-dev libx11-dev libxrandr-dev libxi-dev libgl1-mesa-dev libgtk-3-dev
```

2. **클론 & 빌드** — 데스크톱 앱과 CLI를 각각 빌드한다.
```sh
git clone https://github.com/storytold/craft-anything && cd craft-anything
cargo run --release -p craft-anything                # the desktop app
cargo install --path apps/craft-anything-cli         # the CLI, as `craft-anything-cli`
craft-anything-cli doctor                            # checks the install, coding agents and engines
```
`doctor` 명령이 Claude Code 등 코딩 에이전트 로그인 여부와 엔진 설치 상태를 점검해준다.

3. **CLI로 재현(rebuild) 실행** — 질문은 터미널에서 직접 답한다.
```sh
craft-anything-cli rebuild https://example.com "Recreate this website"
craft-anything-cli rebuild - "A snake game in Rust" --rounds 1
craft-anything-cli rebuild https://example.com "Make the header blue" --continue-in "<project folder>"
craft-anything-cli rebuild - "Add a contact form" --project-folder "<your folder>" --existing edit
```
결과는 `Documents/Craft Anything` 아래 프로젝트 폴더에 생기며, 폴더 안에 `craft.json`(요청/타겟/상태 기록), `capture/`(원본에서 수집한 것), `app/`(생성된 프로젝트), `checks/`(원본 대비 비교 결과), `investigation.cany/`(근거 자료), `inbox/`(열린 질문)가 각각 쌓인다.

4. **Clean room ↔ Deep 모드 전환** — 기본은 원본 코드/소스를 전혀 읽지 않는 Clean room. 내부 코드·JS까지 읽으려면 Deep 모드로 바꾼다.
```sh
settings_set deep_mode true
```
CLI 1회 실행만 바꾸려면 `--deep` 또는 `--clean-room` 플래그를 붙인다.

5. **에이전트(MCP)로 직접 연동** — 앱 없이 에이전트가 엔진을 직접 몰 수도 있다.
```sh
craft-anything-cli commands                                   # every tool, by toolset
craft-anything-cli mcp                                        # serve them to any MCP client
craft-anything-cli rebuild https://example.com "Recreate this website"
```

6. **(macOS) CLI 단독 다운로드 시 서명 차단 우회** — 브라우저로 받은 zip은 "Apple could not verify" 경고가 뜰 수 있어 터미널에서 받는다.
```sh
ver=0.2.0   # change this to the version you want
curl -fLO "https://github.com/storytold/craft-anything/releases/download/v$ver/craft-anything-cli-$ver-macos-universal.zip"
ditto -x -k "craft-anything-cli-$ver-macos-universal.zip" .
mkdir -p ~/.local/bin
mv "craft-anything-cli-$ver-macos-universal/craft-anything-cli" ~/.local/bin/
~/.local/bin/craft-anything-cli --version
```
이미 차단된 복사본이 있다면 "Done"을 누르고 `xattr -d com.apple.quarantine <path to craft-anything-cli>`로 격리 속성을 제거한다.

7. **(선택) 서명·노터라이즈 검증** — 다운로드한 빌드가 진짜인지 직접 확인하고 싶을 때.
```sh
spctl --assess --type open --context context:primary-signature -v "craft-anything-<ver>-macos-universal.dmg"
xcrun stapler validate "craft-anything-<ver>-macos-universal.dmg"
codesign --verify --deep --strict --verbose=2 "/Volumes/<disk image name>/Craft Anything.app"
spctl --assess --type execute --verbose "/Volumes/<disk image name>/Craft Anything.app"
codesign --verify --strict --verbose=2 ~/.local/bin/craft-anything-cli
codesign -dv --verbose=4 ~/.local/bin/craft-anything-cli 2>&1 | grep Authority
```

## 활용 예시

- **레퍼런스 사이트 템플릿화** — `craft-anything-cli rebuild https://example.com "Recreate this website"` 입력 → Study 단계에서 화면폭 3단계 스크린샷·레이아웃·색상·폰트를 추출 → Build 단계에서 Claude Code가 새 프로젝트를 생성 → Check 단계에서 원본과 몇 % 일치하는지 리포트 → Ready 단계에서 결과물을 바로 열어볼 수 있다.
- **잃어버린 레거시 앱 복원** — 소스를 잃어버린 과거 데스크톱 앱(.NET, Electron 등)을 Deep 모드로 역공학해, 같은 동작을 하는 Rust/다른 스택 신규 프로젝트로 재구축한다. Ghidra가 설치돼 있으면 네이티브 바이너리까지 디컴파일 대상이 된다.
- **게임 프로토타입 빠르게 복제** — 레퍼런스 게임(스네이크 등)의 플레이 영상/실행을 분석해 "Recreate this game's gameplay in Unity"처럼 요청하면, 게임 자체의 self-test로 동작까지 검증한 뒤 Unity/Unreal/Godot 프로젝트를 내준다.

## 💡 아이디어

### 대체 도구

| 도구 | 설명 | 비용 |
|---|---|---|
| **Craft Anything** | 역공학 엔진 + 코딩 에이전트 빌드 + 원본 대비 검증 루프까지 포함 | 💰 유료 필요: Claude Code(Claude Max) 등 빌드에 쓰는 코딩 에이전트 구독/API 키 / ✅ 무료 대안: 엔진 자체는 오픈소스(MIT/Apache-2.0) 무료, Claude Code 무료 한도 내에서도 테스트 가능 |
| v0.dev · bolt.new · Lovable류 "AI로 웹사이트 복제" 서비스 | URL·스크린샷만 넣고 프롬프트 기반 생성, 원본과 비교·검증 단계는 없음 | 💰 대부분 구독제 |
| GPT Engineer · Cursor Composer | 코드 생성은 가능하나 "원본과 몇 % 일치" 같은 자동 검증이 없음 | ✅ 무료 플랜 존재 |

- 두근 라이브러리의 "레플리카" 스킬이 검증 단계 없이 프롬프트 한 번으로 끝나는 구조라면, 이 스킬의 Study(수집) → Check(비교) 개념만 떼어와 기존 스킬에 "완료 전 원본과 비교하라"는 체크리스트 한 단락만 추가해도 고도화 효과를 볼 수 있다.
- 완전 병합보다는 "간단 버전(프롬프트 한 줄)"과 "엔진 버전(Craft Anything, 검증 포함)"을 같은 문서 안에서 난이도별로 나눠 적는 방식이 자산 손실 없이 강화하는 방법이다.

## 주의사항

- 이 README만으로 확인할 수 없는 것: Claude Code가 내부적으로 받는 정확한 시스템 프롬프트, 실제 빌드 결과물의 품질, 그리고 두근 라이브러리에 있는 실제 "레플리카" 스킬 문서의 정확한 내용(이번 세션엔 로컬 파일을 직접 열어 비교할 도구가 연결되지 않아 추정 없이 단정하지 않았다).
- 책임 있는 사용 원칙이 명시돼 있다: 소유했거나 조사 허락을 받은 소프트웨어에만 쓸 것, DRM·로그인·안티치트 우회는 하지 않음, 로고·사진·텍스트는 소유/허가 확인 없이는 베끼지 않도록 에이전트에 지시돼 있음.
- 빌드 중 의존성 설치가 실제 코드를 실행한다(npm install 스크립트, Rust/Python 빌드 스크립트 등). 신뢰하지 않는 프로젝트에서 "always allow"를 누르면 이후 같은 명령이 묻지 않고 전부 허용되므로 주의. 설치 스크립트 없이 받으려면 `npm install --ignore-scripts`를 쓴다.
- 2026-11-23 기준 공개 저장소는 "early alpha" 상태이며, API 키 기반 다른 코딩 에이전트 연동이나 앱/게임의 행동 검증 일부는 "빌드는 됐지만 실사용 검증은 아직"인 항목으로 README에 명시돼 있다.

## 출처

- [https://github.com/storytold/craft-anything/releases/tag/v0.6.1](https://github.com/storytold/craft-anything/releases/tag/v0.6.1)
