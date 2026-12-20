"""r5.py — R5 (LÀM SAU, 17/12/2026).
(a) Kiểm âm tính: NCO phi nông nghiệp cộng dồn (h = 0, 2, 6) trên nhiệt × FS10, thiết kế v4, hoán vị R = 1000.
    NCOna_h = 100·[NCOc_h·Lt − NCOag_h·Lag] / (Lt − Lag); NCOag = NCO đất NN + vay SX NN (build_v3), Lag = dư nợ NN t−1.
    Ngân hàng không có dư nợ NN (Lag ≤ 0): NCOna = NCOc. Mẫu như C1 ở h tương ứng (t ≤ 2025 − h).
(b) Vì sao bỏ FE ngân hàng làm C1 đổi dấu: ước lượng điểm của C1 trên cùng mẫu với các đặc tả trung gian; thêm khối "khí hậu nền"
    (clim = W·GDD TB 1981–2005/σ, và clim × {FS10, z}) và FE bang; ước lượng between (TB theo ngân hàng). Hoán vị R = 200 cho các bản không FE.
Ghi out/R5_*.csv."""
import sys, json
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent; OUT = HERE / "out"
sys.path.insert(0, str(HERE.parent / "rq3_v5_posthoc"))
from v5_core import R3, TH, panel, WG, pis, D5, run_perms, stat_c, e, theta_frame, comb   # noqa: E402
from jobs import climate                                                                  # noqa: E402
SEED = R3.CONFIG["SEED_V3"]; YP = range(2006, 2025); Z = list(R3.Z_INT)
B = panel(); W, G, yrs, sd = WG()


def perm_fn(D):
    return lambda pi: [R3.perm_heat(W, G, yrs, sd, D.rows, D.year, pi)]


# ---------------------------------------------------------------- (a) NCO phi NN
from v5_core import PANEL                                                                  # noqa: E402
ex = pd.read_parquet(PANEL, columns=["idrssd", "year", "totloans_l1", "ag_loans_l1"] + [f"NCOag_h{h}" for h in (0, 2, 6)])
assert len(ex) == len(B) and (ex.idrssd.astype(str).to_numpy() == B.idrssd.astype(str).to_numpy()).all() and (ex.year.to_numpy() == B.year.to_numpy()).all()
Bx = B.copy(); Bx["totloans_l1"] = ex.totloans_l1.to_numpy(); Bx["ag_loans_l1"] = ex.ag_loans_l1.to_numpy()
for _h in (0, 2, 6): Bx[f"NCOag_h{_h}"] = ex[f"NCOag_h{_h}"].to_numpy()
Lt = Bx.totloans_l1.where(Bx.totloans_l1 > 0); Lag = Bx.ag_loans_l1
for h in (0, 2, 6):
    tot = Bx[f"NCOc_h{h}"] * Lt / 100; ag = (Bx[f"NCOag_h{h}"] * Lag / 100).where(Lag > 0, 0.0)
    den = (Lt - Lag.where(Lag > 0, 0.0)).where(lambda x: x > 0)
    Bx[f"NCOna_h{h}"] = (100 * (tot - ag) / den).where(Bx[f"NCOc_h{h}"].notna())
rows = []
for h in (0, 2, 6):
    y = f"NCOna_h{h}"; s = R3.make_frame(Bx, "C1", y, h); D = D5(s, s[y].to_numpy(float))
    bo, Vo, bp, Vp = run_perms(D, perm_fn(D), pis(SEED, 1000, YP), [Bx.loc[D.rows, "heat"].to_numpy()])
    r = stat_c(y, bo, Vo, bp, Vp, e(5, (0, 1)), np.array([1.0]))
    c = R3.make_frame(Bx, "C1", f"NCOc_h{h}", h, rows=s.index); Dc = D5(c, c[f"NCOc_h{h}"].to_numpy(float))
    bc, _ = Dc.fit_batch([[Bx.loc[Dc.rows, "heat"].to_numpy()]])
    rows.append(dict(outcome=y, beta2=r["theta"], sd_perm=r["sd_perm"], kappa=r["kappa"], ci90_lo=r["ci90_lo"], ci90_hi=r["ci90_hi"], p_RI=r["p_RI"],
                     n=len(s), NCO_tong_cung_mau=float(bc[0, 0, 0]), y_TB=float(s[y].mean()), y_SD=float(s[y].std()),
                     ty_le_dong_khong_co_du_no_NN=float((s.ag_loans_l1.fillna(0) <= 0).mean())))
