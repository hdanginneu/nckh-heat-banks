#!/usr/bin/env bash
# Dùng: bash chay.sh [thư mục kết quả] [thư mục ra]
# Biến P9_R18, P9_R12, P9_R16, P9_R14 (nếu có) thay cho từng thư mục con.
set -eu
DAY="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VAO="${1:-}"
RA="${2:-ra}"
if [ -z "$VAO" ]; then
  for d in "ket_qua_gia" "$DAY/ket_qua_gia" "$DAY/../ket_qua_gia"; do
    if [ -d "$d" ]; then VAO="$d"; break; fi
  done
fi
VAO="${VAO:-ket_qua_gia}"
export PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg
PY=""
for p in "${PYTHON:-}" python3 python; do
  if [ -n "$p" ] && "$p" -c 'import sys, numpy, pandas, matplotlib, docx; sys.exit(sys.version_info[0] != 3)' >/dev/null 2>&1; then
    PY="$p"; break
  fi
done
if [ -z "$PY" ]; then
  echo "Không thấy python3 có đủ thư viện. Cài: python3 -m pip install numpy pandas matplotlib python-docx" >&2
  echo "Hoặc chỉ python cần dùng: PYTHON=/đường/dẫn/python3 bash chay.sh ..." >&2
  exit 1
fi
exec "$PY" "$DAY/code/chay.py" "$VAO" "$RA"
