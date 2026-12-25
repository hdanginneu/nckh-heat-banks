"""gia_tho.py — sinh TỆP GỐC GIẢ cho r18: đúng tên tệp, cột, dấu nháy, ô trống như tệp thật; mọi con số đều bịa. Không đọc dữ liệu thật.

  python3 -B gia_tho.py THƯ_MỤC [--hat_giong 1] [--nh 420] [--hat_moi_bang 7]
  source THƯ_MỤC/moi_truong.sh && bash ../chay.sh

Trong THƯ_MỤC: tho/ (fdic, sod, nass), nhom/ (nhiệt, mưa, Tmax ngày, bản đồ hạt, hai bảng cũ), dap_an.json (lý do phải ra ở từng bẫy, ghi tay), LA_DU_LIEU_GIA.txt.
Bẫy, mỗi bẫy một ngân hàng có CERT từ 90001: xem hàm bay()."""
import argparse, gzip, io, json, struct, zipfile
from pathlib import Path
import numpy as np, pandas as pd

COT_FDIC = "ACTIVE ASSET ASSET5 AVASSETJ BKCLASS CB CBLRIND CERT CHBAL CITY CNTYNUM CRAG DEP DRAG ELNATR EQ EQTOT ESTYMD ID IDT1CER IDT1RWAJR INSTAG INSTTYPE INTINC LNAG LNAGFOR LNATRES LNCI LNCON LNLSGR LNLSGR5 LNLSNET LNRE LNREAG MUTUAL NAAG NAAGSM NAASSET NALNLS NAME NAREAG NCAG NCLNLS NCREAG NETINC NETINCQ NIM NPERF NPERFV NTAG NTLNLS NTREAG OFFDOM OFFFOR ORE OREAG OREOTH P3AG P3AGSM P3ASSET P3LNLS P3REAG P9AG P9AGSM P9ASSET P9LNLS P9REAG RBC1AAJ RBC1RWAJ RBCRWAJ RBCT1 RBCT1C RBCT1J REGAGNT REPDTE ROA ROAQ RSSDID RWAJ RWAJT SC SPECGRP STALP STCNTY SUBCHAPS ZIP".split()
TIEU_DE = {"CERT": "'FDIC Certificate #'", "RSSDID": "FEDERAL RESERVE ID NUMBER", "STALP": "FIPS STATE ALPHA CODE", "CNTYNUM": "FIPS County Number", "BKCLASS": "INSTITUTION CLASS", "CB": "Community Bank", "ASSET": "Total assets", "LNLSGR": "LOANS AND LEASES-TOTAL", "LNAG": "AGRICULTURAL LOANS", "LNREAG": "RE AGRICULTURAL",
           "NCLNLS": "TOTAL N/C-LOANS & LEASES", "NTLNLS": "TOTAL LN&LS NET CHARGE-OFFS", "EQ": "Equity capital", "CHBAL": "CASH & DUE FROM DEPOSITORY INST", "SC": "SECURITIES", "P9AG": "90+ DAYS P/D-AGRICULTURAL LNS", "NAAG": "NONACCRUAL-AGRICULTURAL LNS", "P9AGSM": "90+ DAYS P/D-AG LNS*SMALL BKS", "NAAGSM": "NONACCRUAL-AG LNS*SMALL BKS"}
COT_NASS = ["SOURCE_DESC", "SECTOR_DESC", "GROUP_DESC", "COMMODITY_DESC", "CLASS_DESC", "PRODN_PRACTICE_DESC", "UTIL_PRACTICE_DESC", "STATISTICCAT_DESC", "UNIT_DESC", "SHORT_DESC", "DOMAIN_DESC", "DOMAINCAT_DESC", "AGG_LEVEL_DESC", "STATE_ANSI", "STATE_FIPS_CODE", "STATE_ALPHA", "STATE_NAME", "ASD_CODE", "ASD_DESC", "COUNTY_ANSI", "COUNTY_CODE", "COUNTY_NAME", "REGION_DESC", "ZIP_5", "WATERSHED_CODE", "WATERSHED_DESC", "CONGR_DISTRICT_CODE", "COUNTRY_CODE", "COUNTRY_NAME", "LOCATION_DESC", "YEAR", "FREQ_DESC", "BEGIN_CODE", "END_CODE", "REFERENCE_PERIOD_DESC", "WEEK_ENDING", "LOAD_TIME", "VALUE", "CV_%"]
B48 = dict(AL=("01", 33, -87), AZ=("04", 34, -112), AR=("05", 35, -92), CA=("06", 37, -120), CO=("08", 39, -105), DE=("10", 39, -75), DC=("11", 38.9, -77), FL=("12", 28, -82), GA=("13", 33, -83), ID=("16", 44, -114), IL=("17", 40, -89), IN=("18", 40, -86), IA=("19", 42, -93), KS=("20", 38, -98), KY=("21", 37, -85), LA=("22", 31, -92),
           ME=("23", 45, -69), MD=("24", 39, -77), MA=("25", 42, -72), MI=("26", 44, -85), MN=("27", 46, -94), MS=("28", 33, -90), MO=("29", 38, -92), MT=("30", 47, -110), NE=("31", 41, -99), NV=("32", 39, -117), NH=("33", 43.5, -71.5), NJ=("34", 40, -74.5), NM=("35", 34, -106), NY=("36", 43, -75), NC=("37", 35, -79), ND=("38", 47, -100),
           OH=("39", 40, -83), OK=("40", 35, -97), OR=("41", 44, -121), PA=("42", 41, -78), RI=("44", 41.7, -71.5), SC=("45", 34, -81), SD=("46", 44, -100), TN=("47", 36, -86), TX=("48", 31, -99), UT=("49", 39, -112), VT=("50", 44, -73), VA=("51", 37, -78), WA=("53", 47, -120), WV=("54", 39, -80), WI=("55", 44, -90), WY=("56", 43, -107), CT=("09", 41.6, -72.7))
