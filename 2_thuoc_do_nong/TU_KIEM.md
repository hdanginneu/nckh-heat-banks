# Tự kiểm P5B · DỮ LIỆU GIẢ

**T1–T14 ĐẠT** khi chạy `bash chay.sh` trên macOS, Python 3.12.14, NumPy 2.2.6, pandas 2.3.3, SciPy 1.15.3 và PyArrow 19.0.1. Thời gian một lượt kiểm ngắn trên máy thử là 77,04 giây. Mã thoát 0. Các dòng “Bẫy mong đợi HỎNG” xác nhận đầu vào sai bị chặn. Nếu không bắt được bẫy, lệnh dừng với mã khác 0.

**Giới hạn.** Chỉ dùng khung địa lý và mặt nạ năm có số đi kèm. Mọi giá trị thời tiết, năng suất, tiền bán và bảo hiểm đều do mã sinh. Không có số liệu nghiên cứu. T3 tự kiểm 6 lượt trên mỗi ô ở mẫu lấy cách 6 hạt, T9 đo trên khung đủ 2.610 hạt, 41 bang. T12–T14 dùng tệp tạm, 20 lượt cổng, tắt lưới quét và 19 lượt tráo năm. Không rút gọn 720 cách tráo khối 5 năm. Cấu hình chạy đủ vẫn 100 lượt mỗi ô. Kết quả dưới đây chỉ xác minh chương trình.

| Mã | Phép thử | Kết quả trên dữ liệu giả |
|---|---|---|
| T1 | Đổi thời tiết, hai cây, bảo hiểm, tiền bán từ 1995 và thay mẫu thiếu, chèn cột ngân hàng | Toàn bộ mô hình giữ nguyên |
| T2 | Cố học hoặc chọn tham số tới 1995, bỏ đệm, thử đường ghi lỗi | Dừng HỎNG đúng bẫy, ghi được bảng lỗi |
| T3 | Kiểm tín hiệu rõ và yếu, đủ lưới, thử đúng biên và ngoài biên, ngắt rồi tiếp tục | Rõ đạt, yếu trượt. Chặn đổi hạt giống và lọt năm sau 1994 |
| T4 | Tác hại cài ở 33°C tháng 7–8 | 99,7009% khối lượng ở hai ô, trên 50% |
| T5 | Tăng 1°C cho mọi ngày gốc | Hai mức tăng bình quân sau đổi thang đều bằng 1 trong dung sai 10⁻¹⁰ |
| T6 | Gài năm 2025 vào Parquet rồi đọc lại | Bị chặn |
| T7 | Ngắt sau chấm, chạy tiếp và so SHA-256 với lượt liền mạch | Mọi tệp khớp, không ghi lại điểm chấm |
| T8 | So cách tính nhanh với NNLS và phép chấm trực tiếp ở hai cửa sổ học | Sai lệch lớn nhất khoảng 3,13 × 10⁻¹⁵, cùng dạng, mức phạt và quyết định. Cú sốc vùng bị khử |
| T9 | Cài nhiễu 0,10 và tín hiệu 0,04 ở 33°C | Đo được nhiễu 0,116 ở mỗi cây, tín hiệu ngô 0,040 và đậu tương 0,037, trong khoảng kiểm |
| T10 | Kiểm thứ tự nội khối, số hoán vị, tính riêng với biến giả và thử tệp r16 | 720 cách duy nhất. Hai p lần lượt 0,44722222 và 0,44027778, khớp cách tính riêng. Chặn sai kiểu và sai miền |
| T11 | Tạo nClimGrid thô với mã bang NOAA, thử sai đơn vị, thiếu tệp, mã lạ, đếm năm | Khớp phép tính từ ngày và chặn lỗi |
| T12 | Thử đường chạy ngắn → đủ → tiếp tục. Ép quyết định cổng cho các nhánh dự phòng | Đạt chuẩn, đạt NOAA, thiếu NOAA 2024 và không có nguồn dự phòng đều đi đúng nhánh |
| T13 | Đọc cả hai báo cáo, thử thiếu tệp, dat=true, dat=false và trường hợp p nhỏ | Có mốc 2022 và lịch sử T4. Khi chưa đạt vẫn in p và các tỷ lệ nhưng không kết luận có ý nghĩa |
| T14 | So tên cột, khóa, năm, tỷ lệ H_29 với nhiệt tham chiếu và gài lỗi chọn hạt theo năm cuối | Chỉ hai nhánh đủ điều kiện có Parquet. Phát hiện cổng nhìn phần chấm |

Trong T3, tỷ lệ ghi nhận ở ba sự thật 29°C, 33°C, 29°C tháng 7–8 lần lượt là 0/6, 6/6, 6/6 khi rõ và 0/6, 0/6, 0/6 khi yếu. Không suy ra độ mạnh thống kê từ 6 lượt. T12 có ép nhánh để kiểm đường chạy, không dùng quyết định ép để đánh giá chất lượng cổng.

## Kiểm chéo bổ sung

Chạy từ thư mục gói với `python3 -B kiem_doc_lap/soi_p5b.py` trong cùng môi trường Python. Phiên kiểm riêng thay cả giá trị và ô thiếu của phần chấm, đối chiếu R² riêng phần với hồi quy biến giả độc lập, đếm đủ 720 cách tráo và xét tám tổ hợp ở sát biên cổng. Sai lệch R² lớn nhất 5,56 × 10⁻¹⁶ sau khi làm tròn lên. Các phép tính khớp trong dung sai. Đổi tệp NOAA cũ hoặc thêm tháng 4/2024 vào nguồn đã lưu đều bị chặn.

## Lịch sử kỹ thuật

Theo TU_KIEM.md của bản nhận, T4 ở lưới cũ bắt đầu từ 0,001 từng cho 49,45% khối lượng, dưới 50%. Nhóm thêm 10⁻⁶ và giữ các điểm còn lại. Đây là lịch sử thử phần mềm. Lần này không chạy lại lưới cũ. Không dùng xác suất từ bản thử để xác nhận thước hay kết luận về ngân hàng.
