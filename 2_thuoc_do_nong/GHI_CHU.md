# Ghi chú cho trưởng nhóm · P5B r12

## Đã làm

Gói có một lệnh tự kiểm, hai chế độ dành cho trưởng nhóm, kiểm chống rò rỉ, mô phỏng, chấm, báo cáo và xuất bảng bốn cột. Ngưỡng chính 29°C, mốc 5% / 80%, mẫu chấm 1995–2024 và đơn vị +1°C giữ nguyên. Đọc kết quả kiểm phần mềm ở TU_KIEM.md.

### Sửa sau nghiệm thu

- Bản nhận đã có tiền tố `ra_` nên chưa xác nhận nguyên nhân lịch sử của lỗi trùng thư mục. Đã tách hẳn `dau_vao` và `ket_qua` trong một thư mục tạm mới mỗi lần. Tự kiểm T3 rút gọn số lượt và số hạt ở phần lặp để tôn trọng giới hạn chạy ngắn. T9 giữ khung hạt đầy đủ. Không giảm mức nhiễu, không nới mốc xét. Mô phỏng đủ cỡ dành riêng cho trưởng nhóm.
- Hàm học chỉ chuyển lát trước 1995 vào bước chọn hạt và điều chỉnh. Đối chiếu lại trọng số, dạng, mức phạt, lưới, danh sách hạt, năm và sai số từng khối khi xóa phần chấm. Kiểm tra lỗi có bảng `kiem_loi.csv`. Điểm tiếp tục của mô phỏng kiểm cả khung và chỉ số hạt giống. Bổ sung kiểm thay đổi nguồn NOAA, nguồn chọn khối và danh sách đầu vào khi chạy lại.
- Đọc trực tiếp nClimGrid theo tháng. Kiểm bảng mã ở gốc hoặc trong doc. Chế độ đếm cấu trúc chỉ đếm khóa. Phần chạy đủ đếm lại các ô năng suất hợp lệ. Nếu nguồn dự phòng thiếu thì ghi lý do, không ghép nhiệt khác nguồn.
- In tỷ lệ báo nhầm, p và cảnh báo r16 ở cả hai báo cáo. Nếu r16 chưa xác nhận đạt thì bỏ câu kết luận dựa vào p. Nhắc giới hạn RMA và BEA tới 2022 cùng lịch sử thêm mức phạt 10⁻⁶ ở mọi nhánh. Không thêm cột vào Parquet. Cấu trúc T7 giữ các cột của bản nhận, cột khối để trống cho giai đoạn mô tả dài.

### Kiểm độc lập

Phiên kiểm riêng đã viết lại phép đối chiếu R² bằng biến giả và tính p bằng liệt kê hoán vị. Mã có ở `kiem_doc_lap/soi_p5b.py`. Bản đóng gói dùng đường dẫn tương đối và dừng khi kiểm sai.

- **Lỗi tái hiện được.** Kiểm tra cũ chỉ so trọng số và năm. Nếu giữ hai trường đó nhưng sửa mức phạt, danh sách hạt hoặc sai số từng lượt, kiểm tra vẫn cho qua. Bản sửa đã chặn từng trường. Đường dẫn bảng mã NOAA ở gốc cũng được dùng nhất quán khi kiểm cấu trúc.
- **Nghi vấn chưa được xác nhận.** Thay dữ liệu và mẫu thiếu từ 1995 trở đi không đổi mô hình ở cả hai khoảng học. Không tái hiện được chênh lệch vượt dung sai ở R², p khối hoặc biên 5% / 80%. Đây là kiểm thử trên dữ liệu giả, chưa bảo đảm cho mọi đầu vào.

### Trưởng nhóm sửa khi ghép (24/12/2026)

- r16 ghi `ty_le_bao_nham` mỗi độ dài một khoảng `{nho_nhat, lon_nhat, dat}`, không phải một số. Bản nhận sẽ dừng khi gặp tệp thật của r16. Phiếu P5B không nói rõ kiểu này. Đã sửa `nang_suat.py`, `b5_bao_cao.py`, thêm phép thử vào T10.

- Lần chạy thật đầu tiên (24/12) dừng ở “RMA thiếu số 2012”. Tệp 2012–2018 có 11 dòng vườn ươm (mã 0073) để trống ô trách nhiệm, đều có 0 hợp đồng tính phí và bồi thường 0. `doc_du_lieu.py` coi ô trống đó là 0, đếm vào `ct.json` (`rma_o_trong`); ô trống ở dòng có hợp đồng tính phí hay có bồi thường thì vẫn dừng. Sửa khi chưa có kết quả nào.

## Chưa làm

Chưa chạy số liệu thật, chưa chạy xong mô phỏng đủ cỡ, chưa tạo PLAN.sha256, chưa sinh bảng nghiên cứu để đưa vào r16. Lượt tự kiểm ban đầu đã được ngắt khi phát hiện T3 gọi cấu hình đủ cỡ. Phần hồi quy ngân hàng thuộc r16. Chưa xác minh văn bản nguồn gốc học thuật trong lượt này. Không tải thêm dữ liệu.

## Chỗ không chắc

Nhật ký nhóm mô tả NOAA tới 2023. Chưa xác nhận có đủ năm 2024, ánh xạ địa bàn, phiên bản BEA, RMA hoặc kiểu JSON thực của r16. Không dùng dữ liệu giả để kết luận 14 mùa hè đủ hay thiếu.

## Chỗ đặc tả mơ hồ và cách tôi hiểu

- Theo R4, 1951–1994 là nhánh dự phòng sau khi trượt ở 1981–1994. Cả hai nhánh dùng cùng thước chính. Nếu thiếu điều kiện để chấm thì chỉ xuất phần mở bài và lý do.
- Phiếu ghi tỷ lệ theo độ dài nhưng chưa kèm JSON mẫu. Quy ước khóa là chuỗi số năm và tỷ lệ là số từ 0 đến 1. Nếu độ dài null và chưa đạt, dùng 5 năm để vẫn in p có cảnh báo. Tệp cũ thiếu cả hai khóa mới chỉ cho phép mô tả. Nếu tệp có một trong hai khóa thì phải có đủ cả hai.
- Tráo nhiệt và mưa cùng năm như mã, kiểm T10 và phương pháp cũ. Chỉ in p khối ở 1995–2024, kể cả khi độ dài r16 chọn tình cờ chia hết 44 năm. Không dùng p của khoảng dài cho suy luận chính.
- Bản sao các ghi chú quá trình và luật trong gói này được rút gọn cho r12. Gói giao việc gốc giữ nguyên. Lịch sử có số thử chỉ ghi trong TU_KIEM.md.

## Đề nghị

Trước khi chạy thật, trưởng nhóm xác nhận định dạng hai khóa mới với r16, rà nguồn NOAA 2024 nếu cần và duyệt quy tắc giữ hạt, lưới phạt, phép tráo. Nếu thay đổi nguồn hoặc mã, chạy ở thư mục mới. Khi viết bài, ghi rõ Tmax ngày là cách xấp xỉ của nhóm và báo cả kết quả bất lợi cho thước học.
