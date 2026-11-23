"""전체 잠금 게이트 + 초대코드 인증 라우트 — app.py 가 register_auth(app, pin_ok=_pin_ok) 로 등록.

- before_request 게이트: allowlist(/login, /api/auth/redeem|bootstrap, /healthz, /sw.js,
  /favicon.ico, /static/* prefix, 원격 MCP 경로 — /mcp · /oauth/authorize|token|revoke|register ·
  /.well-known/oauth-protected-resource(/mcp) · /.well-known/oauth-authorization-server,
  전부 **정확 일치**로 나열되어 있으며 각자 자체 인증을 가진다, OPTIONS) 외 전부 인증 필요.
  쿠키 `aiskillbox_auth` 또는 헤더 `X-Auth-Token`.
- 미인증: /api/* → 401 JSON(need_login), 페이지 → 302 /login?next=<path>.
- bootstrap: ADMIN_PIN(주입된 pin_ok — app.py 의 무차별 대입 잠금 공유) 으로 첫 코드 발급 + 즉시 로그인.
  코드가 하나도 없어도 오너는 PIN 만으로 진입 (닭-달걀 해소, 전 기기 로그아웃 복구로도 사용).
- redeem 자체 무차별 대입 가드: 5회 실패 → 5분 잠금 (PIN 가드와 동일 파라미터).
- 역할 (v5.7): 일반(user) 코드는 _USER_EXACT/_USER_PREFIX 안에서만 움직인다 — 도서관·게시글·
  보관함·내 MCP 연동(/connect). 그 밖은 페이지면 /catalog 로 보내고 API 는 403 (fail-closed —
  새 라우트는 여기 적기 전까지 관리자 전용). 관리자 전용 링크는 `.admin-only` 클래스로 숨긴다.

설계: docs/superpowers/specs/2026-08-22-invite-auth-design.md
"""
from __future__ import annotations

import logging
import threading
import time
from typing import Callable, Optional
from urllib.parse import quote

from flask import Flask, g, jsonify, redirect, render_template, request

from scripts import auth_store as auth_store_mod
from scripts.auth_store import AuthStore

logger = logging.getLogger(__name__)

COOKIE_NAME = "aiskillbox_auth"
COOKIE_MAX_AGE = 400 * 24 * 3600  # Chrome 쿠키 수명 상한 (~400일) — 사실상 영구 자동로그인
LOGIN_PATH = "/login"

# 게이트 없이 통과하는 경로 (정확 일치 or prefix)
# 여기 있는 경로는 전부 **자체 인증**을 가진다: /mcp=Bearer 토큰, /oauth/token·/oauth/revoke=
# client_secret+PKCE, /oauth/authorize=쿠키+명시적 동의, /.well-known/*=비밀 없는 공개 메타데이터,
# /oauth/register=dynamic_registration 토글 off 면 404.
#
# 원격 MCP 경로를 **prefix 가 아니라 정확 일치로** 둔 이유: prefix("/oauth/") 는 그 아래 새 라우트를
# 추가하는 순간 자동으로 게이트 밖이 된다(fail-open). 정확 일치는 여기 명시적으로 적기 전까지
# 게이트 안에 남는다(fail-closed). 새 OAuth 엔드포인트를 추가하면 자체 인증을 넣고 이 목록에도 추가할 것.
_ALLOW_EXACT = {
    LOGIN_PATH, "/api/auth/redeem", "/api/auth/bootstrap", "/healthz", "/sw.js", "/favicon.ico",
    "/mcp",
    "/oauth/authorize", "/oauth/token", "/oauth/revoke", "/oauth/register",
    "/.well-known/oauth-protected-resource",
    "/.well-known/oauth-protected-resource/mcp",
    "/.well-known/oauth-authorization-server",
}
_ALLOW_PREFIX = ("/static/",)

# 일반(user) 코드가 들어갈 수 있는 곳 — 이 밖은 관리자 전용 (fail-closed)
USER_HOME = "/catalog"
CONNECT_PATH = "/connect"
_USER_EXACT = {
    "/catalog", "/catalog.html", "/archive", CONNECT_PATH,
    "/api/me", "/api/me/mcp-client", "/api/auth/logout",
}
_USER_PREFIX = ("/skill/", "/api/library/")

# 일반 사용자에게 내려가는 HTML 에서 관리자 전용 링크(＋ 수집 등)를 감춘다
_HIDE_ADMIN_CSS = "<style>.admin-only{display:none!important}</style>"

