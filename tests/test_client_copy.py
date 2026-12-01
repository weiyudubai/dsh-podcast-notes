"""client.js 提示文案检查：确认导入 RSS 处的提示已更新。

小宇宙收紧官方 RSS 后，提示语改成引导用户把单集链接发给 AI 助手要
RSS/RSSHub 链接。这是纯展示文案，用静态检查防止回退到旧提示。
"""
from __future__ import annotations

import unittest
from pathlib import Path

CLIENT = Path(__file__).resolve().parents[1] / "client.js"


class AddFeedHelpCopyTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = CLIENT.read_text(encoding="utf-8")

    def test_new_prompt_present(self):
        """新提示：说清 RSS 收紧 + 引导找 AI 助手要 RSS/RSSHub 链接。"""
        self.assertIn("小宇宙收紧了官方 RSS", self.text)
        self.assertIn("发给 AI 助手", self.text)
        self.assertIn("帮我查这档播客的 RSS 或 RSSHub 链接", self.text)

    def test_old_prompt_removed(self):
        """旧提示(getpodcast.xyz 找现成 RSS)已移除。"""
        self.assertNotIn("找现成的常见播客 RSS", self.text)
        self.assertNotIn("getpodcast.xyz", self.text)

    def test_small_hint_updated(self):
        self.assertIn("支持标准 RSS 2.0 和 RSSHub 链接", self.text)


if __name__ == "__main__":
    unittest.main(verbosity=2)
