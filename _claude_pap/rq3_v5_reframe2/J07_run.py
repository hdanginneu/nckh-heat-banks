"""J07_run.py — chạy kế hoạch J07_plan.md (xác nhận R1 trên mẫu ngoài 1995–2006). Từ chối chạy nếu SHA-256 của kế hoạch, của tệp này
hay của dữ liệu khác với J07_plan.sha256 (ghi TRƯỚC khi chạy). Một kết quả chính: β2 của SHR_h0. Ghi out/J07/."""
import sys, json, hashlib
from pathlib import Path
import numpy as np, pandas as pd, scipy.sparse as sp
HERE = Path(__file__).resolve().parent
E41 = HERE.parent / "rq3_e41/out"; OUTD = HERE / "out/J07"
FILES = {"plan": HERE / "J07_plan.md", "code": HERE / "J07_run.py", "core": HERE / "rf2.py", "panel_e41": E41 / "panel_e41.parquet",
         "W_e41": E41 / "W_e41.npz", "G_e41": E41 / "G_e41.npz", "cr_1994_2004": E41 / "cr_1994_2004.parquet",
         "phase1": Path.home() / "mnt/NCKH - NEU/_drive_latest/full_obs/phase1/phase1_community_all_observations_2005_2025-2.parquet"}
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()


def guard():
    H = dict(l.split()[::-1] for l in open(HERE / "J07_plan.sha256") if l.strip())
    bad = [k for k, p in FILES.items() if H.get(k) != sha(p)]
    if bad: sys.exit(f"DỪNG: hash khác kế hoạch đã ghi: {bad}")


if __name__ == "__main__":
    guard()
    from rf2 import R3, D5, run_perms, stat_c, e, levels, at_factory
    SEED, YRS, R = 20261116, list(range(1995, 2007)), 1000
    B = pd.read_parquet(FILES["panel_e41"]).reset_index(drop=True)
    L = levels(("AG", "TL")); at = at_factory(B, L); sh = lambda x: x.AG / x.TL.where(x.TL > 0)
    B["SHR_h0"] = (100 * (sh(at(0)) - sh(at(-1)))).to_numpy()
    s = R3.bank_frame(B, "SHR_h0", 0, group=None, years=(1995, 2006), extra_dropna=["FS10"] + list(R3.Z_INT))
    s = R3.winsor(s.copy(), ["SHR_h0"], R3.CONFIG["WINSOR"])
    D = D5(s, s["SHR_h0"].to_numpy(float))
    W = sp.load_npz(FILES["W_e41"]).tocsr(); g = np.load(FILES["G_e41"]); G, gy, sd = g["G"], g["gy"], float(g["sd"])
    h0 = B.loc[D.rows, "heat"].to_numpy(float)
    chk = float(np.nanmax(np.abs(R3.perm_heat(W, G, gy, sd, D.rows, D.year, {t: t for t in YRS}) - h0)))
    P, c = [], 0
    while len(P) < R:
        rng = np.random.default_rng([SEED, c]); P += [R3.draw_pi(rng, YRS) for _ in range(10)]; c += 1
    P = P[:R]
    bo, Vo, bp, Vp = run_perms(D, lambda pi: [R3.perm_heat(W, G, gy, sd, D.rows, D.year, pi)], P, [h0])
    r = stat_c("SHR_h0_E41", bo, Vo, bp, Vp, e(5, (0, 1)), np.array([1.0]))
    main = dict(theta=-0.11778, sd_perm=0.0335)                                            # R1, mẫu chính (đã báo trước kế hoạch)
    z = (r["theta"] - main["theta"]) / np.sqrt(r["sd_adj"] ** 2 + main["sd_perm"] ** 2)
    res = dict(ket_qua_chinh="beta2 của SHR_h0 (Δ tỷ trọng cho vay NN t−1→t, điểm %, trên +1σ thô × FS10), năm sốc 1995–2006",
               theta=r["theta"], sd_perm=r["sd_perm"], kappa=r["kappa"], ci90=[r["ci90_lo"], r["ci90_hi"]], p_RI=r["p_RI"], n=len(s),
               banks=int(s.idrssd.nunique()), shock_years=[int(D.year.min()), int(D.year.max())], R=R, seed=SEED,
               quyet_dinh=("XÁC NHẬN" if (r["theta"] < 0 and r["p_RI"] <= 0.05) else "KHÔNG XÁC NHẬN"),
               z_khac_mau_chinh=float(z), kiem_nhiet_dung_lai_max_abs=chk, y_TB=float(s.SHR_h0.mean()), y_SD=float(s.SHR_h0.std()))
    OUTD.mkdir(parents=True, exist_ok=True); json.dump(res, open(OUTD / "J07_result.json", "w"), indent=1, ensure_ascii=False)
    np.savez(OUTD / "J07_perm.npz", bo=bo, Vo=Vo, bp=bp, Vp=Vp)
    print(json.dumps(res, indent=1, ensure_ascii=False))
