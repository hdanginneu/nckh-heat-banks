"""ban_doc_lap.py — bản viết ĐỘC LẬP của cả gói, để đối chiếu. Không import gì từ các tệp khác của gói; đi thẳng từ tệp gốc tới bảng cuối, từng ngân hàng một, bằng từ điển và vòng lặp.
Chậm nên chỉ dùng trên tệp gốc giả (hoặc khi muốn soát lại trên dữ liệu thật: khoảng vài chục phút, chưa đo).
Dùng: python3 -B ban_doc_lap.py   (đọc các biến R18_*), in chỗ lệch với thư mục R18_RA; mã thoát 0 khi khớp."""
import csv, glob, gzip, json, math, os, statistics, sys, zipfile
from collections import defaultdict
import numpy as np, pandas as pd

E = os.environ
MOI = {"12025": "12086", "46113": "46102", "51515": "51019", "51560": "51005", "51780": "51083", "51123": "51800", "46131": "46071", "29193": "29186", "32025": "32510", "30113": "30031"}
FIPS = "AL01 AK02 AZ04 AR05 CA06 CO08 CT09 DE10 DC11 FL12 GA13 HI15 ID16 IL17 IN18 IA19 KS20 KY21 LA22 ME23 MD24 MA25 MI26 MN27 MS28 MO29 MT30 NE31 NV32 NH33 NJ34 NM35 NY36 NC37 ND38 OH39 OK40 OR41 PA42 RI44 SC45 SD46 TN47 TX48 UT49 VT50 VA51 WA53 WV54 WI55 WY56"
FIPS = {x[:2]: x[2:] for x in FIPS.split()}; LUC_DIA = set(FIPS) - {"AK", "HI"}
CHIN_VUNG = [("New England", "CT ME MA NH RI VT"), ("Middle Atlantic", "NJ NY PA"), ("East North Central", "IL IN MI OH WI"), ("West North Central", "IA KS MN MO NE ND SD"), ("South Atlantic", "DE DC FL GA MD NC SC VA WV"), ("East South Central", "AL KY MS TN"), ("West South Central", "AR LA OK TX"), ("Mountain", "AZ CO ID MT NV NM UT WY"), ("Pacific", "CA OR WA")]
so = lambda s: None if s == "" else float(s)
chia = lambda a, b: a / b if a is not None and b not in (None, 0) else None
log = lambda a: math.log(a) if a is not None and a > 0 else None
tru = lambda a, b: a - b if a is not None and b is not None else None
nhan = lambda k, a: None if a is None else k * a


def bao_cao():
    """{cert: {năm: từ điển}}"""
    N = defaultdict(dict)
    for y in range(1990, 2026):
        for f in sorted(glob.glob(f"{E['R18_THO']}/fdic/tai_chinh/fin_{y}1231_*.csv")):
            for r in csv.DictReader(open(f, encoding="utf-8", newline="")):
                a, b = so(r["LNAG"]), so(r["LNREAG"]); A = None if a is None or b is None else a + b; f5 = FIPS.get(r["STALP"], "") + r["CNTYNUM"].zfill(3) if r["STALP"] in FIPS and r["CNTYNUM"] not in ("", "0") else ""
                qh = so(r["P9AG"]) + so(r["NAAG"]) if r["P9AG"] != "" and r["NAAG"] != "" else so(r["P9AGSM"]) + so(r["NAAGSM"]) if r["P9AGSM"] != "" and r["NAAGSM"] != "" else None; tl = so(r["LNLSGR"])
                N[int(r["CERT"])][y] = dict(rssd=int(r["RSSDID"]), bang=r["STALP"], goc=f5, hat=MOI.get(f5, f5), tm=r["BKCLASS"] in ("N", "SM", "NM"), cb=so(r["CB"]), ts=so(r["ASSET"]), TL=tl, lnag=a, A=A, O=tru(tl, A), bo="thường" if r["P9AG"] != "" and r["NAAG"] != "" else "nhỏ" if r["P9AGSM"] != "" and r["NAAGSM"] != "" else "", nx=so(r["NCLNLS"]), nco=so(r["NTLNLS"]), tk=so(r["CHBAL"]) + so(r["SC"]), von=so(r["EQ"]), qh=qh)
    return N


