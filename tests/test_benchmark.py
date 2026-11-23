"""v5.8 🔍 벤치마킹 탭 — 링크 + 설명/질문 → 벤치마킹 스킬 (네트워크 0 · LLM 0 · 디스크 부작용 0).

보는 것:
- /api/collect mode=benchmark 입력 검증 (url·note 필수, note 상한, 짧은 note 허용) + 관리자 전용 경로 유지
- note 가 분석 프롬프트에 '사용자 요청(최우선 관점)' 으로 들어가는가 (일반 수집엔 안 들어가는가)
- CLI --benchmark/--note 파싱
- 중복 사다리: 벤치마킹 ↔ 일반 스킬은 같은 URL 이어도 합병하지 않고, 벤치마킹끼리는 합병한다
"""
from __future__ import annotations

import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from unittest import mock

import app as app_module
from scripts import auth_routes
from scripts import auth_store as auth_store_mod
from scripts import collect as collect_mod
from scripts.analyzer import prompt as prompt_mod
from scripts.analyzer.gemini import AnalysisResult
from scripts.scraper.router import ScrapeResult
from scripts.skill_builder import installer
from scripts.skill_builder.md_generator import render_skill_md

URL = "https://www.youtube.com/shorts/abcDEF12345"
NOTE = "이 쇼츠 어떤 AI 툴로 만든 건지 분석하고 똑같이 만드는 법 스킬로"
LONG = "영상 설명: AI 로 만든 댄스 영상. 장면마다 캐릭터가 바뀐다. " * 30


def _analysis(slug: str = "ai-dance-shorts") -> AnalysisResult:
    return AnalysisResult(
        skill_name=slug, skill_title_ko="AI 댄스 쇼츠 똑같이 만들기", category="콘텐츠",
        grade="A", grade_reason="재현 절차 있음", targets=[], summary="", when_to_use="",
        memo="", ai_tools=["CapCut"], tags=[], difficulty="중급",
        body_md="## 이게 뭔가요?\n### 질문에 대한 답\n추정입니다.\n" + "본문 " * 300,
        callout="이 스킬은 **AI 댄스 쇼츠**를 재현하는 벤치마킹 스킬입니다",
    )


def _scraped() -> ScrapeResult:
    return ScrapeResult(url=URL, source_type="youtube", title="AI dance", text=LONG, meta={}, ok=True)


