"""1_ngan_hang.py [vw | jio] — bảng ngân hàng × năm cho hai bài, từ báo cáo tài chính quý của FDIC. Không ghi gì thì làm cả hai.

vw  -> vw_nam.parquet (2000–2021, báo cáo quý 4), vi_mo.parquet (GDP thực và thất nghiệp theo hạt), cpi_nam.parquet
jio -> jio_nam.parquet (1990–2019, bốn quý gộp lại), dem_khong_nx.csv (đếm dòng nợ xấu bằng 0)
Cả hai ghi số dòng sau từng bước lọc vào dem_hang.csv, và in tên chính thức của mọi mã trường lấy từ từ điển của FDIC (ma_fdic.csv).

Cách hiểu của người viết, vì đặc tả và bài không nêu:
- Hạt trụ sở = mã bang (từ STALP) + CNTYNUM ba chữ số. STCNTY trả tên hạt nên không dùng. Lãnh thổ ngoài 50 bang và DC (PR, GU …) để trống mã hạt. Mã cũ đổi theo bảng MA_CU trong chung.py.
- Trùng dòng y hệt trong một quý thì bỏ bớt và đếm. Cùng CERT mà số khác nhau thì dừng. Số dòng còn lại phải đúng bằng số FDIC báo (tong_*.json).
- Vốn cấp 1 = RBCT1J, tài sản có rủi ro = RWAJ: đây là hai số làm nên tỷ lệ RBC1RWAJ của FDIC. RWAJ = 0 (ngân hàng chọn chuẩn vốn đơn giản từ 2020) thành trống.
- Quá hạn vay nông nghiệp: mỗi quý dùng bộ cột thường (P9AG, NAAG) nếu có đủ cả hai, không thì bộ cột ngân hàng nhỏ (P9AGSM, NAAGSM). Không có bộ nào đủ thì coi là không báo, không đổi thành 0.
- Vay nông nghiệp nước ngoài (LNAGFOR) trống nghĩa là ngân hàng không có văn phòng nước ngoài: tính là 0 khi lấy tỷ lệ.
- Trung bình bốn quý chỉ tính khi có đủ bốn quý và quý nào cũng có số.
- "Ngân hàng thương mại" = lớp N, NM, SM. so_quy của JIO chỉ đếm quý mà ngân hàng thuộc ba lớp này. Lớp, bang, hạt, tài sản lấy ở quý cuối cùng có báo cáo trong năm."""
from chung import *

# mã trường: (cụm phải có trong tên chính thức, dùng làm gì)
MA = {"CERT": ("Certificate", "khoá ngân hàng"), "STALP": ("STATE ALPHA", "bang trụ sở"), "CNTYNUM": ("County Number", "số hạt trụ sở trong bang"), "BKCLASS": ("INSTITUTION CLASS", "lớp ngân hàng"),
      "CB": ("Community Bank", "cờ ngân hàng cộng đồng"), "ASSET": ("Total assets", "tài sản"), "ASSET5": ("TOTAL ASSETS-CAVG5", "tài sản bình quân của FDIC"), "LNLSGR": ("LOANS AND LEASES-TOTAL", "tổng dư nợ"),
      "LNATRES": ("ALLOW FOR LOANS LOSS", "quỹ dự phòng"), "NETINC": ("Net income", "lãi cộng dồn từ đầu năm; quý 4 là cả năm"), "RBCT1J": ("TIER 1 RBC", "vốn cấp 1"), "RWAJ": ("RWA-ADJUST", "tài sản có rủi ro"),
      "RBC1RWAJ": ("TIER 1 RBC RATIO", "tỷ lệ vốn cấp 1 của FDIC (trống khi chọn chuẩn đơn giản)"), "IDT1RWAJR": ("TIER 1 RISK-BASED CAPITAL RATIO", "tỷ lệ vốn cấp 1 của FDIC (0 khi chọn chuẩn đơn giản)"),
      "ROA": ("Return on assets", "ROA của FDIC"), "CBLRIND": ("Community Bank Ratio", "chọn chuẩn vốn đơn giản"), "NCLNLS": ("TOTAL N/C-LOANS", "nợ xấu: quá hạn từ 90 ngày + ngừng tính lãi"),
      "ORE": ("OTHER REAL ESTATE OWNED", "bất động sản siết nợ"), "P3LNLS": ("30-89 DAYS P/D-LOANS", "quá hạn 30–89 ngày"), "NPERF": ("NONPERF ASSETS", "tổng tài sản không sinh lời do FDIC cộng"),
      "LNAG": ("AGRICULTURAL LOANS", "vay sản xuất nông nghiệp, không bảo đảm bằng đất"), "LNAGFOR": ("AGRICULTURAL LOANS-FOR", "vay nông nghiệp nước ngoài"),
      "P9AG": ("90+ DAYS P/D-AGRICULTURAL", "vay NN quá hạn từ 90 ngày, bộ cột thường"), "NAAG": ("NONACCRUAL-AGRICULTURAL", "vay NN ngừng tính lãi, bộ cột thường"),
      "P9AGSM": ("90+ DAYS P/D-AG LNS*SMALL", "vay NN quá hạn từ 90 ngày, bộ cột ngân hàng nhỏ"), "NAAGSM": ("NONACCRUAL-AG LNS*SMALL", "vay NN ngừng tính lãi, bộ cột ngân hàng nhỏ")}
