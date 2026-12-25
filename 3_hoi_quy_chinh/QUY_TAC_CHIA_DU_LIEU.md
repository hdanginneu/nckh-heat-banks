# Quy tắc chia dữ liệu và chống rò rỉ (bản 2, 23/12/2026, 21:45)

> **Ghi thêm 24/12/2026:** ba điều dưới đây đã bị thay: phần nói về năm 2025 (nay không dùng số ngân hàng 2025 ở đâu), tổn thất cộng dồn 7 năm (nay 1–6 năm), rừng ngẫu nhiên (nay bỏ). Các phần khác còn hiệu lực.

Người dùng, 21:26: rò rỉ dữ liệu là việc quan trọng nhất; đã đổi khoảng năm thì mọi chỗ chia dữ liệu phải chia lại; rà từ đầu đến cuối và làm cho nhất quán.
Tệp này đi cùng THIET_KE_THONG_NHAT.md. Chỗ nào nói về chia, học, chấm, biến nền, hằng số mà lệch nhau thì theo tệp NÀY. Chưa có kết quả nào theo thiết kế này. Không gọi là "định trước": lập sau khi đã thấy số cũ của hai giai đoạn.

## Hai câu gốc
1. **Thước đo và hằng số thời tiết lấy từ trước năm 1995.** Từ 1995 trở đi chỉ để đo và chấm.
2. **Biến nền của mỗi dòng (ngân hàng × năm) đo trước năm gốc của chính ngân hàng đó.** Với ngân hàng có từ đầu mẫu, đó là 1991–1993.

Ngoại lệ, bài phải kê tên: rừng ngẫu nhiên phải học từ kết quả ngân hàng (R3); ngưỡng cắt đuôi tính một lần trên mẫu của từng phép, giữ nguyên qua mọi lần tráo; độ dài khối tráo xét nhiệt tới 2024 nhưng không nhìn kết quả ngân hàng.

## Trục thời gian
| Khoảng | Dùng làm gì |
|---|---|
| 1981–1994 | học và chọn thước đo tự học; mức nóng, mưa trung bình của hạt; đơn vị +1°C; kịch bản năm nóng |
| 1991–1993 | mọi biến nền của ngân hàng và địa bàn, kể cả diện tích ngô–đậu tương |
| 1994 | chỉ là năm gốc của thay đổi 1994→1995; không nằm trong biến nền nào |
| 1995–2024 | mẫu chính, 30 mùa hè, sáu khối: 95–99, 00–04, 05–09, 10–14, 15–19, 20–24 |
| 2002–2019 | RQ1 |
| 2025 | thay đổi tỷ trọng cho vay năm 2025 để dành, mở một lần sau cùng. Tổn thất năm 2025 VẪN dùng ở mốc cộng dồn 7 năm |

## R1. Hồi quy đo tác động (RQ1, RQ2, RQ3): không chia học/chấm, nhưng có năm chỗ có thể rò rỉ
1. **Biến nền** không chứa năm gốc của kết quả đầu tiên. Mẫu chính 1991–1993. Nửa sau 2010–2024: 2006–2008. Bản từ 2001: 1997–1999. RQ1 nếu cần biến nền: 1998–2000. Ngân hàng mới: ba năm đầu, vào mẫu từ năm thứ năm. Ngô–đậu tương dùng đúng những năm này (không phải 1990–1994).
   - **Nền cũ dần:** nền 1991–1993 là bản chính, vì đo sau thì có thể đã bị nóng làm đổi. Hai phép kèm theo: (a) in tương quan thứ hạng giữa tỷ trọng nông nghiệp nền và tỷ trọng ở từng năm t−2, để biết nền cũ tới đâu; (b) bản đối chứng dùng trung bình ba năm t−4 đến t−2, có đưa thêm chính biến đó vào hồi quy, ghi rõ nó có thể đã bị nóng các năm trước làm đổi. Hai bản lệch thì nói thẳng.
