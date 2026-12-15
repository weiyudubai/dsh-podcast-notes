"""新装机器的默认示例订阅：只保留喜马拉雅「东腔西调」，不再用已失效的 xyzfm 链接。"""
from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STORE = ROOT / "lib" / "store.js"
CLIENT = ROOT / "client.js"


class DefaultFeedsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.store = STORE.read_text(encoding="utf-8")
        cls.client = CLIENT.read_text(encoding="utf-8")

    def test_default_feeds_only_ximalaya_dongqiang(self):
        match = re.search(r"DEFAULT_FEEDS\s*=\s*\[(.*?)\]", self.store, re.S)
        self.assertIsNotNone(match)
        urls = re.findall(r"https?://[^\s'\"]+", match.group(1))
        self.assertEqual(urls, ["https://www.ximalaya.com/album/41153937.xml"])

    def test_no_xyzfm_left(self):
        self.assertNotIn("feed.xyzfm.space", self.store)
        self.assertNotIn("feed.xyzfm.space", self.client)

    def test_client_placeholder_uses_demo_feed(self):
        self.assertIn("https://www.ximalaya.com/album/41153937.xml", self.client)


if __name__ == "__main__":
    unittest.main(verbosity=2)
