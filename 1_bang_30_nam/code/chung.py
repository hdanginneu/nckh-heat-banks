"""chung.py — phần dùng chung của r18: mã bang và mã hạt, danh sách lý do loại, đọc số, ghi tệp, dấu của lần chạy."""
import hashlib, json, os, re, sys, time
from pathlib import Path
import numpy as np, pandas as pd
from duong_dan import duong_dan, tren_may

CODE = Path(__file__).resolve().parent
CHI_DE_THU = {"gia_bang30.py", "ban_doc_lap.py", "tu_kiem.py", "tai_bo_sung.py", "tao_bo_chung.py", "gia_lai.py"}      # không nằm trong đường chạy thật nên không nằm trong mã băm của lần chạy
NAM_BC = range(1990, 2026)                                         # báo cáo cuối năm đọc vào
NAM = range(1995, 2025)                                            # năm nóng t của bảng
DE_DANH = 2025                                                     # vay nông nghiệp của năm này để ngoài: không nằm trong bảng nào, chỉ ở de_danh_2025.parquet
NAM_SOD = range(1994, 2024)                                        # chi nhánh 30/6 năm t−1
NAM_G = range(1981, 2026)                                          # nhiệt và mưa
NAM_HS = range(1981, 1995)                                         # hằng số thời tiết: mức thường của hạt, độ lệch chuẩn, +1°C, năm nóng phân vị 90
NAM_QT = range(1981, 2025)                                         # quán tính của nhiệt, để chọn độ dài khối: không đọc 2025
NGUONG = 29.0                                                      # °C, thước nóng chính
TU_2001, NUA_SAU = 2001, 2010                                      # năm đầu của mẫu từ 2001 và của nửa sau
NEN_CHINH, NEN_SO, NEN_2001, NEN_NUA_SAU = 1991, 1992, 1997, 2006  # năm bắt đầu tìm ba báo cáo nền: bản chính, bản để so, bản cho mẫu từ 2001, bản cho nửa sau
SO_BC_NEN = 3
CUA_SO_CAY = {m: range(m, m + SO_BC_NEN) for m in (NEN_CHINH, NEN_2001, NEN_NUA_SAU)}      # diện tích trồng USDA: đúng ba năm của biến nền
CHENH_C, LE_BANG = .10, .05                                         # ngô–đậu tương: khoảng cách lớn nhất giữa C thấp nhất và cao nhất; tỷ phần lớn nhất của cây chỉ có số bang (lý do: đầu tệp 5_ngo_dau.py)
THUONG_MAI = ("N", "NM", "SM")                                     # lớp ngân hàng thương mại của FDIC

# ------------------------------------------------------------------ mã bang, vùng, mã hạt
BANG = dict(AL="01", AK="02", AZ="04", AR="05", CA="06", CO="08", CT="09", DE="10", DC="11", FL="12", GA="13", HI="15", ID="16", IL="17", IN="18", IA="19", KS="20", KY="21", LA="22",
            ME="23", MD="24", MA="25", MI="26", MN="27", MS="28", MO="29", MT="30", NE="31", NV="32", NH="33", NJ="34", NM="35", NY="36", NC="37", ND="38", OH="39", OK="40", OR="41",
            PA="42", RI="44", SC="45", SD="46", TN="47", TX="48", UT="49", VT="50", VA="51", WA="53", WV="54", WI="55", WY="56")
CHU48 = set(BANG) - {"AK", "HI"}; FIPS48 = {BANG[b] for b in CHU48}; CHU_TU_MA = {v: k for k, v in BANG.items()}
VUNG = {b: v for v, s in {"New England": "CT ME MA NH RI VT", "Middle Atlantic": "NJ NY PA", "East North Central": "IL IN MI OH WI", "West North Central": "IA KS MN MO NE ND SD", "South Atlantic": "DE DC FL GA MD NC SC VA WV",
                          "East South Central": "AL KY MS TN", "West South Central": "AR LA OK TX", "Mountain": "AZ CO ID MT NV NM UT WY", "Pacific": "CA OR WA"}.items() for b in s.split()}      # chín vùng của Cục Điều tra Dân số
