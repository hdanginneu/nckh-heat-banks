"""v5_core.py — lõi dùng chung cho các phân tích POST HOC của RQ3 v5 (lập 17/12/2026). KHÔNG thuộc PAP nào; mọi kết quả là làm sau.

Dùng đúng bộ máy của rq3_v3/run_v3.py: V3Design (FWL), perm_heat, draw_pi, kappa_of, stat_row, seed v3 (20261115, khối 10 hoán vị).
- import run_v3 → dòng 13 chạy guard_real(): 10 file code + panel_v3 + county_year_drought phải khớp hashes_frozen_v3.json;
- RESD/JOBD/CH của run_v3 bị chuyển sang out/_r3_unused/ để không gì ghi vào rq3_v3/results_real/ hay ~/rq3cache/;
- D5 là lớp con của V3Design: cùng cách khử FE và cùng cơ sở Q, thêm (i) nhiều cột y, (ii) khối nhiệt tuỳ ý, (iii) tuỳ chọn bỏ FE
  ngân hàng, (iv) tính theo lô hoán vị và lưu (X̃′X̃)⁻¹ để có κ cho mọi tổ hợp tuyến tính.
Không mở file dataless nào (kiểm cờ trước khi đọc)."""
import os, sys, json, stat as _stat
from pathlib import Path
import numpy as np, pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
V3DIR = REPO / "_claude_pap/rq3_v3"
OUT = HERE / "out"; JOBS = OUT / "jobs"; CACHE = OUT / "cache"
MNT = Path.home() / "mnt/NCKH - NEU"
PANEL = MNT / "_claude_pap/rq3_v3/out/panel_v3.parquet"
COUNTY = REPO / "_claude_pap/out/county_panel.parquet"
PHASE1 = MNT / "_drive_latest/full_obs/phase1/phase1_community_all_observations_2005_2025-2.parquet"
CR_E41 = REPO / "_claude_pap/rq3_e41/out/cr_1994_2004.parquet"
INPUTS = [PANEL, MNT / "data_external/usdm/county_year_drought.parquet", MNT / "_claude_eda/out/tab/heat_county_year.parquet",
          MNT / "_drive_latest/full_obs_2005_25_tmax30/PHASE2/phase2_footprint_weights_lag1.parquet", COUNTY, PHASE1, CR_E41]
SEED_DL = 20261217


def assert_local(*paths):
    for p in paths:
        if os.stat(p).st_flags & _stat.SF_DATALESS: sys.exit(f"DỪNG: {p} đang dataless trên OneDrive; không mở (CODE_MAP 4.0).")


assert_local(*INPUTS)
if os.environ.get("PAP_FAKE", "0") == "1" or os.environ.get("SPEC", "main") != "main": sys.exit("DỪNG: chỉ SPEC=main, dữ liệu thật.")
sys.path.insert(0, str(V3DIR))
import run_v3 as R3                                                     # noqa: E402  (guard_real chạy ở đây)
R3.RESD, R3.JOBD, R3.CH = str(OUT / "_r3_unused"), str(OUT / "_r3_unused/jobs"), str(OUT / "_r3_unused/cache")
for _d in (JOBS, CACHE): _d.mkdir(parents=True, exist_ok=True)
assert R3.R == 1000 and R3.CONFIG["SEED_V3"] == 20261115 and R3.CONFIG["NPERM"] == 10 and not R3.FAKE

TH = {t["name"]: t for t in R3.thetas() if t["grp"] == "main"}         # C1..C5 đúng như v4
FAM = R3.FAMILY


# ------------------------------------------------ dữ liệu ------------------------------------------------
_B = {}
def panel():
    if "B" not in _B: _B["B"] = R3.load_panel()
    return _B["B"]


def WG():
    """W (NH-năm × hạt, trọng số tiền gửi năm t), G (hạt × 1981–2025), yrs, sd. Dựng một lần, lưu out/cache."""
    import scipy.sparse as sp
    f = CACHE / "WG.npz"
    if not f.exists():
        W, G, yrs, sd = R3.build_W(panel())
        sp.save_npz(CACHE / "W.npz", W); np.savez(f, G=G, yrs=yrs, sd=sd)
    d = np.load(f)
    return sp.load_npz(CACHE / "W.npz"), d["G"], d["yrs"], float(d["sd"])


def pis(seed, R, years, nperm=10):
    """Hoán vị năm không điểm cố định, khối c dùng default_rng([seed, c]) — đúng cách của run_v3.all_pis (seed v3 → trùng 1000 π đầu)."""
    out, c = [], 0
    while len(out) < R:
        rng = np.random.default_rng([seed, c]); out.extend(R3.draw_pi(rng, years) for _ in range(nperm)); c += 1
    return out[:R]


def theta_frame(B, th, rows=None):
    """Mẫu của θ như v4 (mẫu chung nếu θ ghép nhiều h; winsor 1%/99% riêng từng h TRONG mẫu), giới hạn thêm về `rows` nếu có.
    Trả (s, Y): s = frame của h đầu (chỉ số = hàng của B), Y = các cột y_h đã winsor, cùng thứ tự hàng."""
    base = R3.common_rows(B, th) if th["common"] else None
    if rows is not None: base = pd.Index(rows) if base is None else base.intersection(rows)
    fr = [R3.make_frame(B, th["C"], f"{th['var']}_h{h}", h, rows=base, opts=th["opts"]) for h in th["hs"]]
    for f in fr[1:]: assert f.index.equals(fr[0].index)
    return fr[0].copy(), np.column_stack([f[f"{th['var']}_h{h}"].to_numpy(float) for f, h in zip(fr, th["hs"])])


