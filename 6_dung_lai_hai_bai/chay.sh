#!/usr/bin/env bash
# bash chay.sh vw    dựng lại bài Vollmar–Wening
# bash chay.sh jio   dựng lại bài Jaromczyk và cộng sự
# bash chay.sh het   cả hai bài, rồi so hai cách làm. Không ghi gì cũng là het.
# Đứt thì gõ lại đúng lệnh đó: phần đã xong được dùng lại. Dòng cuối cùng luôn là "== XONG" hoặc "== CHƯA XONG".
# R15_THO, R15_TAM, R15_RA: tệp gốc, bảng trung gian, kết quả. R15_TIEN_TRINH: số tiến trình ở các bước mô phỏng (mặc định 4). PYTHON: python khác.
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; PY="${PYTHON:-python3}"; PHAN="${1:-het}"
thoi() { echo "DỪNG: $1"; echo "== CHƯA XONG."; exit 1; }
case "$PHAN" in vw|jio|het) ;; *) thoi "không có phần '$PHAN'. Dùng: bash chay.sh vw | jio | het";; esac
command -v "$PY" >/dev/null || thoi "không thấy $PY."
if [ "${R15_GIA:-}" = 1 ]; then      # dữ liệu giả: mọi đường dẫn phải đặt tay, không cái nào tự trỏ tới tệp thật
  for v in R15_THO R15_TAM R15_RA R15_NHIET_NHOM R15_TMAX_NGAY R15_SOD_DU_PHONG; do [ -n "${!v:-}" ] || thoi "R15_GIA=1 mà chưa đặt $v. Dùng: source THƯ_MỤC_GIẢ/moi_truong.sh"; done
else                                 # dữ liệu thật: không cho lẫn biến chỉ dùng để thử
  for v in R15_R R15_HC_CO R15_HC_BO R15_MP_BO R15_BO_TU_KIEM; do [ -z "${!v:-}" ] || thoi "đang đặt $v=${!v}. Biến này chỉ dùng khi thử dữ liệu giả. Mở cửa sổ Terminal mới rồi gõ lại lệnh."; done
