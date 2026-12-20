# RQ3 v5: phân tích làm sau (post hoc), 2026-12-20

**Mọi phân tích trong tệp này là làm sau.** Chúng được quyết định sau khi đã thấy kết quả v4, không thuộc PAP v3 hay kế hoạch nào khác, và không có quy tắc diễn giải viết trước.

**Bộ máy dùng chung:**
- V3Design (FWL), perm_heat, draw_pi, kappa_of, stat_row của `rq3_v3/run_v3.py`, nạp nguyên văn; guard_real kiểm hash 10 tệp code, panel_v3 và county_year_drought.
- Seed v3 20261115, khối 10 hoán vị, R = 1000 (trừ khi ghi khác).
- CI90 = θ ± 1,6449 · sd hoán vị · max(1, κ), với κ tính riêng cho từng tổ hợp tuyến tính.
- Đơn vị của θ: +1 SD nhiệt (234,8 ngày–độ) × FarmShare +10 điểm %, như Bảng 5.1.
- Code: `rq3_v5_posthoc/{v5_core,jobs,report,inventory}.py`. Kết quả thô: `out/jobs/*.npz` và `*.json`. Bảng: `out/step*.csv`.

**Kiểm tra trước khi chạy** (`out/selftest.json`):
- 1000 hoán vị trùng `run_v3.all_pis()`.
- W và G dựng lại trùng bộ đệm gốc (sai khác 0); G không thiếu ở hạt có trọng số trong 1981–2025.
- β và RSS của lớp D5 trùng V3Design đến ≤ 8·10⁻¹⁷ cho C1–C5.
- θ, sd, κ của core_C1…C5 trùng Bảng 5.1.

Kiểm kê dữ liệu (bước 0) ở `out/INVENTORY.md`.


## Bước 0. Kiểm kê dữ liệu và tái lập v4

**Bảng 0a. Hash và cờ dataless (chi tiết ở out/INVENTORY.md)**

| ten | dataless | bytes | sha256 | nguon_tham_chieu | khop | so_dong | so_cot | duong_dan_that |
|---|---|---|---|---|---|---|---|---|
| panel_v3 | local | 112200130 | a72f9e4fc35a | hashes_frozen_v3.json | KHỚP | 107502 | 248 | OneDrive/_claude_pap/rq3_v3/out/panel_v3.parquet |
| county_panel | local | 11627191 | cc0981abe477 | _handoff_v3/data_inputs/MANIFEST.sha256 | KHỚP | 51833 | 43 | OneDrive/_handoff_v3/data_inputs/_claude_pap/out/county_panel.parquet |
| footprint_weights_lag1 | local | 16108492 | f9232b5db332 | _handoff_v3/data_inputs/MANIFEST.sha256 | KHỚP | 561828 | 15 | OneDrive/_handoff_v3/data_inputs/_drive_latest/full_obs_2005_25_tmax30/PHASE2/phase2_footprint_weights_lag1.parquet |
| heat_county_year | local | 5194946 | 079d5243572f | _handoff_v3/data_inputs/MANIFEST.sha256 | KHỚP | 139905 | 27 | OneDrive/_handoff_v3/data_inputs/_claude_eda/out/tab/heat_county_year.parquet |
| phase1_callreport | local | 152773922 | 60574fe15723 | _handoff_v3/data_inputs/MANIFEST.sha256 | KHỚP | 120610 | 816 | OneDrive/_handoff_v3/data_inputs/_drive_latest/full_obs/phase1/phase1_community_all_observations_2005_2025-2.parquet |

**Bảng 0b. Tái lập v4 từ panel_v3 vào thư mục mới (`rq3_v5/repro_v4/out_20261217/`)**

| kiem_tra | ket_qua |
|---|---|
| 145 job (β quan sát, 1000 β hoán vị, RSS, SE) | 145/145 job; sai khác lớn nhất: obs 0, perm 0, RSS 0, SE 0 |
| perm_theta.npz (38 thống kê) | sai khác lớn nhất = 0 |
| Bộ đệm W, G, Gd, sd | W 0; G 0; sd bằng nhau: True |
| Tệp gốc (results_real, ~/rq3cache/v3_real, specs_run.csv) | 157 tệp; đổi 0; mới 0 |

**Cách đọc.** Năm đầu vào (panel_v3, county_panel, footprint weights, heat_county_year, phase1) đều cục bộ và khớp hash đóng băng hoặc MANIFEST. Bản tái lập v4 chạy bằng chính code v3 (guard_real đạt) vào thư mục mới cho kết quả trùng tuyệt đối: 145/145 job có sai khác 0, cả 4 bảng kết quả và Bảng 5.1 khớp, 157 tệp gốc không đổi.

Kết quả chính của v4 vì vậy tái lập được hoàn toàn từ panel_v3, dù tệp 07 bị hỏng. Kết quả cũ chưa vào v4 (INVENTORY.md §3) đáng chú ý nhất ở mảng theo quý và cơ chế: placebo Q1 của mức giảm dư nợ âm và có ý nghĩa (v2.1 M3) và lead hỏng của dư nợ tổng. Không có kết quả giá đất nào cục bộ; 199 tệp cũ trên OneDrive đang dataless, chưa đối chiếu.


## Bước 1. Tác động tuyệt đối θ(β1) + f·θ(β2)

f = FS10, tức FarmShare 0%, 10%, 25%; z_size, z_liq, z_lat = 0. Dòng 'β2 (v4)' là θ của Bảng 5.1, dùng để đối chiếu. κ tính riêng cho từng tổ hợp.

**Bảng 1**

