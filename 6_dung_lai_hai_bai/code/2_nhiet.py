"""2_nhiet.py [prism | noaa] [năm đầu-năm cuối] — nhiệt và mưa theo hạt × năm. Không ghi gì thì làm cả hai phần, mọi năm có tệp.

PHẦN NOAA -> nhiet_nam.parquet (JIO). Nguồn: nClimGrid-Daily, trung bình hạt theo ngày.
1. Đường nhiệt trong ngày: hai nửa sóng sin. Từ Tmin(t) lên Tmax(t) trong 12 giờ đầu, từ Tmax(t) về Tmin(t+1) trong 12 giờ sau. Lấy điểm mỗi 15 phút: 48 + 48 = 96 điểm một ngày.
2. Đếm số khoảng 15 phút ở từng bậc 1°C, bậc k là (k, k+1]. Chia 96 ra số ngày z_k. Cộng theo tháng, rồi theo mùa: m12 = tháng 1–12, m311 = tháng 3–11.
3. Công thức in ở tr. 15 của JIO: DD từ h đến H = tổng theo k = h..H−1 của z_k × (k − h + 1). Theo cách đếm này một điểm nhiệt T được tính là T làm tròn LÊN trừ h.
   gdd_*   : h = 10, H = 30; nhiệt trên 30°C góp đủ 20 (cách hiểu (a) ở mục 3.2 của THIET_KE.md)      edd_* : h = 30, H = 60
   gdd_b_* : như gdd nhưng nhiệt trên 30°C góp 0 (cách hiểu (b))
   gdd_lt_*, edd_lt_* : cùng 96 điểm nhưng cộng thẳng phần vượt ngưỡng, không làm tròn lên bậc.
   Sai lệch do bậc: mỗi điểm trong khoảng 10–30°C được tính dôi từ 0 đến dưới 1, trung bình khoảng 0,5; mỗi ngày dôi không quá 1. Nhiệt là số nguyên độ thì không dôi.
4. Cột _p1: cộng 1°C vào cả Tmin và Tmax rồi tính lại. Cộng 1°C làm mọi điểm nhảy đúng một bậc, nên chỉ cần dời bảng đếm một bậc.
Các trường hợp riêng:
- Tmax < Tmin trong cùng một ngày: giữ nguyên hai số, đường cong đi từ Tmin xuống Tmax rồi về Tmin hôm sau. Có đếm. (Tệp NOAA không có ngày nào như vậy ở bảy năm đã dò.)
- Tmin hôm sau cao hơn Tmax hôm nay: nửa sau đi lên. Không cần xử lý gì.
- Năm nhuận: đủ 366 ngày, không co lại về 365.
- Ngày 31/12: lấy Tmin ngày 1/1 năm sau. Nếu không có tệp năm sau (năm cuối cùng) thì dùng lại Tmin của chính ngày 31/12.
- Ô thiếu ở một ngày có thật (-999.99): cả hạt–năm đó để trống, có đếm. Không lấp.
- Mã bang trong tệp là mã riêng của NOAA. Đổi bằng HAI CHỮ CÁI của bang trong tên hạt; đối chiếu với bảng doc/us-state-codes_ncei-to-fips.csv. Bảng đó ghi ngược tên Indiana và Illinois
  (cột chữ cái và cột mã thì đúng), nên không dùng cột tên. Washington DC nằm dưới mã của Maryland (18511), đổi thành 11001.
- Thành phố Lexington, Virginia (51678) không có trong tệp: chép số của hạt Rockbridge (51163) bao quanh nó, cột ghep = 1.
ngay30, ngay29: số ngày Tmax > 30 và > 29°C, cả năm. ngay30_m311, ngay29_m311: như trên nhưng chỉ tháng 3–11 (thước đo M ở mục V5 của SUA_DOI.md; mùa tháng 1–12 thì M chính là ngay30, ngay29).

PHẦN PRISM -> nhiet_prism.parquet (VW). Nguồn: Tmax ngày theo hạt nhóm đã dựng từ PRISM, 1981–2025. ngay30 phải trùng days_gt30_year của nhóm ở mọi hạt–năm; lệch thì dừng.
Bản đồ đó dùng 9 vùng quy hoạch mới của Connecticut, FDIC dùng 8 hạt cũ. Thêm dòng cho 8 hạt cũ: lấy trung bình Tmax ngày của các vùng mới chiếm phần lớn hạt đó rồi mới đếm ngày, cột ghep = 1.

Chạy tiếp được: mỗi năm ghi một tệp ở tam/nhiet/, kèm dấu của tệp gốc và của phần tính. Dấu khớp thì bỏ qua năm đó."""
import calendar
from chung import *

