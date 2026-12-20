"""credit.py — mục 1 (LÀM SAU, 17/12/2026): khối lượng tín dụng NN phản ứng với nhiệt × FarmShare?
Cùng thiết kế v4 (V3Design: FE ngân hàng + division×năm, mưa, kiểm soát, năm×{FS10,z}; hoán vị năm thời tiết, seed v3, R=1000, κ).
Lệnh: list | run <job> ... | report.   Kết quả: out/jobs/*.npz, out/credit_*.csv. Không ghi ngoài rq3_v5_reframe/out/.

Job:
  ann_<y>_h<h>  : LP năm, y ∈ {AGLt (Δ dư nợ NN / tổng dư nợ t−1, %), AGL (tăng trưởng % sổ NN)}, h = 0..3; chỉ khối nhiệt năm t.
  pre_AGLt_m<m> : placebo outcome trước cú sốc (PRE_AGLt_m2, m3; như PL_C5 của v4).
  ann_joint     : AGLt_h0 trên khối nhiệt t−1, t, t+1 cùng lúc (t ≤ 2023), hoán vị chung một π.
  q_cur         : Δ luỹ kế từ Q4 năm t−1 đến Qk năm t (k=1..4) của vay SX NN, tổng NN (đất+SX), tổng dư nợ; chia tổng tài sản Q4 t−1
                  (như M3 của PAP v2.1); 12 cột y trên mẫu chung; khối nhiệt năm t.
  q_joint       : như q_cur, thêm khối nhiệt t−1 và t+1 (t ≤ 2023).
Mùa nhiệt là tháng 4–9 năm t, nên Q1 (31/3 năm t) là TRƯỚC cú sốc: hệ số Q1 khác 0 chỉ có thể do xu hướng trước, cú sốc năm trước kéo dài,
hay tương quan nhiệt giữa các năm; khối t−1 và t+1 tách các khả năng này."""
import sys, json, time
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "rq3_v5_posthoc"))
from v5_core import R3, panel, WG, pis, D5, run_perms, stat_c, e, comb, assert_local, PHASE1   # noqa: E402

OUT = HERE / "out"; JOBS = OUT / "jobs"; JOBS.mkdir(parents=True, exist_ok=True)
SEED = R3.CONFIG["SEED_V3"]; YP = range(2006, 2025)
QV = {"QAGP": ["ag_production_loans_kusd"], "QAG": ["ag_production_loans_kusd", "farmland_loans_kusd"], "QTL": ["total_loans_kusd"]}
QY = [f"{v}_{k}" for v in QV for k in (1, 2, 3, 4)]


def quarterly(B):
    """Gắn 12 outcome theo quý vào bản sao của B (cùng chỉ số hàng). Mẫu số: tổng tài sản Q4 năm t−1 (> 0)."""
    assert_local(PHASE1)
    cols = ["idrssd", "year", "total_assets_kusd"] + [f"q{k}_{c}" for k in (1, 2, 3, 4) for c in ("ag_production_loans_kusd", "farmland_loans_kusd", "total_loans_kusd")]
    P = pd.read_parquet(PHASE1, columns=cols); P["idrssd"] = P.idrssd.astype(str)
    P = P.drop_duplicates(["idrssd", "year"]).set_index(["idrssd", "year"])
    cur = P.reindex(pd.MultiIndex.from_arrays([B.idrssd.astype(str), B.year]))
    lag = P.reindex(pd.MultiIndex.from_arrays([B.idrssd.astype(str), B.year - 1]))
    ta = lag["total_assets_kusd"].where(lag["total_assets_kusd"] > 0).to_numpy()
    Bq = B.copy()
    for v, cs in QV.items():
        base = sum(lag[f"q4_{c}"].to_numpy() for c in cs)
        for k in (1, 2, 3, 4):
            Bq[f"{v}_{k}"] = 100 * (sum(cur[f"q{k}_{c}"].to_numpy() for c in cs) - base) / ta
    return Bq


def heat_blocks(D, ks):
    W, G, yrs, sd = WG()
    def f(pm): return [R3.perm_heat(W, G, yrs, sd, D.rows, D.year, {t: pm[t + k] for t in np.unique(D.year)}) for k in ks]
    return f


def frame_multi(B, ys, h=0, rows=None, t0=None):
    """Mẫu chung của nhiều outcome (đủ mọi y), winsor 1%/99% riêng từng y trong mẫu chung — cùng quy ước với θ ghép của v3."""
    idx = None
    for y in ys:
        r = R3.sample(B, "C5", y, h, rows=rows, t0=t0).index; idx = r if idx is None else idx.intersection(r)
    fr = [R3.make_frame(B, "C5", y, h, rows=idx, t0=t0) for y in ys]
    return fr[0], np.column_stack([f[y].to_numpy(float) for f, y in zip(fr, ys)])