# Mã cũ -> mã trong bảng nhiệt (bản đồ hạt 2024 của Cục Điều tra Dân số). Mỗi dòng: mã mới, chuyện gì đã xảy ra. Số dòng và số tiền đổi mã được đếm và in ở mỗi lần chạy.
DOI_MA = {"12025": ("12086", "Dade đổi tên thành Miami-Dade, 1997"), "46113": ("46102", "Shannon đổi tên thành Oglala Lakota, 2015"), "51515": ("51019", "thành phố Bedford nhập vào hạt Bedford, 2013"),
          "51560": ("51005", "thành phố Clifton Forge nhập vào hạt Alleghany, 2001"), "51780": ("51083", "thành phố South Boston nhập vào hạt Halifax, 1995"), "51123": ("51800", "hạt Nansemond nhập vào thành phố Suffolk, 1974"),
          "46131": ("46071", "Washabaugh nhập vào hạt Jackson, 1983"), "29193": ("29186", "Ste. Genevieve đổi số mã, 1979"), "32025": ("32510", "hạt Ormsby nhập vào thành phố Carson City, 1969"), "30113": ("30031", "phần vườn quốc gia Yellowstone ở Montana nhập vào hạt Gallatin, 1997")}
HAT_MOI = {"08014": "Broomfield, tách từ bốn hạt năm 2001. Trước 2001 chi nhánh ở đó mang mã hạt cũ (Boulder, Adams, Jefferson, Weld), các hạt này vẫn có trong bảng nhiệt nên không cần đổi mã"}

# ------------------------------------------------------------------ lý do loại, xét theo đúng thứ tự này; mỗi dòng nhận lý do ĐẦU TIÊN mắc phải
LY_DO = ["không có báo cáo cuối năm t−1", "năm t−1 không phải ngân hàng thương mại", "năm t−1 không phải ngân hàng cộng đồng", "Connecticut", "chưa đủ ba báo cáo nền trước năm t−1", "thiếu biến nền",
         "không có tiền gửi chi nhánh ngày 30/6 năm t−1", "tiền gửi không ghép được với hạt nào có nhiệt và mưa", "thiếu vay nông nghiệp hoặc tổng dư nợ ở t hay t−1", "tổng dư nợ không dương ở t hay t−1"]
COT_BANG = ["cert", "rssdid", "year", "hq_state", "hq_fips", "division", "cb_l1", "vao_mau", "ly_do_loai", "SHR", "SHR_l1", "DSHR", "A", "A_l1", "O", "O_l1", "TL", "TL_l1", "DLA", "DLO", "DLR", "trang_thai_A", "NPL_tong", "NPL_nn", "NCO", "FS",
            "quy_mo_nen", "thanh_khoan_nen", "vi_do", "z_quy_mo", "z_thanh_khoan", "z_vi_do", "nen_nam_dau", "nen_nam_cuoi", "FS_9294", "log_ts_l1", "thanh_khoan_l1", "du_no_ts_l1", "mua_z", "mua_z2", "C0", "C0_chac", "von_nen", "z_von", "FS_t4_t2", "von_l1"]
COT_NUA = ["cert", "FS", "quy_mo_nen", "thanh_khoan_nen", "vi_do", "z_quy_mo", "z_thanh_khoan", "z_vi_do", "nen_nam_dau", "nen_nam_cuoi", "vao_tu", "C0", "C0_chac", "von_nen", "z_von"]
TEP_RA = ["bang30.parquet", "nen_nua_sau.parquet", "nen_tu_2001.parquet", "W30.npz", "hat.csv", "G30.npz", "don_vi.json"]         # tên cố định theo mục 3 của DAC_TA.md
TEP_THEM = ["hang_so_hat.csv", "muc_nam.parquet", "de_danh_2025.parquet", "co_phu.parquet", "quan_tinh_nong.json", "ngo_dau_hat.csv"]                       # tệp thêm; hang_so.json do bước 7 ghi, sau khi đã kiểm


def chuan_ma(so):
    """Mã hạt 5 chữ số NHƯ KHAI BÁO, chưa đổi mã; chuỗi rỗng nếu không đọc được."""
    x = pd.to_numeric(pd.Series(so), errors="coerce"); tot = x.notna() & (x > 0) & (x < 100000)
    return pd.Series(np.where(tot, x.where(tot, 0).astype("int64").astype(str).str.zfill(5), ""), index=x.index, dtype=object)


def doi_ma(f): return f.replace({k: v[0] for k, v in DOI_MA.items()})


