# Nhật ký thay đổi

Repo chưa đánh số phiên bản, nên ghi theo ngày. Các mục trước 2026-12-28 tóm tắt từ lịch sử git.

## 2026-12-28

- Log chỉ còn status code và mô tả lỗi của Telegram; token, chat id, username được che.
- Job đỏ khi có lỗi thật từ Gemini, Telegram, secret hay file lịch sử. Chủ động bỏ qua vẫn xanh.
- Quote chỉ được lưu sau khi Telegram xác nhận đã nhận. File lịch sử hỏng thì báo lỗi, không ghi đè.
- Gọi Telegram có thời gian chờ tối đa 30 giây.
- `bot.yml` chỉ còn chạy bằng `workflow_dispatch`. Thêm `test.yml` chạy test khi push.
- Chia `main.py` thành gói `bot/`. Prompt, luật lọc và nhịp gửi giữ nguyên.
- Viết lại README cho khớp mã; thêm tài liệu cài đặt, vận hành, kiến trúc và bàn giao.
- `.env.example` chỉ còn ba biến mà mã thật sự đọc.

## 2026-07-22

- Tự chuyển model dự phòng khi model Gemini ngừng hỗ trợ, nhắn Telegram nếu mọi model đều hỏng.

## 2026-07-06

- Dùng model `gemini-3.1-flash-lite`.
- Bước commit lịch sử không còn hỏng khi không có gì thay đổi.

## 2026-06

- Bộ chủ đề và prompt mới, thêm chấm điểm và so trùng ý.

## 2026-05-29

- Gỡ tính năng sự kiện trong ngày.

## 2026-05-20

- Bản đầu: Gemini viết quote, gửi qua Telegram bằng GitHub Actions.
