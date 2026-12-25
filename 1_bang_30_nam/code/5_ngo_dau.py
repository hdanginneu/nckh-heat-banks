"""5_ngo_dau.py — tỷ trọng ngô và đậu tương trong diện tích trồng của từng hạt, khảo sát USDA -> ngo_dau_hat.csv.

C của một hạt–năm = (diện tích trồng ngô + đậu tương) / (tổng diện tích trồng mọi cây ruộng). C của hạt = trung bình các năm TÍNH ĐƯỢC trong đúng ba năm của biến nền:
1991–1993 (bản chính: cột C, trang_thai, …), 1997–1999 (cho mẫu từ 2001: C_9799), 2006–2008 (cho nửa sau: C_0608). Không năm nào của bản chính nằm trong mẫu 1995–2024 hay trùng năm gốc 1994.
- "Cây ruộng" không do ta chọn: là mọi cây USDA xếp vào nhóm FIELD CROPS và có diện tích TRỒNG cấp hạt trong mỗi ba năm đó. Danh sách in ở kiem/cay_usda.csv. Cỏ khô không có diện tích trồng cấp hạt nên không nằm trong mẫu số.
- Lấy số khảo sát hằng năm (SURVEY), mọi cách trồng, mọi mục đích, đơn vị mẫu Anh. Một cây có nhiều loại thì lấy dòng tổng (ALL CLASSES; đậu khô: DRY EDIBLE, INCL CHICKPEAS); không có dòng tổng (bông) thì cộng các loại. CHICKPEAS đã nằm trong đậu khô nên bỏ.

Trạng thái của MỘT CÂY ở mỗi hạt–năm (hàm so_sach), kèm chặn trên của phần diện tích có thể bị giấu:
  co_so    hạt có số riêng
  an       hạt có dòng nhưng số bị che, ví dụ (D): không có chặn trên
  gop      hạt không có dòng riêng, và khu thống kê (ASD) của nó có dòng "OTHER (COMBINED) COUNTIES". Chặn trên: số của dòng gộp đó
  gop_khu  khu không có dòng nào của cây, mà bang có dòng khu 98 "OTHER DISTRICTS AND COUNTIES COMBINED". Chặn trên: số của dòng đó
  khong    không có dòng riêng, không có nhóm gộp, và sổ của USDA KHÉP KÍN: các hạt có tên cộng lại bằng đúng tổng của khu (hoặc của bang), hay USDA không lập ước tính cây đó ở bang đó. Phần của hạt này bằng 0 theo chính sổ của USDA
  ho       như trên nhưng sổ không khép. Chặn trên: phần chênh của sổ
  chi_bang USDA chỉ có số của cả bang

C tính khi đủ cả ba điều:
  1. NGÔ và ĐẬU TƯƠNG đều là co_so hoặc khong: tử số là số USDA công bố, không ước.
  2. Phần bị giấu của các CÂY KHÁC nhỏ. C_cao = tử số / (tổng có số): coi phần giấu là 0. C_thap = tử số / (tổng có số + mọi chặn trên). Số thật nằm giữa hai số này. C_cao − C_thap quá 0,10 thì để trống; không quá thì C = điểm giữa, sai nhiều nhất 0,05.
     Vì sao 0,05: phương sai của sai số khi đó nhiều nhất 0,0025, bằng 3% phương sai của một tỷ trọng trải đều từ 0 tới 1 (1/12), nên hệ số của phép nhân với C bị kéo về 0 không quá khoảng 3%. Mức này đặt trước khi đếm nó giữ lại bao nhiêu hạt.
  3. Các cây khác chỉ có số của bang chiếm không quá 5% diện tích trồng của bang năm đó. Loại này không chặn trên được cho từng hạt, nên dùng cùng mức 0,05 cho trung bình cả bang.
Còn lại là KHÔNG BIẾT, không phải 0.
Bản để so (C_gop): diện tích của nhóm gộp chia đều cho các hạt không có tên trong khu, cho mọi cây. Không dùng ở bảng chính vì đó là số ta ước, không phải số USDA công bố.
Mã hạt đổi theo cùng bảng DOI_MA."""
import collections, gzip, zlib
from chung import *

