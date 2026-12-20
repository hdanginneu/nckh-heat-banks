"""longdiff.py — mục 3 (LÀM SAU, THĂM DÒ, 17/12/2026): xu hướng nóng lên dài hạn theo footprint ngân hàng và thay đổi dài hạn của tỷ trọng cho vay NN.
Nhiệt: heat_county_year (gdd_ex29, 1981–2025). Footprint: trọng số tiền gửi analysis_year 2006 (deposit_weight_l1, tức chi nhánh 2005),
cố định để tránh việc ngân hàng tự dời chi nhánh theo khí hậu. Kết quả: phase1 farm_share (đất NN + vay SX NN)/tổng dư nợ, ngân hàng cộng đồng.
Một hồi quy thăm dò: Δshare(2022–24 − 2005–07) ~ ΔH + share0 + ln TA0 + mức nhiệt nền + FE division; SE cụm theo bang trụ sở.
Ghi out/longdiff_*.csv. Chỉ đọc các tệp gốc."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
import statsmodels.formula.api as smf
HERE = Path(__file__).resolve().parent; OUT = HERE / "out"
sys.path.insert(0, str(HERE.parent / "rq3_v5_posthoc"))
from v5_core import assert_local, PHASE1, MNT, panel                     # noqa: E402

HEAT = MNT / "_claude_eda/out/tab/heat_county_year.parquet"
FW = MNT / "_drive_latest/full_obs_2005_25_tmax30/PHASE2/phase2_footprint_weights_lag1.parquet"
assert_local(HEAT, FW, PHASE1)
SD = 234.79366746505397                                                    # σ nhiệt cấp ngân hàng của v3 (bank_scales.json)

h = pd.read_parquet(HEAT, columns=["county_fips", "year", "gdd_ex29"])
G = h.pivot(index="county_fips", columns="year", values="gdd_ex29")
yrs = np.array(G.columns)
base = G.loc[:, 1981:2005].mean(axis=1); late = G.loc[:, 2007:2024].mean(axis=1)
sel = (yrs >= 1981) & (yrs <= 2024); X = yrs[sel] - yrs[sel].mean()
Y = G.loc[:, sel].to_numpy(); slope = (np.nansum((Y - np.nanmean(Y, 1, keepdims=True)) * X, 1) / (X ** 2).sum()) * 10   # ngày–độ / thập kỷ
cty = pd.DataFrame(dict(dG=late - base, base=base, slope=slope), index=G.index)

fw = pd.read_parquet(FW, columns=["analysis_year", "idrssd", "county_fips", "deposit_weight_l1"])
fw = fw[(fw.analysis_year == 2006) & (fw.deposit_weight_l1 > 0)].copy(); fw["idrssd"] = fw.idrssd.astype(str)
fw = fw.join(cty, on="county_fips")
fw = fw.dropna(subset=["dG"])
bk = fw.groupby("idrssd").apply(lambda d: pd.Series(dict(
    dH=np.average(d.dG, weights=d.deposit_weight_l1) / SD, slope_b=np.average(d.slope, weights=d.deposit_weight_l1) / SD,
    base_H=np.average(d.base, weights=d.deposit_weight_l1) / SD, so_hat=len(d), w_phu=d.deposit_weight_l1.sum())), include_groups=False)

P = pd.read_parquet(PHASE1, columns=["idrssd", "year", "is_community_bank", "farm_share", "total_assets_kusd", "hq_state"])
P["idrssd"] = P.idrssd.astype(str)
e = P[P.year.between(2005, 2007) & (P.is_community_bank == 1)].groupby("idrssd").agg(share0=("farm_share", "mean"), n0=("farm_share", "count"),
                                                                                      ta0=("total_assets_kusd", "mean"), hq_state=("hq_state", "first"))
l = P[P.year.between(2022, 2024)].groupby("idrssd").agg(share1=("farm_share", "mean"), n1=("farm_share", "count"))
B = panel(); div = B.drop_duplicates("hq_state").set_index("hq_state").division
d = e[e.n0 >= 2].join(bk, how="inner").join(l, how="left")
d["song_sot"] = d.n1.fillna(0) >= 2; d["division"] = d.hq_state.map(div)
d["dshare_pp"] = 100 * (d.share1 - d.share0); d["share0_pp"] = 100 * d.share0; d["lnta0"] = np.log(d.ta0)
d.to_csv(OUT / "longdiff_bank.csv")

# mô tả: phơi nhiễm, sống sót theo nhóm phơi nhiễm
desc = dict(nh_dau_ky=len(d), nh_song_sot=int(d.song_sot.sum()), ty_le_song_sot=float(d.song_sot.mean()),
            dH_TB=float(d.dH.mean()), dH_SD=float(d.dH.std()), dH_p10=float(d.dH.quantile(.1)), dH_p90=float(d.dH.quantile(.9)),
            dH_ngay_do_TB=float(d.dH.mean() * SD), slope_TB_ngay_do_thap_ky=float(d.slope_b.mean() * SD),
            corr_dH_slope=float(d.dH.corr(d.slope_b)), corr_dH_base=float(d.dH.corr(d.base_H)),
            dH_SD_trong_division=float(d.dH.sub(d.groupby("division").dH.transform("mean")).std()))
d["q_dH"] = pd.qcut(d.dH, 4, labels=["Q1 (ít nóng lên)", "Q2", "Q3", "Q4 (nóng lên nhiều)"])
surv = d.groupby("q_dH", observed=True).agg(so_nh=("song_sot", "size"), ty_le_song_sot=("song_sot", "mean"), share0_TB=("share0_pp", "mean"),
                                            dshare_TB=("dshare_pp", "mean"), dH_TB=("dH", "mean")).reset_index()
s = d[d.song_sot].dropna(subset=["dshare_pp", "dH", "share0_pp", "lnta0", "base_H", "division", "hq_state"])
m = smf.ols("dshare_pp ~ dH + share0_pp + lnta0 + base_H + C(division)", data=s).fit(cov_type="cluster", cov_kwds={"groups": s.hq_state})
reg = pd.DataFrame(dict(he_so=m.params, se_cum_bang=m.bse, p=m.pvalues)).loc[["dH", "share0_pp", "lnta0", "base_H"]]
reg["n"] = int(m.nobs); reg["so_bang"] = s.hq_state.nunique(); reg["R2"] = m.rsquared
desc.update(n_hoi_quy=int(m.nobs), dshare_TB=float(s.dshare_pp.mean()), dshare_SD=float(s.dshare_pp.std()),
            corr_tho_dshare_dH=float(s.dshare_pp.corr(s.dH)), song_sot_corr_dH=float(d.song_sot.astype(float).corr(d.dH)))
pd.Series(desc).to_csv(OUT / "longdiff_desc.csv"); surv.to_csv(OUT / "longdiff_survival.csv", index=False); reg.to_csv(OUT / "longdiff_reg.csv")
pd.set_option("display.width", 200)
print(pd.Series(desc).round(4).to_string()); print(surv.round(4).to_string()); print(reg.round(4).to_string())
