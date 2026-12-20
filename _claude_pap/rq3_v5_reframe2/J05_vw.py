"""J05 (LÀM SAU, 18/12/2026): kiểu Vollmar & Wening — NPL_t / dư nợ_{t−1} theo số ngày Tmax > 30°C năm t−1 ở hạt trụ sở, FE ngân hàng + năm;
rồi đổi từng bước: (S1) FE division×năm; (S2) nhiệt footprint; (S3) bỏ 2008–2011; (S4) thêm × FS10. Hoán vị năm thời tiết (t−1 → π(t−1)),
derangement 2006–2023, seed v3, R = 1000. Không kiểm soát nào khác (như S0). NPL = npl_amount_kusd của phase1 (quá hạn ≥ 90 ngày + ngừng dồn tích; 2005–16 cộng thành phần, từ 2017 số tổng báo — FE năm hấp thụ bước đổi),
điểm % tổng dư nợ t−1, winsor 1%/99%. Nhiệt: days_gt30_year (heat_county_year), số ngày thô; hệ số báo theo 10 ngày và theo 1 SD phần dư.
Mẫu: hàng của panel_v3 (ngân hàng cộng đồng có nhiệt), năm 2007–2024, đủ NPL, FS10, nhiệt hạt trụ sở. Ghi out/J05/."""
import numpy as np, pandas as pd
from rf2 import R3, panel, WG, pis, OUT, PHASE1, MNT, assert_local, PANEL
OUTD = OUT / "J05"; OUTD.mkdir(exist_ok=True)
B = panel(); W, G, yrs, sd = WG()
h = pd.read_parquet(MNT / "_claude_eda/out/tab/heat_county_year.parquet", columns=["county_fips", "year", "days_gt30_year"])
cty = np.sort(h.county_fips.unique()); D30 = h.pivot(index="county_fips", columns="year", values="days_gt30_year").reindex(index=cty, columns=yrs).to_numpy()
ex = pd.read_parquet(PANEL, columns=["idrssd", "year", "hq_county_fips_l1"]); assert (ex.year.to_numpy() == B.year.to_numpy()).all()
hq = ex.hq_county_fips_l1.astype(str).str.zfill(5).to_numpy(); ci = pd.Series(np.arange(len(cty)), index=cty).reindex(hq).to_numpy()
P = pd.read_parquet(PHASE1, columns=["idrssd", "year", "npl_amount_kusd", "total_loans_kusd"]); P["idrssd"] = P.idrssd.astype(str)   # NPL đủ 2005–2025 (thành phần đến 2016, tổng báo từ 2017)
P = P.drop_duplicates(["idrssd", "year"]).set_index(["idrssd", "year"])
ids, yr = B.idrssd.astype(str).to_numpy(), B.year.to_numpy()
cur = P.reindex(pd.MultiIndex.from_arrays([ids, yr])).reset_index(drop=True); lag = P.reindex(pd.MultiIndex.from_arrays([ids, yr - 1])).reset_index(drop=True)
npl = 100 * cur.npl_amount_kusd / lag.total_loans_kusd.where(lag.total_loans_kusd > 0)
Bx = B.assign(NPL=npl.to_numpy(), ci=ci)
ok = Bx.year.between(2007, 2024) & Bx.NPL.notna() & Bx.FS10.notna() & ~np.isnan(Bx.ci)
s0 = Bx[ok].copy(); lo, hi = s0.NPL.quantile([.01, .99]); s0["NPL"] = s0.NPL.clip(lo, hi)
col = lambda t: np.searchsorted(yrs, t)


def hq_heat(s, pm):  return D30[s.ci.astype(int).to_numpy(), col(np.array([pm[t - 1] for t in s.year]))]
def fp_heat(s, pm):
    out = np.empty(len(s)); rows = s.index.to_numpy(); y = s.year.to_numpy()
    for t in np.unique(y):
        sel = np.where(y == t)[0]; g = D30[:, col(pm[t - 1])]; out[sel] = W[rows[sel]] @ np.nan_to_num(g)
    return out


