# Kế hoạch r16: vay nông nghiệp sau năm nóng, bảng 30 năm

> **Thứ tự hiệu lực (24/12/2026):** các mục ghi ngày 24/12 ở cuối `DAC_TA.md` đứng trên `QUY_TAC_CHIA_DU_LIEU.md`, rồi mới tới phần còn lại.

Viết ngày 23 và 24/12/2026, **sau khi** nhóm đã thấy kết quả của r9, r9b, r10 và r11 trên hai mẫu cũ (1995–2006 và 2007–2024). Quy tắc chọn năm, cách tính p và danh sách phép đều đặt sau những kết quả đó. 30 năm của mẫu này vì vậy không phải số liệu chưa ai nhìn. Chỉ **cách đọc** (mục 5) được ghi trước khi ai đó thấy số của r16 trên bảng 30 năm.

Tệp này viết cho người không lập trình. Công thức ở `PHUONG_PHAP.md`. Luật chia dữ liệu ở `QUY_TAC_CHIA_DU_LIEU.md` (bản 2); chỗ nào lệch thì theo tệp đó.

## 1. Đã biết gì

Trên cả hai mẫu cũ, sau năm nóng, tỷ trọng vay nông nghiệp trong tổng dư nợ giảm nhiều hơn ở ngân hàng phụ thuộc nông nghiệp nhiều hơn. Kết quả rõ ở 2007–2024 và yếu hơn ở 1995–2006. Hai mẫu cũ khác nguồn, khác cách đo biến nền, và không có lý do đủ chắc cho mốc 2006/2007. Vì vậy nay chạy lại trên **một** bảng 1995–2024, một nguồn, do gói r18 dựng.

**FarmShare** là tỷ trọng vay nông nghiệp của ngân hàng, trung bình ba báo cáo cuối năm đầu tiên kể từ 1991. **Mô hình chính (C)** hỏi: trong cùng vùng, cùng năm, khi nóng hơn mức thường của chính hạt đó, tỷ trọng vay nông nghiệp có giảm thêm ở ngân hàng có FarmShare cao hơn không, sau khi cho vùng ngô–đậu tương phản ứng riêng.

## 2. Mỗi lựa chọn và lý do

Các lựa chọn khi dựng bảng (năm đầu, năm cuối, nguồn, biến nền, loại ngân hàng, địa bàn) có bảng lý do trong `PLAN.md` của r18. Dưới đây là các lựa chọn của r16.