A = pd.DataFrame(rows); A.to_csv(OUT / "R5_negative_control.csv", index=False)
pd.set_option("display.width", 250); print(A.round(5).to_string())

# ---------------------------------------------------------------- (b) đổi dấu khi bỏ FE ngân hàng
th = TH["C1"]; s, Y = theta_frame(B, th); rws = s.index.to_numpy()
Gbar, _ = climate(); s = s.copy(); s["clim"] = (W[rws] @ Gbar) / sd
for m in ["FS10"] + Z: s[f"clim_{m}"] = s.clim * s[m]
st = pd.get_dummies(s.hq_state, prefix="st", drop_first=True, dtype=float); s = pd.concat([s, st], axis=1); STC = list(st.columns)
CL = ["clim", "clim_FS10"] + [f"clim_{m}" for m in Z]
specs = [("v4: FE ngân hàng + division×năm", True, ()), ("bỏ FE ngân hàng (+ mức FS10, z)", False, ["FS10"] + Z),
         ("bỏ FE NH + khí hậu nền × {1, FS10, z}", False, ["FS10"] + Z + CL), ("bỏ FE NH + FE bang trụ sở", False, ["FS10"] + Z + STC),
         ("bỏ FE NH + khí hậu nền + FE bang", False, ["FS10"] + Z + CL + STC)]
rows = []
for lab, fe, extra in specs:
    D = D5(s, Y, bank_fe=fe, extra_fixed=extra); h0 = B.loc[D.rows, "heat"].to_numpy()
    if fe:
        bo, Vo = D.fit_batch([[h0]]); rows.append(dict(dac_ta=lab, theta=float(bo[0, 0, 0]), TB_hoan_vi=np.nan, sd_perm=np.nan, p_RI=np.nan, R=0)); continue
    bo, Vo, bp, Vp = run_perms(D, perm_fn(D), pis(SEED, 200, YP), [h0])
    r = stat_c(lab, bo, Vo, bp, Vp, e(5, (0, 1)), np.array([1.0]))
    hp = perm_fn(D)(pis(SEED, 3, YP)[0])[0]
    rows.append(dict(dac_ta=lab, theta=r["theta"], TB_hoan_vi=r["mean_perm"], theta_tru_TB=r["theta"] - r["mean_perm"], sd_perm=r["sd_perm"], p_RI=r["p_RI"], R=200,
                     corr_nhiet_that_hoan_vi_sau_khu=float(np.corrcoef(D.resid(D.within(D.block([h0]))), D.resid(D.within(D.block([hp]))), rowvar=False)[0, 5])))
# between: TB theo ngân hàng
s["HF"] = B.loc[rws, "heat"].to_numpy() * s.FS10; s["H"] = B.loc[rws, "heat"].to_numpy(); s["y"] = Y[:, 0]
for m in Z: s[f"H_{m}"] = s.H * s[m]
bm = s.groupby("idrssd").agg({**{c: "mean" for c in ["y", "HF", "H", "FS10", "clim", "clim_FS10"] + Z + [f"H_{m}" for m in Z]}, "division": "first", "year": "size"})
import statsmodels.formula.api as smf
f1 = smf.wls("y ~ HF + H + " + " + ".join(f"H_{m}" for m in Z) + " + FS10 + " + " + ".join(Z) + " + C(division)", data=bm, weights=bm.year).fit()
f2 = smf.wls("y ~ HF + H + " + " + ".join(f"H_{m}" for m in Z) + " + FS10 + " + " + ".join(Z) + " + clim + clim_FS10 + C(division)", data=bm, weights=bm.year).fit()
rows.append(dict(dac_ta="between: TB theo NH (cân theo số năm) + FE division", theta=f1.params["HF"], sd_perm=f1.bse["HF"], p_RI=f1.pvalues["HF"], R=-1))
rows.append(dict(dac_ta="between + khí hậu nền (clim, clim×FS10)", theta=f2.params["HF"], sd_perm=f2.bse["HF"], p_RI=f2.pvalues["HF"], R=-1))
Bt = pd.DataFrame(rows); Bt.to_csv(OUT / "R5_signflip.csv", index=False)
print(Bt.round(5).to_string())
print("tương quan giữa NH: TB(H×FS10) với clim×FS10 =", round(float(bm.HF.corr(bm.clim_FS10)), 3), "; SD within/between của H×FS10 =",
      round(float((s.HF - s.groupby('idrssd').HF.transform('mean')).std()), 3), "/", round(float(bm.HF.std()), 3))
