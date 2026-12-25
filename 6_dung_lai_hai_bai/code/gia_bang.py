"""gia_bang.py — sinh THẲNG các bảng trung gian giả đúng GIAO_DIEN.md, có đáp án cài sẵn. Không đọc dữ liệu thật.

Dùng từ dòng lệnh (chỉ chạy khi R15_GIA=1 và R15_TAM trỏ ra ngoài thư mục mặc định của dữ liệu thật):
  python3 -B gia_bang.py tao  [--hat_giong 1] [--n_nh 3000] [--C 600] [--cach_VW ...] [--cach_JIO ...]   sinh mọi bảng vào R15_TAM rồi lập đích giả
  python3 -B gia_bang.py dich [--cach_VW ...] [--cach_JIO ...]                                           chỉ lập đích giả từ các bảng đang có trong R15_TAM
                                                                                                        (dùng khi bảng do các bước 1–3 dựng từ tệp thô giả)
"Đích giả" (dich_gia.json) đóng vai số in trong bài: được tính bằng một đoạn code VIẾT RIÊNG ở cuối tệp này (pandas và hồi quy đủ biến giả thưa), không dùng loi.py.
Vì vậy nó còn là phép kiểm độc lập cho bước 4 và 5. --cach_* cho phép giấu một cách hiểu khác cách đầu danh sách, để xem bước 4 và 5 có tìm ra bằng số mô tả hay không.

Thế giới giả:
- Bản đồ: 48 bang xếp theo ô (8 cột × 6 hàng), mỗi bang nhiều hạt liền nhau, nên "vùng" có nghĩa. Bang 09 đóng vai Connecticut (cột ghep = 1 trong nhiet_prism).
- Nhiệt: mỗi hạt có mức thường theo vĩ độ, mùa nóng và mùa lạnh lệch riêng, lệch theo vùng rộng (hàng nghìn km), có quán tính giữa các năm và xu hướng ấm lên.
  Số ngày nóng, GDD, EDD tính từ cùng một phân phối nhiệt nên khớp nhau; bản +1°C là dời đúng phân phối đó lên 1°C.
  PRISM và NOAA là hai nguồn: số ngày nóng PRISM lệch NOAA một chút, lệch cố định theo hạt và lệch theo năm (lech_prism).
- Ngân hàng: có ngân hàng vào, ra, đổi trụ sở, mở thêm hạt; thương mại và tiết kiệm; có hoặc không có vay nông nghiệp; có ngân hàng bắt đầu cho vay nông nghiệp giữa chừng.
- Nợ xấu toàn ngân hàng: phần riêng của ngân hàng theo đúng phương trình của VW (có nợ xấu năm trước); cú sốc cả nước và cú sốc vùng cộng thẳng vào mức, có quán tính rho.
- Nợ xấu nông nghiệp: mức riêng + tác động cài sẵn + cú sốc cả nước + cú sốc vùng (cùng quán tính rho) + cú sốc riêng (lệch phải, có quán tính).
  Cộng thẳng nên đáp án là tuyến tính; vì thế một số dòng có nợ xấu âm, điều không có ở dữ liệu thật."""
import argparse, json, os, sys
from pathlib import Path
import numpy as np, pandas as pd, scipy.sparse as sp
from scipy.special import ndtr
sys.path.insert(0, str(Path(__file__).resolve().parent))
from duong_dan import duong_dan

N0, N1 = 1987, 2021; NAM = np.arange(N0, N1 + 1); T = len(NAM)                 # khung năm của ngân hàng giả
BANG48 = [f"{b:02d}" for b in range(1, 57) if b not in (2, 3, 7, 11, 14, 15, 43, 52)]        # mã FIPS của 48 bang liền nhau
TEN_BANG = dict(zip(BANG48, "AL AZ AR CA CO CT DE FL GA ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY".split()))
MAC = dict(
    C=600, n_nh=3000, hat_giong=1, nhiet=(1951, 2025), tiet_kiem=0.17, co_nn=0.72, vao_muon=0.22, ra=0.033,
    xu_huong=0.25, quan_tinh=0.25, rieng_xu_huong=0.5,                         # °C mỗi thập kỷ; quán tính năm sang năm của nhiệt; xu hướng khác nhau giữa các vùng
    vw=0.0014,                                                                 # điểm % nợ xấu toàn ngân hàng cho mỗi ngày Tmax > 30°C ở hạt trụ sở, năm t−1
    gd1=(0.037, -0.018, 0.039, 0.034), gd2=(-0.020, 0.002, -0.007, 0.012),     # bp cho mỗi đơn vị GDD(t−1), EDD(t−1), GDD(t−2), EDD(t−2) theo mạng chi nhánh; đến 2004 | từ 2005
    npl_tre=0.42, npl_rieng=1.15, npl_lech=1.0, npl_vung=0.15, npl_nam=0.25,   # nợ xấu toàn ngân hàng, điểm %
    nn_quan_tinh=0.45, nn_rieng=135.0, nn_lech=1.1, nn_vung=12.0, nn_nam=12.0, nn_muc=70.0, nn_nhip=25.0,        # nợ xấu nông nghiệp, bp
    rho=0.7, rho_vi_mo=None, chung_cu_soc=0.5,                                 # quán tính cú sốc vùng và cả nước; của thất nghiệp (None = như rho); phần cú sốc vùng chung cho hai loại nợ
    cn_tu_dau=0.35,                                                            # phần hạt có chi nhánh ngay từ đầu; phần còn lại mở dần, nên mạng của ngân hàng đổi theo năm
    lech_prism=(0.3, 0.1),                                                     # PRISM lệch NOAA: °C cố định theo hạt, °C theo hạt–năm
    no_xu_huong=0.0, no_xu_huong_vung=0.0,                                     # xu hướng của nợ xấu (điểm % mỗi thập kỷ): chung cả nước | theo đúng vùng ấm nhanh
    thieu_quy=0.012, khong_bao=0.004, nn_muon=0.12, nn_du_bon=0.05, khong_bao_hiem=0.006)        # nn_muon: bắt đầu vay nông nghiệp giữa chừng; nn_du_bon: có quý dư nợ nông nghiệp bằng 0