# claude.ai 커스텀 커넥터의 OAuth 콜백 — /connect 셀프 발급 클라이언트에 등록한다
CLAUDE_REDIRECT_URIS = (
    "https://claude.ai/api/mcp/auth_callback",
    "https://claude.com/api/mcp/auth_callback",
)

_REDEEM_MAX_FAILS = 5
_REDEEM_LOCK_SECONDS = 300

PinOk = Callable[[str], tuple[bool, str]]


class _RedeemGuard:
    """redeem 무차별 대입 방어 — 전역 카운터 (코드 공간이 32^8 이라 개별 IP 추적까지는 불필요)."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._fails = 0
        self._locked_until = 0.0

    def check(self) -> Optional[str]:
        with self._lock:
            wait = int(self._locked_until - time.time())
            if wait > 0:
                return f"시도 잠김 — {wait}초 후 재시도"
            return None

    def fail(self) -> None:
        with self._lock:
            self._fails += 1
            if self._fails >= _REDEEM_MAX_FAILS:
                self._locked_until = time.time() + _REDEEM_LOCK_SECONDS
                self._fails = 0

    def ok(self) -> None:
        with self._lock:
            self._fails = 0


def _request_token() -> str:
    return request.headers.get("X-Auth-Token", "") or request.cookies.get(COOKIE_NAME, "")


def _set_auth_cookie(resp, token: str):
    # Secure 미설정: localhost(http) + CF Tunnel(https 종단) 양쪽에서 동작해야 함.
    # HttpOnly + SameSite=Lax 로 JS 탈취/타사이트 전송 차단.
    # samesite="Lax" 는 /oauth/authorize 동의 POST 의 CSRF 방어이기도 하다 —
    # 그 엔드포인트에는 별도 CSRF 토큰이 없다. "None" 으로 바꾸면 아무 테스트도
    # 실패하지 않은 채 동의 화면이 CSRF 가능해진다.
    resp.set_cookie(
        COOKIE_NAME, token,
        max_age=COOKIE_MAX_AGE, httponly=True, samesite="Lax", path="/",
    )
    return resp


def _user_allowed(path: str) -> bool:
    return path in _USER_EXACT or any(path.startswith(p) for p in _USER_PREFIX)


def _default_oauth_store():
    from scripts.mcp_remote import oauth_store
    return oauth_store.get_store()


def _default_mcp_url() -> str:
    from scripts.mcp_remote import config as mcp_config
    return mcp_config.abs_url("/mcp", mcp_config.load())


def register_auth(
    app: Flask,
    *,
    pin_ok: PinOk,
    store: AuthStore | None = None,
    login_template: Optional[str] = "login.html",
    connect_template: Optional[str] = "connect.html",
    oauth_store_factory: Callable = _default_oauth_store,
    mcp_url_factory: Callable[[], str] = _default_mcp_url,
) -> None:
    """게이트 + 인증 라우트 등록. store/템플릿/oauth·mcp 팩토리는 테스트 주입용."""
    st = store or auth_store_mod.get_store()
    guard = _RedeemGuard()

    def _oauth():
        try:
            return oauth_store_factory()
        except Exception as e:  # noqa: BLE001 — 원격 MCP 가 꺼져 있어도 인증은 살아야 한다
            logger.warning("oauth 저장소 사용 불가: %s", e)
            return None

    def _mcp_url() -> str:
        try:
            return mcp_url_factory()
        except Exception:  # noqa: BLE001
            return "https://aiskillbox.600g.net/mcp"

    # ── 게이트 ──────────────────────────────────────────────

    @app.before_request
    def _auth_gate():
        if request.method == "OPTIONS":
            return None  # CORS preflight — 커스텀 헤더를 못 싣는 단계라 통과
        path = request.path
        if path in _ALLOW_EXACT or any(path.startswith(p) for p in _ALLOW_PREFIX):
            return None
        token = _request_token()
        if st.check_token(token):
            perms = st.perms_of_token(token)
            if perms is None:   # 토큰 확인과 조회 사이에 코드가 삭제됨
                return _deny(path)
            g.auth_perms = perms
            if perms["role"] == auth_store_mod.ROLE_ADMIN or _user_allowed(path):
                return None
            if path.startswith("/api/"):
                return jsonify({"ok": False, "error": "관리자 전용 기능이에요"}), 403
            return redirect(USER_HOME)
        return _deny(path)

    def _deny(path: str):
        if path.startswith("/api/"):
            return jsonify({"ok": False, "error": "로그인 필요 — 초대코드를 입력해주세요", "need_login": True}), 401
        nxt = quote(path, safe="")
        return redirect(f"{LOGIN_PATH}?next={nxt}")

    @app.after_request
    def _hide_admin_links(resp):
        """일반 사용자 HTML 에서 `.admin-only` 를 감춘다. 캐시는 역할별로 갈리므로 ETag 를 뗀다."""
        perms = getattr(g, "auth_perms", None)
        if (perms is None or perms["role"] == auth_store_mod.ROLE_ADMIN
                or resp.mimetype != "text/html" or resp.status_code != 200 or resp.direct_passthrough):
            return resp
        body = resp.get_data(as_text=True)
        if "</head>" in body:
            resp.set_data(body.replace("</head>", _HIDE_ADMIN_CSS + "</head>", 1))
            resp.headers.pop("ETag", None)
        return resp

    # ── 내 정보 · MCP 연동 탭 ────────────────────────────────

    def _me_payload(perms: dict) -> dict:
        client = None
        if perms["mcp"]:
            ost = _oauth()
            mine = ost.clients_of_owner(perms["code"]) if ost else []
            if mine:
                client = {"client_id": mine[-1]["client_id"], "created_at": mine[-1]["created_at"]}
        return {
            "ok": True, "code": perms["code"], "label": perms["label"],
            "role": perms["role"], "is_admin": perms["role"] == auth_store_mod.ROLE_ADMIN,
            "mcp": perms["mcp"], "mcp_url": _mcp_url(), "oauth_client": client,
        }

    @app.get("/api/me")
    def auth_me():
        return jsonify(_me_payload(g.auth_perms))

    @app.post("/api/me/mcp-client")
    def auth_me_mcp_client():
        """claude.ai 커넥터용 OAuth 클라이언트 셀프 발급 — 내 코드 전용, 재발급하면 이전 것은 폐기.

        secret 은 해시만 저장하므로 이 응답에서 한 번만 보인다.
        """
        perms = g.auth_perms
        if not perms["mcp"]:
            return jsonify({"ok": False, "error": "이 코드에는 MCP 연동 권한이 없어요 — 관리자에게 요청하세요"}), 403
        ost = _oauth()
        if ost is None:
            return jsonify({"ok": False, "error": "원격 MCP 가 꺼져 있어요"}), 503
        ost.delete_clients_of_owner(perms["code"])
        name = f"{perms['label'] or '코드'} ({perms['code'][-4:]})"
        client_id, secret = ost.create_client(
            name, list(CLAUDE_REDIRECT_URIS), source="self", owner_code=perms["code"])
        logger.info("MCP 클라이언트 셀프 발급 — %s", name)
        return jsonify({"ok": True, "client_id": client_id, "client_secret": secret,
                        "mcp_url": _mcp_url()})

    @app.get(CONNECT_PATH)
    def connect_page():
        if connect_template is None:
            return "CONNECT"
        return render_template(connect_template, me=_me_payload(g.auth_perms))

    @app.post("/api/auth/logout")
    def auth_logout():
        """이 기기만 로그아웃 — 같은 코드의 다른 기기·커넥터는 그대로."""
        st.revoke_token(_request_token())
        resp = jsonify({"ok": True})
        resp.delete_cookie(COOKIE_NAME, path="/")
        return resp

    # ── 로그인 페이지 ────────────────────────────────────────

    @app.get(LOGIN_PATH)
    def login_page():
        if login_template is None:  # 테스트: 템플릿 없이 등록
            return "LOGIN"
        return render_template(login_template)

    # ── 코드 입장 ───────────────────────────────────────────

    @app.post("/api/auth/redeem")
    def auth_redeem():
        locked = guard.check()
        if locked:
            return jsonify({"ok": False, "error": locked}), 429
        data = request.get_json(silent=True) or {}
        code = str(data.get("code", ""))
        device = str(data.get("device", "") or request.user_agent.string or "")
        token = st.redeem(code, device=device)
        if token is None:
            guard.fail()
            # 코드 존재 여부를 구분하지 않는 단일 문구 (코드 탐지 방지)
            return jsonify({"ok": False, "error": "초대코드가 올바르지 않아요"}), 401
        guard.ok()
        resp = jsonify({"ok": True, "token": token})
        return _set_auth_cookie(resp, token)

    # ── 관리자 첫 등록 / 복구 (PIN) ──────────────────────────

    @app.post("/api/auth/bootstrap")
    def auth_bootstrap():
        data = request.get_json(silent=True) or {}
        ok, reason = pin_ok(str(data.get("pin", "")))
        if not ok:
            return jsonify({"ok": False, "error": reason or "PIN 불일치"}), 401
        device = str(data.get("device", "") or request.user_agent.string or "")
        # 라벨에 기기를 박아 둔다 — "owner" 만 수십 개 쌓여 어느 게 어느 기기인지 모르던 문제
        code = st.create_code(f"owner · {auth_store_mod.device_name(device)}",
                              role=auth_store_mod.ROLE_ADMIN, mcp=True)
        token = st.redeem(code, device=device)
        logger.info("auth bootstrap — 오너 코드 발급 + 로그인 (device=%s)", device[:60])
        resp = jsonify({"ok": True, "code": code, "token": token})
        return _set_auth_cookie(resp, token)

    # ── 코드 관리 (로그인 게이트 통과 후 + PIN 이중 게이트) ───

    def _require_pin() -> Optional[tuple]:
        # 게이트가 관리자만 들여보내지만, 게이트 목록이 바뀌어도 새지 않게 여기서도 확인한다
        if getattr(g, "auth_perms", {}).get("role") != auth_store_mod.ROLE_ADMIN:
            return jsonify({"ok": False, "error": "관리자 전용 기능이에요"}), 403
        pin = request.headers.get("X-Admin-Pin", "")
        ok, reason = pin_ok(pin)
        if not ok:
            return jsonify({"ok": False, "error": reason or "PIN 필요"}), 403
        return None

    @app.get("/api/auth/codes")
    def auth_codes_list():
        denied = _require_pin()
        if denied:
            return denied
        rows = st.list_codes()
        ost = _oauth()
        conn = ost.connectors_by_invite() if ost else {}
        for r in rows:   # 어디에 붙어 있는지 — 기기 · claude.ai 커넥터 · 클로드 코드
            r["connectors"] = conn.get(r["code"], {"count": 0, "last_refresh": "", "clients": []})
        return jsonify({"ok": True, "codes": rows})

    @app.post("/api/auth/codes")
    def auth_codes_create():
        denied = _require_pin()
        if denied:
            return denied
        data = request.get_json(silent=True) or {}
        role = auth_store_mod.ROLE_ADMIN if data.get("admin") else auth_store_mod.ROLE_USER
        code = st.create_code(str(data.get("label", ""))[:60], role=role, mcp=bool(data.get("mcp")))
        return jsonify({"ok": True, "code": code})

    @app.patch("/api/auth/codes/<code>")
    def auth_codes_update(code: str):
        denied = _require_pin()
        if denied:
            return denied
        data = request.get_json(silent=True) or {}
        role = None
        if "admin" in data:
            role = auth_store_mod.ROLE_ADMIN if data["admin"] else auth_store_mod.ROLE_USER
        if role == auth_store_mod.ROLE_USER and code.strip().upper() == g.auth_perms["code"]:
            return jsonify({"ok": False, "error": "지금 쓰는 코드의 관리자 권한은 해제할 수 없어요"}), 400
        mcp = bool(data["mcp"]) if "mcp" in data else None
        label = str(data["label"]) if "label" in data else None
        row = st.update_code(code, role=role, mcp=mcp, label=label)
        if row is None:
            return jsonify({"ok": False, "error": "없는 코드"}), 404
        if mcp is False:
            ost = _oauth()
            if ost:
                ost.delete_clients_of_owner(row["code"])
        return jsonify({"ok": True, "code": row})

    @app.delete("/api/auth/codes/<code>")
    def auth_codes_delete(code: str):
        denied = _require_pin()
        if denied:
            return denied
        if code.strip().upper() == g.auth_perms["code"]:
            return jsonify({"ok": False, "error": "지금 쓰는 코드는 삭제할 수 없어요"}), 400
        removed = st.delete_code(code)
        ost = _oauth()
        if ost:
            ost.delete_clients_of_owner(code.strip().upper())
        return jsonify({"ok": True, "revoked_sessions": removed})