| C | f | theta | sd_perm | kappa | ci90_lo | ci90_hi | p_RI | n | v4_theta | v4_sd |
|---|---|---|---|---|---|---|---|---|---|---|
| C1 | β2 (v4) | -0.0120 | 0.0186 | 0.9651 | -0.0426 | 0.0186 | 0.5415 | 59172 | -0.0120 | 0.0186 |
| C1 | β1+0·β2 | 0.0869 | 0.0944 | 1.0575 | -0.0772 | 0.2511 | 0.4176 | 59172 |  |  |
| C1 | β1+1·β2 | 0.0750 | 0.0842 | 1.0814 | -0.0748 | 0.2248 | 0.4316 | 59172 |  |  |
| C1 | β1+2.5·β2 | 0.0570 | 0.0753 | 1.0842 | -0.0773 | 0.1914 | 0.4735 | 59172 |  |  |
| C2 | β2 (v4) | -0.0023 | 0.0059 | 0.8776 | -0.0120 | 0.0075 | 0.7003 | 47163 | -0.0023 | 0.0059 |
| C2 | β1+0·β2 | 0.0442 | 0.0296 | 0.9887 | -0.0045 | 0.0929 | 0.1499 | 47163 |  |  |
| C2 | β1+1·β2 | 0.0419 | 0.0268 | 1.0166 | -0.0029 | 0.0868 | 0.1319 | 47163 |  |  |
| C2 | β1+2.5·β2 | 0.0385 | 0.0248 | 1.0158 | -0.0029 | 0.0799 | 0.1159 | 47163 |  |  |
| C3 | β2 (v4) | -0.0008 | 0.0029 | 0.9695 | -0.0056 | 0.0040 | 0.7742 | 93601 | -0.0008 | 0.0029 |
| C3 | β1+0·β2 | 0.0053 | 0.0070 | 1.0607 | -0.0070 | 0.0175 | 0.4555 | 93601 |  |  |
| C3 | β1+1·β2 | 0.0044 | 0.0063 | 1.0837 | -0.0069 | 0.0158 | 0.4855 | 93601 |  |  |
| C3 | β1+2.5·β2 | 0.0032 | 0.0076 | 1.0833 | -0.0104 | 0.0168 | 0.6793 | 93601 |  |  |
| C4 | β2 (v4) | 0.1753 | 0.0462 | 0.9703 | 0.0992 | 0.2513 | 0.0020 | 97526 | 0.1753 | 0.0462 |
| C4 | β1+0·β2 | 0.1206 | 0.1768 | 1.0608 | -0.1879 | 0.4291 | 0.5345 | 97526 |  |  |
| C4 | β1+1·β2 | 0.2959 | 0.1623 | 1.0836 | 0.0066 | 0.5852 | 0.0879 | 97526 |  |  |
| C4 | β1+2.5·β2 | 0.5588 | 0.1643 | 1.0820 | 0.2664 | 0.8512 | 0.0010 | 97526 |  |  |
| C5 | β2 (v4) | -0.1440 | 0.1512 | 0.9620 | -0.3927 | 0.1047 | 0.3506 | 86143 | -0.1440 | 0.1512 |
| C5 | β1+0·β2 | -0.0051 | 0.2186 | 1.0571 | -0.3852 | 0.3751 | 0.9830 | 86143 |  |  |
| C5 | β1+1·β2 | -0.1491 | 0.2453 | 1.0799 | -0.5848 | 0.2866 | 0.5554 | 86143 |  |  |
| C5 | β1+2.5·β2 | -0.3650 | 0.4055 | 1.0765 | -1.0831 | 0.3530 | 0.3896 | 86143 |  |  |

**Cách đọc.** Ở ngân hàng không cho vay nông nghiệp (f = 0), không thống kê nào khác 0: C1 +0,087 (p 0,42), C2 +0,044 (p 0,15), C4 +0,121 (p 0,53), C5 −0,005 (p 0,98). Ở FarmShare 25% (f = 2,5), chỉ thanh khoản tăng rõ: +0,559 điểm % tài sản (CI90 [0,266; 0,851]; p 0,001). C1 là +0,057 [−0,077; 0,191] và C5 là −0,365 [−1,083; 0,353], đều không kết luận được.

Tác động tuyệt đối kém chính xác hơn β2 nhiều: sd lớn gấp khoảng 1,5–5 lần sd của β2 (ví dụ C1: 0,075–0,094 so với 0,019; C4: 0,16–0,18 so với 0,046). κ của các tổ hợp có β1 là 0,99–1,08, cao hơn κ của β2 (0,88–0,97), nên CI bị nới thêm tới 8%. Ngoài C4, không có câu nào về mức tác động tuyệt đối được dữ liệu ủng hộ.


## Bước 2. Vùng hỗ trợ của nhiệt

Spline: q90 của A cố định theo mẫu quan sát; nhiệt hoán vị A* = H* − khí hậu. Cơ sở 'lit' đúng như yêu cầu, A·1(A≤q90) (không liên tục tại nút); 'cont' dùng min(A, q90) (liên tục). Mỗi đoạn có đủ ×FS10, ×z và mức.

**Bảng 2a. Phần dư FWL của H và H×FS10 (đơn vị σ nhiệt)**

