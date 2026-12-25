"""0_kiem_tep.py [vw | jio | het] [khong_bam] — đủ tệp gốc chưa, đúng cấu trúc chưa, đúng mã băm chưa. Chỉ đọc, không tính gì về ngân hàng hay nhiệt.
Thiếu thì in đúng tên tệp, để vào đâu, lấy ở đâu. Mã thoát: 0 = đủ cho phần được hỏi, 2 = còn thiếu hoặc sai. Kết quả lưu ở tam/kiem_tep.csv."""
import csv, contextlib, hashlib, importlib.util, json, sys
from chung import *

LAY = {"sod": "Mở Terminal, dán: cd ~/Downloads/r15_dung_lai_sat && python3 tai_du_lieu.py sod   (API chính thức của FDIC, khoảng 100 MB). Năm 2005–2025 còn có SOD_2005.csv … SOD_2025.csv trong thư mục Drive của nhóm: "
              "https://drive.google.com/drive/folders/1d8yFea3vXCcUTD1eYfyoBCO0gZ9NuzZI — tải về, để vào tho/sod/.",
       "bls": "Thư mục Drive của nhóm: https://drive.google.com/drive/folders/19HNAww0S5NkcWTcusaW2q7YOWAh2C2pW — mỗi năm một tệp BLS_NĂM.xlsx, tải về, để vào tho/bls/.",
       "gdp": "Drive của nhóm: https://drive.google.com/file/d/1RXGfY645CJNd3OIbZqtko5oRNtj1Ye1u/view (CAGDP1.zip), tải về, KHÔNG giải nén, để vào tho/bea/. Dùng CAGDP9.zip của BEA cũng được.",
       "fdic": "Mở Terminal, dán: cd ~/Downloads/r15_dung_lai_sat && python3 tai_du_lieu.py fdic", "nho": "Mở Terminal, dán: cd ~/Downloads/r15_dung_lai_sat && python3 tai_du_lieu.py nho", "nhiet": "Mở Terminal, dán: cd ~/Downloads/r15_dung_lai_sat && python3 tai_du_lieu.py nhiet",
       "sas": "Tải bằng trình duyệt: https://www.fdic.gov/foia/sod/soddata/sas/historic-sod-1987-to-1993.zip, để vào tho/sod/, không giải nén.",
       "nhom": "Bản của nhóm trên OneDrive hoặc trên Desktop (RQ3_RAW_BO_SUNG_20261222/09_Tmax_hat_ngay). Nếu tệp chỉ có trên mây: trong Finder bấm chuột phải, chọn 'Always Keep on This Device'."}


def nap(ten):
    s = importlib.util.spec_from_file_location("m_" + ten[0], Path(__file__).with_name(ten)); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


class So:
    """Sổ kết quả: mỗi nhóm tệp một dòng."""
    def __init__(self): self.d = []
    def ghi(self, nhom, cho, loi, tot, lay=""):
        self.d.append(dict(nhom=nhom, can_cho=cho, trang_thai="ĐỦ" if not loi else "THIẾU HOẶC SAI", chi_tiet=tot if not loi else "; ".join(loi), lay_o_dau="" if not loi else LAY.get(lay, "")))


def gon_ds(ds, n=12): ds = [str(v) for v in ds]; return ", ".join(ds[:n]) + (f" … (tổng {len(ds)})" if len(ds) > n else "")


def thu(ham, *a):
    """Chạy một hàm đọc, bắt câu 'DỪNG' của nó thay vì thoát."""
    f = io.StringIO()
    try:
        with contextlib.redirect_stdout(f): return ham(*a), None
    except SystemExit: return None, f.getvalue().strip().split("DỪNG: ")[-1]
    except Exception as e: return None, f"{type(e).__name__}: {e}"


