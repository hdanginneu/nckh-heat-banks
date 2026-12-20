"""L06 (LÀM SAU, THĂM DÒ, 18/12/2026): đặc tả kiểu Heil–Pogach–Polson. Không có năng suất cây trồng cấp hạt cục bộ, nên "sốc năng suất" được thay bằng
sốc DOANH THU trồng trọt của footprint: R_bt = ln TB doanh thu (t, t+1) − ln gốc 2001–05 (BEA; như bước pass-through; độ phủ ≥ 0,5), chuẩn hoá
Rz = −(R − TB)/SD (Rz = +1 là doanh thu thấp hơn 1 SD). Outcome quá hạn: PDAG_h0 (quá hạn 30–89 + ngừng dồn tích NN / dư nợ NN t−1, %; panel_v3) và
C3 = PDNAflt_h0 (đất NN, điểm % dư nợ t−1). Hồi quy: y ~ Rz×FS10 + Rz [+ I×FS10 + I] với FE ngân hàng + division×năm + mưa + kiểm soát (FWL như v4);
I = bồi thường mọi nguyên nhân của footprint / doanh thu gốc (năm t). Bản thứ ba thay I bằng mức phủ xác định trước: Rz×FS10×LowCov (sh75 tam phân vị dưới, K2).
Suy luận: SE cụm theo bang trụ sở (Rz không hoán vị được như nhiệt; KHÔNG phải suy luận v4)."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent; P = HERE.parent; OUTD = HERE / "out/L06"; OUTD.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(P / "rq3_v5_reframe3")); sys.path.insert(0, str(P / "rq3_v5_posthoc"))
from rf3 import panel, WG, D5, frame_multi, PANEL
from jobs import crop_R, county_order
from K23_hetero import groups
from K4_dml import cl_se
B = panel(); W, G, yrs, sd = WG(); R, cov = crop_R()
cp = pd.read_parquet(P / "out/county_panel.parquet", columns=["fips", "year", "indem_total", "base_crop_kusd", "has_col"]); cp["fips"] = cp.fips.astype(str)
cty = county_order(); I = np.full(len(B), np.nan); yrB = B.year.to_numpy(); base = cp.groupby("fips").base_crop_kusd.first().reindex(cty)
for t in range(2006, 2023):
    v = cp[cp.year == t].set_index("fips").reindex(cty); r = (v.indem_total / (base * 1000)).where(v.has_col.astype("boolean").fillna(False).astype(bool) & (base > 0)).to_numpy(float)
    av = ~np.isnan(r); sel = np.where(yrB == t)[0]; num = W[sel] @ np.where(av, r, 0); den = W[sel] @ av.astype(float); I[sel] = np.where(den > 0, num / np.where(den > 0, den, 1), np.nan)
ex = pd.read_parquet(PANEL, columns=["idrssd", "year", "PDNAag_h0"]); assert (ex.year.to_numpy() == yrB).all()
Bx = B.copy(); Bx["PDAG_h0"] = ex.PDNAag_h0.to_numpy(); Bx["R"] = R; Bx["I"] = I; Gk, _ = groups(); Bx["low"] = (Gk.g_cov == 0).astype(float).where(Gk.g_cov.notna()).to_numpy()
rows = []
for y in ("PDAG_h0", "PDNAflt_h0"):
    s, Y = frame_multi(Bx, [y], 0, rows=Bx.index[Bx.R.notna() & Bx.I.notna() & Bx.low.notna() & (Bx.year <= 2021)])
    D = D5(s, Y); rz = -(s.R - s.R.mean()) / s.R.std(); fs = s.FS10.to_numpy(); Ii = s.I.to_numpy(); lo = s.low.to_numpy(); st = s.hq_state.to_numpy()
    for spec, cols, names in (("không kiểm soát bồi thường", [rz * fs, rz], ["Rz×FS10", "Rz"]),
                              ("có kiểm soát bồi thường (I, I×FS10)", [rz * fs, rz, Ii * fs, Ii], ["Rz×FS10", "Rz", "I×FS10", "I"]),
                              ("mức phủ xác định trước (×LowCov)", [rz * fs, rz, rz * fs * lo, rz * lo], ["Rz×FS10", "Rz", "Rz×FS10×LowCov", "Rz×LowCov"])):
        X = D.resid(D.within(np.column_stack(cols))); b = np.linalg.lstsq(X, D.Yt[:, 0], rcond=None)[0]; se = cl_se(X, D.Yt[:, 0] - X @ b, st)
        for j, nm in enumerate(names):
            rows.append(dict(outcome=y, dac_ta=spec, he_so=nm, beta=b[j], se_cum_bang=se[j], t=b[j] / se[j], n=len(s), NH=s.idrssd.nunique(), so_bang=len(np.unique(st)),
                             SD_R=float(s.R.std()), y_TB=float(Y.mean()), y_SD=float(Y.std())))
T = pd.DataFrame(rows); T.to_csv(OUTD / "L06_hpp.csv", index=False); pd.set_option("display.width", 250); print(T.round(4).to_string())
