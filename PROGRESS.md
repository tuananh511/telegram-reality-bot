# Tiến độ

Cập nhật: 2026-12-30.

## Tình trạng một câu

Bot đang chạy thật từ tháng 5/2026. Bản sắp xếp lại ngày 2026-12-28 đã qua test tự động, **chưa chạy thật trên GitHub Actions**.

## Đã kiểm chứng

| Điều | Bằng cách nào |
|---|---|
| Các nhánh gửi, bỏ qua, lỗi cho đúng mã thoát và không lộ thông tin trong log | `tests/`, Python 3.11, Gemini và Telegram giả |
| Mã chia module cư xử như `main.py` cũ ở các nhánh gửi và bỏ qua | So 3.000 kịch bản ngẫu nhiên cùng seed: prompt, model, tin gửi, lịch sử và mã thoát giống hệt |
| Lỗi kết nối của thư viện `requests` thật không làm lộ token | Gọi tới cổng đóng trên máy, dùng token giả |
| Chọn model: dò tên, lưu, giữ lựa chọn cũ khi không rõ; đổi model khi 403, 404, 429, 5xx hoặc treo | `tests/`, và google-genai 0.8.0 thật gọi tới máy chủ giả trên máy |
| Bot và `model.yml` cùng push thì không mất commit nào | Chạy đúng các lệnh git của hai workflow trên repo tạm |

## Chưa kiểm chứng

- [ ] Chạy **Chọn model Gemini** trên Actions với API key thật, gõ tên chép từ trang giá.
- [ ] Lỗi Google thật khi hết lượt hoặc quá tải được nhận đúng. Dạng lỗi `limit: 0` lấy từ diễn đàn Google, chưa tự gặp.
- [ ] Một lần chạy thật trên Actions, thấy `SENT` và commit `update memory`.
- [ ] `test.yml` chạy xanh trên GitHub.
- [ ] URL cron-job.org đang trỏ tới `bot.yml`.

## Hạn chế đã biết

- **Điểm "7/10" bị đọc thành 71** và qua được ngưỡng 8, vì `parse_score` ghép các chữ số. Prompt yêu cầu chỉ trả một số nên có thể hiếm gặp. Sửa sẽ làm bot gửi ít đi, chờ chủ repo quyết.
- Gemini tự chấm quote của chính nó nên điểm thường dễ dãi.
- Mọi model cùng hết lượt hoặc quá tải thì job đỏ và lần cron sau chạy tiếp.
- Nếu Telegram nhận tin nhưng phản hồi bị mất vì hết 30 giây chờ, quote không được lưu.
- Nếu API key đã bật thanh toán thì model trả phí vẫn chạy và bị tính tiền; bot không chặn.
- `gemini-3.1-flash-lite` (mặc định) được Google báo ngừng sớm nhất ngày 2027-05-07. Khi đó bot tự sang `gemini-3.5-flash-lite`.

## Quyết định đã chốt

| Quyết định | Vì sao |
|---|---|
| cron-job.org gọi `workflow_dispatch`, không dùng `schedule` | Đã gỡ `schedule` ngày 2026-05-20; `schedule` của GitHub hay chạy trễ |
| Lịch sử nằm trong repo | Không cần cơ sở dữ liệu |
| Bỏ qua thì xanh, lỗi thật thì đỏ | Để job đỏ luôn có nghĩa là cần xem |
| Chủ repo xem trang giá rồi gõ tên model, bot dò tên kỹ thuật (2026-12-30, tạm thời) | Theo cách của hanxeng-korean-bot. Google chưa có API cho biết model miễn phí; có rồi thì nên xem lại |
| Gõ tên ở Actions, không phải trong chat Telegram | Bot này không có webhook nên không nhận được tin nhắn |
| Model được chọn nằm trong file ở repo, không phải biến của GitHub | `GITHUB_TOKEN` không ghi được biến; file thì không cần thêm token |
| Test dùng `unittest` và module giả | Không cần cài gói, không thể gửi tin nhầm |
| Không có tính năng sự kiện trong ngày | Đã gỡ khỏi mã ngày 2026-05-29 |
