"""jobs.py — các job POST HOC v5 (17/12/2026). Lệnh: list | selftest | prep | support | run <id> [<id> ...]
Mỗi job lưu out/jobs/<id>.npz (bo, Vo: β và (X̃′X̃)⁻¹ với nhiệt quan sát; bp, Vp: với từng hoán vị) và <id>.json (mẫu, cấu hình).
Mọi phân tích ở đây là làm sau (post hoc), không thuộc PAP v3 hay PAP nào khác."""
import sys, time, json
import numpy as np, pandas as pd
from scipy import stats as sst
from v5_core import (R3, TH, FAM, OUT, JOBS, CACHE, COUNTY, PHASE1, CR_E41, SEED_DL, panel, WG, pis, theta_frame, D5, run_perms,
                     save_job, MNT)

SEED_V3 = R3.CONFIG["SEED_V3"]; YV3 = range(2006, 2025); YDL = range(2001, 2025)
Z = list(R3.Z_INT)


def h_obs(B, D):
    return B.loc[D.rows, "heat"].to_numpy(float)


def perm_fn(D):
    W, G, yrs, sd = WG()
    return lambda pi: [R3.perm_heat(W, G, yrs, sd, D.rows, D.year, pi)]


def meta_of(s, extra=None):
    m = dict(post_hoc=True, n=len(s), banks=int(s.idrssd.nunique()), t_first=int(s.year.min()), t_last=int(s.year.max()),
             shock_years=int(s.year.nunique()))
    m.update(extra or {}); return m


def climate():
    """Gbar = GDD>29 trung bình 1981–2005 của từng hạt (cùng thứ tự hạt với W)."""
    W, G, yrs, sd = WG()
    i0, i1 = int(np.where(yrs == 1981)[0][0]), int(np.where(yrs == 2005)[0][0])
    return np.nanmean(G[:, i0:i1 + 1], axis=1), G[:, i0:i1 + 1]


# ------------------------------------------------ biến phụ ------------------------------------------------
def county_order():
    h = pd.read_parquet(R3.TAB / "heat_county_year.parquet", columns=["county_fips"])
    return np.sort(h.county_fips.unique())


def crop_R():
    """R_{b,t} = Σ_c w_{b,t,c}·[ln((crop_{c,t}+crop_{c,t+1})/2) − ln(gốc 2001–05)] / Σ_{c có số} w; độ phủ ≥ 0,5 (như R1 của run_rob)."""
    B = panel(); W, G, yrs, sd = WG(); cty = county_order()
    cp = pd.read_parquet(COUNTY, columns=["fips", "year", "crop_kusd", "base_crop_kusd"]); cp["fips"] = cp.fips.astype(str)
    crop = cp.pivot_table(index="fips", columns="year", values="crop_kusd").reindex(index=cty)
    base = cp.groupby("fips").base_crop_kusd.first().reindex(cty).to_numpy()
    R = np.full(len(B), np.nan); cov = np.zeros(len(B)); yrsB = B.year.to_numpy()
    tot = np.asarray(W.sum(axis=1)).ravel()
    for t in range(2006, 2022):
        if t not in crop.columns or t + 1 not in crop.columns: continue
        a, b2 = crop[t].to_numpy(float), crop[t + 1].to_numpy(float)
        r = np.where((a > 0) & (b2 > 0) & (base > 0), np.log((a + b2) / 2) - np.log(np.where(base > 0, base, 1)), np.nan)
        av = ~np.isnan(r); sel = np.where(yrsB == t)[0]
        num = W[sel] @ np.where(av, r, 0.0); den = W[sel] @ av.astype(float)
        R[sel] = np.where(den > 0, num / np.where(den > 0, den, 1), np.nan); cov[sel] = den / np.where(tot[sel] > 0, tot[sel], 1)
    return np.where(cov >= 0.5, R, np.nan), cov


