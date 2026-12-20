"""rf2.py — lõi dùng chung cho rq3_v5_reframe2 (LÀM SAU, 18/12/2026). Không sửa tệp gốc; mọi đầu ra ghi vào rq3_v5_reframe2/out/.
Dùng lại V3Design/perm_heat/kappa_of/stat_row của rq3_v3/run_v3.py qua rq3_v5_posthoc/v5_core.py (guard_real chạy khi import).
Đơn vị nhiệt: H = W·GDD>29/σ với σ = 234,79 ngày–độ ("σ thô", SD giữa các ngân hàng của mức nhiệt). "σ phần dư" = SD của H sau FE ngân hàng +
division×năm (0,21 σ thô trên mẫu chính). FS10 = FarmShare_pre / 10 điểm %; "FS25" = ngân hàng FarmShare 25% = FS10 2,5."""
import sys, json, time
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "rq3_v5_posthoc")); sys.path.insert(0, str(HERE.parent / "rq3_v5_reframe"))
from v5_core import R3, TH, FAM, panel, WG, pis, D5, run_perms, stat_c, e, comb, assert_local, PHASE1, PANEL, MNT, theta_frame   # noqa: E402,F401
from credit import heat_blocks, frame_multi                                                                                       # noqa: E402,F401
OUT = HERE / "out"; OUT.mkdir(exist_ok=True)
SEED = R3.CONFIG["SEED_V3"]; YP = range(2006, 2025); SD_H = 234.79366746505397
CR = HERE.parent / "rq3_e41/out/cr_1994_2004.parquet"
CATS = {"AG": ["farmland_loans_kusd", "ag_production_loans_kusd"], "AGP": ["ag_production_loans_kusd"], "FL": ["farmland_loans_kusd"],
        "RES": ["residential_first_lien_loans_kusd", "residential_junior_lien_loans_kusd", "residential_revolving_loans_kusd", "multifamily_loans_kusd"],
        "CON": ["construction_loans_kusd"], "CRE": ["nonfarm_nonres_loans_kusd"], "CI": ["commercial_industrial_loans_kusd"],
        "CONS": ["credit_card_loans_kusd", "other_revolving_loans_kusd", "auto_loans_kusd", "other_consumer_loans_kusd"],
        "OTH": ["depository_loans_kusd", "nondepository_loans_kusd", "state_local_loans_kusd", "foreign_government_loans_kusd", "leases_kusd", "other_loans_kusd"],
        "TL": ["total_loans_kusd"]}


def levels(cats=("AG", "AGP", "FL", "TL"), with_cr=True):
    """Mức năm (kUSD) theo (idrssd chuỗi, năm): E41 cr_1994_2004 cho ≤ 2004 (chỉ AG, AGP, FL, TL), phase1 cho ≥ 2005."""
    cols = sorted({c for k in cats for c in CATS[k]}); assert_local(PHASE1)
    b = pd.read_parquet(PHASE1, columns=["idrssd", "year"] + cols); b = b[b.year >= 2005].assign(idrssd=lambda d: d.idrssd.astype(str))
    if with_cr:
        assert_local(CR); a = pd.read_parquet(CR, columns=["idrssd", "year"] + [c for c in cols if c in ("farmland_loans_kusd", "ag_production_loans_kusd", "total_loans_kusd")])
        a = a[a.year <= 2004].assign(idrssd=lambda d: d.idrssd.astype(str)); b = pd.concat([a, b])
    b = b.drop_duplicates(["idrssd", "year"], keep="last").set_index(["idrssd", "year"])
    L = pd.DataFrame({k: b[CATS[k]].sum(axis=1, min_count=len(CATS[k])) for k in cats}, index=b.index)
    return L


def at_factory(B, L):
    ids = B.idrssd.astype(str).to_numpy(); yr = B.year.to_numpy()
    return lambda k: L.reindex(pd.MultiIndex.from_arrays([ids, yr + k])).reset_index(drop=True)


