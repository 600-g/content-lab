"""v5.7 코드 권한 — 관리자/일반 + MCP (auth_store · 게이트 · /api/me · 셀프 발급 · /mcp 코드 Bearer).

네트워크 0 · 디스크는 tmpdir 만.
"""
from __future__ import annotations

import json
import shutil
import tempfile
import unittest
from pathlib import Path

from flask import Flask, Response, jsonify

from scripts.auth_routes import register_auth
from scripts.auth_store import AuthStore
from scripts.mcp_remote.oauth_store import OAuthStore
from scripts.mcp_remote.transport import register_transport

GOOD_PIN = "0910"
BASE = "https://aiskillbox.600g.net"
CFG = {"enabled": True, "public_base_url": BASE, "dynamic_registration": False,
       "allowed_origins": ["https://claude.ai"], "access_ttl_seconds": 3600,
       "refresh_ttl_seconds": 7776000}


def _pin_ok(supplied: str):
    return (True, "") if supplied == GOOD_PIN else (False, "PIN 불일치")


class StoreRolesTest(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp(prefix="roles_"))
        self.store = AuthStore(self.dir / "auth.json")

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def test_new_code_defaults_to_user_without_mcp(self):
        code = self.store.create_code("맹규")
        self.assertEqual(self.store.perms_of_code(code), {"label": "맹규", "role": "user", "mcp": False})

    def test_legacy_code_without_fields_is_admin_mcp(self):
        (self.dir / "auth.json").write_text(json.dumps(
            {"codes": {"DGN-AAAA-BBBB": {"label": "owner", "created_at": "x"}}, "sessions": {}}))
        p = self.store.perms_of_code("dgn-aaaa-bbbb")
        self.assertEqual((p["role"], p["mcp"]), ("admin", True))

    def test_update_and_token_perms(self):
        code = self.store.create_code("x")
        token = self.store.redeem(code)
        self.store.update_code(code, role="admin", mcp=True)
        self.assertEqual(self.store.perms_of_token(token)["role"], "admin")
        self.assertTrue(self.store.code_allows_mcp(code))
        self.store.update_code(code, mcp=False)
        self.assertFalse(self.store.code_allows_mcp(code))
        self.assertEqual(self.store.perms_of_code(code)["role"], "admin")   # 안 준 필드는 유지

    def test_bad_role_rejected(self):
        with self.assertRaises(ValueError):
            self.store.create_code("x", role="root")

    def test_revoke_token_only_that_device(self):
        code = self.store.create_code("x")
        a, b = self.store.redeem(code), self.store.redeem(code)
        self.assertTrue(self.store.revoke_token(a))
        self.assertFalse(self.store.check_token(a))
        self.assertTrue(self.store.check_token(b))


