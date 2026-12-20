"""J04 và J06 (LÀM SAU, 18/12/2026). Lệnh: list | run <job>... | report. Thiết kế v4, hoán vị R = 1000, seed v3.
J04 "ngăn kéo": LP h = 0..3 và lead outcome h = −3..−1 (thay đổi MỘT năm trong năm t+h) cho
   LAGP  = tăng trưởng log vay SX NN (RCON1590), %;   LFL = tăng trưởng log vay đất NN (RCON1420), %;
   FLSH  = Δ tỷ phần đất NN trong dư nợ NN, 1420/(1420+1590), điểm %;
   PDAP  = Δ (quá hạn 30–89 + ngừng dồn tích) của vay SX NN, điểm % tổng dư nợ t−1, h = 0..3 (suy từ PDNAag, PDNAfl của panel_v3;
           KHÔNG tách được riêng quá hạn 30–89 và KHÔNG có lead, vì biến gốc nằm trong tệp 07 hỏng).
   TDR NN: không chạy được (chỉ có trong tệp 07 hỏng; phase1 không có cột TDR).
J06 xu hướng trước của tổng dư nợ (lead −0,32 của R1):
   dec    : phân tách dòng một năm t−2→t−1 theo nhóm, điểm % tổng dư nợ t−2 (mẫu chung): TL, AG, NONAG, RES, CON, CRE, CI, CONS, OTH.
   m1_*   : LTL_m1 = 100·Δln tổng dư nợ t−2→t−1 với các đặc tả: base; lag2 (thêm khối nhiệt t−1, t−2; t ≥ 2008); trend (xu hướng tuyến tính riêng
            từng ngân hàng); pregrowth (kiểm soát tăng trưởng t−4→t−2); noWSC (bỏ West South Central); warm (xu hướng nóng lên footprint × FE năm, nối R4).
   h0_*   : LTL_h0 (t−1→t) base và pregrowth (kiểm soát tăng trưởng t−3→t−1)."""
import sys
import numpy as np, pandas as pd
from rf2 import R3, panel, run_lp, summarize, levels, at_factory, D5, OUT, PANEL, MNT, assert_local, PHASE1

J4 = [f"{y}_{s}" for y in ("LAGP", "LFL", "FLSH") for s in ("m3", "m2", "m1", "h0", "h1", "h2", "h3")] + [f"PDAP_h{h}" for h in range(4)]
J6 = ["dec", "m1_base", "m1_lag2", "m1_trend", "m1_pregrowth", "m1_noWSC", "m1_warm", "h0_base", "h0_pregrowth"]


class D5T(D5):
    """Như D5 nhưng phép 'within' khử cả trung bình và xu hướng tuyến tính theo năm của từng ngân hàng (xu hướng riêng)."""
    def __init__(self, s, Y, **kw):
        self._tt = s.year.to_numpy(float); super().__init__(s, Y, **kw)
    def within(self, A):
        A = np.asarray(A, float); g, ng, c = self.g, self.ng, self.cnt
        tb = np.bincount(g, weights=self._tt, minlength=ng) / c; dt = self._tt - tb[g]; sxx = np.bincount(g, weights=dt * dt, minlength=ng)
        out = np.empty_like(A)
        for j in range(A.shape[1]):
            a = A[:, j]; ab = np.bincount(g, weights=a, minlength=ng) / c; da = a - ab[g]
            sl = np.where(sxx > 0, np.bincount(g, weights=dt * da, minlength=ng) / np.where(sxx > 0, sxx, 1), 0.0)
            out[:, j] = da - sl[g] * dt
        return out


def build4():
    B = panel(); L = levels(("AG", "AGP", "FL", "TL")); at = at_factory(B, L); lnp = lambda s: np.log(s.where(s > 0))
    Bx = B.copy(); sh = lambda x: x.FL / x.AG.where(x.AG > 0)
    for h in range(4):
        x, b0 = at(h), at(-1)
        Bx[f"LAGP_h{h}"] = 100 * (lnp(x.AGP) - lnp(b0.AGP)).to_numpy(); Bx[f"LFL_h{h}"] = 100 * (lnp(x.FL) - lnp(b0.FL)).to_numpy()
        Bx[f"FLSH_h{h}"] = 100 * (sh(x) - sh(b0)).to_numpy()
    for k in (1, 2, 3):
        x1, x0 = at(-k), at(-k - 1)
        Bx[f"LAGP_m{k}"] = 100 * (lnp(x1.AGP) - lnp(x0.AGP)).to_numpy(); Bx[f"LFL_m{k}"] = 100 * (lnp(x1.FL) - lnp(x0.FL)).to_numpy()
        Bx[f"FLSH_m{k}"] = 100 * (sh(x1) - sh(x0)).to_numpy()
    ex = pd.read_parquet(PANEL, columns=["idrssd", "year", "totloans_l1", "ag_loans_l1", "farmland_l1"] + [f"PDNA{v}_h{h}" for v in ("ag", "fl") for h in range(4)])
    assert (ex.idrssd.astype(str).to_numpy() == B.idrssd.astype(str).to_numpy()).all() and (ex.year.to_numpy() == B.year.to_numpy()).all()
    Lt = ex.totloans_l1.where(ex.totloans_l1 > 0)
    for h in range(4):
        dag = ex[f"PDNAag_h{h}"] * ex.ag_loans_l1 / 100 - ex[f"PDNAfl_h{h}"] * ex.farmland_l1.where(ex.farmland_l1 > 0, 0) / 100
        Bx[f"PDAP_h{h}"] = (100 * dag / Lt).to_numpy()
    return Bx