CAN = {"SOURCE_DESC": "SURVEY", "GROUP_DESC": "FIELD CROPS", "STATISTICCAT_DESC": "AREA PLANTED", "UNIT_DESC": "ACRES", "PRODN_PRACTICE_DESC": "ALL PRODUCTION PRACTICES", "UTIL_PRACTICE_DESC": "ALL UTILIZATION PRACTICES", "DOMAIN_DESC": "TOTAL", "REFERENCE_PERIOD_DESC": "YEAR", "FREQ_DESC": "ANNUAL"}
CAN_NAM = {y for v in CUA_SO_CAY.values() for y in v}; HAU_TO = {NEN_CHINH: "", NEN_2001: "_9799", NEN_NUA_SAU: "_0608"}
COT = ["COMMODITY_DESC", "CLASS_DESC", "AGG_LEVEL_DESC", "STATE_ANSI", "ASD_CODE", "COUNTY_ANSI", "COUNTY_NAME", "YEAR", "VALUE", *CAN]
CAP = {"COUNTY": "hat", "AGRICULTURAL DISTRICT": "khu", "STATE": "bang"}; NGO_DAU = ("CORN", "SOYBEANS"); DONG_TONG = {"BEANS": "DRY EDIBLE, INCL CHICKPEAS"}; BO = {"CHICKPEAS", "FIELD CROP TOTALS", "HAY & HAYLAGE"}; KHU_GOP = "98"; BIET = ("co_so", "khong"); LAM_TRON = 100      # USDA làm tròn số hạt tới 100 mẫu Anh


def doc():
    """Đọc tệp từng dòng một lần. Trả các dòng của những năm cần ở ba cấp, và khu thống kê của từng hạt (lấy từ mọi năm)."""
    p = tep_vao("USDA")[0]; L, asd, hong = [], collections.Counter(), 0
    try:
        with gzip.open(p, "rt", encoding="latin-1", newline="\n") as f:
            H = f.readline().rstrip("\r\n").split("\t"); thieu = [c for c in COT if c not in H]
            if thieu: dung(f"tệp USDA thiếu cột {thieu}")
            I = {c: H.index(c) for c in COT}
            for l in f:
                if "\tAREA PLANTED\t" not in l: continue                       # lọc thô cho nhanh; dưới đây mới xét đúng cột
                r = l.rstrip("\r\n").split("\t")
                if len(r) != len(H): hong += 1; continue
                if any(r[I[c]].strip() != v for c, v in CAN.items()): continue
                cap = CAP.get(r[I["AGG_LEVEL_DESC"]].strip())
                if cap is None: continue
                y = int(r[I["YEAR"]]); st, a, c = r[I["STATE_ANSI"]].strip().zfill(2), r[I["ASD_CODE"]].strip(), r[I["COUNTY_ANSI"]].strip()
                if cap == "hat" and c: asd[st + c.zfill(3), a] += 1
                if y in CAN_NAM: L.append((cap, r[I["COMMODITY_DESC"]].strip(), r[I["CLASS_DESC"]].strip(), st, a if cap != "bang" else "", (st + c.zfill(3) if c else "") if cap == "hat" else "", r[I["COUNTY_NAME"]].strip(), y, r[I["VALUE"]].strip()))
    except (EOFError, OSError, zlib.error) as e: dung(f"đọc tệp USDA bị lỗi ({type(e).__name__}: {e}). Có thể tệp tải chưa đủ.")
    if hong: dung(f"tệp USDA có {hong} dòng sai số cột")
    d = pd.DataFrame(L, columns=["cap", "cay", "loai", "st", "asd", "fips", "ten", "nam", "chu"]); k = pd.Series(asd).sort_index().sort_values(kind="stable"); khu = {f: a for (f, a) in k.index}      # hạt từng đổi khu: lấy khu gặp nhiều nhất
    return d, {doi_ma(pd.Series([f])).iloc[0]: a for f, a in khu.items()}