CHU = {"STALP", "BKCLASS", "CB"}; QUY = ("0331", "0630", "0930", "1231"); THUONG_MAI = ("N", "NM", "SM")
COT_VW = ["CERT", "STALP", "CNTYNUM", "BKCLASS", "CB", "ASSET", "ASSET5", "LNLSGR", "LNATRES", "NETINC", "RBCT1J", "RWAJ", "RBC1RWAJ", "IDT1RWAJR", "ROA", "CBLRIND", "NCLNLS", "ORE", "P3LNLS", "NPERF"]
COT_JIO = ["CERT", "STALP", "CNTYNUM", "BKCLASS", "ASSET", "LNLSGR", "LNAG", "LNAGFOR", "P9AG", "NAAG", "P9AGSM", "NAAGSM"]
NAM_VW, NAM_JIO = range(2000, 2022), range(1990, 2020)


# ------------------------------------------------------------------ đọc
def ten_chinh_thuc(yaml, ma):
    """Tên (title) của một mã trong từ điển FDIC. Đọc bằng biểu thức chính quy vì máy không chắc có thư viện yaml."""
    m = re.search(rf"(?ms)^ {{6}}{ma}:\s*$(.*?)(?=^ {{6}}\S|\Z)", yaml); t = re.search(r"(?m)^ {8}title:\s*(.*?)\s*$", m[1]) if m else None; return t[1].strip("'\"") if t else None


def in_tu_dien(cot, buoc):
    y = open(can_tep(duong_dan()["THO"] / "fdic/tu_dien_risview_properties.yaml"), encoding="utf-8").read(); T = []
    noi("Tên chính thức của các mã FDIC đang dùng (từ điển risview_properties.yaml):")
    for c in cot:
        t = ten_chinh_thuc(y, c)
        if t is None: dung(f"từ điển FDIC không có mã {c}")
        if MA[c][0].lower() not in t.lower(): dung(f"mã {c} có tên chính thức '{t}', không có cụm '{MA[c][0]}' như mong đợi: mã có thể đã đổi nghĩa")
        T.append((c, t, MA[c][1])); noi(f"  {c:10s} {t:40s} -> {MA[c][1]}")
    thay_dong("ma_fdic.csv", buoc, [(*t, buoc) for t in T], ["ma", "ten_chinh_thuc", "dung_lam_gi", "tu_buoc"])


