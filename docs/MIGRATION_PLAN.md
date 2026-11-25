# MIGRATION_PLAN — đưa mọi thứ đang dùng từ OneDrive về LOCAL

Lập 26/11/2026, theo `docs/QUY_UOC_HE_THONG.md`.

- **Đây mới là kế hoạch: chưa di chuyển, chép, tải về hay xoá gì.**
- Số liệu lấy bằng `os.stat`/`find`/`readlink`, chỉ đọc metadata. Riêng các file đã có trên máy thì có băm sha256. Không mở file `dataless` nào.
- Nguồn: `_claude_pap/FILE_STATUS.md` (nhóm A, B), CODE_MAP 4.0, các symlink hiện có.

## Quyết định đã duyệt (Hdang, 26/11/2026). Các quyết định này thay cho mọi chỗ khác trong file

1. **B2 chỉ chép FILE THẬT** trong `data_inputs`, **bỏ qua mọi symlink**, không dùng `--copy-links`. File đi qua symlink (`02`, `07`, `12` cả parquet lẫn `.py`, `phase2_sod_bank_year`, `data_external/ext_pre2005`, `data_external/usdm`, …) chỉ chép ở **B3**, sau khi Hdang đã ghim. Trước khi chạy B2: in danh sách file sẽ chép và xác nhận không file nào `dataless`.
2. **B6 không dùng `mv`.** Thứ tự: chép, so sha256 đủ 47 file, rồi mới thay thư mục cũ bằng symlink.
3. **B10 không "Free up space" trên OneDrive** cho đến khi Hdang chọn xong cách sao lưu.
4. **Trước B0:** commit `docs/QUY_UOC_HE_THONG.md` và `docs/MIGRATION_PLAN.md` vào `docs/code-map`, rồi tạo nhánh `migrate/local-data` từ đó.

Phạm vi:
- **A + B. Không làm B9 (PRISM).**
- Bản thảo: chép cả `_ban_cu/`.
- Tài liệu tham khảo: **chỉ `BAI_SE_DUNG/`**.
- **Nếu không khôi phục được bản tốt của `07_ffiec_ag_bank_year.parquet`: dừng và báo, không tự trích lại.**

## 0. Tóm tắt

| | |
|---|---|
| **Phải tải về để rời OneDrive mà vẫn chạy lại được mọi kết quả hiện có** | **9,6 MB** (2 file `dataless`). Ngoài ra phải **khôi phục** `07_ffiec_ag_bank_year.parquet` từ lịch sử phiên bản, vì bản hiện tại đã hỏng |
| Thêm để dựng lại panel từ đầu (trừ PRISM) | +105,2 MB (5 file) và +0,1 MB code feasibility (14 file) |
| Thêm để dựng lại nhiệt từ PRISM | +35,84 GB (14.606 file) — **tuỳ chọn, để sau** |
| Dung lượng chép vào repo | khoảng 1,25 GB (tầng 1) + 0,11 GB (tầng 2) + 0,30 GB (bản thảo, tài liệu tham khảo) ≈ **1,7 GB**; thêm 35,9 GB nếu có PRISM |
| Chỗ trống | 94 GB. OneDrive vẫn giữ bản trên máy sau khi tải về, nên với PRISM tổng chiếm chỗ ≈ 72 GB nếu không "Free up space" sau khi chép. Không có PRISM: dưới 2 GB |
| Số bước | **11** (B0–B10). B9 (PRISM) tuỳ chọn |
| Rủi ro lớn nhất | OneDrive tải về **bản sai** khi file `dataless` được mở; đã xảy ra với 4 file (CODE_MAP 4.0). Ngoài ra OneDrive biến symlink trong thư mục OneDrive thành file `dataless` nhỏ chứa đường dẫn (`ppt_county_year.parquet`, 129 byte). Cách chặn: Hdang ghim file trước, rồi kiểm từng file bằng hash hoặc bằng đối chiếu với dữ liệu sau nó (mục 6); sau khi chuyển xong, không còn symlink nào trỏ vào OneDrive |

## 1. File và thư mục trên OneDrive mà code hoặc bài đang dùng

Ký hiệu đường dẫn hiện tại:
- `O/` = `OneDrive/NCKH - NEU/`;
- `DI/` = `O/_handoff_v3/data_inputs/`.

