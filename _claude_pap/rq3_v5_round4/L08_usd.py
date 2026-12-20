"""L08 (LÀM SAU, 18/12/2026): tác động tuyệt đối θ(β1) + 0,25·θ(β2) (β2 theo 1 đơn vị FarmShare = 10·β2 theo FS10, nên bằng β1 + 2,5·β2 theo FS10)
cho J07 (SHR_h0, mẫu 1995–2006) và R1 (SHR_h0, LAG_h0, AGLt_h0; mẫu 2007–2024), theo σ thô và σ phần dư; quy ra USD cho ngân hàng trung vị có
FarmShare_pre ≥ 25% (trung vị dư nợ, dư nợ NN năm t−1 trong mẫu chính). Dùng các lần rút hoán vị đã lưu (không chạy hoán vị mới).
SHR (điểm % tỷ trọng NN): ΔUSD dư nợ NN ≈ (θ/100)·TL (giữ TL cố định). LAG (%): ΔUSD ≈ (θ/100)·dư nợ NN. AGLt (điểm % TL t−1): ΔUSD = (θ/100)·TL."""
import sys, json
from pathlib import Path
import numpy as np, pandas as pd, scipy.sparse as sp
HERE = Path(__file__).resolve().parent; OUTD = HERE / "out/L08"; OUTD.mkdir(parents=True, exist_ok=True); P = HERE.parent
sys.path.insert(0, str(P / "rq3_v5_reframe3")); sys.path.insert(0, str(P / "rq3_v5_reframe"))
from rf3 import R3, panel, D5, stat_c, e, frame_multi, PHASE1
from credit2 import levels as lv2, add_outcomes


def sres(s):
    D = D5(s, np.zeros((len(s), 1))); h = s["heat"].to_numpy(float); hw = D.within(h[:, None])[:, 0]
    dyc = pd.factorize(s.reset_index().div_year)[0]; Dd = np.zeros((len(s), dyc.max() + 1)); Dd[np.arange(len(s)), dyc] = 1
    U, sv, _ = np.linalg.svd(D.within(Dd), full_matrices=False); Q = U[:, sv > sv[0] * 1e-11]; return float(np.std(hw - Q @ (Q.T @ hw)))


B = panel(); Bx = add_outcomes(B, lv2())
p = pd.read_parquet(PHASE1, columns=["idrssd", "year", "total_loans_kusd", "farmland_loans_kusd", "ag_production_loans_kusd"]); p["idrssd"] = p.idrssd.astype(str)
p = p.drop_duplicates(["idrssd", "year"]).set_index(["idrssd", "year"]); lag = p.reindex(pd.MultiIndex.from_arrays([B.idrssd.astype(str), B.year - 1])).reset_index(drop=True)
m25 = (B.farmshare_pre >= 0.25).to_numpy() & B.year.between(2007, 2024).to_numpy()
TLm = float(lag.total_loans_kusd[m25].median()) * 1000; AGm = float((lag.farmland_loans_kusd + lag.ag_production_loans_kusd)[m25].median()) * 1000
src = {"J07 SHR_h0 (1995–2006)": (P / "rq3_v5_reframe2/out/J07/J07_perm.npz", "SHR", None),
       "R1 SHR_h0 (2007–2024)": (P / "rq3_v5_reframe/out/jobs2/SHR_h0.npz", "SHR", "SHR_h0"),
       "R1 LAG_h0 (2007–2024)": (P / "rq3_v5_reframe/out/jobs2/LAG_h0.npz", "LAG", "LAG_h0"),
       "R1 AGLt_h0 (2007–2024)": (P / "rq3_v5_reframe/out/jobs/ann_AGLt_h0.npz", "AGLt", "AGLt_h0")}
# σ phần dư: mẫu chính từ frame_multi; mẫu E41 dựng như J07_run
pe = pd.read_parquet(P / "rq3_e41/out/panel_e41.parquet").reset_index(drop=True)
from rf2 import levels, at_factory
L = levels(("AG", "TL")); at = at_factory(pe, L); sh = lambda x: x.AG / x.TL.where(x.TL > 0); pe["SHR_h0"] = (100 * (sh(at(0)) - sh(at(-1)))).to_numpy()
se = R3.winsor(R3.bank_frame(pe, "SHR_h0", 0, group=None, years=(1995, 2006), extra_dropna=["FS10"] + list(R3.Z_INT)).copy(), ["SHR_h0"], 0.01)
rows = []
for lab, (f, kind, y) in src.items():
    d = np.load(f); w = np.array([1.0])
    s = se if y is None else frame_multi(Bx if y != "AGLt_h0" else B, [y], 0)[0]
    sr = sres(s); a = stat_c(lab, d["bo"], d["Vo"], d["bp"], d["Vp"], e(5, (4, 1), (0, 2.5)), w); b2 = stat_c(lab, d["bo"], d["Vo"], d["bp"], d["Vp"], e(5, (0, 1)), w)
    base = TLm if kind in ("SHR", "AGLt") else AGm
    for unit, sc in (("σ thô", 1.0), ("σ phần dư", sr)):
        rows.append(dict(ket_qua=lab, don_vi_soc=unit, sigma_phan_du=sr, tuyet_doi_FS25=a["theta"] * sc, ci90=f"[{a['ci90_lo'] * sc:.4f}; {a['ci90_hi'] * sc:.4f}]", p=a["p_RI"],
                         chenh_FS25_vs_FS0=2.5 * b2["theta"] * sc, USD_tuyet_doi_NH_trung_vi=a["theta"] * sc / 100 * base,
                         USD_ci90=f"[{a['ci90_lo'] * sc / 100 * base:,.0f}; {a['ci90_hi'] * sc / 100 * base:,.0f}]", USD_chenh_2_5beta2=2.5 * b2["theta"] * sc / 100 * base))
T = pd.DataFrame(rows); T.to_csv(OUTD / "L08_usd.csv", index=False)
json.dump(dict(NH_FS_ge25_n_dong=int(m25.sum()), du_no_trung_vi_USD=TLm, du_no_NN_trung_vi_USD=AGm), open(OUTD / "L08_base.json", "w"), indent=1)
pd.set_option("display.width", 250); print(TLm, AGm); print(T.round(4).to_string())