# ── API ──────────────────────────────────────────────────────────
class ApiBenchmarkTest(unittest.TestCase):
    def setUp(self):
        app_module.app.config["TESTING"] = True
        self.client = app_module.app.test_client()
        for patcher in (
            mock.patch.object(app_module, "JOB_QUEUE", app_module.queue.Queue()),
            mock.patch.object(auth_store_mod.get_store(), "check_token", return_value=True),
            mock.patch.object(auth_store_mod.get_store(), "perms_of_token", return_value={
                "code": "DGN-TEST-TEST", "label": "t", "role": "admin", "mcp": False}),
            mock.patch.object(app_module, "_save_jobs"),
        ):
            patcher.start()
            self.addCleanup(patcher.stop)

    def _post(self, payload):
        return self.client.post("/api/collect", json=payload)

    def test_benchmark_job_queued_with_note(self):
        r = self._post({"mode": "benchmark", "url": URL, "note": NOTE})
        self.assertEqual(r.status_code, 200, r.data)
        job = app_module.JOBS[json.loads(r.data)["job_id"]]
        self.assertEqual(job["input_kind"], "benchmark")
        self.assertEqual(job["url"], URL)
        self.assertEqual(job["note"], NOTE)
        self.assertEqual(job["status"], "queued")

    def test_short_note_is_fine(self):
        """텍스트 탭의 200자 최소 규칙을 적용하지 않는다."""
        r = self._post({"mode": "benchmark", "url": URL, "note": "무슨 툴?"})
        self.assertEqual(r.status_code, 200, r.data)

    def test_missing_note_400(self):
        r = self._post({"mode": "benchmark", "url": URL, "note": "   "})
        self.assertEqual(r.status_code, 400)
        self.assertIn("note", json.loads(r.data)["error"])

    def test_missing_url_400(self):
        r = self._post({"mode": "benchmark", "note": NOTE})
        self.assertEqual(r.status_code, 400)

    def test_bad_url_400(self):
        for bad in ("ftp://x/y", "그냥 글자", "https://a b"):
            r = self._post({"mode": "benchmark", "url": bad, "note": NOTE})
            self.assertEqual(r.status_code, 400, bad)

    def test_note_over_limit_400(self):
        r = self._post({"mode": "benchmark", "url": URL,
                        "note": "가" * (prompt_mod.BENCHMARK_NOTE_MAX + 1)})
        self.assertEqual(r.status_code, 400)
        self.assertIn("너무 깁니다", json.loads(r.data)["error"])

    def test_text_with_benchmark_400(self):
        r = self._post({"mode": "benchmark", "url": URL, "note": NOTE, "text": LONG})
        self.assertEqual(r.status_code, 400)

    def test_unknown_mode_400(self):
        r = self._post({"mode": "hack", "url": URL})
        self.assertEqual(r.status_code, 400)

    def test_worker_passes_note_to_collect(self):
        r = self._post({"mode": "benchmark", "url": URL, "note": NOTE})
        jid = json.loads(r.data)["job_id"]
        with mock.patch.object(app_module, "collect", return_value={"ok": False, "stages": {}}) as c, \
             mock.patch.object(app_module, "_push_for_job"):
            app_module._run_job(jid)
        self.assertEqual(c.call_args.kwargs["note"], NOTE)
        self.assertEqual(c.call_args.args[0], URL)


class GateTest(unittest.TestCase):
    def test_collect_stays_admin_only(self):
        """일반(user) 코드는 /api/collect 를 못 쓴다 — 벤치마킹도 같은 엔드포인트라 같이 막힌다."""
        self.assertFalse(auth_routes._user_allowed("/api/collect"))


# ── 프롬프트 ─────────────────────────────────────────────────────
class PromptTest(unittest.TestCase):
    def _d(self, **meta):
        return {"url": URL, "source_type": "youtube", "title": "t", "text": LONG, "meta": meta}

    def test_note_goes_first_and_last(self):
        p = prompt_mod.build_prompt(self._d(benchmark_note=NOTE))
        self.assertTrue(p.startswith("[🔍 벤치마킹 요청 — 사용자 요청이 최우선 관점]"))
        self.assertIn("[사용자 요청 (최우선 관점)]\n" + NOTE, p)
        self.assertIn("확실", p)
        self.assertIn("추정을 사실처럼 쓰지 마라", p)
        self.assertEqual(p.count(NOTE), 2)

    def test_normal_prompt_has_no_benchmark_block(self):
        p = prompt_mod.build_prompt(self._d())
        self.assertNotIn("벤치마킹 모드", p)
        self.assertNotIn("벤치마킹 요청", p)

    def test_braces_in_note_do_not_break(self):
        p = prompt_mod.build_prompt(self._d(benchmark_note="{url} {text} {} 중괄호"))
        self.assertIn("{url} {text} {} 중괄호", p)

    def test_benchmark_block_uses_only_allowed_headings(self):
        """새 대제목을 만들지 않는다 — 블록 안의 '## ' 대제목은 전부 ALLOWED_HEADINGS."""
        import re
        heads = re.findall(r"^- ## ([^\n`]+?)(?:\s+—|\n)", prompt_mod.BENCHMARK_CONTEXT, re.MULTILINE)
        self.assertGreaterEqual(len(heads), 4)
        for h in heads:
            self.assertIn(h.strip(), prompt_mod.ALLOWED_HEADINGS, h)


