"""J03 (LÀM SAU, 18/12/2026): +0,559 là gì; tác động tuyệt đối ở FS25 cho C1, C4, lãi suất (P1), dư nợ NN.
P1 dựng lại đúng công thức run_p2.panel() (không import run_p2 vì nó cần tệp 07 hỏng): YLD = 100·lãi+phí vay SX NN cả năm (RIAD4024, tệp 12_ffiec
cục bộ) / TB dư nợ vay SX NN cuối 4 quý (phase1); P1 = YLD_{t+1} − YLD_{t−1} nếu ngân hàng đủ điều kiện ở t−1 (vay SX NN ≥ 7% dư nợ hoặc
TS ≥ 300 triệu USD, và vay SX NN > 0). Mẫu 2007–2023, winsor 1%/99%, seed P2 (20261120) để khớp p2_results.csv."""
import json
import numpy as np, pandas as pd
from rf2 import R3, panel, run_lp, summarize, stat_c, e, comb, OUT, PHASE1, MNT, assert_local, HERE

RIF = MNT / "_claude_feasibility/out/12_ffiec_ri_rce_bank_year.parquet"; assert_local(RIF, PHASE1)
B = panel()
p1 = pd.read_parquet(PHASE1, columns=["idrssd", "year", "total_assets_kusd", "total_loans_kusd", "ag_production_loans_kusd"] + [f"q{q}_ag_production_loans_kusd" for q in (1, 2, 3, 4)]).drop_duplicates(["idrssd", "year"])
p1["idrssd"] = p1.idrssd.astype(str); ri = pd.read_parquet(RIF); ri["idrssd"] = pd.to_numeric(ri.idrssd).astype("int64").astype(str)
p1 = p1.merge(ri[["idrssd", "year", "ag_int_ytd"]], on=["idrssd", "year"], how="left").set_index(["idrssd", "year"]).sort_index()
qs = p1[[f"q{q}_ag_production_loans_kusd" for q in (1, 2, 3, 4)]]; avg = qs.mean(axis=1).where((qs > 0).all(axis=1))
p1["YLD"] = 100 * p1.ag_int_ytd / avg
p1["elig"] = ((p1.ag_production_loans_kusd / p1.total_loans_kusd >= 0.07) | (p1.total_assets_kusd >= 3e5)) & (p1.ag_production_loans_kusd > 0)
ids, yrs = B.idrssd.astype(str).to_numpy(), B.year.to_numpy()
at = lambda c, k: p1[c].reindex(pd.MultiIndex.from_arrays([ids, yrs + k])).to_numpy()
Bx = B.copy(); e1 = at("elig", -1) == True                                                          # noqa: E712
Bx["P1"] = np.where(e1, at("YLD", 1) - at("YLD", -1), np.nan)
run_lp("J03", "P1", Bx, ["P1"], h=2, xobs=True, seed=20261120)                                      # h=2 chỉ để t ≤ 2023 (t_last của C5)

# tác động tuyệt đối ở FS25 từ các job đã có (đọc) và job P1 mới
src = {"C1 (NCO cộng dồn 7 năm, điểm % tổng dư nợ t−1)": (HERE.parent / "rq3_v5_posthoc/out/jobs/core_C1.npz", [1.0, 0.0], 1000),
       "C4 (Δ tỷ lệ thanh khoản, điểm % tài sản)": (HERE.parent / "rq3_v5_posthoc/out/jobs/core_C4.npz", [1.0, 0.0], 1000),
       "C5 = AGLt h2 (Δ dư nợ NN t−1→t+2, điểm % tổng dư nợ t−1)": (HERE.parent / "rq3_v5_reframe/out/jobs/ann_AGLt_h2.npz", [1.0], 1000),
       "AGLt h0 (Δ dư nợ NN t−1→t, điểm % tổng dư nợ t−1)": (HERE.parent / "rq3_v5_reframe/out/jobs/ann_AGLt_h0.npz", [1.0], 1000),
       "LAG h0 (tăng trưởng log dư nợ NN, %)": (HERE.parent / "rq3_v5_reframe/out/jobs2/LAG_h0.npz", [1.0], 1000),
       "SHR h0 (Δ tỷ trọng cho vay NN, điểm %)": (HERE.parent / "rq3_v5_reframe/out/jobs2/SHR_h0.npz", [1.0], 1000),
       "P1 lãi suất vay SX NN t−1→t+1 (điểm % / năm)": (OUT / "J03/jobs/P1.npz", [1.0, 0.0], 1000)}
rows = []
for lab, (f, w, R) in src.items():
    d = np.load(f); w = np.array(w); g = lambda c: stat_c(lab, d["bo"], d["Vo"], d["bp"][:R], d["Vp"][:R], c, w)
    b2, b1, a25 = g(e(5, (0, 1))), g(e(5, (4, 1))), g(e(5, (4, 1), (0, 2.5)))
    rows.append(dict(bien=lab, beta2_moi_FS10=b2["theta"], p_beta2=b2["p_RI"], chenh_FS25_vs_FS0_2_5beta2=2.5 * b2["theta"],
                     ci90_2_5beta2=f"[{2.5 * b2['ci90_lo']:.4f}; {2.5 * b2['ci90_hi']:.4f}]", beta1_FS0=b1["theta"], p_beta1=b1["p_RI"],
                     tuyet_doi_FS25_beta1_cong_2_5beta2=a25["theta"], ci90_tuyet_doi=f"[{a25['ci90_lo']:.4f}; {a25['ci90_hi']:.4f}]", p_tuyet_doi=a25["p_RI"],
                     kappa_tuyet_doi=a25["kappa"]))
T = pd.DataFrame(rows); T.to_csv(OUT / "J03/J03_absolute.csv", index=False)
p2 = pd.read_csv(HERE.parent / "rq3_p2/results_real/p2_results.csv").set_index("name")
m = json.load(open(OUT / "J03/jobs/P1.json"))
print("P1 dựng lại: n =", m["n"], "| p2_results: theta", p2.loc["P1", "theta"], "n", p2.loc["P1", "n"], "sd_perm", p2.loc["P1", "sd_perm"])
s4, _ = R3.make_frame(B, "C4", "LIQ_h0", 0), None
print("TB z trong mẫu C4:", s4[list(R3.Z_INT)].mean().round(4).to_dict(), "| TB FS10:", round(float(s4.FS10.mean()), 3))
pd.set_option("display.width", 250); print(T.round(4).to_string())
