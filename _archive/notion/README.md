# Notion 연동 보관 (2026-11-23 은퇴)

aiskillbox 는 이제 `skills/<slug>/SKILL.md` 만 원본으로 쓴다. 노션 DB 등록·허브 동기화·노션 페이지 일괄 수정 스크립트는 더 이상 쓰지 않아 여기로 옮겼다.

- `scripts/notion_client/` — 수집 시 노션 DB 등록(register)·보관(archive)·관련 스킬 연결(curator)
- `scripts/sync_hub.py` — 노션 허브 페이지 카테고리 목록 동기화
- `scripts/curate_db.py`·`notion_paging.py` — DB 정리·페이지 조회
- 나머지 `*.py` — 2026-05~08 노션 페이지 일괄 수정용 일회성 스크립트 (재실행 금지였던 것들)
- `docs/notion-migration.md` — 노션 → SKILL.md 원본 전환 기록

`scripts` 패키지 밖이라 import 되지 않는다. 다시 쓰려면 `scripts/` 로 되돌리고 `collect.py` 의 등록 단계를 git 이력(커밋 5bbf4f6 이전)에서 복원해야 한다.
노션 쪽 실제 DB·페이지는 노션 워크스페이스에 그대로 있다 (이 저장소에서 지우거나 보관 처리하지 않았다).
`.env` 의 NOTION_* 키는 이제 읽는 곳이 없다.

노션 페이지를 **읽는** 기능(사용자가 notion.site 링크를 스킬 출처로 넣을 때 — `scraper/router.py`·`scraper/web.py`)은 그대로 살아 있다.
