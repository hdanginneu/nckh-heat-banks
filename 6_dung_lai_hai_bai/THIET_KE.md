# Dựng lại sát hai bài về nóng và nợ xấu ngân hàng: đặc tả để viết code

Tệp này tự đứng một mình. Người viết code là Claude Code trên Mac. Danh sách tệp phải tải nằm ở `DU_LIEU_CAN_TAI.md` cùng thư mục.

**Trạng thái:** lập 22/12/2026, SAU khi nhóm đã thấy kết quả r9, r10, r11. Không được gọi là "định trước" hay "pre-specified".

**Hai bài**
- **VW:** Vollmar & Wening 2024, *Finance Research Letters* 69:106205. Đọc trên trang ScienceDirect: phương pháp, Bảng 1–5, kết luận. Đọc qua công cụ trích, nên người dùng phải mở lại Bảng 3 và 4 để đối chiếu số trước khi trích vào bài.
- **JIO:** Jaromczyk, Ifft & Ortiz-Bobea, bản 24/7/2026 cho hội nghị AAEA. Đọc thẳng từ PDF 55 trang: phần dữ liệu, phương pháp, kết quả, mọi bảng và phụ lục. Số trang dưới đây là số in ở chân trang.

**Nhãn:** [bài] = bài viết rõ. [suy luận] = mình rút ra từ số của bài. [không nêu] = bài không nói. [chưa kiểm] = theo trí nhớ, phải mở từ điển dữ liệu xác nhận.

**Quy tắc làm việc**
1. Claude Code viết code và thử trên dữ liệu giả, rồi DỪNG. Người dùng tự tải và tự chạy dữ liệu thật.
2. Không sửa r9, r9b, r10, r11. Chép `fa_core.py` từ `~/Downloads/r9_bao_dong_gia/code` sang thư mục mới `~/Downloads/r15_dung_lai_sat`.
3. Không tải lên, không đẩy GitHub.
4. **Khi bài không nêu một chi tiết, chọn cách hiểu bằng số quan sát và bảng thống kê mô tả. Không bao giờ chọn bằng hệ số của nóng.** Đây là quy tắc quan trọng nhất của tệp này.

---

## 1. Ba điều phát hiện khi đọc kỹ, đổi cách hiểu hai bài

**1.1 Con số chính của JIO gần như không đến từ nóng cực đoan.** [suy luận]
JIO dùng hai biến: GDD (hơi ấm từ 10 đến 30°C) và EDD (phần vượt 30°C). Tác động "+1°C" = hệ số GDD × mức tăng GDD + hệ số EDD × mức tăng EDD. Bài không in hai mức tăng. Giải ngược từ 9 cột của Bảng 2, 5, 8 ra: +1°C làm GDD tăng khoảng 200 và EDD tăng khoảng 27, khớp mọi cột trong 0,12 bp.

| Cột | +1°C của bài (bp) | Phần từ GDD | Phần từ EDD |
|---|---|---|---|
| Bảng 2 cột 5, 1990–2019 | +6,71 | +7,0 | −0,3 |
| Bảng 8 cột 2, 1990–2004 | +15,61 | +15,2 | +0,4 |
| Bảng 8 cột 3, 2005–2019 | −5,07 | −5,4 | +0,4 |
| Bảng 5 cột 5, ngân hàng một hạt | +7,11 | +3,6 | +3,5 |

Vậy cú đổi dấu 1990–2004 / 2005–2019 nằm ở **năm ấm hơn nói chung**, không nằm ở nắng nóng gay gắt. Mọi hồi quy kiểu JIO phải báo riêng hai phần này.

**1.2 "Mùa vụ" trong đặc tả chính của JIO gần như cả năm.** Bài chỉ viết "defined growing season" (tr. 14–15), không nêu tháng. Hai dấu hiệu độc lập [suy luận]:
- GDD lớn nhất là 5.937 (Bảng 1, tr. 38). Một ngày góp tối đa 20, nên cần ít nhất 297 ngày.
- Mức tăng GDD khoảng 200 nghĩa là khoảng 200 ngày có nhiệt trong 10–30°C, nhiều hơn 183 ngày của tháng 4–9.
Thêm nữa mưa trung bình 975 mm và Tmax trung bình 18,6°C đều là cỡ số cả năm. Bắt đầu với tháng 1–12.

