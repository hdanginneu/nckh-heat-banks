#!/bin/bash
# Chạy mọi job POST HOC v5 (17/12/2026), song song, BLAS 1 luồng. Job đã có .npz thì bỏ qua. Không ghi ngoài out/.
cd "$(dirname "$0")"
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
NP=${NP:-6}
mkdir -p out/logs
echo "bắt đầu $(date '+%F %T')"
# job nặng trước
{ echo dl; echo core_C2; python3 jobs.py list 2>/dev/null | grep -v -x -e dl -e core_C2; } > out/logs/joblist.txt
xargs -P "$NP" -I{} sh -c 'python3 jobs.py run {} >> out/logs/{}.txt 2>&1; tail -1 out/logs/{}.txt' < out/logs/joblist.txt
echo "xong $(date '+%F %T')"
ls out/jobs/*.ERROR.txt 2>/dev/null && echo "CÓ LỖI" || echo "không có lỗi"
