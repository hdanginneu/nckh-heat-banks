#!/usr/bin/env bash
# Dùng MỘT LẦN: chuyển lần chạy dở của bản code cũ sang bản đã sửa, giữ lại phần chọn khối (số giả) đã tính, rồi chạy tiếp tới hết.
# Chỉ chép tệp kq_*.csv của bước chọn khối. Không chép kết quả ngân hàng nào. Thư mục cũ đổi tên, không xoá.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; PY="${PYTHON:-python3}"
RA="${R16_OUT:-$HOME/Downloads/r16_ket_qua}"
export R18_RA="${R18_RA:-$HOME/Downloads/r18_ket_qua}" R12_RA="${R12_RA:-$HOME/Downloads/r12_ket_qua/chuan}" R16_OUT="$RA" RQ3_R9_OUT="$RA" PYTHONDONTWRITEBYTECODE=1
[ -d "$RA/tam_chon_khoi" ] || { echo "Không thấy lần chạy dở ở $RA. Chạy thẳng: bash $HERE/chay.sh"; exit 1; }
"$PY" - "$RA/khoa.lock" <<'P' || { echo "DỪNG: lần chạy cũ vẫn đang chạy. Sang cửa sổ đó bấm Ctrl+C, chờ dòng “Bị ngắt”, rồi gõ lại lệnh này."; exit 1; }
import fcntl, sys
f = open(sys.argv[1], "a")
try: fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
except OSError: sys.exit(1)
P
if "$PY" - "$RA/lan_chay.json" "$HERE/code" <<'P'
import hashlib, json, sys, pathlib
L = json.load(open(sys.argv[1]))["code"]; c = pathlib.Path(sys.argv[2]); sys.exit(0 if L.get("chung.py") == hashlib.sha256((c / "chung.py").read_bytes()).hexdigest() else 1)
P
then echo "Đã ở bản mới. Chạy tiếp."; exec bash "$HERE/chay.sh"; fi
CU="${RA}_ban_cu_$(date '+%d%m_%H%M%S')"
DA_MO="chưa"; ls "$RA"/xong_b1_cong.json "$RA"/p[1-9]_*.csv >/dev/null 2>&1 && DA_MO="RỒI"
mv "$RA" "$CU"; mkdir -p "$RA"; cd "$HERE/code"
"$PY" -B b0_kiem_dau_vao.py; "$PY" -B chon_khoi.py chuan_bi
if cmp -s "$CU/ck_chuan_bi.json" "$RA/ck_chuan_bi.json"; then
  mkdir -p "$RA/tam_chon_khoi"; find "$CU/tam_chon_khoi" -name 'kq_*.csv' -exec cp -p {} "$RA/tam_chon_khoi/" \;
  N="$(find "$RA/tam_chon_khoi" -name 'kq_*.csv' | wc -l | tr -d ' ')"
else N=0; echo "Phần chuẩn bị khác bản cũ, nên KHÔNG dùng lại; chọn khối tính lại từ đầu."; fi
echo "$(date '+%d/%m/%Y %H:%M:%S') chuyển từ $CU: dùng lại $N khối của bước chọn khối. Bản cũ đã mở kết quả ngân hàng: $DA_MO." | tee "$RA/CHUYEN_BAN.txt"
[ "${CHI_CHUYEN:-}" = 1 ] || exec bash "$HERE/chay.sh"