**1.3 Ở VW, ngày nóng bất thường không làm nợ xấu tăng khi đã trừ yếu tố chung từng năm.** [bài, Bảng 5] Ngày nóng bất thường: +0,0008 (chỉ hiệu ứng ngân hàng), rồi −0,0006, không rõ, khi thêm hiệu ứng năm. Ngày nóng bình thường của vùng: +0,0019 và +0,0024, đều rõ. Kết quả của họ vì thế dựa vào ngày nóng quen thuộc, không phải cú sốc.

---

## 2. Bài VW

### 2.1 Cách làm gốc

| Mục | Chi tiết | Nguồn |
|---|---|---|
| Phương trình | NPL(b,t) = β·Nóng(c, t−1) + γ·X + μ_b + δ_t + ε | [bài] pt 4.1 |
| Mẫu | Ngân hàng cộng đồng theo định nghĩa FDIC, 2002–2021 | [bài] mục dữ liệu |
| Biến kết quả | 100 × tài sản không sinh lời năm t / tổng dư nợ năm t−1 | [bài] Bảng 2 |
| Nóng | Số ngày Tmax > 30°C trong năm t−1, PRISM, theo hạt | [bài] Bảng 2 |
| Gán | Hạt đặt trụ sở | [bài] pt 4.1 |
| Hiệu ứng cố định | Cột 1: ngân hàng. Cột 2: ngân hàng + năm | [bài] Bảng 4 |
| Sai số | Cụm theo ngân hàng | [bài] ghi chú Bảng 4 |
| Cắt đuôi | 1% và 99%, mọi biến trừ nhiệt và vĩ mô | [bài] ghi chú Bảng 3 |

**Biến kiểm soát** [bài, Bảng 2], đơn vị %:
- ROA(t) = lãi sau thuế / tài sản bình quân
- An toàn vốn(t) = vốn cấp 1 / tài sản có rủi ro
- NPL(t−1), cùng công thức với biến kết quả, lùi một năm
- Tỷ lệ cho vay(t−1) = dư nợ t−1 / tài sản t−2
- Tăng trưởng dư nợ(t) = (dư nợ t − dư nợ t−1) / dư nợ t−1
- Dự phòng(t−1) = quỹ dự phòng t−1 / dư nợ t−2
- Thay đổi GDP hạt(t), thất nghiệp hạt(t), lạm phát(t). Lạm phát chỉ ở cột 1, vì hiệu ứng năm nuốt nó.

Vì có t−2, dữ liệu ngân hàng phải bắt đầu từ **2000**.

### 2.2 Chỗ bài không nêu, và các cách hiểu

| Chỗ | Cách hiểu, thử theo thứ tự | Phân xử bằng |
|---|---|---|
| "Non-performing assets" | (a) quá hạn ≥ 90 ngày + ngừng tính lãi; (b) thêm bất động sản siết nợ; (c) thêm quá hạn 30–89 ngày | trung bình 1,4682, độ lệch chuẩn 1,9239, trung vị 0,8028 |
| Quý nào | quý 4; trung bình bốn quý | như trên |
| Cờ ngân hàng cộng đồng | cờ `CB` quý 4 của năm t | số dòng bị loại 13.178 / 949 ngân hàng |
| Trụ sở khi chuyển hạt | hạt của năm t; hạt của năm t−1 | số quan sát; thường không đổi mấy |
| Gộp lưới nhiệt lên hạt | trung bình theo diện tích | trung bình 62,56 ngày, độ lệch chuẩn 45,07 |
| Lạm phát | CPI lõi (bỏ lương thực, năng lượng); CPI chung | độ lệch chuẩn 0,48. Mình tính thử bằng số CPI nhớ lại: lõi khoảng 0,47, chung khoảng 1,15, nên nghiêng về **lõi** [suy luận]. Không ảnh hưởng cột 2 |
| GDP hạt | GDP thực, mọi ngành | trung bình 1,786, độ lệch chuẩn 7,318 |
| Cắt đuôi trước hay sau khi lọc mẫu | sau; trước | độ lệch chuẩn các biến ngân hàng |
| Ngân hàng không báo tài sản có rủi ro từ 2020 (chọn chuẩn vốn đơn giản) | để thiếu; dùng tỷ lệ FDIC tính sẵn | số dòng của 2020–2021. Ghi riêng, vì thiếu nhiều ở đây thì tổng 2.753 dòng loại sẽ vỡ |

