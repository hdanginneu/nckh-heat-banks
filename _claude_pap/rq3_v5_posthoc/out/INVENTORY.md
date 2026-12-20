# Bước 0 — Kiểm kê cho RQ3 v5 (làm sau, 17/12/2026)

Mọi nội dung dưới đây là kiểm kê làm sau, không thuộc kế hoạch phân tích nào. Quy tắc khi làm:
- Chỉ mở file không dataless. Cờ được kiểm bằng `os.stat().st_flags & SF_DATALESS`, chỉ đọc metadata.
- Không sửa hay xoá file có sẵn.
- Code: `rq3_v5_posthoc/inventory.py` và đoạn quét từ khoá ghi vào `out/inventory_scan.tsv`.

## 1. Hash và cờ dataless của bốn đầu vào chính (thêm Call Report phase1)

| Tệp | Trạng thái | sha256 (12 ký tự đầu) | Tham chiếu | Khớp | Dòng × cột |
|---|---|---|---|---|---|
| panel_v3.parquet | cục bộ | a72f9e4fc35a | hashes_frozen_v3.json (data) | KHỚP | 107.502 × 248 |
| county_panel.parquet (thư mục data_inputs) | cục bộ | cc0981abe477 | data_inputs/MANIFEST.sha256 | KHỚP | 51.833 × 43 |
| phase2_footprint_weights_lag1.parquet | cục bộ | f9232b5db332 | MANIFEST.sha256 | KHỚP | 561.828 × 15 |
| heat_county_year.parquet | cục bộ | 079d5243572f | MANIFEST.sha256 | KHỚP | 139.905 × 27 |
| phase1_community_all_observations_2005_2025-2.parquet | cục bộ | 60574fe15723 | MANIFEST.sha256 | KHỚP | 120.610 × 816 |

- Hash đầy đủ và đường dẫn thật nằm ở `out/inventory_hashes.tsv`.
- Lưu ý: `O/_claude_pap/out/county_panel.parquet` trên OneDrive chính là tệp 20 byte, không phải parquet (đã hỏng). Code v3 đi qua `~/mnt`, nên đọc bản tốt ở data_inputs.
- Toàn bộ biên bản kiểm tra dữ liệu ở `rq3_v5/audit/BAO_CAO_DU_LIEU_20261217.md`, gồm cả tệp 07 bị hỏng.

## 2. Danh sách cột

Danh sách đầy đủ, mỗi dòng gồm tên cột và kiểu: `out/columns_panel_v3.txt` (248 cột) và `out/columns_phase1.txt` (816 cột).

**panel_v3 (248 cột)**
- Định danh và vị trí: idrssd, year, cert, hq_state, hq_county_fips, hq_lat, hq_lon, division, half.
- Phơi nhiễm:
  - farmshare_pre, FS10, FS, Cov, cov_dep, ag15f/ag25f/ag35f, bin*;
  - heat, gdd, heat_lead*, heat_p, heat_gt, heat_hex, Dr, Dr_wcov;
  - ppt_season_z, ppt_z.
- Kiểm soát: z_size, z_liq, z_loans, z_lat và các bản _raw.
- Kết quả LP h0–h6 (7 cột mỗi biến): NCOc, NCOfl, NCOag, ALLOW, PDNAfl, PDNAflt, PDNAag, LIQ, AGL, AGLt, alive.
- PRE_* (placebo) và EXIT_h1–6.
- Biến của vòng 1: C1–C4, D1, D2, LOSS_*, S_*.
- Bảng cân đối: cash_and_due, htm/afs_securities, allowance_legacy/cecl, chargeoffs, recoveries, provision.
- CECL và thất bại: cecl_*, fail_year, fail_t.
- Không có cột tiền gửi tổng và không có cột theo quý.

