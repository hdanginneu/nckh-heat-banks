# RQ3 đợt K (làm sau, 18/12/2026)

**Mọi phân tích ở đây là làm sau; K4 và K5 còn là khám phá.**

**Quy tắc đã giữ:** không sửa hay di chuyển tệp gốc hoặc code đóng băng; không mở tệp dataless; không commit.

**Code:** `rf3.py` (lõi), `K1_bank_axis.py`, `K23_hetero.py`, `K4_dml.py`, `K5_ews.py`. **Số:** `out/K*/`.

**Thiết kế (K1–K3):** như v4, gồm V3Design qua D5 (FE ngân hàng + division×năm, mưa, kiểm soát t−1, năm×{FS10, z}), hoán vị năm thời tiết R = 1000 với seed v3, và CI90 = θ ± 1,645·sd·max(1, κ).

**Đơn vị:**
- **β2:** điểm % trên +1σ thô nhiệt (234,8 ngày–độ) × FarmShare +10 điểm %. Đây là chênh lệch tương đối giữa hai ngân hàng.
- **"FS25 tuyệt đối":** β1 + 2,5·β2, tức tác động ở ngân hàng FarmShare 25% so với không có cú sốc, khi z = 0.
  - Đo theo σ thô, hoặc theo **σ phần dư** (nhân với SD của H sau FE ngân hàng + division×năm trên đúng mẫu, 0,20–0,21).
- **Lead h = −k:** thay đổi MỘT năm trong năm t−k (placebo).

---

## K1. Trục ngân hàng đầy đủ (`out/K1/K1_results.csv`; 107 job, không lỗi)

**Định nghĩa outcome** (điểm %, thay đổi luỹ kế từ t−1 đến t+h):
- DEP / DEPD / DEPT = Δ tiền gửi tổng / giao dịch / có kỳ hạn, chia tổng tài sản t−1.
- LIQ = Δ tỷ lệ thanh khoản. T1A = Δ Tier 1 / TS.
- NIM, ROA: chênh mức năm t+h so với năm t−1; mẫu số là TB tài sản.
- ALLL = Δ dự phòng / dư nợ t−1. PROV = dự phòng trích cộng dồn t..t+h / dư nợ t−1.
- NPL = Δ nợ xấu toàn ngân hàng (≥ 90 ngày + ngừng dồn tích) / dư nợ t−1.
- PDAG = Δ (quá hạn 30–89 + ngừng dồn tích) NN / dư nợ NN t−1, lấy từ panel_v3, không có lead.

**KHÔNG dựng được:** NPL vay NN (≥ 90 + ngừng dồn tích) và NPL phi NN, vì biến NN nằm trong tệp 07 hỏng. PDAG là biến thay thế gần nhất.

**Kiểm định danh:** LIQ_h0 dựng lại từ phase1 cho β2 = 0,1753, p 0,002, trùng tuyệt đối C4 của v4.

**β2 (p_RI) theo horizon:**

