"""J09 (LÀM SAU, 18/12/2026):
(a) Bảng 1 mô tả: mẫu ngân hàng (C1, C4 và các outcome mới) và mẫu hạt; N, số đơn vị, TB, SD, p10, p50, p90; đơn vị ghi rõ.
(b) Phân vị 90 của nhiệt theo khí hậu 1981–2005 của chính footprint: p90_b = phân vị 90 của W_{b,t}·GDD>29(1981..2005)/σ; tỷ lệ ngân hàng–năm có
    H_t > p90_b; khoảng cách p90 − TB khí hậu theo σ thô và theo σ phần dư; tương tự cho hạt (county_panel heat, σ thô hạt 232,7).
(c) Bảng 6.1 trên σ phần dư với CI đảo kiểm định: đầu bất lợi của CI90 đảo kiểm định × 2,5 (FS25) × σ phần dư của H (sau FE ngân hàng + division×năm,
    trên đúng mẫu của thống kê). C1–C3: CI đảo kiểm định của rq3_v5_posthoc (R = 2000); P1 (lãi suất): job J03 (R = 1000, có x_obs);
    P2 (nợ xấu vay SX NN): KHÔNG làm được (cần tệp 07 hỏng) — ghi giá trị v4. Ghi out/J09/."""
import json
import numpy as np, pandas as pd
from rf2 import R3, TH, panel, WG, theta_frame, D5, OUT, inv_ci, comb, e, stat_c, PHASE1, MNT, assert_local, HERE
OUTD = OUT / "J09"; OUTD.mkdir(exist_ok=True)
B = panel(); W, G, yrs, sd = WG(); pd.set_option("display.width", 250)


def desc(x, lab, unit, n_units=None):
    x = pd.Series(np.asarray(x, float)).dropna()
    return dict(bien=lab, don_vi=unit, n=len(x), so_don_vi=n_units, TB=x.mean(), SD=x.std(), p10=x.quantile(.1), p50=x.median(), p90=x.quantile(.9))


def resid_sd(s):
    """SD của H sau FE ngân hàng + division×năm trên mẫu s (định nghĩa 'σ phần dư' của bài)."""
    D = D5(s, np.zeros((len(s), 1))); h = B.loc[D.rows, "heat"].to_numpy(float)
    hw = D.within(h[:, None]); dy = R3.codes(s.reset_index().div_year); Dd = np.zeros((len(s), int(dy.max()) + 1)); Dd[np.arange(len(s)), dy] = 1
    U, sv, _ = np.linalg.svd(D.within(Dd), full_matrices=False); Q = U[:, sv > sv[0] * 1e-11]
    return float((hw[:, 0] - Q @ (Q.T @ hw[:, 0])).std())


# ---------------------------------------------------------------- (a) Bảng 1
rows = []
sC4, _ = theta_frame(B, TH["C4"]); sC1, YC1 = theta_frame(B, TH["C1"])
rows += [desc(sC4.farmshare_pre * 100, "FarmShare_pre (mẫu C4)", "điểm %", sC4.idrssd.nunique()),
         desc(sC4.FS10, "FS10 = FarmShare_pre/10", "đơn vị 10 điểm %"),
         desc(B.loc[sC4.index, "heat"], "Nhiệt H (mẫu C4)", "σ thô (1 = 234,8 ngày–độ GDD>29)"),
         desc(B.loc[sC4.index, "heat"] * 234.794, "Nhiệt H (mẫu C4)", "ngày–độ GDD>29 mùa vụ"),
         dict(bien="SD phần dư của H (FE NH + division×năm), mẫu C4", don_vi="σ thô", n=len(sC4), TB=np.nan, SD=resid_sd(sC4)),
         desc(np.exp(sC4.log_total_assets_l1) / 1000 if "log_total_assets_l1" in sC4 else np.nan, "Tổng tài sản t−1", "triệu USD (nếu log là kUSD)"),
         desc(sC4.liquidity_ratio_l1, "Tỷ lệ thanh khoản t−1", "điểm % tài sản (như panel)")]