Vị trí mới **giữ nguyên bố cục tương đối** dưới `data/input/`, sao cho `~/mnt/NCKH - NEU/<x>` vẫn trỏ tới cùng file. Nhờ vậy khoá trong `hashes_frozen_*.json` và đường dẫn trong `MANIFEST.sha256` không phải đổi (mục 4).

### Tầng 1 — bắt buộc (chuỗi tạo mọi số trong bài v4 chạy lại được)

| Hiện tại | Vị trí mới trong repo | Kích thước | Dataless? | Ghi chú |
|---|---|---|---|---|
| `DI/_claude_eda/PRE_ANALYSIS_PLAN_v1.{md,docx}` | `data/input/_claude_eda/` | 31,7 KB | không | đóng băng (`hashes_frozen.json`), MANIFEST |
| `DI/_claude_eda/out/tab/{_geo_cache.pkl, heat_county_year.parquet, state_split.csv}` | `data/input/_claude_eda/out/tab/` | 83,8 MB | không | MANIFEST |
| `DI/_claude_eda/out/tab/ppt_county_year.parquet` | **không chép** | 129 byte | **có** | không phải dữ liệu: rất có thể là symlink cũ bị OneDrive đổi thành file (suy luận) |
| `DI/_claude_feasibility/external/bea/extracted/*` (62 file) | `data/input/_claude_feasibility/external/bea/extracted/` | 89,9 MB | không | MANIFEST; 52 file theo bang được `10_build_county_panel` đọc |
| `O/_claude_feasibility/out/02_bank_exposure_group.parquet` (qua symlink trong DI) | `data/input/_claude_feasibility/out/` | 150,7 KB | **có** | farmshare_pre; `run_rob`, `checks_d`, `11_build` |
| `O/_claude_feasibility/out/07_ffiec_ag_bank_year.parquet` (qua symlink) | `data/input/_claude_feasibility/out/` | **hỏng** (6.346 byte) | không | **khôi phục từ lịch sử phiên bản trước**; `build_v3`, `run_p2`, `11_build`, E41 |
| `O/_claude_feasibility/out/12_ffiec_ri_rce_bank_year.parquet` (qua symlink) | `data/input/_claude_feasibility/out/` | 4,7 MB | không | khoá hash p2 |
| `O/_claude_feasibility/12_ffiec_ri_rce_extract.py` | `data/input/_claude_feasibility/12_ffiec_ri_rce_extract.py` | 2,7 KB | không | khoá hash p2: **phải nằm đúng chỗ này**, nếu không `guard_real` của `run_p2` sẽ dừng |
| `DI/_claude_pap/out/{bank_panel, county_panel}.parquet` | `data/input/_claude_pap/out/` | 63,5 MB | không | MANIFEST |
| `DI/_claude_pap/rq3_explore/bank_coverage_pre.parquet` | `data/input/_claude_pap/rq3_explore/` | 0,2 MB | không | MANIFEST; `_v2_build.py:40` |
| `DI/_drive_latest/full_obs/phase1/phase1_community_all_observations_2005_2025-2.parquet` | `data/input/_drive_latest/full_obs/phase1/` | 152,8 MB | không | MANIFEST |
| `DI/_drive_latest/full_obs_2005_25_tmax30/PHASE2/phase2_footprint_weights_lag1.parquet` | `data/input/_drive_latest/full_obs_2005_25_tmax30/PHASE2/` | 16,1 MB | không | MANIFEST |
| `O/_drive_latest/…/PHASE2/phase2_sod_bank_year.parquet` (qua symlink) | như trên | 9,5 MB | **có** | `11_build`, E41 `03_sod_weights` |
| 5 file PHASE2 khác có symlink trong DI (`analysis_sample_with_geohhi`, `phase5_weights_handoff`, `sod_bank_county`, `latest_success_full.json`, `_SUCCESS`) | **không chép** | ≈ 152 MB | có | không script nào dùng [F, grep] |
| `DI/data_external/{fdic_api, fed_ag_survey}` | `data/input/data_external/` | 11,3 MB | không | MANIFEST; chỉ v2.2/v2.3 dùng (lịch sử) nhưng giữ cho MANIFEST đủ |
| `O/data_external/ext_pre2005/` (qua symlink) | `data/input/data_external/ext_pre2005/` | 542,7 MB | không | dữ liệu thô E41 + 4 script tải |
| `O/data_external/usdm/` (qua symlink) | `data/input/data_external/usdm/` | 170,4 MB | không | khoá hash v3: `county_year_drought.parquet` |
| `DI/MANIFEST.sha256` | `data/input/MANIFEST.sha256` (giữ **nguyên văn**) | 9,6 KB | không | 72 dòng; commit được |
| `O/_claude_pap/rq3_v3/out/{panel_v3.parquet, v2_columns.csv}` | `data/output/_claude_pap/rq3_v3/out/` | 112,2 MB | không | khoá hash v3 (a72f9e4f…) |
| `O/_claude_pap/rq3_v2/results/jobs/` (149 file) | `_claude_pap/rq3_v2/results/jobs/` (chỗ code ghi; `.gitignore` đã bỏ qua `**/jobs/`) | 0,6 MB | không | **chỉ có trên OneDrive**; là job của lần chạy v2 tạo ra 0,178 và −0,0019 |
| **Cộng tầng 1** | | **1.253 MB** | **2 file, 9,6 MB** | |

