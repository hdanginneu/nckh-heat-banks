"""ledger.py — R3 (LÀM SAU, 17/12/2026): sổ cái "ai trả" ở cấp hạt.
(A) Doanh thu trồng trọt, bồi thường và trợ cấp (cộng dồn t, t+1; chia doanh thu gốc 2001–05) ước lượng trong CÙNG một hệ, với CÙNG một bộ hoán vị năm
    thời tiết của nhiệt hạt (R = 1000, seed 20261115, derangement 2006–2021). Đặc tả như rq3_ins: FE hạt + division×năm, mưa z và z², cân theo doanh thu gốc
    (và bản không cân); mẫu 40.914 hạt–năm. CI cho tỷ lệ bù θ = β_I / (−β_R):
      (i) Fieller bằng hoán vị: {ρ: p(|β_I + ρβ_R|) > α}, phân phối hoán vị của β*_I + ρβ*_R;
      (ii) delta với hiệp phương sai hoán vị của (β*_I, β*_R); so với delta-Conley của rq3_ins (tương quan ngầm −0,82).
(B) BEA có gồm bồi thường không: định nghĩa dòng 60, 140 (CAINC45__definition.xml) và hồi quy dòng 140, dòng 60 theo bồi thường RMA (FE hạt + bang×năm).
(C) Quy đổi cận AR của C1 (bước 3, rq3_v5_posthoc) ra USD tổn thất ròng trên 100 USD doanh thu trồng trọt mất.
Chỉ đọc tệp gốc. Ghi out/R3_*.csv."""
import sys, json, glob, os, stat
from pathlib import Path
import numpy as np, pandas as pd, scipy.sparse as sp
HERE = Path(__file__).resolve().parent; OUT = HERE / "out"
sys.path.insert(0, str(HERE.parent / "rq3_v5_posthoc"))
from v5_core import R3, pis, assert_local, MNT, PHASE1, panel            # noqa: E402
COUNTY = HERE.parent / "out/county_panel.parquet"; assert_local(COUNTY)
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)

# ---------------------------------------------------------------- (A) hệ chung, hoán vị chung
b = pd.read_parquet(COUNTY); b = b[b.year.between(2006, 2022)].copy(); b["fips"] = b.fips.astype(str)
has = b.has_col.fillna(False).astype(bool); base_usd = b.base_crop_kusd.where(b.base_crop_kusd > 0) * 1000.0
b["R"] = b.crop * 1000.0 / base_usd; b["I_hd"] = (b.indem_hd_main / base_usd).where(has); b["I_all"] = (b.indem_total / base_usd).where(has)
b["G"] = b.govpay * 1000.0 / base_usd; b["w_base"] = base_usd
b = b.sort_values(["fips", "year"]); nxt = b.groupby("fips").year.shift(-1) == b.year + 1
for c in ("R", "I_hd", "I_all", "G"): b[c + "_lead1"] = b.groupby("fips")[c].shift(-1).where(nxt)
Y = ["R", "R_lead1", "I_hd", "I_hd_lead1", "I_all", "I_all_lead1", "G", "G_lead1"]
s = b.dropna(subset=Y + ["heat", "ppt_season_z", "lat"]).copy().reset_index(drop=True)
for c in ("R", "I_hd", "I_all", "G"): s[c + "_cum"] = s[c] + s[c + "_lead1"]
YC = ["R_cum", "I_hd_cum", "I_all_cum", "G_cum", "R", "R_lead1"]
H = b.pivot(index="fips", columns="year", values="heat")                       # nhiệt hạt chuẩn hoá (cùng cột 'heat' của rq3_ins)
print("mẫu:", len(s), "hạt–năm;", s.fips.nunique(), "hạt; năm", s.year.min(), "–", s.year.max())


