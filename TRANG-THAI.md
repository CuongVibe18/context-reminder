# Trạng thái context-reminder - đọc file này ĐẦU TIÊN khi mở phiên mới

*Cập nhật: 24/09/2026, cuối phiên nghiên cứu + dựng bản đầu. Ghi đè mỗi khi kết phiên.*

## Đang ở đâu
Bản đầu đã dựng, đã cài ở mức user (`~/.claude/settings.json` + `~/.claude/skills/ket-phien`) và đã commit (`bdfc7f6`, nhánh `main`, chưa có remote).
Đã thấy chạy thật: thanh trạng thái và hook nhắc `UserPromptSubmit` (hook đã bắn ở 176k).
**Chưa kiểm chứng trong phiên thật:** hook `SessionStart` nạp file này sau `/clear` (mới chỉ thử bằng dữ liệu giả), và thanh tiến độ bản mới (tỉ lệ thật + vạch `┃`) người dùng chưa xác nhận là dễ nhìn.

## Việc tiếp theo
**Kiểm chứng vòng đầu tiên**: nếu phiên mới này đang thấy nội dung file này mà không phải Read, tức là hook `SessionStart` chạy đúng. Báo cho người dùng biết, rồi hỏi họ thanh tiến độ mới có dễ nhìn không.
Câu mở đầu gợi ý: `Phiên mới có tự nạp TRANG-THAI.md không? Thanh trạng thái trông ổn chưa?`

## Việc đang treo
- Đo hiệu quả khoảng 1 tuần (đến khoảng 01/10/2026): mỗi lần `/clear` thì limit 5h tăng chậm lại bao nhiêu → chỉnh `warn_tokens`/`alert_tokens` trong `config.json`.
- Tuỳ chọn: bỏ dòng "mở phiên đọc docs/TRANG-THAI.md" trong `E:/AI builder/SPT-OS/CLAUDE.md`, vì hook đã nạp sẵn. Chưa làm, chờ người dùng quyết định.
- Tuỳ chọn: nếu vạch ngưỡng quá sát đầu thanh (cửa sổ 1M → vạch ở ô 3/20), đổi sang thanh vẽ đến 2 lần ngưỡng.
- `TRANG-THAI.md` này chưa commit.

## Quyết định trong phiên này
- Không làm thành sản phẩm để phát hành (thị trường đã đông, repo tương tự 0-5 sao); chỉ dựng cho riêng người dùng, Windows + tiếng Việt.
- Ngưỡng 80k/120k là **con số chọn theo kinh nghiệm**, không phải con số đo được. Cơ sở: chi phí mỗi lượt tỉ lệ với số token ngữ cảnh; chất lượng giảm khi ngữ cảnh dài. Quy tắc: kết phiên ở ranh giới việc, coi ngưỡng là trần mềm.
- Thanh tiến độ: 20 ô = 100% cửa sổ thật, có khối lẻ ▏..▉, phần trống màu xám, vạch `┃` ở `alert_tokens`, giữ con số %.
- 4 ảnh `Terminal *.png` (ảnh chụp SPT-OS) nằm trong `.gitignore`, không đưa vào repo.

## Cạm bẫy đã dính
- Python trên Windows in tiếng Việt ra console bị `UnicodeEncodeError` (cp1252) → mọi script gọi `sys.stdout.reconfigure(encoding="utf-8")` (xem `utf8_stdout()` trong `scripts/common.py`).
- Sửa `skills/ket-phien/SKILL.md` thì phải chạy lại `python install.py` mới chép sang `~/.claude/skills/`. Sửa script hay `config.json` thì có hiệu lực ngay.
- Với cửa sổ 1M, auto-compact chạy rất muộn → đừng chờ nó.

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