def chi_nhanh():
    """{(cert, năm 30/6): {hạt gốc: tiền}}"""
    D = defaultdict(lambda: defaultdict(float))
    for y in range(1994, 2024):
        thay = set()
        for f in sorted(glob.glob(f"{E['R18_THO']}/sod/api/sod_{y}_*.csv")):
            for r in csv.DictReader(open(f, encoding="utf-8", newline="")):
                if r["ID"] in thay: continue
                thay.add(r["ID"])
                if float(r["DEPSUMBR"]) > 0: D[int(r["CERT"]), y][r["STCNTYBR"].zfill(5)] += float(r["DEPSUMBR"])
    return D


def khi_hau():
    """Từ Tmax ngày và mưa: bảng năm × hạt cho độ–ngày, phần thêm của +1°C, số ngày trên 30°C, phần thêm của nó, mưa lệch (100 mm), mưa lệch chia độ lệch chuẩn, mưa mm."""
    T = np.load(f"{E['R18_TMAX_NGAY']}/county_daily_tmax_1981_2025.npy").astype(float); F = [x.strip().zfill(5) for x in open(f"{E['R18_TMAX_NGAY']}/weight_counties.csv").read().split()[1:]]; ng = pd.date_range("1981-01-01", "2025-12-31"); ca = lambda X: pd.DataFrame(X, columns=F).groupby(ng.year.to_numpy()).sum()
    N, dN = ca((T > 30).astype(float)), ca((T + 1 > 30).astype(float)) - ca((T > 30).astype(float)); mua = (ng.month > 3) & (ng.month < 10); y = ng.year[mua].to_numpy(); T = T[mua]
    G = pd.DataFrame(np.where(T > 29, T - 29, 0), columns=F).groupby(y).sum(); dG = pd.DataFrame(np.where(T >= 29, 1., np.where(T > 28, T - 28, 0)), columns=F).groupby(y).sum(); P = pd.read_parquet(E["R18_MUA"]).pivot(index="year", columns="county_fips", values="ppt_season"); m = P.loc[1981:1994]; return dict(G=G, dG=dG, N=N, dN=dN, Z=(P - m.mean()) / 100, S=(P - m.mean()) / m.std(), P=P)


def toa_do():
    b = zipfile.ZipFile(E["R18_TIGER"]).read("tl_2024_us_county.dbf"); n = int.from_bytes(b[4:8], "little"); dau = int.from_bytes(b[8:10], "little"); dai = int.from_bytes(b[10:12], "little"); C = []; k = 32
    while b[k] != 0x0D: C.append((b[k:k + 11].strip(b"\0").decode(), b[k + 16])); k += 32
    R = {}
    for i in range(n):
        p = dau + i * dai + 1; d = {}
        for t, w in C: d[t] = b[p:p + w].decode("latin-1").strip(); p += w
        R[d["GEOID"]] = float(d["INTPTLAT"])
    return R