def tep_fdic(nam):
    """Mọi tệp FDIC mà một phần cần, để biết tệp vào có đổi so với lần chạy trước không."""
    F = duong_dan()["THO"] / "fdic"; Q = {f"{y}{q}" for y in nam for q in QUY}; T = F / "tai_chinh"
    return [F / "tu_dien_risview_properties.yaml"] + [p for p in (T.iterdir() if T.exists() else []) if re.fullmatch(r"(fin_\d{8}_\d+\.csv|tong_\d{8}\.json)", p.name) and p.name.split("_")[1][:8] in Q]


def doc_quy(goc, d, cot):
    """Mọi phần của một quý. Trả (bảng, số dòng trùng y hệt đã bỏ). Kiểm cột, kiểm trùng CERT, kiểm đủ dòng."""
    F = sorted(goc.glob(f"fin_{d}_*.csv"))
    if not F: dung(f"thiếu fdic/tai_chinh/fin_{d}_00000.csv")
    T = []
    for f in F:
        co = pd.read_csv(f, nrows=0).columns; thieu = [c for c in cot + ["REPDTE"] if c not in co]
        if thieu: dung(f"{f.name}: thiếu cột {thieu}")
        T.append(pd.read_csv(f, usecols=cot + ["REPDTE"], dtype={c: str for c in CHU | {"REPDTE"}}, keep_default_na=False, na_values=[""]))
    x = pd.concat(T, ignore_index=True)
    if not (x.REPDTE == d).all(): dung(f"fin_{d}: có dòng thuộc kỳ khác")
    n = len(x); x = x.drop_duplicates(ignore_index=True); bo = n - len(x)
    if x.CERT.duplicated().any(): dung(f"fin_{d}: cùng CERT nhưng số khác nhau, ví dụ {x.CERT[x.CERT.duplicated()].head(3).tolist()}")
    tong = json.load(open(can_tep(goc / f"tong_{d}.json")))["meta"]["total"]
    if len(x) != tong: dung(f"fin_{d}: có {len(x):,} ngân hàng, FDIC báo {tong:,}")
    x["fips"] = chuan_ma(x.STALP.map(BANG).fillna("x") + x.CNTYNUM.map(lambda v: f"{int(v):03d}" if v == v and v > 0 else "x")); return x.drop(columns="REPDTE"), bo


# ------------------------------------------------------------------ Vollmar–Wening
def nx_vw(x):
    """Năm cách cộng nợ xấu toàn ngân hàng của một quý, nghìn USD."""
    return pd.DataFrame({"cert": x.CERT, "nx_a": x.NCLNLS, "nx_b": x.NCLNLS + x.ORE, "nx_c": x.NCLNLS + x.ORE + x.P3LNLS, "nx_d": x.NCLNLS + x.P3LNLS, "nx_f": x.NPERF})


def nam_vw(goc, y):
    Q = {}; bo = 0
    for q in QUY: Q[q], b = doc_quy(goc, f"{y}{q}", COT_VW); bo += b
    x = Q["1231"]; d = pd.DataFrame({"cert": x.CERT.astype("int64"), "nam": y, "fips": x.fips, "stalp": x.STALP.fillna(""), "bkclass": x.BKCLASS.fillna(""), "cb": pd.to_numeric(x.CB), "ts": x.ASSET, "ts_bq": x.ASSET5, "du_no": x.LNLSGR, "du_phong": x.LNATRES,
                                     "lai": x.NETINC, "von1": x.RBCT1J, "rwa": x.RWAJ.where(x.RWAJ > 0), "roa_fdic": x.ROA, "von1_rwa_fdic": x.RBC1RWAJ, "von1_rwa_id": x.IDT1RWAJR, "cblr": x.CBLRIND})
    n4 = nx_vw(x).set_index("cert"); g = pd.concat([nx_vw(v) for v in Q.values()]).groupby("cert"); n, tb = g.size(), g.mean().where(g.count() == 4)
    for c in n4: d[f"{c}_q4"] = d.cert.map(n4[c]); d[f"{c}_tb4"] = d.cert.map(tb[c])
    d["so_quy"] = d.cert.map(n).astype(int); return d, bo


