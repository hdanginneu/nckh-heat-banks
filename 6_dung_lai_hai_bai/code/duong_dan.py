"""duong_dan.py — đường dẫn chung của r15. Mọi bước gọi duong_dan(); không viết cứng đường dẫn ở chỗ khác.
Tên biến môi trường đúng như bảng "Đường dẫn" trong GIAO_DIEN.md. Từ 24/12: R15_THO, R15_TAM, R15_RA KHÔNG có mặc định; chay.sh tự đặt. Nhờ vậy chạy tay một tệp code không thể vô tình đọc dữ liệu thật. Người B: trong loi.py chỉ cần `from duong_dan import duong_dan`."""
import os, sys
from pathlib import Path

NHA = Path.home()
MAY = 0x40000000                                                 # cờ "chỉ có trên mây" của macOS: mở tệp như vậy là tải nó về
_NHOM = "_claude_eda/out/tab/heat_county_year.parquet"
_O = NHA / "Library/CloudStorage/OneDrive-NationalEconomicsUniversity/NCKH - NEU"
UNG_VIEN = {
    "R15_NHIET_NHOM": [NHA / "mnt/NCKH - NEU" / _NHOM, NHA / "Projects/NCKH NEU /nckh-heat-banks" / _NHOM],
    "R15_TMAX_NGAY": [NHA / "Desktop/RQ3_RAW_BO_SUNG_20261222/09_Tmax_hat_ngay/phase3_heatdays_cache_1981_2025", _O / ".phase3_heatdays_cache_1981_2025"],
    "R15_SOD_DU_PHONG": [NHA / "Desktop/RQ3_RAW_BO_SUNG_20261222/05_FDIC/sod_1994_2005", _O / "data_external/ext_pre2005/sod"],
}


def tren_may(p):
    """True nếu tệp chỉ có trên mây (chưa tải về máy)."""
    return bool(getattr(os.stat(p), "st_flags", 0) & MAY)


def _chon(ten):
    if os.environ.get(ten): return Path(os.environ[ten]).expanduser()
    if os.environ.get("R15_GIA") == "1": return Path(os.environ["R15_THO"]) / f"chua_dat_{ten}"          # đang chạy dữ liệu giả thì không bao giờ tự tìm tới tệp thật
    return next((p for p in UNG_VIEN[ten] if p.exists()), UNG_VIEN[ten][0])


def duong_dan():
    """dict: THO, TAM, RA (Path), NHIET_NHOM (tệp parquet), TMAX_NGAY (thư mục), SOD_DU_PHONG (thư mục parquet chi nhánh không có loại), GIA (bool)."""
    thieu = [k for k in ("R15_THO", "R15_TAM", "R15_RA") if not os.environ.get(k)]
    if thieu: sys.exit(f"DỪNG: chưa đặt {', '.join(thieu)}. Chạy bằng  bash chay.sh  thì lệnh đó tự đặt. Ở đây không có đường dẫn mặc định, để không ai chạy tay một tệp code mà vô tình đọc dữ liệu thật.")
    e = lambda k: Path(os.environ[k]).expanduser()
    return dict(THO=e("R15_THO"), TAM=e("R15_TAM"), RA=e("R15_RA"),
                NHIET_NHOM=_chon("R15_NHIET_NHOM"), TMAX_NGAY=_chon("R15_TMAX_NGAY"), SOD_DU_PHONG=_chon("R15_SOD_DU_PHONG"), GIA=os.environ.get("R15_GIA") == "1")


if __name__ == "__main__":
    for k, v in duong_dan().items(): print(f"{k:13s} {v}")