### Tầng 2 — dựng lại panel từ đầu

| Hiện tại | Vị trí mới | Kích thước | Dataless? | Script cần |
|---|---|---|---|---|
| `O/_claude_pap/out/rma_county_year.parquet` | `_claude_pap/out/` (chỗ code đóng băng đọc và ghi) | 4,2 MB | có | `10_build_county_panel.py:62` |
| `O/_claude_feasibility/out/03_bank_year_season_heat.parquet` | `data/input/_claude_feasibility/out/` | 3,8 MB | có | `11_build_bank_panel.py:91` |
| `O/_claude_feasibility/out/09_ffiec_other_bank_year.parquet` | như trên | 4,2 MB | có | `make_codebook.py:10` |
| `O/_claude_feasibility/external/mdrm/MDRM_CSV.csv` | `data/input/_claude_feasibility/external/mdrm/` | 91,2 MB | có | `make_codebook.py:7` |
| `O/_drive_latest/…/PHASE5/fdic_institution_events.parquet` | `data/input/_drive_latest/full_obs_2005_25_tmax30/PHASE5/` | 1,7 MB | có | `11_build_bank_panel.py:138` |
| `_claude_eda/out/tab/{bank_year_heat, bank_year_ppt, bank_thrift_flag, ppt_county_year}.parquet` | `data/input/_claude_eda/out/tab/` | ? | **không tìm thấy ở đâu** | `11_build:79, 80, 121`; `10_build:46`, R9, E41 |
| `~/Projects/nckh_data/external/rma/` (47 file, ngoài OneDrive) | `data/input/external/rma/` + symlink ở chỗ cũ (B6) | 162,2 MB | không | `_pap_common.py:19` (đóng băng) |
| **Cộng (trừ RMA thô)** | | **105,1 MB** | **5 file, 105,1 MB** | |

### Tầng 3 — dựng nhiệt từ PRISM (tuỳ chọn)

| Hiện tại | Vị trí mới | Kích thước | Dataless |
|---|---|---|---|
| `O/PRISM_Phase3/` | `data/input/prism/PRISM_Phase3/` | 34,84 GB | 14.576/14.605 file |
| `O/.phase3_heatdays_cache_1981_2025/`, `O/.phase3_heatdays_cache/` | `data/input/prism/cache/` | 0,82 GB | toàn bộ |
| `O/phase3_common_geography/`, `O/PRISM_Phase3_output/` | `data/input/prism/` | 0,23 GB | 11/13 file |
| `O/phase3_compute_county_year_heatdays_*.py` (3 file) | `upstream/phase3/` (code, theo dõi bằng git) | 132 KB | toàn bộ |
| **Cộng** | | **35,90 GB** | **14.606 file, 35,84 GB** |

### Bản thảo và tài liệu tham khảo (đã có trên máy, Hdang chọn phạm vi)

| Hiện tại | Vị trí mới | Kích thước |
|---|---|---|
| `O/_TEAM_DRIVE_RQ3_2026-11-16/01_Bai_bao/` (v4 `.docx`/`.md`, `hinh/`, `_ban_cu/`) | `manuscript/` | 4,2 MB |
| `O/BAI_SE_DUNG/` (32 file) | `references/` | 119,6 MB |
| `O/climate_bank_credit_literature/` (29 file) | `references/` (nếu Hdang chọn) | 171,8 MB |

Không chuyển: `~/rq3cache` (1,6 GB, bộ đệm sinh lại được, `_v2_ri.py:35` đóng băng ghi vào đó) và `/tmp/g1` (thư mục tạm của script thăm dò).

