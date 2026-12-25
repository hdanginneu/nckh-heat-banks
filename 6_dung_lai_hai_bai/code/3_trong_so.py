"""3_trong_so.py — trọng số gán thời tiết của hạt cho ngân hàng theo mạng chi nhánh (JIO), 1987–2019 -> trong_so.parquet, mot_hat.parquet.

Ký hiệu, theo tr. 17–18 của bài: p = tỷ lệ số chi nhánh của ngân hàng nằm ở hạt; g = GDP nông–lâm–ngư của hạt chia tổng của mọi hạt có chi nhánh ngân hàng đó.
  wa = p×g chia tổng p×g (cách hiểu (a))      wb = p×g, không chia (cách (b))      wc = trung bình của p và g (cách (c))
Chỉ đếm chi nhánh loại 11, 12, 24 (đủ dịch vụ kiên cố, đủ dịch vụ trong cửa hàng, văn phòng cho vay), ở 48 bang và DC. Năm nào tệp không có loại chi nhánh thì đếm mọi chi nhánh, loc_loai = 0.
GDP nông–lâm–ngư: BEA CAGDP2, dòng có lời mô tả "Agriculture, forestry, fishing and hunting", trung bình các năm CÓ SỐ trong 2001–2019.

Cách hiểu của người viết, vì đặc tả và bài không nêu:
- Hạt bị che "(D)" suốt 2001–2019: coi như không biết GDP, g = 0, thieu_gdp = 1; các hạt khác của ngân hàng chia nhau phần g. Nếu mọi hạt của ngân hàng đều không có GDP thì dùng p cho cả ba cách.
- Vùng gộp của BEA (Virginia): GDP là của cả vùng. Tính p, g và trọng số cho cả vùng, rồi chia cho từng hạt trong vùng theo số chi nhánh. Nên với hạt trong vùng gộp, cột g và wa là phần của hạt trong số của vùng.
- Trùng cả CERT, BRNUM, hạt và loại trong một năm: coi là một chi nhánh ghi hai lần, giữ một dòng, có đếm. Trùng số BRNUM nhưng khác hạt (1987 có một cặp) thì giữ cả hai.
- trong_bang = 1 nếu năm đó ngân hàng có vay nông nghiệp ở ít nhất một quý (bảng jio_nam). Trước 1990 không có báo cáo tài chính trong bộ đã tải nên ghi 1.
- Connecticut (mục CHỐT CHÍN ĐIỂM của SUA_DOI.md): co_ct = 1 nếu năm đó ngân hàng có chi nhánh ĐƯỢC ĐẾM ở Connecticut; tien_gui_ct = tổng tiền gửi (nghìn USD) của MỌI loại chi nhánh ở Connecticut. Nhận bằng mã bắt đầu bằng 09, trên số chi nhánh gốc, trước mọi phép ghép và chuẩn hoá. Ở đây chỉ ghi cờ, không bỏ dòng nào.
- mot_hat = 1 nếu số hạt trung bình của ngân hàng qua MỌI năm có chi nhánh 1987–2019 bằng đúng 1. Cách này cho số dòng gần bài nhất (xem GIAO_DIEN.md).

Nguồn chi nhánh theo thứ tự ưu tiên: 1987–1993 tệp SAS trong historic-sod-1987-to-1993.zip; từ 1994: sod/api/sod_NĂM_*.csv, rồi sod/SOD_NĂM.csv, rồi parquet không có loại chi nhánh."""
from chung import *

LOAI = (11, 12, 24); NAM_SOD = range(1987, 2020); COT_SOD = ["YEAR", "CERT", "BRNUM", "BRSERTYP", "STCNTYBR", "DEPSUMBR"]


# ------------------------------------------------------------------ đọc tệp chi nhánh
def doc_sas(zip_path, y):
    from pandas.io.sas.sas7bdat import SAS7BDATReader
    z = zipfile.ZipFile(zip_path); ten = f"sodmic{y}.sas7bdat"
    if ten not in z.namelist(): dung(f"{zip_path}: không có {ten}")
    x = SAS7BDATReader(io.BytesIO(z.read(ten))).read(); thieu = [c for c in COT_SOD if c not in x.columns]
    if thieu: dung(f"{ten}: thiếu cột {thieu}")
    return x[COT_SOD]


