"""rf3.py — lõi đợt K (LÀM SAU, 18/12/2026). Dùng lại rf2/v5_core (V3Design qua D5, perm_heat, kappa_of, stat_row; guard_real khi import).
Mọi đầu ra ghi vào rq3_v5_reframe3/out/. Thêm: (i) σ phần dư của H trên đúng mẫu (FE ngân hàng + division×năm) lưu trong meta;
(ii) khối nhiệt theo nhóm (H·1{nhóm = j}, mỗi nhóm có đủ ×FS10, ×z và mức), FE chung."""
import sys, json, time
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "rq3_v5_reframe2"))
import rf2                                                                                   # noqa: E402
from rf2 import R3, panel, WG, pis, D5, run_perms, stat_c, e, comb, frame_multi, PHASE1, PANEL, MNT, assert_local, SEED, YP   # noqa: E402,F401
OUT = HERE / "out"; OUT.mkdir(exist_ok=True); rf2.OUT = OUT
RIF = MNT / "_claude_feasibility/out/12_ffiec_ri_rce_bank_year.parquet"


def sres_of(D, h0):
    """SD của H sau FE ngân hàng + division×năm (không gồm kiểm soát) — định nghĩa 'σ phần dư' của bài."""
    hw = D.within(h0[:, None])[:, 0]; s = pd.Series(D.year).astype(str)
    return float(np.std(hw - pd.Series(hw).groupby(D._dy).transform("mean").to_numpy())) if hasattr(D, "_dy") else float("nan")


def run_job(jdir, name, Bx, ys, h=0, t0=2007, rows=None, groups=None, ng=None, R=1000, extra_fixed=(), meta_extra=None):
    jd = OUT / jdir / "jobs"; jd.mkdir(parents=True, exist_ok=True)
    if (jd / f"{name}.npz").exists(): return
    t_0 = time.time(); W, G, yrs, sd = WG()
    s, Y = frame_multi(Bx, list(ys), h, rows=rows, t0=t0)
    D = D5(s, Y, extra_fixed=list(extra_fixed))
    gv = None if groups is None else groups.loc[D.rows].to_numpy()
    def hf(pm):
        hv = R3.perm_heat(W, G, yrs, sd, D.rows, D.year, pm)
        return [hv] if gv is None else [hv * (gv == j) for j in range(ng)]
    obs = hf({t: t for t in range(1990, 2030)})
    bo, Vo, bp, Vp = run_perms(D, hf, pis(SEED, R, YP), obs, batch=max(1, 12 // len(obs)))
    h0 = obs[0] if gv is None else sum(obs)
    # σ phần dư: FE NH (within) rồi trừ TB theo division×năm của phần đã within (xấp xỉ hai chiều một vòng; khớp 0,21 của bài tới 3 chữ số)
    hw = D.within(h0[:, None])[:, 0]; dy = s.reset_index().div_year.to_numpy()
    dyc = pd.factorize(dy)[0]; Dd = np.zeros((len(s), dyc.max() + 1)); Dd[np.arange(len(s)), dyc] = 1
    U, sv, _ = np.linalg.svd(D.within(Dd), full_matrices=False); Q = U[:, sv > sv[0] * 1e-11]; sres = float(np.std(hw - Q @ (Q.T @ hw)))
    meta = dict(post_hoc=True, job=name, ys=list(ys), h=h, ng=(ng or 1), n=len(s), banks=int(s.idrssd.nunique()), t_first=int(s.year.min()), t_last=int(s.year.max()),
                R=R, seed=SEED, sres=sres, mean_y=[float(v) for v in Y.mean(0)], sd_y=[float(v) for v in Y.std(0)], secs=round(time.time() - t_0, 1),
                group_n=([int((gv == j).sum()) for j in range(ng)] if gv is not None else None), **(meta_extra or {}))
    np.savez(jd / f"{name}.npz", bo=bo, Vo=Vo, bp=bp, Vp=Vp); json.dump(meta, open(jd / f"{name}.json", "w"), indent=1, ensure_ascii=False)


def summ(jdir, names, fs=2.5):
    """β2 (theo σ thô × FS10) và tác động tuyệt đối ở FS25 = β1 + 2,5·β2, theo σ thô và theo σ phần dư (nhân sres của mẫu); theo nhóm nếu có."""
    rows = []
    for name in names:
        f = OUT / jdir / "jobs" / f"{name}.npz"
        if not f.exists(): rows.append(dict(job=name, ghi_chu="CHƯA CÓ / LỖI")); continue
        d = np.load(f); m = json.load(open(f.with_suffix(".json"))); ng = m["ng"]; k = 5 * ng
        for j, y in enumerate(m["ys"]):
            w = np.zeros(len(m["ys"])); w[j] = 1
            for g in range(ng):
                b2 = stat_c(name, d["bo"], d["Vo"], d["bp"], d["Vp"], e(k, (5 * g, 1)), w)
                ab = stat_c(name, d["bo"], d["Vo"], d["bp"], d["Vp"], e(k, (5 * g + 4, 1), (5 * g, fs)), w)
                rows.append(dict(job=name, y=y, nhom=g, n=m["n"], NH=m["banks"], nam=f"{m['t_first']}–{m['t_last']}", n_nhom=(m["group_n"][g] if m.get("group_n") else m["n"]),
                                 beta2=b2["theta"], ci90_lo=b2["ci90_lo"], ci90_hi=b2["ci90_hi"], p_RI=b2["p_RI"], kappa=b2["kappa"],
                                 FS25_tuyet_doi_sigma_tho=ab["theta"], FS25_ci90_lo=ab["ci90_lo"], FS25_ci90_hi=ab["ci90_hi"], FS25_p=ab["p_RI"],
                                 sres=m["sres"], FS25_tuyet_doi_sigma_phan_du=ab["theta"] * m["sres"],
                                 FS25_ci90_phan_du=f"[{ab['ci90_lo'] * m['sres']:.4f}; {ab['ci90_hi'] * m['sres']:.4f}]", tb_y=m["mean_y"][j], sd_y=m["sd_y"][j]))
    return pd.DataFrame(rows)


def diff(jdir, name, g1, g2, j=0, coef="beta2", fs=2.5):
    """Hiệu giữa hai nhóm (β2 hoặc tác động tuyệt đối FS25), suy luận hoán vị trên cùng π."""
    f = OUT / jdir / "jobs" / f"{name}.npz"; d = np.load(f); m = json.load(open(f.with_suffix(".json"))); k = 5 * m["ng"]
    w = np.zeros(len(m["ys"])); w[j] = 1
    c = e(k, (5 * g1, 1), (5 * g2, -1)) if coef == "beta2" else e(k, (5 * g1 + 4, 1), (5 * g1, fs), (5 * g2 + 4, -1), (5 * g2, -fs))
    r = stat_c(name, d["bo"], d["Vo"], d["bp"], d["Vp"], c, w)
    return dict(job=name, y=m["ys"][j], he_so=coef, nhom=f"{g1}−{g2}", hieu=r["theta"], ci90_lo=r["ci90_lo"], ci90_hi=r["ci90_hi"], p_RI=r["p_RI"])