for C in ("C1", "C2", "C3", "C4", "C5"):
    s, Y = theta_frame(B, TH[C]); th = TH[C]
    for j, hh in enumerate(th["hs"]):
        rows.append(desc(Y[:, j], f"{C}: {th['var']}_h{hh} (winsor, mẫu thống kê)", "điểm % (tổng dư nợ t−1; C4: tài sản)", s.idrssd.nunique()))
R1 = pd.read_csv(HERE.parent / "rq3_v5_reframe/out/R1_results.csv")
for y in ("SHR_h0", "LAG_h0", "LTL_h0"):
    r = R1[(R1.y == y) & (R1.khoi_nhiet == "t")].iloc[0]
    rows.append(dict(bien=f"R1: {y}", don_vi={"SHR_h0": "điểm % tỷ trọng", "LAG_h0": "% (100·Δln)", "LTL_h0": "% (100·Δln)"}[y], n=int(r.n), so_don_vi=int(r.NH), TB=r.tb_y, SD=r.sd_y))
m = json.load(open(OUT / "J03/jobs/P1.json")); rows.append(dict(bien="P1: Δ lãi suất vay SX NN t−1→t+1", don_vi="điểm %/năm", n=m["n"], so_don_vi=m["banks"], TB=m["mean_y"][0], SD=m["sd_y"][0]))
cp = pd.read_parquet(HERE.parent / "out/county_panel.parquet"); cp = cp[cp.year.between(2006, 2022)]
bu = cp.base_crop_kusd.where(cp.base_crop_kusd > 0)
rows += [desc(cp.crop / bu, "Hạt: doanh thu trồng trọt / gốc 2001–05", "lần", cp.fips.nunique()),
         desc(cp.indem_hd_main / 1000 / bu, "Hạt: bồi thường hạn–nhiệt–gió nóng / doanh thu gốc", "lần"),
         desc(cp.heat, "Hạt: nhiệt", "σ thô hạt (1 = 232,7 ngày–độ)")]
T1 = pd.DataFrame(rows); T1.to_csv(OUTD / "J09_bang1_mo_ta.csv", index=False); print(T1.round(4).to_string())

# ---------------------------------------------------------------- (b) phân vị 90 theo khí hậu 1981–2005
i0, i1 = list(yrs).index(1981), list(yrs).index(2005); rws = sC4.index.to_numpy()
S = np.asarray(W[rws] @ np.nan_to_num(G[:, i0:i1 + 1])) / sd
p90 = np.percentile(S, 90, axis=1); mu = S.mean(1); sdb = S.std(1, ddof=1); H = B.loc[rws, "heat"].to_numpy()
sres = resid_sd(sC4)
P90 = dict(mau="C4 (97.526 ngân hàng–năm, 2007–2024)", ty_le_H_vuot_p90_rieng=float((H > p90).mean()), ky_vong_neu_khi_hau_khong_doi=0.10,
           p90_tru_TB_khi_hau_sigma_tho_trung_vi=float(np.median(p90 - mu)), p90_tru_TB_theo_sigma_phan_du=float(np.median(p90 - mu) / sres),
           sd_khi_hau_rieng_trung_vi_sigma_tho=float(np.median(sdb)), sigma_phan_du=sres,
           ty_le_vuot_p90_theo_nam={int(y): float(((H > p90)[sC4.year.to_numpy() == y]).mean()) for y in range(2007, 2025)})
