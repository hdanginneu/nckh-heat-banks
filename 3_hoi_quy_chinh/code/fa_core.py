"""fa_core.py — lõi của nhánh r9 "báo động giả" (LÀM SAU, 22/12/2026). Tự chứa, chỉ ĐỌC dữ liệu gốc, chỉ GHI vào OUT.
Ý chính: giữ nguyên ngân hàng thật, đổi thời tiết của năm t lấy thời tiết của năm khác (cả bản đồ một năm đi cùng nhau), chạy lại hồi quy,
rồi đếm xem sai số chuẩn thông thường gọi thời tiết giả đó là "có ý nghĩa 5%" bao nhiêu lần. Đúng ra phải khoảng 5%."""
import os, sys, json, stat as _stat, hashlib, time
from pathlib import Path
import numpy as np, pandas as pd, scipy.sparse as sp
from scipy.stats import norm, t as tdist, beta as betad

HOME = Path.home()
REPO = Path(os.environ.get("RQ3_REPO", HOME / "Projects/NCKH NEU /nckh-heat-banks"))
MNT = Path(os.environ.get("RQ3_MNT", HOME / "mnt/NCKH - NEU"))
PAP = REPO / "_claude_pap"
OUT = Path(os.environ.get("RQ3_R9_OUT", PAP / "r9_bao_dong_gia_out")); OUT.mkdir(parents=True, exist_ok=True)
CODE = Path(__file__).resolve().parent
R_PERM = int(os.environ.get("RQ3_R", "1000"))
SEED_MAIN, SEED_E41 = 20261115, 20261116                       # như v4/J05 và J07
SF_DATALESS = getattr(_stat, "SF_DATALESS", 0x40000000)
RAIN = ["ppt_season_z", "ppt_z2"]; CTRL = ["log_total_assets_l1", "liquidity_ratio_l1", "loans_to_assets_l1"]
LIN = ["FS10", "z_size", "z_liq", "z_lat"]


# ------------------------------------------------------------------ đường dẫn
def paths(name):
    E, TAB = "_claude_pap/rq3_e41/out", "_claude_eda/out/tab"
    m = {"panel_v3": [MNT / "_claude_pap/rq3_v3/out/panel_v3.parquet", PAP / "rq3_v3/out/panel_v3.parquet"],
         "phase1": [MNT / "_drive_latest/full_obs/phase1/phase1_community_all_observations_2005_2025-2.parquet"],
         "footprint": [MNT / "_drive_latest/full_obs_2005_25_tmax30/PHASE2/phase2_footprint_weights_lag1.parquet"],
         "heat": [MNT / TAB / "heat_county_year.parquet", REPO / TAB / "heat_county_year.parquet"],
         "ag07": [MNT / "_claude_feasibility/out/07_ffiec_ag_bank_year.parquet", REPO / "_claude_feasibility/out/07_ffiec_ag_bank_year.parquet"],
         "scales": [MNT / "_claude_pap/out/bank_scales.json", PAP / "out/bank_scales.json"],
         "panel_e41": [REPO / E / "panel_e41.parquet", MNT / E / "panel_e41.parquet"], "W_e41": [REPO / E / "W_e41.npz", MNT / E / "W_e41.npz"],
         "G_e41": [REPO / E / "G_e41.npz", MNT / E / "G_e41.npz"], "cr": [REPO / E / "cr_1994_2004.parquet", MNT / E / "cr_1994_2004.parquet"]}
    ov = os.environ.get(f"RQ3_PATH_{name.upper()}")
    return [Path(ov)] if ov else m[name]


def P(name):
    for c in paths(name):
        if c.exists():
            if getattr(os.stat(c), "st_flags", 0) & SF_DATALESS: sys.exit(f"DỪNG: {c} chưa tải về máy (dataless). Trong Finder chọn 'Always Keep on This Device' rồi chạy lại.")
            return c
    sys.exit(f"DỪNG: không thấy {name}. Đã tìm:\n  " + "\n  ".join(map(str, paths(name))))


RMA_DIRS = [Path(x) for x in os.environ["RQ3_RMA_DIRS"].split(os.pathsep)] if os.environ.get("RQ3_RMA_DIRS") else \
    [PAP / "rq3_v5_reframe/rma_download", HOME / "Projects/NCKH NEU /nckh_data/external/rma", PAP / "rq3_v5_reframe2/rma_download", HOME / "Projects/nckh_data/external/rma"]


def sobcov_path(y): return next((d / f"sobcov_{y}.zip" for d in RMA_DIRS if (d / f"sobcov_{y}.zip").exists()), None)


