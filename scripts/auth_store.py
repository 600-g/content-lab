"""초대코드 / 기기 토큰 저장소 — aiskillbox 전체 잠금(v4.6)의 단일 진실.

- 파일: logs/auth.json (0600). 코드는 평문(설정창 재조회·복사용 — company-hq invite_codes.json 과
  동일 판단), 기기 토큰은 sha256 해시만 (유출 시 auth.json 만으로는 로그인 불가).
- 코드 1개 → 기기 N대 (redeem 마다 토큰 발급), 코드 삭제 = 해당 기기 전부 로그아웃 (cascade).
- 권한 (v5.7, 코드 단위): role = "admin"(수집·설정·채팅 전부) | "user"(도서관만) · mcp = MCP 연동 허용.
  필드가 없는 v5.6 이전 코드는 전부 오너 기기라 admin+mcp 로 읽는다 (호환).
- CLI: python -m scripts.auth_store create [라벨] [--admin] [--mcp] | list | delete <code>
       | set <code> [--admin|--user] [--mcp|--no-mcp]

설계: docs/superpowers/specs/2026-08-22-invite-auth-design.md
"""
from __future__ import annotations

import hashlib
import json
import logging
import os
import secrets
import sys
import threading
import time
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PATH = PROJECT_ROOT / "logs" / "auth.json"

# 혼동 문자 (I/O/0/1) 제외 — 폰으로 옮겨 적을 때 실수 방지
_CODE_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
_CODE_PREFIX = "DGN"
_LAST_SEEN_THROTTLE_SEC = 60.0

ROLE_ADMIN = "admin"
ROLE_USER = "user"
_ROLES = (ROLE_ADMIN, ROLE_USER)


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S")


def _hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def _perms(meta: dict) -> dict:
    """코드 메타 → 권한. 필드 없는 레거시 코드는 admin+mcp (v5.6 까지는 오너 기기뿐이었다)."""
    role = meta.get("role")
    if role not in _ROLES:
        return {"role": ROLE_ADMIN, "mcp": bool(meta.get("mcp", True))}
    return {"role": role, "mcp": bool(meta.get("mcp", False))}


def device_name(ua: str) -> str:
    """User-Agent → 사람이 읽는 기기 이름 ("iPhone · Safari"). 브라우저가 아니면 앞 40자 그대로."""
    ua = str(ua or "")
    if not ua:
        return "알 수 없음"
    if not ua.startswith("Mozilla/"):
        return ua[:40]
    os_name = next((n for k, n in (("iPhone", "iPhone"), ("iPad", "iPad"), ("Android", "Android"),
                                   ("Windows", "Windows"), ("Macintosh", "Mac"), ("CrOS", "ChromeOS"),
                                   ("Linux", "Linux")) if k in ua), "기타")
    browser = next((n for k, n in (("SamsungBrowser", "삼성 인터넷"), ("Edg/", "Edge"), ("Whale", "웨일"),
                                   ("KAKAOTALK", "카카오톡"), ("Instagram", "인스타그램"), ("CriOS", "Chrome"),
                                   ("FxiOS", "Firefox"), ("Firefox", "Firefox"), ("Chrome", "Chrome"),
                                   ("Safari", "Safari")) if k in ua), "")
    return f"{os_name} · {browser}" if browser else os_name


def _norm_code(code: Optional[str]) -> str:
    return (code or "").strip().upper()


def _new_code() -> str:
    part = lambda: "".join(secrets.choice(_CODE_ALPHABET) for _ in range(4))  # noqa: E731
    return f"{_CODE_PREFIX}-{part()}-{part()}"