## 2. Tổng dung lượng phải tải về

| Phương án | Tải về | Chép vào repo | Chiếm thêm trên ổ (gồm bản OneDrive giữ lại) |
|---|---|---|---|
| A. Tầng 1 (đủ để chạy lại mọi kết quả từ panel đã dựng) | **9,6 MB** (+ khôi phục `07`) | ≈ 1,25 GB | ≈ 1,26 GB |
| B. A + tầng 2 + code feasibility + bản thảo + tài liệu tham khảo | **≈ 115 MB** | ≈ 1,7 GB | ≈ 1,8 GB |
| C. B + PRISM | **≈ 35,95 GB** | ≈ 37,6 GB | ≈ 73 GB (≈ 37,6 GB nếu "Free up space" sau khi chép) |

Đề xuất: làm A và B trước. Chỉ làm C khi thật sự cần dựng lại nhiệt (không cần cho bài v4: nhiệt của panel khớp `heat_county_year` đến 1,8e−15).

## 3. Code chỉ có trên OneDrive, và code trùng với repo

### 3a. Chỉ có trên OneDrive (không có bản nào trong repo)

| Đường dẫn | Số file | Dataless | Vai trò | Đề xuất |
|---|---|---|---|---|
| `O/_claude_feasibility/*.py` (`00_inputs`, `01_variables_sample`, `02_exposure`, `03_heat`, `04_first_stage`, `05_reduced_form`, `06_other_categories`, `07_ffiec_ag_extract`, `08_ag_quality_reduced_form`, `09_ffiec_other_extract`, `10_other_cats_quality_reduced_form`, `11_mdrm_check`, `_common`) | 14 | 14 | Thượng nguồn của `02_bank_exposure_group` (farmshare_pre), `03_bank_year_season_heat`, `07`, `09`. [I] Chứa công thức FarmShare_pre mà CODE_MAP chưa kiểm được | tải về, chép vào `upstream/feasibility/` |
| `O/_claude_feasibility/12_ffiec_ri_rce_extract.py` | 1 | 0 | khoá hash p2 | chép vào `data/input/_claude_feasibility/` (giữ khoá); thêm một bản ở `upstream/feasibility/` để đọc |
| `O/phase3_compute_county_year_heatdays_*.py` | 3 | 3 | [I] có thể là code dựng nhiệt từ PRISM; chưa kiểm vì `dataless` | tải về, chép vào `upstream/phase3/`, so với `heat_county_year` (B9 hoặc B8) |
| `O/data_external/ext_pre2005/scripts/*` (`ffiec_bulk.py`, `sod_api.py`, `fdic_cb_api.py`, `download_storm_events.sh`), `O/data_external/fdic_api/fetch_fdic.py` | 5 | 0 | script tải dữ liệu thô E41 và FDIC | đi theo dữ liệu vào `data/input/data_external/…`; thêm bản ở `upstream/data_external/` |
| `O/heat_shocks_bank_stability/` | 15 | 15 | repo cũ (hướng trước), lịch sử | để lại kho nguội |
| `O/_handoff_v3/nckh-heat-banks/` | 57 | 0 | bản sao repo lúc bàn giao 07/11 | để lại kho nguội |
| Code dựng `heat_county_year`, `bank_year_heat` (EDA) | ? | — | **không tìm thấy ở đâu** | tìm trong Thùng rác OneDrive (việc của Hdang) |

### 3b. Trùng đường dẫn giữa `O/_claude_pap/` và `repo/_claude_pap/`

- `O/_claude_pap/` có 751 file, trong đó 341 file trùng đường dẫn tương đối với repo.
- **54 file code** trùng: **35 giống hệt** (sha256), **19 đang `dataless`** nên phải tải về mới so được. 19 file đó là `scripts/01, 02, 03, 10_build, 10_process, 11, 15, 16, 20–24, 30, 40, 50, 70`, `_pap_common`, `_pap_est`.
  - Bản trong repo của chúng đã khớp `hashes_frozen.json` (`verify_hashes`), nên việc so chỉ để chắc OneDrive không giữ một bản sửa khác. **Ưu tiên thấp.**
- 19 file dữ liệu trùng **khác nội dung**, cùng kích thước, bản repo mới hơn: `rq3_v2/out/panel_v2.parquet` và 18 file `rq3_e41/out/*`.
  - [I] Đây là lần dựng lại sau. Bản trong repo là bản code đã dùng. Bản OneDrive để lại kho nguội.
