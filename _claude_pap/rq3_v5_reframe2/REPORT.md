# RQ3 "ai trả" — đợt J01–J09 (làm sau, 18/12/2026)

**Mọi phân tích ở đây là làm sau**, trừ J07 (kế hoạch viết và băm trước khi chạy). Kết quả xấu và lỗi được ghi đầy đủ.

**Quy tắc đã giữ:**
- Không sửa hay di chuyển tệp gốc, kết quả cũ hay code đóng băng; không mở tệp dataless; không commit.
- Code: `rq3_v5_reframe2/J0x_*.py`, lõi dùng chung `rf2.py`. Số: `out/J0x/`. Dữ liệu RMA tải mới: `rma_download/`.

**Thiết kế ngân hàng (v4):** V3Design qua lớp D5 (đã kiểm trùng V3Design ≤ 8·10⁻¹⁷): FE ngân hàng + division×năm, mưa, kiểm soát t−1, năm×{FS10, z}. Hoán vị năm thời tiết, R = 1000, seed v3 20261115 (trừ khi ghi khác). CI90 = θ ± 1,645·sd·max(1, κ).

**Đơn vị** (dùng nhất quán trong tệp này):
- **σ thô** (ngân hàng) = 234,8 ngày–độ GDD > 29°C mùa vụ, tức SD giữa các ngân hàng của mức nhiệt.
- **σ phần dư** = SD của H sau FE ngân hàng + division×năm, khoảng 0,21σ thô (0,208–0,218 tuỳ mẫu).
- Ở cấp hạt: σ thô hạt = 232,7 ngày–độ; σ phần dư hạt (sau FE hạt + division×năm + mưa) = 0,174σ thô (cân) hoặc 0,185 (không cân).
- **β2** là hệ số của H×FS10: chênh lệch giữa hai ngân hàng cách nhau 10 điểm % FarmShare_pre (tương đối).
- **FS25** = ngân hàng FarmShare 25% (FS10 = 2,5). "Tuyệt đối ở FS25" = β1 + 2,5·β2 (so với không có cú sốc, với z = 0). "Chênh FS25 so với FS0" = 2,5·β2.

---

## J01. Tỷ lệ bù ρ theo cửa sổ (`out/J01/J01_offset_windows.csv`)

**Đặc tả:**
- Hệ chung, một bộ hoán vị năm của nhiệt hạt (R = 1000, seed 20261115).
- FE hạt + division×năm, mưa z và z²; cân theo doanh thu gốc 2001–05 hoặc không cân.
- **Mẫu chung cho cả ba cửa sổ:** năm sốc 2006–2020, 37.746 hạt–năm. Thêm dòng đối chiếu trên mẫu R3 (2006–2021, 40.914).
- ρ = β_I / (−β_R), với β_R là phản ứng của doanh thu (cộng dồn qua cửa sổ, lần doanh thu gốc). CI là tập Fieller theo hoán vị: {ρ0: p(|β*_I + ρ0·β*_R|) > α}.
- **Quy ước dấu:** β_R < 0 khi doanh thu giảm, nên ρ > 0 là bù một phần. corr(β*_I, β*_R) < 0, tương đương corr(β*_I, −β*_R) > 0 với cùng độ lớn.

