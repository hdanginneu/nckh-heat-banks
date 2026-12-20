"""L01 và L09-J10 (LÀM SAU, THĂM DÒ, 18/12/2026). Lệnh: l01 | j10
L01: SD phần dư; nhiệt O1 = nhiệt footprint cân theo (trọng số tiền gửi × doanh thu trồng trọt gốc 2001–05 của hạt), chuẩn hoá về đúng σ thô của H
     (234,8 ngày–độ); first stage cấp hạt (ln doanh thu trồng trọt, như RQ-0) và cấp ngân hàng (R = ln doanh thu footprint 2 năm − ln gốc, như
     bước pass-through) trên H và trên O1; hoán vị năm R = 1000 (seed v3); KHÔNG chạy C1–C5 với O1.
J10: event study enterprise unit 2009 ở cấp ngân hàng: phơi nhiễm τ_EU08 (shEU 2010 − 2008 ở hạt, J08) cân theo footprint 2006; outcome SHR_h0, LAG_h0
     năm 2006–2015; hồi quy y ~ Σ_k τ×1{năm = k} (gốc 2008) + FE ngân hàng + FE division×năm + FS10×FE năm; SE cụm theo bang. Thăm dò, không có hoán vị."""
import sys
from pathlib import Path
import numpy as np, pandas as pd, scipy.sparse as sp
HERE = Path(__file__).resolve().parent; P = HERE.parent; sys.path.insert(0, str(P / "rq3_v5_reframe3")); sys.path.insert(0, str(P / "rq3_v5_posthoc")); sys.path.insert(0, str(P / "rq3_v5_reframe"))
from rf3 import R3, panel, WG, D5, frame_multi, run_perms, stat_c, e, pis, SEED, YP
from K4_dml import cl_se
B = panel(); W, G, yrs, sd = WG()


def l01():
    from jobs import crop_R, county_order
    OUTD = HERE / "out/L01"; OUTD.mkdir(parents=True, exist_ok=True); cty = county_order()
    cp = pd.read_parquet(P / "out/county_panel.parquet"); cp["fips"] = cp.fips.astype(str)
    base = cp.groupby("fips").base_crop_kusd.first().reindex(cty).fillna(0).to_numpy()
    Wr = sp.csr_matrix(W.multiply(base[None, :])); rs = np.asarray(Wr.sum(1)).ravel(); Wr = sp.diags(np.where(rs > 0, 1 / np.where(rs > 0, rs, 1), 0)) @ Wr
    rows = np.arange(W.shape[0]); O1raw = R3.perm_heat(Wr, G, yrs, 1.0, rows, B.year.to_numpy(), {t: t for t in range(1990, 2030)})
    sdO = float(np.nanstd(O1raw[B.year.between(2006, 2023).to_numpy() & (rs > 0)])); B["O1"] = np.where(rs > 0, O1raw / sdO, np.nan)
    R, cov = crop_R(); B["R"] = R; out = {}
    for lab, Wm, sdm in (("H (trọng số tiền gửi)", W, sd), ("O1 (tiền gửi × doanh thu gốc)", Wr, sdO)):
        s, Y = frame_multi(B, ["R"], 0, rows=B.index[B.R.notna() & B.O1.notna() & (B.year <= 2021)]); D = D5(s, Y)
        hf = lambda pm: [R3.perm_heat(Wm, G, yrs, sdm, D.rows, D.year, pm)]; obs = hf({t: t for t in range(1990, 2030)})
        bo, Vo, bp, Vp = run_perms(D, hf, pis(SEED, 1000, YP), obs); r1 = stat_c(lab, bo, Vo, bp, Vp, e(5, (4, 1)), np.array([1.0])); r2 = stat_c(lab, bo, Vo, bp, Vp, e(5, (0, 1)), np.array([1.0]))
        hw = D.within(obs[0][:, None])[:, 0]; dyc = pd.factorize(s.reset_index().div_year)[0]; Dd = np.zeros((len(s), dyc.max() + 1)); Dd[np.arange(len(s)), dyc] = 1
        U, sv, _ = np.linalg.svd(D.within(Dd), full_matrices=False); Q = U[:, sv > sv[0] * 1e-11]; sres = float(np.std(hw - Q @ (Q.T @ hw)))
        out[lab] = dict(n=len(s), beta1_moi_sigma_tho=r1["theta"], p1=r1["p_RI"], F1=(r1["theta"] / r1["sd_perm"]) ** 2, beta2_FS10=r2["theta"], p2=r2["p_RI"],
                        sres=sres, beta1_moi_sigma_phan_du=r1["theta"] * sres, corr_H_O1=float(np.corrcoef(B.loc[s.index, "heat"], B.loc[s.index, "O1"])[0, 1]))
    # cấp hạt: ln doanh thu trồng trọt (y_lncrop) trên nhiệt hạt, FE hạt + division×năm + mưa (như RQ-0), không cân
    c = cp[cp.year.between(2006, 2022)].dropna(subset=["y_lncrop", "heat", "ppt_season_z", "ppt_z2"]).reset_index(drop=True)
    g = pd.factorize(c.fips)[0]; dm = lambda M: M - pd.DataFrame(M).groupby(g).transform("mean").to_numpy()
    dy = pd.factorize(c.division + c.year.astype(str))[0]; F = np.zeros((len(c), dy.max() + 1)); F[np.arange(len(c)), dy] = 1
    U, sv, _ = np.linalg.svd(dm(np.column_stack([F, c[["ppt_season_z", "ppt_z2"]].to_numpy(float)])), full_matrices=False); Q = U[:, sv > sv[0] * 1e-11]
    rr = lambda M: (lambda Z: Z - Q @ (Q.T @ Z))(dm(np.asarray(M, float).reshape(len(c), -1)))
    x = rr(c.heat.to_numpy())[:, 0]; y = rr(c.y_lncrop.to_numpy())[:, 0]; b = x @ y / (x @ x); se = cl_se(x[:, None], y - b * x, c.state.to_numpy())[0]
    out["hạt: ln doanh thu trồng trọt ~ nhiệt hạt (σ thô hạt 232,7)"] = dict(n=len(c), beta_moi_sigma_tho=b, se_cum_bang=se, sres_hat=float(x.std()), beta_moi_sigma_phan_du=b * float(x.std()))
    import json; json.dump(out, open(OUTD / "L01_first_stage.json", "w"), indent=1, ensure_ascii=False, default=float); print(json.dumps(out, indent=1, ensure_ascii=False, default=float))