def ar(rng, k, t, rho):
    """k chuỗi AR(1) dài t, phương sai dừng bằng 1."""
    e = rng.standard_normal((k, t)); z = np.empty((k, t)); z[:, 0] = e[:, 0]
    for i in range(1, t): z[:, i] = rho * z[:, i - 1] + np.sqrt(1 - rho ** 2) * e[:, i]
    return z


def lech_phai(rng, co, nang):
    """Cú sốc lệch phải, trung bình 0, độ lệch chuẩn 1 (loga chuẩn đã chuẩn hoá). nang = 0 thì là chuẩn."""
    z = rng.standard_normal(co); return z if nang <= 0 else (np.exp(nang * z) - np.exp(nang ** 2 / 2)) / np.sqrt((np.exp(nang ** 2) - 1) * np.exp(nang ** 2))


# ------------------------------------------------------------------ khí hậu
class KhiHau:
    """Mức thường của từng hạt và bảng tra: lệch bao nhiêu độ thì ra bao nhiêu GDD, EDD, ngày nóng."""
    LUOI = np.arange(-7, 9.01, 0.25)

    def __init__(self, C, seed):
        r = np.random.default_rng([seed, 11]); self.C = C; self.x = r.uniform(0, 4200, C); self.y = r.uniform(0, 2500, C); f = self.y / 2500
        cot = np.argsort(np.argsort(self.x)) * 8 // C; o = np.empty(C, int)                                        # 8 cột từ tây sang đông, mỗi cột 6 hàng từ nam lên bắc
        for k in range(8): i = np.flatnonzero(cot == k); o[i] = 6 * k + np.argsort(np.argsort(self.y[i])) * 6 // len(i)
        self.bang = o; self.fips = np.array([f"{BANG48[b]}{2 * n + 1:03d}" for b, n in zip(o, pd.Series(o).groupby(o).cumcount())])
        self.lech_p = r.normal(0, 1.0, C)
        self.tb = 20.5 - 14.5 * f + r.normal(0, 1.0, C); self.bd = 9 + 6.5 * f + r.normal(0, .5, C); self.ngay = 5.8 + r.normal(0, .7, C); self.s = 3.2 + 1.3 * f
        self.mua_tb = 430 + 1080 * self.x / 4200 + r.normal(0, 60, C); self.song_h = self._song(r, 12); self.song_l = self._song(r, 12); self.song_no = self._song(r, 12); self.song_no2 = self._song(r, 12); self.song_xh = self._song(r, 6)
        self.dan = np.exp(r.normal(0, .9, C)) * (.5 + self.x / 4200); self.gdp_nn = np.exp(r.normal(10, .9, C)); self._bang()

    def _song(self, r, k):
        """k hình sóng rộng trên bản đồ (bước sóng 1.500–6.000 km), tổng bình phương trung bình bằng 1 ở mọi nơi."""
        g, l, p = r.uniform(0, 2 * np.pi, k), r.uniform(1500, 6000, k), r.uniform(0, 2 * np.pi, k)
        return np.sqrt(2 / k) * np.cos(2 * np.pi * (self.x[:, None] * np.cos(g) + self.y[:, None] * np.sin(g)) / l + p)

    def _bang(self):
        ngay = np.arange(2.5, 365, 5); w = 5.0; gio = np.cos(np.pi * (np.arange(8) + .5) / 8); a = self.LUOI
        nong, lanh311 = (ngay > 120) & (ngay <= 273), ((ngay > 59) & (ngay <= 120)) | ((ngay > 273) & (ngay <= 334)); lanh = ~nong; pdf = lambda z: np.exp(-z * z / 2) / np.sqrt(2 * np.pi)
        self.B = {k: np.zeros((self.C, len(a), 5)) for k in ("nong", "lanh", "lanh311")}                          # 5 đại lượng: phần 10–30°C, phần trên 30°C, giờ trong 10–30, giờ trên 30, ngày Tmax > 30
        for d in range(len(ngay)):
            mu = self.tb + self.bd * np.cos(2 * np.pi * (ngay[d] - 200) / 365); O = np.zeros((self.C, len(a), 5)); vuot = lambda m, k: (lambda z: self.s[:, None] * pdf(z) + (m - k) * ndtr(z))((m - k) / self.s[:, None])
            for h in gio:
                m = mu[:, None] + self.ngay[:, None] * h + a; v10, v30 = vuot(m, 10), vuot(m, 30); p10, p30 = ndtr((m - 10) / self.s[:, None]), ndtr((m - 30) / self.s[:, None])
                O[:, :, 0] += (v10 - v30) / 8; O[:, :, 1] += v30 / 8; O[:, :, 2] += (p10 - p30) / 8; O[:, :, 3] += p30 / 8
            O[:, :, 4] = ndtr((mu[:, None] + self.ngay[:, None] + a - 30) / self.s[:, None])
            if nong[d]: self.B["nong"] += w * O
            else: self.B["lanh"] += w * O
            if lanh311[d]: self.B["lanh311"] += w * O

    def tra(self, k, a):
        """Tra bảng, nội suy thẳng. a: hạt × năm. Ra: hạt × năm × 5."""
        u = np.clip((a - self.LUOI[0]) / 0.25, 0, len(self.LUOI) - 1.001); i = u.astype(int); f = (u - i)[:, :, None]; c = np.arange(self.C)[:, None]; return self.B[k][c, i] * (1 - f) + self.B[k][c, i + 1] * f

    def thoi_tiet(self, rng, cf, nam):
        """Rút một lịch sử thời tiết. Trả dict tên cột → mảng hạt × năm (đúng tên cột của nhiet_nam)."""
        n = len(nam); q = cf["quan_tinh"]; ca, cb = ar(rng, 1, n, q), ar(rng, 1, n, q); zh, zl = ar(rng, 12, n, q), ar(rng, 12, n, q)
        nen = (np.asarray(nam) - 1990) / 10 * cf["xu_huong"]; xh = nen * (1 + cf["rieng_xu_huong"] * self.song_xh.sum(1) / np.sqrt(6))[:, None]
        A = np.sqrt(.3) * ca + np.sqrt(.7) * self.song_h @ zh; L = .4 * A + np.sqrt(1 - .16) * (np.sqrt(.3) * cb + np.sqrt(.7) * self.song_l @ zl)
        ah = xh + .85 * A + .2 * rng.standard_normal((self.C, n)); al = xh + 1.1 * L + .2 * rng.standard_normal((self.C, n)); o = {}
        for d, hau in ((0.0, ""), (1.0, "_p1")):
            h, l, l3 = self.tra("nong", ah + d), self.tra("lanh", al + d), self.tra("lanh311", al + d)
            for m, v in (("m12", h + l), ("m311", h + l3)):
                o[f"gdd_lt_{m}{hau}"], o[f"edd_lt_{m}{hau}"] = v[:, :, 0], v[:, :, 1]; o[f"gdd_{m}{hau}"] = v[:, :, 0] + .5 * v[:, :, 2]; o[f"edd_{m}{hau}"] = v[:, :, 1] + .5 * v[:, :, 3]
                o[f"gdd_b_{m}{hau}"] = v[:, :, 0] - 20 * v[:, :, 3] + .5 * v[:, :, 2]
            o["ngay30_m311" if d == 0 else "ngay29_m311"] = (h + l3)[:, :, 4]                                     # chỉ trong tháng 3–11 (thước đo M của SUA_DOI.md, V5)
            o["ngay30" if d == 0 else "ngay29"] = (h + l)[:, :, 4]                                               # cộng 1°C rồi đếm > 30 cũng là đếm > 29 lúc chưa cộng
        lp = cf["lech_prism"][0] * self.lech_p[:, None] + cf["lech_prism"][1] * rng.standard_normal((self.C, n))
        for d, ten in ((0.0, "_p30"), (1.0, "_p29")): o[ten] = (self.tra("nong", ah + lp + d) + self.tra("lanh", al + lp + d))[:, :, 4]
        r = np.exp(.15 * (-.45 * A + .89 * self.song_l @ ar(rng, 12, n, .1)) + .05 * rng.standard_normal((self.C, n))); o["mua_m12"] = self.mua_tb[:, None] * r; o["mua_m311"] = .79 * o["mua_m12"]; o["_lech_nong"] = ah
        return o