def doc_csv(f, bat_buoc=True):
    """Tệp CSV của FDIC, từ API hay tệp cả khối: tên cột không phân biệt hoa thường, số có thể có dấu phẩy hàng nghìn."""
    h = pd.read_csv(f, nrows=0, encoding="latin-1").columns; ten = {c: re.sub(r"[^A-Za-z0-9_]", "", c.replace("ï»¿", "")).upper() for c in h}; can = [c for c in h if ten[c] in COT_SOD]; thieu = [c for c in COT_SOD if c not in ten.values()]
    if thieu: dung(f"{f.name}: thiếu cột {thieu}")
    return pd.read_csv(f, usecols=can, dtype=str, encoding="latin-1", keep_default_na=False).rename(columns=ten)[COT_SOD]


def doc_sod(y):
    """Trả (bảng cert, brnum, loai, fips, tien; tên nguồn; có loại chi nhánh hay không; số dòng trùng đã bỏ)."""
    dd = duong_dan(); S = dd["THO"] / "sod"; api = sorted((S / "api").glob(f"sod_{y}_*.csv")) if (S / "api").exists() else []; ca_khoi = next((p for p in (S / f"SOD_{y}.csv", S / f"sod_{y}.csv") if p.exists()), None); dp = dd["SOD_DU_PHONG"] / f"sod_{y}.parquet"; co_loai = True
    if y <= 1993: x = doc_sas(can_tep(S / "historic-sod-1987-to-1993.zip"), y); nguon = "SAS 1987–1993"
    elif api:
        x = pd.concat([doc_csv(f) for f in api], ignore_index=True); tong = json.load(open(can_tep(S / f"tong_{y}.json")))["meta"]["total"]; nguon = "API"
        if len(x.drop_duplicates()) != tong: dung(f"chi nhánh {y}: có {len(x.drop_duplicates()):,} dòng khác nhau, FDIC báo {tong:,}. Tải lại phần còn thiếu trong sod/api.")
    elif ca_khoi: x = doc_csv(ca_khoi); nguon = "tệp cả khối"
    elif dp.exists() and not tren_may(dp): x = pd.read_parquet(dp); x.columns = [c.upper() for c in x.columns]; x["BRSERTYP"] = np.nan; x = x[COT_SOD]; nguon = "parquet không có loại chi nhánh"; co_loai = False
    else: dung(f"thiếu tệp chi nhánh năm {y}: cần sod/api/sod_{y}_*.csv hoặc sod/SOD_{y}.csv. Chạy 0_kiem_tep.py để biết lấy ở đâu.")
    so = lambda c: pd.to_numeric(x[c].str.replace(",", "") if x[c].dtype == object else x[c], errors="coerce")
    if not (so("YEAR") == y).all(): dung(f"chi nhánh {y} ({nguon}): có dòng thuộc năm khác")
    s = pd.DataFrame({"cert": so("CERT").astype("int64"), "brnum": so("BRNUM"), "loai": so("BRSERTYP"), "fips": chuan_ma(so("STCNTYBR")).to_numpy(), "tien": so("DEPSUMBR")}); n = len(s); s = s.drop_duplicates(["cert", "brnum", "loai", "fips"], ignore_index=True)
    if co_loai and s.loai.isna().mean() > .01: dung(f"chi nhánh {y} ({nguon}): {s.loai.isna().mean():.1%} dòng trống loại chi nhánh")
    return s, nguon, co_loai, n - len(s)


# ------------------------------------------------------------------ GDP nông–lâm–ngư và trọng số
def gdp_nong(b):
    """Trung bình 2001–2019 theo vùng BEA, chỉ lấy năm có số. Vùng bị che cả giai đoạn thì trống."""
    g = chi_hat(b[b.Description.str.contains("Agriculture, forestry, fishing and hunting", case=False)])
    if g.LineCode.nunique() != 1 or g.GeoFIPS.duplicated().any(): dung("CAGDP2: không tìm được đúng một dòng nông–lâm–ngư")
    v = g.set_index("GeoFIPS")[[str(y) for y in range(2001, 2020)]]; so = v.apply(pd.to_numeric, errors="coerce"); la = set(v.to_numpy()[so.isna().to_numpy()]) - {"(D)", "(NA)", ""}
    if la: dung(f"CAGDP2: ký hiệu lạ trong ô số: {sorted(la)[:5]}")
    return so.mean(axis=1), so.notna().sum(axis=1)


