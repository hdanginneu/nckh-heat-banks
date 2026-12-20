"""credit2.py — R1 (LÀM SAU, 17/12/2026): lượng tín dụng sau cú sốc nhiệt × FarmShare, thiết kế LP như v4 (V3Design, hoán vị năm thời tiết,
seed v3, R = 1000, κ). Lệnh: list | run <job> ... | report. Kết quả: out/jobs2/, out/R1_*.csv.

Outcome (mức năm từ Call Report: E41 cr_1994_2004 cho 1994–2004, phase1 cho 2005–2025; AG = đất NN + vay SX NN, TL = tổng dư nợ):
  LAG : tăng trưởng log dư nợ NN      100·[ln AG_{t+h} − ln AG_{t−1}]   (AG > 0 ở hai đầu)
  SHR : tỷ trọng cho vay NN (điểm %)   100·[AG/TL_{t+h} − AG/TL_{t−1}]
  LTL : tăng trưởng log tổng dư nợ     100·[ln TL_{t+h} − ln TL_{t−1}]
  h = 0..3: thay đổi luỹ kế t−1 → t+h (cần có số ở hai đầu).
  h = −1, −2, −3 (lead của outcome): thay đổi MỘT năm trong năm t+h, tức (t+h−1) → (t+h). Nhiệt năm t không thể gây ra các thay đổi này,
  nên hệ số khác 0 là dấu hiệu xu hướng trước.
  joint_<y>: y ở h = 0 trên khối nhiệt t−1, t, t+1 cùng lúc (lead của CÚ SỐC; t ≤ 2023), một π chung.
  q_<cur|joint>_log: như credit.py nhưng log: 100·ln(X_{Qk,t} / X_{Q4,t−1}) cho AG và TL, và Δ tỷ trọng NN theo quý."""
import sys, json, time
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / "rq3_v5_posthoc"))
from v5_core import R3, panel, pis, D5, run_perms, stat_c, e, assert_local, PHASE1   # noqa: E402
from credit import heat_blocks, frame_multi                                            # noqa: E402

OUT = HERE / "out"; JOBS = OUT / "jobs2"; JOBS.mkdir(parents=True, exist_ok=True)
CR = HERE.parent / "rq3_e41/out/cr_1994_2004.parquet"
SEED = R3.CONFIG["SEED_V3"]; YP = range(2006, 2025)
Y3 = ("LAG", "SHR", "LTL")


def levels():
    assert_local(PHASE1, CR)
    a = pd.read_parquet(CR, columns=["idrssd", "year", "farmland_loans_kusd", "ag_production_loans_kusd", "total_loans_kusd"])
    a = a[a.year <= 2004]
    b = pd.read_parquet(PHASE1, columns=["idrssd", "year", "farmland_loans_kusd", "ag_production_loans_kusd", "total_loans_kusd"]); b = b[b.year >= 2005]
    L = pd.concat([a.assign(idrssd=a.idrssd.astype(str), src="cr"), b.assign(idrssd=b.idrssd.astype(str), src="p1")])
    L = L.drop_duplicates(["idrssd", "year"], keep="last")
    L["AG"] = L.farmland_loans_kusd + L.ag_production_loans_kusd; L["TL"] = L.total_loans_kusd.where(L.total_loans_kusd > 0)
    L["SH"] = L.AG / L.TL
    return L.set_index(["idrssd", "year"])[["AG", "TL", "SH"]]


def add_outcomes(B, L):
    ids = B.idrssd.astype(str).to_numpy(); yr = B.year.to_numpy()
    at = lambda k: L.reindex(pd.MultiIndex.from_arrays([ids, yr + k])).reset_index(drop=True)   # bỏ chỉ số: tránh pandas căn theo năm
    lnp = lambda s: np.log(s.where(s > 0))
    Bx = B.copy(); base = at(-1)
    for h in range(4):
        x = at(h)
        Bx[f"LAG_h{h}"] = 100 * (lnp(x.AG) - lnp(base.AG)).to_numpy()
        Bx[f"SHR_h{h}"] = 100 * (x.SH - base.SH).to_numpy()
        Bx[f"LTL_h{h}"] = 100 * (lnp(x.TL) - lnp(base.TL)).to_numpy()
    for k in (1, 2, 3):
        x1, x0 = at(-k), at(-k - 1)
        Bx[f"LAG_m{k}"] = 100 * (lnp(x1.AG) - lnp(x0.AG)).to_numpy()
        Bx[f"SHR_m{k}"] = 100 * (x1.SH - x0.SH).to_numpy()
        Bx[f"LTL_m{k}"] = 100 * (lnp(x1.TL) - lnp(x0.TL)).to_numpy()
    return Bx


