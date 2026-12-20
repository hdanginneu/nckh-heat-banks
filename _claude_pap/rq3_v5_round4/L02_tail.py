"""L02 (LÀM SAU, THĂM DÒ, 18/12/2026): đuôi phân phối. Chỉ báo vượt ngưỡng (đơn vị: điểm % xác suất = 100·1{…}), LP v4 h = 0..2 và lead h = −3..−1
(chỉ báo ở năm t−k), R = 1000. Ngưỡng cố định từ dữ liệu trước mẫu:
  NCO NN (NCOag = NCO NN năm / dư nợ NN năm trước, panel_v3): p50, p90, p95 của các dòng năm 2006 (dữ liệu NCO NN bắt đầu từ 2006; 2001–05 KHÔNG có);
  ROA < 0 (ROA = 100·lợi nhuận ròng / TB tài sản, phase1);  nợ xấu NN > p90: CHẶN (biến nằm trong 07_ffiec hỏng).
Mô tả: tỷ lệ vượt ngưỡng theo năm × tam phân vị nhiệt phần dư; tỷ lệ "đồng loạt" trong bang (phần ngân hàng của bang cùng vượt trong năm).
Lệnh: list | run <job>... | report"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / "rq3_v5_reframe3"))
import rf3; rf3.OUT = HERE / "out"; rf3.rf2.OUT = HERE / "out"
from rf3 import R3, panel, run_job, summ, PHASE1, PANEL
IND = ["T50", "T90", "T95", "ROAneg"]
JOBS = [f"{i}_{s}" for i in IND for s in ("m3", "m2", "m1", "h0", "h1", "h2")]


def build():
    B = panel(); ids, yr = B.idrssd.astype(str).to_numpy(), B.year.to_numpy()
    ex = pd.read_parquet(PANEL, columns=["idrssd", "year", "NCOag_h0"]); assert (ex.year.to_numpy() == yr).all()
    nag = pd.Series(ex.NCOag_h0.to_numpy(), index=pd.MultiIndex.from_arrays([ids, yr]))
    q = nag[yr == 2006].dropna().quantile([.5, .9, .95]).to_numpy()
    p = pd.read_parquet(PHASE1, columns=["idrssd", "year", "total_assets_kusd", "net_income_ytd_kusd"]); p["idrssd"] = p.idrssd.astype(str)
    p = p.drop_duplicates(["idrssd", "year"]).set_index(["idrssd", "year"]).sort_index()
    ta = p.total_assets_kusd.where(p.total_assets_kusd > 0); roa = 100 * p.net_income_ytd_kusd / ((ta + ta.groupby(level=0).shift(1)) / 2)
    Bx = B.copy(); ind = lambda v, c: np.where(np.isnan(v), np.nan, 100.0 * c(v))
    for k in list(range(-3, 0)) + [0, 1, 2]:
        tag = f"m{-k}" if k < 0 else f"h{k}"; mi = pd.MultiIndex.from_arrays([ids, yr + k])
        v = nag.reindex(mi).to_numpy(); r = roa.reindex(mi).to_numpy()
        for j, nm in enumerate(("T50", "T90", "T95")): Bx[f"{nm}_{tag}"] = ind(v, lambda x: x > q[j])
        Bx[f"ROAneg_{tag}"] = ind(r, lambda x: x < 0)
    return Bx, dict(NCOag_p50_2006=q[0], p90=q[1], p95=q[2])


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "list": print("\n".join(JOBS))
    elif c == "run":
        Bx, _ = build()
        for n in sys.argv[2:]:
            s = n.rsplit("_", 1)[1]; h = int(s[1:]) if s.startswith("h") else 0
            run_job("L02", n, Bx, [n], h=h); print("xong", n, flush=True)
    elif c == "report":
        Bx, q = build(); (HERE / "out/L02").mkdir(parents=True, exist_ok=True)
        S = summ("L02", JOBS); S.to_csv(HERE / "out/L02/L02_lp.csv", index=False)
        # mô tả: vượt ngưỡng theo năm × tam phân vị nhiệt phần dư; đồng loạt trong bang
        B = panel(); h = B.heat - B.groupby("idrssd").heat.transform("mean"); h = h - h.groupby(B.division + B.year.astype(str)).transform("mean")
        terc = pd.qcut(h, 3, labels=["thấp", "giữa", "cao"])
        D = pd.DataFrame(dict(year=B.year, terc=terc, T95=Bx.T95_h0, ROAneg=Bx.ROAneg_h0, state=B.hq_state))
        tab = D.groupby(["year", "terc"], observed=True)[["T95", "ROAneg"]].mean().unstack(); tab.to_csv(HERE / "out/L02/L02_vuot_nguong_nam_tamphanvi.csv")
        st = D.dropna(subset=["T95"]).groupby(["state", "year"]).agg(ty_le=("T95", "mean"), n=("T95", "size"), Hres=("terc", lambda x: (x == "cao").mean()))
        st = st[st.n >= 10]; dong = dict(so_bang_nam=len(st), TB_ty_le_vuot=st.ty_le.mean() / 100, p90_ty_le=st.ty_le.quantile(.9) / 100,
                                          max=st.ty_le.max() / 100, corr_voi_phan_NH_nhiet_cao=st.ty_le.corr(st.Hres))
        pd.set_option("display.width", 250); print(q); print(S[["job", "n", "beta2", "ci90_lo", "ci90_hi", "p_RI", "FS25_tuyet_doi_sigma_phan_du", "tb_y"]].round(4).to_string())
        print(tab.round(2).to_string()); print(dong)
        pd.Series({**q, **dong}).to_csv(HERE / "out/L02/L02_nguong_dongloat.csv")