def build6():
    B = panel(); cats = ("TL", "AG", "RES", "CON", "CRE", "CI", "CONS", "OTH")
    from rf2 import CATS
    cols = sorted({c for k in cats for c in CATS[k]}); raw = pd.read_parquet(PHASE1, columns=["idrssd", "year"] + cols)
    raw = raw.assign(idrssd=raw.idrssd.astype(str)).drop_duplicates(["idrssd", "year"]).set_index(["idrssd", "year"])
    L = pd.DataFrame(index=raw.index); L["TL"] = raw.total_loans_kusd; L["AG"] = raw.farmland_loans_kusd + raw.ag_production_loans_kusd
    for k in ("RES", "CON", "CRE", "CI", "CONS"): L[k] = raw[CATS[k]].fillna(0).sum(axis=1).where(L.TL.notna())   # mục không báo = 0 (mã đổi theo năm)
    L["OTH"] = L.TL - L.AG - L[["RES", "CON", "CRE", "CI", "CONS"]].sum(axis=1)                                     # phần còn lại: cộng đúng bằng TL
    at = at_factory(B, L); lnp = lambda s: np.log(s.where(s > 0))
    Bx = B.copy(); a1, a2, a3, a4 = at(-1), at(-2), at(-3), at(-4); a0 = at(0)
    den = a2.TL.where(a2.TL > 0)
    for c in cats: Bx[f"D_{c}"] = (100 * (a1[c] - a2[c]) / den).to_numpy()
    Bx["D_NONAG"] = (100 * ((a1.TL - a1.AG) - (a2.TL - a2.AG)) / den).to_numpy()
    Bx["LTL_m1"] = 100 * (lnp(a1.TL) - lnp(a2.TL)).to_numpy(); Bx["LTL_h0"] = 100 * (lnp(a0.TL) - lnp(a1.TL)).to_numpy()
    Bx["g_t4_t2"] = 100 * (lnp(a2.TL) - lnp(a4.TL)).to_numpy(); Bx["g_t3_t1"] = 100 * (lnp(a1.TL) - lnp(a3.TL)).to_numpy()
    # xu hướng nóng lên footprint 2006 (ngày–độ/thập kỷ), như longdiff.py: độ dốc OLS 1981–2024 của GDD>29 ở hạt, cân theo trọng số tiền gửi 2006
    h = pd.read_parquet(MNT / "_claude_eda/out/tab/heat_county_year.parquet", columns=["county_fips", "year", "gdd_ex29"])
    G = h.pivot(index="county_fips", columns="year", values="gdd_ex29").loc[:, 1981:2024]; X = np.arange(1981, 2025) - 2002.5
    sl = pd.Series(10 * ((G.to_numpy() - G.to_numpy().mean(1, keepdims=True)) @ X) / (X ** 2).sum(), index=G.index)
    fw = pd.read_parquet(MNT / "_drive_latest/full_obs_2005_25_tmax30/PHASE2/phase2_footprint_weights_lag1.parquet", columns=["analysis_year", "idrssd", "county_fips", "deposit_weight_l1"])
    fw = fw[(fw.analysis_year == 2006) & (fw.deposit_weight_l1 > 0)]; fw["sl"] = fw.county_fips.map(sl); fw = fw.dropna(subset=["sl"])
    tr = fw.groupby(fw.idrssd.astype(str)).apply(lambda d: np.average(d.sl, weights=d.deposit_weight_l1), include_groups=False)
    Bx["warm"] = Bx.idrssd.astype(str).map(tr)
    for y in range(2007, 2025): Bx[f"warm_y{y}"] = Bx.warm * (Bx.year == y)
    return Bx


def run(name):
    if name in J4:
        Bx = build4(); y, s = name.split("_"); h = int(s[1:]) if s.startswith("h") else 0
        run_lp("J04", name, Bx, [name], h=h)
    elif name == "dec":
        Bx = build6(); ys = ["D_TL", "D_AG", "D_NONAG", "D_RES", "D_CON", "D_CRE", "D_CI", "D_CONS", "D_OTH"]
        run_lp("J06", name, Bx, ys, h=0)
    else:
        Bx = build6(); y = "LTL_m1" if name.startswith("m1") else "LTL_h0"; spec = name.split("_", 1)[1]
        if spec == "base": run_lp("J06", name, Bx, [y])
        elif spec == "lag2": run_lp("J06", name, Bx, [y], rows=Bx.index[Bx.year >= 2008], ks=(-2, -1, 0))
        elif spec == "trend": run_lp("J06", name, Bx, [y], Dcls=D5T)
        elif spec == "pregrowth":
            c = "g_t4_t2" if y == "LTL_m1" else "g_t3_t1"; run_lp("J06", name, Bx, [y], rows=Bx.index[Bx[c].notna()], extra_fixed=[c])
        elif spec == "noWSC": run_lp("J06", name, Bx, [y], rows=Bx.index[Bx.division != "West South Central"])
        elif spec == "warm":
            run_lp("J06", name, Bx, [y], rows=Bx.index[Bx.warm.notna()], extra_fixed=[f"warm_y{t}" for t in range(2008, 2025)])


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "list": print("\n".join(J4 + J6))
    elif c == "run":
        for n in sys.argv[2:]:
            try: run(n); print("xong", n, flush=True)
            except Exception:
                import traceback; d = OUT / ("J04" if n in J4 else "J06"); d.mkdir(exist_ok=True)
                open(d / f"{n}.ERROR.txt", "w").write(traceback.format_exc()); print("LỖI", n, flush=True)
    elif c == "report":
        pd.set_option("display.width", 250)
        a = summarize("J04", J4); a.to_csv(OUT / "J04/J04_results.csv", index=False); print(a.round(4).to_string())
        b = summarize("J06", J6); b.to_csv(OUT / "J06/J06_results.csv", index=False); print(b.round(4).to_string())