def j10():
    from credit2 import levels as lv2, add_outcomes
    OUTD = HERE / "out/L09"; OUTD.mkdir(parents=True, exist_ok=True)
    tau = pd.read_csv(P / "rq3_v5_reframe2/out/J08/J08_tau_hat.csv", dtype={"fips": str}).set_index("fips").tau_EU08
    from rf3 import MNT
    fw = pd.read_parquet(MNT / "_drive_latest/full_obs_2005_25_tmax30/PHASE2/phase2_footprint_weights_lag1.parquet", columns=["analysis_year", "idrssd", "county_fips", "deposit_weight_l1"])
    fw = fw[(fw.analysis_year == 2006) & (fw.deposit_weight_l1 > 0)].copy(); fw["t"] = fw.county_fips.astype(str).map(tau)
    tb = fw.dropna(subset=["t"]).groupby(fw.idrssd.astype(str)).apply(lambda d: np.average(d.t, weights=d.deposit_weight_l1) if d.deposit_weight_l1.sum() >= .5 else np.nan, include_groups=False)
    Bx = add_outcomes(B, lv2()); Bx["tau"] = Bx.idrssd.astype(str).map(tb).to_numpy(); rows = []
    for y in ("SHR_h0", "LAG_h0"):
        s = Bx[Bx.year.between(2006, 2015) & Bx[y].notna() & Bx.tau.notna() & Bx.FS10.notna()].copy(); lo, hi = s[y].quantile([.01, .99]); s[y] = s[y].clip(lo, hi)
        ks = [k for k in range(2006, 2016) if k != 2008]; X = np.column_stack([s.tau * (s.year == k) for k in ks])
        g = pd.factorize(s.idrssd)[0]; dm = lambda M: M - pd.DataFrame(M).groupby(g).transform("mean").to_numpy()
        dy = pd.factorize(s.division + s.year.astype(str))[0]; F = np.zeros((len(s), dy.max() + 1)); F[np.arange(len(s)), dy] = 1
        Fy = np.column_stack([s.FS10 * (s.year == k) for k in ks])
        U, sv, _ = np.linalg.svd(dm(np.column_stack([F, Fy])), full_matrices=False); Q = U[:, sv > sv[0] * 1e-11]
        rr = lambda M: (lambda Z: Z - Q @ (Q.T @ Z))(dm(np.asarray(M, float).reshape(len(s), -1)))
        Xt = rr(X); yt = rr(s[y].to_numpy())[:, 0]; b = np.linalg.lstsq(Xt, yt, rcond=None)[0]; se = cl_se(Xt, yt - Xt @ b, s.hq_state.to_numpy())
        for j, k in enumerate(ks): rows.append(dict(outcome=y, nam=k, beta_moi_1_don_vi_tau=b[j], se_cum_bang=se[j], n=len(s), tau_TB=float(s.tau.mean()), tau_SD=float(s.tau.std())))
    T = pd.DataFrame(rows); T.to_csv(OUTD / "J10_event_EU.csv", index=False); pd.set_option("display.width", 200); print(T.round(4).to_string())


if __name__ == "__main__":
    {"l01": l01, "j10": j10}[sys.argv[1]]()
