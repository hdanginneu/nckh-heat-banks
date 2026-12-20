# RQ3, câu hỏi mới: "Khi trời nóng làm nông dân mất tiền, ai trả: nông dân, ngân hàng hay người đóng thuế?" — R1–R5 (làm sau, 17/12/2026)

**Mọi phân tích ở đây là làm sau và thăm dò.** Không có kế hoạch viết trước.

**Quy tắc đã giữ:**
- Chỉ đọc tệp gốc; không sửa code đóng băng (kể cả đường dẫn RMA cũ trong `_pap_common.py:19`); không đổi gì trên OneDrive; không mở tệp dataless; không commit.
- Mọi đầu ra nằm trong `_claude_pap/rq3_v5_reframe/`:
  - Code: `credit.py`, `credit2.py`, `rma.py`, `rma2.py`, `ledger.py`, `longdiff.py`, `longdiff2.py`, `r5.py`.
  - Số: `out/`.
  - Dữ liệu RMA tải mới: `rma_download/`.

**Thiết kế cấp ngân hàng** (R1, R5): như v4, gồm V3Design (FE ngân hàng + division×năm, mưa, kiểm soát, năm×{FS10, z}), hoán vị năm thời tiết với seed v3 20261115, CI90 = θ ± 1,645·sd·max(1, κ). Đơn vị: +1σ nhiệt (234,8 ngày–độ) × FarmShare +10 điểm %.

---

## R1. Lượng tín dụng (R = 1000; `out/R1_results.csv`, `out/credit_results.csv`)

**Outcome** (mức năm lấy từ Call Report E41 cho 1994–2004 và phase1 cho 2005–2025; mối nối 2004/2005 không có bước nhảy):
- LAG = tăng trưởng log dư nợ NN (đất NN + vay SX NN), %.
- SHR = tỷ trọng cho vay NN, điểm %.
- LTL = tăng trưởng log tổng dư nợ, %.
- Với h = 0..3: thay đổi luỹ kế từ t−1 đến t+h.
- Với lead h = −1..−3: thay đổi **một năm** trong năm t+h. Nhiệt năm t không thể gây ra thay đổi này.

| β2 (p) | h = −3 | h = −2 | h = −1 | h = 0 | h = 1 | h = 2 | h = 3 |
|---|---|---|---|---|---|---|---|
| LAG (%) | −0,32 (0,28) | −0,27 (0,34) | −0,14 (0,64) | **−0,66 (0,018)** | −0,09 (0,83) | −0,31 (0,55) | −0,31 (0,64) |
| SHR (điểm %) | −0,068 (0,075) | +0,002 (0,94) | +0,013 (0,70) | **−0,118 (0,001)** | −0,038 (0,47) | −0,050 (0,47) | −0,051 (0,55) |
| LTL (%) | −0,11 (0,48) | −0,06 (0,62) | **−0,32 (0,027)** | **−0,55 (0,001)** | −0,35 (0,11) | −0,36 (0,15) | −0,08 (0,76) |

**Lead của cú sốc** (outcome ở h = 0 trên khối nhiệt t−1, t, t+1 cùng lúc, một π chung, t ≤ 2023):

| β2 (p) | nhiệt t−1 | nhiệt t | nhiệt t+1 (placebo) |
|---|---|---|---|
| LAG | +0,51 (0,081) | −0,77 (0,009) | −0,16 (0,59) |
| SHR | +0,094 (0,015) | −0,144 (0,001) | +0,032 (0,40) |
| LTL | +0,16 (0,28) | −0,55 (0,001) | −0,23 (0,11) |
| Tổng dư nợ / TS, Q4 (mức; `credit.py`) | +0,073 (0,47) | −0,350 (0,001) | **−0,189 (0,035)** |

**Theo quý** (log, luỹ kế từ Q4 năm t−1; mùa nhiệt là tháng 4–9, nên Q1 nằm trước cú sốc):

