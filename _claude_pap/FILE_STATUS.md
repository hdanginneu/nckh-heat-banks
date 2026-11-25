# FILE_STATUS — phân loại file của repo RQ3 (nhánh `docs/code-map`, tách từ `v3-data-and-code` d82c4b0)

Lập ngày 26/11/2026. **Chỉ là danh sách: chưa di chuyển hay xoá file nào.** Đi kèm `CODE_MAP.md` (giải thích code, đối chiếu bài ↔ code).

## 1. Phạm vi và cách xác định

- **Phạm vi.** Mọi file trên đĩa trong repo `nckh-heat-banks/`, trừ `.git/` và `.venv/`:
  - file git theo dõi: 325;
  - file chưa theo dõi: 21;
  - file bị `.gitignore` bỏ qua: 1768;
  - cộng nội dung hai thư mục symlink: `_claude_eda/` (8 mục: 7 file thường và symlink `ppt_county_year`; từ 26/11 trỏ tới OneDrive `NCKH - NEU/_claude_eda`) và `_claude_feasibility/` (63 file, trỏ tới `_handoff_v3/data_inputs/`).
  - Các symlink khác (`_drive_latest`, `data_external`, `_claude_pap/rq3_v3/out`, `out/bank_panel.parquet`, …) mỗi cái tính là **một** mục và không liệt kê nội dung bên trong.
  - Với file dữ liệu chỉ đọc tên và metadata (tránh sự cố OneDrive, CODE_MAP 4.0).
- **Nhóm A (đang dùng)**: lần theo import (`import`/`from` trong mọi `.py`), lệnh chạy (`RUN_v3.sh`, `RUN_rob.sh`, `RUN_e41.sh`, `scripts/run_all.py`) và file đọc/ghi, xuất phát từ các script tạo kết quả trong `04_Ket_qua` và mọi số trích trong bản thảo v4 (bảng ánh xạ ở CODE_MAP mục 3.1). Gồm:
  - module mang tên v1/v2 mà v3 import;
  - file dữ liệu và kết quả mà chuỗi đó đọc;
  - tài liệu vận hành hiện hành.
  - File không chắc được xếp A và ghi **[không chắc]**.
- **Nhóm B (đóng băng, không dùng)**: khoá trong một `hashes*.json`, hoặc được nêu ở Phụ lục A, hoặc là dấu vết đóng băng (`FROZEN_AT_*.txt`, `RULES_*.sha256`), mà không thuộc A. File vừa A vừa đóng băng được xếp **A** và đánh dấu cột *Đóng băng*. Cả A và B đều **không được di chuyển**.
- **Nhóm C (lịch sử)**: không import, không đóng băng, không tạo số trong bài. Có thể chuyển vào `_archive/`.
- **Nhóm D (rác)**: `results_fake_*`, `results_dry/`, `__pycache__/`, log chạy thử, file đánh dấu (`DONE`), `specs_run_FAKE.csv`. Có thể xoá.
- **Khác với gợi ý ban đầu:** thư mục `jobs/` của các lần chạy **thật** được xếp **A**, không phải D, vì:
  - `run_*.py collect` đọc lại chúng để dựng các bảng kết quả;
  - `rq3_v3/wy_e3.py` đọc `results_explore/jobs/` để tính p Westfall–Young của Bảng B1;
  - mtime của `rq3_v3/results_real/jobs/` là bằng chứng cho mốc "đóng băng trước, chạy sau" (CODE_MAP F4-1).
  - `jobs/` trong `results_fake_*` vẫn là D.

## 2. Số file mỗi nhóm

| Nhóm | Số file | trong đó đóng băng | git theo dõi | chưa theo dõi | bị bỏ qua (.gitignore) | trong 2 thư mục symlink |
|---|---|---|---|---|---|---|
| A. Đang dùng | **944** | 53 | 166 | 4 | 716 | 58 |
| B. Đóng băng (không dùng) | **42** | 42 | 40 | 0 | 0 | 2 |
| C. Lịch sử | **261** | 0 | 91 | 6 | 156 | 8 |
| D. Rác | **935** | 0 | 28 | 11 | 896 | 0 |
| **Tổng** | **2182** | 95 | 325 | 21 | 1768 | 68 |

Trong 944 file A có 615 file `jobs/` của các lần chạy thật, 58 file `jobs/` của lần chạy thử làm bằng chứng (xem mục dưới) và 52 file BEA CAINC45 theo bang; còn lại 219 file code, tài liệu, dữ liệu và kết quả.

### Cập nhật 26/11 (lần 2): file bằng chứng chuyển từ D/C lên A

Ba câu trong bản thảo dựa vào lần chạy thử trên dữ liệu giả. Các file làm bằng chứng cho chúng được chuyển lên A (trước đó phần lớn ở D vì nằm trong `results_fake_*`):

| Câu trong bài | File bằng chứng | Số file | Kiểm được gì |
|---|---|---|---|
| §4.4: "thử nghiệm trên dữ liệu giả … C1 không thể đạt tương đương ngay cả khi tác động thật bằng 0" | `rq3_v3/results_sizetest/` (`size_seed001–020.json`, `size_by_seed.csv`, `report.json`, `mde_from_size.json`); `rq3_v3/sizetest_v3.py`; `fill_pap.py` | 25 | sd hoán vị TB của C1 = 0,0247 (20 seed giả, R = 99), nên 1,645·sd = 0,0406 > Δ = 0,0129, tức TOST không thể đạt. `fill_pap.py:5, 10` ghi số này và câu kết luận vào PAP_v3 §6.2. File ghi 12/11 17:45 đến 13/11 02:45; commit `e1ac4b7` lúc 11:37 ngày 13/11, trước khi đóng băng lúc 13:35 (giờ VN) [F] |
| Phụ lục A: "Trước khi đóng băng, code được kiểm bằng biến kết quả hoán vị; … lần kiểm này đã cho thấy kết quả B3 thật trước khi đóng băng" (RULES_B1_B4.md:55–56) | toàn bộ `rq3_b/results_fake_s7/` (`b3_trend.json`, `b_results.csv`, `est.log`, `jobs/` 46 file); `rq3_v3/results_fake_s7/v3_confirmatory.csv` | 50 | Ghi 21/11 12:31–12:32, trước đóng băng B 12:32:25 (giờ VN; `hashes_frozen_b.json` ghi 05:32:25 UTC). `b3_trend.json` **giống hệt** bản thật (`cmp`). Dòng MAIN tái lập θ v3 bản giả, sai khác ≤ 1,9e−15 [F] |
| §4.5: "Thống kê thứ ba của kế hoạch … bị bỏ trước khi chạy … vì thử trên dữ liệu giả cho thấy nó gần như chắc chắn không đạt kết luận" (PAP_P2.md:107) | `rq3_p2/results_fake_s0…s5/jobs/{P3, P3_pl}.json` | 12 | sd hoán vị của P3 = 0,024–0,027 (6 seed giả, R = 200), nên 1,645·sd = 0,039–0,045 > Δ neo theo C1 = 0,0129. Ghi 13/11 20:05–20:11, trước đóng băng P2 lúc 21:49 (giờ VN) [F]. Các file `p2_results.csv` giả hiện tại không còn dòng P3, vì đã chạy lại sau khi bỏ P3; chỉ `jobs/` còn giữ [F]. θ của P3 tính bằng tổng hai hệ số t và t−1 [I] |

Các `results_fake_*` khác vẫn ở D: không câu nào trong bài dựa vào chúng.

## 3. Phát hiện khi lập danh sách (chưa sửa gì)

- **Khoá hash trỏ tới file không có:** `hashes_frozen_p2.json` có khoá `ROOT:/_claude_feasibility/12_ffiec_ri_rce_extract.py`, nhưng `data_inputs/_claude_feasibility/` không có file này. `guard_real` của `run_p2.py` sẽ **dừng** nếu chạy lại P2 (và kéo theo P3, rob) từ gói bàn giao [F, `ls`].
- **Đầu vào thiếu trong repo hoặc gói `data_inputs`** (bổ sung F4-5 của CODE_MAP), vì vậy không dựng lại được panel v1:
  - `_claude_pap/out/rma_county_year.parquet` (`10_build_county_panel.py` cần);
  - `_claude_feasibility/out/03_bank_year_season_heat.parquet` (`11_build_bank_panel.py:91`);
  - `_claude_eda/out/tab/{bank_year_heat, bank_year_ppt, bank_thrift_flag}.parquet`.
- **`_claude_feasibility/out/02_bank_exposure_group.parquet`** vẫn là bản `dataless` trên OneDrive. Không mở cho đến khi kiểm xong (CODE_MAP 4.0).
- **Nguồn khả dĩ của số 0,03 ở Bảng D1** (CODE_MAP F3-8): `rq3_ins/_nhap/ins_offset_check.py`. Docstring của nó nói có tính tự tương quan nhiệt sau FE, và kết quả chỉ in ra màn hình [I].
- **`rq3_explore/bank_coverage_pre.parquet`** (symlink, `_v2_build.py:40` đọc): chưa thấy script nào ghi đúng tên này; `G5_coverage_and_interactions.py` ghi `/tmp/g1/bank_coverage.parquet` [I].
- `docs/` chứa bản sao của `PAP_v2*.md` và `RESULTS_RQ3_v2.md` (bản gốc ở `_claude_pap/`).

### 3b. Đầu vào cần để chạy lại toàn bộ từ gói `data_inputs` (kiểm 26/11, chỉ `stat`/`find`/`readlink`; chưa chép, chưa sửa MANIFEST)

Đường dẫn là đường dẫn code dùng, tính từ `~/mnt/NCKH - NEU/`. Cột cuối là kết quả `find -name` trong `OneDrive/NCKH - NEU/`. **dataless** nghĩa là OneDrive mới giữ chỗ, nội dung chưa nằm trên máy; mở ra có thể bị thay bằng bản sai như ở CODE_MAP 4.0.

| Đầu vào | Script cần | Trong `data_inputs` | Tìm thấy trong `NCKH - NEU/` |
|---|---|---|---|
| `_claude_feasibility/12_ffiec_ri_rce_extract.py` | khoá hash p2 → `guard_real` của `run_p2` (kéo theo `run_p3`, `run_rob`) | thiếu | `_claude_feasibility/12_ffiec_ri_rce_extract.py` (2.701 byte, có trên máy, mtime 13/11) |
| `_claude_pap/out/rma_county_year.parquet` | `10_build_county_panel.py:62` | thiếu (gói không có; repo `out/` cũng không) | `_claude_pap/out/rma_county_year.parquet` (4.195.588 byte, **dataless**) |
| `_claude_feasibility/out/03_bank_year_season_heat.parquet` | `11_build_bank_panel.py:91` | thiếu | `_claude_feasibility/out/03_bank_year_season_heat.parquet` (3.803.157 byte, **dataless**) |
| `_claude_eda/out/tab/bank_year_heat.parquet` | `11_build_bank_panel.py:79` | thiếu (MANIFEST không ghi) | không có trong `_claude_eda` (cả bản `data_inputs` lẫn bản tạm `NCKH - NEU/_claude_eda`); Spotlight không thấy. chưa tìm hết toàn bộ `NCKH - NEU/` khi lập bảng này |
| `_claude_eda/out/tab/bank_year_ppt.parquet` | `11_build_bank_panel.py:80` | thiếu (MANIFEST không ghi) | như trên |
| `_claude_eda/out/tab/bank_thrift_flag.parquet` | `11_build_bank_panel.py:121` | thiếu (MANIFEST không ghi) | như trên |
| `_claude_eda/out/tab/ppt_county_year.parquet` | `10_build_county_panel.py:46`, `run_rob.py:84` (R9), `04_build_panel_ext.py:76` | **thật sự chưa có**. Trước 26/11 chỉ có một symlink gãy (tạo 15/11 16:37, trỏ tới `NCKH - NEU/_claude_eda/out/tab/…` vốn không tồn tại); symlink này không được khôi phục cùng 5 file. MANIFEST không ghi file này | chưa tìm hết toàn bộ `NCKH - NEU/` khi lập bảng này. [I] File đích từng có ở đâu đó, vì R9 và E41 đã chạy sau ngày 15/11 |
| `_claude_eda/out/tab/heat_county_year.parquet` | 10/11_build, `_v2_ri`, qa, rob, b, e41, figs | **có** (5.194.946 byte, khớp sha256 MANIFEST) | — |
| Code dựng nhiệt từ PRISM (tạo `gdd_ex29`, `heat_county_year`, `bank_year_heat`) | nguồn của mọi biến nhiệt | không có (gói chỉ có dữ liệu) | chưa tìm hết khi lập bảng này |
| `_drive_latest/full_obs_2005_25_tmax30/PHASE5/fdic_institution_events.parquet` | `11_build_bank_panel.py:138` | thiếu | `_drive_latest/full_obs_2005_25_tmax30/PHASE5/fdic_institution_events.parquet` (1.706.441 byte, **dataless**) |
| `_claude_feasibility/out/09_ffiec_other_bank_year.parquet` | `make_codebook.py:10` | thiếu | `_claude_feasibility/out/09_ffiec_other_bank_year.parquet` (4.241.489 byte, **dataless**) |
| `_claude_feasibility/external/mdrm/MDRM_CSV.csv` | `make_codebook.py:7` | thiếu | `_claude_feasibility/external/mdrm/MDRM_CSV.csv` (91.177.976 byte, **dataless**) |
| `_claude_feasibility/out/07_ffiec_ag_bank_year.parquet` | `build_v3.py:21`, `11_build`, `run_p2` (qua `lookup`), E41 | symlink (13/11 22:16) → bản OneDrive chính | bản duy nhất: `_claude_feasibility/out/…` **6.346 byte, hỏng** (CODE_MAP 4.0); cần khôi phục từ lịch sử phiên bản |
| `_claude_feasibility/out/02_bank_exposure_group.parquet` | `11_build:124`, `run_rob:24` → `checks_d` | symlink (15/11 16:37) → bản OneDrive chính | bản duy nhất: `_claude_feasibility/out/…` (150.652 byte, **dataless**) |
| `_drive_latest/…/PHASE2/phase2_sod_bank_year.parquet` | `11_build:96`, E41 | symlink (16/11 10:06) → bản OneDrive chính | bản duy nhất: `_drive_latest/…/PHASE2/…` (9.494.597 byte, **dataless**) |
| Có đủ, không cần tìm | phase1, footprint weights, `heat_county_year`, `state_split`, `_geo_cache`, BEA (52 file), `bank_panel`, `county_panel`, `bank_coverage_pre`, `panel_v2`, `panel_v3`, `county_year_drought`, USDM thô (1.029 file), E41 thô (chicagofed 8, ffiec_bulk 4, fdic_cb 14, sod 12), RMA thô (`~/Projects/nckh_data/external/rma/`, 44 zip, ngoài OneDrive) | — | — |

Nhận xét [I]:
- `MANIFEST.sha256` của gói (ghi 07/11, 72 dòng) không có dòng nào cho 10 file trên. Các symlink trong `data_inputs` được tạo sau, ngày 13, 15, 16/11, và trỏ về thư mục OneDrive chính.
- Vì vậy gói bàn giao hiện **phụ thuộc vào thư mục OneDrive chính**. Một phần chỉ còn bản giữ chỗ (`dataless`), một file đã hỏng (`07_…`), và đích của symlink `ppt_county_year` (`NCKH - NEU/_claude_eda/out/tab/…`) không tồn tại.
- Các file còn thiếu của `_claude_eda` (`bank_year_*`, `bank_thrift_flag`, `ppt_county_year`) có thể nằm trong Thùng rác (Recycle bin) của OneDrive trên web.

**`_claude_eda` nằm trong `data_inputs`, không mất** (cập nhật 26/11, lần 4) [F]:
- Lúc 01:48–02:18 ngày 26/11, thư mục từng bị Finder chuyển sang `NCKH - NEU/_claude_eda` rồi tạm thời không thấy. Người dùng đã khôi phục 5 file về đúng vị trí gốc `_handoff_v3/data_inputs/_claude_eda/`: `PRE_ANALYSIS_PLAN_v1.{md,docx}` và `out/tab/{_geo_cache.pkl, heat_county_year.parquet, state_split.csv}`.
- Đủ cả 5 file mà MANIFEST ghi cho `_claude_eda`. Không file nào `dataless`.
- `~/mnt/NCKH - NEU/_claude_eda` đã được đặt lại về `data_inputs/_claude_eda` bằng `ln -sfn`, đúng dòng 9 của `setup_paths.sh`. `repo/_claude_eda` vẫn trỏ tới `~/mnt/…` (dòng 16).
- Kiểm lại: `verify_data.py data_inputs/MANIFEST.sha256` → **Lỗi: 0** (72/72 file khớp); `verify_hashes.py` → **55 file, sai 0, thiếu 0**.
- Thư mục `NCKH - NEU/_claude_eda/` (chỉ còn `.Rhistory`, `.DS_Store`) được để nguyên, không dùng.
- `ppt_county_year.parquet` **thật sự chưa có**: từ 15/11 chỉ có symlink gãy, và symlink đó không được khôi phục.

## 4. Nhóm A — đang dùng (file nào phục vụ số nào)

Gom theo thư mục; các file hàng loạt (jobs, BEA, size_seed) gộp thành một dòng. Đường dẫn tính từ gốc repo; tiền tố `_claude_pap/` được bỏ.

