"""L05_run.py — chạy đúng L05_PLAN.md (5 thống kê viết trước). Từ chối chạy nếu hash khác L05_PLAN.sha256. Ghi out/L05/."""
import sys, json, hashlib, glob
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent; P = HERE.parent
BEA = Path.home() / "mnt/NCKH - NEU/_claude_feasibility/external/bea/extracted"
FILES = {"plan": HERE / "L05_PLAN.md", "code": HERE / "L05_run.py", "rf3": P / "rq3_v5_reframe3/rf3.py", "rf2": P / "rq3_v5_reframe2/rf2.py",
         "panel_v3": P / "rq3_v3/out/panel_v3.parquet", "cr": P / "rq3_e41/out/cr_1994_2004.parquet",
         "phase1": Path.home() / "mnt/NCKH - NEU/_drive_latest/full_obs/phase1/phase1_community_all_observations_2005_2025-2.parquet",
         "tau": P / "rq3_v5_reframe2/out/J08/J08_tau_hat_nam.parquet",
         "fw": Path.home() / "mnt/NCKH - NEU/_drive_latest/full_obs_2005_25_tmax30/PHASE2/phase2_footprint_weights_lag1.parquet",
         "bea_us": BEA / "CAINC45_US_1969_2022.csv"}
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
def bea_states(): return sorted(glob.glob(str(BEA / "CAINC45_[A-Z][A-Z]_1969_2022.csv")))
def bea_hash(): return hashlib.sha256("".join(sha(f) for f in bea_states()).encode()).hexdigest()


def guard():
    H = dict(l.split()[::-1] for l in open(HERE / "L05_PLAN.sha256") if l.strip())
    bad = [k for k, p in FILES.items() if H.get(k) != sha(p)] + (["bea_states"] if H.get("bea_states") != bea_hash() else [])
    if bad: sys.exit(f"DỪNG: hash khác kế hoạch: {bad}")