- Chỉ có trên `O/_claude_pap/`:
  - `jobs/` của các vòng v2–v2.4 (355 file, đều có trên máy, khoảng 1 MB). Trong đó `rq3_v2/results/jobs` thuộc tầng 1; các thư mục còn lại là lịch sử (C).
  - 7 file `out/results/figs/*.py` mang tên module `pandas.core.interchange` (`buffer.py`, `column.py`, `dataframe_protocol.py`, …), 4 trong số đó `dataless`. [I] Đây là file lạc chỗ, có thể cùng loại sự cố OneDrive. Không chép.

## 4. Hash, guard và đường dẫn bị ảnh hưởng; cách giữ code đóng băng chạy được

### 4a. Những gì đọc dữ liệu theo đường dẫn

| Cơ chế | File (đóng băng?) | Đường dẫn dùng | Ảnh hưởng nếu dữ liệu chuyển chỗ |
|---|---|---|---|
| `guard_real` | `rq3_v3/_v3_spec.py:194–208` (có) | `ROOT=~/mnt/NCKH - NEU`; khoá data `_claude_pap/rq3_v3/out/panel_v3.parquet`, `data_external/usdm/county_year_drought.parquet` | không, nếu `~/mnt/…` vẫn trỏ tới đúng byte |
| `freeze_v3.py --verify` | không đóng băng | `ROOT/…` như trên | như trên |
| `guard_real` của P2 | `rq3_p2/run_p2.py:28–34` (có) | `ROOT:/_claude_feasibility/out/12_…parquet`, `ROOT:/_claude_feasibility/12_ffiec_ri_rce_extract.py` | file `.py` hiện **thiếu** trong DI, nên đặt nó vào `data/input/_claude_feasibility/` sẽ **sửa** được lỗi này |
| `guard_real` của P3 | `rq3_p3/run_p3.py:21–25` (có) | `ROOT:/_claude_pap/out/rma_coverage_ratio.csv` (repo) | không |
| `guard_real` rob, e41; `guard_b` | `run_rob.py`, `run_e41.py`, `run_b.py` (có) | chỉ file trong repo (và `guard_real` v3 với `run_b`) | không |
| `verify_hashes.py` | không | `_claude_pap/`, gốc repo, `~/mnt/…` (đọc `_claude_eda/PRE_ANALYSIS_PLAN_v1.*` qua `~/mnt`) | không, nếu `~/mnt/_claude_eda` trỏ tới bản mới |
| `verify_data.py` | không | `~/mnt/NCKH - NEU` + đường dẫn trong MANIFEST | không; chỉ đổi tham số thành `data/input/MANIFEST.sha256` |
| Đường dẫn cứng `~/mnt/NCKH - NEU` | 25 file nhóm A/B (14 đóng băng) | | giữ `~/mnt` làm lớp tương thích |
| Gốc tính bằng `realpath` (`_pap_common.py:11–18`) | đóng băng | `repo/_claude_eda`, `repo/_claude_feasibility`, `repo/_drive_latest` (symlink ở gốc repo) | đổi đích symlink, không đổi code |
| `RMA = ~/Projects/nckh_data/external/rma` (`_pap_common.py:19`) | đóng băng | ngoài repo | để một symlink ở chỗ cũ trỏ vào repo |
| `CACHE = ~/rq3cache` (`_v2_ri.py:35`, `e41_common.py`) | đóng băng | bộ đệm | giữ nguyên |
| `make_report_figures.py:28` `DATA = ~/mnt/NCKH - NEU` | không đóng băng | | giữ; sau này có thể chuyển sang `config/paths.py` |
| `rq3_ins/ins_offset*.py` | Phụ lục A | `argv[1]` = đường dẫn `county_panel` | truyền đường dẫn mới khi chạy |

### 4b. Đề xuất lớp tương thích (sửa `setup_paths.sh`, file **không** đóng băng)

Trạng thái đích, khi mọi symlink chỉ trỏ **vào trong repo**:

```
~/mnt/NCKH - NEU/_claude_pap          -> REPO/_claude_pap                 (như cũ)
~/mnt/NCKH - NEU/{_drive_latest, data_external, _claude_eda, _claude_feasibility}
                                      -> REPO/data/input/<cùng tên>       (thay cho data_inputs trên OneDrive)
REPO/{_drive_latest, data_external, _claude_eda, _claude_feasibility}
                                      -> data/input/<cùng tên>            (symlink tương đối, trong repo; thay cho -> ~/mnt)
REPO/_claude_pap/out/{bank,county}_panel.parquet -> ../../data/input/_claude_pap/out/…
REPO/_claude_pap/rq3_explore/bank_coverage_pre.parquet -> ../../data/input/_claude_pap/rq3_explore/…
REPO/_claude_pap/rq3_v3/out           -> ../../data/output/_claude_pap/rq3_v3/out
~/Projects/nckh_data/external/rma     -> REPO/data/input/external/rma      (symlink ngoài repo, trỏ vào trong)
```

- Cả `~/mnt/…` (code dùng `expanduser`) lẫn gốc repo (code dùng `realpath`) cùng dẫn tới **một** bản dữ liệu trong `data/input/`.
- Khoá hash và MANIFEST giữ nguyên, vì bố cục tương đối không đổi và byte không đổi.
- `setup_paths.sh` mới không cần tham số: mặc định `DATA=REPO/data/input`. Giữ dòng 6 (chặn ghi đè). Bản `.ps1` cho Windows sửa tương tự.
- `config/paths.py` (chỉ code mới dùng) định nghĩa `REPO`, `DATA_IN = REPO/"data/input"`, `DATA_OUT = REPO/"data/output"`, `MNT = ~/mnt/NCKH - NEU`, cùng các file hay dùng (`PANEL_V3`, `COUNTY_PANEL`, `HEAT_COUNTY`). Không code đóng băng nào import nó.
- MANIFEST:
  - giữ **nguyên văn** bản cũ thành `data/input/MANIFEST.sha256`;
  - thêm `data/input/MANIFEST_EXTRA.sha256` (file mới) cho các file không có trong MANIFEST cũ: `02`, `07` bản khôi phục, `12` (parquet và `.py`), `phase2_sod`, `ext_pre2005`, `usdm`, tầng 2;
  - và `data/output/MANIFEST.sha256` cho `panel_v3`, `v2_columns`.

## 5. Đề xuất `.gitignore` (thêm vào cuối; các dòng cũ giữ nguyên)

```gitignore
# --- quy ước LOCAL (26/11/2026): dữ liệu và tài liệu nặng không lên GitHub công khai ---
/data/input/*
!/data/input/MANIFEST.sha256
!/data/input/MANIFEST_EXTRA.sha256
!/data/input/README.md
/data/output/*
!/data/output/MANIFEST.sha256
!/data/output/README.md
/references/
/manuscript/*
!/manuscript/README.md
.DS_Store
.Rhistory
```

Ghi chú:
- `/manuscript/*` bị bỏ qua vì bản thảo chưa công bố và repo là công khai. Nếu Hdang muốn đưa `.md` lên, thêm `!/manuscript/*.md`.
- Thư mục `upstream/` (code thượng nguồn) **được** commit.
- Các file kết quả nhỏ đang được theo dõi trong `_claude_pap/*/results_real/` vẫn giữ nguyên trạng thái.

## 6. Các bước

Quy ước chung cho mọi bước:
- **Bắt đầu** bằng `git status` sạch.
- **Kết thúc** bằng `python3 verify_hashes.py` (phải ra "sai 0, thiếu 0") và `python3 verify_data.py <MANIFEST>` (phải ra "Lỗi: 0").
- Chỉ **chép**, không xoá gì trên OneDrive. Bản OneDrive là bản lưu nguội.
- Mỗi bước chờ Hdang duyệt.
- Lệnh ghi ra ngoài thư mục phiên làm việc (repo, `~/mnt`, `~/Projects/nckh_data`) cần chạy ngoài sandbox; Hdang duyệt từng lệnh.