def fit(s, fe, heatf, fs, R=1000):
    g = pd.factorize(s.idrssd)[0]; ng = g.max() + 1; cnt = np.bincount(g, minlength=ng)
    within = lambda A: A - np.column_stack([np.bincount(g, weights=A[:, j], minlength=ng) / cnt for j in range(A.shape[1])])[g]
    key = s.year.astype(str) if fe == "năm" else s.division + "_" + s.year.astype(str)
    dy = pd.factorize(key)[0]; F = np.zeros((len(s), dy.max() + 1)); F[np.arange(len(s)), dy] = 1
    U, sv, _ = np.linalg.svd(within(F), full_matrices=False); Q = U[:, sv > sv[0] * 1e-11]
    res = lambda A: (lambda Z: Z - Q @ (Q.T @ Z))(within(np.asarray(A, float)))
    yt = res(s[["NPL"]].to_numpy())[:, 0]; fsv = s.FS10.to_numpy()
    def X(hv): return np.column_stack([hv * fsv, hv]) if fs else hv[:, None]
    def est(hv):
        Xt = res(X(hv)); b = np.linalg.lstsq(Xt, yt, rcond=None)[0]; return b, 1.0 / np.linalg.inv(Xt.T @ Xt)[0, 0]
    ident = {t: t for t in range(2005, 2025)}; h0 = heatf(s, ident); bo, rss0 = est(h0)
    sres = float(res(h0[:, None])[:, 0].std())
    bp, rp = [], []
    for pm in pis(R3.CONFIG["SEED_V3"], R, range(2006, 2024)):
        b, r = est(heatf(s, pm)); bp.append(b); rp.append(r)
    bp = np.array(bp); kap = R3.kappa_of(dict(obs_rss=rss0, perm_rss=rp)); out = []
    for j, nm in enumerate(["nhiệt×FS10", "nhiệt"] if fs else ["nhiệt"]):
        r = R3.stat_row(nm, float(bo[j]), bp[:, j], kap)
        out.append(dict(he_so=nm, beta_moi_ngay=bo[j], beta_moi_10_ngay=10 * bo[j], beta_moi_SD_phan_du=bo[j] * sres, sd_perm_moi_ngay=r["sd_perm"], kappa=kap,
                        ci90_moi_10_ngay=f"[{10 * r['ci90_lo']:.4f}; {10 * r['ci90_hi']:.4f}]", p_RI=r["p_RI"], TB_hoan_vi_moi_ngay=r["mean_perm"],
                        n=len(s), NH=s.idrssd.nunique(), SD_phan_du_ngay=sres, SD_tho_ngay=float(h0.std()), TB_ngay=float(h0.mean())))
    return out


steps = [("S0 kiểu V&W: FE NH + năm, hạt trụ sở", "năm", hq_heat, False, None),
         ("S1 FE division×năm", "div", hq_heat, False, None),
         ("S2 + nhiệt footprint", "div", fp_heat, False, None),
         ("S3 + bỏ 2008–2011", "div", fp_heat, False, (2008, 2011)),
         ("S4 + × FS10 (bỏ 2008–2011)", "div", fp_heat, True, (2008, 2011)),
         ("S4b × FS10, giữ 2008–2011", "div", fp_heat, True, None),
         ("S0b kiểu V&W bỏ 2008–2011 (hạt trụ sở, FE năm)", "năm", hq_heat, False, (2008, 2011))]
if __name__ == "__main__":                                                           # (khối main thêm sau lần chạy; không đổi phép tính)
    rows = []
    for lab, fe, hf, fs, drop in steps:
        s = s0 if drop is None else s0[~s0.year.between(*drop)]
        for r in fit(s, fe, hf, fs): rows.append(dict(buoc=lab, **r))
        print(lab, "xong", flush=True)
    T = pd.DataFrame(rows); T.to_csv(OUTD / "J05_vw_steps.csv", index=False)
    pd.set_option("display.width", 280); print(T.round(5).to_string())
    print("NPL TB / SD (điểm % dư nợ t−1):", round(float(s0.NPL.mean()), 3), round(float(s0.NPL.std()), 3))