class GateRolesTest(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp(prefix="roles_gate_"))
        self.store = AuthStore(self.dir / "auth.json")
        self.ost = OAuthStore(self.dir / "oauth.json", auth_store=self.store)
        app = Flask(__name__)
        app.config["TESTING"] = True

        @app.get("/")
        def home():
            return "MAIN"

        @app.get("/catalog")
        def catalog():
            return Response('<html><head></head><body><a class="admin-only">수집</a></body></html>',
                            mimetype="text/html", headers={"ETag": '"v1"'})

        @app.get("/skill/<slug>")
        def skill(slug):
            return "POST " + slug

        @app.get("/api/library/search")
        def search():
            return jsonify({"ok": True})

        @app.post("/api/collect")
        def collect():
            return jsonify({"ok": True})

        @app.get("/api/chat/status")
        def chat():
            return jsonify({"ok": True})

        register_auth(app, store=self.store, pin_ok=_pin_ok, login_template=None,
                      connect_template=None, oauth_store_factory=lambda: self.ost,
                      mcp_url_factory=lambda: BASE + "/mcp")
        self.c = app.test_client()

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def _as(self, role: str, mcp: bool = False) -> str:
        code = self.store.create_code("t", role=role, mcp=mcp)
        self.c.post("/api/auth/redeem", json={"code": code})
        return code

    def test_user_lands_on_library_not_collect(self):
        self._as("user")
        r = self.c.get("/")
        self.assertEqual(r.status_code, 302)
        self.assertTrue(r.headers["Location"].endswith("/catalog"))
        self.assertEqual(self.c.get("/catalog").status_code, 200)
        self.assertEqual(self.c.get("/skill/abc").status_code, 200)
        self.assertEqual(self.c.get("/api/library/search?q=x").status_code, 200)
        self.assertEqual(self.c.get("/connect").status_code, 200)

    def test_user_blocked_from_admin_apis(self):
        self._as("user")
        self.assertEqual(self.c.post("/api/collect", json={}).status_code, 403)
        self.assertEqual(self.c.get("/api/chat/status").status_code, 403)
        self.assertEqual(self.c.get("/api/auth/codes", headers={"X-Admin-Pin": GOOD_PIN}).status_code, 403)

    def test_admin_keeps_everything(self):
        self._as("admin")
        self.assertEqual(self.c.get("/").status_code, 200)
        self.assertEqual(self.c.post("/api/collect", json={}).status_code, 200)
        self.assertEqual(self.c.get("/api/chat/status").status_code, 200)

    def test_user_html_hides_admin_links(self):
        self._as("user")
        r = self.c.get("/catalog")
        self.assertIn(b".admin-only{display:none", r.data)
        self.assertNotIn("ETag", r.headers)

    def test_admin_html_untouched(self):
        self._as("admin")
        r = self.c.get("/catalog")
        self.assertNotIn(b".admin-only{display:none", r.data)

    def test_me_reports_perms(self):
        code = self._as("user", mcp=True)
        d = self.c.get("/api/me").get_json()
        self.assertEqual((d["code"], d["role"], d["mcp"]), (code, "user", True))
        self.assertEqual(d["mcp_url"], BASE + "/mcp")

    def test_self_issue_client_requires_mcp(self):
        self._as("user")
        self.assertEqual(self.c.post("/api/me/mcp-client").status_code, 403)

    def test_self_issue_client_reissue_replaces_old(self):
        code = self._as("user", mcp=True)
        a = self.c.post("/api/me/mcp-client").get_json()
        self.assertTrue(a["client_secret"])
        self.assertTrue(self.ost.verify_client(a["client_id"], a["client_secret"]))
        b = self.c.post("/api/me/mcp-client").get_json()
        self.assertIsNone(self.ost.get_client(a["client_id"]))
        self.assertEqual([c["client_id"] for c in self.ost.clients_of_owner(code)], [b["client_id"]])
        self.assertIn("https://claude.ai/api/mcp/auth_callback",
                      self.ost.get_client(b["client_id"])["redirect_uris"])

    def test_admin_patch_roles_and_mcp_off_removes_clients(self):
        self._as("admin")
        h = {"X-Admin-Pin": GOOD_PIN}
        other = self.store.create_code("맹규", mcp=True)
        self.ost.create_client("x", ["https://claude.ai/api/mcp/auth_callback"], owner_code=other)
        r = self.c.patch(f"/api/auth/codes/{other}", json={"admin": True}, headers=h)
        self.assertEqual(r.get_json()["code"]["role"], "admin")
        self.c.patch(f"/api/auth/codes/{other}", json={"mcp": False}, headers=h)
        self.assertFalse(self.store.code_allows_mcp(other))
        self.assertEqual(self.ost.clients_of_owner(other), [])

    def test_create_with_perms(self):
        self._as("admin")
        h = {"X-Admin-Pin": GOOD_PIN}
        code = self.c.post("/api/auth/codes", json={"label": "가족", "admin": False, "mcp": True},
                           headers=h).get_json()["code"]
        row = [x for x in self.c.get("/api/auth/codes", headers=h).get_json()["codes"] if x["code"] == code][0]
        self.assertEqual((row["label"], row["role"], row["mcp"]), ("가족", "user", True))

    def test_admin_cannot_demote_or_delete_own_code(self):
        me = self._as("admin")
        h = {"X-Admin-Pin": GOOD_PIN}
        self.assertEqual(self.c.patch(f"/api/auth/codes/{me}", json={"admin": False}, headers=h).status_code, 400)
        self.assertEqual(self.c.delete(f"/api/auth/codes/{me}", headers=h).status_code, 400)

    def test_logout_only_this_device(self):
        code = self._as("user")
        other = self.store.redeem(code)
        self.c.post("/api/auth/logout")
        self.assertEqual(self.c.get("/catalog").status_code, 302)   # 로그인으로
        self.assertTrue(self.store.check_token(other))


class InviteBearerMcpTest(unittest.TestCase):
    """같은 초대코드로 MCP — /mcp 에 Bearer DGN-… (Claude Code 등)."""

    def setUp(self):
        from scripts.library import mcp_server as ms
        self._ms = ms
        self._saved = getattr(ms, "_FORCE_LOCAL", False)
        self.dir = Path(tempfile.mkdtemp(prefix="roles_mcp_"))
        self.auth = AuthStore(self.dir / "auth.json")
        self.st = OAuthStore(self.dir / "oauth.json", auth_store=self.auth)
        app = Flask(__name__)
        app.config["TESTING"] = True
        register_transport(app, store=self.st, cfg=CFG, auth_store=self.auth)
        self.c = app.test_client()

    def tearDown(self):
        self._ms._FORCE_LOCAL = self._saved
        shutil.rmtree(self.dir, ignore_errors=True)

    def _ping(self, token):
        return self.c.post("/mcp", json={"jsonrpc": "2.0", "id": 1, "method": "ping"},
                           headers={"Authorization": "Bearer " + token})

    def test_code_with_mcp_works(self):
        code = self.auth.create_code("x", mcp=True)
        self.assertEqual(self._ping(code).status_code, 200)
        self.assertEqual(self._ping(code.lower()).status_code, 200)

    def test_code_without_mcp_401(self):
        code = self.auth.create_code("x")
        self.assertEqual(self._ping(code).status_code, 401)

    def test_mcp_off_cuts_immediately(self):
        code = self.auth.create_code("x", mcp=True)
        self.auth.update_code(code, mcp=False)
        self.assertEqual(self._ping(code).status_code, 401)

    def test_oauth_grant_dies_when_mcp_off(self):
        code = self.auth.create_code("x", mcp=True)
        access, _, _ = self.st.issue_tokens(
            {"client_id": "c1", "resource": BASE + "/mcp", "scope": "skills:read",
             "invite_code": code}, access_ttl=600, refresh_ttl=600)
        self.assertEqual(self._ping(access).status_code, 200)
        self.auth.update_code(code, mcp=False)
        self.assertEqual(self._ping(access).status_code, 401)