| Bước | Làm gì | Kiểm | Quay lại nếu lỗi |
|---|---|---|---|
| **B0. Chuẩn bị** | Trước B0: commit 2 file docs vào `docs/code-map`, tạo nhánh `migrate/local-data` từ đó. Hdang: ghim file (mục 7), khôi phục `07` từ lịch sử phiên bản, tìm các file EDA thiếu trong Thùng rác OneDrive (bản thảo cả `_ban_cu/`, tài liệu tham khảo chỉ `BAI_SE_DUNG/`: đã chọn). Claude: ghi `docs/migration/links_before.txt` (mọi symlink và `readlink`), `docs/migration/restore_links.sh`, `docs/migration/ondrive_sizes.tsv` (danh sách file từng bước) | sau khi ghim: `stat -f %Sf` không còn `dataless` ở các file trong danh sách | không có gì để quay lại |
| **B1. Khung repo** | `mkdir data/input data/output manuscript references upstream config`; thêm `config/paths.py`, các `README.md` ngắn, đoạn `.gitignore` ở mục 5. Không đụng dữ liệu | `git status` chỉ thấy file mới; `git check-ignore data/input/x.parquet` → bị bỏ qua; verify ×2 | `git restore .gitignore`; xoá các thư mục mới (đang rỗng) |
| **B2. Chép tầng 1: chỉ file thật trong DI** | Từ `DI/` sang `data/input/`, chỉ chép **file thật**: **bỏ qua mọi symlink** (`rsync -a --no-links`, **không** `--copy-links`), bỏ `.DS_Store` và `ppt_county_year.parquet` (file 129 byte); chép `MANIFEST.sha256` nguyên văn. Trước khi chạy: in danh sách file sẽ chép (lấy từ `docs/migration/ondrive_sizes.tsv`, cột `buoc = B2`) và xác nhận **không file nào `dataless`** | `shasum -a 256 -c` theo MANIFEST cũ trên `data/input` (72/72); so số file và tổng byte với danh sách | `rm -rf data/input/*` (nguồn không đổi) |
| **B3. Chép phần tầng 1 đi qua symlink hoặc nằm ở OneDrive chính** (sau khi Hdang ghim và khôi phục; **nếu không có bản tốt của `07`: dừng và báo, không tự trích lại**) | chép `02`, `07` (bản khôi phục), `12` (parquet và `.py`), `phase2_sod_bank_year`, `ext_pre2005/`, `usdm/` vào `data/input/…`; chép `panel_v3` và `v2_columns` vào `data/output/_claude_pap/rq3_v3/out/`; chép `O/_claude_pap/rq3_v2/results/jobs/` vào repo | `12` (cả hai file) khớp `hashes_frozen_p2.json`; `panel_v3` khớp a72f9e4f; `county_year_drought` khớp f732b0e8; **kiểm nội dung của file không có hash** (xem cuối bảng); ghi `MANIFEST_EXTRA.sha256` | xoá các file vừa chép |
| **B4. Chuyển đường dẫn** | sửa `setup_paths.sh`/`.ps1` theo 4b; chạy `setup_paths.sh` để đổi mọi symlink (`ln -sfn`) | `find REPO -type l -lname '*CloudStorage*'` rỗng; `readlink -f` mọi link ra đường dẫn trong REPO; verify ×2 (`verify_data.py data/input/MANIFEST.sha256`); gọi `guard_real()` của v3, p2, p3, rob, e41, b; `freeze_v3.py --verify`; `python3 -c` nạp `load_panel()` (đếm 107.502 dòng) | chạy `docs/migration/restore_links.sh` (sinh ở B0, chứa đúng các lệnh `ln -sfn` về đích cũ); `git restore setup_paths.sh setup_paths.ps1` |
| **B5. Tầng 2** | chép `rma_county_year` vào `_claude_pap/out/`; chép `03`, `09`, `MDRM_CSV`, `fdic_institution_events` vào `data/input/…` | ghi sha256 vào `MANIFEST_EXTRA`; kiểm nội dung (xem cuối bảng) | xoá các file vừa chép |
| **B6. RMA thô** | **Không dùng `mv`.** Chép `~/Projects/nckh_data/external/rma/` vào `REPO/data/input/external/rma/`; so sha256 đủ 47 file; chỉ khi khớp hết mới đổi tên thư mục cũ thành `rma.bak` và đặt symlink `rma` → bản trong repo. Xoá `rma.bak` là việc của Hdang, làm sau | 47/47 sha256 khớp; `ls ~/Projects/nckh_data/external/rma/` vẫn thấy file qua symlink | xoá symlink, đổi `rma.bak` về `rma` |
| **B7. Bản thảo và tài liệu tham khảo** | chép `01_Bai_bao` vào `manuscript/` (**gồm cả `_ban_cu/`**); chép **chỉ `BAI_SE_DUNG/`** vào `references/` | số file, sha256 khớp nguồn; `git status` không thấy chúng (bị bỏ qua) | xoá bản chép |
| **B8. Code thượng nguồn** (sau khi ghim) | chép `_claude_feasibility/*.py` vào `upstream/feasibility/`; chép `phase3_*.py` vào `upstream/phase3/`; chép các script trong `data_external` vào `upstream/data_external/`. (Tuỳ chọn) ghim 19 script v1 trên OneDrive rồi so với repo | sha256 khớp nguồn. CODE_MAP: đọc `02_exposure.py` để kiểm công thức FarmShare_pre, đọc `phase3_*.py` để kiểm `gdd_ex29` | xoá `upstream/` (chưa commit) |
| **B9. PRISM: KHÔNG LÀM (phạm vi A + B)** | sau khi ghim `PRISM_Phase3` và cache: chép vào `data/input/prism/`; chạy thử code phase3 trên vài hạt–năm, so với `heat_county_year` | so 50 hạt–năm ngẫu nhiên, sai khác < 1e−6; ghi MANIFEST riêng | xoá `data/input/prism/` |
| **B10. Đóng** | cập nhật CODE_MAP, FILE_STATUS, README (đường dẫn mới, `config/paths.py`); commit trên `migrate/local-data`. **Không "Free up space" OneDrive** cho đến khi Hdang chọn xong cách sao lưu | verify ×2; một lần `run_v3.py check` với `PAP_FAKE=1` (không ghi vào `results_real`); `git diff --stat` | `git revert`; `restore_links.sh` |

