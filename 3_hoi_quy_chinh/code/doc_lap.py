"""doc_lap.py — BẢN VIẾT ĐỘC LẬP để đối chiếu trên dữ liệu giả. Không dùng fa_core.py, chung.py hay bất kỳ tệp code nào khác của gói: tự đọc bảng 30 năm, tự dựng biến,
tự hồi quy bằng ma trận biến giả đầy đủ (ngân hàng, vùng × năm…) và phân tích QR, tự xếp khối, tự tìm khoảng bằng cách dò từng giá trị β, tự tính sai số cụm bằng cách cộng theo nhóm.
Dùng: python3 doc_lap.py <thư mục bảng giả> <thư mục kết quả>"""
import json, sys
from itertools import permutations
from math import log
from pathlib import Path
import numpy as np, pandas as pd, scipy.sparse as sp
from scipy.linalg import qr
from scipy.stats import t as ptt

NAM = range(1995, 2025); Z4 = ["f", "z_quy_mo", "z_thanh_khoan", "z_vi_do"]; MUA = ["mua_z", "mua_z2"]; T1 = ["log_ts_l1", "thanh_khoan_l1", "du_no_ts_l1"]; HS = range(1981, 1995)


def cat(v): return np.quantile(v, .01), np.quantile(v, .99)


class Bang:
    def __init__(self, goc):
        R = Path(goc); d = pd.read_parquet(R / "bang30.parquet"); self.W = sp.load_npz(R / "W30.npz").toarray(); self.W = self.W / np.maximum(self.W.sum(1, keepdims=True), 1e-300); g = np.load(R / "G30.npz"); self.G, self.R = g["G"], g["mua_z"]; self.D = json.load(open(R / "don_vi.json"))["do_ngay_1C"]; d["f"] = 10 * d.FS; d["f92"] = 10 * d.FS_9294; d["f42"] = 10 * d.FS_t4_t2; d["C"] = [c if h >= .5 else np.nan for c, h in zip(d.C0, d.C0_chac)]; d["hang"] = range(len(d)); self.d = d; self.goc = R
        self.sau, self.tu01 = self.nen_khac("nen_nua_sau.parquet", 2010), self.nen_khac("nen_tu_2001.parquet", 2001)

    def nen_khac(self, tep, dau):
        """Bảng với biến nền lấy từ tệp nền khác, từ năm `dau`."""
        n = pd.read_parquet(self.goc / tep).set_index("cert"); s = self.d.drop(columns=["FS", "f", "z_quy_mo", "z_thanh_khoan", "z_vi_do", "nen_nam_cuoi"]).join(n[["FS", "z_quy_mo", "z_thanh_khoan", "z_vi_do", "nen_nam_cuoi"]], on="cert"); s["f"] = 10 * s.FS
        if "C0" in n: s = s.drop(columns=["C"]).join(n[["C0", "C0_chac"]].rename(columns=lambda c: c + "m"), on="cert"); s["C"] = [c if h >= .5 else np.nan for c, h in zip(s.C0m, s.C0_chacm)]
        return s[(s.year >= dau) & (s.nen_nam_cuoi + 2 <= s.year)]

    def mau(self, d, y, cay=False): x = d[(d.vao_mau == 1)].dropna(subset=[y] + MUA + Z4); return x[x.C.notna()] if cay else x

    def nhiet(self, s, gan=None, tb=HS, tho=False):
        """Nhiệt của từng dòng: cộng theo hạt, trọng số tiền gửi × (nhiệt hạt của năm được gán − trung bình hạt), chia cho số độ–ngày của +1°C."""
        m = 0 if tho else self.G[:, [t - 1981 for t in tb]].mean(1); o = np.empty(len(s)); nam = s.year.to_numpy(); w = self.W[s.hang.to_numpy()]
        for t in set(nam): i = nam == t; o[i] = w[i] @ (self.G[:, (gan[t] if gan else t) - 1981] - m) / self.D
        return o