hc = pd.read_parquet(MNT / "_claude_eda/out/tab/heat_county_year.parquet", columns=["county_fips", "year", "gdd_ex29"])
g = hc.pivot(index="county_fips", columns="year", values="gdd_ex29"); p90c = g.loc[:, 1981:2005].quantile(.9, axis=1); late = g.loc[:, 2007:2024]
P90["hat_ty_le_hat_nam_2007_2024_vuot_p90_rieng"] = float((late.gt(p90c, axis=0)).to_numpy().mean())
P90["hat_p90_tru_TB_ngay_do_trung_vi"] = float((p90c - g.loc[:, 1981:2005].mean(1)).median())
json.dump(P90, open(OUTD / "J09_p90.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(P90, indent=1, ensure_ascii=False))

# ---------------------------------------------------------------- (c) Bảng 6.1 trên σ phần dư, CI đảo kiểm định
inv = pd.read_csv(HERE.parent / "rq3_v5_posthoc/out/step4_inversion.csv").set_index("C")
sup = pd.read_csv(HERE.parent / "rq3_v5_posthoc/out/step2_support_residuals.csv")
sresC = {C: float(sup[(sup.C == C) & (sup.bien == "H") & (sup.muc == "+division_x_nam")].sd.iloc[0]) for C in ("C1", "C2", "C3")}
rows = []
for C, lab, unit in (("C1", "C1 Tổn thất ròng cộng dồn 7 năm", "điểm % dư nợ"), ("C2", "C2 Dự phòng muộn − sớm", "điểm % dư nợ"), ("C3", "C3 Quá hạn sớm nợ đất NN", "điểm % dư nợ")):
    hi = float(inv.loc[C, "ci_dao_hi"]); hv4 = float(inv.loc[C, "ci_v4_hi"])
    rows.append(dict(thong_ke=lab, don_vi=unit, dau_bat_loi_CI90_dao=hi, dau_bat_loi_CI90_v4=hv4, FS25_moi_sigma_tho_dao=2.5 * hi, FS25_moi_sigma_tho_v4=2.5 * hv4,
                     sigma_phan_du=sresC[C], FS25_moi_sigma_phan_du_dao=2.5 * hi * sresC[C], FS25_cu_soc_021_v4=2.5 * hv4 * 0.21, R_dao=2000))
# P1 lãi suất: CI đảo kiểm định từ job J03
d = np.load(OUT / "J03/jobs/P1.npz"); th, _ = comb(d["bo"], d["Vo"], e(5, (0, 1)), np.array([1.0, 0.0])); ts, _ = comb(d["bp"], d["Vp"], e(5, (0, 1)), np.array([1.0, 0.0]))
xs, _ = comb(d["bp"], d["Vp"], e(5, (0, 1)), np.array([0.0, 1.0])); r = stat_c("P1", d["bo"], d["Vo"], d["bp"], d["Vp"], e(5, (0, 1)), np.array([1.0, 0.0]))
lo, hi = inv_ci(float(th), ts, xs, r["sd_perm"])
# σ phần dư trên mẫu P1: dựng lại mẫu như J03
import importlib.util; spec = importlib.util.spec_from_file_location("j3src", HERE / "J03_absolute.py")
src = open(HERE / "J03_absolute.py").read().split("run_lp(\"J03\"")[0]; ns = {}; exec(compile(src, "J03_build", "exec"), ns)
sP1 = R3.make_frame(ns["Bx"], "C5", "P1", 2); sres_p1 = resid_sd(sP1)
rows.append(dict(thong_ke="Lãi suất vay SX NN, t−1→t+1", don_vi="điểm %/năm (×100 = điểm cơ bản)", dau_bat_loi_CI90_dao=hi, dau_bat_loi_CI90_v4=r["ci90_hi"],
                 FS25_moi_sigma_tho_dao=2.5 * hi, FS25_moi_sigma_tho_v4=2.5 * r["ci90_hi"], sigma_phan_du=sres_p1, FS25_moi_sigma_phan_du_dao=2.5 * hi * sres_p1,
                 FS25_cu_soc_021_v4=2.5 * r["ci90_hi"] * 0.21, R_dao=1000))
rows.append(dict(thong_ke="Nợ xấu vay SX NN, đợt nóng hai năm (P2)", don_vi="điểm % dư nợ vay SX", dau_bat_loi_CI90_dao=np.nan, dau_bat_loi_CI90_v4=0.0739,
                 FS25_moi_sigma_tho_dao=np.nan, FS25_moi_sigma_tho_v4=2.5 * 0.0739, sigma_phan_du=np.nan, FS25_moi_sigma_phan_du_dao=np.nan,
                 FS25_cu_soc_021_v4=2.5 * 0.0739 * 0.21, R_dao=0, ghi_chu="KHÔNG chạy lại được: biến nợ xấu vay SX NN nằm trong tệp 07 hỏng"))
T6 = pd.DataFrame(rows); T6.to_csv(OUTD / "J09_bang61_sigma_phan_du.csv", index=False); print(T6.round(5).to_string())