RIENG = ["08014", "08013", "12086", "46102", "46071", "51019", "51005", "51083", "51800", "30031", "29186", "32510"]; CT_MOI = [f"09{k}0" for k in range(11, 20)]
MA_BO = ("12025", "46113", "51515", "51560", "51780", "51123", "46131", "29193", "32025", "30113")                    # mã cũ: không được có trong bảng nhiệt giả
NAM_BC, NAM_SOD = range(1990, 2026), range(1994, 2025);                # có thêm tệp chi nhánh 2024 làm bẫy: gói không được đọc
NAM_USDA = [*range(1989, 2001), *range(2005, 2010)]


# ================================================================== hạt, thời tiết
def lap_hat(r, so):
    D = []
    for b, (f, vi, kinh) in B48.items():
        co = CT_MOI if b == "CT" else (["11001"] if b == "DC" else sorted({f"{f}{2 * i + 1:03d}" for i in range(so)} | {k for k in RIENG if k[:2] == f}))
        D += [(k, b, vi + r.normal(0, .8), kinh + r.normal(0, 1)) for k in co if k not in MA_BO]
    return pd.DataFrame(D, columns=["fips", "bang", "vi", "kinh"]).sort_values("fips", ignore_index=True)


def thoi_tiet(r, H, goc):
    ng = pd.date_range("1981-01-01", "2025-12-31"); y, doy, n = ng.year.to_numpy() - 1981, ng.dayofyear.to_numpy(), len(H); he = np.clip(np.cos(2 * np.pi * (doy - 200) / 365.25), -1, 1); e = r.standard_normal(45); nam = np.empty(45); nam[0] = e[0]
    for t in range(1, 45): nam[t] = .3 * nam[t - 1] + .95 * e[t]
    rieng = r.standard_normal((45, n)) * .8; ngay = r.standard_normal(len(ng)) * 2.2; T = np.empty((len(ng), n), np.float32)
    for i in range(n): T[:, i] = 25 - .75 * (H.vi[i] - 30) + 12.5 * he + 1.1 * nam[y] + rieng[y, i] + ngay + 2 * r.standard_normal(len(ng))
    p = goc / "nhom/tmax"; p.mkdir(parents=True, exist_ok=True); tr = r.permutation(n); np.save(p / "county_daily_tmax_1981_2025.npy", T[:, tr]); H.fips.iloc[tr].to_frame("county_fips").to_csv(p / "weight_counties.csv", index=False)      # thứ tự cột không phải thứ tự mã
    m = ng.month.to_numpy(); D = []; mu = np.clip(r.normal(550, 120, n), 150, None)
    for k in range(45):
        j = (y == k) & (m >= 4) & (m <= 9); g = np.where(T[j].astype(float) > 29, T[j].astype(float) - 29, 0).sum(0); mua = np.clip(mu * (1 - .1 * nam[k]) + r.normal(0, 90, n), 20, None)
        D.append(pd.DataFrame(dict(county_fips=H.fips, year=1981 + k, gdd_ex29=g, days_gt30_year=(T[y == k] > 30).sum(0), ppt_season=mua)))
    D = pd.concat(D, ignore_index=True); D[["county_fips", "year", "gdd_ex29", "days_gt30_year"]].to_parquet(goc / "nhom/heat_county_year.parquet", index=False); a = D[D.year <= 2004].groupby("county_fips").ppt_season.agg(["mean", "std"]); D["ppt_season_z"] = (D.ppt_season - D.county_fips.map(a["mean"])) / D.county_fips.map(a["std"])
    D[["county_fips", "year", "ppt_season", "ppt_season_z"]].to_parquet(goc / "nhom/ppt_county_year.parquet", index=False)


