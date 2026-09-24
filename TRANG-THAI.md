# Trạng thái context-reminder - đọc file này ĐẦU TIÊN khi mở phiên mới

*Cập nhật: 24/09/2026, cuối phiên kiểm chứng vòng đầu + chỉnh khoảng cách biểu tượng reset. Ghi đè mỗi khi kết phiên.*

## Đang ở đâu
Bản đầu đã cài ở mức user (`~/.claude/settings.json` + `~/.claude/skills/ket-phien`), nhánh `main`, commit mới nhất `09a8fd9`, chưa có remote.
Đã kiểm chứng trong phiên thật cả 4 phần: thanh trạng thái, hook nhắc `UserPromptSubmit` (đã bắn ở 176k), hook `SessionStart` nạp file này sau `/clear`, và thanh tiến độ (tỉ lệ thật + vạch `┃`) người dùng xác nhận là ổn.
Phiên 24/09: giãn khoảng cách biểu tượng `↻` ở phần limit 5h/7d (`scripts/statusline.py:81`, dạng `5h 22%  ↻ 14:20`).

## Việc tiếp theo
**Dùng thật và đo**: làm việc bình thường, mỗi lần `/clear` để ý limit 5h tăng chậm lại bao nhiêu; đến khoảng 01/10/2026 thì xem lại ngưỡng `warn_tokens`/`alert_tokens` trong `config.json`.
Câu mở đầu gợi ý: `Dùng context-reminder được 1 tuần rồi, xem lại ngưỡng 80k/120k có hợp không`

## Việc đang treo
- Đo hiệu quả đến khoảng 01/10/2026 (như trên). Chưa có số đo nào.
- Tuỳ chọn: bỏ dòng "mở phiên đọc docs/TRANG-THAI.md" trong `E:/AI builder/SPT-OS/CLAUDE.md`, vì hook đã nạp sẵn. Chưa làm, chờ người dùng quyết định.

## Quyết định trong phiên này
- Không làm thành sản phẩm để phát hành; chỉ dựng cho riêng người dùng, Windows + tiếng Việt.
- Ngưỡng 80k/120k là **con số chọn theo kinh nghiệm**, chưa đo. Quy tắc: kết phiên ở ranh giới việc, coi ngưỡng là trần mềm.
- Thanh tiến độ giữ nguyên: 20 ô = 100% cửa sổ thật, khối lẻ ▏..▉, phần trống xám, vạch `┃` ở `alert_tokens`, giữ con số %. Người dùng đã duyệt, không đổi sang thanh 2 lần ngưỡng.
- 4 ảnh `Terminal *.png` nằm trong `.gitignore`, không đưa vào repo.

## Cạm bẫy đã dính
- Python trên Windows in tiếng Việt ra console bị `UnicodeEncodeError` (cp1252) → mọi script gọi `utf8_stdout()` trong `scripts/common.py`.
- Sửa `skills/ket-phien/SKILL.md` thì phải chạy lại `python install.py`. Sửa script hay `config.json` thì có hiệu lực ngay.
- Với cửa sổ 1M, auto-compact chạy rất muộn → đừng chờ nó.
- Git báo "LF will be replaced by CRLF" khi commit: vô hại.

## File cần biết
| File | Dùng khi |
|---|---|
| `README.md` | Tổng quan 4 phần, cách cài/gỡ |
| `config.json` | Chỉnh ngưỡng, danh sách file trạng thái, giới hạn nạp 16 KB |
| `scripts/statusline.py` | Sửa thanh trạng thái |
| `scripts/prompt_nudge.py` | Sửa lời nhắc Claude ở ngưỡng |
| `scripts/session_start.py` | Sửa cách nạp file trạng thái |
| `skills/ket-phien/SKILL.md` | Sửa khung kết phiên (nhớ chạy lại `install.py`) |
| `install.py` | Cài / `--uninstall`; sao lưu settings.json trước khi ghi |