if __name__ == "__main__":
    guard()
    sys.path.insert(0, str(P / "rq3_v5_reframe3")); sys.path.insert(0, str(P / "rq3_v5_reframe"))
    from rf3 import R3, panel, WG, D5, frame_multi, run_perms, stat_c, e, pis, SEED, YP, PHASE1, PANEL, MNT
    from credit2 import levels as lv2, add_outcomes
    from K23_hetero import groups
    B = panel(); W, G, yrs, sd = WG(); ids, yr = B.idrssd.astype(str).to_numpy(), B.year.to_numpy()
    Bx = add_outcomes(B, lv2())                                                   # LAG_h0, LAG_m1 (định nghĩa R1)
    ex = pd.read_parquet(PANEL, columns=["idrssd", "year", "NCOag_h0"]); assert (ex.year.to_numpy() == yr).all()
    nag = pd.Series(ex.NCOag_h0.to_numpy(), index=pd.MultiIndex.from_arrays([ids, yr]))
    p95 = float(nag[yr == 2006].dropna().quantile(.95))
    Bx["TAIL"] = np.where(nag.notna().to_numpy(), 100.0 * (nag.to_numpy() > p95), np.nan)
    Bx["TAIL_m1"] = (lambda v: np.where(np.isnan(v), np.nan, 100.0 * (v > p95)))(nag.reindex(pd.MultiIndex.from_arrays([ids, yr - 1])).to_numpy())
    p1 = pd.read_parquet(PHASE1, columns=["idrssd", "year", "chargeoffs_ytd_kusd", "recoveries_ytd_kusd", "total_loans_kusd"]); p1["idrssd"] = p1.idrssd.astype(str)
    p1 = p1.drop_duplicates(["idrssd", "year"]).set_index(["idrssd", "year"])
    a1 = p1.reindex(pd.MultiIndex.from_arrays([ids, yr - 1])).reset_index(drop=True); a2 = p1.reindex(pd.MultiIndex.from_arrays([ids, yr - 2])).reset_index(drop=True)
    Bx["NCO_m1"] = (100 * (a1.chargeoffs_ytd_kusd - a1.recoveries_ytd_kusd) / a2.total_loans_kusd.where(a2.total_loans_kusd > 0)).to_numpy()
    # nhóm
    Gk, _ = groups(); low = pd.Series(np.where(Gk.g_cov.isna(), np.nan, (Gk.g_cov == 0).astype(float)), index=B.index)
    us = pd.read_csv(FILES["bea_us"], encoding="latin1", dtype=str); us = us[us.LineCode.astype(str).str.strip() == "60"]
    r = pd.to_numeric(us.iloc[0][[str(y) for y in range(1990, 2023)]]); r.index = r.index.astype(int)
    down_years = [t for t in range(2001, 2025) if (t - 1) in r.index and r.loc[t - 1] < r.loc[t - 6:t - 2].mean()]
    down = pd.Series(np.isin(yr, down_years).astype(float), index=B.index)
    parts = []
    for f in bea_states():
        d = pd.read_csv(f, encoding="latin1", dtype=str); d = d[d.LineCode.astype(str).str.strip().isin(["10", "20"])]
        d["fips"] = d.GeoFIPS.str.replace('"', "").str.strip(); d = d[~d.fips.str.endswith("000")]
        d["v"] = d[[str(y) for y in range(2001, 2006)]].apply(pd.to_numeric, errors="coerce").mean(axis=1); parts.append(d[["fips", "LineCode", "v"]])
    bl = pd.concat(parts).pivot_table(index="fips", columns="LineCode", values="v"); liv = (bl["20"] / bl["10"]).where(bl["10"] > 0)
    fw = pd.read_parquet(FILES["fw"], columns=["analysis_year", "idrssd", "county_fips", "deposit_weight_l1"]); fw = fw[(fw.analysis_year == 2006) & (fw.deposit_weight_l1 > 0)].copy()
    fw["liv"] = fw.county_fips.astype(str).map(liv)
    lb = fw.dropna(subset=["liv"]).groupby(fw.idrssd.astype(str)).apply(lambda d: np.average(d.liv, weights=d.deposit_weight_l1) if d.deposit_weight_l1.sum() >= 0.5 else np.nan, include_groups=False)
    lbank = pd.Series(ids).map(lb); qcut = pd.Series(ids).drop_duplicates().map(lb).quantile(2 / 3)
    past = pd.Series(np.where(lbank.isna(), np.nan, (lbank > qcut).astype(float)).astype(float), index=B.index)
    post = pd.Series((yr >= 2016).astype(float), index=B.index)

    def heatf(D, mode, grp=None):
        dyc = pd.factorize(D._s_divyear)[0]; Dd = np.zeros((len(dyc), dyc.max() + 1)); Dd[np.arange(len(dyc)), dyc] = 1
        U, sv, _ = np.linalg.svd(D.within(Dd), full_matrices=False); Q = U[:, sv > sv[0] * 1e-11]
        def f(pm):
            hv = R3.perm_heat(W, G, yrs, sd, D.rows, D.year, pm)
            if mode == "top5":
                hw = D.within(hv[:, None])[:, 0]; rr = hw - Q @ (Q.T @ hw); return [(rr >= np.quantile(rr, .95)).astype(float)]
            return [hv] if grp is None else [hv * (grp == j) for j in range(int(np.nanmax(grp)) + 1)]
        return f

    SPEC = {"S1": ("LAG_h0", "LAG_m1", "grp", low, 2, lambda k: e(k, (5, 1), (0, -1))),     # nhóm 1 = LowCov: β2(LowCov) − β2(còn lại)
            "S2": ("NCOc_h2", "NCO_m1", "grp", down, 2, lambda k: e(k, (5, 1), (0, -1))),
            "S3": ("TAIL", "TAIL_m1", "plain", None, 1, lambda k: e(k, (0, 1))),
            "S4": ("NCOc_h2", "NCO_m1", "top5", None, 1, lambda k: e(k, (0, 1))),
            "S5": ("LAG_h0", "LAG_m1", "grp", None, 4, lambda k: e(k, (15, 1), (10, -1), (5, -1), (0, 1)))}
    PI = pis(SEED, 1000, YP); res, draws = {}, {}
    for sname, (y, ypl, mode, grp, ng, cfun) in SPEC.items():
        for tag, yy in (("chinh", y), ("placebo", ypl)):
            h = 2 if yy == "NCOc_h2" else 0
            gser = (past * 2 + post) if sname == "S5" else grp                   # S5: nhóm 0 = khác-trước, 1 = khác-sau, 2 = Pasture-trước, 3 = Pasture-sau
            rows = Bx.index[gser.notna()] if gser is not None else None
            s, Y = frame_multi(Bx, [yy], h, rows=rows)
            D = D5(s, Y); D._s_divyear = s.reset_index().div_year.to_numpy()
            gv = None if gser is None else gser.loc[D.rows].to_numpy()
            f = heatf(D, mode, gv); obs = f({t: t for t in range(1990, 2030)})
            bo, Vo, bp, Vp = run_perms(D, f, PI, obs, batch=max(1, 12 // len(obs)))
            c = cfun(5 * len(obs)); rr = stat_c(sname, bo, Vo, bp, Vp, c, np.array([1.0]))
            from v5_core import comb
            th_p, _ = comb(bp, Vp, c, np.array([1.0]))
            res[(sname, tag)] = dict(rr, n=len(s), banks=int(s.idrssd.nunique()), y=yy, delta=0.10 * float(np.std(Y[:, 0])) / 2.5,
                                     group_n=(None if gv is None else [int((gv == j).sum()) for j in range(ng)]))
            if tag == "chinh": draws[sname] = th_p
            print(sname, tag, "xong", flush=True)
    # Westfall–Young step-down (maxT) trên |θ*/sd*|
    names = list(SPEC); tobs = np.array([abs(res[(n, "chinh")]["theta"]) / res[(n, "chinh")]["sd_perm"] for n in names])
    tp = np.column_stack([np.abs(draws[n]) / res[(n, "chinh")]["sd_perm"] for n in names]); order = np.argsort(-tobs); pwy = np.zeros(len(names)); prev = 0
    for i, j in enumerate(order):
        mx = tp[:, order[i:]].max(axis=1); pv = (1 + np.sum(mx >= tobs[j])) / (1 + len(mx)); prev = max(prev, pv); pwy[j] = prev
    out = []
    for i, n in enumerate(names):
        m, pl = res[(n, "chinh")], res[(n, "placebo")]; dl = m["delta"]
        cls = ("+" if m["theta"] > 0 else "−") if pwy[i] < 0.05 else ("0" if (m["ci90_lo"] > -dl and m["ci90_hi"] < dl) else "?")
        out.append(dict(thong_ke=n, outcome=m["y"], theta=m["theta"], sd_perm=m["sd_perm"], kappa=m["kappa"], ci90=[m["ci90_lo"], m["ci90_hi"]], p_RI=m["p_RI"],
                        p_WY=float(pwy[i]), Delta=dl, phan_loai=cls, placebo_y=pl["y"], placebo_theta=pl["theta"], placebo_p=pl["p_RI"],
                        nghi_van=bool(pl["p_RI"] < 0.10), n=m["n"], NH=m["banks"], so_dong_nhom=m["group_n"]))
    (HERE / "out/L05").mkdir(parents=True, exist_ok=True)
    json.dump(dict(p95_NCOag_2006=p95, downturn_years=down_years, pasture_cut=float(qcut), ket_qua=out), open(HERE / "out/L05/L05_result.json", "w"), indent=1, ensure_ascii=False, default=float)
    print(json.dumps(out, indent=1, ensure_ascii=False, default=float)); print("p95:", p95, "downturn:", down_years)
