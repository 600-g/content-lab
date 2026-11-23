# 큐레이션 기준 시트 — "현재" 가 무엇인지

`scripts.library.curate` 가 스킬의 **최신성** 을 판정할 때 프롬프트에 그대로 넣는 기준이다.
모델·도구가 바뀌면 이 파일만 고친다 (코드 수정 불필요). 날짜는 이 시트를 손본 날.

기준일: 2026-10-10

## 현재 세대 모델 (이 이름이 본문에 있으면 최신)

- **Claude**: Claude 5 세대 — Opus 5.5 · Sonnet 5.5 · Haiku 5.5 · Fable 5.1 (API id `claude-opus-5-5` 등). Claude Code 는 구독(Max)으로 쓰며 `claude -p` 헤드리스 호출이 표준.
- **OpenAI**: GPT-5 계열 이후 (GPT-5.x · 코드명 "아스트라" 류 최신 플래그십). Codex CLI 현행.
- **Google**: Gemini 2.5 Flash / Pro 가 운영 기준 (무료 티어 하루 한도 공유 주의). 로컬은 Gemma 4 (Ollama).
- **이미지·영상**: Nano Banana(Gemini 이미지) · Midjourney v7+ · Higgsfield · Veo 3 · Kling · Seedance.

## 구세대 — 본문의 핵심 절차가 이걸 전제로 하면 `refresh` 후보

- Claude 3.x / Claude 4.x 전부 (Opus 4, Sonnet 4, Opus 4.1~4.8, Sonnet 4.5 …). "claude-sonnet-4-20250514" 류 날짜 id.
- GPT-4 / GPT-4o / GPT-4.1 / o1 / o3 / GPT-4.5. ChatGPT "플러그인" 시스템 (폐지).
- Gemini 1.5 / 2.0. PaLM. Bard.
- Llama 2 / 3.0. Stable Diffusion 1.5 (2.x/XL 은 참고용으로 남겨도 됨).
- Cursor 구버전 UI 지시(0.3x), Claude Code 초기 명령(`/project:` 접두 커맨드 등).

## 판정 원칙

1. **모델 이름 한 번 언급 = 낡음 아님.** 절차·명령·설정이 구세대 전용이라 **지금 따라 하면 안 되는** 경우만 `refresh`.
2. **원리·사고법·체크리스트(B 등급 성격)** 는 모델이 바뀌어도 유효하다 → `current`.
3. `archive` 는 다음 중 하나가 **확실** 할 때만 — 서비스 종료 · 기능 폐지로 재현 불가 · 라이브러리의 다른 스킬이 같은 목적을 더 최신으로 완전히 덮음 · 일회성 프로모션/이벤트 만료. 애매하면 `review`.
4. `refresh` 재작성 시 지킬 것 — 구조(제목·💡 한 줄·소제목)는 유지, 출처·원본 목록 그대로, 구세대 전용 문장만 현재 기준으로 바꾸고 바뀐 자리엔 "(2026-10 기준)" 처럼 시점을 적는다. 모르는 사실은 지어내지 말고 그 문장을 지운다.

## 라이브러리 운영 사실 (판정에 참고)

- 스킬 원본은 `skills/<slug>/SKILL.md`. 글로벌 설치본 `~/.claude/skills/<slug>/` 는 사본.
- 등급은 활용도 (S 즉시 실행 / A 절차형 / B 개념 / C 정보) — 큐레이션은 등급을 바꾸지 않는다 (그건 `regrade`).
- 보관된 스킬은 `skills_archive/` 로 이동하며 `/archive` 에서 읽을 수 있고 `--restore` 로 되살릴 수 있다.
