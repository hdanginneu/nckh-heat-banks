"""K4 (LÀM SAU, KHÁM PHÁ, 18/12/2026): tác động dị biệt (CATE) của nhiệt lên tăng trưởng vay SX NN (RCON1590, h0) và NCO (C1, cộng dồn 7 năm)
bằng DML viết với scikit-learn (econml KHÔNG cài được: PyPI bị lỗi xác minh SSL trong sandbox; không vượt sandbox để cài vào môi trường chung).
Cách làm:
 1. Khử FE như v4 (FWL chính xác): Ỹ, T̃ = phần dư sau FE ngân hàng + division×năm + mưa + kiểm soát t−1 + năm×{FS10, z}; T = H (σ thô).
    Đặc trưng X là hằng số theo ngân hàng (đo trước kỳ) nên E[T̃ | X] = 0 đúng trong mẫu (T̃ có TB 0 trong từng ngân hàng).
 2. R-learner: τ(X) = argmin Σ (Ỹ − τ(X)·T̃)² ⇔ hồi quy Ỹ/T̃ lên X với trọng số T̃²; rừng ngẫu nhiên (sklearn), cross-fitting 5 phần theo ngân hàng.
 3. Báo: ATE (PLR); CATE TB theo tam phân vị của từng đặc trưng; GATES (Ỹ trên T̃×1{ngũ phân vị τ̂}); BLP (Chernozhukov–Demirer–Duflo–Fernández-Val):
    Ỹ = α·T̃ + β·T̃·(τ̂ − τ̄) với τ̂ ngoài phần, SE cụm theo ngân hàng và theo division×năm; β > 0 ⇒ có dị biệt, β ≈ 1 ⇒ τ̂ hiệu chỉnh tốt;
    phân phối của β dưới 20 hoán vị năm thời tiết (giả dược) để so; độ quan trọng biến (giảm R-loss khi hoán vị một biến, trên phần ngoài).
 4. So với τ tuyến tính của v4: β1 + β2·FS10 + γ·z.
X: FS10 (FarmShare_pre/10 điểm %), lnTA0 (log tổng tài sản năm đầu), T1A0 (Tier 1/TS năm đầu, %), LIQ0 (thanh khoản năm đầu, %),
   sh75 (độ phủ bảo hiểm ≥ 75% của footprint, 2001–05), CLIM (khí hậu nền footprint 1981–2005, σ thô). Ghi out/K4/."""
import sys, json
import numpy as np, pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import GroupKFold
from rf3 import R3, panel, WG, D5, frame_multi, pis, OUT, PHASE1, SEED, YP
sys.path.insert(0, str(OUT.parents[1] / "rq3_v5_reframe2"))
from J04_J06_jobs import build4                                                                 # noqa: E402
from K23_hetero import groups                                                                   # noqa: E402
OUTD = OUT / "K4"; OUTD.mkdir(exist_ok=True)
FEAT = ["FS10", "lnTA0", "T1A0", "LIQ0", "sh75", "CLIM"]
RF = dict(n_estimators=300, min_samples_leaf=800, max_features=0.6, n_jobs=4, random_state=20261218)


def features(B):
    p = pd.read_parquet(PHASE1, columns=["idrssd", "year", "total_assets_kusd", "tier1_capital_kusd", "liquidity_ratio"]); p["idrssd"] = p.idrssd.astype(str)
    first = B.sort_values("year").drop_duplicates("idrssd")[["idrssd", "year"]].assign(idrssd=lambda d: d.idrssd.astype(str))
    f = first.merge(p.assign(year=p.year + 1), on=["idrssd", "year"], how="left").set_index("idrssd")          # giá trị năm t−1 của năm đầu
    G, _ = groups(); W, Gm, yrs, sd = WG(); i0, i1 = list(yrs).index(1981), list(yrs).index(2005)
    clim = np.asarray(W @ np.nan_to_num(Gm[:, i0:i1 + 1]).mean(1)) / sd
    X = pd.DataFrame(dict(FS10=B.FS10.to_numpy(), lnTA0=np.log(B.idrssd.astype(str).map(f.total_assets_kusd)).to_numpy(),
                          T1A0=(100 * B.idrssd.astype(str).map(f.tier1_capital_kusd / f.total_assets_kusd)).to_numpy(),
                          LIQ0=(100 * B.idrssd.astype(str).map(f.liquidity_ratio)).to_numpy(), sh75=G.sh75.to_numpy(), CLIM=clim), index=B.index)
    X["CLIM"] = X.groupby(B.idrssd.to_numpy()).CLIM.transform("mean")                                           # TB theo ngân hàng: mọi X cố định theo NH
    return X