# ------------------------------------------------------------------ hoán vị năm
def pis(seed, R, years, nperm=10):
    """R hoán vị năm không điểm cố định; khối c dùng default_rng([seed, c]) — trùng dãy của v4/J05/J07 khi cùng seed và cùng danh sách năm."""
    years = np.array(list(years)); out, c = [], 0
    while len(out) < R:
        rng = np.random.default_rng([seed, c])
        for _ in range(nperm):
            while True:
                q = rng.permutation(years)
                if (q != years).all(): break
            out.append(dict(zip(years.tolist(), q.tolist())))
        c += 1
    return out[:R]


def windows(years, first=1981, last=2025):
    """Thời tiết giả GIỮ nguyên thứ tự thời gian: gán cho mẫu một đoạn năm liền nhau khác (xuôi và ngược). Giữ được xu hướng và quán tính."""
    years = sorted(years); T, t0 = len(years), years[0]; assert years == list(range(t0, t0 + T)); W = []
    for s in range(first, last - T + 2):
        if s != t0: W.append(("xuôi", s, {t: s + i for i, t in enumerate(years)}))
        W.append(("ngược", s, {t: s + T - 1 - i for i, t in enumerate(years)}))
    return W


# ------------------------------------------------------------------ khử hiệu ứng cố định
class Absorb:
    """Khử FE đơn vị + FE nhóm (vd bang×năm) + các cột Z. Chính xác theo FWL: giải hệ chuẩn tắc trên phần đã trừ trung bình đơn vị."""
    def __init__(self, unit, grp=None, Z=None):
        self.g = pd.factorize(pd.Series(np.asarray(unit)).astype(str))[0]; self.n = len(self.g); self.ng = self.g.max() + 1
        self.cnt = np.bincount(self.g, minlength=self.ng).astype(float)
        self.D = None; K = 0
        if grp is not None:
            d = pd.factorize(pd.Series(np.asarray(grp)).astype(str))[0]; K = d.max() + 1
            self.D = sp.csr_matrix((np.ones(self.n), (np.arange(self.n), d)), shape=(self.n, K)); self.Dt = self.D.T.tocsr()
        self.Zw = np.zeros((self.n, 0)) if Z is None or np.size(Z) == 0 else self.within(np.asarray(Z, float).reshape(self.n, -1))
        nz = np.sqrt((self.Zw ** 2).sum(0)); self.Zw = self.Zw[:, nz > 0] / nz[nz > 0]
        k = K + self.Zw.shape[1]; S = np.zeros((k, k)); ref = np.ones(k)
        if K:
            B = sp.csr_matrix((np.ones(self.n), (np.arange(self.n), self.g)), shape=(self.n, self.ng)); BD = (B.T @ self.D).tocsr(); cn = np.asarray(self.D.sum(0)).ravel()
            S[:K, :K] = np.diag(cn) - (BD.T @ sp.diags(1 / self.cnt) @ BD).toarray(); ref[:K] = cn
            if self.Zw.shape[1]: S[:K, K:] = self.Dt @ self.Zw; S[K:, :K] = S[:K, K:].T
        S[K:, K:] = self.Zw.T @ self.Zw
        self.K, self.A = K, None
        if k:
            sc = 1 / np.sqrt(ref); lam, U = np.linalg.eigh(S * sc[:, None] * sc[None, :]); ok = lam > lam.max() * 1e-10
            self.A = (U[:, ok] / lam[ok]) @ U[:, ok].T * sc[:, None] * sc[None, :]

    def within(self, X):
        X = np.asarray(X, float); one = X.ndim == 1
        if one: X = X[:, None]
        R = np.column_stack([X[:, j] - (np.bincount(self.g, X[:, j], self.ng) / self.cnt)[self.g] for j in range(X.shape[1])])
        return R[:, 0] if one else R

    def _proj(self, X):
        r = np.vstack([self.Dt @ X if self.K else np.zeros((0, X.shape[1])), self.Zw.T @ X]); c = self.A @ r
        out = X - self.Zw @ c[self.K:]
        return out - self.within(self.D @ c[:self.K]) if self.K else out

    def resid(self, X):
        X = np.asarray(X, float); one = X.ndim == 1; R = self.within(X[:, None] if one else X)
        if self.A is not None: R = self._proj(self._proj(R))               # lần hai để dọn sai số làm tròn
        return R[:, 0] if one else R