def run_lp(jdir, name, Bx, ys, h=0, t0=2007, rows=None, ks=(0,), extra_fixed=(), xobs=False, R=1000, seed=None, bank_fe=True, Dcls=None, meta_extra=None):
    """Một job LP theo thiết kế v4: lưu bo, Vo, bp, Vp (β và (X̃′X̃)⁻¹ cho nhiệt thật và R hoán vị). xobs: thêm cột y phụ = H×FS10 thật (đảo kiểm định)."""
    jd = OUT / jdir / "jobs"; jd.mkdir(parents=True, exist_ok=True)
    if (jd / f"{name}.npz").exists(): return
    t_0 = time.time(); B = panel(); ks = list(ks)
    s, Y = frame_multi(Bx, list(ys), h, rows=rows, t0=t0)
    if xobs: Y = np.column_stack([Y, (B.loc[s.index, "heat"] * s.FS10).to_numpy(float)])
    D = (Dcls or D5)(s, Y, bank_fe=bank_fe, extra_fixed=list(extra_fixed)); hb = heat_blocks(D, ks)
    obs = hb({t: t for t in range(1990, 2030)})
    bo, Vo, bp, Vp = run_perms(D, hb, pis(seed or SEED, R, YP), obs, batch=max(1, 12 // len(ks)))
    meta = dict(post_hoc=True, job=name, ys=list(ys) + (["x_obs"] if xobs else []), ks=ks, h=h, n=len(s), banks=int(s.idrssd.nunique()),
                t_first=int(s.year.min()), t_last=int(s.year.max()), R=R, seed=seed or SEED, mean_y=[float(v) for v in Y.mean(0)], sd_y=[float(v) for v in Y.std(0)],
                secs=round(time.time() - t_0, 1), **(meta_extra or {}))
    np.savez(jd / f"{name}.npz", bo=bo, Vo=Vo, bp=bp, Vp=Vp); json.dump(meta, open(jd / f"{name}.json", "w"), indent=1, ensure_ascii=False)


def summarize(jdir, names, fs_abs=(2.5,)):
    """Mỗi y × khối nhiệt: β2 (H×FS10) và tuỳ chọn tác động tuyệt đối β1 + f·β2 (z = 0)."""
    rows = []
    for name in names:
        f = OUT / jdir / "jobs" / f"{name}.npz"
        if not f.exists(): rows.append(dict(job=name, y="CHƯA CÓ / LỖI")); continue
        d = np.load(f); m = json.load(open(f.with_suffix(".json"))); ks = m["ks"]; k = 5 * len(ks)
        for j, y in enumerate(m["ys"]):
            if y == "x_obs": continue
            w = np.zeros(len(m["ys"])); w[j] = 1
            for bi, kk in enumerate(ks):
                r = stat_c(name, d["bo"], d["Vo"], d["bp"], d["Vp"], e(k, (5 * bi, 1)), w)
                row = dict(job=name, y=y, khoi={-2: "t−2", -1: "t−1", 0: "t", 1: "t+1"}[kk], beta2_FS10=r["theta"], sd_perm=r["sd_perm"], kappa=r["kappa"],
                           ci90_lo=r["ci90_lo"], ci90_hi=r["ci90_hi"], p_RI=r["p_RI"], n=m["n"], NH=m["banks"], nam=f"{m['t_first']}–{m['t_last']}", tb_y=m["mean_y"][j], sd_y=m["sd_y"][j])
                for fa in fs_abs:
                    a = stat_c(name, d["bo"], d["Vo"], d["bp"], d["Vp"], e(k, (5 * bi + 4, 1), (5 * bi, fa)), w)
                    row.update({f"tuyet_doi_FS10_{fa:g}": a["theta"], f"ci90_lo_FS10_{fa:g}": a["ci90_lo"], f"ci90_hi_FS10_{fa:g}": a["ci90_hi"], f"p_FS10_{fa:g}": a["p_RI"]})
                rows.append(row)
    return pd.DataFrame(rows)


def inv_ci(th, ths, xs, sd, alpha=0.10, n_grid=4001, span=8):
    """CI đảo kiểm định (giả thuyết đơn θ = θ0): p(θ0) = (1 + #{|θ* − θ0·x*| ≥ |θ̂ − θ0|})/(1+R)."""
    grid = np.linspace(th - span * sd, th + span * sd, n_grid); R = len(ths)
    p = (1 + (np.abs(ths[None, :] - grid[:, None] * xs[None, :]) >= np.abs(th - grid)[:, None]).sum(1)) / (1 + R)
    acc = grid[p > alpha]
    return (acc[0], acc[-1]) if acc.size else (np.nan, np.nan)
