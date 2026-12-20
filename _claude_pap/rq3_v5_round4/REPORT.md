# RQ3 đợt L (round 4) — làm sau, thăm dò (trừ L05 có kế hoạch viết trước), 18/12/2026

**Quy tắc:**
- Không sửa hay di chuyển tệp gốc và kết quả cũ; không mở tệp dataless; không commit.
- Thiếu tệp 07_ffiec thì ghi **chặn**.
- Đặc tả v4: V3Design qua D5, FE ngân hàng + division×năm, hoán vị năm thời tiết R = 1000, lead outcome h = −3..−1.

**Đơn vị:**
- β2 tính trên +1σ thô nhiệt (234,8 ngày–độ) × FarmShare +10 điểm %.
- "σ phần dư" = SD của nhiệt sau FE ngân hàng + division×năm (khoảng 0,21σ thô).

---

## L00. K1 đã chạy những mục B01–B11 nào (không chạy mới)

**Giả định ánh xạ:** B01–B11 là 11 chỉ tiêu theo đúng thứ tự trong yêu cầu K1 (tiền gửi tổng, không kỳ hạn, có kỳ hạn; thanh khoản; Tier 1/TS; NIM; ROA; ALLL; trích lập; NPL vay NN; NPL phi NN). Trong hội thoại không có danh sách B gốc; nếu danh sách gốc khác, cần sửa ánh xạ dưới đây.

| Mục | Chỉ tiêu | Trạng thái trong K1 (`rq3_v5_reframe3/out/K1/`) |
|---|---|---|
| B01 | Tổng tiền gửi / TS t−1 (DEP) | Đã chạy: h0–h6 và lead −3..−1 |
| B02 | Tiền gửi giao dịch (không kỳ hạn) (DEPD) | Đã chạy: h0–h6 và lead |
| B03 | Tiền gửi có kỳ hạn (DEPT) | Đã chạy: h0–h6 và lead |
| B04 | Thanh khoản (LIQ) | Đã chạy: h0–h6 và lead; h0 trùng C4 của v4 |
| B05 | Tier 1 / TS (T1A) | Đã chạy: h0–h6 và lead |
| B06 | NIM | Đã chạy: h0–h6 và lead |
| B07 | ROA | Đã chạy: h0–h6 và lead |
| B08 | ALLL / dư nợ (ALLL) | Đã chạy: h0–h6 và lead |
| B09 | Trích lập luỹ kế / dư nợ (PROV) | Đã chạy: h0–h6 và lead |
| B10 | NPL vay NN (≥ 90 ngày + ngừng dồn tích) | **Chặn** (biến NN nằm trong 07_ffiec hỏng). Đã chạy thay thế PDAG = quá hạn 30–89 + ngừng dồn tích NN (panel_v3), h0–h6, **không có lead** |
| B11 | NPL phi NN | **Chặn** (cần NPL NN để trừ ra). Chỉ có NPL toàn ngân hàng: h0–h6 và lead |

Tổng cộng 107 job, không lỗi.

---

## L05. Kế hoạch viết trước (5 thống kê) — KHOÁ TRƯỚC KHI CHẠY

- Kế hoạch: `L05_PLAN.md`. Code: `L05_run.py`, tự kiểm hash trước khi chạy.
- **Băm lúc 2026-12-18 06:09:19**, trước khi ước lượng bất kỳ thống kê nào trong đó (`L05_PLAN.sha256`):

```
1529e67dc9c2f44032b6112065cbb5585731b2d15bdb635860592e22b7a237bc  plan
ad00598a70f63d5fcce9aa1c42a9764c65f61720e34fe65c2c13706fa2a0fa08  code
fffece08dfc4e7ba3a972a68cf7c53a36230ec36479ef4aaacfb01c941e0ee12  rf3
98a873ae52920a5cc51e6755d89910d61138e95078c0b6beda2282671bb0859a  rf2
a72f9e4fc35a91b4d7c4dd479dca12b9f65f0ffb29ac6482b731fac3c2c95f47  panel_v3
1a0f0fbd8beaeee4995bcc711406f10e3bec30725504a761966ae8b684377dcc  cr
60574fe1572330c46183d121dd0947efc024da27788198b493d68ce935225b5e  phase1
ed11bfeecd7ea97cea000bf5dfc9fdb84699ded329a57dd070628208209704ba  tau
f9232b5db3323f0b811340805dcfb4f1a5a99f57ecbc9b29ba9f5acbbb6132f6  fw
d4ec8950d436648fe247b0325bd46cb4909a4163b69a2090a9b3973f56201afd  bea_us
4fe3665af7bffd24e226d0f3f402ec7605c07f3e8d3c7cf3561bb01c9d02ecf9  bea_states
```