fi
tuyet_doi() { case "$1" in /*) printf '%s' "$1";; *) printf '%s/%s' "$PWD" "$1";; esac; }
export R15_THO="$(tuyet_doi "${R15_THO:-$HOME/Downloads/r15_dung_lai_sat/tho}")" R15_TAM="$(tuyet_doi "${R15_TAM:-$HOME/Downloads/r15_dung_lai_sat/tam}")" R15_RA="$(tuyet_doi "${R15_RA:-$HOME/Downloads/r15_ket_qua}")"
export PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1; N="${R15_TIEN_TRINH:-4}"
case "$N" in ''|*[!0-9]*|0) thoi "R15_TIEN_TRINH phải là số nguyên dương.";; esac
cd "$HERE/code" || exit 1
"$PY" -B -c 'import numpy, pandas, scipy, statsmodels, pyarrow, openpyxl, patsy' || thoi "$PY thiếu thư viện (xem dòng lỗi ở trên). Cần: numpy pandas scipy statsmodels patsy pyarrow openpyxl."
if [ "${R15_KHOA:-}" != "$PPID" ]; then      # lần gọi của người dùng: kiểm mã băm rồi giao cho khoa.py trông
  "$PY" -B loi.py kiem_bam || thoi "gói chưa khoá hoặc đã đổi sau khi khoá. Chưa đọc tệp dữ liệu nào."
  exec "$PY" -B khoa.py "$R15_RA" "$R15_TAM" "$PHAN" bash "$HERE/chay.sh" "$PHAN"
fi

# ---- từ đây chạy bên trong khoa.py
chay() { echo "== $(date '+%d/%m %H:%M:%S') $*"; "$PY" -B "$@"; ma=$?; [ $ma -eq 0 ] || { echo "== dừng ở: $* (mã $ma)"; exit $ma; }; }
buoc() { ten="$1"; shift; if "$PY" -B buoc.py xong "$ten"; then echo "== bước $ten đã xong từ trước, dùng lại"; else t=$SECONDS; chay "$@"; chay buoc.py ghi "$ten" $((SECONDS - t)); fi; }
co() { [ "$PHAN" = het ] || [ "$PHAN" = "$1" ]; }
tu_kiem() {      # thử nhanh trên dữ liệu giả, đúng máy này, đúng bản thư viện này. Hỏng một phép là không chạy tiếp
  nhap="$(mktemp -d "${TMPDIR:-/tmp}/r15_tu_kiem.XXXXXX")"; t=$SECONDS; echo "== $(date '+%d/%m %H:%M:%S') tự kiểm code trên dữ liệu giả, vài phút"
  "$PY" -B thu_du_lieu.py "$nhap/a" --nhanh > "$nhap/a.log" 2>&1 && "$PY" -B thu_uoc_luong.py "$nhap/b" --chi=hoi_quy,trao,D,ro_ri,ct,gan,quy_tac,gom_hc > "$nhap/b.log" 2>&1 || { tail -5 "$nhap/a.log"; grep -h "KHÔNG ĐẠT" "$nhap"/*.log; tail -5 "$nhap/b.log" 2>/dev/null; echo "DỪNG: code không qua phép tự kiểm trên máy này. Nhật ký: $nhap"; exit 1; }
  tail -1 "$nhap/a.log"; tail -1 "$nhap/b.log"; cp "$nhap/a/thu_du_lieu.csv" "$R15_RA/tu_kiem_du_lieu.csv" && cp "$nhap/b/thu_uoc_luong.csv" "$R15_RA/tu_kiem_uoc_luong.csv" || exit 1
  chay buoc.py ghi tu_kiem $((SECONDS - t)); rm -rf "$nhap"; }

chay loi.py khoa_dau_vao
chay 0_kiem_tep.py "$PHAN"
if [ "${R15_BO_TU_KIEM:-}" != 1 ]; then if "$PY" -B buoc.py xong tu_kiem; then echo "== tự kiểm đã đạt từ trước, dùng lại"; else tu_kiem; fi; fi
# ---- chọn cách kiểm trên dữ liệu giả, TRƯỚC khi mở số liệu ngân hàng
buoc 7a 7a_hieu_chuan.py tat_ca "$N"
# ---- bảng trung gian
if co vw; then chay 1_ngan_hang.py vw; chay 2_nhiet.py prism; fi
if co jio; then chay 1_ngan_hang.py jio; chay 2_nhiet.py noaa; chay 3_trong_so.py; fi
if [ "${R15_GIA:-}" = 1 ]; then chay gia_bang.py dich --bai "$("$PY" -B buoc.py bai)"; fi
# ---- dựng lại, tráo năm, so hai cách làm
if co vw; then buoc 4 4_dung_VW.py; buoc 6_vw 6_trao_nam.py vw; fi
if co jio; then buoc 5 5_dung_JIO.py; buoc 6_jio 6_trao_nam.py jio; fi
if [ "$PHAN" = het ]; then buoc 7 7_duong_di.py; fi
# ---- phép tráo của bước 6 báo nhầm bao nhiêu, đo trên dữ liệu giả
if "$PY" -B buoc.py xong mo_phong; then echo "== bước mo_phong đã xong từ trước, dùng lại"; else
  t=$SECONDS; MP="${TMPDIR:-/tmp}/r15_mo_phong_$("$PY" -B buoc.py ma)_${R15_MP_BO:-200}"; echo "== $(date '+%d/%m %H:%M:%S') mô phỏng bước 6, thư mục nháp $MP"; rm -f "$R15_RA/mo_phong_buoc6.csv"
  "$PY" -B thu_uoc_luong.py "$MP" --chi=mo_phong --bo="${R15_MP_BO:-200}" --tien_trinh="$N" --sao="$R15_RA/mo_phong_buoc6.csv"      # có dòng KHÔNG ĐẠT vẫn chạy tiếp: đó là số đo, không phải lỗi; buoc.py chỉ đòi chạy trọn
  chay buoc.py ghi mo_phong $((SECONDS - t))
fi
chay buoc.py bam_vao "$PHAN"
chay 8_bao_cao.py "$PHAN"