# ------------------------------------------------------------------ nhật ký, dừng, ghi tệp
def tam(): p = duong_dan()["TAM"]; p.mkdir(parents=True, exist_ok=True); return p


def noi(m):
    print(f"{time.strftime('%H:%M:%S')} {m}", flush=True)
    with open(tam() / "nhat_ky.txt", "a", encoding="utf-8") as h: h.write(time.strftime("%d/%m/%Y %H:%M:%S ") + m + "\n")


def dung(m): noi("DỪNG: " + m); sys.exit(2)


def bam(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for k in iter(lambda: f.read(1 << 22), b""): h.update(k)
    return h.hexdigest()


def thay_tep(p, viet):
    """Ghi qua tệp tạm rồi mới đổi tên, để bị ngắt giữa chừng không để lại tệp hỏng."""
    p.parent.mkdir(parents=True, exist_ok=True); q = p.with_name("dang_ghi_" + p.name); viet(q); os.replace(q, p); return p


def ghi_pq(df, p): return thay_tep(p, lambda q: df.reset_index(drop=True).to_parquet(q, index=False))
def ghi_csv(df, p): return thay_tep(p, lambda q: df.to_csv(q, index=False))
def ghi_json(o, p): return thay_tep(p, lambda q: q.write_text(json.dumps(o, ensure_ascii=False, indent=1, default=lambda x: x.item() if hasattr(x, "item") else str(x)), encoding="utf-8"))
def doc_json(p): return json.loads(Path(p).read_text(encoding="utf-8"))
def kiem(ten): return tam() / "kiem" / ten


# ------------------------------------------------------------------ dấu của lần chạy
def bam_code(): return {f.name: bam(f) for f in sorted([*CODE.glob("*.py"), CODE.parent / "chay.sh"]) if f.exists() and f.name not in CHI_DE_THU}


def lan_chay():
    """Thông tin của lần chạy do 0_kiem_tep.py ghi. Code hoặc tệp vào đã đổi từ lúc đó thì dừng."""
    f = tam() / "lan_chay.json"
    if not f.exists(): dung("chưa có lan_chay.json. Chạy bằng lệnh: bash chay.sh")
    L = doc_json(f)
    if L["code"] != bam_code(): dung("code đã đổi từ lúc kiểm tệp. Chạy lại: bash chay.sh")
    if L["du_lieu_gia"] != duong_dan()["GIA"]: dung("loại dữ liệu (thật/giả) khác lúc kiểm tệp. Chạy lại: bash chay.sh")
    for t in L["tep_vao"]:
        p = Path(t["duong_dan"])
        if not p.exists() or p.stat().st_size != t["dung_luong"] or p.stat().st_mtime_ns != t["sua_ns"]: dung(f"tệp vào {p} đã đổi hoặc mất từ lúc kiểm tệp. Chạy lại: bash chay.sh")
    return L


def tep_vao(nhom):
    """Các tệp vào của một nhóm, đúng danh sách đã kiểm ở bước 0."""
    return [Path(t["duong_dan"]) for t in lan_chay()["tep_vao"] if t["nhom"] == nhom]


def buoc(ten, ra, lam):
    """Chạy một bước. Bỏ qua nếu bước đã xong trong ĐÚNG lần chạy này (cùng code, cùng tệp vào) và các tệp ra còn nguyên."""
    L = lan_chay(); f = tam() / "xong" / f"{ten}.json"; t0 = time.time()
    if f.exists():
        x = doc_json(f)
        if x["ma"] == L["ma"] and set(x["tep"]) == set(ra) and all((tam() / t).exists() and bam(tam() / t) == h for t, h in x["tep"].items()): noi(f"{ten}: đã xong lúc {x['luc']}, dùng lại"); return
        f.unlink()
    noi(f"{ten}: bắt đầu"); lam(); thieu = [t for t in ra if not (tam() / t).exists()]
    if thieu: dung(f"{ten}: không sinh ra {thieu}")
    if lan_chay()["ma"] != L["ma"]: dung(f"{ten}: lần chạy đã đổi giữa chừng")
    ghi_json(dict(ma=L["ma"], luc=time.strftime("%d/%m/%Y %H:%M:%S"), giay=round(time.time() - t0, 1), tep={t: bam(tam() / t) for t in ra}), f); noi(f"{ten}: xong, {time.time() - t0:.0f} giây")
