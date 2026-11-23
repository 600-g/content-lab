"""scripts.library.curate — 격주 큐레이션 (판정 게이트 · 쿨다운 · refresh 검사 · archive/restore · created 백필).

네트워크 0 · 디스크 부작용 0: Claude 호출은 가짜 call, mirror/archive/global 은 전부 tmpdir, 임베딩은 embed=False.
"""
from __future__ import annotations

import json
import shutil
import tempfile
import unittest
import datetime as _dt
from pathlib import Path

from tests.fixtures import SKILLS, make_mirror, render_skill_md

from scripts.library import curate


def _judge(verdicts: dict[str, tuple[str, str]]):
    """slug → (verdict, confidence) 를 돌려주는 가짜 Claude. 프롬프트에 든 슬러그만 응답."""
    def call(prompt: str, schema=None, timeout=None):
        if schema is curate.REFRESH_SCHEMA:
            return None
        items = []
        for slug, (v, c) in verdicts.items():
            if f"### {slug}" in prompt:
                items.append({"slug": slug, "verdict": v, "confidence": c, "reason": f"{slug} 사유",
                              "outdated_items": ["GPT-4 기준 설명"] if v == "refresh" else []})
        return json.dumps({"items": items}, ensure_ascii=False)
    return call


class ParseJudgementTest(unittest.TestCase):
    def test_gates(self):
        raw = json.dumps({"items": [
            {"slug": "a", "verdict": "archive", "confidence": "medium", "reason": "r", "outdated_items": []},
            {"slug": "b", "verdict": "archive", "confidence": "high", "reason": "r", "outdated_items": []},
            {"slug": "c", "verdict": "refresh", "confidence": "low", "reason": "r", "outdated_items": ["x"]},
            {"slug": "d", "verdict": "nonsense", "confidence": "high", "reason": "r", "outdated_items": []},
            {"slug": "zzz", "verdict": "current", "confidence": "high", "reason": "r", "outdated_items": []},
        ]})
        out = curate.parse_judgement(raw, {"a", "b", "c", "d"})
        self.assertEqual(out["a"]["verdict"], "review")     # archive 는 high 만
        self.assertEqual(out["b"]["verdict"], "archive")
        self.assertEqual(out["c"]["verdict"], "review")     # refresh low → review
        self.assertEqual(out["d"]["verdict"], "review")     # enum 밖
        self.assertNotIn("zzz", out)                        # 기대 밖 슬러그 무시

    def test_garbage(self):
        self.assertEqual(curate.parse_judgement("not json", {"a"}), {})
        self.assertEqual(curate.parse_judgement(None, {"a"}), {})


class SelectDueTest(unittest.TestCase):
    def setUp(self):
        self.root = make_mirror()
        self.docs = curate.load_all(self.root)

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def test_unseen_and_stale_first_and_capped(self):
        today = _dt.date(2026, 10, 10)
        state = {"skills": {
            self.docs[0].slug: {"judged": "2026-10-08", "hash": self.docs[0].digest},   # 최근 — 제외
            self.docs[1].slug: {"judged": "2026-09-01", "hash": self.docs[1].digest},   # 쿨다운 지남
            self.docs[2].slug: {"judged": "2026-10-09", "hash": "stale"},                # 본문 바뀜 — 포함
        }}
        due = curate.select_due(self.docs, state, now=today, max_judge=10)
        slugs = [d.slug for d in due]
        self.assertNotIn(self.docs[0].slug, slugs)
        self.assertIn(self.docs[1].slug, slugs)
        self.assertIn(self.docs[2].slug, slugs)
        self.assertIn(self.docs[3].slug, slugs)                                         # 처음 보는 것
        # 처음/바뀐 것(0000)이 앞, 그 다음 오래된 판정
        self.assertEqual(slugs[-1], self.docs[1].slug)
        self.assertEqual(len(curate.select_due(self.docs, state, now=today, max_judge=1)), 1)

    def test_force_takes_all(self):
        state = {"skills": {d.slug: {"judged": "2026-10-10", "hash": d.digest} for d in self.docs}}
        self.assertEqual(len(curate.select_due(self.docs, state, now=_dt.date(2026, 10, 10))), 0)
        self.assertEqual(len(curate.select_due(self.docs, state, now=_dt.date(2026, 10, 10), force=True)), len(self.docs))