| Cân | Cửa sổ | Bồi thường | β_R (σ thô hạt) | β_R (σ phần dư) | ρ | CI90 | rộng | CI95 | rộng | corr(β*_I, β*_R) | F hoán vị (first stage) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| cân | t | hạn–nhiệt | −0,172 | −0,030 | **0,80** | [0,56; 1,41] | 0,85 | [0,52; 1,68] | 1,16 | −0,38 | 12,6 |
| cân | t | mọi NN | −0,172 | −0,030 | 0,89 | [0,63; 1,56] | 0,93 | [0,58; 1,87] | 1,29 | −0,42 | 12,6 |
| cân | t..t+1 | hạn–nhiệt | −0,372 | −0,065 | **0,41** | [0,27; 0,65] | 0,38 | [0,25; 0,72] | 0,47 | −0,35 | 18,8 |
| cân | t..t+1 | mọi NN | −0,372 | −0,065 | 0,46 | [0,32; 0,70] | 0,38 | [0,29; 0,78] | 0,49 | −0,42 | 18,8 |
| cân | t..t+2 | hạn–nhiệt | −0,502 | −0,087 | **0,33** | [0,20; 0,54] | 0,35 | [0,18; 0,60] | 0,42 | −0,32 | 18,3 |
| cân | t..t+2 | mọi NN | −0,502 | −0,087 | 0,37 | [0,23; 0,58] | 0,34 | [0,21; 0,64] | 0,43 | −0,38 | 18,3 |
| không cân | t | hạn–nhiệt | −0,222 | −0,041 | 0,81 | [0,61; 1,21] | 0,60 | [0,58; 1,34] | 0,76 | −0,52 | 19,3 |
| không cân | t | mọi NN | −0,222 | −0,041 | 1,82 | [1,09; 3,08] | 2,00 | [0,95; 3,42] | 2,46 | −0,22 | 19,3 |
| không cân | t..t+1 | hạn–nhiệt | −0,415 | −0,077 | 0,48 | [0,34; 0,70] | 0,36 | [0,32; 0,75] | 0,44 | −0,50 | 21,4 |
| không cân | t..t+1 | mọi NN | −0,415 | −0,077 | 1,28 | [0,65; 2,17] | 1,52 | [0,56; 2,42] | 1,86 | −0,24 | 21,4 |
| không cân | t..t+2 | hạn–nhiệt | −0,513 | −0,095 | 0,44 | [0,29; 0,67] | 0,39 | [0,26; 0,74] | 0,48 | −0,52 | 15,9 |
| không cân | t..t+2 | mọi NN | −0,513 | −0,095 | 1,60 | [0,88; 2,72] | 1,84 | [0,76; 3,08] | 2,31 | −0,30 | 15,9 |
| *đối chiếu R3, cân* | t..t+1 | hạn–nhiệt | −0,358 | −0,062 | 0,41 | [0,26; 0,67] | 0,41 | [0,24; 0,76] | 0,52 | −0,34 | 18,0 |

**Đọc:**
- ρ phụ thuộc mạnh vào cửa sổ: 0,80 (chỉ năm t), 0,41 (t..t+1), 0,33 (t..t+2), theo bản cân và hạn–nhiệt.
  - Nguyên nhân: doanh thu tiếp tục giảm ở t+1 và t+2 (β_R tích luỹ từ −0,17 lên −0,50), trong khi bồi thường gần như chỉ phát sinh ở năm vụ t.
  - Năm t riêng lẻ còn lệch thời điểm: năm vụ của RMA so với năm dương lịch của BEA.
- **Đơn vị cú sốc:**
  - First stage theo σ phần dư: một cú sốc 1σ phần dư (0,174σ thô hạt ≈ 40 ngày–độ) làm doanh thu hai năm giảm 6,5% doanh thu gốc.
  - Theo σ thô: giảm 37%.
  - ρ không phụ thuộc đơn vị nhiệt.
- Bản không cân của "mọi nguyên nhân" bị chi phối bởi các hạt có doanh thu gốc nhỏ (ρ > 1, CI rất rộng); không nên dùng làm số chính.

---

## J02. Con số "≤ 1,1 USD trên 100 USD doanh thu mất" (`out/J02/`)

**Công thức:**
- **Nguồn của b:** tập AR 90% của b trong bước 3 của rq3_v5_posthoc, **không phải** CI90 của C1.
- **Mô hình:** y = NCOc_h6 (NCO cộng dồn t..t+6, điểm % tổng dư nợ t−1). D = FS10·R, với R = ln(TB doanh thu trồng trọt t, t+1 của footprint) − ln(doanh thu gốc 2001–05), tính bằng log-điểm.
- **Đơn vị của tập AR:** b đo Δy (điểm % tổng dư nợ t−1) trên 1 đơn vị FS10 × 1 log-điểm doanh thu.
  - Tập AR 90% = [−0,125; 0,435], lưới [−1; 1] bước 0,005, trên mẫu 57.778.
  - Các thành phần: θ_C1 trên mẫu này = −0,0158 (sd 0,0183); π2 = −0,131 (sd 0,036; F hoán vị 12,9).
- **Quy đổi:** ngân hàng FarmShare f có dư nợ NN = f·TL; doanh thu của người vay = k·dư nợ NN.
  - USD NCO thêm / 100 USD doanh thu mất = 10·(−b)·(−ln(1−L)) / (L·k).
  - Kết quả **không phụ thuộc f**: FS25 chỉ là ví dụ. Dùng L = 10%.
- **k** = doanh thu trồng trọt BEA của hạt, phân cho ngân hàng theo trọng số tiền gửi, trên mỗi USD dư nợ NN (đất NN + vay SX NN, t−1) của **các ngân hàng cộng đồng** trong hạt.
  - Trung vị 1,20 trên 6.888 ngân hàng–năm có FS 20–30%, 2006–2019; phân vị 25%/75% là 0,61 / 2,16.
  - Vì bỏ qua các bên cho vay khác (Farm Credit System, ngân hàng lớn), k bị phóng đại, nên số USD là cận dưới của cận.

