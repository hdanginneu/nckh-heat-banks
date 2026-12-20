"""report.py — dựng bảng cho bước 1–7 (POST HOC, 17/12/2026) từ out/jobs/*.npz; ghi out/step*.csv và out/REPORT.md.
Cách đọc 2 dòng mỗi bước lấy từ out/readings.json (viết tay sau khi xem số; nếu chưa có thì để trống, không tự sinh)."""
import json, sys
import numpy as np, pandas as pd
from v5_core import R3, TH, FAM, OUT, JOBS, stat_c, e, comb

pd.set_option("display.width", 250)
REPRO = OUT.parents[1] / "rq3_v5/repro_v4/out_20261217/compare.json"
DELTA = {C: R3.SESOI[C]["primary"] for C in FAM}
V4 = dict(C1=(-0.0120, 0.0186), C2=(-0.0023, 0.0059), C3=(-0.0008, 0.0029), C4=(0.1753, 0.0462), C5=(-0.1440, 0.1512))
Z = 1.6449
MISSING = []


def job(name):
    f = JOBS / f"{name}.npz"
    if not f.exists():
        MISSING.append(name + (" (LỖI: xem jobs/%s.ERROR.txt)" % name if (JOBS / f"{name}.ERROR.txt").exists() else " (chưa chạy xong)")); return None
    d = dict(np.load(f)); d["meta"] = json.load(open(JOBS / f"{name}.json")); return d


def wvec(C, extra=0, last=None):
    w = list(TH[C]["w"]) + [0.0] * extra
    if last is not None: w = [0.0] * len(TH[C]["w"]) + [last]
    return np.array(w, float)


def S(d, c, w, R=1000, name=""):
    return stat_c(name, d["bo"], d["Vo"], d["bp"][:R], d["Vp"][:R], c, w)


def fmt(x, nd=4):
    return "" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{x:.{nd}f}"


def md(df, nd=4):
    cols = list(df.columns); out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for _, r in df.iterrows():
        out.append("| " + " | ".join(fmt(v, nd) if isinstance(v, (float, np.floating)) else str(v) for v in r) + " |")
    return "\n".join(out)


# ---------------------------------------------------------------- bước 1
def step1():
    rows = []
    for C in FAM:
        d = job(f"core_{C}")
        if d is None: continue
        w = wvec(C, extra=1)
        b2 = S(d, e(5, (0, 1)), w)
        rows.append(dict(C=C, f="β2 (v4)", theta=b2["theta"], sd_perm=b2["sd_perm"], kappa=b2["kappa"], ci90_lo=b2["ci90_lo"], ci90_hi=b2["ci90_hi"],
                         p_RI=b2["p_RI"], n=d["meta"]["n"], v4_theta=V4[C][0], v4_sd=V4[C][1]))
        for f in (0.0, 1.0, 2.5):
            r = S(d, e(5, (4, 1.0), (0, f)), w)
            rows.append(dict(C=C, f=f"β1+{f:g}·β2", theta=r["theta"], sd_perm=r["sd_perm"], kappa=r["kappa"], ci90_lo=r["ci90_lo"], ci90_hi=r["ci90_hi"],
                             p_RI=r["p_RI"], n=d["meta"]["n"], v4_theta=np.nan, v4_sd=np.nan))
    df = pd.DataFrame(rows); df.to_csv(OUT / "step1_absolute.csv", index=False); return df


# ---------------------------------------------------------------- bước 2
def step2():
    out = {}
    for f in ("step2_support_residuals.csv", "step2_return_periods.csv"):
        p = OUT / f; out[f] = pd.read_csv(p) if p.exists() else None
        if out[f] is None: MISSING.append(f + " (chưa chạy jobs.py support)")
    rows = []
    for C in ("C1", "C3", "C4", "C5"):
        for kind in ("lit", "cont"):
            d = job(f"spline_{C}_{kind}")
            if d is None: continue
            w = wvec(C); m = d["meta"]
            hi = S(d, e(10, (5, 1)), w); lo = S(d, e(10, (0, 1)), w); df_ = S(d, e(10, (5, 1), (0, -1)), w)
            rows.append(dict(C=C, co_so=kind, q90_A=m["q90"], ty_le_tren_q90=m["share_above"], b2_doan_tren=hi["theta"], sd_tren=hi["sd_perm"],
                             kappa_tren=hi["kappa"], ci90_lo=hi["ci90_lo"], ci90_hi=hi["ci90_hi"], p_tren=hi["p_RI"], b2_doan_duoi=lo["theta"], p_duoi=lo["p_RI"],
                             tren_tru_duoi=df_["theta"], p_hieu=df_["p_RI"], n=m["n"], Delta=DELTA[C]))
    sp = pd.DataFrame(rows); sp.to_csv(OUT / "step2_spline.csv", index=False); out["spline"] = sp; return out


