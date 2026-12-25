"""so_gia.py — đo cấu trúc của nhiệt thật và sinh số giả: bản đồ nhiệt giả, sai số giả. Không đọc cột kết quả nào, không đọc nhiệt năm 2025.
Nhiệt giả của một hạt = mức thường + độ lệch chuẩn của hạt × (phần chung cả nước + phần chung của vùng + phần riêng của hạt). Phần riêng giống nhau giữa hai hạt theo exp(−km / L).
Cỡ và quán tính của từng phần đo từ nhiệt thật 1981–2024. Quán tính: x_t = r·x_{t−1} + √(1 − r²)·e_t.
Sai số giả của ngân hàng i, năm t (đơn vị: độ lệch chuẩn của sai số riêng) = 0,87 × phần riêng có quán tính r + 0,5 × nhiễu từng năm + cú sốc vùng × năm + cú sốc vùng × năm × FS10. Hai cú sốc cũng có quán tính r.
Cỡ cú sốc và r không đo được nếu không nhìn kết quả ngân hàng, nên quét một dải giá trị (tham_so.py)."""
from chung import *

NAM_DO = 44                                                      # số năm nhiệt được dùng: 1981–2024


def ar(rng, r, *hinh):
    """Chuỗi có quán tính r theo trục cuối, độ lệch chuẩn 1."""
    return loc_ar(rng.standard_normal(hinh), r)


def loc_ar(e, r):
    x = np.array(e, float)
    for t in range(1, x.shape[-1]): x[..., t] = r * x[..., t - 1] + np.sqrt(1 - r * r) * x[..., t]
    return x


def _tre1(Z, nam):
    """Tương quan giữa hai năm liền nhau, đã bù phần lệch do trừ trung bình của một chuỗi ngắn (cùng công thức với r18). Z: đơn vị × năm; nam: các năm được dùng (có thể lặp lại, khi lấy mẫu lại theo khối)."""
    T = Z.shape[1]; g = [np.mean([Z[:, t] @ Z[:, t - k] for t in nam if t >= k]) / len(Z) for k in range(6)]; v = [1 - k / T for k in range(1, 6)]
    b = (g[0] + 2 * sum(p * q for p, q in zip(v, g[1:]))) / (T - 1 - 2 * sum(v)); return (g[1] + b) / (g[0] + b)


def _phan(X, vung):
    """Tách độ lệch của hạt thành ba phần: trung bình cả nước, trung bình vùng trừ cả nước, phần còn lại của hạt."""
    ma, ten = pd.factorize(vung, sort=True); D = np.zeros((len(ten), len(X))); D[ma, np.arange(len(X))] = 1; D /= D.sum(1, keepdims=True); V = D @ X; N = X.mean(0); return N[None], V - N, X - V[ma], ma, D


def km_giua(vi, kinh):
    a, b = np.radians(np.asarray(vi, float)), np.radians(np.asarray(kinh, float)); h = np.sin((a[:, None] - a) / 2) ** 2 + np.cos(a)[:, None] * np.cos(a) * np.sin((b[:, None] - b) / 2) ** 2; return 2 * 6371 * np.arcsin(np.sqrt(np.clip(h, 0, 1)))


