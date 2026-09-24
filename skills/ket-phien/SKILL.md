---
name: ket-phien
description: Kết phiên làm việc - ghi đè file trạng thái dự án (docs/TRANG-THAI.md) để phiên mới sau /clear nối tiếp được mà không phải mang cả cuộc trò chuyện. Dùng khi người dùng gõ /ket-phien, nói "kết phiên", "chốt phiên", "chuẩn bị clear", hoặc khi context-reminder báo ngữ cảnh đã nặng.
---

# Kết phiên

Mục tiêu: phiên mới đọc **một file ngắn** là biết đang ở đâu và làm gì tiếp. File này được hook `SessionStart` nạp tự động sau `/clear`, nên nó phải tự đứng được: người đọc không có cuộc trò chuyện này.

## 1. Chọn file

Dùng file đầu tiên đang tồn tại: `docs/TRANG-THAI.md`, `TRANG-THAI.md`, `.claude/handoff.md`.
Chưa có file nào: tạo `docs/TRANG-THAI.md` nếu dự án có thư mục `docs/`, không thì tạo `TRANG-THAI.md` ở gốc.

Đọc file cũ trước khi ghi. Giữ lại những mục vẫn còn đúng, xoá những gì đã xong hoặc đã sai.

## 2. Ghi đè theo khung này

```markdown
# Trạng thái <tên dự án> - đọc file này ĐẦU TIÊN khi mở phiên mới

*Cập nhật: <ngày tuyệt đối>, cuối phiên <việc chính của phiên>. Ghi đè mỗi khi kết phiên.*

## Đang ở đâu
<2-4 dòng: mốc/chặng hiện tại, cái gì chạy được, cái gì chưa.>

## Việc tiếp theo
**<mã ticket hoặc tên việc>**: <một câu, đủ cụ thể để bắt tay làm ngay>.
Câu mở đầu gợi ý: `<câu người dùng có thể dán vào phiên mới>`

## Việc đang treo
- <việc chưa xong, chờ ai/chờ gì, trỏ tới ticket>

## Quyết định trong phiên này
- <quyết định một dòng> → chi tiết ở <file#mục hoặc ticket>

## Cạm bẫy đã dính
- <lỗi/hiểu lầm đã gặp và cách tránh, kèm lệnh kiểm tra nếu có>

## File cần biết
| File | Dùng khi |
|---|---|
```

## 3. Luật viết

- **Dưới khoảng 100 dòng / 8 KB.** Chỉ ghi cái phiên mới cần để hành động, không kể lại diễn biến.
- **Trỏ tới, đừng chép.** Đặc tả, nhật ký quyết định, code đã nằm trên đĩa hay trên ticket thì chỉ ghi đường dẫn và mục.
- **Ngày tuyệt đối** (24/09/2026), không ghi "hôm qua", "tuần sau".
- **Việc còn dở phải được theo dõi**: nằm trong "Việc đang treo" hoặc thành ticket, không chôn trong văn xuôi.
- **Luật làm việc** người dùng dạy trong phiên (cách họ muốn làm việc) thì đưa vào `CLAUDE.md` hoặc bộ nhớ, không để trong file trạng thái.
- Chỉ ghi điều đã kiểm chứng. Chưa chắc thì ghi rõ là chưa chắc.

## 4. Commit file trạng thái

Người dùng đã cho phép tự commit **riêng file trạng thái**, để bản cũ luôn nằm trong lịch sử git và không bản nào bị ghi đè mất.

```
git add -- <file trạng thái>
git commit -m "Bàn giao phiên: TRANG-THAI sau <việc chính>" -- <file trạng thái>
```

- Chỉ commit đúng file đó (`-- <file>`), kể cả khi đang có file khác đã stage. Không đụng vào file nào khác.
- Không phải repo git, hoặc file nằm trong `.gitignore`: không commit, báo rõ cho người dùng là bản cũ sẽ không được giữ lại.
- Commit lỗi (hook chặn, ...): báo lỗi nguyên văn, không bỏ qua hook.

## 5. Báo lại người dùng

Một đoạn ngắn:
1. File đã ghi, kích thước (KB) và mã commit.
2. Nếu còn file **khác** chưa commit: hỏi người dùng có muốn commit không. Không tự commit những file đó.
3. Dòng cuối: "Gõ `/clear`. Phiên mới sẽ tự nạp file trạng thái."