def gia(v): return pd.get_dummies(pd.Series(np.asarray(v)).astype(str)).to_numpy(float)


class HoiQuy:
    def __init__(self, B, s, cay, thang=None, fe="vung", vung_fs=False, xh=False, don=False, mot=False, f="f", t1=False, mua=None, them=None, nua=None):
        nam = s.year.to_numpy(); self.B, self.s = B, s; N = gia(nam); vn = gia(s.division + s.year.astype(str)); L = [s[f].to_numpy()] + [s[c].to_numpy() for c in Z4[1:]]; khoi = [gia(s.cert if nua is None else s.cert.astype(str) + "_" + pd.Series(nua, index=s.index).astype(str)), s[MUA].to_numpy(float) if mua is None else mua] + ([s[T1].to_numpy(float)] if t1 or don else []) + ([] if them is None else [them])
        if nua is not None: khoi[1] = np.column_stack([khoi[1] * (nua == j)[:, None] for j in (0, 1)])
        if don: khoi.append(N); self.nhan, self.c = [np.ones(len(s))], [1.0]
        else:
            khoi.append(vn if fe == "vung" else gia(s.hq_state + s.year.astype(str))); khoi += [(vn if vung_fs else N) * L[0][:, None]] + [N * z[:, None] for z in L[1:]]; self.nhan, self.c = L + [np.ones(len(s))], [1.0, 0, 0, 0, 0]
            if cay:
                if thang is None: u = s.groupby("cert").C.first(); m, sd = u.mean(), u.std(); q = (s.C - m) / sd; thang = (m, sd, (q * s[f]).sum() / s[f].sum())
                q = ((s.C - thang[0]) / thang[1]).to_numpy(); khoi += [N * q[:, None], N * (q * L[0])[:, None]]; self.nhan = self.nhan + [q * L[0], q]; self.c = [1.0, 0, 0, 0, 0, thang[2], 0]
            if xh: b = gia(s.hq_state) * (nam - 2009.5)[:, None]; khoi += [b, b * L[0][:, None]]
        if mot: self.nhan, self.c = [np.ones(len(s))], [1.0]
        self.thang = thang; A = np.column_stack(khoi); A = A / np.maximum(np.sqrt((A ** 2).sum(0)), 1e-300); Q, R, _ = qr(A, mode="economic", pivoting=True); r = np.abs(np.diag(R)); self.Q = Q[:, r > r[0] * 1e-9]; self.c = np.array(self.c)

    def khu(self, v): return v - self.Q @ (self.Q.T @ v)

    def chay(self, y, gan=None, tb=HS, tho=False):
        """Trả về hệ số chính, độ chính xác, và (điểm z, phần dư) để tính sai số cụm."""
        h = self.B.nhiet(self.s, gan, tb, tho); X = self.khu(np.column_stack([h * q for q in self.nhan])); V = np.linalg.inv(X.T @ X); y = self.khu(np.asarray(y, float)); b = V @ X.T @ y; return float(self.c @ b), 1 / float(self.c @ V @ self.c), X @ V @ self.c, y - X @ b

    def he_so(self, y, *a, **k): return self.chay(y, *a, **k)[0]

    def khoi(self, y, nam=NAM, dai=5, khoang=True, tb=HS):
        """Hệ số của mọi cách xếp khối, p, và khoảng 90% bằng cách dò β: p(β) tính lại trên kết quả đã trừ β × nhiệt × FarmShare."""
        nam = list(nam); K = [nam[i:i + dai] for i in range(0, len(nam), dai)]; G = [dict(zip(nam, sum(p, []))) for p in permutations(K)]; y2 = self.B.nhiet(self.s, None, tb) * self.nhan[0]; t = np.array([[self.he_so(v, g, tb) for v in ((y, y2) if khoang else (y,))] for g in G]); a = t[:, 0]; p = float(np.mean(np.abs(a) >= abs(a[0]) * (1 - 1e-10)))
        if not khoang: return a, p, None, None
        pb = lambda be: np.mean(np.abs(a - be * t[:, 1]) >= abs(a[0] - be) * (1 - 1e-12)); dau = []
        for huong in (-1, 1):
            trong, ngoai = 0.0, 1e-3
            while pb(a[0] + huong * ngoai) > .10 + 1e-9: ngoai *= 2
            for _ in range(80): g = (trong + ngoai) / 2; trong, ngoai = (g, ngoai) if pb(a[0] + huong * g) > .10 + 1e-9 else (trong, g)
            dau.append(a[0] + huong * trong)
        return a, p, dau[0], dau[1]


