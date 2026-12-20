#!/bin/bash
# RUN_V5_ALL.sh — chạy mọi phân tích RQ3 v5 theo đúng thứ tự phụ thuộc, trong thư mục chứa script này.
# Tất cả là LÀM SAU (post hoc), trừ J07 và L05 (kế hoạch viết trước, khoá SHA-256; tự từ chối chạy nếu kế hoạch/code/dữ liệu khác).
#   Chạy lại TỪ ĐẦU vào thư mục mới (khuyên dùng):  bash RUN_V5_FULL.sh   (script đó dựng thư mục rồi gọi script này)
#   Chạy tại chỗ (chỉ phần còn thiếu, job đã có .npz được bỏ qua):  bash RUN_V5_ALL.sh
#   Chỉ vài bước:  STEPS="pre l m07" bash RUN_V5_ALL.sh
# Bước (theo thứ tự): pre audit repro posthoc reframe reframe2 reframe3 l m07
#   audit    kiểm tra dữ liệu (rq3_v5/audit)                         ~ 5 phút
#   pre      gói Python, tệp đầu vào, tệp dataless, tệp 07            ~ 1 phút
#   repro    tái lập v4 từ panel_v3 (145 job)                        ~ 40 phút
#   posthoc  bước 0–7 (52 job)                                        ~ 40 phút
#   reframe  khả thi 1–3 + R1–R5                                      ~ 40 phút
#   reframe2 J01–J09 (J07 khoá hash)                                  ~ 60 phút
#   reframe3 K1–K5                                                    ~ 90 phút
#   l        L02–L09 (L05 khoá hash)                                  ~ 120 phút
#   m07      nợ xấu NN từ tệp 07 (40 job)                             ~ 40 phút
# Một lệnh lỗi KHÔNG dừng cả chuỗi: được ghi "LỖI" vào nhật ký và đếm; các bước phụ thuộc vào nó sẽ báo lỗi theo.
# Không xoá, không sửa tệp ngoài rq3_v5*/out*. Không commit.
set -u
cd "$(dirname "$0")"; P="$(pwd)"
NP=${NP:-8}
# Python cố định: đúng trình thông dịch đã tạo kết quả cũ (3.13.7, numpy 2.3.4, scipy 1.17.1, sklearn 1.9.0). Bỏ qua .venv nếu đang bật.
# (Bước tái lập v4 tự dùng .venv của repo — xem rq3_v5/repro_v4/run_repro.sh — đúng như lần chạy gốc.)
PY=${PY:-/Library/Frameworks/Python.framework/Versions/3.13/bin/python3}
[ -x "$PY" ] || { echo "DỪNG: không thấy $PY (đặt PY=<đường dẫn python3 có đủ gói>)"; exit 1; }
unset VIRTUAL_ENV PYTHONHOME; export PATH="$(dirname "$PY"):$PATH"; hash -r
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export PYTHONWARNINGS=ignore PYTHONDONTWRITEBYTECODE=1 MPLCONFIGDIR="${TMPDIR:-/tmp}/mpl"
STEPS=${STEPS:-"pre audit repro posthoc reframe reframe2 reframe3 l m07"}
LOG="$P/RUN_V5_ALL_$(date +%Y%m%d_%H%M).log"; FAIL=0; T0=$(date +%s)
say(){ echo "[$(date +%H:%M:%S)] $*" | tee -a "$LOG"; }
has(){ [[ " $STEPS " == *" $1 "* ]]; }
x(){   # x <thư mục> <lệnh...> : chạy một lệnh trong thư mục; lỗi thì ghi và đếm, không dừng
  local d=$1; shift; echo "---- [$d] $*" >> "$LOG"
  ( cd "$d" && "$@" ) >> "$LOG" 2>&1 || { say "   LỖI ($d): $*"; FAIL=$((FAIL + 1)); }; }
xp(){  # xp <thư mục> <script> <số job mỗi tiến trình> : "script list" rồi "script run" song song
  local d=$1 s=$2 n=$3 m; m=$(mktemp); echo "---- [$d] $s (song song, NP=$NP)" >> "$LOG"
  ( cd "$d" && python3 "$s" list 2>/dev/null | xargs -n "$n" -P "$NP" python3 "$s" run ) >> "$LOG" 2>&1 || { say "   LỖI ($d): $s run"; FAIL=$((FAIL + 1)); }
  local e; e=$(cd "$d" && find out -name "*.ERROR.txt" -newer "$m" 2>/dev/null | wc -l | tr -d ' '); rm -f "$m"
  [ "$e" != "0" ] && { say "   $e job lỗi trong $d/$s (xem out/**/*.ERROR.txt)"; FAIL=$((FAIL + e)); }; return 0; }