def ngo_dau(hat, y0):
    """({hạt: C}, {hạt: C thấp}, {hạt: C cao}) của ba năm y0…y0 + 2. C chỉ có ở hạt tính được; hai đầu có ở mọi hạt biết cả ngô và đậu tương."""
    f = glob.glob(f"{E['R18_THO']}/nass/qs.crops_*.txt.gz")[0]; x = pd.read_csv(gzip.open(f, "rt", encoding="latin-1"), sep="\t", dtype=str, keep_default_na=False)
    x = x[(x.SOURCE_DESC == "SURVEY") & (x.GROUP_DESC == "FIELD CROPS") & (x.STATISTICCAT_DESC == "AREA PLANTED") & (x.PRODN_PRACTICE_DESC == "ALL PRODUCTION PRACTICES") & (x.UNIT_DESC == "ACRES") & (x.COMMODITY_DESC != "HAY & HAYLAGE")]; x["f"] = [MOI.get(a + b, a + b) if b else "" for a, b in zip(x.STATE_FIPS_CODE, x.COUNTY_ANSI)]; khu = x[x.f != ""].groupby("f").ASD_CODE.agg(lambda s: s.value_counts().index[0]).to_dict()
    x["v"] = pd.to_numeric(x.VALUE.str.replace(",", ""), errors="coerce"); x["y"] = x.YEAR.astype(int); x = x[x.y.between(y0, y0 + 2)]; giu = []
    for _, g in x.groupby(["AGG_LEVEL_DESC", "COMMODITY_DESC", "STATE_FIPS_CODE", "ASD_CODE", "f", "y"]): t = g[g.CLASS_DESC == "ALL CLASSES"]; giu.append(t if len(t) else g)
    x = pd.concat(giu); S = defaultdict(lambda: dict(khu=defaultdict(lambda: dict(ten={}, gop=None, tong=None)), bang=None))      # sổ của từng cây × bang × năm
    for r in x.itertuples():
        q = S[r.COMMODITY_DESC, r.STATE_FIPS_CODE, r.y]
        if r.AGG_LEVEL_DESC == "STATE": q["bang"] = r.v
        elif r.AGG_LEVEL_DESC == "AGRICULTURAL DISTRICT": q["khu"][r.ASD_CODE]["tong"] = r.v
        elif r.f: k = q["khu"][r.ASD_CODE]["ten"]; k[r.f] = k.get(r.f, 0) + r.v
        else: q["khu"][r.ASD_CODE]["gop"] = r.v
    cay_hat = {c for (c, *_), q in S.items() if any(k["ten"] or k["gop"] is not None for k in q["khu"].values())} | {"CORN", "SOYBEANS"}

    def giau(c, f5, y):
        """(diện tích có số, nhiều nhất bao nhiêu bị giấu, chỉ có số bang)"""
        if (c, f5[:2], y) not in S: return 0., 0., False
        q = S[c, f5[:2], y]; K = q["khu"]
        if not K: return 0., q["bang"], True
        if khu[f5] in K:
            k = K[khu[f5]]
            if f5 in k["ten"]: return (k["ten"][f5], 0., False) if k["ten"][f5] == k["ten"][f5] else (0., math.inf, False)
            if k["gop"] is not None: return 0., k["gop"], False
            if k["tong"] is None: return 0., K["98"]["tong"] if "98" in K else math.inf, False
            d = abs(k["tong"] - sum(v for v in k["ten"].values() if v == v)); return 0., 0. if d <= 100 * (len(k["ten"]) + 1) else d, False
        if "98" in K: return 0., K["98"]["tong"], False
        t = [k["tong"] for k in K.values() if k["tong"] is not None]; d = abs(q["bang"] - sum(t)) if t and q["bang"] is not None else math.inf; return 0., 0. if d <= 100 * (len(t) + 1) else d, False
    chi = {}                                                                          # tỷ phần của các cây khác chỉ có số bang
    for (c, s, y), q in S.items():
        if q["bang"] is not None: m = chi.setdefault((s, y), [0., 0.]); m[1] += q["bang"]; m[0] += q["bang"] if not q["khu"] and c not in ("CORN", "SOYBEANS") else 0.
    R, TH, CA = {}, {}, {}
    for f5 in hat:
        if f5 not in khu: continue
        duoc, biet = [], []
        for y in range(y0, y0 + 3):
            g = {c: giau(c, f5, y) for c in cay_hat}; nd = [g["CORN"], g["SOYBEANS"]]; T = sum(v[0] for v in g.values())
            if any(v[1] > 0 or v[2] for v in nd) or T == 0: continue
            tu = nd[0][0] + nd[1][0]; an = sum(v[1] for c, v in g.items() if not v[2]); p = (tu / (T + an), tu / T); biet.append(p); m = chi.get((f5[:2], y), (0., 1.))
            if p[1] - p[0] <= .1 + 1e-12 and an < math.inf and m[0] / m[1] <= .05 + 1e-12: duoc.append(p)
        if duoc: R[f5] = sum(p + q for p, q in duoc) / 2 / len(duoc)
        if biet: q = duoc or biet; TH[f5], CA[f5] = (sum(p[k] for p in q) / len(q) for k in (0, 1))
    return R, TH, CA


def dung_duoc(b): return b is not None and b["tm"] and b["A"] is not None and b["TL"] > 0 and b["ts"] > 0


