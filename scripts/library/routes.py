"""라이브러리 Flask 엔드포인트 — app.py 가 register_library_routes(app) 으로 등록.

읽기 전용 공개 API (사이트 자체가 공개). 모든 응답 JSON envelope {ok, ...}, GET 에 CORS *.

  GET /api/library/search?q=&k=&category=&grade=&mode=hybrid|keyword&sort=relevance|recent|updated
  GET /api/library/skills?category=&grade=&sort=
  GET /api/library/skills/<slug>[?format=raw]
  GET /api/library/stats
  GET /api/library/archive           (v5.6 큐레이션이 보관한 스킬 메타 — skills_archive/)
  GET /catalog, /catalog.html        (인덱스 버전 키 캐시 + ETag)
  GET /librarian · POST /api/librarian/act (사서 주간 보고·확인 목록 — 관리자만, scripts.library.librarian)
  GET /api/library/librarian         (사서 요약 — 두근컴퍼니가 읽는다)
  GET /watch                         (새 스킬 후보 — 관리자만, scripts.library.watch)
  GET /archive                       (보관함 게시판 — 같은 템플릿, 검색만 로컬)
"""
from __future__ import annotations

import hashlib
import logging
import threading
from typing import Callable, Optional

from flask import Flask, Response, jsonify, request

from scripts.library import catalog as lib_catalog
from scripts.library import search as lib_search
from scripts.library.index import ARCHIVE_DIR, get_index, is_valid_slug, normalize_sort

logger = logging.getLogger(__name__)

_CATALOG_CACHE: dict = {"version": None, "html": "", "etag": ""}
_CATALOG_LOCK = threading.Lock()
# 게시글 상세 — 인덱스 버전이 바뀌면 통째로 버린다 (슬러그별 렌더 캐시)
_PAGE_CACHE: dict = {"version": None, "pages": {}}
_PAGE_LOCK = threading.Lock()


def _json_error(message: str, status: int) -> tuple[Response, int]:
    return jsonify({"ok": False, "error": message}), status