once(){ # once <thư mục> <tệp kết quả> <lệnh...> : chỉ chạy nếu chưa có kết quả (dùng cho J07, L05 — kế hoạch chỉ chạy một lần)
  local d=$1 f=$2; shift 2; if [ -f "$d/$f" ]; then say "   đã có $d/$f — không chạy lại"; else x "$d" "$@"; fi; }

say "RUN_V5_ALL tại $P — bước: $STEPS — NP=$NP"

# ------------------------------------------------------------------ 0. kiểm tra trước
if has pre; then
  say "0. Kiểm tra môi trường và dữ liệu"
  python3 - <<'EOF' 2>&1 | grep -v cpu_info | tee -a "$LOG"
import importlib, os, stat, sys
from pathlib import Path
for m in ("pandas", "numpy", "scipy", "statsmodels", "sklearn", "pyarrow", "matplotlib"):
    try: importlib.import_module(m)
    except ImportError: sys.exit(f"THIẾU gói {m} trong {sys.executable}: {sys.executable} -m pip install {'scikit-learn' if m == 'sklearn' else m}")
import numpy, scipy, sklearn, pandas
V = dict(numpy=numpy.__version__, scipy=scipy.__version__, sklearn=sklearn.__version__, pandas=pandas.__version__)
GOC = dict(numpy="2.3.4", scipy="1.17.1", sklearn="1.9.0", pandas="2.3.3")
print("Python:", sys.executable, sys.version.split()[0], V)
if V != GOC: print("CẢNH BÁO: phiên bản gói khác lần chạy gốc", GOC, "— kết quả có thể lệch ở chữ số cuối")
M = Path.home() / "mnt/NCKH - NEU"
need = [M / "_claude_pap/rq3_v3/out/panel_v3.parquet", M / "data_external/usdm/county_year_drought.parquet", M / "_claude_eda/out/tab/heat_county_year.parquet",
        M / "_drive_latest/full_obs_2005_25_tmax30/PHASE2/phase2_footprint_weights_lag1.parquet", M / "_drive_latest/full_obs/phase1/phase1_community_all_observations_2005_2025-2.parquet",
        M / "_claude_feasibility/out/12_ffiec_ri_rce_bank_year.parquet", M / "_claude_pap/out/county_panel.parquet", M / "_claude_pap/out/bank_scales.json",
        M / "_claude_feasibility/external/bea/extracted/CAINC45_US_1969_2022.csv", M / "_claude_feasibility/out/07_ffiec_ag_bank_year.parquet",
        Path.home() / "Projects/NCKH NEU /nckh_data/external/rma/sobcov_2010.zip", Path.home() / "rq3cache/v3_real"]
bad = [str(p) for p in need if not p.exists() or (os.stat(p).st_flags & stat.SF_DATALESS)]
if bad: sys.exit("DỪNG: thiếu hoặc dataless (Finder → chuột phải → Always Keep on This Device):\n  " + "\n  ".join(bad))
f7 = M / "_claude_feasibility/out/07_ffiec_ag_bank_year.parquet"
if open(f7, "rb").read(4) != b"PAR1": sys.exit("DỪNG: tệp 07 không phải parquet — khôi phục bản 2.0 (936.780 byte) trên OneDrive")
for d in ("rq3_v5/repro_v4", "rq3_v5/audit", "rq3_v5_posthoc", "rq3_v5_reframe/rma_download", "rq3_v5_reframe2/rma_download", "rq3_v5_round4"):
    if not (Path.cwd() / d).exists(): sys.exit(f"DỪNG: thiếu {d}")
print("Kiểm tra xong: đủ gói, đủ dữ liệu, tệp 07 hợp lệ.")
EOF
  [ "${PIPESTATUS[0]}" = "0" ] || { say "DỪNG ở bước kiểm tra."; exit 1; }
fi

# ------------------------------------------------------------------ audit
if has audit; then
  say "A. Kiểm tra dữ liệu (rq3_v5/audit)"
  x rq3_v5/audit python3 audit_data.py meta
  x rq3_v5/audit python3 audit_data.py content
fi

# ------------------------------------------------------------------ 1. tái lập v4
if has repro; then
  say "1. Tái lập v4 từ panel_v3 (rq3_v5/repro_v4)"
  if [ -f rq3_v5/repro_v4/out_20261217/compare.json ]; then say "   đã có compare.json — bỏ qua"; else x rq3_v5/repro_v4 bash run_repro.sh; fi
fi