### 2.3 Con số phải tái tạo

**Mẫu (Bảng 1):** 143.126 dòng / 10.326 ngân hàng → trừ 13.178 / 949 không phải cộng đồng → trừ 2.753 / 118 thiếu dữ liệu → **127.195 / 9.259**.

**Hồi quy (Bảng 4), n = 127.195:**

| Biến | Cột 1 | Cột 2 |
|---|---|---|
| **Ngày nóng (t−1)** | **0,0014 (0,0002)** | **0,0007 (0,0004)** |
| ROA | −0,5615 (0,0115) | −0,4961 (0,0121) |
| An toàn vốn | −0,0027 (0,0010) | −0,0084 (0,0011) |
| NPL (t−1) | 0,4194 (0,0057) | 0,4168 (0,0060) |
| Tỷ lệ cho vay (t−1) | 0,0002 (0,0004) | −0,0017 (0,0005) |
| Tăng trưởng dư nợ | −0,0006 (0,0004) | −0,0004 (0,0005) |
| Dự phòng (t−1) | 0,1545 (0,0131) | 0,2022 (0,0138) |
| Thay đổi GDP | −0,0038 (0,0005) | −0,0029 (0,0005) |
| Thất nghiệp | 0,1245 (0,0032) | 0,1044 (0,0050) |
| Lạm phát | 0,0263 (0,0076) | – |

**Thống kê mô tả thêm (Bảng 3), trung bình (độ lệch chuẩn):** ROA 0,8142 (0,9567); an toàn vốn 16,5052 (9,3197); tỷ lệ cho vay 69,5599 (21,1500); tăng trưởng 7,3524 (17,3735); dự phòng 1,4365 (0,7541); thất nghiệp 5,8857 (2,3889); lạm phát 1,9910 (0,4799).

R² trong bài (0,4161 và 0,3328) nhiều khả năng tính theo kiểu "trong nhóm", đã bỏ phần hiệu ứng cố định. Chỉ dùng tham khảo.

### 2.4 Khác gì bản "kiểu VW" nhóm đã chạy
Bản J05/r9 (thiết kế A) ra +0,0020 mỗi ngày, n = 97.525. Nó khác bài gốc ở bốn chỗ: năm 2007–2024, không có ngân hàng tiết kiệm trước 2012, chỉ kiểm soát hiệu ứng cố định, và biến kết quả của nhóm. Nên nó chưa phải bản dựng sát.

---

## 3. Bài JIO

### 3.1 Cách làm gốc