| Nguồn cận bất lợi của b | b | Tính bất định của π2 | USD / 100 (k trung vị 1,20) | k p25 / p75 |
|---|---|---|---|---|
| **Tập AR 90% (đã báo)** | 0,125 | có | **1,10** | 2,15 / 0,61 |
| Wald: cận trên CI90 của θ_C1 trên mẫu pass-through / \|π2\| | 0,109 | không | 0,96 | 1,89 / 0,53 |
| Wald: cận trên CI90 của C1 v4 (0,0186) / \|π2\| | 0,142 | không | 1,25 | 2,45 / 0,70 |
| Wald: cận trên CI90 của **C1 bỏ dòng rò rỉ** (0,0278) / \|π2\| | 0,213 | không | **1,87** | 3,66 / 1,04 |

**Các số được hỏi:**
- **C1 bỏ dòng rò rỉ:** θ = +0,0006, CI90 [−0,0266; 0,0278], p 0,98, n = 52.507 (điểm % tổng dư nợ t−1, trên 1σ thô × FS10).
- **NCO phi NN (R5), điểm % dư nợ phi NN t−1, trên 1σ thô × FS10:**

| Horizon | β2 | CI90 | p | n |
|---|---|---|---|---|
| h0 | +0,005 | [−0,005; 0,016] | 0,42 | 68.998 |
| h2 | −0,018 | [−0,040; 0,004] | 0,18 | 59.018 |
| h6 | −0,013 | [−0,061; 0,035] | 0,68 | 38.375 |

**Đọc:**
- "≤ 1,1 USD" là cận dựa trên AR với k trung vị. Đổi nguồn cận thì con số chạy từ 0,96 đến 1,87 USD (k trung vị), và từ 0,5 đến 3,7 USD theo khoảng phân vị của k.
- Bản bỏ dòng rò rỉ cho cận cao nhất. Nên báo dạng khoảng (khoảng 1–2 USD), không báo một con số.

---

## J03. +0,559 là gì; tác động tuyệt đối ở FS25 (`out/J03/J03_absolute.csv`)

**+0,559 = θ(β1) + 2,5·θ(β2)** cho C4: tác động tuyệt đối ở ngân hàng FS25 (với z = 0) của +1σ thô.
- **+0,44 (bài v4)** = 2,5·β2 = 2,5 × 0,1753 = 0,438: chênh lệch giữa FS25 và FS0.
- Phần khác nhau là **β1 = +0,121** (tác động ở FS = 0, p 0,53).
- z = 0 gần trung bình mẫu (TB z trong mẫu C4: −0,04 / +0,05 / +0,04).

**Kiểm định danh:** P1 (lãi suất) dựng lại **không cần tệp 07**, từ tệp RI 12 (cục bộ) cộng số theo quý của phase1, theo đúng công thức `run_p2`. Kết quả khớp tuyệt đối p2_results: n 38.016, θ 0,014208, p 0,4046.

| Biến (đơn vị) | β2 (p) | Chênh FS25 − FS0 = 2,5·β2 [CI90] | β1 ở FS0 (p) | **Tuyệt đối FS25 = β1 + 2,5·β2** [CI90] (p) |
|---|---|---|---|---|
| C1 NCO cộng dồn 7 năm (điểm % TL t−1) | −0,012 (0,54) | −0,030 [−0,106; 0,047] | +0,087 (0,42) | +0,057 [−0,077; 0,191] (0,47) |
| C4 Δ thanh khoản (điểm % TS) | +0,175 (0,002) | +0,438 [0,248; 0,628] | +0,121 (0,53) | **+0,559 [0,266; 0,851] (0,001)** |
| Lãi suất vay SX NN t−1→t+1 (điểm %/năm) | +0,014 (0,40) | +0,036 [−0,034; 0,105] | −0,015 (0,85) | +0,021 [−0,094; 0,135] (0,75) |
| C5 = Δ dư nợ NN t−1→t+2 (điểm % TL t−1) | −0,144 (0,35) | −0,360 [−0,98; 0,26] | −0,005 (0,98) | −0,365 [−1,08; 0,35] (0,39) |
| Δ dư nợ NN t−1→t (điểm % TL t−1) | −0,260 (0,001) | −0,649 [−0,918; −0,381] | +0,058 (0,60) | **−0,591 [−0,892; −0,291] (0,001)** |
| Tăng trưởng log dư nợ NN h0 (%) | −0,664 (0,018) | −1,66 [−2,81; −0,51] | −0,454 (0,69) | **−2,11 [−3,51; −0,71] (0,007)** |
| Δ tỷ trọng cho vay NN h0 (điểm %) | −0,118 (0,001) | −0,295 [−0,432; −0,157] | +0,128 (0,10) | −0,167 [−0,345; 0,011] (0,10) |