def fwl(s, w):
    """Phần dư FWL có trọng số: khử TB hạt (có trọng số) rồi chiếu khỏi [FE division×năm, mưa z, z²] (QR trên không gian nhân √w)."""
    w = np.ones(len(s)) if w is None else s[w].to_numpy(float)
    g = pd.factorize(s.fips)[0]; ng = g.max() + 1; sw = np.bincount(g, weights=w, minlength=ng)
    D = sp.csr_matrix((np.ones(len(s)), (np.arange(len(s)), g)), shape=(len(s), ng))
    def within(M): M = np.asarray(M, float); return M - D @ ((D.T @ (w[:, None] * M)) / sw[:, None])
    dy = pd.factorize(s.division + "_" + s.year.astype(str))[0]; F = np.zeros((len(s), dy.max() + 1)); F[np.arange(len(s)), dy] = 1
    F = np.column_stack([F, s[R3.RAIN].to_numpy(float)]); r = np.sqrt(w)
    U, sv, _ = np.linalg.svd(r[:, None] * within(F), full_matrices=False); Q = U[:, sv > sv[0] * 1e-11]
    def res(M): Z = r[:, None] * within(M); return Z - Q @ (Q.T @ Z)
    return res


def betas(res, Ey, hmat):
    Eh = res(hmat); return (Eh.T @ Ey) / (Eh ** 2).sum(0)[:, None]          # (B, k): β của từng y trên nhiệt (mỗi cột hmat một hoán vị)


yrs = s.year.to_numpy(); fi = s.fips.to_numpy()
P = pis(20261115, 1000, range(2006, 2022))
rowsA, draws = [], {}
for wname, w in (("can_theo_doanh_thu_goc", "w_base"), ("khong_can", None)):
    res = fwl(s, w); Ey = res(s[YC].to_numpy(float))
    bo = betas(res, Ey, s[["heat"]].to_numpy(float))[0]
    bp = []
    for i in range(0, len(P), 100):
        hm = np.column_stack([H.loc[fi, :].to_numpy()[np.arange(len(s)), [list(H.columns).index(pm[t]) for t in yrs]] for pm in P[i:i + 100]])
        bp.append(betas(res, Ey, hm))
    bp = np.vstack(bp); draws[wname] = (bo, bp)
    j = {c: k for k, c in enumerate(YC)}
    bR, bRp = bo[j["R_cum"]], bp[:, j["R_cum"]]
    for nm in ("I_hd_cum", "I_all_cum", "G_cum"):
        bI, bIp = bo[j[nm]], bp[:, j[nm]]; th = bI / -bR
        grid = np.round(np.arange(-1.0, 3.0001, 0.0025), 4)
        pr = np.array([(1 + np.sum(np.abs(bIp + r * bRp) >= abs(bI + r * bR))) / (1 + len(bRp)) for r in grid])
        def cset(a):
            acc = grid[pr > a]
            if acc.size == 0: return "rỗng"
            gaps = np.where(np.diff(acc) > 0.0026)[0]; segs = np.split(acc, gaps + 1)
            t = " ∪ ".join(f"[{x[0]:.3f}; {x[-1]:.3f}]" for x in segs)
            return t + (" (chạm biên lưới)" if np.isclose(acc[0], grid[0]) or np.isclose(acc[-1], grid[-1]) else "")
        C = np.cov(np.vstack([bIp, bRp])); g_ = np.array([-1 / bR, bI / bR ** 2]); se = float(np.sqrt(g_ @ np.array([[C[0, 0], C[0, 1]], [C[0, 1], C[1, 1]]]) @ g_))
        rowsA.append(dict(trong_so=wname, khoan_bu=nm, beta_R_cum=bR, sd_perm_R=bRp.std(ddof=1), p_R=(1 + np.sum(np.abs(bRp) >= abs(bR))) / (1 + len(bRp)),
                          beta_khoan_bu=bI, sd_perm_khoan_bu=bIp.std(ddof=1), p_khoan_bu=(1 + np.sum(np.abs(bIp) >= abs(bI))) / (1 + len(bIp)),
                          corr_hoan_vi_bI_bR=float(np.corrcoef(bIp, bRp)[0, 1]), ty_le_bu=th,
                          CI95_Fieller_hoan_vi=cset(0.05), CI90_Fieller_hoan_vi=cset(0.10),
                          se_delta_hoan_vi=se, CI95_delta_hoan_vi=f"[{th - 1.96 * se:.3f}; {th + 1.96 * se:.3f}]",
                          p_theta_bang_0=float(pr[np.isclose(grid, 0)][0]), p_theta_bang_1=float(pr[np.isclose(grid, 1)][0])))