| File | Đóng băng | Phục vụ |
|---|---|---|
| `.gitattributes` |  | giữ ký tự xuống dòng, cần cho hash đóng băng |
| `.gitignore` |  | cấu hình git |
| `README.md` |  | hướng dẫn cài đặt và chạy |
| `_claude_eda` |  | symlink tới dữ liệu đầu vào (data_inputs/OneDrive) |
| `_claude_eda/out/tab/_geo_cache.pkl` |  | nhiệt/mưa/bang/tâm hạt cấp hạt cho mọi panel |
| `_claude_eda/out/tab/heat_county_year.parquet` |  | nhiệt/mưa/bang/tâm hạt cấp hạt cho mọi panel |
| `_claude_eda/out/tab/state_split.csv` |  | nhiệt/mưa/bang/tâm hạt cấp hạt cho mọi panel |
| `_claude_feasibility` |  | symlink tới dữ liệu đầu vào (data_inputs/OneDrive) |
| `_claude_feasibility/external/bea/extracted/CAINC45_*_1969_2022.csv` (52 file) |  | BEA CAINC45 theo bang, 10_build_county_panel đọc (glob 2 chữ cái) |
| `_claude_feasibility/out/02_bank_exposure_group.parquet` |  | farmshare_pre (FS10) |
| `_claude_feasibility/out/07_ffiec_ag_bank_year.parquet` |  | outcome nông nghiệp của panel_v3, P2 (⚠ hỏng, 4.0 CODE_MAP) |
| `_claude_feasibility/out/12_ffiec_ri_rce_bank_year.parquet` | có | lãi suất, tiền gửi (P2; đóng băng ở p2) |
| `CODE_MAP.md` |  | tài liệu hiện hành (bản đồ code, đối chiếu) |
| `FILE_STATUS.md` |  | tài liệu hiện hành (danh sách này) |
| `PAP_v3.md` | có | kế hoạch C1–C5 (đóng băng) |
| `POST_FREEZE_ADDENDUM_v3.md` |  | quy tắc và kết quả E1–E4 (mẫu cân bằng, placebo C3, Bảng B1, CECL) |
| `RESULTS_RQ3_v3.md` |  | báo cáo kết quả v3 mà bài chép số (có lỗi F3-1 ở dòng 39) |
| `fill_pap.py` |  | bằng chứng cho §4.4 'thử nghiệm trên dữ liệu giả cho thấy C1 không thể đạt tương đương ngay cả khi tác động thật bằng 0': sd hoán vị TB của C1 = 0,0247 qua 20 seed giả (R = 99) → cần Δ ≥ 0,0406 > Δ = 0,0129; ghi 12–13/11, commit e1ac4b7 trước đóng băng 13/11 13:35 (điền 0,0247 và câu 'TOST không thể đạt' vào PAP_v3.md §6.2) |
| `freeze_v3.py` |  | RUN_v3.sh gọi (đóng băng và --verify) |
| `hashes_frozen_v3.json` | có | guard_real (_v3_spec.py:194–208) đọc trước mọi lần chạy thật v3, R, B, P2 |
| `out/bank_panel.parquet` |  | symlink tới dữ liệu đầu vào (data_inputs/OneDrive) |
| `out/bank_scales.json` |  | σ nhiệt ngân hàng 234,8 |
| `out/county_panel.parquet` |  | symlink tới dữ liệu đầu vào (data_inputs/OneDrive) |
| `out/county_scales.json` |  | σ nhiệt hạt 234,1 (bài ghi 232,7) |
| `out/results/familyABE.csv` |  | RQ-0 (§5.1), E1 cũ |
| `out/results/familyC.csv` |  | 30_robustness.py:11 đọc (chuỗi tạo '24 trên 26') |
| `out/results/first_stage_usd.json` |  | 21_family_C_D.py:14 đọc (chuỗi 20 → 21 → 30) |
| `out/results/robustness.csv` |  | RQ-0 '24 trên 26' |
| `out/rma_coverage_ratio.csv` | có | mức bảo hiểm 2001–05 (P3, đóng băng ở p3) |
| `rq3_b/RULES_B1_B4.md` | có | quy tắc B1–B4 (đóng băng) |
| `rq3_b/checks_a3.py` |  | tự tương quan 0,07–0,08 (§4.1) |
| `rq3_b/freeze_b.py` |  | tạo hash mà guard_b kiểm |
| `rq3_b/hashes_frozen_b.json` | có | guard_b của run_b đọc |
| `rq3_b/results_fake_s7/` (3 file) |  | bằng chứng cho Phụ lục A và RULES_B1_B4.md:55–56: lần kiểm code bằng outcome hoán vị (--fake 7, R = 20) ngày 21/11 lúc 12:31, trước đóng băng 12:32:25 (giờ VN); b3_trend.json giống hệt bản thật (B3 không dùng outcome, nên kết quả B3 thật đã lộ trước đóng băng); MAIN tái lập θ v3 bản giả |
| `rq3_b/results_fake_s7/jobs/` (46 file) |  | bằng chứng cho Phụ lục A và RULES_B1_B4.md:55–56: lần kiểm code bằng outcome hoán vị (--fake 7, R = 20) ngày 21/11 lúc 12:31, trước đóng băng 12:32:25 (giờ VN); b3_trend.json giống hệt bản thật (B3 không dùng outcome, nên kết quả B3 thật đã lộ trước đóng băng); MAIN tái lập θ v3 bản giả |
| `rq3_b/results_real/a3_autocorr.json` |  | Bảng D3, A3 |
| `rq3_b/results_real/b3_trend.json` |  | Bảng D3, A3 |
| `rq3_b/results_real/b_results.csv` |  | Bảng D3, A3 |
| `rq3_b/results_real/jobs/` (46 file) |  | Bảng D3, A3 |
| `rq3_b/run_b.py` | có | Bảng D3, B1–B4 (§5.6) |
| `rq3_e41/01_extract_cr.py` | có | Call Report 1994–2004 cho mẫu ngoài |
| `rq3_e41/02_check_seam.py` |  | kiểm mối nối 2004 ('khớp tuyệt đối', §5.6) |
| `rq3_e41/03_sod_weights.py` | có | trọng số SOD 1995–2006 |
| `rq3_e41/04_build_panel_ext.py` | có | panel_e41 |
| `rq3_e41/MDRM_MAP.csv` |  | bảng mã MDRM do 01_extract_cr ghi (mẫu ngoài) |
| `rq3_e41/PAP_E41.md` | có | kế hoạch E41 (đóng băng) |
| `rq3_e41/PAP_E41_ADDENDUM.md` | có | quy tắc gộp hai mẫu (Phụ lục A) |
| `rq3_e41/RUN_e41.sh` |  | lệnh chạy E41 |
| `rq3_e41/e41_common.py` | có | hằng số E41 |
| `rq3_e41/freeze_e41.py` |  | tạo hash mà guard_real của run_e41 kiểm |
| `rq3_e41/hashes_frozen_e41.json` | có | guard_real của run_e41 đọc |
| `rq3_e41/out/G_e41.npz` |  | dữ liệu dựng của mẫu ngoài (panel_e41, W, G) |
| `rq3_e41/out/W_e41.npz` |  | dữ liệu dựng của mẫu ngoài (panel_e41, W, G) |
| `rq3_e41/out/check_02.txt` |  | dữ liệu dựng của mẫu ngoài (panel_e41, W, G) |
| `rq3_e41/out/cr_1994_2004.parquet` |  | dữ liệu dựng của mẫu ngoài (panel_e41, W, G) |
| `rq3_e41/out/cr_coverage.csv` |  | dữ liệu dựng của mẫu ngoài (panel_e41, W, G) |
| `rq3_e41/out/cr_parts/cr_1994.parquet` |  | dữ liệu dựng của mẫu ngoài (panel_e41, W, G) |
| `rq3_e41/out/cr_parts/cr_1995.parquet` |  | dữ liệu dựng của mẫu ngoài (panel_e41, W, G) |
| `rq3_e41/out/cr_parts/cr_1996.parquet` |  | dữ liệu dựng của mẫu ngoài (panel_e41, W, G) |
| `rq3_e41/out/cr_parts/cr_1997.parquet` |  | dữ liệu dựng của mẫu ngoài (panel_e41, W, G) |
| `rq3_e41/out/cr_parts/cr_1998.parquet` |  | dữ liệu dựng của mẫu ngoài (panel_e41, W, G) |
| `rq3_e41/out/cr_parts/cr_1999.parquet` |  | dữ liệu dựng của mẫu ngoài (panel_e41, W, G) |
| `rq3_e41/out/cr_parts/cr_2000.parquet` |  | dữ liệu dựng của mẫu ngoài (panel_e41, W, G) |
| `rq3_e41/out/cr_parts/cr_2001.parquet` |  | dữ liệu dựng của mẫu ngoài (panel_e41, W, G) |
| `rq3_e41/out/cr_parts/cr_2002.parquet` |  | dữ liệu dựng của mẫu ngoài (panel_e41, W, G) |
| `rq3_e41/out/cr_parts/cr_2003.parquet` |  | dữ liệu dựng của mẫu ngoài (panel_e41, W, G) |
| `rq3_e41/out/cr_parts/cr_2004.parquet` |  | dữ liệu dựng của mẫu ngoài (panel_e41, W, G) |
| `rq3_e41/out/fw_1995_2006.parquet` |  | dữ liệu dựng của mẫu ngoài (panel_e41, W, G) |
| `rq3_e41/out/hq_1995_2006.parquet` |  | dữ liệu dựng của mẫu ngoài (panel_e41, W, G) |
| `rq3_e41/out/panel_e41.parquet` |  | dữ liệu dựng của mẫu ngoài (panel_e41, W, G) |
| `rq3_e41/out/panel_e41_flow.csv` |  | dữ liệu dựng của mẫu ngoài (panel_e41, W, G) |
| `rq3_e41/pooled_e41.py` |  | gộp hai mẫu (§6.1) |
| `rq3_e41/results_real/check_02.txt` |  | mẫu ngoài, gộp (§5.6, §6.1) |
| `rq3_e41/results_real/cr_coverage.csv` |  | mẫu ngoài, gộp (§5.6, §6.1) |
| `rq3_e41/results_real/e41_results.csv` |  | mẫu ngoài, gộp (§5.6, §6.1) |
| `rq3_e41/results_real/e41_verdicts.md` |  | mẫu ngoài, gộp (§5.6, §6.1) |
| `rq3_e41/results_real/jobs/` (33 file) |  | mẫu ngoài, gộp (§5.6, §6.1) |
| `rq3_e41/results_real/panel_e41_flow.csv` |  | mẫu ngoài, gộp (§5.6, §6.1) |
| `rq3_e41/results_real/pooled_e41.csv` |  | mẫu ngoài, gộp (§5.6, §6.1) |
| `rq3_e41/run_e41.py` | có | mẫu ngoài: C4 0,013, z −2,17 (§5.6) |
| `rq3_explore/G5_coverage_and_interactions.py` |  | [không chắc] có thể là nguồn của bank_coverage_pre (ghi /tmp/g1/bank_coverage.parquet); xếp A theo quy tắc |
| `rq3_explore/bank_coverage_pre.parquet` |  | _v2_build đọc cột cov_dep khi dựng panel (symlink → data_inputs) |
| `rq3_figs/docx_eq/eq2.md` |  | phương trình cho .docx |
| `rq3_figs/docx_eq/fix_docx_eq.py` |  | dựng phương trình cho BAI_BAO_RQ3_v4.docx |
| `rq3_figs/docx_eq/omath1.xml` |  | phương trình cho .docx |
| `rq3_figs/docx_eq/omath2.xml` |  | phương trình cho .docx |
| `rq3_figs/fig1_lp_theo_horizon.jsx` |  | [không chắc] Hình 5.3 |
| `rq3_figs/fig2_tuong_duong_theo_delta.jsx` |  | [không chắc] Hình 6.1 |
| `rq3_figs/make_fig_rows.py` |  | số liệu cho fig1/fig2 (.jsx) |
| `rq3_figs/make_report_figures.py` |  | Hình 3.1, 3.2, 4.1, 5.1, 5.2, 5.4 |
| `rq3_figs/out/figures_numbers.csv` |  | hình của bài và figures_numbers.csv |
| `rq3_figs/out/hinh_3_1_ban_do.png` |  | hình của bài và figures_numbers.csv |
| `rq3_figs/out/hinh_3_2_nhiet_theo_nam.png` |  | hình của bài và figures_numbers.csv |
| `rq3_figs/out/hinh_4_1_cua_so_thong_ke.png` |  | hình của bài và figures_numbers.csv |
| `rq3_figs/out/hinh_5_1_binscatter_rq0.png` |  | hình của bài và figures_numbers.csv |
| `rq3_figs/out/hinh_5_2_hoan_vi.png` |  | hình của bài và figures_numbers.csv |
| `rq3_figs/out/hinh_5_4_bao_hiem.png` |  | hình của bài và figures_numbers.csv |
| `rq3_ins/RESULTS_INS.md` |  | báo cáo bảo hiểm (có số 232,7 sai, F2-6) |
| `rq3_ins/_nhap/ins_offset_check.py` |  | [không chắc] có thể là nguồn của 'tự tương quan nhiệt cấp hạt 0,03' ở Bảng D1 (in ra màn hình) |
| `rq3_ins/ins_offset.py` | có | Bảng D1 (năm t riêng 1,04; E1 cũ 0,217) |
| `rq3_ins/ins_offset_cum.py` | có | tỷ lệ bù 41%, Bảng D1, Hình 5.4 |
| `rq3_ins/results_real/ins_offset.csv` |  | Bảng D1, Hình 5.4 |
| `rq3_ins/results_real/ins_offset_cum.csv` |  | Bảng D1, Hình 5.4 |
| `rq3_p2/.gitignore` |  | cấu hình git của thư mục |
| `rq3_p2/PAP_P2.md` | có | kế hoạch P2 (đóng băng) |
| `rq3_p2/freeze_p2.py` |  | tạo hash mà guard_real của run_p2 kiểm |
| `rq3_p2/hashes_frozen_p2.json` | có | guard_real của run_p2 đọc |
| `rq3_p2/results_fake_s0/jobs/` (2 file) |  | bằng chứng cho §4.5 'thống kê thứ ba (P3) bị bỏ trước khi chạy, vì thử trên dữ liệu giả cho thấy nó gần như chắc chắn không đạt kết luận' (PAP_P2.md:107): sd hoán vị của P3 = 0,024–0,027 ở 6 seed giả (R = 200) → cần Δ ≥ 0,039–0,045 > Δ neo theo C1 = 0,0129; ghi 13/11 20:05–20:11, trước đóng băng P2 21:49 (giờ VN) |
| `rq3_p2/results_fake_s1/jobs/` (2 file) |  | bằng chứng cho §4.5 'thống kê thứ ba (P3) bị bỏ trước khi chạy, vì thử trên dữ liệu giả cho thấy nó gần như chắc chắn không đạt kết luận' (PAP_P2.md:107): sd hoán vị của P3 = 0,024–0,027 ở 6 seed giả (R = 200) → cần Δ ≥ 0,039–0,045 > Δ neo theo C1 = 0,0129; ghi 13/11 20:05–20:11, trước đóng băng P2 21:49 (giờ VN) |
| `rq3_p2/results_fake_s2/jobs/` (2 file) |  | bằng chứng cho §4.5 'thống kê thứ ba (P3) bị bỏ trước khi chạy, vì thử trên dữ liệu giả cho thấy nó gần như chắc chắn không đạt kết luận' (PAP_P2.md:107): sd hoán vị của P3 = 0,024–0,027 ở 6 seed giả (R = 200) → cần Δ ≥ 0,039–0,045 > Δ neo theo C1 = 0,0129; ghi 13/11 20:05–20:11, trước đóng băng P2 21:49 (giờ VN) |
| `rq3_p2/results_fake_s3/jobs/` (2 file) |  | bằng chứng cho §4.5 'thống kê thứ ba (P3) bị bỏ trước khi chạy, vì thử trên dữ liệu giả cho thấy nó gần như chắc chắn không đạt kết luận' (PAP_P2.md:107): sd hoán vị của P3 = 0,024–0,027 ở 6 seed giả (R = 200) → cần Δ ≥ 0,039–0,045 > Δ neo theo C1 = 0,0129; ghi 13/11 20:05–20:11, trước đóng băng P2 21:49 (giờ VN) |
| `rq3_p2/results_fake_s4/jobs/` (2 file) |  | bằng chứng cho §4.5 'thống kê thứ ba (P3) bị bỏ trước khi chạy, vì thử trên dữ liệu giả cho thấy nó gần như chắc chắn không đạt kết luận' (PAP_P2.md:107): sd hoán vị của P3 = 0,024–0,027 ở 6 seed giả (R = 200) → cần Δ ≥ 0,039–0,045 > Δ neo theo C1 = 0,0129; ghi 13/11 20:05–20:11, trước đóng băng P2 21:49 (giờ VN) |
| `rq3_p2/results_fake_s5/jobs/` (2 file) |  | bằng chứng cho §4.5 'thống kê thứ ba (P3) bị bỏ trước khi chạy, vì thử trên dữ liệu giả cho thấy nó gần như chắc chắn không đạt kết luận' (PAP_P2.md:107): sd hoán vị của P3 = 0,024–0,027 ở 6 seed giả (R = 200) → cần Δ ≥ 0,039–0,045 > Δ neo theo C1 = 0,0129; ghi 13/11 20:05–20:11, trước đóng băng P2 21:49 (giờ VN) |
| `rq3_p2/results_real/jobs/` (13 file) |  | Bảng 5.2 |
| `rq3_p2/results_real/p2_results.csv` |  | Bảng 5.2 |
| `rq3_p2/run_p2.py` | có | Bảng 5.2 (P1, P2), §5.4 tiền gửi; panel() dùng lại ở P3, rob |
| `rq3_p2/sesoi_p2.json` | có | Δ lãi suất 0,068, nợ xấu 0,057 |
| `rq3_p3/.gitignore` |  | cấu hình git của thư mục |
| `rq3_p3/PAP_P3.md` | có | kế hoạch P3 (đóng băng) |
| `rq3_p3/freeze_p3.py` |  | tạo hash mà guard_real của run_p3 kiểm |
| `rq3_p3/hashes_frozen_p3.json` | có | guard_real của run_p3 đọc |
| `rq3_p3/results_real/jobs/` (6 file) |  | Bảng 5.3 |
| `rq3_p3/results_real/p3_results.csv` |  | Bảng 5.3 |
| `rq3_p3/run_p3.py` | có | Bảng 5.3; panel() dùng lại ở rob |
| `rq3_rep/RESULTS_REP.md` |  | báo cáo tái lập |
| `rq3_rep/rep_pyfixest.py` | có | tái lập pyfixest 2e−12 (Phụ lục A, D2) |
| `rq3_rep/results_real/rep_pyfixest.csv` |  | tái lập pyfixest |
| `rq3_rob/RULES_R1_R7.md` | có | quy tắc R1–R7 (đóng băng) |
| `rq3_rob/RULES_R8_R12.md` | có | quy tắc R8–R12 (đóng băng) |
| `rq3_rob/RUN_rob.sh` |  | lệnh chạy R1–R12 và checks_d |
| `rq3_rob/checks_d.py` |  | Bảng 3.1 (D33b), 8,7%, SD 0,21, E46 |
| `rq3_rob/checks_e.py` | có | so với lợi nhuận (§6.1) |
| `rq3_rob/final_numbers.py` |  | Bảng 6.1 |
| `rq3_rob/freeze_rob.py` |  | tạo hash mà guard_real của run_rob kiểm |
| `rq3_rob/hashes_frozen_rob.json` | có | guard_real của run_rob đọc |
| `rq3_rob/results_real/checks_d.json` |  | Bảng 3.1, 5.4, 6.1, D2 |
| `rq3_rob/results_real/checks_e.json` |  | Bảng 3.1, 5.4, 6.1, D2 |
| `rq3_rob/results_real/final_numbers.csv` |  | Bảng 3.1, 5.4, 6.1, D2 |
| `rq3_rob/results_real/final_numbers_note.json` |  | Bảng 3.1, 5.4, 6.1, D2 |
| `rq3_rob/results_real/jobs/` (323 file) |  | Bảng 3.1, 5.4, 6.1, D2 |
| `rq3_rob/results_real/rob_results.csv` |  | Bảng 3.1, 5.4, 6.1, D2 |
| `rq3_rob/results_real/rob_verdicts.md` |  | Bảng 3.1, 5.4, 6.1, D2 |
| `rq3_rob/run_rob.py` | có | Bảng 5.4, D2 (R1–R12), first stage −0,094 |
| `rq3_v2/10_run_rq3_v2.py` | có | số v2 bài trích ở §4.5, §5.4: thanh khoản 0,178; dự phòng −0,0019 |
| `rq3_v2/_v2_build.py` | có | dựng 145 cột v2 của panel_v3 (FS10, z, controls) |
| `rq3_v2/_v2_ri.py` | có | build_W, perm_heat, draw_pi: mọi hoán vị |
| `rq3_v2/_v2_spec.py` | có | LIN, year_ints, winsor: đặc tả của mọi thống kê |
| `rq3_v2/out/panel_v2.parquet` |  | qa_v3.py so 145 cột v2 với panel_v3 (nghiệm thu dữ liệu) |
| `rq3_v2/results/primary_ri_results.csv` |  | nguồn của 0,178 và −0,0019 (§4.5, §5.4) |
| `rq3_v3/DATA_DICTIONARY_v3.md` |  | tài liệu hiện hành của v3 |
| `rq3_v3/QA_REPORT_v3.md` |  | tài liệu hiện hành của v3 |
| `rq3_v3/README_v3.md` |  | tài liệu hiện hành của v3 |
| `rq3_v3/RUN_v3.sh` |  | lệnh chạy chuỗi v3 |
| `rq3_v3/_v3_spec.py` | có | đặc tả, mẫu, V3Design, guard_real: C1–C5 và mọi nhánh |
| `rq3_v3/build_v3.py` | có | panel_v3.parquet; lookup() cho P2, explore, sesoi |
| `rq3_v3/data/build_drought.py` | có | hạn hán (R1, §3.2) |
| `rq3_v3/data/codebook_v3.csv` | có | mã Call Report của Bảng 3.1 |
| `rq3_v3/data/fetch_usdm.py` | có | tải USDM cho hạn hán |
| `rq3_v3/data/make_codebook.py` | có | codebook_v3.csv (mã Bảng 3.1) |
| `rq3_v3/explore_v3.py` |  | mẫu cân bằng, chẩn đoán placebo C3, CECL (§5.7, D2), Bảng B1 |
| `rq3_v3/out` |  | symlink tới dữ liệu đầu vào (data_inputs/OneDrive) |
| `rq3_v3/qa/attrition.csv` |  | nghiệm thu panel, tương quan nhiệt–hạn hán (§3.2) |
| `rq3_v3/qa/coverage_by_farmshare.csv` |  | nghiệm thu panel, tương quan nhiệt–hạn hán (§3.2) |
| `rq3_v3/qa/heat_drought_corr.csv` |  | nghiệm thu panel, tương quan nhiệt–hạn hán (§3.2) |
| `rq3_v3/qa/heat_drought_corr_by_year.csv` |  | nghiệm thu panel, tương quan nhiệt–hạn hán (§3.2) |
| `rq3_v3/qa/obs_C2_cecl_window.csv` |  | nghiệm thu panel, tương quan nhiệt–hạn hán (§3.2) |
| `rq3_v3/qa/obs_by_outcome_h.csv` |  | nghiệm thu panel, tương quan nhiệt–hạn hán (§3.2) |
| `rq3_v3/qa/outcome_describe.csv` |  | nghiệm thu panel, tương quan nhiệt–hạn hán (§3.2) |
| `rq3_v3/qa/qa_summary.json` |  | nghiệm thu panel, tương quan nhiệt–hạn hán (§3.2) |
| `rq3_v3/qa_v3.py` |  | tương quan nhiệt–hạn hán 0,38/0,55 (§3.2); nghiệm thu panel |
| `rq3_v3/results_explore/e3_wy.csv` |  | E1–E4, Bảng B1; jobs/ được wy_e3.py đọc |
| `rq3_v3/results_explore/explore_results.csv` |  | E1–E4, Bảng B1; jobs/ được wy_e3.py đọc |
| `rq3_v3/results_explore/jobs/` (37 file) |  | E1–E4, Bảng B1; jobs/ được wy_e3.py đọc |
| `rq3_v3/results_fake_s7/` (1 file) |  | bằng chứng cho RULES_B1_B4.md:55 và Phụ lục A ('code được kiểm bằng biến kết quả hoán vị'): run_b.py --fake 7 so MAIN với θ v3 bản giả trong file này (sai khác ≤ 1,9e−15) |
| `rq3_v3/results_real/collect_summary.json` |  | Bảng 5.1, C1, 5.4; jobs/ được collect đọc lại; mtime là bằng chứng mốc đóng băng (F4-1) |
| `rq3_v3/results_real/designs.csv` |  | Bảng 5.1, C1, 5.4; jobs/ được collect đọc lại; mtime là bằng chứng mốc đóng băng (F4-1) |
| `rq3_v3/results_real/jobs/` (145 file) |  | Bảng 5.1, C1, 5.4; jobs/ được collect đọc lại; mtime là bằng chứng mốc đóng băng (F4-1) |
| `rq3_v3/results_real/perm_theta.npz` |  | Bảng 5.1, C1, 5.4; jobs/ được collect đọc lại; mtime là bằng chứng mốc đóng băng (F4-1) |
| `rq3_v3/results_real/v3_confirmatory.csv` |  | Bảng 5.1, C1, 5.4; jobs/ được collect đọc lại; mtime là bằng chứng mốc đóng băng (F4-1) |
| `rq3_v3/results_real/v3_lp_long.csv` |  | Bảng 5.1, C1, 5.4; jobs/ được collect đọc lại; mtime là bằng chứng mốc đóng băng (F4-1) |
| `rq3_v3/results_real/v3_robust.csv` |  | Bảng 5.1, C1, 5.4; jobs/ được collect đọc lại; mtime là bằng chứng mốc đóng băng (F4-1) |
| `rq3_v3/results_real_dr/collect_summary.json` |  | R1 hạn hán (Bảng 5.4) |
| `rq3_v3/results_real_dr/designs.csv` |  | R1 hạn hán (Bảng 5.4) |
| `rq3_v3/results_real_dr/jobs/` (12 file) |  | R1 hạn hán (Bảng 5.4) |
| `rq3_v3/results_real_dr/perm_theta.npz` |  | R1 hạn hán (Bảng 5.4) |
| `rq3_v3/results_real_dr/v3_confirmatory.csv` |  | R1 hạn hán (Bảng 5.4) |
| `rq3_v3/results_real_dr/v3_lp_long.csv` |  | R1 hạn hán (Bảng 5.4) |
| `rq3_v3/results_real_dr/v3_robust.csv` |  | R1 hạn hán (Bảng 5.4) |
| `rq3_v3/results_sizetest/mde_from_size.json` |  | bằng chứng cho §4.4 'thử nghiệm trên dữ liệu giả cho thấy C1 không thể đạt tương đương ngay cả khi tác động thật bằng 0': sd hoán vị TB của C1 = 0,0247 qua 20 seed giả (R = 99) → cần Δ ≥ 0,0406 > Δ = 0,0129; ghi 12–13/11, commit e1ac4b7 trước đóng băng 13/11 13:35 |
| `rq3_v3/results_sizetest/report.json` |  | bằng chứng cho §4.4 'thử nghiệm trên dữ liệu giả cho thấy C1 không thể đạt tương đương ngay cả khi tác động thật bằng 0': sd hoán vị TB của C1 = 0,0247 qua 20 seed giả (R = 99) → cần Δ ≥ 0,0406 > Δ = 0,0129; ghi 12–13/11, commit e1ac4b7 trước đóng băng 13/11 13:35 |
| `rq3_v3/results_sizetest/size_by_seed.csv` |  | bằng chứng cho §4.4 'thử nghiệm trên dữ liệu giả cho thấy C1 không thể đạt tương đương ngay cả khi tác động thật bằng 0': sd hoán vị TB của C1 = 0,0247 qua 20 seed giả (R = 99) → cần Δ ≥ 0,0406 > Δ = 0,0129; ghi 12–13/11, commit e1ac4b7 trước đóng băng 13/11 13:35 |
| `rq3_v3/results_sizetest/size_seed*.json` (20 file) |  | bằng chứng cho §4.4 'thử nghiệm trên dữ liệu giả cho thấy C1 không thể đạt tương đương ngay cả khi tác động thật bằng 0': sd hoán vị TB của C1 = 0,0247 qua 20 seed giả (R = 99) → cần Δ ≥ 0,0406 > Δ = 0,0129; ghi 12–13/11, commit e1ac4b7 trước đóng băng 13/11 13:35 |
| `rq3_v3/run_v3.py` | có | Bảng 5.1, C1, 5.4 (R1–R4), placebo, hao hụt, Hình 5.2/5.3 |
| `rq3_v3/sesoi_v3.json` | có | Δ của C1–C5 (Bảng 4.2, 5.1, 6.1) |
| `rq3_v3/sesoi_v3.py` | có | Δ (Bảng 4.2) |
| `rq3_v3/sizetest_v3.py` |  | bằng chứng cho §4.4 'thử nghiệm trên dữ liệu giả cho thấy C1 không thể đạt tương đương ngay cả khi tác động thật bằng 0': sd hoán vị TB của C1 = 0,0247 qua 20 seed giả (R = 99) → cần Δ ≥ 0,0406 > Δ = 0,0129; ghi 12–13/11, commit e1ac4b7 trước đóng băng 13/11 13:35 (script tạo) |
| `rq3_v3/wy_e3.py` |  | p Westfall–Young của Bảng B1 |
| `scripts/03_download_rma.py` | có | tải RMA thô → 10_process_rma (chuỗi dữ liệu bảo hiểm: Bảng 5.3, D1) |
| `scripts/10_build_county_panel.py` | có | county_panel.parquet → RQ-0, Hình 5.1, R1, Bảng D1 |
| `scripts/10_process_rma.py` | có | rma_county_year, rma_coverage_ratio → county_panel, P3 (Bảng 5.3), D1 |
| `scripts/11_build_bank_panel.py` | có | bank_panel.parquet, bank_scales.json (σ 234,8) → panel_v3 → mọi kết quả ngân hàng |
| `scripts/20_family_A_B_E.py` | có | RQ-0: −0,125, −11,7%, hai nửa (out/results/familyABE.csv) |
| `scripts/21_family_C_D.py` | có | tạo out/results/familyC.csv mà 30_robustness.py:11 đọc (cột sesoi_y cho họ C); cần để 30_robustness chạy được, dù dòng RQ-0 không dùng giá trị này |
| `scripts/30_robustness.py` | có | RQ-0 '24 trên 26 đặc tả' (out/results/robustness.csv) |
| `scripts/_pap_common.py` | có | module dùng chung (absorb, Conley, đường dẫn): mọi kết quả v1/v2/v3 và nhánh |
| `scripts/_pap_est.py` | có | fit_lp, bank_frame, dữ liệu giả: mọi hồi quy v1/v3, RQ-0, ins, rep |
| `scripts/run_all.py` | có | lệnh chạy chuỗi v1 (gọi 10_process_rma, 10/11_build, 20, 30 …) |
| `_drive_latest` |  | symlink tới dữ liệu đầu vào (data_inputs/OneDrive) |
| `data_external` |  | symlink tới dữ liệu đầu vào (data_inputs/OneDrive) |
| `requirements.txt` |  | môi trường Python |
| `setup_paths.ps1` |  | như setup_paths.sh (Windows) |
| `setup_paths.sh` |  | tạo ~/mnt và symlink dữ liệu mà code đóng băng cần |
| `verify_data.py` |  | kiểm MANIFEST dữ liệu |
| `verify_hashes.py` |  | RUN_v3.sh gọi (kiểm hash) |