def register_library_routes(
    app: Flask,
    *,
    mirror_root=None,
    archive_root=None,
    embed_fn: Optional[Callable[[str], Optional[list[float]]]] = None,
    vectors_loader: Optional[Callable[[], dict]] = None,
) -> None:
    """mirror_root / archive_root / embed_fn / vectors_loader 는 테스트 주입용 — 운영에서는 기본값(None)."""

    def _index():
        return get_index(mirror_root)

    def _archive_index():
        return get_index(archive_root or ARCHIVE_DIR)

    def _used(slug: str, how: str) -> None:
        if mirror_root is None:          # 시험용 폴더로 띄운 것은 적지 않는다
            from scripts.library import usage
            usage.record(slug, how)

    @app.after_request
    def _library_cors(resp: Response) -> Response:
        if request.path.startswith("/api/library/") and request.method in ("GET", "OPTIONS"):
            resp.headers["Access-Control-Allow-Origin"] = "*"
            resp.headers["Access-Control-Allow-Methods"] = "GET, OPTIONS"
            # v4.6 전체 잠금 — 브라우저 cross-origin 호출은 X-Auth-Token 헤더로 인증
            resp.headers["Access-Control-Allow-Headers"] = "X-Auth-Token"
        return resp

    @app.get("/api/library/search")
    def library_search():
        q = request.args.get("q", "")
        k = request.args.get("k", lib_search.DEFAULT_K)
        res = lib_search.search(
            q,
            k=k,
            category=request.args.get("category") or None,
            grade=request.args.get("grade") or None,
            mode=request.args.get("mode", "hybrid"),
            sort=request.args.get("sort", "relevance"),
            index=_index(),
            embed_fn=embed_fn,
            vectors=vectors_loader() if vectors_loader else None,
        )
        return jsonify(res), (200 if res.get("ok") else 400)

    @app.get("/api/library/skills")
    def library_list():
        idx = _index()
        sort = normalize_sort(request.args.get("sort"))
        items = idx.filter(
            category=request.args.get("category") or None,
            grade=(request.args.get("grade") or "").upper() or None,
            sort=sort,
        )
        return jsonify({
            "ok": True,
            "total": len(items),
            "sort": sort,
            "index_version": idx.version,
            "items": [{**r.meta(), "page_url": lib_catalog.post_url(r.slug)} for r in items],
        })

    @app.get("/api/library/archive")
    def library_archive():
        idx = _archive_index()
        items = idx.filter(sort="updated")
        return jsonify({
            "ok": True,
            "total": len(items),
            "index_version": idx.version,
            "items": [{**r.meta(), "page_url": f"/archive#{r.slug}"} for r in items],
        })

    @app.get("/api/library/skills/<path:slug>")
    def library_get(slug: str):
        if not is_valid_slug(slug):
            return _json_error("잘못된 슬러그", 400)
        rec = _index().get(slug)
        if rec is None:
            return _json_error(f"스킬 없음: {slug}", 404)
        _used(slug, "api")
        if request.args.get("format") == "raw":
            return Response(rec.raw_md, mimetype="text/markdown")
        return jsonify({
            "ok": True,
            "slug": rec.slug,
            "meta": rec.meta(),
            "body_md": rec.body_md,
            "raw_md": rec.raw_md,
            "path": f"~/.claude/skills/{rec.slug}/SKILL.md",
            "page_url": lib_catalog.post_url(rec.slug),   # 사람이 읽는 게시글
            "catalog_url": f"/catalog#{rec.slug}",         # 구버전 링크 호환
        })

    @app.get("/api/library/stats")
    def library_stats():
        st = _index().stats()
        st["ok"] = True
        return jsonify(st)

    def _catalog_response() -> Response:
        idx = _index()
        n_archived = len(_archive_index().records)
        version = f"{idx.version}+a{n_archived}"   # 보관함 건수가 바뀌면 푸터 링크도 다시 그린다
        with _CATALOG_LOCK:
            if _CATALOG_CACHE["version"] != version:
                html_text = lib_catalog.render_catalog(idx, archived_count=n_archived)
                etag = '"' + hashlib.sha1(version.encode("utf-8")).hexdigest()[:20] + '"'
                _CATALOG_CACHE.update({"version": version, "html": html_text, "etag": etag})
                logger.info("카탈로그 재생성: %d건 (%d bytes)", len(idx.records), len(html_text))
            html_text = _CATALOG_CACHE["html"]
            etag = _CATALOG_CACHE["etag"]
        if request.headers.get("If-None-Match") == etag:
            resp = Response(status=304)
        else:
            resp = Response(html_text, mimetype="text/html")
        resp.headers["ETag"] = etag
        resp.headers["Cache-Control"] = "no-cache"
        return resp

    @app.get("/archive")
    def archive_page():
        """보관함 — 큐레이션이 내린 스킬. 되살리기는 CLI `scripts.library.curate --restore <slug>`."""
        idx = _archive_index()
        html_text = lib_catalog.render_catalog(idx, archive_mode=True)
        resp = Response(html_text, mimetype="text/html")
        resp.headers["Cache-Control"] = "no-cache"
        return resp

    @app.get("/librarian")
    def librarian_page():
        """사서 — 주간 보고와 확인 목록. /watch 처럼 관리자만 열린다."""
        from scripts.library import librarian
        latest = librarian.load_latest()
        resp = Response(librarian.render_page(latest, librarian.todo(latest), librarian.merged_list()), mimetype="text/html")
        resp.headers["Cache-Control"] = "no-store"
        return resp

    # 쓰기 경로는 /api/library/ 밖에 둔다 — 그 아래는 일반 사용자에게도 열린다
    @app.post("/api/librarian/act")
    def librarian_act():
        from scripts.library import librarian
        d = request.get_json(silent=True)   # JSON 만 받는다(다른 사이트의 폼 전송 차단)
        if not isinstance(d, dict):
            return _json_error("요청을 읽지 못했어요", 400)
        action, key = str(d.get("action") or ""), str(d.get("key") or "")
        from scripts.library import merge_draft as md
        merge = {"merge": md.start, "apply": md.apply, "cancel": md.cancel, "undo": md.undo}.get(action)
        ok, message = merge(key) if merge else librarian.act(action, key, str(d.get("slug") or ""))
        return (jsonify({"ok": True, "message": message}), 200) if ok else _json_error(message, 400)

    @app.get("/api/librarian/draft")
    def librarian_draft():
        from scripts.library import merge_draft as md
        keys = ("status", "message", "ahead", "md", "from_a", "from_b", "dropped")
        d = md.read(request.args.get("key", ""))
        return jsonify({"ok": True, "draft": {k: d[k] for k in keys if k in d}})

    @app.get("/api/library/librarian")
    def librarian_brief():
        from scripts.library import librarian
        latest = librarian.load_latest()
        return jsonify(librarian.brief(latest, len(librarian.todo(latest))))

    @app.get("/watch")
    def watch_page():
        """새 자료 알림의 후보. auth_routes 의 허용 목록에 넣지 않았으므로 관리자만 열린다."""
        from scripts.library import watch as lib_watch
        resp = Response(lib_watch.render_page(lib_watch.load_latest(), lib_watch.load_history()), mimetype="text/html")
        resp.headers["Cache-Control"] = "no-store"
        return resp

    @app.get("/catalog")
    def catalog_page():
        return _catalog_response()

    @app.get("/catalog.html")
    def catalog_page_html():
        return _catalog_response()

    @app.get("/skill/<path:slug>")
    def skill_post(slug: str):
        """게시글 상세 — 사이트 안에서 본문을 읽는 페이지 (외부 이탈은 [원본 ↗] 뿐)."""
        if not is_valid_slug(slug):
            return _json_error("잘못된 슬러그", 400)
        idx = _index()
        rec = idx.get(slug)
        if rec is None:
            idx = _archive_index()      # 보관된 스킬도 같은 상세 페이지로 읽힌다 (보관 배지는 렌더러가)
            rec = idx.get(slug)
        if rec is None:
            return _json_error(f"스킬 없음: {slug}", 404)
        _used(slug, "web")
        with _PAGE_LOCK:
            if _PAGE_CACHE["version"] != idx.version:
                _PAGE_CACHE.update({"version": idx.version, "pages": {}})
            cached = _PAGE_CACHE["pages"].get(slug)
            if cached is None:
                cached = lib_catalog.render_skill_page(rec, idx)
                _PAGE_CACHE["pages"][slug] = cached
        etag = '"' + hashlib.sha1(f"{idx.version}:{slug}".encode("utf-8")).hexdigest()[:20] + '"'
        if request.headers.get("If-None-Match") == etag:
            resp = Response(status=304)
        else:
            resp = Response(cached, mimetype="text/html")
        resp.headers["ETag"] = etag
        resp.headers["Cache-Control"] = "no-cache"
        return resp
