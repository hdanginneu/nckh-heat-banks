"""L07 (LÀM SAU, 18/12/2026): tỷ lệ bù ρ = β_I / (−β_R) cho cửa sổ t; t..t+1; t..t+2; t..t+3, cùng một mẫu (năm sốc 2006–2019, cần t+3 ≤ 2022),
cân theo doanh thu gốc / không cân; bồi thường hạn–nhiệt–gió nóng và mọi nguyên nhân. Đặc tả như J01 (FE hạt + division×năm + mưa; hoán vị năm
2006–2019, seed 20261115, R = 1000). CI 90/95: tập Fieller theo hoán vị. Lưu các lần rút hoán vị (out/L07/L07_draws.npz) và vẽ một hình (L07_rho.png).
J01 trước đây KHÔNG lưu lần rút, nên ở đây chạy lại hoán vị với đúng thiết lập của J01, thêm cửa sổ t..t+3."""
import sys
from pathlib import Path
import numpy as np, pandas as pd, scipy.sparse as sp
HERE = Path(__file__).resolve().parent; OUTD = HERE / "out/L07"; OUTD.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(HERE.parent / "rq3_v5_reframe3"))
from rf3 import R3, pis
b = pd.read_parquet(HERE.parent / "out/county_panel.parquet"); b = b[b.year.between(2006, 2022)].copy(); b["fips"] = b.fips.astype(str)
has = b.has_col.astype("boolean").fillna(False).astype(bool); bu = b.base_crop_kusd.where(b.base_crop_kusd > 0) * 1000.0
b["R"] = b.crop * 1000.0 / bu; b["I_hd"] = (b.indem_hd_main / bu).where(has); b["I_all"] = (b.indem_total / bu).where(has); b["w_base"] = bu
b = b.sort_values(["fips", "year"]).reset_index(drop=True)
for k in (1, 2, 3):
    ok = b.groupby("fips").year.shift(-k) == b.year + k
    for c in ("R", "I_hd", "I_all"): b[f"{c}_l{k}"] = b.groupby("fips")[c].shift(-k).where(ok)
need = [f"{c}{s}" for c in ("R", "I_hd", "I_all") for s in ("", "_l1", "_l2", "_l3")]
s = b.dropna(subset=need + ["heat", "ppt_season_z", "lat"]); s = s[s.year <= 2019].reset_index(drop=True)
H = b.pivot(index="fips", columns="year", values="heat"); cols = list(H.columns); Hs = H.loc[s.fips].to_numpy(); yrs = s.year.to_numpy()
WINS = [("t", 0), ("t..t+1", 1), ("t..t+2", 2), ("t..t+3", 3)]; P = pis(20261115, 1000, range(2006, 2020))


def fwl(w):
    w = np.ones(len(s)) if w is None else s[w].to_numpy(float); g = pd.factorize(s.fips)[0]; ng = g.max() + 1; sw = np.bincount(g, weights=w, minlength=ng)
    D = sp.csr_matrix((np.ones(len(s)), (np.arange(len(s)), g)), shape=(len(s), ng)); within = lambda M: M - D @ ((D.T @ (w[:, None] * M)) / sw[:, None])
    dy = pd.factorize(s.division + "_" + s.year.astype(str))[0]; F = np.zeros((len(s), dy.max() + 1)); F[np.arange(len(s)), dy] = 1
    F = np.column_stack([F, s[R3.RAIN].to_numpy(float)]); r = np.sqrt(w); U, sv, _ = np.linalg.svd(r[:, None] * within(F), full_matrices=False); Q = U[:, sv > sv[0] * 1e-11]
    return lambda M: (lambda Z: Z - Q @ (Q.T @ Z))(r[:, None] * within(np.asarray(M, float)))


def fieller(bI, bR, bIp, bRp, a, grid=np.round(np.arange(-1, 4.0001, 0.0025), 4)):
    p = np.array([(1 + np.sum(np.abs(bIp + x * bRp) >= abs(bI + x * bR))) / (1 + len(bRp)) for x in grid]); acc = grid[p > a]
    return (acc[0], acc[-1]) if acc.size else (np.nan, np.nan)


rows, save = [], {}
for wname, wc in (("can", "w_base"), ("khong_can", None)):
    res = fwl(wc); keys = [(lab, c) for lab, k in WINS for c in ("R", "I_hd", "I_all")]
    Y = np.column_stack([s[[c] + [f"{c}_l{j}" for j in range(1, k + 1)]].sum(axis=1).to_numpy(float) for lab, k in WINS for c in ("R", "I_hd", "I_all")])
    Ey = res(Y); eh = res(s[["heat"]].to_numpy(float))[:, 0]; bo = eh @ Ey / (eh @ eh); bp = []
    for i in range(0, len(P), 100):
        hm = np.column_stack([Hs[np.arange(len(s)), [cols.index(pm[t]) for t in yrs]] for pm in P[i:i + 100]]); Eh = res(hm); bp.append((Eh.T @ Ey) / (Eh ** 2).sum(0)[:, None])
    bp = np.vstack(bp); save[f"{wname}_obs"] = bo; save[f"{wname}_perm"] = bp; j = {k: i for i, k in enumerate(keys)}
    for lab, k in WINS:
        bR, bRp = bo[j[(lab, "R")]], bp[:, j[(lab, "R")]]
        for nm in ("I_hd", "I_all"):
            bI, bIp = bo[j[(lab, nm)]], bp[:, j[(lab, nm)]]; l90, h90 = fieller(bI, bR, bIp, bRp, .10); l95, h95 = fieller(bI, bR, bIp, bRp, .05)
            rows.append(dict(trong_so=wname, cua_so=lab, boi_thuong=nm, n=len(s), beta_R=bR, beta_I=bI, rho=bI / -bR, ci90_lo=l90, ci90_hi=h90, ci95_lo=l95, ci95_hi=h95,
                             corr_bI_bR=float(np.corrcoef(bIp, bRp)[0, 1])))
np.savez(OUTD / "L07_draws.npz", keys=np.array([f"{a}|{c}" for a, c in keys]), **save)
T = pd.DataFrame(rows); T.to_csv(OUTD / "L07_rho.csv", index=False); pd.set_option("display.width", 250); print(T.round(4).to_string())
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(7, 4)); x = np.arange(len(WINS))
for off, (wn, nm, lab) in zip((-0.15, 0.15), (("can", "I_hd", "Hạn–nhiệt–gió nóng"), ("can", "I_all", "Mọi nguyên nhân"))):
    d = T[(T.trong_so == wn) & (T.boi_thuong == nm)]
    ax.errorbar(x + off, d.rho, yerr=[d.rho - d.ci95_lo, d.ci95_hi - d.rho], fmt="none", elinewidth=1, alpha=.5)
    ax.errorbar(x + off, d.rho, yerr=[d.rho - d.ci90_lo, d.ci90_hi - d.rho], fmt="o", capsize=0, elinewidth=3, label=lab)
ax.axhline(1, ls=":", c="grey"); ax.axhline(0, c="grey", lw=.5); ax.set_xticks(x); ax.set_xticklabels([w for w, _ in WINS])
ax.set_ylabel("Tỷ lệ bù ρ = bồi thường / doanh thu mất"); ax.set_title(f"Tỷ lệ bù theo cửa sổ (cân theo doanh thu gốc; n = {len(s):,} hạt–năm, 2006–2019)\nvạch đậm: CI90, vạch mảnh: CI95 (Fieller hoán vị, R = 1000)", fontsize=9)
ax.legend(fontsize=8); fig.tight_layout(); fig.savefig(OUTD / "L07_rho.png", dpi=150)