| Outcome | h = −3 | h = −2 | h = −1 | h = 0 | h = 1 | h = 2 | h = 3 | h = 4 | h = 5 | h = 6 |
|---|---|---|---|---|---|---|---|---|---|---|
| DEP tổng tiền gửi | +0,07 (0,52) | −0,15 (0,15) | **−0,24 (0,020)** | **−0,22 (0,021)** | **−0,38 (0,010)** | −0,29 (0,16) | −0,22 (0,35) | −0,25 (0,39) | +0,02 (0,95) | −0,19 (0,66) |
| DEPD giao dịch | −0,02 (0,64) | −0,06 (0,28) | **−0,10 (0,036)** | −0,07 (0,18) | −0,15 (0,052) | −0,07 (0,53) | −0,08 (0,53) | −0,16 (0,27) | −0,10 (0,55) | −0,18 (0,40) |
| DEPT có kỳ hạn | +0,11 (0,082) | −0,09 (0,10) | −0,10 (0,066) | **−0,13 (0,015)** | −0,16 (0,089) | −0,19 (0,097) | −0,17 (0,19) | −0,11 (0,45) | −0,02 (0,90) | −0,12 (0,49) |
| LIQ thanh khoản | +0,04 (0,56) | −0,04 (0,49) | +0,05 (0,36) | **+0,175 (0,002)** | +0,06 (0,43) | +0,13 (0,17) | +0,03 (0,72) | −0,05 (0,53) | +0,02 (0,81) | −0,01 (0,95) |
| T1A Tier 1 / TS | −0,022 (0,077) | −0,008 (0,57) | +0,014 (0,31) | +0,015 (0,20) | +0,026 (0,11) | +0,034 (0,057) | +0,028 (0,16) | +0,024 (0,28) | +0,019 (0,49) | +0,012 (0,69) |
| NIM | −0,000 (0,93) | −0,003 (0,42) | −0,000 (0,95) | −0,002 (0,59) | −0,001 (0,94) | −0,003 (0,49) | −0,004 (0,40) | +0,004 (0,43) | +0,004 (0,45) | +0,007 (0,32) |
| ROA | +0,001 (0,84) | −0,001 (0,93) | −0,001 (0,84) | −0,001 (0,87) | +0,002 (0,78) | −0,000 (0,99) | +0,001 (0,91) | +0,004 (0,62) | +0,005 (0,44) | +0,007 (0,40) |
| ALLL dự phòng | **+0,008 (0,034)** | +0,003 (0,44) | **−0,007 (0,045)** | **−0,008 (0,045)** | **−0,016 (0,004)** | **−0,016 (0,040)** | −0,016 (0,056) | −0,015 (0,12) | −0,006 (0,56) | 0,000 (1,00) |
| PROV trích lập luỹ kế | +0,009 (0,20) | +0,007 (0,26) | −0,002 (0,79) | −0,005 (0,34) | −0,017 (0,11) | **−0,033 (0,013)** | **−0,045 (0,014)** | −0,039 (0,059) | −0,031 (0,17) | −0,028 (0,28) |
| NPL toàn ngân hàng | +0,021 (0,13) | +0,022 (0,064) | +0,004 (0,73) | **−0,023 (0,042)** | **−0,041 (0,009)** | **−0,046 (0,037)** | −0,035 (0,16) | **−0,053 (0,035)** | −0,013 (0,59) | −0,037 (0,19) |
| PDAG quá hạn + ngừng dồn tích NN | — | — | — | −0,010 (0,68) | −0,031 (0,27) | −0,040 (0,22) | +0,005 (0,89) | +0,015 (0,73) | −0,015 (0,74) | −0,038 (0,45) |

**Tác động tuyệt đối ở FS25 trên σ phần dư** (một cú sốc khoảng 1-trong-4 năm), một số dòng chính:

| Outcome | FS25 tuyệt đối, σ phần dư | CI90 |
|---|---|---|
| LIQ h0 | +0,118 | [0,056; 0,179] |
| LIQ h1 | +0,100 | [0,014; 0,185] |
| DEP h0 | +0,069 | [−0,049; 0,187] |
| ALLL h3 | +0,009 | [0,001; 0,018] |
| NPL h3–h5 | +0,038 đến +0,041 | cận dưới > 0 |
| PROV h3 | +0,010 | [−0,014; 0,034] |
| ROA h1 | −0,013 | [−0,023; −0,002] |
| NIM, T1A (mọi h) | trong khoảng ±0,015 | |

**Đọc:**
- **Ngân hàng NN không xấu đi sau mùa nóng so với ngân hàng không NN; một số chỉ tiêu còn tốt lên.**
  - Thanh khoản tăng (+0,175, chỉ ở h0; lead sạch).
  - NPL toàn ngân hàng giảm (−0,02 đến −0,05 ở h0–h4).
  - Dự phòng và trích lập giảm (ALLL h1 −0,016; PROV h3 −0,045).
  - NIM, ROA và Tier 1 không đổi.
  - Cùng chiều với "dư nợ co lại, nợ xấu cũ được trả bớt" ở R1 và J04.