def gom_loai(d):
    """Một dòng mỗi cây × đơn vị × năm: dòng tổng nếu có, không thì cộng các loại."""
    d = d[~d.cay.isin(BO)].copy(); la = d[(d.cap == "hat") & (d.fips == "") & (d.ten != "OTHER (COMBINED) COUNTIES")]
    if len(la): dung(f"tệp USDA có dòng cấp hạt không có mã mà tên lạ: {sorted(set(la.ten))[:5]}")
    d["fips"] = doi_ma(d.fips); d["so"] = pd.to_numeric(d.chu.str.replace(",", ""), errors="coerce"); d["tong"] = d.loai == d.cay.map(DONG_TONG).fillna("ALL CLASSES"); K = ["cap", "cay", "st", "asd", "fips", "nam"]
    if d.duplicated(K + ["loai"]).any(): dung(f"tệp USDA có {int(d.duplicated(K + ['loai']).sum())} dòng trùng cây–loại–nơi–năm")
    d["co_tong"] = d.groupby(K).tong.transform("any"); d = d[d.tong | ~d.co_tong]; g = d.groupby(K); r = g.so.sum(min_count=1).rename("so").reset_index(); r["an"] = g.so.apply(lambda s: s.isna().any()).to_numpy(); r.loc[r.an, "so"] = np.nan
    if (r.so < 0).any(): dung("tệp USDA có diện tích âm")
    return r


def so_sach(r):
    """Sổ của USDA. Trả hàm nhom(cây, bang, khu, năm) -> (trạng thái, chặn trên) của một hạt KHÔNG có dòng riêng; và sổ khu, sổ bang của ngô và đậu tương có khép không."""
    K = ["cay", "st", "asd", "nam"]; h = r[(r.cap == "hat") & (r.fips != "")]; gop = r[(r.cap == "hat") & (r.fips == "")].set_index(K).so.to_dict(); TK = r[r.cap == "khu"].set_index(K).so.to_dict(); TB = r[r.cap == "bang"].set_index(["cay", "st", "nam"]).so.to_dict(); g = h.groupby(K).so; ke = dict(zip(g.sum().index, zip(g.sum(), g.size())))
    co_bang = {(c, s, y) for c, s, y in r[r.cap != "bang"][["cay", "st", "nam"]].itertuples(index=False)}; ds = collections.defaultdict(list); [ds[c, s, y].append(v) for (c, s, a, y), v in TK.items()]; vo_han = lambda v: np.inf if v is None or v != v else abs(float(v))
    khep = lambda lech, n: vo_han(lech) <= LAM_TRON * (n + 1); lech_khu = lambda k: TK[k] - ke.get(k, (0., 0))[0] - gop.get(k, 0.); lech_bang = lambda k: TB.get(k, np.nan) - sum(ds[k]) if ds[k] else np.nan

    def nhom(c, s, a, y):
        k, b, k98 = (c, s, a, y), (c, s, y), (c, s, KHU_GOP, y)
        if k in gop: return "gop", vo_han(gop[k])
        if k in TK: return ("khong", 0.) if khep(lech_khu(k), ke.get(k, (0, 0))[1]) else ("ho", vo_han(lech_khu(k)))
        if k in ke: return "ho", vo_han(TK.get(k98))                             # có hạt có tên nhưng khu không có dòng tổng: không kiểm được
        if k98 in TK: return "gop_khu", vo_han(TK[k98])
        if b in co_bang: return ("khong", 0.) if khep(lech_bang(b), len(ds[b])) else ("ho", vo_han(lech_bang(b)))
        return ("chi_bang", vo_han(TB[b])) if b in TB else ("khong", 0.)            # USDA không lập ước tính cây này ở bang: không có
    return nhom, {k: khep(lech_khu(k), ke.get(k, (0, 0))[1]) for k in TK if k[0] in NGO_DAU and k[2] != KHU_GOP}, {k: khep(lech_bang(k), len(ds[k])) for k in co_bang if k[0] in NGO_DAU}