**Đọc:**
- Khi nói "ngân hàng FS25 so với không cho vay NN" thì dùng 2,5·β2. Khi nói "ngân hàng FS25 khi trời nóng so với khi không nóng" thì dùng β1 + 2,5·β2. Hai số chỉ trùng nhau nếu β1 = 0.
- Tác động tuyệt đối có κ 1,08–1,12, nên CI bị nới.
- Với tỷ trọng NN, tác động tuyệt đối không còn ý nghĩa (p 0,10), vì β1 dương: tỷ trọng NN của ngân hàng không làm nông cũng nhích lên.

---

## J04. "Ngăn kéo": thành phần dư nợ NN, quá hạn, TDR (`out/J04/J04_results.csv`)

**Quy ước:** h = 0..3 là thay đổi luỹ kế t−1 → t+h. Lead h = −k là thay đổi một năm trong năm t−k. β2 trên 1σ thô × FS10.

| β2 (p) | h = −3 | h = −2 | h = −1 | h = 0 | h = 1 | h = 2 | h = 3 |
|---|---|---|---|---|---|---|---|
| Tăng trưởng log vay SX NN, RCON1590 (%) | +0,14 (0,72) | −0,13 (0,75) | −0,28 (0,49) | **−0,98 (0,019)** | −0,36 (0,56) | −0,39 (0,62) | +0,16 (0,87) |
| Tăng trưởng log vay đất NN, RCON1420 (%) | −0,63 (0,074) | −0,17 (0,59) | −0,06 (0,86) | −0,07 (0,80) | +0,31 (0,48) | +0,16 (0,78) | −0,33 (0,64) |
| Δ 1420/(1420+1590) (điểm %) | −0,14 (0,093) | −0,01 (0,95) | −0,06 (0,54) | +0,14 (0,080) | +0,02 (0,87) | +0,06 (0,71) | −0,12 (0,42) |
| Δ (quá hạn 30–89 + ngừng dồn tích) vay SX NN (điểm % TL t−1) | — | — | — | +0,002 (0,49) | +0,004 (0,40) | +0,005 (0,30) | +0,007 (0,23) |

**KHÔNG làm được:**
- **TDR NN** và **tỷ lệ ngân hàng–năm có TDR NN > 0**: biến chỉ có trong tệp 07 (hỏng); phase1 không có cột TDR. Bản thân v4 ghi TDR chỉ có 2011–2023 và đổi định nghĩa từ 2023.
- **Quá hạn 30–89 tách riêng** của vay SX NN và các **lead** của nó: cũng nằm trong tệp 07.
  - Dòng cuối của bảng suy từ PDNAag và PDNAfl của panel_v3, nên gộp cả quá hạn 30–89 và ngừng dồn tích, không có lead.
  - Mẫu bị chọn theo ngưỡng báo cáo (n 39.918–50.583).

**Đọc:**
- Mức giảm dư nợ NN trong năm nóng nằm ở **vay SX NN** (−0,98% log, p 0,019; ngân hàng FS25 khoảng −2,5% so với FS0). Vay đất NN không đổi.
- Vì vậy tỷ phần đất NN trong sổ NN nhích lên (+0,14 điểm %, p 0,08).
- Lead của vay SX NN sạch. Lead h = −3 của vay đất và của tỷ phần có p 0,07–0,09, là dấu hiệu yếu.
- Quá hạn và ngừng dồn tích của vay SX NN không tăng (cận trên CI90 ở h3 là 0,017 điểm % TL).

---

## J05. Kiểu Vollmar & Wening (`out/J05/`)

**Đặc tả:**
- NPL_t / dư nợ_{t−1}, điểm %. NPL = quá hạn ≥ 90 ngày + ngừng dồn tích toàn ngân hàng (`npl_amount_kusd` của phase1). TB 1,51; SD 2,01; winsor 1/99.
- Nhiệt: số ngày Tmax > 30°C trong năm t−1 (heat_county_year `days_gt30_year`), ngày thô; TB 63; SD thô 45; SD phần dư 7–10 ngày.
- Mẫu 97.525 ngân hàng–năm 2007–2024.
- p hoán vị: năm thời tiết t−1, R = 1000. Thêm SE cụm theo ngân hàng và theo bang (J05b), để giống cách suy luận thường gặp.
- **Lỗi đã sửa:** lần chạy đầu dùng `past_due_90_kusd + nonaccrual_kusd`. Hai cột này chỉ có từ 2017, nên mẫu chỉ còn 2017–2024 (36.071) và bước "bỏ 2008–11" không bỏ được gì. Đã thay bằng `npl_amount_kusd` (đủ 2005–2025) và chạy lại toàn bộ.

