"""repro_v4.py — tái lập kết quả v4 (Bảng 5.1, Bảng C1, các dòng độ vững của run_v3 SPEC=main) từ panel_v3.parquet
bằng ĐÚNG code đóng băng v3, nhưng ghi vào thư mục mới. LÀM SAU (17/12/2026), không thuộc PAP nào; chỉ để kiểm tái lập trước v5.

Cách làm:
- import rq3_v3/run_v3.py → dòng 13 chạy guard_real(): 10 file code + panel_v3 + county_year_drought phải khớp hashes_frozen_v3.json;
- gán lại 3 biến toàn cục RESD / JOBD / CH của module sang rq3_v5/repro_v4/<OUT>/ TRƯỚC khi gọi prep/worker/collect/check;
- không sửa file đóng băng nào; không ghi vào rq3_v3/results_real/ hay ~/rq3cache/ (lệnh compare chứng minh bằng dấu vân tay trước/sau).
Lệnh: fingerprint | prep | worker <w> <nw> | collect | check | compare"""
import os, sys, json, glob, stat, hashlib, datetime as dt
from pathlib import Path

HERE5 = Path(__file__).resolve().parent
REPO = HERE5.parents[2]
V3 = REPO / "_claude_pap/rq3_v3"
ORIG = V3 / "results_real"
ORIG_CACHE = Path.home() / "rq3cache/v3_real"
OUTD = HERE5 / os.environ.get("REPRO_OUT", "out_20261217")
MNT = Path.home() / "mnt/NCKH - NEU"
DATA = [MNT / "_claude_pap/rq3_v3/out/panel_v3.parquet", MNT / "data_external/usdm/county_year_drought.parquet",
        MNT / "_claude_eda/out/tab/heat_county_year.parquet",
        MNT / "_drive_latest/full_obs_2005_25_tmax30/PHASE2/phase2_footprint_weights_lag1.parquet"]


def no_dataless():
    for p in DATA:
        if os.stat(p).st_flags & stat.SF_DATALESS: sys.exit(f"DỪNG: {p} đang dataless trên OneDrive, không mở (CODE_MAP 4.0).")


def load_r3():
    if os.environ.get("PAP_FAKE", "0") == "1" or os.environ.get("SPEC", "main") != "main": sys.exit("DỪNG: chỉ chạy SPEC=main, dữ liệu thật.")
    no_dataless()
    sys.path.insert(0, str(V3))
    import run_v3 as R3                                    # guard_real() chạy tại đây
    R3.RESD, R3.JOBD, R3.CH = str(OUTD), str(OUTD / "jobs"), str(OUTD / "cache")
    os.makedirs(R3.JOBD, exist_ok=True); os.makedirs(R3.CH, exist_ok=True)
    assert not R3.FAKE and R3.TAG == "real" and R3.R == 1000 and R3.SPEC == "main"
    assert Path(R3.RESD).resolve() != ORIG.resolve()
    return R3


def _sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()


def fingerprint():
    """sha256 + mtime của mọi file kết quả gốc và bộ đệm gốc, cùng specs_run.csv (để chứng minh không bị ghi)."""
    files = sorted(glob.glob(f"{ORIG}/**/*", recursive=True)) + sorted(glob.glob(f"{ORIG_CACHE}/*")) + [str(REPO / "_claude_pap/specs_run.csv")]
    return {f: [_sha(f), os.stat(f).st_mtime] for f in files if os.path.isfile(f)}


def cmd_fingerprint():
    OUTD.mkdir(parents=True, exist_ok=True)
    fp = fingerprint(); json.dump(fp, open(OUTD / "orig_fingerprint_before.json", "w"), indent=0)
    print("dấu vân tay trước:", len(fp), "file")


# ------------------------------------------------ so sánh ------------------------------------------------
# Số in trong bản thảo v4, Bảng 5.1 (chép từ CODE_MAP §0 mục 11): θ̂, sd hoán vị, n, phân loại
PAPER_T51 = {"C1": (-0.0120, 0.0186, 59172, "?"), "C2": (-0.0023, 0.0059, 47163, "0"), "C3": (-0.0008, 0.0029, 93601, "0"),
             "C4": (0.1753, 0.0462, 97526, "+"), "C5": (-0.1440, 0.1512, 86143, "?")}