| Mục | Chi tiết | Nguồn |
|---|---|---|
| Phương trình | d(i,t) = Σ_ℓ [nóng(t−ℓ)β_ℓ + mưa(t−ℓ)θ_ℓ] + α_i + đường cong thời gian 4 thành phần + ε | [bài] mục 5.1, tr. 19 |
| Mẫu | Ngân hàng thương mại có chi nhánh ở 48 bang, có vay nông nghiệp, 1990–2019 | [bài] tr. 11–13 |
| Lọc | đủ bốn quý; có báo quá hạn và ngừng tính lãi của vay nông nghiệp; vay nông nghiệp nước ngoài dưới một ngưỡng | [bài] tr. 12–13 |
| Biến kết quả | trung bình bốn quý của (quá hạn ≥ 90 ngày + ngừng tính lãi) / trung bình bốn quý của dư nợ, **chỉ vay nông nghiệp không bảo đảm bằng đất**, đơn vị bp | [bài] tr. 13 |
| Cắt đuôi | 0,5% và 99,5%, cắt trên tỷ lệ năm | [bài] tr. 13 |
| Nhiệt | PRISM 4 km, Tmin và Tmax ngày, nội suy hai nửa sóng sin mỗi 15 phút, đếm thời gian theo từng bậc 1°C | [bài] tr. 14–15 |
| GDD, EDD | GDD: 10–30°C. EDD: 30–60°C | [bài] tr. 15 |
| Mặt nạ đất | chỉ ô lưới là đất trồng trọt, đồng cỏ (NLCD 2016) | [bài] tr. 14 |
| Mưa | tổng mm trong mùa vụ, bậc một và bậc hai | [bài] tr. 14, 19 |
| Chi nhánh | Summary of Deposits, ba loại: đủ dịch vụ kiên cố, đủ dịch vụ trong cửa hàng, văn phòng cho vay (mã 11, 12, 24) | [bài] tr. 13–14; mã theo danh mục FDIC |
| Trọng số | p = tỷ lệ số chi nhánh ở hạt; g = tỷ phần GDP nông–lâm–ngư của hạt, cố định ở trung bình 2001–2019 | [bài] tr. 17–18 |
| Thời gian | đường cong spline bậc ba tự nhiên, 4 hàm cơ sở. **Cố ý không có hiệu ứng năm** | [bài] tr. 19–20 |
| Sai số | cụm hai chiều: ngân hàng và năm | [bài] tr. 20 |
| +1°C | dịch phân bố nhiệt lên 1°C, tính lại GDD và EDD, nhân hệ số; sai số theo delta | [bài] mục 5.2, tr. 20–21 |

### 3.2 Chỗ bài không nêu, và các cách hiểu

| Chỗ | Cách hiểu, thử theo thứ tự | Phân xử bằng |
|---|---|---|
| Tháng của mùa vụ | 1–12; 3–11 (tháng 4–9 đã bị loại, xem 1.2) | GDD trung bình 2.457,77 (850,15), lớn nhất 5.937,04; mưa 975,19 (354,55) |
| Ghép p với g | (a) p×g rồi chia cho tổng để cộng lại bằng 1; (b) p×g không chia; (c) trung bình của p và g | GDD trung bình. Cách (b) làm GDD tụt hẳn nên dễ loại |
| Trọng số của năm trễ | (a) trọng số của chính năm t−ℓ; (b) trọng số năm t | số quan sát: 167.141 → 164.632 → 162.154, mất khoảng 2.500 mỗi năm trễ. Hợp với (a), vì (b) không làm mất dòng nào [suy luận] |
| Ngưỡng vay nước ngoài | dưới 20% (lời văn, tr. 13); dưới 0,1 (ghi chú Bảng 1, tr. 38). **Bài tự mâu thuẫn** | số quan sát; gần như không đổi |
| Phần nhiệt trên 30°C góp gì vào GDD | (a) góp đủ 20 mỗi ngày; (b) góp 0, đúng theo công thức in ở tr. 15 | (a). Với (b), +1°C không thể làm GDD tăng 200 [suy luận] |
| Nút của đường cong | phân vị đều của biến năm trong mẫu (mặc định của R `ns(year, df = 4)`); chia đều theo năm | không phân xử được bằng số mô tả. **Báo cả hai** |
| Đường cong khi chia giai đoạn | 4 hàm, đặt nút lại trong từng giai đoạn; giữ nút của 1990–2019 | **Báo cả hai** |
| Báo 0 hay không báo | giữ dòng có 0; chỉ giữ dòng không trống | số quan sát và trung bình 0,75 điểm % |
| Ngân hàng chỉ có một dòng | bỏ khỏi hồi quy | Bảng 8: 99.994 + 61.853 = 161.847, thiếu 307 so với 162.154, hợp với việc bỏ dòng lẻ khi chia mẫu [suy luận] |

**Cảnh báo:** ngân hàng nhỏ, ít vay nông nghiệp có thể không phải báo quá hạn của loại vay này [chưa kiểm: ngưỡng cụ thể]. Tệp FDIC có thể ghi 0 thay cho "không phải báo". Đếm riêng số dòng nợ xấu bằng 0 theo năm và theo cỡ ngân hàng, đưa vào báo cáo.

### 3.3 Con số phải tái tạo

**Mô tả (Bảng 1, tr. 38):** nợ xấu 0,75 điểm % (2,51), lớn nhất 28,59, phân vị 75 là 0,24; dư nợ trung bình 25.110,87 nghìn USD, trung vị 7.166,02; GDD 2.457,77 (850,15); EDD 70,97 (75,71), lớn nhất 750,37; mưa 975,19 (354,55).

