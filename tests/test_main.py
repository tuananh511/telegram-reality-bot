"""Chạy main.py thật trong thư mục tạm, với Gemini, Telegram, đồng hồ và random giả.

Không có request nào ra mạng: module `requests` và `google.genai` đều bị thay thế.
"""
import contextlib
import datetime as real_datetime
import io
import json
import os
import random
import runpy
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
MAIN = ROOT / "main.py"
sys.path.insert(0, str(ROOT))

TOKEN = "1234567890:AAFakeTokenFakeTokenFakeTokenFake_x"
CHAT_ID = "-1009876543210"
GEMINI_KEY = "AIzaFakeGeminiKey"
SECRETS = [TOKEN, "AAFakeToken", CHAT_ID, "9876543210", GEMINI_KEY,
           "Nguyen Van Bi Mat", "bimat_user", "bimat_bot", "1234567890"]

QUOTE = "Càng cố chứng minh mình đúng, càng ít người muốn lắng nghe."
OLD = ["quote cũ"]

OK_BODY = {
    "ok": True,
    "result": {
        "message_id": 5,
        "from": {"id": 1234567890, "is_bot": True, "username": "bimat_bot"},
        "chat": {"id": int(CHAT_ID), "first_name": "Nguyen Van Bi Mat",
                 "username": "bimat_user"},
        "text": QUOTE,
    },
}


class FakeRequestException(IOError):
    pass


class FakeConnectionError(FakeRequestException):
    pass


class FakeTimeout(FakeRequestException):
    pass


class ApiError(Exception):
    """Giống google.genai.errors.APIError: có mã HTTP trong `code`."""
    def __init__(self, code, text=""):
        super().__init__(f"{code} {text}")
        self.code = code


NOT_FOUND = ApiError(404, "NOT_FOUND")
NOT_FREE = ApiError(429, "RESOURCE_EXHAUSTED free_tier_requests, limit: 0, model: x")
OUT_OF_QUOTA = ApiError(429, "RESOURCE_EXHAUSTED free_tier_requests, limit: 20, model: x")
BUSY = ApiError(503, "UNAVAILABLE")
DEFAULTS = ["gemini-3.1-flash-lite", "gemini-3.5-flash-lite", "gemini-2.5-flash-lite"]


class FakeResponse:
    def __init__(self, status, body):
        self.status_code = status
        self.text = body if isinstance(body, str) else json.dumps(body)

    def json(self):
        return json.loads(self.text)


class Result:
    pass


