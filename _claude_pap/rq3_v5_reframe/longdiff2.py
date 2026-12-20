"""longdiff2.py — R4 (LÀM SAU, THĂM DÒ, 17/12/2026): xu hướng nóng lên dài hạn theo footprint và thay đổi dài hạn 2000–04 → 2019–23.
Xu hướng: độ dốc OLS của GDD > 29°C (ngày–độ) theo năm 1981–2024 ở từng hạt (heat_county_year), cân theo footprint tiền gửi analysis_year 2001
(SOD 2000; rq3_e41/out/fw_1995_2006.parquet), cố định. Đơn vị: ngày–độ mỗi thập kỷ.
Outcome (ngân hàng có số ở cả hai kỳ):
  ΔFS  = tỷ trọng cho vay NN (đất NN + vay SX NN)/tổng dư nợ, TB 2019–23 (phase1) − TB 2000–04 (Call Report E41), điểm %;
  ΔDAG = tỷ trọng tiền gửi chi nhánh ở hạt nông nghiệp, TB analysis_year 2020–24 (SOD 2019–23; phase2 footprint) − TB analysis_year 2001–05
         (SOD 2000–04; E41), điểm %. Hạt nông nghiệp = tercile trên của (doanh thu trồng trọt BEA TB 2001–05 / tổng tiền gửi SOD của hạt, 2005).
Hồi quy: Δy ~ xu hướng + FS ban đầu + ln tổng tài sản ban đầu + FE division (đặc tả yêu cầu); bản thêm mức nhiệt nền 1981–2000. SE cụm theo bang trụ sở.
Chỉ đọc tệp gốc. Ghi out/R4_*.csv."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
import statsmodels.formula.api as smf
HERE = Path(__file__).resolve().parent; OUT = HERE / "out"
sys.path.insert(0, str(HERE.parent / "rq3_v5_posthoc"))
from v5_core import assert_local, PHASE1, MNT, panel                     # noqa: E402

E41 = HERE.parent / "rq3_e41/out"; HEAT = MNT / "_claude_eda/out/tab/heat_county_year.parquet"
FW = MNT / "_drive_latest/full_obs_2005_25_tmax30/PHASE2/phase2_footprint_weights_lag1.parquet"; COUNTY = HERE.parent / "out/county_panel.parquet"
assert_local(HEAT, FW, PHASE1, COUNTY, E41 / "fw_1995_2006.parquet", E41 / "cr_1994_2004.parquet", E41 / "hq_1995_2006.parquet")

h = pd.read_parquet(HEAT, columns=["county_fips", "year", "gdd_ex29"]); h["cf"] = pd.to_numeric(h.county_fips)
G = h.pivot(index="cf", columns="year", values="gdd_ex29"); yy = np.arange(1981, 2025); X = yy - yy.mean()
Yg = G.loc[:, 1981:2024].to_numpy()
slope = 10 * ((Yg - Yg.mean(1, keepdims=True)) @ X) / (X ** 2).sum()
cty = pd.DataFrame(dict(slope=slope, base=G.loc[:, 1981:2000].mean(1)), index=G.index)

# hạt nông nghiệp: doanh thu trồng trọt gốc / tổng tiền gửi SOD 2005 của hạt
cp = pd.read_parquet(COUNTY, columns=["fips", "base_crop_kusd"]).drop_duplicates("fips"); cp["cf"] = pd.to_numeric(cp.fips)
fwl = pd.read_parquet(FW, columns=["analysis_year", "idrssd", "county_fips", "county_deposits_kusd", "deposit_weight_l1"])
fwl["cf"] = pd.to_numeric(fwl.county_fips); fwl["idrssd"] = pd.to_numeric(fwl.idrssd)
dep05 = fwl[fwl.analysis_year == 2006].groupby("cf").county_deposits_kusd.sum()             # SOD 2005
ai = cp.set_index("cf").base_crop_kusd.div(dep05).dropna(); ai = ai[np.isfinite(ai)]
agc = set(ai[ai >= ai.quantile(2 / 3)].index)

fwe = pd.read_parquet(E41 / "fw_1995_2006.parquet"); fwe = fwe[fwe.deposit_weight_l1 > 0]
w01 = fwe[fwe.analysis_year == 2001].join(cty, on="county_fips").dropna(subset=["slope"])
bk = w01.groupby("idrssd").apply(lambda d: pd.Series(dict(trend=np.average(d.slope, weights=d.deposit_weight_l1),
                                                          base_heat=np.average(d.base, weights=d.deposit_weight_l1))), include_groups=False)
dag0 = fwe[fwe.analysis_year.between(2001, 2005)].assign(ag=lambda d: d.county_fips.isin(agc) * d.deposit_weight_l1).groupby(["idrssd", "analysis_year"]).ag.sum().groupby("idrssd").mean()
dag1 = fwl[fwl.analysis_year.between(2020, 2024) & (fwl.deposit_weight_l1 > 0)].assign(ag=lambda d: d.cf.isin(agc) * d.deposit_weight_l1).groupby(["idrssd", "analysis_year"]).ag.sum().groupby("idrssd").mean()

cr = pd.read_parquet(E41 / "cr_1994_2004.parquet", columns=["idrssd", "year", "farmland_loans_kusd", "ag_production_loans_kusd", "total_loans_kusd", "total_assets_kusd"])
cr = cr[cr.year.between(2000, 2004) & (cr.total_loans_kusd > 0)]
cr["fs"] = (cr.farmland_loans_kusd + cr.ag_production_loans_kusd) / cr.total_loans_kusd
e = cr.groupby("idrssd").agg(fs0=("fs", "mean"), n0=("fs", "count"), ta0=("total_assets_kusd", "mean"))
P = pd.read_parquet(PHASE1, columns=["idrssd", "year", "farm_share"]); P["idrssd"] = pd.to_numeric(P.idrssd)
l = P[P.year.between(2019, 2023)].groupby("idrssd").agg(fs1=("farm_share", "mean"), n1=("farm_share", "count"))
hq = pd.read_parquet(E41 / "hq_1995_2006.parquet"); hq = hq[hq.year == 2001].set_index("idrssd").hq_county_fips_l1
B = panel(); st2div = B.assign(sf=pd.to_numeric(B.hq_county_fips_l1, errors="coerce") // 1000).dropna(subset=["sf"]).drop_duplicates("sf").set_index("sf").division
st2ab = B.assign(sf=pd.to_numeric(B.hq_county_fips_l1, errors="coerce") // 1000).dropna(subset=["sf"]).drop_duplicates("sf").set_index("sf").hq_state

d = e[e.n0 >= 3].join(bk, how="inner").join(l, how="left").join(dag0.rename("dag0"), how="left").join(dag1.rename("dag1"), how="left")
d["sf"] = d.index.map(hq) // 1000; d["division"] = d.sf.map(st2div); d["state"] = d.sf.map(st2ab)
d["song_sot"] = d.n1.fillna(0) >= 3
d["dFS"] = 100 * (d.fs1 - d.fs0); d["dDAG"] = 100 * (d.dag1 - d.dag0); d["FS0"] = 100 * d.fs0; d["lnta0"] = np.log(d.ta0); d["DAG0"] = 100 * d.dag0
d.to_csv(OUT / "R4_bank.csv")
desc = dict(nh_2000_04=len(d), nh_song_sot=int(d.song_sot.sum()), ty_le_song_sot=float(d.song_sot.mean()), so_hat_nong_nghiep=len(agc),
            trend_TB_ngay_do_thap_ky=float(d.trend.mean()), trend_SD=float(d.trend.std()), trend_p10=float(d.trend.quantile(.1)), trend_p90=float(d.trend.quantile(.9)),
            trend_SD_trong_division=float(d.trend.sub(d.groupby("division").trend.transform("mean")).std()), corr_trend_base=float(d.trend.corr(d.base_heat)),
            corr_trend_FS0=float(d.trend.corr(d.FS0)), corr_song_sot_trend=float(d.song_sot.astype(float).corr(d.trend)))
d["q"] = pd.qcut(d.trend, 4, labels=["Q1 (ít nóng lên)", "Q2", "Q3", "Q4 (nóng lên nhiều)"])
surv = d.groupby("q", observed=True).agg(so_nh=("song_sot", "size"), ty_le_song_sot=("song_sot", "mean"), trend_TB=("trend", "mean"), FS0_TB=("FS0", "mean"),
                                         dFS_TB=("dFS", "mean"), dDAG_TB=("dDAG", "mean")).reset_index()
rows = []
for y in ("dFS", "dDAG"):
    for spec, extra in (("yêu cầu: + FS0 + ln TA0 + FE division", ""), ("+ mức nhiệt nền 1981–2000", " + base_heat")):
        ctrl = "FS0 + lnta0" + (" + DAG0" if y == "dDAG" else "") + extra
        s = d[d.song_sot].dropna(subset=[y, "trend", "FS0", "lnta0", "division", "state", "base_heat"] + (["DAG0"] if y == "dDAG" else []))
        m = smf.ols(f"{y} ~ trend + {ctrl} + C(division)", data=s).fit(cov_type="cluster", cov_kwds={"groups": s.state})
        rows.append(dict(outcome={"dFS": "Δ tỷ trọng cho vay NN (điểm %)", "dDAG": "Δ tỷ trọng tiền gửi ở hạt NN (điểm %)"}[y], dac_ta=spec,
                         he_so_trend=m.params["trend"], se_cum_bang=m.bse["trend"], p=m.pvalues["trend"],
                         tac_dong_1SD_trend=m.params["trend"] * d.trend.std(), n=int(m.nobs), so_bang=s.state.nunique(), R2=m.rsquared,
                         y_TB=float(s[y].mean()), y_SD=float(s[y].std())))
R = pd.DataFrame(rows)
pd.Series(desc).to_csv(OUT / "R4_desc.csv"); surv.to_csv(OUT / "R4_survival.csv", index=False); R.to_csv(OUT / "R4_reg.csv", index=False)
pd.set_option("display.width", 250); print(pd.Series(desc).round(4).to_string()); print(surv.round(3).to_string()); print(R.round(4).to_string())
