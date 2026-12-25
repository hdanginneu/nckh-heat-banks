"""gia_tep.py — sinh TỆP THÔ giả: đúng tên tệp, tên và thứ tự cột, dấu nháy, kiểu số, ký hiệu thiếu như tệp thật, có tác động của nóng cài sẵn. Không đọc dữ liệu thật.

  python3 -B gia_tep.py THƯ_MỤC [--hat_giong 1] [--hat 600] [--nh 3000] [--nam_nhiet 1988-2021] [--vw 0.0014] [--jio 0.017,-0.014,0.018,0.001] [--jio_sau ...] [--nhieu 1] [--nam_trong_so tre] [--phan 10000]
  source THƯ_MỤC/moi_truong.sh && bash chay.sh   (phải có &&: nếu source hỏng mà vẫn chạy tiếp thì các bước sẽ dùng đường dẫn mặc định, tức là dữ liệu thật)

Trong THƯ_MỤC:
  tho/      đúng cây thư mục của dữ liệu thật: fdic/tai_chinh, fdic/tu_dien_…yaml, sod (zip SAS 1987–1993 và api/ 1994–2019), bea (CAGDP1.zip, CAGDP2.zip), bls (BLS_NĂM.xlsx, cpi_*.json), nclimgrid
  nhom/     heat_county_year.parquet, tmax/county_daily_tmax_1981_2025.npy, tmax/weight_counties.csv
  dap_an/   đáp án, tính bằng code viết riêng trong tệp này (không gọi 1_, 2_, 3_, chung.py), và cai_san.json ghi mọi thứ đã cài
Khoảng 1 phút và 0,6 GB với cỡ mặc định. Mã hạt, tên vùng gộp của BEA, tên trường FDIC là thông tin công khai; mọi con số đều bịa.

Tác động cài sẵn
  --vw       điểm % nợ xấu toàn ngân hàng / dư nợ t−1 cho mỗi ngày Tmax > 30°C (PRISM) ở hạt trụ sở, năm t−1
  --jio      bp nợ xấu nông nghiệp cho mỗi đơn vị GDD(t−1), EDD(t−1), GDD(t−2), EDD(t−2), cả năm, NOAA, trọng số p×g chia tổng; --jio_sau dùng cho 2005 trở đi (không ghi thì như --jio). Dãy bắt đầu bằng số âm phải viết liền dấu bằng: --jio_sau=-0.02,0.002,-0.007,0.012
  --nam_trong_so   tre: trọng số của chính năm thời tiết t−ℓ; truoc: của năm t−ℓ−1
  --nhieu 0  bỏ hết nhiễu: nợ xấu là hàm tuyến tính chính xác của nhiệt, biến kiểm soát, hiệu ứng ngân hàng và năm; chỉ còn sai số làm tròn tới nghìn USD

Cài thêm cho giống tệp thật hoặc để bẫy code: ngân hàng thiếu một quý; ngân hàng vào, ra giữa năm; đổi trụ sở sang hạt khác; đổi từ tiết kiệm sang thương mại giữa năm; ngân hàng ở Puerto Rico, Guam, Alaska, Hawaii, Connecticut; lớp NC;
bộ cột quá hạn nông nghiệp thường hay "SM", vài dòng trống cả hai, một ngân hàng đổi bộ cột giữa năm; vay nông nghiệp nước ngoài 15% và 30%; chuẩn vốn đơn giản 2020–2021; cờ CB trống ở lớp NC và OI; lớp OI trống quỹ dự phòng, lãi, vốn; một ngân hàng Delaware trống số hạt 2001–2011; dòng chép hai lần; mã hạt cũ và gõ sai trong tệp chi nhánh;
năm 1996 ghi mã 13 thay cho 12; ngân hàng chỉ có chi nhánh loại khác; ô "(D)" một phần hoặc suốt 2001–2019, "(NA)", "N.A."; vùng gộp Virginia, Maui + Kalawao; thất nghiệp Connecticut theo 9 vùng mới; Lexington VA không có trong tệp NOAA; ô thiếu -999.99 và ngày Tmax < Tmin."""
import argparse, calendar, io, json, os, struct, sys, time, zipfile
from pathlib import Path
import numpy as np, pandas as pd
from scipy.signal import lfilter

N0, N1 = 1987, 2021; NAM = np.arange(N0, N1 + 1); T = len(NAM); QUY = ("0331", "0630", "0930", "1231"); DAU = "LA_DU_LIEU_GIA.txt"
# tên (như bảng mã của NOAA: Indiana và Illinois bị ghi ngược), chữ, mã NOAA, mã FIPS, vùng BEA, vĩ độ, kinh độ
BANG = [d.split(",") for d in """Alabama,AL,01,01,5,32.8,-86.8
Arizona,AZ,02,04,6,34.3,-111.7
Arkansas,AR,03,05,5,34.8,-92.4
California,CA,04,06,8,37.2,-119.3
Colorado,CO,05,08,7,39.0,-105.5
Connecticut,CT,06,09,1,41.6,-72.7
Delaware,DE,07,10,2,39.0,-75.5
Florida,FL,08,12,5,28.6,-82.4
Georgia,GA,09,13,5,32.6,-83.4
Idaho,ID,10,16,7,44.4,-114.6
Indiana,IL,11,17,3,40.0,-89.2
Illinois,IN,12,18,3,39.9,-86.3
Iowa,IA,13,19,4,42.1,-93.5
Kansas,KS,14,20,4,38.5,-98.4
Kentucky,KY,15,21,5,37.5,-85.3
Louisiana,LA,16,22,5,31.1,-92.0
Maine,ME,17,23,1,45.4,-69.2
Maryland,MD,18,24,2,39.0,-76.8
Massachusetts,MA,19,25,1,42.3,-71.8
Michigan,MI,20,26,3,44.3,-85.4
Minnesota,MN,21,27,4,46.3,-94.3
Mississippi,MS,22,28,5,32.7,-89.7
Missouri,MO,23,29,4,38.4,-92.5
Montana,MT,24,30,7,47.0,-109.6
Nebraska,NE,25,31,4,41.5,-99.8
Nevada,NV,26,32,8,39.3,-116.6
NewHampshire,NH,27,33,1,43.7,-71.6
NewJersey,NJ,28,34,2,40.2,-74.7
NewMexico,NM,29,35,6,34.4,-106.1
NewYork,NY,30,36,2,42.9,-75.5
NorthCarolina,NC,31,37,5,35.6,-79.4
NorthDakota,ND,32,38,4,47.4,-100.5
Ohio,OH,33,39,3,40.3,-82.8
Oklahoma,OK,34,40,6,35.6,-97.5
Oregon,OR,35,41,8,43.9,-120.6
Pennsylvania,PA,36,42,2,40.9,-77.8
RhodeIsland,RI,37,44,1,41.7,-71.6
SouthCarolina,SC,38,45,5,33.9,-80.9
SouthDakota,SD,39,46,4,44.4,-100.2
Tennessee,TN,40,47,5,35.9,-86.4
Texas,TX,41,48,6,31.5,-99.3
Utah,UT,42,49,7,39.3,-111.7
Vermont,VT,43,50,1,44.1,-72.7
Virginia,VA,44,51,5,37.5,-78.9
Washington,WA,45,53,8,47.4,-120.4
WestVirginia,WV,46,54,5,38.6,-80.6
Wisconsin,WI,47,55,3,44.6,-89.7
Wyoming,WY,48,56,7,43.0,-107.6""".splitlines()]
# vùng gộp của BEA: tên đúng như trong tệp, và các hạt thật nằm trong đó, ghi tay để đối chiếu với bảng ghép mà chung.py đọc từ tên
GOP = {"51901": ("Albemarle + Charlottesville, VA*", "51003 51540"), "51903": ("Alleghany + Covington, VA*", "51005 51580"), "51907": ("Augusta, Staunton + Waynesboro, VA*", "51015 51790 51820"), "51911": ("Campbell + Lynchburg, VA*", "51031 51680"),
       "51913": ("Carroll + Galax, VA*", "51035 51640"), "51918": ("Dinwiddie, Colonial Heights + Petersburg, VA*", "51053 51570 51730"), "51919": ("Fairfax, Fairfax City + Falls Church, VA*", "51059 51600 51610"), "51921": ("Frederick + Winchester, VA*", "51069 51840"),
       "51923": ("Greensville + Emporia, VA*", "51081 51595"), "51929": ("Henry + Martinsville, VA*", "51089 51690"), "51931": ("James City + Williamsburg, VA*", "51095 51830"), "51933": ("Montgomery + Radford, VA*", "51121 51750"),
       "51939": ("Pittsylvania + Danville, VA*", "51143 51590"), "51941": ("Prince George + Hopewell, VA*", "51149 51670"), "51942": ("Prince William, Manassas + Manassas Park, VA*", "51153 51683 51685"), "51944": ("Roanoke + Salem, VA*", "51161 51775"),
       "51945": ("Rockbridge, Buena Vista + Lexington, VA*", "51163 51530 51678"), "51947": ("Rockingham + Harrisonburg, VA*", "51165 51660"), "51949": ("Southampton + Franklin, VA*", "51175 51620"), "51951": ("Spotsylvania + Fredericksburg, VA*", "51177 51630"),
       "51953": ("Washington + Bristol, VA*", "51191 51520"), "51955": ("Wise + Norton, VA*", "51195 51720"), "51958": ("York + Poquoson, VA*", "51199 51735"), "15901": ("Maui + Kalawao, HI*", "15009 15005")}
GOP_NGUOC = {f: v for v, (_, ds) in GOP.items() for f in ds.split()}
RIENG = {"VA": {"51001": "Accomack", "51019": "Bedford", "51083": "Halifax"}, "CT": {"09001": "Fairfield", "09003": "Hartford", "09005": "Litchfield", "09007": "Middlesex", "09009": "New Haven", "09011": "New London", "09013": "Tolland", "09015": "Windham"},
         "FL": {"12086": "Miami-Dade"}, "SD": {"46102": "Oglala Lakota"}, "NC": {"37067": "Forsyth"}, "PA": {"42091": "Montgomery"}}
NGOAI = {"15001": ("HI", "Hawaii"), "15003": ("HI", "Honolulu"), "15007": ("HI", "Kauai"), "15009": ("HI", "Maui"), "15005": ("HI", "Kalawao"), "02020": ("AK", "Anchorage"), "02090": ("AK", "Fairbanks North Star")}
VUNG_CT = {"09110": "Capitol", "09120": "Greater Bridgeport", "09130": "Lower Connecticut River Valley", "09140": "Naugatuck Valley", "09150": "Northeastern Connecticut", "09160": "Northwest Hills", "09170": "South Central Connecticut", "09180": "Southeastern Connecticut", "09190": "Western Connecticut"}
CT_TU = {"09001": ["09120", "09190"], "09003": ["09110"], "09005": ["09160"], "09007": ["09130"], "09009": ["09140", "09170"], "09011": ["09180"], "09013": ["09110"], "09015": ["09150"]}