# ------------------------------------------------------------------ khung ngân hàng (cố định qua các lần rút)
class Nen:
    """Ngân hàng nào có mặt năm nào, trụ sở ở đâu, mạng chi nhánh ở những hạt nào. Rút một lần, dùng cho nhiều bộ dữ liệu."""
    def __init__(self, **k):
        self.cf = cf = {**MAC, **k}; r = np.random.default_rng([cf["hat_giong"], 12]); self.kh = kh = KhiHau(cf["C"], cf["hat_giong"]); N = cf["n_nh"]; self.N = N
        self.cert = np.sort(r.choice(np.arange(100, 100 + 12 * N), N, replace=False)); self.tk = r.random(N) < cf["tiet_kiem"]; self.nn = ~self.tk & (r.random(N) < cf["co_nn"])
        vao = np.where(r.random(N) < cf["vao_muon"], r.integers(N0, 2012, N), N0 - 5); song = r.geometric(cf["ra"], N) + 2
        self.vao = vao; self.ra = np.where(vao < N0, N0 + song, vao + song); self.song = (NAM[None] >= vao[:, None]) & (NAM[None] < self.ra[:, None])
        self.co = 11.6 + r.gamma(2.2, .75, N)                                                   # cỡ: loga tài sản, nghìn USD
        c0 = r.choice(kh.C, N, p=kh.dan / kh.dan.sum()); kc = (kh.x[:, None] - kh.x) ** 2 + (kh.y[:, None] - kh.y) ** 2; np.fill_diagonal(kc, -1)
        gan = np.argpartition(kc, 9, axis=1)[:, :9]; gan = np.take_along_axis(gan, np.argsort(np.take_along_axis(kc, gan, 1), 1), 1)      # chín hạt gần nhất, kể cả chính nó
        so = np.where(r.random(N) < .42, 1, 1 + r.geometric(.55, N) + (self.co > 14) * r.integers(0, 4, N)).clip(1, 9)
        b = np.repeat(np.arange(N), so); j = np.concatenate([np.arange(s) for s in so]); bat = np.where((j == 0) | (r.random(len(b)) < cf["cn_tu_dau"]), N0, r.integers(N0, 2016, len(b)))
        cn = np.where(j == 0, 1 + r.poisson(1.6, len(b)), 1 + r.poisson(.5, len(b)))
        doi = r.random(N) < .02; self.doi = np.where(doi & (so > 1), r.integers(1995, 2018, N), 9999)                                      # vài ngân hàng chuyển trụ sở sang hạt bên cạnh
        self.hq = np.where(NAM[None] >= self.doi[:, None], gan[c0, 1][:, None], c0[:, None])
        k = np.concatenate([np.repeat(i, T) for i in np.array_split(np.arange(len(b)), 50)]); y = np.tile(NAM, len(b)); giu = self.song[b[k], y - N0] & (y >= bat[k]); k, y = k[giu], y[giu]
        B, C_, n = b[k], gan[c0[b[k]], j[k]], cn[k].astype(float); o = B * T + (y - N0); tong = lambda v: np.bincount(o, v, N * T)[o]
        p = n / tong(n); g = kh.gdp_nn[C_] / tong(kh.gdp_nn[C_]); w = p * g; self.W = (B, y, C_, w / tong(w))
        self.nn_tu = np.where(r.random(N) < cf["nn_muon"], r.integers(1992, 2013, N), 0)                                                    # năm bắt đầu có vay nông nghiệp
        self.co_nn = self.nn[:, None] & (NAM[None] >= self.nn_tu[:, None]) & self.song; self.nc = r.random(N) < cf["khong_bao_hiem"]
        d = pd.DataFrame(dict(cert=self.cert[B], nam=y, fips=kh.fips[C_], fips_bea=kh.fips[C_], so_cn=n.astype(int), so_cn_moi_loai=n.astype(int) + (self.co[B] > 13), p=p, g=g, wa=w / tong(w), wb=w, wc=(p + g) / 2, loc_loai=1,
                              so_hat=tong(np.ones(len(n))).astype(int), thieu_gdp=0, trong_bang=np.where(y < 1990, 1, self.co_nn[B, y - N0]).astype(int)))
        ct = d.fips.str[:2] == "09"; kd = [d.cert, d.nam]; tg = np.where(ct, 20000.0 * d.so_cn, 0.0); la = d.assign(x=ct).groupby(["cert", "nam"]).x.transform("any")
        them = ~la & (pd.util.hash_array(d.cert.to_numpy()) % 997 == 0)                          # vài ngân hàng chỉ có chi nhánh loại KHÔNG được đếm ở Connecticut: có tiền gửi nhưng không có trọng số
        d["co_ct"] = la.astype(int); d["tien_gui_ct"] = pd.Series(tg, index=d.index).groupby(kd).transform("sum") + np.where(them, 5000.0, 0.0)
        self.trong_so = d[d.nam <= 2019].reset_index(drop=True)
        m = self.trong_so.drop_duplicates(["cert", "nam"]).groupby("cert").so_hat.agg(so_hat_tb="mean", so_nam="size").reset_index(); m.insert(1, "mot_hat", (m.so_hat_tb == 1).astype(int)); self.mot_hat = m
        self.muc_npl, self.muc_nn = r.gamma(1.2, .35, N), cf["nn_muc"] * r.gamma(.8, 1.25, N); self.roa0, self.von0 = r.normal(.85, .45, N), 11.5 + r.gamma(1.6, 3.2, N)
        self.vay0 = np.clip(r.normal(.70, .17, N), .15, 1.1); self.cb = (r.random(N) < .955) & (self.co < 16.2); self.u0 = r.normal(0, 1.7, kh.C); self.ty_nn = r.beta(1.0, 6, N); self.cblr = r.random(N) < .38

    def mang(self, M, nam0):
        """Giá trị theo mạng chi nhánh, trọng số wa của CHÍNH năm đó: ngân hàng × năm trong khung NAM. M: hạt × năm, cột đầu là năm nam0."""
        B, y, c, w = self.W; return np.bincount(B * T + (y - N0), w * M[c, y - nam0], self.N * T).reshape(self.N, T)

    def tru_so(self, M, nam0, lui=0):
        """Giá trị ở hạt trụ sở của năm t, lấy từ bản đồ năm t − lui."""
        return M[self.hq, NAM[None] - lui - nam0]


