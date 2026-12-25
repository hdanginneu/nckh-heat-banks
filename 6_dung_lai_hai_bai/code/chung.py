"""chung.py — việc chung của các bước dữ liệu 0_ đến 3_: mã bang, mã hạt, vùng gộp của BEA, ghi bảng, ghi số đếm."""
import hashlib, io, json, os, re, sys, time, zipfile
from pathlib import Path
import numpy as np, pandas as pd
from duong_dan import duong_dan, tren_may

# ------------------------------------------------------------------ mã bang và mã hạt
BANG = dict(AL="01", AK="02", AZ="04", AR="05", CA="06", CO="08", CT="09", DE="10", DC="11", FL="12", GA="13", HI="15", ID="16", IL="17", IN="18", IA="19", KS="20", KY="21", LA="22",
            ME="23", MD="24", MA="25", MI="26", MN="27", MS="28", MO="29", MT="30", NE="31", NV="32", NH="33", NJ="34", NM="35", NY="36", NC="37", ND="38", OH="39", OK="40", OR="41",
            PA="42", RI="44", SC="45", SD="46", TN="47", TX="48", UT="49", VT="50", VA="51", WA="53", WV="54", WI="55", WY="56")
CHU48 = set(BANG) - {"AK", "HI"}                                  # 48 bang liền nhau và DC
FIPS48 = {BANG[b] for b in CHU48}
# Mã cũ hoặc mã gõ sai thấy trong tệp FDIC (đã đối chiếu bằng tên hạt trong chính tệp đó), đổi về mã hạt mà tệp nhiệt và tệp BEA dùng
MA_CU = {"51515": "51019",                                        # thành phố Bedford nhập vào hạt Bedford, 2013
         "51560": "51005",                                        # Clifton Forge nhập vào Alleghany, 2001
         "51780": "51083",                                        # South Boston nhập vào Halifax, 1995
         "46113": "46102",                                        # Shannon đổi tên thành Oglala Lakota, 2015
         "12025": "12086",                                        # Dade đổi thành Miami-Dade, 1997
         "37000": "37067", "42915": "42091"}                      # "Forsyth" NC và "Montgomery" PA, gõ sai số trong tệp chi nhánh 1990–1993
LEXINGTON, ROCKBRIDGE = "51678", "51163"                          # tệp nhiệt NOAA không có thành phố Lexington; hạt Rockbridge bao quanh nó
# Connecticut: FDIC, NOAA, BEA dùng 8 hạt cũ; bản đồ PRISM của nhóm và tệp thất nghiệp của BLS dùng 9 vùng quy hoạch mới. Mỗi hạt cũ lấy từ các vùng mới chiếm phần lớn hạt đó
CT_CU = {"09001": ["09120", "09190"], "09003": ["09110"], "09005": ["09160"], "09007": ["09130"], "09009": ["09140", "09170"], "09011": ["09180"], "09013": ["09110"], "09015": ["09150"]}


def chuan_ma(so):
    """Chuỗi mã hạt 5 chữ số; trống nếu không đọc được. Nhận số, chuỗi số hoặc số thực."""
    x = pd.to_numeric(pd.Series(so).reset_index(drop=True), errors="coerce"); tot = x.notna() & (x > 0) & (x < 100000)
    s = pd.Series(np.where(tot, x.where(tot, 0).astype("int64").astype(str).str.zfill(5), ""), dtype=object)
    s = s.replace(MA_CU); s.index = getattr(so, "index", s.index); return s


# ------------------------------------------------------------------ đọc tệp BEA và bảng vùng gộp
TEN_HI = {"maui": "15009", "kalawao": "15005"}
VA_THANH_PHO = dict(alexandria="51510", bedford="51515", bristol="51520", buenavista="51530", charlottesville="51540", chesapeake="51550", colonialheights="51570", covington="51580",
                    danville="51590", emporia="51595", fairfax="51600", fallschurch="51610", franklin="51620", fredericksburg="51630", galax="51640", hampton="51650", harrisonburg="51660",
                    hopewell="51670", lexington="51678", lynchburg="51680", manassas="51683", manassaspark="51685", martinsville="51690", newportnews="51700", norfolk="51710", norton="51720",
                    petersburg="51730", poquoson="51735", portsmouth="51740", radford="51750", richmond="51760", roanoke="51770", salem="51775", staunton="51790", suffolk="51800",
                    virginiabeach="51810", waynesboro="51820", williamsburg="51830", winchester="51840")
VA_HAT_GOP = dict(albemarle="51003", alleghany="51005", augusta="51015", campbell="51031", carroll="51035", dinwiddie="51053", fairfax="51059", frederick="51069", greensville="51081",
                  henry="51089", jamescity="51095", montgomery="51121", pittsylvania="51143", princegeorge="51149", princewilliam="51153", roanoke="51161", rockbridge="51163",
                  rockingham="51165", southampton="51175", spotsylvania="51177", washington="51191", wise="51195", york="51199")
gon = lambda s: re.sub(r"[^a-z]", "", s.lower())