class RefreshValidationTest(unittest.TestCase):
    def setUp(self):
        self.root = make_mirror()
        self.doc = curate.load_skill(self.root / "notion-mcp-setup" / "SKILL.md")

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def test_identity_passes(self):
        self.assertEqual(curate.validate_refresh(self.doc, self.doc.text), [])

    def test_rejects_slug_change_source_loss_and_truncation(self):
        bad = self.doc.text.replace("name: notion-mcp-setup", "name: other")
        self.assertTrue(any("name" in p for p in curate.validate_refresh(self.doc, bad)))
        bad = self.doc.text.replace("  - https://ink-jay.notion.site/notion-mcp-1234\n", "")
        self.assertTrue(any("출처 누락" in p for p in curate.validate_refresh(self.doc, bad)))
        m = curate._FM_RE.match(self.doc.text)
        short = "---\n" + m.group(1) + "\n---\n# 제목\n"
        self.assertTrue(any("미만" in p for p in curate.validate_refresh(self.doc, short)))
        self.assertEqual(curate.validate_refresh(self.doc, "no frontmatter"), ["frontmatter 없음"])

    def test_apply_refresh_keeps_created_and_stamps_refreshed(self):
        gdir = Path(tempfile.mkdtemp(prefix="gskills_"))
        try:
            (gdir / "notion-mcp-setup").mkdir()
            (gdir / "notion-mcp-setup" / "SKILL.md").write_text(self.doc.text, encoding="utf-8")
            # 원본에 created 를 심는다
            self.doc.path.write_text(curate.fm_set(self.doc.text, "created", "2026-03-03"), encoding="utf-8")
            doc = curate.load_skill(self.doc.path)
            new_md = doc.text.replace("Notion 선택", "Notion 선택 (2026-10 기준)")
            new_md = curate.fm_del(new_md, "created")      # 모델이 created 를 떨궈도
            res = curate.apply_refresh(doc, new_md, global_dir=gdir, today="2026-10-10")
            text = doc.path.read_text(encoding="utf-8")
            self.assertIn("created: 2026-03-03", text)
            self.assertIn("refreshed: 2026-10-10", text)
            self.assertIn("(2026-10 기준)", text)
            self.assertTrue(res["global"])
            self.assertIn("refreshed: 2026-10-10", (gdir / "notion-mcp-setup" / "SKILL.md").read_text(encoding="utf-8"))
        finally:
            shutil.rmtree(gdir, ignore_errors=True)


