"""Luồng của một lần chạy: kiểm tra nhịp gửi -> sinh quote -> lọc -> gửi -> lưu."""
import random
from datetime import datetime, timedelta, timezone

from . import config, content, history, telegram
from .gemini import Gemini
from .safelog import redact


def run():
    """Chạy một lần. Trả về lý do nếu chủ động bỏ qua, None nếu đã gửi. Lỗi thật thì raise."""
    missing = config.missing()
    if missing:
        raise RuntimeError("thieu bien moi truong: " + ", ".join(missing))

    now_vn = datetime.now(timezone.utc) + timedelta(hours=config.UTC_OFFSET_HOURS)
    date_str = now_vn.strftime("%d/%m/%Y")
    print("TIME VN:", now_vn.strftime("%H:%M"))
    print("DATE:", date_str)

    if now_vn.hour >= config.SLEEP_START_HOUR or now_vn.hour < config.SLEEP_END_HOUR:
        return "SLEEP WINDOW"
    if random.random() < 1 - config.SEND_PROBABILITY:
        return "SKIP RANDOM"

    used = history.load()
    gemini = Gemini()

    content_type = random.choice(list(content.CONTENT_TYPES))
    quote = gemini.generate(content.quote_prompt(content_type))
    print("CONTENT TYPE:", content_type)
    print("RAW:")
    print(quote)

    score = content.parse_score(gemini.generate(content.score_prompt(quote)))
    print("SCORE:", score)
    if score < content.MIN_SCORE:
        return "LOW SCORE"

    verdict = gemini.generate(content.duplicate_prompt(quote, used)).upper()
    print("UNIQUENESS:", verdict)
    if "SIMILAR" in verdict:
        return "SEMANTIC DUPLICATE"

    reason = content.reject_reason(quote, used)
    if reason:
        return reason

    telegram.send(content.message(quote, date_str))
    print("SENT")
    history.save(used + [quote])  # chỉ lưu sau khi Telegram xác nhận đã nhận tin
    return None


def main() -> int:
    """Mã thoát: 0 khi đã gửi hoặc chủ động bỏ qua, 1 khi có lỗi thật."""
    print("START BOT")
    try:
        skipped = run()
    except Exception as e:
        # Không in traceback vì nó có thể chứa URL có token.
        print(f"ERROR: {type(e).__name__}: {redact(e)}")
        return 1
    if skipped:
        print(skipped)
    return 0
