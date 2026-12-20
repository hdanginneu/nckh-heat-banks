"""rma2.py — R2 (LÀM SAU, 17/12/2026): phân tán giữa các hạt của các thay đổi bảo hiểm quanh ARPA 2000, Farm Bill 2008 và 2014.
Đầu vào (chỉ đọc):
  ~/Projects/NCKH NEU /nckh_data/external/rma/sobcov_2001–2022.zip   (thư mục gốc, đã bị dời lúc 21:57; không sửa code đóng băng)
  rq3_v5_reframe/rma_download/sobcov_1995–2000.zip, sobtpu_2006–2017.zip  (tải 17/12 từ www.rma.usda.gov/sites/default/files/information-tools/)
Thước đo cấp hạt (theo diện tích; chỉ gói cá nhân, bỏ gói vùng GRP/GRIP/AYP/ARP/STAX/SCO/ECO và phần đính kèm; chỉ dòng 'Acres'):
  sh75  = diện tích có mức bao phủ ≥ 75% / tổng diện tích (sobcov)
  shCAT = diện tích CAT / tổng diện tích (sobcov)
  shEU  = diện tích enterprise unit (EU, EP và các mã enterprise khác) / tổng diện tích mua thêm (buy-up) (sobtpu)
Ghi out/R2_*.csv."""
import os, stat, zipfile, re
from pathlib import Path
import numpy as np, pandas as pd

HERE = Path(__file__).resolve().parent; OUT = HERE / "out"
RAW = Path.home() / "Projects/NCKH NEU /nckh_data/external/rma"; DL = HERE / "rma_download"
SOB = ["year", "st", "stab", "cty", "ctyname", "cmd", "cmdname", "plan", "planab", "covcat", "delivery", "covlevel", "pol_sold", "pol_prem", "pol_ind",
       "units_prem", "units_ind", "qtype", "netq", "endacres", "liab", "prem", "subsidy", "stsub", "addsub", "efa", "indem", "lr"]
TPU = ["year", "st", "stname", "stab", "cty", "ctyname", "cmd", "cmdname", "plan", "planab", "covcat", "covlevel", "delivery", "type", "typename",
       "practice", "practicename", "unit", "unitname", "netq", "qtype", "liab", "prem", "subsidy", "indem", "lr", "endq"]
AREA = {"GRP", "GRIP", "AYP", "ARP", "ARPHPE", "STAX", "GRIP-HRO"}


def rd(path, cols):
    assert not (os.stat(path).st_flags & stat.SF_DATALESS)
    z = zipfile.ZipFile(path); df = pd.read_csv(z.open(z.namelist()[0]), sep="|", header=None, dtype=str, encoding="latin1")
    assert df.shape[1] == len(cols), (path, df.shape); df.columns = cols
    for c in df.columns: df[c] = df[c].str.strip()
    df["netq"] = pd.to_numeric(df.netq, errors="coerce").fillna(0); df["covlevel"] = pd.to_numeric(df.covlevel, errors="coerce")
    df["fips"] = df.st.str.zfill(2) + df.cty.str.zfill(3)
    return df[(df.cty != "999") & (df.qtype == "Acres")]


def individual(df):
    pa = df.planab.fillna("")
    return df[~pa.isin(AREA) & ~pa.str.startswith(("SCO", "ECO", "STAX", "HIP", "PACE", "MCO", "FIP", "GRP", "GRIP"))]


rows_cov, rows_eu, inv = [], [], []
for y in range(1995, 2023):
    p = (DL if y <= 2000 else RAW) / f"sobcov_{y}.zip"; s = individual(rd(p, SOB))
    g = s.groupby("fips")
    t = pd.DataFrame(dict(acres=g.netq.sum(), a75=s[s.covlevel >= .75].groupby("fips").netq.sum(), aCAT=s[s.covcat == "C"].groupby("fips").netq.sum(),
                          aCS=s[s.cmd.isin(["0041", "0081"])].groupby("fips").netq.sum())).fillna(0)
    t["year"] = y; rows_cov.append(t.reset_index())
    inv.append(dict(tep=p.name, nam=y, nguon="tải 17/12" if y <= 2000 else "thư mục gốc", so_dong_acre_ca_nhan=len(s), so_hat=s.fips.nunique(),
                    so_cay=s.cmd.nunique(), dien_tich_trieu_acre=s.netq.sum() / 1e6))