def lam_vw():
    dd = duong_dan(); goc = dd["THO"] / "fdic/tai_chinh"; in_tu_dien(COT_VW, "1_vw"); T = []; bo = 0
    for y in NAM_VW: d, b = nam_vw(goc, y); T.append(d); bo += b
    v = pd.concat(T, ignore_index=True); v["mau_vw"] = (v.stalp.isin(CHU48) & (v.bkclass != "NC")).astype(int); gop, _ = gop_bea(); v["fips_bea"] = sang_bea(v.fips, gop); ghi_bang(v, "vw_nam")
    ghi_y("1_vw", [("Báo cáo FDIC 2000–2021, dòng trùng y hệt đã bỏ", bo, "")] + [(f"Ngân hàng chọn chuẩn vốn đơn giản, quý 4/{y}", int((v.cblr[v.nam == y] == 1).sum()), "tài sản có rủi ro để trống") for y in (2020, 2021)])
    s = v[v.nam.between(2002, 2021)]; co = lambda d: (len(d), d.cert.nunique()); D = [("VW", "mọi dòng quý 4, 2002–2021", *co(s), ""), ("VW", "trụ sở ở 48 bang và DC", *co(s[s.stalp.isin(CHU48)]), "")]
    s = s[s.mau_vw == 1]; D.append(("VW", "bỏ lớp NC, không có bảo hiểm", *co(s), "bài: 143.126 / 10.326")); s = s[s.cb == 1]; D.append(("VW", "ngân hàng cộng đồng", *co(s), "bài: 129.948 / 9.377"))
    for l in (1, 2): k = v[["cert", "nam", "du_no", "ts", "du_phong", "nx_a_q4"]].copy(); k["nam"] += l; s = s.merge(k.rename(columns={c: f"{c}_{l}" for c in k.columns[2:]}), on=["cert", "nam"], how="left")
    s = s[(s.du_no_1 > 0) & (s.du_no_2 > 0) & (s.ts_2 > 0) & s.du_phong_1.notna() & s.nx_a_q4.notna() & s.nx_a_q4_1.notna() & s.lai.notna() & (s.ts_bq > 0)]; D.append(("VW", "đủ dữ liệu năm t−1 và t−2, chưa xét vốn, GDP, thất nghiệp, nhiệt", *co(s), "bài: 127.195 / 9.259"))
    D.append(("VW", "… và có tỷ lệ vốn cấp 1 / tài sản có rủi ro", *co(s[s.rwa.notna()]), "mất phần chọn chuẩn đơn giản 2020–2021")); D.append(("VW", "… (không xét vốn) và bỏ Connecticut", *co(s[s.stalp != "CT"]), "xem GIAO_DIEN.md: có thể bài mất Connecticut vì đổi mã hạt")); ghi_dem("1_vw", D); return v


# ------------------------------------------------------------------ JIO
def quy_nn(x):
    """Nợ xấu vay nông nghiệp của một quý và nguồn của nó."""
    a, b = x.P9AG.notna() & x.NAAG.notna(), x.P9AGSM.notna() & x.NAAGSM.notna()
    return np.where(a, x.P9AG + x.NAAG, np.where(b, x.P9AGSM + x.NAAGSM, np.nan)), np.where(a, "thuong", np.where(b, "SM", "khong")), int((a & b).sum())