| Lựa chọn | Vì sao | Nếu làm khác | Kiểm ở đâu |
|---|---|---|---|
| Một hồi quy chung 30 năm | Mùa hè mới là thứ khan hiếm, không phải số ngân hàng. Mẫu dài thì có nhiều mùa hè hơn để so. | Tách hai mẫu thì phải bảo vệ một mốc chia | Phép 8: chia đúng giữa, và bỏ từng năm |
| Dừng ở 2024, không dùng số nào của năm 2025 | 1995–2024 là 30 mùa hè, chia trọn thành sáu khối 5 năm. Mùa hè 2025 còn cần mạng chi nhánh ngày 30/6/2024, tệp r18 đang dùng chỉ tới 2023. Người dùng chốt bỏ hẳn năm 2025 lúc 10:06 ngày 24/12/2026. | Thêm một năm thì 31 mùa hè không chia đều được thành khối | Bảng kiểm rò rỉ, dòng 6 và 6b |
| Thước nóng 29°C | Lấy từ nghiên cứu đã công bố (Schlenker và Roberts 2009: khoảng 29°C với ngô, 30°C với đậu tương) **[chưa kiểm: nhóm phải mở bản gốc]** | Tự chọn ngưỡng cho đẹp kết quả | Thước tự học của r12 chạy cạnh, không bao giờ thay 29°C |
| Nhiệt trừ trung bình **1981–1994** của chính hạt | Ngân hàng mở chi nhánh ở nơi nóng hơn thì không bị tính là gặp thời tiết nóng. Lấy trung bình trước mẫu để không số nào của mẫu lọt vào thước đo. | Trừ trung bình 1995–2024: hằng số dùng cả các năm đang xét | Bản đối chứng |
| Biến kiểm soát chỉ là biến nền nhân năm, và mưa | Tổng dư nợ năm t − 1 nằm ở cả hai vế. Tài sản, thanh khoản năm t − 1 có thể đã bị nóng các năm trước làm đổi. | Thêm ba biến năm t − 1 như r9 | Bản đối chứng |
| Mưa: độ lệch 100 mm so với trung bình 1981–1994, và bình phương | Đọc được, và không phải chia cho một độ lệch chuẩn tính từ 14 năm, vốn nhiễu | Chia cho độ lệch chuẩn | Bản đối chứng |
| Nền 1991–1993 | Đo trước năm gốc 1994 của thay đổi đầu tiên. Đo sau thì có thể đã bị nóng làm đổi. | Nền mới hơn thì sát hơn nhưng không còn sạch | Phép 2: nền t − 4 đến t − 2, và nền 1992–1994 |
| Mô hình có ngô–đậu tương là chính | Vùng ngô–đậu tương vừa nóng khác nơi khác, vừa có ngân hàng nông nghiệp. Không tách ra thì hệ số có thể chỉ nói về loại cây. | Mẫu rộng hơn, nhưng lẫn hai chuyện | Phép 1 in cạnh cột A, mẫu rộng |
| Số ngô–đậu tương: cần ít nhất nửa tiền gửi ở hạt có số USDA | Từ một nửa trở lên thì con số nói về phần lớn địa bàn | Mức thấp: nhiều dòng, kém chắc. Mức cao: ngược lại | Phép 1 chạy cả hai phía |
| Cách đo tỷ trọng ngô–đậu tương của r18 | r18 chỉ tính ở hạt biết gần đủ mọi cây, sai nhiều nhất 0,05 (lý do ở `PLAN.md` của r18, mục 4) | Chia đều phần nằm trong nhóm gộp; hoặc lấy đầu thấp, đầu cao | Bản đối chứng: ba cách đo khác, trên cùng dòng và trên mẫu riêng |
| Nợ xấu vay nông nghiệp chỉ là kết quả phụ | Bộ cột FDIC dùng để tính đổi ở 2000/2001, và số 0 chưa rõ là không có nợ xấu hay không phải khai | Coi như kết quả chính thì chỗ gãy đó có thể lẫn vào hệ số | Phép 9 in số dòng theo bộ cột, và bản chỉ gồm dòng có vay sản xuất nông nghiệp trên 5% dư nợ |
| Cắt đuôi 1% và 99%, mức tính một lần cho mỗi phép | Vài ngân hàng sáp nhập hoặc bán cả mảng vay có thể kéo cả hệ số. Tính một lần để mức cắt không đổi theo lần tráo. | Không cắt thì vài dòng quyết định kết quả | Phép 3 in cả bản không cắt; phép 6 không cắt |
| p tính bằng cách **xếp lại sáu khối 5 năm** | Mục 3 | Tráo từng năm báo nhầm nhiều hơn khi các năm liền nhau giống nhau | Bước chọn khối; bảng chính in p của đủ năm độ dài |
| Khoảng 90% dựng từ chính phép kiểm | Khoảng gồm mọi giá trị mà phép kiểm không bác ở mức 10%. Khoảng và p không bao giờ nói ngược nhau. | “Hệ số ± bội số độ lệch chuẩn” cho khoảng quá rộng khi có tác động | Tự kiểm đo độ phủ |
| Loại Connecticut | Bang này đổi hệ mã hạt, không quy đổi một–một được | Phải tự chia theo giả định | r18 loại một lần; cổng kiểm lại |

## 3. Vì sao là khối 5 năm

Muốn biết hệ số thật có lạ không, ta xếp lại thời tiết của các năm rồi xem hệ số giả lớn cỡ nào. Có hai cách làm sai:

- **Xếp từng năm riêng lẻ.** Vài năm nóng có thể đi liền, vài năm vay giảm cũng đi liền. Xếp từng năm phá mất điều đó, nên phép kiểm dễ báo “có” khi không có gì.
- **Xếp khối quá dài.** 30 năm chia thành khối 6 năm chỉ còn 120 cách xếp, khối 10 năm còn 6 cách. Quá ít cách thì p không thể nhỏ.

| Độ dài khối | Số cách xếp | Cách tính | p nhỏ nhất |
|---|---|---|---|
| 1 năm | 30! | 1.999 lượt lấy đều | 1/2.000 |
| 2 năm | 15! | 1.999 lượt lấy đều | 1/2.000 |
| 3 năm | 10! = 3.628.800 | 1.999 lượt lấy đều | 1/2.000 |
| **5 năm** | **720** | **đếm đủ** | **1/720** |
| 6 năm | 120 | đếm đủ | 1/120 |

**Nói thật về số 5.** Số 5 có trước, quy tắc viết sau. Ngày 23/12/2026 nhóm thử nhanh khối 1, 2, 3, 5 năm trên chuỗi giả đơn giản, thấy 5 năm giữ được tỷ lệ báo nhầm, chọn 5, rồi mới viết quy tắc “ngắn nhất trong 2,5–7,5%”. Khối 6 năm lúc đó chưa thử. Bước chọn khối của gói này kiểm lại lựa chọn đó trên bảng đúng cấu trúc, và có quyền bác nó.

**Quy tắc.** Lấy khối **ngắn nhất** mà phép kiểm báo nhầm từ 2,5% tới 7,5% (đúng ra 5%) ở mọi ô của lưới thử.

- Bảng giả dùng khung thật của lần chạy, đủ mọi ngân hàng: ngân hàng nào có mặt năm nào, chi nhánh ở đâu, FarmShare, ngô–đậu tương, mưa. Chỉ nhiệt và kết quả là giả, và không có tác động nào.
- Mức giống nhau giữa hai mùa hè liền nhau đo từ nhiệt thật 1981–2024. Mức giống nhau của kết quả thì không đo được nếu không nhìn số ngân hàng, nên thử cả 0; 0,3; 0,5; 0,7. Số 0,7 là mức giả định.
- Cú sốc riêng của ngân hàng nông nghiệp trong từng vùng cũng thử hai cỡ, nhỏ và lớn, vì cùng lý do.
- Bước này chạy **trước** khi code đọc bất cứ cột kết quả nào. Xoá hẳn các cột đó thì bước này vẫn ra cùng số; code tự kiểm điều này ở mỗi lần chạy.
- **Ra độ dài khác 5:** p chính và khoảng 90% dùng độ dài đó, và báo cáo nói rõ là khác 5. Đường tổn thất cộng dồn khi đó chạy trên 24 mùa hè 1996–2019, vì 25 chỉ chia hết cho 5.
- **Không độ dài nào đạt:** code vẫn chạy và vẫn in hệ số, p của cả năm độ dài. Nhưng báo cáo ghi ở tóm tắt và ngay dưới kết quả chính: “p này chưa đủ tin cậy, không gọi là có ý nghĩa thống kê”. Mọi câu đọc dựa vào p để khẳng định đổi thành “không kết luận”.
- Mốc 2,5–7,5% không nới trong cả hai trường hợp. Cạnh p luôn có tỷ lệ báo nhầm đo được, không chỉ chữ đạt hay trượt.
- Cách xử lý này do người dùng chốt lúc 02:42 ngày 24/12/2026, trước mọi lần chạy số thật. Bản trước đó là dừng hẳn.
- Mốc 2,5–7,5% theo Bradley (1978). **Mới xem qua trang dẫn lại, chưa mở bài gốc.** Nhóm phải mở bài gốc trước khi trích.

Bảng chính in p của cả năm độ dài. Kết luận ở mức 5% đổi theo độ dài thì báo cáo tự viết ra điều đó.

## 4. Các phép, theo thứ tự quan trọng

