# Kiểm dữ liệu RQ3 trước v5 (17/12/2026)

**LÀM SAU** (không thuộc PAP nào). Chỉ đọc; không xoá, chép, di chuyển hay ghi đè file dữ liệu gốc nào. Script: `audit_data.py`; số liệu thô: `out/meta_20261217.tsv`, `out/content_20261217.tsv`, `out/meta_20261217_summary.json`.

## Cách kiểm
1. **Pha `meta`**: chỉ `os.stat`, không mở nội dung file nào. So 1.468 file trong ảnh chụp `docs/migration/ondrive_sizes.tsv` (26/11, B0) cùng 16 file theo dõi thêm (các file hỏng ở CODE_MAP 4.0, các đầu vào đi qua `~/mnt`).
2. **Pha `content`**: chỉ mở file **không** `dataless` (kiểm lại cờ ngay trước khi mở):
   - sha256 so với `MANIFEST.sha256` (72 file), `hashes_frozen_v3.json` mục `data` (2), khoá `ROOT:` của P2 (2) và P3 (1);
   - magic bytes `PAR1` ở đầu và cuối, cùng footer, cho mọi `.parquet`.

Ký hiệu: `O/` = `OneDrive/NCKH - NEU/`; `DI/` = `O/_handoff_v3/data_inputs/`.

## 1. File hỏng (nội dung sai, đã nằm trên máy)

| File | Cỡ | Nội dung thật | Code có dùng? | Cần làm |
|---|---|---|---|---|
| `O/_claude_feasibility/out/07_ffiec_ag_bank_year.parquet` | 6.346 B | không phải parquet: chuỗi `/Users/runner/work/crossbow/…arrow/cpp/src/arrow/uti…` (một mảnh của thư viện Arrow) | **có**: `build_v3.lookup` → `run_p2` → `run_p3`, `run_rob`, `checks_d`, `run_e41`; `explore_v3`, `sesoi_v3`, `11_build`, `make_codebook`, E41 `01`, `e41_common` | **khôi phục từ Version history** trên OneDrive web (bản trước 26/11, cỡ vài MB). Theo quyết định đã duyệt: không tự trích lại |
| `O/_claude_pap/out/bank_panel.parquet` | 225 B | CSV `sample,odds_ratio,or_lo,…` của một file khác | không (code đọc bản trong `DI/`, bản này tốt) | để nguyên, kho nguội |
| `O/_claude_pap/out/county_panel.parquet` | 20 B | `design dLIQ 0 89637` | không (như trên) | để nguyên |
| `O/heat_shocks_bank_stability/.git/HEAD` | 1.571 B | mã Python | không (repo cũ) | để nguyên |
| `DI/_claude_eda/out/tab/ppt_county_year.parquet` | 129 B, `dataless` | bản giữ chỗ (symlink cũ bị OneDrive biến thành file), không phải dữ liệu | file thật **không có ở đâu**; cần cho `10_build_county_panel`, R9 (`run_rob`), E41 `04_build_panel_ext` | tìm trong Thùng rác OneDrive (cùng `bank_year_heat`, `bank_year_ppt`, `bank_thrift_flag`) |

Không có file hỏng mới so với 26/11 (cỡ của cả 4 file hỏng giữ nguyên).

## 2. File chỉ cần tải về (`dataless`; cỡ trên OneDrive khớp ảnh chụp 26/11)

| Nhóm | File (`O/…`) | Cỡ | Code cần |
|---|---|---|---|
| Tầng 1 | `_claude_feasibility/out/02_bank_exposure_group.parquet` | 150.652 B | `farmshare_pre`: `run_rob`, `checks_d`, `11_build` |
| Tầng 1 | `_drive_latest/full_obs_2005_25_tmax30/PHASE2/phase2_sod_bank_year.parquet` | 9.494.597 B | hạt trụ sở: `11_build`, E41 |
| Tầng 2 | `_claude_pap/out/rma_county_year.parquet` | 4.195.588 B | `10_build_county_panel` |
| Tầng 2 | `_claude_feasibility/out/03_bank_year_season_heat.parquet` | 3.803.157 B | `11_build` |
| Tầng 2 | `_claude_feasibility/out/09_ffiec_other_bank_year.parquet` | 4.241.489 B | `make_codebook` |
| Tầng 2 | `_claude_feasibility/external/mdrm/MDRM_CSV.csv` | 91.177.976 B | `make_codebook` |
| Tầng 2 | `_drive_latest/full_obs_2005_25_tmax30/PHASE5/fdic_institution_events.parquet` | 1.706.441 B | `11_build` |
| Code thượng nguồn | 14 file `_claude_feasibility/*.py` (gồm `02_exposure.py` chứa công thức FarmShare_pre, `07_ffiec_ag_extract.py`) và 3 file `phase3_compute_county_year_heatdays_*.py` | 0,2 MB | để đọc/kiểm, không script nào import |

