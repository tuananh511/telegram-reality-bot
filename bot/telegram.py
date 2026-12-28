"""Gửi tin Telegram. Nơi duy nhất gọi Telegram Bot API."""
import requests

from . import config
from .safelog import redact


class TelegramError(Exception):
    """Telegram không nhận tin. Nội dung lỗi đã an toàn để in ra log công khai."""


def send(text: str, label: str = "TELEGRAM"):
    """Gửi tin và chỉ log status code. Raise TelegramError nếu gửi không thành công.

    Không bao giờ in nguyên res.text: khi thành công nó chứa chat id, tên, username."""
    url = f"https://api.telegram.org/bot{config.BOT_TOKEN}/sendMessage"
    try:
        res = requests.post(url, json={"chat_id": config.CHAT_ID, "text": text}, timeout=30)
    except requests.RequestException as e:
        # Thông báo gốc chứa URL có token -> chỉ giữ lại tên loại lỗi
        raise TelegramError(f"khong goi duoc Telegram ({type(e).__name__})") from None

    print(f"{label}:", res.status_code)

    try:
        data = res.json()
    except ValueError:
        data = None
    if not isinstance(data, dict):
        data = {}

    if res.status_code != 200 or data.get("ok") is not True:
        code = data.get("error_code", res.status_code)
        description = data.get("description", "khong co mo ta loi")
        raise TelegramError(redact(f"Telegram tra ve loi {code}: {description}"))
