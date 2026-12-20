"""K2, K3 (LÀM SAU, 18/12/2026): dị biệt theo nhóm (tam phân vị) — khối nhiệt riêng mỗi nhóm [H·1g·FS10, H·1g·z, H·1g], FE ngân hàng + division×năm
chung, hoán vị năm thời tiết chung (R = 1000, seed v3). Hiệu giữa nhóm suy luận trên cùng π.
K2: độ phủ bảo hiểm của hạt — sh75 = diện tích có mức bao phủ ≥ 75% / tổng diện tích (sobcov, gói cá nhân; J08), TB 2001–05 ở hạt, cân theo footprint
    tiền gửi 2006 của ngân hàng (cần ≥ 50% trọng số có số). Tam phân vị theo ngân hàng. Outcome: C1 (NCOc_h6), C4 (LIQ_h0), tăng trưởng log vay SX NN
    (RCON1590, h0), tăng trưởng log vay đất NN (RCON1420, h0).
K3: quy mô (log tổng tài sản t−1 ở năm đầu của ngân hàng trong panel) và FarmShare_pre (tam phân vị theo ngân hàng) cho các outcome K1, h0 và h3.
    Với nhóm FarmShare: báo thêm tác động tuyệt đối tại FS10 trung bình của nhóm (β1g + FS̄10_g·β2g), vì bản thân FS là trục dị biệt.
Lệnh: list | run <job>... | report."""
import sys, json
import numpy as np, pandas as pd
from rf3 import R3, panel, run_job, summ, diff, OUT, MNT, stat_c, e
sys.path.insert(0, str(OUT.parents[1] / "rq3_v5_reframe2"))
K1Y = ["DEP", "DEPD", "DEPT", "LIQ", "T1A", "NIM", "ROA", "ALLL", "PROV", "NPL", "PDAG"]
J2 = [f"K2_{y}" for y in ("NCOc_h6", "LIQ_h0", "LAGP_h0", "LFL_h0")]
J3 = [f"K3{g}_{y}_h{h}" for g in ("size", "fs") for y in K1Y for h in (0, 3)]


def groups():
    B = panel()
    # K2: sh75 footprint
    T = pd.read_parquet(OUT.parents[1] / "rq3_v5_reframe2/out/J08/J08_tau_hat_nam.parquet")
    sh = T[T.year.between(2001, 2005)].groupby("fips").sh75.mean()
    fw = pd.read_parquet(MNT / "_drive_latest/full_obs_2005_25_tmax30/PHASE2/phase2_footprint_weights_lag1.parquet", columns=["analysis_year", "idrssd", "county_fips", "deposit_weight_l1"])
    fw = fw[(fw.analysis_year == 2006) & (fw.deposit_weight_l1 > 0)].copy(); fw["sh"] = fw.county_fips.astype(str).map(sh)
    g = fw.groupby(fw.idrssd.astype(str)).apply(lambda d: pd.Series(dict(cov=d.loc[d.sh.notna(), "deposit_weight_l1"].sum(),
                                                                         sh75=np.average(d.sh.dropna(), weights=d.loc[d.sh.notna(), "deposit_weight_l1"]) if d.sh.notna().any() else np.nan)), include_groups=False)
    g = g[g["cov"] >= 0.5].sh75
    ids = B.idrssd.astype(str)
    banks = pd.Series(ids.unique()); shb = banks.map(g); q = shb.quantile([1 / 3, 2 / 3]).to_numpy()
    tert = lambda v, q: np.where(v.isna(), np.nan, np.where(v <= q[0], 0, np.where(v <= q[1], 1, 2)))
    G = pd.DataFrame(index=B.index); G["sh75"] = ids.map(g).to_numpy(); G["g_cov"] = tert(ids.map(g), q)
    first = B.sort_values("year").drop_duplicates("idrssd").set_index("idrssd").log_total_assets_l1
    sz = ids.map(first.rename(lambda x: str(x))); qs = pd.Series(sz.unique()).quantile([1 / 3, 2 / 3]).to_numpy()
    G["g_size"] = tert(sz.reset_index(drop=True), qs)
    fsb = B.drop_duplicates("idrssd").farmshare_pre; qf = fsb.quantile([1 / 3, 2 / 3]).to_numpy()
    G["g_fs"] = tert(B.farmshare_pre.reset_index(drop=True), qf)
    cuts = dict(sh75_tam_phan_vi=q.tolist(), log_TA_tam_phan_vi=qs.tolist(), FarmShare_tam_phan_vi=qf.tolist())
    return G, cuts