def ban_do(H, goc):
    """Tệp zip có dbf đúng khuôn của Cục Điều tra Dân số; thêm hạt ngoài 48 bang."""
    F = [("STATEFP", 2), ("COUNTYFP", 3), ("GEOID", 5), ("NAME", 100), ("INTPTLAT", 11), ("INTPTLON", 12)]; R = [(k[:2], k[2:], k, f"Hat {k}", f"{v:+011.7f}", f"{q:+012.7f}") for k, v, q in [*zip(H.fips, H.vi, H.kinh), ("72001", 18.2, -66.7), ("02020", 61.2, -149.9)]]
    dai = 1 + sum(n for _, n in F); b = io.BytesIO(); b.write(struct.pack("<BBBBIHH20x", 3, 124, 9, 1, len(R), 32 + 32 * len(F) + 1, dai))
    for t, n in F: b.write(struct.pack("<11sc4xBB14x", t.encode(), b"C", n, 0))
    b.write(b"\r")
    for r in R: b.write(b" " + b"".join(x.encode()[:n].ljust(n) for x, (_, n) in zip(r, F)))
    b.write(b"\x1a")
    with zipfile.ZipFile(goc / "nhom/tl_2024_us_county.zip", "w", zipfile.ZIP_DEFLATED) as z: z.writestr(zipfile.ZipInfo("tl_2024_us_county.dbf", (2024, 1, 1, 0, 0, 0)), b.getvalue(), zipfile.ZIP_DEFLATED)      # ngày cố định để cùng hạt giống thì cùng mã băm