def quarterly_log(B):
    cols = ["idrssd", "year"] + [f"q{k}_{c}" for k in (1, 2, 3, 4) for c in ("ag_production_loans_kusd", "farmland_loans_kusd", "total_loans_kusd")]
    P = pd.read_parquet(PHASE1, columns=cols); P["idrssd"] = P.idrssd.astype(str); P = P.drop_duplicates(["idrssd", "year"]).set_index(["idrssd", "year"])
    cur = P.reindex(pd.MultiIndex.from_arrays([B.idrssd.astype(str), B.year])).reset_index(drop=True)
    lag = P.reindex(pd.MultiIndex.from_arrays([B.idrssd.astype(str), B.year - 1])).reset_index(drop=True)
    ag = lambda D, k: D[f"q{k}_ag_production_loans_kusd"] + D[f"q{k}_farmland_loans_kusd"]
    tl = lambda D, k: D[f"q{k}_total_loans_kusd"].where(D[f"q{k}_total_loans_kusd"] > 0)
    lnp = lambda s: np.log(s.where(s > 0))
    Bq = B.copy(); ys = []
    for k in (1, 2, 3, 4):
        Bq[f"QLAG_{k}"] = 100 * (lnp(ag(cur, k)) - lnp(ag(lag, 4))).to_numpy()
        Bq[f"QLTL_{k}"] = 100 * (lnp(tl(cur, k)) - lnp(tl(lag, 4))).to_numpy()
        Bq[f"QSHR_{k}"] = 100 * (ag(cur, k) / tl(cur, k) - ag(lag, 4) / tl(lag, 4)).to_numpy()
        ys += [f"QLAG_{k}", f"QLTL_{k}", f"QSHR_{k}"]
    return Bq, ys


def run_job(name):
    B = panel(); P = pis(SEED, 1000, YP); meta = dict(post_hoc=True, job=name, R=1000, seed=SEED)
    if name.startswith("q_"):
        Bx, ys = quarterly_log(B); joint = "joint" in name
        s, Y = frame_multi(Bx, ys, 0, rows=Bx.index[Bx.year <= (2023 if joint else 2024)]); ks = [-1, 0, 1] if joint else [0]
    else:
        Bx = add_outcomes(B, levels())
        if name.startswith("joint_"):
            ys = [f"{name[6:]}_h0"]; s, Y = frame_multi(Bx, ys, 0, rows=Bx.index[Bx.year <= 2023]); ks = [-1, 0, 1]
        else:
            y = name; h = int(y.split("_h")[1]) if "_h" in y else 0
            ys = [y]; s, Y = frame_multi(Bx, ys, h, t0=2007); ks = [0]
    D = D5(s, Y); hb = heat_blocks(D, ks); obs = hb({t: t for t in range(2005, 2026)})
    bo, Vo, bp, Vp = run_perms(D, hb, P, obs, batch=max(1, 12 // len(ks)))
    meta.update(ys=ys, ks=ks, n=len(s), banks=int(s.idrssd.nunique()), t_first=int(s.year.min()), t_last=int(s.year.max()),
                mean_y=[float(v) for v in Y.mean(0)], sd_y=[float(v) for v in Y.std(0)])
    np.savez(JOBS / f"{name}.npz", bo=bo, Vo=Vo, bp=bp, Vp=Vp); json.dump(meta, open(JOBS / f"{name}.json", "w"), indent=1, ensure_ascii=False)


JOBLIST = ([f"{y}_m{k}" for y in Y3 for k in (3, 2, 1)] + [f"{y}_h{h}" for y in Y3 for h in range(4)] + [f"joint_{y}" for y in Y3]
           + ["q_cur_log", "q_joint_log"])


def report():
    rows = []
    for name in JOBLIST:
        f = JOBS / f"{name}.npz"
        if not f.exists():
            rows.append(dict(job=name, y="CHƯA CÓ" + (" (LỖI)" if (JOBS / f"{name}.ERROR.txt").exists() else ""))); continue
        d = np.load(f); m = json.load(open(JOBS / f"{name}.json")); ks = m["ks"]; k = 5 * len(ks)
        for j, y in enumerate(m["ys"]):
            w = np.zeros(len(m["ys"])); w[j] = 1
            for bi, kk in enumerate(ks):
                r = stat_c(name, d["bo"], d["Vo"], d["bp"], d["Vp"], e(k, (5 * bi, 1)), w)
                rows.append(dict(job=name, y=y, khoi_nhiet={-1: "t−1", 0: "t", 1: "t+1"}[kk], beta2=r["theta"], sd_perm=r["sd_perm"], kappa=r["kappa"],
                                 ci90_lo=r["ci90_lo"], ci90_hi=r["ci90_hi"], p_RI=r["p_RI"], n=m["n"], NH=m["banks"], nam=f"{m['t_first']}–{m['t_last']}",
                                 tb_y=m["mean_y"][j], sd_y=m["sd_y"][j]))
    df = pd.DataFrame(rows); df.to_csv(OUT / "R1_results.csv", index=False)
    pd.set_option("display.width", 250); print(df.round(4).to_string())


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
