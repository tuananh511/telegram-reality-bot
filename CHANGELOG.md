# Nhật ký thay đổi

Repo chưa đánh số phiên bản, nên ghi theo ngày. Các mục trước 2026-12-28 tóm tắt từ lịch sử git.

## 2026-12-30

- Thêm workflow **Chọn model Gemini**: gõ tên model xem trên trang giá của Google, bot dò ra tên kỹ thuật và lưu vào `gemini_model.txt`. Chưa chọn thì bot vẫn dùng model cũ.
- Model hết lượt (429), quá tải (5xx), treo quá 60 giây, bị gỡ hoặc không miễn phí thì bot tự sang model khác, cuối cùng là bản Flash mới nhất. Trước đây chỉ đổi khi model bị gỡ.
- Log ghi lý do hỏng của từng model. Chỉ nhắn Telegram khi không model nào dùng được nữa.
- Log có dòng `MODEL: ...`. Tin cảnh báo khi mọi model đều hỏng chỉ tới workflow này.
- Bước commit lịch sử lấy bản mới trước khi push, nên không hỏng khi có người push lúc bot đang chạy.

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