def nam_jio(goc, y):
    T = []; bo = hai = 0
    for i, q in enumerate(QUY):
        x, b = doc_quy(goc, f"{y}{q}", COT_JIO); bo += b; x = x[x.BKCLASS.isin(THUONG_MAI)].copy(); x["nx"], x["nguon"], h = quy_nn(x); hai += h; x["quy"] = i; T.append(x)
    x = pd.concat(T, ignore_index=True).sort_values(["CERT", "quy"]); x = x.assign(duong=(x.LNAG > 0).astype(int), la_thuong=x.nguon == "thuong", la_sm=x.nguon == "SM"); g = x.groupby("CERT"); cuoi = g.tail(1).set_index("CERT"); so = g.size(); du = (so == 4) & (g.LNAG.count() == 4)
    a, b = g.la_thuong.any(), g.la_sm.any(); nguon = pd.Series(np.select([a & b, a, b], ["lan", "thuong", "SM"], "khong"), index=so.index); tong = g.LNAG.sum()
    d = pd.DataFrame({"nam": y, "fips": cuoi.fips, "stalp": cuoi.STALP.fillna(""), "bkclass": cuoi.BKCLASS, "so_quy": so, "so_quy_nn": g.duong.sum(), "co_bao": (g.nx.count() == so).astype(int), "nguon_qh": nguon, "du_no_nn_tb4": g.LNAG.mean().where(du),
                      "nx_tb4": g.nx.mean().where(du & (g.nx.count() == 4)), "vay_nn_ngoai": g.LNAGFOR.sum() / tong.where(tong > 0), "ts": cuoi.ASSET.astype(float), "du_no": cuoi.LNLSGR.astype(float)})
    d.index.name = "cert"; d = d.reset_index(); d["cert"] = d.cert.astype("int64"); return d, bo, hai


def lam_jio():
    dd = duong_dan(); goc = dd["THO"] / "fdic/tai_chinh"; in_tu_dien(COT_JIO, "1_jio"); T = []; bo = hai = 0
    for y in NAM_JIO: d, b, h = nam_jio(goc, y); T.append(d); bo += b; hai += h
    j = pd.concat(T, ignore_index=True); co = lambda d: (len(d), d.cert.nunique()); D = [("JIO", "ngân hàng thương mại (N, NM, SM) có ít nhất một quý, 1990–2019", *co(j), "")]
    j = j[j.stalp.isin(CHU48)].copy(); D.append(("JIO", "trụ sở ở 48 bang và DC", *co(j), "")); j["ty_le_bp"] = 1e4 * j.nx_tb4 / j.du_no_nn_tb4.where(j.du_no_nn_tb4 > 0); j["tung_co_nn"] = j.cert.map(j.groupby("cert").so_quy_nn.max() > 0).astype(int)
    ghi_bang(j[["cert", "nam", "fips", "stalp", "bkclass", "nx_tb4", "du_no_nn_tb4", "ty_le_bp", "so_quy", "so_quy_nn", "tung_co_nn", "co_bao", "nguon_qh", "vay_nn_ngoai", "ts", "du_no"]], "jio_nam")
    ghi_y("1_jio", [("Báo cáo FDIC 1990–2019, dòng trùng y hệt đã bỏ", bo, ""), ("Dòng quý có cả hai bộ cột quá hạn nông nghiệp", hai, "dùng bộ cột thường"), ("Ngân hàng–năm đổi bộ cột giữa năm", int((j.nguon_qh == "lan").sum()), "vẫn cộng bình thường"),
                    *[(f"Bộ cột quá hạn nông nghiệp, {a}–{b}", "; ".join(f"{t}: {int((j.nguon_qh[j.nam.between(a, b)] == k).sum()):,}" for k, t in (("thuong", "bộ cột thường"), ("SM", "bộ cột ngân hàng nhỏ"), ("lan", "cả hai trong năm"), ("khong", "không có bộ nào"))), "số ngân hàng–năm") for a, b in ((1990, 2000), (2001, 2019))],
                    ("Ngân hàng–năm có quý không báo quá hạn nông nghiệp ở cả hai bộ cột", int((j.co_bao == 0).sum()), "để trống, không đổi thành 0"), ("Ngân hàng–năm thiếu quý", int((j.so_quy < 4).sum()), "bài loại các dòng này")])
    s = j[j.tung_co_nn == 1]; D.append(("JIO", "từng có vay nông nghiệp trong 1990–2019", *co(s), "")); s = s[s.so_quy == 4]; D.append(("JIO", "đủ bốn quý", *co(s), "")); s = s[s.co_bao == 1]; D.append(("JIO", "có báo quá hạn và ngừng tính lãi", *co(s), ""))
    s = s[s.du_no_nn_tb4 > 0]; D.append(("JIO", "vay nông nghiệp trung bình năm > 0", *co(s), "")); s = s[s.so_quy_nn == 4]; D.append(("JIO", "vay nông nghiệp > 0 ở cả bốn quý", *co(s), "xem GIAO_DIEN.md")); s = s[s.vay_nn_ngoai < .2]; D.append(("JIO", "vay nông nghiệp nước ngoài dưới 20%", *co(s), "bài, cột năm t: 167.141"))
    D.append(("JIO", "… hoặc dưới 10%", *co(s[s.vay_nn_ngoai < .1]), "ghi chú Bảng 1 của bài")); ghi_dem("1_jio", D)
    s = s.assign(co_ngan_hang=pd.cut(s.ts, [-1, 1e5, 3e5, 1e6, 1e7, np.inf], labels=["dưới 100 triệu USD", "100–300 triệu", "300 triệu–1 tỷ", "1–10 tỷ", "trên 10 tỷ"]).astype(str), ty_trong_nn=np.where(s.du_no_nn_tb4 <= .05 * s.du_no, "vay NN tới 5% dư nợ", "vay NN trên 5% dư nợ"), k=(s.nx_tb4 == 0).astype(int))
    s.groupby(["nam", "co_ngan_hang", "ty_trong_nn"]).agg(so_dong=("k", "size"), so_dong_nx_bang_0=("k", "sum")).reset_index().to_csv(tam() / "dem_khong_nx.csv", index=False); return j