| C | bien | muc | n | sd | q01 | q05 | q25 | q50 | q75 | q95 | q99 | n_abs_ge_0.5 | n_ge_0.5 | n_abs_ge_1.0 | n_ge_1.0 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C1 | H | FE_ngan_hang | 59172 | 0.393 | -0.845 | -0.541 | -0.204 | -0.027 | 0.134 | 0.678 | 1.365 | 8451 | 4753 | 1671 | 1343 |
| C1 | HxFS10 | FE_ngan_hang | 59172 | 1.034 | -2.557 | -1.286 | -0.134 | 0.000 | 0.046 | 1.117 | 4.044 | 14099 | 5979 | 7478 | 3288 |
| C1 | H | +division_x_nam | 59172 | 0.208 | -0.570 | -0.311 | -0.100 | -0.002 | 0.093 | 0.324 | 0.636 | 1905 | 1051 | 207 | 115 |
| C1 | HxFS10 | +division_x_nam | 59172 | 0.810 | -2.378 | -1.114 | -0.187 | 0.002 | 0.208 | 0.891 | 2.567 | 13784 | 6408 | 5920 | 2464 |
| C1 | H | toan_bo_RHS | 59172 | 0.124 | -0.316 | -0.184 | -0.063 | -0.002 | 0.061 | 0.186 | 0.353 | 381 | 223 | 13 | 5 |
| C1 | HxFS10 | toan_bo_RHS | 59172 | 0.478 | -1.452 | -0.619 | -0.144 | 0.006 | 0.145 | 0.594 | 1.335 | 7995 | 3896 | 2359 | 1087 |
| C2 | H | FE_ngan_hang | 47163 | 0.419 | -0.899 | -0.567 | -0.225 | -0.031 | 0.141 | 0.758 | 1.550 | 7762 | 4416 | 1558 | 1207 |
| C2 | HxFS10 | FE_ngan_hang | 47163 | 1.116 | -2.758 | -1.398 | -0.158 | 0.000 | 0.046 | 1.269 | 4.534 | 12012 | 5036 | 6693 | 2923 |
| C2 | H | +division_x_nam | 47163 | 0.218 | -0.600 | -0.332 | -0.107 | -0.001 | 0.100 | 0.339 | 0.668 | 1767 | 945 | 181 | 109 |
| C2 | HxFS10 | +division_x_nam | 47163 | 0.868 | -2.406 | -1.196 | -0.207 | 0.002 | 0.237 | 0.964 | 2.898 | 11998 | 5420 | 5391 | 2262 |
| C2 | H | toan_bo_RHS | 47163 | 0.128 | -0.330 | -0.194 | -0.067 | -0.001 | 0.064 | 0.198 | 0.362 | 315 | 189 | 9 | 3 |
| C2 | HxFS10 | toan_bo_RHS | 47163 | 0.505 | -1.554 | -0.663 | -0.153 | 0.006 | 0.157 | 0.633 | 1.404 | 6961 | 3370 | 2111 | 938 |
| C3 | H | FE_ngan_hang | 93601 | 0.379 | -0.830 | -0.534 | -0.192 | -0.023 | 0.129 | 0.679 | 1.250 | 12994 | 7443 | 2440 | 1971 |
| C3 | HxFS10 | FE_ngan_hang | 93601 | 0.967 | -2.590 | -1.194 | -0.105 | 0.000 | 0.037 | 1.070 | 3.797 | 20300 | 8861 | 10825 | 4984 |
| C3 | H | +division_x_nam | 93601 | 0.211 | -0.570 | -0.314 | -0.102 | -0.002 | 0.093 | 0.334 | 0.638 | 3220 | 1823 | 305 | 169 |
| C3 | HxFS10 | +division_x_nam | 93601 | 0.776 | -2.267 | -1.029 | -0.175 | 0.002 | 0.172 | 0.897 | 2.561 | 21349 | 9843 | 8729 | 3853 |
| C3 | H | toan_bo_RHS | 93601 | 0.127 | -0.316 | -0.188 | -0.065 | -0.002 | 0.063 | 0.194 | 0.359 | 554 | 333 | 38 | 19 |
| C3 | HxFS10 | toan_bo_RHS | 93601 | 0.476 | -1.441 | -0.638 | -0.146 | 0.007 | 0.149 | 0.588 | 1.381 | 12777 | 6104 | 3825 | 1757 |
| C4 | H | FE_ngan_hang | 97526 | 0.379 | -0.827 | -0.532 | -0.191 | -0.023 | 0.129 | 0.676 | 1.253 | 13484 | 7727 | 2544 | 2054 |
| C4 | HxFS10 | FE_ngan_hang | 97526 | 0.960 | -2.585 | -1.181 | -0.101 | 0.000 | 0.036 | 1.058 | 3.762 | 20860 | 9113 | 11136 | 5123 |
| C4 | H | +division_x_nam | 97526 | 0.211 | -0.569 | -0.313 | -0.101 | -0.002 | 0.093 | 0.332 | 0.638 | 3341 | 1888 | 314 | 177 |
| C4 | HxFS10 | +division_x_nam | 97526 | 0.771 | -2.261 | -1.021 | -0.171 | 0.002 | 0.171 | 0.887 | 2.549 | 22074 | 10152 | 8959 | 3963 |
| C4 | H | toan_bo_RHS | 97526 | 0.127 | -0.316 | -0.188 | -0.065 | -0.002 | 0.063 | 0.194 | 0.359 | 578 | 349 | 39 | 20 |
| C4 | HxFS10 | toan_bo_RHS | 97526 | 0.474 | -1.427 | -0.632 | -0.144 | 0.006 | 0.148 | 0.585 | 1.377 | 13201 | 6307 | 3953 | 1823 |
| C5 | H | FE_ngan_hang | 86143 | 0.385 | -0.839 | -0.538 | -0.198 | -0.025 | 0.129 | 0.702 | 1.276 | 12314 | 7095 | 2352 | 1911 |
| C5 | HxFS10 | FE_ngan_hang | 86143 | 0.991 | -2.624 | -1.233 | -0.114 | 0.000 | 0.038 | 1.103 | 3.911 | 19265 | 8333 | 10341 | 4709 |
| C5 | H | +division_x_nam | 86143 | 0.212 | -0.576 | -0.315 | -0.102 | -0.002 | 0.093 | 0.335 | 0.647 | 3020 | 1710 | 289 | 160 |
| C5 | HxFS10 | +division_x_nam | 86143 | 0.791 | -2.284 | -1.058 | -0.180 | 0.002 | 0.180 | 0.906 | 2.618 | 20319 | 9353 | 8335 | 3658 |
| C5 | H | toan_bo_RHS | 86143 | 0.128 | -0.318 | -0.189 | -0.065 | -0.002 | 0.063 | 0.195 | 0.358 | 520 | 316 | 34 | 16 |
| C5 | HxFS10 | toan_bo_RHS | 86143 | 0.482 | -1.456 | -0.646 | -0.147 | 0.007 | 0.151 | 0.596 | 1.389 | 11992 | 5736 | 3633 | 1674 |

**Bảng 2b. A = H − khí hậu 1981–2005 của footprint; tần suất lặp lại (1-trong-N-năm) của các ngưỡng, tính trên chuỗi 1981–2005 của chính ngân hàng–năm**