def nen(bc, moc, tv, vi_do):
    q = next(([y, y + 1, y + 2] for y in range(moc, 2024) if all(dung_duoc(bc.get(y + k)) for k in range(3))), None)
    if q is None: return None
    tb = lambda f: sum(f(y) for y in q) / 3
    return dict(FS=tb(lambda y: bc[y]["A"] / bc[y]["TL"]), quy_mo_nen=tb(lambda y: math.log(bc[y]["ts"]) - tv[y]), thanh_khoan_nen=tb(lambda y: bc[y]["tk"] / bc[y]["ts"]), von_nen=tb(lambda y: bc[y]["von"] / bc[y]["ts"]), vi_do=vi_do.get(bc[q[2]]["hat"]), nen_nam_dau=q[0], nen_nam_cuoi=q[2], A_nen=tb(lambda y: bc[y]["A"]))


BON = (("z_quy_mo", "quy_mo_nen"), ("z_thanh_khoan", "thanh_khoan_nen"), ("z_vi_do", "vi_do"), ("z_von", "von_nen"))


def dung():
    N, S = bao_cao(), chi_nhanh(); K = khi_hau(); co_nhiet = set(K["G"].columns); vd = {k: v for k, v in toa_do().items() if k in co_nhiet}; (C, CT, CK), (C97, *_), (C06, *_) = (ngo_dau(sorted(co_nhiet), y) for y in (1991, 1997, 2006)); vung = {b: v for v, s in CHIN_VUNG for b in s.split()}
    tv = {y: statistics.median(math.log(b[y]["ts"]) for b in N.values() if y in b and b[y]["tm"] and b[y]["cb"] == 1 and b[y]["bang"] in LUC_DIA) for y in range(1990, 2026)}; R, WW, NS, GOC = [], [], {1997: {}, 2006: {}}, {1991: {}, 1997: {}, 2006: {}}; hai = {}

    def dia_ban(cert, y):
        """Tiền gửi 30/6 năm y: (mọi hạt gốc, trọng số ở hạt có nhiệt, tổng, phần ghép được)."""
        tien = S.get((cert, y), {}); w = defaultdict(float)
        for f, v in tien.items():
            if MOI.get(f, f) in co_nhiet: w[MOI.get(f, f)] += v
        gh = sum(w.values()); return tien, {f: v / gh for f, v in w.items()}, sum(tien.values()), gh

    def du_t1(cert, n, t):
        """Đủ điều kiện vào mẫu năm t theo thông tin năm t−1."""
        b = N[cert].get(t - 1); tien, w, tong, gh = dia_ban(cert, t - 1); return bool(b and n and b["tm"] and b["cb"] == 1 and b["bang"] in LUC_DIA and b["bang"] != "CT" and not any(f[:2] == "09" for f in tien) and n["nen_nam_cuoi"] < t - 1 and n["vi_do"] is not None and w and b["A"] is not None and b["TL"] > 0)
    for cert in sorted(N):
        bc = N[cert]; n1, n2, n97, n06 = (nen(bc, m, tv, vd) for m in (1991, 1992, 1997, 2006)); c_dau = None
        for m, n in ((1997, n97), (2006, n06)): NS[m][cert] = n
        for m, n in ((1991, n1), (1997, n97), (2006, n06)):
            if n and n["nen_nam_dau"] == m and du_t1(cert, n, m + 4): GOC[m][cert] = n
        for t in range(1995, 2025):
            if t not in bc: continue
            a, b = bc[t], bc.get(t - 1); hq = b or a
            if not (a["tm"] or (b and b["tm"])) or hq["bang"] not in LUC_DIA: continue
            b = b or dict.fromkeys(a); r = dict(cert=cert, rssdid=a["rssd"], year=t, hq_state=hq["bang"], hq_fips=hq["hat"], division=vung[hq["bang"]], cb_l1=b["cb"]); r.update({k: a[k] for k in ("A", "O", "TL")}); r.update({f"{k}_l1": b[k] for k in ("A", "O", "TL")})
            r["SHR"], r["SHR_l1"] = nhan(100, chia(a["A"], a["TL"])), nhan(100, chia(b["A"], b["TL"])); r["DSHR"] = tru(r["SHR"], r["SHR_l1"]); r["DLA"], r["DLO"] = (nhan(100, tru(log(a[k]), log(b[k]))) for k in ("A", "O")); r["DLR"] = tru(r["DLA"], r["DLO"])
            r["bo_cot"], r["tp_sxnn_l1"] = a["bo"], chia(b["lnag"], b["TL"]); r["trang_thai_A"] = "thieu" if a["A"] is None or b["A"] is None else f"{'duong' if b['A'] else '0'}-{'duong' if a['A'] else '0'}"
            r["NPL_tong"], r["NCO"], r["NPL_nn"] = nhan(1e4, chia(a["nx"], b["TL"])), nhan(1e4, chia(a["nco"], b["TL"])), nhan(1e4, chia(a["qh"], b["lnag"])); r["log_ts_l1"], r["thanh_khoan_l1"], r["du_no_ts_l1"], r["von_l1"] = log(b["ts"]), chia(b["tk"], b["ts"]), chia(b["TL"], b["ts"]), chia(b["von"], b["ts"])
            r.update(n1 or {}); r["FS_9294"] = n2 and n2["FS"]; g = [bc.get(t - k) for k in (4, 3, 2)]; r["FS_t4_t2"] = sum(q["A"] / q["TL"] for q in g) / 3 if all(dung_duoc(q) for q in g) else None; tien, w, tong, gh = dia_ban(cert, t - 1)
            if w: r["mua_z"], r["mua_z2"], r["mua_sd"], r["mua_sd2"] = (sum(v * K[X].at[t, f] ** p for f, v in w.items()) for X, p in (("Z", 1), ("Z", 2), ("S", 1), ("S", 2)))
            if not (b["ts"] is not None or b["tm"]): ld = 0
            elif not b["tm"]: ld = 1
            elif b["cb"] != 1: ld = 2
            elif hq["bang"] == "CT" or any(f[:2] == "09" for f in tien): ld = 3
            elif n1 is None or n1["nen_nam_cuoi"] >= t - 1: ld = 4
            elif n1["vi_do"] is None: ld = 5
            elif tong == 0: ld = 6
            elif not w: ld = 7
            elif None in (a["A"], b["A"]): ld = 8
            elif not (a["TL"] > 0 and b["TL"] > 0): ld = 9
            else: ld = None
            r["ld"] = ld; r["khong_ghep"] = 1 - gh / tong if tong else None; r["du_t1"] = du_t1(cert, n1, t); R.append(r); WW.append(w)
            for n, y0, CC in ((None, 0, C), (n97, 2001, C97), (n06, 2010, C06)):
                if ld is not None or (n is None and (y0 or c_dau is not None)) or (n is not None and ("c2" in n or t < max(y0, n["nen_nam_cuoi"] + 2))): continue
                p = [(v / tong, CC[MOI.get(f, f)]) for f, v in tien.items() if MOI.get(f, f) in CC]; ch = sum(q for q, _ in p); kq = (sum(q * c for q, c in p) / ch if ch else None, ch)
                if n is None:
                    c_dau = kq; p = [(v / tong, CT[MOI.get(f, f)], CK[MOI.get(f, f)]) for f, v in tien.items() if MOI.get(f, f) in CT]; ch = sum(q[0] for q in p); hai[cert] = (sum(q[0] * q[1] for q in p) / ch if ch else None, sum(q[0] * q[2] for q in p) / ch if ch else None, ch)
                else: n["c2"] = kq
        for r in R[::-1]:
            if r["cert"] != cert: break
            r["C0"], r["C0_chac"] = c_dau or (None, None); r["C0_thap"], r["C0_cao"], r["C0_hai_dau_chac"] = hai.get(cert, (None, None, None))
    B = pd.DataFrame(R); X = {m: pd.DataFrame([dict(cert=k, **{a: b for a, b in v.items() if a != "c2"}, vao_tu=max(y0, v["nen_nam_cuoi"] + 2), C0=v.get("c2", (None, None))[0], C0_chac=v.get("c2", (None, None))[1]) for k, v in NS[m].items() if v]) for m, y0 in ((1997, 2001), (2006, 2010))}
    for m, Y in ((1991, B), (1997, X[1997]), (2006, X[2006])):
        for z, v in BON: g = [n[v] for n in GOC[m].values()]; Y[z] = (Y[v].astype(float) - statistics.mean(g)) / statistics.stdev(g)
    dv = {}
    for ten, k in (("do_ngay_1C", "dG"), ("ngay_gt30_1C", "dN")):
        tu = mau = 0.
        for cert, n in GOC[1991].items(): u = sum(v * K[k].loc[1981:1994, f].mean() for f, v in dia_ban(cert, 1994)[1].items()); tu += n["A_nen"] * u; mau += n["A_nen"]
        dv[ten] = tu / mau
    return B, X, WW, K, dv, (C, C97, C06, CT, CK), N, GOC


