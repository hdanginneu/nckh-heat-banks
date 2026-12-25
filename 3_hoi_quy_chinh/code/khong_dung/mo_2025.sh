#!/usr/bin/env bash
# bash mo_2025.sh → mở thay đổi tỷ trọng cho vay năm 2025, MỘT LẦN, sau khi  bash chay.sh  đã xong trọn. Cùng các biến R18_RA, R16_OUT, R12_RA với chay.sh.
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; PY="${PYTHON:-python3}"
export R18_RA="${R18_RA:-$HOME/Downloads/r18_ket_qua}"; export RQ3_R9_OUT="${R16_OUT:-$HOME/Downloads/r16_ket_qua}"; export PYTHONDONTWRITEBYTECODE=1
[ -f "$RQ3_R9_OUT/lan_chay.json" ] || { echo "DỪNG: chưa có lần chạy nào ở $RQ3_R9_OUT. Chạy bash chay.sh trước."; exit 1; }
cd "$HERE/code" && exec "$PY" -B khoa.py "$RQ3_R9_OUT/khoa.lock" "$PY" -B mo_2025.py