def tinh_trong_so(s, G, gop, co_loai=True):
    """s: mỗi dòng một chi nhánh (cert, loai, fips) của MỘT năm. G: GDP theo vùng BEA. Ra: một dòng mỗi cặp ngân hàng × hạt có chi nhánh được đếm."""
    s = s[s.fips.str[:2].isin(FIPS48)]; tinh = s.loai.isin(LOAI) if co_loai else pd.Series(True, index=s.index)
    n = s.assign(so_cn=tinh.astype(int)).groupby(["cert", "fips"]).so_cn.agg(so_cn="sum", so_cn_moi_loai="size").reset_index(); n = n[n.so_cn > 0].reset_index(drop=True); n["fips_bea"] = sang_bea(n.fips, gop)
    n["so_hat"] = n.groupby("cert").fips.transform("size"); N = n.groupby("cert").so_cn.transform("sum"); n["p"] = n.so_cn / N; k = [n.cert, n.fips_bea]; nv = n.so_cn.groupby(k).transform("sum"); phan = n.so_cn / nv; dau = ~n.duplicated(["cert", "fips_bea"])
    pv = nv / N; gv = n.fips_bea.map(G).astype(float); n["thieu_gdp"] = gv.isna().astype(int); gv = gv.fillna(0).clip(lower=0); tong = lambda v: v.where(dau, 0).groupby(n.cert).transform("sum")      # mỗi vùng chỉ cộng một lần
    tg = tong(gv); mu = tg <= 0; gt = (gv / tg.where(~mu, 1)).where(~mu, pv); tich = pv * gt; ta = tong(tich)
    n["g"] = gt * phan; n["wa"] = (tich / ta).where(~mu, pv) * phan; n["wb"] = tich.where(~mu, pv) * phan; n["wc"] = ((pv + gt) / 2).where(~mu, pv) * phan
    return n


def dem_mau(j, w, m):
    """Số dòng của các cách hiểu mẫu JIO, để so với bài. Chỉ đếm."""
    b = j[(j.tung_co_nn == 1) & (j.so_quy == 4) & (j.co_bao == 1) & (j.so_quy_nn == 4) & (j.vay_nn_ngoai < .2)][["cert", "nam"]]; u = w[["cert", "nam", "trong_bang"]].drop_duplicates(["cert", "nam"]); co = set(map(tuple, u[["cert", "nam"]].to_numpy())); bang = set(map(tuple, u[u.trong_bang == 1][["cert", "nam"]].to_numpy()))
    D = []; bai = ("167.141", "164.632", "162.154"); P = list(map(tuple, b.to_numpy())); ten = ("cột năm t", "cột t−1", "cột t−1 và t−2")
    for l in (0, 1, 2): q = [x for x in P if all((x[0], x[1] - i) in co for i in range(l + 1))]; D.append(("JIO", f"trọng số của chính năm t−ℓ, {ten[l]}", len(q), len({c for c, _ in q}), f"bài: {bai[l]}"))
    for l in (0, 1, 2): q = [x for x in P if all((x[0], x[1] - i - 1) in bang for i in range(l + 1))]; D.append(("JIO", f"trọng số của năm t−ℓ−1, {ten[l]}", len(q), len({c for c, _ in q}), f"bài: {bai[l]}"))
    mh = set(m.cert[m.mot_hat == 1]); D.append(("JIO", "như dòng trên, ngân hàng đúng một hạt", sum(c in mh for c, _ in q), len({c for c, _ in q} & mh), "bài: 64.404")); ghi_dem("3_trong_so", D)