def phan_chi_bang(r):
    """{(bang, năm): tỷ phần diện tích trồng của bang thuộc các cây KHÁC ngô, đậu tương mà USDA chỉ có số của cả bang}"""
    co = set(map(tuple, r[r.cap != "bang"][["cay", "st", "nam"]].to_numpy())); b = r[r.cap == "bang"].copy(); b["chi"] = [(c, s, y) not in co and c not in NGO_DAU for c, s, y in zip(b.cay, b.st, b.nam)]
    return {k: 1. if v.so[v.chi].isna().any() else float(v.so[v.chi].sum() / v.so.sum()) for k, v in b.groupby(["st", "nam"]) if v.chi.any()}


def trang_thai(r, khu, nam_cay):
    """Mọi hạt × năm: tổng diện tích có số, ngô + đậu tương, trạng thái của hai cây đó, chặn trên phần bị giấu của các cây khác, tỷ phần cây chỉ có số bang; kèm diện tích chia đều của nhóm gộp cho mọi cây."""
    h = r[(r.cap == "hat") & (r.fips != "")]; gop = r[(r.cap == "hat") & (r.fips == "")].set_index(["cay", "st", "asd", "nam"]).so; nhom, kin_khu, kin_bang = so_sach(r); le = phan_chi_bang(r); U = sorted(set(khu) | set(h.fips)); CAY = sorted(set(r.cay[r.cap == "hat"]))
    khu_nam = h.sort_values("cay").drop_duplicates(["fips", "nam"]).set_index(["fips", "nam"]).asd.to_dict(); rieng = collections.defaultdict(dict); [rieng[f, y].update({c: an}) for f, y, c, an in h[["fips", "nam", "cay", "an"]].itertuples(index=False)]; nho = {}
    dt = h.groupby(["fips", "nam"]).so.sum(); nd = h[h.cay.isin(NGO_DAU)].groupby(["fips", "nam"]).so.sum(); N = pd.DataFrame([(f, y) for f in U for y in nam_cay], columns=["fips", "nam"]); ix = pd.MultiIndex.from_frame(N); N["tong_dt"] = dt.reindex(ix).to_numpy(); N["ngo_dau_dt"] = nd.reindex(ix).fillna(0).to_numpy(); N["asd"] = [khu_nam.get((f, y), khu.get(f, "")) for f, y in zip(N.fips, N.nam)]; N["st"] = N.fips.str[:2]; D = []
    for f, y, s, a in zip(N.fips, N.nam, N.st, N.asd):
        if (s, a, y) not in nho: nho[s, a, y] = {c: nhom(c, s, a, y) for c in {*CAY, *NGO_DAU}}
        co = rieng.get((f, y), {}); tt = lambda c: (("an", np.inf) if co[c] else ("co_so", 0.)) if c in co else nho[s, a, y][c]; khac = [tt(c) for c in CAY if c not in NGO_DAU]
        D.append((*("ho" if tt(c)[0] == "chi_bang" else tt(c)[0] for c in NGO_DAU), sum(v for t, v in khac if t != "chi_bang"), le.get((s, y), 0.)))
    N[["ngo", "dau", "giau", "le_bang"]] = pd.DataFrame(D, index=N.index)
    # bản để so: chia đều nhóm gộp cho các hạt của khu không có tên ở cây đó, năm đó
    co_ten = h.groupby(["cay", "st", "asd", "nam"]).fips.agg(set); vt = {k: i for i, k in enumerate(zip(N.fips, N.nam))}; hk = N.groupby(["st", "asd", "nam"]).fips.agg(list); them, them_nd = np.zeros(len(N)), np.zeros(len(N))
    for (c, s, a, y), v in gop.items():
        q = [f for f in hk.get((s, a, y), []) if f not in co_ten.get((c, s, a, y), set())]
        if q and v == v:
            j = [vt[f, y] for f in q]; them[j] += v / len(q)
            if c in NGO_DAU: them_nd[j] += v / len(q)
    N["them"], N["them_nd"] = them, them_nd; return N.drop(columns=["st"]), kin_khu, kin_bang


def hai_dau(N):
    """(biết cả ngô và đậu tương, C thấp nhất, C cao nhất, tính được C) của từng hạt–năm."""
    biet = N.ngo.isin(BIET) & N.dau.isin(BIET) & (N.tong_dt > 0); cao, thap = (N.ngo_dau_dt / N.tong_dt).where(biet), (N.ngo_dau_dt / (N.tong_dt + N.giau)).where(biet); return biet, thap, cao, biet & (cao - thap <= CHENH_C + 1e-12) & (N.le_bang <= LE_BANG + 1e-12) & np.isfinite(N.giau)


