"""J08 (LÀM SAU, 18/12/2026): RMA.
(a) Bảng ánh xạ đường dẫn cũ → mới của thư mục RMA thô (chỉ ghi bảng; KHÔNG di chuyển hay sửa tệp/code); code đóng băng nào tham chiếu.
(b) Vì sao sobtpu 2012–2017 chỉ ~2.300 hạt: đếm hạt, dòng và diện tích ở mã 999 'All Other Counties' theo năm (2006–2023).
(c) τ_c theo hạt × năm: sh75 (diện tích bao phủ ≥ 75%, sobcov 1995–2023), shCAT, shEU (diện tích enterprise unit / diện tích mua thêm, sobtpu 2006–2023);
    và τ theo hạt: τ_ARPA = TB sh75 2002–05 − TB 1995–98; τ_EU08 = shEU 2010 − shEU 2008; τ_EU14 = TB shEU 2015–16 − TB 2013–14.
(d) Định nghĩa chính xác của +0,19 (ARPA) và +0,25 (EU 2008→2010) của R2, tái tính.
Nguồn: thư mục gốc (đã dời) cho sobcov 2001–2022; rq3_v5_reframe/rma_download (sobcov 1995–2000, sobtpu 2006–2017);
rq3_v5_reframe2/rma_download (sobtpu 2018–2023, sobcov 2023; tải 18/12/2026, nhật ký SHA-256). Ghi out/J08/."""
import os, stat, zipfile, hashlib, glob, subprocess
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent; OUTD = HERE / "out/J08"; OUTD.mkdir(parents=True, exist_ok=True)
NEW = Path.home() / "Projects/NCKH NEU /nckh_data/external/rma"; OLD = Path.home() / "Projects/nckh_data/external/rma"
DL1 = HERE.parent / "rq3_v5_reframe/rma_download"; DL2 = HERE / "rma_download"
SOB = ["year", "st", "stab", "cty", "ctyname", "cmd", "cmdname", "plan", "planab", "covcat", "delivery", "covlevel", "pol_sold", "pol_prem", "pol_ind",
       "units_prem", "units_ind", "qtype", "netq", "endacres", "liab", "prem", "subsidy", "stsub", "addsub", "efa", "indem", "lr"]
TPU = ["year", "st", "stname", "stab", "cty", "ctyname", "cmd", "cmdname", "plan", "planab", "covcat", "covlevel", "delivery", "type", "typename",
       "practice", "practicename", "unit", "unitname", "netq", "qtype", "liab", "prem", "subsidy", "indem", "lr", "endq"]
AREA_CODES = {"04", "05", "06", "07", "08", "09", "31", "32", "33", "34", "35", "36", "37", "38"}
AREA_AB = ("GRP", "GRIP", "AYP", "ARP", "STAX", "SCO", "ECO", "HIP", "PACE", "MCO", "FIP")
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()

# ---------------------------------------------------------------- (a) ánh xạ
refs = subprocess.run(["grep", "-rn", "nckh_data/external/rma\\|RMA = \\|/ \"rma\"", str(HERE.parent / "scripts"), str(HERE.parent / "rq3_p3"), str(HERE.parent / "rq3_ins")],
                      capture_output=True, text=True).stdout.strip().splitlines()
rows = []
for p in sorted(NEW.rglob("*")):
    if p.is_file() and p.name != ".DS_Store":
        rel = p.relative_to(NEW); o = OLD / rel; st = os.stat(p)
        rows.append(dict(duong_dan_cu=str(o).replace(str(Path.home()), "~"), duong_dan_moi=str(p).replace(str(Path.home()), "~"), con_o_duong_cu=o.exists(),
                         dataless=bool(st.st_flags & stat.SF_DATALESS), bytes=st.st_size, sha256=sha(p)))
M = pd.DataFrame(rows); M.to_csv(OUTD / "J08_anh_xa_rma.csv", index=False)
open(OUTD / "J08_code_tham_chieu.txt", "w").write("\n".join(refs) + "\n")
print(len(M), "tệp; còn ở đường cũ:", int(M.con_o_duong_cu.sum())); print("\n".join(refs))


def rd(p, cols):
    assert not (os.stat(p).st_flags & stat.SF_DATALESS)
    z = zipfile.ZipFile(p); assert len(z.namelist()) == 1, z.namelist()
    df = pd.read_csv(z.open(z.namelist()[0]), sep="|", header=None, dtype=str, encoding="latin1"); assert df.shape[1] == len(cols), (p, df.shape); df.columns = cols
    for c in df.columns: df[c] = df[c].str.strip()
    df["netq"] = pd.to_numeric(df.netq, errors="coerce").fillna(0); df["covlevel"] = pd.to_numeric(df.covlevel, errors="coerce")
    df["fips"] = df.st.str.zfill(2) + df.cty.str.zfill(3)
    return df[df.qtype == "Acres"]


