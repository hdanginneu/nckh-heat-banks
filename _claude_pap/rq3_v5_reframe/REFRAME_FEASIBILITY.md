# Kiểm tra khả thi cho câu hỏi mới: "Khi nhiệt làm nông dân mất tiền, ai trả: nông dân, ngân hàng hay người nộp thuế?" (làm sau, 17/12/2026)

> Cập nhật sau: kết quả đầy đủ hơn của R1–R5 (kể cả dữ liệu cấu trúc đơn vị RMA tải mới) nằm ở `REPORT.md`; mục 2 ở dưới viết khi CHƯA có sobtpu.

**Quy ước của đợt này:**
- Mọi phân tích ở đây là làm sau và mang tính thăm dò. Không có kế hoạch viết trước, nên không dùng để xác nhận giả thuyết.
- Dữ liệu gốc chỉ đọc. Kết quả ghi vào `_claude_pap/rq3_v5_reframe/` (code: `credit.py`, `rma.py`, `longdiff.py`; số: `out/`).
- Không commit, không đổi gì trên OneDrive, không mở tệp dataless.
- Mục 1 dùng đúng thiết kế v4: V3Design (FE ngân hàng + division×năm, mưa, kiểm soát, năm×{FS10, z}); hoán vị năm thời tiết, seed v3, R = 1000; CI90 = θ ± 1,645·sd·max(1, κ).
- Đơn vị: +1σ nhiệt (234,8 ngày–độ) × FarmShare +10 điểm %.

---

## 1. Khối lượng tín dụng nông nghiệp

**Dữ liệu tìm được:**
- panel_v3 (hash khớp) có sẵn AGLt_h0–6 (Δ dư nợ NN từ t−1 / tổng dư nợ t−1, %), AGL_h0–6 (tăng trưởng % sổ NN) và placebo PRE_AGLt_m2/m3.
- Call Report phase1 có số theo quý q1–q4 của vay SX NN, vay đất NN, tổng dư nợ và tổng tài sản, đủ 98–100% mỗi quý trong 2005–2025; quý 4 trùng số năm.
- Kiểm tra: AGLt_h0–3, AGL_h2 và hai placebo tái lập đúng `v3_lp_long.csv` của v4 (sai khác 0).

**Kết quả nhanh** (`out/credit_results.csv`):

| Outcome | Khối nhiệt | β2 | CI90 | p | n |
|---|---|---|---|---|---|
| AGLt h0 (năm nóng) | t | **−0,260** | [−0,367; −0,152] | 0,001 | 97.525 |
| AGLt h1 / h2 / h3 | t | −0,125 / −0,144 / −0,006 | | 0,28 / 0,35 / 0,98 | 93.601 / 86.143 / 78.981 |
| AGL h0 (tăng trưởng % sổ NN) | t | −0,97 | [−1,78; −0,16] | 0,054 | 81.740 |
| AGL h1 / h2 / h3 | t | −1,09 / −1,94 / −2,55 | | 0,25 / 0,19 / 0,22 | |
| Placebo PRE_AGLt m2 / m3 | t | −0,019 / −0,010 | | 0,78 / 0,92 | 99.151 / 91.218 |
| AGLt h0, mô hình chung | t−1 / t / t+1 | +0,175 / **−0,302** / +0,042 | | 0,026 / 0,001 / 0,60 | 93.515 (t ≤ 2023) |
| Vay SX NN, luỹ kế từ Q4 năm t−1 (% TS) | t: Q1 / Q2 / Q3 / Q4 | −0,025 / −0,053 / **−0,118** / **−0,118** | | 0,32 / 0,06 / 0,001 / 0,001 | 97.525 |
| Như trên, mô hình chung, Q1 | t−1 / t / t+1 | +0,070 / −0,039 / +0,010 | | 0,004 / 0,15 / 0,72 | 93.515 |
| Như trên, mô hình chung, Q4 | t−1 / t / t+1 | +0,067 / −0,135 / +0,013 | | 0,067 / 0,001 / 0,72 | |
| Tổng dư nợ, luỹ kế (% TS) | t: Q1 / Q2 / Q3 / Q4 | −0,069 / −0,168 / −0,333 / −0,358 | | 0,046 / 0,001 / 0,001 / 0,001 | 97.525 |
| Tổng dư nợ, mô hình chung, Q1 | t−1 / t / t+1 | +0,076 / −0,080 / −0,012 | | 0,036 / 0,034 / 0,76 | 93.515 |
| Tổng dư nợ, mô hình chung, Q4 | t−1 / t / t+1 | +0,073 / −0,350 / **−0,189** | | 0,47 / 0,001 / **0,035** | |