| | Q1 | Q2 | Q3 | Q4 |
|---|---|---|---|---|
| Dư nợ NN, chỉ khối t | −0,17 (0,25) | −0,37 (0,049) | −0,73 (0,002) | −0,70 (0,013) |
| Dư nợ NN, mô hình chung: hệ số t (t−1; t+1) | **−0,31 (0,040)** (+0,64, p 0,001; +0,08, p 0,62) | −0,44 (0,026) | −0,82 (0,002) | −0,82 (0,007) |
| Tỷ trọng NN, mô hình chung: hệ số t | −0,033 (0,22) | −0,065 (0,028) | −0,139 (0,001) | −0,152 (0,001) |
| Tổng dư nợ, mô hình chung: hệ số t (t+1) | −0,15 (0,030) (+0,03, p 0,71) | −0,30 (0,001) | −0,54 (0,001) | −0,52 (0,001) (−0,19, p 0,18) |

**Tóm tắt:**
- **Ngân hàng cắt cho vay NN trong năm nóng.**
  - Dư nợ NN tăng chậm hơn 0,66% (khoảng −1,7% ở ngân hàng FarmShare 25%); tỷ trọng NN giảm 0,12 điểm % (−0,29 ở FS 25%).
  - Mức giảm tập trung ở Q2–Q3. Năm sau phục hồi khoảng một nửa (hệ số t−1 dương). Từ h1 đến h3 không còn ý nghĩa.
- **Với dư nợ NN, không thấy xu hướng trước.**
  - Lead nhiệt t+1 bằng 0 (p ≥ 0,40) và lead outcome không có ý nghĩa.
  - Tuy vậy, ba lead outcome của LAG đều âm (tổng −0,73, sd lớn), nên chưa loại trừ được một xu hướng trước nhỏ. Lead h = −3 của tỷ trọng có p 0,075.
- **Q1 là vấn đề thời điểm, không phải xu hướng trước.**
  - Riêng với log dư nợ NN, Q1 chỉ hiện ra (−0,31, p 0,04) khi đã kiểm soát nhiệt năm trước, vì khoản phục hồi của cú sốc năm trước (+0,64) che mất nó. Lead vẫn sạch.
  - Cách đọc hợp lý: thông tin đầu vụ (ví dụ khô hạn đầu xuân, vay vốn lưu động lúc gieo trồng), không phải xu hướng trước. Dữ liệu năm không tách thêm được.
- **KẾT QUẢ XẤU: tổng dư nợ có xu hướng trước.**
  - Lead outcome h = −1 là −0,32 (p 0,027); lead nhiệt t+1 là −0,23 (p 0,11 theo năm) và −0,19 (p 0,035 ở Q4, tính theo mức).
  - Placebo lead hỏng −0,190 trước đây là xu hướng trước của phần dư nợ phi NN, không phải lệch thời điểm. Không dùng tổng dư nợ hay dư nợ phi NN làm tác động của nhiệt.

---

## R2. RMA (`out/R2_*.csv`)

**Dữ liệu:**
- **Thư mục thô (đã dời lúc 21:57):** `~/Projects/NCKH NEU /nckh_data/external/rma/`, gồm `colsom_2001–2022.zip` (Cause of Loss, 30 cột: hạt × cây × gói × giai đoạn × nguyên nhân × tháng; liability, phí, trợ cấp, bồi thường) và `sobcov_2001–2022.zip` (Summary of Business, 28 cột: hạt × cây × gói × loại bao phủ × mức bao phủ; số hợp đồng, đơn vị, diện tích, liability, phí, trợ cấp, bồi thường).
- **Tải mới vào `rma_download/`** (17/12, từ www.rma.usda.gov/sites/default/files/information-tools/, nguồn công khai, SHA-256 ở `download_log.csv`, 81 MB):
  - `sobcov_1995–2000.zip` (28 cột).
  - `sobtpu_2006–2017.zip` (27 cột: hạt × cây × gói × mức bao phủ × loại × thực hành canh tác × **cấu trúc đơn vị** OU/BU/EU/WU, từ 2015 thêm EP = EU tách theo tưới; diện tích, liability, phí, trợ cấp, bồi thường).
