"""Test việc dò tên và đổi model, với Gemini giả."""
import contextlib
import importlib
import io
import os
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

KEY = "AIzaFakeGeminiKey"
TEXT = ["gemini-helium", "gemini-4-hydrogen", "gemini-4-neon", "gemini-3.8-flash", "gemini-3.6-flash",
        "gemini-3-flash-preview", "gemini-3.5-flash-lite", "gemini-3.1-flash-lite", "gemma-4-31b-it"]
NOT_TEXT = ["gemini-3.8-flash-tts", "gemini-2.5-flash-image", "gemini-4-live", "gemini-nano-banana-3", "lyria-4"]


def run(*args, chosen=None, key=KEY, list_error=None):
    """Trả về (mã thoát, log, nội dung gemini_model.txt, module bot.models)."""
    def list_models(config):
        assert config["query_base"] is True
        if list_error:
            raise list_error
        items = [types.SimpleNamespace(name=f"models/{n}", display_name=None,
                                       supported_actions=["generateContent"]) for n in TEXT + NOT_TEXT]
        return items + [types.SimpleNamespace(name="models/gemini-embedding-2", display_name=None,
                                              supported_actions=["embedContent"]),
                        types.SimpleNamespace(name="models/gemini-khong-ro", display_name=None,
                                              supported_actions=None)]

    def generate_content(**kwargs):
        raise AssertionError("chọn model không được tốn lượt gọi")

    genai = types.ModuleType("google.genai")
    genai.Client = lambda **kwargs: types.SimpleNamespace(
        models=types.SimpleNamespace(list=list_models, generate_content=generate_content))
    google = types.ModuleType("google")
    google.genai = genai
    fakes = {"google": google, "google.genai": genai, "requests": types.ModuleType("requests")}

    for name in [n for n in sys.modules if n == "bot" or n.startswith("bot.")]:
        del sys.modules[name]
    out = io.StringIO()
    cwd = os.getcwd()
    with tempfile.TemporaryDirectory() as tmp:
        os.chdir(tmp)
        try:
            path = Path("gemini_model.txt")
            if chosen:
                path.write_text(chosen, encoding="utf-8")
            with mock.patch.dict(sys.modules, fakes), \
                    mock.patch.dict(os.environ, {"GEMINI_API_KEY": key}), \
                    contextlib.redirect_stdout(out):
                module = importlib.import_module("bot.models")
                code = module.main(list(args))
            saved = path.read_text(encoding="utf-8") if path.exists() else None
        finally:
            os.chdir(cwd)
    return code, out.getvalue(), saved, module


class FindTest(unittest.TestCase):
    def setUp(self):
        self.find = run()[3].find

    def test_resolves_names_as_people_type_them(self):
        available = {n: n for n in TEXT} | {"gemini-3.8-flash": "Gemini 3.8 Flash"}
        for typed, expected in {
            "Gemini 3.5 Flash-Lite": "gemini-3.5-flash-lite", "gemini 3.5 flash lite": "gemini-3.5-flash-lite",
            "3,5 flash-lite": "gemini-3.5-flash-lite", "models/gemini-3.8-flash": "gemini-3.8-flash",
            "3.8 FLASH": "gemini-3.8-flash", "Helium": "gemini-helium", "hydrogen": "gemini-4-hydrogen",
            "Gemini 3 Flash": "gemini-3-flash-preview", "Gemma 4": "gemma-4-31b-it",
        }.items():
            with self.subTest(typed):
                self.assertEqual(self.find(typed, available), (expected, []))

    def test_suggests_when_unsure_and_never_guesses(self):
        available = {n: n for n in TEXT}
        self.assertEqual(self.find("flash lite", available),
                         (None, ["gemini-3.1-flash-lite", "gemini-3.5-flash-lite"]))
        self.assertEqual(self.find("Gemini Heliun", available), (None, ["gemini-helium"]))
        for nonsense in ("xin chào bạn", "gemini 9.9 ultra max", "!!!", "", "gemini " * 20):
            with self.subTest(nonsense):
                self.assertEqual(self.find(nonsense, available), (None, []))


class ChooseTest(unittest.TestCase):
    def test_empty_shows_current_model_and_link(self):
        code, log, saved, module = run("", chosen="gemini-cu\n")
        self.assertEqual((code, saved), (0, "gemini-cu\n"))
        self.assertIn("`gemini-cu`", log)
        self.assertIn(module.PRICING_URL, log)

    def test_choose_saves_exact_name_without_calling_model(self):
        code, log, saved, _ = run(" Gemini Helium ")
        self.assertEqual((code, saved), (0, "gemini-helium\n"), log)

    def test_auto_removes_choice(self):
        for chosen in ("gemini-cu\n", None):
            code, log, saved, _ = run("Auto", chosen=chosen)
            self.assertEqual((code, saved), (0, None))
            self.assertIn("gemini-3.1-flash-lite", log)

    def test_failure_keeps_old_choice_and_hides_key(self):
        cases = {
            "chưa rõ model nào": (["flash lite"], {}, "- `gemini-3.5-flash-lite`"),
            "không có": (["gemini 9.9 ultra"], {}, "không tìm thấy"),
            "không viết chữ": (["gemini-3.8-flash-tts"], {}, "Chưa đổi"),
            "nano banana": (["gemini-nano-banana-3"], {}, "không tìm thấy"),
            "không hỏi được Google": (["helium"], {"list_error": RuntimeError(f"key {KEY}")}, "chưa hỏi được"),
            "thiếu key": (["helium"], {"key": ""}, "GEMINI_API_KEY"),
        }
        for name, (args, kwargs, expected) in cases.items():
            with self.subTest(name):
                code, log, saved, _ = run(*args, chosen="gemini-cu\n", **kwargs)
                self.assertEqual((code, saved), (1, "gemini-cu\n"))
                self.assertIn(expected, log)
                self.assertNotIn(KEY, log)


if __name__ == "__main__":
    unittest.main()