BUOC = 48                                                         # số khoảng 15 phút trong nửa ngày
PHAN = (1 - np.cos(np.pi * np.arange(BUOC) / BUOC)) / 2; PHAN[[16, 24, 32]] = .25, .5, .75      # đã đi được bao nhiêu phần quãng từ đầu tới cuối nửa ngày, ở phút 0, 15, 30, ...
K0, SO_BAC = -100, 180                                            # các bậc k = -100 ... 79
K = np.arange(K0, K0 + SO_BAC); MUA = {"m12": range(1, 13), "m311": range(3, 12)}
W = {"gdd": np.clip(K - 10 + 1, 0, 20), "edd": np.clip(K - 30 + 1, 0, 30), "gdd_b": np.where(K < 30, np.clip(K - 10 + 1, 0, 20), 0)}


# ------------------------------------------------------------------ phần tính
def dem_bac(tmin, tmax, tmin_sau):
    """Vào: ba ma trận hạt × ngày (°C). Ra: B = số khoảng 15 phút của từng hạt ở từng bậc; L = hạt × 4: tổng phần vượt ngưỡng tính liên tục (GDD, EDD, GDD sau +1, EDD sau +1), đơn vị °C × khoảng."""
    h, n = tmin.shape; B = np.zeros(h * SO_BAC, np.int64); L = np.zeros((h, 4)); goc = (np.arange(h) * SO_BAC - K0)[:, None, None]
    for dau, cuoi in ((tmin, tmax), (tmax, tmin_sau)):
        T = dau[:, :, None] + (cuoi - dau)[:, :, None] * PHAN
        k = np.ceil(T - 1e-9).astype(np.int64) - 1                # bậc k khi k < T <= k + 1; 1e-9 để điểm trùng đúng số nguyên không bị sai số máy đẩy sang bậc trên
        if k.min() < K0 or k.max() + 1 >= K0 + SO_BAC: raise ValueError("nhiệt ngoài khoảng -99 đến 79°C: xem lại đơn vị của tệp")
        B += np.bincount((k + goc).ravel(), minlength=h * SO_BAC)
        for j, (a, b) in enumerate(((10, 30), (30, 60), (9, 29), (29, 59))): L[:, j] += np.clip(T, a, b).sum((1, 2)) - a * T[0].size
    return B.reshape(h, SO_BAC), L


def do_ngay(B, L, nhan):
    """Từ bảng đếm bậc của cả mùa ra các cột, đơn vị độ × ngày."""
    z = B / (2 * BUOC); r = {}
    for t, w in W.items(): r[f"{t}_{nhan}"] = z @ w; r[f"{t}_{nhan}_p1"] = z[:, :-1] @ w[1:]      # cộng 1°C = dời lên một bậc
    for j, t in enumerate((f"gdd_lt_{nhan}", f"edd_lt_{nhan}", f"gdd_lt_{nhan}_p1", f"edd_lt_{nhan}_p1")): r[t] = L[:, j] / (2 * BUOC)
    return r


# ------------------------------------------------------------------ đọc tệp NOAA
def ma_noaa(goc):
    p = goc / "doc/us-state-codes_ncei-to-fips.csv"; b = pd.read_csv(can_tep(p), dtype=str); b.columns = [c.strip() for c in b.columns]
    return dict(zip(b.NCEI_code.str.strip(), b.postal_code.str.strip())), dict(zip(b.postal_code.str.strip(), b.FIPS_code.str.strip()))