def fs_clean():
    """FarmShare 'sạch' = TB 2002–04 của (đất NN + vay SX NN)/tổng dư nợ, từ Call Report trước mẫu của E41 (rq3_e41/out/cr_1994_2004)."""
    cr = pd.read_parquet(CR_E41, columns=["idrssd", "year", "farmland_loans_kusd", "ag_production_loans_kusd", "total_loans_kusd"])
    cr = cr[cr.year.between(2002, 2004) & (cr.total_loans_kusd > 0)].copy()
    cr["fs"] = (cr.farmland_loans_kusd + cr.ag_production_loans_kusd) / cr.total_loans_kusd
    g = cr.dropna(subset=["fs"]).groupby("idrssd").fs.agg(["mean", "count"])
    g.index = g.index.astype(str)
    return g


def fs_pre_rebuild():
    """Dựng lại farmshare_pre và năm cuối cửa sổ (fs_pre_last) từ phase1, KHÔNG mở 02_bank_exposure_group (dataless).
    Thử vài định nghĩa; chọn định nghĩa khớp cột farmshare_pre của panel_v3. Ghi out/cache/fs_pre_rebuild.parquet + kiểm."""
    f = CACHE / "fs_pre_rebuild.parquet"
    if f.exists(): return pd.read_parquet(f)
    B = panel()
    P = pd.read_parquet(PHASE1, columns=["idrssd", "year", "is_community_bank", "farmland_loans_kusd", "ag_production_loans_kusd",
                                         "total_loans_kusd", "farm_share"])
    P["idrssd"] = P.idrssd.astype(str)
    P = P.drop_duplicates(["idrssd", "year"]).sort_values(["idrssd", "year"])
    P["fs_calc"] = (P.farmland_loans_kusd + P.ag_production_loans_kusd) / P.total_loans_kusd.where(P.total_loans_kusd > 0)
    ref = B.drop_duplicates("idrssd").set_index("idrssd").farmshare_pre
    cand = {}
    for nm, col, cb in (("farm_share|cb", "farm_share", True), ("fs_calc|cb", "fs_calc", True), ("farm_share|all", "farm_share", False),
                        ("fs_calc|all", "fs_calc", False)):
        d = P[P[col].notna() & (P.is_community_bank.astype(bool) if cb else True)]
        pre = d.groupby("idrssd").head(3).groupby("idrssd").agg(fs_pre=(col, "mean"), fs_pre_last=("year", "max"), n_pre=("year", "size"))
        j = pre.join(ref, how="inner"); ok = (j.fs_pre - j.farmshare_pre).abs() < 1e-9
        cand[nm] = dict(pre=pre, match=float(ok.mean()), n_common=len(j), n_ref=int(ref.notna().sum()))
    best = max(cand, key=lambda k: cand[k]["match"])
    pre = cand[best]["pre"]; pre.to_parquet(f)
    m = B[B.year.between(2007, 2024) & B.heat.notna()].join(pre.fs_pre_last, on="idrssd")
    chk = dict(dinh_nghia_chon=best, ty_le_khop={k: (v["match"], v["n_common"], v["n_ref"]) for k, v in cand.items()},
               ty_le_dong_ro_ri=float((m.fs_pre_last >= m.year).mean()), D35_checks_d=0.0871,
               nh_cua_so_ket_thuc_2007=int(pre.fs_pre_last.eq(2007).sum()))
    json.dump(chk, open(CACHE / "fs_pre_rebuild_check.json", "w"), indent=1, ensure_ascii=False)
    return pre


# ------------------------------------------------ job ------------------------------------------------
def j_core(C):
    """θ của v4 (C1–C5), lưu β cả 5 hệ số nhiệt; cột y phụ x_obs = H×FS10 quan sát (cho đảo kiểm định, bước 4). R=2000 (C2: 10.000)."""
    B = panel(); th = TH[C]; s, Y = theta_frame(B, th)
    D = D5(s, np.column_stack([Y, (s.heat * s.FS10).to_numpy(float)]))
    R = 10000 if C == "C2" else 2000
    bo, Vo, bp, Vp = run_perms(D, perm_fn(D), pis(SEED_V3, R, YV3), [h_obs(B, D)])
    save_job(f"core_{C}", bo=bo, Vo=Vo, bp=bp, Vp=Vp, meta=meta_of(s, dict(C=C, hs=th["hs"], w=th["w"], ycols=[f"{th['var']}_h{h}" for h in th["hs"]] + ["x_obs"], R=R, seed=SEED_V3)))