- Mỗi năm có 2.629–2.822 hạt trong sobcov. sobtpu 2012–2017 chỉ có khoảng 2.300 hạt (so với khoảng 2.640 các năm trước); **chưa rõ lý do**, nên xem lại trước khi dùng.

**Phân tán giữa các hạt** (theo diện tích, chỉ gói cá nhân; hạt có ≥ 5.000 acre):

| Cửa sổ | Biến | Số hạt | TB trước → sau | Δ TB (SD) | p10 / p50 / p90 | Tỷ lệ hạt Δ > 10 điểm % | Tương quan với tỷ trọng ngô + đậu tương |
|---|---|---|---|---|---|---|---|
| **ARPA 2000**: 2002–05 so với 1995–98 | diện tích bao phủ ≥ 75% | 1.923 | 0,045 → 0,240 | **+0,194 (0,172)** | 0,005 / 0,154 / 0,450 | 61% | 0,48 |
| ARPA 2000 | diện tích CAT | 1.923 | 0,529 → 0,219 | −0,310 (0,164) | −0,53 / −0,30 / −0,11 | | −0,13 |
| **FB2008**: EU 2010 so với 2008 | diện tích enterprise unit | 1.926 | 0,046 → 0,298 | **+0,252 (0,190)** | 0,007 / 0,242 / 0,510 | 73% | **0,51** |
| Đối chứng: EU 2008 so với 2006–07 | | 1.895 | 0,037 → 0,047 | +0,009 (0,036) | −0,01 / 0,00 / 0,04 | 3% | 0,21 |
| FB2008: 2010–12 so với 2006–08 | ≥ 75% | 2.026 | 0,278 → 0,470 | +0,192 (0,159) | 0,001 / 0,189 / 0,391 | 71% | 0,27 |
| **FB2014**: EU 2015–16 so với 2013–14 | EU (gồm EP) | 2.064 | 0,415 → 0,443 | +0,029 (0,064) | −0,03 / 0,02 / 0,10 | 9% | 0,05 |
| Đối chứng: EU 2013–14 so với 2011–12 | | 2.027 | 0,387 → 0,416 | +0,029 (0,064) | | 12% | 0,13 |
| FB2014: 2015–17 so với 2011–13 | ≥ 75% | 2.160 | 0,525 → 0,637 | +0,113 (0,108) | | 50% | 0,13 |
| Đối chứng: 2020–22 so với 2017–19 | ≥ 75% | 2.296 | 0,672 → 0,715 | +0,042 (0,083) | | 16% | −0,25 |

Toàn quốc: tỷ lệ diện tích EU là 4,1% năm 2008, 21,2% năm 2009 và 27,5% năm 2010. Tỷ lệ diện tích bao phủ ≥ 75% là 5–7% giai đoạn 1995–98, 16% năm 2000, 25% năm 2001 và 31% năm 2003.

**Tóm tắt:**
- **ARPA 2000 và enterprise unit 2009 (FB2008) là hai cú dịch chuyển lớn, rõ và phân tán mạnh giữa các hạt.**
  - Δ EU của FB2008 có SD 0,19, so với 0,036 ở cửa sổ đối chứng. Liều tương quan khoảng 0,5 với tỷ trọng ngô + đậu tương trước đó, nên có thể dựng thành phơi nhiễm cấp hạt rồi chuyển sang ngân hàng qua trọng số footprint W.
  - Lưu ý với ARPA 2000: mức ≥ 75% đã tăng từ 1999 (giảm phí tạm thời 1999–2000), nên cửa sổ 1995–98 là hợp lý nhưng mốc 2001 không sắc.
- **FB2014 không có dịch chuyển:** EU tăng đúng bằng cửa sổ đối chứng; ≥ 75% tăng tiếp theo xu hướng. Không dùng được.

---

## R3. Sổ cái "ai trả" (`out/R3_*.csv`)

**(A) Một hệ, một bộ hoán vị.**
- Đặc tả như rq3_ins: FE hạt + division×năm, mưa z và z², cân theo doanh thu gốc. Mẫu 40.914 hạt–năm, 2.827 hạt, năm sốc 2006–2021.
- Ước lượng điểm trùng rq3_ins.
- Hoán vị năm của nhiệt hạt: R = 1000, seed 20261115, derangement 2006–2021.
- CI Fieller theo hoán vị: {ρ: p(|β_I + ρβ_R|) > α}.

