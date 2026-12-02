"""search._cosine / semantic_rank — sumprod 최적화가 순수 파이썬 기준 구현과 같은 점수·순서를 내는지 검증 (네트워크 0)."""
from __future__ import annotations

import math
import random
import unittest

from scripts.library import search as lib_search


def _reference_cosine(a, b):
    dot = na = nb = 0.0
    for x, y in zip(a, b):
        dot += x * y
        na += x * x
        nb += y * y
    if na <= 0 or nb <= 0:
        return 0.0
    return dot / math.sqrt(na * nb)


class CosineTest(unittest.TestCase):
    def test_matches_reference_on_random_vectors(self):
        rng = random.Random(1)
        for _ in range(50):
            a = [rng.gauss(0, 1) for _ in range(64)]
            b = [rng.gauss(0, 1) for _ in range(64)]
            self.assertAlmostEqual(lib_search._cosine(a, b), _reference_cosine(a, b), places=12)

    def test_zero_norm_returns_zero(self):
        self.assertEqual(lib_search._cosine([0.0, 0.0], [1.0, 2.0]), 0.0)
        self.assertEqual(lib_search._cosine([1.0, 2.0], [0.0, 0.0]), 0.0)

    def test_accepts_tuples_and_generators(self):
        self.assertAlmostEqual(lib_search._cosine((1.0, 0.0), (1.0, 1.0)), 1 / math.sqrt(2), places=12)
        self.assertAlmostEqual(lib_search._cosine(iter([1.0, 0.0]), [1.0, 1.0]), 1 / math.sqrt(2), places=12)

    def test_semantic_rank_order_and_limit(self):
        vectors = {
            "a-skill": [1.0, 0.0, 0.0],
            "b-skill": [0.9, 0.1, 0.0],
            "c-skill": [0.0, 1.0, 0.0],
            "d-skill": [0.0, 0.0],          # 차원 불일치 → 무시
        }
        ranked = lib_search.semantic_rank([1.0, 0.0, 0.0], vectors, limit=2)
        self.assertEqual([slug for slug, _ in ranked], ["a-skill", "b-skill"])
        self.assertAlmostEqual(ranked[0][1], 1.0, places=12)


if __name__ == "__main__":
    unittest.main()


class EmbedFailureRetryTest(unittest.TestCase):
    """실패(None)는 5분 뒤 재시도, 성공은 계속 캐시 — 재기동 전까지 의미검색이 꺼지던 문제."""

    def test_failure_retried_after_ttl_success_cached(self):
        import sys
        import types
        from unittest import mock
        from scripts.library import search as S
        S._EMBED_CACHE.clear()
        calls = []
        fake = types.SimpleNamespace(embed=lambda q: calls.append(q) or (None if len(calls) == 1 else [0.1, 0.2]))
        with mock.patch.dict(sys.modules, {"scripts.analyzer.embedder": fake}), \
             mock.patch("scripts.analyzer.embedder", fake, create=True):
            self.assertIsNone(S._embed_query_cached("q"))
            self.assertIsNone(S._embed_query_cached("q"))          # TTL 안 — 재호출 없음
            self.assertEqual(len(calls), 1)
            v, t = S._EMBED_CACHE["q"]
            S._EMBED_CACHE["q"] = (v, t - S._EMBED_FAIL_RETRY_SEC - 1)
            self.assertEqual(S._embed_query_cached("q"), (0.1, 0.2))   # TTL 지나 재시도 성공
            S._embed_query_cached("q")
            self.assertEqual(len(calls), 2)                          # 성공은 캐시
        S._EMBED_CACHE.clear()
