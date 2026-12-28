"""Nội dung: chủ đề, prompt và luật kiểm tra quote. Hàm thuần, không gọi mạng."""

CONTENT_TYPES = {
    "life_observation": "một quan sát sâu sắc về cuộc sống thường ngày",
    "relationship": "một sự thật hoặc góc nhìn về các mối quan hệ",
    "family": "một quan sát chân thực về gia đình",
    "friendship": "một góc nhìn về tình bạn",
    "psychology": "một insight tâm lý học về hành vi con người",
    "paradox": "một nghịch lý khiến người đọc phải suy nghĩ lại",
    "thought_experiment": "một câu hỏi hoặc giả định kích thích tư duy",
    "harsh_truth": "một sự thật khó nghe nhưng đúng",
    "modern_life": "một góc nhìn về cuộc sống hiện đại",
    "self_respect": "một góc nhìn về lòng tự trọng",
    "letting_go": "một góc nhìn về việc buông bỏ",
    "solitude": "một góc nhìn về việc ở một mình",
    "gratitude": "một góc nhìn về sự biết ơn",
    "aging": "một nhận thức về tuổi tác và thời gian",
    "humor_with_meaning": "một câu có chút hài hước nhưng mang ý nghĩa sâu sắc"
}


def quote_prompt(content_type: str) -> str:
    selected_prompt = CONTENT_TYPES[content_type]
    return f"""
Viết 1 quote tiếng Việt.

Chủ đề hôm nay:
{selected_prompt}

Định dạng ngẫu nhiên một trong các kiểu:
- one-liner
- paradox
- question
- contrast
- thought experiment

Ưu tiên các câu ngắn, dễ nhớ.

Mục tiêu:
Tạo một nội dung ngắn khiến người đọc dừng lại vài giây để suy nghĩ.

Yêu cầu:
- Tự nhiên
- Ngắn gọn
- Có chiều sâu
- Không màu mè
- Có thể là insight, nghịch lý hoặc góc nhìn mới

KHÔNG được bắt đầu bằng:
- Chúng ta
- Người ta
- Đôi khi
- Có những
- Ta vẫn

KHÔNG được nói về:
- tuổi thơ
- người cũ
- ký ức
- thời gian trôi
- trưởng thành

KHÔNG:
- quote nổi tiếng
- văn diễn giả
- văn LinkedIn
- self-help sáo rỗng
- dạy đời
- động lực kiểu mạng xã hội

Ưu tiên:
- thought experiment
- psychology
- paradox
- harsh truth
- observation

Ví dụ:
"Nỗi sợ lớn nhất của nhiều người
không phải thất bại,
mà là bị người khác thấy mình thất bại."

hoặc

"Tiền không mua được thời gian.
Nhưng thiếu tiền,
người ta phải bán rất nhiều thời gian."

hoặc

"Càng cố chứng minh mình đúng,
càng ít người muốn lắng nghe."

hoặc

"Im lặng không phải lúc nào cũng là bình yên.
Đôi khi nó chỉ là một cuộc tranh cãi đã quá mệt để tiếp tục."

Chỉ trả về nội dung quote.
"""


def score_prompt(quote: str) -> str:
    return f"""
Đánh giá quote sau từ 1 đến 10.

Tiêu chí:
- đáng nhớ
- có ý mới
- không sáo rỗng
- ngắn gọn
- khiến người đọc phải suy nghĩ

Quote:
{quote}

Chỉ trả về 1 số.
"""


def duplicate_prompt(quote: str, history: list) -> str:
    recent_quotes = "\n\n".join(history[-20:])
    return f"""
Quote mới:
{quote}

20 quote gần nhất:
{recent_quotes}

Nếu quote mới quá giống về ý tưởng,
chủ đề hoặc thông điệp:
Trả về:
SIMILAR

Nếu đủ khác biệt:
Trả về:
UNIQUE
"""


MIN_SCORE = 8
MIN_LENGTH = 20

BANNED_PHRASES = [
    "càng lớn càng hiểu",
    "hãy cố lên",
    "thành công",
    "lãnh đạo",
    "kỷ luật",
    "động lực",
    "vượt qua tất cả",
    "mạnh mẽ lên",
    "nỗ lực",
    "không bao giờ bỏ cuộc"
]

BAD_STARTS = ["chúng ta", "người ta", "đôi khi", "có những", "ta vẫn"]

BANNED_TOPICS = ["tuổi thơ", "người cũ", "ký ức", "trưởng thành", "hồn nhiên"]


def parse_score(text: str) -> int:
    """Ghép các chữ số trong câu trả lời, lấy tối đa 2 số đầu. Không có số nào thì là 0.

    Hạn chế đã biết: "7/10" thành 71. Xem PROGRESS.md trước khi sửa."""
    try:
        return int("".join(c for c in text if c.isdigit())[:2])
    except ValueError:
        return 0


def reject_reason(quote: str, history: list):
    """Lý do không gửi quote này, hoặc None nếu dùng được."""
    if len(quote) < MIN_LENGTH:
        return "INVALID LENGTH"
    lower = quote.lower()
    for phrase in BANNED_PHRASES:
        if phrase in lower:
            return f"BANNED PHRASE: {phrase}"
    if any(lower.startswith(start) for start in BAD_STARTS):
        return "REPETITIVE STYLE"
    if any(topic in lower for topic in BANNED_TOPICS):
        return "REPETITIVE TOPIC"
    if quote in history:
        return "DUPLICATE"
    return None


def message(quote: str, date_str: str) -> str:
    return f"{quote}\n\n━━━━━━━━━━━━\n📅 {date_str}"