# ------------------------------------------------------------------ 2. bước 0–7
if has posthoc; then
  say "2. rq3_v5_posthoc (bước 0–7)"
  x rq3_v5_posthoc python3 inventory.py
  x rq3_v5_posthoc python3 jobs.py selftest
  x rq3_v5_posthoc python3 jobs.py prep
  x rq3_v5_posthoc python3 jobs.py support
  x rq3_v5_posthoc env NP="$NP" bash run_all.sh
  x rq3_v5_posthoc python3 report.py
fi

# ------------------------------------------------------------------ 3. khả thi 1–3 + R1–R5
if has reframe; then
  say "3. rq3_v5_reframe (khả thi 1–3, R1–R5)"
  xp rq3_v5_reframe credit.py 1;  x rq3_v5_reframe python3 credit.py report
  x  rq3_v5_reframe python3 rma.py
  x  rq3_v5_reframe python3 longdiff.py
  xp rq3_v5_reframe credit2.py 1; x rq3_v5_reframe python3 credit2.py report
  x  rq3_v5_reframe python3 rma2.py
  x  rq3_v5_reframe python3 ledger.py
  x  rq3_v5_reframe python3 longdiff2.py
  x  rq3_v5_reframe python3 r5.py
fi

# ------------------------------------------------------------------ 4. J01–J09
if has reframe2; then
  say "4. rq3_v5_reframe2 (J01–J09)"
  x  rq3_v5_reframe2 python3 J03_absolute.py
  xp rq3_v5_reframe2 J04_J06_jobs.py 4; x rq3_v5_reframe2 python3 J04_J06_jobs.py report
  once rq3_v5_reframe2 out/J07/J07_result.json python3 J07_run.py
  x  rq3_v5_reframe2 python3 J01_ledger.py
  x  rq3_v5_reframe2 python3 J05_vw.py
  x  rq3_v5_reframe2 python3 J05b_cluster.py
  x  rq3_v5_reframe2 sh -c 'printf "%s\n" SHR_h0_same SHR_h0_warm LAG_h0_same LAG_h0_warm LTL_h0_same LTL_h0_warm | xargs -n 1 -P 6 python3 J06b_warm.py run'
  x  rq3_v5_reframe2 python3 J06b_warm.py report
  x  rq3_v5_reframe2 python3 J02_usd.py
  x  rq3_v5_reframe2 python3 J08_rma.py
  x  rq3_v5_reframe2 python3 J09_tables.py
fi

# ------------------------------------------------------------------ 5. K1–K5
if has reframe3; then
  say "5. rq3_v5_reframe3 (K1–K5)"
  xp rq3_v5_reframe3 K1_bank_axis.py 14; x rq3_v5_reframe3 python3 K1_bank_axis.py report
  xp rq3_v5_reframe3 K23_hetero.py 6;    x rq3_v5_reframe3 python3 K23_hetero.py report
  x  rq3_v5_reframe3 env OMP_NUM_THREADS=4 python3 K4_dml.py
  x  rq3_v5_reframe3 env OMP_NUM_THREADS=4 python3 K5_ews.py
fi

# ------------------------------------------------------------------ 6. đợt L
if has l; then
  say "6. rq3_v5_round4 (L02–L09; L05 khoá hash)"
  once rq3_v5_round4 out/L05/L05_result.json python3 L05_run.py
  xp rq3_v5_round4 L02_tail.py 4;  x rq3_v5_round4 python3 L02_tail.py report
  xp rq3_v5_round4 L03_cycle.py 2; x rq3_v5_round4 python3 L03_cycle.py report
  x  rq3_v5_round4 python3 L04_prf.py prf
  xp rq3_v5_round4 L04_prf.py 1;   x rq3_v5_round4 python3 L04_prf.py report
  x  rq3_v5_round4 python3 L07_offset.py
  x  rq3_v5_round4 python3 L08_usd.py
  x  rq3_v5_round4 python3 L06_hpp.py
  x  rq3_v5_round4 python3 L01_L09.py l01
  x  rq3_v5_round4 python3 L01_L09.py j10
fi

# ------------------------------------------------------------------ 7. M07
if has m07; then
  say "7. rq3_v5_round4/M07 (NPL NN, NPL SX NN = P2, quá hạn 30–89 NN, NPL phi NN)"
  x  rq3_v5_round4 python3 M07_ag_npl.py check
  xp rq3_v5_round4 M07_ag_npl.py 2; x rq3_v5_round4 python3 M07_ag_npl.py report
fi

say "XONG sau $(( ($(date +%s) - T0) / 60 )) phút; số lệnh lỗi: $FAIL. Nhật ký: $LOG"
find rq3_v5* -name "*.ERROR.txt" 2>/dev/null | head -20
[ "$FAIL" = "0" ]