**Tác động +1°C (bp):**

| Hồi quy | Kết quả gốc | n | Nguồn |
|---|---|---|---|
| Năm t | −0,37 (2,03) | 167.141 | Bảng 2 cột 1 |
| t−1 | 3,04 (2,61) | 164.632 | Bảng 2 cột 2 |
| t−2 | 3,96 (2,68) | 162.154 | Bảng 2 cột 3 |
| **t−1 và t−2** | **6,71 (3,17)** | 162.154 | Bảng 2 cột 5 |
| t, t−1, t−2 | 7,03 (3,67) | 162.154 | Bảng 2 cột 6 |
| **Ngân hàng một hạt, t−1 và t−2** | **7,11 (2,92)** | 64.404 | Bảng 5 cột 5 |
| **1990–2004** | **15,61 (3,56)** | 99.994 | Bảng 8 cột 2 |
| **2005–2019** | **−5,07 (1,83)** | 61.853 | Bảng 8 cột 3 |

**Hệ số của đặc tả chính, Bảng 2 cột 5:** EDD(t−1) −0,014 (0,065); GDD(t−1) 0,017 (0,013); EDD(t−2) 0,001 (0,052); GDD(t−2) 0,018 (0,010).
**Bảng 8 cột 2:** −0,018; 0,037; 0,034; 0,039. **Cột 3:** 0,002; −0,020; 0,012; −0,007. Cùng thứ tự biến.

**Dựng bản một hạt trước.** Với ngân hàng trung bình đúng một hạt suốt mẫu, mọi cách ghép trọng số cho cùng một kết quả và không cần GDP. Sai ở đây tức là sai ở nợ xấu hoặc ở nhiệt, không phải ở trọng số.

### 3.4 Hai nguồn nhiệt, làm nguồn nhẹ trước
- **Bản nhanh:** NOAA nClimGrid-Daily, trung bình hạt theo ngày. Nội suy sin trên nhiệt của cả hạt. Không có mặt nạ đất. Vì gần hết con số JIO đi qua GDD (mục 1.1), bản này nhiều khả năng đủ gần [suy luận]. EDD sẽ thấp hơn thật.
- **Bản sát:** tệp ngày theo ô lưới của Schlenker, dựng từ PRISM, có Tmin, Tmax, mưa. Tính theo ô rồi mới gộp lên hạt. Chỉ làm khi bản nhanh không qua mức B ở mục 4.
Bản sát vẫn khác bài ở một điểm: tệp Schlenker giữ cố định bộ trạm đo, còn bài dùng PRISM thẳng.

---

## 4. Thế nào là dựng đúng

Các ngưỡng này do mình đặt, không lấy từ bài nào. Lý do: cùng nguồn dữ liệu thì chênh lệch không phải nhiễu lấy mẫu, nên phải nhỏ hơn nhiều so với một sai số chuẩn.

| Mức | Điều kiện, xét theo thứ tự | Được viết |
|---|---|---|
| A. Mẫu | n lệch ≤ 2%; trung bình biến kết quả và nóng lệch ≤ 3%; độ lệch chuẩn lệch ≤ 5% | "mẫu khớp" |
| B. Sát | qua A, hệ số nóng lệch ≤ 0,5 sai số chuẩn gốc, sai số chuẩn lệch ≤ 20% | "dựng lại được" |
| C. Gần | qua A, cùng dấu, lệch ≤ 1 sai số chuẩn gốc | "dựng lại gần đúng" |
| D | còn lại | "chưa dựng lại được", kèm chỗ lệch đầu tiên |