def residualize(Bx, y, h, X):
    s0, _ = frame_multi(Bx, [y], h); keep = s0.index.intersection(X.dropna().index)
    s, Y = frame_multi(Bx, [y], h, rows=keep)                                                # winsor lại trên mẫu có đủ X
    D = D5(s, Y); H = Bx.loc[D.rows, "heat"].to_numpy(float)
    Tt = D.resid(D.within(H[:, None]))[:, 0]; Yt = D.Yt[:, 0]
    dy = s.reset_index().div_year.to_numpy()
    return s, D, Yt, Tt, X.loc[D.rows].to_numpy(float), dy


def crossfit(Yt, Tt, Xm, groups_, rf=RF, seed=0):
    tau = np.zeros(len(Yt)); ok = np.abs(Tt) > 1e-9
    z = np.where(ok, Yt / np.where(ok, Tt, 1), 0.0); w = Tt ** 2
    for tr, te in GroupKFold(n_splits=5).split(Xm, groups=groups_):
        m = RandomForestRegressor(**{**rf, "random_state": rf["random_state"] + seed}).fit(Xm[tr], z[tr], sample_weight=w[tr]); tau[te] = m.predict(Xm[te])
    return tau


def cl_se(Xd, u, cl):
    """SE cụm (sandwich) cho OLS không chặn với ma trận Xd (n×k)."""
    A = np.linalg.inv(Xd.T @ Xd); c = pd.factorize(cl)[0]; G = c.max() + 1
    S = np.zeros((G, Xd.shape[1]))
    for j in range(Xd.shape[1]): S[:, j] = np.bincount(c, weights=Xd[:, j] * u, minlength=G)
    V = A @ (S.T @ S) @ A * G / (G - 1); return np.sqrt(np.diag(V))


def blp(Yt, Tt, tau):
    Xd = np.column_stack([Tt, Tt * (tau - tau.mean())]); b = np.linalg.lstsq(Xd, Yt, rcond=None)[0]; return b, Yt - Xd @ b, Xd