# ------------------------------------------------------------------ GDP, thất nghiệp, lạm phát
def gop_bea():
    """Bảng hạt thật -> vùng gộp, đọc từ tệp BEA nào đang có."""
    B = duong_dan()["THO"] / "bea"; p = next((B / f for f in ("CAGDP9.zip", "CAGDP1.zip", "CAGDP2.zip") if (B / f).exists()), None)
    if p is None: dung("thiếu bea/CAGDP9.zip, CAGDP1.zip hoặc CAGDP2.zip")
    return vung_gop(doc_bea(can_tep(p)))


def gdp_thuc():
    """Tốc độ tăng GDP thực mọi ngành theo vùng BEA, %. Chọn dòng bằng LỜI MÔ TẢ (GDP thực, đô la chuỗi), không bằng số dòng."""
    B = duong_dan()["THO"] / "bea"; p = next((B / f for f in ("CAGDP9.zip", "CAGDP1.zip") if (B / f).exists()), None)
    if p is None: dung("thiếu GDP thực theo hạt: cần bea/CAGDP9.zip hoặc bea/CAGDP1.zip. Chạy 0_kiem_tep.py để biết lấy ở đâu.")
    b = doc_bea(can_tep(p)); mo = b.Description + " | " + b.Unit; c = mo.str.contains("chained", case=False) & mo.str.contains(r"real gdp|all industry total", case=False) & ~mo.str.contains("index", case=False); g = b[c]
    if g.LineCode.nunique() != 1 or g.GeoFIPS.duplicated().any(): dung(f"{p.name}: không tìm được đúng một dòng GDP thực; thấy {sorted(set(mo[c]))}")
    g = chi_hat(g); nam = sorted(k for k in g.columns if re.fullmatch(r"\d{4}", k)); v = g.set_index("GeoFIPS")[nam].apply(pd.to_numeric, errors="coerce"); v = v.where(v > 0); t = 100 * (v / v.shift(axis=1) - 1); t.columns = t.columns.astype(int)
    return t.iloc[:, 1:], vung_gop(b), f"{p.name}: {mo[c].iloc[0]}"


def tep_bls(y):
    B = duong_dan()["THO"] / "bls"; F = [p for p in (sorted(B.iterdir()) if B.exists() else []) if re.fullmatch(rf"(?i)(BLS[_-]?{y}|laucnty{y % 100:02d}|laucnty{y})\.xlsx?", p.name)]; return F[0] if F else None


