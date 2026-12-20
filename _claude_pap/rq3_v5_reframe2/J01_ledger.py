"""J01 (LÀM SAU, 18/12/2026): tỷ lệ bù ρ = β_I / (−β_R) từ hệ chung, cùng hoán vị (như R3), cho 3 cửa sổ cộng dồn (t; t..t+1; t..t+2),
cân theo doanh thu gốc / không cân, bồi thường hạn–nhiệt–gió nóng (mã 11, 12, 62) / mọi nguyên nhân.
Mẫu CHUNG cho cả 3 cửa sổ: năm sốc 2006–2020 (cần t+2 ≤ 2022), đủ R, I ở t, t+1, t+2 (để so sánh cửa sổ không lẫn đổi mẫu); kèm dòng đối chiếu
mẫu R3 (t..t+1, 2006–2021). Hoán vị: derangement năm 2006–2020 (mẫu chung) hoặc 2006–2021 (đối chiếu), seed 20261115, R = 1000.
Quy ước dấu: β_R < 0 khi nhiệt làm doanh thu giảm; ρ > 0 nghĩa là bồi thường bù một phần. Báo corr(β*_I, β*_R) và corr(β*_I, −β*_R) = −corr(β*_I, β*_R).
Đơn vị nhiệt hạt: "σ thô hạt" = cột heat của county_panel (GDD>29 / 232,7 ngày–độ); "σ phần dư" = SD của heat sau FE hạt + division×năm + mưa
(cân hoặc không, như hồi quy). ρ không phụ thuộc đơn vị nhiệt. Ghi out/J01/."""
import sys
from pathlib import Path
import numpy as np, pandas as pd, scipy.sparse as sp
HERE = Path(__file__).resolve().parent; OUTD = HERE / "out/J01"; OUTD.mkdir(parents=True, exist_ok=True)
from rf2 import R3, pis, assert_local
COUNTY = HERE.parent / "out/county_panel.parquet"; assert_local(COUNTY)

b = pd.read_parquet(COUNTY); b = b[b.year.between(2006, 2022)].copy(); b["fips"] = b.fips.astype(str)
has = b.has_col.astype("boolean").fillna(False).astype(bool); base_usd = b.base_crop_kusd.where(b.base_crop_kusd > 0) * 1000.0
b["R"] = b.crop * 1000.0 / base_usd; b["I_hd"] = (b.indem_hd_main / base_usd).where(has); b["I_all"] = (b.indem_total / base_usd).where(has); b["w_base"] = base_usd
b = b.sort_values(["fips", "year"]).reset_index(drop=True)
for k in (1, 2):
    ok = b.groupby("fips").year.shift(-k) == b.year + k
    for c in ("R", "I_hd", "I_all"): b[f"{c}_l{k}"] = b.groupby("fips")[c].shift(-k).where(ok)
H = b.pivot(index="fips", columns="year", values="heat")


def fwl(s, w):
    w = np.ones(len(s)) if w is None else s[w].to_numpy(float)
    g = pd.factorize(s.fips)[0]; ng = g.max() + 1; sw = np.bincount(g, weights=w, minlength=ng)
    D = sp.csr_matrix((np.ones(len(s)), (np.arange(len(s)), g)), shape=(len(s), ng))
    within = lambda M: np.asarray(M, float) - D @ ((D.T @ (w[:, None] * np.asarray(M, float))) / sw[:, None])
    dy = pd.factorize(s.division + "_" + s.year.astype(str))[0]; F = np.zeros((len(s), dy.max() + 1)); F[np.arange(len(s)), dy] = 1
    F = np.column_stack([F, s[R3.RAIN].to_numpy(float)]); r = np.sqrt(w)
    U, sv, _ = np.linalg.svd(r[:, None] * within(F), full_matrices=False); Q = U[:, sv > sv[0] * 1e-11]
    def res(M): Z = r[:, None] * within(M); return Z - Q @ (Q.T @ Z)
    return res, w


def fieller(bI, bR, bIp, bRp, alpha, grid=np.round(np.arange(-1.0, 4.0001, 0.0025), 4)):
    p = np.array([(1 + np.sum(np.abs(bIp + r * bRp) >= abs(bI + r * bR))) / (1 + len(bRp)) for r in grid]); acc = grid[p > alpha]
    if acc.size == 0: return np.nan, np.nan, "rỗng"
    segs = np.split(acc, np.where(np.diff(acc) > 0.0026)[0] + 1)
    note = ("hợp của %d đoạn" % len(segs) if len(segs) > 1 else "") + (" chạm biên lưới" if np.isclose(acc[0], grid[0]) or np.isclose(acc[-1], grid[-1]) else "")
    return acc[0], acc[-1], note.strip()