## 5. Nhóm B — đóng băng, không dùng (không di chuyển)

| File | Vì sao |
|---|---|
| `_claude_eda/PRE_ANALYSIS_PLAN_v1.docx` | đóng băng (hashes_frozen.json) |
| `_claude_eda/PRE_ANALYSIS_PLAN_v1.md` | đóng băng (hashes_frozen.json) |
| `PAP_v2.1.md` | đóng băng (hashes_frozen_v21.json) |
| `PAP_v2.2.md` | đóng băng (hashes_frozen_v22.json) |
| `PAP_v2.3.md` | đóng băng (hashes_frozen_v23.json) |
| `PAP_v2.4.md` | đóng băng (hashes_frozen_v24.json) |
| `PAP_v2.md` | đóng băng (hashes_frozen_v2.json) |
| `hashes_frozen.json` | đóng băng (dấu vết đóng băng) |
| `hashes_frozen_v2.json` | đóng băng (dấu vết đóng băng) |
| `hashes_frozen_v21.json` | đóng băng (dấu vết đóng băng) |
| `hashes_frozen_v22.json` | đóng băng (dấu vết đóng băng) |
| `hashes_frozen_v23.json` | đóng băng (dấu vết đóng băng) |
| `hashes_frozen_v24.json` | đóng băng (dấu vết đóng băng) |
| `hashes_v22_fix1.json` | đóng băng (dấu vết đóng băng) |
| `rq3_e41/FROZEN_AT_E41.txt` | đóng băng (dấu vết đóng băng) |
| `rq3_p2/FROZEN_AT_P2.txt` | đóng băng (dấu vết đóng băng) |
| `rq3_p3/FROZEN_AT_P3.txt` | đóng băng (dấu vết đóng băng) |
| `rq3_rob/FROZEN_AT_ROB.txt` | đóng băng (dấu vết đóng băng) |
| `rq3_rob/RULES_R1_R7.sha256` | đóng băng (dấu vết đóng băng) |
| `rq3_rob/RULES_R8_R12.sha256` | đóng băng (dấu vết đóng băng) |
| `rq3_v2/T0_checks.py` | đóng băng (hashes_frozen_v2.json) |
| `rq3_v2/T1_time_and_placebo.py` | đóng băng (hashes_frozen_v2.json) |
| `rq3_v2/T2_lead_corr.py` | đóng băng (hashes_frozen_v2.json) |
| `rq3_v2/T3_size_yearperm.py` | đóng băng (hashes_frozen_v2.json) |
| `rq3_v2/T4_variants_perm.py` | đóng băng (hashes_frozen_v2.json) |
| `rq3_v2/T5_perm_infra.py` | đóng băng (hashes_frozen_v2.json) |
| `rq3_v2/T6_ri_mde.py` | đóng băng (hashes_frozen_v2.json) |
| `rq3_v2/_v2_fast.py` | đóng băng (hashes_frozen_v2.json, hashes_frozen_v21.json) |
| `rq3_v21/_v21.py` | đóng băng (hashes_frozen_v21.json) |
| `rq3_v22/run_v22.py` | đóng băng (hashes_frozen_v22.json, hashes_v22_fix1.json) |
| `rq3_v23/_v23.py` | đóng băng (hashes_frozen_v23.json) |
| `rq3_v24/_v24.py` | đóng băng (hashes_frozen_v24.json) |
| `scripts/01_verify_rcc_coverage.py` | đóng băng (hashes_frozen.json) |
| `scripts/02_conley_validate.py` | đóng băng (hashes_frozen.json) |
| `scripts/15_mde.py` | đóng băng (hashes_frozen.json) |
| `scripts/16_size_check.py` | đóng băng (hashes_frozen.json) |
| `scripts/22_pass_through.py` | đóng băng (hashes_frozen.json) |
| `scripts/23_H5.py` | đóng băng (hashes_frozen.json) |
| `scripts/24_failures.py` | đóng băng (hashes_frozen.json) |
| `scripts/40_multiple_testing.py` | đóng băng (hashes_frozen.json) |
| `scripts/50_tables_figures.py` | đóng băng (hashes_frozen.json) |
| `scripts/61_check_report_numbers.py` | đóng băng (hashes_frozen.json) |

## 6. Nhóm C — lịch sử (có thể chuyển vào `_archive/`)

Gom theo thư mục.

| Thư mục | Số file | File | Ghi chú |
|---|---|---|---|
| `(gốc repo)` | 2 | `DECISIONS.md`, `HANDOFF_v3.md` | nhật ký quyết định và bàn giao trước v3 |
| `_claude_feasibility/external/bea/extracted` | 8 | `CAINC45_CSA_1969_2022.csv`, `CAINC45_MDIV_1969_2022.csv`, `CAINC45_MIC_1969_2022.csv`, `CAINC45_MSA_1969_2022.csv`, `CAINC45_PORT_1969_2022.csv`, `CAINC45__ALL_AREAS_1969_2022.csv`, `CAINC45__Footnotes.html`, `CAINC45__definition.xml` | file BEA không phải theo bang; code không đọc (giữ nguyên gói nếu muốn) |
| `_claude_pap` | 13 | `FREEZE_NOTE.md`, `HANDOFF_COWORK.md`, `POST_FREEZE_ADDENDUM.md`, `RESULTS_REPORT.md`, `RESULTS_RQ3_v2.md`, `freeze.py`, `freeze_v2.py`, `freeze_v21.py`, `freeze_v22.py`, `freeze_v23.py`, `freeze_v24.py`, `run_log.md`, `specs_run.csv` | tài liệu và nhật ký v1/v2, script đóng băng các vòng cũ, specs_run.csv của v1 |
| `out` | 15 | `01_rcc_coverage_by_size.csv`, `01_rcc_coverage_by_year.csv`, `02_conley_validation.csv`, `bank_sample_flow.csv`, `county_sample_flow.csv`, `mde_table.csv`, `report_number_check.csv`, `rma_cause_codes.csv`, `rma_crosscheck_col_vs_sob.csv`, `rma_dropped_other_counties.csv`, `run_all_real.txt`, `run_all_real2.txt`, `size_check.csv`, `size_check_stdout.txt`, `specs_run_run1.csv` | phụ phẩm của chuỗi v1 không dùng trong bài (đếm mẫu, MDE, log) |
| `out/results` | 7 | `H3_decision.json`, `H5.csv`, `failures.csv`, `familyD.csv`, `numbers_registry.json`, `pass_through.csv`, `romano_wolf.csv` | kết quả v1 họ C, D, H5, … không có trong bài v4 |
| `out/results/tables` | 26 | `T01_sample_flow_bank.csv`, `T01_sample_flow_bank.md`, `T01_sample_flow_county.csv`, `T01_sample_flow_county.md`, `T02_family_A_B_E.csv`, `T02_family_A_B_E.md`, `T03_family_C_main.csv`, `T03_family_C_main.md`, `T03b_family_C_three_columns.csv`, `T03b_family_C_three_columns.md`, `T04_family_D.csv`, `T04_family_D.md`, `T05_pass_through.csv`, `T05_pass_through.md`, `T06_H5.csv`, `T06_H5.md`, `T07_failures.csv`, `T07_failures.md`, `T08_robustness_summary.csv`, `T08_robustness_summary.md`, `T08b_robustness_full.csv`, `T08b_robustness_full.md`, `T09_romano_wolf.csv`, `T09_romano_wolf.md`, `T10_mde.csv`, `T10_mde.md` | bảng của báo cáo v1 |
| `out/results_post_freeze` | 1 | `E_by_crop.csv` | thăm dò sau đóng băng v1 |
| `out/results_run1` | 11 | `H3_decision.json`, `H5.csv`, `failures.csv`, `familyABE.csv`, `familyC.csv`, `familyD.csv`, `first_stage_usd.json`, `numbers_registry.json`, `pass_through.csv`, `robustness.csv`, `romano_wolf.csv` | lần chạy v1 trước |
| `out/results_run1/tables` | 26 | `T01_sample_flow_bank.csv`, `T01_sample_flow_bank.md`, `T01_sample_flow_county.csv`, `T01_sample_flow_county.md`, `T02_family_A_B_E.csv`, `T02_family_A_B_E.md`, `T03_family_C_main.csv`, `T03_family_C_main.md`, `T03b_family_C_three_columns.csv`, `T03b_family_C_three_columns.md`, `T04_family_D.csv`, `T04_family_D.md`, `T05_pass_through.csv`, `T05_pass_through.md`, `T06_H5.csv`, `T06_H5.md`, `T07_failures.csv`, `T07_failures.md`, `T08_robustness_summary.csv`, `T08_robustness_summary.md`, `T08b_robustness_full.csv`, `T08b_robustness_full.md`, `T09_romano_wolf.csv`, `T09_romano_wolf.md`, `T10_mde.csv`, `T10_mde.md` | lần chạy v1 trước |
| `rq3_b/results_real` | 3 | `b3.log`, `collect.log`, `est.log` | nhật ký của lần chạy thật (không tạo số) |
| `rq3_e41` | 1 | `e42_overlap_state.py` | E42 (chồng lấn bão), không có trong bài v4 |
| `rq3_e41/results_real` | 4 | `collect_log.txt`, `log_w0.txt`, `log_w1.txt`, `log_w2.txt` | nhật ký của lần chạy thật (không tạo số) |
| `rq3_explore` | 16 | `DESIGN_B_DRAFT.md`, `G1_mde_rq3.csv`, `G1_mde_rq3.py`, `G2_E1_decomposition.csv`, `G2_E1_decomposition.py`, `G2b_ratio_bootstrap.py`, `G2b_ratio_bootstrap_output.txt`, `G3_allowance_mde.csv`, `G3_allowance_mde.py`, `G4_shock_baseline.py`, `G4_shock_baseline_output.txt`, `G5_interaction_mde.csv`, `G5_output.txt`, `GB_doseresponse_diag.py`, `GB_doseresponse_mde.csv`, `README.md` | thăm dò trước PAP v2 (G1–G5, GB) |
| `rq3_ins/_nhap` | 3 | `ins_offset_cum_v0.csv`, `ins_offset_govpay.csv`, `ins_offset_govpay.py` | bản nháp, đã thay bằng ins_offset_cum.py |
| `rq3_p2` | 2 | `patch_p2.py`, `size_p2.py` | patch_p2.py đã áp vào run_p2.py; size_p2.py kiểm kích cỡ trên dữ liệu giả |
| `rq3_rep/results_real` | 1 | `rep_pyfixest_log.txt` | nhật ký của lần chạy thật (không tạo số) |
| `rq3_rob` | 1 | `NOTES_LIT_2026-11-15.md` | ghi chú đọc tài liệu |
| `rq3_rob/results_real` | 5 | `checks_log.txt`, `collect_log.txt`, `log_w0.txt`, `log_w1.txt`, `log_w2.txt` | nhật ký của lần chạy thật (không tạo số) |
| `rq3_v2/out` | 70 | `DECISIONS_backup_before_v2.md`, `T0_checks_output.txt`, `T1_placebo_lead.csv`, `T1_stdout.txt`, `T3_S_prov_cum_h0_0.txt`, `T3_S_prov_cum_h0_0_301.txt`, `T3_S_prov_cum_h0_0_311.csv`, `T3_S_prov_cum_h0_0_311.txt`, `T3_dALLOW_h0_1.txt`, `T3_dALLOW_h0_1_101.txt`, `T3_dALLOW_h0_1_102.txt`, `T3_dALLOW_h0_1_111.csv`, `T3_dALLOW_h0_1_111.txt`, `T3_dALLOW_h0_1_112.csv`, `T3_dALLOW_h0_1_112.txt`, `T3_dLIQ_h0_0.txt`, `T3_dLIQ_h0_0_201.txt`, `T3_dLIQ_h0_0_211.csv`, `T3_dLIQ_h0_0_211.txt`, `T4_v0.txt`, `T4_v1.txt`, `T4_v2.txt`, `T6_a.txt`, `T6_b.txt`, `T6_c.txt`, `T6_d.txt`, `dl_dAGP.txt`, `dl_dLIQ.txt`, `dl_dLOAN.txt`, `dry_w0.txt`, `dry_w1.txt`, `dry_w2.txt`, `dry_w3.txt`, `e_w0.txt`, `e_w1.txt`, `e_w2.txt`, `e_w3.txt`, `eri_dAGP.txt`, `eri_dDEP.txt`, `eri_dLOAN.txt`, `eri_dNONAG.txt`, `p_0.txt`, `p_1.txt`, `p_2.txt`, `p_3.txt`, `pd_0_dALLOW_cond.txt`, `pd_0_dLIQ.txt`, `pd_0_prov.txt`, `pd_0_prov_cond.txt`, `pd_1_dALLOW_cond.txt`, `pd_1_dLIQ.txt`, `pd_1_prov_cond.txt`, `pd_2_dALLOW_cond.txt`, `pd_2_dLIQ.txt`, `pd_2_prov_cond.txt`, `pending.txt`, `real_w0.txt`, `real_w1.txt`, `real_w2.txt`, `real_w3.txt`, `rpd_0_dLIQ.txt`, `rpd_0_prov_cond.txt`, `rpd_0a.txt`, `rpd_1_dALLOW_cond.txt`, `rpd_1_dLIQ.txt`, `rpd_1_dallow.txt`, `rpd_1_prov_cond.txt`, `rpd_2_dALLOW_cond.txt`, `rpd_2_dLIQ.txt`, `rpd_2_prov_cond.txt` | output và log của T0–T6, thăm dò v2 |
| `rq3_v2/results` | 3 | `prep_log.txt`, `specs_run_v2.csv`, `table1_descriptives.csv` | phụ phẩm của lần chạy v2 |
| `rq3_v21` | 9 | `DECISIONS_backup_before_v21.md`, `r1.txt`, `r2.txt`, `r3.txt`, `r4.txt`, `ri0.txt`, `ri1.txt`, `ri2.txt`, `ri3.txt` | log và kết quả các vòng v2.1–v2.4 |
| `rq3_v21/results` | 2 | `specs_run_v21.csv`, `v21_ri_results.csv` | log và kết quả các vòng v2.1–v2.4 |
| `rq3_v22/results` | 2 | `district_heat.csv`, `v22_results.csv` | log và kết quả các vòng v2.1–v2.4 |
| `rq3_v23` | 6 | `r0.txt`, `r1.txt`, `r2.txt`, `w0.txt`, `w1.txt`, `w2.txt` | log và kết quả các vòng v2.1–v2.4 |
| `rq3_v23/results` | 2 | `specs_run_v23.csv`, `v23_ri_results.csv` | log và kết quả các vòng v2.1–v2.4 |
| `rq3_v24` | 7 | `county_check.py`, `r0.txt`, `r1.txt`, `r2.txt`, `w0.txt`, `w1.txt`, `w2.txt` | log và kết quả các vòng v2.1–v2.4 |
| `rq3_v24/results` | 3 | `county_check.csv`, `specs_run_v24.csv`, `v24_ri_results.csv` | log và kết quả các vòng v2.1–v2.4 |
| `rq3_v2_explore` | 5 | `E2_distlag.py`, `E_results_long.csv`, `E_ri.py`, `E_run.py`, `README.md` | thăm dò sau PAP v2 |
| `scripts` | 1 | `70_post_freeze_E_by_crop.py` | thăm dò sau đóng băng v1, không đóng băng |
| `docs` | 6 | `PAP_v2.1.md`, `PAP_v2.2.md`, `PAP_v2.3.md`, `PAP_v2.4.md`, `PAP_v2.md`, `RESULTS_RQ3_v2.md` | bản sao tài liệu v2 |

## 7. Nhóm D — rác (có thể xoá)