class ArchiveRestoreTest(unittest.TestCase):
    def setUp(self):
        self.root = make_mirror()
        self.archive = Path(tempfile.mkdtemp(prefix="skills_archive_"))
        self.gdir = Path(tempfile.mkdtemp(prefix="gskills_"))
        self.backup = Path(tempfile.mkdtemp(prefix="backup_"))
        # 글로벌: content-lab 사본 1 + 남의 스킬(origin 다름) 1
        for slug in ("notion-mcp-setup",):
            (self.gdir / slug).mkdir()
            (self.gdir / slug / "SKILL.md").write_text((self.root / slug / "SKILL.md").read_text(encoding="utf-8"), encoding="utf-8")
        (self.gdir / "stock-analysis-prompts").mkdir()
        (self.gdir / "stock-analysis-prompts" / "SKILL.md").write_text("---\nname: stock-analysis-prompts\norigin: someone-else\n---\n# x\n", encoding="utf-8")

    def tearDown(self):
        for d in (self.root, self.archive, self.gdir, self.backup):
            shutil.rmtree(d, ignore_errors=True)

    def test_archive_moves_stamps_and_removes_lab_global_only(self):
        doc = curate.load_skill(self.root / "notion-mcp-setup" / "SKILL.md")
        res = curate.archive_skill(doc, "Notion MCP 가 공식 커넥터로 흡수됨", archive_dir=self.archive,
                                   global_dir=self.gdir, backup_dir=self.backup, today="2026-10-10")
        self.assertFalse((self.root / "notion-mcp-setup").exists())
        text = (self.archive / "notion-mcp-setup" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("archived: 2026-10-10", text)
        self.assertIn('archive_reason: "Notion MCP 가 공식 커넥터로 흡수됨"', text)
        self.assertTrue(res["global_removed"])
        self.assertFalse((self.gdir / "notion-mcp-setup").exists())
        self.assertTrue((self.backup / "notion-mcp-setup" / "SKILL.md").exists())
        self.assertTrue((self.backup / "global__notion-mcp-setup" / "SKILL.md").exists())

        doc2 = curate.load_skill(self.root / "stock-analysis-prompts" / "SKILL.md")
        res2 = curate.archive_skill(doc2, "x", archive_dir=self.archive, global_dir=self.gdir, today="2026-10-10")
        self.assertFalse(res2["global_removed"])                       # 남의 글로벌은 건드리지 않음
        self.assertTrue((self.gdir / "stock-analysis-prompts").exists())

    def test_restore_round_trip(self):
        doc = curate.load_skill(self.root / "notion-mcp-setup" / "SKILL.md")
        original = doc.text
        curate.archive_skill(doc, "r", archive_dir=self.archive, global_dir=self.gdir, today="2026-10-10")
        res = curate.restore_skill("notion-mcp-setup", mirror_dir=self.root, archive_dir=self.archive, global_dir=self.gdir)
        self.assertTrue(res["ok"])
        text = (self.root / "notion-mcp-setup" / "SKILL.md").read_text(encoding="utf-8")
        self.assertNotIn("archived:", text)
        self.assertNotIn("archive_reason:", text)
        self.assertEqual(text, original)
        self.assertFalse((self.archive / "notion-mcp-setup").exists())
        # 두 번 복원은 거부
        self.assertFalse(curate.restore_skill("notion-mcp-setup", mirror_dir=self.root, archive_dir=self.archive, global_dir=self.gdir)["ok"])

    def test_run_dry_run_changes_nothing_and_apply_respects_caps(self):
        docs = curate.load_all(self.root)
        verdicts = {
            "instagram-reels-script-automation": ("current", "high"),
            "notion-mcp-setup": ("archive", "high"),
            "stock-analysis-prompts": ("archive", "high"),
            "legacy-no-meta": ("refresh", "medium"),
        }
        state = {"skills": {}}
        before = sorted(p.name for p in self.root.iterdir())
        rep = curate.run(docs, call=_judge(verdicts), apply=False, state=state, reference="ref",
                         archive_dir=self.archive, global_dir=self.gdir, embed=False, today="2026-10-10")
        self.assertEqual(sorted(p.name for p in self.root.iterdir()), before)
        self.assertEqual(len(rep["judged"]), 4)
        self.assertTrue(all(r.get("dry_run") for r in rep["archived"] + rep["refreshed"]))
        self.assertEqual(state["skills"]["notion-mcp-setup"]["verdict"], "archive")

        state = {"skills": {}}
        rep = curate.run(docs, call=_judge(verdicts), apply=True, state=state, reference="ref",
                         archive_dir=self.archive, global_dir=self.gdir, backup_dir=self.backup,
                         max_archive=1, embed=False, today="2026-10-10")
        self.assertEqual(len(rep["archived"]), 1)                                  # 상한 1
        self.assertTrue(any("상한" in r["reason"] for r in rep["review"]))
        # refresh 는 가짜 Claude 가 재작성 응답을 안 줘서 실패로 기록되고 파일은 그대로
        self.assertTrue(any(r["stage"] == "refresh" for r in rep["failed"]))
        self.assertTrue((self.root / "legacy-no-meta" / "SKILL.md").exists())
        self.assertNotIn("legacy-no-meta", state["skills"])                        # 다음 회차 재판정
        self.assertIn("보관", curate.summarize(rep))

    def test_run_with_refresh_response_applies(self):
        docs = [curate.load_skill(self.root / "notion-mcp-setup" / "SKILL.md")]
        doc = docs[0]

        def call(prompt, schema=None, timeout=None):
            if schema is curate.REFRESH_SCHEMA:
                return json.dumps({"skill_md": doc.text.replace("Notion 선택", "Notion 선택 (2026-10 기준)"),
                                   "changes": ["모델명 갱신"]}, ensure_ascii=False)
            return json.dumps({"items": [{"slug": doc.slug, "verdict": "refresh", "confidence": "high",
                                          "reason": "구버전", "outdated_items": ["x"]}]})
        state = {"skills": {}}
        rep = curate.run(docs, call=call, apply=True, state=state, reference="ref", archive_dir=self.archive,
                         global_dir=self.gdir, embed=False, today="2026-10-10")
        self.assertEqual(len(rep["refreshed"]), 1)
        self.assertEqual(rep["failed"], [])
        text = doc.path.read_text(encoding="utf-8")
        self.assertIn("refreshed: 2026-10-10", text)
        self.assertIn("(2026-10 기준)", text)
        self.assertEqual(state["skills"][doc.slug]["hash"], curate.load_skill(doc.path).digest)   # 재판정 안 되게


class BackfillCreatedTest(unittest.TestCase):
    def setUp(self):
        self.root = make_mirror()
        self.gdir = Path(tempfile.mkdtemp(prefix="gskills_"))
        (self.gdir / "notion-mcp-setup").mkdir()
        (self.gdir / "notion-mcp-setup" / "SKILL.md").write_text(
            (self.root / "notion-mcp-setup" / "SKILL.md").read_text(encoding="utf-8"), encoding="utf-8")

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)
        shutil.rmtree(self.gdir, ignore_errors=True)

    def test_backfill_uses_git_date_or_mtime_and_is_idempotent(self):
        dates = {"notion-mcp-setup": "2026-05-15"}
        mt_before = (self.root / "legacy-no-meta" / "SKILL.md").stat().st_mtime
        rows = curate.backfill_created(self.root, global_dir=self.gdir, date_fn=lambda p: dates.get(p.parent.name, ""))
        self.assertEqual(len(rows), len(SKILLS))
        text = (self.root / "notion-mcp-setup" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("created: 2026-05-15", text)
        self.assertIn("created: 2026-05-15", (self.gdir / "notion-mcp-setup" / "SKILL.md").read_text(encoding="utf-8"))
        legacy = (self.root / "legacy-no-meta" / "SKILL.md")
        self.assertIn("created: " + _dt.date.fromtimestamp(mt_before).isoformat(), legacy.read_text(encoding="utf-8"))
        self.assertAlmostEqual(legacy.stat().st_mtime, mt_before, places=3)       # mtime 보존
        self.assertEqual(curate.backfill_created(self.root, global_dir=self.gdir, date_fn=lambda p: ""), [])




class CategoryPassHookTest(unittest.TestCase):
    """--apply 전체 실행 끝에서만 카테고리 점검이 돈다 (2026-11-23)."""

    def _args(self, **kw):
        import argparse
        base = dict(apply=True, only="", no_category_pass=False)
        base.update(kw)
        return argparse.Namespace(**base)

    def test_skipped_on_dry_run_only_or_flag(self):
        from unittest import mock
        from scripts.library import curate as cu, regrade as rg
        with mock.patch.object(rg, "load_all", side_effect=AssertionError("불리면 안 됨")):
            cu._maybe_category_pass(self._args(apply=False))
            cu._maybe_category_pass(self._args(only="a"))
            cu._maybe_category_pass(self._args(no_category_pass=True))

    def test_runs_regrade_on_recent_only(self):
        from unittest import mock
        from scripts.library import curate as cu, regrade as rg
        fake = [mock.Mock(path="new"), mock.Mock(path="old")]
        with mock.patch.object(rg, "load_all", return_value=fake), \
             mock.patch.object(rg, "_created_within", side_effect=lambda p, d: p == "new"), \
             mock.patch.object(rg, "regrade", return_value=[]) as m:
            cu._maybe_category_pass(self._args())
        docs = m.call_args.args[0]
        self.assertEqual([d.path for d in docs], ["new"])
        self.assertTrue(m.call_args.kwargs["keep_grade"])
        self.assertTrue(m.call_args.kwargs["recategorize"])


if __name__ == "__main__":
    unittest.main()
