"""Log của GitHub Actions là công khai: mọi nội dung lỗi phải qua redact() trước khi in."""
import re

from . import config


def redact(value) -> str:
    """Che token, API key, chat id và username."""
    text = str(value)
    for secret in (config.BOT_TOKEN, config.CHAT_ID, config.GEMINI_API_KEY):
        if secret:
            text = text.replace(secret, "***")
    text = re.sub(r"\d{6,}:[\w-]{20,}", "***", text)  # dạng token của Telegram
    text = re.sub(r"-?\d{7,}", "***", text)  # id dạng số
    text = re.sub(r"@\w+", "@***", text)
    return text
