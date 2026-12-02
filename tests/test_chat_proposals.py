"""scripts.chat.proposals / target — 제안 저장·만료·상한·diff 잘림, 대상 slug 검증·비밀 마스킹·잘림.

네트워크 0 · 디스크 부작용 0 (전부 tmp 디렉터리, 시각은 주입).
"""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from scripts.chat import proposals, target

BASE = "---\nslug: demo-skill\n---\n# Demo\n\n첫 줄\n둘째 줄\n"


class _Tmp(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.mirror = self.root / "mirror"
        (self.mirror / "demo-skill").mkdir(parents=True)
        self.skill = self.mirror / "demo-skill" / "SKILL.md"
        self.skill.write_text(BASE, encoding="utf-8")
        self.path = self.root / "chat_proposals.json"

    def tearDown(self):
        self._tmp.cleanup()

    def _create(self, content: str, now: float = 1000.0, summary: str = "요약") -> dict:
        return proposals.create("demo-skill", content, summary, mirror_dir=self.mirror,
                                path=self.path, now=now)


class ProposalStoreTest(_Tmp):
    def test_create_returns_unified_diff_and_counts(self):
        res = self._create(BASE.replace("첫 줄", "고친 줄"))
        self.assertTrue(res["ok"])
        self.assertEqual(res["added"], 1)
        self.assertEqual(res["removed"], 1)
        self.assertIn("-첫 줄", res["diff"])
        self.assertIn("+고친 줄", res["diff"])
        self.assertIn("(제안)", res["diff"])

    def test_create_never_touches_skill_file(self):
        before = self.skill.read_bytes()
        self._create(BASE + "추가 문단\n")
        self.assertEqual(self.skill.read_bytes(), before)

    def test_diff_truncated_at_400_lines_with_marker(self):
        big = "\n".join(f"줄 {i}" for i in range(1000))
        res = self._create(big)
        lines = res["diff"].splitlines()
        self.assertLessEqual(len(lines), proposals.MAX_DIFF_LINES + 1)
        self.assertIn("생략", lines[-1])

    def test_rejects_invalid_slug_and_missing_skill(self):
        with self.assertRaises(proposals.ProposalError):
            proposals.create("../evil", BASE + "x", "", mirror_dir=self.mirror, path=self.path, now=1)
        with self.assertRaises(proposals.ProposalError):
            proposals.create("ghost", BASE + "x", "", mirror_dir=self.mirror, path=self.path, now=1)

    def test_rejects_empty_and_noop(self):
        with self.assertRaises(proposals.ProposalError):
            self._create("   ")
        with self.assertRaises(proposals.ProposalError):
            self._create(BASE)

    def test_expires_after_24h_with_injected_clock(self):
        pid = self._create(BASE + "x\n", now=1000.0)["proposal_id"]
        self.assertIsNotNone(proposals.get(pid, path=self.path, now=1000.0 + 3600))
        self.assertIsNone(proposals.get(pid, path=self.path,
                                        now=1000.0 + proposals.TTL_SECONDS + 1))

    def test_capacity_drops_oldest(self):
        first = self._create(BASE + "0\n", now=1.0)["proposal_id"]
        for i in range(proposals.MAX_PROPOSALS):
            self._create(BASE + f"{i}-new\n", now=2.0 + i)
        self.assertIsNone(proposals.get(first, path=self.path, now=10.0))

    def test_summary_is_capped(self):
        pid = self._create(BASE + "q\n", summary="가" * 1000)["proposal_id"]
        self.assertEqual(len(proposals.get(pid, path=self.path, now=1000.0)["summary"]),
                         proposals.MAX_SUMMARY_CHARS)

    def test_apply_hash_mismatch_is_409_and_keeps_proposal(self):
        pid = self._create(BASE + "q\n")["proposal_id"]
        self.skill.write_text(BASE + "바뀜\n", encoding="utf-8")
        calls = []
        status, body = proposals.apply(pid, mirror_dir=self.mirror, path=self.path,
                                       edit_fn=lambda s, c: calls.append(s) or {"ok": True},
                                       refresh_fn=lambda: None, now=1000.0)
        self.assertEqual(status, 409)
        self.assertEqual(calls, [])
        self.assertIsNotNone(proposals.get(pid, path=self.path, now=1000.0))

    def test_apply_success_discards_and_refreshes(self):
        new = BASE + "적용됨\n"
        pid = self._create(new)["proposal_id"]
        seen = {}

        def edit(slug, content):
            seen.update(slug=slug, content=content)
            return {"ok": True}

        refreshed = []
        status, body = proposals.apply(pid, mirror_dir=self.mirror, path=self.path, edit_fn=edit,
                                       refresh_fn=lambda: refreshed.append(1), now=1000.0)
        self.assertEqual(status, 200)
        self.assertEqual(seen, {"slug": "demo-skill", "content": new})
        self.assertEqual(refreshed, [1])
        self.assertIsNone(proposals.get(pid, path=self.path, now=1000.0))

    def test_apply_edit_failure_is_422_and_keeps_proposal(self):
        pid = self._create(BASE + "q\n")["proposal_id"]
        status, _ = proposals.apply(pid, mirror_dir=self.mirror, path=self.path,
                                    edit_fn=lambda s, c: {"ok": False, "error": "스킬 없음"},
                                    refresh_fn=lambda: None, now=1000.0)
        self.assertEqual(status, 422)
        self.assertIsNotNone(proposals.get(pid, path=self.path, now=1000.0))

    def test_reload_follows_external_write_by_mtime(self):
        pid = self._create(BASE + "q\n", now=1000.0)["proposal_id"]
        self.assertTrue(proposals.discard(pid, path=self.path, now=1000.0))
        self.assertFalse(proposals.discard(pid, path=self.path, now=1000.0))

    def test_stored_file_is_owner_only(self):
        self._create(BASE + "q\n")
        self.assertEqual(self.path.stat().st_mode & 0o777, 0o600)


class TargetTest(_Tmp):
    def test_parse_accepts_only_skill_kind(self):
        self.assertIsNone(target.parse(None))
        self.assertEqual(target.parse({"kind": "skill", "slug": "demo-skill"}), "demo-skill")
        for bad in ({"kind": "file", "slug": "x"}, {"kind": "skill"}, "demo-skill", ["x"]):
            with self.assertRaises(target.TargetError):
                target.parse(bad)

    def test_validate_rejects_path_chars_and_unknown(self):
        idx = lambda: SimpleNamespace(records=[SimpleNamespace(slug="demo-skill")])
        target.validate("demo-skill", index_fn=idx)
        for bad in ("../demo-skill", "a/b", "Demo", "", "ghost"):
            with self.assertRaises(target.TargetError):
                target.validate(bad, index_fn=idx)

    def test_context_masks_secrets_and_truncates(self):
        secret = "AIza" + "x" * 30
        body = BASE + f"키={secret}\n" + ("가" * (target.MAX_BODY_CHARS + 500))
        (self.mirror / "demo-skill" / "SKILL.md").write_text(body, encoding="utf-8")
        ctx = target.build_context("demo-skill", "고쳐줘", mirror_dir=self.mirror)
        self.assertNotIn(secret, ctx)
        self.assertIn("[REDACTED]", ctx)
        self.assertIn("잘렸음", ctx)
        self.assertIn("propose_skill_edit", ctx)
        self.assertTrue(ctx.endswith("[사용자] 고쳐줘"))

    def test_conv_key_format(self):
        self.assertEqual(target.conv_key("demo-skill"), "skill:demo-skill")


if __name__ == "__main__":
    unittest.main()