def tinh(N):
    """C của từng hạt và lý do không có số."""
    biet, thap, cao, ok = hai_dau(N); T2 = N.tong_dt.fillna(0) + N.them; C2 = ((N.ngo_dau_dt + N.them_nd) / T2.where(T2 > 0)).where(~N.ngo.isin(["an", "gop_khu"]) & ~N.dau.isin(["an", "gop_khu"])); co = lambda *t: N.ngo.isin(t) | N.dau.isin(t); lay = ok | (biet & ~ok.groupby(N.fips).transform("any"))      # hai đầu: đúng các năm của C; hạt không có C thì mọi năm biết tử số
    g = N.assign(C=((thap + cao) / 2).where(ok), thap=thap.where(lay), cao=cao.where(lay), C2=C2, ok=ok, biet=biet, gop=co("gop", "gop_khu") | (N.them > 0), an=co("an"), ho=co("ho") & (N.tong_dt > 0)).groupby("fips")
    R = pd.DataFrame(dict(C=g.C.mean(), so_nam=g.ok.sum(), C_gop=g.C2.mean(), C_thap=g.thap.mean(), C_cao=g.cao.mean(), dien_tich_tb=g.tong_dt.mean(), ngo_dau_tb=g.ngo_dau_dt.mean())).reset_index()
    R["trang_thai"] = np.select([R.so_nam > 0, g.an.any().to_numpy(), g.biet.any().to_numpy(), g.gop.any().to_numpy(), g.ho.any().to_numpy()], ["có số", "bị ẩn", "cây khác bị giấu quá nhiều", "chỉ có trong nhóm gộp", "sổ USDA không khép"], "không có dòng"); return R


def cay_bi_giau(N, R, hat):
    """Bao nhiêu hạt–năm có cây khác bị giấu, và C lệch bao nhiêu so với các cách tính khác. Chỉ số của USDA."""
    N = N[N.fips.isin(hat)].reset_index(drop=True); biet, thap, cao, ok = hai_dau(N); ch = (cao - thap)[biet]; c = R[R.C.notna()]; d = (c.C - c.C_gop).abs().dropna(); v = float(c.C.var()) if len(c) > 1 else np.nan
    return [("hạt–năm biết cả ngô và đậu tương", biet.sum()), ("… có cây khác bị giấu, chặn trên > 0", (N.giau[biet] > 0).sum()), ("… cách tính cũ ra đúng 1 mà có cây khác bị giấu", ((cao == 1) & (N.giau > 0) & biet).sum()), (f"… bỏ vì hai đầu của C cách nhau quá {CHENH_C:g}".replace("0.", "0,"), (biet & ~((cao - thap) <= CHENH_C + 1e-12)).sum()), (f"… bỏ vì cây chỉ có số bang chiếm quá {100 * LE_BANG:g}% của bang", (biet & ((cao - thap) <= CHENH_C + 1e-12) & ~(N.le_bang <= LE_BANG + 1e-12)).sum()), ("… tính được C", ok.sum()),
            *[(f"nếu mức là {str(m).replace('.', ',')}: hạt–năm tính được C", ((ch <= m + 1e-12) & (N.le_bang[biet] <= LE_BANG + 1e-12)).sum()) for m in (.05, .2)], ("C cao nhất trừ C, trung bình các hạt", (c.C_cao - c.C).mean()), ("C cao nhất trừ C, lớn nhất", (c.C_cao - c.C).max()), ("C khác C_gop bao nhiêu, trung bình các hạt có cả hai", d.mean()), ("C khác C_gop bao nhiêu, phân vị 95", d.quantile(.95) if len(d) else np.nan), ("độ lệch chuẩn của C giữa các hạt", v ** .5), ("phương sai sai số tối đa / phương sai của C, %", 100 * (CHENH_C / 2) ** 2 / v if v > 0 else np.nan)]