**Đọc:**
- Dư nợ NN giảm ngay trong năm nóng: −0,26 điểm % tổng dư nợ cho FS +10 điểm %, tức khoảng −0,65 ở ngân hàng FarmShare 25%.
  - Mức giảm tập trung ở quý 3 (từ Q2 sang Q3), đúng mùa nhiệt và thu hoạch.
  - Năm sau có phục hồi một phần: hệ số của khối t−1 là +0,175. Đến h3 thì hết (−0,006).
- **Với dư nợ NN, không thấy xu hướng trước.**
  - Hệ số Q1 của vay SX NN không có ý nghĩa (−0,025, p 0,32); kết quả Q1 âm của PAP v2.1 (−0,040, p 0,037, đặc tả V2, R = 300) không lặp lại trong thiết kế v3.
  - Hệ số lead t+1 bằng 0 ở mọi quý (p ≥ 0,70), và hai placebo outcome đều sạch.
  - Một phần Q1 là ảnh hưởng của cú sốc năm trước, có dấu dương (t−1: +0,070, p 0,004).
- **Với tổng dư nợ, phần phi nông nghiệp có dấu hiệu xu hướng trước hoặc nhiễu, không phải lệch thời điểm.**
  - Q1 vẫn âm sau khi đã đưa khối t−1 vào (−0,080, p 0,034).
  - Lead t+1 âm và có ý nghĩa ở Q4 (−0,189, p 0,035), khớp với lead hỏng (−0,190) của thăm dò v2.
  - Nhiệt năm sau không thể gây ra những thay đổi này, nên phần giảm của dư nợ phi NN không nên quy cho nhiệt.

**Kết luận: khả thi.**
- Khối lượng tín dụng NN là một kênh "ai trả" dùng được: ngân hàng thu hẹp cho vay SX NN ngay mùa nóng, không có xu hướng trước, phục hồi một phần năm sau.
- Không nên dùng tổng dư nợ hay dư nợ phi NN làm kết quả.
- Phép theo quý nên được viết thành kế hoạch trước khi chạy xác nhận.

---

## 2. Bảo hiểm cây trồng (RMA)

**Dữ liệu tìm được:**
- Thư mục thô **đã dời sang `~/Projects/NCKH NEU /nckh_data/external/rma/`** (lúc 21:57 ngày 17/12). Tôi chỉ định vị, không sửa `_pap_common.py:19` (code đóng băng vẫn trỏ đường cũ).
- Nội dung: `colsom_2001–2022.zip` (Cause of Loss, bồi thường theo nguyên nhân và tháng), `sobcov_2001–2022.zip` (Summary of Business theo hạt × cây × gói × mức bao phủ: liability, phí, trợ cấp phí, bồi thường, diện tích, số hợp đồng), `docs/COL_layout.pdf`. Cả 44 tệp cục bộ.
- Đã xử lý và cục bộ: `_claude_pap/out/rma_coverage_ratio.csv` (liability / doanh thu trồng trọt BEA, 2001–05), county_panel (liab, indemnities, 2006–2022).
- Dataless, không mở: `rma_county_year.parquet`.
- **Không có:**
  - Cấu trúc đơn vị (enterprise / basic / optional unit; tệp `sobtpu` của RMA). Đây chính là kênh của trợ cấp enterprise unit năm 2009.
  - Năm 2023 trở đi.
  - Trợ cấp theo nông hộ.

**Đếm** (`out/rma_national_by_year.csv`, `out/rma_sob_county_year.parquet`):
- 59.634 hạt–năm, 2.939 hạt, 2001–2022.
- 2.356 hạt có liability trung vị > 1 triệu USD.
- 45.737 hạt–năm có doanh thu trồng trọt BEA để tính tỷ lệ bao phủ.
- Mỗi năm 97–150 nghìn dòng, 102–120 loại cây, 16–32 gói bảo hiểm.

**Mô tả toàn quốc:**

| | 2006 | 2008 | **2009** | 2010 | 2013 | 2014 | **2015** | 2017 | 2022 |
|---|---|---|---|---|---|---|---|---|---|
| Liability (tỷ USD) | 49,9 | 89,9 | 79,5 | 78,1 | 123,8 | 109,9 | 102,5 | 106,1 | 173,6 |
| Tỷ lệ trợ cấp phí | 0,586 | 0,578 | **0,606** | 0,620 | 0,618 | 0,617 | 0,623 | 0,631 | 0,632 |
| Tỷ lệ liab có mức bao phủ ≥ 75% | 0,435 | 0,414 | **0,506** | 0,529 | 0,654 | 0,661 | 0,664 | 0,675 | 0,711 |
| Mức bao phủ TB (theo liab) | 0,700 | 0,703 | 0,711 | 0,713 | 0,739 | 0,740 | 0,739 | 0,741 | 0,753 |
| Tỷ lệ liab gói vùng (GRP/GRIP/SCO/STAX/ECO) | 0,136 | 0,094 | 0,068 | 0,054 | 0,008 | 0,024 | 0,023 | 0,020 | 0,016 |

