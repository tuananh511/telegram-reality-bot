# Vận hành

## Đọc log

Mở lần chạy trong tab **Actions**, xem bước **Run bot**. Dòng cuối cho biết kết quả.

| Dòng log | Nghĩa |
|---|---|
| `MODEL: ...` | Model bot thử đầu tiên |
| `SENT` | Đã gửi và lưu |
| `SLEEP WINDOW`, `SKIP RANDOM` | Bỏ qua theo nhịp gửi |
| `LOW SCORE`, `SEMANTIC DUPLICATE`, `DUPLICATE`, `INVALID LENGTH`, `BANNED PHRASE`, `REPETITIVE STYLE`, `REPETITIVE TOPIC` | Quote bị loại |
| `MODEL ERROR voi X: ...` | Model X hỏng, kèm lý do. Bot thử model kế tiếp |
| `NOTE: dung model du phong` | Model đang chọn hỏng, câu này do model khác viết |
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
| `GeminiError: ...: het luot mien phi (429)` | Mọi model đều hết lượt. Đợi, hoặc giảm tần suất cron |
| `GeminiError: ...: Google dang qua tai` hoặc `khong tra loi` | Thường tự hết ở lần sau |
| `GeminiError: ...: da bi go` hoặc `khong co luot mien phi` cho mọi model | Bot cũng nhắn Telegram. Chạy **Actions → Chọn model Gemini**, gõ tên model khác |
| `ClientError: 400 ... API key not valid` | `GEMINI_API_KEY` sai hoặc đã bị xoá |
| `used_messages.json khong phai JSON hop le` | Khôi phục file từ commit trước |
| Bước **Commit memory** hỏng | Không push được lên `main`. Tin đã gửi nhưng quote đó không vào lịch sử |

## Bot im lặng mà không có job đỏ

Không có lần chạy mới trong tab Actions nghĩa là cron-job.org không gọi được. Xem lịch sử ở cron-job.org và đối chiếu với [SETUP.md](SETUP.md), mục 5.
