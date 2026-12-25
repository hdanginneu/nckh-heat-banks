# Code của đề tài: độ nóng mùa vụ và cho vay nông nghiệp của ngân hàng Mỹ

Nhánh `rq3-code-20261226` chứa bộ code mới của nhóm, tách khỏi code cũ ở các nhánh khác. Repo này **công khai**, nên không đưa kết quả chưa công bố lên đây.

**Khánh đọc `HUONG_DAN_DOC_CODE.md` trước.**

| Thư mục | Làm gì | Dùng ở đâu trong bài | Tên cũ |
|---|---|---|---|
| `1_bang_30_nam` | Ghép số liệu gốc thành bảng ngân hàng–năm 1995–2024 | Chương 2 | r18 |
| `2_thuoc_do_nong` | Thước đo độ nóng, năng suất ngô và đậu tương | Mục 2.7, 5.1 | r12 |
| `3_hoi_quy_chinh` | Hồi quy chính, các phép thử lại, tỷ lệ báo nhầm, tổn thất | Chương 4, 5 | r16 |
| `4_ban_do_1152` | 1.152 hồi quy | Mục 3.2, Phụ lục B | r14 |
| `5_bang_va_hinh` | Dựng bảng và hình từ tệp kết quả | Các bảng, hình | P9 |
| `6_dung_lai_hai_bai` | Dựng lại hai nghiên cứu trước, tráo năm, so hai cách làm | Mục 3.1 | r15 |
| `7_nang_cap` | Phần làm sâu thêm bài | Chưa vào bài | |

## Có và không có trong repo
- Có: code, mô tả phương pháp, kế hoạch, dữ liệu **giả** để thử.
- Không có: số liệu gốc, tệp kết quả thật, PDF các bài, bản thảo.

Tệp trong `du_lieu_gia_chung/` là dữ liệu bịa. Không trích số nào từ đó.

## Code này có đúng là code đã ra số trong bài không
Đã so mã băm với lần chạy thật: bộ 1, 2, 3, 4 khớp hoàn toàn; bộ 6 khớp bản đã khoá trước khi chạy (`PLAN.sha256`). Lưu ý trên máy trưởng nhóm, bản đúng của r16 là thư mục `r16_BAN_SUA`, **không phải** `r16_CHAY_BAN_NAY`.

Phần lớn code do AI viết (Claude, Codex); nhóm kiểm tra và chạy trên số liệu thật.