# ── collect() ────────────────────────────────────────────────────
class CollectNoteTest(unittest.TestCase):
    def test_note_reaches_analyzer_meta(self):
        seen = {}

        def fake_analyze(d):
            seen.update(d)
            raise RuntimeError("stop")

        res = _scraped()
        with mock.patch.object(collect_mod, "scrape", return_value=res), \
             mock.patch("scripts.scraper.attachments.enrich",
                        return_value={"items": [], "added_chars": 0}), \
             mock.patch.object(collect_mod, "analyze", side_effect=fake_analyze):
            with self.assertRaises(RuntimeError):
                collect_mod.collect(URL, note=NOTE, register_notion=False)
        self.assertEqual(seen["meta"]["benchmark_note"], NOTE)
        self.assertNotIn("benchmark_note", res.meta)   # 원본 meta 는 그대로

    def test_note_with_paste_rejected(self):
        r = collect_mod.collect(URL, text=LONG, note=NOTE, register_notion=False)
        self.assertFalse(r["ok"])
        self.assertIn("벤치마킹", r["error_ko"])

    def test_slug_helpers(self):
        self.assertEqual(collect_mod._benchmark_slug("foo"), "foo-benchmark")
        self.assertEqual(collect_mod._benchmark_slug("foo-benchmark"), "foo-benchmark")
        self.assertEqual(collect_mod._benchmark_slug("foo-benchmark-2"), "foo-benchmark-2")
        self.assertTrue(collect_mod._slug_is_benchmark("x-benchmark-3"))
        self.assertFalse(collect_mod._slug_is_benchmark("benchmarking-tools"))

    def test_frontmatter_marker(self):
        a = _analysis("foo-benchmark")
        a.raw["_benchmark"] = True
        md = render_skill_md(a, URL, "youtube")
        fm = md.split("\n---", 1)[0]
        self.assertIn("\nkind: benchmark\n", fm)
        self.assertNotIn("kind:", render_skill_md(_analysis(), URL, "youtube").split("\n---", 1)[0])


def _write_skill(root: Path, slug: str, *, benchmark: bool, url: str = URL) -> Path:
    d = root / slug
    d.mkdir(parents=True)
    kind = "kind: benchmark\n" if benchmark else ""
    p = d / "SKILL.md"
    p.write_text(
        f"---\nname: {slug}\ndescription: d\norigin: content-lab\n{kind}created: 2026-11-01\n"
        f"grade: A\ndifficulty: 중급\ncategory: 콘텐츠\nai_tools: []\nsources:\n  - {url}\n---\n\n# t\n",
        encoding="utf-8")
    return p


