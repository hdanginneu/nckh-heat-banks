#!/usr/bin/env bash
# Trưởng nhóm chạy trên số thật. Chỉ đặt đường dẫn dữ liệu của máy này rồi gọi chay.sh.
# Dùng: bash chay_that.sh            (chạy đủ)
#       bash chay_that.sh nang-suat  (chỉ phần năng suất)
set -euo pipefail
cd "$(dirname "$0")"
export RQ3_MNT="${RQ3_MNT:-$HOME/Library/CloudStorage/OneDrive-NationalEconomicsUniversity}"
exec bash chay.sh da-duyet "$@"
