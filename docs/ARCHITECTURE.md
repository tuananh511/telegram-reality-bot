# Kiến trúc

| Đường dẫn | Vai trò | Gọi mạng |
|---|---|---|
| `main.py` | Điểm chạy, chỉ gọi `bot.app.main()` | |
| `bot/app.py` | Luồng của một lần chạy, quyết định mã thoát | |
| `bot/config.py` | Secret, giờ nghỉ, tỉ lệ gửi | |
| `bot/content.py` | Chủ đề, prompt, luật lọc. Hàm thuần | |
| `bot/gemini.py` | Gọi Gemini, danh sách model, thử lại và đổi model khi hỏng | Gemini |
| `bot/models.py` | Dò tên model người dùng gõ rồi lưu. Bot không gọi file này | Gemini |
| `bot/telegram.py` | Gửi tin | Telegram |
| `bot/history.py` | Đọc, ghi `used_messages.json` | |
| `bot/safelog.py` | Che thông tin trước khi in log | |
| `tests/test_main.py` | Chạy `main.py` trọn vòng với dịch vụ giả | |
| `tests/test_models.py` | Dò tên, đổi model | |
| `tests/test_content.py` | Luật nội dung và hàm che thông tin | |
| `.github/workflows/bot.yml` | Chạy bot rồi commit lịch sử | |
| `.github/workflows/model.yml` | Nhận tên model rồi commit `gemini_model.txt` | |
| `.github/workflows/test.yml` | Chạy test khi push hoặc mở pull request, không dùng secret | |

## Thứ tự trong một lần chạy

1. Thiếu secret thì lỗi ngay.
2. Giờ nghỉ, rồi bốc 25%. Phần lớn lần chạy dừng ở đây, chưa tốn lượt gọi Gemini.
3. Đọc lịch sử.
4. Gemini viết quote, chấm điểm, so ý với 20 câu gần nhất: tối đa ba lượt gọi, không tính lần thử lại và thử model khác.
5. Luật lọc trong mã: độ dài, cụm từ cấm, cách mở đầu, chủ đề cấm, trùng nguyên văn.
6. Gửi Telegram, lưu lịch sử. Bước sau của workflow commit file.

## Những chỗ dễ sửa hỏng

- **Lỗi của `requests` chứa cả URL, mà URL Telegram chứa token.** `telegram.send` chỉ giữ tên loại lỗi và dùng `from None`.
- **HTTP 200 chưa chắc là thành công.** Phải kiểm tra thêm `ok` trong JSON.
- **Lưu lịch sử trước khi gửi** thì tin gửi hỏng vẫn bị tính là đã dùng.
- **File lịch sử hỏng phải báo lỗi**, không coi là rỗng. Nếu không, lần gửi sau sẽ ghi đè mất toàn bộ.
- **Bước commit chỉ chạy khi bot thoát với mã 0.** Đừng thêm `if: always()`.
- **`models.list()` của google-genai 0.x phải có `query_base: True`.** Thiếu thì chỉ nhận được model tự huấn luyện.
- **Danh sách model của API không cho biết model nào miễn phí** (kiểm tra ngày 2026-12-30), nên chủ repo tự xem trang giá. Không gọi thử lúc chọn: tốn lượt, và hỏng mỗi khi gói miễn phí quá tải.
- **429 có hai nghĩa.** Kèm `limit: 0` là model không miễn phí; hạn mức khác 0 là hết lượt tạm thời. Chỉ nhắn Telegram khi mọi model đều hỏng hẳn, để không làm phiền người đọc mỗi lần hết lượt.
- **`config.py` đọc biến môi trường lúc import.** Test phải nạp lại gói `bot` cho mỗi lần chạy.
