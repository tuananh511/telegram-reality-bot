"""Gọi Gemini, tự đổi model khi model đang dùng ngừng hỗ trợ."""
from google import genai

from . import config, telegram
from .safelog import redact

# Thứ tự ưu tiên: model đang dùng trước, sau đó tới các bản flash-lite khác
# còn "Stable" trên https://ai.google.dev/gemini-api/docs/models
MODEL_CANDIDATES = [
    "gemini-3.1-flash-lite",
    "gemini-3.5-flash-lite",
    "gemini-2.5-flash-lite",
]

MODELS_DOC_URL = "https://ai.google.dev/gemini-api/docs/models"


def is_model_error(e) -> bool:
    """Đoán xem lỗi có phải do model bị đổi tên / ngừng hỗ trợ hay không."""
    msg = str(e).lower()
    if "model" not in msg:
        return False
    keywords = [
        "not_found", "404", "not found", "deprecated",
        "unsupported", "not supported", "invalid",
        "does not exist", "permission",
    ]
    return any(k in msg for k in keywords)


def notify_model_failure(last_error):
    """Gửi cảnh báo lên Telegram khi TẤT CẢ model trong danh sách đều lỗi do model."""
    options_text = "\n".join(f"• {m}" for m in MODEL_CANDIDATES)
    text = (
        "⚠️ Bot lỗi do model Gemini không dùng được nữa.\n\n"
        f"Đã thử các model sau nhưng đều lỗi:\n{options_text}\n\n"
        f"👉 Xem danh sách model mới nhất tại:\n{MODELS_DOC_URL}\n\n"
        "Hãy vào trang trên, tìm các model thuộc nhóm \"Flash-Lite\" đang "
        "\"Stable\", rồi cập nhật MODEL_CANDIDATES trong bot/gemini.py.\n\n"
        f"Chi tiết lỗi cuối cùng:\n{last_error}"
    )
    try:
        telegram.send(text, label="TELEGRAM ALERT")
    except telegram.TelegramError as e:
        # Không để lỗi gửi cảnh báo che mất lỗi model gốc; job vẫn sẽ thất bại
        print("ALERT ERROR:", e)


class Gemini:
    def __init__(self):
        self.client = genai.Client(api_key=config.GEMINI_API_KEY)

    def generate(self, prompt: str) -> str:
        """Thử lần lượt các model trong MODEL_CANDIDATES.
        Nếu tất cả đều lỗi do model -> báo Telegram rồi raise lỗi cuối cùng.
        Nếu lỗi không liên quan tới model (mạng, quota, key sai...) -> raise ngay,
        không thử tiếp (tránh spam request khi không cần)."""
        last_error = None
        for model_name in MODEL_CANDIDATES:
            try:
                response = self.client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                )
                if model_name != MODEL_CANDIDATES[0]:
                    print(f"NOTE: fallback thanh cong voi model {model_name}")
                return response.text.strip()
            except Exception as e:
                last_error = e
                if not is_model_error(e):
                    raise
                print(f"MODEL ERROR voi {model_name}: {redact(e)}")
        notify_model_failure(last_error)
        raise last_error