**Thay đổi cấp hạt** (3 năm sau trừ 3 năm trước; 2.263–2.335 hạt; `out/rma_farmbill_windows.csv`):

| Cửa sổ | Δ tỷ lệ trợ cấp phí: TB (SD) | Δ tỷ lệ liab ≥ 75%: TB (SD) | Δ ln(liab / doanh thu gốc): TB | Tương quan Δ trợ cấp với tỷ trọng ngô + đậu tương 2006–08 |
|---|---|---|---|---|
| **FB2008** (2010–12 so với 2006–08) | **+0,031 (0,056)** | **+0,149 (0,169)** | +0,49 | **0,35** |
| **FB2014** (2015–17 so với 2011–13) | −0,007 (0,041) | +0,108 (0,120) | −0,12 | 0,06 |
| Placebo 2004–06 so với 2001–03 | −0,012 (0,039) | +0,025 (0,113) | +0,20 | −0,05 |
| Placebo 2020–22 so với 2017–19 | −0,001 (0,024) | +0,035 (0,085) | +0,25 | 0,31 |

**Đọc:**
- **Farm Bill 2008:**
  - Có bước nhảy toàn quốc rõ ở vụ 2009: tỷ lệ trợ cấp phí +2,8 điểm %, tỷ lệ liab mua mức bao phủ ≥ 75% +9 điểm %.
  - Thay đổi cấp hạt lớn hơn và phân tán hơn hai cửa sổ placebo, và tương quan với tỷ trọng ngô + đậu tương trước đó (0,35), có thể dùng làm liều.
  - Nhưng có ba yếu tố nhiễu:
    - Chu kỳ giá nông sản 2007–2012 làm liability tăng (+0,49 log so với +0,20 và +0,25 ở placebo).
    - ACRE và SURE ra đời cùng lúc.
    - Hồi quy về trung bình mạnh (tương quan với mức trước −0,51; ở placebo −0,35).
- **Farm Bill 2014:**
  - Không thấy dịch chuyển ở các biên này: tỷ lệ trợ cấp và mức bao phủ đứng yên.
  - SCO và STAX (từ 2015) chỉ chiếm khoảng 2% liability.
  - Tỷ lệ ≥ 75% tăng tiếp theo xu hướng sẵn có, và không tương quan với tỷ trọng ngô + đậu tương (−0,02).

**Kết luận:**
- **FB2008:** có thể dùng nhưng yếu. Đây là cú sốc trợ cấp một lần vào năm 2009 với liều cấp hạt hợp lý, nhưng lẫn với chu kỳ giá và thiếu dữ liệu cấu trúc đơn vị để đo trực tiếp kênh enterprise unit.
- **FB2014:** không dùng được.
- Muốn đi tiếp cần tải tệp `sobtpu` (type / practice / unit) của RMA, việc này cần quyết định của nhóm vì là tải dữ liệu mới. Mức phơi nhiễm cấp hạt có thể chuyển sang ngân hàng qua trọng số footprint W như cách làm với nhiệt.

---

## 3. Chênh lệch dài hạn: nóng lên và tỷ trọng cho vay NN

**Dữ liệu tìm được:**
- heat_county_year (GDD > 29°C, 1981–2025, 3.109 hạt; hash khớp).
- Footprint tiền gửi analysis_year 2006 (chi nhánh 2005), cố định cho mọi năm.
- phase1 farm_share (đất NN + vay SX NN) / tổng dư nợ.

**Thước đo** (`out/longdiff_desc.csv`):
- ΔH_b = Σ_c w_{b,c,2006} · [GDD TB 2007–24 − GDD TB 1981–2005]_c / σ, tính cho 6.762 ngân hàng cộng đồng có số liệu 2005–07.
- Giá trị: TB +0,064σ (+15 ngày–độ); SD 0,131σ; p10 −0,055, p90 +0,254; SD trong division 0,090.
- Tương quan với độ dốc OLS 1981–2024 là 0,95 (độ dốc TB +5,4 ngày–độ / thập kỷ). Tương quan với mức nhiệt nền là 0,68.

