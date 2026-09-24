# context-reminder

Cho biết khi nào phiên Claude Code đã nặng, và giúp chuyển sang phiên mới mà không mất thông tin.

| Phần | File | Làm gì |
|---|---|---|
| Thanh trạng thái | `scripts/statusline.py` | Hiện `token/cửa sổ` kèm thanh tiến độ theo đúng tỉ lệ thật, có vạch `┃` đánh dấu ngưỡng nên kết phiên. Màu phần đã dùng: xanh / vàng ≥80k / đỏ ≥120k. Ngoài ra hiện limit 5h và 7 ngày kèm giờ reset, cảnh báo khi cache đã nguội |
| Nhắc Claude | `scripts/prompt_nudge.py` (hook `UserPromptSubmit`) | Mỗi mức 80k / 120k chỉ nhắc Claude một lần, để Claude đề nghị `/ket-phien`. Dưới ngưỡng thì không in gì, không tốn token |
| Kết phiên | `skills/ket-phien/SKILL.md` | `/ket-phien` ghi đè `docs/TRANG-THAI.md` theo khung cố định, dưới khoảng 8 KB |
| Kết phiên | (tiếp) | Tự commit riêng file trạng thái, để bản cũ luôn nằm trong lịch sử git |
| Nạp lại | `scripts/session_start.py` (hook `SessionStart`) | Sau khi mở phiên, `/clear` hoặc compact, tự nạp file trạng thái (tối đa 16 KB). Nếu phiên trước quên `/ket-phien` thì kèm cảnh báo |
| Lưới an toàn | `scripts/session_end.py` (hook `SessionEnd`) | Khi phiên đóng: phiên đã làm việc thật (≥ `handoff_min_tokens`, mặc định 40k) mà file trạng thái không đổi thì để lại dấu cho phiên sau cảnh báo. Đồng thời commit memory của Claude (`~/.claude/projects/*/memory`) vào repo git cục bộ, chỉ memory, không có transcript |

## Quy trình

1. Làm việc bình thường và để ý thanh trạng thái.
2. Khi thanh chuyển vàng hoặc đỏ, hoặc Claude nhắc: gõ `/ket-phien`.
3. Gõ `/clear`. Phiên mới tự có nội dung file trạng thái.

## Lấy lại memory cũ

```
git -C ~/.claude/projects log --oneline                       # các lần memory thay đổi
git -C ~/.claude/projects log -p -- E--AI-builder-SPT-OS/memory/   # xem sửa gì
```
Repo này chỉ nằm trên máy, không có remote. Gỡ: xoá thư mục `~/.claude/projects/.git` và `.gitignore` ở đó.

## Cài / gỡ

```
python install.py              # cài (sao lưu settings.json trước, chạy lại bao nhiêu lần cũng được)
python install.py --uninstall  # gỡ
```

Chỉnh ngưỡng và danh sách file trạng thái trong `config.json`, có hiệu lực ngay, không cần cài lại.
Nếu sửa `skills/ket-phien/SKILL.md` thì phải chạy lại `install.py` để chép sang `~/.claude/skills/`.

## Vì sao ngưỡng tính theo token, không theo %

Mỗi tin nhắn gửi lại toàn bộ ngữ cảnh, nên chi phí mỗi lượt tỉ lệ với số token đang có, không phụ thuộc cửa sổ còn trống bao nhiêu. Chờ đến lúc "sắp auto-compact" thì đã tốn nhiều rồi.