def noi(m): print(f"{time.strftime('%H:%M:%S')} {m}", flush=True)


def ar(r, k, t, rho):
    e = r.standard_normal((k, t)); e[:, 1:] *= np.sqrt(1 - rho ** 2); return lfilter([1], [1, -rho], e, axis=1)


def lech(r, co, s=.8):
    """Cú sốc lệch phải, trung bình 0, độ lệch chuẩn 1."""
    return (np.exp(s * r.standard_normal(co)) - np.exp(s * s / 2)) / np.sqrt((np.exp(s * s) - 1) * np.exp(s * s))


# ================================================================== hạt
def lap_hat(r, so):
    """Bảng hạt: mọi thành viên vùng gộp Virginia, 8 hạt Connecticut, DC, Alaska, Hawaii, và cho đủ số ở các bang khác."""
    them = max(2, round((so - 72) / 46)); D = []
    ten_va = {}
    for v, (ten, ds) in GOP.items():
        than = ten.rsplit(",", 1)[0].replace(" + ", ", ").split(", ")
        if v[:2] == "51": ten_va |= {f: t + (" City" if i and not t.endswith("City") else "") for i, (f, t) in enumerate(zip(ds.split(), than))}
    for ten, chu, noaa, f, vung, vi, kinh in BANG:
        co = dict(RIENG.get(chu, {})) | (ten_va if chu == "VA" else {})
        if chu not in ("VA", "CT"):
            for i in range(them):
                if f"{f}{2 * i + 1:03d}" not in co: co[f"{f}{2 * i + 1:03d}"] = f"Hat {2 * i + 1:03d}"
        D += [(k, chu, t, noaa + k[2:], int(vung), float(vi), float(kinh)) for k, t in co.items()]
    D.append(("11001", "DC", "District of Columbia", "18511", 2, 38.9, -77.0)); D += [(k, c, t, "", 8, 21.0 if c == "HI" else 62.0, -157.0) for k, (c, t) in NGOAI.items()]
    h = pd.DataFrame(D, columns=["fips", "chu", "ten", "noaa", "vung", "vi", "kinh"]).sort_values("fips", ignore_index=True); n = len(h); lien = ~h.chu.isin(["AK", "HI"]); h["lien"] = lien
    h["vi"] += np.where(lien, r.normal(0, 1.1, n), 0); h["kinh"] += np.where(lien, r.normal(0, 1.4, n), 0); h["bea"] = h.fips.map(lambda f: GOP_NGUOC.get(f, f)); h["dan"] = np.exp(r.normal(0, .9, n)); return h


# ================================================================== thời tiết ngày
class ThoiTiet:
    """Tmin, Tmax, mưa ngày của các điểm (hạt liền nhau + 9 vùng mới của Connecticut), từ năm a tới 2025."""
    def __init__(self, r, H, a, xh=.25):
        h = H[H.lien]; ct = pd.DataFrame({"fips": list(VUNG_CT), "vi": 41.6 + r.normal(0, .3, 9), "kinh": -72.7 + r.normal(0, .5, 9)}); P = pd.concat([h[["fips", "vi", "kinh"]], ct], ignore_index=True); self.ma = P.fips.to_numpy(); self.vt = {f: i for i, f in enumerate(self.ma)}
        self.ngay = pd.date_range(f"{a}-01-01", "2025-12-31"); D, C = len(self.ngay), len(P); nam = self.ngay.year.to_numpy(); doy = self.ngay.dayofyear.to_numpy(); self.nam = nam; Y = 2025 - a + 1; x, y = P.kinh.to_numpy() * 85, P.vi.to_numpy() * 111; self.x, self.y = x, y
        song = lambda k, dai: np.sqrt(2 / k) * np.cos(2 * np.pi * (x[:, None] * np.cos(g := r.uniform(0, 2 * np.pi, k)) + y[:, None] * np.sin(g)) / r.uniform(*dai, k) + r.uniform(0, 2 * np.pi, k))
        nen = 21.5 - .93 * (P.vi.to_numpy() - 30) + r.normal(0, .8, C); bd = np.clip(7.5 + .42 * (P.vi.to_numpy() - 30), 6, 17); bien = 5.8 + r.normal(0, .5, C)
        bat = .55 * ar(r, 1, Y, .25) + .75 * song(8, (1500, 6000)) @ ar(r, 8, Y, .25) + .15 * r.standard_normal((C, Y)); mua_he = .5 * song(8, (1500, 6000)) @ ar(r, 8, Y, .2)
        W = song(8, (900, 4000)); f8 = ar(r, 8, D, .75); m = np.empty((C, D)); mua = np.cos(2 * np.pi * (doy - 203) / 365.25)
        for i in range(0, C, 100):
            k = slice(i, i + 100); m[k] = nen[k, None] + bd[k, None] * mua + bat[k][:, nam - a] + mua_he[k][:, nam - a] * np.clip(mua, 0, None) + xh * (nam - 2005) / 10 + 2.6 * W[k] @ f8 + 1.7 * ar(r, len(nen[k]), D, .6)
        self.tmax = m + bien[:, None] + 1.1 * r.standard_normal((C, D)); self.tmin = m - bien[:, None] + 1.1 * r.standard_normal((C, D)); uot = r.random((C, D)) < .30; self.mua = np.where(uot, r.gamma(.75, 11.5, (C, D)), 0) * np.clip(.75 + (P.kinh.to_numpy()[:, None] + 100) / 60, .25, 1.6)

    def cot(self, nam, thang=None):
        t = self.ngay; return np.flatnonzero((self.nam == nam) & ((t.month == thang) if thang else True))


def dem_vuot(u, v, k, P):
    """Trong 48 điểm đi từ u tới v, bao nhiêu điểm nóng hơn k. Giải ngược ra vị trí, không tính nhiệt của từng điểm."""
    k = k + 1e-9; n = np.where(u > k, 48, 0); cat = (np.minimum(u, v) <= k) & (np.maximum(u, v) > k); d = (v - u)[cat]; q = (k - u[cat]) / d; n[cat] = np.where(d > 0, 48 - np.searchsorted(P, q, "right"), np.searchsorted(P, q, "left")); return n


def do_ngay_that(a, b, s):
    """GDD và EDD của từng ngày = số mốc 10..29 (30..59) mà nhiệt vượt qua, trung bình trên 96 điểm."""
    P = (1 - np.cos(np.pi * np.arange(48) / 48)) / 2; P[[16, 24, 32]] = .25, .5, .75; g, e = np.zeros(a.shape), np.zeros(a.shape); cao = max(b.max(), s.max())
    for k in range(10, 60):
        if k > cao: break
        n = dem_vuot(a, b, k, P) + dem_vuot(b, s, k, P)
        if k < 30: g += n
        else: e += n
    return g / 96, e / 96