def tre(X, k):
    """Lùi k năm theo cột; cột đầu lặp lại giá trị đầu."""
    return X if k == 0 else np.column_stack([np.repeat(X[:, :1], k, 1), X[:, :-k]])


def rut(nen, seed, chi="ca", nn_them=None, npl_them=None, **k):
    """Rút một bộ bảng giả trên khung `nen`. chi: "ca" | "vw" | "jio" (bỏ bớt bảng không cần cho nhanh).
    nn_them, npl_them: hàm nhận dict các mảng nhiệt ngân hàng × năm (đã lùi một năm) và trả phần cộng thêm vào nợ xấu nông nghiệp (bp), toàn ngân hàng (điểm %).
    Trả các bảng của GIAO_DIEN.md, thêm _nhiet (mảng nhiệt ngân hàng × năm, năm t−1) để các phép thử cài tác động."""
    cf = {**nen.cf, **k}; kh = nen.kh; r = np.random.default_rng([seed, 13]); N = nen.N; s = nen.song; o = {}
    nam_n = np.arange(cf["nhiet"][0], cf["nhiet"][1] + 1); a0 = int(nam_n[0]); w = kh.thoi_tiet(r, cf, nam_n)
    rho = cf["rho"]; rvm = rho if cf["rho_vi_mo"] is None else cf["rho_vi_mo"]; q = np.sqrt(cf["chung_cu_soc"]); q1 = np.sqrt(1 - cf["chung_cu_soc"])
    f_c, f_v, f_a = ar(r, 12, T, rho), ar(r, 12, T, rho), ar(r, 12, T, rho); vung = lambda f: kh.song_no @ (q * f_c) + kh.song_no2 @ (q1 * f)                      # cú sốc vùng, phương sai 1 ở mọi hạt
    s_v, s_a = nen.tru_so(vung(f_v), N0), nen.tru_so(vung(f_a), N0); n_v, n_a = ar(r, 1, T, rho), ar(r, 1, T, rho)
    tk = (NAM - 2005) / 10; xh = cf["no_xu_huong"] * tk[None] + cf["no_xu_huong_vung"] * tk[None] * (kh.song_xh.sum(1) / np.sqrt(6))[nen.hq]
    G, E, H = (nen.mang(w[c], a0) for c in ("gdd_m12", "edd_m12", "ngay30")); L1 = lambda c: nen.tru_so(w[c], a0, 1)
    nhiet = dict(ngay_ts=L1("ngay30"), gdd_ts=L1("gdd_m12"), edd_ts=L1("edd_m12"), ngay_mg=tre(H, 1), gdd_mg=tre(G, 1), edd_mg=tre(E, 1), ngay_prism=L1("_p30"))
    if chi in ("ca", "vw"):
        U = np.clip(5.9 + nen.u0[:, None] + 1.6 * ar(r, 1, T, rvm) + .9 * kh.song_no2 @ ar(r, 12, T, rvm), 1.5, 28); GD = 1.8 + 2.0 * ar(r, 1, T, .3) + 6.9 * r.standard_normal((kh.C, T))
        roa = nen.roa0[:, None] - .8 * lech_phai(r, (N, T), .8); von = nen.von0[:, None] * np.exp(.12 * r.standard_normal((N, T)))
        dp = np.clip(1.4 + .5 * r.standard_normal((N, 1)) + .5 * lech_phai(r, (N, T), .6), .05, None); tang = np.clip(6.5 + 13 * lech_phai(r, (N, T), .7), -45, 160)
        dn = np.exp(nen.co - .4)[:, None] * np.cumprod(1 + tang / 100, 1) / 4; ts = dn / np.clip(nen.vay0[:, None] * np.exp(.1 * r.standard_normal((N, T))), .1, 1.4)
        c_ = nen.hq, np.arange(T); e = cf["npl_rieng"] * lech_phai(r, (N, T), cf["npl_lech"]); them = npl_them(nhiet) if npl_them else 0.0
        x = nen.muc_npl[:, None] + cf["vw"] * nhiet["ngay_prism"] - .5 * roa - .006 * von + .18 * tre(dp, 1) + .115 * U[c_] - .0033 * GD[c_] + e + them            # đúng vế phải của pt 4.1
        y = np.empty((N, T)); y[:, 0] = x[:, 0] / (1 - cf["npl_tre"])
        for i in range(1, T): y[:, i] = cf["npl_tre"] * y[:, i - 1] + x[:, i]
        y = y + cf["npl_vung"] * s_v + cf["npl_nam"] * n_v + xh                                 # cú sốc vùng và cả nước cộng vào MỨC nợ xấu, nên quán tính của chúng đúng bằng rho
        i, j = np.nonzero(s & (NAM >= 2000)); m = len(i); dn1 = tre(dn, 1)[i, j]; nx = y[i, j] / 100 * dn1; tb = lambda v, sd: v * (1 + sd * r.standard_normal(m))
        ore, tre30 = .0035 * dn1 * r.gamma(.5, 2, m), .009 * dn1 * r.gamma(1.2, 1 / 1.2, m); tai = ts[i, j]; bq = (tai + tre(ts, 1)[i, j]) / 2; rwa = tai * .7; von1 = von[i, j] / 100 * rwa
        bo = nen.cblr[i] & (NAM[j] >= 2020); quy = np.where(r.random(m) < cf["thieu_quy"], r.integers(1, 4, m), 4); f = kh.fips[nen.hq[i, j]]; lop = np.where(nen.nc[i], "NC", np.where(nen.tk[i], "SB", "NM"))
        d = pd.DataFrame(dict(cert=nen.cert[i], nam=NAM[j], fips=f, fips_bea=f, cb=nen.cb[i].astype(int), bkclass=lop, stalp=pd.Series(f).str[:2].map(TEN_BANG).to_numpy(), ts=tai, ts_bq=bq, du_no=dn[i, j], du_phong=dp[i, j] / 100 * dn1, lai=roa[i, j] / 100 * bq,
                              von1=von1, rwa=np.where(bo, np.nan, rwa), roa_fdic=roa[i, j], von1_rwa_fdic=np.where(bo, np.nan, von[i, j]), von1_rwa_id=np.where(bo, 0.0, von[i, j]), cblr=np.where(NAM[j] >= 2020, bo * 1.0, np.nan), so_quy=quy, mau_vw=(~nen.nc[i]).astype(int)))
        for t, v in (("a", nx), ("b", nx + ore), ("c", nx + ore + tre30), ("d", nx + tre30), ("f", nx + 1.05 * ore)): d[f"nx_{t}_q4"] = v; d[f"nx_{t}_tb4"] = np.where(quy == 4, tb(v, .12) * .97, np.nan)
        o["vw_nam"] = d; cc, tt = np.meshgrid(np.arange(kh.C), np.arange(2001, 2022), indexing="ij"); cc, tt = cc.ravel(), tt.ravel()
        o["vi_mo"] = pd.DataFrame(dict(fips=kh.fips[cc], fips_bea=kh.fips[cc], nam=tt, gdp_tt=GD[cc, tt - N0], that_nghiep=U[cc, tt - N0]))
        o["cpi_nam"] = pd.DataFrame(dict(nam=np.arange(1985, 2024), lp_loi=2.0 + .48 * r.standard_normal(39), lp_chung=2.2 + 1.15 * r.standard_normal(39)))
    if chi in ("ca", "jio"):
        g1, g2, h1, h2 = tre(G, 1), tre(G, 2), tre(E, 1), tre(E, 2); som = (NAM <= 2004)[None]; h = lambda b: b[0] * g1 + b[1] * h1 + b[2] * g2 + b[3] * h2; tac = np.where(som, h(cf["gd1"]), h(cf["gd2"]))
        e = lech_phai(r, (N, T), cf["nn_lech"]); u = np.empty((N, T)); u[:, 0] = e[:, 0]; p = cf["nn_quan_tinh"]
        for i in range(1, T): u[:, i] = p * u[:, i - 1] + np.sqrt(1 - p * p) * e[:, i]
        nhip = cf["nn_nhip"] * np.cos((NAM - 1990) / 30 * 2 * np.pi)[None]; can = tac - (tac.mean() if cf["gd1"] == cf["gd2"] else np.where(som, tac[:, NAM <= 2004].mean(), tac[:, NAM > 2004].mean()))          # hai giai đoạn khác tác động thì trừ trung bình từng giai đoạn, để mức nợ xấu không nhảy ở năm 2005
        ag = nen.muc_nn[:, None] + can + nhip + cf["nn_vung"] * s_a + cf["nn_nam"] * n_a + 100 * xh + cf["nn_rieng"] * u + (nn_them(nhiet) if nn_them else 0.0)
        i, j = np.nonzero(s & ~nen.tk[:, None] & ~nen.nc[:, None] & (NAM >= 1990) & (NAM <= 2019)); m = len(i); co = nen.co_nn[i, j]; quy = np.where(r.random(m) < cf["thieu_quy"], r.integers(1, 4, m), 4)
        qnn = np.where(co, np.where(r.random(m) < cf["nn_du_bon"], np.minimum(r.integers(1, 4, m), quy), quy), 0); bao = np.where(r.random(m) < cf["khong_bao"], 0, 1); du = co & (quy == 4) & (bao == 1)
        no = np.where(co, np.exp(nen.co[i] - .9) * nen.ty_nn[i] * np.exp(.02 * (NAM[j] - 1990) + .2 * r.standard_normal(m)), 0.0); f = kh.fips[nen.hq[i, j]]
        o["jio_nam"] = pd.DataFrame(dict(cert=nen.cert[i], nam=NAM[j], fips=f, stalp=pd.Series(f).str[:2].map(TEN_BANG).to_numpy(), bkclass="NM", nx_tb4=np.where(du, ag[i, j] / 1e4 * no, np.nan), du_no_nn_tb4=np.where(quy == 4, no, np.nan), ty_le_bp=np.where(du, ag[i, j], np.nan), so_quy=quy, so_quy_nn=qnn,
                                         tung_co_nn=nen.nn[i].astype(int), co_bao=bao, nguon_qh=np.where((NAM[j] <= 2000) & (nen.co[i] < 12.6), "SM", "thuong"), vay_nn_ngoai=np.where(r.random(m) < .001, r.uniform(0, .5, m), 0.0), ts=np.exp(nen.co[i]), du_no=np.exp(nen.co[i] - .4)))
    cot = [c for c in w if not c.startswith("_")]; cc, tt = np.repeat(np.arange(kh.C), len(nam_n)), np.tile(nam_n, kh.C); D = pd.DataFrame({"fips": kh.fips[cc], "nam": tt, **{c: w[c].ravel() for c in cot}, "ghep": 0})
    o["nhiet_nam"] = D[D.nam <= 2023].reset_index(drop=True); P = D[["fips", "nam"]].assign(ngay30=w["_p30"].ravel(), ngay29=w["_p29"].ravel(), ghep=(D.fips.str[:2] == "09").astype(int)); o["nhiet_prism"] = P[P.nam >= 1981].reset_index(drop=True)
    o["trong_so"], o["mot_hat"], o["_nhiet"] = nen.trong_so, nen.mot_hat, nhiet; return o