| C | nguong | nguong_sigma | nguong_ngay_do | N_kinh_nghiem_trung_vi | N_kinh_nghiem_p25 | N_kinh_nghiem_p75 | ty_le_chua_tung_xay_ra_1981_2005 | N_chuan_trung_vi | sd_khi_hau_NH_trung_vi | A_mean | A_sd | A_q90 | ty_le_dong_A_ge_nguong |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C1 | 0,21 (SD nhiệt sau FE của v4) | 0.210 | 49.307 | 4.167 | 3.571 | 6.250 | 0.032 | 3.950 | 0.316 | 0.046 | 0.414 | 0.536 | 0.226 |
| C1 | SD phần dư FWL của A trong mẫu | 0.170 | 39.816 | 3.571 | 3.125 | 5.000 | 0.023 | 3.381 | 0.316 | 0.046 | 0.414 | 0.536 | 0.253 |
| C1 | SD thô của A trong mẫu | 0.414 | 97.200 | 12.500 | 6.250 | 25.000 | 0.135 | 10.519 | 0.316 | 0.046 | 0.414 | 0.536 | 0.136 |
| C1 | 0,5 σ | 0.500 | 117.397 | 12.500 | 8.333 | 25.000 | 0.193 | 17.613 | 0.316 | 0.046 | 0.414 | 0.536 | 0.110 |
| C1 | 1 σ = 234,8 ngày–độ | 1.000 | 234.794 | inf |  |  | 0.867 | 1288.927 | 0.316 | 0.046 | 0.414 | 0.536 | 0.031 |
| C2 | 0,21 (SD nhiệt sau FE của v4) | 0.210 | 49.307 | 4.167 | 3.571 | 6.250 | 0.031 | 3.944 | 0.317 | 0.055 | 0.443 | 0.591 | 0.238 |
| C2 | SD phần dư FWL của A trong mẫu | 0.176 | 41.236 | 3.571 | 3.125 | 6.250 | 0.024 | 3.454 | 0.317 | 0.055 | 0.443 | 0.591 | 0.259 |
| C2 | SD thô của A trong mẫu | 0.443 | 103.966 | 12.500 | 8.333 | 25.000 | 0.150 | 12.358 | 0.317 | 0.055 | 0.443 | 0.591 | 0.140 |
| C2 | 0,5 σ | 0.500 | 117.397 | 12.500 | 8.333 | 25.000 | 0.192 | 17.515 | 0.317 | 0.055 | 0.443 | 0.591 | 0.123 |
| C2 | 1 σ = 234,8 ngày–độ | 1.000 | 234.794 | inf |  |  | 0.867 | 1264.611 | 0.317 | 0.055 | 0.443 | 0.591 | 0.038 |
| C3 | 0,21 (SD nhiệt sau FE của v4) | 0.210 | 49.307 | 4.167 | 3.571 | 6.250 | 0.032 | 3.980 | 0.313 | 0.059 | 0.400 | 0.528 | 0.228 |
| C3 | SD phần dư FWL của A trong mẫu | 0.172 | 40.298 | 3.571 | 3.125 | 5.000 | 0.024 | 3.426 | 0.313 | 0.059 | 0.400 | 0.528 | 0.256 |
| C3 | SD thô của A trong mẫu | 0.400 | 93.918 | 8.333 | 6.250 | 25.000 | 0.130 | 9.923 | 0.313 | 0.059 | 0.400 | 0.528 | 0.136 |
| C3 | 0,5 σ | 0.500 | 117.397 | 12.500 | 8.333 | 25.000 | 0.199 | 18.116 | 0.313 | 0.059 | 0.400 | 0.528 | 0.106 |
| C3 | 1 σ = 234,8 ngày–độ | 1.000 | 234.794 | inf |  |  | 0.871 | 1419.525 | 0.313 | 0.059 | 0.400 | 0.528 | 0.032 |
| C4 | 0,21 (SD nhiệt sau FE của v4) | 0.210 | 49.307 | 4.167 | 3.571 | 6.250 | 0.032 | 3.988 | 0.312 | 0.059 | 0.400 | 0.527 | 0.228 |
| C4 | SD phần dư FWL của A trong mẫu | 0.171 | 40.254 | 3.571 | 3.125 | 5.000 | 0.024 | 3.429 | 0.312 | 0.059 | 0.400 | 0.527 | 0.256 |
| C4 | SD thô của A trong mẫu | 0.400 | 93.838 | 8.333 | 6.250 | 25.000 | 0.130 | 9.959 | 0.312 | 0.059 | 0.400 | 0.527 | 0.136 |
| C4 | 0,5 σ | 0.500 | 117.397 | 12.500 | 8.333 | 25.000 | 0.200 | 18.261 | 0.312 | 0.059 | 0.400 | 0.527 | 0.106 |
| C4 | 1 σ = 234,8 ngày–độ | 1.000 | 234.794 | inf |  |  | 0.872 | 1458.840 | 0.312 | 0.059 | 0.400 | 0.527 | 0.032 |
| C5 | 0,21 (SD nhiệt sau FE của v4) | 0.210 | 49.307 | 4.167 | 3.571 | 6.250 | 0.032 | 3.974 | 0.314 | 0.055 | 0.406 | 0.530 | 0.224 |
| C5 | SD phần dư FWL của A trong mẫu | 0.173 | 40.595 | 3.571 | 3.125 | 6.250 | 0.024 | 3.439 | 0.314 | 0.055 | 0.406 | 0.530 | 0.250 |
| C5 | SD thô của A trong mẫu | 0.406 | 95.214 | 8.333 | 6.250 | 25.000 | 0.133 | 10.192 | 0.314 | 0.055 | 0.406 | 0.530 | 0.134 |
| C5 | 0,5 σ | 0.500 | 117.397 | 12.500 | 8.333 | 25.000 | 0.198 | 18.010 | 0.314 | 0.055 | 0.406 | 0.530 | 0.107 |
| C5 | 1 σ = 234,8 ngày–độ | 1.000 | 234.794 | inf |  |  | 0.870 | 1391.098 | 0.314 | 0.055 | 0.406 | 0.530 | 0.034 |

**Bảng 2c. Spline FS10×[đoạn dưới, (A−q90)+]: hệ số đoạn trên (b2_doan_tren), đoạn dưới và hiệu**