def so_sanh():
    """Danh sách (mục, lệch lớn nhất, đạt)."""
    import scipy.sparse as sp
    B, NS2, WW, KH, dv, CC, N, GOC = dung(); G, Z = KH["G"], KH["Z"]; ra = E["R18_RA"]; b = pd.read_parquet(f"{ra}/bang30.parquet"); H = pd.read_csv(f"{ra}/hat.csv", dtype={"fips": str}); W = sp.load_npz(f"{ra}/W30.npz").tocsr(); g = np.load(f"{ra}/G30.npz"); P = pd.read_parquet(f"{ra}/co_phu.parquet"); K = []

    def lech(ten, x, y, nguong=1e-9):
        x, y = np.asarray(pd.Series(x).astype(float)), np.asarray(pd.Series(y).astype(float))
        if x.shape != y.shape: K.append((ten, np.inf, False)); return
        tr = np.isnan(x) != np.isnan(y); d = np.nanmax(np.abs(x - y) / np.maximum(1, np.abs(y))) if (~np.isnan(x) & ~np.isnan(y)).any() else 0.; K.append((ten + (f" (lệch ô trống: {int(tr.sum())})" if tr.any() else ""), float(d), bool(not tr.any() and d <= nguong)))
    K.append((f"khoá và số dòng ({len(b)})", 0., len(B) == len(b) and (B.cert.to_numpy() == b.cert.to_numpy()).all() and (B.year.to_numpy() == b.year.to_numpy()).all()))
    if not K[0][2]: return K
    LD = ["không có báo cáo cuối năm t−1", "năm t−1 không phải ngân hàng thương mại", "năm t−1 không phải ngân hàng cộng đồng", "Connecticut", "chưa đủ ba báo cáo nền trước năm t−1", "thiếu biến nền", "không có tiền gửi chi nhánh ngày 30/6 năm t−1", "tiền gửi không ghép được với hạt nào có nhiệt và mưa", "thiếu vay nông nghiệp hoặc tổng dư nợ ở t hay t−1", "tổng dư nợ không dương ở t hay t−1"]
    K.append(("lý do loại, từng dòng", 0., bool((B.ld.map(lambda v: "" if v != v else LD[int(v)]).to_numpy() == b.ly_do_loai.to_numpy()).all()))); K.append(("vào mẫu", 0., bool((B.ld.isna().astype(int).to_numpy() == b.vao_mau.to_numpy()).all())))
    for c in ("hq_state", "hq_fips", "division", "trang_thai_A"): K.append((c, 0., bool((B[c].to_numpy() == b[c].to_numpy()).all())))
    for c in b.columns:
        if c not in ("cert", "year", "hq_state", "hq_fips", "division", "trang_thai_A", "ly_do_loai", "vao_mau"): lech(c, B[c], b[c])
    vt = {f: i for i, f in enumerate(H.fips)}; D = W.tolil(); cho = sp.lil_matrix(W.shape)
    for i, w in enumerate(WW):
        for f, v in w.items(): cho[i, vt[f]] = v
    K.append(("W30", float(abs(D.tocsr() - cho.tocsr()).max()), abs(D.tocsr() - cho.tocsr()).max() < 1e-12)); lech("G30: G", g["G"].ravel(), G[H.fips].to_numpy().T.ravel(), 1e-8); lech("G30: mua_z", g["mua_z"].ravel(), Z[H.fips].to_numpy().T.ravel(), 1e-8); lech("G30: N30", g["N30"].ravel(), KH["N"][H.fips].to_numpy().T.ravel()); lech("G30: mua_mm", g["mua_mm"].ravel(), KH["P"][H.fips].to_numpy().T.ravel(), 1e-8)
    J = lambda t: json.load(open(f"{ra}/{t}", encoding="utf-8")); DV = J("don_vi.json"); [lech(f"don_vi.json: {k}", [DV[k]], [dv[k]]) for k in dv]; lech("phần tiền gửi không ghép được", P.tp_khong_ghep, B.khong_ghep); [lech(f"co_phu: {c}", P[c], B[c]) for c in ("mua_sd", "mua_sd2", "C0_thap", "C0_cao", "C0_hai_dau_chac", "tp_sxnn_l1")]; K.append(("co_phu: bộ cột nợ xấu vay nông nghiệp", 0., bool((B.bo_cot.to_numpy() == P.bo_cot_nn.to_numpy()).all()))); K.append(("nhóm gốc: số ngân hàng của ba bản nền", 0., [J("hang_so.json")["bien_nen"][str(m)]["so_ngan_hang"] for m in (1991, 1997, 2006)] == [len(GOC[m]) for m in (1991, 1997, 2006)]))
    for m, tep in ((1997, "nen_tu_2001"), (2006, "nen_nua_sau")): n, v = pd.read_parquet(f"{ra}/{tep}.parquet"), NS2[m].sort_values("cert"); K.append((f"{tep}: khoá", 0., v.cert.tolist() == n.cert.tolist())); [lech(f"{tep}: {c}", v[c], n[c]) for c in n.columns if c != "cert"]
    q = pd.read_csv(f"{ra}/ngo_dau_hat.csv", dtype={"fips": str}); [lech(f"ngô–đậu tương của hạt: {c}", q.fips.map(x), q[c]) for c, x in zip(("C", "C_9799", "C_0608", "C_thap", "C_cao"), CC)]
    h = pd.read_csv(f"{ra}/hang_so_hat.csv", dtype={"fips": str}).set_index("fips"); [lech(f"hang_so_hat: {c}", h[c], KH[k].loc[1981:1994].agg(f)[h.index]) for c, k, f in (("G_tb", "G", "mean"), ("G_sd", "G", "std"), ("N30_tb", "N", "mean"), ("mua_tb_mm", "P", "mean"), ("mua_sd_mm", "P", "std"))]
    M = pd.read_parquet(f"{ra}/muc_nam.parquet"); D5 = pd.read_parquet(f"{ra}/de_danh_2025.parquet"); lay = lambda t, k: [N[c][y][k] for c, y in zip(t.cert, t.year)]; [lech(f"muc_nam: {c}", M[c], lay(M, k)) for c, k in (("TL", "TL"), ("no_xau", "nx"), ("xoa_no_rong", "nco"), ("tai_san", "ts"), ("von", "von"))]; x = M[M.year < 2025]; lech("muc_nam: A tới 2024", x.A, lay(x, "A")); lech("de_danh_2025: A", D5.A, lay(D5, "A")); K.append(("muc_nam để trống A năm 2025, de_danh_2025 chỉ có năm 2025", 0., bool(M[M.year == 2025][["A", "O", "LNAG", "LNREAG"]].isna().all().all() and (D5.year == 2025).all() and len(D5) == (M.year == 2025).sum())))
    t = pd.read_csv(f"{ra}/kiem/1_mat_o_nam_t.csv"); t = t[t.nam != "cả kỳ"].set_index(t.nam[t.nam != "cả kỳ"].astype(int)); K.append(("số ngân hàng đủ điều kiện theo t−1 mà vào được mẫu, từng năm", 0., bool((B[B.ld.isna()].groupby("year").size() == t.vao_mau).all() and B[B.ld.isna()].du_t1.all() and (B[B.du_t1].groupby("year").size() == t.du_dieu_kien_t1 - t.khong_con_bao_cao_t).all())))
    return K


if __name__ == "__main__":
    K = so_sanh(); [print(f"{'khớp ' if d else 'LỆCH '} {t}: {l:.1e}") for t, l, d in K]; sys.exit(0 if all(d for *_, d in K) else 1)