- **KẾT QUẢ XẤU 1 — tiền gửi:** có xu hướng trước. Lead h = −1 của tổng tiền gửi là −0,24 (p 0,020), gần bằng hiệu ứng h0 (−0,22). Tiền gửi giao dịch cũng vậy (−0,10, p 0,036). Cùng hiện tượng với tổng dư nợ ở J06, nên **không nên đọc mức giảm tiền gửi là tác động của nhiệt**.
- **KẾT QUẢ XẤU 2 — ALLL:** lead lẫn lộn (h = −3 là +0,008, p 0,03; h = −1 là −0,007, p 0,045), nên kết quả ALLL kém tin cậy hơn PROV (lead của PROV sạch).
- **KẾT QUẢ XẤU 3 — tác động tuyệt đối ở FS25:** bản σ thô có lead khác 0 ở nhiều outcome (tiền gửi h = −2, −3; PROV h = −1, −2; NPL h = −3; Tier 1 h = −2). Thành phần β1 (nhiệt ở ngân hàng FS = 0) mang xu hướng vùng, nên **chỉ nên đọc β2** (chênh lệch giữa ngân hàng NN và không NN). Tác động tuyệt đối trên σ phần dư chỉ để quy đổi độ lớn.

---

## K5. Cảnh báo sớm NCO vay NN năm t+1 (khám phá; `out/K5/`)

**Thiết lập:**
- **Mục tiêu:** NCOag_{t+1} = NCO NN (đất + SX) năm t+1 / dư nợ NN năm t, % (panel_v3). Nhãn "cao" là NCOag_{t+1} > 1%; tỷ lệ nhãn cao 2,5%.
- **Mẫu:** 49.879 ngân hàng–năm (đặc trưng 2007–2023).
- **Đặc trưng năm t:** tỷ trọng NN, ln TS, Tier 1/TS, thanh khoản, ROA, NIM, ALLL, NPL, trích lập, tăng trưởng dư nợ, dư nợ NN và tiền gửi, NCOag năm t, FS10.
- **Biến nhiệt thêm vào:** H_t, H_t×FS10, H_{t−1}, H_t − khí hậu nền, xu hướng nóng lên footprint.
- **Đánh giá theo gốc lăn:** với năm kiểm tra τ = 2012–2023, huấn luyện trên các năm đặc trưng ≤ τ−1.
- **Mô hình:** HistGradientBoosting (GB) phân loại và hồi quy; hồi quy logistic làm mốc.

| | Không nhiệt | Có nhiệt | Chênh lệch [CI90 bootstrap theo NH, 200 lần] |
|---|---|---|---|
| AUC gộp (GB, 34.007 dự báo ngoài mẫu) | 0,792 | 0,795 | **+0,003 [−0,004; +0,009]** |
| R² ngoài mẫu gộp (GB hồi quy, so với TB tập huấn luyện) | — | — | **−0,005 [−0,007; −0,003]** |
| Số năm có ΔAUC > 0 | | | 9/12 |

**Theo năm** (`K5_by_year.csv`):
- AUC của GB không nhiệt dao động 0,70–0,88. ΔAUC từ −0,025 (2021) đến +0,029 (2012).
- Mô hình logistic yếu hơn GB rõ rệt (AUC 0,58–0,82).

**Đọc:**
- Thêm biến nhiệt **không cải thiện dự báo** NCO NN năm sau theo cách nào đáng kể. AUC tăng 0,003, CI chứa 0.
- R² ngoài mẫu còn **xấu đi** một chút nhưng có ý nghĩa (kết quả xấu). Biến nhiệt chủ yếu thêm nhiễu.
- Phần lớn khả năng dự báo đến từ chính các chỉ tiêu Call Report: NCO và nợ xấu hiện tại, tỷ trọng NN.
- Khớp với kết quả nhân quả: nhiệt không làm NCO tăng đo được.

---

## K4. DML / R-learner: tác động dị biệt (khám phá; `out/K4/`)