def doc_thang(goc, bien, nam, thang, bang):
    """Một tệp tháng -> (mã hạt FIPS, ma trận hạt × ngày). Ngày không có trong tháng bị bỏ; -999.99 ở ngày có thật thành NaN."""
    p = goc / f"{nam}/{bien}-{nam}{thang:02d}-cty-scaled.csv"; x = pd.read_csv(can_tep(p), header=None, dtype={0: str, 1: str, 2: str, 4: str, 5: str}, skipinitialspace=True)
    if x.shape[1] != 37 or not (x[0] == "cty").all() or not (x[5].str.strip().str.lower() == bien).all() or not (x[3] == nam).all() or not (x[4].str.strip().astype(int) == thang).all():
        dung(f"{p.name}: không đúng cấu trúc (cần 37 cột: cty, mã, tên, năm, tháng, biến, 31 ngày)")
    so_bang, chu_fips = bang; chu = x[2].str.split(":").str[0].str.strip(); ma2 = x[1].str[:2]
    fips = np.where(chu == "DC", "11001", chu.map({**chu_fips, "DC": "11"}).fillna("") + x[1].str[2:])
    lech = (ma2.map(so_bang) != chu) & (chu != "DC")
    if lech.any() or (pd.Series(fips).str.len() != 5).any(): dung(f"{p.name}: chữ cái bang trong tên hạt không khớp bảng mã, ví dụ {x[2][lech].head(3).tolist()}")
    if pd.Series(fips).duplicated().any(): dung(f"{p.name}: trùng mã hạt")
    v = x.iloc[:, 6:6 + calendar.monthrange(nam, thang)[1]].to_numpy(float); v[v < -900] = np.nan; return fips, v


def mot_nam(goc, nam, bang):
    """Mọi cột của một năm. Trả thêm số ô thiếu và số ngày Tmax < Tmin."""
    M = {(b, m): doc_thang(goc, b, nam, m, bang) for m in range(1, 13) for b in ("tmin", "tmax", "prcp")}; f0 = M["tmin", 1][0]
    def lay(b, m):
        f, v = M[b, m]
        if len(f) == len(f0) and (f == f0).all(): return v
        return pd.DataFrame(v, index=f).reindex(f0).to_numpy()
    sau = goc / f"{nam + 1}/tmin-{nam + 1}01-cty-scaled.csv"; h = len(f0); thieu = np.zeros(h, bool); so_thieu = nguoc = 0
    Bt, Lt, mua, sn = {}, {}, {}, {}; n30, n29 = {}, {}
    for m in range(1, 13):
        a, b, r = lay("tmin", m), lay("tmax", m), lay("prcp", m)
        if m < 12: s1 = lay("tmin", m + 1)[:, :1]
        elif sau.exists(): f, v = doc_thang(goc, "tmin", nam + 1, 1, bang); s1 = pd.DataFrame(v[:, :1], index=f).reindex(f0).to_numpy()
        else: s1 = a[:, -1:]
        s1 = np.where(np.isnan(s1), a[:, -1:], s1); xau = np.isnan(a) | np.isnan(b) | np.isnan(r); so_thieu += int(xau.sum()); thieu |= xau.any(1); nguoc += int((b < a).sum())
        a, b, r = np.where(np.isnan(a), 0, a), np.where(np.isnan(b), 0, b), np.where(np.isnan(r), 0, r)
        Bt[m], Lt[m] = dem_bac(a, b, np.column_stack([a[:, 1:], s1])); mua[m] = r.sum(1); sn[m] = a.shape[1]; n30[m] = (b > 30).sum(1); n29[m] = (b > 29).sum(1)
    d = {"fips": f0, "nam": np.full(h, nam)}
    for t, th in MUA.items():
        d |= do_ngay(sum(Bt[m] for m in th), sum(Lt[m] for m in th), t); d[f"mua_{t}"] = sum(mua[m] for m in th); d[f"so_ngay_{t}"] = np.full(h, sum(sn[m] for m in th))
    d |= {"ngay30": sum(n30.values()), "ngay29": sum(n29.values()), "ngay30_m311": sum(n30[m] for m in MUA["m311"]), "ngay29_m311": sum(n29[m] for m in MUA["m311"])}; d = pd.DataFrame(d); so = [c for c in d if c not in ("fips", "nam")]; d[so] = d[so].astype(float); d.loc[thieu, so] = np.nan; d["ghep"] = 0
    if LEXINGTON not in set(d.fips) and ROCKBRIDGE in set(d.fips): d = pd.concat([d, d[d.fips == ROCKBRIDGE].assign(fips=LEXINGTON, ghep=1)], ignore_index=True)
    return d, so_thieu, nguoc, sau.exists()