**Kết quả** (chạy sau khi khoá; guard hash đạt; `out/L05/L05_result.json`):
- Năm Downturn trong mẫu: 2016–2020.
- p95 của NCO NN năm 2006: 0,261%.
- Ngưỡng tỷ trọng chăn nuôi (tam phân vị trên): 0,615.

| # | Thống kê | θ | CI90 | p_RI | p_WY | Δ | **Phân loại** | Placebo θ (p) |
|---|---|---|---|---|---|---|---|---|
| S1 | LowCov − còn lại, tăng trưởng log dư nợ NN h0 (%) | +0,37 | [−0,32; 1,06] | 0,39 | 0,85 | 1,28 | **0** | +0,41 (0,31) |
| S2 | Downturn − không, NCO t..t+2 (điểm % dư nợ) | +0,0006 | [−0,0036; 0,0049] | 0,88 | 0,98 | 0,064 | **0** | +0,0001 (0,92) |
| S3 | P(NCO NN > p95), điểm % xác suất | **−0,57** | [−1,04; −0,10] | **0,047** | 0,39 | 0,96 | **?** | −0,04 (0,90) |
| S4 | Nhiệt top 5% phần dư × FS10, NCO t..t+2 | −0,0025 | [−0,025; 0,020] | 0,87 | 0,98 | 0,064 | **0** | +0,008 (0,22) |
| S5 | (Pasture sau − trước) − (khác sau − trước), tăng trưởng log dư nợ NN | −0,11 | [−0,25; 0,02] | 0,36 | 0,72 | 1,32 | **0** | −0,07 (0,59) |

Không thống kê nào bị gắn "nghi vấn" (mọi placebo có p ≥ 0,22).

**Đọc (theo quy tắc viết trước):**
- **Không có phát hiện** sau hiệu chỉnh Westfall–Young.
- Bốn thống kê được phân loại "**tương đương 0**" (S1, S2, S4, S5):
  - Ngân hàng ở vùng ít bảo hiểm không cắt tín dụng NN mạnh hơn (S1).
  - Mùa nóng trong năm nông nghiệp suy thoái không làm NCO tăng thêm (S2).
  - Nhiệt cực đoan (top 5%) không làm NCO tăng (S4).
  - Việc mở rộng PRF sau 2016 không đổi phản ứng tín dụng ở vùng chăn nuôi (S5).
- S3 cho thấy xác suất NCO NN vượt p95 **giảm** (−0,57 điểm %, p 0,047 chưa hiệu chỉnh) nhưng mất ý nghĩa sau WY, nên phân loại "?".
- Lưu ý về Δ: theo quy tắc 0,10·SD(y)/2,5, Δ của S1 và S5 khá rộng (khoảng 1,3% tăng trưởng dư nợ NN), nên "tương đương" ở đây chỉ loại trừ được các hiệu ứng lớn.

---

## L07. Tỷ lệ bù theo cửa sổ t..t+3 (làm sau; `out/L07/`: `L07_rho.csv`, `L07_draws.npz` = các lần rút hoán vị, hình `L07_rho.png`)

**Thiết lập:**
- Mẫu chung cho cả bốn cửa sổ: năm sốc 2006–2019 (cần t+3 ≤ 2022), 34.764 hạt–năm.
- Đặc tả như J01: FE hạt + division×năm + mưa.
- Hoán vị năm 2006–2019, R = 1000, seed 20261115.
- ρ = β_I / (−β_R). CI là tập Fieller theo hoán vị.
- J01 trước đây không lưu các lần rút, nên L07 chạy lại hoán vị và lưu chúng.