# ================================================================== ngân hàng và chi nhánh
class NganHang:
    def __init__(self, r, N, H):
        self.H = H; self.N = N; self.cert = np.sort(r.choice(np.arange(5, 58000), N, replace=False)); u = r.random(N); self.lop0 = np.select([u < .30, u < .42, u < .80, u < .86, u < .94, u < .975, u < .985], ["N", "SM", "NM", "SB", "SL", "SI", "OI"], "NC").astype(object)
        self.tm0 = np.isin(self.lop0, ["N", "NM", "SM"]); self.co = r.gamma(2.2, .75, N); bd = np.where(r.random(N) < .22, r.integers(4, 110, N), 0); kt = bd + r.geometric(.0083, N) + 14; q = np.arange(4 * T); self.song = ((q >= bd[:, None]) & (q < kt[:, None])).reshape(N, T, 4)
        h = H; lien = np.flatnonzero(h.lien); p = h.dan.to_numpy()[lien]; c0 = r.choice(lien, N, p=p / p.sum()); ct = np.flatnonzero(h.chu == "CT"); xa = np.flatnonzero(~h.lien); dc = np.flatnonzero(h.fips == "11001"); ds = r.permutation(N); k = max(2, N // 300)
        c0[ds[:3 * k]] = r.choice(ct, 3 * k); c0[ds[3 * k:4 * k]] = r.choice(xa, k); c0[ds[4 * k:4 * k + 2]] = dc[0]; self.ngoai = np.zeros(N, bool); self.ngoai[ds[4 * k + 2:4 * k + 6]] = True      # bốn ngân hàng ở Puerto Rico và Guam
        x, y = h.kinh.to_numpy() * 85, h.vi.to_numpy() * 111; kc = (x[lien][:, None] - x[lien]) ** 2 + (y[lien][:, None] - y[lien]) ** 2; gan = np.full((len(h), 9), -1); gan[lien] = lien[np.argsort(kc, 1)[:, :9]]; gan[xa] = np.repeat(xa[:, None], 9, 1)
        doi = ds[5 * k + 6:5 * k + 6 + max(6, N // 40)]; self.nam_doi = np.full(N, 9999); self.nam_doi[doi] = r.integers(1995, 2018, len(doi)); self.nam_doi[self.ngoai] = 9999
        self.hq = np.where(NAM >= self.nam_doi[:, None], gan[c0, 1][:, None], c0[:, None]); self.c0 = c0
        # chi nhánh: số 0 là trụ sở, đi theo trụ sở; còn lại đứng yên
        so = np.where(r.random(N) < .42, 1, 1 + r.geometric(.55, N)).clip(1, 9); B = []; loai = lambda n: r.choice([11, 12, 24, 23, 21, 29], n, p=[.935, .03, .01, .013, .007, .005])
        for i in range(N):
            n0 = r.poisson(1.0); B.append((i, 0, -1, 11, N0, 9999)); B += [(i, j + 1, c0[i], int(t), int(b), 9999) for j, (t, b) in enumerate(zip(loai(n0), np.where(r.random(n0) < .6, N0, r.integers(N0, 2016, n0))))]
            for j in range(1, so[i]):
                m = 1 + r.poisson(.4); b0 = N0 if r.random() < .5 else int(r.integers(N0, 2014)); B += [(i, 100 * j + v, gan[c0[i], j], int(t), b0, int(b0 + r.integers(6, 60))) for v, t in enumerate(loai(m))]
        # vài ngân hàng có chi nhánh ở hai thành viên của cùng một vùng gộp Virginia và ở một hạt ngoài vùng
        vf = {f: k for k, f in enumerate(h.fips)}; self.va = [i for i in ds if self.song[i].all() and h.lien[c0[i]] and h.chu[c0[i]] != "CT" and h.chu[gan[c0[i]]].ne("CT").all() and not self.ngoai[i]][:3]; B += [(i, 900 + j, vf[f], 11, N0, 9999) for i in self.va for j, f in enumerate(("51015", "51790", "51790", "51001"))]; B.append((self.va[0], 950, vf["09001"], 23, N0, 9999))      # và một ngân hàng chỉ có văn phòng loại 23 ở Connecticut
        self.cn = pd.DataFrame(B, columns=["i", "brnum", "hat", "loai", "tu", "den"]); khac = ds[-max(4, N // 200):]; self.khac = khac; self.phi = ds[6 * k + 200:6 * k + 200 + max(5, N // 50)] if N > 6 * k + 260 else ds[-10:-5]
        self.cn["khac"] = self.cn.i.isin(khac); self.uninum = r.integers(1, 400000, len(self.cn)); self.uninum_trong = r.random(len(self.cn)) < .09; self.ds = ds

    def chi_nhanh(self, y):
        """Chi nhánh ngày 30/6 năm y. Cột loai là loại in trong tệp, hat là hạt thật."""
        t = y - N0; b = self.cn; b = b[(b.tu <= y) & (b.den > y) & self.song[b.i.to_numpy(), t, 1] & ~self.ngoai[b.i.to_numpy()]].copy(); hq = self.hq[b.i.to_numpy(), t]; b["hat"] = np.where(b.brnum == 0, hq, b.hat); b["loai"] = np.where(b.khac & (y >= 2005), 23, b.loai)
        if y == 1996: b["loai"] = np.where((b.loai == 12) & (b.index % 10 > 0), 13, b.loai)
        return b


def trong_so_that(cn, G, lien):
    """Trọng số từng ngân hàng, tính bằng vòng lặp. cn: (ngân hàng, hạt) → số chi nhánh được đếm. G: GDP nông nghiệp trung bình theo vùng BEA (thiếu thì None)."""
    ra = []
    for i, d in cn.items():
        N = sum(d.values()); V = {}
        for c, n in d.items(): V.setdefault(lien[c], {})[c] = n
        p = {v: sum(x.values()) / N for v, x in V.items()}; tong = sum(G.get(v) or 0 for v in V)
        g = {v: (G.get(v) or 0) / tong for v in V} if tong > 0 else dict(p); tich = {v: p[v] * g[v] for v in V}; s = sum(tich.values()); wa = {v: tich[v] / s for v in V} if tong > 0 else dict(p); wb = tich if tong > 0 else dict(p); wc = {v: (p[v] + g[v]) / 2 for v in V}
        for v, x in V.items():
            nv = sum(x.values()); ra += [(i, c, n, n / N, g[v] * n / nv, wa[v] * n / nv, wb[v] * n / nv, wc[v] * n / nv) for c, n in x.items()]
    return pd.DataFrame(ra, columns=["i", "hat", "so_cn", "p", "g", "wa", "wb", "wc"])


# ================================================================== ghi tệp
nhay = lambda ds: ['"' + str(v).replace('"', '""') + '"' for v in ds]


def chu_so(v, trong=None):
    """Số thành chữ như tệp của FDIC: số nguyên không có dấu chấm, số lẻ ghi đủ chữ số, trống thì để trống hẳn."""
    v = np.asarray(v); m = np.isnan(v.astype(float)) if trong is None else (np.asarray(trong) | np.isnan(v.astype(float)))
    if v.dtype.kind in "iu": s = [str(x) for x in v.tolist()]
    else: s = [str(int(x)) if x == x and x == int(x) else repr(x) for x in np.where(m, 0, v).tolist()]
    return ["" if k else x for x, k in zip(s, m.tolist())] if m.any() else s


def ghi_csv(p, cot, phan=10 ** 9, dau=None):
    """cot: dict tên → danh sách chữ. Chia phần theo vị trí bắt đầu như API của FDIC: tên_00000.csv, tên_10000.csv."""
    D = [",".join(z) for z in zip(*cot.values())]; h = ",".join(f'"{c}"' for c in cot)
    for i in range(0, max(1, len(D)), phan): Path(str(p).format(i)).write_text(h + "\n" + "\n".join(D[i:i + phan]) + "\n", encoding="utf-8")


def tong_json(p, n, loc, goc): p.write_text(json.dumps({"meta": {"total": n, "parameters": {"filters": loc, "fields": "CERT", "limit": "1"}, "index": {"name": "gia", "createTimestamp": "2026-12-23T00:00:00Z"}}, "data": [{"data": {"CERT": int(goc), "ID": f"{goc}_gia"}, "score": 0}], "totals": {"count": n}}, separators=(",", ":")), encoding="utf-8")


COT_SAS = [c.split(":") for c in """ADDRESBR:s:120:$CHAR BKMO:d:8:COMMA BRCENM:s:3: BRNUM:d:8: BRSERTYP:d:8: CERT:d:8: CITYBR:s:30:$CHAR CNTRYNAB:s:40:$CHAR CONSOLD:d:8: NAMEBR:s:120:$CHAR PLACENUM:d:8:Z SIMS_ACQUIRED_DATE:d:8:DATE SIMS_ESTABLISHED_DATE:d:8:DATE
SIMS_LATITUDE:d:8: SIMS_LONGITUDE:d:8: SIMS_DESCRIPTION:s:80:$ SIMS_PROJECTION:s:80:$ STALPBR:s:2:$CHAR STCNTYBR:d:8: STNAMEBR:s:50:$ STNUMBR:d:8: UNINUMBR:d:8:Z YEAR:d:8: ZIPBR:s:5:$CHAR DEPSUMBR:d:8:COMMA ADDRESS:s:120:$CHAR ASSET:d:8:COMMA BKCLASS:s:2:$CHAR
CALL:s:4:$CHAR CHARTER:s:5:$CHAR CHRTAGNN:s:28:$CHAR CHRTAGNT:s:5:$CHAR CITY:s:30:$CHAR CITYHCR:s:25:$CHAR CLCODE:d:8: CNTRYNA:s:40:$CHAR DENOVO:d:4: DEPDOM:d:8:COMMA DEPSUM:d:8:COMMA DOCKET:d:8: ESCROW:d:8:COMMA FDICDBS:d:8: FDICNAME:s:13:$CHAR FED:d:8: FEDNAME:s:13:$CHAR
HCTMULT:s:4:$CHAR INSAGNT1:s:5:$CHAR INSBRDD:d:8:COMMA INSBRTS:d:8:COMMA INSURED:s:2:$CHAR NAMEFULL:s:120:$CHAR NAMEHCR:s:95:$CHAR OCCDIST:d:8: OCCNAME:s:18:$CHAR REGAGNT:s:5:$CHAR RSSDHCR:d:8: RSSDID:d:8: SPECGRP:d:4:Z SPECDESC:s:22:$CHAR STALP:s:2:$CHAR STALPHCR:s:2:$CHAR
STCNTY:d:5:Z STNAME:s:50:$ UNIT:d:4: USA:d:4: ZIP:s:5:$CHAR NECTABR:d:8: NECNAMB:s:120: CSABR:d:8: CSANAMBR:s:120: CBSA_DIV_NAMB:s:120: CNTYNUMB:d:8: METROBR:d:8: MICROBR:d:8: DIVISIONB:d:8: MSABR:d:8: MSANAMB:s:120: CNTYNAMB:s:30: CITY2BR:s:30:""".split()]


def sas7bdat(ten, cot, d):
    """Tệp SAS không nén, 32 bit, đọc được bằng pandas. cot: [tên, kiểu s|d, số byte, định dạng]. d: dict cột có số; cột khác để thiếu. Số thiếu của SAS là byte 00 00 00 00 00 FE FF FF; số ngắn hơn 8 byte giữ các byte cao."""
    n = len(next(iter(d.values()))); so = [c for c in cot if c[1] == "d"]; chu = [c for c in cot if c[1] == "s"]; vt, o = {}, 0
    for c in sorted(so, key=lambda c: -int(c[2])) + chu: vt[c[0]] = o; o += int(c[2])
    dong = (o + 7) // 8 * 8; M = np.zeros((n, dong), np.uint8); thieu = np.frombuffer(b"\x00\x00\x00\x00\x00\xfe\xff\xff", np.uint8)
    for t, k, l, _ in cot:
        l = int(l); a = vt[t]
        if k == "d":
            v = np.asarray(d.get(t, np.full(n, np.nan)), float); b = v.astype("<f8").view(np.uint8).reshape(n, 8).copy(); b[np.isnan(v)] = thieu; M[:, a:a + l] = b[:, 8 - l:]
        else: M[:, a:a + l] = np.frombuffer(b"".join(str(x).encode("cp1252")[:l].ljust(l) for x in d[t]), np.uint8).reshape(n, l) if t in d else 32
    # khối chữ: tên cột và định dạng, địa chỉ tính từ ô ghi độ dài của khối
    K = bytearray(b"\0" * 44); cho = lambda s: (len(K), K.extend(s.encode().ljust((len(s) + 3) // 4 * 4, b"\0")))[0]; pn = [cho(c[0]) for c in cot]; pf = [cho(c[3]) if c[3] else 0 for c in cot]; K[:2] = struct.pack("<H", len(K)); c = len(cot); TR = 16384
    hang = bytearray(480); hang[:4] = b"\xf7" * 4; struct.pack_into("<2I", hang, 20, dong, n); struct.pack_into("<2I", hang, 36, c, 0); struct.pack_into("<I", hang, 52, TR); struct.pack_into("<H", hang, 378, 8)
    cn = b"\xff" * 4 + struct.pack("<H", 8 * c + 8) + b"\0" * 6 + b"".join(struct.pack("<4H", 0, p, len(x[0]), 0) for p, x in zip(pn, cot)) + b"\0" * 8
    ca = b"\xfc\xff\xff\xff" + struct.pack("<H", 12 * c + 8) + b"\0" * 6 + b"".join(struct.pack("<2IHBB", vt[x[0]], int(x[2]), 0, 1 if x[1] == "d" else 2, 0) for x in cot) + b"\0" * 8
    S = [bytes(hang), b"\xf6" * 4 + struct.pack("<2I", c, 0), b"\xfd\xff\xff\xff" + bytes(K), cn, ca] + [b"\xfe\xfb\xff\xff" + b"\0" * 30 + struct.pack("<6H", 0, p, len(x[3]), 0, 0, 0) + b"\0" * 6 for p, x in zip(pf, cot)]
    tr = bytearray(TR); struct.pack_into("<3H", tr, 16, 0, len(S), len(S)); cuoi = TR
    for i, s in enumerate(S): cuoi -= (len(s) + 3) // 4 * 4; tr[cuoi:cuoi + len(s)] = s; struct.pack_into("<2I2B", tr, 24 + 12 * i, cuoi, len(s), 0, 0)
    assert cuoi > 24 + 12 * len(S), "trang tả cột không đủ chỗ"
    moi = (TR - 24) // dong; trang = [bytes(tr)]
    for i in range(0, n, moi): k = min(moi, n - i); trang.append((b"\0" * 16 + struct.pack("<4H", 256, k, 0, 0) + M[i:i + k].tobytes()).ljust(TR, b"\0"))
    H = bytearray(1024); H[12:32] = bytes.fromhex("c2ea8160b31411cfbd92080009c7318c181f1011"); H[32:33] = b'"'; H[35:36] = b"3"; H[37] = 1; H[39:40] = b"2"; H[70] = 62; H[84:92] = b"SAS FILE"; H[92:156] = ten.upper().encode().ljust(64); H[156:164] = b"DATA    "
    struct.pack_into("<2d", H, 168, 1.6e9, 1.6e9); struct.pack_into("<3I", H, 200, 1024, TR, len(trang)); H[220:228] = b"9.0301M0"; H[228:236] = b"X64_7PRO"; return bytes(H) + b"".join(trang)


# ================================================================== tạo
class Gia:
    def __init__(self, goc, a):
        self.goc, self.a = Path(goc).resolve(), a; r = np.random.default_rng([a.hat_giong, 2026]); self.r = r; self.H = lap_hat(r, a.hat); self.nn0, self.nn1 = a.nam_nhiet; self.tt = ThoiTiet(r, self.H, min(1981, self.nn0)); self.nh = NganHang(r, a.nh, self.H); self.cai = {"tham_so": {k: v for k, v in vars(a).items() if k != "thu_muc"}}

    # ---------------------------------------------------------------- nhiệt
    def nhiet(self):
        t, r, H = self.tt, self.r, self.H; tn, tx, m = np.round(t.tmin, 2), np.round(t.tmax, 2), np.round(t.mua, 2); lien = H[H.lien].fips.to_numpy(); d = self.goc / "tho/nclimgrid"; (d / "doc").mkdir(parents=True)
        (d / "doc/us-state-codes_ncei-to-fips.csv").write_text("state_name,postal_code,NCEI_code,FIPS_code\n" + "".join(f"{b[0]},{b[1]},{b[2]},{b[3]}\n" for b in BANG), encoding="utf-8")
        nguoc = [(r.integers(len(lien)), int(k)) for k in r.choice(t.cot(max(1990, self.nn0)), 3, replace=False)]                                                        # ba ngày Tmax < Tmin
        for c, k in nguoc: tn[t.vt[lien[c]], k], tx[t.vt[lien[c]], k] = tx[t.vt[lien[c]], k], tn[t.vt[lien[c]], k]
        # PRISM: cùng thời tiết, đo hơi khác
        pr = t.tmax + r.normal(0, .3, (len(t.ma), 1)) + .35 * r.standard_normal(t.tmax.shape); s0 = np.flatnonzero(t.nam == 1981)[0]; ma_pr = np.array(sorted((set(t.ma) - set(CT_TU)))); X = pr[[t.vt[f] for f in ma_pr], s0:].T; n = self.goc / "nhom/tmax"; n.mkdir(parents=True); np.save(n / "county_daily_tmax_1981_2025.npy", X)
        pd.DataFrame({"county_fips": ma_pr}).to_csv(n / "weight_counties.csv", index=False); nam = t.nam[s0:]; Y = np.arange(1981, 2026); tong = lambda Z, moc: np.stack([(Z[nam == y] > moc).sum(0) for y in Y]); d30, d29 = tong(X, 30), tong(X, 29)
        pd.DataFrame({"county_fips": np.tile(ma_pr, len(Y)), "year": np.repeat(Y, len(ma_pr)), "gdd_ex29": np.nan, "days_gt30_year": d30.ravel().astype("int64")}).to_parquet(self.goc / "nhom/heat_county_year.parquet", index=False)
        v = {f: i for i, f in enumerate(ma_pr)}; cu = np.column_stack([X[:, [v[k] for k in ds]].mean(1) for ds in CT_TU.values()]); c30, c29 = tong(cu, 30), tong(cu, 29)
        that = pd.concat([pd.DataFrame({"fips": np.tile(m_, len(Y)), "nam": np.repeat(Y, len(m_)), "ngay30": a.ravel().astype(float), "ngay29": b.ravel().astype(float), "ghep": g}) for m_, a, b, g in ((ma_pr, d30, d29, 0), (np.array(list(CT_TU)), c30, c29, 1))]); that.to_parquet(self.goc / "dap_an/nhiet_prism.parquet", index=False)
        # NOAA: đáp án trước, rồi mới xoá ô để ghi tệp
        i = np.array([t.vt[f] for f in lien]); Yn = np.arange(self.nn0, self.nn1 + 1); G, E, D = np.zeros((len(H), len(Yn))), np.zeros((len(H), len(Yn))), []; vh = {f: k for k, f in enumerate(H.fips)}; hh = np.array([vh[f] for f in lien])
        for j, y in enumerate(Yn):
            k = t.cot(y); a, b = tn[np.ix_(i, k)], tx[np.ix_(i, k)]; s = np.column_stack([a[:, 1:], tn[i, k[-1] + 1] if y < self.nn1 else a[:, -1]]); g, e = do_ngay_that(a, b, s); th = t.ngay[k].month.to_numpy(); mu = (th >= 3) & (th <= 11); w = m[np.ix_(i, k)]
            D.append(pd.DataFrame({"fips": lien, "nam": y, "gdd_m12": g.sum(1), "edd_m12": e.sum(1), "gdd_m311": g[:, mu].sum(1), "edd_m311": e[:, mu].sum(1), "mua_m12": w.sum(1), "mua_m311": w[:, mu].sum(1), "ngay30": (b > 30).sum(1), "ngay29": (b > 29).sum(1), "ngay30_m311": (b[:, mu] > 30).sum(1), "ngay29_m311": (b[:, mu] > 29).sum(1), "so_ngay_m12": len(k), "so_ngay_m311": int(mu.sum())})); G[hh, j], E[hh, j] = g.sum(1), e.sum(1)
        D = pd.concat(D, ignore_index=True); lex = D[D.fips == "51163"].assign(fips="51678"); G[vh["51678"]], E[vh["51678"]] = G[vh["51163"]], E[vh["51163"]]; D = pd.concat([D[D.fips != "51678"], lex], ignore_index=True)
        y0 = max(1995, self.nn0); hong = int(r.integers(len(lien))); hong = hong if lien[hong] not in ("51678", "51163") else 0; kh = t.cot(y0, 7)[9]; tx[i[hong], kh] = np.nan; D["thieu"] = ((D.fips == lien[hong]) & (D.nam == y0)).astype(int); D.to_parquet(self.goc / "dap_an/nhiet_nam.parquet", index=False)
        self.G, self.E, self.Yn = G, E, Yn; self.P30 = {(f, y): z for f, y, z in zip(that.fips, that.nam, that.ngay30)}; self.cai |= {"nhiet_o_thieu": [lien[hong], int(y0), str(t.ngay[kh].date())], "nhiet_ngay_nguoc": [[lien[c], str(t.ngay[k].date())] for c, k in nguoc]}
        ten = H.set_index("fips"); co = [f for f in lien if f != "51678"]; dau = {f: f"cty,{ten.noaa[f]},{ten.chu[f]}: {ten.ten[f]}{'' if f == '01001' or f == '11001' or ten.ten[f].endswith('City') else ' County'}" for f in co}; ii = np.array([t.vt[f] for f in co]); o = "%9.2f," * 30 + "%9.2f"
        for y in Yn:
            (d / str(y)).mkdir()
            for th in range(1, 13):
                k = t.cot(y, th); n_ = calendar.monthrange(y, th)[1]
                for b, Z in (("tmax", tx), ("tmin", tn), ("prcp", m)):
                    V = np.full((len(co), 31), -999.99); V[:, :n_] = np.nan_to_num(Z[np.ix_(ii, k)], nan=-999.99); (d / f"{y}/{b}-{y}{th:02d}-cty-scaled.csv").write_text("".join(f"{dau[f]},{y},{th:02d},{b.upper()},{o % tuple(z)}\n" for f, z in zip(co, V.tolist())), encoding="utf-8")

    # ---------------------------------------------------------------- BEA, BLS
    def kinh_te(self):
        r, H = self.r, self.H; V = H.groupby("bea").agg(chu=("chu", "first"), vung=("vung", "first"), dan=("dan", "sum")).reset_index(); n = len(V); ten = H.set_index("fips").ten; V["ten"] = [GOP[b][0] if b in GOP else f"{ten[b]}, {c}" + ("*" if b in ("51019", "51083", "11001") and b != "11001" else "") for b, c in zip(V.bea, V.chu)]
        Yb = np.arange(2001, 2025); nn = np.round(np.exp(r.normal(10, .9, n))[:, None] * np.exp(.15 * r.standard_normal((n, 24)) + .02 * np.arange(24))).astype("int64"); nn[r.integers(n)] = 0                                                                                  # một vùng bằng 0
        che = r.random((n, 24)) < np.where(r.random(n) < .35, .3, 0)[:, None]; ca = r.random(n) < .03; ca[V.bea.isin(["51919"])] = True; che[ca, :19] = True; na = np.zeros((n, 24), bool); na[r.integers(n), :3] = True                                            # Fairfax VA bị che cả giai đoạn
        G = np.where(che | na, np.nan, nn)[:, :19]; dem = (~np.isnan(G)).sum(1); self.Gnn = {b: (float(np.nansum(g) / k) if k else None) for b, g, k in zip(V.bea, G, dem)}; pd.DataFrame({"bea": V.bea, "gdp": [self.Gnn[b] for b in V.bea], "so_nam": dem}).to_parquet(self.goc / "dap_an/gdp_nong.parquet", index=False)
        gr = 1.8 + 2.0 * ar(r, 1, 24, .3) + 6.0 * r.standard_normal((n, 24)); gt = np.round(V.dan.to_numpy()[:, None] * 2e6 * np.cumprod(1 + np.clip(gr, -45, 90) / 100, 1)).astype("int64"); self.V = V; o = self.goc / "tho/bea"; o.mkdir(parents=True)
        D2 = [(1, '"..."', "All industry total ", "Thousands of dollars"), (2, '"..."', " Private industries ", "Thousands of dollars"), (3, '"11"', "  Agriculture, forestry, fishing and hunting ", "Thousands of dollars"), (6, '"21"', "  Mining, quarrying, and oil and gas extraction ", "Thousands of dollars"),
              (11, '"23"', "  Construction ", "Thousands of dollars"), (12, '"31-33"', "  Manufacturing ", "Thousands of dollars"), (83, '"92"', "Government and government enterprises ", "Thousands of dollars"), (87, '"11,21"', "Natural resources and mining ", "Thousands of dollars")]
        D1 = [(1, '"..."', "Real GDP (thousands of chained 2017 dollars) ", "Thousands of chained 2017 dollars"), (2, '"..."', "Chain-type quantity indexes for real GDP ", "Quantity index"), (3, '"..."', "Current-dollar GDP (thousands of current dollars) ", "Thousands of dollars")]
        na1 = np.zeros((n, 24), bool); na1[np.flatnonzero(V.bea == "02090")] = True; na1[V.bea.isin(list(CT_TU)), 23] = True; dan = [("00000", "United States *", '" "'[1:-1], None)] + [(b[3] + "000", b[0], b[4], None) for b in BANG]; hat = [(b, t, v, i) for i, (b, t, v) in enumerate(zip(V.bea, V.ten, V.vung))]; tat = sorted(dan + hat, key=lambda z: z[0]) + [("98000", "Far West", 8, None)]
        def bang(ten_, dong, nam, so, cuoi):
            L = ["GeoFIPS,GeoName,Region,TableName,LineCode,IndustryClassification,Description,Unit," + ",".join(map(str, nam))]
            for f, t, v, i in (tat if ten_ == "CAGDP2" else sorted(tat + [(f, f"{t}, CT*", 1, "moi") for f, t in VUNG_CT.items()], key=lambda z: z[0])):
                for ln, ic, mo, dv in dong: L.append(f' "{f}","{t}",{v},{ten_},{ln},{ic},"{mo}","{dv}",' + ",".join(so(i, ln)[:len(nam)]))
            return "\r\n".join(L + [f'"{c}"' for c in ("Note: See the included footnote file.", *cuoi, "U.S. Bureau of Economic Analysis")]) + "\r\n"
        def so2(i, ln):
            if i is None: return [str(10 ** 9 + ln)] * 24
            if ln != 3: return ["(D)" if (i + ln + k) % 17 == 0 else str(int(x * (.1 + ln / 100))) for k, x in enumerate(gt[i])]
            return ["(NA)" if a else "(D)" if c else str(x) for x, c, a in zip(nn[i], che[i], na[i])]
        def so1(i, ln):
            if i is None: return [str(10 ** 9 + ln)] * 24
            if i == "moi": return ["(NA)"] * 23 + [str(12345678 + ln)]                                                                                             # vùng mới của Connecticut chỉ có số năm 2024
            return ["(NA)" if na1[i, k] else f"{100 * x / gt[i, 16]:.3f}" if ln == 2 else str(int(x if ln == 1 else x * 1.02)) for k, x in enumerate(gt[i])]
        for z, ten_, dong, nam, so, cuoi in (("CAGDP2.zip", "CAGDP2", D2, Yb[:-1], so2, ("CAGDP2: Gross domestic product (GDP) by county and metropolitan area 1.", "Last updated: December 4, 2024-- new statistics for 2023; revised statistics for 2019-2022.")),
                                             ("CAGDP1.zip", "CAGDP1", D1, Yb, so1, ("CAGDP1: County gross domestic product (GDP) summary ", "Last updated: February 5, 2026-- new statistics for 2024; revised statistics for 2020-2023."))):
            with zipfile.ZipFile(o / z, "w", zipfile.ZIP_DEFLATED) as f: f.writestr(f"{ten_}__definition.xml", "<x/>"); f.writestr(f"{ten_}__Footnotes.html", "<p>D</p>"); f.writestr(f"{ten_}_AL_{nam[0]}_{nam[-1]}.csv", "GeoFIPS\r\n"); f.writestr(f"{ten_}__ALL_AREAS_{nam[0]}_{nam[-1]}.csv", bang(ten_, dong, nam, so, cuoi).encode("latin-1"))
        tang = np.full((n, 24), np.nan); tang[:, 1:] = 100 * (gt[:, 1:] / gt[:, :-1] - 1); tang[na1] = np.nan
        # thất nghiệp: Connecticut chỉ có 9 vùng mới, có thêm Puerto Rico
        import openpyxl
        (self.goc / "tho/bls").mkdir(parents=True); ds = [(f, f"{t}{'' if t.endswith('City') else ' County'}, {c}") for f, t, c in zip(H.fips, H.ten, H.chu) if c != "CT"] + [(f, f"{t} Planning Region, CT") for f, t in VUNG_CT.items()] + [("72127", "San Juan Municipio, PR"), ("72153", "Yauco Municipio, PR")]; ds.sort(); m = len(ds); Yu = np.arange(2001, 2026)
        ll = np.round(np.exp(r.normal(10.3, 1, m))[:, None] * np.exp(.03 * r.standard_normal((m, 25)))).astype("int64") + 500; u = np.clip(6 + r.normal(0, 1.7, (m, 1)) + 1.4 * ar(r, 1, 25, .8) + .8 * ar(r, m, 25, .6), 1.3, 28); tn = np.round(ll * u / 100).astype("int64"); tl = np.round(100 * tn / ll, 1); trong = [int(k) for k in r.choice([i for i, (f, _) in enumerate(ds) if f[:2] == "22"], 1)]
        for j, y in enumerate(Yu):
            wb = openpyxl.Workbook(); ws = wb.active; ws.title = f"laucnty{y % 100:02d}"; ws.append([f"Labor Force Data by County, {y} Annual Averages"]); ws.append(["LAUS Code", "State FIPS Code", "County FIPS Code", "County Name/State Abbreviation", "Year", "Labor Force", "Employed", "Unemployed", "Unemployment Rate (%)"])
            for i, (f, t) in enumerate(ds): mat = (y in (2005, 2006) and i in trong) or (y == 2020 and f[:2] == "72"); ws.append([f"CN{f}00000000", f[:2], f[2:], t, str(y)] + (["N.A."] * 4 if mat else [int(ll[i, j]), int(ll[i, j] - tn[i, j]), int(tn[i, j]), float(tl[i, j])]))
            ws.append([]); ws.append(["SOURCE:  BLS, LAUS"]); ws.append(["April 18, 2025"]); wb.save(self.goc / f"tho/bls/BLS_{y}.xlsx")
        k = {f: i for i, (f, _) in enumerate(ds)}; Uh = np.full((len(H), 25), np.nan)
        for i, f in enumerate(H.fips):
            if f in CT_TU: v = [k[x] for x in CT_TU[f]]; Uh[i] = 100 * tn[v].sum(0) / ll[v].sum(0)
            else: Uh[i] = tl[k[f]]
            if f in k and k[f] in trong: Uh[i, [4, 5]] = np.nan
        vb = {b: i for i, b in enumerate(V.bea)}; C, Y = np.meshgrid(np.arange(len(H)), np.arange(2001, 2022), indexing="ij"); C, Y = C.ravel(), Y.ravel(); self.GD = np.array([tang[vb[b]] for b in H.bea]); self.U = Uh
        pd.DataFrame({"fips": H.fips.to_numpy()[C], "fips_bea": H.bea.to_numpy()[C], "nam": Y, "gdp_tt": self.GD[C, Y - 2001], "that_nghiep": Uh[C, Y - 2001]}).to_parquet(self.goc / "dap_an/vi_mo.parquet", index=False)
        # giá tiêu dùng: 12 tháng, chữ, mỗi tệp mười năm
        L = {}
        for ten_, ma, nen, ld in (("loi", "CUUR0000SA0L1E", 100., .48), ("chung", "CUUR0000SA0", 101., 1.15)):
            g = np.clip(2.2 + ld * r.standard_normal(40), -.5, 6); p = nen * np.exp(np.cumsum(np.repeat(g, 12)) / 1200); p = np.array([round(x, 1 if i < 276 else 3) for i, x in enumerate(p)]); tb = p.reshape(40, 12).mean(1); L[ten_] = 100 * (tb[1:] / tb[:-1] - 1)
            for a in range(1984, 2024, 10): q = [{"year": str(y), "period": f"M{t:02d}", "periodName": calendar.month_name[t], "value": repr(float(p[(y - 1984) * 12 + t - 1])), "footnotes": [{}]} for y in range(a + 9, a - 1, -1) for t in range(12, 0, -1)]; (self.goc / f"tho/bls/cpi_{ten_}_{ma}_{a}_{a + 9}.json").write_text(json.dumps({"status": "REQUEST_SUCCEEDED", "responseTime": 18, "message": [], "Results": {"series": [{"seriesID": ma, "data": q}]}}, separators=(",", ":")))
        pd.DataFrame({"nam": np.arange(1985, 2024), "lp_loi": L["loi"], "lp_chung": L["chung"]}).to_parquet(self.goc / "dap_an/cpi_nam.parquet", index=False)
        self.cai |= {"gdp_che_ca_giai_doan": [b for b, x in self.Gnn.items() if x is None], "that_nghiep_thieu": [ds[i][0] for i in trong], "gdp_bang_0": [b for b, x in self.Gnn.items() if x == 0]}

    # ---------------------------------------------------------------- chi nhánh
    def chi_nhanh(self):
        r, H, n = self.r, self.H, self.nh; S = self.goc / "tho/sod"; (S / "api").mkdir(parents=True); fips = H.fips.to_numpy(); vh = {f: i for i, f in enumerate(fips)}; lien = {i: b for i, b in enumerate(H.bea)}; W, Z = [], zipfile.ZipFile(S / "historic-sod-1987-to-1993.zip", "w", zipfile.ZIP_DEFLATED, compresslevel=1); trung = 0; ban = {}
        for y in range(1987, 2020):
            b = n.chi_nhanh(y); f = fips[b.hat.to_numpy()].astype(object); x = b.index.to_numpy()
            if y <= 1993: f = np.where(f == "12086", "12025", f); f = np.where((f == "51083") & (x % 2 == 0), "51780", f); f = np.where((f == "51005") & (x % 3 == 0), "51560", f); f = np.where(f == "46102", "46113", f); f = np.where((f == "37067") & (x % 2 == 0) & (y >= 1990), "37000", f); f = np.where((f == "42091") & (x % 2 == 0) & (y >= 1990), "42915", f)
            else: f = np.where((f == "51019") & (x % 2 == 0) & (y <= 2013), "51515", f); f = np.where((f == "12086") & (x % 5 == 0) & (y == 2019), "12025", f)
            tien = np.round(np.exp(9.8 + .9 * r.standard_normal(len(b)))).astype("int64"); cert = n.cert[b.i.to_numpy()]; lop = np.where(np.isin(n.lop0[b.i.to_numpy()], ["SL", "SI"]), "SA", n.lop0[b.i.to_numpy()]); chu = H.chu.to_numpy()[b.hat.to_numpy()]; rss = 100000 + cert * 7
            if y <= 1993:
                k = np.r_[np.arange(len(b)), [0, 1]] if y == 1987 else np.arange(len(b)); trung += len(k) - len(b)
                Z.writestr(f"sodmic{y}.sas7bdat", sas7bdat(f"SODMIC{y}", COT_SAS, dict(YEAR=np.full(len(k), y), CERT=cert[k], BRNUM=b.brnum.to_numpy()[k], BRSERTYP=b.loai.to_numpy()[k], STCNTYBR=f[k].astype(int), DEPSUMBR=tien[k], STALPBR=chu[k], BKCLASS=lop[k], RSSDID=rss[k], NAMEFULL=[f"NGAN HANG GIA {c}" for c in cert[k]], CNTYNUMB=np.array([int(v[2:]) for v in f[k]]), UNIT=np.zeros(len(k)))))
            else:
                un = n.uninum[x]; ghi_csv(str(S / f"api/sod_{y}_") + "{:06d}.csv", {"BKCLASS": nhay(lop), "BRNUM": chu_so(b.brnum.to_numpy()), "BRSERTYP": chu_so(b.loai.to_numpy()), "CERT": chu_so(cert), "DEPSUMBR": chu_so(tien), "ID": nhay(f"{y}_{c}_{q}" for c, q in zip(cert, b.brnum)), "RSSDID": chu_so(rss), "STALPBR": nhay(chu),
                                                                                "STCNTYBR": [str(int(v)) for v in f], "UNINUMBR": chu_so(un, n.uninum_trong[x] & (y < 2015)), "YEAR": [str(y)] * len(b)}, self.a.phan); tong_json(S / f"tong_{y}.json", len(b), f"YEAR:{y}", cert[0])
            d = {}; lk = H.lien.to_numpy(); ban[y] = b
            for i, c, l in zip(b.i, b.hat, b.loai):
                if l in (11, 12, 24) and lk[c]: d.setdefault(i, {}); d[i][c] = d[i].get(c, 0) + 1
            W.append(trong_so_that(d, self.Gnn, lien).assign(nam=y)); tl = b[lk[b.hat.to_numpy()]].groupby(["i", "hat"]).size(); W[-1]["so_cn_moi_loai"] = tl.reindex(pd.MultiIndex.from_arrays([W[-1].i, W[-1].hat])).to_numpy(); ct = {}
            for i, c, l, m_ in zip(b.i, b.hat, b.loai, tien.tolist()):
                if H.chu.iat[c] == "CT": x_ = ct.setdefault(i, [0, 0]); x_[0] |= int(l in (11, 12, 24)); x_[1] += m_
            W[-1]["co_ct"] = [ct.get(i, (0, 0))[0] for i in W[-1].i]; W[-1]["tien_gui_ct"] = [float(ct.get(i, (0, 0))[1]) for i in W[-1].i]
        Z.close(); w = pd.concat(W, ignore_index=True); self.w = w; d = w.copy(); d["cert"] = n.cert[d.i]; d["fips"] = fips[d.hat]; d.drop(columns=["i", "hat"]).to_parquet(self.goc / "dap_an/trong_so.parquet", index=False); self.cai |= {"sod_1987_dong_trung": trung, "chi_co_loai_khac_tu_2005": [int(c) for c in n.cert[n.khac]]}

    def theo_mang(self, M, nam0, dich):
        """Tổng trọng số × giá trị hạt–năm. Kết quả [i, t] là giá trị ở năm NAM[t] với trọng số của năm NAM[t] − dich."""
        w = self.w; y = w.nam.to_numpy() + dich; k = (y >= nam0) & (y - nam0 < M.shape[1]) & (y <= N1); i, t = w.i.to_numpy()[k], y[k] - N0; v = np.bincount(i * T + t, w.wa.to_numpy()[k] * M[w.hat.to_numpy()[k], y[k] - nam0], self.nh.N * T).reshape(-1, T); co = np.bincount(i * T + t, minlength=self.nh.N * T).reshape(-1, T) > 0; return np.where(co, v, np.nan)

    # ---------------------------------------------------------------- báo cáo tài chính
    def bao_cao(self):
        r, H, n, a, e = self.r, self.H, self.nh, self.a, self.a.nhieu; N = n.N; F = self.goc / "tho/fdic/tai_chinh"; F.mkdir(parents=True); i_, t_ = np.arange(N)[:, None], np.arange(T)[None]; fips = H.fips.to_numpy(); ng = n.ngoai[:, None]
        tg = np.clip(6.5 + 9 * lech(r, (N, T), .7), -35, 120); L4 = np.round(np.exp(10.9 + n.co)[:, None] * np.cumprod(1 + tg / 100, 1) / 4); L4_1 = np.column_stack([np.round(L4[:, 0] * .94), L4[:, :-1]]); b = (np.arange(4) + 1) / 4
        L = np.round(L4_1[:, :, None] ** (1 - b) * L4[:, :, None] ** b * np.exp(.01 * r.standard_normal((N, T, 4)) * (b < 1))); L[:, :, 3] = L4; A = np.round(L / np.clip(np.clip(r.normal(.68, .14, N), .2, .95)[:, None, None] * np.exp(.06 * r.standard_normal((N, T, 1))), .1, 1.2)); A4 = A[:, :, 3]; A4_1 = np.column_stack([np.round(A4[:, 0] * .94), A4[:, :-1]])
        A5 = np.cumsum(np.concatenate([A4_1[:, :, None], A], 2), 2)[:, :, 1:] / np.arange(2, 6); roa = r.normal(.9, .35, N)[:, None] - .55 * lech(r, (N, T), .8); LAI = np.round(roa[:, :, None] / 100 * A5 * b * np.where(b < 1, np.exp(.1 * r.standard_normal((N, T, 4))), 1))
        DP = np.round(np.clip(1.4 + .4 * r.standard_normal((N, 1)) + .4 * lech(r, (N, T), .6), .1, None)[:, :, None] / 100 * L); RW = np.round(.7 * A); V1 = np.round((11.5 + r.gamma(1.6, 3.0, N))[:, None, None] * np.exp(.1 * r.standard_normal((N, T, 1))) / 100 * RW)
        # hiệu ứng năm trơn và cú sốc vùng
        x, y = H.kinh.to_numpy() * 85, H.vi.to_numpy() * 111; song = lambda k: np.sqrt(2 / k) * np.cos(2 * np.pi * (x[:, None] * np.cos(g := r.uniform(0, 2 * np.pi, k)) + y[:, None] * np.sin(g)) / r.uniform(1500, 6000, k) + r.uniform(0, 2 * np.pi, k)); S1, S2 = song(10) @ ar(r, 10, T, .7), song(10) @ ar(r, 10, T, .7); hq = n.hq
        nhip = np.cos((NAM - 1993) / 26 * 2 * np.pi); dt1, dt2 = .3 * nhip + .25 * e * ar(r, 1, T, .65)[0], 25 * nhip + 12 * e * ar(r, 1, T, .65)[0]
        # nợ xấu toàn ngân hàng: đúng phương trình 4.1 của Vollmar–Wening, tính lần lượt từng năm trên SỐ ĐÃ LÀM TRÒN
        P = np.array([[self.P30.get((f, z), 0.0) for z in NAM - 1] for f in fips]); nong = np.where(ng, 0, P[hq, t_]); gd = np.zeros((len(H), T)); gd[:, 2002 - N0:] = np.nan_to_num(self.GD[:, 1:21]); u = np.full((len(H), T), 6.0); u[:, 2001 - N0:] = np.where(np.isnan(self.U[:, :21]), 6, self.U[:, :21])
        HS = dict(npl_tre=.42, roa=-.50, von=-.006, tang_no=-.0004, du_phong=.18, gdp=-.003, that_nghiep=.11, cho_vay=-.0017); mu = 1.1 + r.gamma(1.2, .35, N); rieng = .9 * e * lech(r, (N, T), 1.0) + .15 * e * S1[hq, t_]; NX = np.zeros((N, T)); L4_2 = np.column_stack([np.round(L4_1[:, 0] * .94), L4_1[:, :-1]]); A4_2 = np.column_stack([np.round(A4_1[:, 0] * .94), A4_1[:, :-1]]); DP1 = np.column_stack([DP[:, 0, 3], DP[:, :-1, 3]]); kep1 = 0; truoc = 3.0 * L4_2[:, 0] / 100
        for t in range(T):
            yv = mu + dt1[t] + a.vw * nong[:, t] + HS["npl_tre"] * 100 * truoc / L4_2[:, t] + HS["roa"] * 100 * LAI[:, t, 3] / A5[:, t, 3] + HS["von"] * 100 * V1[:, t, 3] / RW[:, t, 3] + HS["tang_no"] * 100 * (L4[:, t] / L4_1[:, t] - 1) + HS["du_phong"] * 100 * DP1[:, t] / L4_2[:, t] + HS["cho_vay"] * 100 * L4_1[:, t] / A4_2[:, t] + HS["gdp"] * gd[hq[:, t], t] + HS["that_nghiep"] * u[hq[:, t], t] + rieng[:, t]
            kep1 += int((yv < 0).sum()); NX[:, t] = np.round(np.clip(yv, 0, None) / 100 * L4_1[:, t]); truoc = NX[:, t]
        NXq = np.round(np.column_stack([NX[:, 0], NX[:, :-1]])[:, :, None] * (1 - b) + NX[:, :, None] * b); NXq[:, :, 3] = NX; P9 = np.floor(.22 * NXq); ORE = np.round(.003 * L * r.gamma(.8, 1.2, (N, T, 1))); P3 = np.round(.009 * L * r.gamma(1.2, 1 / 1.2, (N, T, 1)))
        # vay nông nghiệp
        thuong_mai = n.tm0.copy(); co = thuong_mai & (r.random(N) < .80); doi_lop = n.ds[-60:][n.lop0[n.ds[-60:]] == "SL"][:5]; doi_lop = doi_lop if len(doi_lop) else np.flatnonzero(n.lop0 == "SL")[:5]; lop = np.broadcast_to(n.lop0[:, None, None], (N, T, 4)).copy(); k0 = 2003 - N0; lop[doi_lop, k0, 2:] = "NM"; lop[doi_lop, k0 + 1:] = "NM"; co[doi_lop] = True
        AG = np.where(co[:, None, None], np.round(np.maximum(2500, (r.beta(1.0, 6, N) + .01)[:, None, None] * L * np.array([.95, 1.03, 1.05, .97]) * np.exp(.12 * r.standard_normal((N, T, 1))))), 0); muon = np.flatnonzero(co)[r.permutation(co.sum())[:max(4, N // 40)]]; bat = r.integers(4 * (1992 - N0), 4 * (2012 - N0), len(muon)); q_ = np.arange(4 * T).reshape(T, 4)
        for i, s in zip(muon, bat): AG[i][q_ < s] = 0                                                                                                         # bắt đầu cho vay nông nghiệp giữa chừng
        so0 = np.flatnonzero(co)[r.permutation(co.sum())[:max(3, N // 100)]]; mang = {}; d0 = 0 if a.nam_trong_so == "tre" else 1
        for l in (1, 2):
            for ten, M in (("g", self.G), ("e", self.E)):
                M1 = np.column_stack([np.repeat(M[:, :1], d0 + 1, 1), M])[:, :M.shape[1]] if False else M; w = self.w; yw = w.nam.to_numpy(); yh = yw + d0; yt = yh + l; k = (yh >= self.nn0) & (yh <= self.nn1) & (yt <= N1); o = w.i.to_numpy()[k] * T + yt[k] - N0; v = np.bincount(o, w.wa.to_numpy()[k] * M1[w.hat.to_numpy()[k], yh[k] - self.nn0], N * T); mang[ten, l] = np.where(np.bincount(o, minlength=N * T) > 0, v, np.nan).reshape(N, T)
        h = [mang["g", 1], mang["e", 1], mang["g", 2], mang["e", 2]]; som = NAM <= 2004; tac = np.zeros((N, T)); tb = [np.nanmean(z) for z in h]
        for z, m, b1, b2 in zip(h, tb, a.jio, a.jio_sau): tac += np.where(som, b1, b2) * np.nan_to_num(z - m)
        yn = 330 + (120 * r.gamma(1.2, 1, N))[:, None] + dt2 + tac + e * (95 * lech(r, (N, T), .9) + 12 * S2[hq, t_]); kep2 = int((yn[co] < 0).sum()); yn = np.clip(yn, 0, None); yn[so0] = 0; TA = AG.sum(2); tongnx = np.round(yn / 1e4 * TA); cg = np.round(tongnx[:, :, None] * np.cumsum(AG, 2) / np.where(TA > 0, TA, 1)[:, :, None]); NA_ = np.diff(cg, axis=2, prepend=0); P9A = np.floor(.25 * NA_)
        # bộ cột nào: trước 2001 khoảng 10% báo cột thường, từ 2001 chỉ ngân hàng có văn phòng nước ngoài
        lon = n.co > np.quantile(n.co, .90); song_ = n.song[:, 1995 - N0:2013 - N0].all((1, 2)) & (AG[:, 1995 - N0:2013 - N0] > 0).all((1, 2)) & ~n.ngoai & H.lien.to_numpy()[n.c0]; ung = np.flatnonzero(lon & co); ngoai_nuoc = ung[np.argsort(~song_[ung], kind='stable')][:max(6, N // 60)]; nn = np.zeros((N, T, 4), bool); nn[ngoai_nuoc] = True; lan = ngoai_nuoc[2]; nn[lan][q_ < 4 * (2008 - N0) + 2] = False; thuong = nn | (lon[:, None, None] & (NAM < 2001)[None, :, None]); trong2 = np.zeros((N, T, 4), bool); ds = r.permutation(np.flatnonzero(co))[:5]
        for i in ds: trong2[i, r.integers(5, 25), r.integers(0, 4)] = True
        FOR = np.where(nn, 0.0, np.nan); q30, q15 = ngoai_nuoc[0], ngoai_nuoc[1]; self.cai['du_ngan_hang_de_cai_bay'] = bool(song_[ngoai_nuoc[:3]].all()); k = slice(2003 - N0, 2007 - N0); FOR[q30, k] = np.round(.30 * AG[q30, k]); FOR[q15, k] = np.round(.15 * AG[q15, k])
        song = n.song.copy(); m = r.random((N, T)) < .008; song[m] &= (np.arange(4) != r.integers(0, 4, (N, T))[:, :, None])[m]; self.cai["thieu_quy"] = int(m.sum()); cblr = (r.random(N) < .38)[:, None] & (NAM >= 2020)[None]; cb = np.where(n.co < 6.2, r.random(N) < .96, False).astype(int); mat_so = next(iter(np.flatnonzero((n.lop0 == 'NM') & (H.chu.to_numpy()[n.c0] == 'DE') & (n.nam_doi == 9999) & n.song[:, 2005 - N0].all(1))), -1); hoat = n.song[:, -1, 3]
        ten = [f"NGAN HANG GIA {c}" if c % 7 else f'NGAN HANG "SO {c}", CHI & CON' for c in n.cert]; chu = np.where(n.ngoai, np.where(np.arange(N) % 2 == 0, "PR", "GU"), H.chu.to_numpy()[hq].T).T; so_hat = np.where(ng, np.where(np.arange(N)[:, None] % 2 == 0, 127, 10), np.array([int(f[2:]) for f in fips])[hq]); ten_hat = H.ten.to_numpy(); Vv, Vj, bo_trung = [], [], []
        for t, y in enumerate(NAM):
            if y < 1990: continue
            for q in range(4):
                i = np.flatnonzero(song[:, t, q]); d = f"{y}{QUY[q]}"; g = lambda X: X[i, t, q].astype("int64"); w = lambda X, k=None: chu_so(g(X), k); l = lop[i, t, q]; tm = np.isin(l, ["N", "NM", "SM"]); c = n.cert[i]; as5 = np.round(A5[i, t, q], 6); ln, nx, p9, ore, p3 = g(L), g(NXq), g(P9), g(ORE), g(P3); rw = g(RW); v1 = g(V1); cl = cblr[i, t]; ag, na, p9a, fo = g(AG), g(NA_), g(P9A), FOR[i, t, q]; bn = tm & thuong[i, t, q] & ~trong2[i, t, q]; sm = tm & ~thuong[i, t, q] & ~trong2[i, t, q]; oi = l == 'OI'; khong_ag = (np.isin(l, ['SB', 'SL']) & (y < 2012)) | oi; moi = y >= 2001; s4 = 4 / (q + 1)
                K0, tr = np.zeros(len(i), "int64"), np.ones(len(i), bool); z = lambda: chu_so(K0); het = [""] * len(i); lai = g(LAI); ts = g(A)
                D = dict(ACTIVE=chu_so(hoat[i].astype(int)), ASSET=chu_so(ts), ASSET5=chu_so(as5), AVASSETJ=chu_so(ts - 7), BKCLASS=nhay(l), CB=['' if u_ in ("NC", "OI") else f'"{v}"' for u_, v in zip(l, cb[i])], CBLRIND=chu_so(cl.astype(int)) if y >= 2020 else het, CERT=chu_so(c), CHBAL=chu_so(ts // 20), CITY=nhay(["THI TRAN GIA"] * len(i)), CNTYNUM=chu_so(so_hat[i, t], (i == mat_so) & (2001 <= y <= 2011)),
                         CRAG=chu_so(K0, ~bn), DEP=chu_so(ts * 8 // 10), DRAG=chu_so(K0, ~bn), ELNATR=chu_so(ln // 400), EQ=chu_so(ts // 10), EQTOT=chu_so(ts // 10), ESTYMD=["19070101"] * len(i), ID=nhay(f"{k}_{d}" for k in c), IDT1CER=z(), IDT1RWAJR=chu_so(np.where(cl, 0.0, 100 * v1 / rw)), INSTAG=nhay(np.where(ag > 0, 1, 0)), INSTTYPE=nhay(np.where(tm, "CFR", "SI")), INTINC=chu_so(ts // 15),
                         LNAG=chu_so(ag, khong_ag), LNAGFOR=chu_so(fo), LNATRES=chu_so(g(DP), oi), LNCI=chu_so(ln // 6), LNCON=chu_so(ln // 9), LNLSGR=chu_so(ln), LNLSGR5=chu_so(ln * .97 + .4), LNLSNET=chu_so(ln - g(DP)), LNRE=chu_so(ln // 2), LNREAG=chu_so(ag // 2, khong_ag), MUTUAL=z(), NAAG=chu_so(na - p9a, ~bn), NAAGSM=chu_so(na - p9a, ~sm), NAASSET=chu_so(nx - p9 + 3), NALNLS=chu_so(nx - p9), NAME=nhay(ten[k] for k in i),
                         NAREAG=chu_so(K0, khong_ag | (y < 1991)), NCAG=chu_so(na, ~bn), NCLNLS=chu_so(nx), NCREAG=chu_so(K0, khong_ag | (y < 1991)), NETINC=chu_so(lai, oi), NETINCQ=chu_so(lai // (q + 1)), NIM=chu_so(ts // 28), NPERF=chu_so(nx + ore + 5, oi), NPERFV=chu_so(100 * (nx + ore + 5) / ts), NTAG=chu_so(K0, ~bn), NTLNLS=z(), NTREAG=chu_so(K0, khong_ag | (y < 1991)), OFFDOM=chu_so(K0 + 4), OFFFOR=chu_so(nn[i, t, q].astype(int)), ORE=chu_so(ore, oi), OREAG=chu_so(K0, khong_ag | (y < 1991)), OREOTH=chu_so(ore),
                         P3AG=chu_so(ag // 90, ~bn) if moi else het, P3AGSM=chu_so(ag // 90, ~sm) if moi else het, P3ASSET=chu_so(p3 + 1) if moi else het, P3LNLS=chu_so(p3) if moi else het, P3REAG=chu_so(K0, khong_ag) if moi else het, P9AG=chu_so(p9a, ~bn), P9AGSM=chu_so(p9a, ~sm), P9ASSET=chu_so(p9 + 2), P9LNLS=chu_so(p9), P9REAG=chu_so(K0, khong_ag | (y < 1991)), RBC1AAJ=chu_so(100 * v1 / ts),
                         RBC1RWAJ=chu_so(np.round(100 * v1 / rw, 2), cl | oi), RBCRWAJ=chu_so(np.where(cl, 0.0, 100 * v1 / rw + 1.2)), RBCT1=chu_so(v1), RBCT1C=chu_so(v1) if y >= 2015 else het, RBCT1J=chu_so(v1, oi), REGAGNT=nhay(np.where(l == "N", "OCC", "FDIC")), REPDTE=[f'"{d}"'] * len(i), ROA=chu_so(100 * lai / as5 * s4), ROAQ=chu_so(np.round(100 * lai / as5 * s4, 2)), RSSDID=chu_so(100000 + c * 7), RWAJ=chu_so(np.where(cl, 0, rw), oi), RWAJT=chu_so(np.where(cl, 0, rw)),
                         SC=chu_so(ts // 4), SPECGRP=chu_so(np.where(ag > ln / 4, 2, 4)), STALP=nhay(chu[i, t]), STCNTY=nhay("San Juan" if k else ten_hat[v] for k, v in zip(n.ngoai[i], hq[i, t])), SUBCHAPS=z(), ZIP=chu_so(10000 + c % 80000))
                if d in ("19950630", "20101231"):                                                                                                               # hai dòng bị chép hai lần, y hệt
                    v = [5, 17]; D = {k: list(x) + [x[j] for j in v] for k, x in D.items()}; bo_trung.append(d)
                ghi_csv(str(F / f"fin_{d}_") + "{:05d}.csv", D, a.phan); tong_json(F / f"tong_{d}.json", len(i), f"REPDTE:{d}", c[0])
            k = np.flatnonzero(song[:, t].any(1)); s = song[k, t]; tmq = np.isin(lop[k, t], ["N", "NM", "SM"]) & s; b4 = s.all(1); n4 = s[:, 3]; f = np.where(n.ngoai[k] | ((k == mat_so) & (2001 <= y <= 2011)), "", fips[hq[k, t]])
            if y >= 2000:
                v = k[n4]; d4 = b4[n4]; z = lambda X: X[v, t, 3]; bo_oi = lambda x: np.where(lop[v, t, 3] == 'OI', np.nan, x); o = dict(cert=n.cert[v], nam=y, fips=f[n4], cb=np.where(np.isin(lop[v, t, 3], ['NC', 'OI']), np.nan, cb[v]), bkclass=lop[v, t, 3], stalp=chu[v, t], ts=z(A), ts_bq=z(A5), du_no=z(L), du_phong=bo_oi(z(DP)), lai=bo_oi(z(LAI)), von1=bo_oi(z(V1)), rwa=bo_oi(np.where(cblr[v, t], np.nan, z(RW))), cblr=np.where(y >= 2020, cblr[v, t] * 1.0, np.nan), so_quy=s[n4].sum(1))
                for ten_, X in (("a", NXq), ("b", NXq + ORE), ("c", NXq + ORE + (P3 if y >= 2001 else P3 * np.nan)), ("d", NXq + (P3 if y >= 2001 else P3 * np.nan)), ("f", NXq + ORE + 5)): k_ = bo_oi if ten_ in "bcf" else (lambda x: x); o[f"nx_{ten_}_q4"] = k_(X[v, t, 3]); o[f"nx_{ten_}_tb4"] = k_(np.where(d4, X[v, t].mean(1), np.nan))
                Vv.append(pd.DataFrame(o))
            if y <= 2019:
                j = tmq.any(1); v, s = k[j], tmq[j]; b4 = s.all(1); ag = np.where(s, AG[v, t], 0); bao = np.where(s, ~trong2[v, t], True).all(1); th, smm = (s & thuong[v, t] & ~trong2[v, t]).any(1), (s & ~thuong[v, t] & ~trong2[v, t]).any(1); fo = np.nansum(np.where(s, FOR[v, t], 0), 1); du = b4 & bao; tb4 = ag.mean(1)
                Vj.append(pd.DataFrame(dict(cert=n.cert[v], nam=y, fips=f[j], stalp=chu[v, t], so_quy=s.sum(1), so_quy_nn=(ag > 0).sum(1), co_bao=bao.astype(int), nguon_qh=np.select([th & smm, th, smm], ["lan", "thuong", "SM"], "khong"), du_no_nn_tb4=np.where(b4, tb4, np.nan), nx_tb4=np.where(du, np.where(s, NA_[v, t], 0).mean(1), np.nan), vay_nn_ngoai=np.where(ag.sum(1) > 0, fo / np.where(ag.sum(1) > 0, ag.sum(1), 1), np.nan),
                                                ty_le_cai=np.where(co[v], yn[v, t], np.nan), luon_0=np.isin(v, so0).astype(int), gdd1=mang["g", 1][v, t], edd1=mang["e", 1][v, t], gdd2=mang["g", 2][v, t], edd2=mang["e", 2][v, t])))
        vw = pd.concat(Vv, ignore_index=True); jio = pd.concat(Vj, ignore_index=True); jio = jio[jio.stalp.isin({b_[1] for b_ in BANG} | {"DC"})].reset_index(drop=True); jio["ty_le_bp"] = 1e4 * jio.nx_tb4 / jio.du_no_nn_tb4.where(jio.du_no_nn_tb4 > 0); vw.to_parquet(self.goc / "dap_an/vw_nam.parquet", index=False); jio.to_parquet(self.goc / "dap_an/jio_nam.parquet", index=False)
        self.cai |= {"he_so_kiem_soat_vw": HS, "no_xau_bi_chan_o_0": {"toan_ngan_hang": kep1, "nong_nghiep": kep2}, "doi_tru_so": {int(n.cert[i]): int(n.nam_doi[i]) for i in np.flatnonzero(n.nam_doi < 9999)}, "tiet_kiem_thanh_thuong_mai_quy3_2003": [int(c) for c in n.cert[doi_lop]], "doi_bo_cot_quy3_2008": int(n.cert[lan]),
                     "vay_nuoc_ngoai_30": int(n.cert[q30]), "vay_nuoc_ngoai_15": int(n.cert[q15]), "ngoai_48_bang": [int(c) for c in n.cert[n.ngoai]], "trong_so_hat_2001_2011": int(n.cert[mat_so]) if mat_so >= 0 else None, "nhieu_chi_nhanh_trong_vung_gop": [int(n.cert[i]) for i in n.va], "luon_bao_0": [int(c) for c in n.cert[so0]], "quy_co_dong_chep_hai_lan": sorted(set(bo_trung)), "ngan_hang_quy_khong_bao": [[int(n.cert[i]), int(NAM[t])] for i, t, _ in zip(*np.nonzero(trong2 & song))]}
        ma = {"ASSET": "Total assets", "ASSET5": "TOTAL ASSETS-CAVG5", "BKCLASS": "INSTITUTION CLASS", "CB": "Community Bank", "CBLRIND": "Community Bank Ratio", "CERT": "FDIC Certificate #", "CNTYNUM": "FIPS County Number", "IDT1RWAJR": "TIER 1 RISK-BASED CAPITAL RATIO", "LNAG": "AGRICULTURAL LOANS", "LNAGFOR": "AGRICULTURAL LOANS-FOR", "LNATRES": "ALLOW FOR LOANS LOSS ADJUSTED",
              "LNLSGR": "LOANS AND LEASES-TOTAL", "NAAG": "NONACCRUAL-AGRICULTURAL LNS", "NAAGSM": "NONACCRUAL-AG LNS*SMALL BKS", "NCLNLS": "TOTAL N/C-LOANS & LEASES", "NETINC": "Net income", "NPERF": "NONPERF ASSETS/TOTAL ASSETS", "ORE": "OTHER REAL ESTATE OWNED", "P3LNLS": "30-89 DAYS P/D-LOANS & LEASES", "P9AG": "90+ DAYS P/D-AGRICULTURAL LNS", "P9AGSM": "90+ DAYS P/D-AG LNS*SMALL BKS",
              "RBC1RWAJ": "TIER 1 RBC RATIO-PCA", "RBCT1J": "TIER 1 RBC ADJUSTED LLR - PCA", "ROA": "Return on assets (ROA)", "RWAJ": "RWA-ADJUST-PCA-T1 & CET1 RATIO", "STALP": "FIPS STATE ALPHA CODE"}
        (self.goc / "tho/fdic/tu_dien_risview_properties.yaml").write_text("type: object\nproperties:\n  data:\n    type: object\n    properties:\n" + "".join(f"      {k}:\n" + (f"        type: number\n        title: '{v}'\n        description: |-\n          Dòng tả giả.\n" if v[-1] == "#" else f"        title: {v}\n        description:\n        type: number\n") + f"        x-source-mapping:\n          - file: RISVIEW\n            field: {k}\n" for k, v in sorted(ma.items())), encoding="utf-8")

    def tao(self):
        g = self.goc
        if g.exists() and any(g.iterdir()):
            if not (g / DAU).exists(): sys.exit(f"DỪNG: {g} đang có tệp và không phải thư mục dữ liệu giả do gia_tep.py tạo.")
            import shutil
            for t in ("tho", "nhom", "dap_an", "tam", "ra"): shutil.rmtree(g / t, ignore_errors=True)
        (g / "dap_an").mkdir(parents=True, exist_ok=True); (g / DAU).write_text("Thư mục này do gia_tep.py tạo. Mọi con số đều bịa.\n", encoding="utf-8"); t0 = time.time()
        for ten, f in (("nhiệt", self.nhiet), ("GDP, thất nghiệp, giá", self.kinh_te), ("chi nhánh", self.chi_nhanh), ("báo cáo tài chính", self.bao_cao)): f(); noi(f"xong {ten}, {time.time() - t0:.0f} giây")
        (g / "dap_an/cai_san.json").write_text(json.dumps(self.cai, ensure_ascii=False, indent=1, default=lambda x: x.item() if hasattr(x, "item") else str(x)), encoding="utf-8")
        (g / "moi_truong.sh").write_text("".join(f'export {k}="{v}"\n' for k, v in moi_truong(g).items()), encoding="utf-8"); noi(f"DỮ LIỆU GIẢ ở {g}. Chạy: source '{g}/moi_truong.sh'")


def moi_truong(g):
    g = Path(g).resolve(); return dict(R15_GIA="1", R15_THO=f"{g}/tho", R15_TAM=f"{g}/tam", R15_RA=f"{g}/ra", R15_NHIET_NHOM=f"{g}/nhom/heat_county_year.parquet", R15_TMAX_NGAY=f"{g}/nhom/tmax", R15_SOD_DU_PHONG=f"{g}/nhom/sod_du_phong")


def tham_so(ds=None):
    bon = lambda s: tuple(float(v) for v in s.split(",")); p = argparse.ArgumentParser(description="Sinh tệp thô giả cho r15"); p.add_argument("thu_muc"); p.add_argument("--hat_giong", type=int, default=1); p.add_argument("--hat", type=int, default=600); p.add_argument("--nh", type=int, default=3000)
    p.add_argument("--nam_nhiet", type=lambda s: tuple(int(v) for v in s.split("-")), default=(1988, 2021)); p.add_argument("--vw", type=float, default=.0014); p.add_argument("--jio", type=bon, default=(.017, -.014, .018, .001)); p.add_argument("--jio_sau", type=bon, default=None); p.add_argument("--nhieu", type=float, default=1.)
    p.add_argument("--nam_trong_so", choices=["tre", "truoc"], default="tre"); p.add_argument("--phan", type=int, default=10000); a = p.parse_args(ds); a.jio_sau = a.jio_sau or a.jio
    if a.nam_nhiet[0] > 1988 or a.nam_nhiet[1] < 2019 or a.nam_nhiet[1] > 2024: p.error("--nam_nhiet phải phủ ít nhất 1988–2019 và không quá 2024")
    return a


if __name__ == "__main__":
    a = tham_so(); that = Path.home() / "Downloads/r15_dung_lai_sat"
    if Path(a.thu_muc).resolve() == that.resolve() or (that / "tho").resolve() in [Path(a.thu_muc).resolve(), *Path(a.thu_muc).resolve().parents]: sys.exit("DỪNG: không ghi dữ liệu giả vào thư mục dữ liệu thật.")
    Gia(a.thu_muc, a).tao()