def run_bot(gemini=(QUOTE, "9", "UNIQUE"), telegram=(200, OK_BODY),
            hour_utc=3, rand=0.9, memory=OLD, save_fails=False, env=None, main=MAIN,
            chosen=None, listing=()):
    """hour_utc=3 là 10h sáng giờ VN. `gemini`: các câu trả lời hoặc Exception, theo thứ tự."""
    result = Result()
    result.sent, result.models, result.prompts = [], [], []
    answers = list(gemini)

    def generate_content(model, contents):
        result.models.append(model)
        result.prompts.append(contents)
        answer = answers.pop(0)
        if isinstance(answer, Exception):
            raise answer
        return types.SimpleNamespace(text=answer)

    def list_models(config):
        return [types.SimpleNamespace(name=f"models/{n}", display_name=None,
                                      supported_actions=["generateContent"]) for n in listing]

    genai = types.ModuleType("google.genai")
    genai.Client = lambda **kwargs: types.SimpleNamespace(
        models=types.SimpleNamespace(generate_content=generate_content, list=list_models))
    google = types.ModuleType("google")
    google.genai = genai

    def post(url, json=None, **kwargs):
        # Ghi lại trạng thái file tại đúng thời điểm gửi
        result.memory_at_send = Path("used_messages.json").read_text(encoding="utf-8")
        result.sent.append((url, json))
        if isinstance(telegram, Exception):
            raise telegram
        return FakeResponse(*telegram)

    requests = types.ModuleType("requests")
    requests.post = post
    requests.RequestException = FakeRequestException
    requests.Timeout = FakeTimeout

    class FakeDatetime(real_datetime.datetime):
        @classmethod
        def now(cls, tz=None):
            return cls(2026, 12, 28, hour_utc, 0, tzinfo=tz)

    real_open = open

    def fake_open(path, mode="r", *args, **kwargs):
        if save_fails and str(path).startswith("used_messages.json") and "w" in mode:
            raise OSError("disk full")
        return real_open(path, mode, *args, **kwargs)

    env = {"BOT_TOKEN": TOKEN, "CHAT_ID": CHAT_ID, "GEMINI_API_KEY": GEMINI_KEY, **(env or {})}
    # Gói bot đọc biến môi trường lúc import nên phải nạp lại mỗi lần chạy
    for name in [n for n in sys.modules if n == "bot" or n.startswith("bot.")]:
        del sys.modules[name]
    out = io.StringIO()
    cwd = os.getcwd()
    with tempfile.TemporaryDirectory() as tmp:
        os.chdir(tmp)
        try:
            before = memory if isinstance(memory, str) else json.dumps(memory, ensure_ascii=False)
            Path("used_messages.json").write_text(before, encoding="utf-8")
            if chosen is not None:
                Path("gemini_model.txt").write_text(chosen, encoding="utf-8")
            with mock.patch.dict(sys.modules, {"google": google, "google.genai": genai,
                                               "requests": requests}), \
                    mock.patch.dict(os.environ, env), \
                    mock.patch.object(real_datetime, "datetime", FakeDatetime), \
                    mock.patch("time.sleep"), \
                    mock.patch.object(random, "random", lambda: rand), \
                    mock.patch("builtins.open", fake_open), \
                    mock.patch("builtins.exit", sys.exit, create=True), \
                    contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
                try:
                    runpy.run_path(str(main), run_name="__main__")
                    result.code = 0
                except SystemExit as e:
                    result.code = e.code or 0
            after = Path("used_messages.json").read_text(encoding="utf-8")
        finally:
            os.chdir(cwd)
    result.memory_changed = after != before
    result.memory = after if isinstance(memory, str) else json.loads(after)
    result.log = out.getvalue()
    return result


