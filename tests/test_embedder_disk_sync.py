"""embedder 캐시가 다른 프로세스의 파일 변경을 덮어쓰지 않는지."""
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from scripts.analyzer import embedder


class EmbedderDiskSyncTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "embeddings.json"
        self.path.write_text(json.dumps({"a": {"vec": [1], "hash": "x"}}))
        self.patches = [
            mock.patch.object(embedder, "CACHE_PATH", self.path),
            mock.patch.object(embedder, "_CACHE", {}),
            mock.patch.object(embedder, "_CACHE_LOADED", False),
            mock.patch.object(embedder, "_CACHE_MTIME", None),
        ]
        for p in self.patches:
            p.start()

    def tearDown(self):
        for p in self.patches:
            p.stop()
        self.tmp.cleanup()

    def _external_write(self, data):
        self.path.write_text(json.dumps(data))
        st = self.path.stat()
        os.utime(self.path, (st.st_atime, st.st_mtime + 5))

    def test_external_change_survives_invalidate(self):
        embedder.all_cached()  # 메모리에 {"a"} 적재
        self._external_write({"a": {"vec": [1]}, "b": {"vec": [2]}})
        embedder.invalidate(["a"])
        self.assertEqual(set(json.loads(self.path.read_text())), {"b"})

    def test_external_delete_not_resurrected_on_embed(self):
        embedder.all_cached()
        self._external_write({})
        with mock.patch.object(embedder, "_call_gemini", return_value=[3]):
            embedder.get_or_embed("c", "text")
        self.assertEqual(set(json.loads(self.path.read_text())), {"c"})

    def test_all_cached_sees_external_change(self):
        embedder.all_cached()
        self._external_write({"z": {"vec": [9]}})
        self.assertEqual(set(embedder.all_cached()), {"z"})


if __name__ == "__main__":
    unittest.main()