- Không file nào trong số này có hash tham chiếu. Sau khi Hdang bấm "Always Keep on This Device", phải kiểm nội dung theo `docs/MIGRATION_PLAN.md` §6 (ví dụ `02`: `farmshare_pre` khớp cột cùng tên của `panel_v3` ở mọi ngân hàng), vì OneDrive từng tải về bản sai (CODE_MAP 4.0).
- Đếm `dataless` theo thư mục, không đổi so với CODE_MAP: `_claude_feasibility/out` 31/38; `_drive_latest` 92/166 (26/11 ghi 165 file); `_claude_pap/out` 84/154.

## 3. Thiếu hoặc đổi chỗ (không phải lỗi OneDrive)

| Mục | Hiện trạng | Hệ quả |
|---|---|---|
| `DI/_claude_feasibility/12_ffiec_ri_rce_extract.py` | **thiếu** ở đường dẫn code dùng (`~/mnt/…`). Bản ở `O/_claude_feasibility/` có trên máy và **khớp hash** `hashes_frozen_p2.json` | `guard_real` của `run_p2` dừng (kéo theo P3, rob, E41, `checks_d`) |
| RMA thô `~/Projects/nckh_data/external/rma/` | **đã đổi chỗ** sang `~/Projects/NCKH NEU /nckh_data/external/rma/` (thư mục đổi lúc 21:57 ngày 17/12). Đủ 47/47 file, cùng tên, cùng cỡ với ảnh chụp | `_pap_common.py:19` (đóng băng) còn trỏ chỗ cũ: `10_build_county_panel`, `10_process_rma`, `run_p3` (mức bảo hiểm) sẽ lỗi khi đọc RMA thô. Cách sửa không đụng code đóng băng: một symlink `~/Projects/nckh_data` → chỗ mới (chưa làm; cần Hdang duyệt) |
| `_claude_eda/out/tab/{bank_year_heat, bank_year_ppt, bank_thrift_flag, ppt_county_year}.parquet` và code EDA dựng nhiệt | không có ở đâu | không dựng lại được `bank_panel` v1, R9, E41 `04` |

## 4. File tốt (đã kiểm nội dung)
- `MANIFEST.sha256`: **72/72 khớp** (gồm `bank_panel`, `county_panel`, phase1, footprint weights, `heat_county_year`, BEA).
- `panel_v3.parquet` = `a72f9e4f…` và `county_year_drought.parquet` = `f732b0e8…`: **khớp** `hashes_frozen_v3.json` (kiểm chéo bằng `shasum`).
- `12_ffiec_ri_rce_bank_year.parquet` và `12_ffiec_ri_rce_extract.py` (bản `O/`): khớp `hashes_frozen_p2.json`. `rma_coverage_ratio.csv`: khớp `hashes_frozen_p3.json`.
- 36 file `.parquet` không `dataless` đều có `PAR1` ở hai đầu và đọc được footer.

## 5. Sự kiện metadata lúc 21:58 ngày 17/12
- 658 file trên OneDrive (gồm cả file `dataless`) có ctime = 2026-12-17 21:58, trong cùng một phút; cỡ, mtime và cờ `dataless` **không đổi**. 78 file có hash vẫn khớp.
- Kết luận: chỉ metadata đổi, nội dung không đổi [F với file có hash; I với phần còn lại].
- Nguyên nhân chưa rõ [I]: trùng lúc thư mục `nckh_data` được chuyển (21:57) và các `.DS_Store` đổi (21:58). Nếu Hdang đã bấm ghim lúc đó thì việc tải `02`, `phase2_sod` chưa xong: hai file vẫn `dataless`.

## 6. Ảnh hưởng đến việc chạy v5

| Chạy được ngay (đầu vào đủ và đã kiểm) | Bị chặn | Gỡ bằng |
|---|---|---|
| `rq3_v3/run_v3.py` (C1–C5, LP, R2–R4, placebo, hao hụt; cả `SPEC=dr`), mọi phân tích mới chỉ dùng cột có sẵn trong `panel_v3` | P1/P2 (Bảng 5.2), P3 (Bảng 5.3), `run_rob` (Bảng 5.4/D2), `checks_d` (Bảng 3.1), E41, `explore_v3` (E1–E4, Bảng B1), `sesoi_v3` | khôi phục `07`; đặt `12_…extract.py` vào `DI/_claude_feasibility/`; ghim `02` |
| `rq3_b/run_b.py` (B1–B4), `rq3_rep`, `rq3_ins` (chỉ `county_panel`), `rq3_figs` | R9 (`ppt_county_year`); dựng lại `bank_panel`/`county_panel` từ đầu | tìm file trong Thùng rác; symlink RMA; ghim tầng 2 |
| | biến mới lấy từ dữ liệu FFIEC nông nghiệp chưa có trong `panel_v3` | khôi phục `07` |

Lưu ý khi chạy thử: `run_v3.py`, `run_b.py`, … ghi cứng vào `results_real/` của chính chúng. Chạy thử phải đổi thư mục ghi như `rq3_v5/repro_v4/repro_v4.py`, không gọi thẳng.
