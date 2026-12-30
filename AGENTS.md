# Hướng dẫn cho người (hoặc AI) tiếp quản repo

Đọc theo thứ tự: file này, `PROGRESS.md`, `docs/ARCHITECTURE.md`. Ba file là đủ để bắt đầu.

## Dự án là gì

Bot Telegram gửi quote tiếng Việt, viết bằng Python, chạy trên GitHub Actions. cron-job.org gọi `bot.yml` qua `workflow_dispatch`; mỗi lần gọi là một tiến trình chạy từ đầu đến cuối rồi thoát. Trạng thái duy nhất là `used_messages.json`, do workflow commit lại vào repo.

## Kiểm tra trước khi sửa

```sh
python -m unittest discover -s tests -v    # phải OK hết
```

Test không ra mạng. **Đừng chạy `python main.py` với secret thật để thử**: nó có thể gửi tin thật.

## Nguyên tắc bắt buộc

- **Log Actions là công khai.** Không in `res.text`, URL Telegram, traceback, chat id, tên hay username. Nội dung lỗi phải qua `safelog.redact()`.
- **Bỏ qua khác với lỗi.** Chủ động bỏ qua thì `run()` trả về lý do và job xanh. Lỗi thật thì raise và job đỏ. Đừng nuốt lỗi.
- **Chỉ lưu quote sau khi Telegram xác nhận đã nhận.**
- **Không đổi prompt, nhịp gửi hay luật lọc** nếu chủ repo không yêu cầu. Đây là giọng của bot.
- **Bot phải chạy được miễn phí.** Không đặt model trả phí làm mặc định.
- **Đừng ghi cứng danh sách model miễn phí**: Google đổi liên tục. Lý do của cách chọn hiện tại nằm ở đầu `bot/models.py`.
- **`bot.yml` chỉ có `workflow_dispatch`.** Thêm `push` thì mỗi lần sửa mã là một lần có thể gửi tin.
- **Không đổi tên `bot.yml`**: URL trong cron-job.org trỏ thẳng vào tên file này.
- **Không sửa tay `used_messages.json`** trong cùng commit với mã: bot commit file này thường xuyên nên rất dễ xung đột.
- **Không commit dữ liệu định danh hay secret**: token, chat id, username, `.env`.

## Việc thường gặp

| Muốn | Làm |
|---|---|
| Đổi prompt, chủ đề, câu cấm, điểm tối thiểu | `bot/content.py` |
| Đổi giờ nghỉ, tỉ lệ gửi | `bot/config.py`, rồi README |
| Đổi model Gemini | Actions → **Chọn model Gemini** (ghi `gemini_model.txt`), không cần sửa mã |
| Đổi model mặc định và dự phòng | `MODEL_CANDIDATES` trong `bot/gemini.py` |
| Đổi cách chọn model | `bot/models.py` (đọc phần đầu file trước) |
| Đổi cách gửi, định dạng tin | `bot/telegram.py`, `message()` trong `bot/content.py` |
| Thêm một lý do bỏ qua | `reject_reason()` trong `bot/content.py`, thêm vào `test_content_skips` |
| Thêm secret | `bot/config.py`, `bot.yml`, `.env.example`, `docs/SETUP.md`, và `redact()` |

## Push mã

Bot tự commit vào `main`, nên luôn lấy bản mới trước:

```sh
git pull --rebase
git push
```

## Khi kết thúc một phiên làm việc

Cập nhật `CHANGELOG.md` và `PROGRESS.md`: việc đã xong, điều đã **kiểm chứng** (bằng cách nào) và điều mới chỉ **suy đoán**.

Đóng gói để chuyển sang phiên khác: `git archive --format=zip -o telegram-reality-bot.zip HEAD`.