- **VW, mức B cụ thể:** cột 1 trong 0,0013–0,0015; cột 2 trong 0,0005–0,0009; thêm NPL(t−1) trong ±0,02 và ROA trong ±0,03 quanh số gốc. Hệ số nóng chỉ in 4 chữ số thập phân, nên một mình nó là phép kiểm yếu; các biến kiểm soát giúp bắt lỗi.
- **JIO, mức B cụ thể:** cột 5 trong 5,1–8,3; một hạt trong 5,7–8,6; 1990–2004 trong 13,8–17,4; 2005–2019 trong −6,0 đến −4,2. Hai giai đoạn phải trái dấu.
- Không qua mẫu (mức A) thì **không** nhìn hệ số nóng. Code in bảng mẫu trước, rồi mới mở phần hồi quy.
- Mỗi cách hiểu đã thử phải được ghi vào `CACH_HIEU.csv`, cả cách bị loại. Tối đa 12 bản mỗi bài.
- Nhiều bản cùng qua mức A thì báo hết, lấy bản đứng đầu danh sách ở mục 2.2 và 3.2 làm bản chính.
- **Mức D không có nghĩa bài gốc sai.** Có thể chỉ là mình chưa biết một chi tiết. Khi đó bước đúng là hỏi tác giả.

---

## 5. Sau khi dựng được (mức B hoặc C)

### 5.1 Tráo năm thời tiết
Giữ nguyên ngân hàng, thay thời tiết của năm t bằng thời tiết của năm khác, **cả bản đồ một năm đi cùng nhau**.
- **VW:** nóng của năm t lấy từ π(t−1), với t−1 thuộc 2001–2020. Các biến kiểm soát giữ nguyên.
- **JIO:** GDD, EDD, mưa, mưa bình phương đi cùng một π. Trễ ℓ lấy bản đồ π(t)−ℓ. Trọng số chi nhánh giữ của năm thật.
- Hoán vị không có năm nào đứng yên. R = 1.000. Hạt giống mới: 20261222. Dùng `pis()` trong `fa_core.py`.
- **Bảng 8 của JIO:** tráo riêng trong từng giai đoạn. Thống kê chính là **hiệu** của hai giai đoạn (gốc: 15,61 − (−5,07) = 20,68 bp).
- Báo cho mỗi hồi quy: hệ số, p tráo hai phía, và tỷ lệ lần tráo mà sai số gốc của bài gọi là "có ý nghĩa 5%". Đúng ra tỷ lệ này phải khoảng 5%.
- JIO đã tự tráo cho cú sốc **một năm** (Hình 2). Họ chưa trình bày phép này cho bản hai năm hay cho hai giai đoạn. Đó là phần mới của mình.

### 5.2 Đoạn năm liền
Phép tráo phá mất quán tính nhiều năm và xu hướng ấm lên, nên có thể báo nhầm: r9 đo được tới 11% ở kiểu JIO trên 2007–2024. Vì vậy chạy thêm đoạn năm liền, xuôi và ngược, bằng `windows()`.
- **VW:** nhiệt nhóm có 1981–2025, 20 năm, ra 51 đoạn giả. p nhỏ nhất khoảng 0,02.
- **JIO:** cần 32 năm nhiệt (1988–2019). Có 1981–2023 thì chỉ được 23 đoạn, p nhỏ nhất khoảng 0,04, yếu. Có 1951–2023 thì được 83 đoạn. Vì thế nên tải nClimGrid từ 1951.
- Các đoạn chồng lên nhau nên không độc lập. Ghi rõ điều này trong báo cáo.

### 5.3 Đổi từng lựa chọn từ bài này sang bài kia
Làm trên **2002–2019**, những năm cả hai bài cùng có. Chọn vậy vì GDP hạt chỉ có từ 2001 nên không thể đưa kiểm soát của VW về trước 2002. Đây cũng là đoạn hai bài thật sự ngược nhau: VW ra dương, JIO 2005–2019 ra âm.

| Lựa chọn | Đầu VW (cột 2) | Đầu JIO (Bảng 2 cột 5) |
|---|---|---|
| Khoản vay | nợ xấu toàn ngân hàng / dư nợ t−1 | nợ xấu vay nông nghiệp / dư nợ trung bình năm |
| Ngân hàng | cộng đồng, kể cả ngân hàng tiết kiệm | thương mại, có vay nông nghiệp |
| Đo nóng | số ngày trên 30°C | GDD và EDD cả năm |
| Gán | hạt trụ sở | mạng chi nhánh, trọng số p×g |
| Thời điểm | t−1 | t−1 cộng t−2 |
| Thời gian chung | hiệu ứng năm | đường cong spline |
| Kiểm soát | tám biến của VW ở cột 2 | mưa bậc một và hai |