| Khoản bù (cộng dồn t, t+1) | Trọng số | β_R doanh thu | β khoản bù | Tương quan hoán vị (β_I, β_R) | Tỷ lệ bù | **CI95 Fieller hoán vị** | CI95 delta (hiệp phương sai hoán vị) | CI95 cũ (delta-Conley) | p(tỷ lệ bù = 1) |
|---|---|---|---|---|---|---|---|---|---|
| Bồi thường hạn, nhiệt, gió nóng | cân | −0,358 | 0,148 | **−0,34** | **0,41** | **[0,24; 0,76]** | [0,20; 0,62] | [0,27; 0,56] | 0,007 |
| Bồi thường mọi nguyên nhân | cân | −0,358 | 0,169 | −0,41 | 0,47 | [0,29; 0,85] | [0,25; 0,70] | [0,30; 0,65] | 0,015 |
| Trợ cấp chính phủ (BEA dòng 130) | cân | −0,358 | −0,002 | −0,18 | −0,01 | [−0,15; 0,10] | [−0,12; 0,10] | [−0,10; 0,08] | 0,001 |
| Bồi thường hạn, nhiệt, gió nóng | không cân | −0,405 | 0,193 | −0,50 | 0,48 | [0,30; 0,77] | [0,28; 0,68] | [0,28; 0,67] | 0,006 |
| Bồi thường mọi nguyên nhân | không cân | −0,405 | 0,479 | −0,37 | 1,18 | [0,37; 2,20] | [0,35; 2,02] | [−0,12; 2,48] | 0,68 |

CI cũ ngầm dùng tương quan −0,82 giữa hai hệ số, suy ra từ se của tỷ lệ bù trong `ins_offset_cum.csv`. Phân phối hoán vị cho −0,34.

**(B) BEA có gồm bồi thường không?**
- Định nghĩa trong `CAINC45__definition.xml`:
  - Dòng 60 (thu tiền mặt từ cây trồng): "gross revenues received from the marketing of crop commodities".
  - Dòng 140: tiêu dùng tại nhà, cho thuê máy, dịch vụ, cho thuê, rừng.
  - Không dòng nào nhắc tới bảo hiểm.
- Hồi quy cấp hạt (FE hạt + khử TB bang×năm một vòng; SE cụm bang; 44.475 hạt–năm):
  - Dòng 140 theo bồi thường RMA: **0,73 (SE 0,03)**.
  - Dòng 60 theo bồi thường RMA: 0,35 (SE 0,42; p 0,41).
- Đọc: BEA nhiều khả năng đưa bồi thường vào dòng 140, không vào doanh thu cây trồng. Vì vậy doanh thu mất trong mẫu số của tỷ lệ bù không bị trừ sẵn phần bồi thường, tức không bị đếm trùng.

**(C) Quy đổi cận AR của C1 ra USD.**
- Từ bước 3 của rq3_v5_posthoc, tập AR 90% của b là [−0,125; 0,435].
- Với ngân hàng có FarmShare f, dư nợ NN = f·TL, doanh thu của người vay = k·dư nợ NN. Khi doanh thu mất L = 10%, NCO tăng nhiều nhất 10·|b|·(−ln(1−L))/(L·k) USD trên mỗi 100 USD doanh thu mất. Công thức không phụ thuộc f, nên ngân hàng FS 25% cũng vậy.

| k (doanh thu trồng trọt trên 1 USD dư nợ NN) | USD NCO thêm tối đa trên 100 USD doanh thu mất |
|---|---|
| 1,20 (trung vị, 6.888 ngân hàng–năm có FS 20–30%; chỉ tính dư nợ của ngân hàng cộng đồng trong hạt, nên k bị phóng đại và USD là cận dưới) | **1,10** |
| 0,61 / 2,16 (phân vị 25% / 75%) | 2,15 / 0,61 |
| 1,98 (toàn quốc: doanh thu / dư nợ NN của ngân hàng cộng đồng) | 0,66 |