2. **Hằng số thời tiết** (mức trung bình của hạt, độ lệch chuẩn, kịch bản phân vị 90) tính trên 1981–1994, dùng chung cho mọi mẫu con. Bản trừ trung bình trong mẫu chạy làm đối chứng. **Mưa:** độ lệch so với trung bình 1981–1994 của hạt, đơn vị 100 mm, và bình phương của nó. Không chia cho độ lệch chuẩn, vì độ lệch chuẩn tính từ 14 năm quá nhiễu; bản chia làm đối chứng. Đơn vị đọc kết quả chung cho cả ba câu hỏi là +1°C (tính từ nhiệt ngày 1981–1994); kịch bản phân vị 90 chỉ in cạnh.
3. **Ai ở trong mẫu** quyết bằng thông tin của năm trước: cờ ngân hàng cộng đồng năm t−1, tiền gửi chi nhánh năm t−1. Điều kiện 1.000 acre (đo 1995–1998) không dùng ở mẫu chính, chờ nhóm chốt 24/12.
4. **Biến kiểm soát:** bản chính chỉ dùng biến nền nhân năm. Log tài sản, thanh khoản, dư nợ/tài sản ở t−1 chỉ chạy làm đối chứng: tổng dư nợ t−1 nằm ở cả hai vế, và chúng có thể đã bị nóng các năm trước làm đổi. Vốn dùng để chia nhóm ngân hàng cũng vậy: chính là vốn ở biến nền, vốn t−1 làm đối chứng. Khi dựng lại bài gốc thì theo đúng bài gốc và ghi rõ.
5. **Cắt đuôi** ngưỡng tính một lần trên mẫu của phép đó, giữ nguyên qua mọi lần tráo.

## R2. Phép tráo
- Khối tráo và khối chia của học máy là CÙNG sáu khối. Quy tắc chọn độ dài ra khác 5 thì đổi cả hai.
- Chọn độ dài khối chỉ dùng dữ liệu giả và nhiệt thật 1981–2024 (không có 2025). Thông số của dữ liệu giả (độ lớn sai số, mức giống nhau giữa các năm của ngân hàng) lấy từ trước 1995 hoặc quét một dải giá trị, không lấy từ kết quả trong mẫu. Làm TRƯỚC mọi bước mở kết quả ngân hàng, kể cả bước ra lại số cũ.
- Khoảng tin cậy dựng bằng cách đảo chính phép tráo khối, không dùng hệ số ± bội số độ lệch chuẩn.
- **Hai nửa mẫu:** không in p riêng cho từng nửa (3 khối = 6 cách xáo). In hai hệ số và mức chênh.
  - Mức chênh CHÍNH dùng CÙNG nền 1991–1993 trên cùng những ngân hàng có ở cả hai nửa, nên chỉ còn khác thời kỳ. Bản nửa sau dùng nền 2006–2008 in cạnh; khoảng cách giữa hai bản cho biết phần do nền cũ.
  - p của mức chênh: ước lượng một tác động chung, trừ nó khỏi kết quả, rồi tráo sáu khối (720 cách). Tráo thẳng chỉ kiểm "không nửa nào có tác động". Thử trên số giả ở hai trường hợp (hai nửa cùng bằng 0; cùng bằng nhau, khác 0); báo nhầm ra ngoài 2,5–7,5% thì chỉ in mức chênh.
- **Tổn thất cộng dồn 1 đến 7 năm:** cả đường chạy trên cùng 1995–2019 (25 mùa hè, 5 khối, 120 cách), để so các mốc trên cùng những mùa hè. Tổn thất cùng năm chạy thêm trên 1995–2024. Nếu độ dài khối đổi khác 5 thì đường này chạy trên 1996–2019 (24 mùa hè, chia hết cho 2, 3, 4, 6). Tỷ lệ báo nhầm của mẫu ngắn này đo riêng, không mượn của 30 năm. Bỏ bản 1995–2023.
- **RQ1, 18 mùa hè 2002–2019:** không chia hết cho 5. Chọn giữa khối 2 năm (9 khối) và 3 năm (6 khối, 720 cách) bằng số giả của RQ1, cùng tiêu chuẩn 2,5–7,5%. Khối 6 năm chỉ in tham khảo (3 khối, 6 cách).
- **Bản từ 2001** (24 mùa hè) không chia hết cho 5: in hệ số cạnh bản 30 năm, không in p tráo khối.

