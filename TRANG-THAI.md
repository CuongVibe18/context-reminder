# Trạng thái context-reminder - đọc file này ĐẦU TIÊN khi mở phiên mới

*Cập nhật: 24/09/2026, cuối phiên vá lỗ hổng mất thông tin giữa các phiên. Ghi đè mỗi khi kết phiên.*

## Đang ở đâu
Đã cài ở mức user (`~/.claude/settings.json` + `~/.claude/skills/ket-phien`), nhánh `main`, có remote **private** `https://github.com/CuongVibe18/context-reminder`.
Phiên 24/09 thêm 3 lưới an toàn (commit `a7f1c07`, `60e87c9`):
- `/ket-phien` tự commit **riêng** file trạng thái (bước 4 trong `skills/ket-phien/SKILL.md`).
- Hook `SessionEnd` (`scripts/session_end.py`): phiên ≥ `handoff_min_tokens` (40k) đóng mà file trạng thái không đổi → để dấu trong `%TEMP%/context-reminder/stale-*.json`, `session_start.py` in cảnh báo ở phiên sau (một lần).
- Cùng hook đó commit memory `~/.claude/projects/*/memory` vào repo git **cục bộ** tại `~/.claude/projects` (không remote, `.gitignore` loại transcript `.jsonl`). Commit đầu `6f8fcdc`.
Đã thử bằng phiên giả lập; **chưa chạy trong phiên thật** (hook chỉ nạp từ phiên sau 24/09).

## Việc tiếp theo
**Kiểm chứng hook mới trong phiên thật**: sau `/clear` này, xem `git -C ~/.claude/projects log --oneline` có commit mới không; thử một phiên >40k rồi `/clear` không `/ket-phien` xem phiên sau có cảnh báo không.
Câu mở đầu gợi ý: `Kiểm tra hook SessionEnd mới đã chạy thật chưa (commit memory + cảnh báo quên ket-phien)`

## Việc đang treo
- Đo hiệu quả ngưỡng 80k/120k đến khoảng 01/10/2026, xem lại `warn_tokens`/`alert_tokens`. Chưa có số đo.
- Repo memory chưa push lên đâu: chống ghi đè nhầm, **không** chống hỏng ổ C:. Người dùng chưa quyết có đưa lên repo private không.
- Tuỳ chọn: bỏ dòng "mở phiên đọc docs/TRANG-THAI.md" trong `E:/AI builder/SPT-OS/CLAUDE.md` (hook đã nạp sẵn). Chờ người dùng.

## Quyết định trong phiên này
- Người dùng cho phép tự commit **file trạng thái**; file khác vẫn phải hỏi → `skills/ket-phien/SKILL.md` mục 4-5.
- **Không** tăng `cleanupPeriodDays` (giữ transcript 30 ngày mặc định): ổ C: đã dùng 84% (còn 40 GB), transcript hiện 78 MB.
- Ngưỡng `handoff_min_tokens` = 40k là con số chọn, chưa đo.
- Cách thoát đúng để hook `SessionEnd` chạy: `/ket-phien` → `/exit` (hoặc Ctrl+C hai lần) → rồi mới đóng cửa sổ. Bấm X khi Claude Code đang mở có thể không chạy hook.

## Cạm bẫy đã dính
- Python trên Windows in tiếng Việt bị `UnicodeEncodeError` (cp1252) → script gọi `utf8_stdout()` trong `scripts/common.py`.
- Sửa `skills/ket-phien/SKILL.md` phải chạy lại `python install.py`. Sửa script/`config.json` có hiệu lực ngay; thêm hook mới thì phải chạy `install.py` và mở phiên mới.
- Chạy thử `session_end.py` bằng tay sẽ commit vào repo memory **thật** (đã xảy ra, vô hại).
- Dấu cảnh báo nằm trong Temp: Windows dọn Temp giữa hai phiên thì mất cảnh báo.
- Git báo "LF will be replaced by CRLF": vô hại.

## File cần biết
| File | Dùng khi |
|---|---|
| `README.md` | Tổng quan các phần, cách lấy lại memory cũ, cài/gỡ |
| `config.json` | Ngưỡng, danh sách file trạng thái, giới hạn nạp 16 KB, `handoff_min_tokens` |
| `scripts/session_end.py` | Sửa cảnh báo quên kết phiên / commit memory |
| `scripts/session_start.py` | Sửa cách nạp file trạng thái và in cảnh báo |
| `scripts/statusline.py`, `scripts/prompt_nudge.py` | Thanh trạng thái, lời nhắc ở ngưỡng |
| `skills/ket-phien/SKILL.md` | Khung kết phiên (nhớ chạy lại `install.py`) |
| `install.py` | Cài / `--uninstall`; sao lưu settings.json trước khi ghi |
