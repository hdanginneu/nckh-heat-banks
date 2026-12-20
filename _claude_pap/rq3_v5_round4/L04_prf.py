"""L04 (LÀM SAU, THĂM DÒ, 18/12/2026): PRF (Pasture, Rangeland, Forage — bảo hiểm chỉ số lượng mưa, mở rộng mạnh từ 2016).
 (a) β2 theo tam phân vị tỷ trọng đồng cỏ × giai đoạn (2007–15 / 2016–mới nhất), 6 nhóm, FE chung. Tỷ trọng đồng cỏ = tỷ trọng thu từ chăn nuôi
     (BEA CAINC45 dòng 20 / dòng 10, TB 2001–05 ở hạt; không có số liệu diện tích đồng cỏ cục bộ), cân theo footprint 2006.
 (b) Độ phủ PRF theo hạt × năm từ sobtpu (commodity 0088): diện tích, liability, số hạt; toàn quốc theo năm.
 (c) Event study quanh 2016: β2 của tam phân vị trên (đồng cỏ cao) theo nhóm năm 2007–09, 10–12, 13–15, 16–18, 19–21, 22–24, so với tam phân vị dưới.
Outcome: LAG_h0, SHR_h0, NCOc_h0. R = 1000, seed v3, đặc tả v4. Lệnh: list | run <job>... | prf | report"""
import sys, glob, zipfile
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent; P = HERE.parent; sys.path.insert(0, str(P / "rq3_v5_reframe3")); sys.path.insert(0, str(P / "rq3_v5_reframe"))
import rf3; rf3.OUT = HERE / "out"; rf3.rf2.OUT = HERE / "out"
from rf3 import panel, run_job, summ, diff, stat_c, e, MNT, OUT
Y = ["LAG_h0", "SHR_h0", "NCOc_h0"]; BINS = [(2007, 2009), (2010, 2012), (2013, 2015), (2016, 2018), (2019, 2021), (2022, 2024)]
JOBS = [f"per_{y}" for y in Y] + [f"ev_{y}" for y in ("LAG_h0", "SHR_h0")]


def pasture():
    B = panel(); D = MNT / "_claude_feasibility/external/bea/extracted"; parts = []
    for f in sorted(glob.glob(str(D / "CAINC45_[A-Z][A-Z]_1969_2022.csv"))):
        d = pd.read_csv(f, encoding="latin1", dtype=str); d = d[d.LineCode.astype(str).str.strip().isin(["10", "20"])]; d["fips"] = d.GeoFIPS.str.replace('"', "").str.strip()
        d = d[~d.fips.str.endswith("000")]; d["v"] = d[[str(y) for y in range(2001, 2006)]].apply(pd.to_numeric, errors="coerce").mean(axis=1); parts.append(d[["fips", "LineCode", "v"]])
    bl = pd.concat(parts).pivot_table(index="fips", columns="LineCode", values="v"); liv = (bl["20"] / bl["10"]).where(bl["10"] > 0)
    fw = pd.read_parquet(MNT / "_drive_latest/full_obs_2005_25_tmax30/PHASE2/phase2_footprint_weights_lag1.parquet", columns=["analysis_year", "idrssd", "county_fips", "deposit_weight_l1"])
    fw = fw[(fw.analysis_year == 2006) & (fw.deposit_weight_l1 > 0)].copy(); fw["liv"] = fw.county_fips.astype(str).map(liv)
    lb = fw.dropna(subset=["liv"]).groupby(fw.idrssd.astype(str)).apply(lambda d: np.average(d.liv, weights=d.deposit_weight_l1) if d.deposit_weight_l1.sum() >= .5 else np.nan, include_groups=False)
    v = B.idrssd.astype(str).map(lb); q = pd.Series(B.idrssd.astype(str).unique()).map(lb).quantile([1 / 3, 2 / 3]).to_numpy()
    return pd.Series(np.where(v.isna(), np.nan, np.where(v <= q[0], 0, np.where(v <= q[1], 1, 2))), index=B.index), q


def run(names):
    from credit2 import levels as lv2, add_outcomes
    B = panel(); Bx = add_outcomes(B, lv2()); terc, _ = pasture(); yr = B.year.to_numpy()
    for n in names:
        k, y = n.split("_", 1)
        if k == "per": g = terc * 2 + (yr >= 2016); ng = 6
        else:
            bi = np.select([(yr >= a) & (yr <= b) for a, b in BINS], list(range(6)), -1).astype(float)
            g = pd.Series(np.where(terc == 2, 6 + bi, np.where(terc == 0, bi, np.nan)), index=B.index); g[bi < 0] = np.nan; ng = 12
        run_job("L04", n, Bx, [y], h=0, rows=Bx.index[g.notna()], groups=g, ng=ng); print("xong", n, flush=True)


