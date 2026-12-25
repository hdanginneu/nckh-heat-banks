## Cái gì chỉ kiểm được khi có dữ liệu thật

Các mục này nằm trong `chay.sh` và in ra báo cáo của lần chạy thật. Trước khi dùng bảng, đọc theo thứ tự sau.

1. **Bảng kiểm rò rỉ có ĐẠT hết không.** Đầu báo cáo. Hỏng một dòng thì gói đã dừng và không có báo cáo.
2. **Bảng mới có đọc đúng số không.** Báo cáo mục 3: tỷ trọng vay nông nghiệp ở t−1 trùng bảng cũ trong 0,1 điểm % ở bao nhiêu dòng. Lệch nhiều thì phải hiểu vì sao trước khi đi tiếp.
3. **Có đứt gãy ở 2000/2001 hay 2011/2012 không.** Báo cáo mục 2. Dữ liệu giả không có đứt gãy thật trong số tiền nên không thử được điều này; chỉ có đổi bộ cột nợ xấu vay nông nghiệp năm 2001 được cài và được đánh dấu. Trên dữ liệu thật, đọc cả bảng tỷ lệ số 0 của `NPL_nn` ở hai phía mốc 5%.
4. **Phần tiền gửi không ghép được** của mẫu cuối. Báo cáo mục 4.
5. **Bao nhiêu ngân hàng có số ngô–đậu tương, và C lệch bao nhiêu giữa các cách tính.** Báo cáo mục 5. Dòng "phương sai sai số tối đa / phương sai của C" lớn hơn 3% nhiều thì phải nói trong bài.
6. **Biến nền 1991–1993 cũ tới đâu.** Báo cáo mục 1, bảng tương quan thứ hạng.
7. **Bao nhiêu ngân hàng mất vì năm t không còn báo cáo.** Báo cáo mục 1.
8. **Các mùa hè gần nhau giống nhau tới đâu.** Báo cáo mục 6. r16 lấy số này để thử lại độ dài khối; r16 tự dừng nếu khối 5 năm không đạt.

## Đã thử gì với tệp thật

Chỉ các cổng đọc tệp, kết quả ghi đạt hay không đạt: đủ cột, đủ dòng so với số FDIC báo, không trùng, bảng nhiệt và mưa đủ ô, dựng lại độ–ngày và số ngày trên 30°C từ nhiệt độ ngày, tệp USDA có đủ ba khoảng năm và không có dòng trùng. Mọi cổng này đều đạt ngày 23 và 24/12/2026. Chưa ghép ngân hàng thật với thời tiết thật và chưa tính biến nào từ dữ liệu thật.

Ngoài ra đã chạy trọn gói trên **bộ lai** (`code/gia_lai.py`): giữ mã ngân hàng, mã hạt, năm, lớp, cờ và chỗ trống của tệp thật, còn mọi số tiền, nhiệt và mưa đều bịa. Gói chạy trọn, bảng kiểm rò rỉ và mọi luật của bảng đều đạt, bộ đọc của gói r14 đọc được. Từ bộ này biết hai điều về cấu trúc: sau bảng đổi mã, mọi mã hạt của chi nhánh trong 48 bang (trừ Connecticut) đều có trong bảng nhiệt; và có 11 dòng trụ sở ở Delaware, 2001–2011, trống mã hạt.