A = pd.DataFrame(rowsA)
ref = pd.read_csv(HERE.parent / "rq3_ins/results_real/ins_offset_cum.csv")       # đối chiếu ước lượng điểm và CI delta-Conley cũ (đọc)
A.to_csv(OUT / "R3_offset_permutation.csv", index=False); print(A.round(4).to_string()); print(ref[["weight", "outcome", "b_cum", "theta", "theta_lo", "theta_hi"]].round(4).to_string())
# tương quan ngầm của delta-Conley cũ: suy từ se_theta
for _, r in ref[ref.outcome != "R"].iterrows():
    R_ = ref[(ref.weight == r.weight) & (ref.outcome == "R")].iloc[0]
    vIR = ((r.theta_se * R_.b_cum) ** 2 - r.se_cum ** 2 - r.theta ** 2 * R_.se_cum ** 2) / (2 * r.theta)
    print("delta-Conley cũ:", r.weight, r.outcome, "tương quan ngầm corr(β_I, β_R) =", round(vIR / (r.se_cum * R_.se_cum), 3))

# ---------------------------------------------------------------- (B) BEA có gồm bồi thường?
D = MNT / "_claude_feasibility/external/bea/extracted"
parts = []
for f in sorted(glob.glob(str(D / "CAINC45_[A-Z][A-Z]_1969_2022.csv"))):
    assert not (os.stat(f).st_flags & stat.SF_DATALESS)
    d = pd.read_csv(f, encoding="latin1", dtype=str); d = d[d.LineCode.astype(str).str.strip().isin(["60", "130", "140"])]
    d["fips"] = d.GeoFIPS.str.replace('"', "").str.strip()
    d = d[~d.fips.str.endswith("000")]
    m = d.melt(id_vars=["fips", "LineCode"], value_vars=[str(y) for y in range(2001, 2023)], var_name="year", value_name="v")
    parts.append(m)
bea = pd.concat(parts); bea["v"] = pd.to_numeric(bea.v, errors="coerce"); bea["year"] = bea.year.astype(int); bea["LineCode"] = bea.LineCode.str.strip()
bea = bea.pivot_table(index=["fips", "year"], columns="LineCode", values="v").reset_index().rename(columns={"60": "crop_bea", "130": "gov_bea", "140": "misc_bea"})
cp = pd.read_parquet(COUNTY, columns=["fips", "year", "indem_total", "has_col", "crop", "state", "base_crop_kusd"]); cp["fips"] = cp.fips.astype(str)
m = cp.merge(bea, on=["fips", "year"], how="inner"); m = m[m.has_col.fillna(False).astype(bool)].dropna(subset=["indem_total", "misc_bea", "crop_bea"])
m["ind_k"] = m.indem_total / 1000.0
print("BEA dòng 60 trùng cột 'crop' của county_panel:", float(np.nanmax(np.abs(m.crop_bea - m.crop))))
import statsmodels.formula.api as smf
rowsB = []
for y in ("misc_bea", "crop_bea"):
    d = m.copy()
    for c in (y, "ind_k"): d[c] = d[c] - d.groupby("fips")[c].transform("mean")             # FE hạt
    d["sy"] = d.state.astype(str) + "_" + d.year.astype(str)
    for c in (y, "ind_k"): d[c] = d[c] - d.groupby("sy")[c].transform("mean")               # xấp xỉ FE bang×năm (một vòng)
    f = smf.ols(f"{y} ~ ind_k - 1", data=d).fit(cov_type="cluster", cov_kwds={"groups": d.state})
    rowsB.append(dict(bien_BEA={"misc_bea": "dòng 140 (quy đổi + khác)", "crop_bea": "dòng 60 (thu tiền cây trồng)"}[y], he_so_tren_boi_thuong=f.params["ind_k"],
                      se_cum_bang=f.bse["ind_k"], p=f.pvalues["ind_k"], n=int(f.nobs), y_tb_nghin_usd=float(m[y].mean()), boi_thuong_tb_nghin_usd=float(m.ind_k.mean())))