# ------------------------------------------------------------------ các kiểu sai số chuẩn
class SEs:
    """Phương sai của một hệ số theo nhiều cách phân cụm. Đầu vào: s_i = z_i·u_i (z = hồi quy phụ của hệ số, u = phần dư)."""
    def __init__(self, s, conley_km=500):
        f = lambda c: pd.factorize(pd.Series(np.asarray(c)).astype(str))[0]
        yr = s.year.astype(str); st = s.hq_state.astype(str)
        self.c = {"cụm ngân hàng": f(s.idrssd), "cụm hạt": f(s.hq_county_fips_l1), "cụm bang": f(st), "cụm năm": f(yr), "cụm bang×năm": f(st + yr)}
        self.G = {k: int(v.max()) + 1 for k, v in self.c.items()}
        self.names = ["không cụm (HC)"] + list(self.c) + ["hai chiều ngân hàng & năm", "hai chiều bang & năm", f"Conley {conley_km} km + cụm ngân hàng"]
        G = self.G; dfs = [np.inf] + [G[k] - 1 for k in self.c] + [min(G["cụm ngân hàng"], G["cụm năm"]) - 1, min(G["cụm bang"], G["cụm năm"]) - 1, np.inf]
        self.crit = np.array([norm.ppf(.975) if not np.isfinite(d) else tdist.ppf(.975, d) for d in dfs])
        h = s[["hq_county_fips_l1", "hq_lat", "hq_lon"]].astype({"hq_county_fips_l1": str}).drop_duplicates("hq_county_fips_l1")
        ci = pd.Series(np.arange(len(h)), index=h.hq_county_fips_l1).reindex(s.hq_county_fips_l1.astype(str)).to_numpy()
        la, lo = np.radians(h.hq_lat.to_numpy(float)), np.radians(h.hq_lon.to_numpy(float))
        a = np.sin((la[:, None] - la) / 2) ** 2 + np.cos(la)[:, None] * np.cos(la) * np.sin((lo[:, None] - lo) / 2) ** 2
        self.Kc = np.clip(1 - 2 * 6371 * np.arcsin(np.sqrt(np.clip(a, 0, 1))) / conley_km, 0, None).astype(np.float32); np.fill_diagonal(self.Kc, 1.0)
        self.Kc[~np.isfinite(self.Kc)] = 0
        self.yc = f(yr); self.T = self.yc.max() + 1; self.cell = ci * self.T + self.yc; self.nc = len(h)

    def __call__(self, si):
        hc = float(si @ si); v = {k: float((np.bincount(c, si, self.G[k]) ** 2).sum()) * self.G[k] / (self.G[k] - 1) for k, c in self.c.items()}
        M = np.bincount(self.cell, si, self.nc * self.T).reshape(self.nc, self.T).astype(np.float32); con = float((M * (self.Kc @ M)).sum())
        two = lambda a, b, ab: max(v[a] + v[b] - ab, v[a], v[b])            # tránh phương sai âm
        return np.sqrt(np.array([hc] + list(v.values()) + [two("cụm ngân hàng", "cụm năm", hc), two("cụm bang", "cụm năm", v["cụm bang×năm"]),
                                                            max(con + v["cụm ngân hàng"] - hc, v["cụm ngân hàng"])]))


# ------------------------------------------------------------------ ước lượng cho thời tiết thật và thời tiết tráo
class Fit:
    def __init__(self, ab, y, c, ses=None):
        self.ab, self.y, self.c, self.ses = ab, ab.resid(np.asarray(y, float)), np.atleast_1d(np.asarray(c, float)), ses

    def many(self, gen, batch=16):
        """gen sinh ma trận X (n×k) cho từng thời tiết. Trả b (R,k), rss (R,) của tổ hợp c'β, se (R, số kiểu SE) nếu có."""
        b_, r_, s_, buf = [], [], [], []
        def flush():
            Z = self.ab.resid(np.column_stack(buf)); k = buf[0].shape[1]
            for i in range(len(buf)):
                X = Z[:, i * k:(i + 1) * k]; V = np.linalg.inv(X.T @ X); b = V @ (X.T @ self.y); b_.append(b); r_.append(1 / float(self.c @ V @ self.c))
                if self.ses is not None: s_.append(self.ses((X @ (V @ self.c)) * (self.y - X @ b)))
            buf.clear()
        for X in gen:
            buf.append(np.asarray(X, float).reshape(self.ab.n, -1))
            if len(buf) >= batch: flush()
        if buf: flush()
        return np.array(b_), np.array(r_), np.array(s_)