def doc_bea(zip_path):
    """Đọc bảng mọi vùng trong tệp zip của BEA. Mã vùng thành chuỗi 5 số, bỏ các dòng chú thích ở cuối tệp. Ô giữ nguyên dạng chữ."""
    z = zipfile.ZipFile(zip_path); ten = [n for n in z.namelist() if re.search(r"ALL_AREAS.*\.csv$", n)] or [n for n in z.namelist() if re.search(r"^CAGDP\d+_[A-Z]{2}_\d{4}_\d{4}\.csv$", n)]
    if not ten: raise ValueError(f"{zip_path}: không thấy tệp ALL_AREAS trong zip")
    b = pd.concat([pd.read_csv(io.BytesIO(z.read(n)), encoding="latin-1", dtype=str, skipinitialspace=True, keep_default_na=False) for n in ten], ignore_index=True)
    b.columns = [c.strip() for c in b.columns]; b["GeoFIPS"] = b.GeoFIPS.str.strip().str.strip('"').str.strip(); b = b[b.GeoFIPS.str.fullmatch(r"\d{5}")].copy()
    for c in ("GeoName", "LineCode", "Description", "Unit"): b[c] = b[c].astype(str).str.strip()
    return b


def chi_hat(b): return b[~b.GeoFIPS.str.endswith("000") & (b.GeoFIPS.str[:2].astype(int) <= 56)]


def vung_gop(b):
    """Từ tên vùng trong tệp BEA dựng bảng hạt thật -> mã gộp của BEA. Tên đầu là hạt, các tên sau là thành phố độc lập.
    Ví dụ 'Augusta, Staunton + Waynesboro, VA*' -> 51015, 51790, 51820 cùng nằm trong 51907. Tên không tra được thì báo ở danh sách thứ hai."""
    ra, hong = {}, []
    for ma, ten in chi_hat(b)[["GeoFIPS", "GeoName"]].drop_duplicates().itertuples(index=False):
        if " + " not in ten: continue
        bang = re.search(r",\s*([A-Z]{2})\*?\s*$", ten); than = re.sub(r",\s*[A-Z]{2}\*?\s*$", "", ten); phan = [p.strip() for p in re.split(r"\s\+\s|,\s", than) if p.strip()]
        for i, p in enumerate(phan):
            k = gon(re.sub(r"\bCity$", "", p)) if i else gon(p)       # "Fairfax City" là thành phố; "James City" (đứng đầu) là tên hạt
            f = (TEN_HI if bang and bang[1] == "HI" else (VA_THANH_PHO if i else VA_HAT_GOP)).get(k)
            if f: ra[f] = ma
            else: hong.append(f"{ma}: {p}")
    return ra, hong


def sang_bea(fips, gop): return pd.Series(fips).map(lambda f: gop.get(f, f))


# ------------------------------------------------------------------ ghi bảng, số đếm, nhật ký
DAU_GIA = "LA_DU_LIEU_GIA.txt"                                    # gia_tep.py ghi tệp này cạnh thư mục tho/ giả
_da_kiem = set()


def khong_tron(dd=None):
    """Không cho dữ liệu giả và dữ liệu thật dùng chung thư mục. Dấu loại dữ liệu nằm ở tam/LOAI_DU_LIEU.txt."""
    dd = dd or duong_dan(); t, k = dd["TAM"], (str(dd["TAM"]), dd["GIA"])
    if k in _da_kiem: return
    la_gia = (dd["THO"].parent / DAU_GIA).exists(); mac = Path.home() / "Downloads/r15_dung_lai_sat"; f = t / "LOAI_DU_LIEU.txt"; ten = "GIẢ" if dd["GIA"] else "THẬT"
    if la_gia and not dd["GIA"]: sys.exit(f"DỪNG: {dd['THO']} là dữ liệu GIẢ nhưng R15_GIA không bằng 1. Mở cửa sổ Terminal mới để bỏ các biến R15_* rồi chạy lại.")
    if dd["GIA"] and not la_gia and dd["THO"].resolve() == (mac / "tho").resolve(): sys.exit("DỪNG: R15_GIA=1 nhưng R15_THO đang trỏ vào dữ liệu thật.")
    if dd["GIA"] and t.resolve() == (mac / "tam").resolve(): sys.exit("DỪNG: R15_GIA=1 nhưng R15_TAM là thư mục của dữ liệu thật. Đặt R15_TAM sang chỗ khác.")
    t.mkdir(parents=True, exist_ok=True)
    if f.exists() and f.read_text(encoding="utf-8").strip() != ten: sys.exit(f"DỪNG: {t} đang chứa bảng dựng từ dữ liệu {f.read_text(encoding='utf-8').strip()}, còn lần chạy này là dữ liệu {ten}. Đổi R15_TAM hoặc xoá thư mục đó.")
    f.write_text(ten + "\n", encoding="utf-8"); _da_kiem.add(k)


def tam():
    khong_tron(); return duong_dan()["TAM"]