| Thư mục / mẫu | Số file | Loại |
|---|---|---|
| `out/results_fake/` | 37 | chạy thử trên dữ liệu giả |
| `out/run_all_fake.txt` | 1 | chạy thử trên dữ liệu giả |
| `rq3_b/results_real/DONE` | 1 | file đánh dấu đã chạy xong |
| `rq3_e41/__pycache__/` | 2 | bộ đệm Python / file hệ thống |
| `rq3_e41/results_fake_s1/` | 2 | chạy thử trên dữ liệu giả |
| `rq3_e41/results_fake_s1/jobs/` | 33 | chạy thử trên dữ liệu giả |
| `rq3_figs/__pycache__/` | 1 | bộ đệm Python / file hệ thống |
| `rq3_p2/__pycache__/` | 2 | bộ đệm Python / file hệ thống |
| `rq3_p2/fake0_w0.log` | 1 | log chạy thử dữ liệu giả |
| `rq3_p2/fake0_w1.log` | 1 | log chạy thử dữ liệu giả |
| `rq3_p2/results_fake_s0/jobs/` | 11 | chạy thử trên dữ liệu giả |
| `rq3_p2/results_fake_s0/` | 1 | chạy thử trên dữ liệu giả |
| `rq3_p2/results_fake_s1/jobs/` | 11 | chạy thử trên dữ liệu giả |
| `rq3_p2/results_fake_s1/` | 1 | chạy thử trên dữ liệu giả |
| `rq3_p2/results_fake_s10/jobs/` | 13 | chạy thử trên dữ liệu giả |
| `rq3_p2/results_fake_s10/` | 1 | chạy thử trên dữ liệu giả |
| `rq3_p2/results_fake_s11/jobs/` | 13 | chạy thử trên dữ liệu giả |
| `rq3_p2/results_fake_s11/` | 1 | chạy thử trên dữ liệu giả |
| `rq3_p2/results_fake_s12/jobs/` | 13 | chạy thử trên dữ liệu giả |
| `rq3_p2/results_fake_s12/` | 1 | chạy thử trên dữ liệu giả |
| `rq3_p2/results_fake_s13/jobs/` | 9 | chạy thử trên dữ liệu giả |
| `rq3_p2/results_fake_s13/` | 1 | chạy thử trên dữ liệu giả |
| `rq3_p2/results_fake_s2/jobs/` | 11 | chạy thử trên dữ liệu giả |
| `rq3_p2/results_fake_s2/` | 1 | chạy thử trên dữ liệu giả |
| `rq3_p2/results_fake_s3/jobs/` | 11 | chạy thử trên dữ liệu giả |
| `rq3_p2/results_fake_s3/` | 1 | chạy thử trên dữ liệu giả |
| `rq3_p2/results_fake_s4/jobs/` | 11 | chạy thử trên dữ liệu giả |
| `rq3_p2/results_fake_s4/` | 1 | chạy thử trên dữ liệu giả |
| `rq3_p2/results_fake_s5/jobs/` | 13 | chạy thử trên dữ liệu giả |
| `rq3_p2/results_fake_s5/` | 1 | chạy thử trên dữ liệu giả |
| `rq3_p2/results_fake_s6/jobs/` | 13 | chạy thử trên dữ liệu giả |
| `rq3_p2/results_fake_s6/` | 1 | chạy thử trên dữ liệu giả |
| `rq3_p2/results_fake_s7/jobs/` | 13 | chạy thử trên dữ liệu giả |
| `rq3_p2/results_fake_s7/` | 1 | chạy thử trên dữ liệu giả |
| `rq3_p2/results_fake_s8/jobs/` | 13 | chạy thử trên dữ liệu giả |
| `rq3_p2/results_fake_s8/` | 1 | chạy thử trên dữ liệu giả |
| `rq3_p2/results_fake_s9/jobs/` | 13 | chạy thử trên dữ liệu giả |
| `rq3_p2/results_fake_s9/` | 1 | chạy thử trên dữ liệu giả |
| `rq3_p3/__pycache__/` | 2 | bộ đệm Python / file hệ thống |
| `rq3_p3/results_fake_s0/jobs/` | 6 | chạy thử trên dữ liệu giả |
| `rq3_p3/results_fake_s0/` | 1 | chạy thử trên dữ liệu giả |
| `rq3_p3/results_fake_s1/jobs/` | 6 | chạy thử trên dữ liệu giả |
| `rq3_p3/results_fake_s1/` | 1 | chạy thử trên dữ liệu giả |
| `rq3_p3/results_fake_s2/jobs/` | 6 | chạy thử trên dữ liệu giả |
| `rq3_p3/results_fake_s2/` | 1 | chạy thử trên dữ liệu giả |
| `rq3_p3/results_fake_s3/jobs/` | 6 | chạy thử trên dữ liệu giả |
| `rq3_p3/results_fake_s3/` | 1 | chạy thử trên dữ liệu giả |
| `rq3_p3/results_fake_s4/jobs/` | 6 | chạy thử trên dữ liệu giả |
| `rq3_p3/results_fake_s4/` | 1 | chạy thử trên dữ liệu giả |
| `rq3_p3/results_fake_s5/jobs/` | 6 | chạy thử trên dữ liệu giả |
| `rq3_p3/results_fake_s5/` | 1 | chạy thử trên dữ liệu giả |
| `rq3_p3/results_fake_s6/jobs/` | 6 | chạy thử trên dữ liệu giả |
| `rq3_p3/results_fake_s6/` | 1 | chạy thử trên dữ liệu giả |
| `rq3_p3/results_fake_s7/jobs/` | 6 | chạy thử trên dữ liệu giả |
| `rq3_p3/results_fake_s7/` | 1 | chạy thử trên dữ liệu giả |
| `rq3_p3/results_fake_s8/jobs/` | 6 | chạy thử trên dữ liệu giả |
| `rq3_p3/results_fake_s8/` | 1 | chạy thử trên dữ liệu giả |
| `rq3_rob/__pycache__/` | 2 | bộ đệm Python / file hệ thống |
| `rq3_rob/results_fake_s7/jobs/` | 323 | chạy thử trên dữ liệu giả |
| `rq3_rob/results_fake_s7/` | 2 | chạy thử trên dữ liệu giả |
| `rq3_v2/__pycache__/` | 3 | bộ đệm Python / file hệ thống |
| `rq3_v2/results_dry/` | 3 | chạy khô (nhiệt hoán vị cố định) để thử code |
| `rq3_v21/dry1.txt` | 1 | chạy khô (nhiệt hoán vị cố định) để thử code |
| `rq3_v21/dry2.txt` | 1 | chạy khô (nhiệt hoán vị cố định) để thử code |
| `rq3_v21/dry3.txt` | 1 | chạy khô (nhiệt hoán vị cố định) để thử code |
| `rq3_v21/results_dry/` | 2 | chạy khô (nhiệt hoán vị cố định) để thử code |
| `rq3_v3/__pycache__/` | 6 | bộ đệm Python / file hệ thống |
| `rq3_v3/results_fake_s0/` | 7 | chạy thử trên dữ liệu giả |
| `rq3_v3/results_fake_s0/jobs/` | 111 | chạy thử trên dữ liệu giả |
| `rq3_v3/results_fake_s0_dr/` | 6 | chạy thử trên dữ liệu giả |
| `rq3_v3/results_fake_s0_dr/jobs/` | 12 | chạy thử trên dữ liệu giả |
| `rq3_v3/results_fake_s7/` | 6 | chạy thử trên dữ liệu giả |
| `rq3_v3/results_fake_s7/jobs/` | 100 | chạy thử trên dữ liệu giả |
| `rq3_v3/results_fake_s7_dr/` | 6 | chạy thử trên dữ liệu giả |
| `rq3_v3/results_fake_s7_dr/jobs/` | 12 | chạy thử trên dữ liệu giả |
| `scripts/__pycache__/` | 2 | bộ đệm Python / file hệ thống |
| `specs_run_FAKE.csv` | 1 | chạy thử trên dữ liệu giả |

## 8. Danh sách đầy đủ (mỗi dòng một file: nhóm, đóng băng, nơi lưu, đường dẫn)