def do_nhiet(M, so_lan=300):
    """Quán tính (điểm giữa, khoảng 95% bằng lấy mẫu lại theo khối năm), cỡ và khoảng cách giống nhau của ba phần nhiệt, chỉ từ 1981–2024."""
    co = ~np.isnan(M.G[:, :NAM_DO]).any(1); G = M.G[co][:, :NAM_DO]; X = G - G.mean(1, keepdims=True); vung = M.hat.division.to_numpy()[co]; rng = np.random.default_rng([HAT, 101]); L = round(NAM_DO ** (1 / 3)); K = -(-NAM_DO // L); R = {}
    for ten, Z in zip(("ca_nuoc", "vung", "hat"), _phan(X, vung)[:3]):
        d = _tre1(Z, range(NAM_DO)); m = [_tre1(Z, [t + j for t in rng.integers(0, NAM_DO - L + 1, K) for j in range(L)][:NAM_DO]) for _ in range(so_lan)]; h = 2.2281 * np.sqrt(K / (K - 1)) * np.std(m, ddof=1); R[ten] = dict(diem=float(d), lo=float(d - h), hi=float(d + h))
    sd = X.std(1, ddof=1); sd = np.where(sd > 0, sd, np.nan); Z = np.nan_to_num(X / sd[:, None]); N, V, H, _, _ = _phan(Z, vung); R["co"] = dict(ca_nuoc=float(N.std()), vung=float(V.std()), hat=float(H.std())); R["L_km"] = _do_L(H, vung, M.hat.vi_do.to_numpy()[co], M.hat.kinh_do.to_numpy()[co]); R["so_hat"], R["nam_dau"], R["nam_cuoi"] = len(G), 1981, 1980 + NAM_DO; return R


def _do_L(H, vung, vi, kinh):
    """Chọn L sao cho nhiệt giả, sau khi cũng trừ trung bình vùng, giống nhiệt thật nhất về tương quan theo khoảng cách (0–1.000 km). Tính bằng công thức, không mô phỏng."""
    rng = np.random.default_rng([HAT, 102]); j = np.sort(rng.choice(len(H), min(800, len(H)), replace=False)); H, vung = H[j], np.asarray(vung)[j]; D = km_giua(vi[j], kinh[j]); H = _phan(H, vung)[2]; C = np.corrcoef(H + 1e-12 * rng.standard_normal(H.shape)); moc = [0, 50, 100, 150, 200, 300, 400, 600, 1000]; tam = np.triu_indices(len(j), 1); o = np.digitize(D[tam], moc); tb = lambda c: np.array([c[tam][o == q].mean() if (o == q).any() else np.nan for q in range(1, len(moc))])
    that = tb(C); _, _, _, ma, P = _phan(H, vung); loi = {}
    for L in (50, 75, 100, 150, 200, 250, 300, 400, 500, 700, 1000): S = np.exp(-D / L); S = S - (P @ S)[ma]; S = S - (S @ P.T)[:, ma]; q = np.sqrt(np.clip(np.diag(S), 1e-9, None)); loi[L] = float(np.nansum((tb(S / q[:, None] / q) - that) ** 2))
    return int(min(loi, key=loi.get))


class NhietGia:
    """Sinh bản đồ nhiệt giả (mọi hạt × 45 năm; cột 2025 để trống) với quán tính ở mức 'diem' (đo được) hoặc 'hi' (đầu trên của khoảng)."""
    def __init__(self, M, do, hat=None):
        self.n = len(M.cty); self.hat = np.arange(self.n) if hat is None else np.asarray(hat); G = M.G[self.hat][:, :NAM_DO]; self.tb = np.nan_to_num(np.nanmean(G, 1)); self.sd = np.nan_to_num(np.nanstd(G, 1, ddof=1)); self.do = do; self.vung = pd.factorize(M.hat.division.to_numpy()[self.hat], sort=True)[0]
        h = M.hat.iloc[self.hat]; self.goc = np.linalg.cholesky(np.exp(-km_giua(h.vi_do, h.kinh_do) / do["L_km"]) + 1e-8 * np.eye(len(h)))

    def __call__(self, rng, muc="diem"):
        r = {k: float(np.clip(self.do[k][muc], 0, .95)) for k in ("ca_nuoc", "vung", "hat")}; c = self.do["co"]; tong = sum(v * v for v in c.values()) ** .5
        z = c["ca_nuoc"] * ar(rng, r["ca_nuoc"], NAM_DO) + c["vung"] * ar(rng, r["vung"], self.vung.max() + 1, NAM_DO)[self.vung] + c["hat"] * (self.goc @ ar(rng, r["hat"], len(self.hat), NAM_DO))
        G = np.full((self.n, 45), np.nan); G[self.hat, :NAM_DO] = self.tb[:, None] + self.sd[:, None] * z / tong; return G


class SaiSo:
    """Sinh sai số giả cho một tập dòng. Mọi mức quán tính và cỡ cú sốc dùng chung số ngẫu nhiên gốc, để chênh giữa các ô không lẫn may rủi."""
    def __init__(self, s): self.g = pd.factorize(s.idrssd)[0]; self.v, ten = pd.factorize(s.division, sort=True); self.t = s.year.to_numpy() - NAM[0]; self.fs = s.FS10.to_numpy(float); self.nv, self.ng, self.n = len(ten), self.g.max() + 1, len(s)

    def __call__(self, rng, o, so_nam=30):
        """o: danh sách (quán tính, cỡ cú sốc × FS10). Trả về n × số ô. Cú sốc chung của vùng × năm lấy bằng 1/3 sai số riêng; hiệu ứng vùng × năm khử hết phần này."""
        b, e, S, C = rng.standard_normal((self.ng, so_nam)), rng.standard_normal(self.n), rng.standard_normal((self.nv, so_nam)), rng.standard_normal((self.nv, so_nam)); r = {}; Y = np.empty((self.n, len(o)))
        for j, (q, soc) in enumerate(o):
            if q not in r: r[q] = tham_so.RIENG[0] * loc_ar(b, q)[self.g, self.t] + tham_so.RIENG[1] * e + loc_ar(C, q)[self.v, self.t] / 3, loc_ar(S, q)[self.v, self.t] * self.fs
            Y[:, j] = r[q][0] + soc * r[q][1]
        return Y