**phase1 (816 cột)**
- Khoảng 270 cột năm (quý 4) với cặp `_source`, gồm:
  - total_assets/loans/equity, farmland_loans, ag_production_loans, total_deposits;
  - nonaccrual, past_due_90, chargeoffs/recoveries/provision (luỹ kế từ đầu năm);
  - tier1, cblr, các khoản cho vay theo loại;
  - farm_share, farm_share_l1, loan_to_deposit, các biến rq3_*.
- 4 × 139 cột theo quý (`q1_` … `q4_`) có cùng các khoản mục: tổng tài sản, dư nợ, đất NN, vay SX NN, tiền gửi tổng, nợ không sinh lãi, quá hạn 90 ngày, NCO luỹ kế từ đầu năm, thu nhập lãi, …
- Dữ liệu theo quý có sẵn nhưng v4 chưa dùng.
- Không có cột giá đất.

## 3. Kết quả cũ chưa có trong bài v4

**Cách đối chiếu:**
- Đọc `BAI_BAO_RQ3_v4.md` (cục bộ, không dataless).
- Tìm con số hoặc từ khoá của từng kết quả trong bài. "Chưa có" nghĩa là không tìm thấy số đó trong v4.
- Nguồn là các báo cáo cục bộ trong repo `_claude_pap/`. Bản cùng tên trên OneDrive `O/_claude_pap/out/results/` đang dataless nên chưa mở. Bản trong repo có cùng kích thước.

### 3.1 Cơ chế (cung hay cầu tín dụng)

| Kết quả cũ | Số chính | Nguồn | Có trong v4? |
|---|---|---|---|
| v2.1 M1: lãi suất cho vay ngầm định, Δ (pp) | β2 = +0,0054, p_RI 0,30 (WY 0,54); CI90 [−0,0028; 0,0137]; tương đương trong ±10 điểm cơ bản | RESULTS_RQ3_v2.md §8; rq3_v21/results/ | Không. v4 dùng P1 (+0,014) thay vào |
| v2.1 M2: Δ dư nợ × vốn trước kỳ | β3 = +0,0086, p 0,83. **Placebo lead × FS10 trong đặc tả M2 = −0,198 (p 0,006/0,016), đã kích hoạt "mối lo nhận dạng" cho hiệu ứng mức của dư nợ** | như trên | Không |
| Thăm dò v2: độ trễ phân phối t−2…t+1 | Vay SX NN tại t: −0,181 (p<0,001); lead +0,002 (sạch). Dư nợ tổng tại t: −0,303; **lead −0,190 (p 0,002), placebo hỏng**. ΔLIQ tại t: +0,196, t−1: −0,090 | RESULTS_RQ3_v2.md §8b; rq3_v2_explore/E2_distlag.py | Không |
| v2.2: khảo sát tín dụng NN của 7 Fed khu vực | Nhu cầu vay −2,13 (p 0,065; WY 0,21); gia hạn +2,38 (0,043; WY 0,20); tài sản bảo đảm +1,48 (0,079); thu nhập nông trại −7,80 (0,005). Không có kết quả nào còn ý nghĩa sau WY | RESULTS_RQ3_v2.md §9; rq3_v22/results/v22_results.csv | Không. v4 chỉ trích Scott et al. |
| v2.3 U1: hạn mức chưa giải ngân "khác"/TA | −0,0008 (p 0,97), CI90 [−0,041; 0,039] | RESULTS_RQ3_v2.md §10; rq3_v23/results/ | Không. v4 chỉ nêu "hạn mức" như một giả thuyết |
| v2.4: chăn nuôi so với trồng trọt | Δ ≈ 0 cho NCO, ΔNPL, provision, Δallowance (p ≥ 0,64). Vay SX NN: trồng trọt −0,209 (p 0,0006), chăn nuôi −0,077 (0,15). ΔLIQ: +0,324 so với +0,112. Cấp hạt: doanh thu chăn nuôi +0,018 (p 0,20), trồng trọt −0,125 | RESULTS_RQ3_v2.md §11; rq3_v24/results/ | Không (v4 chỉ nêu tương quan −0,09) |
| PAP v1: pass-through cấp ngân hàng (NH NN một hạt) | 0,003 cent tổn thất trên 1 USD doanh thu mất (h1, CI95 [−0,671; 0,265]); −0,036 cent (h2, [−1,184; 0,489]) | RESULTS_REPORT.md §1, §3 | Không |
| PAP v1 H5: vốn đệm | Nhiệt × vốn: với tổn thất h1 +0,002 [−0,071; 0,076]; với Δ vay SX h0 −0,162 [−0,288; −0,037], **ngược dấu dự đoán** | RESULTS_REPORT.md §1 | Không |
| PAP v1: ngân hàng thất bại (mô tả) | Odds ratio cho +1 SD nhiệt = 1,334 [1,123; 1,583], 432 sự kiện; bỏ 2009–2012: 1,369 [1,109; 1,690], 85 sự kiện. SE cụm bang, chưa hiệu chỉnh | RESULTS_REPORT.md §1, §7 | Không |
| P2 Q1: Δ dư nợ vay SX NN t−1→t+1 (mô tả, cùng mẫu P1) | +1,207 (p 0,12), CI90 [−0,076; 2,489] | rq3_p2/results_real/p2_results.csv | Không thấy số này |
| v3 thăm dò E2: C3 với nhiệt trễ / trừ quay về trung bình | Placebo PL2 −0,0061 (p 0,014), PL3 −0,0080 (p 0,028); bản trừ quay về trung bình: PL2 −0,0036 (p 0,13) | rq3_v3/results_explore/explore_results.csv | Một phần: v4 §5.7 có nhắc placebo C3, nhưng không thấy số của E2 |