class DedupLadderTest(unittest.TestCase):
    """임시 mirror 로 사다리 ①②④⑤ 를 돌린다. 실제 skills/·~/.claude/skills·embeddings.json 은 안 건드린다."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.saved: list[str] = []

        def by_slug(slug):
            p = self.root / slug / "SKILL.md"
            return p if p.exists() else None

        def fake_mirror(analysis, md):
            self.saved.append(md)
            return self.root / analysis.skill_name / "SKILL.md"

        for patcher in (
            mock.patch.object(installer, "LOCAL_MIRROR_DIR", self.root),
            mock.patch.object(collect_mod, "find_global_by_slug", return_value=None),
            mock.patch.object(collect_mod, "find_mirror_by_slug", side_effect=by_slug),
            mock.patch.object(collect_mod, "scrape", return_value=_scraped()),
            mock.patch("scripts.scraper.attachments.enrich",
                       return_value={"items": [], "added_chars": 0}),
            mock.patch("scripts.analyzer.dedup_finder.find_semantic_candidates", return_value=[]),
            mock.patch("scripts.analyzer.embedder.get_or_embed"),
            mock.patch.object(collect_mod, "install_skill", return_value=(None, True)),
            mock.patch.object(collect_mod, "mirror_skill", side_effect=fake_mirror),
        ):
            patcher.start()
            self.addCleanup(patcher.stop)

    def _run(self, slug: str, note: str):
        with mock.patch.object(collect_mod, "analyze", return_value=_analysis(slug)), \
             mock.patch.object(collect_mod, "merge_with_existing",
                               side_effect=lambda p, a, u, t: _analysis(p.parent.name)) as merge:
            r = collect_mod.collect(URL, note=note, register_notion=False)
        return r, merge

    def test_benchmark_does_not_merge_into_normal_skill_with_same_url(self):
        _write_skill(self.root, "ai-dance-shorts", benchmark=False)
        r, merge = self._run("ai-dance-shorts", NOTE)
        merge.assert_not_called()
        self.assertTrue(r["ok"], r)
        self.assertEqual(r["skill"]["name"], "ai-dance-shorts-benchmark")
        self.assertTrue(r["skill"]["benchmark"])
        self.assertIn("kind: benchmark", self.saved[-1])

    def test_benchmark_merges_into_existing_benchmark_of_same_url(self):
        p = _write_skill(self.root, "old-dance-benchmark", benchmark=True)
        _write_skill(self.root, "ai-dance-shorts", benchmark=False)
        r, merge = self._run("different-name", NOTE)
        merge.assert_called_once()
        self.assertEqual(merge.call_args.args[0], p)
        # merger 가 raw 를 새로 만들어도 벤치마킹 표시가 다시 실린다
        self.assertIn("kind: benchmark", self.saved[-1])
        self.assertEqual(r["skill"]["name"], "old-dance-benchmark")

    def test_normal_collect_does_not_merge_into_benchmark_skill(self):
        _write_skill(self.root, "old-dance-benchmark", benchmark=True)
        r, merge = self._run("ai-dance-shorts", "")
        merge.assert_not_called()
        self.assertEqual(r["skill"]["name"], "ai-dance-shorts")
        self.assertNotIn("kind: benchmark", self.saved[-1])

    def test_is_benchmark_skill_reads_frontmatter(self):
        self.assertTrue(collect_mod._is_benchmark_skill(
            _write_skill(self.root, "plain-name", benchmark=True)))
        self.assertFalse(collect_mod._is_benchmark_skill(
            _write_skill(self.root, "other", benchmark=False)))


# ── CLI ──────────────────────────────────────────────────────────
class CliTest(unittest.TestCase):
    def _main(self, argv):
        with mock.patch.object(collect_mod, "collect", return_value={"ok": True}) as c, \
             mock.patch("builtins.print"), mock.patch.object(collect_mod, "setup_logging"):
            code = collect_mod.main(argv)
        return code, c

    def _err(self, argv):
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as cm:
            self._main(argv)
        self.assertEqual(cm.exception.code, 2)

    def test_benchmark_with_note(self):
        code, c = self._main([URL, "--benchmark", "--note", NOTE, "--no-notion"])
        self.assertEqual(code, 0)
        self.assertEqual(c.call_args.kwargs["note"], NOTE)
        self.assertEqual(c.call_args.args[0], URL)

    def test_note_alone_implies_benchmark(self):
        _, c = self._main([URL, "--note", "무슨 툴?", "--no-notion"])
        self.assertEqual(c.call_args.kwargs["note"], "무슨 툴?")

    def test_benchmark_without_note_errors(self):
        self._err([URL, "--benchmark", "--no-notion"])

    def test_note_without_url_errors(self):
        self._err(["--note", NOTE, "--no-notion"])

    def test_note_with_text_errors(self):
        self._err([URL, "--note", NOTE, "--text", LONG, "--no-notion"])

    def test_note_too_long_errors(self):
        self._err([URL, "--note", "가" * (prompt_mod.BENCHMARK_NOTE_MAX + 1), "--no-notion"])

    def test_normal_url_passes_empty_note(self):
        _, c = self._main([URL, "--no-notion"])
        self.assertEqual(c.call_args.kwargs["note"], "")


if __name__ == "__main__":
    unittest.main()
