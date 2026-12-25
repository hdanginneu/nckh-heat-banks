#!/usr/bin/env bash
# bash chay.sh → dựng bảng 30 năm: kiểm tệp, thử gài rò rỉ trên dữ liệu giả, bảy bước, báo cáo. Bị ngắt thì gõ lại đúng lệnh này là chạy tiếp từ bước dở.
# Đổi đường dẫn bằng các biến R18_THO, R18_TAM, R18_RA, R18_NHIET, R18_MUA, R18_TMAX_NGAY, R18_TIGER, R18_PANEL_V3, R18_PANEL_E41 (xem README.md).
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; PY="${PYTHON:-python3}"
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
command -v "$PY" >/dev/null 2>&1 || { echo "DỪNG: không thấy $PY. Cài Python 3 rồi chạy lại. CHƯA XONG."; exit 1; }
"$PY" -c "import numpy, pandas, scipy, pyarrow" 2>/dev/null || { echo "DỪNG: $PY thiếu một trong các thư viện numpy, pandas, scipy, pyarrow. CHƯA XONG."; exit 1; }
for v in R18_THO R18_TAM R18_RA R18_NHIET R18_MUA R18_TMAX_NGAY R18_TIGER R18_PANEL_V3 R18_PANEL_E41; do      # đường dẫn tương đối hiểu theo thư mục đang đứng khi gõ lệnh, đổi ngay thành tuyệt đối để mọi bước đọc cùng một chỗ
  d="${!v:-}"; case "$d" in ""|/*) ;; "~") export "$v=$HOME" ;; "~/"*) export "$v=$HOME/${d#??}" ;; *) export "$v=$PWD/$d" ;; esac
done
RA="${R18_RA:-$HOME/Downloads/r18_ket_qua}"
ket_qua_cu() {      # lần chạy này chưa xong: nói rõ thư mục kết quả đang chứa gì
  if [ -e "$RA/NGUON_cu.json" ]; then echo "== Chú ý: $RA đang giữ kết quả của một lần chạy CŨ, không phải lần này (NGUON_cu.json, BAO_CAO_r18_cu.md). Đừng dùng."
  elif [ -e "$RA/NGUON.json" ]; then echo "== Chú ý: $RA đang giữ kết quả của lần chạy trước, không phải lần này. Mã và ngày của lần đó ghi trong NGUON.json."; fi
}
TAM="${R18_TAM:-$HOME/Downloads/r18_tam}"; mkdir -p "$TAM" || { echo "DỪNG: không tạo được thư mục $TAM. CHƯA XONG."; exit 1; }
if [ "${R18_KHOA:-}" != "$$" ]; then exec "$PY" -B "$HERE/code/khoa.py" "$TAM/khoa.lock" bash "$HERE/chay.sh"; fi      # giữ khoá: không cho chạy hai lần cùng lúc
trap 'echo "== Bị ngắt. CHƯA XONG. Gõ lại: bash chay.sh"; ket_qua_cu; exit 130' INT TERM
if [ "$(uname)" = Darwin ] && command -v caffeinate >/dev/null 2>&1; then caffeinate -i -w $$ 9>&- 2>/dev/null & fi    # không cho máy ngủ khi đang chạy
cd "$HERE/code" || exit 1
for b in 0_kiem_tep gai_ro_ri 1_ngan_hang 2_nen 3_dia_ban 4_nong_mua 5_ngo_dau 6_bang 7_kiem 8_bao_cao; do
  "$PY" -B "$b.py" || { echo "== DỪNG ở bước $b. CHƯA XONG. Đọc dòng DỪNG ở trên, sửa đúng chỗ đó rồi gõ lại: bash chay.sh. Đừng sửa code để vượt qua."; ket_qua_cu; exit 1; }
done
echo "== XONG. Kết quả ở $RA"