for y in range(2006, 2018):
    p = DL / f"sobtpu_{y}.zip"; s = rd(p, TPU)
    if s.planab.isna().all() or (s.planab == "").all():                     # 2006–2010 không có tên gói: lọc theo mã gói vùng
        s = s[~s.plan.isin(["04", "05", "06", "07", "08", "09", "31", "32", "33", "34", "35", "36", "37", "38"])]
    else:
        s = individual(s)
    b = s[s.covcat == "A"]
    eu = b.unit.str.startswith("E") | b.unitname.str.contains("Enterprise", case=False, na=False)
    g = b.groupby("fips")
    t = pd.DataFrame(dict(acres_bu=g.netq.sum(), aEU=b[eu].groupby("fips").netq.sum(), aCS=b[b.cmd.isin(["0041", "0081"])].groupby("fips").netq.sum())).fillna(0)
    t["year"] = y; rows_eu.append(t.reset_index())
    inv.append(dict(tep=p.name, nam=y, nguon="tải 17/12", so_dong_acre_ca_nhan=len(s), so_hat=s.fips.nunique(), so_cay=s.cmd.nunique(),
                    dien_tich_trieu_acre=s.netq.sum() / 1e6, ma_don_vi=", ".join(f"{k}:{v}" for k, v in s.groupby("unit").netq.sum().div(1e6).round(1).items())))
    print(y, flush=True)
INV = pd.DataFrame(inv); INV.to_csv(OUT / "R2_inventory.csv", index=False)
C = pd.concat(rows_cov, ignore_index=True); E = pd.concat(rows_eu, ignore_index=True)
C["sh75"] = C.a75 / C.acres.where(C.acres > 0); C["shCAT"] = C.aCAT / C.acres.where(C.acres > 0); C["shCS"] = C.aCS / C.acres.where(C.acres > 0)
E["shEU"] = E.aEU / E.acres_bu.where(E.acres_bu > 0)
nat = C.groupby("year")[["acres", "a75", "aCAT"]].sum().assign(sh75=lambda d: d.a75 / d.acres, shCAT=lambda d: d.aCAT / d.acres)
nat = nat.join(E.groupby("year")[["acres_bu", "aEU"]].sum().assign(shEU=lambda d: d.aEU / d.acres_bu), how="left")
nat.to_csv(OUT / "R2_national.csv")


def window(D, var, wa, wb, wt, lab, min_acres=5000):
    """Δ cấp hạt = TB(var, cửa sổ sau) − TB(var, cửa sổ trước), chỉ hạt có ≥ min_acres diện tích TB ở cả hai cửa sổ."""
    A = D[D.year.between(*wa)].groupby("fips").agg(v=(var, "mean"), w=(wt, "mean")); Bm = D[D.year.between(*wb)].groupby("fips").agg(v=(var, "mean"), w=(wt, "mean"))
    j = A.join(Bm, lsuffix="0", rsuffix="1", how="inner"); j = j[(j.w0 >= min_acres) & (j.w1 >= min_acres)].dropna()
    d = j.v1 - j.v0
    cs = C[C.year.between(*wa)].groupby("fips").shCS.mean().reindex(j.index)
    return dict(cua_so=lab, bien=var, so_hat=len(d), TB_truoc=j.v0.mean(), TB_sau=j.v1.mean(), delta_TB=d.mean(), delta_SD=d.std(),
                p10=d.quantile(.1), p25=d.quantile(.25), p50=d.median(), p75=d.quantile(.75), p90=d.quantile(.9),
                ty_le_hat_delta_gt10pp=(d > .10).mean(), corr_voi_muc_truoc=np.corrcoef(d, j.v0)[0, 1], corr_voi_ngo_dau_tuong=d.corr(cs))


W = [window(C, "sh75", (1995, 1998), (2002, 2005), "acres", "ARPA 2000: 2002–05 so với 1995–98"),
     window(C, "shCAT", (1995, 1998), (2002, 2005), "acres", "ARPA 2000: 2002–05 so với 1995–98"),
     window(C, "sh75", (2006, 2008), (2010, 2012), "acres", "FB2008: 2010–12 so với 2006–08"),
     window(C, "sh75", (2011, 2013), (2015, 2017), "acres", "FB2014: 2015–17 so với 2011–13"),
     window(C, "sh75", (2017, 2019), (2020, 2022), "acres", "đối chứng: 2020–22 so với 2017–19"),
     window(E, "shEU", (2008, 2008), (2010, 2010), "acres_bu", "FB2008: EU 2010 so với 2008"),
     window(E, "shEU", (2006, 2007), (2008, 2008), "acres_bu", "đối chứng: EU 2008 so với 2006–07"),
     window(E, "shEU", (2013, 2014), (2015, 2016), "acres_bu", "FB2014: EU 2015–16 so với 2013–14"),
     window(E, "shEU", (2011, 2012), (2013, 2014), "acres_bu", "đối chứng: EU 2013–14 so với 2011–12")]
Wd = pd.DataFrame(W); Wd.to_csv(OUT / "R2_windows.csv", index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
print(INV.to_string()); print(nat.round(4).to_string()); print(Wd.round(4).to_string())
