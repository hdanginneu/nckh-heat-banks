#!/bin/bash
# run_repro.sh — tái lập toàn bộ run_v3 SPEC=main (98 job RI, 46 job SE, CHK) vào thư mục mới; LÀM SAU (17/12/2026).
# Không ghi vào rq3_v3/results_real/ hay ~/rq3cache/ (repro_v4.py compare kiểm bằng dấu vân tay).
set -euo pipefail
cd "$(dirname "$0")"
PY=../../../.venv/bin/python
export REPRO_OUT=${REPRO_OUT:-out_20261217}
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
NW=${NW:-8}
mkdir -p "$REPRO_OUT/logs"
echo "bắt đầu $(date '+%F %T')"
$PY repro_v4.py fingerprint
$PY repro_v4.py prep
for w in $(seq 0 $((NW-1))); do $PY repro_v4.py worker "$w" "$NW" > "$REPRO_OUT/logs/worker_$w.txt" 2>&1 & done
wait
$PY repro_v4.py collect | tee "$REPRO_OUT/logs/collect.txt"
$PY repro_v4.py check | tee "$REPRO_OUT/logs/check.txt"
$PY repro_v4.py compare | tee "$REPRO_OUT/logs/compare.txt"
echo "xong $(date '+%F %T')"