def bam(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for k in iter(lambda: f.read(1 << 22), b""): h.update(k)
    return h.hexdigest()


def ghi_bang(df, ten):
    """Ghi parquet qua tệp tạm rồi mới đổi tên, để bị ngắt giữa chừng không để lại tệp hỏng."""
    p = tam() / f"{ten}.parquet"; q = p.with_name(p.name + ".dang_ghi"); df.reset_index(drop=True).to_parquet(q, index=False); os.replace(q, p); noi(f"đã ghi {p.name}: {len(df):,} dòng, {df.shape[1]} cột"); return p


def thay_dong(ten, buoc, dong, cot):
    """Bảng chữ do nhiều bước cùng ghi: bỏ mọi dòng cũ của bước này rồi thêm dòng mới, nên không bao giờ lẫn số của lần chạy trước."""
    p = tam() / ten; cu = pd.read_csv(p, dtype=str, keep_default_na=False) if p.exists() else pd.DataFrame(columns=cot)
    if list(cu.columns) != cot: cu = pd.DataFrame(columns=cot)
    q = p.with_name(p.name + ".dang_ghi"); pd.concat([cu[cu.tu_buoc != buoc], pd.DataFrame(dong, columns=cot).astype(str)], ignore_index=True).to_csv(q, index=False); os.replace(q, p)


def ghi_dem(buoc, dong):
    """buoc: bước đang chạy (1_vw, 1_jio, 3_trong_so). dong: danh sách (bai, tên bước lọc, số dòng, số ngân hàng, ghi chú) -> dem_hang.csv."""
    thay_dong("dem_hang.csv", buoc, [(*d, buoc) for d in dong], ["bai", "buoc", "dong", "ngan_hang", "ghi_chu", "tu_buoc"])
    for b, s, n, k, g in dong: noi(f"  [{b}] {s}: {n:,} dòng, {k:,} ngân hàng" + (f" ({g})" if g else ""))


def ghi_y(buoc, dong):
    """dong: danh sách (mục, giá trị, ghi chú) -> ghi_chu_du_lieu.csv, để báo cáo chép lại."""
    thay_dong("ghi_chu_du_lieu.csv", buoc, [(buoc, *d) for d in dong], ["tu_buoc", "muc", "gia_tri", "ghi_chu"])
    for a, b, c in dong: noi(f"  {a}: {b}" + (f" ({c})" if c else ""))


# ------------------------------------------------------------------ bỏ qua bước đã xong
def dau_buoc(tep_vao, tep_code):
    """Dấu của một bước: nội dung các tệp code của phần dữ liệu và tên, dung lượng, giờ sửa của mọi tệp vào."""
    h = hashlib.sha256()
    for c in sorted({"chung.py", "duong_dan.py", *tep_code}): h.update(c.encode() + (Path(__file__).with_name(c)).read_bytes())
    for f in sorted(map(Path, tep_vao)):
        s = f.stat() if f.exists() else None; h.update(f"{f}|{s.st_size if s else 'thiếu'}|{s.st_mtime_ns if s else ''}\n".encode())
    return h.hexdigest()


def da_xong(buoc, dau, ra):
    """True nếu lần trước đã làm xong bước này với đúng code và tệp vào hiện nay, và các bảng ra còn nguyên. Đặt R15_LAM_LAI=1 để làm lại từ đầu."""
    p = tam() / "dau" / f"{buoc}.json"
    if os.environ.get("R15_LAM_LAI") == "1" or not p.exists(): return False
    try: j = json.loads(p.read_text(encoding="utf-8"))
    except ValueError: return False
    if j.get("dau") != dau or any(not (tam() / t).exists() or bam(tam() / t) != j.get("ra", {}).get(t) for t in ra): return False
    noi(f"{buoc}: đã làm xong lúc {j.get('luc')}, code và tệp vào không đổi, dùng lại {', '.join(ra)}"); return True


def ghi_xong(buoc, dau, ra):
    p = tam() / "dau" / f"{buoc}.json"; p.parent.mkdir(exist_ok=True); q = p.with_name(p.name + ".dang_ghi"); q.write_text(json.dumps(dict(dau=dau, luc=time.strftime("%d/%m/%Y %H:%M:%S"), ra={t: bam(tam() / t) for t in ra}), ensure_ascii=False, indent=1), encoding="utf-8"); os.replace(q, p)


def noi(m):
    m = f"{time.strftime('%H:%M:%S')} {m}"; print(m, flush=True)
    with open(tam() / "nhat_ky_du_lieu.txt", "a", encoding="utf-8") as h: h.write(time.strftime("%d/%m/%Y ") + m + "\n")


def dung(m): noi("DỪNG: " + m); sys.exit(2)


def can_tep(p, viec=""):
    p = Path(p)
    if not p.exists(): dung(f"thiếu tệp {p}. {viec} Chạy 0_kiem_tep.py để biết tệp nào còn thiếu và lấy ở đâu.")
    if p.is_file() and tren_may(p): dung(f"{p} mới chỉ có trên mây. Trong Finder bấm chuột phải, chọn 'Always Keep on This Device' rồi chạy lại.")
    return p