# ---------------------------------------------------------------- bước 3
def ar_set(th, pi2, ths, pis, grid):
    R = len(ths); p = np.array([(1 + np.sum(np.abs(ths - b0 * pis) >= abs(th - b0 * pi2))) / (1 + R) for b0 in grid])
    acc = grid[p > 0.10]
    if acc.size == 0: return "rỗng", p
    # gom thành các đoạn liên tục trên lưới
    step = grid[1] - grid[0]; segs = []; s0 = acc[0]; prev = acc[0]
    for x in acc[1:]:
        if x - prev > step * 1.5: segs.append((s0, prev)); s0 = x
        prev = x
    segs.append((s0, prev))
    txt = " ∪ ".join(f"[{a:.3f}; {b:.3f}]" for a, b in segs)
    if np.isclose(acc[0], grid[0]) or np.isclose(acc[-1], grid[-1]): txt += " (chạm biên lưới)"
    return txt, p


def step3():
    rows = []
    for C in ("C1", "C2", "C3", "C5"):
        d = job(f"pt_{C}")
        if d is None: continue
        nh = len(TH[C]["hs"])
        wt = wvec(C, extra=1); wd = wvec(C, last=1.0)
        T = S(d, e(5, (0, 1)), wt); P = S(d, e(5, (0, 1)), wd)
        ths, _ = comb(d["bp"][:1000], d["Vp"][:1000], e(5, (0, 1)), wt); pis_, _ = comb(d["bp"][:1000], d["Vp"][:1000], e(5, (0, 1)), wd)
        g1 = np.round(np.arange(-1, 1.0001, 0.005), 3); g2 = np.round(np.arange(-20, 20.0001, 0.05), 2)
        s1, _ = ar_set(T["theta"], P["theta"], ths, pis_, g1); s2, _ = ar_set(T["theta"], P["theta"], ths, pis_, g2)
        rows.append(dict(C=C, n=d["meta"]["n"], theta_cung_mau=T["theta"], sd_theta=T["sd_perm"], pi2=P["theta"], sd_pi2=P["sd_perm"], kappa=P["kappa"],
                         p_pi2=P["p_RI"], F_hoan_vi=(P["theta"] / P["sd_perm"]) ** 2, F_kappa=(P["theta"] / (P["sd_perm"] * max(1, P["kappa"]))) ** 2,
                         b_Wald=T["theta"] / P["theta"], AR90_luoi_1=s1, AR90_luoi_20=s2, R_tb=d["meta"]["R_mean"], R_sd=d["meta"]["R_sd"]))
    df = pd.DataFrame(rows); df.to_csv(OUT / "step3_passthrough.csv", index=False); return df


# ---------------------------------------------------------------- bước 4
def inv_ci(th, ths, xs, sd, n_grid=3201, span=8):
    grid = np.linspace(th - span * sd, th + span * sd, n_grid); R = len(ths)
    p = (1 + (np.abs(ths[None, :] - grid[:, None] * xs[None, :]) >= np.abs(th - grid)[:, None]).sum(axis=1)) / (1 + R)
    acc = grid[p > 0.10]
    if acc.size == 0: return np.nan, np.nan, False, grid, p
    conn = acc.size == (np.searchsorted(grid, acc[-1]) - np.searchsorted(grid, acc[0]) + 1)
    return acc[0], acc[-1], conn, grid, p