| Bước | β trên 10 ngày (điểm % dư nợ) | p hoán vị | SE cụm NH (p) | SE cụm bang (p) | n |
|---|---|---|---|---|---|
| S0 kiểu V&W: FE NH + năm, hạt trụ sở | **+0,020** | 0,53 | 0,005 (**<0,001**) | 0,010 (**0,038**) | 97.525 |
| S1 FE division×năm | +0,007 | 0,62 | 0,007 (0,29) | 0,014 (0,61) | 97.525 |
| S2 + nhiệt footprint | +0,002 | 0,89 | 0,007 (0,72) | 0,016 (0,88) | 97.525 |
| S3 + bỏ 2008–2011 | **−0,024** | 0,070 | 0,007 (0,001) | 0,011 (0,026) | 72.084 |
| S4 + ×FS10 (bỏ 2008–11): β(nhiệt×FS10) | −0,012 | 0,33 | | | 72.084 |
| S4b ×FS10, giữ 2008–11: β(nhiệt×FS10) | +0,011 | 0,36 | | | 97.525 |
| S0b kiểu V&W, bỏ 2008–11 | −0,038 | 0,17 | 0,005 (<0,001) | 0,011 (0,001) | 72.084 |

**Đọc:**
- **Hệ số "mất" ở bước S1.** Đổi FE năm sang FE division×năm làm hệ số nhỏ đi khoảng 65% và mất ý nghĩa, kể cả với SE cụm.
- Ngay ở S0, hoán vị năm (p 0,53) cho thấy SE cụm ngân hàng quá hẹp (khoảng 6 lần): cú sốc nhiệt chung cho cả vùng trong cùng năm, nên cụm ngân hàng không nắm được tương quan đó.
- Dấu dương của S0 dựa vào 2008–2011. Bỏ những năm này thì hệ số đổi sang âm.
- Thêm ×FS10 không cho thấy ngân hàng NN có NPL tăng.

---

## J06. Vì sao tổng dư nợ có xu hướng trước (−0,32) (`out/J06/`)

**Phân tách** dòng một năm t−2 → t−1 (trước cú sốc), điểm % tổng dư nợ t−2, trên mẫu chung 99.149:
- Mục không được báo tính là 0, vì mã Call Report đổi theo năm.
- Nhóm "khác" là phần còn lại, nên các nhóm cộng đúng bằng tổng dư nợ.

| Thành phần | β2 (p) |
|---|---|
| Tổng dư nợ | **−0,402 (0,019)** |
| Dư nợ NN | +0,007 (0,93) |
| Dư nợ phi NN | **−0,370 (0,013)** |
| … nhà ở (1–4, junior, HELOC, multifamily) | −0,126 (0,024) |
| … xây dựng | −0,070 (0,036) |
| … BĐS thương mại (nonfarm nonres) | −0,114 (0,037) |
| … C&I | −0,087 (0,031) |
| … tiêu dùng | −0,030 (0,038) |
| … khác (phần còn lại) | +0,043 (0,009) |

**Độ vững của lead** LTL_m1 (100·Δln tổng dư nợ t−2 → t−1):

| Đặc tả | β2 (p) | n |
|---|---|---|
| base | −0,318 (0,027) | 99.149 |
| + khối nhiệt t−1 và t−2 (t ≥ 2008): hệ số của t | −0,307 (0,056) | 92.444 |
| … hệ số của t−1 / t−2 | −0,448 (0,006) / +0,249 (0,14) | |
| + xu hướng tuyến tính riêng từng ngân hàng | −0,376 (0,004) | 99.149 |
| + kiểm soát tăng trưởng t−4 → t−2 | −0,248 (0,11) | 83.700 |
| bỏ West South Central | −0,350 (0,077) | 83.219 |
| **+ xu hướng nóng lên footprint (1981–2024) × FE năm** (nối R4) | **−0,133 (0,38)** | 93.545 |

