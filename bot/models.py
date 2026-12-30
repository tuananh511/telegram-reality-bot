"""Đổi model: bạn xem model miễn phí trên trang giá của Google rồi gõ tên, file này dò ra tên kỹ thuật.

    python -m bot.models                          # xem model đang dùng và cách đổi
    python -m bot.models "Gemini 3.5 Flash-Lite"  # đổi model
    python -m bot.models auto                     # bỏ lựa chọn, về mặc định

HƯỚNG ĐI NÀY CHỌN NGÀY 2026-12-30, theo bot học tiếng Hàn của cùng chủ repo
(tuananh511/hanxeng-korean-bot), và là TẠM THỜI. Lúc đó Google không có API nào cho biết
model nào miễn phí: danh sách model chỉ có tên và khả năng, không có giá hay hạn mức.
Không gọi thử lúc chọn, vì tốn lượt và gói miễn phí hay quá tải: gọi thử hỏng không có
nghĩa là model không dùng được. Nếu sau này Google công bố giá qua API thì nên thay bằng
danh sách bấm chọn.
"""
import difflib
import os
import re
import sys

from . import config
from .gemini import CHOICE_PATH, PRICING_URL, candidates, list_models, make_client
from .safelog import redact

QUOTA_URL = "https://aistudio.google.com/rate-limit"
AUTO = "auto"
MAX_SUGGESTED = 6
NAME_MAX = 60  # dài hơn thì không phải tên model


def _compact(name: str) -> str:
    return re.sub(r"[^a-z0-9]", "", name.lower())


def _tokens(name: str) -> set:
    return set(re.findall(r"\d+(?:\.\d+)?|[a-z]+", name.lower()))


def find(query: str, available: dict) -> tuple:
    """Dò tên người dùng gõ -> (tên kỹ thuật chắc chắn đúng hoặc None, các tên gần giống để gợi ý).

    `available`: tên kỹ thuật -> tên hiển thị. Chỉ tự quyết khi khớp trọn, hoặc chỉ một model
    có đủ các chữ đã gõ."""
    query = re.sub(r"(?<=\d),(?=\d)", ".", query.strip().removeprefix("models/"))  # 3,5 -> 3.5
    wanted = _compact(query)
    if not wanted or len(query) > NAME_MAX:
        return None, []
    for name, title in available.items():
        if wanted in (_compact(name), _compact(title)) or "gemini" + wanted == _compact(name):
            return name, []

    words = _tokens(query)
    matches = sorted(name for name in available if words <= _tokens(name))
    if len(matches) == 1:
        return matches[0], []
    if not matches:
        by_key = {_compact(name): name for name in available}
        guess = wanted if wanted.startswith("gem") else "gemini" + wanted
        matches = [by_key[k] for k in difflib.get_close_matches(guess, by_key, n=MAX_SUGGESTED, cutoff=0.8)]
    return None, sorted(matches, key=len)[:MAX_SUGGESTED]


def show():
    print(f"🤖 Model đang dùng: `{candidates()[0]}`\n")
    print("Muốn đổi:\n")
    print(f"1. Mở [trang giá của Google]({PRICING_URL}), tìm model có cột Free Tier ghi \"Free of charge\".")
    print("2. Chạy lại workflow này và gõ tên model, ví dụ `Gemini 3.5 Flash-Lite`. "
          "Không cần đúng từng dấu, bot tự dò.\n")
    print(f"Xem bạn còn bao nhiêu lượt: {QUOTA_URL}")


def choose(query: str) -> int:
    name, similar = find(query, list_models(make_client()))
    if name:
        with open(CHOICE_PATH, "w", encoding="utf-8") as f:
            f.write(name + "\n")
        print(f"✅ Đã chọn `{name}`.\n")
        print("Nếu model này không miễn phí hoặc đang nghẽn, bot sẽ tự dùng model khác.")
        return 0
    if similar:
        print("❓ Chưa đổi. Bạn muốn model nào? Chạy lại và chép một trong các tên này:\n")
        print("\n".join(f"- `{n}`" for n in similar))
    else:
        print("❌ Chưa đổi: không tìm thấy model viết chữ nào có tên đó. "
              f"Bạn chép đúng tên trên [trang này]({PRICING_URL}) rồi chạy lại nhé.")
    return 1


def main(args: list) -> int:
    """In ra Markdown để workflow đưa thẳng vào trang tóm tắt của lần chạy."""
    query = args[0].strip() if args else ""
    if not query:
        show()
        return 0
    if query.lower() == AUTO:
        if os.path.exists(CHOICE_PATH):
            os.remove(CHOICE_PATH)
        print(f"✅ Đã về mặc định: `{candidates()[0]}`.")
        return 0
    try:
        if not config.GEMINI_API_KEY:
            raise RuntimeError("thieu bien moi truong: GEMINI_API_KEY")
        return choose(query)
    except Exception as e:
        print(f"⚠️ Chưa đổi, vì chưa hỏi được Google danh sách model: {type(e).__name__}: {redact(e)}")
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
