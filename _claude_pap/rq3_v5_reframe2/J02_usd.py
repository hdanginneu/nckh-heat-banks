"""J02 (LÀM SAU, 18/12/2026): công thức của "≤ 1,1 USD trên 100 USD doanh thu mất" và các biến thể. Chỉ đọc kết quả đã có:
rq3_v5_posthoc/out/step3_passthrough.csv (pass-through, tập AR), step7_fs.csv (C1 bỏ dòng rò rỉ), rq3_v5_reframe/out/R3_usd_conversion.csv (k),
R5_negative_control.csv (NCO phi NN). Ghi out/J02/.

Định nghĩa (bước 3 của rq3_v5_posthoc): y = NCOc_h6 (NCO cộng dồn t..t+6, điểm % tổng dư nợ t−1); R = ln[TB doanh thu trồng trọt t, t+1 của footprint]
− ln[doanh thu gốc 2001–05] (log-điểm); D = FS10·R. Mô hình cấu trúc y = b·D + … ⇒ b = Δy (điểm % TL) trên 1 đơn vị FS10 × 1 log-điểm doanh thu.
Tập AR 90% của b = {b0: p_hoán vị(θ − b0·π2) > 0,10}, với θ = β2 của y, π2 = β2 của D, cùng mẫu (57.778), lưới [−1; 1] bước 0,005.
Quy đổi: ngân hàng FarmShare f có dư nợ NN = f·TL; doanh thu trồng trọt của người vay = k·dư nợ NN. Doanh thu mất tỷ lệ L ⇒ ΔR = ln(1−L);
NCO tăng (USD) = (−b·10f·ΔR/100)·TL; doanh thu mất (USD) = L·k·f·TL ⇒ USD NCO / 100 USD doanh thu mất = 10·(−b)·(−ln(1−L)) / (L·k) — không phụ thuộc f.
Cận bất lợi (NCO tăng) ứng với b âm nhất trong tập (b_lo = −0,125)."""
import json, numpy as np, pandas as pd
from pathlib import Path
HERE = Path(__file__).resolve().parent; OUTD = HERE / "out/J02"; OUTD.mkdir(parents=True, exist_ok=True)
P = HERE.parent / "rq3_v5_posthoc/out"; Q = HERE.parent / "rq3_v5_reframe/out"
pt = pd.read_csv(P / "step3_passthrough.csv").set_index("C").loc["C1"]; s7 = pd.read_csv(P / "step7_fs.csv")
leak = s7[(s7.C == "C1") & s7.ban.str.contains("rò rỉ")].iloc[0]; K = pd.read_csv(Q / "R3_usd_conversion.csv"); NC = pd.read_csv(Q / "R5_negative_control.csv")
k_med = float(K.iloc[0].k_doanh_thu_tren_1USD_du_no_NN); k25, k75 = float(K.iloc[1].k_doanh_thu_tren_1USD_du_no_NN), float(K.iloc[2].k_doanh_thu_tren_1USD_du_no_NN)
L = 0.10; dR = -np.log(1 - L); usd = lambda b, k: 10 * b * dR / (L * k)
pi2 = abs(float(pt.pi2)); z = 1.6449
cands = [("Tập AR 90% (cách đã báo): b_lo", -float(pt.AR90_luoi_1.strip("[]").split(";")[0]), "có (AR)"),
         ("Wald: cận trên CI90 của θ_C1 trên mẫu pass-through / |π2|", (float(pt.theta_cung_mau) + z * float(pt.sd_theta) * max(1, float(pt.kappa))) / pi2, "không (π2 cố định)"),
         ("Wald: cận trên CI90 của C1 v4 (mẫu chính 59.172) / |π2|", 0.0186434 / pi2, "không; π2 lấy từ mẫu pass-through"),
         ("Wald: cận trên CI90 của C1 bỏ dòng rò rỉ / |π2|", float(leak.ci90_hi) / pi2, "không; π2 lấy từ mẫu pass-through")]
rows = [dict(nguon_can=lab, b_bat_loi=b, tinh_bat_dinh_cua_pi2=u, USD_k_trung_vi=usd(b, k_med), USD_k_p25=usd(b, k25), USD_k_p75=usd(b, k75)) for lab, b, u in cands]
T = pd.DataFrame(rows); T.to_csv(OUTD / "J02_usd_variants.csv", index=False)
facts = dict(AR90_C1=pt.AR90_luoi_1, AR_luoi="[−1; 1] bước 0,005", n_mau_pass_through=int(pt.n), theta_C1_mau_PT=float(pt.theta_cung_mau), sd_theta=float(pt.sd_theta),
             pi2=float(pt.pi2), sd_pi2=float(pt.sd_pi2), F_hoan_vi=float(pt.F_hoan_vi), k_trung_vi_FS20_30=k_med, k_p25=k25, k_p75=k75,
             C1_bo_ro_ri=dict(theta=float(leak.theta), ci90=[float(leak.ci90_lo), float(leak.ci90_hi)], p=float(leak.p_RI), n=int(leak.n)),
             NCO_phi_NN=NC[["outcome", "beta2", "ci90_lo", "ci90_hi", "p_RI", "n"]].to_dict("records"))
json.dump(facts, open(OUTD / "J02_facts.json", "w"), indent=1, ensure_ascii=False, default=float)
pd.set_option("display.width", 250); print(T.round(4).to_string()); print(json.dumps(facts, indent=1, ensure_ascii=False, default=float))
