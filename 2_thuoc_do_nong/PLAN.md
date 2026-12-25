# P5B · Kế hoạch r12 | 24/12/2026

**Câu hỏi.** Độ nóng tháng 4–9 đo bằng Tmax vượt 29°C có đi cùng năng suất thấp hơn không? Khi học thêm một thước từ ngô và đậu tương, khả năng giải thích năng suất khác bao nhiêu so với 29°C? **29°C luôn là thước chính.** R16 sẽ dùng thước học để kiểm độ bền của hồi quy ngân hàng trên cùng mẫu.

## Trục năm và quyền dùng dữ liệu

| Bước | Đầu vào được phép | Quyết định |
|---|---|---|
| Hiệu chuẩn | Khung hạt, nhiệt, mưa và năng suất 1981–1994 | Đo cấu trúc nhiễu, độ mạnh tín hiệu và thử khả năng phân biệt thước |
| Học | Cùng cửa sổ trước 1995 | Chọn hạt riêng từng cây, dạng, mức phạt và khóa một bộ trọng số |
| Chấm | 1995–2024, RMA và BEA chỉ tới 2022 | So hai thước trên cùng dòng của từng đích. Điểm chấm chỉ để báo cáo |
| Mở bài | 1981–2024 và 1995–2024 | Hồi quy năng suất theo 29°C. Chỉ dùng p khối cho giai đoạn 30 năm |
| Giao r16 | 1981–2024 | Đổi từng thước theo mức tăng bình quân nếu cộng 1°C vào Tmax từng ngày của 1981–1994 |

Loại Connecticut. Không sử dụng năm 2025 hay kết quả ngân hàng. Ngoại lệ R2 cho phép r16 dùng nhiệt đến 2024 để chọn độ dài khối. Tệp chọn khối chỉ phục vụ phép tráo, không đi vào học. R4 cho phép thử cửa sổ dài sau khi cổng ngắn trượt.

## Cổng và đường đi sau cổng

1. Giữ số hạt, phân bố bang, ô có số, thời tiết và địa lý của khoảng học. Tạo năng suất giả có nhiễu chung theo bang, vùng, khoảng cách, cây và thời gian. Lấy lại có hoàn lại 30 mùa chấm từ chính khoảng học. Mức tín hiệu và nhiễu dùng xét đạt được tính riêng theo cây trên phần học. Lưới quét 4 × 4 chỉ để so độ nhạy.
2. Mỗi trường hợp chạy 100 lượt trong lần chạy đủ của trưởng nhóm. Một lượt ghi nhận thước học tốt hơn nếu cận dưới khoảng 90% của chênh lệch R² trung bình hai cây dương và hai hệ số nhiệt học đều âm. Phải đồng thời báo nhầm ≤ 5% với 29°C cả mùa và nhận ra ≥ 80% ở **từng** trường hợp 33°C cả mùa, 29°C tháng 7–8. Kể cả dấu bằng. Không điều chỉnh nhiễu để qua cổng.
3. Đạt thì học trên 1981–1994. Nếu trượt, đếm độ phủ NASS từ 1951 rồi xét cùng tiêu chuẩn với NOAA nClimGrid 1951–1994 khi đủ đầu vào. Chỉ chấm nhánh này nếu cùng nguồn NOAA có tới 2024. Mốc đổi đơn vị vẫn là 1981–1994. Nếu thiếu nguồn dự phòng hoặc cả hai cổng trượt, ghi **không đủ dữ liệu để kiểm lại ngưỡng**, giữ phần mở bài 29°C, không xuất thước học. Dữ liệu sai định dạng phải sửa trước khi chạy tiếp.
4. Điều chỉnh tham số bằng 7 khối hai năm hoặc 22 khối ở nhánh dài, bỏ năm sát hai bên của từng khối. Trong từng lượt khớp giữ hạt có số dương ít nhất nửa số năm khớp theo cây. Khớp cuối cần 7/14 hoặc 22/44 năm. So dạng chung và riêng theo tháng bằng sai số bình phương trung bình. Khóa một lần, chấm một lần, in mọi chiều chênh lệch.
5. Tráo chung nhiệt và mưa theo năm trên cả nước. Khi thiếu tệp chọn khối dùng 5 năm và ghi rõ. Với 6 khối có 720 cách. In p từng năm cạnh p khối, giữ bản cũ để đối chiếu. Chỉ diễn giải kiểm định khối nếu r16 xác nhận đạt.

## Lịch sử và duyệt

Nhóm đã thấy phân tích ngân hàng cũ khi lập kế hoạch. Sau lần T4 trượt với lưới bắt đầu từ 0,001, thêm 0,000001 để kiểm tra mức làm trơn yếu. Ngày 24/12 bổ sung cổng có tương quan, nhánh đọc NOAA thô và phép tráo khối. Bản tự kiểm dùng mô phỏng ngắn để thử mã. Chỉ trưởng nhóm duyệt kế hoạch, tạo mã băm và chạy đủ. Không chọn lại thiết kế theo kết quả.
