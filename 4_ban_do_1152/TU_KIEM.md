# P6 · DỮ LIỆU GIẢ · 23/12/2026

Tất cả số dưới đây dùng để kiểm chương trình. Lệnh chạy trong gói là `bash chay.sh`. Một lượt tự kiểm khoảng 24 giây trên Python 3.12.14 với một luồng BLAS. Không dùng các số này làm bằng chứng về ngân hàng thật.

| Mục | giao | mh_rieng |
|---|---|---|
| T1 | ĐẠT 1.152 mã khác nhau, 6 ô, 720 thứ tự, gốc một lần | ĐẠT cùng danh sách mã |
| T2 | ĐẠT, lệch lớn nhất 7,22 × 10⁻¹⁵ | ĐẠT, lệch lớn nhất 7,27 × 10⁻¹⁵ |
| T3 | ĐẠT, 3,25% đến 5,625% | ĐẠT, 3,75% đến 6% |
| T4, tín hiệu kéo dài | ĐẠT, trung vị NPL_TB +3,34315 bp, Holm 0,00833 | ĐẠT, +3,53126 bp, Holm 0,00833 |
| T4, kiểm thêm tín hiệu chỉ ở t | HỎNG, trung vị −0,13846, Holm 0,59167 | HỎNG, trung vị −0,09139, Holm 0,40833 |
| T5 | ĐẠT, chỉ F có mức đổi dương theo trị tuyệt đối | ĐẠT cùng kết quả |
| T6 | ĐẠT, chặn năm nền 1994, chuẩn tới 1995 và kết quả 2025 | ĐẠT tại cùng bộ đọc |
| T7 | ĐẠT, CSV sau ngắt khớp từng byte | ĐẠT, CSV sau ngắt khớp từng byte |

**Hạn chế T4.** Lần thử ban đầu chỉ gài tín hiệu cùng năm. Thống kê cả ô bỏ sót ở cả hai bản vì đang gộp cả thời điểm khác. Điều này phù hợp với khả năng các hệ số trễ lấn át tín hiệu, chưa chứng minh được nguyên nhân. Phép thử kéo dài được bổ sung sau khi quan sát lần này, cùng hạt giống, cùng thống kê, cùng mức kiểm và cùng cường độ tổng. Cờ ĐẠT T4 trên terminal chỉ dành cho phép thử kéo dài. Nếu tiêu chuẩn là bắt được cả tín hiệu cô lập thì chưa đạt. Không dùng 1 ví dụ để suy ra lực kiểm định tổng quát.

## Cách kiểm và bằng chứng

- T1 đếm tích mã, kiểm số thứ tự cho L=5 và L=6. Mỗi ô SHR có 288 mã. Mỗi ô nợ xấu có 144 mã. Kiểm thêm số dòng duy nhất theo bản.
- T2 chọn ngẫu nhiên 5 mã với hạt giống 1423 ở mỗi bản. statsmodels.OLS dựng lại trực tiếp tất cả biến giả và biến tương tác, dùng cột nhiệt đúng độ trễ. So với hệ số từ tích chéo khử hiệu ứng, giới hạn 10⁻⁸.
- T3 chạy 4 lô × 200 bộ với hạt giống 20261223–20261226. Số lần bác bỏ thô ở mức 5% theo thứ tự SHR_TB, SHR_SS, NPL_TB, NPL_SS, NPLNN_TB, NPLNN_SS lần lượt là 26, 27, 37, 45, 37, 44 ở giao và 30, 35, 40, 41, 39, 48 ở mh_rieng trên mẫu số 800 mỗi ô. Giới hạn cho phép 20–60 lượt. Cách chạy nhanh dùng lại cùng bảng nhiệt và trọng số trong từng lô. Các cột kết quả và cú sốc được sinh lại. Sai số Monte Carlo nếu độc lập ở 5% xấp xỉ 0,77 điểm %, chưa tính biến thiên giữa các thiết kế.
- V–J theo phiếu có lịch sử báo nhầm khoảng 10–11% ở thiết kế cũ, vượt 7,5%, **chưa kiểm được**. Với bản mới trong tự kiểm, mỗi trường hợp 0 và 0,3 có 44/800 ở giao và 40/800 ở mh_rieng. Kiểm trong mô hình cộng tuyến tính có thể cho hai tỷ lệ giống hệt, xem PHUONG_PHAP.md. Chỉ lần chạy của trưởng nhóm được dùng để quyết định in p.
- T4 sinh bảng có tín hiệu cùng năm theo nhiệt GDD hoặc trải đều ba năm. Dữ liệu thử có 32 ngân hàng, 30 năm, 2 hàng CT chủ động cài và 1 ô nợ trống. T5 gài thay đổi ở bảng hệ số theo F, kiểm riêng thuật toán ghép cặp một chiều. T5 không chứng minh nhận dạng nhân quả.
- T6 gài lỗi độc lập rồi đối chiếu chính dòng R1, R2, R6. Kiểm thêm CT theo trụ sở và chi nhánh, nhận diện sai nguồn, ngưỡng đúng 29 và 30, Holm và khóa p khi thiếu r16. Kiểm bổ sung ngoài lệnh chính bằng tệp NPY, thứ tự FIPS đảo, năm nhuận, đuôi 2025 toàn NaN. N30 trùng phép đếm tay trên bảng giả.
- T7 ném KeyboardInterrupt sau nhóm đầu đã lưu, chạy tiếp, so với thư mục mới chạy liền. Không so thời gian và dấu thời gian báo cáo. Đây là ngắt mô phỏng.
- Chỉ có dữ liệu thật mới kiểm được tương thích r18, nguồn chuẩn N30, dòng W, độ phủ, số ngân hàng bị loại, hạng thiết kế và so với r16. Chưa thử đủ mọi độ dài khối, mọi kiểu sai số thực hoặc thời gian chạy thực tế.
