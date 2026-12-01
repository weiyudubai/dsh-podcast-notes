"""README 发布前文案检查：RSS 指引不含已失效的小宇宙托管地址与过时站点。"""
from __future__ import annotations

import unittest
from pathlib import Path

README = Path(__file__).resolve().parents[1] / "README.md"


class ReadmeRssCopyTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = README.read_text(encoding="utf-8")

    def test_no_dead_xyzfm_sample(self):
        """不再用 feed.xyzfm.space 当 RSS 示例（该托管的 RSS 已大面积失效）。"""
        self.assertNotIn("feed.xyzfm.space", self.text)

    def test_no_outdated_sources(self):
        """不再推荐 getpodcast.xyz 与小宇宙 App 申请 RSS 这两种过时路径。"""
        self.assertNotIn("getpodcast.xyz", self.text)
        self.assertNotIn("获取播客 RSS 订阅", self.text)

    def test_rsshub_guidance_present(self):
        """改为引导用 AI 助手查 RSS/RSSHub 链接，并给出 RSSHub 示例。"""
        self.assertIn("rsshub.rssforever.com", self.text)
        self.assertIn("帮我查这档播客的 RSS 或 RSSHub 链接", self.text)


if __name__ == "__main__":
    unittest.main(verbosity=2)