def doc_bls(p, y):
    """Một sổ LAUS năm. Nhận dòng dữ liệu bằng nội dung (mã bang, mã hạt, tên hạt), không dựa vào vị trí dòng tiêu đề. Bốn cột số cuối: lực lượng lao động, có việc, thất nghiệp, tỷ lệ."""
    x = pd.read_excel(p, header=None, dtype=object); s = x.map(lambda v: "" if v is None or v != v else str(v).strip()); so = lambda c, n: c.str.fullmatch(rf"\d{{1,{n}}}(\.0)?"); vt = None
    for i in range(s.shape[1] - 2):
        if (so(s[i], 2) & so(s[i + 1], 3) & s[i + 2].str.contains(r"[A-Za-z]")).sum() > .5 * len(s): vt = i; break
    if vt is None: dung(f"{p.name}: không tìm thấy các cột mã bang, mã hạt, tên hạt")
    k = so(s[vt], 2) & so(s[vt + 1], 3) & s[vt + 2].str.contains(r"[A-Za-z]"); s = s[k]; cot = [c for c in s.columns if c > vt + 2 and (s[c] != "").mean() > .5]; nam = next((c for c in cot if s[c].str.fullmatch(r"(19|20)\d\d(\.0)?").mean() > .9), None)
    if nam is None or (pd.to_numeric(s[nam]).astype(int) != y).any(): dung(f"{p.name}: cột năm không phải {y}")
    cot = [c for c in cot if c > nam]
    if len(cot) != 4: dung(f"{p.name}: sau cột năm có {len(cot)} cột số, cần 4 (lực lượng lao động, có việc, thất nghiệp, tỷ lệ)")
    v = s[cot].apply(lambda c: pd.to_numeric(c.str.replace(",", ""), errors="coerce")); v.columns = ["ll", "cv", "tn", "tl"]; r = 100 * v.tn / v.ll; ok = r.notna() & v.tl.notna()
    if ok.sum() == 0 or ((r - v.tl).abs()[ok] <= .06).mean() < .99: dung(f"{p.name}: cột tỷ lệ không bằng thất nghiệp / lực lượng lao động; thứ tự cột khác mẫu LAUS")
    f = chuan_ma(s[vt].str.replace(r"\.0$", "", regex=True).str.zfill(2) + s[vt + 1].str.replace(r"\.0$", "", regex=True).str.zfill(3)); d = v.assign(fips=f.to_numpy()); d = d[d.fips != ""]
    g = d.groupby("fips"); r = g[["ll", "tn"]].sum(min_count=1); r["tl"] = g.tl.first().where(g.size() == 1, 100 * r.tn / r.ll); return r      # hai mã cũ và mới cùng về một hạt: gộp theo số người


def that_nghiep(p, y):
    """Tỷ lệ thất nghiệp theo hạt, %. Tệp LAUS hiện nay ghi Connecticut theo 9 vùng quy hoạch mới cho MỌI năm; 8 hạt cũ được ghép lại theo số người thất nghiệp và lực lượng lao động."""
    r = doc_bls(p, y); c = {k: v for k, v in CT_CU.items() if k not in r.index and all(x in r.index for x in v)}; s = r.tl.copy()
    for k, v in c.items(): s[k] = 100 * r.tn[v].sum() / r.ll[v].sum()
    return s, len(c)


def cpi_nam():
    """Lạm phát năm = % thay đổi của trung bình 12 tháng. Năm không đủ 12 tháng thì để trống."""
    B = duong_dan()["THO"] / "bls"; r = {}
    for ten, cot in (("loi", "lp_loi"), ("chung", "lp_chung")):
        F = sorted(B.glob(f"cpi_{ten}_*.json")); m = {}
        if not F: dung(f"thiếu bls/cpi_{ten}_*.json")
        for f in F:
            j = json.load(open(f))
            if j.get("status") != "REQUEST_SUCCEEDED": dung(f"{f.name}: BLS báo lỗi, không phải số liệu")
            for a in j["Results"]["series"][0]["data"]:
                if re.fullmatch(r"M(0[1-9]|1[0-2])", a["period"]): m[int(a["year"]), a["period"]] = float(a["value"])
        s = pd.Series(m); g = s.groupby(level=0); tb = g.mean().where(g.size() == 12); tb = tb.reindex(range(tb.index.min(), tb.index.max() + 1)); r[cot] = 100 * (tb / tb.shift() - 1)
    d = pd.DataFrame(r); d.index.name = "nam"; return d.dropna(how="all").reset_index()


