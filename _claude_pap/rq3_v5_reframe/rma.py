"""rma.py — mục 2 (LÀM SAU, 17/12/2026): dữ liệu bảo hiểm cây trồng RMA cấp hạt có sẵn cục bộ; đếm và mô tả quanh Farm Bill 2008, 2014.
Chỉ đọc zip gốc ở ~/Projects/NCKH NEU /nckh_data/external/rma (thư mục đã dời lúc 21:57; KHÔNG sửa _pap_common.py đóng băng).
Bố cục 28 cột lấy theo scripts/10_process_rma.py (đọc, không sửa). Ghi: out/rma_*.csv, out/rma_sob_county_year.parquet."""
import os, stat, zipfile
from pathlib import Path
import numpy as np, pandas as pd

HERE = Path(__file__).resolve().parent; OUT = HERE / "out"
RMA = Path.home() / "Projects/NCKH NEU /nckh_data/external/rma"
COUNTY = HERE.parent / "out/county_panel.parquet"
SOB = ["year", "st", "stab", "cty", "ctyname", "cmd", "cmdname", "plan", "planab", "covcat", "delivery", "covlevel", "pol_sold", "pol_prem", "pol_ind",
       "units_prem", "units_ind", "qtype", "netq", "endacres", "liab", "prem", "subsidy", "stsub", "addsub", "efa", "indem", "lr"]
ENDORSE = lambda p: p.str.startswith(("SCO", "ECO", "STAX", "HIP", "PACE", "MCO", "FIP"))      # phần phụ/đính kèm: không cộng diện tích
REV = {"CRC", "RA", "IP", "GRIP", "RP", "RPHPE", "ARP", "ARPHPE", "STAX", "SCO-RP", "SCO-RPHPE", "ECO-RP", "ECO-RPHPE", "MCO-RP", "PACE-RP"}
AREA = lambda p: p.isin(["GRP", "GRIP", "AYP", "ARP", "ARPHPE", "STAX"]) | p.str.startswith(("SCO", "ECO", "MCO"))
YEARS = range(2001, 2023)


def read(y):
    p = RMA / f"sobcov_{y}.zip"; assert not (os.stat(p).st_flags & stat.SF_DATALESS)
    z = zipfile.ZipFile(p); df = pd.read_csv(z.open(z.namelist()[0]), sep="|", header=None, names=SOB, dtype=str, encoding="latin1")
    for c in df.columns: df[c] = df[c].str.strip()
    for c in ("liab", "prem", "subsidy", "indem", "netq", "covlevel", "pol_prem", "units_prem"): df[c] = pd.to_numeric(df[c], errors="coerce")
    df["fips"] = df.st.str.zfill(2) + df.cty.str.zfill(3)
    df["is_end"] = ENDORSE(df.planab); df["is_rev"] = df.planab.isin(REV); df["is_area"] = AREA(df.planab)
    df["acres_base"] = np.where((df.qtype == "Acres") & ~df.is_end, df.netq, 0.0)
    return df


nat, cty = [], []
for y in YEARS:
    s = read(y); s99 = s[s.cty != "999"]; L = s.liab.sum()
    nat.append(dict(nam=y, so_dong=len(s), so_hat=s99.fips.nunique(), so_cay=s.cmd.nunique(), so_goi=s.planab.nunique(),
                    goi_moi=", ".join(sorted(p for p in s.planab.unique() if p.startswith(("SCO", "ECO", "STAX")))) or "",
                    liability_tyUSD=L / 1e9, phi_tyUSD=s.prem.sum() / 1e9, tro_cap_tyUSD=s.subsidy.sum() / 1e9, boi_thuong_tyUSD=s.indem.sum() / 1e9,
                    ty_le_tro_cap=s.subsidy.sum() / s.prem.sum(), ty_le_ton_that=s.indem.sum() / s.prem.sum(),
                    muc_bao_phu_TB_theo_liab=(s.covlevel * s.liab).sum() / L, ty_le_liab_bao_phu_ge75=s.loc[s.covlevel >= .75, "liab"].sum() / L,
                    ty_le_liab_ge80=s.loc[s.covlevel >= .80, "liab"].sum() / L, ty_le_liab_CAT=s.loc[s.covcat == "C", "liab"].sum() / L,
                    ty_le_liab_doanh_thu=s.loc[s.is_rev, "liab"].sum() / L, ty_le_liab_vung=s.loc[s.is_area, "liab"].sum() / L,
                    dien_tich_trieu_acre=s.acres_base.sum() / 1e6, tro_cap_USD_moi_acre=s.loc[~s.is_end, "subsidy"].sum() / s.acres_base.sum(),
                    ty_le_liab_hat_999=s.loc[s.cty == "999", "liab"].sum() / L))
    g = s99.groupby("fips")
    c = pd.DataFrame(dict(liab=g.liab.sum(), prem=g.prem.sum(), subsidy=g.subsidy.sum(), indem=g.indem.sum(), acres=g.acres_base.sum(),
                          cov_w=g.apply(lambda d: (d.covlevel * d.liab).sum(), include_groups=False),
                          liab_ge75=s99[s99.covlevel >= .75].groupby("fips").liab.sum(),
                          liab_rev=s99[s99.is_rev].groupby("fips").liab.sum(),
                          liab_cornsoy=s99[s99.cmd.isin(["0041", "0081"])].groupby("fips").liab.sum())).fillna({"liab_ge75": 0, "liab_rev": 0, "liab_cornsoy": 0})
    c["year"] = y; cty.append(c.reset_index()); print(y, len(s), flush=True)

