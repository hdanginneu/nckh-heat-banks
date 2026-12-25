"""duong_dan.py — mọi đường dẫn của r18 ở một chỗ. Đổi bằng biến môi trường ghi trong cột đầu của UNG_VIEN và hàm duong_dan()."""
import os
from pathlib import Path

NHA = Path.home(); MAY = 0x40000000                               # cờ "chỉ có trên mây" của macOS: mở tệp như vậy là tải nó về
REPO, MNT = NHA / "Projects/NCKH NEU /nckh-heat-banks", NHA / "mnt/NCKH - NEU"
_O, _BAN = NHA / "Library/CloudStorage/OneDrive-NationalEconomicsUniversity/NCKH - NEU", NHA / "Desktop/RQ3_RAW_BO_SUNG_20261222"
_TAB, _C = "_claude_eda/out/tab", "phase3_heatdays_cache_1981_2025"
UNG_VIEN = {"R18_NHIET": [MNT / _TAB / "heat_county_year.parquet", REPO / _TAB / "heat_county_year.parquet"],
            "R18_MUA": [REPO / "_claude_pap/ppt_county_year.parquet", MNT / "_claude_pap/ppt_county_year.parquet"],
            "R18_TMAX_NGAY": [_BAN / f"09_Tmax_hat_ngay/{_C}", _O / f".{_C}"],
            "R18_TIGER": [_BAN / "08_TIGER_2024/tl_2024_us_county.zip"],
            "R18_PANEL_V3": [MNT / "_claude_pap/rq3_v3/out/panel_v3.parquet", REPO / "_claude_pap/rq3_v3/out/panel_v3.parquet"],
            "R18_PANEL_E41": [REPO / "_claude_pap/rq3_e41/out/panel_e41.parquet", MNT / "_claude_pap/rq3_e41/out/panel_e41.parquet"]}


def tren_may(p): return bool(getattr(os.stat(p), "st_flags", 0) & MAY)


def _chon(ten):
    if os.environ.get(ten): return Path(os.environ[ten]).expanduser()
    return next((p for p in UNG_VIEN[ten] if p.exists()), UNG_VIEN[ten][0])


def duong_dan():
    e = lambda k, m: Path(os.environ.get(k) or m).expanduser()
    return dict(THO=e("R18_THO", NHA / "Downloads/r15_dung_lai_sat/tho"), TAM=e("R18_TAM", NHA / "Downloads/r18_tam"), RA=e("R18_RA", NHA / "Downloads/r18_ket_qua"),
                GIA=os.environ.get("R18_GIA") == "1", **{k[4:]: _chon(k) for k in UNG_VIEN})


if __name__ == "__main__":
    for k, v in duong_dan().items(): print(f"{k:10s} {v}")
