# Cài đặt

Nếu bạn fork repo, thay `tuananh511/telegram-reality-bot` bằng tên repo của mình.

## 1. Lấy ba giá trị bí mật

| Tên | Lấy ở đâu |
|---|---|
| `BOT_TOKEN` | Nhắn [@BotFather](https://t.me/BotFather), lệnh `/newbot` |
| `CHAT_ID` | Id của cuộc trò chuyện, nhóm hoặc kênh nhận tin. Nhắn cho bot một tin, rồi xem `chat.id` trong kết quả `getUpdates` của Bot API |
| `GEMINI_API_KEY` | [Google AI Studio](https://aistudio.google.com/apikey) |

Với nhóm hoặc kênh, phải thêm bot vào và cho quyền gửi tin.

## 2. Thêm vào GitHub

**Settings → Secrets and variables → Actions → New repository secret**, thêm đủ ba tên trên, viết đúng chữ hoa.

## 3. Chạy thử

**Actions → Reality Bot → Run workflow**. Log hiện `SKIP RANDOM` hay `SLEEP WINDOW` là bình thường: bot chỉ đi tiếp ở 25% số lần và nghỉ từ 23:00 đến 08:00. Thử lại vài lần tới khi thấy `SENT`.

## 4. Tạo token cho cron-job.org

**GitHub → Settings → Developer settings → Fine-grained tokens → Generate new token**:

- Repository access: chỉ chọn repo này.
- Permissions: **Actions: Read and write**. Không cần quyền khác.

Token hết hạn thì cron ngừng chạy mà GitHub không báo đỏ, nên hãy đặt lịch nhắc gia hạn.

## 5. Cấu hình cron-job.org

| Mục | Giá trị |
|---|---|
| URL | `https://api.github.com/repos/tuananh511/telegram-reality-bot/actions/workflows/bot.yml/dispatches` |
| Method | `POST` |
| Header | `Authorization: Bearer <token>` |
| Header | `Accept: application/vnd.github+json` |
| Body | `{"ref": "main"}` |

Bấm chạy thử. Mã 2xx là đúng.

| Mã lỗi | Thường do |
|---|---|
| 401 | Token sai hoặc hết hạn |
| 403, 404 | Token thiếu quyền, hoặc sai tên repo hay tên file (`bot.yml`, không phải `main.yml`) |
| 422 | Body sai hoặc thiếu `ref` |

## Chạy trên máy

Lệnh này dùng secret thật và **có thể gửi tin thật**. Chỉ muốn kiểm tra mã thì chạy test là đủ.

```sh
pip install -r requirements.txt
cp .env.example .env        # rồi điền giá trị
set -a; . ./.env; set +a    # bash, zsh hoặc Git Bash
python main.py
```
