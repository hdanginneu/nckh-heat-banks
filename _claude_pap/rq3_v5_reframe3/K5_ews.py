"""K5 (LÀM SAU, KHÁM PHÁ, 18/12/2026): cảnh báo sớm NCO vay NN năm t+1 từ Call Report năm t, có và không có biến nhiệt.
Mục tiêu: NCOag_{t+1} = NCO NN (đất + SX) năm t+1 / dư nợ NN năm t, % (cột NCOag_h0 của panel_v3 ở dòng t+1); nhị phân "cao" = NCOag_{t+1} > 1%.
Đặc trưng năm t (phase1): tỷ trọng NN, ln TS, Tier1/TS, thanh khoản, ROA, NIM, ALLL/dư nợ, NPL/dư nợ, trích lập/dư nợ t−1, tăng trưởng dư nợ,
tăng trưởng dư nợ NN, tăng trưởng tiền gửi, NCOag năm t, FS10. Biến nhiệt: H_t, H_t×FS10, H_{t−1}, H_t − khí hậu nền 1981–2005, xu hướng nóng lên footprint.
Đánh giá theo gốc lăn: với năm kiểm tra τ = 2012..2023, huấn luyện trên các dòng có năm đặc trưng ≤ τ−1 (nhãn ≤ τ, đã biết), kiểm tra trên năm τ.
Mô hình: HistGradientBoosting (sklearn) phân loại và hồi quy; hồi quy logistic chuẩn hoá làm mốc. Báo AUC, R² ngoài mẫu (so với TB tập huấn luyện), Brier;
ΔAUC gộp với khoảng bootstrap theo ngân hàng (200 lần). Ghi out/K5/."""
import sys
import numpy as np, pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import roc_auc_score, brier_score_loss
from rf3 import panel, WG, PHASE1, PANEL, OUT
sys.path.insert(0, str(OUT.parents[1] / "rq3_v5_reframe2"))
OUTD = OUT / "K5"; OUTD.mkdir(exist_ok=True)

B = panel()
p = pd.read_parquet(PHASE1, columns=["idrssd", "year", "total_assets_kusd", "total_loans_kusd", "total_deposits_kusd", "liquidity_ratio", "tier1_capital_kusd",
                                     "net_interest_income_ytd_kusd", "net_income_ytd_kusd", "allowance_loans_kusd", "provision_ytd_kusd", "npl_amount_kusd",
                                     "farmland_loans_kusd", "ag_production_loans_kusd"])
p["idrssd"] = p.idrssd.astype(str); p = p.drop_duplicates(["idrssd", "year"]).set_index(["idrssd", "year"]).sort_index()
lag = p.groupby(level=0).shift(1); TA = p.total_assets_kusd.where(p.total_assets_kusd > 0); TL = p.total_loans_kusd.where(p.total_loans_kusd > 0)
AG = p.farmland_loans_kusd + p.ag_production_loans_kusd; TAav = (TA + lag.total_assets_kusd) / 2
F = pd.DataFrame(dict(sh_ag=100 * AG / TL, lnTA=np.log(TA), T1A=100 * p.tier1_capital_kusd / TA, LIQ=100 * p.liquidity_ratio, ROA=100 * p.net_income_ytd_kusd / TAav,
                      NIM=100 * p.net_interest_income_ytd_kusd / TAav, ALLL=100 * p.allowance_loans_kusd / TL, NPL=100 * p.npl_amount_kusd / TL,
                      PROV=100 * p.provision_ytd_kusd / lag.total_loans_kusd.where(lag.total_loans_kusd > 0),
                      gTL=100 * np.log(TL / lag.total_loans_kusd.where(lag.total_loans_kusd > 0)),
                      gAG=100 * np.log(AG.where(AG > 0) / (lag.farmland_loans_kusd + lag.ag_production_loans_kusd).where(lambda x: x > 0)),
                      gDEP=100 * np.log(p.total_deposits_kusd.where(p.total_deposits_kusd > 0) / lag.total_deposits_kusd.where(lag.total_deposits_kusd > 0))), index=p.index)