def lam():
    d, khu = doc(); r = gom_loai(d); H = pd.read_csv(tam() / "hat.csv", dtype={"fips": str}); ra, T, CAY, MT, HN, GI = H[["fips"]], [], [], [], [], []
    for moc, nam in CUA_SO_CAY.items():
        q = r[r.nam.isin(nam)]
        if set(q.nam) != set(nam): dung(f"tệp USDA không có đủ các năm {list(nam)}")
        N, kk, kb = trang_thai(q, khu, nam); R = tinh(N); la = sorted(set(R.fips) - set(H.fips)); R = H[["fips"]].merge(R, on="fips", how="left"); R["trang_thai"] = R.trang_thai.fillna("không có dòng"); R["so_nam"] = R.so_nam.fillna(0).astype(int); ten = f"{nam[0]}–{nam[-1]}"
        if (R.C.dropna() > 1 + 1e-9).any() or not (R.C.notna() == (R.trang_thai == "có số")).all(): dung("tỷ trọng ngô–đậu tương ngoài khoảng 0–1 hoặc trạng thái không khớp")
        cot = ["C", "so_nam", "trang_thai"] + (["C_gop", "C_thap", "C_cao", "dien_tich_tb", "ngo_dau_tb"] if moc == NEN_CHINH else []); ra = ra.merge(R[["fips", *cot]].rename(columns={c: c + HAU_TO[moc] for c in cot}), on="fips"); HN.append(N[["fips", "nam", "tong_dt", "ngo_dau_dt", "ngo", "dau", "giau", "le_bang"]].assign(moc=moc))
        c = q[q.cap == "hat"]; CAY.append(c.assign(rieng=c.fips != "", gop=c.fips == "", an=c.an).groupby("cay")[["rieng", "gop", "an"]].sum().reset_index().rename(columns=dict(rieng="hat_nam_co_dong_rieng", gop="dong_nhom_gop", an="dong_bi_an")).assign(ba_nam=ten)); M = N[N.tong_dt > 0]; MT.append(pd.crosstab(M.ngo, M.dau).stack().rename("hat_nam").reset_index().assign(ba_nam=ten))
        D = R.trang_thai.value_counts(); v = R[R.C.notna()]
        GI += [(ten, k, float(x)) for k, x in cay_bi_giau(N, R, H.fips)]; T += [(ten, k, int(x)) for k, x in [("hạt trong bảng nhiệt", len(R)), *[(f"hạt: {k}", x) for k, x in D.items()], ("hạt có số, tổng diện tích trồng bình quân dưới 1.000 mẫu Anh", (v.dien_tich_tb < 1000).sum()), ("khu–năm của ngô và đậu tương có dòng tổng để kiểm sổ", len(kk)), ("… sổ khép kín", sum(kk.values())),
              ("bang–năm của ngô và đậu tương có ước tính cấp hạt hoặc khu", len(kb)), ("… tổng các khu bằng số của bang", sum(kb.values())), ("hạt có trong tệp USDA nhưng không có trong bảng nhiệt", len(la)), ("hạt có thêm số ở bản để so (C_gop)", (R.C.isna() & R.C_gop.notna()).sum())]]
        noi(f"  USDA {ten}: " + "; ".join(f"{k} {x:,}" for k, x in D.items()))
    ghi_csv(ra, tam() / "ngo_dau_hat.csv"); ghi_pq(pd.concat(HN, ignore_index=True), tam() / "usda_hat_nam.parquet"); ghi_csv(pd.concat(CAY), kiem("cay_usda.csv")); ghi_csv(pd.concat(MT), kiem("trang_thai_hat_nam.csv")); ghi_csv(pd.DataFrame(T, columns=["ba_nam", "muc", "so"]), kiem("ngo_dau.csv")); ghi_csv(pd.DataFrame(GI, columns=["ba_nam", "muc", "so"]), kiem("cay_bi_giau.csv"))


if __name__ == "__main__": buoc("5_ngo_dau", ["ngo_dau_hat.csv", "usda_hat_nam.parquet", "kiem/ngo_dau.csv", "kiem/cay_bi_giau.csv", "kiem/cay_usda.csv", "kiem/trang_thai_hat_nam.csv"], lam)