# ------------------------------------------------------------------ đích giả: viết riêng, không dùng loi.py
def _hoi_quy_thua(d, y, X, fe, cum):
    """Hồi quy đủ biến giả, ma trận thưa, giải trực tiếp. Sai số cụm; hai cụm thì cộng hai chiều trừ phần chung. G/(G−1) theo số cụm nhỏ nhất."""
    from scipy.sparse.linalg import splu
    n = len(d); K = [sp.csr_matrix(np.asarray(d[X], float) / np.asarray(d[X], float).std(0))]; k = len(X)
    for i, f in enumerate(fe):
        c, u = pd.factorize(d[f]); M = sp.csr_matrix((np.ones(n), (np.arange(n), c)), shape=(n, len(u))); K.append(M if i == 0 else M[:, 1:])
    A = sp.hstack(K).tocsc(); H = splu((A.T @ A).tocsc()); b = H.solve(A.T @ d[y].to_numpy(float)); u = d[y].to_numpy(float) - A @ b; I = np.zeros((A.shape[1], k)); I[:k, :k] = np.eye(k); Z = H.solve(I); S = np.asarray(A @ Z) * u[:, None]; gom = lambda c: pd.DataFrame(S).groupby(np.asarray(c)).sum().to_numpy(); L = [gom(d[c]) for c in cum]; V = sum(q.T @ q for q in L)
    if len(cum) == 2: V = V - S.T @ S
    g = min(len(q) for q in L); kk = k + (A.shape[1] - k - d[fe[0]].nunique()) + 1; V = V * g / (g - 1) * (n - 1) / (n - kk); sd = np.asarray(d[X], float).std(0); return b[:k] / sd, np.sqrt(np.diag(V)) / sd, V / sd / sd[:, None]