def indiv(df):
    pa = df.planab.fillna("")
    keep = ~pa.str.startswith(AREA_AB) if (pa != "").any() else ~df.plan.isin(AREA_CODES)
    return df[keep]


def src(kind, y):
    for d in ((DL1, NEW, DL2) if kind == "sobcov" else (DL1, DL2)):
        p = d / f"{kind}_{y}.zip"
        if p.exists(): return p
    return None


# ---------------------------------------------------------------- (b) + (c)
diag, cov, eu = [], [], []
for y in range(1995, 2024):
    p = src("sobcov", y)
    if p is None: diag.append(dict(tep=f"sobcov_{y}", trang_thai="THIẾU")); continue
    s = indiv(rd(p, SOB)); s99 = s[s.cty != "999"]; g = s99.groupby("fips")
    t = pd.DataFrame(dict(acres=g.netq.sum(), a75=s99[s99.covlevel >= .75].groupby("fips").netq.sum(), aCAT=s99[s99.covcat == "C"].groupby("fips").netq.sum())).fillna(0)
    t["year"] = y; cov.append(t.reset_index())
for y in range(2006, 2024):
    p = src("sobtpu", y)
    if p is None: diag.append(dict(tep=f"sobtpu_{y}", trang_thai="THIẾU")); continue
    s = indiv(rd(p, TPU)); b = s[s.covcat == "A"]; is99 = b.cty == "999"
    diag.append(dict(tep=p.name, trang_thai="ok", so_hat_khac_999=b.loc[~is99, "fips"].nunique(), so_dong_999=int(is99.sum()),
                     ty_le_dien_tich_mua_them_o_999=float(b.loc[is99, "netq"].sum() / b.netq.sum()), so_bang=b.st.nunique()))
    bb = b[~is99]; iseu = bb.unit.str.startswith("E") | bb.unitname.str.contains("Enterprise", case=False, na=False)
    t = pd.DataFrame(dict(acres_bu=bb.groupby("fips").netq.sum(), aEU=bb[iseu].groupby("fips").netq.sum())).fillna(0); t["year"] = y; eu.append(t.reset_index())
    print(y, flush=True)
Dg = pd.DataFrame(diag); Dg.to_csv(OUTD / "J08_sobtpu_999.csv", index=False)
C = pd.concat(cov); E = pd.concat(eu)
T = C.merge(E, on=["fips", "year"], how="outer")
T["sh75"] = T.a75 / T.acres.where(T.acres > 0); T["shCAT"] = T.aCAT / T.acres.where(T.acres > 0); T["shEU"] = T.aEU / T.acres_bu.where(T.acres_bu > 0)
T.to_parquet(OUTD / "J08_tau_hat_nam.parquet", index=False)


def delta(var, wt, a, bb, min_acres=5000):
    A = T[T.year.between(*a)].groupby("fips").agg(v=(var, "mean"), w=(wt, "mean")); Bm = T[T.year.between(*bb)].groupby("fips").agg(v=(var, "mean"), w=(wt, "mean"))
    j = A.join(Bm, lsuffix="0", rsuffix="1", how="inner"); j = j[(j.w0 >= min_acres) & (j.w1 >= min_acres)].dropna(); return (j.v1 - j.v0).rename(var)


tau = pd.concat([delta("sh75", "acres", (1995, 1998), (2002, 2005)).rename("tau_ARPA"), delta("shEU", "acres_bu", (2008, 2008), (2010, 2010)).rename("tau_EU08"),
                 delta("shEU", "acres_bu", (2013, 2014), (2015, 2016)).rename("tau_EU14"), delta("shEU", "acres_bu", (2018, 2019), (2021, 2022)).rename("tau_EU_doi_chung_2018_22")], axis=1)
tau.to_csv(OUTD / "J08_tau_hat.csv")
S = tau.describe(percentiles=[.1, .5, .9]).T; S.to_csv(OUTD / "J08_tau_tom_tat.csv")
nat = T.groupby("year")[["acres", "a75", "acres_bu", "aEU"]].sum().assign(sh75=lambda d: d.a75 / d.acres, shEU=lambda d: d.aEU / d.acres_bu); nat.to_csv(OUTD / "J08_toan_quoc.csv")
pd.set_option("display.width", 220); print(Dg.round(4).to_string()); print(S.round(4).to_string()); print(nat[["sh75", "shEU"]].round(4).T.to_string())
