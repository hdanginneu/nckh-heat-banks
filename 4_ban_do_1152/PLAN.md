# P6 · Kế hoạch r14 ngày 23/12/2026

Áp dụng Quy tắc bản 2, P6 và mục R5 cuối SUA_DOI. Thiết kế có sau kết quả cũ của nhóm. Chưa đọc đầu ra thật 1995–2024. Phần dữ liệu giả được dùng để kiểm chương trình. Không lập PLAN.sha256 thay trưởng nhóm.

1. Kiểm toán 6 ô, tích các mức H,T,A,F,K,D. Mã mức giữ theo danh sách chín bài để so với r17. Dừng nếu khác 1.152 tổ hợp. Dữ liệu từ r18, gắn năm t của báo cáo với π(t), π(t)−1 hoặc trung bình π(t)−1, π(t)−2. Chỉ khối 5 và quyết định hợp lệ của r16 mới cho phép in p. Sáu khối giữ trật tự trong khối, lấy đủ 6! kể cả gốc.
2. Khóa cùng hàng trong ô theo phiếu. MH buộc giao một hạt. Ghi nhận các thiết kế trùng số, không tự loại mã. Nền của ngân hàng hiện hữu 1991–1993, ngân hàng mới đủ ba báo cáo trước t−1. Cắt kết quả 1% và 99% một lần sau lấy giao nhằm hạn chế ngoại lệ. Đơn vị nóng lấy từ 1981–1994, thước chính 29°C.
3. Hồi quy hiệu ứng cố định để tách khác biệt bất biến giữa ngân hàng. Kỹ thuật khử chung và ghép khối giữ nguyên đại số khi đổi thời tiết. Kiểm bằng mô hình biến giả đầy đủ, chênh ≤ 1e−8. Theo ngoại lệ ghi trong P6, dùng trung bình z của đặc tả đi kèm để kiểm, báo trung vị hệ số +1°C và tỷ lệ cùng dấu để mô tả. Hai phía 5%, Holm cho đúng sáu ô.
4. Lặp trên 4 thiết kế nhiệt giả, mỗi thiết kế 200 bộ kết quả độc lập có nhiễu vùng và ngân hàng. Chấp nhận từng tỷ lệ bác bỏ thô từ 2,5 tới 7,5% ở mức danh nghĩa 5%. Lưu toàn bộ kết quả kể cả khi trượt, không thử lại hạt giống để chọn tỷ lệ. Kiểm riêng hai đầu V–J với hai mức bằng nhau 0 và 0,3 trên thang +1°C. Chỉ công bố p của chênh lệch nếu cả hai mức đạt và có cổng r16.
5. Gài tín hiệu, thay một trục, gài năm sai, ngắt rồi tiếp tục. Đối chiếu mã băm và giữ riêng mỗi cấu hình. Chỉ khi ghép tệp thật mới biết độ phủ, tính hạng, thời gian thực tế và mức phù hợp với r16. Xem PHUONG_PHAP.md để biết lý do của từng mức.

## Bổ sung theo Hữu Anh, trước khi chạy

Chạy hai thư mục giao và mh_rieng, mỗi thư mục một họ sáu phép kiểm, không gộp hay chọn theo kết quả. Bản giao theo phiếu, bản mh_rieng theo ngoại lệ của danh sách cũ. Hiệu chuẩn riêng hai họ trên cùng các bộ giả. Yêu cầu giao diện N30 bổ sung khi r18 thiếu.

## Chốt thêm ngày 24/12/2026, 15:22

Trưởng nhóm chọn **bản `giao` cho bài chính, `mh_rieng` cho phụ lục**. Chọn trước khi r14 chạy số thật và trước khi r16 mở kết quả ngân hàng. Lý do: câu hỏi là đổi cách tính thì kết quả đổi bao nhiêu, nên mọi cách tính phải chạy trên cùng những dòng số liệu. Cả hai bản vẫn được chạy và báo đủ.

r16 không đạt mốc báo nhầm (`dat` = false) thì r14 vẫn in p, kèm câu "p này chưa đủ tin cậy, không gọi là có ý nghĩa thống kê". r16 chọn độ dài khác 5 năm thì r14 dùng độ dài đó và không in p.


## Sửa ngày 24/12/2026, 16:25, thay câu cuối ở trên

r16 đo năm độ dài khối trên số giả, mọi độ dài đều đạt, và chọn 1 năm cho hồi quy chính. **r14 dùng khối 5 năm và in p.** Lý do: hiệu chuẩn của chính r14 trên số giả (800 bộ mỗi ô) cho thấy khối 1, 2, 3 năm báo nhầm quá thấp ở ô tỷ trọng (0,4%; 1,4%; 2,4%), ra ngoài mốc 2,5–7,5%; khối 5 năm đạt ở mọi ô (3,3–6,0%). Luật vẫn là "độ dài ngắn nhất đạt mốc". Lúc sửa, độ dài khối của r16 đã biết, nhưng chưa ai thấy kết quả ngân hàng nào của r16 hay r14. Lần chạy thật tự đo lại tỷ lệ này; ô nào ra ngoài mốc thì không in p của ô đó.