class AuthStore:
    """auth.json 1파일 저장소. 모든 공개 메서드는 스레드 안전."""

    def __init__(self, path: Path | str = DEFAULT_PATH) -> None:
        self.path = Path(path)
        self._lock = threading.Lock()
        self._data: dict = {"codes": {}, "sessions": {}}
        self._loaded = False
        self._mtime: float | None = None  # 마지막으로 읽어들인 auth.json 의 mtime
        self._last_seen_flush: dict[str, float] = {}  # token_hash -> 마지막 디스크 갱신 시각

    # ── 내부 IO ──────────────────────────────────────────────

    def _disk_mtime(self) -> Optional[float]:
        try:
            return self.path.stat().st_mtime
        except OSError:
            return None

    def _load(self) -> None:
        """auth.json 읽기. **디스크가 바뀌었으면 다시 읽는다.**

        예전엔 `if self._loaded: return` 한 번만 읽고 끝이라, 24시간 떠 있는 서버가
        기동 후의 디스크 변경을 영원히 못 봤다. 실측으로 확인된 두 가지 실패:

        1. `python -m scripts.auth_store create` 로 발급한 코드가 서버에서 **거부**된다
           ("초대코드가 올바르지 않아요"). CLAUDE.md 가 안내하는 코드 발급 절차 그대로인데
           재시작 전까지 안 먹힌다 — 코드를 건네받은 사람은 이유를 알 수 없다.
        2. 더 나쁜 쪽: `delete <code>` 가 "로그아웃된 기기 N대" 를 출력하는데 **실행 중인
           서버는 그 토큰을 계속 200 으로 통과시킨다.** 분실 기기·협업 종료 시 접근을
           끊었다고 믿지만 실제로는 안 끊긴다 (launchd KeepAlive 라 서버는 계속 떠 있다).

        mtime 비교라 정상 요청 경로에서는 stat() 한 번 비용만 든다.
        """
        mtime = self._disk_mtime()
        if self._loaded and mtime == self._mtime:
            return
        if mtime is not None:
            try:
                raw = json.loads(self.path.read_text(encoding="utf-8"))
                if isinstance(raw, dict):
                    self._data = {
                        "codes": dict(raw.get("codes") or {}),
                        "sessions": dict(raw.get("sessions") or {}),
                    }
            except Exception as e:  # noqa: BLE001
                logger.warning("auth.json 파싱 실패 — 빈 저장소로 시작 (bootstrap 으로 재진입): %s", e)
                self._data = {"codes": {}, "sessions": {}}
                # 파싱 실패한 mtime 을 기록해 매 요청마다 같은 파일을 다시 깨뜨리지 않게 한다.
        self._mtime = mtime
        self._loaded = True

    def _save(self) -> None:
        """반드시 self._lock 안에서 호출. atomic write + 0600."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(self._data, ensure_ascii=False, indent=1), encoding="utf-8")
        os.chmod(tmp, 0o600)
        tmp.replace(self.path)
        # 방금 우리가 쓴 내용을 '외부 변경' 으로 오인해 다시 읽지 않도록 mtime 갱신.
        self._mtime = self._disk_mtime()

    # ── 코드 관리 ────────────────────────────────────────────

    def create_code(self, label: str = "", *, role: str = ROLE_USER, mcp: bool = False) -> str:
        """새 코드는 기본 일반(도서관만)·MCP 꺼짐 — 관리자 권한은 명시적으로만 준다."""
        if role not in _ROLES:
            raise ValueError(f"role 은 {_ROLES} 중 하나")
        with self._lock:
            self._load()
            while True:
                code = _new_code()
                if code not in self._data["codes"]:
                    break
            self._data["codes"][code] = {
                "label": str(label or "").strip(), "created_at": _now(),
                "role": role, "mcp": bool(mcp),
            }
            self._save()
            return code

    def update_code(self, code: str, *, role: Optional[str] = None, mcp: Optional[bool] = None,
                    label: Optional[str] = None) -> Optional[dict]:
        """권한·라벨 변경. 없는 코드면 None. 레거시 코드는 이때 필드가 명시적으로 박힌다."""
        code = _norm_code(code)
        if role is not None and role not in _ROLES:
            raise ValueError(f"role 은 {_ROLES} 중 하나")
        with self._lock:
            self._load()
            meta = self._data["codes"].get(code)
            if meta is None:
                return None
            cur = _perms(meta)
            meta["role"] = role if role is not None else cur["role"]
            meta["mcp"] = bool(mcp) if mcp is not None else cur["mcp"]
            if label is not None:
                meta["label"] = str(label).strip()[:60]
            self._save()
            return {"code": code, "label": meta.get("label", ""), **_perms(meta)}

    def touch_mcp(self, code: Optional[str]) -> None:
        """코드 자체 Bearer 로 /mcp 를 쓴 시각 기록 (클로드 코드 연결 추적용). 60초 스로틀."""
        code = _norm_code(code)
        now = time.time()
        key = "mcp:" + code
        if now - self._last_seen_flush.get(key, 0.0) <= _LAST_SEEN_THROTTLE_SEC:
            return
        with self._lock:
            self._load()
            meta = self._data["codes"].get(code)
            if meta is None:
                return
            meta["mcp_last_used"] = _now()
            self._last_seen_flush[key] = now
            self._save()

    def perms_of_code(self, code: Optional[str]) -> Optional[dict]:
        """코드 → {role, mcp, label}. 없는 코드면 None."""
        code = _norm_code(code)
        if not code:
            return None
        with self._lock:
            self._load()
            meta = self._data["codes"].get(code)
            if meta is None:
                return None
            return {"label": meta.get("label", ""), **_perms(meta)}

    def code_allows_mcp(self, code: Optional[str]) -> bool:
        p = self.perms_of_code(code)
        return bool(p and p["mcp"])

    def list_codes(self) -> list[dict]:
        with self._lock:
            self._load()
            counts: dict[str, int] = {}
            devices: dict[str, list] = {}
            for s in self._data["sessions"].values():
                counts[s.get("code", "")] = counts.get(s.get("code", ""), 0) + 1
                devices.setdefault(s.get("code", ""), []).append(
                    {"name": device_name(s.get("device", "")), "last_seen": s.get("last_seen", "")})
            for v in devices.values():
                v.sort(key=lambda d: d["last_seen"], reverse=True)
            return [
                {
                    "code": code,
                    "label": meta.get("label", ""),
                    "created_at": meta.get("created_at", ""),
                    "sessions": counts.get(code, 0),
                    "devices": devices.get(code, []),
                    "mcp_last_used": meta.get("mcp_last_used", ""),
                    **_perms(meta),
                }
                for code, meta in sorted(
                    self._data["codes"].items(), key=lambda kv: kv[1].get("created_at", "")
                )
            ]

    def delete_code(self, code: str) -> int:
        """코드 삭제 + 그 코드로 발급된 세션 전부 회수. 삭제된 세션 수 반환."""
        with self._lock:
            self._load()
            if code not in self._data["codes"]:
                return 0
            del self._data["codes"][code]
            doomed = [h for h, s in self._data["sessions"].items() if s.get("code") == code]
            for h in doomed:
                del self._data["sessions"][h]
            self._save()
            return len(doomed)

    # ── 세션 ─────────────────────────────────────────────────

    def redeem(self, code: str, *, device: str = "") -> Optional[str]:
        """코드 → 기기 토큰 발급. 코드 무효면 None."""
        code = (code or "").strip().upper()
        with self._lock:
            self._load()
            if not code or code not in self._data["codes"]:
                return None
            token = secrets.token_urlsafe(32)
            self._data["sessions"][_hash_token(token)] = {
                "code": code,
                "device": str(device or "")[:120],
                "created_at": _now(),
                "last_seen": _now(),
            }
            self._save()
            return token

    def check_token(self, token: Optional[str]) -> bool:
        if not token:
            return False
        h = _hash_token(str(token))
        now = time.time()
        with self._lock:
            self._load()
            s = self._data["sessions"].get(h)
            if s is None:
                return False
            # last_seen 은 스로틀 갱신 — 요청마다 디스크 쓰기 방지
            if now - self._last_seen_flush.get(h, 0.0) > _LAST_SEEN_THROTTLE_SEC:
                s["last_seen"] = _now()
                self._last_seen_flush[h] = now
                self._save()
            return True

    def has_code(self, code: str) -> bool:
        """초대코드가 아직 살아있는지 — OAuth grant 지연 폐기 검증용."""
        code = (code or "").strip().upper()
        if not code:
            return False
        with self._lock:
            self._load()
            return code in self._data["codes"]

    def code_of_token(self, token: Optional[str]) -> Optional[str]:
        """기기 토큰 → 그것을 발급한 초대코드. OAuth grant 에 승인 주체를 박기 위해 필요."""
        if not token:
            return None
        with self._lock:
            self._load()
            s = self._data["sessions"].get(_hash_token(str(token)))
            return s.get("code") if s else None

    def revoke_token(self, token: Optional[str]) -> bool:
        """기기 토큰 1개만 회수 (로그아웃)."""
        if not token:
            return False
        h = _hash_token(str(token))
        with self._lock:
            self._load()
            if self._data["sessions"].pop(h, None) is None:
                return False
            self._save()
            return True

    def perms_of_token(self, token: Optional[str]) -> Optional[dict]:
        """기기 토큰 → {code, label, role, mcp}. 무효 토큰이면 None."""
        if not token:
            return None
        with self._lock:
            self._load()
            s = self._data["sessions"].get(_hash_token(str(token)))
            if s is None:
                return None
            meta = self._data["codes"].get(s.get("code", ""))
            if meta is None:
                return None
            return {"code": s["code"], "label": meta.get("label", ""), **_perms(meta)}

    def session_count(self) -> int:
        with self._lock:
            self._load()
            return len(self._data["sessions"])


_DEFAULT: Optional[AuthStore] = None
_DEFAULT_LOCK = threading.Lock()


def get_store() -> AuthStore:
    """운영용 기본 저장소 (logs/auth.json)."""
    global _DEFAULT
    with _DEFAULT_LOCK:
        if _DEFAULT is None:
            _DEFAULT = AuthStore()
        return _DEFAULT


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    store = get_store()
    if args[:1] == ["create"]:
        rest = [a for a in args[1:] if not a.startswith("--")]
        code = store.create_code(rest[0] if rest else "",
                                 role=ROLE_ADMIN if "--admin" in args else ROLE_USER,
                                 mcp="--mcp" in args)
        print(code)
        return 0
    if args[:1] == ["list"]:
        for row in store.list_codes():
            print(f"{row['code']}  {row['role']:5}  mcp={'on ' if row['mcp'] else 'off'}  "
                  f"기기 {row['sessions']}대  {row['label']}  ({row['created_at']})")
        return 0
    if args[:1] == ["delete"] and len(args) > 1:
        removed = store.delete_code(args[1])
        clients = 0
        try:   # 웹 삭제(auth_routes)와 같게 — /connect 셀프 발급 OAuth 클라이언트도 정리
            from scripts.mcp_remote.oauth_store import get_store as oauth_store
            clients = oauth_store().delete_clients_of_owner(_norm_code(args[1]))
        except Exception as e:  # noqa: BLE001
            logger.warning("셀프 발급 클라이언트 정리 실패: %s", e)
        print(f"삭제됨 — 로그아웃된 기기 {removed}대" + (f" · MCP 클라이언트 {clients}개" if clients else ""))
        return 0
    if args[:1] == ["set"] and len(args) > 1:
        flags = set(args[2:])
        role = ROLE_ADMIN if "--admin" in flags else ROLE_USER if "--user" in flags else None
        mcp = True if "--mcp" in flags else False if "--no-mcp" in flags else None
        row = store.update_code(args[1], role=role, mcp=mcp)
        if row is None:
            print("없는 코드")
            return 1
        print(f"{row['code']}  {row['role']}  mcp={'on' if row['mcp'] else 'off'}  {row['label']}")
        return 0
    print("사용법: python -m scripts.auth_store create [라벨] [--admin] [--mcp] | list | delete <code>"
          " | set <code> [--admin|--user] [--mcp|--no-mcp]")
    return 2


if __name__ == "__main__":
    sys.exit(main())