## R3. Rừng ngẫu nhiên (RQ2)
- **Để làm gì:** xem tác động của nóng có khác nhau giữa các nhóm ngân hàng không. KHÔNG gọi là dự báo. Vì vậy được học ở khối sau rồi chấm ở khối trước, miễn là phần chấm chưa lọt vào phần học.
- Khối chấm = một trong sáu khối. Bỏ khỏi phần học h năm ở mỗi bên khối chấm, với h là số năm cộng dồn của kết quả (cùng năm: 1).
- Ba cách chia, in cạnh nhau: **F1** theo ngân hàng (cách thường làm); **F2** theo khối năm; **F3** giữ lại cả khối năm lẫn ngân hàng (chặt nhất; kết luận về học máy đọc ở đây).
- Mọi bước xử lý làm TRONG phần học: cắt đuôi, chuẩn hoá, điền thiếu, chia nhóm. Hiệu ứng cố định ngân hàng và vùng × năm trừ RIÊNG ở phần học và phần chấm; trừ trên cả bảng rồi mới chia là rò rỉ.
- Năm biến đầu vào đo ở biến nền. Thông số cố định trước, nên không có tập kiểm định.
- **Bản F3 ít số liệu:** trước khi chạy thật, cài sẵn mức khác nhau tăng dần vào số giả và in mức nhỏ nhất F3 thấy được với xác suất 80%. F3 không thấy gì thì viết "chưa thấy; phép này chỉ thấy được mức từ X trở lên", không viết "các ngân hàng chịu như nhau".
- Mỗi lần tráo học lại từ đầu, giữ nguyên cách chia.

## R4. Thước đo nóng: 29°C luôn là thước chính (NGƯỜI DÙNG CHỐT 23/12, 21:39)
- **29°C là thước chính của bài trong mọi trường hợp.** Thước tự học từ mùa màng (r12) chỉ để kiểm độ bền, không bao giờ thay 29°C. Vì vậy không còn bước "chọn thước theo điểm chấm".
- **Lý do 29°C:** lấy từ nghiên cứu đã công bố, Schlenker & Roberts (2009): khoảng 29°C với ngô, 30°C với đậu tương. Hạn chế phải nói: bài đó dùng năng suất tới 2005 nên trùng năm với mẫu, nhưng không dùng số liệu ngân hàng. Người trong nhóm phải mở bản gốc trước khi trích.
- **r12, bốn bước:** (1) học, chỉnh mức phạt và chọn dạng thước chỉ trong 1981–1994, bảy khối 2 năm, bỏ năm sát hai bên, rồi khoá trọng số; (2) chấm một lần trên 1995–2024 bằng năng suất ngô, đậu tương, rồi bồi thường bảo hiểm, so với 29°C; điểm chỉ để báo; (3) chạy lại hồi quy ngân hàng với thước đã khoá, in cạnh bản 29°C, cùng mẫu, cùng cách tráo, đổi về cùng đơn vị +1°C; (4) hai bản khác nhau thì nói thẳng, không chọn bản đẹp.
- Điều kiện chọn hạt chỉ dùng số liệu của khoảng học. Xu hướng và hiệu ứng cố định tính riêng cho phần học và phần chấm. Đối chiếu bằng tiền bán nông sản theo cùng cách chia.
- **14 mùa hè không đủ thì sao:** thử trên số giả trước, tiêu chuẩn viết sẵn. Không đạt thì học trên 1951–1994 bằng nhiệt NOAA nClimGrid (học và chấm cùng một nguồn nhiệt); phải đếm trước xem năng suất từ 1951 có ở bao nhiêu hạt. Vẫn không đạt thì ghi "không đủ dữ liệu để kiểm lại ngưỡng". Cả ba trường hợp bài vẫn dùng 29°C.
- **Câu trả lời khi bị hỏi "14 mùa hè mà kết luận được ngưỡng à?":** "Chúng em không kết luận ngưỡng từ 14 mùa hè. Ngưỡng lấy từ nghiên cứu đã công bố. Phần học máy chỉ kiểm tra xem kết quả có đổi khi dùng một thước khác không."