def lam_vi_mo(v):
    t, (gop, hong), nguon = gdp_thuc(); nam = list(NAM_VW)[1:]; U = {}; thieu = []; ct = 0
    for y in nam:
        p = tep_bls(y)
        if p is None: thieu.append(y); continue
        U[y], ct = that_nghiep(can_tep(p), y)
    can = [y for y in thieu if y >= 2002]
    if can: dung("thiếu thất nghiệp theo hạt các năm " + ", ".join(map(str, can)) + ": cần bls/BLS_NĂM.xlsx. Chạy 0_kiem_tep.py để biết lấy ở đâu.")
    hat = sorted(set(t.index) - set(gop.values()) | set(gop) | set().union(*[set(u.index) for u in U.values()])); m = pd.DataFrame([(f, y) for f in hat for y in nam], columns=["fips", "nam"]); m["fips_bea"] = sang_bea(m.fips, gop); cg = t.stack(); cu = pd.concat(U).swaplevel()
    m["gdp_tt"] = cg.reindex(pd.MultiIndex.from_arrays([m.fips_bea, m.nam])).to_numpy(); m["that_nghiep"] = cu[~cu.index.duplicated()].reindex(pd.MultiIndex.from_arrays([m.fips, m.nam])).to_numpy(); ghi_bang(m, "vi_mo")
    c = cpi_nam(); ghi_bang(c, "cpi_nam"); s = v[(v.mau_vw == 1) & (v.cb == 1) & v.nam.between(2002, 2021)].merge(m[["fips", "nam", "gdp_tt", "that_nghiep"]], on=["fips", "nam"], how="left"); lac = sorted(set(s.fips) - set(m.fips))
    ghi_y("1_vi_mo", [("GDP thực lấy từ", nguon, ""), ("Hạt nằm trong vùng gộp của BEA", len(gop), f"{len(set(gop.values()))} vùng; nhận tốc độ tăng của cả vùng"), ("Tên trong vùng gộp không tra được mã", "; ".join(hong) or "không", ""), ("Hạt trụ sở không có trong tệp GDP và thất nghiệp", len(lac), ", ".join(lac[:20])),
                      ("Thất nghiệp: hạt cũ của Connecticut ghép từ vùng mới", ct, "tệp LAUS dùng mã mới cho mọi năm"), ("Dòng VW cộng đồng 2002–2021 thiếu tăng trưởng GDP", int(s.gdp_tt.isna().sum()), ""), ("Dòng VW cộng đồng 2002–2021 thiếu thất nghiệp", int(s.that_nghiep.isna().sum()), ""), ("Lạm phát, các năm", f"{c.nam.min()}–{c.nam.max()}", "")])


def chay(viec):
    B = duong_dan()["THO"]
    if "vw" in viec:
        ra = ["vw_nam.parquet", "vi_mo.parquet", "cpi_nam.parquet"]; d = dau_buoc(tep_fdic(NAM_VW) + sorted((B / "bea").glob("CAGDP*.zip")) + sorted((B / "bls").glob("*")), ["1_ngan_hang.py"])
        if not da_xong("1_vw", d, ra): lam_vi_mo(lam_vw()); ghi_xong("1_vw", d, ra)
    if "jio" in viec:
        ra = ["jio_nam.parquet", "dem_khong_nx.csv"]; d = dau_buoc(tep_fdic(NAM_JIO), ["1_ngan_hang.py"])
        if not da_xong("1_jio", d, ra): lam_jio(); ghi_xong("1_jio", d, ra)


if __name__ == "__main__": chay([a for a in sys.argv[1:] if a in ("vw", "jio")] or ["vw", "jio"])