**Sống sót:**
- 3.521 / 6.762 ngân hàng (52%) còn có số liệu 2022–24.
- Tỷ lệ sống sót hơi thấp hơn ở nhóm nóng lên nhiều: 57% ở nhóm Q1 so với 50% ở nhóm Q4; tương quan −0,03.

**Hồi quy thăm dò** (một đặc tả duy nhất; ngân hàng sống sót; `out/longdiff_reg.csv`):

Δfarm share (điểm %, 2022–24 − 2005–07) = β·ΔH + share0 + ln TA0 + mức nhiệt nền + FE division; SE cụm theo bang trụ sở.

| | Hệ số | SE (cụm bang) | p |
|---|---|---|---|
| ΔH (đơn vị σ) | **−10,33** | 2,83 | 0,0003 |
| share0 (điểm %) | −0,129 | 0,031 | <0,001 |
| ln TA0 | 0,097 | 0,248 | 0,70 |
| Mức nhiệt nền | +1,51 | 0,52 | 0,004 |

N = 3.521 ngân hàng, 49 bang, R² = 0,066. Δshare TB +0,33 điểm % (SD 10,4). Theo nhóm ΔH: Δshare TB là +1,21 ở Q1 và −1,63 ở Q4.

**Đọc:**
- Ngân hàng có footprint nóng lên nhiều hơn 1 SD (0,13σ) giảm tỷ trọng cho vay NN khoảng 1,3 điểm % trong 17 năm, so với ngân hàng cùng division, cùng tỷ trọng và cùng mức nhiệt nền ban đầu.
- Cùng chiều với việc ngân hàng rút dần khỏi nông nghiệp ở nơi nóng lên, nhưng chưa thể đọc là nhân quả:
  - Chỉ tính ngân hàng sống sót (48% đã rời mẫu: sáp nhập, đóng cửa hay hết là ngân hàng cộng đồng).
  - ΔH chứa cả các cú sốc thực tế 2007–2024 (hạn hán 2011–12), nên không thuần là xu hướng.
  - Nóng lên tương quan không gian mạnh, nên SE cụm bang có thể quá lạc quan; không có suy luận hoán vị.
  - Thay đổi cơ cấu nông nghiệp theo vùng có thể trùng với vùng nóng lên.
  - Mới chỉ chạy một đặc tả.

**Kết luận: dựng được thước đo; tín hiệu ban đầu có ý nghĩa nhưng dễ nhiễu.** Nếu đi tiếp cần ba việc:
- Viết kế hoạch trước.
- Dùng suy luận dựa trên vị trí: ví dụ hoán vị độ dốc giữa các hạt cùng mức nhiệt nền, hoặc SE Conley.
- Xử lý sống sót: cận Lee, hoặc dùng khối lượng cho vay của cả ngân hàng kế thừa qua sáp nhập.

---

## Tóm tắt khả thi

| Mục | Dữ liệu | N | Kết quả nhanh | Kết luận |
|---|---|---|---|---|
| 1. Khối lượng tín dụng NN | panel_v3 + phase1 theo quý (cục bộ, khớp hash) | 78–99 nghìn NH–năm | Dư nợ NN −0,26 (p 0,001) trong năm nóng, tập trung Q3, phục hồi một phần năm sau. Q1 NN không có ý nghĩa, lead sạch. Tổng dư nợ có lead hỏng (−0,19, p 0,035) | **Khả thi**; dùng dư nợ NN, không dùng tổng dư nợ |
| 2. Bảo hiểm RMA | 44 zip 2001–2022 cục bộ (đã dời); thiếu cấu trúc đơn vị | 59.634 hạt–năm, 2.939 hạt | FB2008: trợ cấp +2,8 điểm %, ≥ 75% +9 điểm % năm 2009, có liều cấp hạt (tương quan 0,35 với ngô + đậu tương) nhưng lẫn chu kỳ giá. FB2014: không có dịch chuyển | **FB2008 yếu nhưng có thể dùng; FB2014 không** |
| 3. Chênh lệch dài hạn | heat_county_year + footprint 2006 + phase1 | 6.762 NH (3.521 sống sót) | β(ΔH) = −10,3 (SE 2,8): +1 SD nóng lên ứng với −1,3 điểm % tỷ trọng NN | **Dựng được; tín hiệu thăm dò, nhiễu lớn** |

**Việc cần người dùng hoặc nhóm quyết** (chưa làm):
- Tải tệp `sobtpu` của RMA nếu muốn đo kênh enterprise unit.
- Cách khôi phục đường dẫn RMA cho code đóng băng.
- Viết kế hoạch trước cho mục 1 (theo quý) và mục 3 nếu đi tiếp.
