"""J05b (LÀM SAU, 18/12/2026): cùng các bước S0–S3 của J05 nhưng suy luận bằng SE cụm (ngân hàng; bang trụ sở) trên hồi quy FWL — cách
thường dùng trong tài liệu (để biết hệ số 'mất ý nghĩa' ở bước nào dưới SE cụm, so với p hoán vị của J05). Ghi out/J05/J05b_cluster.csv."""
import numpy as np, pandas as pd
import J05_vw as J                                                                   # dựng lại đúng mẫu, nhiệt, NPL của J05 (không chạy lại hoán vị)
from rf2 import OUT


def fwl_fit(s, fe, hv):
    g = pd.factorize(s.idrssd)[0]; ng = g.max() + 1; cnt = np.bincount(g, minlength=ng)
    within = lambda A: A - np.column_stack([np.bincount(g, weights=A[:, j], minlength=ng) / cnt for j in range(A.shape[1])])[g]
    key = s.year.astype(str) if fe == "năm" else s.division + "_" + s.year.astype(str)
    dy = pd.factorize(key)[0]; F = np.zeros((len(s), dy.max() + 1)); F[np.arange(len(s)), dy] = 1
    U, sv, _ = np.linalg.svd(within(F), full_matrices=False); Q = U[:, sv > sv[0] * 1e-11]
    res = lambda A: (lambda Z: Z - Q @ (Q.T @ Z))(within(np.asarray(A, float)))
    y = res(s[["NPL"]].to_numpy())[:, 0]; x = res(hv[:, None])[:, 0]; b = (x @ y) / (x @ x); u = y - b * x
    out = {"beta_moi_10_ngay": 10 * b}
    for lab, cl in (("NH", s.idrssd.to_numpy()), ("bang", s.hq_state.to_numpy())):
        c = pd.factorize(cl)[0]; G = c.max() + 1; sc = np.bincount(c, weights=x * u, minlength=G)
        v = (sc @ sc) / (x @ x) ** 2 * G / (G - 1); se = np.sqrt(v)
        out[f"se_cum_{lab}_moi_10_ngay"] = 10 * se; out[f"p_cum_{lab}"] = float(2 * (1 - __import__("scipy").stats.norm.cdf(abs(b / se))))
    return out


rows = []
for lab, fe, hf, fs, drop in J.steps:
    if fs: continue
    s = J.s0 if drop is None else J.s0[~J.s0.year.between(*drop)]
    rows.append(dict(buoc=lab, n=len(s), **fwl_fit(s, fe, hf(s, {t: t for t in range(2005, 2025)}))))
T = pd.DataFrame(rows); T.to_csv(OUT / "J05/J05b_cluster.csv", index=False); pd.set_option("display.width", 250); print(T.round(4).to_string())