# ================================================================== USDA
def usda(r, H, goc):
    """Diện tích trồng ba cấp hạt, khu, bang; sổ khép kín trừ khu thứ nhất của Georgia (ngô). Có nhóm gộp, nhóm gộp nhiều khu (mã 98, đậu tương ở Bắc Carolina), cây chỉ có số bang (lạc ở Alabama), khu tính tay (khu 10 của Tây Virginia), số bị che, số điều tra dân số nông nghiệp, cách trồng riêng, loại riêng, rau, năng suất để bẫy phép lọc."""
    L = []; CAY = ("CORN", "SOYBEANS", "WHEAT", "SORGHUM", "OATS"); so = lambda v: f"{int(v):,}"; nguoc = {"46071": "131"}; tong = {}

    def dong(cap, cay, st, asd, ca, nam, v, loai="ALL CLASSES", nguon="SURVEY", nhom="FIELD CROPS", cach="ALL PRODUCTION PRACTICES", muc="AREA PLANTED", dung="ALL UTILIZATION PRACTICES", don="ACRES"):
        d = dict.fromkeys(COT_NASS, "")
        d |= {"SOURCE_DESC": nguon, "SECTOR_DESC": "CROPS", "GROUP_DESC": nhom, "COMMODITY_DESC": cay, "CLASS_DESC": loai, "PRODN_PRACTICE_DESC": cach, "UTIL_PRACTICE_DESC": dung, "STATISTICCAT_DESC": muc, "UNIT_DESC": don, "DOMAIN_DESC": "TOTAL", "AGG_LEVEL_DESC": cap, "STATE_ANSI": st, "STATE_FIPS_CODE": st, "ASD_CODE": asd, "ASD_DESC": "OTHER DISTRICTS AND COUNTIES COMBINED" if asd == "98" else "", "COUNTY_ANSI": ca,
              "COUNTY_CODE": ca or ("998" if cap == "COUNTY" else ""), "COUNTY_NAME": "" if cap != "COUNTY" else f"HAT {ca}" if ca else "OTHER (COMBINED) COUNTIES", "YEAR": str(nam), "FREQ_DESC": "ANNUAL", "REFERENCE_PERIOD_DESC": "YEAR", "VALUE": v}
        L.append("\t".join(d[c] for c in COT_NASS))
    for b, h in H[~H.bang.isin(["CT", "RI", "DC", "NV"])].groupby("bang"):
        st = B48[b][0]; hop = float(np.clip(1 - abs(B48[b][1] - 41) / 9, 0, 1))
        for i, (_, v) in enumerate(h.groupby(np.arange(len(h)) // 4)):
            asd = f"{10 * (i + 1)}"; ma = {f: nguoc.get(f, f[2:]) for f in v.fips}
            for nam in NAM_USDA:
                if b == "WV" and i == 0:                                                     # khu tính tay: đáp án của từng hạt ở tu_kiem.py
                    for cay, co, g in (("CORN", {"54001": 30000, "54003": 10000, "54005": 20000, "54007": 10000}, 0), ("SOYBEANS", {"54001": 20000, "54003": 10000, "54005": 10000}, 0), ("WHEAT", {"54001": 10000, "54005": 2000}, 4000), ("OATS", {"54001": 5000}, 1000)):
                        co = {f: x for f, x in co.items() if f in ma}; [dong("COUNTY", cay, st, asd, ma[f], nam, so(x)) for f, x in co.items()]; t = sum(co.values()) + g; dong("AGRICULTURAL DISTRICT", cay, st, asd, "", nam, so(t)); tong[cay, nam] = tong.get((cay, nam), 0) + t
                        if g: dong("COUNTY", cay, st, asd, "", nam, so(g))
                for cay in CAY if not (b == "WV" and i == 0) else ():
                    if (cay == "SOYBEANS" and b in ("MT", "WY", "UT", "AZ")) or (cay == "CORN" and b == "ME"): continue      # USDA không lập ước tính cấp hạt cây này ở các bang đó
                    dt, an, nn = {}, 0., 0
                    for f, u in zip(v.fips, r.random(len(v))):
                        nen = {"CORN": 60000 * hop, "SOYBEANS": 50000 * hop, "WHEAT": 30000, "SORGHUM": 8000, "OATS": 3000}[cay]; x = 100 * round(nen * (.2 + int(f[2:]) % 7 / 5) * (.8 + .4 * u) / 100); kieu = (int(f) * 31 + len(cay)) % 23 if not (b == "GA" and i == 0 and cay in ("CORN", "SOYBEANS")) else 0 if f == "13001" and cay == "CORN" else 9      # hạt 13001: không có dòng ngô trong khi sổ của khu không khép
                        if kieu == 0 or x == 0: continue                                             # hạt không trồng: không có dòng, sổ vẫn khép
                        if kieu == 1 or (kieu == 2 and nam == 1992): an += x; nn += 1; continue      # nằm trong nhóm gộp, cả kỳ hoặc một năm
                        dt[f] = x
                    if b == "NC" and cay == "SOYBEANS": tong[cay, nam] = tong.get((cay, nam), 0) + sum(dt.values()) + an + 1000; continue      # cả bang chỉ có một dòng gộp nhiều khu, ghi ở dưới
                    for f, x in dt.items():
                        dong("COUNTY", cay, st, asd, ma[f], nam, "(D)" if f == "39005" and cay == "CORN" else so(x))
                        if cay == "WHEAT": dong("COUNTY", cay, st, asd, ma[f], nam, so(x), loai="WINTER"); dong("COUNTY", cay, st, asd, ma[f], nam, so(x / 2), cach="IRRIGATED")
                    if nn: dong("COUNTY", cay, st, asd, "", nam, so(an))
                    if dt or nn:
                        t = sum(dt.values()) + an + (5000 if b == "GA" and i == 0 and cay == "CORN" else 0); dong("AGRICULTURAL DISTRICT", cay, st, asd, "", nam, so(t)); tong[cay, nam] = tong.get((cay, nam), 0) + t
                f = v.fips.iloc[0]
                for loai, x in (("UPLAND", 1000), ("PIMA", 500)):                      # bông không có dòng tổng, chỉ có hai loại
                    if b == "TX" or (b in ("GA", "MS") and loai == "UPLAND"): dong("COUNTY", "COTTON", st, asd, ma[f], nam, so(x), loai=loai); dong("AGRICULTURAL DISTRICT", "COTTON", st, asd, "", nam, so(x), loai=loai); tong["COTTON", nam] = tong.get(("COTTON", nam), 0) + x
                dong("COUNTY", "POTATOES", st, asd, ma[f], nam, "9,000", nhom="VEGETABLES"); dong("COUNTY", "CORN", st, asd, ma[f], nam, "120", muc="YIELD", don="BU / ACRE", dung="GRAIN")
                if nam == 1992: dong("COUNTY", "CORN", st, asd, ma[f], nam, "77,777", nguon="CENSUS")
        for (cay, nam), t in tong.items():
            dong("STATE", cay, st, "", "", nam, so(t))
            if b == "NC" and cay == "SOYBEANS": dong("AGRICULTURAL DISTRICT", cay, st, "98", "", nam, so(t))
        tong = {}
    for nam in NAM_USDA: dong("STATE", "CORN", "23", "", "", nam, "20,000"); dong("STATE", "PEANUTS", "01", "", "", nam, "5,000,000"); dong("STATE", "RYE", "17", "", "", nam, "1,000"); dong("STATE", "HAY & HAYLAGE", "17", "", "", nam, "9,000,000")      # Maine: ngô chỉ có số của bang; Alabama: lạc chỉ có số bang, chiếm nhiều; Illinois: lúa mạch đen chỉ có số bang, rất ít; cỏ khô không tính
    p = goc / "tho/nass"; p.mkdir(parents=True, exist_ok=True)
    with gzip.GzipFile(p / "qs.crops_20260101.txt.gz", "wb", compresslevel=1, mtime=0) as h, io.TextIOWrapper(h, encoding="latin-1", newline="\n") as f: f.write("\t".join(COT_NASS) + "\n" + "\n".join(np.array(L, dtype=object)[r.permutation(len(L))]) + "\n")


# ================================================================== ngân hàng
class NH:
    """Một tổ chức: lớp, cờ, trụ sở, số tiền theo năm; danh sách chi nhánh theo năm."""
    def __init__(self, r, cert, hat, **k):
        self.r, self.cert = r, cert
        self.k = dict(nam=(1990, 2025), thieu=(), lop=lambda y: "NM", cb=lambda y: 1, s=float(np.clip(r.gamma(1.1, 13), 0, 85)), TS=float(np.exp(r.normal(11.3, 1.1))), tru_so=lambda y: hat, chi_nhanh=lambda y: [(hat, .6), (hat, .4)], bo_cot="SM", tl=float(np.clip(r.normal(.6, .1), .3, .85)), nhay={}, A=None, khong_vay=()) | k

    def dong(self):
        k, r = self.k, self.r; a, o = k["TS"] * k["tl"] * k["s"] / 100, k["TS"] * k["tl"] * (1 - k["s"] / 100); R = []
        for y in range(k["nam"][0], k["nam"][1] + 1):
            a *= np.exp(r.normal(.03, .12)) * k["nhay"].get(y, 1); o *= np.exp(r.normal(.05, .1)) * k["nhay"].get(y, 1)
            if y in k["thieu"]: continue
            lop = k["lop"](y); tm = lop in ("N", "NM", "SM"); A = a if k["A"] is None else k["A"](y, a); lnag, lnre = (None, None) if A is None or (not tm and y < 2012) else (round(.45 * A), round(.55 * A)); lnag, lnre = (0, 0) if y in k["khong_vay"] else (lnag, lnre); TL = 0 if k["tl"] == 0 or y in k["khong_vay"] else round(o) + (lnag or 0) + (lnre or 0); f = k["tru_so"](y)
            qh = lambda q: None if lnag is None else round(lnag * r.gamma(1, q)) if r.random() < .5 else 0
            p9, na = qh(.008), qh(.01); d = dict.fromkeys(COT_FDIC)
            d |= dict(CERT=self.cert, RSSDID=300000 + self.cert, REPDTE=f"{y}1231", ID=f"{self.cert}_{y}1231", NAME=f'BANK "{self.cert}", NA', STALP=f[1], CNTYNUM=int(f[0][2:]) if f[0] else None, STCNTY="Ten hat", BKCLASS=lop, CB=str(k["cb"](y)), ASSET=round(max(TL, 1000) / max(k["tl"], .5)), LNLSGR=TL, LNAG=lnag, LNREAG=lnre, NCLNLS=round(TL * r.gamma(1.2, .009)), NTLNLS=round(TL * r.normal(.002, .004)), CHBAL=round(.08 * TL + 500), SC=round(.35 * TL + 800), EQ=round((.12 + .001 * (self.cert * 7 + y) % .06) * TL) + (round(-.2 * TL) if self.cert % 97 == 0 and y == 2010 else 100), INSTTYPE="CB" if tm else "SI", ESTYMD="19000101")
            d |= {"SM": dict(P9AGSM=p9, NAAGSM=na), "thuong": dict(P9AG=p9, NAAG=na), "lan": dict(P9AG=9999, P9AGSM=p9, NAAGSM=na), "khong": {}}[k["bo_cot"](y) if callable(k["bo_cot"]) else k["bo_cot"]]; R.append(d)
        return R


def bay(r, H):
    """Ngân hàng bẫy và lý do PHẢI ra, ghi tay. Khoá của đáp án: 'cert|năm' -> lý do; '' là vào mẫu; null là không được có dòng trong bảng."""
    ia, ks, mas, wa, va = ("19001", "IA"), ("20003", "KS"), ("25001", "MA"), ("53001", "WA"), ("51001", "VA"); B, D = [], {}; ok = ""
    nen, tm0, cb0, bc0, ct, tg0, kg, vay = "chưa đủ ba báo cáo nền trước năm t−1", "năm t−1 không phải ngân hàng thương mại", "năm t−1 không phải ngân hàng cộng đồng", "không có báo cáo cuối năm t−1", "Connecticut", "không có tiền gửi chi nhánh ngày 30/6 năm t−1", "tiền gửi không ghép được với hạt nào có nhiệt và mưa", "thiếu vay nông nghiệp hoặc tổng dư nợ ở t hay t−1"; du0, thieu_nen = "tổng dư nợ không dương ở t hay t−1", "thiếu biến nền"

    def them(i, dap, hat=ia, **k): B.append(NH(r, 90000 + i, hat, **k)); D.update({f"{90000 + i}|{y}": v for y, v in dap.items()})
    them(1, {1995: ok, 2024: ok})                                                                    # bình thường từ 1990
    them(2, {2000: bc0, 2001: nen, 2003: nen, 2004: ok}, nam=(2000, 2025))                           # ngân hàng mới năm 2000: vào từ năm thứ năm
    them(3, {1995: nen, 1996: nen, 1997: ok}, A=lambda y, a: None if y == 1992 else a)              # ô vay nông nghiệp trống năm 1992 không phải 0, và ba báo cáo phải liền nhau: nền là 1993–1995
    them(4, {2004: tm0, 2005: nen, 2007: nen, 2008: ok}, lop=lambda y: "SA" if y < 2004 else "SM")   # hiệp hội tiết kiệm đổi sang ngân hàng thương mại năm 2004
    them(5, {1995: None, 2013: None, 2020: None}, lop=lambda y: "SB")                                # tiết kiệm suốt kỳ, có số vay nông nghiệp từ 2012
    them(6, {2005: ok, 2006: ok}, tru_so=lambda y: ia if y < 2005 else ks, chi_nhanh=lambda y: [(ia, .7), (ks, .3)] if y < 2005 else [(ks, 1.)])      # đổi hạt trụ sở trong năm 2005
    them(7, {2009: ok, 2010: None, 2011: bc0, 2012: ok}, thieu=(2010,))                              # đứt báo cáo năm 2010
    them(8, {2008: ok, 2009: cb0, 2012: cb0}, cb=lambda y: int(y < 2008))                            # hết là ngân hàng cộng đồng từ 31/12/2008: năm t = 2008 vẫn giữ vì xét ở t−1
    them(9, {1995: ct, 2024: ct}, tru_so=lambda y: ("09001", "CT") if y < 2022 else ("09190", "CT"), chi_nhanh=lambda y: [(("09001", "CT") if y < 2023 else ("09190", "CT"), 1.)])      # trụ sở Connecticut, hai hệ mã
    them(10, {2010: ok, 2011: ct, 2024: ct}, hat=mas, chi_nhanh=lambda y: [(mas, 1.)] if y < 2010 else [(mas, .95), (("09003", "CT") if y < 2023 else ("09110", "CT"), .05)])      # trụ sở Massachusetts, có chi nhánh Connecticut từ 30/6/2010; tệp 2023 dùng mã mới, mã này CÓ trong bảng nhiệt
    them(11, {1996: ok, 2014: ok}, hat=va, chi_nhanh=lambda y: [(va, .5), (("51515", "VA") if y <= 2013 else ("51019", "VA"), .5)], tru_so=lambda y: ("51515", "VA") if y <= 2013 else ("51019", "VA"))      # mã cũ của thành phố Bedford
    them(12, {2000: ok}, bo_cot="SM"); them(13, {2000: ok}, bo_cot="thuong", hat=ks); them(14, {2000: ok}, bo_cot="lan"); them(15, {2000: ok}, bo_cot="khong")      # quá hạn: ba kiểu bộ cột, và không báo
    them(16, {1995: nen, 2010: nen}, tl=0.)                                                          # công ty tín thác, dư nợ 0: không bao giờ đủ nền
    them(17, {2000: ok}, hat=ks, chi_nhanh=lambda y: [(ks, .6), (("72001", "PR"), .4)])              # 40% tiền gửi ở Puerto Rico: giữ, phần mất phải ghi 0,4
    them(18, {2002: ok, 2003: tg0, 2004: ok}, chi_nhanh=lambda y: [(ia, 0. if y == 2002 else 1.)])   # tiền gửi 0 ở 30/6/2002
    them(19, {2000: kg}, hat=wa, chi_nhanh=lambda y: [(("02020", "AK"), 1.)])                        # trụ sở Washington, mọi tiền gửi ở Alaska
    them(20, {2003: ok, 2004: ok, 2005: ok}, A=lambda y, a: 0 if y in (2002, 2004) or y < 1996 else max(a, 5000))      # 0→dương, dương→0, 0→dương
    them(21, {1999: ok, 2000: ok}, lop=lambda y: "N" if y < 1999 else "NM")                          # đổi loại giấy phép, vẫn là ngân hàng thương mại
    them(22, {2000: ok, 2001: vay, 2002: tm0, 2003: vay, 2004: None}, lop=lambda y: "NM" if y < 2001 or y == 2002 else "SB")      # thương mại ở t−1, tiết kiệm ở t trước 2012: không có số vay của t
    them(23, {2015: ok, 2016: None}, lop=lambda y: "NM" if y < 2015 else "SB")                       # đổi sang tiết kiệm năm 2015, có số vay: năm 2015 giữ vì loại xét ở t−1
    them(24, {2006: ok}, nhay={2006: 1.8})                                                           # sáp nhập: dư nợ tăng hơn 30%
    them(25, {2000: None}, hat=("02020", "AK"), chi_nhanh=lambda y: [(ia, 1.)])                      # trụ sở Alaska
    them(26, {1998: ok, 2020: ok}, tru_so=lambda y: ("12025", "FL"), chi_nhanh=lambda y: [(("12025", "FL"), 1.)])      # mã cũ của Miami-Dade
    them(27, {2011: ok, 2012: vay, 2013: vay, 2014: ok}, A=lambda y, a: None if y == 2012 else a)    # ô trống giữa kỳ: mất đúng hai năm
    them(28, {2009: nen, 2010: ok}, nam=(2006, 2025), hat=ks)                                        # mới từ 2006: nền 2006–2008 ở cả hai bản
    them(29, {1995: None, 1996: None, 1997: bc0, 1998: nen, 2000: nen, 2001: ok}, hat=ks, thieu=(1992, 1995, 1996))         # đứt báo cáo nhiều lần: 1991, 1993, 1994, rồi 1997 trở đi; nền là 1997–1999, không phải 1991, 1993, 1994
    them(30, {2004: ok, 2005: du0, 2006: du0, 2007: ok}, khong_vay=(2005,))                          # dư nợ bằng 0 cuối năm 2005: dòng 2005 mất vì năm t, dòng 2006 mất vì năm t−1
    them(31, {1995: thieu_nen, 2010: thieu_nen, 2024: thieu_nen}, tru_so=lambda y: ("", "IA") if y == 1993 else ia)      # trụ sở trống mã hạt đúng ở báo cáo nền thứ ba: không có vĩ độ
    them(32, {2000: ok, 2001: ok}, bo_cot=lambda y: "thuong" if y < 2001 else "SM")                  # đổi bộ cột nợ xấu vay nông nghiệp năm 2001, như phần lớn ngân hàng dùng bộ thường trong tệp thật
    return B, D


def ngan_hang(r, H, so):
    B = []; h48 = H[H.bang != "CT"].reset_index(drop=True); chon = lambda d, n: d.iloc[r.choice(len(d), n, replace=False)]
    for i in range(so):
        a = chon(h48, 1).iloc[0]; hat = (a.fips, a.bang); gan = h48[h48.bang == a.bang]; m = 1 if r.random() < .5 else int(r.integers(2, 5)); q = [(x.fips, x.bang) for x in chon(gan, min(m, len(gan))).itertuples()]; w = r.dirichlet(np.ones(len(q)) * 2)
        dau = 1990 if r.random() < .75 else int(r.integers(1991, 2020)); cuoi = 2025 if r.random() < .5 else int(r.integers(dau + 1, 2026)); lon = r.random() < .1; lop = str(r.choice(["SA", "SB"])) if r.random() < .12 else str(r.choice(["N", "NM", "SM"])); them = {"s": 0.} if r.random() < .2 else {}
        B.append(NH(r, 1000 + 7 * i, hat, nam=(dau, cuoi), lop=lambda y, v=lop: v, cb=lambda y, v=int(not lon): v, chi_nhanh=lambda y, q=q, w=w: list(zip(q, w)), bo_cot=(lambda y: "thuong" if y < 2001 else "SM") if lon else "SM", **them))
    return B


def ghi_nh(r, B, goc):
    p = goc / "tho/fdic/tai_chinh"; p.mkdir(parents=True, exist_ok=True); X = pd.DataFrame([d for b in B for d in b.dong()], columns=COT_FDIC).sort_values(["REPDTE", "CERT"], ignore_index=True); chu = {"STALP", "BKCLASS", "CB", "NAME", "ID", "STCNTY", "INSTTYPE", "ESTYMD", "REPDTE"}
    for c in COT_FDIC:
        if c not in chu and X[c].notna().any(): X[c] = pd.array(X[c], dtype="Int64")
    for k, v in X.groupby("REPDTE"):
        n = len(v); a, b = v.iloc[:n // 2], v.iloc[n // 2:]
        if k == "19971231": b = pd.concat([a.tail(3), b])                                            # ba dòng cuối trang một lặp lại ở đầu trang hai
        for t, q in (("00000", a), ("10000", b)): q.to_csv(p / f"fin_{k}_{t}.csv", index=False, quoting=2)
        (p / f"tong_{k}.json").write_text(json.dumps(dict(meta=dict(total=n))))
    (goc / "tho/fdic/tu_dien_risview_properties.yaml").write_text("properties:\n  data:\n    properties:\n" + "".join(f"      {c}:\n        type: number\n        title: {t}\n        description: >-\n          x\n" for c, t in TIEU_DE.items()), encoding="utf-8")
    q = goc / "tho/sod/api"; q.mkdir(parents=True, exist_ok=True); dem = 0
    for y in NAM_SOD:
        D = []
        for b in B:
            if not b.k["nam"][0] <= y <= b.k["nam"][1]: continue
            tien = b.k["TS"] * .8 * np.exp(.04 * (y - 1994))
            for i, (f, w) in enumerate(b.k["chi_nhanh"](y)): dem += 1; D.append((b.k["lop"](y), i, 11, b.cert, round(tien * w), f"{y}_{b.cert}_{i}", 300000 + b.cert, f[1], int(f[0]), dem, y))
            if r.random() < .1: dem += 1; D.append((b.k["lop"](y), 99, 23, b.cert, 0, f"{y}_{b.cert}_99", 300000 + b.cert, "IA", 19003, dem, y))      # chi nhánh không có tiền gửi, ở hạt khác
        x = pd.DataFrame(D, columns=["BKCLASS", "BRNUM", "BRSERTYP", "CERT", "DEPSUMBR", "ID", "RSSDID", "STALPBR", "STCNTYBR", "UNINUMBR", "YEAR"]); a, b2 = x.iloc[:len(x) // 2], x.iloc[len(x) // 2:]
        if y == 2004: b2 = pd.concat([a.tail(2), b2])
        a.to_csv(q / f"sod_{y}_000000.csv", index=False, quoting=2); b2.to_csv(q / f"sod_{y}_010000.csv", index=False, quoting=2); (goc / f"tho/sod/tong_{y}.json").write_text(json.dumps(dict(meta=dict(total=len(x)))))
    return X


def bang_cu(r, X, goc):
    """Hai bảng cũ của nhóm, chỉ các cột cần để so. Cài 40 dòng lệch tổng dư nợ và 25 dòng lệch vay nông nghiệp."""
    d = pd.DataFrame(dict(idrssd=X.RSSDID.astype("int64").astype(str), year=X.REPDTE.str[:4].astype(int) + 1, ag=X.LNAG.astype(float), re=X.LNREAG.astype(float), tl=X.LNLSGR.astype(float))); d = d[d.ag.notna() & (d.tl > 0)]; a = d[d.year.between(2006, 2024)].reset_index(drop=True); i = r.permutation(np.flatnonzero((a.ag > 500) & (a.ag / a.tl > .05)))[:65]
    a.loc[i[:40], "tl"] *= 1.2; a.loc[i[40:], "ag"] *= 1.5; a.rename(columns=dict(re="farmland_l1", ag="agprod_l1", tl="totloans_l1")).to_parquet(goc / "nhom/panel_v3.parquet", index=False)
    b = d[d.year.between(1995, 2006)]; b.assign(FS10_l1=10 * (b.ag + b.re) / b.tl, totloans_l1=b.tl)[["idrssd", "year", "FS10_l1", "totloans_l1"]].to_parquet(goc / "nhom/panel_e41.parquet", index=False)


def sinh(goc, hat_giong=1, nh=420, hat_moi_bang=7):
    goc = Path(goc).resolve(); (goc / "nhom").mkdir(parents=True, exist_ok=True); r = np.random.default_rng([hat_giong, 180]); H = lap_hat(r, hat_moi_bang); thoi_tiet(r, H, goc); ban_do(H, goc); usda(r, H, goc); B, D = bay(r, H); X = ghi_nh(r, B + ngan_hang(r, H, nh), goc); bang_cu(r, X, goc)
    (goc / "dap_an.json").write_text(json.dumps(D, ensure_ascii=False, indent=0), encoding="utf-8"); (goc / "LA_DU_LIEU_GIA.txt").write_text("DỮ LIỆU GIẢ, sinh bởi gia_tho.py của r18.\n", encoding="utf-8")
    e = dict(R18_GIA="1", R18_THO=goc / "tho", R18_TAM=goc / "tam", R18_RA=goc / "ra", R18_NHIET=goc / "nhom/heat_county_year.parquet", R18_MUA=goc / "nhom/ppt_county_year.parquet", R18_TMAX_NGAY=goc / "nhom/tmax", R18_TIGER=goc / "nhom/tl_2024_us_county.zip", R18_PANEL_V3=goc / "nhom/panel_v3.parquet", R18_PANEL_E41=goc / "nhom/panel_e41.parquet")
    (goc / "moi_truong.sh").write_text("".join(f'export {k}="{v}"\n' for k, v in e.items()), encoding="utf-8"); return {k: str(v) for k, v in e.items()}, H, X


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("thu_muc"); p.add_argument("--hat_giong", type=int, default=1); p.add_argument("--nh", type=int, default=420); p.add_argument("--hat_moi_bang", type=int, default=7); a = p.parse_args(); _, H, X = sinh(a.thu_muc, a.hat_giong, a.nh, a.hat_moi_bang)
    print(f"DỮ LIỆU GIẢ: {len(H)} hạt, {X.CERT.nunique()} tổ chức, {len(X):,} dòng báo cáo. Chạy: source {a.thu_muc}/moi_truong.sh && bash chay.sh")