| C | co_so | q90_A | ty_le_tren_q90 | b2_doan_tren | sd_tren | kappa_tren | ci90_lo | ci90_hi | p_tren | b2_doan_duoi | p_duoi | tren_tru_duoi | p_hieu | n | Delta |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C1 | lit | 0.5362 | 0.1000 | -0.0073 | 0.0477 | 0.9760 | -0.0859 | 0.0712 | 0.8851 | -0.0134 | 0.7303 | 0.0061 | 0.9181 | 59172 | 0.0129 |
| C1 | cont | 0.5362 | 0.1000 | 0.0011 | 0.0575 | 0.9768 | -0.0936 | 0.0957 | 0.9790 | -0.0156 | 0.6044 | 0.0167 | 0.8342 | 59172 | 0.0129 |
| C3 | lit | 0.5277 | 0.1000 | -0.0012 | 0.0050 | 0.9538 | -0.0094 | 0.0069 | 0.8042 | -0.0023 | 0.6324 | 0.0010 | 0.8521 | 93601 | 0.0072 |
| C3 | cont | 0.5277 | 0.1000 | -0.0000 | 0.0049 | 0.9566 | -0.0081 | 0.0081 | 0.9970 | -0.0010 | 0.8382 | 0.0010 | 0.9031 | 93601 | 0.0072 |
| C4 | lit | 0.5268 | 0.1000 | 0.2875 | 0.0929 | 0.9551 | 0.1346 | 0.4403 | 0.0060 | 0.1092 | 0.1628 | 0.1783 | 0.1069 | 97526 | 0.2134 |
| C4 | cont | 0.5268 | 0.1000 | 0.2500 | 0.0939 | 0.9577 | 0.0956 | 0.4043 | 0.0060 | 0.0861 | 0.2208 | 0.1638 | 0.2168 | 97526 | 0.2134 |
| C5 | lit | 0.5302 | 0.1000 | -0.1461 | 0.3199 | 0.9454 | -0.6724 | 0.3801 | 0.5954 | -0.2648 | 0.2138 | 0.1186 | 0.7393 | 86143 | 0.3076 |
| C5 | cont | 0.5302 | 0.1000 | -0.0650 | 0.3290 | 0.9541 | -0.6062 | 0.4761 | 0.8402 | -0.1616 | 0.4176 | 0.0966 | 0.8202 | 86143 | 0.3076 |

**Cách đọc.** Biến thiên dùng để nhận dạng rất hẹp. Sau khi khử FE ngân hàng và division×năm, phần dư của H có SD 0,21σ (49 ngày–độ), và chỉ 109–177 dòng (khoảng 0,2%) có phần dư ≥ +1σ. So với khí hậu 1981–2005 của chính footprint, mức +1σ (234,8 ngày–độ) chưa từng xảy ra ở 87% ngân hàng–năm. Xấp xỉ chuẩn cho chu kỳ trung vị khoảng 1-trong-1.300 năm. Trong khi đó, 0,21σ ứng với mùa nóng 1-trong-4 năm và 0,5σ ứng với 1-trong-12,5 năm.

Mọi θ tính 'cho +1 SD nhiệt' vì vậy là ngoại suy tuyến tính khoảng 5 lần biên độ biến thiên điển hình. Quy về một cú sốc 1-trong-4 năm thì phải nhân θ với khoảng 0,2. Spline không cho thấy độ dốc khác nhau giữa hai đoạn: đoạn trên của C1, C3, C5 có p ≥ 0,60. Riêng C4, đoạn trên là 0,29 (p 0,006) so với đoạn dưới 0,11 (p 0,16), nhưng hiệu 0,18 không có ý nghĩa (p 0,11; bản liên tục p 0,22).


## Bước 3. Pass-through từ doanh thu trồng trọt

R = ln trung bình doanh thu trồng trọt năm t và t+1 của footprint (trọng số W, độ phủ ≥ 0,5) trừ ln doanh thu gốc 2001–05; D = FS10·R; t ≤ 2021. π2 là hệ số của H×FS10 khi hồi quy D trên vế phải chuẩn, cùng mẫu với θ (mẫu θ ∩ {R có số}, winsor lại trong mẫu này). F_hoan_vi = (π2/sd hoán vị)². Tập AR 90% = {b0: p_hoán vị(θ − b0·π2) > 0,10}, tính trên lưới [−1; 1] bước 0,005 và lưới rộng [−20; 20] bước 0,05.

**Bảng 3**

| C | n | theta_cung_mau | sd_theta | pi2 | sd_pi2 | kappa | p_pi2 | F_hoan_vi | F_kappa | b_Wald | AR90_luoi_1 | AR90_luoi_20 | R_tb | R_sd |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C1 | 57778 | -0.0158 | 0.0183 | -0.1309 | 0.0364 | 0.9653 | 0.0020 | 12.9311 | 12.9311 | 0.1203 | [-0.125; 0.435] | [-0.100; 0.400] | 0.4978 | 0.4434 |
| C2 | 46054 | -0.0031 | 0.0059 | -0.1431 | 0.0458 | 0.8776 | 0.0030 | 9.7437 | 9.7437 | 0.0214 | [-0.065; 0.085] | [-0.050; 0.050] | 0.5020 | 0.4303 |
| C3 | 79658 | 0.0013 | 0.0033 | -0.1087 | 0.0326 | 0.9750 | 0.0030 | 11.1577 | 11.1577 | -0.0118 | [-0.070; 0.045] | [-0.050; 0.000] | 0.5033 | 0.4662 |
| C5 | 76416 | -0.2126 | 0.1519 | -0.1080 | 0.0329 | 0.9770 | 0.0030 | 10.7980 | 10.7980 | 1.9680 | [-0.310; 1.000] (chạm biên lưới) | [-0.300; 7.200] | 0.5072 | 0.4652 |

**Cách đọc.** First stage mạnh theo hoán vị. Vì D = FS10·R, π2 là độ nhạy của R (log doanh thu trồng trọt hai năm của footprint) với nhiệt: −0,11 đến −0,14 log-điểm cho +1σ (p 0,002–0,003; F hoán vị 9,7–12,9, riêng C2 dưới 10), gần mức −0,125 của RQ-0 cấp hạt trong v4. Tập AR 90% cho b: C1 [−0,125; 0,435], C2 [−0,065; 0,085], C3 [−0,070; 0,045]. Tập của C5 chạm biên lưới [−1; 1]; trên lưới rộng là [−0,30; 7,2].

Đọc cho ngân hàng 100% nông nghiệp (FS10 = 10): doanh thu mất 10% (ΔR = −0,1) cho Δy = −b. Khi đó NCO cộng dồn 7 năm nằm trong [−0,435; +0,125] điểm % dư nợ, dự phòng (C2) trong [−0,085; +0,065], quá hạn sớm (C3) trong [−0,045; +0,070]. Mọi tập đều chứa 0. Mức tăng tổn thất lớn nhất còn tương thích với dữ liệu là khoảng 0,13 điểm % dư nợ cho mỗi 10% doanh thu mất ở một ngân hàng thuần nông.


## Bước 4. CI bằng đảo kiểm định; sai số Monte Carlo của C2