def dau_phan_tinh():
    """Dấu của phần tính: đổi công thức thì dấu đổi, mọi năm được tính lại."""
    import inspect
    return hashlib.sha256("".join(inspect.getsource(f) for f in (dem_bac, do_ngay, doc_thang, mot_nam)).encode() + repr((BUOC, K0, SO_BAC, {k: v.tolist() for k, v in W.items()}, {k: list(v) for k, v in MUA.items()}, LEXINGTON)).encode()).hexdigest()


def noaa(khoang=None):
    goc = duong_dan()["THO"] / "nclimgrid"; can_tep(goc); nam = sorted(int(p.name) for p in goc.iterdir() if p.is_dir() and re.fullmatch(r"\d{4}", p.name))
    if khoang: nam = [y for y in nam if khoang[0] <= y <= khoang[1]]
    if not nam: dung(f"{goc}: không có thư mục năm nào")
    d0 = dau_buoc([goc / "doc/us-state-codes_ncei-to-fips.csv"] + [q for y in [*nam, nam[-1] + 1] for q in (goc / str(y)).glob("*-cty-scaled.csv")], ["2_nhiet.py"])
    if da_xong("2_nhiet_noaa", d0, ["nhiet_nam.parquet"]): return
    bang = ma_noaa(goc); luu = tam() / "nhiet"; luu.mkdir(exist_ok=True); tinh = dau_phan_tinh(); bo_qua = 0; T = []
    for y in nam:
        ds = sorted((goc / str(y)).glob("t*-cty-scaled.csv")) + sorted((goc / str(y)).glob("prcp-*-cty-scaled.csv")) + [q for q in [goc / f"{y + 1}/tmin-{y + 1}01-cty-scaled.csv"] if q.exists()]
        dau = hashlib.sha256((tinh + repr([(q.name, q.stat().st_size, q.stat().st_mtime_ns) for q in ds])).encode()).hexdigest(); p, j = luu / f"nhiet_{y}.parquet", luu / f"nhiet_{y}.json"
        if p.exists() and j.exists() and json.load(open(j)).get("dau") == dau: T.append((y, json.load(open(j)))); bo_qua += 1; continue
        t0 = time.time(); d, th, ng, co_sau = mot_nam(goc, y, bang); q = p.with_name(p.name + ".dang_ghi"); d.to_parquet(q, index=False); os.replace(q, p)
        tt = dict(dau=dau, so_thieu=th, nguoc=ng, co_nam_sau=co_sau); json.dump(tt, open(j, "w")); T.append((y, tt))
        if y % 10 == 0 or y == nam[0]: noi(f"nhiệt NOAA {y}: {len(d):,} hạt, {time.time() - t0:.1f} giây")
    ghi_bang(pd.concat([pd.read_parquet(luu / f"nhiet_{y}.parquet") for y in nam], ignore_index=True), "nhiet_nam")
    ghi_y("2_nhiet_noaa", [("Nhiệt NOAA, các năm", f"{nam[0]}–{nam[-1]}", f"{len(nam)} năm" + (f", {bo_qua} năm dùng lại từ lần chạy trước" if bo_qua else "")),
                      ("Nhiệt NOAA, năm thiếu ở giữa", ", ".join(map(str, sorted(set(range(nam[0], nam[-1] + 1)) - set(nam)))) or "không", ""),
                      ("Nhiệt NOAA, ô thiếu ở ngày có thật", sum(t["so_thieu"] for _, t in T), "hạt–năm có ô thiếu được để trống"),
                      ("Nhiệt NOAA, ngày Tmax < Tmin", sum(t["nguoc"] for _, t in T), "giữ nguyên hai số"),
                      ("Nhiệt NOAA, năm không có Tmin ngày 1/1 năm sau", ", ".join(str(y) for y, t in T if not t["co_nam_sau"]) or "không", "ngày 31/12 dùng lại Tmin của chính ngày đó"),
                      ("Nhiệt NOAA, thành phố Lexington VA", "chép từ hạt Rockbridge", "tệp NOAA không có 51678")]); ghi_xong("2_nhiet_noaa", d0, ["nhiet_nam.parquet"])


