# Vận hành

## Đọc log

Mở lần chạy trong tab **Actions**, xem bước **Run bot**. Dòng cuối cho biết kết quả.

| Dòng log | Nghĩa |
|---|---|
| `SENT` | Đã gửi và lưu |
| `SLEEP WINDOW`, `SKIP RANDOM` | Bỏ qua theo nhịp gửi |
| `LOW SCORE`, `SEMANTIC DUPLICATE`, `DUPLICATE`, `INVALID LENGTH`, `BANNED PHRASE`, `REPETITIVE STYLE`, `REPETITIVE TOPIC` | Quote bị loại |
| `NOTE: fallback thanh cong` | Model chính hỏng, đang dùng model dự phòng |
| `ERROR: ...` | Lỗi thật, job đỏ |

Log chỉ có status code và mô tả lỗi của Telegram, không có nội dung phản hồi.

## Khi job đỏ

| Log | Làm gì |
|---|---|
| `thieu bien moi truong: X` | Thêm secret `X` |
| `Telegram tra ve loi 401` | `BOT_TOKEN` sai hoặc đã bị thu hồi |
| `Telegram tra ve loi 400: ... chat not found` | `CHAT_ID` sai, hoặc bot chưa ở trong cuộc trò chuyện |
| `Telegram tra ve loi 403` | Bot bị chặn hoặc bị đưa ra khỏi nhóm |
| `khong goi duoc Telegram` | Lỗi mạng, thường tự hết ở lần sau |
| Lỗi Gemini 429 | Hết hạn mức. Đợi, hoặc giảm tần suất cron |
| Lỗi Gemini 500, 503 | Gemini quá tải, thường tự hết |
| `MODEL ERROR` cho mọi model | Cập nhật `MODEL_CANDIDATES` trong `bot/gemini.py` |
| `used_messages.json khong phai JSON hop le` | Khôi phục file từ commit trước |
| Bước **Commit memory** hỏng | Có người push đúng lúc bot chạy. Tin đã gửi nhưng quote đó không vào lịch sử |

## Bot im lặng mà không có job đỏ

Không có lần chạy mới trong tab Actions nghĩa là cron-job.org không gọi được. Xem lịch sử ở cron-job.org và đối chiếu với [SETUP.md](SETUP.md), mục 5.
