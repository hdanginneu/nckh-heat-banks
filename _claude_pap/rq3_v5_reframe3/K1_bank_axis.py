"""K1 (LÀM SAU, 18/12/2026): trục ngân hàng đầy đủ, thiết kế v4, LP h = 0..6 và lead outcome h = −3..−1 (thay đổi MỘT năm trong năm t−k), R = 1000.
Mức năm từ phase1 (2005–2025) và tệp RI 12_ffiec (tiền gửi theo loại). Đơn vị: điểm %.
  DEP  = Δ tổng tiền gửi / TS t−1          DEPD = Δ tiền gửi giao dịch (không kỳ hạn) / TS t−1      DEPT = Δ tiền gửi có kỳ hạn / TS t−1
  LIQ  = Δ tỷ lệ thanh khoản (điểm % TS)    T1A = Δ Tier 1 / TS (điểm %)
  NIM  = NIM_{t+h} − NIM_{t−1}, NIM_y = 100·thu nhập lãi ròng năm y / TB(TS_y, TS_{y−1})        ROA tương tự với lợi nhuận ròng
  ALLL = Δ dự phòng rủi ro tín dụng (allowance_loans) / dư nợ t−1          PROV = dự phòng trích (provision) cộng dồn t..t+h / dư nợ t−1
  NPL  = Δ nợ xấu toàn ngân hàng (≥ 90 ngày + ngừng dồn tích, npl_amount) / dư nợ t−1
  PDAG = Δ (quá hạn 30–89 + ngừng dồn tích) NN (đất + SX) / dư nợ NN t−1 — lấy PDNAag_h của panel_v3, chỉ h = 0..6, KHÔNG có lead.
  NPL vay NN (≥ 90 + ngừng dồn tích) và NPL phi NN: KHÔNG dựng được (biến NN nằm trong tệp 07 hỏng). Lệnh: list | run <job>... | report"""
import sys
import numpy as np, pandas as pd
from rf3 import R3, panel, run_job, summ, PHASE1, PANEL, RIF, assert_local, OUT

Y = ["DEP", "DEPD", "DEPT", "LIQ", "T1A", "NIM", "ROA", "ALLL", "PROV", "NPL"]
JOBS = [f"{y}_m{k}" for y in Y for k in (3, 2, 1)] + [f"{y}_h{h}" for y in Y for h in range(7)] + [f"PDAG_h{h}" for h in range(7)]