Bt = pd.DataFrame(rowsB); Bt.to_csv(OUT / "R3_bea_check.csv", index=False); print(Bt.round(4).to_string())

# ---------------------------------------------------------------- (C) quy đổi cận AR của C1 ra USD
pt = pd.read_csv(HERE.parent / "rq3_v5_posthoc/out/step3_passthrough.csv"); ar = pt[pt.C == "C1"].AR90_luoi_1.iloc[0]
b_lo = float(ar.strip("[]").split(";")[0])
FW = MNT / "_drive_latest/full_obs_2005_25_tmax30/PHASE2/phase2_footprint_weights_lag1.parquet"; assert_local(FW, PHASE1)
fw = pd.read_parquet(FW, columns=["analysis_year", "idrssd", "county_fips", "deposit_weight_l1"]); fw = fw[(fw.deposit_weight_l1 > 0) & fw.analysis_year.between(2006, 2019)]
fw["idrssd"] = fw.idrssd.astype(str)
P1 = pd.read_parquet(PHASE1, columns=["idrssd", "year", "farmland_loans_kusd", "ag_production_loans_kusd", "total_loans_kusd"]); P1["idrssd"] = P1.idrssd.astype(str)
P1["AG"] = P1.farmland_loans_kusd + P1.ag_production_loans_kusd; P1["year"] = P1.year + 1                  # dư nợ NN t−1, gắn vào năm t
x = fw.merge(P1[["idrssd", "year", "AG", "total_loans_kusd"]], left_on=["idrssd", "analysis_year"], right_on=["idrssd", "year"], how="inner")
x["AGc"] = x.deposit_weight_l1 * x.AG
Ac = x.groupby(["county_fips", "analysis_year"]).AGc.sum().rename("A_c")
crop = cp.assign(county_fips=cp.fips).set_index(["county_fips", "year"]).crop.rename("crop_c"); crop.index.names = ["county_fips", "analysis_year"]
x = x.join(Ac, on=["county_fips", "analysis_year"]).join(crop, on=["county_fips", "analysis_year"])
x["k_part"] = x.deposit_weight_l1 * x.crop_c / x.A_c.where(x.A_c > 0)
kb = x.groupby(["idrssd", "analysis_year"]).agg(k=("k_part", "sum"), AG=("AG", "first"), TL=("total_loans_kusd", "first"), wcov=("deposit_weight_l1", "sum"))
kb["FS"] = kb.AG / kb.TL.where(kb.TL > 0); sel = kb[kb.FS.between(0.20, 0.30) & (kb.wcov > 0.99)]
k_med, k_p25, k_p75 = sel.k.median(), sel.k.quantile(.25), sel.k.quantile(.75)
nat_k = cp[cp.year.between(2006, 2019)].groupby("year").crop.sum().mean() / P1[P1.year.between(2006, 2019)].groupby("year").AG.sum().mean()
L = 0.10; dR = -np.log(1 - L)
usd = lambda k: 10 * abs(b_lo) * dR / (L * k)                                  # USD NCO thêm trên 100 USD doanh thu mất; không phụ thuộc FS (xem docstring)
Ct = pd.DataFrame([dict(kich_ban=lab, k_doanh_thu_tren_1USD_du_no_NN=k, USD_NCO_tren_100USD_doanh_thu_mat=usd(k)) for lab, k in
                   (("k trung vị, NH FS 20–30% (chỉ tính dư nợ NH cộng đồng trong hạt → k cao, cận dưới của USD)", k_med),
                    ("k phân vị 25%", k_p25), ("k phân vị 75%", k_p75), ("k toàn quốc: doanh thu trồng trọt / dư nợ NN của NH cộng đồng", nat_k),
                    ("k = 1 (minh hoạ)", 1.0), ("k = 0,5 (minh hoạ)", 0.5))])
Ct["b_AR_canduoi"] = b_lo; Ct["so_NH_nam_FS20_30"] = len(sel)
Ct.to_csv(OUT / "R3_usd_conversion.csv", index=False); print(Ct.round(4).to_string())
