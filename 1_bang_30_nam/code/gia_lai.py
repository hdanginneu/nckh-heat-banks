"""gia_lai.py — bộ LAI để thử code với MÃ thật: giữ mã ngân hàng, mã hạt, năm, lớp, cờ và chỗ trống của tệp thật; mọi số tiền, nhiệt, mưa đều BỊA. Vì vậy không số nào của lần chạy này nói gì về ngân hàng thật hay thời tiết thật.
Để làm gì: tệp giả của gia_tho.py chỉ có mã hạt "đẹp"; bộ này cho biết code có vấp ở mã lạ, ô trống lạ của tệp thật không, mà không phải tính gì trên số thật.

  python3 -B gia_lai.py THƯ_MỤC_CHƯA_CÓ && source THƯ_MỤC/moi_truong.sh && bash ../chay.sh"""
import glob, json, shutil, sys
from pathlib import Path
import numpy as np, pandas as pd
from duong_dan import duong_dan, tren_may
import gia_tho as g

COT = ["CERT", "RSSDID", "STALP", "CNTYNUM", "BKCLASS", "CB", "REPDTE"]; TIEN = ["ASSET", "LNLSGR", "LNAG", "LNREAG", "NCLNLS", "NTLNLS", "CHBAL", "SC", "EQ", "P9AG", "NAAG", "P9AGSM", "NAAGSM"]


def main():
    D = duong_dan(); T, L = D["THO"], Path(sys.argv[1]).resolve(); r = np.random.default_rng(3); goc = {}
    if L.exists(): sys.exit(f"DỪNG: {L} đã có. Chọn thư mục khác.")
    if (T.parent / "LA_DU_LIEU_GIA.txt").exists(): sys.exit("DỪNG: R18_THO đang trỏ tới dữ liệu giả; bộ lai cần mã của tệp thật.")
    for t in ("tho/fdic/tai_chinh", "tho/sod/api", "tho/nass", "nhom"): (L / t).mkdir(parents=True)
    for y in range(1990, 2026):
        for p in sorted(glob.glob(str(T / f"fdic/tai_chinh/fin_{y}1231_*.csv"))):
            x = pd.read_csv(p, usecols=COT + TIEN, dtype=str, keep_default_na=False); n = len(x); h = np.array([goc.setdefault(c, (np.exp(r.normal(11, 1)), r.gamma(1.1, .12))) for c in x.CERT]); ts = h[:, 0] * np.exp(.04 * (y - 1990) + r.normal(0, .1, n)); s = np.clip(h[:, 1], 0, .9); s[s < .03] = 0; tl = np.round(.6 * ts); tl[pd.to_numeric(x.LNLSGR).to_numpy() == 0] = 0
            v = dict(ASSET=np.round(ts) + 1, LNLSGR=tl, LNAG=np.floor(.45 * s * tl), LNREAG=np.floor(.5 * s * tl), NCLNLS=np.round(.01 * tl * r.random(n)), NTLNLS=np.round(tl * r.normal(.002, .003, n)), CHBAL=np.round(.08 * ts), SC=np.round(.3 * ts), EQ=np.round(.1 * ts), P9AG=1, NAAG=2, P9AGSM=3, NAAGSM=1)
            for m in TIEN: x[m] = np.where((x[m] != "").to_numpy(), np.broadcast_to(np.asarray(v[m]).astype("int64"), n).astype(str), "")              # chỗ trống giữ đúng như tệp thật
            x.to_csv(L / "tho/fdic/tai_chinh" / Path(p).name, index=False)
        shutil.copy(T / f"fdic/tai_chinh/tong_{y}1231.json", L / "tho/fdic/tai_chinh")
    for y in range(1994, 2024):
        for p in sorted(glob.glob(str(T / f"sod/api/sod_{y}_*.csv"))):
            x = pd.read_csv(p, dtype=str, keep_default_na=False); k = pd.to_numeric(x.DEPSUMBR.str.replace(",", ""), errors="coerce").fillna(0) > 0; x["DEPSUMBR"] = np.where(k, (1 + np.round(np.exp(r.normal(10, 1, len(x))))).astype("int64").astype(str), "0"); x.to_csv(L / "tho/sod/api" / Path(p).name, index=False)
        shutil.copy(T / f"sod/tong_{y}.json", L / "tho/sod")
    shutil.copy(T / "fdic/tu_dien_risview_properties.yaml", L / "tho/fdic"); u = sorted((T / "nass").glob("qs.crops_*.txt.gz"))[-1]; (L / "tho/nass" / u.name).symlink_to(u)
    p = D["TMAX_NGAY"] / "weight_counties.csv"; assert not tren_may(p); H = pd.DataFrame(dict(fips=sorted(pd.read_csv(p, dtype=str).iloc[:, 0].str.strip().str.zfill(5)))); H["vi"], H["kinh"] = r.uniform(27, 48, len(H)), r.uniform(-120, -70, len(H)); g.thoi_tiet(r, H, L); (L / "LA_DU_LIEU_GIA.txt").write_text("DỮ LIỆU GIẢ: mã thật, mọi số tiền và thời tiết đều bịa (gia_lai.py).\n", encoding="utf-8")
    e = dict(R18_GIA="1", R18_THO=L / "tho", R18_TAM=L / "tam", R18_RA=L / "ra", R18_NHIET=L / "nhom/heat_county_year.parquet", R18_MUA=L / "nhom/ppt_county_year.parquet", R18_TMAX_NGAY=L / "nhom/tmax", R18_TIGER=D["TIGER"], R18_PANEL_V3=L / "khong_co", R18_PANEL_E41=L / "khong_co"); (L / "moi_truong.sh").write_text("".join(f'export {k}="{v}"\n' for k, v in e.items()), encoding="utf-8"); print(f"bộ lai ở {L}")


if __name__ == "__main__": main()
