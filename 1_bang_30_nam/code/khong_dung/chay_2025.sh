#!/usr/bin/env bash
# bash chay_2025.sh → mở kết quả để dành của năm 2025. MỘT lần, sau khi r16 đã khoá khoảng dự kiến. Xem mục "Năm 2025" của README.md.
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; PY="${PYTHON:-python3}"; TAM="${R18_TAM:-$HOME/Downloads/r18_tam}"
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
[ -d "$TAM" ] || { echo "DỪNG: chưa có $TAM. Chạy trước: bash chay.sh"; exit 1; }
if [ "${R18_KHOA:-}" != "$$" ]; then exec "$PY" -B "$HERE/code/khoa.py" "$TAM/khoa.lock" bash "$HERE/chay_2025.sh"; fi      # dùng chung khoá với chay.sh
cd "$HERE/code" || exit 1
"$PY" -B bang_2025.py || { echo "== CHƯA MỞ năm 2025. Đọc dòng DỪNG ở trên."; exit 1; }