def prf():
    TPU = ["year", "st", "stname", "stab", "cty", "ctyname", "cmd", "cmdname", "plan", "planab", "covcat", "covlevel", "delivery", "type", "typename",
           "practice", "practicename", "unit", "unitname", "netq", "qtype", "liab", "prem", "subsidy", "indem", "lr", "endq"]
    out = []
    for y in range(2006, 2024):
        f = next((d / f"sobtpu_{y}.zip" for d in (P / "rq3_v5_reframe/rma_download", P / "rq3_v5_reframe2/rma_download") if (d / f"sobtpu_{y}.zip").exists()), None)
        z = zipfile.ZipFile(f); df = pd.read_csv(z.open(z.namelist()[0]), sep="|", header=None, dtype=str, encoding="latin1"); df.columns = TPU
        for c in ("cmd", "cty", "qtype", "cmdname"): df[c] = df[c].str.strip()
        x = df[df.cmd == "0088"].copy(); x["fips"] = x.st.str.strip().str.zfill(2) + x.cty.str.zfill(3)
        for c in ("netq", "liab", "indem"): x[c] = pd.to_numeric(x[c], errors="coerce").fillna(0)
        g = x[x.cty != "999"].groupby("fips").agg(acres=("netq", "sum"), liab=("liab", "sum"), indem=("indem", "sum")).reset_index(); g["year"] = y; out.append(g)
        print(y, x.cmdname.unique()[:2], len(g), flush=True)
    T = pd.concat(out); (HERE / "out/L04").mkdir(parents=True, exist_ok=True); T.to_parquet(HERE / "out/L04/L04_prf_hat_nam.parquet", index=False)
    nat = T.groupby("year").agg(so_hat=("fips", "nunique"), trieu_acre=("acres", lambda v: v.sum() / 1e6), liab_trieu_USD=("liab", lambda v: v.sum() / 1e6),
                                boi_thuong_trieu_USD=("indem", lambda v: v.sum() / 1e6)); nat.to_csv(HERE / "out/L04/L04_prf_toan_quoc.csv"); print(nat.round(1).to_string())


def report():
    _, q = pasture(); S = summ("L04", JOBS); S.to_csv(HERE / "out/L04/L04_by_group.csv", index=False); R = []
    for y in Y:                                                                  # DiD: [cao, sau − trước] − [thấp, sau − trước]
        f = HERE / f"out/L04/jobs/per_{y}.npz"
        if f.exists():
            d = np.load(f); r = stat_c(y, d["bo"], d["Vo"], d["bp"], d["Vp"], e(30, (25, 1), (20, -1), (5, -1), (0, 1)), np.array([1.0]))
            R.append(dict(job=f"per_{y}", thong_ke="(cao sau − cao trước) − (thấp sau − thấp trước)", theta=r["theta"], ci90=[r["ci90_lo"], r["ci90_hi"]], p=r["p_RI"]))
    for y in ("LAG_h0", "SHR_h0"):
        f = HERE / f"out/L04/jobs/ev_{y}.npz"
        if f.exists():
            d = np.load(f)
            for b in range(6):
                r = stat_c(y, d["bo"], d["Vo"], d["bp"], d["Vp"], e(60, (5 * (6 + b), 1), (5 * b, -1)), np.array([1.0]))
                R.append(dict(job=f"ev_{y}", thong_ke=f"cao − thấp, {BINS[b][0]}–{BINS[b][1]}", theta=r["theta"], ci90=[r["ci90_lo"], r["ci90_hi"]], p=r["p_RI"]))
    R = pd.DataFrame(R); R.to_csv(HERE / "out/L04/L04_did_event.csv", index=False); pd.set_option("display.width", 250)
    print("ngưỡng tam phân vị tỷ trọng chăn nuôi:", q); print(S[["job", "nhom", "n_nhom", "beta2", "ci90_lo", "ci90_hi", "p_RI"]].round(4).to_string()); print(R.round(4).to_string())


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "list": print("\n".join(JOBS))
    elif c == "run": run(sys.argv[2:])
    elif c == "prf": prf()
    elif c == "report": report()