def run(names):
    from K1_bank_axis import build as k1build
    from J04_J06_jobs import build4
    G, cuts = groups(); (OUT / "K23").mkdir(exist_ok=True); json.dump(cuts, open(OUT / "K23/cuts.json", "w"), indent=1)
    Bk = None; B4 = None
    for n in names:
        try:
            if n.startswith("K2_"):
                y = n[3:]
                if y in ("LAGP_h0", "LFL_h0"):
                    B4 = B4 if B4 is not None else build4(); Bx = B4
                else: Bx = panel()
                h = int(y.split("_h")[1]); gs = pd.Series(G.g_cov.to_numpy(), index=Bx.index)
                run_job("K23", n, Bx, [y], h=h, rows=Bx.index[gs.notna()], groups=gs, ng=3)
            else:
                gname, rest = n[2:].split("_", 1); y, hh = rest.rsplit("_", 1); h = int(hh[1:])
                Bk = Bk if Bk is not None else k1build()
                gs = pd.Series(G["g_size" if gname == "size" else "g_fs"].to_numpy(), index=Bk.index)
                run_job("K23", n, Bk, [f"{y}_h{h}"], h=h, rows=Bk.index[gs.notna()], groups=gs, ng=3)
            print("xong", n, flush=True)
        except Exception:
            import traceback; (OUT / "K23").mkdir(exist_ok=True); open(OUT / "K23" / f"{n}.ERROR.txt", "w").write(traceback.format_exc()); print("LỖI", n, flush=True)


def report():
    B = panel(); G, cuts = groups(); pd.set_option("display.width", 300)
    S = summ("K23", J2 + J3); S.to_csv(OUT / "K23/K23_by_group.csv", index=False)
    D = []
    for n in J2 + J3:
        if not (OUT / "K23/jobs" / f"{n}.npz").exists(): continue
        for coef in ("beta2", "abs"):
            D.append(diff("K23", n, 0, 2, coef=coef))
    D = pd.DataFrame(D); D.to_csv(OUT / "K23/K23_diff_T1_T3.csv", index=False)
    # tác động tuyệt đối tại FS10 trung bình của nhóm (nhóm FarmShare)
    fsm = B.assign(g=G.g_fs.to_numpy()).groupby("g").FS10.mean().to_dict(); A = []
    for n in [j for j in J3 if j.startswith("K3fs")]:
        f = OUT / "K23/jobs" / f"{n}.npz"
        if not f.exists(): continue
        d = np.load(f); m = json.load(open(f.with_suffix(".json")))
        for g in range(3):
            r = stat_c(n, d["bo"], d["Vo"], d["bp"], d["Vp"], e(15, (5 * g + 4, 1), (5 * g, fsm[g])), np.array([1.0]))
            A.append(dict(job=n, nhom=g, FS10_TB=fsm[g], tuyet_doi_tai_FS_nhom=r["theta"], ci90=f"[{r['ci90_lo']:.4f}; {r['ci90_hi']:.4f}]", p=r["p_RI"],
                          tuyet_doi_sigma_phan_du=r["theta"] * m["sres"]))
    A = pd.DataFrame(A); A.to_csv(OUT / "K23/K23_fs_groupmean_abs.csv", index=False)
    print(json.dumps(cuts)); print(S[["job", "nhom", "n_nhom", "beta2", "ci90_lo", "ci90_hi", "p_RI", "FS25_tuyet_doi_sigma_tho", "FS25_p", "FS25_tuyet_doi_sigma_phan_du"]].round(4).to_string())
    print(D.round(4).to_string()); print(A.round(4).to_string())


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "list": print("\n".join(J2 + J3))
    elif c == "run": run(sys.argv[2:])
    elif c == "report": report()
