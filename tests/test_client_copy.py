"""client.js 提示文案检查：确认导入 RSS 处的提示已更新。

提示语引导用户把单集链接发给 AI 助手要 RSS/RSSHub 链接。这是纯展示
文案，用静态检查防止回退到旧提示。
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
        """新提示：引导把单集链接发给 AI 助手要 RSS/RSSHub 链接。"""
        self.assertIn("发给 AI 助手", self.text)
        self.assertIn("帮我查这档播客的 RSS 或 RSSHub 链接", self.text)

    def test_removed_phrases(self):
        """不提 RSS 收紧、不点名具体 AI 助手、旧提示(getpodcast.xyz)移除。"""
        self.assertNotIn("收紧了官方 RSS", self.text)
        self.assertNotIn("比如 DeepSeek", self.text)
        self.assertNotIn("找现成的常见播客 RSS", self.text)
        self.assertNotIn("getpodcast.xyz", self.text)

    def test_small_hint_updated(self):
        self.assertIn("支持标准 RSS 2.0 和 RSSHub 链接", self.text)


if __name__ == "__main__":
    unittest.main(verbosity=2)
