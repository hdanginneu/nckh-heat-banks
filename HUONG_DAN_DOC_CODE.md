# Hướng dẫn đọc code cho Khánh

Mục tiêu: tìm chỗ code làm **khác** điều bài viết nói, và chỗ có thể ra số sai. Không cần sửa cho đẹp.

## Đọc theo thứ tự

| Lượt | Đọc | Câu hỏi cần trả lời |
|---|---|---|
| 1 | `3_hoi_quy_chinh/PHUONG_PHAP.md`, rồi `code/tham_so.py`, `code/chung.py`, `code/fa_core.py` | Hồi quy trong code có đúng phương trình ở mục 2.6 không? Cắt đuôi, hiệu ứng cố định, trọng số có đúng như bài? |
| 2 | `3_hoi_quy_chinh/code/chon_khoi.py`, `phep5.py` | Tráo năm: cả bản đồ một năm có đi cùng nhau không? Công thức p có đúng (số lượt vượt + 1) / (số lượt + 1)? |
| 3 | `3_hoi_quy_chinh/code/phep9.py` | Bốn cách gom sai số và cách đếm báo nhầm có đúng như mục 4.2? |
| 4 | `3_hoi_quy_chinh/code/phep1.py`, `phep6.py`, `phep8.py`, `phep2.py`, `phep7.py` | Mẫu A, B, C; log tỷ số; bỏ từng năm; nền đo lúc khác |
| 5 | `1_bang_30_nam/code/1_ngan_hang.py` đến `6_bang.py` | Có dòng nào dùng thông tin của năm sau không? Các bước loại dòng có khớp Bảng 3? |
| 6 | `4_ban_do_1152/code/ban_do.py`, `bd_core.py` | Đủ 1.152 tổ hợp, không trùng, không sót? |
| 7 | `6_dung_lai_hai_bai/THIET_KE.md`, `SUA_DOI.md`, rồi `code/4_dung_VW.py`, `5_dung_JIO.py`, `6_trao_nam.py`, `7_duong_di.py` | Dựng lại có đúng mẫu, biến và cách tính sai số của hai bài gốc không? |

Lượt 1 đến 3 quan trọng nhất. Chỉ có ít thời gian thì làm ba lượt đó.

## Tải về

```
git clone -b rq3-code-20261226 --single-branch https://github.com/hdanginneu/nckh-heat-banks.git nckh-rq3-code
cd nckh-rq3-code
```

## Chạy thử
Chỉ dùng dữ liệu giả, không cần số liệu thật.

```
cd 3_hoi_quy_chinh
python3 -B code/tu_kiem.py ../thu_r16
```

Khoảng 8 phút. Cần Python 3 với numpy, pandas, scipy, pyarrow. Thư mục đưa vào phải trống.

Chưa thạo thì đổi thử một dòng, ví dụ công thức p trong `chung.py`, rồi chạy lại xem tự kiểm có báo hỏng không. Tự kiểm không báo cũng là một phát hiện đáng ghi. Nhớ hoàn lại dòng đó.

## Ghi lại
Mỗi lỗi mở một Issue trên GitHub, tiêu đề ngắn, nội dung gồm:
1. Tệp và số dòng.
2. Bài viết nói gì, code làm gì.
3. Ví dụ cụ thể ra số sai.
4. Mức độ: đổi kết luận / đổi số nhưng không đổi kết luận / không đổi số.

Không chắc vẫn ghi, đánh dấu "cần hỏi". Đọc xong một lượt mà không thấy lỗi thì cũng ghi một dòng.

## Quy tắc
- Không sửa thẳng nhánh `rq3-code-20261226`. Muốn sửa thì tạo nhánh riêng từ nhánh này và mở Pull Request **vào nhánh này**, không vào `main`.
- Repo công khai: không đưa số liệu gốc, tệp kết quả, PDF hay bản thảo lên đây, và **không ghi con số kết quả của bài vào Issue**. Lỗi nào cần dẫn số thật thì nhắn riêng trưởng nhóm.
- Dùng AI đọc giúp được, nhưng tự mở dòng code trước khi ghi lỗi.
- Thư mục `6_dung_lai_hai_bai` ghi sẵn cách làm của hai bài có trong phiếu soát 9 bài. Khánh **nộp phiếu soát trước rồi hãy mở thư mục này**.