**Kiểm nội dung cho file không có hash** (B3, B5):
- `07`: `build_v3.lookup()` dựng lại cột `PDNAflt_h0`, `AGLt_h0` và khớp `panel_v3` (sai khác 0).
- `02`: `farmshare_pre` khớp cột cùng tên trong `panel_v3` ở mọi ngân hàng.
- `phase2_sod_bank_year`: `hq_county_fips_l1` khớp `bank_panel`.
- `rma_county_year`: các cột `indem_*`/`liab` khớp `county_panel`.
- `03`: `days_tmax_gt32_season` khớp cột `gt32` của `bank_panel`.
- `fdic_institution_events`: số `fail_t1` khớp `bank_panel`.
- `09`, `MDRM_CSV`: `make_codebook` sinh lại `codebook_v3.csv` khớp hash đóng băng (3bca018d…).

## 7. Việc Hdang làm tay

1. **"Always Keep on This Device"** cho:
   - **B3:** `O/_claude_feasibility/out/02_bank_exposure_group.parquet`, `O/_drive_latest/full_obs_2005_25_tmax30/PHASE2/phase2_sod_bank_year.parquet`.
   - **B5:** `O/_claude_pap/out/rma_county_year.parquet`, `O/_claude_feasibility/out/03_bank_year_season_heat.parquet`, `…/09_ffiec_other_bank_year.parquet`, `O/_claude_feasibility/external/mdrm/MDRM_CSV.csv`, `O/_drive_latest/…/PHASE5/fdic_institution_events.parquet`.
   - **B8:** thư mục `O/_claude_feasibility/` (phần `.py`), 3 file `O/phase3_compute_*.py`; tuỳ chọn `O/_claude_pap/scripts/`.
   - **B9 (tuỳ chọn):** `O/PRISM_Phase3/`, `O/.phase3_heatdays_cache*`, `O/phase3_common_geography/`, `O/PRISM_Phase3_output/`.
2. **Khôi phục `07_ffiec_ag_bank_year.parquet`** từ Version history trên OneDrive web: chọn bản trước 26/11, cỡ vài MB.
3. **Tìm trong Thùng rác OneDrive (web):** `ppt_county_year.parquet`, `bank_year_heat.parquet`, `bank_year_ppt.parquet`, `bank_thrift_flag.parquet`, và code EDA dựng `heat_county_year`.
4. **Chọn phạm vi:** bản thảo (cả `_ban_cu/` không?) và tài liệu tham khảo (`BAI_SE_DUNG` và/hoặc `climate_bank_credit_literature`).
5. **Cấp quyền:** duyệt từng bước; duyệt các lệnh chạy ngoài sandbox. Tuỳ chọn: dùng `/sandbox` cho phép ghi vào repo để giảm số lần hỏi.
6. **Sau B10:** chọn cách sao lưu trước. Chỉ sau đó mới quyết định "Free up space" trên OneDrive cho phần đã chép (không xoá).