| Cân | Cửa sổ | β_R (σ thô hạt) | ρ hạn–nhiệt | CI90 | CI95 | ρ mọi nguyên nhân | CI95 |
|---|---|---|---|---|---|---|---|
| cân | t | −0,160 | 0,94 | [0,62; 1,89] | [0,58; 2,34] | 1,05 | [0,64; 2,66] |
| cân | t..t+1 | −0,345 | 0,50 | [0,33; 0,84] | [0,30; 0,93] | 0,56 | [0,36; 1,03] |
| cân | t..t+2 | −0,439 | 0,40 | [0,23; 0,68] | [0,21; 0,75] | 0,41 | [0,22; 0,76] |
| cân | **t..t+3** | −0,547 | **0,25** | [0,10; 0,46] | [0,07; 0,52] | 0,28 | [0,11; 0,56] |
| không cân | t..t+3 | −0,552 | 0,31 | [0,14; 0,52] | [0,11; 0,58] | 0,99 | [0,15; 2,33] |

- Tương quan corr(β*_I, β*_R) từ −0,29 đến −0,56. Quy ước dấu như J01: β_R < 0.

**Đọc:**
- ρ giảm đều khi cửa sổ dài ra: 0,94 → 0,50 → 0,40 → 0,25 (bản cân, hạn–nhiệt). Lý do là doanh thu tiếp tục giảm tới t+3 (β_R tích luỹ −0,55), còn bồi thường gần như dừng ở năm t.
- Trên cửa sổ bốn năm, bảo hiểm bù khoảng một phần tư doanh thu mất (CI95 7–52%).
- Mẫu này (2006–2019) ngắn hơn J01 một năm, nên ρ ở t..t+1 là 0,50, so với 0,41 trong J01.

---

## L08. Tác động tuyệt đối ra USD (làm sau; `out/L08/`)

**Định nghĩa:**
- θ(β1) + 0,25·θ(β2) với FarmShare tính theo tỷ lệ chính là β1 + 2,5·β2 trong đơn vị FS10, tức tác động tuyệt đối ở ngân hàng FarmShare 25%.
- Ngân hàng trung vị có FarmShare_pre ≥ 25% (2007–2024, năm t−1): dư nợ 52,8 triệu USD, dư nợ NN 22,7 triệu USD.
- USD = θ/100 × dư nợ (SHR, AGLt) hoặc × dư nợ NN (LAG).
- σ phần dư: 0,179 (mẫu J07), 0,211–0,216 (mẫu R1).

| Kết quả | Cú sốc | Tuyệt đối FS25 [CI90] (p) | USD, NH trung vị [CI90] | Chênh FS25 − FS0 (2,5·β2), USD |
|---|---|---|---|---|
| J07 Δ tỷ trọng NN (1995–2006), điểm % | 1σ thô | −0,154 [−0,402; 0,093] (0,27) | −82 nghìn [−212; +49] | −135 nghìn |
| | 1σ phần dư | −0,028 [−0,072; 0,017] | −15 nghìn [−38; +9] | −24 nghìn |
| R1 Δ tỷ trọng NN (2007–2024), điểm % | 1σ thô | −0,167 [−0,345; 0,011] (0,10) | −88 nghìn [−182; +6] | −156 nghìn |
| | 1σ phần dư | −0,035 [−0,073; 0,002] | −19 nghìn [−38; +1] | −33 nghìn |
| R1 tăng trưởng log dư nợ NN, % | 1σ thô | **−2,11 [−3,51; −0,71] (0,007)** | **−480 nghìn** [−797; −162] | −377 nghìn |
| | 1σ phần dư | −0,46 [−0,76; −0,15] | **−104 nghìn** [−172; −35] | −81 nghìn |
| R1 Δ dư nợ NN / dư nợ t−1, điểm % | 1σ thô | −0,591 [−0,892; −0,291] (0,001) | −312 nghìn [−471; −154] | −343 nghìn |
| | 1σ phần dư | −0,125 [−0,188; −0,061] | −66 nghìn [−99; −32] | −72 nghìn |