```
A	-	git	.gitattributes
A	-	git	.gitignore
C	-	git	DECISIONS.md
C	-	git	HANDOFF_v3.md
A	-	git	README.md
A	-	ignored	_claude_eda
B	F	symlink→data_inputs	_claude_eda/PRE_ANALYSIS_PLAN_v1.docx
B	F	symlink→data_inputs	_claude_eda/PRE_ANALYSIS_PLAN_v1.md
A	-	symlink→data_inputs	_claude_eda/out/tab/_geo_cache.pkl
A	-	symlink→data_inputs	_claude_eda/out/tab/heat_county_year.parquet
A	-	symlink→data_inputs	_claude_eda/out/tab/state_split.csv
A	-	ignored	_claude_feasibility
A	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_AK_1969_2022.csv
A	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_AL_1969_2022.csv
A	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_AR_1969_2022.csv
A	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_AZ_1969_2022.csv
A	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_CA_1969_2022.csv
A	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_CO_1969_2022.csv
C	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_CSA_1969_2022.csv
A	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_CT_1969_2022.csv
A	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_DC_1969_2022.csv
A	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_DE_1969_2022.csv
A	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_FL_1969_2022.csv
A	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_GA_1969_2022.csv
A	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_HI_1969_2022.csv
A	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_IA_1969_2022.csv
A	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_ID_1969_2022.csv
A	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_IL_1969_2022.csv
A	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_IN_1969_2022.csv
A	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_KS_1969_2022.csv
A	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_KY_1969_2022.csv
A	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_LA_1969_2022.csv
A	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_MA_1969_2022.csv
C	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_MDIV_1969_2022.csv
A	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_MD_1969_2022.csv
A	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_ME_1969_2022.csv
C	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_MIC_1969_2022.csv
A	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_MI_1969_2022.csv
A	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_MN_1969_2022.csv
A	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_MO_1969_2022.csv
C	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_MSA_1969_2022.csv
A	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_MS_1969_2022.csv
A	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_MT_1969_2022.csv
A	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_NC_1969_2022.csv
A	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_ND_1969_2022.csv
A	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_NE_1969_2022.csv
A	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_NH_1969_2022.csv
A	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_NJ_1969_2022.csv
A	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_NM_1969_2022.csv
A	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_NV_1969_2022.csv
A	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_NY_1969_2022.csv
A	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_OH_1969_2022.csv
A	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_OK_1969_2022.csv
A	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_OR_1969_2022.csv
A	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_PA_1969_2022.csv
C	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_PORT_1969_2022.csv
A	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_RI_1969_2022.csv
A	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_SC_1969_2022.csv
A	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_SD_1969_2022.csv
A	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_TN_1969_2022.csv
A	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_TX_1969_2022.csv
A	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_US_1969_2022.csv
A	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_UT_1969_2022.csv
A	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_VA_1969_2022.csv
A	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_VT_1969_2022.csv
A	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_WA_1969_2022.csv
A	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_WI_1969_2022.csv
A	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_WV_1969_2022.csv
A	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45_WY_1969_2022.csv
C	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45__ALL_AREAS_1969_2022.csv
C	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45__Footnotes.html
C	-	symlink→data_inputs	_claude_feasibility/external/bea/extracted/CAINC45__definition.xml
A	-	symlink→data_inputs	_claude_feasibility/out/02_bank_exposure_group.parquet
A	-	symlink→data_inputs	_claude_feasibility/out/07_ffiec_ag_bank_year.parquet
A	F	symlink→data_inputs	_claude_feasibility/out/12_ffiec_ri_rce_bank_year.parquet
A	-	git	_claude_pap/CODE_MAP.md
A	-	git	_claude_pap/FILE_STATUS.md
C	-	git	_claude_pap/FREEZE_NOTE.md
C	-	git	_claude_pap/HANDOFF_COWORK.md
B	F	git	_claude_pap/PAP_v2.1.md
B	F	git	_claude_pap/PAP_v2.2.md
B	F	git	_claude_pap/PAP_v2.3.md
B	F	git	_claude_pap/PAP_v2.4.md
B	F	git	_claude_pap/PAP_v2.md
A	F	git	_claude_pap/PAP_v3.md
C	-	git	_claude_pap/POST_FREEZE_ADDENDUM.md
A	-	git	_claude_pap/POST_FREEZE_ADDENDUM_v3.md
C	-	git	_claude_pap/RESULTS_REPORT.md
C	-	git	_claude_pap/RESULTS_RQ3_v2.md
A	-	git	_claude_pap/RESULTS_RQ3_v3.md
A	-	git	_claude_pap/fill_pap.py
C	-	git	_claude_pap/freeze.py
C	-	git	_claude_pap/freeze_v2.py
C	-	git	_claude_pap/freeze_v21.py
C	-	git	_claude_pap/freeze_v22.py
C	-	git	_claude_pap/freeze_v23.py
C	-	git	_claude_pap/freeze_v24.py
A	-	git	_claude_pap/freeze_v3.py
B	F	git	_claude_pap/hashes_frozen.json
B	F	git	_claude_pap/hashes_frozen_v2.json
B	F	git	_claude_pap/hashes_frozen_v21.json
B	F	git	_claude_pap/hashes_frozen_v22.json
B	F	git	_claude_pap/hashes_frozen_v23.json
B	F	git	_claude_pap/hashes_frozen_v24.json
A	F	git	_claude_pap/hashes_frozen_v3.json
B	F	git	_claude_pap/hashes_v22_fix1.json
C	-	ignored	_claude_pap/out/01_rcc_coverage_by_size.csv
C	-	ignored	_claude_pap/out/01_rcc_coverage_by_year.csv
C	-	ignored	_claude_pap/out/02_conley_validation.csv
A	-	ignored	_claude_pap/out/bank_panel.parquet
C	-	ignored	_claude_pap/out/bank_sample_flow.csv
A	-	ignored	_claude_pap/out/bank_scales.json
A	-	ignored	_claude_pap/out/county_panel.parquet
C	-	ignored	_claude_pap/out/county_sample_flow.csv
A	-	ignored	_claude_pap/out/county_scales.json
C	-	ignored	_claude_pap/out/mde_table.csv
C	-	ignored	_claude_pap/out/report_number_check.csv
C	-	ignored	_claude_pap/out/results/H3_decision.json
C	-	ignored	_claude_pap/out/results/H5.csv
C	-	ignored	_claude_pap/out/results/failures.csv
A	-	ignored	_claude_pap/out/results/familyABE.csv
A	-	ignored	_claude_pap/out/results/familyC.csv
C	-	ignored	_claude_pap/out/results/familyD.csv
A	-	ignored	_claude_pap/out/results/first_stage_usd.json
C	-	ignored	_claude_pap/out/results/numbers_registry.json
C	-	ignored	_claude_pap/out/results/pass_through.csv
A	-	ignored	_claude_pap/out/results/robustness.csv
C	-	ignored	_claude_pap/out/results/romano_wolf.csv
C	-	ignored	_claude_pap/out/results/tables/T01_sample_flow_bank.csv
C	-	ignored	_claude_pap/out/results/tables/T01_sample_flow_bank.md
C	-	ignored	_claude_pap/out/results/tables/T01_sample_flow_county.csv
C	-	ignored	_claude_pap/out/results/tables/T01_sample_flow_county.md
C	-	ignored	_claude_pap/out/results/tables/T02_family_A_B_E.csv
C	-	ignored	_claude_pap/out/results/tables/T02_family_A_B_E.md
C	-	ignored	_claude_pap/out/results/tables/T03_family_C_main.csv
C	-	ignored	_claude_pap/out/results/tables/T03_family_C_main.md
C	-	ignored	_claude_pap/out/results/tables/T03b_family_C_three_columns.csv
C	-	ignored	_claude_pap/out/results/tables/T03b_family_C_three_columns.md
C	-	ignored	_claude_pap/out/results/tables/T04_family_D.csv
C	-	ignored	_claude_pap/out/results/tables/T04_family_D.md
C	-	ignored	_claude_pap/out/results/tables/T05_pass_through.csv
C	-	ignored	_claude_pap/out/results/tables/T05_pass_through.md
C	-	ignored	_claude_pap/out/results/tables/T06_H5.csv
C	-	ignored	_claude_pap/out/results/tables/T06_H5.md
C	-	ignored	_claude_pap/out/results/tables/T07_failures.csv
C	-	ignored	_claude_pap/out/results/tables/T07_failures.md
C	-	ignored	_claude_pap/out/results/tables/T08_robustness_summary.csv
C	-	ignored	_claude_pap/out/results/tables/T08_robustness_summary.md
C	-	ignored	_claude_pap/out/results/tables/T08b_robustness_full.csv
C	-	ignored	_claude_pap/out/results/tables/T08b_robustness_full.md
C	-	ignored	_claude_pap/out/results/tables/T09_romano_wolf.csv
C	-	ignored	_claude_pap/out/results/tables/T09_romano_wolf.md
C	-	ignored	_claude_pap/out/results/tables/T10_mde.csv
C	-	ignored	_claude_pap/out/results/tables/T10_mde.md
D	-	ignored	_claude_pap/out/results_fake/H3_decision.json
D	-	ignored	_claude_pap/out/results_fake/H5.csv
D	-	ignored	_claude_pap/out/results_fake/failures.csv
D	-	ignored	_claude_pap/out/results_fake/familyABE.csv
D	-	ignored	_claude_pap/out/results_fake/familyC.csv
D	-	ignored	_claude_pap/out/results_fake/familyD.csv
D	-	ignored	_claude_pap/out/results_fake/first_stage_usd.json
D	-	ignored	_claude_pap/out/results_fake/numbers_registry.json
D	-	ignored	_claude_pap/out/results_fake/pass_through.csv
D	-	ignored	_claude_pap/out/results_fake/robustness.csv
D	-	ignored	_claude_pap/out/results_fake/romano_wolf.csv
D	-	ignored	_claude_pap/out/results_fake/tables/T01_sample_flow_bank.csv
D	-	ignored	_claude_pap/out/results_fake/tables/T01_sample_flow_bank.md
D	-	ignored	_claude_pap/out/results_fake/tables/T01_sample_flow_county.csv
D	-	ignored	_claude_pap/out/results_fake/tables/T01_sample_flow_county.md
D	-	ignored	_claude_pap/out/results_fake/tables/T02_family_A_B_E.csv
D	-	ignored	_claude_pap/out/results_fake/tables/T02_family_A_B_E.md
D	-	ignored	_claude_pap/out/results_fake/tables/T03_family_C_main.csv
D	-	ignored	_claude_pap/out/results_fake/tables/T03_family_C_main.md
D	-	ignored	_claude_pap/out/results_fake/tables/T03b_family_C_three_columns.csv
D	-	ignored	_claude_pap/out/results_fake/tables/T03b_family_C_three_columns.md
D	-	ignored	_claude_pap/out/results_fake/tables/T04_family_D.csv
D	-	ignored	_claude_pap/out/results_fake/tables/T04_family_D.md
D	-	ignored	_claude_pap/out/results_fake/tables/T05_pass_through.csv
D	-	ignored	_claude_pap/out/results_fake/tables/T05_pass_through.md
D	-	ignored	_claude_pap/out/results_fake/tables/T06_H5.csv
D	-	ignored	_claude_pap/out/results_fake/tables/T06_H5.md
D	-	ignored	_claude_pap/out/results_fake/tables/T07_failures.csv
D	-	ignored	_claude_pap/out/results_fake/tables/T07_failures.md
D	-	ignored	_claude_pap/out/results_fake/tables/T08_robustness_summary.csv
D	-	ignored	_claude_pap/out/results_fake/tables/T08_robustness_summary.md
D	-	ignored	_claude_pap/out/results_fake/tables/T08b_robustness_full.csv
D	-	ignored	_claude_pap/out/results_fake/tables/T08b_robustness_full.md
D	-	ignored	_claude_pap/out/results_fake/tables/T09_romano_wolf.csv
D	-	ignored	_claude_pap/out/results_fake/tables/T09_romano_wolf.md
D	-	ignored	_claude_pap/out/results_fake/tables/T10_mde.csv
D	-	ignored	_claude_pap/out/results_fake/tables/T10_mde.md
C	-	ignored	_claude_pap/out/results_post_freeze/E_by_crop.csv
C	-	ignored	_claude_pap/out/results_run1/H3_decision.json
C	-	ignored	_claude_pap/out/results_run1/H5.csv
C	-	ignored	_claude_pap/out/results_run1/failures.csv
C	-	ignored	_claude_pap/out/results_run1/familyABE.csv
C	-	ignored	_claude_pap/out/results_run1/familyC.csv
C	-	ignored	_claude_pap/out/results_run1/familyD.csv
C	-	ignored	_claude_pap/out/results_run1/first_stage_usd.json
C	-	ignored	_claude_pap/out/results_run1/numbers_registry.json
C	-	ignored	_claude_pap/out/results_run1/pass_through.csv
C	-	ignored	_claude_pap/out/results_run1/robustness.csv
C	-	ignored	_claude_pap/out/results_run1/romano_wolf.csv
C	-	ignored	_claude_pap/out/results_run1/tables/T01_sample_flow_bank.csv
C	-	ignored	_claude_pap/out/results_run1/tables/T01_sample_flow_bank.md
C	-	ignored	_claude_pap/out/results_run1/tables/T01_sample_flow_county.csv
C	-	ignored	_claude_pap/out/results_run1/tables/T01_sample_flow_county.md
C	-	ignored	_claude_pap/out/results_run1/tables/T02_family_A_B_E.csv
C	-	ignored	_claude_pap/out/results_run1/tables/T02_family_A_B_E.md
C	-	ignored	_claude_pap/out/results_run1/tables/T03_family_C_main.csv
C	-	ignored	_claude_pap/out/results_run1/tables/T03_family_C_main.md
C	-	ignored	_claude_pap/out/results_run1/tables/T03b_family_C_three_columns.csv
C	-	ignored	_claude_pap/out/results_run1/tables/T03b_family_C_three_columns.md
C	-	ignored	_claude_pap/out/results_run1/tables/T04_family_D.csv
C	-	ignored	_claude_pap/out/results_run1/tables/T04_family_D.md
C	-	ignored	_claude_pap/out/results_run1/tables/T05_pass_through.csv
C	-	ignored	_claude_pap/out/results_run1/tables/T05_pass_through.md
C	-	ignored	_claude_pap/out/results_run1/tables/T06_H5.csv
C	-	ignored	_claude_pap/out/results_run1/tables/T06_H5.md
C	-	ignored	_claude_pap/out/results_run1/tables/T07_failures.csv
C	-	ignored	_claude_pap/out/results_run1/tables/T07_failures.md
C	-	ignored	_claude_pap/out/results_run1/tables/T08_robustness_summary.csv
C	-	ignored	_claude_pap/out/results_run1/tables/T08_robustness_summary.md
C	-	ignored	_claude_pap/out/results_run1/tables/T08b_robustness_full.csv
C	-	ignored	_claude_pap/out/results_run1/tables/T08b_robustness_full.md
C	-	ignored	_claude_pap/out/results_run1/tables/T09_romano_wolf.csv
C	-	ignored	_claude_pap/out/results_run1/tables/T09_romano_wolf.md
C	-	ignored	_claude_pap/out/results_run1/tables/T10_mde.csv
C	-	ignored	_claude_pap/out/results_run1/tables/T10_mde.md
C	-	ignored	_claude_pap/out/rma_cause_codes.csv
A	F	ignored	_claude_pap/out/rma_coverage_ratio.csv
C	-	ignored	_claude_pap/out/rma_crosscheck_col_vs_sob.csv
C	-	ignored	_claude_pap/out/rma_dropped_other_counties.csv
D	-	ignored	_claude_pap/out/run_all_fake.txt
C	-	ignored	_claude_pap/out/run_all_real.txt
C	-	ignored	_claude_pap/out/run_all_real2.txt
C	-	ignored	_claude_pap/out/size_check.csv
C	-	ignored	_claude_pap/out/size_check_stdout.txt
C	-	ignored	_claude_pap/out/specs_run_run1.csv
A	F	git	_claude_pap/rq3_b/RULES_B1_B4.md
A	-	git	_claude_pap/rq3_b/checks_a3.py
A	-	git	_claude_pap/rq3_b/freeze_b.py
A	F	git	_claude_pap/rq3_b/hashes_frozen_b.json
A	-	untracked	_claude_pap/rq3_b/results_fake_s7/b3_trend.json
A	-	untracked	_claude_pap/rq3_b/results_fake_s7/b_results.csv
A	-	untracked	_claude_pap/rq3_b/results_fake_s7/est.log
A	-	ignored	_claude_pap/rq3_b/results_fake_s7/jobs/B1_C1_ag_h6.json
A	-	ignored	_claude_pap/rq3_b/results_fake_s7/jobs/B1o_C1_h6.json
A	-	ignored	_claude_pap/rq3_b/results_fake_s7/jobs/B2_C1_h6.json
A	-	ignored	_claude_pap/rq3_b/results_fake_s7/jobs/B2_C2_h0.json
A	-	ignored	_claude_pap/rq3_b/results_fake_s7/jobs/B2_C2_h1.json
A	-	ignored	_claude_pap/rq3_b/results_fake_s7/jobs/B2_C2_h3.json
A	-	ignored	_claude_pap/rq3_b/results_fake_s7/jobs/B2_C2_h4.json
A	-	ignored	_claude_pap/rq3_b/results_fake_s7/jobs/B2_C2_h5.json
A	-	ignored	_claude_pap/rq3_b/results_fake_s7/jobs/B2_C2_h6.json
A	-	ignored	_claude_pap/rq3_b/results_fake_s7/jobs/B2_C3_h0.json
A	-	ignored	_claude_pap/rq3_b/results_fake_s7/jobs/B2_C3_h1.json
A	-	ignored	_claude_pap/rq3_b/results_fake_s7/jobs/B2_C4_h0.json
A	-	ignored	_claude_pap/rq3_b/results_fake_s7/jobs/B2_C5_h2.json
A	-	ignored	_claude_pap/rq3_b/results_fake_s7/jobs/B2o_C1_h6.json
A	-	ignored	_claude_pap/rq3_b/results_fake_s7/jobs/B2o_C2_h0.json
A	-	ignored	_claude_pap/rq3_b/results_fake_s7/jobs/B2o_C2_h1.json
A	-	ignored	_claude_pap/rq3_b/results_fake_s7/jobs/B2o_C2_h3.json
A	-	ignored	_claude_pap/rq3_b/results_fake_s7/jobs/B2o_C2_h4.json
A	-	ignored	_claude_pap/rq3_b/results_fake_s7/jobs/B2o_C2_h5.json
A	-	ignored	_claude_pap/rq3_b/results_fake_s7/jobs/B2o_C2_h6.json
A	-	ignored	_claude_pap/rq3_b/results_fake_s7/jobs/B2o_C3_h0.json
A	-	ignored	_claude_pap/rq3_b/results_fake_s7/jobs/B2o_C3_h1.json
A	-	ignored	_claude_pap/rq3_b/results_fake_s7/jobs/B2o_C4_h0.json
A	-	ignored	_claude_pap/rq3_b/results_fake_s7/jobs/B2o_C5_h2.json
A	-	ignored	_claude_pap/rq3_b/results_fake_s7/jobs/B4_C1_h6.json
A	-	ignored	_claude_pap/rq3_b/results_fake_s7/jobs/B4_C2_h0.json
A	-	ignored	_claude_pap/rq3_b/results_fake_s7/jobs/B4_C2_h1.json
A	-	ignored	_claude_pap/rq3_b/results_fake_s7/jobs/B4_C2_h3.json
A	-	ignored	_claude_pap/rq3_b/results_fake_s7/jobs/B4_C2_h4.json
A	-	ignored	_claude_pap/rq3_b/results_fake_s7/jobs/B4_C2_h5.json
A	-	ignored	_claude_pap/rq3_b/results_fake_s7/jobs/B4_C2_h6.json
A	-	ignored	_claude_pap/rq3_b/results_fake_s7/jobs/B4_C3_h0.json
A	-	ignored	_claude_pap/rq3_b/results_fake_s7/jobs/B4_C3_h1.json
A	-	ignored	_claude_pap/rq3_b/results_fake_s7/jobs/B4_C4_h0.json
A	-	ignored	_claude_pap/rq3_b/results_fake_s7/jobs/B4_C5_h2.json
A	-	ignored	_claude_pap/rq3_b/results_fake_s7/jobs/MAIN_C1_h6.json
A	-	ignored	_claude_pap/rq3_b/results_fake_s7/jobs/MAIN_C2_h0.json
A	-	ignored	_claude_pap/rq3_b/results_fake_s7/jobs/MAIN_C2_h1.json
A	-	ignored	_claude_pap/rq3_b/results_fake_s7/jobs/MAIN_C2_h3.json
A	-	ignored	_claude_pap/rq3_b/results_fake_s7/jobs/MAIN_C2_h4.json
A	-	ignored	_claude_pap/rq3_b/results_fake_s7/jobs/MAIN_C2_h5.json
A	-	ignored	_claude_pap/rq3_b/results_fake_s7/jobs/MAIN_C2_h6.json
A	-	ignored	_claude_pap/rq3_b/results_fake_s7/jobs/MAIN_C3_h0.json
A	-	ignored	_claude_pap/rq3_b/results_fake_s7/jobs/MAIN_C3_h1.json
A	-	ignored	_claude_pap/rq3_b/results_fake_s7/jobs/MAIN_C4_h0.json
A	-	ignored	_claude_pap/rq3_b/results_fake_s7/jobs/MAIN_C5_h2.json
D	-	untracked	_claude_pap/rq3_b/results_real/DONE
A	-	git	_claude_pap/rq3_b/results_real/a3_autocorr.json
C	-	untracked	_claude_pap/rq3_b/results_real/b3.log
A	-	git	_claude_pap/rq3_b/results_real/b3_trend.json
A	-	git	_claude_pap/rq3_b/results_real/b_results.csv
C	-	untracked	_claude_pap/rq3_b/results_real/collect.log
C	-	untracked	_claude_pap/rq3_b/results_real/est.log
A	-	ignored	_claude_pap/rq3_b/results_real/jobs/B1_C1_ag_h6.json
A	-	ignored	_claude_pap/rq3_b/results_real/jobs/B1o_C1_h6.json
A	-	ignored	_claude_pap/rq3_b/results_real/jobs/B2_C1_h6.json
A	-	ignored	_claude_pap/rq3_b/results_real/jobs/B2_C2_h0.json
A	-	ignored	_claude_pap/rq3_b/results_real/jobs/B2_C2_h1.json
A	-	ignored	_claude_pap/rq3_b/results_real/jobs/B2_C2_h3.json
A	-	ignored	_claude_pap/rq3_b/results_real/jobs/B2_C2_h4.json
A	-	ignored	_claude_pap/rq3_b/results_real/jobs/B2_C2_h5.json
A	-	ignored	_claude_pap/rq3_b/results_real/jobs/B2_C2_h6.json
A	-	ignored	_claude_pap/rq3_b/results_real/jobs/B2_C3_h0.json
A	-	ignored	_claude_pap/rq3_b/results_real/jobs/B2_C3_h1.json
A	-	ignored	_claude_pap/rq3_b/results_real/jobs/B2_C4_h0.json
A	-	ignored	_claude_pap/rq3_b/results_real/jobs/B2_C5_h2.json
A	-	ignored	_claude_pap/rq3_b/results_real/jobs/B2o_C1_h6.json
A	-	ignored	_claude_pap/rq3_b/results_real/jobs/B2o_C2_h0.json
A	-	ignored	_claude_pap/rq3_b/results_real/jobs/B2o_C2_h1.json
A	-	ignored	_claude_pap/rq3_b/results_real/jobs/B2o_C2_h3.json
A	-	ignored	_claude_pap/rq3_b/results_real/jobs/B2o_C2_h4.json
A	-	ignored	_claude_pap/rq3_b/results_real/jobs/B2o_C2_h5.json
A	-	ignored	_claude_pap/rq3_b/results_real/jobs/B2o_C2_h6.json
A	-	ignored	_claude_pap/rq3_b/results_real/jobs/B2o_C3_h0.json
A	-	ignored	_claude_pap/rq3_b/results_real/jobs/B2o_C3_h1.json
A	-	ignored	_claude_pap/rq3_b/results_real/jobs/B2o_C4_h0.json
A	-	ignored	_claude_pap/rq3_b/results_real/jobs/B2o_C5_h2.json
A	-	ignored	_claude_pap/rq3_b/results_real/jobs/B4_C1_h6.json
A	-	ignored	_claude_pap/rq3_b/results_real/jobs/B4_C2_h0.json
A	-	ignored	_claude_pap/rq3_b/results_real/jobs/B4_C2_h1.json
A	-	ignored	_claude_pap/rq3_b/results_real/jobs/B4_C2_h3.json
A	-	ignored	_claude_pap/rq3_b/results_real/jobs/B4_C2_h4.json
A	-	ignored	_claude_pap/rq3_b/results_real/jobs/B4_C2_h5.json
A	-	ignored	_claude_pap/rq3_b/results_real/jobs/B4_C2_h6.json
A	-	ignored	_claude_pap/rq3_b/results_real/jobs/B4_C3_h0.json
A	-	ignored	_claude_pap/rq3_b/results_real/jobs/B4_C3_h1.json
A	-	ignored	_claude_pap/rq3_b/results_real/jobs/B4_C4_h0.json
A	-	ignored	_claude_pap/rq3_b/results_real/jobs/B4_C5_h2.json
A	-	ignored	_claude_pap/rq3_b/results_real/jobs/MAIN_C1_h6.json
A	-	ignored	_claude_pap/rq3_b/results_real/jobs/MAIN_C2_h0.json
A	-	ignored	_claude_pap/rq3_b/results_real/jobs/MAIN_C2_h1.json
A	-	ignored	_claude_pap/rq3_b/results_real/jobs/MAIN_C2_h3.json
A	-	ignored	_claude_pap/rq3_b/results_real/jobs/MAIN_C2_h4.json
A	-	ignored	_claude_pap/rq3_b/results_real/jobs/MAIN_C2_h5.json
A	-	ignored	_claude_pap/rq3_b/results_real/jobs/MAIN_C2_h6.json
A	-	ignored	_claude_pap/rq3_b/results_real/jobs/MAIN_C3_h0.json
A	-	ignored	_claude_pap/rq3_b/results_real/jobs/MAIN_C3_h1.json
A	-	ignored	_claude_pap/rq3_b/results_real/jobs/MAIN_C4_h0.json
A	-	ignored	_claude_pap/rq3_b/results_real/jobs/MAIN_C5_h2.json
A	F	git	_claude_pap/rq3_b/run_b.py
A	F	git	_claude_pap/rq3_e41/01_extract_cr.py
A	-	git	_claude_pap/rq3_e41/02_check_seam.py
A	F	git	_claude_pap/rq3_e41/03_sod_weights.py
A	F	git	_claude_pap/rq3_e41/04_build_panel_ext.py
B	F	git	_claude_pap/rq3_e41/FROZEN_AT_E41.txt
A	-	git	_claude_pap/rq3_e41/MDRM_MAP.csv
A	F	git	_claude_pap/rq3_e41/PAP_E41.md
A	F	git	_claude_pap/rq3_e41/PAP_E41_ADDENDUM.md
A	-	git	_claude_pap/rq3_e41/RUN_e41.sh
D	-	ignored	_claude_pap/rq3_e41/__pycache__/e41_common.cpython-310.pyc
D	-	ignored	_claude_pap/rq3_e41/__pycache__/e41_common.cpython-313.pyc
A	F	git	_claude_pap/rq3_e41/e41_common.py
C	-	git	_claude_pap/rq3_e41/e42_overlap_state.py
A	-	git	_claude_pap/rq3_e41/freeze_e41.py
A	F	git	_claude_pap/rq3_e41/hashes_frozen_e41.json
A	-	ignored	_claude_pap/rq3_e41/out/G_e41.npz
A	-	ignored	_claude_pap/rq3_e41/out/W_e41.npz
A	-	ignored	_claude_pap/rq3_e41/out/check_02.txt
A	-	ignored	_claude_pap/rq3_e41/out/cr_1994_2004.parquet
A	-	ignored	_claude_pap/rq3_e41/out/cr_coverage.csv
A	-	ignored	_claude_pap/rq3_e41/out/cr_parts/cr_1994.parquet
A	-	ignored	_claude_pap/rq3_e41/out/cr_parts/cr_1995.parquet
A	-	ignored	_claude_pap/rq3_e41/out/cr_parts/cr_1996.parquet
A	-	ignored	_claude_pap/rq3_e41/out/cr_parts/cr_1997.parquet
A	-	ignored	_claude_pap/rq3_e41/out/cr_parts/cr_1998.parquet
A	-	ignored	_claude_pap/rq3_e41/out/cr_parts/cr_1999.parquet
A	-	ignored	_claude_pap/rq3_e41/out/cr_parts/cr_2000.parquet
A	-	ignored	_claude_pap/rq3_e41/out/cr_parts/cr_2001.parquet
A	-	ignored	_claude_pap/rq3_e41/out/cr_parts/cr_2002.parquet
A	-	ignored	_claude_pap/rq3_e41/out/cr_parts/cr_2003.parquet
A	-	ignored	_claude_pap/rq3_e41/out/cr_parts/cr_2004.parquet
A	-	ignored	_claude_pap/rq3_e41/out/fw_1995_2006.parquet
A	-	ignored	_claude_pap/rq3_e41/out/hq_1995_2006.parquet
A	-	ignored	_claude_pap/rq3_e41/out/panel_e41.parquet
A	-	ignored	_claude_pap/rq3_e41/out/panel_e41_flow.csv
A	-	git	_claude_pap/rq3_e41/pooled_e41.py
D	-	untracked	_claude_pap/rq3_e41/results_fake_s1/e41_results.csv
D	-	untracked	_claude_pap/rq3_e41/results_fake_s1/e41_verdicts.md
D	-	ignored	_claude_pap/rq3_e41/results_fake_s1/jobs/E8a_C1__h6.json
D	-	ignored	_claude_pap/rq3_e41/results_fake_s1/jobs/E8a_C2__h0.json
D	-	ignored	_claude_pap/rq3_e41/results_fake_s1/jobs/E8a_C2__h1.json
D	-	ignored	_claude_pap/rq3_e41/results_fake_s1/jobs/E8a_C2__h3.json
D	-	ignored	_claude_pap/rq3_e41/results_fake_s1/jobs/E8a_C2__h4.json
D	-	ignored	_claude_pap/rq3_e41/results_fake_s1/jobs/E8a_C2__h5.json
D	-	ignored	_claude_pap/rq3_e41/results_fake_s1/jobs/E8a_C2__h6.json
D	-	ignored	_claude_pap/rq3_e41/results_fake_s1/jobs/E8a_C3__h0.json
D	-	ignored	_claude_pap/rq3_e41/results_fake_s1/jobs/E8a_C3__h1.json
D	-	ignored	_claude_pap/rq3_e41/results_fake_s1/jobs/E8a_C4__h0.json
D	-	ignored	_claude_pap/rq3_e41/results_fake_s1/jobs/E8a_C5__h2.json
D	-	ignored	_claude_pap/rq3_e41/results_fake_s1/jobs/E8o_C1__h6.json
D	-	ignored	_claude_pap/rq3_e41/results_fake_s1/jobs/E8o_C2__h0.json
D	-	ignored	_claude_pap/rq3_e41/results_fake_s1/jobs/E8o_C2__h1.json
D	-	ignored	_claude_pap/rq3_e41/results_fake_s1/jobs/E8o_C2__h3.json
D	-	ignored	_claude_pap/rq3_e41/results_fake_s1/jobs/E8o_C2__h4.json
D	-	ignored	_claude_pap/rq3_e41/results_fake_s1/jobs/E8o_C2__h5.json
D	-	ignored	_claude_pap/rq3_e41/results_fake_s1/jobs/E8o_C2__h6.json
D	-	ignored	_claude_pap/rq3_e41/results_fake_s1/jobs/E8o_C3__h0.json
D	-	ignored	_claude_pap/rq3_e41/results_fake_s1/jobs/E8o_C3__h1.json
D	-	ignored	_claude_pap/rq3_e41/results_fake_s1/jobs/E8o_C4__h0.json
D	-	ignored	_claude_pap/rq3_e41/results_fake_s1/jobs/E8o_C5__h2.json
D	-	ignored	_claude_pap/rq3_e41/results_fake_s1/jobs/E_C1__h6.json
D	-	ignored	_claude_pap/rq3_e41/results_fake_s1/jobs/E_C2__h0.json
D	-	ignored	_claude_pap/rq3_e41/results_fake_s1/jobs/E_C2__h1.json
D	-	ignored	_claude_pap/rq3_e41/results_fake_s1/jobs/E_C2__h3.json
D	-	ignored	_claude_pap/rq3_e41/results_fake_s1/jobs/E_C2__h4.json
D	-	ignored	_claude_pap/rq3_e41/results_fake_s1/jobs/E_C2__h5.json
D	-	ignored	_claude_pap/rq3_e41/results_fake_s1/jobs/E_C2__h6.json
D	-	ignored	_claude_pap/rq3_e41/results_fake_s1/jobs/E_C3__h0.json
D	-	ignored	_claude_pap/rq3_e41/results_fake_s1/jobs/E_C3__h1.json
D	-	ignored	_claude_pap/rq3_e41/results_fake_s1/jobs/E_C4__h0.json
D	-	ignored	_claude_pap/rq3_e41/results_fake_s1/jobs/E_C5__h2.json
A	-	git	_claude_pap/rq3_e41/results_real/check_02.txt
C	-	git	_claude_pap/rq3_e41/results_real/collect_log.txt
A	-	git	_claude_pap/rq3_e41/results_real/cr_coverage.csv
A	-	git	_claude_pap/rq3_e41/results_real/e41_results.csv
A	-	git	_claude_pap/rq3_e41/results_real/e41_verdicts.md
A	-	ignored	_claude_pap/rq3_e41/results_real/jobs/E8a_C1__h6.json
A	-	ignored	_claude_pap/rq3_e41/results_real/jobs/E8a_C2__h0.json
A	-	ignored	_claude_pap/rq3_e41/results_real/jobs/E8a_C2__h1.json
A	-	ignored	_claude_pap/rq3_e41/results_real/jobs/E8a_C2__h3.json
A	-	ignored	_claude_pap/rq3_e41/results_real/jobs/E8a_C2__h4.json
A	-	ignored	_claude_pap/rq3_e41/results_real/jobs/E8a_C2__h5.json
A	-	ignored	_claude_pap/rq3_e41/results_real/jobs/E8a_C2__h6.json
A	-	ignored	_claude_pap/rq3_e41/results_real/jobs/E8a_C3__h0.json
A	-	ignored	_claude_pap/rq3_e41/results_real/jobs/E8a_C3__h1.json
A	-	ignored	_claude_pap/rq3_e41/results_real/jobs/E8a_C4__h0.json
A	-	ignored	_claude_pap/rq3_e41/results_real/jobs/E8a_C5__h2.json
A	-	ignored	_claude_pap/rq3_e41/results_real/jobs/E8o_C1__h6.json
A	-	ignored	_claude_pap/rq3_e41/results_real/jobs/E8o_C2__h0.json
A	-	ignored	_claude_pap/rq3_e41/results_real/jobs/E8o_C2__h1.json
A	-	ignored	_claude_pap/rq3_e41/results_real/jobs/E8o_C2__h3.json
A	-	ignored	_claude_pap/rq3_e41/results_real/jobs/E8o_C2__h4.json
A	-	ignored	_claude_pap/rq3_e41/results_real/jobs/E8o_C2__h5.json
A	-	ignored	_claude_pap/rq3_e41/results_real/jobs/E8o_C2__h6.json
A	-	ignored	_claude_pap/rq3_e41/results_real/jobs/E8o_C3__h0.json
A	-	ignored	_claude_pap/rq3_e41/results_real/jobs/E8o_C3__h1.json
A	-	ignored	_claude_pap/rq3_e41/results_real/jobs/E8o_C4__h0.json
A	-	ignored	_claude_pap/rq3_e41/results_real/jobs/E8o_C5__h2.json
A	-	ignored	_claude_pap/rq3_e41/results_real/jobs/E_C1__h6.json
A	-	ignored	_claude_pap/rq3_e41/results_real/jobs/E_C2__h0.json
A	-	ignored	_claude_pap/rq3_e41/results_real/jobs/E_C2__h1.json
A	-	ignored	_claude_pap/rq3_e41/results_real/jobs/E_C2__h3.json
A	-	ignored	_claude_pap/rq3_e41/results_real/jobs/E_C2__h4.json
A	-	ignored	_claude_pap/rq3_e41/results_real/jobs/E_C2__h5.json
A	-	ignored	_claude_pap/rq3_e41/results_real/jobs/E_C2__h6.json
A	-	ignored	_claude_pap/rq3_e41/results_real/jobs/E_C3__h0.json
A	-	ignored	_claude_pap/rq3_e41/results_real/jobs/E_C3__h1.json
A	-	ignored	_claude_pap/rq3_e41/results_real/jobs/E_C4__h0.json
A	-	ignored	_claude_pap/rq3_e41/results_real/jobs/E_C5__h2.json
C	-	git	_claude_pap/rq3_e41/results_real/log_w0.txt
C	-	git	_claude_pap/rq3_e41/results_real/log_w1.txt
C	-	git	_claude_pap/rq3_e41/results_real/log_w2.txt
A	-	git	_claude_pap/rq3_e41/results_real/panel_e41_flow.csv
A	-	git	_claude_pap/rq3_e41/results_real/pooled_e41.csv
A	F	git	_claude_pap/rq3_e41/run_e41.py
C	-	git	_claude_pap/rq3_explore/DESIGN_B_DRAFT.md
C	-	git	_claude_pap/rq3_explore/G1_mde_rq3.csv
C	-	git	_claude_pap/rq3_explore/G1_mde_rq3.py
C	-	git	_claude_pap/rq3_explore/G2_E1_decomposition.csv
C	-	git	_claude_pap/rq3_explore/G2_E1_decomposition.py
C	-	git	_claude_pap/rq3_explore/G2b_ratio_bootstrap.py
C	-	git	_claude_pap/rq3_explore/G2b_ratio_bootstrap_output.txt
C	-	git	_claude_pap/rq3_explore/G3_allowance_mde.csv
C	-	git	_claude_pap/rq3_explore/G3_allowance_mde.py
C	-	git	_claude_pap/rq3_explore/G4_shock_baseline.py
C	-	git	_claude_pap/rq3_explore/G4_shock_baseline_output.txt
A	-	git	_claude_pap/rq3_explore/G5_coverage_and_interactions.py
C	-	git	_claude_pap/rq3_explore/G5_interaction_mde.csv
C	-	git	_claude_pap/rq3_explore/G5_output.txt
C	-	git	_claude_pap/rq3_explore/GB_doseresponse_diag.py
C	-	git	_claude_pap/rq3_explore/GB_doseresponse_mde.csv
C	-	git	_claude_pap/rq3_explore/README.md
A	-	ignored	_claude_pap/rq3_explore/bank_coverage_pre.parquet
D	-	ignored	_claude_pap/rq3_figs/__pycache__/make_report_figures.cpython-310.pyc
A	-	git	_claude_pap/rq3_figs/docx_eq/eq2.md
A	-	git	_claude_pap/rq3_figs/docx_eq/fix_docx_eq.py
A	-	git	_claude_pap/rq3_figs/docx_eq/omath1.xml
A	-	git	_claude_pap/rq3_figs/docx_eq/omath2.xml
A	-	git	_claude_pap/rq3_figs/fig1_lp_theo_horizon.jsx
A	-	git	_claude_pap/rq3_figs/fig2_tuong_duong_theo_delta.jsx
A	-	git	_claude_pap/rq3_figs/make_fig_rows.py
A	-	git	_claude_pap/rq3_figs/make_report_figures.py
A	-	ignored	_claude_pap/rq3_figs/out/figures_numbers.csv
A	-	ignored	_claude_pap/rq3_figs/out/hinh_3_1_ban_do.png
A	-	ignored	_claude_pap/rq3_figs/out/hinh_3_2_nhiet_theo_nam.png
A	-	ignored	_claude_pap/rq3_figs/out/hinh_4_1_cua_so_thong_ke.png
A	-	ignored	_claude_pap/rq3_figs/out/hinh_5_1_binscatter_rq0.png
A	-	ignored	_claude_pap/rq3_figs/out/hinh_5_2_hoan_vi.png
A	-	ignored	_claude_pap/rq3_figs/out/hinh_5_4_bao_hiem.png
A	-	git	_claude_pap/rq3_ins/RESULTS_INS.md
A	-	untracked	_claude_pap/rq3_ins/_nhap/ins_offset_check.py
C	-	untracked	_claude_pap/rq3_ins/_nhap/ins_offset_cum_v0.csv
C	-	untracked	_claude_pap/rq3_ins/_nhap/ins_offset_govpay.csv
C	-	untracked	_claude_pap/rq3_ins/_nhap/ins_offset_govpay.py
A	F	git	_claude_pap/rq3_ins/ins_offset.py
A	F	git	_claude_pap/rq3_ins/ins_offset_cum.py
A	-	git	_claude_pap/rq3_ins/results_real/ins_offset.csv
A	-	git	_claude_pap/rq3_ins/results_real/ins_offset_cum.csv
A	-	git	_claude_pap/rq3_p2/.gitignore
B	F	git	_claude_pap/rq3_p2/FROZEN_AT_P2.txt
A	F	git	_claude_pap/rq3_p2/PAP_P2.md
D	-	ignored	_claude_pap/rq3_p2/__pycache__/run_p2.cpython-310.pyc
D	-	ignored	_claude_pap/rq3_p2/__pycache__/run_p2.cpython-313.pyc
D	-	ignored	_claude_pap/rq3_p2/fake0_w0.log
D	-	ignored	_claude_pap/rq3_p2/fake0_w1.log
A	-	git	_claude_pap/rq3_p2/freeze_p2.py
A	F	git	_claude_pap/rq3_p2/hashes_frozen_p2.json
C	-	git	_claude_pap/rq3_p2/patch_p2.py
D	-	ignored	_claude_pap/rq3_p2/results_fake_s0/jobs/P1.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s0/jobs/P1_exit.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s0/jobs/P1_h0.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s0/jobs/P1_pl.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s0/jobs/P2.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s0/jobs/P2_pl.json
A	-	ignored	_claude_pap/rq3_p2/results_fake_s0/jobs/P3.json
A	-	ignored	_claude_pap/rq3_p2/results_fake_s0/jobs/P3_pl.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s0/jobs/Q1.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s0/jobs/S1_nontr.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s0/jobs/S1_trans.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s0/jobs/S1_trans_post12.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s0/jobs/S1_trans_pre12.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s0/p2_results.csv
D	-	ignored	_claude_pap/rq3_p2/results_fake_s1/jobs/P1.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s1/jobs/P1_exit.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s1/jobs/P1_h0.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s1/jobs/P1_pl.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s1/jobs/P2.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s1/jobs/P2_pl.json
A	-	ignored	_claude_pap/rq3_p2/results_fake_s1/jobs/P3.json
A	-	ignored	_claude_pap/rq3_p2/results_fake_s1/jobs/P3_pl.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s1/jobs/Q1.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s1/jobs/S1_nontr.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s1/jobs/S1_trans.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s1/jobs/S1_trans_post12.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s1/jobs/S1_trans_pre12.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s1/p2_results.csv
D	-	ignored	_claude_pap/rq3_p2/results_fake_s10/jobs/P1.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s10/jobs/P1_exit.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s10/jobs/P1_h0.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s10/jobs/P1_perf.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s10/jobs/P1_pl.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s10/jobs/P2.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s10/jobs/P2_one.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s10/jobs/P2_pl.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s10/jobs/Q1.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s10/jobs/S1_nontr.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s10/jobs/S1_trans.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s10/jobs/S1_trans_post12.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s10/jobs/S1_trans_pre12.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s10/p2_results.csv
D	-	ignored	_claude_pap/rq3_p2/results_fake_s11/jobs/P1.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s11/jobs/P1_exit.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s11/jobs/P1_h0.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s11/jobs/P1_perf.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s11/jobs/P1_pl.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s11/jobs/P2.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s11/jobs/P2_one.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s11/jobs/P2_pl.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s11/jobs/Q1.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s11/jobs/S1_nontr.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s11/jobs/S1_trans.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s11/jobs/S1_trans_post12.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s11/jobs/S1_trans_pre12.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s11/p2_results.csv
D	-	ignored	_claude_pap/rq3_p2/results_fake_s12/jobs/P1.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s12/jobs/P1_exit.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s12/jobs/P1_h0.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s12/jobs/P1_perf.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s12/jobs/P1_pl.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s12/jobs/P2.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s12/jobs/P2_one.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s12/jobs/P2_pl.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s12/jobs/Q1.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s12/jobs/S1_nontr.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s12/jobs/S1_trans.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s12/jobs/S1_trans_post12.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s12/jobs/S1_trans_pre12.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s12/p2_results.csv
D	-	ignored	_claude_pap/rq3_p2/results_fake_s13/jobs/P1.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s13/jobs/P1_exit.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s13/jobs/P1_h0.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s13/jobs/P1_pl.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s13/jobs/P2.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s13/jobs/P2_pl.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s13/jobs/Q1.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s13/jobs/S1_nontr.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s13/jobs/S1_trans.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s13/p2_results.csv
D	-	ignored	_claude_pap/rq3_p2/results_fake_s2/jobs/P1.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s2/jobs/P1_exit.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s2/jobs/P1_h0.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s2/jobs/P1_pl.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s2/jobs/P2.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s2/jobs/P2_pl.json
A	-	ignored	_claude_pap/rq3_p2/results_fake_s2/jobs/P3.json
A	-	ignored	_claude_pap/rq3_p2/results_fake_s2/jobs/P3_pl.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s2/jobs/Q1.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s2/jobs/S1_nontr.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s2/jobs/S1_trans.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s2/jobs/S1_trans_post12.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s2/jobs/S1_trans_pre12.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s2/p2_results.csv
D	-	ignored	_claude_pap/rq3_p2/results_fake_s3/jobs/P1.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s3/jobs/P1_exit.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s3/jobs/P1_h0.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s3/jobs/P1_pl.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s3/jobs/P2.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s3/jobs/P2_pl.json
A	-	ignored	_claude_pap/rq3_p2/results_fake_s3/jobs/P3.json
A	-	ignored	_claude_pap/rq3_p2/results_fake_s3/jobs/P3_pl.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s3/jobs/Q1.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s3/jobs/S1_nontr.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s3/jobs/S1_trans.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s3/jobs/S1_trans_post12.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s3/jobs/S1_trans_pre12.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s3/p2_results.csv
D	-	ignored	_claude_pap/rq3_p2/results_fake_s4/jobs/P1.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s4/jobs/P1_exit.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s4/jobs/P1_h0.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s4/jobs/P1_pl.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s4/jobs/P2.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s4/jobs/P2_pl.json
A	-	ignored	_claude_pap/rq3_p2/results_fake_s4/jobs/P3.json
A	-	ignored	_claude_pap/rq3_p2/results_fake_s4/jobs/P3_pl.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s4/jobs/Q1.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s4/jobs/S1_nontr.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s4/jobs/S1_trans.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s4/jobs/S1_trans_post12.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s4/jobs/S1_trans_pre12.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s4/p2_results.csv
D	-	ignored	_claude_pap/rq3_p2/results_fake_s5/jobs/P1.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s5/jobs/P1_exit.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s5/jobs/P1_h0.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s5/jobs/P1_perf.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s5/jobs/P1_pl.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s5/jobs/P2.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s5/jobs/P2_one.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s5/jobs/P2_pl.json
A	-	ignored	_claude_pap/rq3_p2/results_fake_s5/jobs/P3.json
A	-	ignored	_claude_pap/rq3_p2/results_fake_s5/jobs/P3_pl.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s5/jobs/Q1.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s5/jobs/S1_nontr.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s5/jobs/S1_trans.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s5/jobs/S1_trans_post12.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s5/jobs/S1_trans_pre12.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s5/p2_results.csv
D	-	ignored	_claude_pap/rq3_p2/results_fake_s6/jobs/P1.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s6/jobs/P1_exit.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s6/jobs/P1_h0.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s6/jobs/P1_perf.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s6/jobs/P1_pl.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s6/jobs/P2.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s6/jobs/P2_one.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s6/jobs/P2_pl.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s6/jobs/Q1.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s6/jobs/S1_nontr.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s6/jobs/S1_trans.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s6/jobs/S1_trans_post12.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s6/jobs/S1_trans_pre12.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s6/p2_results.csv
D	-	ignored	_claude_pap/rq3_p2/results_fake_s7/jobs/P1.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s7/jobs/P1_exit.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s7/jobs/P1_h0.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s7/jobs/P1_perf.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s7/jobs/P1_pl.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s7/jobs/P2.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s7/jobs/P2_one.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s7/jobs/P2_pl.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s7/jobs/Q1.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s7/jobs/S1_nontr.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s7/jobs/S1_trans.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s7/jobs/S1_trans_post12.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s7/jobs/S1_trans_pre12.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s7/p2_results.csv
D	-	ignored	_claude_pap/rq3_p2/results_fake_s8/jobs/P1.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s8/jobs/P1_exit.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s8/jobs/P1_h0.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s8/jobs/P1_perf.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s8/jobs/P1_pl.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s8/jobs/P2.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s8/jobs/P2_one.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s8/jobs/P2_pl.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s8/jobs/Q1.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s8/jobs/S1_nontr.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s8/jobs/S1_trans.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s8/jobs/S1_trans_post12.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s8/jobs/S1_trans_pre12.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s8/p2_results.csv
D	-	ignored	_claude_pap/rq3_p2/results_fake_s9/jobs/P1.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s9/jobs/P1_exit.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s9/jobs/P1_h0.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s9/jobs/P1_perf.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s9/jobs/P1_pl.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s9/jobs/P2.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s9/jobs/P2_one.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s9/jobs/P2_pl.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s9/jobs/Q1.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s9/jobs/S1_nontr.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s9/jobs/S1_trans.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s9/jobs/S1_trans_post12.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s9/jobs/S1_trans_pre12.json
D	-	ignored	_claude_pap/rq3_p2/results_fake_s9/p2_results.csv
A	-	ignored	_claude_pap/rq3_p2/results_real/jobs/P1.json
A	-	ignored	_claude_pap/rq3_p2/results_real/jobs/P1_exit.json
A	-	ignored	_claude_pap/rq3_p2/results_real/jobs/P1_h0.json
A	-	ignored	_claude_pap/rq3_p2/results_real/jobs/P1_perf.json
A	-	ignored	_claude_pap/rq3_p2/results_real/jobs/P1_pl.json
A	-	ignored	_claude_pap/rq3_p2/results_real/jobs/P2.json
A	-	ignored	_claude_pap/rq3_p2/results_real/jobs/P2_one.json
A	-	ignored	_claude_pap/rq3_p2/results_real/jobs/P2_pl.json
A	-	ignored	_claude_pap/rq3_p2/results_real/jobs/Q1.json
A	-	ignored	_claude_pap/rq3_p2/results_real/jobs/S1_nontr.json
A	-	ignored	_claude_pap/rq3_p2/results_real/jobs/S1_trans.json
A	-	ignored	_claude_pap/rq3_p2/results_real/jobs/S1_trans_post12.json
A	-	ignored	_claude_pap/rq3_p2/results_real/jobs/S1_trans_pre12.json
A	-	git	_claude_pap/rq3_p2/results_real/p2_results.csv
A	F	git	_claude_pap/rq3_p2/run_p2.py
A	F	git	_claude_pap/rq3_p2/sesoi_p2.json
C	-	git	_claude_pap/rq3_p2/size_p2.py
A	-	git	_claude_pap/rq3_p3/.gitignore
B	F	git	_claude_pap/rq3_p3/FROZEN_AT_P3.txt
A	F	git	_claude_pap/rq3_p3/PAP_P3.md
D	-	ignored	_claude_pap/rq3_p3/__pycache__/run_p3.cpython-310.pyc
D	-	ignored	_claude_pap/rq3_p3/__pycache__/run_p3.cpython-313.pyc
A	-	git	_claude_pap/rq3_p3/freeze_p3.py
A	F	git	_claude_pap/rq3_p3/hashes_frozen_p3.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s0/jobs/I1_high.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s0/jobs/I1_low.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s0/jobs/I2_high.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s0/jobs/I2_low.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s0/jobs/I3_high.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s0/jobs/I3_low.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s0/p3_results.csv
D	-	ignored	_claude_pap/rq3_p3/results_fake_s1/jobs/I1_high.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s1/jobs/I1_low.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s1/jobs/I2_high.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s1/jobs/I2_low.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s1/jobs/I3_high.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s1/jobs/I3_low.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s1/p3_results.csv
D	-	ignored	_claude_pap/rq3_p3/results_fake_s2/jobs/I1_high.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s2/jobs/I1_low.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s2/jobs/I2_high.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s2/jobs/I2_low.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s2/jobs/I3_high.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s2/jobs/I3_low.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s2/p3_results.csv
D	-	ignored	_claude_pap/rq3_p3/results_fake_s3/jobs/I1_high.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s3/jobs/I1_low.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s3/jobs/I2_high.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s3/jobs/I2_low.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s3/jobs/I3_high.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s3/jobs/I3_low.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s3/p3_results.csv
D	-	ignored	_claude_pap/rq3_p3/results_fake_s4/jobs/I1_high.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s4/jobs/I1_low.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s4/jobs/I2_high.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s4/jobs/I2_low.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s4/jobs/I3_high.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s4/jobs/I3_low.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s4/p3_results.csv
D	-	ignored	_claude_pap/rq3_p3/results_fake_s5/jobs/I1_high.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s5/jobs/I1_low.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s5/jobs/I2_high.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s5/jobs/I2_low.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s5/jobs/I3_high.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s5/jobs/I3_low.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s5/p3_results.csv
D	-	ignored	_claude_pap/rq3_p3/results_fake_s6/jobs/I1_high.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s6/jobs/I1_low.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s6/jobs/I2_high.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s6/jobs/I2_low.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s6/jobs/I3_high.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s6/jobs/I3_low.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s6/p3_results.csv
D	-	ignored	_claude_pap/rq3_p3/results_fake_s7/jobs/I1_high.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s7/jobs/I1_low.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s7/jobs/I2_high.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s7/jobs/I2_low.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s7/jobs/I3_high.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s7/jobs/I3_low.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s7/p3_results.csv
D	-	ignored	_claude_pap/rq3_p3/results_fake_s8/jobs/I1_high.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s8/jobs/I1_low.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s8/jobs/I2_high.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s8/jobs/I2_low.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s8/jobs/I3_high.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s8/jobs/I3_low.json
D	-	ignored	_claude_pap/rq3_p3/results_fake_s8/p3_results.csv
A	-	ignored	_claude_pap/rq3_p3/results_real/jobs/I1_high.json
A	-	ignored	_claude_pap/rq3_p3/results_real/jobs/I1_low.json
A	-	ignored	_claude_pap/rq3_p3/results_real/jobs/I2_high.json
A	-	ignored	_claude_pap/rq3_p3/results_real/jobs/I2_low.json
A	-	ignored	_claude_pap/rq3_p3/results_real/jobs/I3_high.json
A	-	ignored	_claude_pap/rq3_p3/results_real/jobs/I3_low.json
A	-	git	_claude_pap/rq3_p3/results_real/p3_results.csv
A	F	git	_claude_pap/rq3_p3/run_p3.py
A	-	git	_claude_pap/rq3_rep/RESULTS_REP.md
A	F	git	_claude_pap/rq3_rep/rep_pyfixest.py
A	-	git	_claude_pap/rq3_rep/results_real/rep_pyfixest.csv
C	-	git	_claude_pap/rq3_rep/results_real/rep_pyfixest_log.txt
B	F	git	_claude_pap/rq3_rob/FROZEN_AT_ROB.txt
C	-	git	_claude_pap/rq3_rob/NOTES_LIT_2026-11-15.md
A	F	git	_claude_pap/rq3_rob/RULES_R1_R7.md
B	F	git	_claude_pap/rq3_rob/RULES_R1_R7.sha256
A	F	git	_claude_pap/rq3_rob/RULES_R8_R12.md
B	F	git	_claude_pap/rq3_rob/RULES_R8_R12.sha256
A	-	git	_claude_pap/rq3_rob/RUN_rob.sh
D	-	ignored	_claude_pap/rq3_rob/__pycache__/run_rob.cpython-310.pyc
D	-	ignored	_claude_pap/rq3_rob/__pycache__/run_rob.cpython-313.pyc
A	-	git	_claude_pap/rq3_rob/checks_d.py
A	F	git	_claude_pap/rq3_rob/checks_e.py
A	-	git	_claude_pap/rq3_rob/final_numbers.py
A	-	git	_claude_pap/rq3_rob/freeze_rob.py
A	F	git	_claude_pap/rq3_rob/hashes_frozen_rob.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/M_C1__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/M_C2__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/M_C2__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/M_C2__h3.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/M_C2__h4.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/M_C2__h5.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/M_C2__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/M_C3__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/M_C3__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/M_C4__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/M_C5__h2.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R10_C1__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R10_C2__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R10_C2__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R10_C2__h3.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R10_C2__h4.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R10_C2__h5.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R10_C2__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R10_C3__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R10_C3__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R10_C4__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R10_C5__h2.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R10o_C1__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R10o_C2__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R10o_C2__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R10o_C2__h3.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R10o_C2__h4.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R10o_C2__h5.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R10o_C2__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R10o_C3__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R10o_C3__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R10o_C4__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R10o_C5__h2.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R11b__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R12multi_AGLt0__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R12multi_LIQ0__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R12single_AGLt0__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R12single_LIQ0__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R1__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R3a_C1__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R3a_C2__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R3a_C2__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R3a_C2__h3.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R3a_C2__h4.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R3a_C2__h5.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R3a_C2__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R3a_C3__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R3a_C3__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R3a_C4__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R3a_C5__h2.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R3o_C1__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R3o_C2__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R3o_C2__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R3o_C2__h3.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R3o_C2__h4.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R3o_C2__h5.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R3o_C2__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R3o_C3__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R3o_C3__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R3o_C4__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R3o_C5__h2.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C1_dd0__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C1_dd1__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C1_dd2__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C1_dd3__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C1_dd4__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C1_dd5__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C1_dd6__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C1_dd7__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C1_dd8__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C1_dy2007__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C1_dy2008__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C1_dy2009__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C1_dy2010__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C1_dy2011__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C1_dy2012__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C1_dy2013__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C1_dy2014__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C1_dy2015__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C1_dy2016__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C1_dy2017__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C1_dy2018__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C1_dy2019__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dd0__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dd0__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dd0__h3.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dd0__h4.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dd0__h5.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dd0__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dd1__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dd1__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dd1__h3.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dd1__h4.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dd1__h5.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dd1__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dd2__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dd2__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dd2__h3.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dd2__h4.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dd2__h5.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dd2__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dd3__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dd3__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dd3__h3.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dd3__h4.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dd3__h5.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dd3__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dd4__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dd4__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dd4__h3.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dd4__h4.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dd4__h5.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dd4__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dd5__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dd5__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dd5__h3.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dd5__h4.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dd5__h5.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dd5__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dd6__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dd6__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dd6__h3.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dd6__h4.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dd6__h5.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dd6__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dd7__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dd7__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dd7__h3.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dd7__h4.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dd7__h5.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dd7__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dd8__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dd8__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dd8__h3.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dd8__h4.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dd8__h5.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dd8__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2007__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2007__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2007__h3.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2007__h4.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2007__h5.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2007__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2008__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2008__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2008__h3.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2008__h4.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2008__h5.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2008__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2009__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2009__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2009__h3.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2009__h4.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2009__h5.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2009__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2010__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2010__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2010__h3.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2010__h4.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2010__h5.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2010__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2011__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2011__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2011__h3.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2011__h4.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2011__h5.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2011__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2012__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2012__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2012__h3.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2012__h4.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2012__h5.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2012__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2013__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2013__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2013__h3.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2013__h4.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2013__h5.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2013__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2014__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2014__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2014__h3.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2014__h4.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2014__h5.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2014__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2015__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2015__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2015__h3.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2015__h4.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2015__h5.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2015__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2016__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2016__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2016__h3.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2016__h4.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2016__h5.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C2_dy2016__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C3_dd0__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C3_dd0__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C3_dd1__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C3_dd1__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C3_dd2__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C3_dd2__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C3_dd3__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C3_dd3__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C3_dd4__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C3_dd4__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C3_dd5__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C3_dd5__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C3_dd6__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C3_dd6__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C3_dd7__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C3_dd7__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C3_dd8__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C3_dd8__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C3_dy2007__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C3_dy2007__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C3_dy2008__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C3_dy2008__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C3_dy2009__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C3_dy2009__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C3_dy2010__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C3_dy2010__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C3_dy2011__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C3_dy2011__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C3_dy2012__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C3_dy2012__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C3_dy2013__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C3_dy2013__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C3_dy2014__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C3_dy2014__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C3_dy2015__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C3_dy2015__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C3_dy2016__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C3_dy2016__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C3_dy2017__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C3_dy2017__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C3_dy2018__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C3_dy2018__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C3_dy2019__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C3_dy2019__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C3_dy2020__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C3_dy2020__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C3_dy2021__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C3_dy2021__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C3_dy2022__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C3_dy2022__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C3_dy2023__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C3_dy2023__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C3_dy2024__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C3_dy2024__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C5_dd0__h2.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C5_dd1__h2.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C5_dd2__h2.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C5_dd3__h2.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C5_dd4__h2.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C5_dd5__h2.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C5_dd6__h2.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C5_dd7__h2.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C5_dd8__h2.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C5_dy2007__h2.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C5_dy2008__h2.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C5_dy2009__h2.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C5_dy2010__h2.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C5_dy2011__h2.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C5_dy2012__h2.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C5_dy2013__h2.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C5_dy2014__h2.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C5_dy2015__h2.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C5_dy2016__h2.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C5_dy2017__h2.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C5_dy2018__h2.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C5_dy2019__h2.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C5_dy2020__h2.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C5_dy2021__h2.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C5_dy2022__h2.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R4_C5_dy2023__h2.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R5__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R5__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R5o__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R5o__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R6_C1__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R6_C4__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R6_P1__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R7cold_C1__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R7cold_C4__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R7cold_P1__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R7hot_C1__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R7hot_C4__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R7hot_P1__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R8a_C1__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R8a_C2__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R8a_C2__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R8a_C2__h3.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R8a_C2__h4.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R8a_C2__h5.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R8a_C2__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R8a_C3__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R8a_C3__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R8a_C4__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R8a_C5__h2.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R8o_C1__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R8o_C2__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R8o_C2__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R8o_C2__h3.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R8o_C2__h4.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R8o_C2__h5.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R8o_C2__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R8o_C3__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R8o_C3__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R8o_C4__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R8o_C5__h2.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R9_C1__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R9_C2__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R9_C2__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R9_C2__h3.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R9_C2__h4.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R9_C2__h5.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R9_C2__h6.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R9_C3__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R9_C3__h1.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R9_C4__h0.json
D	-	ignored	_claude_pap/rq3_rob/results_fake_s7/jobs/R9_C5__h2.json
D	-	untracked	_claude_pap/rq3_rob/results_fake_s7/rob_results.csv
D	-	untracked	_claude_pap/rq3_rob/results_fake_s7/rob_verdicts.md
A	-	git	_claude_pap/rq3_rob/results_real/checks_d.json
A	-	git	_claude_pap/rq3_rob/results_real/checks_e.json
C	-	git	_claude_pap/rq3_rob/results_real/checks_log.txt
C	-	git	_claude_pap/rq3_rob/results_real/collect_log.txt
A	-	git	_claude_pap/rq3_rob/results_real/final_numbers.csv
A	-	git	_claude_pap/rq3_rob/results_real/final_numbers_note.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/M_C1__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/M_C2__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/M_C2__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/M_C2__h3.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/M_C2__h4.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/M_C2__h5.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/M_C2__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/M_C3__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/M_C3__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/M_C4__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/M_C5__h2.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R10_C1__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R10_C2__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R10_C2__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R10_C2__h3.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R10_C2__h4.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R10_C2__h5.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R10_C2__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R10_C3__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R10_C3__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R10_C4__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R10_C5__h2.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R10o_C1__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R10o_C2__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R10o_C2__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R10o_C2__h3.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R10o_C2__h4.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R10o_C2__h5.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R10o_C2__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R10o_C3__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R10o_C3__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R10o_C4__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R10o_C5__h2.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R11b__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R12multi_AGLt0__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R12multi_LIQ0__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R12single_AGLt0__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R12single_LIQ0__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R1__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R3a_C1__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R3a_C2__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R3a_C2__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R3a_C2__h3.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R3a_C2__h4.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R3a_C2__h5.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R3a_C2__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R3a_C3__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R3a_C3__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R3a_C4__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R3a_C5__h2.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R3o_C1__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R3o_C2__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R3o_C2__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R3o_C2__h3.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R3o_C2__h4.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R3o_C2__h5.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R3o_C2__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R3o_C3__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R3o_C3__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R3o_C4__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R3o_C5__h2.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C1_dd0__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C1_dd1__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C1_dd2__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C1_dd3__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C1_dd4__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C1_dd5__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C1_dd6__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C1_dd7__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C1_dd8__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C1_dy2007__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C1_dy2008__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C1_dy2009__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C1_dy2010__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C1_dy2011__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C1_dy2012__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C1_dy2013__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C1_dy2014__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C1_dy2015__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C1_dy2016__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C1_dy2017__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C1_dy2018__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C1_dy2019__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dd0__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dd0__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dd0__h3.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dd0__h4.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dd0__h5.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dd0__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dd1__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dd1__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dd1__h3.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dd1__h4.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dd1__h5.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dd1__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dd2__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dd2__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dd2__h3.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dd2__h4.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dd2__h5.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dd2__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dd3__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dd3__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dd3__h3.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dd3__h4.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dd3__h5.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dd3__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dd4__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dd4__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dd4__h3.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dd4__h4.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dd4__h5.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dd4__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dd5__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dd5__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dd5__h3.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dd5__h4.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dd5__h5.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dd5__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dd6__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dd6__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dd6__h3.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dd6__h4.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dd6__h5.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dd6__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dd7__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dd7__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dd7__h3.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dd7__h4.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dd7__h5.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dd7__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dd8__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dd8__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dd8__h3.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dd8__h4.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dd8__h5.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dd8__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2007__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2007__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2007__h3.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2007__h4.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2007__h5.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2007__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2008__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2008__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2008__h3.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2008__h4.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2008__h5.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2008__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2009__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2009__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2009__h3.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2009__h4.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2009__h5.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2009__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2010__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2010__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2010__h3.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2010__h4.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2010__h5.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2010__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2011__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2011__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2011__h3.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2011__h4.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2011__h5.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2011__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2012__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2012__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2012__h3.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2012__h4.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2012__h5.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2012__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2013__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2013__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2013__h3.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2013__h4.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2013__h5.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2013__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2014__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2014__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2014__h3.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2014__h4.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2014__h5.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2014__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2015__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2015__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2015__h3.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2015__h4.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2015__h5.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2015__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2016__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2016__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2016__h3.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2016__h4.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2016__h5.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C2_dy2016__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C3_dd0__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C3_dd0__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C3_dd1__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C3_dd1__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C3_dd2__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C3_dd2__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C3_dd3__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C3_dd3__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C3_dd4__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C3_dd4__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C3_dd5__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C3_dd5__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C3_dd6__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C3_dd6__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C3_dd7__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C3_dd7__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C3_dd8__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C3_dd8__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C3_dy2007__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C3_dy2007__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C3_dy2008__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C3_dy2008__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C3_dy2009__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C3_dy2009__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C3_dy2010__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C3_dy2010__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C3_dy2011__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C3_dy2011__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C3_dy2012__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C3_dy2012__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C3_dy2013__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C3_dy2013__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C3_dy2014__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C3_dy2014__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C3_dy2015__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C3_dy2015__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C3_dy2016__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C3_dy2016__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C3_dy2017__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C3_dy2017__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C3_dy2018__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C3_dy2018__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C3_dy2019__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C3_dy2019__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C3_dy2020__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C3_dy2020__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C3_dy2021__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C3_dy2021__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C3_dy2022__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C3_dy2022__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C3_dy2023__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C3_dy2023__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C3_dy2024__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C3_dy2024__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C5_dd0__h2.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C5_dd1__h2.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C5_dd2__h2.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C5_dd3__h2.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C5_dd4__h2.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C5_dd5__h2.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C5_dd6__h2.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C5_dd7__h2.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C5_dd8__h2.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C5_dy2007__h2.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C5_dy2008__h2.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C5_dy2009__h2.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C5_dy2010__h2.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C5_dy2011__h2.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C5_dy2012__h2.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C5_dy2013__h2.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C5_dy2014__h2.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C5_dy2015__h2.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C5_dy2016__h2.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C5_dy2017__h2.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C5_dy2018__h2.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C5_dy2019__h2.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C5_dy2020__h2.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C5_dy2021__h2.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C5_dy2022__h2.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R4_C5_dy2023__h2.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R5__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R5__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R5o__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R5o__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R6_C1__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R6_C4__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R6_P1__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R7cold_C1__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R7cold_C4__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R7cold_P1__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R7hot_C1__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R7hot_C4__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R7hot_P1__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R8a_C1__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R8a_C2__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R8a_C2__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R8a_C2__h3.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R8a_C2__h4.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R8a_C2__h5.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R8a_C2__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R8a_C3__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R8a_C3__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R8a_C4__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R8a_C5__h2.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R8o_C1__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R8o_C2__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R8o_C2__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R8o_C2__h3.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R8o_C2__h4.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R8o_C2__h5.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R8o_C2__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R8o_C3__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R8o_C3__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R8o_C4__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R8o_C5__h2.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R9_C1__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R9_C2__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R9_C2__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R9_C2__h3.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R9_C2__h4.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R9_C2__h5.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R9_C2__h6.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R9_C3__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R9_C3__h1.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R9_C4__h0.json
A	-	ignored	_claude_pap/rq3_rob/results_real/jobs/R9_C5__h2.json
C	-	git	_claude_pap/rq3_rob/results_real/log_w0.txt
C	-	git	_claude_pap/rq3_rob/results_real/log_w1.txt
C	-	git	_claude_pap/rq3_rob/results_real/log_w2.txt
A	-	git	_claude_pap/rq3_rob/results_real/rob_results.csv
A	-	git	_claude_pap/rq3_rob/results_real/rob_verdicts.md
A	F	git	_claude_pap/rq3_rob/run_rob.py
A	F	git	_claude_pap/rq3_v2/10_run_rq3_v2.py
B	F	git	_claude_pap/rq3_v2/T0_checks.py
B	F	git	_claude_pap/rq3_v2/T1_time_and_placebo.py
B	F	git	_claude_pap/rq3_v2/T2_lead_corr.py
B	F	git	_claude_pap/rq3_v2/T3_size_yearperm.py
B	F	git	_claude_pap/rq3_v2/T4_variants_perm.py
B	F	git	_claude_pap/rq3_v2/T5_perm_infra.py
B	F	git	_claude_pap/rq3_v2/T6_ri_mde.py
D	-	ignored	_claude_pap/rq3_v2/__pycache__/_v2_build.cpython-313.pyc
D	-	ignored	_claude_pap/rq3_v2/__pycache__/_v2_ri.cpython-313.pyc
D	-	ignored	_claude_pap/rq3_v2/__pycache__/_v2_spec.cpython-313.pyc
A	F	git	_claude_pap/rq3_v2/_v2_build.py
B	F	git	_claude_pap/rq3_v2/_v2_fast.py
A	F	git	_claude_pap/rq3_v2/_v2_ri.py
A	F	git	_claude_pap/rq3_v2/_v2_spec.py
C	-	ignored	_claude_pap/rq3_v2/out/DECISIONS_backup_before_v2.md
C	-	ignored	_claude_pap/rq3_v2/out/T0_checks_output.txt
C	-	ignored	_claude_pap/rq3_v2/out/T1_placebo_lead.csv
C	-	ignored	_claude_pap/rq3_v2/out/T1_stdout.txt
C	-	ignored	_claude_pap/rq3_v2/out/T3_S_prov_cum_h0_0.txt
C	-	ignored	_claude_pap/rq3_v2/out/T3_S_prov_cum_h0_0_301.txt
C	-	ignored	_claude_pap/rq3_v2/out/T3_S_prov_cum_h0_0_311.csv
C	-	ignored	_claude_pap/rq3_v2/out/T3_S_prov_cum_h0_0_311.txt
C	-	ignored	_claude_pap/rq3_v2/out/T3_dALLOW_h0_1.txt
C	-	ignored	_claude_pap/rq3_v2/out/T3_dALLOW_h0_1_101.txt
C	-	ignored	_claude_pap/rq3_v2/out/T3_dALLOW_h0_1_102.txt
C	-	ignored	_claude_pap/rq3_v2/out/T3_dALLOW_h0_1_111.csv
C	-	ignored	_claude_pap/rq3_v2/out/T3_dALLOW_h0_1_111.txt
C	-	ignored	_claude_pap/rq3_v2/out/T3_dALLOW_h0_1_112.csv
C	-	ignored	_claude_pap/rq3_v2/out/T3_dALLOW_h0_1_112.txt
C	-	ignored	_claude_pap/rq3_v2/out/T3_dLIQ_h0_0.txt
C	-	ignored	_claude_pap/rq3_v2/out/T3_dLIQ_h0_0_201.txt
C	-	ignored	_claude_pap/rq3_v2/out/T3_dLIQ_h0_0_211.csv
C	-	ignored	_claude_pap/rq3_v2/out/T3_dLIQ_h0_0_211.txt
C	-	ignored	_claude_pap/rq3_v2/out/T4_v0.txt
C	-	ignored	_claude_pap/rq3_v2/out/T4_v1.txt
C	-	ignored	_claude_pap/rq3_v2/out/T4_v2.txt
C	-	ignored	_claude_pap/rq3_v2/out/T6_a.txt
C	-	ignored	_claude_pap/rq3_v2/out/T6_b.txt
C	-	ignored	_claude_pap/rq3_v2/out/T6_c.txt
C	-	ignored	_claude_pap/rq3_v2/out/T6_d.txt
C	-	ignored	_claude_pap/rq3_v2/out/dl_dAGP.txt
C	-	ignored	_claude_pap/rq3_v2/out/dl_dLIQ.txt
C	-	ignored	_claude_pap/rq3_v2/out/dl_dLOAN.txt
C	-	ignored	_claude_pap/rq3_v2/out/dry_w0.txt
C	-	ignored	_claude_pap/rq3_v2/out/dry_w1.txt
C	-	ignored	_claude_pap/rq3_v2/out/dry_w2.txt
C	-	ignored	_claude_pap/rq3_v2/out/dry_w3.txt
C	-	ignored	_claude_pap/rq3_v2/out/e_w0.txt
C	-	ignored	_claude_pap/rq3_v2/out/e_w1.txt
C	-	ignored	_claude_pap/rq3_v2/out/e_w2.txt
C	-	ignored	_claude_pap/rq3_v2/out/e_w3.txt
C	-	ignored	_claude_pap/rq3_v2/out/eri_dAGP.txt
C	-	ignored	_claude_pap/rq3_v2/out/eri_dDEP.txt
C	-	ignored	_claude_pap/rq3_v2/out/eri_dLOAN.txt
C	-	ignored	_claude_pap/rq3_v2/out/eri_dNONAG.txt
C	-	ignored	_claude_pap/rq3_v2/out/p_0.txt
C	-	ignored	_claude_pap/rq3_v2/out/p_1.txt
C	-	ignored	_claude_pap/rq3_v2/out/p_2.txt
C	-	ignored	_claude_pap/rq3_v2/out/p_3.txt
A	-	ignored	_claude_pap/rq3_v2/out/panel_v2.parquet
C	-	ignored	_claude_pap/rq3_v2/out/pd_0_dALLOW_cond.txt
C	-	ignored	_claude_pap/rq3_v2/out/pd_0_dLIQ.txt
C	-	ignored	_claude_pap/rq3_v2/out/pd_0_prov.txt
C	-	ignored	_claude_pap/rq3_v2/out/pd_0_prov_cond.txt
C	-	ignored	_claude_pap/rq3_v2/out/pd_1_dALLOW_cond.txt
C	-	ignored	_claude_pap/rq3_v2/out/pd_1_dLIQ.txt
C	-	ignored	_claude_pap/rq3_v2/out/pd_1_prov_cond.txt
C	-	ignored	_claude_pap/rq3_v2/out/pd_2_dALLOW_cond.txt
C	-	ignored	_claude_pap/rq3_v2/out/pd_2_dLIQ.txt
C	-	ignored	_claude_pap/rq3_v2/out/pd_2_prov_cond.txt
C	-	ignored	_claude_pap/rq3_v2/out/pending.txt
C	-	ignored	_claude_pap/rq3_v2/out/real_w0.txt
C	-	ignored	_claude_pap/rq3_v2/out/real_w1.txt
C	-	ignored	_claude_pap/rq3_v2/out/real_w2.txt
C	-	ignored	_claude_pap/rq3_v2/out/real_w3.txt
C	-	ignored	_claude_pap/rq3_v2/out/rpd_0_dLIQ.txt
C	-	ignored	_claude_pap/rq3_v2/out/rpd_0_prov_cond.txt
C	-	ignored	_claude_pap/rq3_v2/out/rpd_0a.txt
C	-	ignored	_claude_pap/rq3_v2/out/rpd_1_dALLOW_cond.txt
C	-	ignored	_claude_pap/rq3_v2/out/rpd_1_dLIQ.txt
C	-	ignored	_claude_pap/rq3_v2/out/rpd_1_dallow.txt
C	-	ignored	_claude_pap/rq3_v2/out/rpd_1_prov_cond.txt
C	-	ignored	_claude_pap/rq3_v2/out/rpd_2_dALLOW_cond.txt
C	-	ignored	_claude_pap/rq3_v2/out/rpd_2_dLIQ.txt
C	-	ignored	_claude_pap/rq3_v2/out/rpd_2_prov_cond.txt
C	-	git	_claude_pap/rq3_v2/results/prep_log.txt
A	-	git	_claude_pap/rq3_v2/results/primary_ri_results.csv
C	-	git	_claude_pap/rq3_v2/results/specs_run_v2.csv
C	-	git	_claude_pap/rq3_v2/results/table1_descriptives.csv
D	-	git	_claude_pap/rq3_v2/results_dry/prep_log.txt
D	-	git	_claude_pap/rq3_v2/results_dry/primary_ri_results.csv
D	-	git	_claude_pap/rq3_v2/results_dry/specs_run_v2.csv
C	-	git	_claude_pap/rq3_v21/DECISIONS_backup_before_v21.md
B	F	git	_claude_pap/rq3_v21/_v21.py
D	-	git	_claude_pap/rq3_v21/dry1.txt
D	-	git	_claude_pap/rq3_v21/dry2.txt
D	-	git	_claude_pap/rq3_v21/dry3.txt
C	-	git	_claude_pap/rq3_v21/r1.txt
C	-	git	_claude_pap/rq3_v21/r2.txt
C	-	git	_claude_pap/rq3_v21/r3.txt
C	-	git	_claude_pap/rq3_v21/r4.txt
C	-	git	_claude_pap/rq3_v21/results/specs_run_v21.csv
C	-	git	_claude_pap/rq3_v21/results/v21_ri_results.csv
D	-	git	_claude_pap/rq3_v21/results_dry/specs_run_v21.csv
D	-	git	_claude_pap/rq3_v21/results_dry/v21_ri_results.csv
C	-	git	_claude_pap/rq3_v21/ri0.txt
C	-	git	_claude_pap/rq3_v21/ri1.txt
C	-	git	_claude_pap/rq3_v21/ri2.txt
C	-	git	_claude_pap/rq3_v21/ri3.txt
C	-	git	_claude_pap/rq3_v22/results/district_heat.csv
C	-	git	_claude_pap/rq3_v22/results/v22_results.csv
B	F	git	_claude_pap/rq3_v22/run_v22.py
B	F	git	_claude_pap/rq3_v23/_v23.py
C	-	git	_claude_pap/rq3_v23/r0.txt
C	-	git	_claude_pap/rq3_v23/r1.txt
C	-	git	_claude_pap/rq3_v23/r2.txt
C	-	git	_claude_pap/rq3_v23/results/specs_run_v23.csv
C	-	git	_claude_pap/rq3_v23/results/v23_ri_results.csv
C	-	git	_claude_pap/rq3_v23/w0.txt
C	-	git	_claude_pap/rq3_v23/w1.txt
C	-	git	_claude_pap/rq3_v23/w2.txt
B	F	git	_claude_pap/rq3_v24/_v24.py
C	-	git	_claude_pap/rq3_v24/county_check.py
C	-	git	_claude_pap/rq3_v24/r0.txt
C	-	git	_claude_pap/rq3_v24/r1.txt
C	-	git	_claude_pap/rq3_v24/r2.txt
C	-	git	_claude_pap/rq3_v24/results/county_check.csv
C	-	git	_claude_pap/rq3_v24/results/specs_run_v24.csv
C	-	git	_claude_pap/rq3_v24/results/v24_ri_results.csv
C	-	git	_claude_pap/rq3_v24/w0.txt
C	-	git	_claude_pap/rq3_v24/w1.txt
C	-	git	_claude_pap/rq3_v24/w2.txt
C	-	git	_claude_pap/rq3_v2_explore/E2_distlag.py
C	-	git	_claude_pap/rq3_v2_explore/E_results_long.csv
C	-	git	_claude_pap/rq3_v2_explore/E_ri.py
C	-	git	_claude_pap/rq3_v2_explore/E_run.py
C	-	git	_claude_pap/rq3_v2_explore/README.md
A	-	git	_claude_pap/rq3_v3/DATA_DICTIONARY_v3.md
A	-	git	_claude_pap/rq3_v3/QA_REPORT_v3.md
A	-	git	_claude_pap/rq3_v3/README_v3.md
A	-	git	_claude_pap/rq3_v3/RUN_v3.sh
D	-	ignored	_claude_pap/rq3_v3/__pycache__/_v3_spec.cpython-310.pyc
D	-	ignored	_claude_pap/rq3_v3/__pycache__/_v3_spec.cpython-313.pyc
D	-	ignored	_claude_pap/rq3_v3/__pycache__/build_v3.cpython-310.pyc
D	-	ignored	_claude_pap/rq3_v3/__pycache__/build_v3.cpython-313.pyc
D	-	ignored	_claude_pap/rq3_v3/__pycache__/explore_v3.cpython-310.pyc
D	-	ignored	_claude_pap/rq3_v3/__pycache__/run_v3.cpython-310.pyc
A	F	git	_claude_pap/rq3_v3/_v3_spec.py
A	F	git	_claude_pap/rq3_v3/build_v3.py
A	F	git	_claude_pap/rq3_v3/data/build_drought.py
A	F	git	_claude_pap/rq3_v3/data/codebook_v3.csv
A	F	git	_claude_pap/rq3_v3/data/fetch_usdm.py
A	F	git	_claude_pap/rq3_v3/data/make_codebook.py
A	-	git	_claude_pap/rq3_v3/explore_v3.py
A	-	ignored	_claude_pap/rq3_v3/out
A	-	git	_claude_pap/rq3_v3/qa/attrition.csv
A	-	git	_claude_pap/rq3_v3/qa/coverage_by_farmshare.csv
A	-	git	_claude_pap/rq3_v3/qa/heat_drought_corr.csv
A	-	git	_claude_pap/rq3_v3/qa/heat_drought_corr_by_year.csv
A	-	git	_claude_pap/rq3_v3/qa/obs_C2_cecl_window.csv
A	-	git	_claude_pap/rq3_v3/qa/obs_by_outcome_h.csv
A	-	git	_claude_pap/rq3_v3/qa/outcome_describe.csv
A	-	git	_claude_pap/rq3_v3/qa/qa_summary.json
A	-	git	_claude_pap/rq3_v3/qa_v3.py
A	-	git	_claude_pap/rq3_v3/results_explore/e3_wy.csv
A	-	git	_claude_pap/rq3_v3/results_explore/explore_results.csv
A	-	ignored	_claude_pap/rq3_v3/results_explore/jobs/E1_C1_6.json
A	-	ignored	_claude_pap/rq3_v3/results_explore/jobs/E1_C2_0.json
A	-	ignored	_claude_pap/rq3_v3/results_explore/jobs/E1_C2_1.json
A	-	ignored	_claude_pap/rq3_v3/results_explore/jobs/E1_C2_3.json
A	-	ignored	_claude_pap/rq3_v3/results_explore/jobs/E1_C2_4.json
A	-	ignored	_claude_pap/rq3_v3/results_explore/jobs/E1_C2_5.json
A	-	ignored	_claude_pap/rq3_v3/results_explore/jobs/E1_C2_6.json
A	-	ignored	_claude_pap/rq3_v3/results_explore/jobs/E1_C3_0.json
A	-	ignored	_claude_pap/rq3_v3/results_explore/jobs/E1_C3_1.json
A	-	ignored	_claude_pap/rq3_v3/results_explore/jobs/E1_C4_0.json
A	-	ignored	_claude_pap/rq3_v3/results_explore/jobs/E1_C5_2.json
A	-	ignored	_claude_pap/rq3_v3/results_explore/jobs/E2_base_C3_0.json
A	-	ignored	_claude_pap/rq3_v3/results_explore/jobs/E2_base_C3_1.json
A	-	ignored	_claude_pap/rq3_v3/results_explore/jobs/E2_base_PL2.json
A	-	ignored	_claude_pap/rq3_v3/results_explore/jobs/E2_base_PL3.json
A	-	ignored	_claude_pap/rq3_v3/results_explore/jobs/E2_lagheat_C3_0.json
A	-	ignored	_claude_pap/rq3_v3/results_explore/jobs/E2_lagheat_C3_1.json
A	-	ignored	_claude_pap/rq3_v3/results_explore/jobs/E2_lagheat_PL2.json
A	-	ignored	_claude_pap/rq3_v3/results_explore/jobs/E2_lagheat_PL3.json
A	-	ignored	_claude_pap/rq3_v3/results_explore/jobs/E2_meanrev_C3_0.json
A	-	ignored	_claude_pap/rq3_v3/results_explore/jobs/E2_meanrev_C3_1.json
A	-	ignored	_claude_pap/rq3_v3/results_explore/jobs/E2_meanrev_PL2.json
A	-	ignored	_claude_pap/rq3_v3/results_explore/jobs/E2_meanrev_PL3.json
A	-	ignored	_claude_pap/rq3_v3/results_explore/jobs/E3_dAG.json
A	-	ignored	_claude_pap/rq3_v3/results_explore/jobs/E3_dCASH.json
A	-	ignored	_claude_pap/rq3_v3/results_explore/jobs/E3_dDEP.json
A	-	ignored	_claude_pap/rq3_v3/results_explore/jobs/E3_dL.json
A	-	ignored	_claude_pap/rq3_v3/results_explore/jobs/E3_dLA.json
A	-	ignored	_claude_pap/rq3_v3/results_explore/jobs/E3_dNONAG.json
A	-	ignored	_claude_pap/rq3_v3/results_explore/jobs/E3_dSEC.json
A	-	ignored	_claude_pap/rq3_v3/results_explore/jobs/E3_dTA.json
A	-	ignored	_claude_pap/rq3_v3/results_explore/jobs/E4_C2_0.json
A	-	ignored	_claude_pap/rq3_v3/results_explore/jobs/E4_C2_1.json
A	-	ignored	_claude_pap/rq3_v3/results_explore/jobs/E4_C2_3.json
A	-	ignored	_claude_pap/rq3_v3/results_explore/jobs/E4_C2_4.json
A	-	ignored	_claude_pap/rq3_v3/results_explore/jobs/E4_C2_5.json
A	-	ignored	_claude_pap/rq3_v3/results_explore/jobs/E4_C2_6.json
D	-	git	_claude_pap/rq3_v3/results_fake_s0/check_identity.json
D	-	git	_claude_pap/rq3_v3/results_fake_s0/collect_summary.json
D	-	git	_claude_pap/rq3_v3/results_fake_s0/designs.csv
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/CHK.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/P1.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/P1_exit.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/P1_h0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/P1_pl.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/P2.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/P2_pl.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/P3.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/P3_pl.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/Q1.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_EX_1.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_EX_2.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_EX_3.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_EX_4.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_EX_5.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_EX_6.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_LP_C1_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_LP_C1_1.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_LP_C1_2.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_LP_C1_3.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_LP_C1_4.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_LP_C1_5.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_LP_C1_6.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_LP_C2_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_LP_C2_1.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_LP_C2_2.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_LP_C2_3.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_LP_C2_4.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_LP_C2_5.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_LP_C2_6.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_LP_C3_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_LP_C3_1.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_LP_C3_2.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_LP_C3_3.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_LP_C3_4.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_LP_C3_5.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_LP_C3_6.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_LP_C4_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_LP_C4_1.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_LP_C4_2.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_LP_C4_3.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_LP_C4_4.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_LP_C4_5.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_LP_C4_6.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_LP_C5_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_LP_C5_1.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_LP_C5_2.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_LP_C5_3.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_LP_C5_4.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_LP_C5_5.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_LP_C5_6.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_PL_C1_m2.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_PL_C1_m3.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_PL_C2_m2.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_PL_C2_m3.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_PL_C3_m2.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_PL_C3_m3.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_PL_C4_m2.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_PL_C4_m3.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_PL_C5_m2.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_PL_C5_m3.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_TH_C1_6.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_TH_C1_fl_6.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_TH_C2_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_TH_C2_1.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_TH_C2_3.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_TH_C2_4.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_TH_C2_5.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_TH_C2_6.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_TH_C3_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_TH_C3_1.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_TH_C3_ag_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_TH_C3_ag_1.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_TH_C3_fl_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_TH_C3_fl_1.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_TH_C4_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_TH_C4_dd0_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_TH_C4_dd1_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_TH_C4_dd2_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_TH_C4_dd3_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_TH_C4_dd4_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_TH_C4_dd5_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_TH_C4_dd6_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_TH_C4_dd7_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_TH_C4_dd8_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_TH_C4_dy2007_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_TH_C4_dy2008_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_TH_C4_dy2009_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_TH_C4_dy2010_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_TH_C4_dy2011_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_TH_C4_dy2012_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_TH_C4_dy2013_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_TH_C4_dy2014_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_TH_C4_dy2015_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_TH_C4_dy2016_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_TH_C4_dy2017_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_TH_C4_dy2018_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_TH_C4_dy2019_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_TH_C4_dy2020_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_TH_C4_dy2021_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_TH_C4_dy2022_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_TH_C4_dy2023_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_TH_C4_dy2024_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_TH_C5_2.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/RI_TH_C5_ag_2.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/S1_nontr.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/S1_trans.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/S1_trans_post12.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/S1_trans_pre12.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/SE_TH_C1_6.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0/jobs/SE_TH_C4_0.json
D	-	git	_claude_pap/rq3_v3/results_fake_s0/perm_theta.npz
D	-	git	_claude_pap/rq3_v3/results_fake_s0/v3_confirmatory.csv
D	-	git	_claude_pap/rq3_v3/results_fake_s0/v3_lp_long.csv
D	-	git	_claude_pap/rq3_v3/results_fake_s0/v3_robust.csv
D	-	git	_claude_pap/rq3_v3/results_fake_s0_dr/collect_summary.json
D	-	git	_claude_pap/rq3_v3/results_fake_s0_dr/designs.csv
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0_dr/jobs/CHK.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0_dr/jobs/RI_TH_C1_6.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0_dr/jobs/RI_TH_C2_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0_dr/jobs/RI_TH_C2_1.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0_dr/jobs/RI_TH_C2_3.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0_dr/jobs/RI_TH_C2_4.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0_dr/jobs/RI_TH_C2_5.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0_dr/jobs/RI_TH_C2_6.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0_dr/jobs/RI_TH_C3_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0_dr/jobs/RI_TH_C3_1.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0_dr/jobs/RI_TH_C4_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s0_dr/jobs/RI_TH_C5_2.json
D	-	git	_claude_pap/rq3_v3/results_fake_s0_dr/perm_theta.npz
D	-	git	_claude_pap/rq3_v3/results_fake_s0_dr/v3_confirmatory.csv
D	-	git	_claude_pap/rq3_v3/results_fake_s0_dr/v3_lp_long.csv
D	-	git	_claude_pap/rq3_v3/results_fake_s0_dr/v3_robust.csv
D	-	untracked	_claude_pap/rq3_v3/results_fake_s7/check_identity.json
D	-	git	_claude_pap/rq3_v3/results_fake_s7/collect_summary.json
D	-	git	_claude_pap/rq3_v3/results_fake_s7/designs.csv
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/CHK.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_EX_1.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_EX_2.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_EX_3.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_EX_4.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_EX_5.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_EX_6.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_LP_C1_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_LP_C1_1.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_LP_C1_2.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_LP_C1_3.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_LP_C1_4.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_LP_C1_5.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_LP_C1_6.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_LP_C2_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_LP_C2_1.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_LP_C2_2.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_LP_C2_3.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_LP_C2_4.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_LP_C2_5.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_LP_C2_6.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_LP_C3_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_LP_C3_1.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_LP_C3_2.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_LP_C3_3.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_LP_C3_4.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_LP_C3_5.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_LP_C3_6.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_LP_C4_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_LP_C4_1.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_LP_C4_2.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_LP_C4_3.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_LP_C4_4.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_LP_C4_5.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_LP_C4_6.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_LP_C5_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_LP_C5_1.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_LP_C5_2.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_LP_C5_3.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_LP_C5_4.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_LP_C5_5.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_LP_C5_6.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_PL_C1_m2.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_PL_C1_m3.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_PL_C2_m2.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_PL_C2_m3.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_PL_C3_m2.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_PL_C3_m3.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_PL_C4_m2.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_PL_C4_m3.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_PL_C5_m2.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_PL_C5_m3.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_TH_C1_6.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_TH_C1_early_1.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_TH_C1_fl_6.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_TH_C1_late_2.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_TH_C1_late_6.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_TH_C2_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_TH_C2_1.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_TH_C2_3.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_TH_C2_4.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_TH_C2_5.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_TH_C2_6.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_TH_C3_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_TH_C3_1.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_TH_C3_ag_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_TH_C3_ag_1.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_TH_C3_fl_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_TH_C3_fl_1.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_TH_C4_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_TH_C4_dd0_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_TH_C4_dd1_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_TH_C4_dd2_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_TH_C4_dd3_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_TH_C4_dd4_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_TH_C4_dd5_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_TH_C4_dd6_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_TH_C4_dd7_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_TH_C4_dd8_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_TH_C4_dy2007_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_TH_C4_dy2008_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_TH_C4_dy2009_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_TH_C4_dy2010_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_TH_C4_dy2011_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_TH_C4_dy2012_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_TH_C4_dy2013_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_TH_C4_dy2014_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_TH_C4_dy2015_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_TH_C4_dy2016_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_TH_C4_dy2017_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_TH_C4_dy2018_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_TH_C4_dy2019_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_TH_C4_dy2020_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_TH_C4_dy2021_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_TH_C4_dy2022_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_TH_C4_dy2023_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_TH_C4_dy2024_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_TH_C5_2.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/RI_TH_C5_ag_2.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7/jobs/SE_TH_C1_6.json
D	-	git	_claude_pap/rq3_v3/results_fake_s7/perm_theta.npz
A	-	git	_claude_pap/rq3_v3/results_fake_s7/v3_confirmatory.csv
D	-	git	_claude_pap/rq3_v3/results_fake_s7/v3_lp_long.csv
D	-	git	_claude_pap/rq3_v3/results_fake_s7/v3_robust.csv
D	-	untracked	_claude_pap/rq3_v3/results_fake_s7_dr/collect_summary.json
D	-	git	_claude_pap/rq3_v3/results_fake_s7_dr/designs.csv
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7_dr/jobs/CHK.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7_dr/jobs/RI_TH_C1_6.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7_dr/jobs/RI_TH_C2_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7_dr/jobs/RI_TH_C2_1.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7_dr/jobs/RI_TH_C2_3.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7_dr/jobs/RI_TH_C2_4.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7_dr/jobs/RI_TH_C2_5.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7_dr/jobs/RI_TH_C2_6.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7_dr/jobs/RI_TH_C3_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7_dr/jobs/RI_TH_C3_1.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7_dr/jobs/RI_TH_C4_0.json
D	-	ignored	_claude_pap/rq3_v3/results_fake_s7_dr/jobs/RI_TH_C5_2.json
D	-	untracked	_claude_pap/rq3_v3/results_fake_s7_dr/perm_theta.npz
D	-	untracked	_claude_pap/rq3_v3/results_fake_s7_dr/v3_confirmatory.csv
D	-	untracked	_claude_pap/rq3_v3/results_fake_s7_dr/v3_lp_long.csv
D	-	untracked	_claude_pap/rq3_v3/results_fake_s7_dr/v3_robust.csv
A	-	git	_claude_pap/rq3_v3/results_real/collect_summary.json
A	-	git	_claude_pap/rq3_v3/results_real/designs.csv
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/CHK.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_EX_1.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_EX_2.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_EX_3.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_EX_4.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_EX_5.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_EX_6.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_LP_C1_0.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_LP_C1_1.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_LP_C1_2.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_LP_C1_3.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_LP_C1_4.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_LP_C1_5.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_LP_C1_6.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_LP_C2_0.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_LP_C2_1.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_LP_C2_2.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_LP_C2_3.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_LP_C2_4.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_LP_C2_5.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_LP_C2_6.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_LP_C3_0.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_LP_C3_1.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_LP_C3_2.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_LP_C3_3.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_LP_C3_4.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_LP_C3_5.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_LP_C3_6.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_LP_C4_0.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_LP_C4_1.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_LP_C4_2.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_LP_C4_3.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_LP_C4_4.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_LP_C4_5.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_LP_C4_6.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_LP_C5_0.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_LP_C5_1.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_LP_C5_2.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_LP_C5_3.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_LP_C5_4.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_LP_C5_5.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_LP_C5_6.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_PL_C1_m2.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_PL_C1_m3.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_PL_C2_m2.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_PL_C2_m3.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_PL_C3_m2.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_PL_C3_m3.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_PL_C4_m2.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_PL_C4_m3.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_PL_C5_m2.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_PL_C5_m3.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_TH_C1_6.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_TH_C1_early_1.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_TH_C1_fl_6.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_TH_C1_late_2.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_TH_C1_late_6.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_TH_C2_0.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_TH_C2_1.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_TH_C2_3.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_TH_C2_4.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_TH_C2_5.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_TH_C2_6.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_TH_C3_0.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_TH_C3_1.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_TH_C3_ag_0.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_TH_C3_ag_1.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_TH_C3_fl_0.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_TH_C3_fl_1.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_TH_C4_0.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_TH_C4_dd0_0.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_TH_C4_dd1_0.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_TH_C4_dd2_0.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_TH_C4_dd3_0.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_TH_C4_dd4_0.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_TH_C4_dd5_0.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_TH_C4_dd6_0.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_TH_C4_dd7_0.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_TH_C4_dd8_0.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_TH_C4_dy2007_0.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_TH_C4_dy2008_0.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_TH_C4_dy2009_0.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_TH_C4_dy2010_0.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_TH_C4_dy2011_0.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_TH_C4_dy2012_0.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_TH_C4_dy2013_0.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_TH_C4_dy2014_0.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_TH_C4_dy2015_0.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_TH_C4_dy2016_0.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_TH_C4_dy2017_0.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_TH_C4_dy2018_0.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_TH_C4_dy2019_0.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_TH_C4_dy2020_0.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_TH_C4_dy2021_0.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_TH_C4_dy2022_0.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_TH_C4_dy2023_0.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_TH_C4_dy2024_0.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_TH_C5_2.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/RI_TH_C5_ag_2.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/SE_LP_C1_0.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/SE_LP_C1_1.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/SE_LP_C1_2.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/SE_LP_C1_3.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/SE_LP_C1_4.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/SE_LP_C1_5.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/SE_LP_C1_6.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/SE_LP_C2_0.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/SE_LP_C2_1.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/SE_LP_C2_2.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/SE_LP_C2_3.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/SE_LP_C2_4.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/SE_LP_C2_5.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/SE_LP_C2_6.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/SE_LP_C3_0.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/SE_LP_C3_1.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/SE_LP_C3_2.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/SE_LP_C3_3.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/SE_LP_C3_4.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/SE_LP_C3_5.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/SE_LP_C3_6.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/SE_LP_C4_0.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/SE_LP_C4_1.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/SE_LP_C4_2.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/SE_LP_C4_3.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/SE_LP_C4_4.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/SE_LP_C4_5.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/SE_LP_C4_6.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/SE_LP_C5_0.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/SE_LP_C5_1.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/SE_LP_C5_2.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/SE_LP_C5_3.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/SE_LP_C5_4.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/SE_LP_C5_5.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/SE_LP_C5_6.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/SE_TH_C1_6.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/SE_TH_C2_0.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/SE_TH_C2_1.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/SE_TH_C2_3.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/SE_TH_C2_4.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/SE_TH_C2_5.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/SE_TH_C2_6.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/SE_TH_C3_0.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/SE_TH_C3_1.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/SE_TH_C4_0.json
A	-	ignored	_claude_pap/rq3_v3/results_real/jobs/SE_TH_C5_2.json
A	-	git	_claude_pap/rq3_v3/results_real/perm_theta.npz
A	-	git	_claude_pap/rq3_v3/results_real/v3_confirmatory.csv
A	-	git	_claude_pap/rq3_v3/results_real/v3_lp_long.csv
A	-	git	_claude_pap/rq3_v3/results_real/v3_robust.csv
A	-	git	_claude_pap/rq3_v3/results_real_dr/collect_summary.json
A	-	git	_claude_pap/rq3_v3/results_real_dr/designs.csv
A	-	ignored	_claude_pap/rq3_v3/results_real_dr/jobs/CHK.json
A	-	ignored	_claude_pap/rq3_v3/results_real_dr/jobs/RI_TH_C1_6.json
A	-	ignored	_claude_pap/rq3_v3/results_real_dr/jobs/RI_TH_C2_0.json
A	-	ignored	_claude_pap/rq3_v3/results_real_dr/jobs/RI_TH_C2_1.json
A	-	ignored	_claude_pap/rq3_v3/results_real_dr/jobs/RI_TH_C2_3.json
A	-	ignored	_claude_pap/rq3_v3/results_real_dr/jobs/RI_TH_C2_4.json
A	-	ignored	_claude_pap/rq3_v3/results_real_dr/jobs/RI_TH_C2_5.json
A	-	ignored	_claude_pap/rq3_v3/results_real_dr/jobs/RI_TH_C2_6.json
A	-	ignored	_claude_pap/rq3_v3/results_real_dr/jobs/RI_TH_C3_0.json
A	-	ignored	_claude_pap/rq3_v3/results_real_dr/jobs/RI_TH_C3_1.json
A	-	ignored	_claude_pap/rq3_v3/results_real_dr/jobs/RI_TH_C4_0.json
A	-	ignored	_claude_pap/rq3_v3/results_real_dr/jobs/RI_TH_C5_2.json
A	-	git	_claude_pap/rq3_v3/results_real_dr/perm_theta.npz
A	-	git	_claude_pap/rq3_v3/results_real_dr/v3_confirmatory.csv
A	-	git	_claude_pap/rq3_v3/results_real_dr/v3_lp_long.csv
A	-	git	_claude_pap/rq3_v3/results_real_dr/v3_robust.csv
A	-	git	_claude_pap/rq3_v3/results_sizetest/mde_from_size.json
A	-	git	_claude_pap/rq3_v3/results_sizetest/report.json
A	-	git	_claude_pap/rq3_v3/results_sizetest/size_by_seed.csv
A	-	git	_claude_pap/rq3_v3/results_sizetest/size_seed001.json
A	-	git	_claude_pap/rq3_v3/results_sizetest/size_seed002.json
A	-	git	_claude_pap/rq3_v3/results_sizetest/size_seed003.json
A	-	git	_claude_pap/rq3_v3/results_sizetest/size_seed004.json
A	-	git	_claude_pap/rq3_v3/results_sizetest/size_seed005.json
A	-	git	_claude_pap/rq3_v3/results_sizetest/size_seed006.json
A	-	git	_claude_pap/rq3_v3/results_sizetest/size_seed007.json
A	-	git	_claude_pap/rq3_v3/results_sizetest/size_seed008.json
A	-	git	_claude_pap/rq3_v3/results_sizetest/size_seed009.json
A	-	git	_claude_pap/rq3_v3/results_sizetest/size_seed010.json
A	-	git	_claude_pap/rq3_v3/results_sizetest/size_seed011.json
A	-	git	_claude_pap/rq3_v3/results_sizetest/size_seed012.json
A	-	git	_claude_pap/rq3_v3/results_sizetest/size_seed013.json
A	-	git	_claude_pap/rq3_v3/results_sizetest/size_seed014.json
A	-	git	_claude_pap/rq3_v3/results_sizetest/size_seed015.json
A	-	git	_claude_pap/rq3_v3/results_sizetest/size_seed016.json
A	-	git	_claude_pap/rq3_v3/results_sizetest/size_seed017.json
A	-	git	_claude_pap/rq3_v3/results_sizetest/size_seed018.json
A	-	git	_claude_pap/rq3_v3/results_sizetest/size_seed019.json
A	-	git	_claude_pap/rq3_v3/results_sizetest/size_seed020.json
A	F	git	_claude_pap/rq3_v3/run_v3.py
A	F	git	_claude_pap/rq3_v3/sesoi_v3.json
A	F	git	_claude_pap/rq3_v3/sesoi_v3.py
A	-	git	_claude_pap/rq3_v3/sizetest_v3.py
A	-	git	_claude_pap/rq3_v3/wy_e3.py
C	-	git	_claude_pap/run_log.md
B	F	git	_claude_pap/scripts/01_verify_rcc_coverage.py
B	F	git	_claude_pap/scripts/02_conley_validate.py
A	F	git	_claude_pap/scripts/03_download_rma.py
A	F	git	_claude_pap/scripts/10_build_county_panel.py
A	F	git	_claude_pap/scripts/10_process_rma.py
A	F	git	_claude_pap/scripts/11_build_bank_panel.py
B	F	git	_claude_pap/scripts/15_mde.py
B	F	git	_claude_pap/scripts/16_size_check.py
A	F	git	_claude_pap/scripts/20_family_A_B_E.py
A	F	git	_claude_pap/scripts/21_family_C_D.py
B	F	git	_claude_pap/scripts/22_pass_through.py
B	F	git	_claude_pap/scripts/23_H5.py
B	F	git	_claude_pap/scripts/24_failures.py
A	F	git	_claude_pap/scripts/30_robustness.py
B	F	git	_claude_pap/scripts/40_multiple_testing.py
B	F	git	_claude_pap/scripts/50_tables_figures.py
B	F	git	_claude_pap/scripts/61_check_report_numbers.py
C	-	git	_claude_pap/scripts/70_post_freeze_E_by_crop.py
D	-	ignored	_claude_pap/scripts/__pycache__/_pap_common.cpython-313.pyc
D	-	ignored	_claude_pap/scripts/__pycache__/_pap_est.cpython-313.pyc
A	F	git	_claude_pap/scripts/_pap_common.py
A	F	git	_claude_pap/scripts/_pap_est.py
A	F	git	_claude_pap/scripts/run_all.py
C	-	git	_claude_pap/specs_run.csv
D	-	git	_claude_pap/specs_run_FAKE.csv
A	-	ignored	_drive_latest
A	-	ignored	data_external
C	-	git	docs/PAP_v2.1.md
C	-	git	docs/PAP_v2.2.md
C	-	git	docs/PAP_v2.3.md
C	-	git	docs/PAP_v2.4.md
C	-	git	docs/PAP_v2.md
C	-	git	docs/RESULTS_RQ3_v2.md
A	-	git	requirements.txt
A	-	git	setup_paths.ps1
A	-	git	setup_paths.sh
A	-	git	verify_data.py
A	-	git	verify_hashes.py
```
