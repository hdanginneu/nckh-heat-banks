"""Kiểm CẤU TRÚC năm tệp quý 4 của Fed Chicago. Không in mức dư nợ nào.
Dùng: python3 kiem_chicago.py <thư mục chứa các tệp call7612*.zip ...> [thư mục ra, mặc định ./KET_QUA]"""
import sys, zipfile, tempfile
from pathlib import Path
import pandas as pd
XEM = {"RSSD9001": "mã ngân hàng", "RSSD9210": "mã hạt", "RSSD9950": "mã bang", "RCFD1590": "vay sản xuất nông nghiệp", "RCON1590": "như trên, trong nước", "RCON1420": "vay có đất nông nghiệp bảo đảm", "RCFD1420": "như trên, gộp", "RCFD1400": "tổng dư nợ", "RCFD2122": "tổng dư nợ, trừ lãi chưa hưởng", "RCFD2170": "tổng tài sản", "RIAD4635": "nợ xoá", "RIAD4605": "nợ thu hồi"}
def bang(d, ten):
    d.columns = [str(c).upper() for c in d.columns]; R = []
    for c, y in XEM.items():
        co = c in d; x = pd.to_numeric(d[c], errors="coerce") if co else None
        R.append(dict(tep=ten, so_dong=len(d), ma=c, nghia=y, co_cot=co, trong_pt=round(100 * x.isna().mean(), 2) if co else None, bang_0_pt=round(100 * x.eq(0).mean(), 2) if co else None))
    return R
def main(vao, ra="KET_QUA"):
    R = []
    for z in sorted(Path(vao).glob("*.zip")):
        with zipfile.ZipFile(z) as f, tempfile.TemporaryDirectory() as t:
            for n in f.namelist():
                if n.endswith("/"): continue
                p = Path(t) / Path(n).name; p.write_bytes(f.read(n)); print(z.name, "->", n); R += bang(pd.read_sas(p, format="xport"), z.name)
    if not R: sys.exit("DỪNG: không thấy tệp zip nào trong " + str(vao))
    Path(ra).mkdir(exist_ok=True); pd.DataFrame(R).to_csv(Path(ra) / "3_chicago.csv", index=False); print("== XONG")
if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    main(*sys.argv[1:3])