## R5. Bản đồ lựa chọn (r14)
Mẫu 1995–2024, bỏ hai giai đoạn cũ: 6 ô (3 kết quả × trung bình/chênh lệch), 2×288 + 4×144 = 1.152 hồi quy. Chỉnh Holm cho 6 ô. Hằng số chuẩn hoá 1981–1994. Biến nền 1991–1993. Khối tráo theo R2.

## R6. AI bóc tách chín bài (r17)
Rò rỉ ở đây là người chấm hoặc máy biết trước kết quả bài. Che kết quả; hỏi máy khi KHÔNG đưa bài để dò việc nó nhớ sẵn; hai người chấm chưa đọc bản tóm tắt nào; khoá hai phiếu trước khi mở đầu ra của máy.

## R7. Rò rỉ do người: nhóm đã thấy số của 2007–2024 và 1995–2006
30 năm của mẫu chính vì thế không phải số liệu chưa ai nhìn. Bài nói thẳng, và:
- **Phạm vi để dành:** chỉ kết quả "thay đổi tỷ trọng cho vay năm 2025". Viết đúng như vậy, không viết "chưa ai đụng tới 2025", vì tổn thất cộng dồn 7 năm của mùa hè 2019 dùng số năm 2025. RQ3 chỉ cần số của chính năm đó nên lẽ ra dùng được cả 2025; dừng ở 2024 là để dành, KHÔNG phải "vì cần số liệu năm sau".
- **Kiểm trước:** mở từng script cũ có khoảng năm chạm 2025 (Claude Code tìm bằng từ khoá ra 12 tệp), xem có tệp nào từng chạy thay đổi tỷ trọng 2025 với nhiệt 2025. Có thì ghi thật và bỏ chữ "để dành".
- **Khoá khoảng dự kiến trước khi mở:** từ hồi quy 30 năm, tính cho mỗi mùa hè phần chênh còn lại giữa ngân hàng nhiều và ít nông nghiệp (độ dốc của phần dư theo tỷ trọng nông nghiệp). Khoảng dự kiến của 2025 = hệ số 30 năm × nóng 2025, cộng trừ theo mức nhỏ nhất và lớn nhất của 30 phần chênh đó. Nếu các năm thay thế được cho nhau thì một năm mới rơi vào khoảng này với xác suất 29/31, khoảng 94%.
- Mở một lần, chỉ báo 2025 rơi trong hay ngoài khoảng. Trong khoảng thì viết "không trái với 30 năm trước", không viết "xác nhận". Ngoài khoảng thì in nguyên và bàn.
- Thứ tự mở: chọn độ dài khối → dữ liệu giả đạt → khoá code → ra lại số cũ để kiểm code → kết quả chính → độ bền → khoá khoảng dự kiến → 2025.

## Máy phải tự kiểm (mọi gói)
In một bảng kiểm rò rỉ trước mọi kết quả, mỗi dòng ĐẠT/HỎNG, hỏng một dòng là dừng:
1. với từng ngân hàng, năm lớn nhất của biến nền nhỏ hơn năm gốc đầu tiên của chính nó;
2. năm lớn nhất dùng cho hằng số thời tiết và cho việc học, chọn thước tự học ≤ 1994; thước chính là 29°C;
3. phần học và phần chấm: F1 không chung ngân hàng; F2 không chung năm; F3 không chung cả hai; F2, F3 và thước tự học có khoảng trống đủ h năm;
4. đổi số ở phần chấm thì mọi tham số học không đổi;
5. bỏ hẳn cột kết quả ngân hàng thì bước chọn độ dài khối và học thước ra y hệt;
6. không dòng nào của thay đổi tỷ trọng 2025 trong bảng RQ3, và bước chọn khối không đọc nhiệt 2025;
7. cố ý gài từng loại rò rỉ trên số giả thì đúng dòng đó phải báo HỎNG.
