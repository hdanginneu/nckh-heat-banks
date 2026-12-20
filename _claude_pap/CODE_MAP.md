# CODE_MAP — RQ3 v3 (nhánh `v3-data-and-code`)

Bản đồ code cho bài "Nhiệt cực đoan và rủi ro tín dụng của ngân hàng cộng đồng nông nghiệp Mỹ: tác động lớn nhất có thể là bao nhiêu?" (bản thảo v4, 21/11/2026).

- **Trạng thái:** đã làm xong Bước 0–4 (26/11/2026) và rà lại cho nhất quán. File này không đóng băng.
- **Nhãn:** **[F]** đã kiểm (kèm file:dòng hoặc lệnh); **[I]** suy luận; **[?]** chưa kiểm.
- **Cách đọc:** số dòng trích dẫn là số dòng thật trong file. Đường dẫn trong các bảng tính từ `_claude_pap/`, trừ khi ghi khác. Mục "Tóm tắt phát hiện" ngay dưới đây gom mọi phát hiện; chi tiết nằm ở các mục 0b–4.

## Tóm tắt phát hiện (tra cứu nhanh)

**A. Bài viết khác code hoặc dữ liệu: cần sửa trong bản thảo** (không sửa bản thảo ở đây)

| ID | Chỗ trong bài | Sửa thành / bổ sung | Chi tiết |
|---|---|---|---|
| F3-1 | Bảng 5.4 dòng 2; §5.6 "Độ ổn định của C4" | tỷ số khi bỏ từng năm: 0,82–**1,07** (không phải 1,16) | 3.2 |
| F2-6 | §3.2 (và nhãn Hình 5.1, `rq3_ins/RESULTS_INS.md:7`) | SD nhiệt cấp hạt **234,1** (không phải 232,7) | 2.4 |
| F4-1 | §4.5; Phụ lục A | file kết quả thật đầu tiên ghi lúc **13:35:34** giờ VN (06:35 UTC); 14:00 là giờ của các bảng tổng hợp | 4.2 |
| F4-2 | §3.2 "Doanh thu trồng trọt" | mẫu RQ-0 không lọc theo baseline 2001–05; còn 17 dòng của 1 hạt thiếu baseline | 4.1 |
| D0-3 | §3.3, câu về mẫu số chung | LIQ không chia dư nợ (điểm % tài sản) | 0b |
| F2-4 | §4.1 (z gồm "vĩ độ trụ sở, cấp ngân hàng") | z_lat là vĩ độ hạt trụ sở **t−1, thay đổi theo năm** (654 NH) | 2.4 |
| F2-5 / L4 | §3.1 | thêm: z_size, z_liq cũng là TB 3 quan sát đầu, rò rỉ 8,73% dòng (PAP đã nêu, bài chưa) | 2.4, 4.3 |
| D0-5 | §4.3 | p hoán vị = (1 + #)/(1 + R) | 0b |
| F3-3 | §4.3, §4.5 | P1–P3 dùng dãy hoán vị riêng (seed 20261120); E41 seed 20261116 | 3.2 |
| F3-2 | §D.1 "Bỏ từng vùng và từng năm" | ghi cùng một loại đại lượng (độ lệch hoặc θ) cho C1, C2, C5 | 3.2 |
| F3-4 | chú thích Bảng 6.1 | 6,19 là tỷ số của hai trung vị, không phải trung vị của tỷ số | 3.2 |
| F3-6 | §6.1 "Gộp hai mẫu" | độc lập giữa hai mẫu chỉ là xấp xỉ (cửa sổ outcome và ngân hàng trùng nhau) | 3.2 |
| F3-7 | §5.1 "24 trên 26" | hai đặc tả còn lại là placebo và hệ số tương tác | 3.2 |

**B. Code và quy trình** (không sửa file đóng băng; chỉ ghi nhận)

| ID | Nội dung | Mức |
|---|---|---|
| F1-1, F1-2 | `verify_hashes.py` không kiểm hash của 5 nhánh mở rộng, cũng không kiểm hash dữ liệu | thấp; `guard_real` và `freeze_v3.py --verify` mới là chốt chặn thật (F1-3, F2-2) |
| F2-3 | module v1/v2 được `run_v3` import không nằm trong `hashes_frozen_v3.json` | thấp (26/11 vẫn khớp) |
| F2-9 | nhánh `rq3_rob`, `rq3_e41`, `rq3_b` không băm dữ liệu; guard dùng `assert` | thấp–vừa |
| F2-7 | CI phân vị dùng max(1, κ), PAP viết κ | rất thấp (code bảo thủ hơn) |
| F3-5 | hằng số gõ tay trong `final_numbers.py`, `checks_d.py` | thấp |
| F4-3 | cờ hao hụt `EX_h` tính trên mẫu của C1 cho mọi θ | rất thấp |
| F3-10 / L11 | R7 chia nhóm theo nhiệt TB cả giai đoạn; R8 thiếu hiệu ứng mức của FS10_l1 | thấp (kiểm tra phụ) |

**C. Dữ liệu (ảnh hưởng việc chạy lại, không ảnh hưởng kết quả đã có)**

| ID | Nội dung | Chi tiết |
|---|---|---|
| F4-4 | ⚠ OneDrive: 4 file bị đổi nội dung khi được đọc, trong đó có đầu vào `07_ffiec_ag_bank_year.parquet`; còn nhiều file `dataless`, gồm `02_bank_exposure_group.parquet` và `phase2_sod_bank_year.parquet` | 4.0 |
| F4-5 | gói `data_inputs` thiếu `_claude_eda/out/tab/{bank_year_heat, bank_year_ppt, bank_thrift_flag}.parquet`, nên không chạy lại được `scripts/11_build_bank_panel.py` | 4.0 |

**D. PAP:** D0-1, PAP §4.2 ghi tự tương quan 0,24 do lấy nhầm số của Nhiệt×FS; bài v4 đã sửa thành 0,07–0,08, khớp code.

**E. Chưa kiểm [?]:**
- công thức `farmshare_pre` và GDD (code nằm ngoài repo);
- các số độ phủ ở §3.3–3.4 (4%/99%; 97–100%; lãi suất 4,8–8,3%; mức bảo hiểm p10/p90 và các tương quan);
- Hình 5.2 (tỷ lệ hoán vị nằm trong ±Δ);
- tương quan nhiệt cấp hạt 0,03 ở Bảng D1;
- FarmShare/z của E41 (L12);
- nửa sau (worker/collect) của `run_p2/p3/rob/e41/b.py`.

## 0. Bài cần gì từ code (tóm tắt từ bản thảo v4 §1, §3–4, Bảng 5.1, Phụ lục A và PAP_v3.md)

1. **Câu hỏi.** RQ-0: mùa nóng (ngày–độ > 29°C, tháng 4–9) có làm giảm ln doanh thu trồng trọt cấp hạt (BEA CAINC45, 2006–2022; FE hạt + division×năm, Conley 1.000 km, trễ 2)? RQ-A: tổn thất cộng dồn đến t+6; RQ-B: căng thẳng lộ sớm (quá hạn) hay muộn (dự phòng); RQ-C: thanh khoản, dư nợ NN, giá tín dụng, vai trò bảo hiểm.
2. **Phương trình (4.1)** cho mỗi outcome k, h = 0..6: Δʰy = β₂·H×FS10 + β₁·H + Σ_z γ_z·H×z + δ′X + α_b + τ_{division×t} + Σ_{s≠s0} 1[t=s](φ_s·FS10 + ψ_{z,s}·z) + ε; z = {size, liq, lat}; X = mưa năm t (bậc 1, 2) + 3 control ngân hàng năm t−1. H = nhiệt cân theo tiền gửi chi nhánh **năm t−1**, chia σ cố định (bài: 234,8; PAP: hằng số v1 trong `bank_scales.json`). FS10 = 10 × FarmShare_pre (TB 3 quan sát đầu).
3. **Năm thống kê.** C1 = β₂(NCO cộng dồn, h=6), t 2007–2019. C2 = TB β₂(ALLOW, h=3..6) − TB β₂(ALLOW, h=0..1), t 2007–2016, bỏ (b,t) có năm đầu báo RCONJJ30 trong [t, t+h]. C3 = TB β₂(PDNA đất NN, h=0,1), 2007–2024. C4 = β₂(ΔLIQ, h=0), 2007–2024. C5 = β₂(AG, h=2), 2007–2023.
4. **Outcome:** thay đổi t−1 → t+h, điểm %, mẫu số = tổng dư nợ **t−1 cố định cho mọi h** (trừ LIQ: điểm % tài sản); thiếu bất kỳ năm nào trong [t, t+h] → NaN, không điền 0.
5. **Mẫu:** C2, C3 dùng **mẫu chung** ∩_h S_{k,h}; winsorize y ở **1%/99% trong mẫu, riêng từng h**.
6. **Hoán vị:** R = 1.000 hoán vị năm thời tiết 2006–2024 **không điểm cố định**; seed `default_rng([20261115, khối])`, 10 hoán vị/khối; H* = Σ_c w_{b,t,c}·GDD_{c,π(t)}/σ (trọng số, outcome, control, FE giữ nguyên); cùng dãy π cho mọi outcome/h/phân tích phụ của PAP v3 (P2, P3 và E41 có PAP riêng, seed riêng; F3-3). p_RI = (1 + #{|θ*| ≥ |θ̂|})/(1 + R), hai phía.
7. **Westfall–Young:** step-down max-|t| trên họ C1–C5, t = θ/sd hoán vị của từng θ, dùng chung π. Phát hiện ⇔ p_WY < 0,05.
8. **TOST:** CI90 = θ̂ ± 1,645·sd_r(θ*)·max(1, κ); κ = √(median_r RSS*_x / RSS_x), RSS_x = biến thiên còn lại của cột H×FS10 sau khi khử FE, control và các cột nhiệt khác (chỉ dùng ma trận thiết kế). Tương đương ⇔ CI90 ⊂ (−Δ, Δ). Δ: C1 0,0129; C2 0,0120; C3 0,0072; C4 0,213; C5 0,308 (`sesoi_v3.json`). Bản phi tham số [θ̂ − κ·q95, θ̂ − κ·q05] báo kèm.
9. **Phân loại:** + / − nếu p_WY < 0,05 (theo dấu); 0 nếu không phát hiện và TOST đạt; ? nếu không.
10. **Kiểm code bắt buộc:** bộ ước lượng nhanh `V3Design.beta` khớp `fit_lp` (< 1e−8; bài báo 3e−13); đồng nhất thức cộng dồn = tổng dòng (không winsorize); code từ chối chạy dữ liệu thật nếu hash PAP/code/dữ liệu không khớp.
11. **Kết quả đích (Bảng 5.1):** C1 −0,0120 (sd 0,0186; ?); C2 −0,0023 (0,0059; 0, sát ngưỡng: cận dưới −0,0119948 vs Δ 0,0119958); C3 −0,0008 (0,0029; 0); C4 +0,1753 (0,0462; p_WY 0,002; +); C5 −0,1440 (0,1512; ?); n = 59.172 / 47.163 / 93.601 / 97.526 / 86.143; κ = 0,88–0,97.

**Vị trí:**
- Repo: `~/Projects/NCKH NEU /nckh-heat-banks` (lưu ý dấu cách sau "NEU").
- Dữ liệu: qua symlink trong repo → `~/mnt/NCKH - NEU/…` → OneDrive `NCKH - NEU/_handoff_v3/data_inputs/…`. Một số mục trong `data_inputs` lại là symlink tới thư mục OneDrive chính (xem 1.1 và 4.0).
- `PAP_v3.md` trong repo trùng hash với bản trên Drive (277645e3…) [F, shasum].

## 0b. Khác biệt giữa tài liệu (bài ↔ PAP), phát hiện ở Bước 0; trạng thái cập nhật đến Bước 4

| # | Chỗ | Bài v4 nói | PAP_v3 nói | Ghi chú |
|---|---|---|---|---|
| D0-1 | Tự tương quan nhiệt | 0,07–0,08 (§4.1, BAI_BAO dòng 197) | 0,24 sau FE (PAP dòng 115) | **Kết luận: bài đúng, PAP ghi nhầm.** README nhóm bước 10 ghi đã sửa ở v4. Bước 1: nguồn của 0,24 là `DECISIONS.md:75` (F-15), ghi đó là tương quan t–t+1 của **Nhiệt×FS**, không phải của nhiệt; PAP §4.2 dùng số này như tự tương quan của nhiệt [I: ghi nhầm khi soạn PAP]. **Bước 2:** `rq3_b/checks_a3.py` → `rq3_b/results_real/a3_autocorr.json` cho tương quan phần dư 0,066 (2006–2024) và 0,081 (2007–2024), sd phần dư 0,209–0,210 → khớp bài (0,07–0,08 và 0,21) [F]. Script này không đóng băng, là mô tả làm sau |
| D0-2 | σ chuẩn hoá nhiệt | 234,8 ngày–độ (§3.2) | "hằng số v1, `bank_scales.json`" (PAP dòng 44) | **Đã giải (Bước 1):** `_claude_pap/out/bank_scales.json` có `sd_gdd_bank` = 234,79366746505397, ghi bởi `scripts/11_build_bank_panel.py:164` [F]. Khớp |
| D0-3 | Mẫu số LIQ | §3.3: "mẫu số là tổng dư nợ t−1" cho mọi biến (dòng 153); Bảng 3.1 ghi LIQ "điểm % tài sản" | "trừ LIQ" (PAP dòng 52) | **Bước 2:** `build_v3.py:69` tính `LIQ_h` = 100·(liq_{t+h} − liq_{t−1}), không chia dư nợ [F]. Code khớp PAP; câu chung ở §3.3 của bài chưa chính xác |
| D0-4 | FarmShare_pre rò rỉ thời gian | 8,7% quan sát có cửa sổ 3 năm chứa t hoặc t+1 (§3.1) | Hạn chế 5 (PAP dòng 318) | **Bước 3:** `rq3_rob/checks_d.py:39–42` (D35), dùng cột `pre_last_year` của `02_bank_exposure_group.parquet` (`run_rob.py`, hàm `panel`) → 0,0871 [F]. 6.547/8.254 ngân hàng có cửa sổ kết thúc ở năm 2007. Code tính cửa sổ nằm ngoài repo [?] |
| D0-5 | p hoán vị | "tỷ lệ hoán vị cho \|θ*\| ≥ \|θ̂\|" (§4.3) | (1 + #)/(1 + R) | **Bước 2:** `run_v3.py:175` dùng (1 + #)/(1 + R), khớp PAP [F]; C4 p = 0,001998 = 2/1001. Bài nên ghi rõ công thức có +1 |

## 1. Bước 1 — tài liệu vận hành (README.md, DECISIONS.md, README_v3.md, RUN_v3.sh)

### 1.1 Đường dẫn dữ liệu code thật sự đọc (kiểm 26/11 bằng `ls -la`, `readlink`, `shasum`)

Code đóng băng dùng đường dẫn cứng `~/mnt/NCKH - NEU/...` (README.md:36–37); `setup_paths.sh` tạo các symlink sau [F, `setup_paths.sh:8–19` và `ls -la`]:

| Đường dẫn code dùng | Trỏ tới (thực tế trên máy này) |
|---|---|
| `~/mnt/NCKH - NEU/_claude_pap` | repo `/_claude_pap` |
| `~/mnt/NCKH - NEU/{_drive_latest, data_external, _claude_eda, _claude_feasibility}` | OneDrive `NCKH - NEU/_handoff_v3/data_inputs/…` |
| repo `_claude_pap/out/{bank,county}_panel.parquet` | OneDrive `NCKH - NEU/_handoff_v3/data_inputs/_claude_pap/out/…` |
| repo `_claude_pap/rq3_v3/out/` (chứa `panel_v3.parquet`) | OneDrive `NCKH - NEU/_claude_pap/rq3_v3/out/` |
| trong `data_inputs`: `_claude_feasibility/out/{02_bank_exposure_group, 07_ffiec_ag_bank_year, 12_ffiec_ri_rce_bank_year}.parquet`, `_drive_latest/…/PHASE2/phase2_sod_bank_year.parquet` (và vài file PHASE2 khác) | **symlink tiếp** tới thư mục OneDrive chính `NCKH - NEU/_claude_feasibility/out/…`, `NCKH - NEU/_drive_latest/…` [F, Bước 4] |

- Hash dữ liệu đóng băng khớp [F]: `panel_v3.parquet` = a72f9e4f… và `county_year_drought.parquet` = f732b0e8…, đúng như `hashes_frozen_v3.json`. Bản `NCKH - NEU/data_external/usdm/county_year_drought.parquet` cũng có cùng hash.
- **Khác với đề bài giao:**
  - `bank_panel`/`county_panel` mà code đọc là bản trong `_handoff_v3/data_inputs/`, **không phải** `NCKH - NEU/_claude_pap/out/…`.
  - `data_external` cũng là bản trong `data_inputs`.
  - Riêng 4 file `_claude_feasibility`/PHASE2 ở dòng cuối của bảng thì code đọc đúng bản trong thư mục OneDrive chính, qua symlink [F].
- **Sự cố OneDrive:** hai file `NCKH - NEU/_claude_pap/out/{bank,county}_panel.parquet` (bản không dùng), `heat_shocks_bank_stability/.git/HEAD`, và sau đó cả đầu vào `07_ffiec_ag_bank_year.parquet` bị thay nội dung đúng lúc được đọc lần đầu. Chi tiết và ảnh hưởng ở **mục 4.0**.

### 1.2 Thứ tự chạy theo `RUN_v3.sh`

| Bước (dòng) | Lệnh | Đầu vào → đầu ra |
|---|---|---|
| 0 (16–25) | kiểm `~/mnt`, thư viện, `verify_hashes.py`; nếu thiếu thì `data/fetch_usdm.py` + `data/build_drought.py`, `build_v3.py` | → `county_year_drought.parquet`, `panel_v3.parquet` |
| 1 (27–48) | `PAP_FAKE=1 FAKE_SEED=7 R_FAKE=20 FIT_SE=state`: `run_v3.py prep`, worker với `RI_ CHK SE_TH_C1_6`; `SPEC=dr` worker `RI_ CHK`; `collect`; `check` | → `results_fake_s7/`, `results_fake_s7_dr/` (`collect_summary.json`, `check_identity.json`) |
| 1, kiểm (36–47) | đạt nếu `n_ri == n_designs`, max CHK ≤ 1e−8 (bỏ qua key `Dr_rebuild_*`, dòng 42; xem F1-5, không phải lỗ hổng) và đồng nhất thức ≤ 1e−8 | |
| 2 (50–58) | nếu đã có `hashes_frozen_v3.json` thì `freeze_v3.py --verify`; nếu chưa thì phải gõ "DONG BANG" rồi `freeze_v3.py` | → `hashes_frozen_v3.json` |
| 3a (60–63) | chạy thật: `prep`, worker `RI_ CHK SE_`, `collect` | → `results_real/` |
| 3b (65–70) | `SPEC=dr` (R1 hạn hán): `prep`, worker `RI_ CHK`, `collect` | → `results_real_dr/` |
| 4 (72–75) | `freeze_v3.py --verify`, `verify_hashes.py` | |

Hàm `workers` (dòng 12–14) chạy `run_v3.py worker $w $NW 1e9 <tiền tố>` cho NW = 2 tiến trình. `1e9` là ngân sách thời gian (giây) cho mỗi worker (`run_v3.py:140, 146`), tức thực tế không giới hạn [F]. README_v3.md:18–19 dùng 160 giây ở vị trí này, khi chạy thử.

### 1.3 Phát hiện về chốt chặn hash (đọc `verify_hashes.py` hết 18 dòng)

| # | File:dòng | Code làm | Hệ quả |
|---|---|---|---|
| F1-1 | `verify_hashes.py:6` | chỉ glob `_claude_pap/hashes*.json` | **Không kiểm** 23 file đóng băng của nhánh mở rộng: `rq3_b` 3, `rq3_e41` 6, `rq3_p2` 5, `rq3_p3` 6, `rq3_rob` 3 [F]. Chạy 26/11: "Đã kiểm 55 file, sai 0, thiếu 0" |
| F1-2 | `verify_hashes.py:7` | `files = d.get("files", d)` | Mục `data` (hash parquet) **không được** `verify_hashes.py` kiểm [F]. Phần này do `guard_real` và `freeze_v3.py --verify` kiểm (F1-3) |
| F1-3 | `verify_hashes.py` cả file; `RUN_v3.sh:19,74` | không có `sys.exit(≠0)`; RUN gọi kèm `\| tail -1` | Bản thân lệnh này không chặn gì. **Bước 2 đã kiểm:** chốt chặn thật có và đủ. `run_v3.py:13` gọi `guard_real()` (`_v3_spec.py:194–208`), hàm này kiểm hash cả code lẫn dữ liệu và `sys.exit` khi lệch; `freeze_v3.py:23` thoát với mã 1 khi lệch. Câu "code từ chối chạy" ở Phụ lục A đúng với v3 [F] |
| F1-4 | `verify_hashes.py:14` | `ok[k] = ok.get(k) or m` | Một key có hash ở nhiều file thì đạt khi khớp **bất kỳ** bản nào, kể cả bản cũ. Đây là chủ ý, để dùng `hashes_v22_fix1.json` [I] |
| F1-5 | `RUN_v3.sh:42` | bỏ các key CHK có tiền tố `Dr_` | **Sửa lại sau Bước 2:** key `Dr_rebuild_*` (`run_v3.py:136`) là phép dựng lại hạn hán, có giá trị canh −1 khi Dr thiếu. Phép kiểm "nhanh = fit_lp" của SPEC=dr dùng key `TH_*` và **vẫn được kiểm** [F]. Không phải lỗ hổng |

### 1.4 Ghi chú từ tài liệu (kèm kết quả kiểm ở các bước sau)
- **Rò rỉ thời gian của FS10 và z:** README_v3.md:59 ghi tuỳ chọn "bỏ (b, t) có t < năm đầu + 3" là "chưa có". Như vậy đặc tả chính **không** xử lý rò rỉ này; bài kiểm lại bằng FarmShare t−1 (R8). **Đã kiểm:** code đúng như tài liệu tả; FS10 rò rỉ ở 8,7% dòng, z ở 8,73% dòng (F2-5, L3, L4).
- **Thời điểm của trọng số nhiệt:** DECISIONS.md:43 (F-05) ghi "lỗi trọng số t−1/t−2 có thật nhưng ~2% sd" ở `gdd_anom` (v1). **Đã kiểm:** biến `heat` của v3 dùng `deposit_weight_l1` với `sod_year = analysis_year − 1` ở mọi dòng, không có lỗi này (F2-1, L1) [F].
- **Định nghĩa thanh khoản:** DECISIONS.md:77 (F-16) ghi `liquidity_ratio` = (RCON0081 + 0071 + HTM 1754/JJ34 + AFS 1773 + fed funds sold) / tổng tài sản. **Đã kiểm:** `make_codebook.py:32` ghi (0081 + 0071 + B987 + B989 + HTM + 1773)/2170, đồng nhất thức trên Phase 1 sai khác 0; B987 và B989 chính là mục "fed funds sold" (`make_codebook.py:34–35`). Khớp Bảng 3.1 [F].
- **Tài liệu đã cũ:** README.md:3 vẫn ghi "đến hết PAP v2.4", phần cấu trúc không có v3 trở đi. README_v3.md:1–3 ghi trạng thái 12/11 ("PAP v3 chưa đóng băng") và đánh số mục theo file của Thịnh (§3.3, §5.4, §12), không theo PAP_v3 (§4.3, §5.4, §10). Khi trích phải đổi số mục.
- **Lịch sử đã thấy trước v3:** DECISIONS.md:55–58 ghi ΔLIQ +0,178 (v2); 62, 64 ghi Δallowance h1 −0,0137. Khớp PAP §0, là lý do bài ghi "kế hoạch không mù" cho C2 và C4.

## 2. Bước 2 — luồng dữ liệu và code lõi

### 2.1 Sơ đồ luồng (script → đầu vào → đầu ra)

```
[ngoài repo, chỉ đọc; một số file là bản dataless trên OneDrive hoặc thiếu trong data_inputs, xem 4.0]
                       _drive_latest/full_obs/phase1/phase1_community_all_observations_2005_2025-2.parquet  (Call Report Q4, NH cộng đồng)
                       _drive_latest/full_obs_2005_25_tmax30/PHASE2/phase2_footprint_weights_lag1.parquet   (SOD: sod_year = analysis_year − 1)
                       _drive_latest/.../PHASE2/phase2_sod_bank_year.parquet (hạt trụ sở t−1)
                       _claude_eda/out/tab/{heat_county_year, bank_year_heat, bank_year_ppt, state_split}.parquet/.csv  (PRISM, GDD>29)
                       _claude_feasibility/out/{02_bank_exposure_group (farmshare_pre), 07_ffiec_ag_bank_year, 12_ffiec_ri_rce…}.parquet
                       data_external/usdm/raw/*.csv
        │
scripts/10_build_county_panel.py ──► out/county_panel.parquet, county_scales.json (sd_gdd_county = 234,117)  → RQ-0
scripts/11_build_bank_panel.py  ──► out/bank_panel.parquet (heat = gdd/234,794; *_l1; totloans_l1; hq_lat; FarmShare), bank_scales.json
        │
rq3_v2/_v2_build.build()        ──► (trong bộ nhớ) panel v2: FS10, z_size/z_liq/z_lat, dALLOW, dLIQ, cecl_*  (145 cột)
rq3_v3/data/fetch_usdm.py → data/build_drought.py ──► data_external/usdm/county_year_drought.parquet (dr_d2_wk, dr_d3_wk)
rq3_v3/data/make_codebook.py    ──► rq3_v3/data/codebook_v3.csv (mã MDRM, độ phủ)
rq3_v3/build_v3.py              ──► rq3_v3/out/panel_v3.parquet (107.502 dòng, 8.254 NH, t 2006–2024; 145 cột v2 + outcome v3, Dr, cecl_first)
rq3_v3/qa_v3.py                 ──► rq3_v3/qa/*.csv, qa_summary.json (khớp v2; dựng lại heat sai 1,8e−15)
rq3_v3/sesoi_v3.py              ──► rq3_v3/sesoi_v3.json (Δ)          ┐ đóng băng: freeze_v3.py → hashes_frozen_v3.json
rq3_v3/run_v3.py prep|worker|collect|check (SPEC=main, SPEC=dr)     ┘
        ──► results_real[_dr]/{designs.csv, jobs/*.json, v3_lp_long.csv, v3_confirmatory.csv, v3_robust.csv, perm_theta.npz,
                               collect_summary.json, check_identity.json}
        │
nhánh (đọc panel_v3 hoặc kết quả v3; dãy π: R, B cùng seed 20261115 của v3; P2, P3 seed 20261120; E41 seed 20261116; explore_v3 cùng seed v3):
  rq3_p2/run_p2.py (+ 12_ffiec_ri_rce) ──► rq3_p2/results_real/p2_results.csv        [P1 lãi suất, P2 đợt nóng hai năm]
  rq3_p3/run_p3.py (+ rma_coverage_ratio.csv) ──► rq3_p3/results_real/p3_results.csv [bảo hiểm]
  rq3_rob/run_rob.py ──► rob_results.csv, rob_verdicts.md; checks_d.py ──► checks_d.json (Bảng 3.1: D33b)
  rq3_rob/final_numbers.py ──► final_numbers.csv (Bảng 6.1); checks_e.py ──► checks_e.json (so với lợi nhuận)
  rq3_e41/01→02→03→04 ──► rq3_e41/out/{cr_1994_2004, fw_1995_2006, panel_e41}.parquet, W_e41.npz, G_e41.npz
        run_e41.py ──► e41_results.csv;  pooled_e41.py ──► pooled_e41.csv
  rq3_ins/ins_offset[_cum].py (county_panel) ──► ins_offset[_cum].csv (tỷ lệ bù 41%)
  rq3_rep/rep_pyfixest.py ──► rep_pyfixest.csv;  rq3_b/run_b.py ──► b_results.csv, b3_trend.json;  checks_a3.py ──► a3_autocorr.json
  rq3_figs/make_report_figures.py ──► rq3_figs/out/hinh_*.png, figures_numbers.csv
  rq3_v3/explore_v3.py + wy_e3.py ──► rq3_v3/results_explore/{explore_results, e3_wy}.csv   [E1–E4, Bảng B1; làm sau]
  scripts/20_family_A_B_E.py, 30_robustness.py (v1) ──► out/results/{familyABE, robustness}.csv   [RQ-0]
```

### 2.2 Từng file lõi: mục đích, hàm chính, đọc/ghi

| File (dòng) | Mục đích | Hàm/khối chính | Đọc → ghi |
|---|---|---|---|
| `scripts/_pap_common.py` (125) | đường dẫn, khử FE, Conley | `absorb` (lsmr, 2 FE), `conley_vcov` (hạt nhân đều theo khoảng cách, Bartlett theo năm) | — |
| `scripts/_pap_est.py` (240) | ước lượng v1 dùng chung | `fit_lp` (FE khử, SE Conley hoặc cụm có hiệu chỉnh CR1), `bank_frame`, `_permute_within_year` (dữ liệu giả) | `out/bank_panel.parquet`, `out/county_panel.parquet` |
| `scripts/11_build_bank_panel.py` (175) | panel ngân hàng v1 | `at(col,k)` theo đúng năm t+k; `heat = gdd/sd` (sd tính trên 2006–2023, dòng 156) | phase1, SOD, EDA → `bank_panel.parquet`, `bank_scales.json` |
| `scripts/10_build_county_panel.py` (97) | panel hạt cho RQ-0 | BEA CAINC45 dòng 10/60/130/290, (D)/(NA) thành NaN (dòng 23–24); baseline 2001–05 phải đủ 5 năm (34–35); `y_lncrop = log(crop > 0)` (69), **không** đòi baseline; `heat = gdd_ex29/sd` (sd trên mọi hạt–năm 2006–2022, dòng 81) | BEA, EDA, RMA → `county_panel.parquet`, `county_scales.json` |
| `rq3_v2/_v2_build.py` (61) | panel v2 | FS10 = 10·farmshare_pre; z = TB 3 dòng đầu của biến `_l1` (dòng 36–38), chuẩn hoá trên tập NH duy nhất (dòng 44–47) | `bank_panel`, phase1, `bank_coverage_pre` |
| `rq3_v2/_v2_spec.py` (70) | đặc tả V2 | `LIN = [FS10, z_size, z_liq, z_lat]`; `year_ints` (năm × base, năm gốc = năm nhỏ nhất của mẫu); `winsor` (clip theo quantile trong mẫu) | — |
| `rq3_v2/_v2_ri.py` (62) | hoán vị | `build_W` (ma trận thưa NH-năm × hạt, trọng số `deposit_weight_l1`), `perm_heat` (W·G[:,π(t)]/sd), `draw_pi` (hoán vị không điểm cố định, lấy mẫu loại bỏ) | heat_county_year, footprint_weights |
| `rq3_v3/build_v3.py` (124) | panel v3 | `lookup`, `add_outcomes` (C1–C5 + phụ + placebo + EXIT), `add_drought`, `cecl_first` | → `panel_v3.parquet` |
| `rq3_v3/_v3_spec.py` (208) | đặc tả v3 | `CONFIG`, `_T` (trọng số θ), `t_last`, `sample`, `common_rows`, `make_frame`, `regressors`, `fit`, `V3Design`, `guard_real` | `panel_v3`, `sesoi_v3.json` |
| `rq3_v3/run_v3.py` (264) | chạy LP, RI, WY, TOST | `designs`, `jobs`, `run_ri`, `run_se`, `run_chk`, `stat_row`, `kappa_of`, `mde_ri`, `cmd_collect`, `cmd_check` | → `results_real*/…` |
| `rq3_v3/sesoi_v3.py` (43) | Δ | `wmean` (TB sau winsor 1%) ở nhóm FS (15%, 35%]; SD trong mẫu ước lượng | → `sesoi_v3.json` |
| `rq3_v3/qa_v3.py` (108) | nghiệm thu panel | so 145 cột v2; dựng lại heat; đồng nhất thức với v1/v2; độ phủ; attrition; tương quan nhiệt–hạn hán | → `qa/` |
| `freeze_v3.py` (29) | băm | `FILES` (10 file), `DATA` (2 parquet); `--verify` thoát với mã 1 khi lệch | → `hashes_frozen_v3.json` |
| `rq3_v3/data/*.py` (26 + 33 + 63) | hạn hán, codebook | `build_drought`: tổng tuần D2+ × tỷ lệ diện tích, MapDate tháng 4–9; `make_codebook`: tên mục lấy từ MDRM | → `county_year_drought.parquet`, `codebook_v3.csv` |

### 2.3 Giải thích từng dòng ở các đoạn lõi

**(a) Outcome và mẫu số cố định t−1** — `build_v3.py:44–84`
- `:47–49` `at(col,k)` tra giá trị theo khoá (idrssd, t+k). Năm bị thiếu sẽ ra NaN, không lấy "dòng kế tiếp".
- `:52–53` mẫu số: `Lt = totloans_l1` (`11_build_bank_panel.py:49`: dư nợ năm t−1) và `Lag = ag_loans(t−1)`; giá trị ≤ 0 thành NaN.
- `:58` `alive` nhân dồn chỉ báo "có tổng dư nợ năm t+h"; thiếu một năm thì từ đó trở đi đều NaN.
- `:61` cộng dòng NCO từ t đến t+h; NaN ở bất kỳ năm nào cũng lan ra tổng (không điền 0).
- `:62` C1 `NCOc_h` = 100·Σ(CO − REC)/L_{t−1}. `:65` C2 `ALLOW_h` = 100·(A_{t+h} − A_{t−1})/L_{t−1}, A = `allowance_legacy_kusd` (RCON3123). `:67` C3 `PDNAflt_h` = Δ(30–89 ngày + ngừng dồn tích) của nợ đất NN / L_{t−1}. `:69` C4 `LIQ_h` = Δ tỷ lệ thanh khoản ×100, không có mẫu số dư nợ. `:71` C5 `AGLt_h` = Δ(đất NN + vay SX NN)/L_{t−1}.
- Mẫu số giữ ở t−1 cho mọi h, đúng PAP §3.1. Biến giải thích không dùng thông tin sau t.
- `:73–79` placebo: dùng y ở t−m..t−1 (toàn quá khứ). `:80–81` `EXIT_h` = 1 − alive_h, chỉ tính khi alive_h0 = 1.
- `:111–113` `cecl_first` = năm nhỏ nhất ngân hàng báo `allowance_cecl_kusd` (RCONJJ30, kể cả bằng 0). Dữ liệu [F, đếm 26/11]: chỉ có các năm 2019–2024 (7, 41, 21, 61, 2.397, 71 NH), 5.656 NH không có.

**(b) Cắt phân vị 1%/99% và mẫu chung của C2/C3** — `_v3_spec.py:93–118`, `run_v3.py:41–48`
- `:96` `sample` → `bank_frame` (`_pap_est.py:213–223`): lọc t ∈ [2007, t_last(C,h)], bỏ NaN ở y, heat, mưa, ba control t−1, FS10, z (và Dr nếu SPEC=dr). `t_last` (`:63–64`) = min(2024, 2025 − h), riêng C2 là min(2024, 2022 − h), cho C1 2007–2019, C2 2007–2016, C5 2007–2023, đúng Bảng 4.1.
- `:97` C2 bỏ (b,t) có `cecl_first ∈ [t, t+h]`; NaN không thoả `between` nên được giữ.
- `:105–111` `common_rows` lấy giao chỉ số của S_{k,h} trên mọi h của θ (C2: h = 0, 1, 3–6; C3: h = 0, 1).
- `run_v3.py:44–47` mỗi θ tính mẫu chung một lần (bộ nhớ đệm `_ROWS`), rồi truyền `rows` vào `make_frame`.
- `:114–118` `make_frame`: lọc mẫu (kể cả giao mẫu chung) **trước**, rồi mới `winsor(s,[y],0.01)` (`_v2_spec.py:28–31`: quantile 1% và 99% của chính mẫu đó, clip). Vậy việc cắt làm trong mẫu ước lượng, riêng từng h, đúng PAP §3.3. Chỉ y bị cắt; X giữ nguyên.

**(c) Ước lượng LP** — `_v3_spec.py:125–139`, `V3Design :142–191`
- `regressors`: cột theo thứ tự [H×FS10, H×z_size, H×z_liq, H×z_lat, H, ppt_season_z, ppt_z2, 3 control t−1, (Dr…), năm×{FS10, z}], trong đó năm gốc là năm đầu của mẫu (`_v2_spec.py:53`). Khớp phương trình (4.1). β₂ ở cột 0, β₁ ở cột 4.
- `fit`: `fit_lp` khử FE ngân hàng và division×năm bằng lsmr, SE Conley với `lag = h + 2` hoặc cụm theo bang (chỉ để mô tả).
- `V3Design` (bộ ước lượng nhanh, chính xác theo FWL):
  - `:151–152, 167–170` trừ trung bình theo ngân hàng.
  - `:155–156` F = within([dummy division×năm, mưa, control, năm×gradient]).
  - `:158–162` SVD của F, giữ các vectơ có trị suy biến > 1e−11·sv₀ để làm cơ sở Q.
  - `:163` ỹ = (I − QQ′)·within(y).
  - `:175–181` với mỗi vectơ nhiệt, dựng các cột nhiệt, rồi within và chiếu bỏ Q.
  - `:184` lstsq để lấy β.
  - Đây đúng là OLS có hai FE: FE ngân hàng khử bằng trừ trung bình, FE division×năm và control khử bằng phép chiếu.
- `run_chk` (`run_v3.py:122–137`) so V3Design với `fit_lp` trên nhiệt hoán vị π0 (seed 999) cho TH_C1_6, TH_C2_6, TH_C5_2.
- `collect` (`:233`) so β₂ nhanh với `fit_lp` trên nhiệt thật cho mọi thiết kế có SE. Bài báo sai lệch 3e−13; `results_real/collect_summary.json` ghi 3,09e−13 [F, Bước 3].

**(d) Hoán vị năm thời tiết** — `run_v3.py:91–111`, `_v2_ri.py:7–33`
- `build_W`: W[row, hạt] = `deposit_weight_l1` của năm phân tích t. [F, 26/11] `analysis_year − sod_year = 1` ở cả 561.828 dòng và tổng trọng số = 1, nên **trọng số là SOD t−1, không rò rỉ thời gian**.
- `G` = GDD>29 theo hạt × năm 1981–2025. [F] Không ô nào thiếu ở 3.096 hạt có trọng số, năm 2006–2024.
- `all_pis`: khối c = 0, 1, …, mỗi khối dùng `default_rng([20261115, c])` và rút 10 hoán vị qua `draw_pi`. `draw_pi` hoán vị 19 năm 2006–2024 và lặp lại cho đến khi không năm nào giữ chỗ cũ. Lấy R = 1000 hoán vị đầu. Dãy π chỉ phụ thuộc seed, nên mọi thiết kế, mọi worker và mọi nhánh dùng chung, đúng PAP §5.1.
- `perm_heat`: H*_{b,t} = W[b,t]·G[:, π(t)]/sd. Trọng số năm t thật giữ nguyên; chỉ năm thời tiết bị đổi.
- `run_ri:105` β quan sát lấy từ cột `heat` của panel, β hoán vị lấy từ W·G; qa xác nhận hai cách cho cùng kết quả, sai 1,8e−15.
- `:109` chỉ lưu β₂ và β₁ của mỗi hoán vị, kèm RSS_x dùng cho κ.

**(e) p hoán vị, TOST, κ** — `run_v3.py:167–176, 198–209`
- `stat_row`:
  - sd_perm = sd của θ* (ddof = 1); `k = max(1, κ)`; sd_adj = sd_perm·k.
  - p_RI = (1 + #{|θ*| ≥ |θ̂|})/(1 + R), đúng PAP §5.2.
  - CI90 = θ̂ ± 1,6449·sd_adj; CI phân vị = [θ̂ − k·q95, θ̂ − k·q05]; MDE80 = 2,8016·sd_adj.
- `kappa_of`: κ = √(median RSS*_x / RSS_x). RSS_x = 1/[(X̃′X̃)⁻¹]₀₀ (`_v3_spec.py:186–191`), tức biến thiên của cột H×FS10 còn lại sau khi khử các cột nhiệt khác, FE và control. Khớp PAP §6.3.
- `:201` θ = Σ w_h·β₂^h; phân phối θ* cộng theo từng hoán vị với cùng trọng số. Có hợp lệ vì cùng dãy π.
- `:202` θ ghép nhiều h lấy κ của h đầu tiên. Cách này đúng vì mẫu chung cho mọi h cùng một ma trận X (winsor chỉ đổi y) [I, theo logic code].
- `:206–208` TOST đạt khi lo > −Δ **và** hi < Δ (bất đẳng thức chặt). Bản theo phân vị cũng được tính.

**(f) Westfall–Young step-down** — `run_v3.py:220–226`
- t_obs = |θ̂|/sd_perm; T*[r, j] = |θ*_{r,j}|/sd_perm_j (chuẩn hoá bằng sd hoán vị của từng θ, không studentize trong từng hoán vị).
- Sắp θ theo t_obs giảm dần. Với thống kê thứ k: p = (1 + #{max_{j ∈ còn lại} T*_j ≥ t_obs})/(1 + R). Sau đó lấy max lũy tiến để p hiệu chỉnh không giảm.
- Khớp PAP §5.3.

**(g) Phân loại** — `run_v3.py:228`: "+" hoặc "−" nếu p_WY < 0,05 (theo dấu θ̂); nếu không thì "0" khi TOST với Δ chính đạt, còn lại "?". Khớp PAP §6.4.

**(h) Đồng nhất thức** — `run_v3.py:242–254`: trên mẫu chung h = 0..6 của C1 (không winsor), β của biến cộng dồn ở h phải bằng tổng β của các dòng ở 0..h. Ước lượng tuyến tính nên đây chỉ là phép kiểm code.

### 2.4 Phát hiện ở Bước 2

| # | File:dòng | Tài liệu nói | Code làm | Đánh giá |
|---|---|---|---|---|
| F2-1 | `_v2_ri.py:11–16`; dữ liệu footprint | trọng số tiền gửi t−1 | `sod_year = analysis_year − 1` ở mọi dòng [F] | Không rò rỉ thời gian ở nhiệt |
| F2-2 | `_v3_spec.py:194–208`, `run_v3.py:13` | "code từ chối chạy nếu hash không khớp" | đúng với v3: kiểm cả code lẫn dữ liệu [F] | Chốt chặn có hiệu lực |
| F2-3 | `freeze_v3.py:8–10`, `guard_real` | — | các module được import (`_pap_est`, `_pap_common`, `_v2_spec`, `_v2_build`, `_v2_ri`, `11_build_bank_panel`) **không** nằm trong `hashes_frozen_v3.json`. Chúng có hash ở bản v1/v2/v21 nhưng chỉ `verify_hashes.py` kiểm, và lệnh này không chặn [F] | Lỗ hổng nhỏ. Ngày 26/11 mọi file vẫn khớp (55/0) |
| F2-4 | `_v2_build.py:39`; `11_build_bank_panel.py:96–100` | bài §4.1: z gồm "vĩ độ trụ sở (chuẩn hoá cấp ngân hàng)"; PAP viết z_b | `z_lat` lấy từ `hq_lat` của hạt trụ sở **t−1 theo từng năm**. [F] 654 ngân hàng có z_lat thay đổi theo năm; FS10, z_size, z_liq không đổi | Mô tả trong bài lệch với code. Không rò rỉ (t−1). Ảnh hưởng nhiều khả năng nhỏ [I] |
| F2-5 | `_v2_build.py:36–38` | FS10 là TB 3 quan sát đầu (bài §3.1 có cảnh báo) | z_size, z_liq cũng là TB của biến `_l1` ở **3 dòng đầu** trong panel. NH vào mẫu năm t0 dùng giá trị t0−1..t0+1, nên rò rỉ giống FarmShare ở t0, t0+1. `farmshare_pre` dựng ngoài repo (`_claude_feasibility/out/02_bank_exposure_group.parquet`), code không có ở đây [?] | Rò rỉ thời gian nhẹ. PAP dòng 318 có nêu cho cả FS10 và z, nhưng bài §3.1 chỉ nêu cho FarmShare. Bước 4: z có 8,73% dòng bị ảnh hưởng, cùng cỡ với 8,7% của FS [F] |
| F2-6 | `scripts/10_build_county_panel.py:81` | bài §3.2: SD nhiệt hạt–năm 2006–2022 = **232,7** ngày–độ; RQ-0 chuẩn hoá theo số này | `sd_gdd_county` = **234,117** (`county_scales.json`); `heat × 234,117 = gdd` khớp đến 1e−13 trên mẫu RQ-0 [F]. Số 232,7 chỉ có ở chỗ gõ tay: `rq3_figs/make_report_figures.py:238` (nhãn trục) và `rq3_ins/RESULTS_INS.md:7` | **Bài khác code**. Lệch 0,6%, không đổi kết luận, nhưng cần sửa số trong bài, nhãn hình và RESULTS_INS. Câu "gần như cùng một lượng nhiệt" (234,8 so với 234,1) vẫn đúng |
| F2-7 | `run_v3.py:174,176` | PAP §6.3: CI phân vị = [θ̂ − κ·q95, θ̂ − κ·q05] | code dùng k = **max(1, κ)** thay cho κ | Với κ < 1, code rộng hơn (bảo thủ hơn) so với PAP viết. Cận dưới −0,0129 của C2 ở bài khớp công thức của code [I] |
| F2-8 | `build_v3.py:97`, `run_v3.py:65` | "không điền 0" (DECISIONS:4) | hạn hán của hạt thiếu USDM được điền 0 | [F] `Dr_wcov` nhỏ nhất = 1,0 trong mẫu QA (`qa/heat_drought_corr.csv`), nên không có ô nào bị điền thật. Không ảnh hưởng |
| F2-9 | các nhánh `rq3_rob`, `rq3_e41`, `rq3_b` (`freeze_*.py`) | Phụ lục A: "code từ chối chạy dữ liệu thật nếu hash không khớp" | ba nhánh này chỉ băm code và quy tắc, **không băm dữ liệu** (`panel_e41.parquet` dựng ra không có hash). Guard viết bằng `assert` (bị tắt với `python -O`). `run_rob` import `run_p2`, `run_p3`, `_v3_spec` mà không kiểm hash của chúng; riêng `run_b` có gọi `V.guard_real()` [F] | Phụ lục A đúng về code, chưa đúng hết về dữ liệu của các nhánh |
| F2-10 | — | — | các script tạo số trong bài nhưng **không đóng băng**: `checks_d.py` (Bảng 3.1), `final_numbers.py` (Bảng 6.1), `checks_e.py`, `pooled_e41.py`, `rq3_ins/*`, `rq3_rep/*`, `rq3_figs/*`, `checks_a3.py` [F] | Đúng như bài ghi "làm sau" hoặc "mô tả" (Phụ lục A). Nhãn từng số nằm ở cột "Loại" của bảng 3.1 |

**Bước 2, các điểm đã kiểm và khớp PAP/bài** (không cần ghi thêm): công thức θ của C1–C5 (`_v3_spec.py:35–41`); năm mẫu (`t_last`); seed và khối hoán vị; hoán vị không điểm cố định; p_RI; WY; TOST; κ; quy tắc phân loại; Conley lag = h + 2; Δ trong `sesoi_v3.json` (0,012866 / 0,011996 / 0,007197 / 0,213356 / 0,307570); RQ-0 β = −0,1246 → exp − 1 = −11,7%, n = 51.139, 3.009 hạt (`out/results/familyABE.csv:2`); σ ngân hàng 234,79.

## 3. Bước 3 — số trong bài → file kết quả → script

Cách kiểm (26/11): đọc file kết quả có sẵn bằng pandas/json, so với số in trong bản thảo v4. Không chạy lại hồi quy hay hoán vị nào. ✓ = khớp mọi số đã so (sau khi làm tròn như bài); ✗ = có số lệch (xem 3.2). Đường dẫn tính từ `_claude_pap/`.

### 3.1 Bảng ánh xạ

| Số trong bài | File kết quả | Script tạo ra | Loại | Kiểm |
|---|---|---|---|---|
| **RQ-0** (§5.1): β −0,125, se 0,020, CI95 [−0,164; −0,086], −11,7%, n 51.139, hai nửa −0,093/−0,132 | `out/results/familyABE.csv` dòng 2–4 | `scripts/20_family_A_B_E.py` (họ A) trên `out/county_panel.parquet` (`scripts/10_build_county_panel.py`) | kế hoạch v1 | ✓ (exp(−0,1246) − 1 = −0,1171) |
| RQ-0 "24 trên 26 đặc tả độ vững có CI95 không chứa 0" | `out/results/robustness.csv` (family ROB, outcome A, 26 dòng) | `scripts/30_robustness.py` [?, chưa đọc] | kế hoạch v1 | ✓ số đếm; xem F3-7 |
| First stage cấp ngân hàng (§5.1, Bảng 5.4): −0,094 [−0,139; −0,048], n 89.954 | `rq3_rob/results_real/rob_results.csv` (rule R1) | `rq3_rob/run_rob.py` (R1: `CROPb` = TB có trọng số W của `y_lncrop` theo hạt, độ phủ ≥ 0,5) | quy tắc trước khi chạy | ✓ (κ = 1,14 > 1, CI dùng sd × 1,14) |
| **Bảng 3.1** (n, số NH, TB, SD của từng outcome; mức nền LIQ 32,2%) | `rq3_rob/results_real/checks_d.json` → `D33b_table1_from_estimation_samples` | `rq3_rob/checks_d.py:21–27` (`make_frame` + `common_rows`, tức đúng mẫu ước lượng sau winsor) | mô tả, không đóng băng | ✓ (cả h = 4, 5 ghi ở chú thích) |
| SD nhiệt sau FE 0,21 (§3.2, Bảng 6.1) | `checks_d.json` → D39 (0,2105); `rq3_b/results_real/a3_autocorr.json` (0,209–0,210) | `checks_d.py:44–48`; `rq3_b/checks_a3.py` | mô tả | ✓ |
| Tự tương quan 0,07–0,08 (§4.1) | `rq3_b/results_real/a3_autocorr.json` | `rq3_b/checks_a3.py` | mô tả | ✓ |
| 8,7% (§3.1) | `checks_d.json` → D35 | `checks_d.py:39–42` | mô tả | ✓ |
| Δ (Bảng 4.2) | `rq3_v3/sesoi_v3.json` | `rq3_v3/sesoi_v3.py` | đóng băng v3 | ✓ |
| **Bảng 5.1** (θ̂, sd, p, p_WY, CI90, Δ, TOST, phân loại, n, số năm); C2 −0,0119948 so với 0,0119958; CI phân vị −0,0129; MDE80 C1 0,058 | `rq3_v3/results_real/v3_confirmatory.csv` | `rq3_v3/run_v3.py collect` (`stat_row`, WY dòng 220–228) | đóng băng v3 | ✓ |
| κ 0,88–0,97; nhanh − fit_lp 3e−13 | `v3_confirmatory.csv` (cột kappa); `rq3_v3/results_real/collect_summary.json` (3,09e−13) | `run_v3.py` | đóng băng v3 | ✓ |
| Hình 5.2: tỷ lệ hoán vị nằm trong ±Δ (49%, 96%, 99%) | `rq3_v3/results_real/perm_theta.npz` | `rq3_figs/make_report_figures.py` | hình | chưa kiểm [?] |
| **Bảng C1** / Hình 5.3 (β₂ và p theo h, 5 biến) | `rq3_v3/results_real/v3_lp_long.csv` (`LP_*`) | `run_v3.py` | mô tả (đóng băng) | ✓ cả 35 ô |
| §5.2–5.3: C1 sớm +0,0056 (p 0,52), muộn −0,0033 (0,87); C2 sớm −0,0130 (0,03), muộn −0,0153 (0,10) | `rq3_v3/results_real/v3_robust.csv` (`C1_early/late`, `C2_early/late`) | `run_v3.py` | mô tả (đóng băng) | ✓ |
| Định nghĩa khác (Bảng 5.4, D.1): C1_fl +0,011 (0,53), C3_ag −0,020 (0,35), C3_fl −0,082 (0,009) | `v3_robust.csv` | `run_v3.py` (R3, R4 của PAP v3) | chốt trước | ✓ |
| Độ ổn định C4 (Bảng 5.4, §5.6): theo vùng 0,59–1,16, tối thiểu 0,103 (p 0,11) | `v3_robust.csv` (`C4_dd*`) | `run_v3.py` | chốt trước | ✓ |
| Độ ổn định C4 **theo năm: "0,82–1,16"** | `v3_robust.csv` (`C4_dy*`): **0,82–1,07** | `run_v3.py` | chốt trước | **✗ F3-1** |
| Placebo (§5.7): C3 −0,0061, p 0,014 (m = 2), 0,028 (m = 3); các C khác p ≥ 0,07; hao hụt h6 +0,0021 (p 0,38) | `v3_lp_long.csv` (`PL_*`, `EX_*`) | `run_v3.py` | chốt trước | ✓ |
| Chẩn đoán placebo C3 (p 0,011; p 0,13/0,48; C3 +0,0020 [−0,0025; 0,0064]); mẫu cân bằng (3.273 NH; C4 0,157, p 0,004, …) | `rq3_v3/results_explore/explore_results.csv` (E1, E2); văn bản ở `POST_FREEZE_ADDENDUM_v3.md` | `rq3_v3/explore_v3.py` [chỉ đọc docstring] | làm sau (addendum viết trước khi chạy) | ✓ |
| CECL bỏ hẳn (Bảng D2): C2 −0,0021 [−0,0114; 0,0072] | `explore_results.csv` (E4_C2) | `explore_v3.py` | làm sau | ✓ |
| **Bảng B1** (8 khoản mục: β₂, CI90, p, p_WY) | `rq3_v3/results_explore/e3_wy.csv` (p_WY); `explore_results.csv` (E3_*, CI90) | `explore_v3.py` (E3) + `rq3_v3/wy_e3.py` (WY trên ma trận hoán vị đã lưu) | làm sau | ✓ |
| Hạn hán R1 (Bảng 5.4): C4 0,153 (p 0,005), C5 −0,355 (p 0,028); C2 không còn tương đương | `rq3_v3/results_real_dr/v3_confirmatory.csv` | `run_v3.py` với `SPEC=dr` | chốt trước | ✓ (Bước 4: C4 0,1526, p_RI 0,005; C5 −0,3546, p_RI 0,028; C2 tost = False) |
| **Bảng 5.2** + §5.2, §5.4 (P1, P2, placebo, hao hụt, `P1_perf`, `P1_h0`, `Q1`, `P2_one`, tiền gửi giao dịch/phi giao dịch) | `rq3_p2/results_real/p2_results.csv` | `rq3_p2/run_p2.py collect` | PAP_P2 | ✓ (13 dòng) |
| Lãi suất FS25 3,5 bp, cận trên 10,5 bp | `p2_results.csv` × 2,5 → `rq3_rob/results_real/final_numbers.csv` | `rq3_rob/final_numbers.py` | quy đổi | ✓ |
| **Bảng 5.3** (I1–I3; trung vị mức bảo hiểm 0,562) | `rq3_p3/results_real/p3_results.csv` | `rq3_p3/run_p3.py collect` | PAP_P3 | ✓ |
| **Bảng 5.4** / **D2** các dòng R2–R12 (biên tương đương nhỏ nhất, FarmShare 2005–06 và t−1, bỏ vùng/năm, R5, R6, R7, R9, R10, R11b, R12) | `rq3_rob/results_real/rob_results.csv`, `rob_verdicts.md` | `rq3_rob/run_rob.py collect` | quy tắc trước khi chạy | ✓; cách ghi R4 xem F3-2 |
| Tái lập θ chính "dưới 1e−16" (D.1) | `rob_verdicts.md` dòng 3 (8,33e−17) | `run_rob.py` (M_C*) | kiểm | ✓ |
| Mẫu ngoài E41 (§5.6): 91.253 NH–năm / 10.441 NH; C4 0,013 [−0,103; 0,129], p 0,83, z −2,17; C3 chỉ có 2002–2006 | `rq3_e41/results_real/e41_results.csv`, `e41_verdicts.md`, `panel_e41_flow.csv` | `rq3_e41/run_e41.py` (lớp G và hàm wy dùng lại từ `run_rob`); dữ liệu từ `01→04_*.py` | PAP_E41 | ✓ |
| Gộp hai mẫu (§6.1): C1 −0,014 [−0,040; 0,011], cận trên 0,028; C2 −0,0036 [−0,0115; 0,0042]; C3 +0,0009 | `rq3_e41/results_real/pooled_e41.csv` | `rq3_e41/pooled_e41.py` | làm sau (addendum) | ✓; xem F3-6 |
| **Bảng 6.1** (cận trên FS25; so với mức nền; % vốn cấp 1; cột cú sốc 0,21 SD) | `rq3_rob/results_real/final_numbers.csv` | `rq3_rob/final_numbers.py` (đọc `v3_confirmatory`, `p2_results`, `checks_d.json`/E46, `sesoi_v3.json`) | quy đổi, không đóng băng | ✓ (15 ô) |
| Tỷ lệ dư nợ/vốn cấp 1 6,19; 0,29% vốn cấp 1 | `checks_d.json` → E46; `final_numbers_note.json` | `checks_d.py:50–58`; `final_numbers.py:13` | mô tả | ✓; xem F3-4 |
| 0,19% sổ NN; 0,02 điểm %/1% doanh thu (§6.1) | `final_numbers_note.json` | `final_numbers.py:28–31` | làm sau | ✓ (dùng hằng 9,0% gõ tay, F3-5) |
| Cận trên ≈ 3% lợi nhuận, 2% gộp; lợi nhuận 9,4% vốn cấp 1 (6,1%; 13,1%); 0,18% vốn cấp 1 gộp | `rq3_rob/results_real/checks_e.json` (E47) | `rq3_rob/checks_e.py` | làm sau | ✓ |
| **Tỷ lệ bù bảo hiểm** 41% [27%; 56%]; 47%; 48%; trợ cấp −1% | `rq3_ins/results_real/ins_offset_cum.csv` (`trong_so_doanh_thu_goc` / `khong_trong_so`) | `rq3_ins/ins_offset_cum.py` (dùng `joint`, `ratio` của `ins_offset.py`) | làm sau | ✓ |
| **Bảng D1** (năm t, t+1, cộng dồn, CI, tỷ lệ bù cân/không cân; 40.914 hạt–năm, 2.827 hạt); năm t riêng 1,04 [0,48; 1,61], n 44.416; E1 cũ 0,217 | `ins_offset_cum.csv`; `rq3_ins/results_real/ins_offset.csv` (`cung_mau`) | `ins_offset_cum.py`; `ins_offset.py` | làm sau | ✓ |
| D1: "tự tương quan nhiệt cấp hạt t–t+1 sau FE = 0,03" | không thấy trong file kết quả nào | `ins_offset_cum.py` (docstring nói có tính) | làm sau | chưa kiểm được [?] (F3-8) |
| **Bảng D3** (B2, B4, B1; κ 0,80–0,98) và B3 (§5.6, D.2) | `rq3_b/results_real/b_results.csv`, `b3_trend.json` | `rq3_b/run_b.py est/collect`, `run_b.py b3` | quy tắc trước khi chạy | ✓ (B3: độ dốc −0,0013, p 0,89, Spearman 0,04, AR1 0,38) |
| Tái lập pyfixest 2×10⁻¹² (Phụ lục A, D2) | `rq3_rep/results_real/rep_pyfixest.csv` (16 dòng = 5 θ + 11 thành phần; max\|rel_diff\| = 1,80e−12; n khớp 11/11) | `rq3_rep/rep_pyfixest.py` | làm sau | ✓ |
| Bảng 6.2, 8.1 | tổng hợp từ các dòng trên | — | — | không có file riêng |

### 3.2 Số lệch hoặc cần chú ý

| # | Chỗ trong bài | Bài nói | File/code cho | Đánh giá |
|---|---|---|---|---|
| **F3-1** | Bảng 5.4 dòng 2; §5.6 "Độ ổn định của C4" | khi bỏ từng năm, θ bằng "0,82–1,16 lần" θ gốc | `rq3_v3/results_real/v3_robust.csv`: min 0,821 (bỏ 2011), **max 1,068** (bỏ 2007) [F]. Số 1,16 là cận trên của khoảng theo **vùng** (bỏ West North Central). Lỗi đã có từ `RESULTS_RQ3_v3.md:39` và được chép sang bài | **Lệch số, cần sửa thành 0,82–1,07**. Không đổi kết luận (tiêu chí R2 vẫn đạt) |
| F3-2 | §D.1 "Bỏ từng vùng và từng năm" | "C1 … lệch lớn nhất −0,022 …; C2 và C5 … khi bỏ West North Central (C2 −0,010; C5 +0,018)" | `rob_results.csv`: −0,0215 là **độ lệch** của C1; còn −0,0102 và +0,0179 là **giá trị θ** sau khi bỏ vùng (độ lệch tương ứng −0,0079 và +0,1619) [F] | Số đúng nhưng hai loại đại lượng đặt cạnh nhau, dễ đọc nhầm |
| F2-6 (nhắc lại) | §3.2 | SD nhiệt hạt 232,7 | code 234,117 | Bài khác code (xem 2.4) |
| F3-3 | §4.3, §4.5 | "cùng một dãy hoán vị cho mọi biến kết quả và mọi h"; phân tích cơ chế "cùng cách suy luận hoán vị" | P2 và P3 dùng seed **20261120** (`run_p2.py:18`), đúng như `PAP_P2.md:48` khai; C1–C5, R và B dùng 20261115; E41 dùng 20261116 [F] | Code đúng kế hoạch. Bài không nói P1/P2/P3 dùng dãy π khác; nên thêm một câu |
| F3-4 | chú thích Bảng 6.1 | "tỷ lệ dư nợ/vốn cấp 1 trung vị 6,19" | `final_numbers.py:13` = median(dư nợ/tài sản) ÷ median(vốn cấp 1/tài sản), tức **tỷ số của hai trung vị**, không phải trung vị của tỷ số [F] | Cách gọi chưa chính xác; số 6,19 đúng với công thức code |
| F3-5 | — | — | hằng số gõ tay trong script không đóng băng: `final_numbers.py:14` `SD_RESID = 0.21`, `:30` 11,7 và 9,0; `checks_d.py:58` `bound_pp_loans = 0.047` [F] | Hôm nay khớp nguồn. Nếu kết quả gốc đổi, các số này không tự cập nhật |
| F3-6 | §6.1 "Gộp hai mẫu" | "Hai mẫu không chung năm sốc, nên có thể gộp … theo nghịch đảo phương sai" | `pooled_e41.py:13–14` coi hai ước lượng độc lập. Cửa sổ outcome của E41 (t ≤ 2006, h ≤ 6, tức đến 2012) **trùng năm** với cửa sổ của mẫu chính, và nhiều ngân hàng có mặt ở cả hai mẫu [I] | Giả định độc lập chỉ gần đúng (tự tương quan của nhiệt nhỏ, 0,07). Nên ghi là xấp xỉ |
| F3-7 | §5.1 | "24 trên 26 đặc tả độ vững đã định trước có khoảng tin cậy 95% không chứa 0" | Hai đặc tả có CI chứa 0 là `placebo_lead1` và `rain_dry_interaction:heat_x_dry` (hệ số tương tác), vốn không kỳ vọng khác 0 [F] | Đúng về số đếm, nhưng 26 gồm cả placebo và hệ số tương tác; nên nói rõ 24/24 đặc tả của hệ số chính |
| F3-8 | Bảng D1, đoạn sau | tương quan t–t+1 của nhiệt hạt sau FE = 0,03 | không có trong `ins_offset*.csv` | Chưa kiểm được [?] |
| F3-9 | Bảng 5.1 | "κ của cả năm thống kê đều nhỏ hơn 1" | đúng cho C1–C5. Nhưng R1 có κ = 1,14 và E41-C3 có κ = 1,18; code nhân sd với κ ở các dòng này [F] | Không sai; ghi lại để biết khoảng tin cậy của R1 và E41-C3 đã được nới |
| F3-10 | Bảng D2 (R7), Bảng 5.4 (R8) | — | R7 chia nóng/lạnh theo nhiệt TB 2006–2024 của chính ngân hàng (`run_rob.py`, `panel`), tức dùng cả nhiệt các năm sau t. R8 đổi FS10 thành FS10_l1 (thay đổi theo năm) nhưng không thêm hiệu ứng chính của FS10_l1; chỉ có năm × FS10_l1 [F code; I hệ quả] | Rò rỉ thời gian nhẹ trong cách chia nhóm (R7). Đặc tả R8 thiếu hiệu ứng mức. Cả hai đều là kiểm tra phụ, không đổi phân loại |

### 3.3 Ghi chú về code các nhánh (đọc phần tạo số)
- `run_p2.py:38–97` (`panel`):
  - YLD = 100·lãi và phí YTD (RIAD4024) / TB dư nợ vay SX của 4 quý, cần cả 4 quý > 0 (dòng 47–49).
  - Điều kiện đủ báo cáo (dòng 22, 51) xét ở **t−1** cho P1 (dòng 60) và ở **t−2** cho P2 (dòng 69): vay SX ≥ 7% dư nợ hoặc tài sản ≥ 300 triệu USD, và vay SX > 0.
  - P2 = Δ(90+ ngày + ngừng dồn tích) từ t−2 đến t, chia vay SX t−2 (dòng 71); control lấy ở t−2 (`_m2`).
  - Không có rò rỉ thời gian trong điều kiện chọn mẫu [F].
- `run_p2.py:119–155` (`D2`, `pis`, `run`): FWL giống `V3Design`. Nhiệt t−1 hoán vị bằng `perm_heat(W, lagrows, year − 1, π)`, tức trọng số của dòng t−1 và GDD của π(t−1), đúng §4.5. Seed 20261120 (dòng 18).
- `run_p3.py:27–38` (`bank_coverage`): mức bảo hiểm = TB có trọng số (trọng số tiền gửi năm đầu của ngân hàng) của tỷ số liability/doanh thu 2001–05, cắt ở p99. Dòng 49: NH FS < 10% là nhóm so sánh chung cho cả hai bên.
- `run_rob.py`:
  - `panel` (dòng 58–): FS10_l1 ở dòng 69 (R8), nhóm nóng/lạnh ở dòng 77 (R7).
  - Lớp `G` (dòng 168): cùng FWL như `V3Design`, thêm khối nhiệt t−1, nhiệt × division, mưa; `est` trả (β_target, RSS_target).
  - `run_e41.py` dùng lại `G`.
- `run_b.py:37–60` (`panel`): B2 lấy nhiệt hạt trụ sở t−1 = G[hạt HQ, t]/sd (dòng 56). `frame` (dòng 99–106): B4 lấy mẫu chung từ mẫu đầy đủ rồi mới bỏ 2008–2009. B1: `NCOag_h6` nạp riêng.

## 4. Bước 4 — đối chiếu §3–4 của bài và PAP_v3 với code; rò rỉ dữ liệu

### 4.0 ⚠ Sự cố dữ liệu OneDrive (F4-4, 26/11, 00:25–00:50) và file thiếu (F4-5) — đọc trước
- Có 4 file bị đổi nội dung đúng lúc lần đầu được mở để đọc (ctime nhảy, mtime giữ ngày cũ):
  - `NCKH - NEU/_claude_pap/out/bank_panel.parquet` → 225 byte CSV;
  - `NCKH - NEU/_claude_pap/out/county_panel.parquet` → 20 byte;
  - `NCKH - NEU/heat_shocks_bank_stability/.git/HEAD` → mã Python;
  - **`NCKH - NEU/_claude_feasibility/out/07_ffiec_ag_bank_year.parquet` → 6.346 byte**, bắt đầu bằng chuỗi `/Users/runner/work/crossbow/…`. Đây là **đầu vào thật của code**: `data_inputs/_claude_feasibility/out/07_…` là symlink trỏ tới file này. `build_v3.lookup` và `run_p2.panel` giờ báo lỗi "Parquet magic bytes not found" [F].
- Tôi chỉ chạy lệnh đọc. Các file này có cờ `dataless` (bản giữ chỗ của OneDrive, nội dung chưa nằm trên máy). [I] Khả năng cao bản trên đám mây đã sai từ trước và OneDrive tải bản sai đó về khi file được mở.
- Còn nhiều file `dataless` (đếm bằng `find -flags +dataless`, chỉ đọc metadata): `_claude_feasibility/out` 31/38, `_drive_latest` 92/165, `_claude_pap/out` 84/154.
- Trong đó có hai đầu vào mà code đọc qua symlink: `_claude_feasibility/out/02_bank_exposure_group.parquet` (farmshare_pre, dùng ở `11_build_bank_panel.py`, `run_rob.py`, nên cả `checks_d.py`) và `_drive_latest/…/PHASE2/phase2_sod_bank_year.parquet` (hạt trụ sở, dùng ở `11_build_bank_panel.py`).
- **Không ảnh hưởng đến kết quả đã có:** `panel_v3.parquet` và `county_year_drought.parquet` vẫn khớp hash đóng băng; `bank_panel`, `county_panel`, phase1, footprint weights và `heat_county_year` trong `data_inputs` là file thật (không `dataless`).
- **Có ảnh hưởng đến việc chạy lại:** `build_v3.py`, `run_p2.py`, `run_p3.py`, `run_rob.py`, `checks_d.py`, `explore_v3.py`, `sesoi_v3.py` đều gọi `lookup()` hoặc `02_bank_exposure_group`, nên sẽ lỗi hoặc đọc phải nội dung sai.
- Từ thời điểm này tôi không mở thêm file dữ liệu OneDrive nào. Khi rà lại tài liệu này, tôi chỉ `ls` thư mục `data_inputs` (không có file `dataless` nào) và đọc file trong repo.
- **F4-5, file thiếu (không phải lỗi OneDrive):** `data_inputs/_claude_eda/out/tab/` chỉ có `_geo_cache.pkl`, `heat_county_year.parquet`, `ppt_county_year.parquet`, `state_split.csv`. Ba file `bank_year_heat.parquet`, `bank_year_ppt.parquet`, `bank_thrift_flag.parquet`, mà `scripts/11_build_bank_panel.py:79–80, 121` cần, không có trong đó [F, `ls`]. Gói bàn giao đưa sẵn `bank_panel.parquet` đã dựng, nên chạy v3 không cần chúng; nhưng **không dựng lại được bank panel v1 từ gói này**.

### 4.1 Mục 3 (dữ liệu, đo lường): bài ↔ code

| Câu trong bài | Code/dữ liệu | Kết luận |
|---|---|---|
| §3.1: ~100.000 quan sát, 7.969 NH, năm sốc 2007–2024; tài sản trung vị 179 triệu USD | panel_v3, t 2007–2024: 100.550 dòng, 7.969 NH, trung vị 178,7 triệu [F] | khớp |
| FarmShare: trung vị 3%, 20,5% NH ≥ 25%, 12 NH thiếu | 7.957 NH có FS: 20,51%; trung vị 2,9%; 12 NH thiếu [F] | khớp |
| FarmShare = (đất NN + vay SX NN)/tổng dư nợ, TB 3 quan sát đầu | `farmshare_pre` lấy sẵn từ `02_bank_exposure_group.parquet`; code dựng nằm **ngoài repo** | chưa kiểm được công thức [?] |
| 8,7% dòng có cửa sổ FS chứa t hoặc t+1 | `checks_d.py` D35 = 0,0871 [F] | khớp |
| **(không nêu)** z_size, z_liq cũng là TB 3 dòng đầu | `_v2_build.py:36–38`. Tính lại: **8,73%** dòng 2007–2024 có cửa sổ của z chứa giá trị cuối năm t hoặc sau [F] | **bài thiếu**: rò rỉ của z cùng cỡ với FS; PAP dòng 318 có nêu, bài thì không (F2-5, L4) |
| Nhiệt: GDD > 29 tháng 4–9 từ Tmax PRISM, mỗi ngày max(Tmax − 29, 0) | `gdd_ex29` lấy sẵn từ `_claude_eda/out/tab/heat_county_year.parquet`; code dựng ngoài repo | chưa kiểm được [?] |
| Trọng số tiền gửi năm t−1 | `sod_year = analysis_year − 1` ở 561.828/561.828 dòng; tổng trọng số = 1 [F] | khớp, không rò rỉ |
| σ ngân hàng 234,8 | `bank_scales.json` 234,794 [F] | khớp |
| σ hạt 232,7 | code 234,117 (`10_build_county_panel.py:81`) [F] | **lệch** (F2-6) |
| SD còn lại 0,21 (≈ 49 ngày–độ) | D39 0,2105; 0,2105 × 234,8 = 49,4 [F] | khớp |
| Hạn hán ≥ D2 × tỷ lệ diện tích, cùng trọng số; tương quan sau FE 0,38 và 0,55 | `build_drought.py`, `build_v3.py:87–102`; `qa/heat_drought_corr.csv` 0,3765 và 0,546 (mẫu 2007–2022) [F] | khớp |
| Doanh thu trồng trọt: "giữ các hạt có đủ dữ liệu giai đoạn gốc 2001–2005"; ô bị ẩn để trống | `10_build_county_panel.py:23–24` chuyển (D)/(NA) thành NaN ✓. Nhưng mẫu RQ-0 (`_pap_est.county_frame`, dòng 205–210: chỉ bỏ NaN ở y, heat, mưa) **không lọc theo baseline**: 17 dòng của 1 hạt thiếu baseline vẫn nằm trong 51.139 [F] | **F4-2, lệch nhỏ**: bài mô tả một bộ lọc mà RQ-0 không áp; baseline chỉ dùng cho các biến chia baseline (`10_build_county_panel.py:34–35`) |
| §3.3: thay đổi t−1 → t+h; mẫu số tổng dư nợ t−1 cố định; thiếu năm thì loại | `build_v3.py:44–71` [F] | khớp, trừ LIQ (D0-3) |
| Bảng 3.1: mã Call Report | `codebook_v3.csv` qua `make_codebook.py:14–42` (4635/4605; 3123; 3493/3495; 0081, 0071, B987, B989, 1754/JJ34, 1773, 2170; 1420/1590) [F] | khớp |
| Quá hạn vay SX: có ở 4% dòng khi < 3%, 99% khi > 7% | không có file nào trong repo cho số này (PAP ghi "dữ liệu nhóm") | chưa kiểm [?] |
| CECL suy từ năm đầu báo JJ30 | `build_v3.py:111–113`; năm 2019–2024 [F] | khớp |
| §3.4 lãi suất: RIAD4024 / TB 4 quý của RCON1590; mẫu theo điều kiện năm trước; ngưỡng 7% hoặc 300 triệu | `run_p2.py:47–51, 60–61` [F] | khớp. Số 97–100% độ phủ và trung vị 4,8–8,3%: chưa kiểm [?] |
| Nợ xấu vay SX = 1597 + 1583 | `npap = farm_pd90 + farm_nonaccrual`; codebook dòng 23–24 [F] | khớp |
| Mức bảo hiểm: liability/doanh thu 2001–05, cân theo tiền gửi năm đầu; trung vị 0,562 | `run_p3.py:27–38`; `p3_results.csv` cr_median 0,5618 [F] | khớp. p10/p90 0,19/0,79 và các tương quan −0,09, 0,45: **chưa kiểm**, vì lệnh kiểm bị dừng bởi sự cố 4.0 |

### 4.2 Mục 4 (thiết kế, suy luận): bài/PAP ↔ code

| Điểm | Bài/PAP | Code | Kết luận |
|---|---|---|---|
| Phương trình 4.1, FE, khối năm × {FS10, z}, controls t−1 | §4.1; PAP §4.1 | `_v3_spec.regressors`, `V3Design`; pyfixest tái lập 1,8e−12 [F] | khớp; z_lat thay đổi theo năm (F2-4) |
| RQ-0: không trọng số, Conley 1.000 km, trễ 2 | §4.1 | `20_family_A_B_E.py:17` (`fit_lp` mặc định lag = 2, `w = None`) [F] | khớp |
| Năm thống kê, cửa sổ, mẫu chung, winsor riêng từng h | §4.2; PAP §3.2–3.3 | `_v3_spec.py:35–41, 63–64, 93–118` [F] | khớp |
| Hoán vị 2006–2024 không điểm cố định, R = 1000, cùng π | §4.3; PAP §5.1 | `run_v3.py:91–98`, `_v2_ri.draw_pi` [F] | khớp cho C1–C5, R, B. P1–P3 dùng seed riêng 20261120 (F3-3) |
| p hai phía | §4.3: "tỷ lệ hoán vị có \|θ*\| ≥ \|θ̂\|"; PAP: (1 + #)/(1 + R) | `run_v3.py:175` theo PAP [F] | khác cách viết (D0-5); bài nên ghi công thức có +1 |
| Conley/cụm bang chỉ để tham khảo | §4.3; PAP §4.4: lag = h + 2 | `_v3_spec.fit`: `lag = h + 2` [F] | khớp; bài không nêu lag |
| WY step-down max-\|t\| | §4.3; PAP §5.3 | `run_v3.py:220–226` [F] | khớp |
| CI90 = θ̂ ± 1,645 sd hoán vị | §4.4; PAP §6.3: × max(1, κ) | `stat_row`: × max(1, κ) [F] | khớp vì κ < 1. CI phân vị: code dùng max(1, κ), PAP dùng κ (F2-7) |
| Δ: C1–C3 = r·ȳ/2,5; C4, C5, P = 0,1·SD/2,5 | §4.4, Bảng 4.2 | `sesoi_v3.json`, `sesoi_p2.json` (SD 1,70774 và 1,43320 → 0,06831 và 0,05733) [F] | khớp |
| Phân loại +/−/0/? | §4.4; PAP §6.4 | `run_v3.py:228` [F] | khớp |
| Quy tắc RQ-B (PAP §8.2) | §5.3 "không xác định được thời điểm" | không có trong code; áp tay. Với s1 = ?, s2 = 0, s3 = 0 thì chỉ dòng 6 thoả [I, kiểm theo bảng PAP] | khớp |
| Placebo p < 0,025 (Bonferroni) | §5.7; PAP §8.4 | `PL_C3_m2` p = 0,014 → hạ C3 xuống "gợi ý" [F] | khớp |
| Hao hụt "tại h của θ" | PAP §8.4: h = 6 cho C1, C2; h = 1 cho C3; h = 2 cho C5 | `run_v3.py:36–37`: mọi `EX_h` chạy trên **mẫu của C1** (C = "C1", t ≤ 2025 − h, không loại CECL) [F] | **F4-3**, lệch nhỏ với PAP ở C2 (cửa sổ ≤ 2022, loại CECL). Không đổi kết luận (p ≥ 0,38 ở mọi h) |
| R1 hạn hán: cùng dấu, ≥ 0,5 lần, p < 0,10 | §5.6; PAP §9.1 | `results_real_dr/v3_confirmatory.csv`: C4 0,1526 (0,87 lần, p_RI 0,005, p_WY 0,018); C5 −0,3546 (p 0,028); C2 tost = False [F] | khớp |
| R2 ổn định C4 | PAP §9.2 | 9/9 vùng và 18/18 năm cùng dấu, 0,59–1,16 và 0,82–1,07 [F] | khớp quy tắc; số năm ở bài sai (F3-1) |
| Dấu thời gian | §4.5: PAP băm 13:35:17, "file kết quả thật đầu tiên ghi lúc 14:00"; Phụ lục A "07:00 UTC" | mtime trên máy: `hashes_frozen_v3.json` 13:35:17, `designs.csv` 13:35:24, job đầu tiên `RI_TH_C2_0.json` **13:35:34**, job cuối 14:00:19, các bảng tổng hợp 14:00:20; commit a047104 lúc 07:23:42 UTC [F, mtime cục bộ, có thể bị đổi khi chép] | **F4-1**: thứ tự "đóng băng trước, chạy sau" **đúng**. Nhưng "file kết quả đầu tiên 14:00" là giờ của bảng tổng hợp; file kết quả thật đầu tiên là 13:35:34 (06:35:34 UTC) |
| Hệ số "không mù" C2, C4 (−0,0019; −0,008) | §4.5 | `checks_d.json` D34: −0,0073 đến −0,0089 [F] | khớp |

### 4.3 Kiểm rò rỉ dữ liệu (nhất là rò rỉ thời gian)

| # | Nguồn tiềm năng | Kiểm | Kết luận |
|---|---|---|---|
| L1 | Trọng số nhiệt | SOD = t−1 ở mọi dòng [F] | không rò rỉ |
| L2 | Biến kiểm soát `_l1` | so với giá trị thật năm t−1 trong Phase 1: log TA, liq, L/A khớp đến 1,8e−15 trên 111.836 dòng [F]; `qa`: LIQ_h0 ≡ dLIQ_h0 [F] | không rò rỉ |
| L3 | FS10 = TB 3 quan sát đầu | 8,7% dòng có cửa sổ chứa t hoặc sau [F] | rò rỉ nhẹ, **đã được bài nêu**; R8 (FS t−1) kiểm lại |
| L4 | z_size, z_liq = TB 3 dòng đầu | 8,73% dòng [F] | rò rỉ nhẹ. PAP **có** nêu (`PAP_v3.md:318`: "FS10 và z dùng 3 quan sát đầu … rò rỉ nhẹ"), nhưng **bài không nêu** cho z (§3.1 chỉ nói FarmShare) |
| L5 | z_lat | hạt trụ sở t−1 theo năm [F] | không rò rỉ; mô tả lệch (F2-4) |
| L6 | Mẫu cần sống đến t+h (`alive`), loại CECL trong [t, t+h] | theo thiết kế; β₂ của cờ hao hụt EX_h không có ý nghĩa thống kê ở mọi h (p ≥ 0,38) [F] | chọn mẫu theo tương lai, đã thừa nhận (PAP §12.2) |
| L7 | Winsor 1%/99% trên cả mẫu nhiều năm | chỉ tác động lên y | không phải rò rỉ vào biến giải thích |
| L8 | σ chuẩn hoá nhiệt tính trên 2006–2023 (cả năm sau t) | hằng số thang đo | không ảnh hưởng ước lượng (chỉ đổi đơn vị) |
| L9 | P1/P2: điều kiện báo cáo xét ở t−1/t−2; control P2 ở t−2 | `run_p2.py` [F] | không rò rỉ |
| L10 | P3: mức bảo hiểm 2001–05, trọng số năm đầu | `run_p3.py:27–38` [F] | không rò rỉ (trước giai đoạn mẫu) |
| L11 | R7: chia nóng/lạnh theo nhiệt TB 2006–2024 của NH | `run_rob.py:76–77` [F] | rò rỉ nhẹ trong cách chia nhóm (dùng nhiệt các năm sau t); kiểm tra phụ |
| L12 | E41: FarmShare_pre và z của mẫu ngoài | `04_build_panel_ext.py` chưa đọc phần này [?] | chưa kiểm |
| L13 | RQ-0: baseline 2001–05, FE hạt | trước giai đoạn mẫu | không rò rỉ |
| L14 | SESOI dùng outcome thật trước đóng băng | chỉ TB/SD, không có nhiệt (`sesoi_v3.py`) [F] | đúng PAP §0; không phải rò rỉ kết quả |
| L15 | Hoán vị: π(t) lấy cả năm sau t | đúng bản chất RI; B3 không thấy xu hướng [F] | không rò rỉ (giả định trao đổi được) |
| L16 | Dữ liệu giả và dữ liệu thật | `results_fake_*` tách thư mục; `guard_real` chặn chạy thật khi chưa đóng băng [F] | không trộn |

**Tóm tắt Bước 4:**
- Không tìm thấy rò rỉ thời gian nào làm hỏng nhận dạng.
- Rò rỉ duy nhất chưa được bài nêu là z_size/z_liq (L4, cùng cỡ 8,7% với FS).
- Các chỗ bài khác code cần sửa đã gom ở "Tóm tắt phát hiện", nhóm A: F2-6, F3-1, F4-1, F4-2, D0-3, F2-4, D0-5, cùng các điểm diễn đạt.

## ĐỘ PHỦ (cập nhật theo bước)

| File | Trạng thái |
|---|---|
| Tài liệu nhóm `00_DOC_TRUOC_README.md` | một phần: dòng 1–45 (mục 1–3) |
| `BAI_BAO_RQ3_v4.md` (697 dòng) | một phần: 1–68 (Tóm tắt, §1), 119–452 (§3–6.1, Bảng 3.1–6.2), 508–640 (Phụ lục A–D). **Chưa đọc:** 69–118 (§2), 453–507 (§6.2–8), 641–697 (tài liệu tham khảo) |
| `01_PROMPT_CHO_AI_DOC_BAI.md` | đọc hết |
| `_claude_pap/PAP_v3.md` | đọc hết (1–334) |
| `_claude_pap/hashes_frozen_v3.json` | đọc hết |
| `README.md` (repo) | đọc hết (1–69) |
| `DECISIONS.md` | đọc hết (1–100) |
| `_claude_pap/rq3_v3/README_v3.md` | đọc hết (1–60) |
| `_claude_pap/rq3_v3/RUN_v3.sh` | đọc hết (1–75) |
| `verify_hashes.py` | đọc hết (1–18) |
| `setup_paths.sh` | đọc hết (1–21) |
| `_claude_pap/out/bank_scales.json` | đọc hết |
| `_claude_pap/*/hashes_frozen_*.json` (b, e41, p2, p3, rob) | đọc danh sách key (không đọc giá trị hash) |
| `rq3_v3/build_v3.py` (124) | **đọc hết** |
| `rq3_v3/_v3_spec.py` (208) | **đọc hết** |
| `rq3_v3/run_v3.py` (264) | **đọc hết** |
| `rq3_v3/sesoi_v3.py` (43), `sesoi_v3.json` | **đọc hết** |
| `rq3_v3/qa_v3.py` (108) | **đọc hết** |
| `rq3_v3/data/build_drought.py` (26), `fetch_usdm.py` (33), `make_codebook.py` (63) | **đọc hết** |
| `freeze_v3.py` (29) | **đọc hết** |
| `scripts/_pap_common.py` (125), `scripts/_pap_est.py` (240), `scripts/11_build_bank_panel.py` (175) | **đọc hết** |
| `rq3_v2/_v2_build.py` (61), `_v2_spec.py` (70), `_v2_ri.py` (62) | **đọc hết** |
| `scripts/10_build_county_panel.py` (97) | **đọc hết** (1–8 và 81–95 ở Bước 2; 9–80 ở Bước 4) |
| `scripts/20_family_A_B_E.py` (30) | một phần: 1–8, 17–26 (grep) |
| `rq3_p2/run_p2.py` (209) | một phần: 1–157 (dựng biến, thiết kế, D2, hoán vị); **chưa đọc** 158–209 (worker, collect, sesoi) |
| `rq3_p3/run_p3.py` (106) | một phần: 1–66; **chưa đọc** 67–106 (worker, collect) |
| `rq3_rob/run_rob.py` (389) | một phần: 1–235 (panel, stats, frame, G, pis, run); **chưa đọc** 236–389 (collect, áp quy tắc) |
| `rq3_e41/run_e41.py` (173) | một phần: 1–100; **chưa đọc** 101–173 (worker, collect) |
| `rq3_b/run_b.py` (241) | một phần: 1–112; **chưa đọc** 113–241 (pis, b3, est, collect) |
| `rq3_b/checks_a3.py` (21) | một phần: 1–12, 21 |
| `rq3_rob/checks_d.py` (62) | **đọc hết** |
| `rq3_rob/final_numbers.py` (34), `rq3_e41/pooled_e41.py` (19) | **đọc hết** |
| `rq3_rob/checks_e.py` (34) | **đọc hết** |
| `rq3_v3/wy_e3.py` (15) | **đọc hết** |
| `rq3_v3/explore_v3.py` (184) | một phần: 1–15 |
| `POST_FREEZE_ADDENDUM_v3.md` | **đọc hết** (77 dòng; dòng dài bị cắt ở 330 ký tự khi in) |
| `PAP_P2.md`, `PAP_P3.md`, `PAP_E41.md` | chỉ grep dòng về seed (P2:48, P3:29, E41:36) |
| `RESULTS_RQ3_v3.md` | chỉ dòng 39 |
| `rq3_e41/01_…`, `02_…`, `03_…`, `04_…`, `e41_common.py`, `e42_overlap_state.py` | một phần: docstring + các dòng I/O |
| `rq3_ins/ins_offset.py` (104), `ins_offset_cum.py` (42) | một phần: docstring + các dòng I/O |
| `rq3_rep/rep_pyfixest.py` (55) | một phần: docstring + các dòng I/O |
| `rq3_figs/make_report_figures.py` (304), `make_fig_rows.py` (45) | một phần: docstring + I/O; dòng 238 |
| `rq3_p2/patch_p2.py` (35), `freeze_p2/p3/rob/e41/b.py` | một phần: docstring + FILES/DATA (freeze_rob, freeze_e41, freeze_b: đọc hết) |
| `rq3_v3/sizetest_v3.py`; `rq3_v2*` (ngoài 3 file v2 ở trên), `rq3_explore`; `scripts/` còn lại (kể cả `30_robustness.py`); `rq3_figs/*.jsx`; `RESULTS_*.md` (trừ `RESULTS_RQ3_v3.md:3, 39`) | **chưa đọc** |

**File kết quả đã mở để đối chiếu (chỉ đọc):**
- `rq3_v3/results_real/{v3_confirmatory, v3_lp_long, v3_robust}.csv`, `collect_summary.json`, `jobs/` (chỉ mtime);
- `rq3_v3/results_real_dr/v3_confirmatory.csv`;
- `rq3_v3/results_explore/{explore_results, e3_wy}.csv`;
- `rq3_v3/qa/{qa_summary.json, heat_drought_corr.csv}`;
- `rq3_p2/results_real/p2_results.csv`, `rq3_p2/sesoi_p2.json`;
- `rq3_p3/results_real/p3_results.csv`;
- `rq3_rob/results_real/{rob_results.csv, rob_verdicts.md, checks_d.json, checks_e.json, final_numbers.csv, final_numbers_note.json}`;
- `rq3_e41/results_real/{e41_results.csv, e41_verdicts.md, pooled_e41.csv, panel_e41_flow.csv}`;
- `rq3_ins/results_real/{ins_offset, ins_offset_cum}.csv`;
- `rq3_rep/results_real/rep_pyfixest.csv`;
- `rq3_b/results_real/{b_results.csv, b3_trend.json, a3_autocorr.json}`;
- `out/results/{familyABE, robustness}.csv`; `out/{bank_scales, county_scales}.json`.

**Chưa mở:** `perm_theta.npz` (cả hai thư mục), các file khác trong `results_real_dr/`, `rq3_figs/out/figures_numbers.csv`.

**Kiểm nhẹ trên dữ liệu (chỉ đọc, 26/11):**
- Bước 1–2:
  - hash `panel_v3`, dữ liệu hạn hán;
  - so 2 bản `bank_panel`/`county_panel` (gây ra sự cố đầu tiên, 4.0);
  - đếm `cecl_first`; các biến không đổi theo năm trong từng NH; heat có NaN không;
  - năm SOD và tổng trọng số; ô GDD bị thiếu; SD nhiệt hạt trên mẫu RQ-0.
- Bước 4:
  - panel_v3: số dòng, số NH, tài sản, phân phối FS; tỷ lệ rò rỉ của z;
  - county_panel: baseline của mẫu RQ-0;
  - phase1: `_l1` so với giá trị t−1;
  - mtime các file job; cờ `dataless` (chỉ metadata); `ls` thư mục `data_inputs/_claude_eda/out/tab`.
- **Lệnh kiểm mức bảo hiểm (`run_p3.panel`) dừng giữa chừng**, vì `07_ffiec_ag_bank_year.parquet` hỏng (4.0). Lúc mở, chính lệnh này đã kích hoạt việc OneDrive thay nội dung file.