**Thiết lập:**
- **Không dùng econml:** cài từ PyPI bị lỗi xác minh SSL trong sandbox. Thay vào đó dùng DML viết bằng scikit-learn 1.9.
- **Bước 1:** khử FE như v4 (FWL), thu Ỹ, T̃ (T = H, σ thô).
- **Bước 2 (R-learner):** rừng ngẫu nhiên 300 cây, lá ≥ 800, cross-fitting 5 phần theo ngân hàng.
- **Đặc trưng** (cố định theo ngân hàng, đo trước kỳ): FS10, ln TS, Tier 1/TS, thanh khoản, sh75, khí hậu nền.
- **Kiểm định:** BLP và GATES (Chernozhukov và cộng sự), SE cụm theo ngân hàng và theo division×năm, và 20 hoán vị năm giả dược chạy lại toàn bộ quy trình.
- **Lưu ý:** τ ở đây là tác động của 1σ thô nhiệt lên **mọi** ngân hàng, gồm cả phần β1, không chỉ chênh lệch theo FS. K1 đã cho thấy β1 có thể mang xu hướng vùng.

| | Tăng trưởng log vay SX NN h0 (%) | C1: NCO cộng dồn 7 năm (điểm % dư nợ) |
|---|---|---|
| n (ngân hàng) | 62.793 (4.962) | 51.610 (5.171) |
| ATE (PLR), SE cụm div×năm | **−3,42 (1,11)** | +0,065 (0,054) |
| TB τ tuyến tính kiểu v4 trên cùng mẫu | −1,59 | +0,052 |
| BLP α / **β** (SE cụm div×năm) | −3,47 / **0,23 (0,23)** | 0,060 / **0,17 (0,24)** |
| β giả dược: TB (SD); tỷ lệ ≥ β thật | 0,02 (0,25); 20% | 0,34 (0,31); 65% |
| corr(τ̂ rừng, τ tuyến tính v4) | 0,03 | 0,14 |
| Độ quan trọng (tăng R-loss khi hoán vị một biến) | mọi biến < 0,0001 (sh75, khí hậu nền dương nhỏ nhất) | mọi biến < 0,0014 (sh75 lớn nhất) |

**Hiệu ứng nhóm trực tiếp** (Ỹ trên T̃ × 1{tam phân vị}, SE cụm div×năm), vay SX NN:

| Đặc trưng | Tam phân vị thấp | Giữa | Cao |
|---|---|---|---|
| FS10 | −5,2 (2,0) | −0,4 (1,7) | −5,3 (1,3) |
| sh75 | −2,8 (1,7) | −4,0 (1,8) | −4,3 (1,6) |
| Quy mô (ln TS) | −4,2 | −0,5 | −5,7 |

Với NCO, nhóm sh75 cao là −0,19 (0,13), so với +0,08 (0,05) ở nhóm thấp.

**Đọc:**
- **Không tìm được dị biệt đáng tin.**
  - BLP β nhỏ (0,23 và 0,17) và không khác 0. τ̂ của rừng hiệu chỉnh kém (β xa 1).
  - Giả dược cho β tương đương hoặc lớn hơn (20% và 65% số lần giả dược có β ≥ β thật).
  - GATES không đơn điệu, và độ quan trọng của mọi biến gần 0.
- **Tác động trung bình:** nhiệt làm vay SX NN tăng chậm hơn khoảng 3,4% trên 1σ thô ở mọi ngân hàng (SE 1,1). NCO không đổi.
- **Kết quả xấu:** τ̂ rừng gần như không tương quan với τ tuyến tính của v4 (0,03–0,14). Dị biệt theo FarmShare không đơn điệu ở cách tiếp cận này. Đây là khám phá, không dùng để kết luận.

---

## K2. Dị biệt theo độ phủ bảo hiểm (sh75, tam phân vị trước kỳ; `out/K23/`)

**Thiết lập:**
- sh75 của footprint (2001–05, cân theo footprint 2006); ngưỡng tam phân vị 0,083 và 0,301.
- Khối nhiệt riêng cho mỗi nhóm, FE dùng chung, R = 1000.
- Hiệu giữa nhóm thấp và nhóm cao suy luận trên cùng π.