Giả thuyết đơn θ = θ0: y_h − θ0·a_h·H×FS10 với Σ w_h a_h = 1, nên thống kê là |θ* − θ0·β2*(H×FS10)|, so với |θ̂ − θ0|. Cách phân bổ a_h không làm đổi thống kê. Lưới θ̂ ± 8 sd (3201 điểm). Y đã winsor trước khi điều chỉnh.

**Bảng 4a. CI đảo kiểm định (R = 2000, cùng một bộ hoán vị cho mọi θ0)**

| C | theta | R | ci_dao_lo | ci_dao_hi | lien_thong | ci_v4_lo | ci_v4_hi | ci_q_lo | ci_q_hi | Delta | tuong_duong_dao | tuong_duong_v4 | x_mean | x_sd |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C1 | -0.01196 | 2000 | -0.04592 | 0.02088 | True | -0.04256 | 0.01864 | -0.03733 | 0.02416 | 0.01287 | False | False | -0.04662 | 0.14256 |
| C2 | -0.00226 | 2000 | -0.01132 | 0.00844 | True | -0.01199 | 0.00747 | -0.01286 | 0.00707 | 0.01200 | True | True | -0.05715 | 0.18315 |
| C3 | -0.00083 | 2000 | -0.00600 | 0.00419 | True | -0.00563 | 0.00397 | -0.00589 | 0.00375 | 0.00720 | True | True | -0.03575 | 0.11772 |
| C4 | 0.17525 | 2000 | 0.09987 | 0.25526 | True | 0.09918 | 0.25132 | 0.08472 | 0.23832 | 0.21336 | False | False | -0.03598 | 0.11745 |
| C5 | -0.14398 | 2000 | -0.42216 | 0.10926 | True | -0.39267 | 0.10471 | -0.37039 | 0.13619 | 0.30757 | False | False | -0.03760 | 0.12300 |

**Bảng 4b. C2: dao động Monte Carlo của cận CI (10.000 hoán vị seed v3)**

| kieu | lo_tb | lo_sd | hi_tb | hi_sd | v4lo_tb | v4lo_sd | so_lan | ty_le_tuong_duong_dao | ty_le_tuong_duong_v4 |
|---|---|---|---|---|---|---|---|---|---|
| bootstrap 2000 | -0.011274 | 0.000240 | 0.008435 | 0.000281 |  |  | 300 | 0.996667 |  |
| tập rời 2000 | -0.011078 | 0.000182 | 0.008373 | 0.000341 |  |  | 5 | 1.000000 |  |
| v4: bootstrap 1000 |  |  |  |  | -0.011986 | 0.000212 | 2000 |  | 0.525500 |
| v4: tập rời 1000 |  |  |  |  | -0.011635 | 0.000276 | 10 |  | 0.900000 |

**Cách đọc.** CI đảo kiểm định rộng hơn CI kiểu v4 khoảng 2–9% nhưng không đổi kết luận. C2 [−0,0113; 0,0084] và C3 [−0,0060; 0,0042] vẫn nằm trong ±Δ; C1, C4, C5 vẫn không. Với C2, CI mới lệch sang phải nên cận dưới cách Δ xa hơn (−0,0113 so với −0,0120 của v4; Δ = 0,0120).

Sai số Monte Carlo: cận dưới kiểu v4 của C2 (−0,0119948, cách Δ chỉ 1·10⁻⁶) có SD Monte Carlo khoảng 2·10⁻⁴. Bootstrap trên 1000 hoán vị của v4 cho 'tương đương' ở 52,6% số lần; 10 tập rời 1000 hoán vị cho 9/10. Như vậy phân loại '0' của C2 trong v4 chỉ ngang một lần tung đồng xu theo sai số mô phỏng. Bản đảo kiểm định R = 2000 cho 'tương đương' ở 99,7% số lần bootstrap và 5/5 tập rời (SD cận dưới 0,0002).


## Bước 5. Độ trễ phân phối của NCO năm s

y = NCOc_h0 năm s (2007–2024, winsor trong mẫu). H(s−k) = W_{b,s}·G(s−k)/σ, dùng trọng số tiền gửi năm s vì footprint không có trước 2005. Hoán vị chung năm thời tiết 2001–2024 (derangement), seed 20261217. FE như v4.

**Bảng 5**

| thanh_phan | theta | sd_perm | kappa | ci90_lo | ci90_hi | p_RI | n |
|---|---|---|---|---|---|---|---|
| β2,k=0 | 0.0063 | 0.0054 | 0.9641 | -0.0025 | 0.0151 | 0.2338 | 97525 |
| β2,k=1 | 0.0020 | 0.0052 | 0.9698 | -0.0065 | 0.0106 | 0.6993 | 97525 |
| β2,k=2 | -0.0054 | 0.0049 | 0.9723 | -0.0135 | 0.0027 | 0.2757 | 97525 |
| β2,k=3 | -0.0039 | 0.0051 | 0.9790 | -0.0123 | 0.0045 | 0.4605 | 97525 |
| β2,k=4 | 0.0001 | 0.0050 | 1.0133 | -0.0082 | 0.0085 | 0.9760 | 97525 |
| β2,k=5 | -0.0015 | 0.0051 | 1.0299 | -0.0102 | 0.0072 | 0.7792 | 97525 |
| β2,k=6 | 0.0046 | 0.0050 | 1.0362 | -0.0040 | 0.0132 | 0.3646 | 97525 |
| θ_DL = Σ β2k | 0.0023 | 0.0137 | 0.8635 | -0.0201 | 0.0248 | 0.8821 | 97525 |
| Σ β1k (FS10 = 0) | 0.0113 | 0.0623 | 0.9636 | -0.0912 | 0.1138 | 0.8392 | 97525 |

**Cách đọc.** Tổng hệ số trễ θ_DL = +0,0023 (sd 0,0137; κ 0,86; CI90 [−0,020; 0,025]; p 0,88). Không hệ số trễ nào khác 0 (p ≥ 0,23); dấu dương ở k = 0–1 và k = 6, âm ở k = 2–3.

θ_DL tương ứng NCO cộng dồn 7 năm sau cú sốc nhưng dùng mọi năm NCO 2007–2024 và mọi cú sốc 2001–2024. CI hẹp hơn C1 khoảng 26% và tâm gần 0 hơn (+0,002 so với −0,012), nhưng vẫn vượt Δ = 0,0129 ở cả hai phía, nên vẫn 'không kết luận'. Giả định cần nêu: trọng số footprint năm s được áp cho nhiệt năm s−k.