Tác động năm t (h0), để đối chiếu:
- Tổng dư nợ: −0,546 (0,001); thêm kiểm soát tăng trưởng t−3 → t−1: −0,458 (0,001).
- **J06b: thêm xu hướng nóng lên × năm không đổi kết quả NN của R1** (cùng mẫu 91.878):

| Biến | Không kiểm soát | Có kiểm soát |
|---|---|---|
| Tỷ trọng NN | −0,116 | −0,119 (p 0,001) |
| log dư nợ NN | −0,71 | −0,61 (p 0,019) |
| log tổng dư nợ | −0,455 | −0,447 (p 0,001) |

**Đọc:**
- Xu hướng trước của tổng dư nợ nằm hoàn toàn ở phần phi NN, trải đều các nhóm. Nó không do lệch thời điểm (vẫn còn khi có xu hướng riêng và khi thêm khối nhiệt t−1, t−2).
- Phần lớn xu hướng trước biến mất khi kiểm soát xu hướng nóng lên dài hạn của footprint × năm (−0,32 → −0,13). Cách đọc: ngân hàng ở vùng nóng lên nhanh có quỹ đạo tăng trưởng tín dụng phi NN riêng theo năm, và quỹ đạo đó tương quan với H×FS10 năm t. Khớp với R4.
- Kiểm soát này không đổi kết quả NN năm t.
- Nhiệt t−1 có hệ số −0,45 trên dòng t−1: đây là tác động cùng kỳ của cú sốc năm trước, không phải xu hướng trước.

---

## J07. Xác nhận R1 trên mẫu ngoài 1995–2006 (kế hoạch viết trước)

**Khoá:**
- `J07_plan.md` và `J07_plan.sha256` ghi lúc 18/12 00:19:23, trước khi chạy lúc 00:19:30.
- Băm 8 tệp: kế hoạch, code, lõi, panel_e41, W_e41, G_e41, cr_1994_2004, phase1.
- `J07_run.py` tự kiểm hash trước khi chạy.

**Kết quả chính duy nhất:**
- β2 của Δ tỷ trọng cho vay NN t−1→t (điểm %, trên 1σ thô × FS10), năm sốc 1995–2006.
- Hoán vị năm 1995–2006, seed 20261116, R = 1000.

| θ | sd hoán vị | κ | CI90 | p_RI | n (NH) | Quyết định theo quy tắc viết trước |
|---|---|---|---|---|---|---|
| **−0,102** | 0,050 | 0,99 | [−0,184; −0,021] | **0,042** | 90.887 (10.439) | **XÁC NHẬN** (β < 0 và p ≤ 0,05) |

**Đọc:**
- Kết quả xác nhận ở mức sát ngưỡng (p 0,042). Độ lớn gần mẫu chính: −0,102 so với −0,118; z của hiệu là 0,26. Nhiệt dựng lại trùng cột gốc (sai khác 0).
- Đây là kết quả có kế hoạch viết trước **duy nhất** trong đợt này. Mọi kết quả khác là làm sau.

---

## J08. RMA (`out/J08/`)

**(a) Ánh xạ đường dẫn** (`J08_anh_xa_rma.csv`; không di chuyển tệp nào, không sửa code):
- 47 tệp (44 zip `colsom` và `sobcov` 2001–2022, `download_log.csv`, 2 tệp trong `docs/`) từ `~/Projects/nckh_data/external/rma/<tệp>` sang `~/Projects/NCKH NEU /nckh_data/external/rma/<tệp>`. Bảng có SHA-256 từng tệp.
- Không tệp nào còn ở đường cũ, không tệp nào dataless.
- Code đóng băng còn trỏ đường cũ: `scripts/_pap_common.py:19` (biến `RMA`, dùng bởi `10_process_rma.py` và run_p3) và `scripts/03_download_rma.py:11`.

**(b) Vì sao `sobtpu` 2012–2017 chỉ khoảng 2.300 hạt** (`J08_sobtpu_999.csv`): không phải lỗi đọc (mỗi zip có đúng một tệp; đủ 50 bang mọi năm). Từ năm 2012, RMA gộp các ô nhỏ (hạt × cây × loại × thực hành × đơn vị) vào mã 999 "All Other Counties" của bang:

| | 2010 | 2011 | **2012** | 2015 | 2017 | 2019 | 2021 | 2023 |
|---|---|---|---|---|---|---|---|---|
| Số hạt khác 999 | 2.628 | 2.657 | **2.293** | 2.313 | 2.306 | 2.321 | 2.351 | 2.424 |
| Số dòng 999 (diện tích mua thêm) | 543 | 581 | **4.784** | 5.306 | 6.082 | 6.549 | 7.059 | 6.952 |
| % diện tích mua thêm nằm ở 999 | 0,16% | 0,16% | **1,8%** | 2,4% | 5,2% | **9,0%** | 6,4% | 2,4% |