**Tóm tắt:**
- **Nông dân và bảo hiểm (tức người đóng thuế, qua trợ cấp phí khoảng 60%) gánh phần lớn; ngân hàng gánh rất ít.**
  - Bồi thường bù 41% doanh thu mất. CI đúng là [24%; 76%]: rộng hơn bản cũ, chủ yếu ở cận trên.
  - Giả thuyết bồi thường bù đủ (100%) bị bác (p 0,007).
  - Trợ cấp trực tiếp không bù gì (CI [−15%; 10%]).
- Ngân hàng chịu nhiều nhất khoảng 1 USD NCO trên mỗi 100 USD doanh thu mất (0,6–2,2 USD tuỳ k), theo cận AR 90%.

---

## R4. Nóng lên dài hạn (`out/R4_*.csv`; một họ đặc tả, thăm dò)

**Thước đo:**
- Xu hướng: độ dốc OLS của GDD > 29°C theo năm 1981–2024 ở từng hạt, cân theo footprint tiền gửi SOD 2000 (E41, analysis_year 2001), cố định.
- Kết quả cho 7.952 ngân hàng có số liệu 2000–04: TB +5,4 ngày–độ/thập kỷ; SD 13,5; p10 −6,6, p90 +25,1; SD trong division 9,3.
- Tương quan 0,66 với mức nhiệt nền 1981–2000, và −0,09 với FS ban đầu.

**Sống sót:** 3.575 ngân hàng (45%) còn có số liệu 2019–23. Theo nhóm xu hướng: 52% ở Q1 so với 43% ở Q4 (tương quan −0,03).

**Hồi quy:** Δy (2000–04 → 2019–23) theo xu hướng + FS ban đầu + ln TS ban đầu + FE division; SE cụm theo bang trụ sở (47 bang); 3.573 ngân hàng.

| Outcome | Đặc tả | β (trên 1 ngày–độ/thập kỷ) | SE | p | Tác động của +1 SD xu hướng |
|---|---|---|---|---|---|
| Δ tỷ trọng cho vay NN (điểm %; TB +0,78, SD 10,7) | yêu cầu | −0,086 | 0,021 | <0,001 | **−1,15 điểm %** |
| | + mức nhiệt nền | −0,128 | 0,026 | <0,001 | −1,72 |
| Δ tỷ trọng tiền gửi chi nhánh ở hạt NN (điểm %; TB −2,2) | yêu cầu (+ tỷ trọng ban đầu) | −0,077 | 0,020 | <0,001 | **−1,04** |
| | + mức nhiệt nền | −0,070 | 0,032 | 0,028 | −0,94 |

Hạt NN = tercile trên của (doanh thu trồng trọt 2001–05 / tổng tiền gửi SOD 2005), 1.008 hạt. "Chi nhánh" được đo bằng tỷ trọng tiền gửi chi nhánh, vì E41 không có số chi nhánh cho kỳ đầu.

**Tóm tắt:**
- Ngân hàng có footprint nóng lên nhanh hơn rút dần khỏi nông nghiệp: tỷ trọng cho vay NN và tỷ trọng tiền gửi ở hạt NN đều giảm khoảng 1 điểm % trên mỗi SD xu hướng, trong 20 năm. Khớp với kết quả 2005–07 → 2022–24 ở `REFRAME_FEASIBILITY.md`.
- Chưa đọc được nhân quả, vì bốn lý do:
  - Chỉ có ngân hàng sống sót (55% đã rời mẫu).
  - Xu hướng tương quan không gian mạnh, nên SE cụm bang có thể quá lạc quan; không có suy luận hoán vị.
  - Thay đổi cơ cấu nông nghiệp theo vùng có thể trùng với vùng nóng lên.
  - Chỉ có một họ đặc tả.

---

## R5. Kiểm âm tính và vì sao C1 đổi dấu (`out/R5_*.csv`)