ids, yr = B.idrssd.astype(str).to_numpy(), B.year.to_numpy()
X = F.reindex(pd.MultiIndex.from_arrays([ids, yr])).reset_index(drop=True); X.index = B.index
ex = pd.read_parquet(PANEL, columns=["idrssd", "year", "NCOag_h0"]); assert (ex.year.to_numpy() == B.year.to_numpy()).all()
nco = pd.Series(ex.NCOag_h0.to_numpy(), index=pd.MultiIndex.from_arrays([ids, yr]))
X["NCOag_t"] = nco.to_numpy(); X["FS10"] = B.FS10.to_numpy()
X["y"] = nco.reindex(pd.MultiIndex.from_arrays([ids, yr + 1])).to_numpy(); X["year"] = yr; X["bank"] = ids
# nhiệt
W, G, yrs, sd = WG(); i0, i1 = list(yrs).index(1981), list(yrs).index(2005)
clim = np.asarray(W @ np.nan_to_num(G[:, i0:i1 + 1]).mean(1)) / sd
X["H"] = B.heat.to_numpy(); X["HxFS"] = X.H * X.FS10; X["Hanom"] = X.H - clim
hl = pd.Series(B.heat.to_numpy(), index=pd.MultiIndex.from_arrays([ids, yr])); X["H_l1"] = hl.reindex(pd.MultiIndex.from_arrays([ids, yr - 1])).to_numpy()
from J04_J06_jobs import build6                                                    # noqa: E402  xu hướng nóng lên footprint 2006 (ngày–độ/thập kỷ)
X["warm"] = build6().warm.to_numpy()
BASE = ["sh_ag", "lnTA", "T1A", "LIQ", "ROA", "NIM", "ALLL", "NPL", "PROV", "gTL", "gAG", "gDEP", "NCOag_t", "FS10"]
HEAT = ["H", "HxFS", "Hanom", "H_l1", "warm"]
D = X[X.y.notna() & X.year.between(2007, 2023)].copy()
lo, hi = D.y.quantile([.01, .99]); D["yw"] = D.y.clip(lo, hi); D["hi"] = (D.y > 1.0).astype(int)
print("mẫu:", len(D), "| tỷ lệ NCOag_{t+1} > 1%:", round(D.hi.mean(), 4), "| năm:", D.year.min(), "–", D.year.max(), flush=True)

rows, preds = [], []
for tau in range(2012, 2024):
    tr, te = D[D.year <= tau - 1], D[D.year == tau]
    r = dict(nam_kiem_tra=tau, n_huan_luyen=len(tr), n_kiem_tra=len(te), ty_le_cao_kiem_tra=te.hi.mean())
    for lab, cols in (("khong_nhiet", BASE), ("co_nhiet", BASE + HEAT)):
        c = HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=200, random_state=0).fit(tr[cols], tr.hi)
        g = HistGradientBoostingRegressor(max_iter=300, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=200, random_state=0).fit(tr[cols], tr.yw)
        lr = make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000)).fit(tr[cols].fillna(tr[cols].median()), tr.hi)
        pc, pg = c.predict_proba(te[cols])[:, 1], g.predict(te[cols]); pl = lr.predict_proba(te[cols].fillna(tr[cols].median()))[:, 1]
        r[f"AUC_GB_{lab}"] = roc_auc_score(te.hi, pc) if te.hi.nunique() > 1 else np.nan
        r[f"AUC_logit_{lab}"] = roc_auc_score(te.hi, pl) if te.hi.nunique() > 1 else np.nan
        r[f"Brier_GB_{lab}"] = brier_score_loss(te.hi, pc)
        r[f"R2_GB_{lab}"] = 1 - np.sum((te.yw - pg) ** 2) / np.sum((te.yw - tr.yw.mean()) ** 2)
        preds.append(pd.DataFrame(dict(year=tau, bank=te.bank, hi=te.hi, yw=te.yw, mo_hinh=lab, p=pc, yhat=pg)))
    rows.append(r); print(tau, {k: round(v, 3) for k, v in r.items() if k.startswith(("AUC_GB", "R2"))}, flush=True)
T = pd.DataFrame(rows); T["dAUC_GB"] = T.AUC_GB_co_nhiet - T.AUC_GB_khong_nhiet; T["dR2_GB"] = T.R2_GB_co_nhiet - T.R2_GB_khong_nhiet
T["dAUC_logit"] = T.AUC_logit_co_nhiet - T.AUC_logit_khong_nhiet; T.to_csv(OUTD / "K5_by_year.csv", index=False)
P = pd.concat(preds); P.to_parquet(OUTD / "K5_oos_preds.parquet", index=False)
a = P[P.mo_hinh == "khong_nhiet"].reset_index(drop=True); b = P[P.mo_hinh == "co_nhiet"].reset_index(drop=True)
def pooled(idx):
    return (roc_auc_score(b.hi[idx], b.p[idx]) - roc_auc_score(a.hi[idx], a.p[idx]),
            (np.sum((a.yw[idx] - a.yhat[idx]) ** 2) - np.sum((b.yw[idx] - b.yhat[idx]) ** 2)) / np.sum((a.yw[idx] - a.yw[idx].mean()) ** 2))
d0 = pooled(np.arange(len(a))); rng = np.random.default_rng(20261218); banks = a.bank.unique(); pos = a.groupby("bank").indices; bs = []
for _ in range(200):
    pick = rng.choice(banks, len(banks)); idx = np.concatenate([pos[k] for k in pick]); bs.append(pooled(idx))
bs = np.array(bs)
summ = dict(n_oos=len(a), AUC_gop_khong_nhiet=roc_auc_score(a.hi, a.p), AUC_gop_co_nhiet=roc_auc_score(b.hi, b.p), dAUC_gop=d0[0],
            dAUC_CI90=[float(np.quantile(bs[:, 0], .05)), float(np.quantile(bs[:, 0], .95))], dR2_gop=d0[1],
            dR2_CI90=[float(np.quantile(bs[:, 1], .05)), float(np.quantile(bs[:, 1], .95))], so_nam_dAUC_duong=int((T.dAUC_GB > 0).sum()), so_nam=len(T))
pd.Series(summ).to_csv(OUTD / "K5_summary.csv"); pd.set_option("display.width", 250); print(T.round(4).to_string()); print(summ)