if __name__ == "__main__":
    unittest.main()


class UsageTrackingTest(unittest.TestCase):
    """코드가 어디에 붙어 있는지 — 기기 이름 · claude.ai 커넥터 · 클로드 코드 마지막 사용."""

    def setUp(self):
        self.dir = Path(tempfile.mkdtemp(prefix="roles_usage_"))
        self.auth = AuthStore(self.dir / "auth.json")
        self.st = OAuthStore(self.dir / "oauth.json", auth_store=self.auth)

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def test_device_name(self):
        from scripts.auth_store import device_name
        self.assertEqual(device_name("Mozilla/5.0 (iPhone; CPU iPhone OS 18_7 like Mac OS X) AppleWebKit/605.1.15 "
                                     "(KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1"), "iPhone · Safari")
        self.assertEqual(device_name("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                                     "(KHTML, like Gecko) Chrome/130.0 Safari/537.36"), "Windows · Chrome")
        self.assertEqual(device_name("claude-code stdio MCP (맥 로컬)"), "claude-code stdio MCP (맥 로컬)")
        self.assertEqual(device_name(""), "알 수 없음")

    def test_list_codes_has_devices(self):
        code = self.auth.create_code("x")
        self.auth.redeem(code, device="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) Chrome/130 Safari/537")
        row = self.auth.list_codes()[0]
        self.assertEqual(row["devices"][0]["name"], "Mac · Chrome")
        self.assertEqual(row["mcp_last_used"], "")

    def test_connectors_by_invite(self):
        code = self.auth.create_code("x", mcp=True)
        cid, _ = self.st.create_client("맹규 (ABCD)", ["https://claude.ai/api/mcp/auth_callback"], owner_code=code)
        self.st.issue_tokens({"client_id": cid, "resource": BASE + "/mcp", "scope": "skills:read",
                              "invite_code": code}, access_ttl=60, refresh_ttl=600)
        c = self.st.connectors_by_invite()[code]
        self.assertEqual((c["count"], c["clients"]), (1, ["맹규 (ABCD)"]))
        self.assertTrue(c["last_refresh"])

    def test_bearer_use_is_recorded(self):
        code = self.auth.create_code("x", mcp=True)
        app = Flask(__name__)
        app.config["TESTING"] = True
        register_transport(app, store=self.st, cfg=CFG, auth_store=self.auth)
        app.test_client().post("/mcp", json={"jsonrpc": "2.0", "id": 1, "method": "ping"},
                               headers={"Authorization": "Bearer " + code})
        self.assertTrue(self.auth.list_codes()[0]["mcp_last_used"])

    def test_bootstrap_label_names_device(self):
        app = Flask(__name__)
        app.config["TESTING"] = True
        register_auth(app, store=self.auth, pin_ok=_pin_ok, login_template=None, connect_template=None,
                      oauth_store_factory=lambda: self.st, mcp_url_factory=lambda: BASE + "/mcp")
        app.test_client().post("/api/auth/bootstrap", json={
            "pin": GOOD_PIN, "device": "Mozilla/5.0 (iPhone; CPU iPhone OS 18_7) Safari/604.1"})
        self.assertEqual(self.auth.list_codes()[0]["label"], "owner · iPhone · Safari")

    def test_codes_list_includes_connectors(self):
        app = Flask(__name__)
        app.config["TESTING"] = True
        register_auth(app, store=self.auth, pin_ok=_pin_ok, login_template=None, connect_template=None,
                      oauth_store_factory=lambda: self.st, mcp_url_factory=lambda: BASE + "/mcp")
        c = app.test_client()
        c.post("/api/auth/redeem", json={"code": self.auth.create_code("me", role="admin")})
        rows = c.get("/api/auth/codes", headers={"X-Admin-Pin": GOOD_PIN}).get_json()["codes"]
        self.assertEqual(rows[0]["connectors"]["count"], 0)