| Outcome | β2 phủ thấp (p) | β2 phủ giữa (p) | β2 phủ cao (p) | Hiệu thấp − cao (p) |
|---|---|---|---|---|
| C1 NCO cộng dồn 7 năm (điểm % dư nợ) | −0,004 (0,86) | +0,006 (0,85) | −0,025 (0,43) | +0,021 (0,60) |
| C4 thanh khoản h0 (điểm % TS) | **+0,191 (0,003)** | **+0,210 (0,003)** | +0,082 (0,40) | +0,109 (0,28) |
| Vay SX NN h0, RCON1590 (% log) | **−1,01 (0,040)** | **−1,51 (0,017)** | −0,33 (0,59) | −0,68 (0,30) |
| Vay đất NN h0, RCON1420 (% log) | +0,09 (0,82) | −0,42 (0,34) | −0,23 (0,63) | +0,33 (0,57) |

**Đọc:**
- Ngân hàng ở vùng ít bảo hiểm **không** bị ảnh hưởng mạnh hơn một cách có ý nghĩa: mọi hiệu thấp − cao có p ≥ 0,28.
- Theo ước lượng điểm, thanh khoản tăng và vay SX NN giảm tập trung ở hai nhóm phủ thấp và giữa; nhóm phủ cao có tác động nhỏ hơn và không có ý nghĩa. Hướng này khớp với vai trò đệm của bảo hiểm, nhưng không đủ chính xác để kết luận.
- NCO không phản ứng ở nhóm nào.

---

## K3. Dị biệt theo quy mô và FarmShare (tam phân vị; h0 và h3)

**Quy mô** (log TS năm đầu; ngưỡng 11,13 và 12,04):
- Hiệu β2 giữa nhóm nhỏ và nhóm lớn: không outcome nào có p < 0,05 (22 phép; nhỏ nhất là Tier 1 h3, p 0,10, và NIM h3, p 0,07).
- Ngân hàng nhỏ có tiền gửi giảm rõ ở h0 (−0,29, p 0,015), nhưng tiền gửi có xu hướng trước (K1).
- Thanh khoản tăng như nhau ở các nhóm quy mô (0,20 / 0,11 / 0,20).

**FarmShare** (ngưỡng 0,49% và 10,9%):
- Vì FS là chính trục dị biệt, chỉ đọc tác động tuyệt đối tại FS10 trung bình của nhóm (β1g + FS̄10_g·β2g, theo σ thô). β2 trong nhóm FS thấp không đọc được (khoảng FS quá hẹp).
- **Nhóm FS cao** (FarmShare > 10,9%):

| Outcome | Tác động tuyệt đối (p) |
|---|---|
| Thanh khoản h0 | **+0,72 (0,002)** |
| ROA h0 | **−0,065 (0,007)** |
| NIM h0 | −0,029 (0,10) |

  Các outcome khác không có ý nghĩa.
- **Nhóm FS giữa:**

| Outcome | Tác động tuyệt đối (p) |
|---|---|
| Tiền gửi h0 | +1,08 (0,007) |
| ALLL h3 | +0,098 (0,003) |
| NPL h3 | +0,25 (0,038) |
| NIM h3 | +0,053 (0,015) |

**Đọc:**
- Không thấy dị biệt rõ theo quy mô.
- Theo FarmShare, chỉ nhóm FS cao có tác động tuyệt đối đáng kể: thanh khoản tăng và ROA giảm nhẹ trong năm nóng.
- **Cảnh báo:**
  - Có 44 phép so sánh và không hiệu chỉnh đa kiểm định.
  - Tác động tuyệt đối gồm cả β1, vốn có xu hướng trước theo vùng (K1).
  - Vì vậy các con số của nhóm FS giữa (tiền gửi, ALLL, NPL) nên coi là nhiễu cho tới khi được kiểm lại.

---

## Tổng kết đợt K

- **K1:** ngân hàng NN không xấu đi sau mùa nóng: thanh khoản tăng; NPL, dự phòng và trích lập giảm; NIM, ROA, vốn không đổi. Tiền gửi có xu hướng trước, nên không dùng được.
- **K2:** không thấy bảo hiểm thấp làm tác động mạnh hơn.
- **K3:** không có dị biệt theo quy mô. Ở nhóm FS cao: thanh khoản +0,72 và ROA −0,065 trong năm nóng.
- **K4:** không tìm được dị biệt đáng tin bằng DML.
- **K5:** nhiệt không cải thiện dự báo NCO NN.
- **Bị chặn bởi tệp 07:** NPL vay NN và NPL phi NN.
