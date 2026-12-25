## 6. Nhìn bằng mắt

**Người làm (Thịnh): CHƯA nhìn.** Mục 7 của phiếu đòi người làm tự mở từng hình; việc đó chưa làm lúc sinh tệp này.

AI (Claude Opus 5.6) đã nhìn, không thay cho người:
- H1–H5 của hai trường hợp, gồm bản chuyển sang xám của cả năm hình. Không thấy chữ đè, chữ bị cắt, chữ vỡ dấu; các nhóm vẫn phân biệt được khi không có màu.
- Ảnh trang của T1–T6, dựng từ `.docx` bằng Microsoft Word. Không tràn lề. T4 dài: cả bảng nằm ở trang 1, chú thích sang trang 2 (một phần hoặc toàn bộ).

Chỗ chật nhất: H4 (chữ nhỏ và nhiều vạch), H5 (nhiều hàng).

## 7. Chạy trên máy khác

- Linux (Ubuntu trong WSL, Python 3.12, pandas 2.3.3, matplotlib 3.10.7): cả hai trường hợp ra đủ tệp, đọc ngược từng ô không lệch.
- macOS: **chưa thử**, không có máy.

## 8. Các tệp giả không khớp nhau (DỮ LIỆU GIẢ)

Mỗi thư mục giả sinh từ một lần chạy khác nhau. Bản thật phải khớp; `nhat_ky_chay.txt` tự báo nếu lệch.

| Chỗ | Các số giả |
|---|---|
| Độ–ngày ứng với +1°C | r18: 68,8; báo cáo r16: 88,0 (đạt) và 80,1 (không đạt); suy ra từ r12: 77; suy ra từ r14: 75 |
| Mẫu cuối của T1 so với mẫu A của T3 | r18: 3.496 dòng; r16: 6.479 (đạt) và 6.229 (không đạt) |