# ------------------------------------------------------------------ từng nhóm
def k_fdic(so, tho, nam, cho, cot, ten):
    goc = tho / "fdic/tai_chinh"; thieu, sai = [], []
    for y in nam:
        for q in ("0331", "0630", "0930", "1231"):
            d = f"{y}{q}"; F = sorted(goc.glob(f"fin_{d}_*.csv")); t = goc / f"tong_{d}.json"
            if not F: thieu.append(f"fin_{d}_00000.csv"); continue
            if not t.exists(): thieu.append(t.name); continue
            n = set()
            for f in F:
                co = pd.read_csv(f, nrows=0).columns; v = [c for c in cot + ["REPDTE"] if c not in co]
                if v: sai.append(f"{f.name} thiếu cột {gon_ds(v)}"); break
                n |= set(pd.read_csv(f, usecols=["CERT"]).CERT)
            else:
                tong = json.load(open(t))["meta"]["total"]
                if len(n) != tong: sai.append(f"quý {d}: có {len(n):,} ngân hàng, FDIC báo {tong:,} (thiếu một phần fin_{d}_*.csv)")
    so.ghi(ten, cho, ([f"thiếu trong tho/fdic/tai_chinh/: {gon_ds(thieu)}"] if thieu else []) + sai[:8], f"{len(nam) * 4} quý, {min(nam)}–{max(nam)}, đủ dòng, đủ cột", "fdic")


def k_sod(so, tho, m):
    S = tho / "sod"; z = S / "historic-sod-1987-to-1993.zip"; loi = []
    if not z.exists(): loi = ["thiếu tho/sod/historic-sod-1987-to-1993.zip"]
    else:
        co = zipfile.ZipFile(z).namelist(); t = [f"sodmic{y}.sas7bdat" for y in range(1987, 1994) if f"sodmic{y}.sas7bdat" not in co]; loi = [f"zip thiếu {gon_ds(t)}"] if t else []
        if not loi: _, e = thu(m.doc_sas, z, 1993); loi = [e] if e else []
    so.ghi("Chi nhánh 1987–1993, tệp SAS", "JIO", loi, "7 năm, có loại chi nhánh", "sas"); thieu, khong_loai, sai = [], [], []
    for y in range(1994, 2020):
        api = sorted((S / "api").glob(f"sod_{y}_*.csv")) if (S / "api").exists() else []; dp = duong_dan()["SOD_DU_PHONG"] / f"sod_{y}.parquet"
        if api or (S / f"SOD_{y}.csv").exists() or (S / f"sod_{y}.csv").exists():
            _, e = thu(m.doc_sod, y)
            if e: sai.append(e)
        elif dp.exists() and not tren_may(dp): khong_loai.append(y)
        else: thieu.append(y)
    so.ghi("Chi nhánh 1994–2019", "JIO", ([f"thiếu các năm {gon_ds(thieu, 30)}: cần tho/sod/api/sod_NĂM_*.csv hoặc tho/sod/SOD_NĂM.csv"] if thieu else []) + sai[:5],
           "đủ 26 năm" + (f"; RIÊNG {gon_ds(khong_loai)} dùng tệp dự phòng không có loại chi nhánh (loc_loai = 0)" if khong_loai else ", có loại chi nhánh"), "sod")


def k_bea(so, tho, m1, m3):
    p = tho / "bea/CAGDP2.zip"; loi = []
    if not p.exists(): loi = ["thiếu tho/bea/CAGDP2.zip"]
    else: _, e = thu(lambda: m3.gdp_nong(doc_bea(p))); loi = [e] if e else []
    so.ghi("GDP theo ngành và hạt (CAGDP2)", "JIO", loi, "có dòng nông–lâm–ngư 2001–2019", "nho"); r, e = thu(m1.gdp_thuc)
    so.ghi("GDP thực theo hạt (CAGDP9 hoặc CAGDP1)", "VW", [e] if e else [], r[2] if r else "", "gdp")
    if r and not {y for y in range(2002, 2022)} <= set(r[0].columns): so.d[-1] |= dict(trang_thai="THIẾU HOẶC SAI", chi_tiet="tệp không phủ đủ 2001–2021", lay_o_dau=LAY["gdp"])