def summary(th, rss, thp, rssp):
    """p hoán vị, sd hoán vị, κ và CI90 như v4; MDE80 hai phía 5%."""
    kap = float(np.sqrt(np.median(rssp) / rss)); sd = float(thp.std(ddof=1)); sa = sd * max(1, kap)
    return dict(theta=float(th), sd_perm=sd, kappa=kap, sd_adj=sa, mean_perm=float(thp.mean()), p_RI=float((1 + (np.abs(thp) >= abs(th)).sum()) / (1 + len(thp))),
                ci90_lo=float(th - 1.6449 * sa), ci90_hi=float(th + 1.6449 * sa), mde80=2.8016 * sa, R=len(thp))


def cp_interval(k, n):
    """Khoảng tin cậy 95% Clopper–Pearson cho một tỷ lệ đếm được."""
    return (0.0 if k == 0 else float(betad.ppf(.025, k, n - k + 1))), (1.0 if k == n else float(betad.ppf(.975, k + 1, n - k)))


# ------------------------------------------------------------------ dữ liệu
def winsor(x, p=0.01):
    x = pd.Series(np.asarray(x, float)); lo, hi = x.quantile([p, 1 - p]); return x.clip(lo, hi).to_numpy()


def year_x(year, bases):
    yrs = sorted(np.unique(year))[1:]; return np.column_stack([(year == y) * np.asarray(b, float) for b in bases for y in yrs])


class Main:
    """Panel 2006–2024 của v4 + bản đồ thời tiết hạt 1981–2025 + trọng số chi nhánh."""
    def __init__(self):
        import pyarrow.parquet as pq
        have = pq.ParquetFile(P("panel_v3")).schema_arrow.names
        cols = ["idrssd", "year", "division", "hq_state", "hq_county_fips_l1", "hq_lat", "hq_lon", "heat", "farmshare_pre"] + RAIN + CTRL + LIN + \
               ["NCOc_h0", "NCOc_h2", "NCOc_h6", "PDNAflt_h0"]
        B = pd.read_parquet(P("panel_v3"), columns=[c for c in cols if c in have]).reset_index(drop=True)
        B["idrssd"] = pd.to_numeric(B.idrssd).astype("int64").astype(str); B["hq_county_fips_l1"] = B.hq_county_fips_l1.astype(str).str.replace(r"\.0$", "", regex=True).str.zfill(5)
        B["div_year"] = B.division + "_" + B.year.astype(str); B["state_year"] = B.hq_state.astype(str) + "_" + B.year.astype(str)
        H = pd.read_parquet(P("heat"), columns=["county_fips", "year", "gdd_ex29", "days_gt30_year"]); H["county_fips"] = H.county_fips.astype(str).str.zfill(5)
        self.cty = np.sort(H.county_fips.unique()); self.yrs = np.arange(1981, 2026)
        pv = lambda v: H.pivot(index="county_fips", columns="year", values=v).reindex(index=self.cty, columns=self.yrs).to_numpy(float)
        self.G, self.D30 = pv("gdd_ex29"), pv("days_gt30_year"); self.sd = json.load(open(P("scales")))["sd_gdd_bank"]
        B["ci"] = pd.Series(np.arange(len(self.cty)), index=self.cty).reindex(B.hq_county_fips_l1).to_numpy()
        fw = pd.read_parquet(P("footprint"), columns=["analysis_year", "idrssd", "county_fips", "deposit_weight_l1"])
        fw = fw[(fw.deposit_weight_l1 > 0) & fw.analysis_year.between(2006, 2024)].copy(); fw["idrssd"] = pd.to_numeric(fw.idrssd).astype("int64").astype(str)
        m = fw.merge(B[["idrssd", "year"]].assign(row=np.arange(len(B))), left_on=["idrssd", "analysis_year"], right_on=["idrssd", "year"])
        col = pd.Series(np.arange(len(self.cty)), index=self.cty).reindex(m.county_fips.astype(str).str.zfill(5)).to_numpy(); ok = ~np.isnan(col)
        self.W = sp.csr_matrix((m.deposit_weight_l1.to_numpy(float)[ok], (m.row.to_numpy()[ok], col[ok].astype(int))), shape=(len(B), len(self.cty)))
        B["wmax"] = np.asarray(self.W.max(axis=1).todense()).ravel()
        Lv = pd.read_parquet(P("phase1"), columns=["idrssd", "year", "npl_amount_kusd", "total_loans_kusd", "farmland_loans_kusd", "ag_production_loans_kusd"])
        a = pd.read_parquet(P("ag07"), columns=["idrssd", "year", "farm_pd30_89", "farm_pd90", "farm_nonaccrual"])
        for d in (Lv, a): d["idrssd"] = pd.to_numeric(d.idrssd).astype("int64").astype(str)
        self.L = Lv.drop_duplicates(["idrssd", "year"]).merge(a.drop_duplicates(["idrssd", "year"]), on=["idrssd", "year"], how="left").set_index(["idrssd", "year"])
        self.B = B

    def at(self, k): return self.L.reindex(pd.MultiIndex.from_arrays([self.B.idrssd, self.B.year + k])).reset_index(drop=True)

    def hq(self, s, field, lag=0):
        M = self.D30 if field == "days" else self.G / self.sd; ci = s.ci.to_numpy(int); y = s.year.to_numpy()
        return lambda pm: np.nan_to_num(M[ci, np.array([pm[t - lag] for t in y]) - 1981])[:, None]

    def fp(self, s, center=None):
        """Nhiệt mạng chi nhánh W·G/sd; center = danh sách năm để trừ trung bình của từng hạt (nhiệt lệch khỏi mức thường của chính hạt)."""
        G = np.nan_to_num(self.G); G = G - (G[:, np.array(center) - 1981].mean(1, keepdims=True) if center is not None else 0)
        y = s.year.to_numpy(); sel = {t: (np.where(y == t)[0], self.W[s.index.to_numpy()[y == t]]) for t in np.unique(y)}
        def f(pm):
            o = np.empty(len(s))
            for t, (i, Wt) in sel.items(): o[i] = Wt @ G[:, pm[t] - 1981]
            return o / self.sd
        return f