**(a) NCO phi nông nghiệp** (R = 1000). Công thức: (NCO tổng·TL − NCO NN·dư nợ NN) / (TL − dư nợ NN). Mẫu nhỏ hơn C1 vì NCO NN thiếu ở một số ngân hàng.

| | β2 | CI90 | p | n | NCO tổng, cùng mẫu |
|---|---|---|---|---|---|
| h0 | +0,005 | [−0,005; 0,016] | 0,42 | 68.998 | +0,002 |
| h2 | −0,018 | [−0,040; 0,004] | 0,18 | 59.018 | −0,021 |
| h6 | −0,013 | [−0,061; 0,035] | 0,68 | 38.375 | −0,030 |

Không thấy tác động lên NCO phi NN, nên kiểm âm tính không hỏng. Nhưng CI rộng, và cùng dấu với NCO tổng, nên kiểm này không phân biệt được nhiều.

**(b) Đổi dấu khi bỏ FE ngân hàng** (C1, cùng mẫu 59.172; hoán vị R = 200 cho các bản không FE):

| Đặc tả | θ | TB hoán vị | Tương quan nhiệt thật và nhiệt hoán vị (sau khử) | p |
|---|---|---|---|---|
| v4: FE ngân hàng | −0,012 | | | 0,54 |
| Bỏ FE ngân hàng | +0,027 | +0,024 | 0,88 | (không hợp lệ) |
| Bỏ FE NH + FE bang | +0,048 | +0,047 | 0,86 | (không hợp lệ) |
| **Bỏ FE NH + khí hậu nền × {1, FS10, z}** | **−0,005** | −0,016 | **0,09** | 0,87 |
| Bỏ FE NH + khí hậu nền + FE bang | −0,002 | −0,006 | 0,07 | 0,90 |
| Between (TB theo ngân hàng, FE division) | +0,021 (SE 0,019) | | | 0,26 |
| Between + khí hậu nền | −0,22 (SE 0,12) | | | 0,07 |

Tương quan giữa TB(H×FS10) theo ngân hàng và khí hậu nền × FS10 là 0,989. SD của H×FS10: trong ngân hàng 1,03, giữa các ngân hàng 2,60.

**Tóm tắt:**
- Khi bỏ FE ngân hàng, biến nhiệt chủ yếu là khí hậu nền: ngân hàng FarmShare cao ở vùng nóng so với vùng mát. θ khi đó đo khác biệt NCO cắt ngang giữa các vùng, nên đổi dấu.
- Chỉ cần kiểm soát khí hậu nền × FS10 là θ quay về gần ước lượng trong ngân hàng (−0,005 so với −0,012), và phép hoán vị hợp lệ trở lại.
- FE ngân hàng (hoặc kiểm soát khí hậu nền) là bắt buộc. Kết quả đổi dấu không phải bằng chứng ngược.

---

## Lỗi, giới hạn và việc cần quyết

- **Không gửi được tin cho phiên trưởng nhóm** (`cse_01QRt6z5foYHRa3TRVaqkbM2`): máy chủ báo phiên đó cần thiết bị tin cậy. Lỗi không thử lại được; không có gì được gửi. Nội dung để tự gửi: `out/TIN_NHAN_CHO_TRUONG_NHOM_1.md`.
- **Dữ liệu:**
  - Đường dẫn RMA trong code đóng băng vẫn trỏ thư mục cũ (chưa sửa, cần Hdang quyết).
  - sobtpu 2012–2017 có ít hạt hơn, chưa rõ lý do.
  - BEA dòng 140 mới được kiểm bằng hồi quy và định nghĩa, chưa có tài liệu phương pháp của BEA xác nhận.
- **Thiết kế:**
  - Lead outcome ở R1 là thay đổi một năm, không luỹ kế.
  - R3 hoán vị nhiệt hạt nhưng giữ mưa cố định.
  - R4 chỉ gồm ngân hàng sống sót và dùng SE cụm bang.
  - R5(b) chỉ có R = 200.
- Không job nào lỗi chương trình: R1 26/26, `credit.py` 13/13; R3, R4, R5 chạy xong. Các lỗi giữa chừng (căn chỉ số pandas, tên cột) đã sửa trước khi lấy số.