### 3.2 Bảo hiểm

| Kết quả cũ | Số chính | Nguồn | Có trong v4? |
|---|---|---|---|
| v2: Heat × FS10 × Cov (độ phủ bảo hiểm), phụ | Provision −0,0052 (p 0,04 Conley / 0,007 cụm bang); Δallowance −0,0027 (0,21/0,07); ΔLIQ +0,050 (0,21/0,05). Chưa hiệu chỉnh đa kiểm định | RESULTS_RQ3_v2.md §2 | Không |
| v2.3 U2: vay SX NN × độ phủ (ba chiều) | −0,022 (p 0,26; WY 0,44). Phụ: NCO × Cov −0,0055 (p 0,13/0,09); ΔNPL × Cov −0,0095 (0,28/0,15) | RESULTS_RQ3_v2.md §10 | Không |
| Bồi thường theo nhóm cây (vòng 1, làm sau) | Mỗi +1 SD nhiệt: bắp 0,069 (SE 0,028), bông 0,069 (0,019), lúa mì 0,033 (0,010), đậu tương 0,022 (0,009), khác 0,023 (0,007); n = 44.416 hạt–năm | out/results_post_freeze/E_by_crop.csv | Không |
| Trợ cấp, bản nháp | Đã có trong v4 (Bảng D1, cột không cân 84%) | rq3_ins/_nhap/ins_offset_govpay.csv | Có |
| P3 I1–I3, rq3_ins (tỷ lệ bù 41%/47%) | | rq3_p3, rq3_ins | Có (§5.5, D.3) |

**Dữ liệu RMA thô (`nckh_data/external/rma/`):**
- Thư mục gồm `colsom_2001–2022.zip` (Cause of Loss), `sobcov_2001–2022.zip` (Summary of Business), `docs/COL_layout.pdf` và `download_log.csv`. Không có kết quả phân tích.
- **Thư mục đã chuyển sang `~/Projects/NCKH NEU /nckh_data/external/rma` lúc 21:57 ngày 17/12.**
- `scripts/_pap_common.py:19` (code đóng băng) vẫn trỏ đường cũ, nên mọi bước đọc RMA thô sẽ lỗi cho tới khi Hdang quyết cách khôi phục đường dẫn.

### 3.3 Giá đất