**Đọc:**
- Một mùa nóng cỡ điển hình (1σ phần dư, khoảng 1-trong-4 năm) làm ngân hàng FarmShare 25% trung vị cho vay NN ít hơn khoảng 66–104 nghìn USD trong năm đó, tức khoảng 0,3–0,5% sổ NN.
- Theo 1σ thô (ngoại suy khoảng 5 lần), con số là 0,3–0,5 triệu USD.
- **Cảnh báo:** tác động tuyệt đối gồm β1 (có xu hướng vùng, K1); bản tỷ trọng NN không có ý nghĩa ở dạng tuyệt đối.

---

## L06. Đặc tả kiểu Heil–Pogach–Polson (làm sau, thăm dò; `out/L06/L06_hpp.csv`)

**Thiết lập:**
- **Thay thế bắt buộc:** không có năng suất cây trồng cấp hạt cục bộ, nên "sốc năng suất 1 SD" được thay bằng sốc **doanh thu** trồng trọt của footprint. Rz = −(R − TB)/SD, với R = ln doanh thu hai năm − ln gốc 2001–05 (như pass-through); SD của R là 0,39–0,43.
- **Outcome:**
  - PDAG = Δ (quá hạn 30–89 + ngừng dồn tích) NN / dư nợ NN t−1, %.
  - C3 = Δ quá hạn đất NN / dư nợ t−1, điểm %.
- **Hồi quy:** FE ngân hàng + division×năm, mưa, kiểm soát (FWL như v4).
- **Suy luận:** **SE cụm theo bang** (47 bang). Đây không phải suy luận hoán vị của v4, vì Rz không hoán vị được.
- **I** = bồi thường mọi nguyên nhân của footprint / doanh thu gốc. **LowCov** = sh75 tam phân vị dưới (K2).

| Outcome | Đặc tả | Rz×FS10 (SE) | Thêm |
|---|---|---|---|
| C3 quá hạn đất NN (n 71.493) | không kiểm soát bồi thường | **+0,0038 (0,0013)**, t 3,0 | — |
| | kiểm soát bồi thường | **+0,0041 (0,0011)**, t 3,6 | I×FS10 −0,0012 (0,0015) |
| | mức phủ xác định trước | +0,0026 (0,0014) | ×LowCov +0,0037 (0,0024), t 1,6 |
| PDAG NN (n 40.742) | không kiểm soát bồi thường | +0,007 (0,013) | — |
| | kiểm soát bồi thường | +0,004 (0,013) | I×FS10 +0,015 (0,014) |
| | mức phủ xác định trước | −0,010 (0,018) | ×LowCov **+0,049 (0,027)**, t 1,8 |

**Đọc:**
- Theo cách của HPP (sốc doanh thu, SE cụm), doanh thu thấp hơn 1 SD làm quá hạn đất NN tăng 0,004 điểm % dư nợ trên mỗi FS10, tức khoảng 0,01 ở FS25 (SD của outcome là 0,29). Kết quả "có ý nghĩa" nhưng rất nhỏ.
- Kiểm soát bồi thường không làm hệ số nhỏ đi.
- Tác động lớn hơn ở vùng phủ thấp (cả hai outcome), nhưng chỉ ở mức gợi ý (t 1,6–1,8).
- **Khác với v4:**
  - v4 với nhiệt và hoán vị cho C3 tương đương 0.
  - Sốc doanh thu không ngẫu nhiên như nhiệt (gồm cả giá, cầu, sản lượng), và SE cụm bang thường quá hẹp so với hoán vị (J05).
  - Vì vậy kết quả này chỉ cho thấy cách làm của HPP có thể tạo ra hệ số "có ý nghĩa" từ một tác động rất nhỏ.


---

## L02. Đuôi phân phối (làm sau, thăm dò; `out/L02/`)

**Thiết lập:**
- Ngưỡng cố định, lấy trước mẫu: NCO NN (NCO NN năm / dư nợ NN năm trước, %) có p50, p90, p95 tính trên năm 2006. **Không dùng được 2001–05**, vì NCO NN chỉ có từ 2006.
- ROA < 0.
- Nợ xấu NN > p90: **chặn** (biến nằm trong 07_ffiec hỏng).
- Outcome là 100·1{vượt ngưỡng}. LP v4, R = 1000.