def chay():
    dd = duong_dan(); tam(); can_tep(dd["TAM"] / "jio_nam.parquet", "Phải chạy 1_ngan_hang.py jio trước."); S = dd["THO"] / "sod"; RA = ["trong_so.parquet", "mot_hat.parquet"]
    d0 = dau_buoc([dd["TAM"] / "jio_nam.parquet", dd["TAM"] / "nhiet_nam.parquet", dd["THO"] / "bea/CAGDP2.zip", S / "historic-sod-1987-to-1993.zip", *sorted((S / "api").glob("sod_*.csv")), *sorted(S.glob("tong_*.json")), *sorted(S.glob("[sS][oO][dD]_*.csv")), *(sorted(dd["SOD_DU_PHONG"].glob("sod_*.parquet")) if dd["SOD_DU_PHONG"].exists() else [])], ["3_trong_so.py"])
    if da_xong("3_trong_so", d0, RA): return
    j = pd.read_parquet(dd["TAM"] / "jio_nam.parquet"); b = doc_bea(can_tep(dd["THO"] / "bea/CAGDP2.zip")); gop, hong = vung_gop(b); G, so_nam = gdp_nong(b); T, Y, ngoai = [], [], 0
    for y in NAM_SOD:
        s, nguon, co_loai, trung = doc_sod(y); w = tinh_trong_so(s, G, gop, co_loai); la_ct = lambda f: f.str[:2] == "09"
        w["co_ct"] = w.cert.isin(w.cert[la_ct(w.fips)]).astype(int); w["tien_gui_ct"] = w.cert.map(s[la_ct(s.fips)].groupby("cert").tien.sum()).fillna(0.); T.append(w.assign(nam=y, loc_loai=int(co_loai))); trong = s.fips.str[:2].isin(FIPS48); la = s.loai.isin(LOAI) if co_loai else True
        Y.append((y, nguon, co_loai, trung, int((~trong).sum()), int((trong & ~la).sum()) if co_loai else 0, s.cert[trong].nunique() - w.cert.nunique()))
    w = pd.concat(T, ignore_index=True); k = j[j.so_quy_nn >= 1][["cert", "nam"]].assign(trong_bang=1); w = w.merge(k, on=["cert", "nam"], how="left"); w["trong_bang"] = np.where(w.nam < NAM_SOD[0] + 3, 1, w.trong_bang.fillna(0)).astype(int)
    ghi_bang(w[["cert", "nam", "fips", "fips_bea", "so_cn", "so_cn_moi_loai", "so_hat", "p", "g", "wa", "wb", "wc", "thieu_gdp", "loc_loai", "trong_bang", "co_ct", "tien_gui_ct"]], "trong_so")
    m = w.drop_duplicates(["cert", "nam"]).groupby("cert").so_hat.agg(so_hat_tb="mean", so_nam="size").reset_index(); m["mot_hat"] = (m.so_hat_tb == 1).astype(int); ghi_bang(m[["cert", "mot_hat", "so_hat_tb", "so_nam"]], "mot_hat"); dem_mau(j, w, m)
    kl = [y for y, _, c, *_ in Y if not c]; tn = sorted({n for _, n, *_ in Y}); hn = set(); p = dd["TAM"] / "nhiet_nam.parquet"
    if p.exists(): hn = set(w.fips) - set(pd.read_parquet(p, columns=["fips"]).fips)
    nh = w.groupby(["cert", "nam"]).thieu_gdp.agg(["max", "min"]); g48 = G[G.index.str[:2].isin(FIPS48)]
    ghi_y("3_trong_so", [("Nguồn chi nhánh", "; ".join(f"{n}: " + (f"{min(v)}–{max(v)}" if len(v) > 1 else str(v[0])) for n in tn for v in [[y for y, q, *_ in Y if q == n]]), ""), ("Năm không lọc được loại chi nhánh (loc_loai = 0)", ", ".join(map(str, kl)) or "không", "các năm này đếm mọi chi nhánh"), ("Dòng chi nhánh ghi trùng đã bỏ", sum(v[3] for v in Y), ""),
        ("Chi nhánh ngoài 48 bang và DC đã bỏ", sum(v[4] for v in Y), ""), ("Chi nhánh không thuộc loại 11, 12, 24 đã bỏ", sum(v[5] for v in Y), ""), ("Ngân hàng–năm chỉ có chi nhánh loại khác nên không có trọng số", sum(v[6] for v in Y), ""),
        ("Vùng BEA (48 bang, DC) bị che GDP nông nghiệp suốt 2001–2019", int(g48.isna().sum()), f"trên {len(g48):,} vùng; {int((so_nam[g48.index] == 19).sum()):,} vùng có đủ 19 năm"), ("Ngân hàng–năm có ít nhất một hạt không biết GDP", int((nh["max"] == 1).sum()), f"trên {len(nh):,}; hạt đó nhận g = 0"),
        ("Ngân hàng–năm mà mọi hạt đều không biết GDP", int((nh["min"] == 1).sum()), "dùng tỷ lệ chi nhánh"), ("Hạt có chi nhánh nhưng không có trong tệp BEA", len(set(w.fips_bea) - set(G.index)), ", ".join(sorted(set(w.fips_bea) - set(G.index))[:20])), ("Hạt có chi nhánh nhưng không có trong bảng nhiệt", len(hn) if p.exists() else "chưa có nhiet_nam", ", ".join(sorted(hn)[:20])),
        ("Ngân hàng–năm có chi nhánh được đếm ở Connecticut", int(w.drop_duplicates(["cert", "nam"]).co_ct.sum()), "chỉ ghi cờ co_ct, chưa bỏ"), ("Ngân hàng–năm có tiền gửi ở Connecticut nhưng ở loại chi nhánh không được đếm", int(((w.co_ct == 0) & (w.tien_gui_ct > 0)).groupby([w.cert, w.nam]).any().sum()), "chỉ ghi ở tien_gui_ct"),
        ("Tên trong vùng gộp của BEA không tra được mã", "; ".join(hong) or "không", "")]); ghi_xong("3_trong_so", d0, RA)


if __name__ == "__main__": chay()