# ------------------------------------------------------------------ PRISM
def prism():
    dd = duong_dan(); d0 = dau_buoc([dd["TMAX_NGAY"] / "county_daily_tmax_1981_2025.npy", dd["TMAX_NGAY"] / "weight_counties.csv", dd["NHIET_NHOM"]], ["2_nhiet.py"])
    if da_xong("2_nhiet_prism", d0, ["nhiet_prism.parquet"]): return
    a = np.load(can_tep(dd["TMAX_NGAY"] / "county_daily_tmax_1981_2025.npy"), mmap_mode="r"); f = pd.read_csv(can_tep(dd["TMAX_NGAY"] / "weight_counties.csv"), dtype=str).iloc[:, 0].str.strip().str.zfill(5)
    ngay = pd.date_range("1981-01-01", "2025-12-31")
    if a.shape != (len(ngay), len(f)): dung(f"county_daily_tmax_1981_2025.npy có cỡ {a.shape}, cần ({len(ngay)}, {len(f)}): số ngày × số hạt trong weight_counties.csv")
    vt = {x: i for i, x in enumerate(f)}; them = {c: [vt[v] for v in V] for c, V in CT_CU.items() if c not in vt and all(v in vt for v in V)}; T = []; thieu = 0
    for y in range(1981, 2026):
        i = np.flatnonzero(ngay.year == y); x = np.asarray(a[i[0]:i[-1] + 1], float); m = np.isnan(x).any(0); thieu += int(np.isnan(x).sum())
        T.append(pd.DataFrame({"fips": f, "nam": y, "ngay30": np.where(m, np.nan, (x > 30).sum(0)), "ngay29": np.where(m, np.nan, (x > 29).sum(0)), "ghep": 0}))
        if them: x = np.column_stack([x[:, v].mean(1) for v in them.values()]); T.append(pd.DataFrame({"fips": list(them), "nam": y, "ngay30": (x > 30).sum(0).astype(float), "ngay29": (x > 29).sum(0).astype(float), "ghep": 1}))
    d = pd.concat(T, ignore_index=True)
    n = pd.read_parquet(can_tep(dd["NHIET_NHOM"]), columns=["county_fips", "year", "days_gt30_year"]); n["county_fips"] = n.county_fips.astype(str).str.zfill(5)
    g = d[d.ghep == 0].merge(n, left_on=["fips", "nam"], right_on=["county_fips", "year"], how="outer", indicator=True); lech = (g._merge != "both") | (g.ngay30 != g.days_gt30_year)
    if lech.any(): dung(f"số ngày trên 30°C dựng lại khác days_gt30_year của nhóm ở {int(lech.sum()):,}/{len(g):,} hạt–năm; ví dụ {g[lech][['fips', 'nam', 'county_fips', 'year']].head(3).to_dict('records')}")
    ghi_bang(d, "nhiet_prism")
    ghi_y("2_nhiet_prism", [("PRISM, số ngày trên 30°C so với bảng của nhóm", f"trùng {len(g):,}/{len(g):,} hạt–năm", ""), ("PRISM, ô thiếu", thieu, ""), ("PRISM, hạt cũ của Connecticut được ghép từ vùng mới", len(them), "09001 = 09120 và 09190; 09009 = 09140 và 09170; sáu hạt còn lại lấy một vùng")]); ghi_xong("2_nhiet_prism", d0, ["nhiet_prism.parquet"])


if __name__ == "__main__":
    ts = [a for a in sys.argv[1:]]; kh = next((tuple(int(v) for v in a.split("-")) for a in ts if re.fullmatch(r"\d{4}-\d{4}", a)), None); viec = [a for a in ts if a in ("prism", "noaa")] or ["prism", "noaa"]
    if "prism" in viec: prism()
    if "noaa" in viec: noaa(kh)