- 2⁷ = 128 hồi quy. Lấy trung bình phần đóng góp của mỗi lựa chọn qua mọi thứ tự đổi (Shapley). Tổng phải bằng đúng chênh lệch hai đầu.
- **Cùng thước đo:** đọc mọi hồi quy bằng tác động của +1°C. Với số ngày nóng: +1°C thêm (số ngày Tmax > 29) − (số ngày Tmax > 30), lấy trung bình mẫu. Biến kết quả đọc bằng bp và bằng % của trung bình biến đó.
- Tổ hợp "nợ xấu nông nghiệp × ngân hàng cộng đồng" chỉ giữ ngân hàng có vay nông nghiệp. Báo n của mọi tổ hợp.
- Tráo năm cho cả 128 hồi quy bằng cùng một π. Chạy thêm 64 hồi quy với đầu VW không có hiệu ứng năm (cột 1 của họ).
- **Phần do khác năm** tính riêng, không vào Shapley: đặc tả JIO trên 1990–2001 so với 2002–2019; đặc tả VW trên 2002–2021 so với 2002–2019.

**Cách đọc, khoá trước khi chạy bước này:**

| Thấy gì | Được viết |
|---|---|
| Hiệu hai đầu vượt khoảng 95% khi tráo, và một lựa chọn chiếm ≥ 50% hiệu đó, vượt phân vị 95 của chính nó khi tráo | "Hai bài khác nhau chủ yếu vì X" |
| Hiệu vượt, không lựa chọn nào chiếm ≥ 50% | "Khác nhau vì nhiều lựa chọn cộng lại" |
| Hiệu không vượt | "Trên cùng những năm, hai bài không khác nhau quá mức do may rủi" |
| Hệ số gốc của một bài không qua phép tráo (p > 0,10) | "Kết quả của bài đó không phân biệt được với thời tiết ngẫu nhiên trên chính dữ liệu của họ" |

Không đổi ngưỡng sau khi thấy số. "Không phân biệt được" không có nghĩa là không có tác động.

---

## 6. Thử trên dữ liệu giả, có đáp án cài sẵn

Dựng 3.000 ngân hàng, 600 hạt, 1988–2021, nhiệt có quán tính và xu hướng ấm lên. Chạy đủ đường ống từ tệp thô giả (cùng tên cột với tệp thật) đến báo cáo.

| Cài gì | Phải ra |
|---|---|
| Tính GDD, EDD với Tmin = Tmax = 25°C cả năm | GDD = 15 × số ngày; EDD = 0 (chấp nhận lệch tới 1 mỗi ngày do cách đếm theo bậc, phải ghi rõ) |
| Tính với Tmin = Tmax = 35°C | GDD = 20 × số ngày; EDD = 5 × số ngày (cùng mức lệch) |
| Ngân hàng một hạt | mọi cách ghép trọng số cho cùng số, lệch dưới 1e-10 |
| Chi nhánh 3:1, GDP 1:3 | trọng số cách (a) đúng bằng 0,5 và 0,5 |
| Tác động VW 0,0014 mỗi ngày | tìm lại được, khoảng tin cậy phủ khoảng 95% qua 200 bộ |
| Tác động chỉ ở GDD, không ở EDD | phần GDD chiếm hết, phần EDD quanh 0 |
| Không có tác động, 200 bộ | p tráo dưới 0,05 khoảng 5% số lần |
| Không có tác động, nhưng nợ xấu và nhiệt cùng có xu hướng | tỷ lệ báo nhầm của sai số gốc cao hơn 5%; ghi lại phép tráo và đoạn liền chịu được tới đâu |
| Hai đầu khác nhau chỉ vì khoản vay | Shapley gán gần hết cho khoản vay |
| Tệp ngân hàng thiếu một quý | dòng đó bị loại ở JIO, có đếm |

Kiểm thêm: hồi quy nhanh khớp hồi quy đủ biến giả trên mẫu nhỏ, lệch dưới 1e-8; sai số cụm hai chiều khớp một gói có sẵn (`pyfixest` hoặc `linearmodels`). Tình huống nào không ra đúng thì sửa code hoặc ghi rõ là phép này không bắt được. Không bỏ tình huống đó.