| Phép | Câu hỏi | Làm gì |
|---|---|---|
| 1 | Kết quả đổi vì điều gì? | Nhiệt thô → trừ trung bình hạt → chỉ dòng có số ngô–đậu tương → thêm ngô–đậu tương. Mỗi bước đổi một điều. |
| 6 | Có phải chỉ do phép chia không? | Đổi thước sang log của (vay nông nghiệp / vay khác). Mọi ngân hàng cùng giảm một tỷ lệ thì thước này không chênh, còn tỷ trọng vẫn chênh. |
| 7 | Có phải do cú sốc riêng của ngân hàng nông nghiệp ở một vùng không? | Trừ hết mọi cú sốc từng năm đánh riêng vào ngân hàng nông nghiệp của từng vùng. |
| 8 | Có bền theo thời gian không? | Hai nửa 1995–2009 và 2010–2024, cùng nền, cùng ngân hàng; bỏ lần lượt từng năm; bản từ 2001. |
| 9 | Sai số chuẩn thông thường báo nhầm bao nhiêu? | Gán thời tiết của năm khác rồi đếm số lần vẫn “có ý nghĩa”. Kèm tổn thất cộng dồn 1 tới 6 năm. |
| 4 | Còn thấy không khi so trong cùng bang, cùng năm? | Thay vùng × năm bằng bang × năm. |
| 3 | Một mức giảm đều tự tạo ra chênh lệch cỡ nào? | Lấy mức giảm chung từ hồi quy, dựng lại tỷ trọng, hồi quy lại. Ra một dải để so. |
| 5 | Phép kiểm chính báo nhầm bao nhiêu khi mọi ngân hàng cùng phản ứng? | Kết quả giả, không có chênh lệch theo FarmShare. |
| 2 | Đo FarmShare lúc khác thì hệ số đổi bao nhiêu? | Nền t − 4 đến t − 2; nền 1992–1994; nền cũ tới đâu. |
| Đối chứng | Từng lựa chọn ở mục 2 làm hệ số đổi bao nhiêu? | Mỗi bản đổi đúng một điều, cùng dòng. |

**Hai nửa mẫu.** Mỗi nửa chỉ có ba khối, tức 6 cách xếp, nên **không in p riêng**. Chỉ mức chênh giữa hai nửa có p: ước lượng một tác động chung, trừ nó khỏi kết quả, rồi xếp lại sáu khối. Không trừ trước thì phép tráo chỉ kiểm được “cả hai nửa đều bằng 0”.

**Tổn thất cộng dồn** chạy trên cùng 25 mùa hè 1995–2019 để so được các mốc với nhau. Mốc 6 năm của mùa hè 2019 cộng 2019–2024, nên không cần số của năm 2025. Bản từ 2001 có 24 mùa hè, không chia hết cho 5, nên chỉ in hệ số.

## 5. Cách đọc, ghi trước

**Phép 2, 4, 7 và các bản đối chứng.** So với **ước lượng gốc** là hệ số chính cùng cột của chính lần chạy này:

- “**Mất**”: con số dịch hẳn về gần 0. Nghĩa là khoảng 90% chứa 0, không chứa số gốc, và con số gần 0 hơn gần số gốc. p vượt 0,05 chưa phải là mất.
- “**Chưa đủ dữ liệu để nói**”: khoảng chứa cả 0 lẫn số gốc.
- “**Còn**”: khoảng không chứa 0 và chứa số gốc.
- Khoảng không chứa cả hai: ghi còn cùng dấu (nhỏ hơn hay lớn hơn) hay đã đổi dấu.
- Bảng luôn in con số dịch bao nhiêu.

**Phép 6.** Hệ số âm và p ≤ 0,05: “chênh lệch không chỉ do phép chia”. Khoảng chứa 0: “chưa loại được cách giải thích do phép chia”. Hệ số dương và khoảng không chứa 0: “log tỷ số ngược dấu”. Còn lại: “chưa kết luận”.

**Phép 3.** Hệ số thật trong dải: chỉ được nói về cơ cấu dư nợ. Âm hơn cả dải: ngân hàng nông nghiệp giảm theo tỷ lệ nhiều hơn. Phía trên dải: giảm theo tỷ lệ ít hơn. Khoảng 90% còn chạm dải: thêm “chưa chắc”.

