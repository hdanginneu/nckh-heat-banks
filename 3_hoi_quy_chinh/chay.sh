#!/usr/bin/env bash
# bash chay.sh → chạy trọn r16 trên bảng 30 năm của r18. Thứ tự: kiểm tệp; chọn độ dài khối (chưa đọc kết quả ngân hàng); bảng kiểm rò rỉ; cổng; các phép; báo cáo.
# Đứt thì gõ lại đúng lệnh này là chạy tiếp.
# R18_RA: thư mục kết quả của r18 (mặc định ~/Downloads/r18_ket_qua). R12_RA: thư mục có thuoc_tu_hoc.parquet của r12 (mặc định ~/Downloads/r12_ket_qua/chuan; thiếu thì ghi "chưa chạy"). R16_OUT: thư mục ra (mặc định ~/Downloads/r16_ket_qua). R16_TIEN_TRINH: số tiến trình ở các bước nặng (mặc định 4).
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; PY="${PYTHON:-python3}"
tuyet_doi() { case "$1" in /*) printf '%s' "$1";; *) printf '%s/%s' "$PWD" "$1";; esac; }      # đường dẫn tương đối tính từ chỗ gõ lệnh
export R18_RA="$(tuyet_doi "${R18_RA:-$HOME/Downloads/r18_ket_qua}")"; export R12_RA="$(tuyet_doi "${R12_RA:-$HOME/Downloads/r12_ket_qua/chuan}")"; export R16_OUT="$(tuyet_doi "${R16_OUT:-$HOME/Downloads/r16_ket_qua}")"; export RQ3_R9_OUT="$R16_OUT"; export PYTHONDONTWRITEBYTECODE=1
command -v "$PY" >/dev/null || { echo "DỪNG: không thấy $PY. CHƯA XONG."; exit 1; }
[ -d "$R18_RA" ] || { echo "DỪNG: không thấy $R18_RA. Đây là kết quả của gói r18 (bảng 30 năm). Chạy bash chay.sh của r18 trước, hoặc đặt biến R18_RA. CHƯA XONG."; exit 1; }
mkdir -p "$RQ3_R9_OUT" || exit 1
if [ "${R16_KHOA:-}" != "$$" ]; then exec "$PY" -B "$HERE/code/khoa.py" "$RQ3_R9_OUT/khoa.lock" bash "$HERE/chay.sh"; fi   # giữ khoá: không cho chạy hai lần cùng lúc
LAI="R18_RA='$R18_RA' R12_RA='$R12_RA' R16_OUT='$R16_OUT' bash '$HERE/chay.sh'"; LOG="$RQ3_R9_OUT/chay_log.txt"; cd "$HERE/code" || exit 1; N="${R16_TIEN_TRINH:-4}"; CON=()
dung() { echo "== DỪNG ở bước: $1. CHƯA XONG. Đọc dòng DỪNG ở trên; sửa đúng chỗ đó (thiếu tệp, đổi tệp) rồi gõ lại: $LAI. Đừng sửa code để vượt cổng." | tee -a "$LOG"; exit 1; }
ngat() { for p in "${CON[@]:-}"; do [ -n "$p" ] && kill "$p" 2>/dev/null; done; echo "== Bị ngắt. CHƯA XONG. Để chạy tiếp, gõ: $LAI" | tee -a "$LOG"; exit 130; }
trap ngat INT TERM
if [ "$(uname)" = Darwin ] && command -v caffeinate >/dev/null; then caffeinate -i -w $$ 9>&- & fi
xong() { "$PY" -B buoc_xong.py "$1" 2>/dev/null; }
chay() { echo "== $(date '+%d/%m %H:%M') $*" | tee -a "$LOG"; "$PY" -B "$@" 2>&1 | tee -a "$LOG"; [ "${PIPESTATUS[0]}" -eq 0 ] || dung "$*"; }
buoc() { if xong "$1"; then echo "== đã xong từ trước: $1" | tee -a "$LOG"; else shift; chay "$@"; fi; }
song_song() {   # nhiều tiến trình cùng lúc, mỗi tiến trình một luồng tính; phần nào có tệp rồi thì bỏ qua
  echo "== $(date '+%d/%m %H:%M') $*, $N tiến trình" | tee -a "$LOG"; CON=(); local k p loi=0
  for ((k = 0; k < N; k++)); do OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 "$PY" -B "$@" "$k" "$N" >> "$LOG" 2>&1 & CON+=($!); done
  for p in "${CON[@]}"; do wait "$p" || loi=1; done; CON=(); [ "$loi" -eq 0 ] || { tail -15 "$LOG"; dung "$*"; }; }
chay b0_kiem_dau_vao.py
# ---- chỉ số giả và khung của bảng; chưa đọc cột kết quả nào
buoc chon_khoi_chuan_bi chon_khoi.py chuan_bi
mo_phong() { song_song chon_khoi.py chay; chay chon_khoi.py xet; song_song chon_khoi.py chay; }
xong chon_khoi_dinh || mo_phong                       # mô hình chính, đủ năm độ dài khối
buoc chon_khoi_dinh chon_khoi.py dinh                 # khoá độ dài khối
xong chon_khoi || mo_phong                            # các phép kèm theo, ở độ dài vừa khoá
buoc chon_khoi chon_khoi.py gop
buoc ro_ri ro_ri.py
# ---- từ đây mới đọc kết quả ngân hàng
buoc b1_cong b1_cong.py
for p in phep1 phep6 phep7 phep8 phep9 phep4 phep3; do buoc $p $p.py; done
xong phep5 || song_song phep5.py chay
buoc phep5 phep5.py gop
buoc phep2 phep2.py
buoc doi_chung doi_chung.py
buoc viec_nho viec_nho.py
buoc xuat_r14 xuat_r14.py
chay bao_cao.py
echo "== XONG. Báo cáo: $RQ3_R9_OUT/BAO_CAO.md." | tee -a "$LOG"