- Không tìm thấy kết quả hay dữ liệu giá đất trong 639 tệp văn bản cục bộ đã quét (0 tệp khớp từ khoá land value / giá đất / cash rent / LANDVAL).
- panel_v3 và phase1 không có cột giá đất.
- **Chưa loại trừ được** khả năng có kết quả trong 199 tệp dataless chưa mở, chủ yếu thuộc `O/_claude_feasibility/` và `O/_claude_eda/out/tab/` (ví dụ `FEASIBILITY_REPORT.md`, `ATLAS.md`, `DECISIONS_LOG.md`).

### 3.4 Tiền gửi

| Kết quả cũ | Số chính | Nguồn | Có trong v4? |
|---|---|---|---|
| Thăm dò v2: Δ tiền gửi / TA | −0,157 (p Conley 0,068; RI R=180 0,094) | RESULTS_RQ3_v2.md §3 | Gần như có: v4 Bảng B1 dùng bản v3, −0,221 |
| P2 S1: tiền gửi giao dịch / phi giao dịch, trước và từ 2012 | −0,069 / −0,152; trước 2012 −0,073, từ 2012 −0,027 | p2_results.csv | Có (§5.4) |
| Tiền gửi theo quý | Có trong phase1 (`q1_…q4_total_deposits_kusd`), chưa có phân tích nào | phase1 | Chưa phân tích |

### 3.5 Theo quý

| Kết quả cũ | Số chính | Nguồn | Có trong v4? |
|---|---|---|---|
| v2.1 M3: thời điểm giảm dư nợ, β2 luỹ kế từ Q4 năm t−1 (điểm % TA t−1) | Dư nợ tổng Q1 −0,070 (p 0,021/0,008), Q2 −0,146, Q3 −0,301, Q4 −0,325. Vay SX NN Q1 −0,040 (p 0,037/0,046), Q2 −0,060, Q3 −0,125, Q4 −0,132. **Q1, vốn là placebo, đã âm và có ý nghĩa, nên một phần hiệu ứng có trước mùa nóng** | RESULTS_RQ3_v2.md §8 | **Không** |
| v2.2: khảo sát Fed theo quý | Q3 năm t: nhu cầu −2,35 (p 0,051), thu nhập −10,7 (0,012). Q1 năm t+1: vốn sẵn có −1,62 (0,061). Placebo Q1 năm t: không chỉ số nào có p < 0,05 | RESULTS_RQ3_v2.md §9 | Không |

### 3.6 Năm 2012

| Kết quả cũ | Số chính | Nguồn | Có trong v4? |
|---|---|---|---|
| Vòng 1, độ vững: bỏ 2012, bỏ 2007–2012, chỉ 2012–2025 (họ A, B, E1, C1 của PAP v1; định nghĩa khác v4) | Ví dụ C1 h1: bỏ 2012 −0,224 (SE 0,174); chỉ 2012–2025 −0,598 (0,170); bỏ 2007–2012 −0,661 (0,187). E1 bỏ 2012: 0,192 (0,044) | out/results/robustness.csv (43 dòng chứa "2012") | Không |
| Thất bại khi bỏ 2009–2012 | Odds ratio 1,369 (xem 3.1) | RESULTS_REPORT.md | Không |
| 2012 là năm có trung vị nhiệt cao nhất; tiền gửi trước và từ 2012 | | v4 §3.2, §5.4 | Có |

**Hai dòng cách đọc:**
- Những kết quả cũ đáng đưa vào v5 nhất là các kết quả "xấu" chưa từng công bố: placebo Q1 theo quý âm và có ý nghĩa (v2.1 M3), lead dư nợ tổng hỏng trong mô hình độ trễ phân phối, và lead × FS10 trong đặc tả M2. Ba kết quả này đều cho thấy một phần mức giảm dư nợ có thể đã có trước mùa nóng.
- Không có kết quả giá đất nào cục bộ. Dữ liệu theo quý (phase1) và RMA thô có sẵn nhưng chưa dùng. 199 tệp kết quả cũ trên OneDrive đang dataless, cần Hdang ghim ("Always Keep on This Device") trước khi đối chiếu tiếp.