CACH_VW0 = dict(nx="a", quy="q4", tru_so="t", cpi="lp_loi", cat="sau", von="thieu", ct="ghep"); CACH_JIO0 = dict(mua="m12", gdd="", tron="wa", tre="nam_tre", nguong=0.2, nn="tb")
VW_X = ["nong", "roa", "von", "npl_tre", "cho_vay", "tang_no", "du_phong", "gdp", "that_nghiep"]


def lap_dich_vw(b, cach=None):
    c = {**CACH_VW0, **(cach or {})}; v = b["vw_nam"]; hp = b["nhiet_prism"]; hp = hp[hp.ghep == 0] if c["ct"] == "bo" else hp; k = ["cert", "nam"]; nx = f"nx_{c['nx']}_{c['quy']}"; q = v.set_index(k); lui = lambda cot, s: q[cot].reindex(pd.MultiIndex.from_arrays([v.cert, v.nam - s])).to_numpy()
    d = pd.DataFrame(dict(cert=v.cert, nam=v.nam, cb=v.cb, fips=v.fips if c["tru_so"] == "t" else lui("fips", 1), npl=100 * v[nx] / lui("du_no", 1), npl_tre=100 * lui(nx, 1) / lui("du_no", 2), roa=100 * v.lai / v.ts_bq, von={"thieu": 100 * v.von1 / v.rwa, "fdic": v.von1_rwa_fdic, "id": v.get("von1_rwa_id")}[c["von"]],
                          cho_vay=100 * lui("du_no", 1) / lui("ts", 2), tang_no=100 * (v.du_no / lui("du_no", 1) - 1), du_phong=100 * lui("du_phong", 1) / lui("du_no", 2)))
    m = b["vi_mo"].set_index(["fips", "nam"]); i = pd.MultiIndex.from_arrays([d.fips, d.nam]); d["gdp"], d["that_nghiep"] = m.gdp_tt.reindex(i).to_numpy(), m.that_nghiep.reindex(i).to_numpy()
    d["nong"] = hp.set_index(["fips", "nam"]).ngay30.reindex(pd.MultiIndex.from_arrays([d.fips, d.nam - 1])).to_numpy(); d["lam_phat"] = b["cpi_nam"].set_index("nam")[c["cpi"]].reindex(d.nam).to_numpy(); d = d[d.nam.between(2002, 2021) & (v.mau_vw == 1)].replace([np.inf, -np.inf], np.nan)
    nh = ["npl", "npl_tre", "roa", "von", "cho_vay", "tang_no", "du_phong"]; cat = lambda e: e.assign(**{x: e[x].clip(*e[x].quantile([.01, .99])) for x in nh}); n1 = int((d.cb == 1).sum()); d = cat(d[d.cb == 1].dropna()) if c["cat"] == "sau" else cat(d)[d.cb == 1].dropna()   # "truoc": cắt đuôi trên mọi dòng ban đầu
    b1, s1, _ = _hoi_quy_thua(d, "npl", VW_X + ["lam_phat"], ["cert"], ["cert"]); b2, s2, _ = _hoi_quy_thua(d, "npl", VW_X, ["cert", "nam"], ["cert"]); tk = lambda x: (float(d[x].mean()), float(d[x].std())); r = lambda z, s: {a: (float(p), float(t)) for a, p, t in zip(VW_X + ["lam_phat"], z, s)}
    lop = lambda z: (float(z[0] - .5 * z[1]), float(z[0] + .5 * z[1])); r1, r2 = r(b1, s1), r(b2, s2)
    return dict(n=len(d), so_nh=int(d.cert.nunique()), npl=tk("npl") + (float(d.npl.median()),), nong=tk("nong"), khac={x: tk(x) for x in VW_X[1:3] + VW_X[4:] + ["lam_phat"]}, cot1=r1, cot2=r2, khoang_B=dict(cot1=lop(r1["nong"]), cot2=lop(r2["nong"])), le_npl_tre=.02, le_roa=.03, n_thuong_mai_cong_dong=n1)


