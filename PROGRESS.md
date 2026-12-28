# Tiến độ

Cập nhật: 2026-12-28.

## Tình trạng một câu

Bot đang chạy thật từ tháng 5/2026. Bản sắp xếp lại ngày 2026-12-28 đã qua test tự động, **chưa chạy thật trên GitHub Actions**.

## Đã kiểm chứng

| Điều | Bằng cách nào |
|---|---|
| Các nhánh gửi, bỏ qua, lỗi cho đúng mã thoát và không lộ thông tin trong log | `tests/`, Python 3.11, Gemini và Telegram giả |
| Mã chia module cư xử như `main.py` cũ ở các nhánh gửi và bỏ qua | So 3.000 kịch bản ngẫu nhiên cùng seed: prompt, model, tin gửi, lịch sử và mã thoát giống hệt |
| Lỗi kết nối của thư viện `requests` thật không làm lộ token | Gọi tới cổng đóng trên máy, dùng token giả |

## Chưa kiểm chứng

- [ ] Một lần chạy thật trên Actions, thấy `SENT` và commit `update memory`.
- [ ] `test.yml` chạy xanh trên GitHub.
- [ ] URL cron-job.org đang trỏ tới `bot.yml`.

## Hạn chế đã biết

- **Điểm "7/10" bị đọc thành 71** và qua được ngưỡng 8, vì `parse_score` ghép các chữ số. Prompt yêu cầu chỉ trả một số nên có thể hiếm gặp. Sửa sẽ làm bot gửi ít đi, chờ chủ repo quyết.
- Gemini tự chấm quote của chính nó nên điểm thường dễ dãi.
- Lỗi tạm thời của Gemini (429, 503) không được thử lại; job đỏ và lần cron sau chạy tiếp.
- Nếu Telegram nhận tin nhưng phản hồi bị mất vì hết 30 giây chờ, quote không được lưu.
- Nếu có người push đúng lúc bot đang chạy, bước commit lịch sử sẽ hỏng.

## Quyết định đã chốt

| Quyết định | Vì sao |
|---|---|
| cron-job.org gọi `workflow_dispatch`, không dùng `schedule` | Đã gỡ `schedule` ngày 2026-05-20; `schedule` của GitHub hay chạy trễ |
| Lịch sử nằm trong repo | Không cần cơ sở dữ liệu |
| Bỏ qua thì xanh, lỗi thật thì đỏ | Để job đỏ luôn có nghĩa là cần xem |
| Test dùng `unittest` và module giả | Không cần cài gói, không thể gửi tin nhầm |
| Không có tính năng sự kiện trong ngày | Đã gỡ khỏi mã ngày 2026-05-29 |