N = pd.DataFrame(nat); N.to_csv(OUT / "rma_national_by_year.csv", index=False)
C = pd.concat(cty, ignore_index=True)
C["sub_rate"] = C.subsidy / C.prem.where(C.prem > 0); C["cov_level"] = C.cov_w / C.liab.where(C.liab > 0)
C["sh_ge75"] = C.liab_ge75 / C.liab.where(C.liab > 0); C["sh_rev"] = C.liab_rev / C.liab.where(C.liab > 0)
cp = pd.read_parquet(COUNTY, columns=["fips", "year", "crop_kusd", "base_crop_kusd"]); cp["fips"] = cp.fips.astype(str)
C = C.merge(cp, on=["fips", "year"], how="left")
base = cp.groupby("fips").base_crop_kusd.first()
C["base_crop_kusd"] = C.fips.map(base)
C["liab_over_base_rev"] = C.liab / (C.base_crop_kusd.where(C.base_crop_kusd > 0) * 1000)      # liability / doanh thu trồng trọt gốc 2001–05 (BEA)
C["liab_over_rev"] = C.liab / (C.crop_kusd.where(C.crop_kusd > 0) * 1000)
C.to_parquet(OUT / "rma_sob_county_year.parquet", index=False)

# Thay đổi cấp hạt quanh hai Farm Bill (3 năm sau − 3 năm trước) và hai cửa sổ "placebo" cùng độ dài
WIN = {"FB2008 (2010–12 − 2006–08)": ((2006, 2008), (2010, 2012)), "FB2014 (2015–17 − 2011–13)": ((2011, 2013), (2015, 2017)),
       "placebo (2004–06 − 2001–03)": ((2001, 2003), (2004, 2006)), "placebo (2020–22 − 2017–19)": ((2017, 2019), (2020, 2022))}
VARS = {"sub_rate": "tỷ lệ trợ cấp phí", "cov_level": "mức bao phủ TB (theo liab)", "sh_ge75": "tỷ lệ liab bao phủ ≥ 75%",
        "sh_rev": "tỷ lệ liab gói doanh thu", "log_liab_base": "ln(liab / doanh thu gốc)"}
C["log_liab_base"] = np.log(C.liab_over_base_rev.where(C.liab_over_base_rev > 0))
keep = C.groupby("fips").liab.median() > 1e6                                         # hạt có liability trung vị > 1 triệu USD
Ck = C[C.fips.isin(keep[keep].index)]
pre = C[C.year.between(2006, 2008)].groupby("fips")
cornsoy = (pre.liab_cornsoy.sum() / pre.liab.sum()).rename("cornsoy_0608")
rows = []
for wn, ((a0, a1), (b0, b1)) in WIN.items():
    A = Ck[Ck.year.between(a0, a1)].groupby("fips")[list(VARS)].mean(); Bm = Ck[Ck.year.between(b0, b1)].groupby("fips")[list(VARS)].mean()
    dlt = (Bm - A).dropna(how="all")
    for v, lab in VARS.items():
        x = dlt[v].dropna(); lv = A.loc[x.index, v]
        rows.append(dict(cua_so=wn, bien=lab, so_hat=len(x), TB_truoc=float(lv.mean()), delta_TB=float(x.mean()), delta_SD=float(x.std()),
                         p10=float(x.quantile(.1)), p50=float(x.median()), p90=float(x.quantile(.9)),
                         corr_voi_muc_truoc=float(np.corrcoef(x, lv)[0, 1]) if len(x) > 2 else np.nan,
                         corr_voi_ngo_dau_tuong_06_08=float(x.corr(cornsoy.reindex(x.index)))))
W = pd.DataFrame(rows); W.to_csv(OUT / "rma_farmbill_windows.csv", index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
print(N.round(3).to_string()); print(W.round(4).to_string())
print("hạt–năm:", len(C), "| hạt:", C.fips.nunique(), "| hạt giữ (liab trung vị > 1 tr USD):", int(keep.sum()),
      "| có doanh thu BEA:", int(C.crop_kusd.notna().sum()), "| năm:", C.year.min(), "–", C.year.max())