def run(sample_lab, s, years, wins):
    yrs = s.year.to_numpy(); fi = s.fips.to_numpy(); cols = list(H.columns); Hs = H.loc[fi].to_numpy()
    P = pis(20261115, 1000, years); rows = []
    for wname, wcol in (("cân theo doanh thu gốc", "w_base"), ("không cân", None)):
        res, w = fwl(s, wcol)
        Y = {}
        for lab, k in wins:
            for c in ("R", "I_hd", "I_all"): Y[(lab, c)] = s[[c] + [f"{c}_l{j}" for j in range(1, k + 1)]].sum(axis=1, min_count=k + 1).to_numpy(float)
        keys = list(Y); Ey = res(np.column_stack([Y[k] for k in keys]))
        eh = res(s[["heat"]].to_numpy(float))[:, 0]; bo = (eh @ Ey) / (eh @ eh)
        bp = []
        for i in range(0, len(P), 100):
            hm = np.column_stack([Hs[np.arange(len(s)), [cols.index(pm[t]) for t in yrs]] for pm in P[i:i + 100]]); Eh = res(hm)
            bp.append((Eh.T @ Ey) / (Eh ** 2).sum(0)[:, None])
        bp = np.vstack(bp); j = {k: i for i, k in enumerate(keys)}
        sd_res = float(np.sqrt(np.sum(eh ** 2) / np.sum(w)))                            # SD phần dư của heat (σ thô hạt), cân như hồi quy
        for lab, k in wins:
            bR, bRp = bo[j[(lab, "R")]], bp[:, j[(lab, "R")]]
            for nm, lbl in (("I_hd", "hạn–nhiệt–gió nóng"), ("I_all", "mọi nguyên nhân")):
                bI, bIp = bo[j[(lab, nm)]], bp[:, j[(lab, nm)]]; rho = bI / -bR
                l90, h90, n90 = fieller(bI, bR, bIp, bRp, 0.10); l95, h95, n95 = fieller(bI, bR, bIp, bRp, 0.05)
                rows.append(dict(mau=sample_lab, trong_so=wname, cua_so=lab, boi_thuong=lbl, n=len(s), so_hat=s.fips.nunique(),
                                 beta_R_moi_sigma_tho=bR, beta_R_moi_sigma_phan_du=bR * sd_res, p_R=(1 + np.sum(np.abs(bRp) >= abs(bR))) / (1 + len(bRp)),
                                 beta_I_moi_sigma_tho=bI, beta_I_moi_sigma_phan_du=bI * sd_res, p_I=(1 + np.sum(np.abs(bIp) >= abs(bI))) / (1 + len(bIp)),
                                 rho=rho, ci90_lo=l90, ci90_hi=h90, do_rong_ci90=h90 - l90, ghi_chu_ci90=n90, ci95_lo=l95, ci95_hi=h95, do_rong_ci95=h95 - l95, ghi_chu_ci95=n95,
                                 corr_bI_bR=float(np.corrcoef(bIp, bRp)[0, 1]), corr_bI_tru_bR=float(np.corrcoef(bIp, -bRp)[0, 1]),
                                 sd_phan_du_heat_hat_sigma_tho=sd_res, sd_tho_heat=float(np.sqrt(np.average((s.heat - np.average(s.heat, weights=w)) ** 2, weights=w))),
                                 sd_perm_R=float(bRp.std(ddof=1)), F_hoan_vi_first_stage=float((bR / bRp.std(ddof=1)) ** 2)))
    return rows


WINS = [("t", 0), ("t..t+1", 1), ("t..t+2", 2)]
need = ["R", "I_hd", "I_all"] + [f"{c}_l{k}" for c in ("R", "I_hd", "I_all") for k in (1, 2)]
sc = b.dropna(subset=need + ["heat", "ppt_season_z", "lat"]); sc = sc[sc.year <= 2020].reset_index(drop=True)
rows = run("chung 2006–2020", sc, range(2006, 2021), WINS)
need1 = ["R", "I_hd", "I_all"] + [f"{c}_l1" for c in ("R", "I_hd", "I_all")]
s1 = b.dropna(subset=need1 + ["heat", "ppt_season_z", "lat"]); s1 = s1[s1.year <= 2021].reset_index(drop=True)
rows += run("đối chiếu R3-gần (2006–2021, không cần t+2)", s1, range(2006, 2022), [("t..t+1", 1)])
T = pd.DataFrame(rows); T.to_csv(OUTD / "J01_offset_windows.csv", index=False)
pd.set_option("display.width", 300); pd.set_option("display.max_columns", 40)
print(T[["mau", "trong_so", "cua_so", "boi_thuong", "n", "beta_R_moi_sigma_tho", "beta_R_moi_sigma_phan_du", "beta_I_moi_sigma_tho", "rho", "ci90_lo", "ci90_hi",
         "do_rong_ci90", "ci95_lo", "ci95_hi", "do_rong_ci95", "ghi_chu_ci95", "corr_bI_bR", "sd_phan_du_heat_hat_sigma_tho", "F_hoan_vi_first_stage"]].round(4).to_string())