class Early(Main):
    """Panel 1995–2006 của nhánh E41 (cùng định nghĩa biến). Không có nợ xấu toàn ngân hàng trước 2005 nên thiết kế A không chạy được ở đây."""
    def __init__(self):
        B = pd.read_parquet(P("panel_e41")).reset_index(drop=True); B["idrssd"] = pd.to_numeric(B.idrssd).astype("int64").astype(str); g = np.load(P("G_e41"))
        self.W = sp.load_npz(P("W_e41")).tocsr(); self.G, self.yrs, self.sd = g["G"], np.array([int(v) for v in g["gy"]]), float(g["sd"]); assert self.yrs[0] == 1981
        self.cty = np.array([str(int(c)).zfill(5) for c in g["cty"]]); self.D30 = None
        B["hq_county_fips_l1"] = pd.to_numeric(B.hq_county_fips_l1).astype("Int64").astype(str).str.zfill(5); B["ci"] = pd.Series(np.arange(len(self.cty)), index=self.cty).reindex(B.hq_county_fips_l1).to_numpy()
        if "ppt_z2" not in B: B["ppt_z2"] = B.ppt_season_z ** 2
        B["div_year"] = B.division + "_" + B.year.astype(str); B["state_year"] = B.hq_state.astype(str) + "_" + B.year.astype(str); B["wmax"] = np.asarray(self.W.max(axis=1).todense()).ravel()
        c = ["total_loans_kusd", "farmland_loans_kusd", "ag_production_loans_kusd"]; f = ["farm_pd30_89", "farm_pd90", "farm_nonaccrual"]; k = ["idrssd", "year"]
        a = pd.read_parquet(P("cr"), columns=k + c + f); b = pd.read_parquet(P("phase1"), columns=k + c).drop_duplicates(k); d = pd.read_parquet(P("ag07"), columns=k + f).drop_duplicates(k)
        for x in (a, b, d): x["idrssd"] = pd.to_numeric(x.idrssd).astype("int64").astype(str)
        self.L = pd.concat([a[a.year <= 2004], b[b.year >= 2005].merge(d, on=k, how="left")]).drop_duplicates(k).set_index(k); self.B = B


IDENT = {t: t for t in range(1981, 2026)}


# ------------------------------------------------------------------ băm, ghi, nhật ký
def sha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()


def guard_plan():
    if os.environ.get("RQ3_SELFTEST") == "1": return
    f = CODE.parent / "PLAN.sha256"
    if not f.exists(): sys.exit("DỪNG: chưa có PLAN.sha256.")
    H = [l.split(None, 1) for l in open(f, encoding="utf-8") if l.strip() and not l.startswith("#")]
    bad = [n.strip() for h, n in H if sha(CODE.parent / n.strip()) != h]
    if bad: sys.exit(f"DỪNG: tệp khác bản đã băm: {bad}")
    print("Kiểm băm: khớp", len(H), "tệp", flush=True)


def save(name, obj):
    if isinstance(obj, pd.DataFrame): obj.to_csv(OUT / name, index=False)
    else: json.dump(obj, open(OUT / name, "w", encoding="utf-8"), indent=1, ensure_ascii=False, default=float)


def log(m):
    m = f"{time.strftime('%H:%M:%S')} {m}"; print(m, flush=True); open(OUT / "RUN_LOG.txt", "a", encoding="utf-8").write(m + "\n")