def k_bls(so, tho, m1):
    thieu, sai, n = [], [], 0
    for y in range(2002, 2022):
        p = m1.tep_bls(y)
        if p is None: thieu.append(f"BLS_{y}.xlsx"); continue
        r, e = thu(m1.doc_bls, p, y)
        if e: sai.append(e)
        elif len(r) < (100 if duong_dan()["GIA"] else 3000): sai.append(f"{p.name}: chỉ có {len(r)} hạt")
        else: n += 1
    so.ghi("Thất nghiệp theo hạt, 2002–2021", "VW", ([f"thiếu trong tho/bls/: {gon_ds(thieu, 25)}"] if thieu else []) + sai[:5], f"{n} năm, đúng mẫu LAUS", "bls"); r, e = thu(m1.cpi_nam)
    so.ghi("Giá tiêu dùng (CPI chung và lõi)", "VW", [e] if e else ([] if set(range(2002, 2022)) <= set(r.nam) and r[r.nam.between(2002, 2021)].notna().all().all() else ["CPI không đủ 12 tháng cho mọi năm 2001–2021"]), "đủ 2001–2021" if r is not None else "", "nho")


def k_noaa(so, tho, m2, dau=1988):
    """dau: năm đầu phải có. Bài JIO cần từ 1988; phần so hai cách làm (het) cần thêm các năm nền 1981–1994. Trong khoảng 1951–2023 mà các bước sau đọc tới thì không được thủng năm nào."""
    G = tho / "nclimgrid"; nam = sorted(int(p.name) for p in G.iterdir() if re.fullmatch(r"\d{4}", p.name)) if G.exists() else []; dung = [y for y in nam if 1951 <= y <= 2023] or [dau]; thieu = [y for y in range(min(dau, dung[0]), max(2019, dung[-1]) + 1) if y not in nam]
    khuyet = [f"{y}/{b}-{y}{t:02d}-cty-scaled.csv" for y in nam for b in ("tmax", "tmin", "prcp") for t in range(1, 13) if not (G / f"{y}/{b}-{y}{t:02d}-cty-scaled.csv").exists()]
    loi = ([f"thiếu các năm {gon_ds(thieu, 40)} trong tho/nclimgrid/ (cần liền mạch, ít nhất {dau}–2019)"] if thieu else []) + ([f"thiếu {gon_ds(khuyet)}"] if khuyet else [])
    if not (G / "doc/us-state-codes_ncei-to-fips.csv").exists(): loi.append("thiếu tho/nclimgrid/doc/us-state-codes_ncei-to-fips.csv")
    if not loi: _, e = thu(lambda: m2.doc_thang(G, "tmax", nam[0], 2, m2.ma_noaa(G))); loi = [e] if e else []
    so.ghi("Nhiệt và mưa ngày theo hạt của NOAA", "JIO", loi, f"{len(nam)} năm {nam[0]}–{nam[-1]}, mỗi năm 36 tệp" + ("" if nam[0] <= 1951 and nam[-1] >= 2023 else "; phép đoạn năm liền cần 1951–2023, ít năm hơn thì ít đoạn hơn") if nam else "", "nhiet")


def k_prism(so):
    d = duong_dan(); P = [d["TMAX_NGAY"] / "county_daily_tmax_1981_2025.npy", d["TMAX_NGAY"] / "weight_counties.csv", d["NHIET_NHOM"]]; loi = [f"thiếu {p}" for p in P if not p.exists()] + [f"{p} mới chỉ có trên mây" for p in P if p.exists() and tren_may(p)]
    if not loi:
        a = np.load(P[0], mmap_mode="r"); n = len(pd.read_csv(P[1])); ng = len(pd.date_range("1981-01-01", "2025-12-31"))
        if a.shape != (ng, n): loi.append(f"{P[0].name}: cỡ {a.shape}, cần ({ng}, {n})")
        import pyarrow.parquet as pq; t = [c for c in ("county_fips", "year", "days_gt30_year") if c not in pq.ParquetFile(P[2]).schema_arrow.names]; loi += [f"{P[2].name}: thiếu cột {t}"] if t else []
    so.ghi("Nhiệt PRISM của nhóm (Tmax ngày và số ngày trên 30°C)", "VW, JIO", loi, "1981–2025, đúng cỡ", "nhom")