def cum(z, u, s, kieu):
    """Sai số cụm: cộng z·u theo nhóm, bình phương, cộng lại, nhân G/(G − 1)."""
    e = pd.Series(z * u, index=s.index); v = lambda c: (e.groupby(s[c]).sum() ** 2).sum() * s[c].nunique() / (s[c].nunique() - 1); a, n = v("cert"), v("year")
    return (max(a + n - (e ** 2).sum(), a, n) if kieu == "hai" else v(kieu)) ** .5


def mua_sd(B, s):
    """Mưa hạt chia cho độ lệch chuẩn 1981–1994 của hạt, gộp theo tiền gửi, bậc một và trung bình của bình phương."""
    Z = B.R / B.R[:, :14].std(1, ddof=1)[:, None]; w, j = B.W[s.hang.to_numpy()], s.year.to_numpy() - 1981; return np.column_stack([np.einsum("ij,ij->i", w, Z[:, j].T), np.einsum("ij,ij->i", w, Z[:, j].T ** 2)])


def hai_nua(B, s, cay, y):
    """Hệ số từng nửa và mức chênh qua 720 cách xếp, sau khi trừ một bộ hệ số chung. Hai hồi quy riêng cho hai nửa; bộ hệ số chung lấy từ một hồi quy gộp có hiệu ứng ngân hàng riêng cho từng nửa."""
    co = set(s[s.year < 2010].cert) & set(s[s.year >= 2010].cert); k = s.cert.isin(co).to_numpy(); s, y = s[k], y[k]; y = kep(y); P = HoiQuy(B, s, cay, nua=(s.year >= 2010).to_numpy().astype(int)); H = [HoiQuy(B, s[m], cay, P.thang) for m in (s.year < 2010, s.year >= 2010)]; m = (s.year < 2010).to_numpy()
    a, b = H[0].he_so(y[m]), H[1].he_so(y[~m]); h = B.nhiet(s); X = np.column_stack([h * q for q in P.nhan]); x = P.khu(X); r = y - X @ np.linalg.lstsq(x, P.khu(y), rcond=None)[0]; K = [list(range(t, t + 5)) for t in range(1995, 2025, 5)]; g = [dict(zip(NAM, sum(p, []))) for p in permutations(K)]; d = np.array([H[1].he_so(r[~m], q) - H[0].he_so(r[m], q) for q in g]); return a, b, d, float(np.mean(np.abs(d) >= abs(d[0]) * (1 - 1e-10))), len(co)


def kep(v): return np.clip(v, *cat(v))