def lap_dich_jio(b, cach=None):
    from patsy import dmatrix
    c = {**CACH_JIO0, **(cach or {})}; j = b["jio_nam"]; j = j[(j.so_quy == 4) & (j.co_bao == 1) & (j.vay_nn_ngoai < c["nguong"]) & (j.du_no_nn_tb4 > 0) & j.ty_le_bp.notna() & (j.so_quy_nn >= (4 if c["nn"] == "bon" else 0))].copy(); j["y"] = j.ty_le_bp.clip(*j.ty_le_bp.quantile([.005, .995])); g, e = f"gdd_{c['gdd']}{c['mua']}", f"edd_{'lt_' if c['gdd'] == 'lt_' else ''}{c['mua']}"
    h = b["nhiet_nam"][["fips", "nam", g, e, g + "_p1", e + "_p1", "mua_" + c["mua"]]].copy(); h.columns = ["fips", "nam", "gdd", "edd", "gdd_p1", "edd_p1", "mua"]; h["mua2"] = h.mua ** 2; bien = ["gdd", "edd", "mua", "mua2", "gdd_p1", "edd_p1"]
    for l in (0, 1, 2):
        w = b["trong_so"]; w = (w[w.trong_bang == 1] if c["tre"] == "nam_truoc" else w)[["cert", "nam", "fips", c["tron"]]].rename(columns={c["tron"]: "w"})
        w = w.assign(nam_t=w.nam + dict(nam_tre=l, nam_t=0, nam_truoc=l + 1)[c["tre"]]); w["nam_h"] = w.nam_t - l; w = w.merge(h.rename(columns={"nam": "nam_h"}), on=["fips", "nam_h"], how="left")
        for x in bien: w[x] = w[x] * w.w
        a = w.groupby(["cert", "nam_t"])[bien].agg(lambda z: z.sum(skipna=False)); a.columns = [f"{x}{l}" for x in bien]; j = j.merge(a.reset_index().rename(columns={"nam_t": "nam"}), on=["cert", "nam"], how="left")
    j = j.merge(b["mot_hat"][["cert", "mot_hat"]], on="cert", how="left"); ten = lambda L: [f"{x}{l}" for l in L for x in ("edd", "gdd", "mua", "mua2")]
    def chay(d, L):
        d = d.dropna(subset=ten(L)); d = d[d.groupby("cert").cert.transform("size") > 1].copy(); k = np.quantile(d.nam, [.25, .5, .75]); S = np.asarray(dmatrix("cr(x, knots=k, lower_bound=a, upper_bound=b) - 1", dict(x=d.nam.to_numpy(float), k=k, a=float(d.nam.min()), b=float(d.nam.max())))); s = [f"s{i}" for i in range(S.shape[1] - 1)]; d[s] = S[:, 1:]
        bb, _, V = _hoi_quy_thua(d, "y", ten(L) + s, ["cert"], ["cert", "nam"]); t = np.zeros(len(bb))
        for i, x in enumerate(ten(L)):
            if x[:3] in ("gdd", "edd"): t[i] = (d[x[:3] + "_p1" + x[3:]] - d[x]).mean()
        return (float(t @ bb), float(np.sqrt(t @ V @ t)), len(d), float(d.y.std())), d
    H = {}; j = j[j.gdd0.notna()]; H["nam_t"], d0 = chay(j, (0,)); H["tre1"], _ = chay(j, (1,)); H["tre2"], _ = chay(j[j.gdd1.notna()], (2,)); H["tre01"], _ = chay(j[j.gdd1.notna()], (0, 1)); H["tre12"], d12 = chay(j, (1, 2)); H["tre012"], _ = chay(j[j.gdd1.notna() & j.gdd2.notna()], (0, 1, 2)); H["mot_hat"], _ = chay(j[j.mot_hat == 1], (1, 2)); H["gd1"], _ = chay(d12[d12.nam <= 2004], (1, 2)); H["gd2"], _ = chay(d12[d12.nam >= 2005], (1, 2))
    tk = lambda x: (float(d0[x].mean()), float(d0[x].std())); lop = lambda z: (z[0] - .5 * z[1], z[0] + .5 * z[1])
    return dict(n=len(d0), y=tk("y"), y_max=float(d0.y.max()), y_p75=float(d0.y.quantile(.75)), du_no=tk("du_no_nn_tb4"), du_no_trung_vi=float(d0.du_no_nn_tb4.median()), gdd=tk("gdd0"), gdd_max=float(d0.gdd0.max()), edd=tk("edd0"), edd_max=float(d0.edd0.max()), mua=tk("mua0"), hoi_quy=H, he_so={}, khoang_B={k: lop(H[k]) for k in ("tre1", "tre12", "mot_hat", "gd1", "gd2")})