def k_bam(so, tho, viec):
    """So dung lượng và SHA-256 với nhật ký tải. Chỉ xét tệp thuộc phần được hỏi; bỏ qua khối NASS vì r15 không dùng."""
    if duong_dan()["GIA"]: noi("DỮ LIỆU GIẢ (R15_GIA=1): bỏ kiểm băm"); return
    B = {}
    for f in [tho / "NHAT_KY_TAI.csv"] + sorted((tho / "_nhat_ky").glob("*.csv")):
        if f.exists():
            with open(f, encoding="utf-8") as h: B |= {r["tep"]: (int(r["byte"]), r["sha256"]) for r in csv.DictReader(h) if r.get("sha256")}
    B = {t: v for t, v in B.items() if not t.startswith("nass/") and (tho / t).exists() and ("jio" in viec or not t.startswith(("nclimgrid/", "sod/")))}; loi = []; tong = 0
    for t, (n, s) in B.items():
        p = tho / t; tong += n
        if p.stat().st_size != n: loi.append(f"{t}: dung lượng khác lúc tải"); continue
        h = hashlib.sha256()
        with open(p, "rb") as f:
            for k in iter(lambda: f.read(1 << 22), b""): h.update(k)
        if h.hexdigest() != s: loi.append(f"{t}: nội dung khác lúc tải")
    so.ghi("Mã băm so với nhật ký tải", "VW, JIO", ([] if B else ["không có nhật ký tải để so"]) + loi[:10], f"{len(B):,} tệp, {tong / 1e9:.1f} GB, khớp hết", "")


def chay(viec, bam=True):
    tho = duong_dan()["THO"]; so = So()
    if not tho.exists(): dung(f"không thấy thư mục dữ liệu gốc {tho}")
    m1, m2, m3 = nap("1_ngan_hang.py"), nap("2_nhiet.py"), nap("3_trong_so.py"); y = tho / "fdic/tu_dien_risview_properties.yaml"; k = {"vw": m1.COT_VW, "jio": m1.COT_JIO}
    r, e = thu(lambda: [c for v in viec for c in k[v] if m1.ten_chinh_thuc(open(y, encoding="utf-8").read(), c) is None]) if y.exists() else (None, "thiếu tho/fdic/tu_dien_risview_properties.yaml"); so.ghi("Từ điển mã trường FDIC", "VW, JIO", [e] if e else ([f"không có mã {r}"] if r else []), "đủ mã cần dùng", "fdic")
    if "vw" in viec: k_fdic(so, tho, m1.NAM_VW, "VW", m1.COT_VW, "Báo cáo FDIC từng quý 2000–2021")
    if "jio" in viec: k_fdic(so, tho, m1.NAM_JIO, "JIO", m1.COT_JIO, "Báo cáo FDIC từng quý 1990–2019"); k_sod(so, tho, m3); k_noaa(so, tho, m2, 1981 if "vw" in viec else 1988)
    k_bea(so, tho, m1, m3)
    if "vw" in viec: k_bls(so, tho, m1)
    k_prism(so)
    if bam: k_bam(so, tho, viec)
    d = pd.DataFrame(so.d); d = d[d.can_cho.map(lambda c: any(v.upper() in c for v in viec))]; d.to_csv(tam() / "kiem_tep.csv", index=False); noi(f"KIỂM TỆP trong {tho}")
    for r in d.itertuples():
        noi(f"  [{r.trang_thai}] {r.nhom} (cần cho {r.can_cho}): {r.chi_tiet}")
        if r.lay_o_dau: noi(f"      Lấy ở đâu: {r.lay_o_dau}")
    du = {v: not (d.can_cho.str.contains(v.upper()) & (d.trang_thai != "ĐỦ")).any() for v in viec}
    for v, c in du.items(): noi(f"{'ĐỦ' if c else 'CHƯA ĐỦ'} tệp để chạy phần {v.upper()}")
    return all(du.values())


if __name__ == "__main__":
    v = [a for a in sys.argv[1:] if a in ("vw", "jio", "het")] or ["het"]; sys.exit(0 if chay(["vw", "jio"] if "het" in v else v, "khong_bam" not in sys.argv) else 2)