Hệ quả:
- τ_EU14 và mọi thước đo EU từ 2012 chỉ có cho khoảng 2.300 hạt.
- Tỷ lệ EU toàn quốc giảm từ 0,416 (2016) xuống 0,266 (2023). Phần giảm năm 2018–2019 có thể một phần do mã 999 (tăng lên 9%). Nhưng phần giảm năm 2020–2023 xảy ra khi tỷ lệ ở 999 đã giảm lại còn 2,4%, nên là **dịch chuyển thật**: trong diện tích mua thêm (gói cá nhân, khác 999), EU + EP giảm từ 0,41 (2017) xuống 0,27 (2023), OU tăng từ 0,47 lên 0,67, BU giảm từ 0,13 xuống 0,06. Mã EP không còn xuất hiện năm 2023. Nguyên nhân chưa kiểm.
- `sobcov` (cấp hạt × cây) không bị gộp như vậy (2.629–2.822 hạt mỗi năm).

**(c) Tải 2018–2023** (`rma_download/`, nhật ký SHA-256): **đủ** `sobtpu_2018`–`2023` và `sobcov_2023`.
- `sobtpu_2020` hỏng ở đợt đầu, tải lại thành công ở lần thứ hai.
- J08 đã chạy lại với đủ năm: sh75 có đến 2023 (0,850); τ đối chứng EU 2021–22 so với 2018–19 là +0,024 (SD 0,074; 2.123 hạt), gần bằng τ_EU14.

**(d) τ theo hạt × năm** (`J08_tau_hat_nam.parquet`: fips × năm 1995–2022, gồm acres, a75, aCAT, acres_bu, aEU, sh75, shCAT, shEU) và τ theo hạt (`J08_tau_hat.csv`):

| τ | Định nghĩa chính xác | Số hạt | TB | SD | p10 / p50 / p90 |
|---|---|---|---|---|---|
| **τ_ARPA (+0,19)** | TB(sh75, 2002–05) − TB(sh75, 1995–98); sh75 = diện tích có mức bao phủ ≥ 75% / tổng diện tích | 1.923 | **0,194** | 0,172 | 0,005 / 0,154 / 0,450 |
| **τ_EU08 (+0,25)** | shEU 2010 − shEU 2008; shEU = diện tích EU (mọi mã đơn vị bắt đầu bằng "E") / diện tích mua thêm (covcat A) | 1.926 | **0,252** | 0,190 | 0,007 / 0,242 / 0,510 |
| τ_EU14 | TB(shEU, 2015–16) − TB(shEU, 2013–14) | 2.064 | 0,029 | 0,064 | −0,028 / 0,023 / 0,098 |

Điều kiện chung cho cả ba τ:
- Đo theo diện tích (net reported acres, chỉ dòng 'Acres').
- Chỉ gói cá nhân: bỏ GRP, GRIP, AYP, ARP, STAX, SCO, ECO, HIP, PACE, MCO, FIP; với 2006–2010, khi thiếu tên gói thì bỏ theo mã gói vùng.
- Bỏ mã hạt 999.
- Chỉ giữ hạt có ≥ 5.000 acre trung bình ở cả hai cửa sổ.
- TB là TB **không cân** giữa các hạt.
- Hai số +0,19 và +0,25 của R2 được tái tính đúng tới 4 chữ số.

**Đọc:** τ_ARPA và τ_EU08 là hai thước đo phơi nhiễm chính sách cấp hạt dùng được: lớn, phân tán, có định nghĩa cố định. τ_EU14 nhỏ và bị ảnh hưởng bởi việc gộp mã 999 từ 2012.

---

## J09. Bảng mô tả, phân vị 90 theo khí hậu, Bảng 6.1 trên σ phần dư (`out/J09/`)

**(a) Bảng 1 mô tả** (`J09_bang1_mo_ta.csv`; trích):
- **Mẫu C4:** 97.526 ngân hàng–năm, 7.724 ngân hàng, 2007–2024.
  - FarmShare_pre: TB 14,7 điểm %, SD 19,6, p50 5,1, p90 45,4.
  - Nhiệt H: TB 1,06σ thô (250 ngày–độ), SD 1,00σ (234 ngày–độ), p10–p90 0,13–2,46σ.
  - SD phần dư của H: 0,21σ thô.
  - Tổng tài sản t−1: trung vị 168 triệu USD.
  - Tỷ lệ thanh khoản t−1: TB 0,322 (tỷ lệ 0–1).