def run_job(name):
    B = panel(); P = pis(SEED, 1000, YP); meta = dict(post_hoc=True, job=name, R=1000, seed=SEED)
    if name.startswith("ann_") and name != "ann_joint":
        _, y, hh = name.split("_"); h = int(hh[1:]); ys = [f"{y}_h{h}"]; s, Y = frame_multi(B, ys, h); ks = [0]
    elif name.startswith("pre_"):
        y = name[4:]; m = int(y[-1]); ys = [y]; s, Y = frame_multi(B, ys, 0, t0=2005 + m); ks = [0]
    elif name == "ann_joint":
        ys = ["AGLt_h0"]; s, Y = frame_multi(B, ys, 0, rows=B.index[B.year <= 2023]); ks = [-1, 0, 1]
    elif name in ("q_cur", "q_joint"):
        Bq = quarterly(B); ys = QY
        s, Y = frame_multi(Bq, ys, 0, rows=Bq.index[Bq.year <= (2023 if name == "q_joint" else 2024)]); ks = [0] if name == "q_cur" else [-1, 0, 1]
    else:
        raise SystemExit(f"không có job {name}")
    D = D5(s, Y); hb = heat_blocks(D, ks)
    obs = hb({t: t for t in range(2005, 2026)})
    dev0 = float(np.max(np.abs(obs[ks.index(0)] - B.loc[D.rows, "heat"].to_numpy())))
    bo, Vo, bp, Vp = run_perms(D, hb, P, obs, batch=max(1, 12 // len(ks)))
    meta.update(ys=ys, ks=ks, n=len(s), banks=int(s.idrssd.nunique()), t_first=int(s.year.min()), t_last=int(s.year.max()), max_abs_H0_minus_heat=dev0,
                mean_y=[float(v) for v in Y.mean(0)], sd_y=[float(v) for v in Y.std(0)])
    np.savez(JOBS / f"{name}.npz", bo=bo, Vo=Vo, bp=bp, Vp=Vp); json.dump(meta, open(JOBS / f"{name}.json", "w"), indent=1, ensure_ascii=False)


JOBLIST = [f"ann_{y}_h{h}" for y in ("AGLt", "AGL") for h in range(4)] + ["pre_PRE_AGLt_m2", "pre_PRE_AGLt_m3", "ann_joint", "q_cur", "q_joint"]


def report():
    rows = []
    for name in JOBLIST:
        f = JOBS / f"{name}.npz"
        if not f.exists(): rows.append(dict(job=name, y="CHƯA CÓ")); continue
        d = np.load(f); m = json.load(open(JOBS / f"{name}.json")); ks = m["ks"]; k = 5 * len(ks)
        for j, y in enumerate(m["ys"]):
            w = np.zeros(len(m["ys"])); w[j] = 1
            for bi, kk in enumerate(ks):
                r = stat_c(name, d["bo"], d["Vo"], d["bp"], d["Vp"], e(k, (5 * bi, 1)), w)
                rows.append(dict(job=name, y=y, khoi_nhiet={-1: "t−1", 0: "t", 1: "t+1"}[kk], beta2=r["theta"], sd_perm=r["sd_perm"], kappa=r["kappa"],
                                 ci90_lo=r["ci90_lo"], ci90_hi=r["ci90_hi"], p_RI=r["p_RI"], n=m["n"], NH=m["banks"], nam=f"{m['t_first']}–{m['t_last']}",
                                 tb_y=m["mean_y"][j], sd_y=m["sd_y"][j]))
    df = pd.DataFrame(rows); df.to_csv(OUT / "credit_results.csv", index=False)
    pd.set_option("display.width", 250); print(df.round(4).to_string())
    # đối chiếu với LP_C5 và PL_C5 của v4 (đọc, không sửa)
    lp = pd.read_csv(HERE.parent / "rq3_v3/results_real/v3_lp_long.csv")
    print(lp[lp.iloc[:, 0].astype(str).str.contains("C5")].round(4).to_string())


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "list": print("\n".join(JOBLIST))
    elif c == "run":
        for n in sys.argv[2:]:
            if (JOBS / f"{n}.npz").exists(): print("đã có", n); continue
            t0 = time.time()
            try: run_job(n); print(f"xong {n} {time.time() - t0:.0f}s", flush=True)
            except Exception:
                import traceback; open(JOBS / f"{n}.ERROR.txt", "w").write(traceback.format_exc()); print("LỖI", n, flush=True)
    elif c == "report": report()
