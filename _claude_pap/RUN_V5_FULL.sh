#!/bin/bash
# RUN_V5_FULL.sh — CHẠY LẠI TOÀN BỘ RQ3 v5 TỪ ĐẦU ĐẾN CUỐI, vào một thư mục MỚI, không đụng kết quả cũ.
#   bash "_claude_pap/RUN_V5_FULL.sh"                 # dựng thư mục mới + chạy mọi bước + so với kết quả cũ
#   NP=6 bash RUN_V5_FULL.sh                          # số tiến trình song song (mặc định 8)
#   RUN=_fullrun_20261220_1800 bash RUN_V5_FULL.sh    # chạy tiếp một thư mục đã dựng (job đã xong được bỏ qua)
#
# Cách làm: dựng _claude_pap/<RUN>/ mô phỏng đúng cấu trúc repo:
#   <RUN>/_claude_pap/rq3_v5*/   = BẢN CHÉP code (.py .sh .md .sha256), KHÔNG chép out/  → mọi kết quả được tính lại từ đầu
#   <RUN>/_claude_pap/<khác>     = symlink tới thư mục gốc (rq3_v3, rq3_e41, rq3_p2, out/county_panel …) — chỉ đọc
#   <RUN>/<mục gốc repo>         = symlink (.venv, docs …)
# Rồi chạy <RUN>/_claude_pap/RUN_V5_ALL.sh (bước: pre audit repro posthoc reframe reframe2 reframe3 l m07), cuối cùng
# chạy compare_runs.py: so MỌI tệp kết quả mới với bản cũ cùng tên → <RUN>/SO_SANH_VOI_BAN_CU.md.
# Không xoá, không sửa tệp nào ngoài <RUN>/. Không commit.
set -u
PY=${PY:-/Library/Frameworks/Python.framework/Versions/3.13/bin/python3}; export PY
unset VIRTUAL_ENV PYTHONHOME; export PATH="$(dirname "$PY"):$PATH"; hash -r
SRC="$(cd "$(dirname "$0")" && pwd)"            # .../nckh-heat-banks/_claude_pap
REPO="$(dirname "$SRC")"
echo "=== Kiểm tra code + dữ liệu đúng bản đã chốt (MANIFEST_V5.sha256) ==="
VF="$SRC/verify_$(date +%Y%m%d_%H%M%S).txt"; "$PY" "$SRC/verify_v5.py" > "$VF" 2>&1; V=$?
grep -v "^OK " "$VF" | tail -12
[ $V -eq 0 ] || { echo "DỪNG: có tệp không khớp bản đã chốt — không chạy."; exit 1; }
RUN=${RUN:-_fullrun_$(date +%Y%m%d_%H%M)}
R="$SRC/$RUN"
echo "Thư mục chạy: $R"

if [ ! -d "$R/_claude_pap" ]; then
  mkdir -p "$R/_claude_pap"
  # 1) symlink các mục gốc của repo (trừ _claude_pap)
  for x in "$REPO"/* "$REPO"/.venv; do
    b=$(basename "$x"); [ "$b" = "_claude_pap" ] && continue; [ -e "$x" ] && ln -s "$x" "$R/$b"
  done
  # 2) symlink mọi mục của _claude_pap, trừ code v5, các thư mục chạy và log
  for x in "$SRC"/* "$SRC"/.[!.]*; do
    b=$(basename "$x")
    case "$b" in rq3_v5|rq3_v5_*|_fullrun_*|RUN_V5_*|compare_runs.py|.|..) continue;; esac
    [ -e "$x" ] && ln -s "$x" "$R/_claude_pap/$b"
  done
  # 3) chép code v5 (không out/, không __pycache__, không log cũ)
  for d in rq3_v5/repro_v4 rq3_v5/audit rq3_v5_posthoc rq3_v5_reframe rq3_v5_reframe2 rq3_v5_reframe3 rq3_v5_round4; do
    mkdir -p "$R/_claude_pap/$d"
    find "$SRC/$d" -maxdepth 1 -type f \( -name "*.py" -o -name "*.sh" -o -name "*.md" -o -name "*.sha256" \) -exec cp -p {} "$R/_claude_pap/$d/" \;
  done
  # dữ liệu RMA đã tải (đầu vào) — symlink, chỉ đọc
  ln -s "$SRC/rq3_v5_reframe/rma_download" "$R/_claude_pap/rq3_v5_reframe/rma_download"
  ln -s "$SRC/rq3_v5_reframe2/rma_download" "$R/_claude_pap/rq3_v5_reframe2/rma_download"
  # cách đọc viết tay của bước 1–7 (report.py chỉ chép vào REPORT, không tính gì)
  mkdir -p "$R/_claude_pap/rq3_v5_posthoc/out" && cp -p "$SRC/rq3_v5_posthoc/out/readings.json" "$R/_claude_pap/rq3_v5_posthoc/out/"
  cp -p "$SRC/RUN_V5_ALL.sh" "$SRC/compare_runs.py" "$R/_claude_pap/"
  # bằng chứng code chép đúng
  ( cd "$R/_claude_pap" && find rq3_v5* -type f \( -name "*.py" -o -name "*.sh" -o -name "*.sha256" -o -name "*PLAN*.md" -o -name "J07_plan.md" \) | sort | xargs shasum -a 256 ) > "$R/CODE_SHA256.txt"
  echo "Đã dựng xong $R ($(wc -l < "$R/CODE_SHA256.txt") tệp code)."
fi

# script chạy luôn lấy bản mới nhất (kể cả khi chạy tiếp một thư mục đã dựng); code phân tích thì giữ nguyên bản đã chép
cp -p "$SRC/RUN_V5_ALL.sh" "$SRC/compare_runs.py" "$R/_claude_pap/"
[ "${SETUP_ONLY:-0}" = "1" ] && { echo "SETUP_ONLY=1: chỉ dựng thư mục, không chạy."; exit 0; }
cd "$R/_claude_pap" || exit 1
STEPS=${STEPS:-"pre audit repro posthoc reframe reframe2 reframe3 l m07"} NP=${NP:-8} bash RUN_V5_ALL.sh; RC=$?
[ $RC -eq 0 ] || echo "CHÚ Ý: RUN_V5_ALL báo lỗi (mã $RC) — xem nhật ký; vẫn so sánh phần đã chạy được."
grep -q "DỪNG ở bước kiểm tra" "$R"/_claude_pap/RUN_V5_ALL_*.log 2>/dev/null && [ $RC -ne 0 ] && { echo "DỪNG: bước kiểm tra môi trường thất bại — sửa theo thông báo ở trên rồi chạy lại: RUN=$RUN bash RUN_V5_FULL.sh"; exit 1; }
echo "=== So sánh với kết quả cũ ==="
"$PY" compare_runs.py "$SRC" "$R/_claude_pap" > "$R/SO_SANH_VOI_BAN_CU.md" 2> "$R/compare_stderr.txt"; tail -25 "$R/SO_SANH_VOI_BAN_CU.md"
echo "XONG. Gửi lại: $R/_claude_pap/RUN_V5_ALL_*.log, $R/SO_SANH_VOI_BAN_CU.md và các thư mục $R/_claude_pap/rq3_v5*/out (hoặc nén cả $RUN)."