def j_spline(C, kind):
    """Spline theo A = H − khí hậu 1981–2005 (đơn vị σ), nút ở q90 của A trong mẫu. lit: [A·1(A≤q90), (A−q90)+] đúng như yêu cầu
    (không liên tục tại nút); cont: [min(A,q90), (A−q90)+] (liên tục). Mỗi đoạn nhân với FS10, z và đứng riêng (như H trong v4)."""
    B = panel(); th = TH[C]; s, Y = theta_frame(B, th); D = D5(s, Y)
    W, G, yrs, sd = WG(); Gbar, _ = climate(); clim = (W[D.rows] @ Gbar) / sd
    A = h_obs(B, D) - clim; q90 = float(np.quantile(A, 0.9))
    def basis(a): return [a * (a <= q90) if kind == "lit" else np.minimum(a, q90), np.maximum(a - q90, 0.0)]
    hf = perm_fn(D)
    bo, Vo, bp, Vp = run_perms(D, lambda pi: basis(hf(pi)[0] - clim), pis(SEED_V3, 1000, YV3), basis(A))
    save_job(f"spline_{C}_{kind}", bo=bo, Vo=Vo, bp=bp, Vp=Vp, meta=meta_of(s, dict(C=C, kind=kind, hs=th["hs"], w=th["w"], q90=q90,
             share_above=float((A > q90).mean()), A_sd=float(A.std()), A_mean=float(A.mean()), R=1000, seed=SEED_V3,
             cols="[lo·FS10, lo·z_size, lo·z_liq, lo·z_lat, lo, hi·FS10, hi·z_size, hi·z_liq, hi·z_lat, hi]")))


_R = {}
def j_pt(C):
    """Pass-through: D = FS10·R; Y = [y_h..., D] trên mẫu θ ∩ {R có số}; cùng X nên β2(D) = π2 (first stage) và γ(b0) = θ − b0·π2."""
    B = panel(); th = TH[C]
    if "R" not in _R: _R["R"], _R["cov"] = crop_R()
    Rv = pd.Series(_R["R"], index=B.index)
    s, Y = theta_frame(B, th, rows=B.index[Rv.notna()])
    Dv = (s.FS10 * Rv.loc[s.index]).to_numpy(float)
    D = D5(s, np.column_stack([Y, Dv]))
    bo, Vo, bp, Vp = run_perms(D, perm_fn(D), pis(SEED_V3, 1000, YV3), [h_obs(B, D)])
    save_job(f"pt_{C}", bo=bo, Vo=Vo, bp=bp, Vp=Vp, meta=meta_of(s, dict(C=C, hs=th["hs"], w=th["w"], ycols=[f"{th['var']}_h{h}" for h in th["hs"]] + ["D"],
             R_mean=float(Rv.loc[s.index].mean()), R_sd=float(Rv.loc[s.index].std()), D_sd=float(Dv.std()), R=1000, seed=SEED_V3)))


def j_dl():
    """NCO năm s (NCOc_h0 = 100·(CO−REC)_s / dư nợ s−1) trên H(s−k) với k = 0..6. H(s−k) = W_{b,s}·G(s−k)/σ: trọng số tiền gửi năm s
    (footprint không có năm 2001–2004), thời tiết năm s−k. Hoán vị chung năm thời tiết 2001–2024, seed 20261217. FE như v4."""
    B = panel(); s = R3.make_frame(B, "C1", "NCOc_h0", 0); D = D5(s, s.NCOc_h0.to_numpy(float))
    W, G, yrs, sd = WG(); ys = np.unique(D.year)
    def hs(pm): return [R3.perm_heat(W, G, yrs, sd, D.rows, D.year, {t: pm[t - k] for t in ys}) for k in range(7)]
    obs = hs({y: y for y in YDL})
    dev0 = float(np.max(np.abs(obs[0] - h_obs(B, D))))
    bo, Vo, bp, Vp = run_perms(D, hs, pis(SEED_DL, 1000, YDL), obs, batch=2)
    save_job("dl", bo=bo, Vo=Vo, bp=bp, Vp=Vp, meta=meta_of(s, dict(y="NCOc_h0", lags=list(range(7)), R=1000, seed=SEED_DL, years_perm=[2001, 2024],
             max_abs_H0_minus_panel_heat=dev0, cols="khối k: [H_k·FS10, H_k·z_size, H_k·z_liq, H_k·z_lat, H_k], k = 0..6")))