# ------------------------------------------------ thiết kế ------------------------------------------------
class D5(R3.V3Design):
    """V3Design mở rộng. Mặc định (bank_fe=True, extra_fixed=()) cho đúng β của V3Design (kiểm ở cmd_selftest)."""
    def __init__(self, s, Y, bank_fe=True, extra_fixed=()):
        s = s.reset_index()
        s2, yn = R3.year_ints(s, 2)
        self.bank_fe = bank_fe
        self.g = R3.codes(s.idrssd); self.ng = int(self.g.max()) + 1
        self.cnt = np.bincount(self.g, minlength=self.ng).astype(float)
        self.joint = False
        fixed = R3.RAIN + R3.BANK_CTRL + yn + list(extra_fixed)
        dy = R3.codes(s.div_year); Dd = np.zeros((len(s), int(dy.max()) + 1)); Dd[np.arange(len(s)), dy] = 1.0
        F = self.within(np.column_stack([Dd, s2[fixed].to_numpy(float)]))
        try:
            U, sv, _ = np.linalg.svd(F, full_matrices=False)
        except np.linalg.LinAlgError:
            import scipy.linalg as sla
            U, sv, _ = sla.svd(F, full_matrices=False, lapack_driver="gesvd")
        self.Q = U[:, sv > sv[0] * 1e-11]
        self.Yt = self.resid(self.within(np.asarray(Y, float).reshape(len(s), -1)))
        self.yt = self.Yt[:, 0]
        self.M = np.column_stack([s[m].to_numpy(float) for m in R3.LIN])
        self.rows, self.year = s["index"].to_numpy(), s.year.to_numpy()
        self.idrssd = s.idrssd.to_numpy()

    def within(self, A):
        return R3.V3Design.within(self, A) if self.bank_fe else np.asarray(A, float)

    def block(self, hvecs):
        """Mỗi vectơ nhiệt h → [h·FS10, h·z_size, h·z_liq, h·z_lat, h] (đúng thứ tự của V3Design._xt)."""
        cols = []
        for h in hvecs:
            h = np.asarray(h, float); cols += [h * self.M[:, j] for j in range(self.M.shape[1])] + [h]
        return np.column_stack(cols)

    def fit_batch(self, hsets):
        """hsets: list, mỗi phần tử là list vectơ nhiệt. Trả β (B, k, m) bằng lstsq như V3Design và V = (X̃′X̃)⁻¹ (B, k, k)."""
        Xs = [self.block(h) for h in hsets]; k = Xs[0].shape[1]
        X = self.resid(self.within(np.column_stack(Xs)))
        bs, Vs = [], []
        for i in range(len(Xs)):
            Xi = X[:, i * k:(i + 1) * k]
            bs.append(np.linalg.lstsq(Xi, self.Yt, rcond=None)[0]); Vs.append(np.linalg.inv(Xi.T @ Xi))
        return np.array(bs), np.array(Vs)


def run_perms(D, heat_of, pi_list, obs_hset, batch=None):
    """β, V cho nhiệt quan sát và cho từng π. heat_of(pi) → list vectơ nhiệt (cùng thứ tự với obs_hset)."""
    bo, Vo = D.fit_batch([obs_hset])
    k = D.block(obs_hset).shape[1]; batch = batch or max(1, 60 // k)
    B_, V_ = [], []
    for i in range(0, len(pi_list), batch):
        b, V = D.fit_batch([heat_of(p) for p in pi_list[i:i + batch]]); B_.append(b); V_.append(V)
    return bo[0], Vo[0], np.concatenate(B_), np.concatenate(V_)


# ------------------------------------------------ thống kê ------------------------------------------------
def comb(beta, V, c, w):
    """θ = Σ_h w_h (c′β_h) và RSS_c = 1/(c′Vc). beta (..., k, m); V (..., k, k); c (k,); w (m,)."""
    th = np.einsum("...km,k,m->...", beta, c, w)
    rss = 1.0 / np.einsum("...ij,i,j->...", V, c, c)
    return th, rss


def stat_c(name, beta_o, V_o, beta_p, V_p, c, w):
    """stat_row của run_v3 cho tổ hợp c′β ghép theo w; κ = kappa_of với RSS của tổ hợp (c = e0 → đúng κ của v4)."""
    o, ro = comb(beta_o, V_o, c, w); t, rp = comb(beta_p, V_p, c, w)
    kap = R3.kappa_of(dict(obs_rss=float(ro), perm_rss=list(rp)))
    return R3.stat_row(name, float(o), t, kap)


def e(k, *idx_w):
    c = np.zeros(k)
    for i, wv in idx_w: c[i] += wv
    return c


def save_job(name, **arrays):
    meta = arrays.pop("meta", {})
    np.savez(JOBS / f"{name}.npz", **arrays)
    json.dump(meta, open(JOBS / f"{name}.json", "w"), indent=1, ensure_ascii=False, default=str)
