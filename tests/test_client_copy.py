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
        """不提 RSS 收紧、不点名具体 AI 助手。"""
        self.assertNotIn("收紧了官方 RSS", self.text)
        self.assertNotIn("比如 DeepSeek", self.text)

    def test_public_rss_directory_link(self):
        """保留 AI 助手提示，同时提供 getpodcast.xyz 的公开 RSS 链接。"""
        self.assertIn("href: 'https://getpodcast.xyz/'", self.text)
        self.assertIn("openExternalUrl('https://getpodcast.xyz/')", self.text)
        self.assertIn("找公开的 RSS 链接", self.text)

    def test_small_hint_updated(self):
        self.assertIn("支持标准 RSS 2.0 和 RSSHub 链接", self.text)


class BatchAndExportWiringTest(unittest.TestCase):
    """批量转写/出稿与导出是界面新功能，静态检查关键接线，防止被回退掉。"""

    @classmethod
    def setUpClass(cls):
        cls.text = CLIENT.read_text(encoding="utf-8")

    def test_batch_selection_present(self):
        self.assertIn("selectMode", self.text)
        self.assertIn("selectedKeys", self.text)
        self.assertIn("runBatch", self.text)
        self.assertIn("已选", self.text)

    def test_one_click_notes_present(self):
        self.assertIn("runOneClick", self.text)
        self.assertNotIn("'获取逐字稿'", self.text)

    def test_jobs_tab_present(self):
        self.assertIn("'进行中'", self.text)
        self.assertIn("batchJobs", self.text)

    def test_jobs_item_openable(self):
        """进行中列表里已完成的任务可以点开查看专家访谈稿。"""
        self.assertIn("openBatchItem", self.text)
        self.assertIn("点击查看专家访谈稿", self.text)
        self.assertIn("dpn-batch-item-open", self.text)

    def test_single_run_joins_jobs_list(self):
        """单集点「生成专家访谈稿」进入进行中列表，并和其他任务串行排队。"""
        self.assertIn("one-${Date.now()}-${runGuid}", self.text)
        self.assertIn("busyGuid", self.text)
        self.assertIn("runQueueRef", self.text)
        self.assertIn("runPumpRef", self.text)
        self.assertIn("enqueueRuns", self.text)
        self.assertIn("排队中…", self.text)
        self.assertIn("slice(0, 20)", self.text)
        self.assertIn("最近的 20 条任务", self.text)
        self.assertNotIn("最近 10 条任务", self.text)

    def test_interrupted_jobs_resume_on_reload(self):
        """刷新页面后，进行中里卡住的记录要能自动对账/续跑。"""
        self.assertIn("resumedRef", self.text)
        self.assertIn("const stuck = batchJobs.filter", self.text)

    def test_export_dialog_present(self):
        self.assertIn("function ExportDialog", self.text)
        self.assertIn("api('export'", self.text)
        self.assertIn("专家访谈稿", self.text)

    def test_speaker_diarization_setting_present(self):
        self.assertIn("speakerDiarization", self.text)


class DetailActionsTest(unittest.TestCase):
    """单期详情页：导出入口 + 图标按钮的悬停说明。"""

    @classmethod
    def setUpClass(cls):
        cls.text = CLIENT.read_text(encoding="utf-8")

    def test_detail_export_button_present(self):
        self.assertIn("'data-tip': '导出'", self.text)
        self.assertIn("openExportDialog([", self.text)

    def test_icon_tooltips_present(self):
        self.assertIn("'data-tip': '打开逐字稿'", self.text)
        self.assertIn("'data-tip': '打开专家访谈稿'", self.text)
        self.assertIn(".dpn-tip::after", self.text)

    def test_delete_feature_removed(self):
        self.assertNotIn("删除逐字稿", self.text)
        self.assertNotIn("removeArtifact", self.text)

    def test_open_original_podcast_copy(self):
        """标题和详情链接不再写死“小宇宙”，兼容喜马拉雅等其他来源。"""
        self.assertIn("title: '打开原播客页面'", self.text)
        self.assertIn("'打开原播客'", self.text)
        self.assertNotIn("在小宇宙打开", self.text)


if __name__ == "__main__":
    unittest.main(verbosity=2)