def analyse(lab, Bx, y, h, X, B):
    s, D, Yt, Tt, Xm, dy = residualize(Bx, y, h, X); bank = s.idrssd.to_numpy()
    ate = float(Tt @ Yt / (Tt @ Tt))
    tau = crossfit(Yt, Tt, Xm, bank)
    b, u, Xd = blp(Yt, Tt, tau); se_b, se_dy = cl_se(Xd, u, bank), cl_se(Xd, u, dy)
    # GATES theo ngũ phân vị τ̂ (ngoài phần)
    q = pd.qcut(tau, 5, labels=False, duplicates="drop"); ks = np.unique(q)
    Xg = np.column_stack([Tt * (q == k) for k in ks]); bg = np.linalg.lstsq(Xg, Yt, rcond=None)[0]; seg = cl_se(Xg, Yt - Xg @ bg, dy)
    gates = [dict(ngu_phan_vi=int(k), tau_hat_TB=float(tau[q == k].mean()), GATES=float(bg[i]), se_cum_div_nam=float(seg[i])) for i, k in enumerate(ks)]
    # CATE TB theo tam phân vị của từng đặc trưng; và hiệu ứng nhóm trực tiếp (Ỹ trên T̃×1{tam phân vị})
    cg = []
    for j, f in enumerate(FEAT):
        t3 = pd.qcut(pd.Series(Xm[:, j]).rank(method="first"), 3, labels=False).to_numpy()
        Xg = np.column_stack([Tt * (t3 == k) for k in range(3)]); bg = np.linalg.lstsq(Xg, Yt, rcond=None)[0]; seg = cl_se(Xg, Yt - Xg @ bg, dy)
        for k in range(3):
            cg.append(dict(dac_trung=f, tam_phan_vi=k, gia_tri_TB=float(Xm[t3 == k, j].mean()), CATE_rung_TB=float(tau[t3 == k].mean()),
                           hieu_ung_nhom_truc_tiep=float(bg[k]), se_cum_div_nam=float(seg[k])))
    # độ quan trọng: tăng R-loss ngoài phần khi hoán vị một đặc trưng (dùng mô hình fit trên phần khác)
    rng = np.random.default_rng(1); imp = {f: 0.0 for f in FEAT}; base = 0.0
    for tr, te in GroupKFold(n_splits=5).split(Xm, groups=bank):
        ok = np.abs(Tt[tr]) > 1e-9; z = np.where(ok, Yt[tr] / np.where(ok, Tt[tr], 1), 0)
        m = RandomForestRegressor(**RF).fit(Xm[tr], z, sample_weight=Tt[tr] ** 2)
        L0 = np.sum((Yt[te] - m.predict(Xm[te]) * Tt[te]) ** 2); base += L0
        for j, f in enumerate(FEAT):
            Xp = Xm[te].copy(); Xp[:, j] = rng.permutation(Xp[:, j]); imp[f] += np.sum((Yt[te] - m.predict(Xp) * Tt[te]) ** 2) - L0
    imp = {f: v / base for f, v in imp.items()}
    # β của BLP dưới 20 hoán vị năm thời tiết (giả dược): T̃* từ nhiệt hoán vị, toàn bộ quy trình chạy lại với rừng nhỏ hơn
    W, Gm, yrs, sd = WG(); pb = []
    for i, pm in enumerate(pis(SEED, 20, YP)):
        Hp = R3.perm_heat(W, Gm, yrs, sd, D.rows, D.year, pm); Tp = D.resid(D.within(Hp[:, None]))[:, 0]
        tp = crossfit(Yt, Tp, Xm, bank, rf={**RF, "n_estimators": 100}, seed=i + 1); bpm, _, _ = blp(Yt, Tp, tp); pb.append(bpm)
    pb = np.array(pb)
    # τ tuyến tính v4 (β1 + β2·FS10 + γ·z) trên cùng mẫu để so
    bo, Vo = D.fit_batch([[Bx.loc[D.rows, "heat"].to_numpy(float)]]); bb = bo[0][:, 0]
    tau_lin = bb[4] + bb[0] * D.M[:, 0] + bb[1] * D.M[:, 1] + bb[2] * D.M[:, 2] + bb[3] * D.M[:, 3]
    res = dict(outcome=lab, n=len(s), NH=int(len(np.unique(bank))), ATE_PLR=ate, ATE_rung=float(tau.mean()), sd_tau_hat=float(tau.std()),
               BLP_alpha=float(b[0]), BLP_beta=float(b[1]), se_cum_NH=[float(v) for v in se_b], se_cum_div_nam=[float(v) for v in se_dy],
               BLP_beta_gia_duoc_TB=float(pb[:, 1].mean()), BLP_beta_gia_duoc_SD=float(pb[:, 1].std()),
               ty_le_gia_duoc_beta_ge_thuc=float(np.mean(pb[:, 1] >= b[1])), BLP_alpha_gia_duoc_SD=float(pb[:, 0].std()),
               corr_tau_rung_tau_tuyen_tinh_v4=float(np.corrcoef(tau, tau_lin)[0, 1]), tau_tuyen_tinh_v4_TB=float(tau_lin.mean()),
               do_quan_trong_tang_Rloss=imp, sd_T_tilde=float(Tt.std()))
    return res, pd.DataFrame(gates), pd.DataFrame(cg)


if __name__ == "__main__":
    B = panel(); X = features(B); B4 = build4()
    out = {}
    for lab, Bx, y, h in (("Tăng trưởng log vay SX NN h0 (%, RCON1590)", B4, "LAGP_h0", 0), ("C1: NCO cộng dồn 7 năm (điểm % dư nợ t−1)", B, "NCOc_h6", 6)):
        r, g, c = analyse(lab, Bx, y, h, X, B); out[y] = r
        g.to_csv(OUTD / f"K4_GATES_{y}.csv", index=False); c.to_csv(OUTD / f"K4_CATE_nhom_{y}.csv", index=False)
        pd.set_option("display.width", 250); print(json.dumps(r, indent=1, ensure_ascii=False)); print(g.round(4).to_string()); print(c.round(4).to_string(), flush=True)
    json.dump(out, open(OUTD / "K4_summary.json", "w"), indent=1, ensure_ascii=False)