def cmp_tables(a, b, key):
    import pandas as pd, numpy as np
    A, B = pd.read_csv(a), pd.read_csv(b)
    m = A.merge(B, on=key, how="outer", suffixes=("_o", "_n"), indicator=True)
    out = dict(rows_orig=len(A), rows_new=len(B), only_orig=int((m._merge == "left_only").sum()), only_new=int((m._merge == "right_only").sum()), cols={})
    for c in A.columns:
        if c == key or c not in B.columns: continue
        o, n = m[f"{c}_o"], m[f"{c}_n"]
        if pd.api.types.is_numeric_dtype(o) and pd.api.types.is_numeric_dtype(n) and not pd.api.types.is_bool_dtype(o):
            d = (o.astype(float) - n.astype(float)).abs()
            both_nan = o.isna() & n.isna()
            out["cols"][c] = dict(max_abs=float(d[~both_nan].max()) if (~both_nan).any() else 0.0, nan_mismatch=int((o.isna() ^ n.isna()).sum()))
        else:
            out["cols"][c] = dict(n_khac=int((o.astype(str) != n.astype(str)).sum()))
    return out


def cmd_compare():
    import numpy as np, pandas as pd
    R = dict(chay_luc=dt.datetime.now().isoformat(timespec="seconds"), ghi_chu="LÀM SAU: tái lập kết quả đóng băng v3 bằng code đóng băng; không phải phân tích mới")
    # 1) job-level: β quan sát, 1000 β hoán vị, RSS, n
    jo = {Path(f).name: f for f in glob.glob(f"{ORIG}/jobs/*.json")}; jn = {Path(f).name: f for f in glob.glob(f"{OUTD}/jobs/*.json")}
    J = dict(n_orig=len(jo), n_new=len(jn), thieu=sorted(set(jo) - set(jn)), thua=sorted(set(jn) - set(jo)))
    mo = mp = mr = ms = 0.0; nbad = 0
    for k in sorted(set(jo) & set(jn)):
        x, y = json.load(open(jo[k])), json.load(open(jn[k]))
        if k.startswith("RI_"):
            mo = max(mo, float(np.max(np.abs(np.array(x["obs"]) - np.array(y["obs"])))))
            mp = max(mp, float(np.max(np.abs(np.array(x["perm"]) - np.array(y["perm"])))))
            mr = max(mr, abs(x["obs_rss"] - y["obs_rss"]) / abs(x["obs_rss"]), float(np.max(np.abs(np.array(x["perm_rss"]) - np.array(y["perm_rss"])) / np.abs(x["perm_rss"]))))
            nbad += int(x["n"] != y["n"] or x["banks"] != y["banks"] or x["shock_years"] != y["shock_years"])
        elif k.startswith("SE_"):
            for se in x["se"]:
                ms = max(ms, *(abs(x["se"][se][f] - y["se"][se][f]) for f in ("beta2", "se2", "p2", "beta1", "se1")))
                nbad += int(x["se"][se]["clusters"] != y["se"][se]["clusters"])
    J.update(max_abs_obs=mo, max_abs_perm=mp, max_rel_rss=mr, max_abs_se_fields=ms, n_mismatch_count=nbad)
    if "CHK.json" in jo and "CHK.json" in jn:
        J["chk_orig"], J["chk_new"] = json.load(open(jo["CHK.json"]))["chk"], json.load(open(jn["CHK.json"]))["chk"]
    R["jobs"] = J
    # 2) các bảng
    R["tables"] = {f: cmp_tables(ORIG / f, OUTD / f, k) for f, k in (("designs.csv", "id"), ("v3_confirmatory.csv", "name"),
                                                                      ("v3_lp_long.csv", "name"), ("v3_robust.csv", "name"))}
    po, pn = np.load(ORIG / "perm_theta.npz"), np.load(OUTD / "perm_theta.npz")
    R["perm_theta"] = {k: float(np.max(np.abs(po[k] - pn[k]))) for k in po.files if k in pn.files}
    R["collect_summary"] = dict(orig=json.load(open(ORIG / "collect_summary.json")), new=json.load(open(OUTD / "collect_summary.json")))
    if (OUTD / "check_identity.json").exists(): R["check_identity"] = json.load(open(OUTD / "check_identity.json"))
    # 3) bộ đệm W, G, Gd, sd dựng lại so với bộ đệm gốc 13/11
    import scipy.sparse as sp
    Wo, Wn = sp.load_npz(ORIG_CACHE / "W.npz"), sp.load_npz(OUTD / "cache/W.npz")
    R["cache"] = dict(W_shape_equal=Wo.shape == Wn.shape, W_max_abs=float(abs(Wo - Wn).max()) if Wo.shape == Wn.shape else None,
                      **{f: float(np.nanmax(np.abs(np.load(ORIG_CACHE / f) - np.load(OUTD / "cache" / f)))) for f in ("G.npy", "G_years.npy", "Gd.npy")},
                      G_nan_equal=bool((np.isnan(np.load(ORIG_CACHE / "G.npy")) == np.isnan(np.load(OUTD / "cache/G.npy"))).all()),
                      sd_equal=open(ORIG_CACHE / "sd.txt").read() == open(OUTD / "cache/sd.txt").read())
    # 4) so với số in trong bài (Bảng 5.1)
    C = pd.read_csv(OUTD / "v3_confirmatory.csv").set_index("name")
    R["paper_table_5_1"] = {k: dict(theta=round(float(C.loc[k, "theta"]), 4), theta_bai=v[0], sd=round(float(C.loc[k, "sd_perm"]), 4), sd_bai=v[1],
                                    n=int(C.loc[k, "n"]), n_bai=v[2], status=str(C.loc[k, "status"]), status_bai=v[3],
                                    p_RI=float(C.loc[k, "p_RI"]), p_WY=float(C.loc[k, "p_WY"]), kappa=round(float(C.loc[k, "kappa"]), 3),
                                    ci90=[float(C.loc[k, "ci90_lo"]), float(C.loc[k, "ci90_hi"])], sesoi=float(C.loc[k, "sesoi_primary"]),
                                    khop=bool(round(float(C.loc[k, "theta"]), 4) == v[0] and round(float(C.loc[k, "sd_perm"]), 4) == v[1]
                                              and int(C.loc[k, "n"]) == v[2] and str(C.loc[k, "status"]) == v[3]))
                             for k, v in PAPER_T51.items()}
    # 5) chứng minh không ghi vào kết quả gốc / bộ đệm gốc
    before = json.load(open(OUTD / "orig_fingerprint_before.json")); after = fingerprint()
    R["orig_untouched"] = dict(n_before=len(before), n_after=len(after), changed=[f for f in before if before[f] != after.get(f)],
                               new_files=[f for f in after if f not in before])
    json.dump(R, open(OUTD / "compare.json", "w"), indent=1, ensure_ascii=False, default=str)
    print(json.dumps({k: R[k] for k in ("jobs", "perm_theta", "cache", "orig_untouched")}, indent=1, ensure_ascii=False, default=str)[:4000])
    for f, t in R["tables"].items():
        worst = max(((c, v.get("max_abs", 0) or 0) for c, v in t["cols"].items()), key=lambda z: z[1], default=None)
        txt = [c for c, v in t["cols"].items() if v.get("n_khac") or v.get("nan_mismatch")]
        print(f, {k: t[k] for k in ("rows_orig", "rows_new", "only_orig", "only_new")}, "max_abs lớn nhất:", worst, "cột lệch chữ/NaN:", txt)
    for k, v in R["paper_table_5_1"].items(): print(k, v)


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "fingerprint": cmd_fingerprint()
    elif c == "compare": cmd_compare()
    else:
        R3 = load_r3()
        if c == "prep": R3.cmd_prep()
        elif c == "worker": R3.cmd_worker(int(sys.argv[2]), int(sys.argv[3]), 1e9, [])
        elif c == "collect": R3.cmd_collect()
        elif c == "check": R3.cmd_check()
        else: sys.exit("lệnh không rõ")
