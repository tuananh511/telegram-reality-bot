"""Gọi Gemini. Model đang dùng mà hỏng, hết lượt hay quá tải thì tự sang model khác."""
import re
import time

import requests
from google import genai

from . import config, telegram

# Model chủ repo đã chọn, do workflow model.yml ghi. Chưa có file thì dùng mặc định.
CHOICE_PATH = "gemini_model.txt"

# Mặc định, và cũng là dự phòng cho model đã chọn: các bản flash-lite vì được
# nhiều lượt miễn phí hơn. Cả ba đều hỏng thì bot tự tìm thêm, xem automatic_models.
MODEL_CANDIDATES = [
    "gemini-3.1-flash-lite",
    "gemini-3.5-flash-lite",
    "gemini-2.5-flash-lite",
]

PRICING_URL = "https://ai.google.dev/gemini-api/docs/pricing"

CALL_TIMEOUT = 60  # giây mỗi lần gọi. Gói miễn phí có lúc treo rất lâu
BUSY_WAIT = 2      # giây nghỉ trước khi thử lại model đang quá tải
OVERLOADED = (500, 502, 503, 504)

_VERSION = re.compile(r"-(\d+(?:\.\d+)?)-")
_NOT_TEXT = re.compile(  # model không viết chữ, bot không dùng được
    r"-(image|banana|tts|live|audio|embedding|robotics|computer|transcribe|omni|decision|translate|research)\b")


class GeminiError(RuntimeError):
    """Mọi model đều không viết được. Nội dung chỉ có tên model và lý do."""


def make_client():
    return genai.Client(api_key=config.GEMINI_API_KEY,
                        http_options={"timeout": CALL_TIMEOUT * 1000})  # mili giây


def list_models(client) -> dict:
    """Tên kỹ thuật -> tên hiển thị của các model viết chữ. Không tốn lượt gọi model.

    Google không cho biết ở đây model nào miễn phí (kiểm tra ngày 2026-12-30)."""
    found = {}
    # Thiếu query_base thì google-genai 0.x chỉ trả về model tự huấn luyện
    for model in client.models.list(config={"query_base": True, "page_size": 1000}):
        name = (model.name or "").removeprefix("models/")
        if (name.startswith("gem") and "generateContent" in (model.supported_actions or [])
                and not _NOT_TEXT.search(name)):
            found[name] = model.display_name or name
    return found


def automatic_models(client) -> list:
    """Flash mới nhất, rồi Flash-Lite mới nhất, theo số phiên bản trong tên."""
    def version(name):
        match = _VERSION.search(name)
        return tuple(int(part) for part in match.group(1).split(".")) if match else ()

    names = sorted(list_models(client), key=version, reverse=True)
    picks = (next((n for n in names if version(n) and n.endswith(tail)), None)
             for tail in ("-flash", "-flash-lite"))
    return [name for name in picks if name]


def candidates() -> list:
    """Các model sẽ thử theo thứ tự: model đã chọn trước, rồi tới mặc định."""
    try:
        with open(CHOICE_PATH, "r", encoding="utf-8") as f:
            chosen = f.read().strip()
    except FileNotFoundError:
        chosen = ""
    return ([chosen] if chosen else []) + [m for m in MODEL_CANDIDATES if m != chosen]


def is_unusable(code, text: str) -> bool:
    """Chờ cũng không dùng được: đã bị gỡ, không mở cho key này, hoặc hạn mức miễn phí bằng 0."""
    return code in (403, 404) or (code == 429 and re.search(r"limit: 0(?![\d.])", text) is not None)


def failure_reason(code, text: str):
    """Lý do để sang model khác, hoặc None nếu đổi model cũng vô ích (key sai, mất mạng...)."""
    if code == 429:
        return "khong co luot mien phi (429)" if is_unusable(code, text) else "het luot mien phi (429)"
    if code in OVERLOADED:
        return f"Google dang qua tai ({code})"
    if code in (403, 404):
        return f"da bi go hoac khong mo cho key nay ({code})"
    return None


def notify_model_failure(failures: dict):
    """Nhắn Telegram khi không model nào dùng được nữa và chủ repo phải chọn lại."""
    tried = "\n".join(f"• {model}: {reason}" for model, reason in failures.items())
    text = (
        "⚠️ Bot lỗi do model Gemini không dùng được nữa.\n\n"
        f"Đã thử:\n{tried}\n\n"
        "👉 Cách sửa:\n"
        f"1. Tìm model có Free Tier ghi \"Free of charge\" tại {PRICING_URL}\n"
        "2. Vào GitHub → Actions → \"Chọn model Gemini\" → Run workflow, gõ tên model đó."
    )
    try:
        telegram.send(text, label="TELEGRAM ALERT")
    except telegram.TelegramError as e:
        # Không để lỗi gửi cảnh báo che mất lỗi model gốc; job vẫn sẽ thất bại
        print("ALERT ERROR:", e)


class Gemini:
    def __init__(self):
        self.client = make_client()
        self.models = candidates()
        self.failures = {}  # model -> lý do, nhớ trong một lần chạy để không thử lại model đã hỏng
        self.dead = set()   # model chờ cũng không dùng được
        print("MODEL:", self.models[0])

    def _candidates(self):
        yield from self.models
        # Chỉ chạy tới đây khi mọi model ở trên đều hỏng
        try:
            found = automatic_models(self.client)
        except Exception as e:
            print("KHONG TIM DUOC MODEL KHAC:", type(e).__name__)
            return
        yield from (m for m in found if m not in self.models)

    def _call(self, model: str, prompt: str):
        """Trả về chữ, hoặc None nếu model này hỏng (lý do nằm trong self.failures)."""
        for attempt in range(2):  # lần 2: đề phòng quá tải thoáng qua hoặc trả lời rỗng
            try:
                response = self.client.models.generate_content(model=model, contents=prompt)
            except requests.Timeout:
                self.failures[model] = f"qua {CALL_TIMEOUT} giay khong tra loi"
                return None
            except Exception as e:
                code = getattr(e, "code", None)
                reason = failure_reason(code, str(e))
                if reason is None:
                    raise
                self.failures[model] = reason
                if is_unusable(code, str(e)):
                    self.dead.add(model)
                if code in OVERLOADED and attempt == 0:
                    time.sleep(BUSY_WAIT)
                    continue
                return None
            text = (response.text or "").strip()
            if text:
                self.failures.pop(model, None)
                return text
            self.failures[model] = "tra loi rong"
        return None

    def generate(self, prompt: str) -> str:
        """Thử lần lượt các model tới khi có câu trả lời. Mọi model đều hỏng thì raise GeminiError.
        Lỗi không liên quan tới model (mạng, key sai...) thì raise ngay."""
        for model in self._candidates():
            if model in self.failures:
                continue
            text = self._call(model, prompt)
            if text:
                if model != self.models[0]:
                    print(f"NOTE: dung model du phong {model}")
                return text
            print(f"MODEL ERROR voi {model}: {self.failures[model]}")
        if self.dead == set(self.failures):  # hết lượt hay quá tải thì tự hết, không cần nhắn
            notify_model_failure(self.failures)
        raise GeminiError("; ".join(f"{m}: {why}" for m, why in self.failures.items()))
