"""L03 (LÀM SAU, THĂM DÒ, 18/12/2026): chu kỳ.
  (a) Công suất (MDE80 = 2,8·sd hoán vị·max(1,κ)) của từng tương tác — báo trước khi đọc hệ số.
  (b) H×FS10×Downturn: Downturn_t = 1 nếu doanh thu trồng trọt toàn quốc BEA năm t−1 < TB t−6..t−2 (2016–2020 trong mẫu); θ = β2(Downturn) − β2(không).
  (c) H×FS10×lãi suất cao: HighRate_t = 1 nếu chi phí vốn toàn ngành (trung vị chi phí lãi / tiền gửi, phase1) năm t ≥ trung vị 2007–2024.
  (d) Mẫu 2019–mới nhất: β2 trên năm sốc ≥ 2019 (ghi năm cuối của từng outcome).
Outcome: LAG_h0 (100·Δln dư nợ NN), SHR_h0 (Δ tỷ trọng NN, điểm %), LIQ_h0 (C4), NCOc_h0 (NCO năm t / dư nợ t−1). R = 1000, seed v3, đặc tả v4."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / "rq3_v5_reframe3")); sys.path.insert(0, str(HERE.parent / "rq3_v5_reframe"))
import rf3; rf3.OUT = HERE / "out"; rf3.rf2.OUT = HERE / "out"
from rf3 import panel, run_job, summ, diff, PHASE1, MNT
Y = ["LAG_h0", "SHR_h0", "LIQ_h0", "NCOc_h0"]
JOBS = [f"{k}_{y}" for k in ("down", "rate", "y2019") for y in Y]


def build():
    from credit2 import levels as lv2, add_outcomes
    B = panel(); Bx = add_outcomes(B, lv2()); yr = B.year.to_numpy()
    us = pd.read_csv(MNT / "_claude_feasibility/external/bea/extracted/CAINC45_US_1969_2022.csv", encoding="latin1", dtype=str)
    r = pd.to_numeric(us[us.LineCode.astype(str).str.strip() == "60"].iloc[0][[str(y) for y in range(1990, 2023)]]); r.index = r.index.astype(int)
    down_y = [t for t in range(2001, 2025) if (t - 1) in r.index and r.loc[t - 1] < r.loc[t - 6:t - 2].mean()]
    p = pd.read_parquet(PHASE1, columns=["year", "interest_expense_ytd_kusd", "total_deposits_kusd"])
    cof = (p.interest_expense_ytd_kusd / p.total_deposits_kusd.where(p.total_deposits_kusd > 0)).groupby(p.year).median()
    hi_y = [int(t) for t in cof.index if 2007 <= t <= 2024 and cof[t] >= cof.loc[2007:2024].median()]
    g = dict(down=pd.Series(np.isin(yr, down_y).astype(float), index=B.index), rate=pd.Series(np.isin(yr, hi_y).astype(float), index=B.index))
    return Bx, g, dict(downturn=down_y, lai_suat_cao=hi_y, chi_phi_von_trung_vi=cof.round(5).to_dict())


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "list": print("\n".join(JOBS))
    elif c == "run":
        Bx, g, _ = build()
        for n in sys.argv[2:]:
            k, y = n.split("_", 1)
            if k == "y2019": run_job("L03", n, Bx, [y], h=0, rows=Bx.index[Bx.year >= 2019])
            else: run_job("L03", n, Bx, [y], h=0, groups=g[k], ng=2)
            print("xong", n, flush=True)
    elif c == "report":
        _, _, info = build(); (HERE / "out/L03").mkdir(parents=True, exist_ok=True)
        S = summ("L03", JOBS); S.to_csv(HERE / "out/L03/L03_by_group.csv", index=False)
        D = pd.DataFrame([diff("L03", n, 1, 0) for n in JOBS if not n.startswith("y2019")]); D.to_csv(HERE / "out/L03/L03_diff.csv", index=False)
        D["MDE80"] = 2.8 * (D.ci90_hi - D.ci90_lo) / (2 * 1.6449)
        pd.set_option("display.width", 250); print(info)
        print(S[["job", "nhom", "n", "n_nhom", "nam", "beta2", "ci90_lo", "ci90_hi", "p_RI", "FS25_tuyet_doi_sigma_phan_du"]].round(4).to_string()); print(D.round(4).to_string())