def build():
    B = panel(); assert_local(PHASE1, RIF)
    p = pd.read_parquet(PHASE1, columns=["idrssd", "year", "total_assets_kusd", "total_loans_kusd", "total_deposits_kusd", "liquidity_ratio", "tier1_capital_kusd",
                                         "net_interest_income_ytd_kusd", "net_income_ytd_kusd", "allowance_loans_kusd", "allowance_legacy_kusd", "provision_ytd_kusd", "npl_amount_kusd"])
    p["idrssd"] = p.idrssd.astype(str); p = p.drop_duplicates(["idrssd", "year"])
    r = pd.read_parquet(RIF); r["idrssd"] = pd.to_numeric(r.idrssd).astype("int64").astype(str)
    r["DEPT_l"] = r.dep_time_lt100.fillna(0) + np.where(r.dep_time_ge100_old.notna(), r.dep_time_ge100_old.fillna(0), r.dep_time_100_250.fillna(0) + r.dep_time_gt250.fillna(0))
    r["DEPT_l"] = r.DEPT_l.where(r.dep_time_lt100.notna())
    p = p.merge(r[["idrssd", "year", "dep_trans", "DEPT_l"]], on=["idrssd", "year"], how="left").set_index(["idrssd", "year"]).sort_index()
    p["ALL"] = p.allowance_loans_kusd.fillna(p.allowance_legacy_kusd)
    TAavg = (p.total_assets_kusd + p.groupby(level=0).total_assets_kusd.shift(1)) / 2
    p["NIMr"] = 100 * p.net_interest_income_ytd_kusd / TAavg.where(TAavg > 0); p["ROAr"] = 100 * p.net_income_ytd_kusd / TAavg.where(TAavg > 0)
    p["T1r"] = 100 * p.tier1_capital_kusd / p.total_assets_kusd.where(p.total_assets_kusd > 0); p["LIQr"] = 100 * p.liquidity_ratio
    ids, yr = B.idrssd.astype(str).to_numpy(), B.year.to_numpy()
    at = lambda k: p.reindex(pd.MultiIndex.from_arrays([ids, yr + k])).reset_index(drop=True)
    pos = lambda x: x.where(x > 0)
    Bx = B.copy(); a = {k: at(k) for k in range(-4, 7)}
    for h in range(7):
        x, b0 = a[h], a[-1]; TA0, TL0 = pos(b0.total_assets_kusd), pos(b0.total_loans_kusd)
        Bx[f"DEP_h{h}"] = (100 * (x.total_deposits_kusd - b0.total_deposits_kusd) / TA0).to_numpy()
        Bx[f"DEPD_h{h}"] = (100 * (x.dep_trans - b0.dep_trans) / TA0).to_numpy(); Bx[f"DEPT_h{h}"] = (100 * (x.DEPT_l - b0.DEPT_l) / TA0).to_numpy()
        Bx[f"LIQ_h{h}"] = (x.LIQr - b0.LIQr).to_numpy(); Bx[f"T1A_h{h}"] = (x.T1r - b0.T1r).to_numpy()
        Bx[f"NIM_h{h}"] = (x.NIMr - b0.NIMr).to_numpy(); Bx[f"ROA_h{h}"] = (x.ROAr - b0.ROAr).to_numpy()
        Bx[f"ALLL_h{h}"] = (100 * (x.ALL - b0.ALL) / TL0).to_numpy(); Bx[f"NPL_h{h}"] = (100 * (x.npl_amount_kusd - b0.npl_amount_kusd) / TL0).to_numpy()
        Bx[f"PROV_h{h}"] = (100 * sum(a[j].provision_ytd_kusd for j in range(h + 1)) / TL0).to_numpy()   # NaN nếu thiếu năm nào
    for k in (1, 2, 3):
        x, b0 = a[-k], a[-k - 1]; TA0, TL0 = pos(b0.total_assets_kusd), pos(b0.total_loans_kusd)
        Bx[f"DEP_m{k}"] = (100 * (x.total_deposits_kusd - b0.total_deposits_kusd) / TA0).to_numpy()
        Bx[f"DEPD_m{k}"] = (100 * (x.dep_trans - b0.dep_trans) / TA0).to_numpy(); Bx[f"DEPT_m{k}"] = (100 * (x.DEPT_l - b0.DEPT_l) / TA0).to_numpy()
        Bx[f"LIQ_m{k}"] = (x.LIQr - b0.LIQr).to_numpy(); Bx[f"T1A_m{k}"] = (x.T1r - b0.T1r).to_numpy()
        Bx[f"NIM_m{k}"] = (x.NIMr - b0.NIMr).to_numpy(); Bx[f"ROA_m{k}"] = (x.ROAr - b0.ROAr).to_numpy()
        Bx[f"ALLL_m{k}"] = (100 * (x.ALL - b0.ALL) / TL0).to_numpy(); Bx[f"NPL_m{k}"] = (100 * (x.npl_amount_kusd - b0.npl_amount_kusd) / TL0).to_numpy()
        Bx[f"PROV_m{k}"] = (100 * x.provision_ytd_kusd / TL0).to_numpy()
    ex = pd.read_parquet(PANEL, columns=["idrssd", "year"] + [f"PDNAag_h{h}" for h in range(7)])
    assert (ex.year.to_numpy() == B.year.to_numpy()).all()
    for h in range(7): Bx[f"PDAG_h{h}"] = ex[f"PDNAag_h{h}"].to_numpy()
    return Bx


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "list": print("\n".join(JOBS))
    elif c == "run":
        Bx = build()
        for n in sys.argv[2:]:
            y, s = n.rsplit("_", 1); h = int(s[1:]) if s.startswith("h") else 0
            try: run_job("K1", n, Bx, [n], h=h); print("xong", n, flush=True)
            except Exception:
                import traceback; (OUT / "K1").mkdir(exist_ok=True); open(OUT / "K1" / f"{n}.ERROR.txt", "w").write(traceback.format_exc()); print("LỖI", n, flush=True)
    elif c == "report":
        T = summ("K1", JOBS); T.to_csv(OUT / "K1/K1_results.csv", index=False); pd.set_option("display.width", 300)
        print(T[["job", "n", "beta2", "ci90_lo", "ci90_hi", "p_RI", "FS25_tuyet_doi_sigma_tho", "FS25_p", "sres", "FS25_tuyet_doi_sigma_phan_du", "FS25_ci90_phan_du", "tb_y", "sd_y"]].round(4).to_string())