# ------------------------------------------------------------------ ghi ra tam/
def kiem_cho_ghi():
    dd = duong_dan(); goc = Path.home() / "Downloads/r15_dung_lai_sat"
    if not dd["GIA"]: sys.exit("DỪNG: gia_bang.py chỉ chạy khi R15_GIA=1.")
    if not os.environ.get("R15_TAM") or dd["TAM"].resolve() == (goc / "tam").resolve(): sys.exit("DỪNG: đặt R15_TAM sang một thư mục riêng cho dữ liệu giả, không dùng thư mục mặc định của dữ liệu thật.")
    dd["TAM"].mkdir(parents=True, exist_ok=True); return dd["TAM"]


BANG = ["vw_nam", "vi_mo", "cpi_nam", "jio_nam", "nhiet_nam", "nhiet_prism", "trong_so", "mot_hat"]


def ghi(b, tam):
    for t in BANG:
        if t in b: b[t].to_parquet(tam / f"{t}.parquet", index=False)


def ghi_dich(b, tam, cach_vw=None, cach_jio=None, bai=("VW", "JIO")):
    d = dict(gia=True, ghi_chu="Đích giả do gia_bang.py tính bằng code riêng; đóng vai số in trong bài.", cach_giau=dict(VW={**CACH_VW0, **(cach_vw or {})}, JIO={**CACH_JIO0, **(cach_jio or {})}))
    if "VW" in bai: d["VW"] = lap_dich_vw(b, cach_vw)
    if "JIO" in bai: d["JIO"] = lap_dich_jio(b, cach_jio)
    (tam / "dich_gia.json").write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8"); return d


if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("viec", choices=["tao", "dich"]); a.add_argument("--hat_giong", type=int, default=1); a.add_argument("--n_nh", type=int, default=3000); a.add_argument("--C", type=int, default=600)
    a.add_argument("--cach_VW", type=json.loads, default={}, help='ví dụ \'{"nx": "b"}\''); a.add_argument("--cach_JIO", type=json.loads, default={}, help='ví dụ \'{"gdd": "lt_"}\''); a.add_argument("--them", type=json.loads, default={}, help="đổi tham số trong MAC"); a.add_argument("--bai", default="VW,JIO"); x = a.parse_args(); tam = kiem_cho_ghi()
    if x.viec == "tao": b = rut(Nen(C=x.C, n_nh=x.n_nh, hat_giong=x.hat_giong, **x.them), x.hat_giong); ghi(b, tam)
    else: b = {t: pd.read_parquet(tam / f"{t}.parquet") for t in BANG if (tam / f"{t}.parquet").exists()}
    d = ghi_dich(b, tam, x.cach_VW, x.cach_JIO, x.bai.split(","))
    for k in ("VW", "JIO"):
        if k in d: print(k, "n giả =", d[k]["n"], "| nóng/GDD (trung bình, độ lệch chuẩn) =", d[k].get("nong") or d[k].get("gdd"), "| nợ xấu =", d[k].get("npl") or d[k].get("y"))
    print("DỮ LIỆU GIẢ: đã ghi", tam)
