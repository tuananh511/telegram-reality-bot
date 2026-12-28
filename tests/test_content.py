"""Test luật nội dung và hàm che thông tin."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from bot import content, safelog  # noqa: E402


class ContentTest(unittest.TestCase):
    def test_every_type_builds_a_prompt(self):
        for name, description in content.CONTENT_TYPES.items():
            self.assertIn(description, content.quote_prompt(name))

    def test_parse_score(self):
        for text, score in {"9": 9, "10": 10, "Điểm: 8": 8, "không rõ": 0, "": 0}.items():
            self.assertEqual(content.parse_score(text), score, text)

    def test_duplicate_prompt_uses_last_20(self):
        prompt = content.duplicate_prompt("mới", [f"<{i}>" for i in range(30)])
        self.assertNotIn("<9>", prompt)
        self.assertIn("<10>", prompt)

    def test_good_quote_passes(self):
        self.assertIsNone(content.reject_reason("Im lặng cũng là một câu trả lời.", []))


class RedactTest(unittest.TestCase):
    def test_hides_ids_but_keeps_useful_text(self):
        text = safelog.redact("chat -1009876543210 @ai_do bot123456789:AAFakeFakeFakeFakeFake_x")
        self.assertEqual(text, "chat *** @*** bot***")
        self.assertEqual(safelog.redact("Too Many Requests: retry after 35"),
                         "Too Many Requests: retry after 35")


if __name__ == "__main__":
    unittest.main()