## Bước 6. Bỏ FE ngân hàng; split-panel jackknife theo năm

**Bảng 6a. Không FE ngân hàng (thêm mức FS10, z_size, z_liq, z_lat). CẢNH BÁO: suy luận hoán vị không hợp lệ ở đặc tả này. Nhiệt hoán vị tương quan 0,85–0,88 với nhiệt thật (khác biệt khí hậu giữa ngân hàng được giữ qua mọi π; sau khi khử TB ngân hàng, tương quan còn 0,07–0,09), nên phân phối hoán vị nằm quanh ước lượng cắt ngang. CI và p chỉ ghi để minh bạch, không dùng để kết luận**

| C | theta_v4 | theta_khong_FE_NH | TB_hoan_vi | theta_tru_TB | sd_perm | kappa | ci90_lo_KHONG_HOP_LE | ci90_hi_KHONG_HOP_LE | p_RI | lech_tren_Delta | n |
|---|---|---|---|---|---|---|---|---|---|---|---|
| C1 | -0.0120 | 0.0266 | 0.0244 | 0.0022 | 0.0023 | 1.0259 | 0.0227 | 0.0305 | 0.1648 | 2.9955 | 59172 |
| C2 | -0.0023 | -0.0171 | -0.0183 | 0.0011 | 0.0015 | 1.0044 | -0.0196 | -0.0147 | 0.7582 | -1.2396 | 47163 |
| C3 | -0.0008 | -0.0001 | -0.0000 | -0.0001 | 0.0003 | 1.0074 | -0.0006 | 0.0004 | 0.8102 | 0.1057 | 93601 |
| C4 | 0.1753 | 0.0748 | 0.0563 | 0.0185 | 0.0052 | 1.0070 | 0.0662 | 0.0834 | 0.0010 | -0.4708 | 97526 |
| C5 | -0.1440 | -0.2397 | -0.2283 | -0.0115 | 0.0161 | 1.0134 | -0.2665 | -0.2129 | 0.2398 | -0.3113 | 86143 |

**Bảng 6b. Split-panel jackknife: θ_SPJ = 2θ − TB(θ nửa đầu, θ nửa sau); T lẻ thì lấy trung bình hai cách chia; phân phối hoán vị dựng cùng π; κ = 1**

| C | theta_v4 | theta_SPJ | sd_perm | ci90_lo | ci90_hi | p_RI | lech_tren_Delta | cac_nua |
|---|---|---|---|---|---|---|---|---|
| C1 | -0.0120 | -0.0058 | 0.0265 | -0.0494 | 0.0378 | 0.8482 | 0.4769 | a: 2007–2012 → -0.0316; 2013–2019 → -0.0093; b: 2007–2013 → -0.0267; 2014–2019 → -0.0048 |
| C2 | -0.0023 | -0.0071 | 0.0071 | -0.0187 | 0.0045 | 0.3137 | -0.4001 | a: 2007–2011 → -0.0081; 2012–2016 → 0.0132 |
| C3 | -0.0008 | 0.0022 | 0.0029 | -0.0026 | 0.0069 | 0.4665 | 0.4155 | a: 2007–2015 → 0.0027; 2016–2024 → -0.0104 |
| C4 | 0.1753 | 0.2016 | 0.0492 | 0.1206 | 0.2826 | 0.0020 | 0.1234 | a: 2007–2015 → 0.1371; 2016–2024 → 0.1607 |
| C5 | -0.1440 | -0.2458 | 0.1838 | -0.5481 | 0.0565 | 0.1878 | -0.3309 | a: 2007–2014 → -0.1358; 2015–2023 → 0.0717; b: 2007–2015 → -0.1371; 2016–2023 → 0.0324 |

**Cách đọc.** Bỏ FE ngân hàng làm θ đổi mạnh: C1 từ −0,012 thành +0,027 (+3,0Δ), C2 thành −0,017 (−1,2Δ), C4 thành 0,075 (−0,47Δ). Nhưng ở đặc tả này, nhiệt hoán vị gần trùng nhiệt thật theo mặt cắt (tương quan 0,85–0,88), nên phép hoán vị năm không kiểm định được gì; phần dịch chuyển phản ánh khác biệt cắt ngang giữa vùng nóng và vùng mát. Đây là lý do FE ngân hàng là cần thiết, không phải bằng chứng mới về tác động.

Split-panel jackknife: C4 0,202 (p 0,002), C1 −0,006, C2 −0,007, C3 +0,002, C5 −0,246. Mọi mức dịch đều dưới nửa Δ (lớn nhất 0,48Δ ở C1), nên không thấy thiên lệch của FE ngân hàng trong panel ngắn đủ lớn để đổi kết luận. Tuy vậy, hai nửa mẫu khác nhau rõ ở C2 (−0,008 so với +0,013) và C3 (+0,003 so với −0,010).


## Bước 7. FarmShare sạch và rò rỉ FarmShare_pre

fsc: FS10 = 10 × trung bình 2002–04 của (đất NN + vay SX NN)/tổng dư nợ, lấy từ Call Report E41 (`rq3_e41/out/cr_1994_2004.parquet`). fso: FS gốc trên đúng tập ngân hàng có FS 2002–04, dùng để tách phần do đổi mẫu. leak: bỏ (b,t) có cửa sổ FarmShare_pre kết thúc ở năm ≥ t. Cửa sổ được dựng lại từ phase1, khớp 100% farmshare_pre của 8.242 ngân hàng, tỷ lệ dòng rò rỉ 0,08711, trùng D35.

**Bảng 7**