class BotTest(unittest.TestCase):
    def assertNoLeak(self, r):
        for secret in SECRETS:
            self.assertNotIn(secret, r.log)

    def assertSkipped(self, r, reason):
        self.assertEqual(r.code, 0, r.log)
        self.assertIn(reason, r.log)
        self.assertEqual(r.sent, [])
        self.assertFalse(r.memory_changed)

    def assertFailed(self, r):
        self.assertEqual(r.code, 1, r.log)
        self.assertIn("ERROR", r.log)
        self.assertFalse(r.memory_changed)
        self.assertNoLeak(r)

    # ---- gửi thành công ----
    def test_success_sends_then_saves_without_leaking(self):
        r = run_bot()
        self.assertEqual(r.code, 0, r.log)
        self.assertEqual(len(r.sent), 1)
        url, body = r.sent[0]
        self.assertEqual(url, f"https://api.telegram.org/bot{TOKEN}/sendMessage")
        self.assertEqual(body, {"chat_id": CHAT_ID,
                                "text": f"{QUOTE}\n\n━━━━━━━━━━━━\n📅 28/12/2026"})
        self.assertEqual(json.loads(r.memory_at_send), OLD)  # chưa lưu lúc đang gửi
        self.assertEqual(r.memory, OLD + [QUOTE])
        self.assertIn("TELEGRAM: 200", r.log)
        self.assertNoLeak(r)

    def test_history_keeps_last_1000(self):
        r = run_bot(memory=[f"q{i}" for i in range(1000)])
        self.assertEqual(len(r.memory), 1000)
        self.assertEqual((r.memory[0], r.memory[-1]), ("q1", QUOTE))

    # ---- chủ động bỏ qua: vẫn xanh ----
    def test_sleep_window(self):
        for hour_utc in (16, 20, 0):  # 23h, 3h, 7h giờ VN
            with self.subTest(hour_utc=hour_utc):
                self.assertSkipped(run_bot(hour_utc=hour_utc), "SLEEP WINDOW")

    def test_awake_boundaries(self):
        for hour_utc in (1, 15):  # 8h, 22h giờ VN
            with self.subTest(hour_utc=hour_utc):
                self.assertEqual(len(run_bot(hour_utc=hour_utc).sent), 1)

    def test_random_gate_is_25_percent(self):
        self.assertSkipped(run_bot(rand=0.7499), "SKIP RANDOM")
        self.assertEqual(len(run_bot(rand=0.75).sent), 1)

    def test_content_skips(self):
        cases = {
            "LOW SCORE": dict(gemini=(QUOTE, "7")),
            "SEMANTIC DUPLICATE": dict(gemini=(QUOTE, "9", "SIMILAR")),
            "INVALID LENGTH": dict(gemini=("Ngắn quá.", "9", "UNIQUE")),
            "BANNED PHRASE": dict(gemini=("Đừng gọi may mắn là thành công nhé.", "9", "UNIQUE")),
            "REPETITIVE STYLE": dict(gemini=("Đôi khi im lặng cũng là trả lời.", "9", "UNIQUE")),
            "REPETITIVE TOPIC": dict(gemini=("Không ai trả lại được ký ức đã bán.", "9", "UNIQUE")),
            "DUPLICATE": dict(memory=[QUOTE]),
        }
        for reason, kwargs in cases.items():
            with self.subTest(reason=reason):
                self.assertSkipped(run_bot(**kwargs), reason)

    # ---- lỗi thật: đỏ, không lưu quote, không lộ thông tin ----
    def test_telegram_http_error(self):
        r = run_bot(telegram=(400, {"ok": False, "error_code": 400,
                                    "description": "Bad Request: chat not found"}))
        self.assertFailed(r)
        self.assertIn("TELEGRAM: 400", r.log)
        self.assertIn("Bad Request: chat not found", r.log)
        self.assertNotIn("SENT", r.log)

    def test_telegram_ok_false_with_http_200(self):
        self.assertFailed(run_bot(telegram=(200, {"ok": False, "error_code": 403,
                                                  "description": "Forbidden"})))

    def test_telegram_non_json(self):
        self.assertFailed(run_bot(telegram=(502, "<html>Nguyen Van Bi Mat</html>")))
        self.assertFailed(run_bot(telegram=(200, "[]")))

    def test_telegram_error_description_is_redacted(self):
        r = run_bot(telegram=(400, {
            "ok": False, "error_code": 400,
            "description": f"chat {CHAT_ID} @bimat_user bot{TOKEN}",
            "parameters": {"migrate_to_chat_id": int(CHAT_ID)}}))
        self.assertFailed(r)

    def test_telegram_network_error_hides_url_with_token(self):
        r = run_bot(telegram=FakeConnectionError(
            f"Max retries exceeded with url: /bot{TOKEN}/sendMessage"))
        self.assertFailed(r)
        self.assertIn("FakeConnectionError", r.log)
        self.assertNotIn("Traceback", r.log)

    def test_gemini_error(self):
        for step in range(3):  # sinh quote, chấm điểm, kiểm tra trùng
            with self.subTest(step=step):
                answers = [QUOTE, "9", "UNIQUE"][:step]
                r = run_bot(gemini=answers + [ApiError(400, f"API key not valid: {GEMINI_KEY}")])
                self.assertFailed(r)
                self.assertEqual(r.sent, [])

    def test_save_error_fails_job(self):
        r = run_bot(save_fails=True)
        self.assertEqual(len(r.sent), 1)
        self.assertFailed(r)

    def test_missing_secret(self):
        r = run_bot(env={"CHAT_ID": ""})
        self.assertFailed(r)
        self.assertIn("thieu bien moi truong: CHAT_ID", r.log)
        self.assertEqual(r.models, [])

    def test_corrupt_history_is_not_overwritten(self):
        for broken in ('["quote dở', '{"a": 1}'):
            with self.subTest(broken=broken):
                r = run_bot(memory=broken)
                self.assertFailed(r)
                self.assertEqual(r.sent, [])

    # ---- đổi model ----
    def test_chosen_model_is_used_first(self):
        r = run_bot(chosen="gemini-moi\n")
        self.assertEqual(r.models, ["gemini-moi"] * 3)
        self.assertIn("MODEL: gemini-moi", r.log)

    def test_broken_model_is_replaced_and_not_tried_again(self):
        for error in (NOT_FOUND, NOT_FREE, OUT_OF_QUOTA, FakeTimeout("treo")):
            with self.subTest(str(error)):
                r = run_bot(chosen="gemini-moi", gemini=(error, QUOTE, "9", "UNIQUE"))
                self.assertEqual(r.code, 0, r.log)
                self.assertEqual(r.models, ["gemini-moi"] + DEFAULTS[:1] * 3)
                self.assertEqual(r.memory, OLD + [QUOTE])

    def test_overload_or_empty_answer_is_retried_once(self):
        for problem in (BUSY, "", None):
            with self.subTest(str(problem)):
                r = run_bot(gemini=(problem, QUOTE, "9", "UNIQUE"))
                self.assertEqual(r.models, DEFAULTS[:1] * 4)
                r = run_bot(gemini=(problem, problem, QUOTE, "9", "UNIQUE"))
                self.assertEqual(r.models, DEFAULTS[:1] * 2 + DEFAULTS[1:2] * 3)

    def test_model_can_be_replaced_halfway(self):
        r = run_bot(gemini=(QUOTE, OUT_OF_QUOTA, "9", "UNIQUE"))
        self.assertEqual(r.code, 0, r.log)
        self.assertEqual(r.models, DEFAULTS[:1] * 2 + DEFAULTS[1:2] * 2)

    def test_choosing_a_default_does_not_try_it_twice(self):
        r = run_bot(chosen=DEFAULTS[1], gemini=[NOT_FOUND] * 3)
        self.assertEqual(r.models, [DEFAULTS[1], DEFAULTS[0], DEFAULTS[2]])

    def test_finds_newest_flash_when_every_default_is_dead(self):
        r = run_bot(gemini=[NOT_FOUND] * 3 + [BUSY] * 2 + [QUOTE, "9", "UNIQUE"],
                    listing=["gemini-3.9-flash", "gemini-3.10-flash", "gemini-4-flash-tts",
                             "gemini-4.1-flash-lite", "gemini-helium"])
        self.assertEqual(r.code, 0, r.log)
        self.assertEqual(r.models[3:], ["gemini-3.10-flash"] * 2 + ["gemini-4.1-flash-lite"] * 3)

    def test_all_models_dead_alerts_and_fails(self):
        r = run_bot(gemini=[NOT_FOUND, NOT_FREE, NOT_FOUND])
        self.assertFailed(r)
        self.assertEqual(len(r.sent), 1)
        self.assertIn("Chọn model Gemini", r.sent[0][1]["text"])
        self.assertIn("TELEGRAM ALERT: 200", r.log)

    def test_quota_or_overload_fails_without_messaging_the_chat(self):
        r = run_bot(gemini=[OUT_OF_QUOTA, NOT_FOUND, BUSY, BUSY])
        self.assertFailed(r)
        self.assertEqual(r.sent, [])
        self.assertIn("gemini-3.1-flash-lite: het luot mien phi (429)", r.log)

    def test_alert_failure_keeps_original_error(self):
        r = run_bot(gemini=[NOT_FOUND] * 3,
                    telegram=(401, {"ok": False, "error_code": 401,
                                    "description": "Unauthorized"}))
        self.assertFailed(r)
        self.assertIn("ALERT ERROR", r.log)
        self.assertIn("ERROR: GeminiError: gemini-3.1-flash-lite: da bi go", r.log)


if __name__ == "__main__":
    unittest.main()
