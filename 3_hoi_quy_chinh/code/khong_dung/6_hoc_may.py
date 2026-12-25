"""Bước 6 — KIỂM TOÁN THIẾT KẾ HỌC MÁY (thiết kế F, ngoài quy tắc ĐI/DỪNG). Rừng ngẫu nhiên kiểu R-learner tìm nhóm ngân hàng "dễ tổn thương vì nóng", kiểm bằng BLP và GATES như tài liệu thường làm.
Dưới thời tiết tráo thì KHÔNG có nhóm nào cả. Vậy mô hình báo "có nhóm" bao nhiêu lần? Cần scikit-learn. Siêu tham số cố định trước, không tinh chỉnh."""
import sys
import numpy as np, pandas as pd
from fa_core import *
RF = dict(n_estimators=100, min_samples_leaf=300, max_features=.6, max_samples=.3, n_jobs=int(os.environ.get("NJ", "4")), random_state=20261222)


def ols_t(X, y, cl):
    V = np.linalg.inv(X.T @ X); b = V @ X.T @ y; u = y - X @ b; G = cl.max() + 1; S = np.column_stack([np.bincount(cl, X[:, j] * u, G) for j in range(X.shape[1])]); return b, V @ (S.T @ S) @ V * G / (G - 1)


def main():
    guard_plan()
    try: from sklearn.ensemble import RandomForestRegressor; from sklearn.model_selection import GroupKFold
    except ImportError: log("BỎ QUA bước 6: chưa có scikit-learn (python3 -m pip install scikit-learn)"); return
    M = Main(); R = min(200, R_PERM); s = M.B[M.B.year.between(2007, 2024)].dropna(subset=["NCOc_h0", "heat", "ppt_season_z"] + CTRL + LIN).copy(); yr = s.year.to_numpy(); W = np.nan_to_num(M.G[:, :25]).mean(1); s["nen"] = (M.W[s.index.to_numpy()] @ W) / M.sd; s["nen"] = s.groupby("idrssd").nen.transform("mean")
    ab = Absorb(s.idrssd, s.div_year, np.column_stack([s[RAIN + CTRL].to_numpy(float), year_x(yr, [s[m].to_numpy(float) for m in LIN])])); Y = ab.resid(winsor(s.NCOc_h0)); X = s[LIN + ["nen"]].to_numpy(float); hf = M.fp(s); cl = {"cụm ngân hàng": ab.g, "cụm bang": pd.factorize(s.hq_state)[0]}; folds = list(GroupKFold(5).split(X, groups=ab.g)); rows = []
    for i, pm in enumerate([IDENT] + pis(SEED_MAIN, R, range(2007, 2025))):
        T = ab.resid(hf(pm)); ok = np.abs(T) > 1e-6; z = np.where(ok, Y / np.where(ok, T, 1), 0); w = T ** 2 * ok; tau = np.zeros(len(Y))
        for tr, te in folds: tau[te] = RandomForestRegressor(**RF).fit(X[tr], z[tr], sample_weight=w[tr]).predict(X[te])
        q = np.searchsorted(np.quantile(tau, [.2, .4, .6, .8]), tau); D = np.column_stack([T * (q == j) for j in range(5)]); r = dict(lan=i, that=i == 0)
        for nm, c in cl.items():
            b, V = ols_t(np.column_stack([T, T * (tau - tau.mean())]), Y, c); g, Vg = ols_t(D, Y, c); a = np.array([-1, 0, 0, 0, 1.]); r.update({f"t_BLP_{nm}": b[1] / np.sqrt(V[1, 1]), f"t_GATES_{nm}": (a @ g) / np.sqrt(a @ Vg @ a), f"t_trung_binh_{nm}": b[0] / np.sqrt(V[0, 0])})
        rows.append(r)
        if i % 20 == 0: save("S6_hoc_may.csv", pd.DataFrame(rows)); log(f"học máy: {i}/{R}")
    d = pd.DataFrame(rows); save("S6_hoc_may.csv", d); p = d[~d.that]; out = []
    for c in [c for c in d if c.startswith("t_")]: k = int((p[c].abs() > 1.96).sum()); lo, hi = cp_interval(k, len(p)); out.append(dict(phep_thu=c[2:].replace("_", " "), ty_le_bao_dong_gia=k / len(p), ci95_lo=lo, ci95_hi=hi, t_that=float(d[c].iloc[0]), p_trao=float((1 + (p[c].abs() >= abs(d[c].iloc[0])).sum()) / (1 + len(p)))))
    save("S6_tom_tat.csv", pd.DataFrame(out)); log("\n" + pd.DataFrame(out).round(3).to_string())


if __name__ == "__main__": main()
