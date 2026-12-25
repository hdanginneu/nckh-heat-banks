#!/usr/bin/env bash
# Trưởng nhóm chạy trên số thật, sau khi r16 xong. Khối 5 năm (PLAN.md, mục cuối). Dừng giữa chừng thì gọi lại đúng lệnh này.
set -euo pipefail
cd "$(dirname "$0")"
F="${R16_RA:-$HOME/Downloads/r16_ket_qua}"
[ -f "$F/BAO_CAO.md" ] || { echo "DỪNG: r16 chưa xong (chưa có $F/BAO_CAO.md)."; exit 1; }
if [ "$(uname)" = Darwin ]; then exec caffeinate -i bash chay.sh --that --khoi 5; fi
exec bash chay.sh --that --khoi 5
