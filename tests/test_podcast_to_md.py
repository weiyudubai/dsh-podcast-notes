"""podcast_to_md.py 说话人分离改造的单元测试。

不依赖真实 FunASR 模型,用假 model 验证:
  1. sentence_info 被正确解析(说话人编号保留、毫秒→秒、空句过滤)
  2. 没有 sentence_info 时回退到字符级切句,spk 记 None
  3. markdown 输出带 [说话人N] 标签,fallback 不加标签
  4. process_one 只转写一次(防回归:曾经误调两遍导致耗时翻倍)
"""
from __future__ import annotations

import importlib.util
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import patch

VENDOR = Path(__file__).resolve().parents[1] / "vendor" / "podcast_to_md.py"
SPEC = importlib.util.spec_from_file_location("podcast_to_md", VENDOR)
mod = importlib.util.module_from_spec(SPEC)
sys.modules["podcast_to_md"] = mod
SPEC.loader.exec_module(mod)


class TranscribeSentencesTest(unittest.TestCase):
    def test_sentence_info_parsed_with_spk(self):
        """有 sentence_info:保留说话人编号,毫秒换秒,去掉空格与空句。"""
        fake = {
            "sentence_info": [
                {"text": "大 家 好 。", "start": 1000, "end": 2500, "spk": 0},
                {"text": "我 是 老 钱 。", "start": 3000, "end": 4500, "spk": 1},
                {"text": "   ", "start": 5000, "end": 5100, "spk": 0},  # 空句应被过滤
            ],
            "text": "ignored",
            "timestamp": [],
        }
        with patch.object(mod, "_run_model", return_value=fake):
            out = mod.transcribe_sentences(object(), b"x", ".wav")
        self.assertEqual(len(out), 2)
        self.assertEqual(out[0], {"start": 1.0, "end": 2.5, "text": "大家好。", "spk": 0})
        self.assertEqual(out[1], {"start": 3.0, "end": 4.5, "text": "我是老钱。", "spk": 1})

    def test_fallback_sets_spk_none(self):
        """没有 sentence_info:走字符级切句,每句 spk=None。"""
        fake = {
            "text": "未 来 AI 时 代 是 一 个 很 长 的 句 子 需 要 被 切 开 因 为 超 过 了 上 限",
            "timestamp": [[i * 200, (i + 1) * 200] for i in range(20)],
        }
        with patch.object(mod, "_run_model", return_value=fake):
            out = mod.transcribe_sentences(object(), b"x", ".wav")
        self.assertTrue(out)
        self.assertTrue(all(s["spk"] is None for s in out))
        self.assertTrue(all("text" in s and "start" in s and "end" in s for s in out))


class WriteMarkdownTest(unittest.TestCase):
    def _write(self, sentences):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "x.md"
            mod.write_markdown(p, "标题", "http://e", "http://a", "2026-01-01", sentences)
            return p.read_text(encoding="utf-8")

    def test_speaker_labels(self):
        txt = self._write([
            {"start": 0.0, "end": 1.0, "text": "开场", "spk": 0},
            {"start": 1.0, "end": 2.0, "text": "回应", "spk": 1},
            {"start": 2.0, "end": 3.0, "text": "第三人", "spk": 2},
        ])
        self.assertIn(f"{mod.format_timestamp(0.0)} [说话人1] 开场", txt)
        self.assertIn("[说话人2] 回应", txt)
        self.assertIn("[说话人3] 第三人", txt)
        self.assertIn("## 逐字稿", txt)

    def test_fallback_no_speaker_label(self):
        txt = self._write([{"start": 0.0, "end": 1.0, "text": "纯文字", "spk": None}])
        self.assertIn(f"{mod.format_timestamp(0.0)} 纯文字", txt)
        self.assertNotIn("说话人", txt)


class ProcessOneTest(unittest.TestCase):
    def test_transcribes_exactly_once(self):
        """回归:process_one 只能调一次模型,不能转写两遍。"""
        class FakeModel:
            def __init__(self):
                self.calls = 0

            def generate(self, input, **kwargs):
                self.calls += 1
                return [{
                    "sentence_info": [{"text": "你好。", "start": 0, "end": 1000, "spk": 0}],
                    "text": "你好。",
                    "timestamp": [[0, 1000]],
                }]

        model = FakeModel()
        with patch.object(mod, "download_audio", return_value=(b"fake", ".wav")):
            with patch.object(mod, "_current_device", "cpu", create=True):
                with tempfile.TemporaryDirectory() as d:
                    mod.process_one(
                        audio_url="http://a", title="T", show_name="S",
                        episode_url="http://e", published="p", index=1,
                        out_root=Path(d), model=model, keep_audio=False,
                    )
        self.assertEqual(model.calls, 1)


class FastModeTest(unittest.TestCase):
    """快速模式：PODCAST_NOTES_SPK=0 时不加载 cam++，只做转写+标点。"""

    def test_env_flag(self):
        with patch.dict(mod.os.environ, {"PODCAST_NOTES_SPK": "1"}):
            self.assertTrue(mod.speaker_diarization_enabled())
        with patch.dict(mod.os.environ, {"PODCAST_NOTES_SPK": "0"}):
            self.assertFalse(mod.speaker_diarization_enabled())
        with patch.dict(mod.os.environ, {}, clear=True):
            self.assertFalse(mod.speaker_diarization_enabled())

    def test_load_model_skips_campplus_in_fast_mode(self):
        captured = {}

        class FakeAutoModel:
            def __init__(self, **kwargs):
                captured.clear()
                captured.update(kwargs)

        fake = types.SimpleNamespace(AutoModel=FakeAutoModel)
        with patch.dict(sys.modules, {"funasr": fake}):
            mod.load_model("cpu", speaker=False)
            self.assertNotIn("spk_model", captured)
            self.assertEqual(captured["punc_model"], "ct-punc")
            mod.load_model("cpu", speaker=True)
            self.assertEqual(captured["spk_model"], "cam++")


if __name__ == "__main__":
    unittest.main(verbosity=2)