| β2 (p), điểm % xác suất | h = −3 | h = −2 | h = −1 | h = 0 | h = 1 | h = 2 |
|---|---|---|---|---|---|---|
| NCO NN > p50 | | | +0,16 (0,59) | −0,69 (0,052) | −0,19 (0,57) | +0,47 (0,21) |
| NCO NN > p90 | **−0,70 (0,034)** | −0,09 (0,79) | +0,07 (0,81) | −0,58 (0,091) | −0,12 (0,72) | +0,32 (0,37) |
| NCO NN > p95 | −0,57 (0,053) | −0,06 (0,84) | −0,04 (0,90) | **−0,57 (0,047)** | +0,08 (0,79) | +0,04 (0,90) |
| ROA < 0 | +0,08 (0,66) | +0,17 (0,44) | +0,01 (0,97) | −0,18 (0,36) | −0,10 (0,57) | −0,03 (0,84) |

Tỷ lệ nền: NCO NN > p95 khoảng 6%; ROA < 0 khoảng 9–10%.

**Mô tả:**
- **Theo năm × tam phân vị nhiệt phần dư** (`L02_vuot_nguong_nam_tamphanvi.csv`): tỷ lệ NCO NN > p95 cao nhất năm 2009–2010 (10–12%) ở cả ba nhóm nhiệt; không có khác biệt nhất quán giữa nhóm nóng và nhóm mát. Tỷ lệ ROA < 0 đỉnh năm 2009 (27–32%), cũng không theo nhiệt.
- **Đồng loạt trong bang** (bang–năm có ≥ 10 ngân hàng, 744 bang–năm): TB 6,3% ngân hàng cùng vượt p95; p90 là 15%; cao nhất 42%. Tương quan với tỷ lệ ngân hàng nhiệt cao trong bang là 0,15.

**Đọc:**
- Nhiệt không làm đuôi tổn thất dày hơn: xác suất NCO NN rất cao giảm nhẹ ở h0, và ROA âm không đổi.
- **KẾT QUẢ XẤU:** lead h = −3 của các ngưỡng p90 và p95 cũng âm và gần có ý nghĩa (−0,70, p 0,034; −0,57, p 0,053), cỡ ngang hiệu ứng h0. Vì vậy phần giảm ở h0 có thể là xu hướng trước, không đọc là tác động.
- Tổn thất đồng loạt trong bang chủ yếu theo chu kỳ 2009–2011, không theo nhiệt.

## M07 — mở khoá các outcome nợ xấu NN (LÀM SAU, 20/12/2026; chưa chạy hoán vị)

- **Khôi phục tệp 07.** `_claude_feasibility/out/07_ffiec_ag_bank_year.parquet` được khôi phục trên OneDrive web (Version history → bản 2.0, 915 KB). Bản 3.0 là tệp hỏng 6,2 KB, nội dung là cảnh báo `cpu_info.cc` của Arrow bị ghi đè vào tệp.
  - Bản khôi phục: 936.780 byte, SHA-256 `3c180ab293cfe9aab8d13a35fc8ad5bd7f42b45558fb1c39cb437c6112d9bf7c`, 129.919 dòng, năm 2005–2025, 12 cột (farm/farmland × pd30_89, pd90, nonaccrual, chargeoff, recovery).
  - Bản sao trong `_handoff_v3/data_inputs/…` vẫn hỏng; không đụng tới.
- **Kiểm tra.** PDNAag dựng lại từ tệp 07 khớp `PDNAag_h0` của panel_v3 trên 54.337/54.337 dòng: chênh lệch tối đa 0, tương quan 1,0 (`out/M07/M07_check.json`).
- **Script `M07_ag_npl.py`** gồm 40 job, mỗi outcome có h = 0..6 và lead h = −3..−1:
  - NPLAG: nợ xấu NN, gồm quá hạn ≥ 90 ngày và ngừng dồn tích, cho vay đất NN + SX NN.
  - NPLSX: nợ xấu vay SX NN (P2).
  - PD30AG: quá hạn 30–89 ngày NN.
  - NPLNON: nợ xấu phi NN.
  - Đơn vị: điểm % của dư nợ tương ứng năm t−1.
- **Chạy thử.** Code đã chạy thử với R = 20; số liệu chạy thử không dùng. Kết quả thật (R = 1000) chờ lần chạy `RUN_V5_ALL.sh` (bước `m07`).
- **TDR NN vẫn bị chặn:** tệp 07 không có cột TDR.