| C | ban | theta | sd_perm | kappa | ci90_lo | ci90_hi | p_RI | n | NH | theta_v4 | lech_tren_Delta | Delta | tuong_quan_FS |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C1 | FS gốc, NH có FS 2002–04 | 0.0039 | 0.0175 | 0.9573 | -0.0249 | 0.0326 | 0.8482 | 53381 | 5226 | -0.0120 | 1.2295 | 0.0129 |  |
| C1 | FS sạch 2002–04 | 0.0110 | 0.0181 | 0.9555 | -0.0189 | 0.0408 | 0.5594 | 53381 | 5226 | -0.0120 | 1.7816 | 0.0129 | 0.9816 |
| C1 | FS gốc, bỏ dòng rò rỉ | 0.0006 | 0.0162 | 1.0220 | -0.0266 | 0.0278 | 0.9780 | 52507 | 5768 | -0.0120 | 0.9786 | 0.0129 |  |
| C2 | FS gốc, NH có FS 2002–04 | -0.0009 | 0.0056 | 0.8703 | -0.0102 | 0.0084 | 0.8561 | 42975 | 5223 | -0.0023 | 0.1137 | 0.0120 |  |
| C2 | FS sạch 2002–04 | 0.0014 | 0.0063 | 0.8692 | -0.0090 | 0.0118 | 0.8182 | 42975 | 5223 | -0.0023 | 0.3032 | 0.0120 | 0.9817 |
| C2 | FS gốc, bỏ dòng rò rỉ | -0.0015 | 0.0051 | 0.9318 | -0.0100 | 0.0069 | 0.7532 | 40521 | 5748 | -0.0023 | 0.0604 | 0.0120 |  |
| C3 | FS gốc, NH có FS 2002–04 | -0.0012 | 0.0030 | 0.9626 | -0.0062 | 0.0038 | 0.6873 | 82625 | 6248 | -0.0008 | -0.0508 | 0.0072 |  |
| C3 | FS sạch 2002–04 | -0.0009 | 0.0028 | 0.9590 | -0.0054 | 0.0037 | 0.7463 | 82625 | 6248 | -0.0008 | -0.0051 | 0.0072 | 0.9816 |
| C3 | FS gốc, bỏ dòng rò rỉ | -0.0021 | 0.0031 | 1.0285 | -0.0073 | 0.0030 | 0.4765 | 85364 | 7097 | -0.0008 | -0.1798 | 0.0072 |  |
| C4 | FS gốc, NH có FS 2002–04 | 0.1701 | 0.0471 | 0.9634 | 0.0926 | 0.2476 | 0.0020 | 85878 | 6504 | 0.1753 | -0.0240 | 0.2134 |  |
| C4 | FS sạch 2002–04 | 0.1547 | 0.0464 | 0.9587 | 0.0784 | 0.2311 | 0.0030 | 85878 | 6504 | 0.1753 | -0.0961 | 0.2134 | 0.9816 |
| C4 | FS gốc, bỏ dòng rò rỉ | 0.1772 | 0.0485 | 1.0296 | 0.0950 | 0.2595 | 0.0020 | 88916 | 7360 | 0.1753 | 0.0094 | 0.2134 |  |
| C5 | FS gốc, NH có FS 2002–04 | -0.1719 | 0.1538 | 0.9547 | -0.4248 | 0.0811 | 0.2827 | 76341 | 6041 | -0.1440 | -0.0907 | 0.3076 |  |
| C5 | FS sạch 2002–04 | -0.1026 | 0.1436 | 0.9525 | -0.3388 | 0.1336 | 0.4745 | 76341 | 6041 | -0.1440 | 0.1345 | 0.3076 | 0.9816 |
| C5 | FS gốc, bỏ dòng rò rỉ | -0.1838 | 0.1592 | 1.0169 | -0.4500 | 0.0825 | 0.2537 | 78237 | 6816 | -0.1440 | -0.1293 | 0.3076 |  |

**Cách đọc.** FS sạch 2002–04 tương quan 0,98 với FarmShare_pre. Trên cùng tập ngân hàng, đổi FS chỉ dịch θ ít: C1 +0,007 (0,55Δ), C2 +0,002 (0,19Δ), C3 +0,0003, C4 −0,015 (−0,07Δ), C5 +0,069 (0,22Δ). So với v4, C1 dịch tổng cộng +1,78Δ, nhưng phần lớn là do đổi mẫu: riêng việc giới hạn vào 5.226 ngân hàng có số liệu 2002–04 đã dịch C1 +1,23Δ.

Bỏ 8,7% dòng có cửa sổ FarmShare_pre chứa năm sốc (80% trong số đó là năm 2007): C1 từ −0,012 thành +0,001 (+0,98Δ), C3 thành −0,002 (−0,18Δ); C2, C4, C5 dịch ≤ 0,13Δ. C4 có ý nghĩa ở mọi bản (p ≤ 0,003). C1 nhạy với năm 2007 và với tập ngân hàng, cùng hướng với v4 (C1 nhạy khi bỏ vùng hay năm), nhưng mọi bản đều vẫn 'không kết luận'.


## Lỗi và thiếu

- Không có job lỗi hay thiếu.

- 52/52 job chạy xong, không có lỗi chương trình. Selftest đạt: π, W, G và D5 đều trùng v3.
- Bước 6a: suy luận hoán vị không hợp lệ khi bỏ FE ngân hàng (xem cảnh báo ở Bảng 6a); chỉ đọc ước lượng điểm.
- Bước 3: θ được ước lượng lại trên mẫu có R (t ≤ 2021) và winsor lại trong mẫu đó, nên khác v4 (C1 −0,0158 so với −0,0120). Lưới AR rộng có bước 0,05, kém mịn hơn lưới hẹp (bước 0,005). Tập của C5 chạm biên lưới hẹp.
- Bước 2: cơ sở 'lit' gián đoạn tại nút. Chu kỳ 1-trong-N kinh nghiệm bị chặn ở 25 năm (chuỗi 1981–2005), nên hiện 'inf' khi mức chưa từng xảy ra. N theo xấp xỉ chuẩn vô hạn ở các footprint có SD khí hậu bằng 0 (cảnh báo chia 0 trong log, không ảnh hưởng trung vị).
- Bước 4: thống kê đảo kiểm định không chuẩn hoá và không nhân κ; y được winsor trước khi trừ θ0·H×FS10.
- Bước 5: footprint năm s được áp cho nhiệt năm s−k, vì footprint không có trước 2005.
- Dữ liệu: 07_ffiec_ag_bank_year.parquet hỏng (6.346 byte, không phải parquet), nên run_p2 và mọi phép dựa vào lookup không chạy được. 12_ffiec_ri_rce_extract.py thiếu ở ~/mnt. Thư mục RMA thô đã dời lúc 21:57 ngày 17/12, trong khi _pap_common.py:19 vẫn trỏ đường cũ. Không phép nào ở trên dùng các tệp này.