def j_nofe(C):
    """Bỏ FE ngân hàng: chỉ FE division×năm; thêm mức FS10, z_size, z_liq, z_lat (trước đây bị FE ngân hàng hấp thụ)."""
    B = panel(); th = TH[C]; s, Y = theta_frame(B, th); D = D5(s, Y, bank_fe=False, extra_fixed=["FS10"] + Z)
    bo, Vo, bp, Vp = run_perms(D, perm_fn(D), pis(SEED_V3, 1000, YV3), [h_obs(B, D)])
    save_job(f"nofe_{C}", bo=bo, Vo=Vo, bp=bp, Vp=Vp, meta=meta_of(s, dict(C=C, hs=th["hs"], w=th["w"], R=1000, seed=SEED_V3)))


def spj_splits(years):
    T = len(years)
    if T % 2 == 0: return {"a": (years[:T // 2], years[T // 2:])}
    return {"a": (years[:T // 2], years[T // 2:]), "b": (years[:T // 2 + 1], years[T // 2 + 1:])}


def j_spj(C, split, part):
    """Một nửa của split-panel jackknife theo năm: giữ y đã winsor trên mẫu đầy đủ, chỉ cắt mẫu ước lượng theo năm."""
    B = panel(); th = TH[C]; s, Y = theta_frame(B, th)
    yrs_ = sorted(s.year.unique()); half = spj_splits(yrs_)[split][part]
    m = s.year.isin(half).to_numpy(); s2 = s[m]; D = D5(s2, Y[m])
    bo, Vo, bp, Vp = run_perms(D, perm_fn(D), pis(SEED_V3, 1000, YV3), [h_obs(B, D)])
    save_job(f"spj_{C}_{split}{part}", bo=bo, Vo=Vo, bp=bp, Vp=Vp, meta=meta_of(s2, dict(C=C, hs=th["hs"], w=th["w"], years=[int(x) for x in half], R=1000, seed=SEED_V3)))


def j_fs(C, mode):
    """mode fsc: FS10 = 10 × FS 2002–04 (E41); fso: FS10 gốc nhưng chỉ NH có FS 2002–04 (tách tác động của đổi mẫu);
    leak: FS10 gốc, bỏ (b,t) có cửa sổ FarmShare_pre chứa t hoặc sau (fs_pre_last ≥ t, như D35)."""
    B0 = panel(); th = TH[C]; B = B0.copy(); rows = None; extra = {}
    if mode in ("fsc", "fso"):
        g = fs_clean(); fsc = B.idrssd.map(g["mean"])
        if mode == "fsc": B["FS10"] = 10 * fsc
        else: B.loc[fsc.isna(), "FS10"] = np.nan
        extra = dict(nh_co_fs_0204=int(g.shape[0]), so_nam_0204=g["count"].value_counts().to_dict())
    else:
        pre = fs_pre_rebuild(); last = B.idrssd.map(pre.fs_pre_last)
        rows = B.index[~(last >= B.year)]
        extra = dict(dong_bi_bo_toan_panel=int((last >= B.year).sum()))
    s, Y = theta_frame(B, th, rows=rows); D = D5(s, Y)
    bo, Vo, bp, Vp = run_perms(D, perm_fn(D), pis(SEED_V3, 1000, YV3), [h_obs(B, D)])
    if mode == "fsc": extra["corr_FS_sach_vs_FS_pre"] = float(np.corrcoef(s.FS10, s.idrssd.map(B0.drop_duplicates("idrssd").set_index("idrssd").FS10))[0, 1])
    save_job(f"{mode}_{C}", bo=bo, Vo=Vo, bp=bp, Vp=Vp, meta=meta_of(s, dict(C=C, hs=th["hs"], w=th["w"], R=1000, seed=SEED_V3, **extra)))


def registry():
    J = {f"core_{C}": (j_core, (C,)) for C in FAM}
    J.update({f"spline_{C}_{k}": (j_spline, (C, k)) for C in ("C1", "C3", "C4", "C5") for k in ("lit", "cont")})
    J.update({f"pt_{C}": (j_pt, (C,)) for C in ("C1", "C2", "C3", "C5")})
    J["dl"] = (j_dl, ())
    J.update({f"nofe_{C}": (j_nofe, (C,)) for C in FAM})
    yrs = {"C1": range(2007, 2020), "C2": range(2007, 2017), "C3": range(2007, 2025), "C4": range(2007, 2025), "C5": range(2007, 2024)}
    for C in FAM:
        for sp in spj_splits(list(yrs[C])):
            for part in (0, 1): J[f"spj_{C}_{sp}{part}"] = (j_spj, (C, sp, part))
    J.update({f"{m}_{C}": (j_fs, (C, m)) for m in ("fsc", "fso", "leak") for C in FAM})
    return J


# ------------------------------------------------ kiểm và hỗ trợ ------------------------------------------------
def cmd_selftest():
    """(1) pis(seed v3) trùng run_v3.all_pis(); (2) D5 = V3Design (β, RSS) trên nhiệt quan sát và 3 hoán vị, cho C1–C5;
    (3) W, G dựng lại trùng bộ đệm gốc ~/rq3cache/v3_real (chỉ đọc); (4) G không thiếu ở hạt có trọng số, 1981–2025."""
    out = {}
    P = pis(SEED_V3, 1000, YV3); P0 = R3.all_pis(); out["pis_trung_run_v3"] = all(a == b for a, b in zip(P, P0)) and len(P) == len(P0)
    B = panel(); W, G, yrs, sd = WG()
    import scipy.sparse as sp
    from pathlib import Path
    oc = Path.home() / "rq3cache/v3_real"
    out["W_trung_cache_goc"] = float(abs(sp.load_npz(oc / "W.npz") - W).max()); out["G_trung_cache_goc"] = float(np.nanmax(np.abs(np.load(oc / "G.npy") - G)))
    used = np.asarray((W != 0).sum(axis=0)).ravel() > 0
    out["G_thieu_o_hat_co_trong_so"] = {int(y): int(np.isnan(G[used, i]).sum()) for i, y in enumerate(yrs) if np.isnan(G[used, i]).any()}
    dev = {}
    for C in FAM:
        th = TH[C]; s, Y = theta_frame(B, th); D = D5(s, Y)
        hf = perm_fn(D); hs = [h_obs(B, D)] + [hf(p)[0] for p in P[:3]]
        b5, V5 = D.fit_batch([[h] for h in hs])
        mx = 0.0
        for j, h in enumerate(th["hs"]):
            s1 = R3.make_frame(B, th["C"], f"{th['var']}_h{h}", h, rows=R3.common_rows(B, th) if th["common"] else None)
            V3 = R3.V3Design(s1, f"{th['var']}_h{h}")
            for i, hv in enumerate(hs):
                bb, rss = V3.beta_rss(hv)
                mx = max(mx, float(np.max(np.abs(bb - b5[i, :, j]))), abs(rss - 1 / V5[i, 0, 0]) / rss)
        dev[C] = mx
    out["max_D5_minus_V3Design"] = dev
    json.dump(out, open(OUT / "selftest.json", "w"), indent=1, ensure_ascii=False, default=str); print(json.dumps(out, indent=1, ensure_ascii=False, default=str))


def cmd_support():
    """Bước 2 (phần không cần hoán vị): phần dư FWL của H và H×FS10; A; chu kỳ lặp lại của các mức nóng."""
    from v5_core import panel as _p
    B = _p(); W, G, yrs, sd = WG(); Gbar, Gc = climate(); rows_out, rp_out = [], []
    qs = [0.01, 0.05, 0.25, 0.5, 0.75, 0.95, 0.99]
    for C in FAM:
        th = TH[C]; s, Y = theta_frame(B, th); D = D5(s, Y); H = h_obs(B, D); HF = H * D.M[:, 0]
        # (i) FE ngân hàng
        r1 = {"H": D.within(H[:, None])[:, 0], "HxFS10": D.within(HF[:, None])[:, 0]}
        # (ii) FE ngân hàng + division×năm
        s0 = s.reset_index(); dy = R3.codes(s0.div_year); Dd = np.zeros((len(s0), int(dy.max()) + 1)); Dd[np.arange(len(s0)), dy] = 1
        U, sv, _ = np.linalg.svd(D.within(Dd), full_matrices=False); Qd = U[:, sv > sv[0] * 1e-11]
        r2 = {k: v - Qd @ (Qd.T @ v) for k, v in r1.items()}
        # (iii) toàn bộ vế phải (FE, mưa, kiểm soát, năm×{FS10,z}, các cột nhiệt khác)
        Xt = D.resid(D.within(D.block([H])))
        def part(j):
            o = [i for i in range(Xt.shape[1]) if i != j]; b = np.linalg.lstsq(Xt[:, o], Xt[:, j], rcond=None)[0]; return Xt[:, j] - Xt[:, o] @ b
        r3 = {"H": part(4), "HxFS10": part(0)}
        for lev, rr in (("FE_ngan_hang", r1), ("+division_x_nam", r2), ("toan_bo_RHS", r3)):
            for v, x in rr.items():
                d = dict(C=C, bien=v, muc=lev, n=len(x), sd=float(x.std()), **{f"q{int(q * 100):02d}": float(np.quantile(x, q)) for q in qs})
                for t in (0.5, 1.0): d[f"n_abs_ge_{t}"] = int((np.abs(x) >= t).sum()); d[f"n_ge_{t}"] = int((x >= t).sum())
                rows_out.append(d)
        # A = H − khí hậu 1981–2005; chu kỳ lặp lại: tần suất (1981–2005, footprint của dòng) vượt TB khí hậu ≥ ngưỡng
        clim = (W[D.rows] @ Gbar) / sd; A = H - clim
        S = (W[D.rows] @ Gc) / sd; dev = S - S.mean(axis=1, keepdims=True); sdb = S.std(axis=1, ddof=1)
        Ares = D.resid(D.within(A[:, None]))[:, 0]
        for lab, thr in (("0,21 (SD nhiệt sau FE của v4)", 0.21), ("SD phần dư FWL của A trong mẫu", float(Ares.std())), ("SD thô của A trong mẫu", float(A.std())),
                         ("0,5 σ", 0.5), ("1 σ = 234,8 ngày–độ", 1.0)):
            fr = (dev >= thr).mean(axis=1); N = np.where(fr > 0, 1 / np.where(fr > 0, fr, 1), np.inf)
            Nn = 1 / sst.norm.sf(thr / np.where(sdb > 0, sdb, np.nan))
            rp_out.append(dict(C=C, nguong=lab, nguong_sigma=thr, nguong_ngay_do=thr * sd, N_kinh_nghiem_trung_vi=float(np.median(N)),
                               N_kinh_nghiem_p25=float(np.quantile(N, .25)), N_kinh_nghiem_p75=float(np.quantile(N, .75)),
                               ty_le_chua_tung_xay_ra_1981_2005=float(np.mean(fr == 0)), N_chuan_trung_vi=float(np.nanmedian(Nn)),
                               sd_khi_hau_NH_trung_vi=float(np.median(sdb)), A_mean=float(A.mean()), A_sd=float(A.std()), A_q90=float(np.quantile(A, .9)),
                               ty_le_dong_A_ge_nguong=float((A >= thr).mean())))
    pd.DataFrame(rows_out).to_csv(OUT / "step2_support_residuals.csv", index=False)
    pd.DataFrame(rp_out).to_csv(OUT / "step2_return_periods.csv", index=False)
    print(pd.DataFrame(rows_out).round(3).to_string()); print(pd.DataFrame(rp_out).round(3).to_string())


if __name__ == "__main__":
    c = sys.argv[1]; J = registry()
    if c == "list": print("\n".join(J))
    elif c == "selftest": cmd_selftest()
    elif c == "prep": WG(); fs_pre_rebuild(); print(json.load(open(CACHE / "fs_pre_rebuild_check.json")))
    elif c == "support": cmd_support()
    elif c == "run":
        for jid in sys.argv[2:]:
            if (JOBS / f"{jid}.npz").exists(): print("đã có", jid); continue
            t0 = time.time(); f, a = J[jid]
            try:
                f(*a); print(f"xong {jid} {time.time() - t0:.0f}s", flush=True)
            except Exception as ex:                       # ghi lỗi, không giấu
                import traceback; open(JOBS / f"{jid}.ERROR.txt", "w").write(traceback.format_exc()); print("LỖI", jid, ex, flush=True)