- **Outcome C1–C5:** như Bảng 3.1 của v4 (khớp tới 3 chữ số).
- **Biến mới** (TB, SD): R1 SHR_h0 0,059 và 2,05; LAG_h0 4,80 và 34,9; LTL_h0 5,53 và 12,5; P1 −0,131 và 1,71.
- **Hạt:** 51.833 hạt–năm. Doanh thu / gốc: TB 1,95. Bồi thường hạn–nhiệt / doanh thu gốc: TB 0,059, p50 0,004.

**(b) Phân vị 90 theo khí hậu 1981–2005 của chính footprint** (mẫu C4; `J09_p90.json`):
- 14,6% ngân hàng–năm 2007–2024 có H vượt p90 riêng (kỳ vọng 10% nếu khí hậu không đổi).
- Tập trung ở 2012 (56%), 2011 (39%), 2010 (30%), 2022 (28%). Các năm 2008, 2013–2015 gần 0%.
- p90 − TB khí hậu riêng: trung vị 0,385σ thô (khoảng 90 ngày–độ), tức **1,83σ phần dư**. SD khí hậu riêng (trung vị) là 0,31σ thô.
- Cấp hạt: 16,2% hạt–năm vượt p90 riêng; p90 − TB khoảng 93 ngày–độ.

**(c) Bảng 6.1 của v4 tính lại trên σ phần dư với CI đảo kiểm định** (đầu bất lợi của CI90, ngân hàng FS25 so với FS0, tức 2,5·β2):

| Thống kê (đơn vị) | Đầu bất lợi CI90 đảo kiểm định | (v4, CI có κ) | FS25, 1σ thô: đảo (v4) | σ phần dư của mẫu | **FS25, 1σ phần dư, đảo** | (v4: cú sốc 0,21) |
|---|---|---|---|---|---|---|
| C1 NCO cộng dồn 7 năm (điểm % dư nợ) | 0,0209 | 0,0186 | 0,052 (0,047) | 0,208 | **0,011** | 0,010 |
| C2 dự phòng muộn − sớm (điểm % dư nợ) | 0,0084 | 0,0075 | 0,021 (0,019) | 0,218 | **0,0046** | 0,0039 |
| C3 quá hạn sớm đất NN (điểm % dư nợ) | 0,0042 | 0,0040 | 0,010 (0,010) | 0,211 | **0,0022** | 0,0021 |
| Lãi suất vay SX NN (điểm %/năm) | 0,0418 | 0,0420 | 0,105 = 10,5 bp (10,5 bp) | 0,213 | **2,2 bp** | 2,2 bp |
| Nợ xấu vay SX NN, đợt hai năm | — | 0,074 | — (0,185) | — | **không chạy lại được** (biến trong tệp 07 hỏng) | 0,039 |

- R đảo kiểm định: 2000 cho C1–C3 (rq3_v5_posthoc), 1000 cho lãi suất (job J03).

**Đọc:**
- Trên σ phần dư, các cận bất lợi nhỏ khoảng 5 lần so với bản 1σ thô.
- CI đảo kiểm định rộng hơn bản v4 2–12%, nhưng không đổi kết luận nào của Bảng 6.1.
- "Một cú sốc p90 theo khí hậu riêng" ứng với khoảng 1,8σ phần dư, tức khoảng 0,39σ thô. Đây là thước đo cú sốc dễ hiểu hơn cho bài.

---

## Lỗi, giới hạn, cần quyết

- **Chặn bởi tệp 07 hỏng:**
  - TDR NN và tỷ lệ có TDR.
  - Quá hạn 30–89 tách riêng của vay SX NN (J04).
  - Nợ xấu vay SX NN (P2) trong Bảng 6.1 (J09).
  - Riêng P1 (lãi suất) đã dựng lại được mà không cần 07.
- **Lỗi đã sửa trong đợt:**
  - J05 dùng cột NPL chỉ có từ 2017; đã thay và chạy lại.
  - J06 `dec` lỗi vì mẫu chung rỗng (thành phần dư nợ đổi mã theo năm); đã sửa định nghĩa nhóm và chạy lại.
  - J05_vw.py được thêm khối `__main__` sau lần chạy (chỉ đổi cấu trúc, không đổi phép tính).
- **Chưa giải quyết:**
  - Đường dẫn RMA trong code đóng băng (cần Hdang quyết; không sửa).
  - Tin nhắn cho phiên trưởng nhóm không gửi được trong đợt trước (yêu cầu thiết bị tin cậy).
