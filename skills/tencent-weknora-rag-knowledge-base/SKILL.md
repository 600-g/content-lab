---
name: tencent-weknora-rag-knowledge-base
description: **WeKnora**(텐센트, MIT)는 팀 문서를 모아 **출처가 달린 질의응답(RAG)**, 문서·도구로 여러 단계 일을 하는 **에이전트**, 자동 정리되는 **위키**를 한 지식베이스 위에서 쓰는 오픈소스 플랫폼이다. `docker compose up -d` 로 내 컴퓨터·서버에 띄우고 Ollama 로컬 모델도 붙일 수 있다.
origin: content-lab
created: 2026-10-24
grade: A
difficulty: 중급
category: 개발
ai_tools: ["도구무관"]
sources:
  - https://yeongseon.kr/archive/3d8d86104de2801eb0c7fc59e09a6344.html?fbclid=PAVERFWAUlrntleHRuA2FlbQIxMABwZG9mAmZkaWQWUPMGrgd2AmXWvAKPDrWRqt2sU1003nNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp2bqxqhYJw5zRrbt5RoIvH0b3ff_pK_a8_FKxBaHgBg0Rq8T-g5s0q7tKqIb_aem_1DQmyJyVTQ9sw_LU83Zg3Q
  - https://github.com/Tencent/WeKnora
  - https://weknora.weixin.qq.com/docs/
---

# 회사 문서로 출처 달린 AI 검색 만들기

💡 **WeKnora**(텐센트, MIT)는 팀 문서를 모아 **출처가 달린 질의응답(RAG)**, 문서·도구로 여러 단계 일을 하는 **에이전트**, 자동 정리되는 **위키**를 한 지식베이스 위에서 쓰는 오픈소스 플랫폼이다. `docker compose up -d` 로 내 컴퓨터·서버에 띄우고 Ollama 로컬 모델도 붙일 수 있다.

## 이게 뭔가요?

매뉴얼·회의록·정책 문서를 넣어 두면 "환불 기준이 뭐야?" 같은 질문에 **어느 문서 몇 번째 단락인지 인용**하며 답한다. 같은 지식베이스를 세 방식으로 쓴다.

| 모드 | 용도 |
|---|---|
| **RAG** | 하이브리드 검색·이미지 포함 문서 해석·인용이 달린 답변 |
| **에이전트** | 여러 단계 추론, 스킬·샌드박스(Docker/E2B), MCP 도구, 장기 기억, BrowserSkill 확장으로 내 브라우저 조작 |
| **위키** | 문서를 위키로 정리, 지식 그래프, 되돌리기 |

그 밖에:

- **자료 연결**: 노션·Confluence·GitLab·Feishu·RSS 등 자동 동기화, PDF·Word·엑셀·이미지·XMind 등 10여 형식
- **채널**: Slack·Telegram 등 메신저 Q&A, 외부 웹사이트 임베드 위젯, **내장 MCP 서버**(Claude·Cursor 에서 지식베이스 조회), 범위 지정 API 키
- **모델**: OpenAI·Gemini·DeepSeek·Qwen·Ollama 등 29개 공급자. LLM·벡터 DB·저장소 모두 교체 가능
- **운영**: 워크스페이스별 권한 4단계·감사 로그, Langfuse 추적

최신 v0.8.3, 깃허브 스타 약 35,000개(2026-10 확인). 한국어 README(`README_KO.md`)가 있다.

💰 유료 필요: 클라우드 LLM(OpenAI·Gemini 등)을 붙이면 그 API 사용료
✅ 무료 대안: Ollama 로컬 모델로 돌리면 서버 전기료 외 0원

## 따라하기

### 1. 준비물

- Docker, Docker Compose, Git
- 메모리 넉넉한 컴퓨터(로컬 모델까지 돌리면 특히)

### 2. 설치·실행

```bash
git clone https://github.com/Tencent/WeKnora.git
cd WeKnora
cp .env.example .env    # 파일 안 주석을 보며 모델·저장소 설정
docker compose pull
docker compose up -d
```

| 서비스 | 주소 |
|---|---|
| 웹 화면 | `http://localhost` |
| 백엔드 API | `http://localhost:8080` |
| Langfuse 추적 | `http://localhost:3000` |

`http://localhost` 를 열고 첫 화면 안내(온보딩)를 따라 모델을 연결하고 지식베이스를 만든다.

### 3. 로컬 모델(Ollama) 쓰기

```bash
ollama serve > /dev/null 2>&1 &
```

임베딩 모델 이름·`OLLAMA_BASE_URL`·메모리 안내는 공식 문서의 Configuration 페이지를 따른다.

### 4. 추가 기능 켜기

```bash
docker compose --profile neo4j --profile minio up -d   # 지식 그래프 + 객체 저장소
docker compose --profile full up -d                    # 전부
docker compose down                                    # 정지
```

### 5. 업그레이드

`.env` 의 `WEKNORA_VERSION` 을 바꾸고 `docker compose pull && docker compose up -d`. **`up -d` 만 하면 옛 이미지를 재사용**해 버전이 안 맞는다.

## 활용 예시

- **사내 규정 챗봇**: 인사·환불·보안 규정 PDF 를 올리고 Slack 에 연결 → 직원 질문에 문서 인용으로 답변
- **노션 지식 자동 동기화**: 팀 노션을 연결해 두면 문서가 바뀔 때 지식베이스도 갱신
- **Claude 에서 우리 문서 검색**: 내장 MCP 서버를 Claude Code·Claude 앱에 연결 → "WeKnora 에서 작년 계약 조건 찾아줘"
- **고객 문의 위젯**: 제품 매뉴얼로 만든 지식베이스를 웹사이트 임베드 위젯으로 공개
- **원문의 다른 두 도구와 함께**: 웹에서 자료를 모으는 건 `tencent-browserskill-logged-in-browser-agent`, 코드 보안 점검은 `cloudflare-security-audit-skill`

## 주의사항

- 공식 문서·예시 일부가 중국 서비스(WeChat·Feishu·Tencent Cloud) 기준이다. 자체 설치(Docker)는 그와 무관하게 쓸 수 있다
- 외부 공개(임베드·API)를 하면 지식베이스 내용이 노출될 수 있다. 공개용과 사내용 지식베이스를 나누고 API 키 범위를 좁힌다
- 클라우드 LLM 을 쓰면 문서 내용이 그 공급자에게 전달된다. 민감 문서는 로컬 모델로
- 에이전트 모드의 샌드박스·브라우저 조작은 권한이 크다 — 필요한 도구만 켠다
- 버전·스타 수는 2026-10 기준

## 출처

- [원문 소개글 (yeongseon.kr)](https://yeongseon.kr/archive/3d8d86104de2801eb0c7fc59e09a6344.html)
- [https://github.com/Tencent/WeKnora](https://github.com/Tencent/WeKnora)
- [https://weknora.weixin.qq.com/docs/](https://weknora.weixin.qq.com/docs/)
