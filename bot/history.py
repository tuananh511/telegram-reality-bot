"""Lịch sử quote đã gửi, dùng để chống trùng. Workflow commit file này lại vào repo."""
import json
import os

PATH = "used_messages.json"
MAX_ITEMS = 1000


def load() -> list:
    """Chưa có file thì là lịch sử rỗng. File hỏng thì báo lỗi, để lần gửi sau
    không ghi đè mất toàn bộ lịch sử cũ."""
    try:
        with open(PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        return []
    except ValueError:
        raise ValueError(f"{PATH} khong phai JSON hop le") from None
    if not isinstance(data, list):
        raise ValueError(f"{PATH} phai la mot danh sach")
    return data


def save(messages: list):
    """Ghi qua file tạm rồi đổi tên, để file chính không bao giờ dở dang."""
    tmp = PATH + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(messages[-MAX_ITEMS:], f, ensure_ascii=False, indent=2)
    os.replace(tmp, PATH)