def step4():
    rows, mc = [], []
    for C in FAM:
        d = job(f"core_{C}")
        if d is None: continue
        nh = len(TH[C]["hs"]); wt = wvec(C, extra=1); wx = wvec(C, last=1.0); c0 = e(5, (0, 1))
        th, _ = comb(d["bo"], d["Vo"], c0, wt); ts, _ = comb(d["bp"], d["Vp"], c0, wt); xs, _ = comb(d["bp"], d["Vp"], c0, wx)
        R = 2000; v4 = S(d, c0, wt)
        lo, hi, conn, _, _ = inv_ci(float(th), ts[:R], xs[:R], v4["sd_perm"])
        rows.append(dict(C=C, theta=float(th), R=R, ci_dao_lo=lo, ci_dao_hi=hi, lien_thong=conn, ci_v4_lo=v4["ci90_lo"], ci_v4_hi=v4["ci90_hi"],
                         ci_q_lo=v4["ci90q_lo"], ci_q_hi=v4["ci90q_hi"], Delta=DELTA[C], tuong_duong_dao=(lo > -DELTA[C]) and (hi < DELTA[C]),
                         tuong_duong_v4=(v4["ci90_lo"] > -DELTA[C]) and (v4["ci90_hi"] < DELTA[C]), x_mean=float(xs[:R].mean()), x_sd=float(xs[:R].std())))
        if C == "C2":
            RR = len(ts); rng = np.random.default_rng(20261217)
            # (a) 5 tập rời 2000 hoán vị; (b) bootstrap 2000 hoán vị đầu, B=300
            for k in range(RR // 2000):
                sl = slice(2000 * k, 2000 * (k + 1)); l, h, cn, _, _ = inv_ci(float(th), ts[sl], xs[sl], v4["sd_perm"], n_grid=1601)
                mc.append(dict(kieu="tập rời 2000", k=k, ci_dao_lo=l, ci_dao_hi=h))
            for b in range(300):
                ix = rng.integers(0, 2000, 2000); l, h, cn, _, _ = inv_ci(float(th), ts[ix], xs[ix], v4["sd_perm"], n_grid=801)
                mc.append(dict(kieu="bootstrap 2000", k=b, ci_dao_lo=l, ci_dao_hi=h))
            # cận dưới kiểu v4 (θ − 1,6449·sd·max(1,κ), R=1000): 10 tập rời 1000 và bootstrap 1000 đầu
            kap = max(1.0, v4["kappa"])
            for k in range(RR // 1000):
                sd_k = ts[1000 * k:1000 * (k + 1)].std(ddof=1); mc.append(dict(kieu="v4: tập rời 1000", k=k, ci_v4_lo=float(th) - Z * sd_k * kap, ci_v4_hi=float(th) + Z * sd_k * kap))
            for b in range(2000):
                ix = rng.integers(0, 1000, 1000); sd_b = ts[ix].std(ddof=1)
                mc.append(dict(kieu="v4: bootstrap 1000", k=b, ci_v4_lo=float(th) - Z * sd_b * kap, ci_v4_hi=float(th) + Z * sd_b * kap))
    df = pd.DataFrame(rows); df.to_csv(OUT / "step4_inversion.csv", index=False)
    M = pd.DataFrame(mc); M.to_csv(OUT / "step4_mc_C2_draws.csv", index=False)
    summ = None
    if len(M):
        dl = DELTA["C2"]
        summ = M.groupby("kieu").agg(lo_tb=("ci_dao_lo", "mean"), lo_sd=("ci_dao_lo", "std"), hi_tb=("ci_dao_hi", "mean"), hi_sd=("ci_dao_hi", "std"),
                                     v4lo_tb=("ci_v4_lo", "mean"), v4lo_sd=("ci_v4_lo", "std"), so_lan=("k", "size")).reset_index()
        tl = M.groupby("kieu").apply(lambda g: pd.Series(dict(
            ty_le_tuong_duong_dao=float(((g.ci_dao_lo > -dl) & (g.ci_dao_hi < dl)).mean()) if g.ci_dao_lo.notna().any() else np.nan,
            ty_le_tuong_duong_v4=float(((g.ci_v4_lo > -dl) & (g.ci_v4_hi < dl)).mean()) if g.ci_v4_lo.notna().any() else np.nan)), include_groups=False).reset_index()
        summ = summ.merge(tl, on="kieu"); summ.to_csv(OUT / "step4_mc_C2.csv", index=False)
    return df, summ


# ---------------------------------------------------------------- bước 5
def step5():
    d = job("dl")
    if d is None: return None
    k = 35; rows = []
    for L in range(7):
        r = S(d, e(k, (5 * L, 1)), np.array([1.0])); rows.append(dict(thanh_phan=f"β2,k={L}", theta=r["theta"], sd_perm=r["sd_perm"], kappa=r["kappa"],
                                                                     ci90_lo=r["ci90_lo"], ci90_hi=r["ci90_hi"], p_RI=r["p_RI"]))
    r = S(d, e(k, *[(5 * L, 1) for L in range(7)]), np.array([1.0]))
    rows.append(dict(thanh_phan="θ_DL = Σ β2k", theta=r["theta"], sd_perm=r["sd_perm"], kappa=r["kappa"], ci90_lo=r["ci90_lo"], ci90_hi=r["ci90_hi"], p_RI=r["p_RI"]))
    r = S(d, e(k, *[(5 * L + 4, 1) for L in range(7)]), np.array([1.0]))
    rows.append(dict(thanh_phan="Σ β1k (FS10 = 0)", theta=r["theta"], sd_perm=r["sd_perm"], kappa=r["kappa"], ci90_lo=r["ci90_lo"], ci90_hi=r["ci90_hi"], p_RI=r["p_RI"]))
    df = pd.DataFrame(rows); df["n"] = d["meta"]["n"]; df.to_csv(OUT / "step5_distlag.csv", index=False); return df, d["meta"]


# ---------------------------------------------------------------- bước 6
def step6():
    rows, sj = [], []
    for C in FAM:
        core, nf = job(f"core_{C}"), job(f"nofe_{C}")
        w = wvec(C); wt = wvec(C, extra=1); c0 = e(5, (0, 1))
        if core is None: continue
        base = S(core, c0, wt)
        if nf is not None:
            r = S(nf, c0, w)
            rows.append(dict(C=C, theta_v4=base["theta"], theta_khong_FE_NH=r["theta"], TB_hoan_vi=r["mean_perm"], theta_tru_TB=r["theta"] - r["mean_perm"],
                             sd_perm=r["sd_perm"], kappa=r["kappa"], ci90_lo_KHONG_HOP_LE=r["ci90_lo"], ci90_hi_KHONG_HOP_LE=r["ci90_hi"], p_RI=r["p_RI"],
                             lech_tren_Delta=(r["theta"] - base["theta"]) / DELTA[C], n=nf["meta"]["n"]))
        # SPJ
        full_o, _ = comb(core["bo"], core["Vo"], c0, wt); full_p, _ = comb(core["bp"][:1000], core["Vp"][:1000], c0, wt)
        splits = sorted({k.split("_")[-1][0] for k in [p.stem for p in JOBS.glob(f"spj_{C}_*.npz")]})
        est_o, est_p, halves = [], [], []
        for sp in splits:
            h0, h1 = job(f"spj_{C}_{sp}0"), job(f"spj_{C}_{sp}1")
            if h0 is None or h1 is None: continue
            o0, _ = comb(h0["bo"], h0["Vo"], c0, w); o1, _ = comb(h1["bo"], h1["Vo"], c0, w)
            p0, _ = comb(h0["bp"], h0["Vp"], c0, w); p1, _ = comb(h1["bp"], h1["Vp"], c0, w)
            est_o.append(2 * full_o - (o0 + o1) / 2); est_p.append(2 * full_p - (p0 + p1) / 2)
            halves.append(f"{sp}: {h0['meta']['years'][0]}–{h0['meta']['years'][-1]} → {float(o0):.4f}; {h1['meta']['years'][0]}–{h1['meta']['years'][-1]} → {float(o1):.4f}")
        if est_o:
            o = float(np.mean(est_o)); pp = np.mean(est_p, axis=0); sd = pp.std(ddof=1)
            sj.append(dict(C=C, theta_v4=float(full_o), theta_SPJ=o, sd_perm=sd, ci90_lo=o - Z * sd, ci90_hi=o + Z * sd,
                           p_RI=(1 + np.sum(np.abs(pp) >= abs(o))) / (1 + len(pp)), lech_tren_Delta=(o - float(full_o)) / DELTA[C], cac_nua="; ".join(halves)))
    a, b = pd.DataFrame(rows), pd.DataFrame(sj); a.to_csv(OUT / "step6_no_bank_fe.csv", index=False); b.to_csv(OUT / "step6_spj.csv", index=False); return a, b


# ---------------------------------------------------------------- bước 7
def step7():
    rows = []
    for C in FAM:
        core = job(f"core_{C}"); w = wvec(C); c0 = e(5, (0, 1))
        base = S(core, c0, wvec(C, extra=1)) if core is not None else None
        for mode, lab in (("fso", "FS gốc, NH có FS 2002–04"), ("fsc", "FS sạch 2002–04"), ("leak", "FS gốc, bỏ dòng rò rỉ")):
            d = job(f"{mode}_{C}")
            if d is None: continue
            r = S(d, c0, w); m = d["meta"]
            rows.append(dict(C=C, ban=lab, theta=r["theta"], sd_perm=r["sd_perm"], kappa=r["kappa"], ci90_lo=r["ci90_lo"], ci90_hi=r["ci90_hi"], p_RI=r["p_RI"],
                             n=m["n"], NH=m["banks"], theta_v4=base["theta"] if base else np.nan,
                             lech_tren_Delta=(r["theta"] - base["theta"]) / DELTA[C] if base else np.nan, Delta=DELTA[C],
                             tuong_quan_FS=m.get("corr_FS_sach_vs_FS_pre", np.nan)))
    df = pd.DataFrame(rows); df.to_csv(OUT / "step7_fs.csv", index=False); return df


HEAD = """# RQ3 v5: phân tích làm sau (post hoc), {date}

**Mọi phân tích trong tệp này là làm sau.** Chúng được quyết định sau khi đã thấy kết quả v4, không thuộc PAP v3 hay kế hoạch nào khác, và không có quy tắc diễn giải viết trước.

**Bộ máy dùng chung:**
- V3Design (FWL), perm_heat, draw_pi, kappa_of, stat_row của `rq3_v3/run_v3.py`, nạp nguyên văn; guard_real kiểm hash 10 tệp code, panel_v3 và county_year_drought.
- Seed v3 20261115, khối 10 hoán vị, R = 1000 (trừ khi ghi khác).
- CI90 = θ ± 1,6449 · sd hoán vị · max(1, κ), với κ tính riêng cho từng tổ hợp tuyến tính.
- Đơn vị của θ: +1 SD nhiệt (234,8 ngày–độ) × FarmShare +10 điểm %, như Bảng 5.1.
- Code: `rq3_v5_posthoc/{{v5_core,jobs,report,inventory}}.py`. Kết quả thô: `out/jobs/*.npz` và `*.json`. Bảng: `out/step*.csv`.

**Kiểm tra trước khi chạy** (`out/selftest.json`):
- 1000 hoán vị trùng `run_v3.all_pis()`.
- W và G dựng lại trùng bộ đệm gốc (sai khác 0); G không thiếu ở hạt có trọng số trong 1981–2025.
- β và RSS của lớp D5 trùng V3Design đến ≤ 8·10⁻¹⁷ cho C1–C5.
- θ, sd, κ của core_C1…C5 trùng Bảng 5.1.

Kiểm kê dữ liệu (bước 0) ở `out/INVENTORY.md`.
"""


def write_report(res):
    import datetime
    R = json.load(open(OUT / "readings.json")) if (OUT / "readings.json").exists() else {}
    L = [HEAD.format(date=datetime.date.today().isoformat())]
    def sec(title, key, tables, note=""):
        L.append(f"\n## {title}\n")
        if note: L.append(note + "\n")
        for cap, t, nd in tables:
            if t is None or (isinstance(t, pd.DataFrame) and t.empty): L.append(f"*{cap}: chưa có số (xem mục Lỗi/thiếu).*\n"); continue
            L.append(f"**{cap}**\n\n" + md(t, nd) + "\n")
        rd = R.get(key, ["(chưa viết)", ""])
        L.append("**Cách đọc.** " + rd[0] + "\n\n" + rd[1] + "\n")
    inv = pd.read_csv(OUT / "inventory_hashes.tsv", sep="\t") if (OUT / "inventory_hashes.tsv").exists() else None
    if inv is not None:
        inv = inv.assign(sha256=inv.sha256.str[:12], duong_dan_that=inv.duong_dan_that.str.replace(r".*/NCKH - NEU/", "OneDrive/", regex=True))
        inv = inv[["ten", "dataless", "bytes", "sha256", "nguon_tham_chieu", "khop", "so_dong", "so_cot", "duong_dan_that"]]
    rp = REPRO.parent / "compare.json"
    rep = None
    if rp.exists():
        cj = json.load(open(rp)); j = cj["jobs"]
        rep = pd.DataFrame([dict(kiem_tra="145 job (β quan sát, 1000 β hoán vị, RSS, SE)", ket_qua=f"{j['n_new']}/{j['n_orig']} job; sai khác lớn nhất: obs {j['max_abs_obs']:g}, perm {j['max_abs_perm']:g}, RSS {j['max_rel_rss']:g}, SE {j['max_abs_se_fields']:g}"),
                            dict(kiem_tra="perm_theta.npz (38 thống kê)", ket_qua=f"sai khác lớn nhất = {max(cj['perm_theta'].values()):g}"),
                            dict(kiem_tra="Bộ đệm W, G, Gd, sd", ket_qua=f"W {cj['cache']['W_max_abs']:g}; G {cj['cache']['G.npy']:g}; sd bằng nhau: {cj['cache']['sd_equal']}"),
                            dict(kiem_tra="Tệp gốc (results_real, ~/rq3cache/v3_real, specs_run.csv)", ket_qua=f"{cj['orig_untouched']['n_after']} tệp; đổi {len(cj['orig_untouched']['changed'])}; mới {len(cj['orig_untouched']['new_files'])}")])
    sec("Bước 0. Kiểm kê dữ liệu và tái lập v4", "s0", [("Bảng 0a. Hash và cờ dataless (chi tiết ở out/INVENTORY.md)", inv, 0),
        ("Bảng 0b. Tái lập v4 từ panel_v3 vào thư mục mới (`rq3_v5/repro_v4/out_20261217/`)", rep, 0)])
    s1 = res["s1"]; sec("Bước 1. Tác động tuyệt đối θ(β1) + f·θ(β2)", "s1", [("Bảng 1", s1, 4)],
        "f = FS10, tức FarmShare 0%, 10%, 25%; z_size, z_liq, z_lat = 0. Dòng 'β2 (v4)' là θ của Bảng 5.1, dùng để đối chiếu. κ tính riêng cho từng tổ hợp.")
    s2 = res["s2"]; sec("Bước 2. Vùng hỗ trợ của nhiệt", "s2", [("Bảng 2a. Phần dư FWL của H và H×FS10 (đơn vị σ nhiệt)", s2.get("step2_support_residuals.csv"), 3),
        ("Bảng 2b. A = H − khí hậu 1981–2005 của footprint; tần suất lặp lại (1-trong-N-năm) của các ngưỡng, tính trên chuỗi 1981–2005 của chính ngân hàng–năm", s2.get("step2_return_periods.csv"), 3),
        ("Bảng 2c. Spline FS10×[đoạn dưới, (A−q90)+]: hệ số đoạn trên (b2_doan_tren), đoạn dưới và hiệu", s2.get("spline"), 4)],
        "Spline: q90 của A cố định theo mẫu quan sát; nhiệt hoán vị A* = H* − khí hậu. Cơ sở 'lit' đúng như yêu cầu, A·1(A≤q90) (không liên tục tại nút); 'cont' dùng min(A, q90) (liên tục). Mỗi đoạn có đủ ×FS10, ×z và mức.")
    sec("Bước 3. Pass-through từ doanh thu trồng trọt", "s3", [("Bảng 3", res["s3"], 4)],
        "R = ln trung bình doanh thu trồng trọt năm t và t+1 của footprint (trọng số W, độ phủ ≥ 0,5) trừ ln doanh thu gốc 2001–05; D = FS10·R; t ≤ 2021. π2 là hệ số của H×FS10 khi hồi quy D trên vế phải chuẩn, cùng mẫu với θ (mẫu θ ∩ {R có số}, winsor lại trong mẫu này). F_hoan_vi = (π2/sd hoán vị)². Tập AR 90% = {b0: p_hoán vị(θ − b0·π2) > 0,10}, tính trên lưới [−1; 1] bước 0,005 và lưới rộng [−20; 20] bước 0,05.")
    s4, mc = res["s4"]; sec("Bước 4. CI bằng đảo kiểm định; sai số Monte Carlo của C2", "s4", [("Bảng 4a. CI đảo kiểm định (R = 2000, cùng một bộ hoán vị cho mọi θ0)", s4, 5),
        ("Bảng 4b. C2: dao động Monte Carlo của cận CI (10.000 hoán vị seed v3)", mc, 6)],
        "Giả thuyết đơn θ = θ0: y_h − θ0·a_h·H×FS10 với Σ w_h a_h = 1, nên thống kê là |θ* − θ0·β2*(H×FS10)|, so với |θ̂ − θ0|. Cách phân bổ a_h không làm đổi thống kê. Lưới θ̂ ± 8 sd (3201 điểm). Y đã winsor trước khi điều chỉnh.")
    s5 = res["s5"]; sec("Bước 5. Độ trễ phân phối của NCO năm s", "s5", [("Bảng 5", s5[0] if s5 else None, 4)],
        "y = NCOc_h0 năm s (2007–2024, winsor trong mẫu). H(s−k) = W_{b,s}·G(s−k)/σ, dùng trọng số tiền gửi năm s vì footprint không có trước 2005. Hoán vị chung năm thời tiết 2001–2024 (derangement), seed 20261217. FE như v4.")
    a, b = res["s6"]; sec("Bước 6. Bỏ FE ngân hàng; split-panel jackknife theo năm", "s6", [("Bảng 6a. Không FE ngân hàng (thêm mức FS10, z_size, z_liq, z_lat). CẢNH BÁO: suy luận hoán vị không hợp lệ ở đặc tả này. Nhiệt hoán vị tương quan 0,85–0,88 với nhiệt thật (khác biệt khí hậu giữa ngân hàng được giữ qua mọi π; sau khi khử TB ngân hàng, tương quan còn 0,07–0,09), nên phân phối hoán vị nằm quanh ước lượng cắt ngang. CI và p chỉ ghi để minh bạch, không dùng để kết luận", a, 4),
        ("Bảng 6b. Split-panel jackknife: θ_SPJ = 2θ − TB(θ nửa đầu, θ nửa sau); T lẻ thì lấy trung bình hai cách chia; phân phối hoán vị dựng cùng π; κ = 1", b, 4)])
    sec("Bước 7. FarmShare sạch và rò rỉ FarmShare_pre", "s7", [("Bảng 7", res["s7"], 4)],
        "fsc: FS10 = 10 × trung bình 2002–04 của (đất NN + vay SX NN)/tổng dư nợ, lấy từ Call Report E41 (`rq3_e41/out/cr_1994_2004.parquet`). fso: FS gốc trên đúng tập ngân hàng có FS 2002–04, dùng để tách phần do đổi mẫu. leak: bỏ (b,t) có cửa sổ FarmShare_pre kết thúc ở năm ≥ t. Cửa sổ được dựng lại từ phase1, khớp 100% farmshare_pre của 8.242 ngân hàng, tỷ lệ dòng rò rỉ 0,08711, trùng D35.")
    L.append("\n## Lỗi và thiếu\n\n" + ("\n".join("- " + m for m in sorted(set(MISSING))) if MISSING else "- Không có job lỗi hay thiếu.") + "\n")
    if R.get("loi"): L.append("\n".join("- " + x for x in R["loi"]) + "\n")
    open(OUT / "REPORT.md", "w").write("\n".join(L))


if __name__ == "__main__":
    res = dict(s1=step1(), s2=step2(), s3=step3(), s4=step4(), s5=step5(), s6=step6(), s7=step7())
    for k, v in res.items():
        print("=====", k)
        if isinstance(v, tuple):
            for x in v: print(x.round(5).to_string() if isinstance(x, pd.DataFrame) else x)
        elif isinstance(v, dict):
            for kk, x in v.items(): print(kk); print(x.round(4).to_string() if isinstance(x, pd.DataFrame) else x)
        else: print(v.round(5).to_string() if isinstance(v, pd.DataFrame) else v)
    print("THIẾU:", MISSING)
    write_report(res)