---

## 7. Code và đầu ra

| Tệp | Việc |
|---|---|
| `0_kiem_tep.py` | đủ tệp chưa, đúng cột chưa, băm; thiếu thì nói đúng tên tệp |
| `1_ngan_hang.py` | dựng bảng ngân hàng–năm cho hai bài; khoá là số CERT của FDIC |
| `2_nhiet.py` | nhiệt hạt–năm: GDD, EDD, mưa, số ngày trên 29 và 30°C, và bản dịch +1°C. Đọc từng năm rồi giải phóng bộ nhớ |
| `3_trong_so.py` | trọng số chi nhánh × GDP |
| `4_dung_VW.py`, `5_dung_JIO.py` | in bảng mẫu; qua mức A mới chạy hồi quy |
| `6_trao_nam.py`, `7_duong_di.py` | mục 5; tự dừng nếu bài chưa đạt mức B hoặc C |
| `8_bao_cao.py` | `BAO_CAO.md` tối đa hai trang, `CACH_HIEU.csv`, `he_so.csv`, `duong_di.csv`, `RUN_LOG.txt` |

- `bash chay.sh vw` và `bash chay.sh jio` chạy riêng được. Ghi tạm sau mỗi bước để chạy tiếp khi đứt.
- BEA gộp vài thành phố độc lập của Virginia vào hạt bên cạnh, dùng mã riêng. Phải có bảng ghép, và báo số hạt không ghép được.
- Hạt có GDP nông nghiệp bị BEA che số, ghi "(D)": trung bình các năm có số; che cả giai đoạn thì đếm và báo. Bài không nêu cách xử lý.
- Mã trường FDIC cần tra trong từ điển trước khi viết. Đã xác nhận: `LNAG` (vay sản xuất nông nghiệp), `LNLSGR` (tổng dư nợ), `LNATRES` (dự phòng). [chưa kiểm]: `P9AG`, `NAAG` (quá hạn ≥ 90 ngày và ngừng tính lãi của vay nông nghiệp), `NCLNLS` (nợ xấu toàn ngân hàng), `ORE` (bất động sản siết nợ), `ROA`, `ASSET`, và mã vốn cấp 1 / tài sản có rủi ro. Sai mã là hỏng cả bài, nên `1_ngan_hang.py` phải in mô tả của từng mã lấy từ từ điển.

**Thứ tự:** VW trước (tệp nhẹ, nhiệt đã có) → JIO một hạt → JIO đủ mẫu → mục 5.

---

## 8. Điểm yếu phải ghi

1. **Lớn nhất: phần nhiệt và tháng mùa vụ của JIO.** Bài không nêu tháng, và mình không có đúng tệp nhiệt của họ. Có thể dừng ở "gần đúng".
2. JIO là bài hội thảo, chưa qua phản biện tạp chí. Số có thể đổi ở bản sau. Ghi ngày bản đang dùng: 24/7/2026.
3. FDIC sửa số liệu cũ theo thời gian. Lệch n vài phần nghìn là bình thường.
4. VW đưa NPL năm trước và ROA cùng năm vào vế phải. ROA có thể chính là đường nóng làm hại ngân hàng, nên hệ số nóng của họ có thể đã mất bớt phần. Giữ nguyên khi dựng; bàn ở phần diễn giải.
5. Mục 5.3 chỉ nói về hai bài này, trên 2002–2019. Không suy ra cho các bài khác.
6. Lập sau khi đã thấy kết quả của nhóm.

## 9. Lời giao việc cho Claude Code
> Đọc hết THIET_KE.md và DU_LIEU_CAN_TAI.md. Viết code vào ~/Downloads/r15_dung_lai_sat theo mục 7, thử trên dữ liệu giả theo mục 6. Không tải, không đọc dữ liệu thật. Viết xong phần VW thì dừng, ghi TU_KIEM.md gồm: tình huống nào đạt, tình huống nào không, và mọi chỗ em phải tự hiểu thêm vì đặc tả chưa rõ. Chờ trả lời rồi mới viết phần JIO.