**Phép 8.** p của mức chênh ≤ 0,05: “hai nửa khác nhau”. Lớn hơn: “chưa thấy hai nửa khác nhau”. Phép kiểm này báo nhầm ra ngoài 2,5–7,5% trên số giả thì chỉ đọc mức chênh.

**Phép 5, 9** không có ngưỡng đạt hay trượt. In thẳng tỷ lệ.

**Khi không độ dài khối nào đạt mốc báo nhầm.** Phép kiểm chưa đủ tin cậy để khẳng định điều gì. Các câu “mất”, “còn”, “không chỉ do phép chia”, “vượt dải”, “hai nửa khác nhau” đều đổi thành “không kết luận”, kèm vị trí của khoảng. Ba câu thận trọng giữ nguyên: “chưa đủ dữ liệu để nói”, “chưa loại được cách giải thích do phép chia”, “chưa thấy hai nửa khác nhau”.

**Luôn báo A cạnh C.** Từng p in riêng, không gộp thành một nhãn.

Hai điều không được viết từ các phép này:

- Không phép nào cho biết đó là do nông dân bớt vay hay do ngân hàng bớt cho vay.
- “Không rõ” không có nghĩa là “không có tác động”.

## 6. Chống rò rỉ

Thước đo và hằng số thời tiết lấy từ trước 1995. Biến nền của mỗi ngân hàng kết thúc trước năm gốc đầu tiên của chính nó. Hai ngoại lệ có tên: mức cắt đuôi tính trên mẫu; độ dài khối xét nhiệt tới 2024 nhưng không nhìn kết quả ngân hàng.

Trước mọi kết quả, code in **bảng kiểm rò rỉ** bảy dòng, thêm dòng 6b cho năm 2025. Hai dòng về phần học và phần chấm ghi “không áp dụng”, vì r16 không có bước học máy nào. Dòng 7 cố ý gài từng loại rò rỉ vào một bản sao để chắc rằng bảng kiểm bắt được. Hỏng một dòng là dừng.

**Thứ tự mở:** chọn độ dài khối → bảng kiểm rò rỉ → cổng → kết quả chính → các phép.

**Năm 2025.** Không phép nào dùng số liệu ngân hàng, nhiệt hay mưa của năm 2025. Code xoá phần đó ngay khi nạp tệp của r18, và dòng 6b kiểm lại. Nhóm đã từng dùng dư nợ tới cuối 2025 ở các bản cũ, nên không viết “chưa ai thấy số 2025”.

## 7. Khi nào code tự dừng

- Bảng kiểm rò rỉ hỏng một dòng.
- Bảng của r18 sai một luật: trùng khoá, thiếu năm, còn Connecticut, số không khớp.
- Mô hình lệch code khoá của r9 trên cùng dòng, cùng biến.
- Hai cột phải cùng dòng mà khoá ngân hàng–năm khác nhau; log tỷ số không bằng hiệu của hai hồi quy log.
- Code hoặc tệp đầu vào đổi giữa chừng.

Bước chọn độ dài khối **không** làm code dừng; nó đổi p chính hoặc đổi cách viết báo cáo (mục 3).

## 8. Để nhóm quyết

- Có nhận danh sách này không, và phép nào vào bảng chính của bài.
- **Bước chọn khối có thể ra “không độ dài nào đạt” ở lần chạy thật.** Quy tắc chặt hơn lần thử nhanh ngày 23/12. Khi đó bài viết thế nào về p là việc của nhóm; báo cáo chỉ in số và câu bắt buộc.
- **r12 và r14 đọc `chon_khoi.json` nhưng chưa đọc khoá `dat`.** Hai gói đó phải thêm phần này trước khi in p.
- Điều kiện 1.000 acre: mẫu chính không dùng; nhóm chốt ngày 24/12.
- Khoá kế hoạch: `PLAN.sha256` **chưa được tạo**. Báo cáo ghi rõ nếu chạy khi chưa khoá.