def so(goc, out):
    out = Path(out); doc = lambda f: pd.read_csv(out / f); K = []; B = Bang(goc); d = B.d
    def them(ten, a, b, n1=0, n2=0): K.append(dict(ten=ten, doc_lap=float(a), r16=float(b), n_doc_lap=int(n1), n_r16=int(n2)))
    def lay(tep, **k):
        r = tep
        for c, v in k.items(): r = r[r[c] == v]
        assert len(r) == 1, (k, len(r)); return r.iloc[0]
    def bon(ten, H, y, r, n, **k): a, p, lo, hi = H.khoi(y, **k); them(ten, a[0], r.he_so, n, r.n); them(f"{ten}: p khối", p, r.p_khoi); them(f"{ten}: đầu dưới khoảng 90%", lo, r.ci90_lo); them(f"{ten}: đầu trên khoảng 90%", hi, r.ci90_hi)
    p1, p2, h2, p3, p3b, p4, p6, p7, h8, n8, x8, p9, g9, dc = map(doc, ("p1_cac_cot.csv", "p2_nen_khac.csv", "p2_phan_do_chong.csv", "p3_dai.csv", "p3_tung_ban.csv", "p4_bang_nam.csv", "p6_log_ty_so.csv", "p7_vung_nam_farmshare.csv", "p8_hai_nua.csv", "p8_nen_do_lai.csv", "p8_bo_tung_nam_tom_tat.csv", "p9_bao_nham_sai_so_thuong.csv", "p9_gioi_han_ton_that.csv", "dc_doi_chung.csv")); kc = lambda v, k: np.clip(v, *k)
    a, c = B.mau(d, "DSHR"), B.mau(d, "DSHR", True); ca, cs = cat(a.DSHR), cat(c.DSHR); HA = HoiQuy(B, a, False); HC = HoiQuy(B, c, True); th = HC.thang; ya, yc = kc(a.DSHR, ca), kc(c.DSHR, cs)
    them("1. nhiệt thô", HA.he_so(ya, tho=True), lay(p1, cot="tho").he_so, len(a), lay(p1, cot="tho").n); bon("1. A", HA, ya, lay(p1, cot="A"), len(a)); them("1. B", HoiQuy(B, c, False).he_so(yc), lay(p1, cot="B").he_so, len(c), lay(p1, cot="B").n); bon("1. C, mô hình chính", HC, yc, lay(p1, cot="C"), len(c))
    them("1. A, xu hướng bang", HoiQuy(B, a, False, xh=True).he_so(ya), lay(p1, cot="A_xh").he_so); them("1. C, xu hướng bang", HoiQuy(B, c, True, xh=True).he_so(yc), lay(p1, cot="C_xh").he_so)
    rng = np.random.default_rng([20261115, 16, 30, 0]); R = int(p1.so_luot_nam.iloc[0]); b0 = HC.he_so(yc); dem = lambda q: (1 + sum(abs(v) >= abs(b0) * (1 - 1e-10) for v in q)) / (1 + len(q)); them("1. C: p tráo từng năm", dem([HC.he_so(yc, {1995 + i: 1995 + int(j) for i, j in enumerate(rng.permutation(30))}) for _ in range(R)]), lay(p1, cot="C").p_nam); q = []
    for l in (2, 3): rng = np.random.default_rng([20261115, 16, 30, 0, l]); them(f"1. C: p khối {l} năm", dem([HC.he_so(yc, {1995 + b * l + i: 1995 + int(v) * l + i for b, v in enumerate(rng.permutation(30 // l)) for i in range(l)}) for _ in range(R)]), lay(p1, cot="C")[f"p_khoi_{l}_nam"])
    them("1. C: p khối 6 năm", HC.khoi(yc, dai=6, khoang=False)[1], lay(p1, cot="C").p_khoi_6_nam)
    for t0 in range(1981, 1996):
        x = list(range(t0, t0 + 30)); q += [HC.he_so(yc, dict(zip(NAM, v))) for v in (x, x[::-1]) if v != list(NAM)]
    them("1. C: p đoạn 30 năm liền", (1 + sum(abs(v) >= abs(b0) for v in q)) / (1 + len(q)), lay(p1, cot="C").p_doan, len(q), lay(p1, cot="C").so_doan)
    l = B.mau(d, "DLR", True); HL = HoiQuy(B, l, True, th); s6 = lambda y: lay(p6, cot="C", ban="chính", y=y); bon("6. log tỷ số, C", HL, l.DLR, s6("DLR"), len(l))
    for y in ("DLA", "DLO"): them(f"6. {y}, C", HL.he_so(l[y]), s6(y).he_so)
    them("6. tỷ trọng cùng dòng, C", HL.he_so(kc(l.DSHR, cs)), s6("DSHR").he_so, len(l), s6("DSHR").n); H7 = HoiQuy(B, c, True, th, vung_fs=True); r7 = lay(p7, cot="C", ten_y="tỷ trọng"); bon("7. vùng × năm × FarmShare, C", H7, yc, r7, len(c)); them("7. biến thiên còn lại, C", H7.chay(yc)[1] / HC.chay(yc)[1], r7.con_lai_cua_he_so)
    them("7. log tỷ số, C", HoiQuy(B, l, True, th, vung_fs=True).he_so(l.DLR), lay(p7, cot="C", ten_y="log tỷ số").he_so); them("4. bang × năm, C", HoiQuy(B, c, True, th, fe="bang").he_so(yc), lay(p4, cot="C").he_so, len(c), lay(p4, cot="C").n)
    r = lay(h8, cot="C", y="DSHR"); u = hai_nua(B, c, True, c.DSHR.to_numpy()); them("8. nửa đầu, C", u[0], r.he_so_nua_dau); them("8. nửa sau, C", u[1], r.he_so_nua_sau, u[4], r.so_NH); them("8. chênh hai nửa, C", u[2][0], r.chenh); them("8. chênh hai nửa: p, C", u[3], r.p_chenh)
    for D, khoang_, nen in ((B.sau, "2010–2024", "nền 2006–2008"), (B.tu01, "2001–2024", "nền 1997–1999")):
        x = B.mau(D, "DSHR", True); z = c[c.hang.isin(x.hang)]; x = x[x.hang.isin(z.hang)]; q = cat(z.DSHR); r = lay(n8, cot="C", y="DSHR", khoang_nam=khoang_, bien_nen=nen); them(f"8. {khoang_}, {nen}, C", HoiQuy(B, x, True).he_so(kc(x.DSHR, q)), r.he_so, len(x), r.n); r = lay(n8, cot="C", y="DSHR", khoang_nam=khoang_, bien_nen="nền chính"); them(f"8. {khoang_}, nền chính, C", HoiQuy(B, z, True).he_so(kc(z.DSHR, q)), r.he_so, len(z), r.n)
    for ban, k, tb in (("trừ trung bình 1995–2024", {}, NAM), ("thêm ba biến của năm t − 1", dict(t1=True), HS), ("mưa chia cho độ lệch chuẩn", dict(mua=mua_sd(B, c)), HS)): them(f"Đối chứng: {ban}, C", HoiQuy(B, c, True, th, **k).he_so(yc, tb=tb), lay(dc, cot="C", y="DSHR", ban=ban).he_so)
    x = c[c.f42.notna()]; q = kep(x.DSHR.to_numpy()); H = HoiQuy(B, x, True); r = lay(p2, cot="C", y="DSHR", bien_nen="trung bình t − 4 đến t − 2"); them("2. nền t − 4 đến t − 2, C", HoiQuy(B, x, True, H.thang, f="f42", them=x[["f42"]].to_numpy()).he_so(q), r.he_so, len(x), r.n)
    x = a[a.f42.notna()]; r = lay(p2, cot="A", y="DSHR", bien_nen="trung bình t − 4 đến t − 2"); them("2. nền t − 4 đến t − 2, A", HoiQuy(B, x, False, f="f42", them=x[["f42"]].to_numpy()).he_so(kep(x.DSHR.to_numpy())), r.he_so, len(x), r.n)
    v = [HoiQuy(B, c[c.year != t], True, th).he_so(kc(c[c.year != t].DSHR, cs)) for t in NAM]; r = lay(x8, cot="C"); them("8. bỏ từng năm: nhỏ nhất, C", min(v), r.nho_nhat, 1995 + int(np.argmin(v)), r.khi_bo_nam_1); them("8. bỏ từng năm: lớn nhất, C", max(v), r.lon_nhat, 1995 + int(np.argmax(v)), r.khi_bo_nam_2)
    ph = pd.read_parquet(Path(goc) / "co_phu.parquet").set_index(["cert", "year"]); nd = doc("dc_ngo_dau_khac.csv")
    for ten, k, chac in (("chia đều phần gộp", "C0_gop", "C0_gop_chac"), ("đầu thấp", "C0_thap", "C0_hai_dau_chac"), ("đầu cao", "C0_cao", "C0_hai_dau_chac")):
        lk = lambda s, cot: np.array([ph[cot].get((i, t), np.nan) for i, t in zip(s.cert, s.year)]); r = lay(nd, y="DSHR", ban=f"ngô–đậu tương, {ten}", mau="cùng dòng"); x = c.assign(C=lk(c, k)); them(f"Đối chứng: ngô–đậu tương, {ten}, cùng dòng", HoiQuy(B, x, True).he_so(yc), r.he_so, len(x), r.n)
        r = lay(nd, y="DSHR", ban=f"ngô–đậu tương, {ten}", mau="mẫu riêng"); x = a.assign(C=np.where(lk(a, chac) >= .5, lk(a, k), np.nan)); x = x[x.C.notna()]; them(f"Đối chứng: ngô–đậu tương, {ten}, mẫu riêng", HoiQuy(B, x, True).he_so(kc(x.DSHR, cat(x.DSHR))), r.he_so, len(x), r.n)
    x = B.mau(d.assign(v5=[v if ph.tp_sxnn_l1.get((i, t), 0) > .05 else np.nan for i, t, v in zip(d.cert, d.year, d.NPL_nn)]), "v5", True); r = lay(p9, thiet_ke="chính", y="NPL_nn5", sai_so_chuan="cụm bang"); them("9. nợ xấu vay nông nghiệp, vay sản xuất trên 5%: hệ số", HoiQuy(B, x, True).he_so(kc(x.v5, cat(x.v5))), r.he_so, len(x), r.n)
    e = c[c.f92.notna()]; ce = cat(e.DSHR); te = HoiQuy(B, e, True).thang; o = {(n, f): HoiQuy(B, z, True, te if f == "f" else te, f=f).he_so(kc(z.DSHR, ce)) for n, z in (("mọi năm", e), ("bỏ năm 1995", e[e.year != 1995])) for f in ("f", "f92")}
    for (n, f), v in o.items(): r = lay(p2, cot="C", nhom="1992–1994", nam_dung=n, bien_nen="nền chính" if f == "f" else "nền 1992–1994", y="DSHR"); them(f"2. {n}, {r.bien_nen}, C", v, r.he_so)
    them("2. phần do nền chồng, C", o["mọi năm", "f92"] - o["mọi năm", "f"] - o["bỏ năm 1995", "f92"] + o["bỏ năm 1995", "f"], lay(h2, cot="C").phan_do_chong)
    g = B.mau(d, "DLA", True); b1 = HoiQuy(B, g, True, th, mot=True).he_so(kc(g.DLA, cat(g.DLA))); them("3. mức giảm chung, C", b1, lay(p3, cot="C").dap_ung_chung_log, len(g), lay(p3, cot="C").n_dap_ung); s0 = np.clip(c.A_l1 / c.TL_l1, 0, 1).to_numpy(); h = B.nhiet(c); tang = {t: np.median([q / p for p, q in zip(x.O_l1, x.O) if p > 0 and q > 0]) - 1 for t, x in c.groupby("year")}
    for tv, nn in (("không đổi", 0.0), ("tăng theo năm", c.year.map(tang).to_numpy())): u = s0 * np.exp(b1 * h / 100); y = 100 * (u / (u + (1 - s0) * (1 + nn)) - s0); them(f"3. hệ số do phép chia, vay khác {tv}, C", HC.he_so(kc(y, cat(y))), lay(p3b, cot="C", muc_giam_chung="ước lượng", vay_khac=tv, cat_duoi="có").he_so_H_FarmShare)
    KIEU = {"cụm ngân hàng": "cert", "cụm hạt": "hq_fips", "cụm bang": "hq_state", "hai chiều ngân hàng & năm": "hai"}
    for td, y, s, H in (("phổ biến", "NPL_tong", *(lambda s: (s, HoiQuy(B, s, False, don=True)))(B.mau(d, "NPL_tong"))), ("chính", "NPL_nn", *(lambda s: (s, HoiQuy(B, s, True)))(B.mau(d, "NPL_nn", True)))):
        v = kc(s[y], cat(s[y])); b, _, z, u = H.chay(v); r9 = lambda k: lay(p9, thiet_ke=td, y=y, sai_so_chuan=k); them(f"9. {td}, {y}: hệ số", b, r9("cụm bang").he_so, len(s), r9("cụm bang").n)
        for k, cot in KIEU.items(): them(f"9. {td}, {y}: SE {k}", cum(z, u, s, cot), r9(k).SE)
        if td == "phổ biến":
            dem = dict.fromkeys(KIEU, 0); K6 = [list(range(t, t + 5)) for t in range(1995, 2025, 5)]                                   # u là kết quả đã trừ phần do nhiệt thật
            for p in list(permutations(K6))[1:]:
                b, _, z, w = H.chay(u, dict(zip(NAM, sum(p, []))))
                for k, cot in KIEU.items(): G = min(s.cert.nunique(), s.year.nunique()) if cot == "hai" else s[cot].nunique(); dem[k] += abs(b) / cum(z, w, s, cot) > ptt.ppf(.975, G - 1)
            for k, v in dem.items(): them(f"9. {td}, {y}: báo nhầm, {k}", v / 719, r9(k).bao_nham_khoi)
    T = {k: v for k, v in zip(zip(d.cert, d.year), d.NCO)}
    e = d.assign(**{f"n{k}": [sum(T.get((i, t + j), np.nan) for j in range(k + 1)) for i, t in zip(d.cert, d.year)] for k in range(6)}); e = B.mau(e[(e.year <= 2019) & e[[f"n{k}" for k in range(6)]].notna().all(axis=1)], "n0", True); H = HoiQuy(B, e, True)
    for k in (0, 5): r = lay(g9, cot="C", nhom="cộng dồn, 1995–2019", so_nam_cong_don=k + 1); bon(f"9. tổn thất cộng dồn {k + 1} năm, C", H, kc(e[f"n{k}"], cat(e[f"n{k}"])), r, len(e), nam=range(1995, 2020))
    m = e[(e.FS > .15) & (e.FS <= .35)].n0; them("9. tổn thất trung bình một năm", kc(m, cat(m)).mean(), r.TB_ton_that_mot_nam_bp); x = a[a.C.isna()]; dm = doc("p1_dong_mat.csv").set_index("ly_do").so_dong; them("1. dòng mất: không hạt nào có số", (x.C0_chac.fillna(0) <= 0).sum(), dm[dm.index.str.startswith("không hạt")].sum()); them("1. dòng mất: dưới 50%", (x.C0_chac.fillna(0) > 0).sum(), dm[dm.index.str.startswith("tiền gửi")].sum())
    j = doc("p6_dem_0_duong.csv"); j = j[(j.cot == "C") & (j.nhom_FarmShare == "mọi nhóm") & (j.khoan == "vay nông nghiệp")].set_index("loai").so_dong
    for k in ("0-0", "0-duong", "duong-0", "duong-duong"): p, q = k.split("-"); them(f"6. đếm {k}, C", ((c.A_l1 > 0) == (p == "duong")).mul((c.A > 0) == (q == "duong")).sum(), j.get(k, 0))
    K = pd.DataFrame(K); K["lech"] = (K.doc_lap - K.r16).abs(); K["dat"] = (K.lech < 1e-8 * np.maximum(1, K.r16.abs())) & (K.n_doc_lap == K.n_r16); return K


if __name__ == "__main__":
    k = so(sys.argv[1], sys.argv[2]); print(k.to_string(index=False)); sys.exit(0 if k.dat.all() else 1)
