"""Biến môi trường và các hằng số về nhịp gửi."""
import os

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

UTC_OFFSET_HOURS = 7

# Nghỉ từ 23:00 tới hết 07:59 giờ Việt Nam
SLEEP_START_HOUR = 23
SLEEP_END_HOUR = 8

# Tỉ lệ một lần chạy đi tiếp tới bước sinh quote
SEND_PROBABILITY = 0.25


def missing() -> list:
    """Tên các biến bắt buộc còn thiếu (chỉ tên, không có giá trị)."""
    required = {"BOT_TOKEN": BOT_TOKEN, "CHAT_ID": CHAT_ID, "GEMINI_API_KEY": GEMINI_API_KEY}
    return [name for name, value in required.items() if not value]
