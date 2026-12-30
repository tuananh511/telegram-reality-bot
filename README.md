# Telegram Reality Bot

![License](https://img.shields.io/github/license/tuananh511/telegram-reality-bot)
![Bot](https://img.shields.io/github/actions/workflow/status/tuananh511/telegram-reality-bot/bot.yml?label=bot)
![Test](https://img.shields.io/github/actions/workflow/status/tuananh511/telegram-reality-bot/test.yml?label=test)

Bot Telegram gửi những câu quote ngắn bằng tiếng Việt về đời sống, các mối quan hệ và tâm lý. Gemini viết, tự chấm điểm và tự loại câu trùng ý trước khi gửi.

*A Telegram bot that posts short, reality-based Vietnamese quotes. Gemini writes, scores and de-duplicates them; it runs on GitHub Actions, triggered by cron-job.org. No server needed.*

## Có gì

- Mỗi lần được gọi có 25% cơ hội đi tiếp tới bước viết quote, để giờ gửi không đều như máy.
- Nghỉ từ 23:00 đến 08:00 giờ Việt Nam.
- 15 nhóm chủ đề, chọn ngẫu nhiên.
- Chỉ gửi câu được chấm từ 8 điểm và khác ý với 20 câu gần nhất.
- Đổi model Gemini ngay trên GitHub: gõ tên, bot tự dò ra tên kỹ thuật.
- Tự chuyển sang model khác khi model đang dùng quá tải, hết lượt hoặc ngừng miễn phí, và nhắn Telegram nếu không model nào dùng được nữa.
- Không cần VPS: chạy trên GitHub Actions, lịch do cron-job.org gọi.

## Một lần chạy

```
cron-job.org ──> GitHub Actions (bot.yml) ──> giờ nghỉ? ──> bốc 25% ──> Gemini viết
                                                                            │
used_messages.json <── lưu <── Telegram nhận tin <── gửi <── luật lọc <── chấm điểm, so trùng ý
```

| Kết quả | Job |
|---|---|
| Đã gửi | Xanh |
| Chủ động bỏ qua: giờ nghỉ, không trúng 25%, điểm thấp, trùng, vi phạm luật nội dung | Xanh |
| Lỗi thật: Gemini, Telegram, thiếu secret, không đọc hoặc ghi được lịch sử | Đỏ |

## Cài đặt

1. Fork hoặc clone repo.
2. Thêm ba secret ở **Settings → Secrets and variables → Actions**: `BOT_TOKEN`, `CHAT_ID`, `GEMINI_API_KEY`.
3. Vào **Actions → Reality Bot → Run workflow** để chạy thử.
4. Cho cron-job.org gọi định kỳ:

   ```
   POST https://api.github.com/repos/tuananh511/telegram-reality-bot/actions/workflows/bot.yml/dispatches
   ```

Hướng dẫn từng bước, gồm cách tạo token và cấu hình cron: [docs/SETUP.md](docs/SETUP.md).

## Chọn model Gemini

1. Mở [trang giá của Google](https://ai.google.dev/gemini-api/docs/pricing), tìm model có cột **Free Tier** ghi **"Free of charge"**.
2. Vào **Actions → Chọn model Gemini → Run workflow**, gõ tên model, ví dụ `Gemini 3.5 Flash-Lite`. Không cần đúng từng dấu: bot tự dò ra `gemini-3.5-flash-lite`.
3. Xem kết quả ở trang tóm tắt của lần chạy. Tên chưa rõ thì job đỏ, bot gợi ý các tên gần giống và giữ nguyên model cũ.

Để trống ô tên là xem model đang dùng. Gõ `auto` là về mặc định. Lựa chọn nằm trong `gemini_model.txt`, áp dụng từ lần chạy sau của bot.

Bot không gọi thử model lúc chọn. Nếu model đó không miễn phí, hết lượt hoặc quá tải, bot chuyển sang các bản Flash-Lite, rồi tới bản Flash mới nhất.

> Chỉ miễn phí khi project của API key **chưa bật thanh toán**. Đã bật thì mọi lượt gọi đều tính tiền, kể cả model ghi "Free of charge".

> **Dành cho người fork.** Cách "xem trang giá rồi gõ tên" được chọn ngày **30/12/2026** và là tạm thời, vì lúc đó Google không có API nào cho biết model nào miễn phí. Nếu sau này có, bạn có thể thay bằng danh sách bấm chọn: phần cần sửa nằm trong [`bot/models.py`](bot/models.py).

## Test

Dùng Gemini và Telegram giả, không gửi tin thật, không cần cài gói nào:

```sh
python -m unittest discover -s tests -v
```

## Phát triển tiếp

Bắt đầu từ [AGENTS.md](AGENTS.md): dùng được cho cả người mới lẫn AI ở phiên làm việc khác.

| Tài liệu | Trả lời câu hỏi |
|---|---|
| [PROGRESS.md](PROGRESS.md) | Đang ở đâu, còn gì chưa kiểm chứng, làm gì tiếp |
| [docs/SETUP.md](docs/SETUP.md) | Cài đặt từ đầu, cấu hình cron-job.org, chạy trên máy |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | Mã chia thế nào và vì sao |
| [docs/OPERATIONS.md](docs/OPERATIONS.md) | Đọc log, job đỏ thì làm gì |
| [CHANGELOG.md](CHANGELOG.md) | Đã thay đổi những gì |

## Ý tưởng về sau

- [ ] Theo dõi thói quen
- [ ] Nhắc việc
- [ ] Lớp AI trò chuyện
- [ ] Lớp trợ lý cá nhân
- [ ] Nhiều người dùng (cần server webhook chạy 24/7)

## Giấy phép

[MIT](LICENSE)
