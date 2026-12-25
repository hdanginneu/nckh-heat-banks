"""loi.py — lõi ước lượng của r15 (người B viết, 23/12/2026; lập SAU khi nhóm đã thấy kết quả r9, r10, r11).

Có gì trong tệp:
  1. đường dẫn, kiểm băm, nhật ký, đọc ghi bảng, bảng kiểm rò rỉ, danh sách chỗ khác quy tắc
  2. số in trong hai bài (đích để so)
  3. chốt cách hiểu: chưa ghi lựa chọn xuống tệp (chỉ dựa vào số dòng và thống kê mô tả) thì KHÔNG hàm nào chịu tính hệ số của nóng; mức A, B, C, D là nhãn, không chặn bước sau (SUA_DOI.md, V4)
  4. khử hiệu ứng ngân hàng, hiệu ứng năm và các cột phụ (chính xác, không lặp)
  5. sai số cụm một chiều (ngân hàng) và hai chiều (ngân hàng, năm)
  6. đường cong thời gian kiểu R ns(year, df = 4)
  7. tác động +1°C, luôn tách hai phần GDD và EDD
  8. gán thời tiết hạt cho ngân hàng; tráo năm (đều từ mọi hoán vị, SUA_DOI.md V1); tráo khối năm (QUY_TAC_CHIA_DU_LIEU.md, R2); đoạn năm liền
  9. bảng chéo: tính mọi lần tráo mà không phải chạy lại hồi quy
 10. so hai cách làm: D0, D★, D1, D0 − D1, hai cách kiểm, khoảng tin cậy, 16 hồi quy, Shapley, quán tính của phần dư theo vùng

Thử trên dữ liệu giả: thu_uoc_luong.py."""
import copy, os, sys, json, time, hashlib, tempfile, itertools, importlib.util
from pathlib import Path
from math import factorial
import numpy as np, pandas as pd, scipy.sparse as sp
from scipy.stats import t as tdist, beta as betad

CODE = Path(__file__).resolve().parent; GOI = CODE.parent
if str(CODE) not in sys.path: sys.path.insert(0, str(CODE))
from duong_dan import duong_dan, tren_may                                     # người A viết; GIAO_DIEN.md nói các bước gọi loi.duong_dan()
os.environ.setdefault("RQ3_R9_OUT", str(Path(tempfile.gettempdir()) / "r15_fa_core"))   # fa_core tạo thư mục này khi nạp; không cho nó đụng thư mục của r9
import fa_core as fc

HAT_GIONG = 20261222                                                           # hạt giống tráo năm, mục 5.1 của THIET_KE.md
R_TRAO = int(os.environ.get("R15_R", "1000"))
DUNG_CONG = 3                                                                  # mã thoát khi một bước tự dừng vì thiếu kết quả của bước trước hoặc bảng đã đổi (không phải lỗi máy)
NEN_THOI_TIET = (1981, 1994)                                                   # mức tăng khi +1°C ở phần so D tính từ nhiệt của những năm này (QUY_TAC_CHIA_DU_LIEU.md, R1 điểm 2)
KHOI_CHON, KHOI_IN = (2, 3), (1, 6)                                            # độ dài khối (năm) được đem chọn cho phép tráo ở phần D | chỉ in cạnh (QUY_TAC_CHIA_DU_LIEU.md, R2)
SAI_SO_BANG = 1e-10                                                            # hai thống kê lệch nhau dưới mức tương đối này thì coi là bằng nhau (SUA_DOI.md V1)


# ================================================================== 1. đường dẫn, băm, nhật ký, đọc ghi
def la_gia(): return duong_dan()["GIA"]


def dung(thong_bao, ma=1):
    print("DỪNG: " + thong_bao, flush=True); sys.exit(ma)


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for k in iter(lambda: f.read(1 << 20), b""): h.update(k)
    return h.hexdigest()


TEP_PHAI_BAM = ("THIET_KE.md", "SUA_DOI.md", "GIAO_DIEN.md", "QUY_TAC_CHIA_DU_LIEU.md", "chay.sh")          # cùng mọi tệp code/*.py: thiếu một tệp trong PLAN.sha256 cũng không cho chạy dữ liệu thật


def kiem_bam():
    """So mã băm mọi tệp ghi trong PLAN.sha256 (đường dẫn tính từ thư mục gói). Dữ liệu giả thì bỏ qua. Trả số tệp đã khớp."""
    if la_gia(): print("DỮ LIỆU GIẢ (R15_GIA=1): bỏ kiểm băm", flush=True); return 0
    f = GOI / "PLAN.sha256"
    if not f.exists(): dung("chưa có PLAN.sha256 trong thư mục gói, nên chưa được chạy dữ liệu thật.")
    H = [d.split(None, 1) for d in f.read_text(encoding="utf-8").splitlines() if d.strip() and not d.startswith("#")]
    co = {n.strip().lstrip("*") for _, n in H}; phai = [*TEP_PHAI_BAM, *(f"code/{x.name}" for x in sorted(CODE.glob("*.py")))]; thieu = [x for x in phai if x not in co]
    if thieu: dung(f"PLAN.sha256 chưa ghi mã băm của: {', '.join(thieu)}. Lệnh lập lại tệp này nằm ở README.md, mục 'Khoá gói'.")
    sai = [n.strip().lstrip("*") for h, n in H if not (GOI / n.strip().lstrip("*")).exists() or sha(GOI / n.strip().lstrip("*")) != h]
    if sai: dung(f"tệp khác bản đã băm: {', '.join(sai)}")
    print(f"Kiểm băm: khớp {len(H)} tệp", flush=True); return len(H)


def kiem_loai_du_lieu():
    """Không cho trộn dữ liệu giả với dữ liệu thật. Bảng giả luôn đi kèm tam/dich_gia.json (do gia_bang.py ghi). Sau đó khoá đường dẫn đầu vào."""
    co = (duong_dan()["TAM"] / "dich_gia.json").exists()
    if la_gia() and not co: dung("R15_GIA=1 nhưng thư mục tam không có dich_gia.json. Chạy: python3 -B gia_bang.py dich")
    if not la_gia() and co: dung("thư mục tam đang chứa bảng GIẢ (có dich_gia.json). Đặt R15_TAM sang thư mục của dữ liệu thật.")
    khoa_dau_vao()


def khoa_dau_vao():
    """Ghi loại dữ liệu và mọi đường dẫn đầu vào của lần chạy vào R15_RA/DAU_VAO.json ở lần gọi đầu. Chạy tiếp mà loại dữ liệu hay một đường dẫn đã đổi thì dừng, để một thư mục kết quả không trộn số của hai bộ đầu vào."""
    d = duong_dan(); moi = {k: str(Path(v).resolve()) if k != "GIA" else bool(v) for k, v in d.items() if k != "RA"}; f = d["RA"] / "DAU_VAO.json"
    if f.exists():
        cu = json.loads(f.read_text(encoding="utf-8")); doi = [f"{k}: lần trước {cu.get(k)}, lần này {v}" for k, v in moi.items() if cu.get(k) != v]
        if doi: dung(f"thư mục kết quả {d['RA']} đang chứa lần chạy trên đầu vào khác ({'; '.join(doi)}). Đặt lại đường dẫn như cũ để chạy tiếp, hoặc đặt R15_RA sang một thư mục mới.")
    else: luu("DAU_VAO.json", moi)
    return moi


class NhatKy:
    """In ra màn hình và ghi nối vào ra/RUN_LOG.txt."""
    def __init__(self, buoc):
        self.f = duong_dan()["RA"] / "RUN_LOG.txt"; self.f.parent.mkdir(parents=True, exist_ok=True); self.t0 = time.time(); self.buoc = buoc
        self(f"== {buoc} bắt đầu" + (" | DỮ LIỆU GIẢ" if la_gia() else ""))

    def __call__(self, m):
        print(m, flush=True)
        with open(self.f, "a", encoding="utf-8") as f: f.write(f"{time.strftime('%d/%m %H:%M:%S')} [{self.buoc}] {m}\n")

    def xong(self): self(f"== {self.buoc} xong sau {time.time() - self.t0:.0f} giây")


KHOA_BANG = dict(vw_nam=["cert", "nam"], jio_nam=["cert", "nam"], nhiet_nam=["fips", "nam"], nhiet_prism=["fips", "nam"], vi_mo=["fips", "nam"], cpi_nam=["nam"], trong_so=["cert", "nam", "fips"], mot_hat=["cert"])


NAM_CAM = 2025                                                                 # không gói nào được dùng số ngân hàng của năm này (người dùng, 24/12)
CAM_DOC = False                                                                # 7a_hieu_chuan.py bật lên: trong bước hiệu chuẩn không ai được đọc bảng nào của tam/


def doc(ten, cot=None):
    """Đọc tam/<ten>.parquet. Mã hạt đưa về chuỗi 5 chữ số, cert và nam về số nguyên. Khoá trùng hoặc bảng rỗng thì dừng (SUA_DOI.md V4)."""
    if CAM_DOC: raise RuntimeError(f"rò rỉ: bước hiệu chuẩn đòi đọc bảng {ten} trong tam/")
    p = duong_dan()["TAM"] / f"{ten}.parquet"
    if not p.exists(): dung(f"thiếu bảng {p}. Chạy các bước 1, 2, 3 trước.")
    if tren_may(p): dung(f"{p} chỉ có trên mây, chưa tải về máy.")
    d = pd.read_parquet(p, columns=cot)
    for c in ("fips", "fips_bea"):
        if c in d: d[c] = d[c].where(d[c].isna(), d[c].astype(str).str.replace(r"\.0$", "", regex=True).str.zfill(5))
    for c in ("cert", "nam"):
        if c in d: d[c] = d[c].astype("int64")
    k = [c for c in KHOA_BANG.get(ten, [])]
    if not len(d): dung(f"bảng {p} rỗng.")
    if ten in ("vw_nam", "jio_nam", "trong_so") and "nam" in d and d.nam.max() >= NAM_CAM: dung(f"bảng {ten} có số ngân hàng năm {int(d.nam.max())}. Gói này không được dùng số ngân hàng từ năm {NAM_CAM}.")
    if k and set(k) <= set(d.columns) and d.duplicated(k).any(): dung(f"bảng {ten} có {int(d.duplicated(k).sum())} dòng trùng khoá {' × '.join(k)}. Chạy lại bước dựng bảng này.")
    return d


def luu(ten, o):
    """Ghi vào thư mục kết quả: DataFrame ra .csv, còn lại ra .json."""
    p = duong_dan()["RA"] / ten; p.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(o, pd.DataFrame): o.to_csv(p, index=False)
    else: p.write_text(json.dumps(o, ensure_ascii=False, indent=1, default=lambda x: x.item() if hasattr(x, "item") else str(x)), encoding="utf-8")
    return p


def luu_theo_bai(ten, d, bai):
    """Hai bài cùng ghi vào một tệp csv: thay các dòng của bài này, giữ nguyên dòng của bài kia."""
    p = duong_dan()["RA"] / ten; d = d.copy(); d.insert(0, "bai", bai)
    if p.exists():                                                             # đọc bằng chữ để dòng của bài kia được chép lại y nguyên, không đổi kiểu, không lệch ở số lẻ cuối
        c = pd.read_csv(p, dtype=str, keep_default_na=False); c = c[c.bai != bai]
        if len(c): d = pd.concat([c, d], ignore_index=True)
    return luu(ten, d)


def doc_ket_qua(ten):
    p = duong_dan()["RA"] / ten; return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def nap(tep):
    """Nạp một bước có tên bắt đầu bằng chữ số (4_dung_VW.py…) như một mô-đun."""
    ten = "buoc_" + Path(tep).stem
    if ten in sys.modules: return sys.modules[ten]
    s = importlib.util.spec_from_file_location(ten, CODE / tep); m = importlib.util.module_from_spec(s); sys.modules[ten] = m; s.loader.exec_module(m); return m


def ma_code(): return {t: sha(CODE / t) for t in ("loi.py", "gia_bang.py", "4_dung_VW.py", "5_dung_JIO.py", "7_duong_di.py", "7a_hieu_chuan.py")}


def can_hieu_chuan():
    """Hiệu chuẩn (7a) phải xong TRƯỚC khi mở bất cứ kết quả ngân hàng nào (QUY_TAC_CHIA_DU_LIEU.md, R2). Bước 4, 5, 6 gọi hàm này ở dòng đầu. Dữ liệu giả thì cho qua."""
    if la_gia(): return
    h = doc_ket_qua("hieu_chuan/D_hieu_chuan.json")
    if h is None or h["ma_code"] != ma_code() or not h.get("du_so_bo"): dung("chưa có hiệu chuẩn đủ cỡ của đúng bản code này trong thư mục kết quả. Chạy 7a_hieu_chuan.py tat_ca trước, rồi mới tới bước 4, 5, 6, 7.", DUNG_CONG)


def bang_ro_ri(buoc, dong, noi=print):
    """Bảng kiểm rò rỉ, in TRƯỚC mọi kết quả của một bước. dong: danh sách (mã, việc kiểm, phải thấy, đã thấy, đạt); đạt = None nghĩa là không áp dụng. Hỏng một dòng là dừng."""
    d = pd.DataFrame([dict(buoc=buoc, ma=a, viec=b, phai=c, da_thay=str(e), dat="không áp dụng" if f is None else "ĐẠT" if f else "HỎNG") for a, b, c, e, f in dong]); p = duong_dan()["RA"] / "kiem_ro_ri.csv"
    cu = pd.read_csv(p) if p.exists() else None; cu = cu[cu.buoc != buoc] if cu is not None else None; luu("kiem_ro_ri.csv", d if cu is None or not len(cu) else pd.concat([cu, d], ignore_index=True)); luu("khac_quy_tac.csv", pd.DataFrame(KHAC_QUY_TAC, columns=["o_dau", "quy_tac", "goi_nay_lam", "ly_do"]))
    noi(f"KIỂM RÒ RỈ trước {buoc}:\n" + "\n".join(f"  [{x.dat}] {x.ma}. {x.viec}: phải {x.phai}; thấy {x.da_thay}" for x in d.itertuples())); h = d[d.dat == "HỎNG"]
    if len(h): dung(f"bảng kiểm rò rỉ hỏng ở dòng {', '.join(h.ma)}. Xem kiem_ro_ri.csv.")
    return d


def ro_ri_dung_lai(buoc, bai, m, trong, tre, noi=print):
    """Bảng kiểm rò rỉ của bước 4 và 5, in sau khi đã chốt cách hiểu và trước hệ số nóng đầu tiên. trong: (năm đầu, năm cuối) của kết quả theo bài; tre: số năm lùi lớn nhất của biến nóng."""
    k = (int(m.nam.min()), int(m.nam.max())); c = (doc_ket_qua(f"CHON_{bai}.json") or [None])[-1]; hc = doc_ket_qua("hieu_chuan/D_hieu_chuan.json"); g = la_gia()
    return bang_ro_ri(buoc, [("1", "biến nền, hằng số thời tiết, ai ở trong mẫu", "lấy từ trước năm gốc", "theo bài gốc, xem khac_quy_tac.csv", None), ("3", "phần học và phần chấm", "tách rời", "bước này không học gì từ dữ liệu", None),
        ("6", "năm kết quả, năm nóng sớm nhất và muộn nhất", f"kết quả trong {trong[0]}–{trong[1]}, không có 2025", f"kết quả {k[0]}–{k[1]}, nóng {k[0] - tre}–{k[1]}", k[0] >= trong[0] and k[1] <= trong[1] < 2025),
        ("8", "cách hiểu đã ghi xuống tệp trước khi mở hệ số nóng, chọn chỉ bằng số dòng và thống kê mô tả", "có tệp, đúng vân tay mẫu", "chưa ghi" if c is None else f"{c['gio']}, cách {c['stt']}: {c['quy_tac']}", c is not None and c["van_tay"] == van_tay(m)),
        ("9", "hiệu chuẩn xong trước khi mở hệ số nóng đầu tiên", "giờ hiệu chuẩn trước giờ này", "chưa có hiệu chuẩn" if hc is None else hc["gio"], None if g else hc is not None and hc["giay"] < c["giay"])], noi)


KHAC_QUY_TAC = [                                                               # những chỗ gói này làm theo bài gốc nên khác QUY_TAC_CHIA_DU_LIEU.md; ghi ra khac_quy_tac.csv
    ("bước 5, 6; bước 7 phía JIO", "hằng số lấy từ trước 1995", "tỷ phần GDP nông nghiệp của hạt là trung bình 2001–2019, tức trong mẫu", "đúng trọng số của bài JIO, tr. 17–18"),
    ("bước 5, 6; bước 7 phía JIO", "ai ở trong mẫu quyết bằng thông tin năm trước", "có vay nông nghiệp ở năm t; từng có vay nông nghiệp trong cả 1990–2019; ngân hàng một hạt tính trên cả mẫu", "đúng cách lọc của bài JIO, tr. 11–13 và ghi chú Bảng 5"),
    ("bước 4, 6; bước 7 phía VW", "ai ở trong mẫu quyết bằng thông tin năm trước", "cờ ngân hàng cộng đồng của năm t", "đúng cách lọc của bài VW"),
    ("bước 4, 6; bước 7 phía VW", "biến kiểm soát chính chỉ là biến nền nhân năm", "ROA, an toàn vốn, tăng trưởng dư nợ, GDP, thất nghiệp của năm t; nợ xấu, tỷ lệ cho vay, dự phòng của năm t−1. Có thể đã bị nóng làm đổi", "đúng bộ biến của bài VW, Bảng 2 và 4; ở bước 7 bộ biến này là một trong bốn lựa chọn đem so"),
    ("bước 4, 6, 7", "29°C là thước chính", "số ngày trên 30°C (VW); GDD 10–30°C và EDD trên 30°C (JIO)", "gói này so thước của hai bài; không dùng thước học từ mùa màng"),
    ("bước 5, 6; bước 7 phía JIO", "mưa là độ lệch so với trung bình 1981–1994, đơn vị 100 mm, và bình phương", "tổng mưa (mm) và bình phương của tổng mưa", "đúng bài JIO, tr. 14 và 19"),
    ("bước 5, 6", "+1°C tính từ nhiệt 1981–1994", "mức tăng tính trên chính các dòng của hồi quy", "đúng bài JIO, mục 5.2; riêng bước 7 theo quy tắc, bản tính trong mẫu chỉ để đối chứng"),
    ("bước 5, 6, 7", "hằng số lấy từ trước 1995", "nút của đường cong thời gian đặt theo năm trong mẫu", "nút chỉ phụ thuộc vào năm, không vào kết quả hay nhiệt"),
    ("bước 6", "tráo theo khối năm", "tráo từng năm, đều từ mọi hoán vị; thêm đoạn năm liền", "SUA_DOI.md V1; quy tắc khối của RQ1 chỉ đặt cho phần D. Quán tính giữa các năm có thể làm phép này báo nhầm nhiều hơn 5%"),
    ("bước 6, đoạn năm liền của VW", "không dùng nhiệt 2025", "các đoạn nhiệt PRISM lấy trong 1981–2025", "mục 5.2 của THIET_KE.md; chỉ dùng nhiệt, không dùng kết quả ngân hàng nào sau 2021, và không chọn gì từ phép này"),
    ("mọi bước", "cắt đuôi tính một lần trên mẫu của phép đó", "như quy tắc: tính một lần, giữ nguyên qua mọi lượt tráo", "ngoại lệ mà quy tắc cho phép và đòi kê tên"),
    ("bước 7, phép (i)", "khoảng tin cậy đảo từ phép tráo khối", "D ± t × sai số khi phép (i) được chọn", "mục 'Việc của r15' ghi phép (i) giữ nguyên")]


# ================================================================== 2. số in trong hai bài
DICH_VW = dict(
    n=127195, so_nh=9259, loai_khong_cong_dong=(13178, 949), loai_thieu=(2753, 118), n_dau=143126, so_nh_dau=10326,
    npl=(1.4682, 1.9239, 0.8028), nong=(62.56, 45.07),                         # trung bình, độ lệch chuẩn, (trung vị)
    khac=dict(roa=(0.8142, 0.9567), von=(16.5052, 9.3197), cho_vay=(69.5599, 21.1500), tang_no=(7.3524, 17.3735), du_phong=(1.4365, 0.7541),
              gdp=(1.786, 7.318), that_nghiep=(5.8857, 2.3889), lam_phat=(1.9910, 0.4799)),
    cot1=dict(nong=(0.0014, 0.0002), roa=(-0.5615, 0.0115), von=(-0.0027, 0.0010), npl_tre=(0.4194, 0.0057), cho_vay=(0.0002, 0.0004), tang_no=(-0.0006, 0.0004),
              du_phong=(0.1545, 0.0131), gdp=(-0.0038, 0.0005), that_nghiep=(0.1245, 0.0032), lam_phat=(0.0263, 0.0076)),
    cot2=dict(nong=(0.0007, 0.0004), roa=(-0.4961, 0.0121), von=(-0.0084, 0.0011), npl_tre=(0.4168, 0.0060), cho_vay=(-0.0017, 0.0005), tang_no=(-0.0004, 0.0005),
              du_phong=(0.2022, 0.0138), gdp=(-0.0029, 0.0005), that_nghiep=(0.1044, 0.0050)),
    khoang_B=dict(cot1=(0.0013, 0.0015), cot2=(0.0005, 0.0009)), le_npl_tre=0.02, le_roa=0.03)

DICH_JIO = dict(
    n=167141, y=(75.0, 251.0), y_max=2859.0, y_p75=24.0, du_no=(25110.87, 170714.98), du_no_trung_vi=7166.02,          # y đổi ra bp
    gdd=(2457.77, 850.15), gdd_max=5937.04, edd=(70.97, 75.71), edd_max=750.37, mua=(975.19, 354.55),
    hoi_quy=dict(                                                              # tác động +1°C (bp), sai số, số quan sát, độ lệch chuẩn của biến kết quả
        nam_t=(-0.37, 2.03, 167141, 251), tre1=(3.04, 2.61, 164632, 252), tre2=(3.96, 2.68, 162154, 252), tre01=(2.46, 2.88, 164632, 252), tre12=(6.71, 3.17, 162154, 252),
        tre012=(7.03, 3.67, 162154, 252), mot_hat=(7.11, 2.92, 64404, 248), gd1=(15.61, 3.56, 99994, 288), gd2=(-5.07, 1.83, 61853, 172)),
    he_so=dict(nam_t=dict(edd0=(0.003, 0.069), gdd0=(-0.002, 0.011)), tre1=dict(edd1=(-0.019, 0.067), gdd1=(0.018, 0.013)), tre2=dict(edd2=(0.012, 0.053), gdd2=(0.018, 0.012)),
               tre01=dict(edd0=(-0.001, 0.068), gdd0=(-0.002, 0.010), edd1=(-0.019, 0.066), gdd1=(0.017, 0.013)), tre012=dict(edd0=(-0.009, 0.067), gdd0=(0.003, 0.011), edd1=(-0.018, 0.066), gdd1=(0.017, 0.013), edd2=(0.003, 0.050), gdd2=(0.019, 0.011)),
               tre12=dict(edd1=(-0.014, 0.065), gdd1=(0.017, 0.013), edd2=(0.001, 0.052), gdd2=(0.018, 0.010)),
               mot_hat=dict(edd1=(0.027, 0.056), gdd1=(0.014, 0.013), edd2=(0.106, 0.071), gdd2=(0.004, 0.012)),
               gd1=dict(edd1=(-0.018, 0.072), gdd1=(0.037, 0.016), edd2=(0.034, 0.077), gdd2=(0.039, 0.014)),
               gd2=dict(edd1=(0.002, 0.033), gdd1=(-0.020, 0.007), edd2=(0.012, 0.033), gdd2=(-0.007, 0.007))),
    khoang_B=dict(tre1=(1.7, 4.3), tre12=(5.1, 8.3), mot_hat=(5.7, 8.6), gd1=(13.8, 17.4), gd2=(-6.0, -4.2)))
CHINH_JIO = ("mot_hat", "tre1", "tre12", "gd1", "gd2")                         # năm hồi quy quyết nhãn của cả bài: bốn hồi quy ở mục 4, thêm Bảng 2 cột 2 ngang hàng cột 5 (SUA_DOI.md V3)


NGUON_SO_GOC = "máy chép, chưa kiểm"                                           # số in trong hai bài chưa có người trong nhóm mở PDF nhìn lại; khi đã nhìn thì đổi dòng này


def nguon_so_goc(): return "đích giả" if la_gia() else NGUON_SO_GOC


def dich(bai):
    """Đích để so. Dữ liệu thật: luôn là số in trong bài. Dữ liệu giả: đọc tam/dich_gia.json, vì 3.000 ngân hàng giả không thể có n của bài."""
    if not la_gia(): return DICH_VW if bai == "VW" else DICH_JIO
    d = json.loads((duong_dan()["TAM"] / "dich_gia.json").read_text(encoding="utf-8"))
    if d.get("gia") is not True or bai not in d: dung(f"dich_gia.json không có đích cho bài {bai}.")
    return d[bai]


# ================================================================== 3. chốt cách hiểu, vé mở hệ số nóng, nhãn mức tái lập
NGUONG_N, NGUONG_TB, NGUONG_DLC = 0.02, 0.03, 0.05                             # mục 4 của THIET_KE.md
TEN_DAC_TA = "hai đặc tả mô phỏng trên dữ liệu chung"                          # tên gọi phần so sánh khi có nhãn dưới mức B hoặc trái dấu (SUA_DOI.md V4)


class ChuaChot(RuntimeError): """Ném ra khi có chỗ đòi hệ số của nóng mà cách hiểu chưa được chốt và ghi xuống tệp."""


_KHOA = object()


class Ve:
    """Vé mở hệ số của nóng. Chỉ chot_cach() và mo_lai() phát được, và chỉ SAU khi lựa chọn đã nằm trong CHON_<bài>.json. Vé gắn với đúng bộ dòng đã chốt."""
    def __init__(self, khoa, bai, cach, van_tay):
        if khoa is not _KHOA: raise ChuaChot("Không được tự tạo vé. Vé chỉ do chot_cach() phát sau khi lựa chọn cách hiểu đã ghi xuống tệp.")
        self.bai, self.cach, self.van_tay = bai, cach, van_tay

    def mau_con(self, mau):
        """Vé cho một mẫu suy ra từ mẫu đã chốt (một giai đoạn, hay mẫu 2002–2019 ở bước 7)."""
        return Ve(_KHOA, self.bai, self.cach, van_tay(mau))


def van_tay(mau):
    """Mã băm của bộ khoá (cert, nam), kể cả thứ tự dòng."""
    return hashlib.sha1(np.ascontiguousarray(mau[["cert", "nam"]].to_numpy("int64")).tobytes()).hexdigest() + f"_{len(mau)}"


def ve_gia(mau):
    """Vé dùng trong các phép thử và trong bước hiệu chuẩn. Chỉ cấp khi R15_GIA=1."""
    if not la_gia(): raise ChuaChot("ve_gia() chỉ dùng cho dữ liệu giả (R15_GIA=1).")
    return Ve(_KHOA, "GIẢ", "thử", van_tay(mau))


def can_ve(ve, mau):
    if not isinstance(ve, Ve): raise ChuaChot("Chưa có vé: cách hiểu chưa được chốt nên không được tính hệ số của nóng.")
    if ve.van_tay != van_tay(mau): raise ChuaChot("Vé này của mẫu khác: phải chốt cách hiểu cho đúng mẫu đang chạy.")


def dong_A(ten, bai, dung_, nguong, chan=True):
    """Một dòng của bảng mẫu. chan=True: dòng này được tính vào mức A; chan=False: chỉ in để đọc."""
    lech = dung_ / bai - 1 if bai else np.nan
    return dict(chi_tieu=ten, bai=bai, dung=dung_, lech_pt=100 * lech, nguong_pt=100 * nguong if nguong else np.nan, dat=bool(np.isfinite(lech) and abs(lech) <= nguong + 1e-12) if nguong else None, chan=chan)


def xet_muc_A(bang):
    """bang: danh sách dong_A. Trả (bảng, qua mức A hay không, chỗ lệch đầu tiên). Chỉ là nhãn: hàm này KHÔNG phát vé."""
    b = pd.DataFrame(bang); chan = b[b.chan]; hong = chan[~chan.dat.astype(bool)]
    if len(chan) == 0: raise ValueError("bảng mẫu không có dòng nào để xét mức A")
    return b, hong.empty, "" if hong.empty else f"{hong.iloc[0].chi_tieu}: bài {hong.iloc[0].bai:g}, dựng {hong.iloc[0].dung:.5g} ({hong.iloc[0].lech_pt:+.1f}%)"


def do_gan(b):
    """Trung bình của (độ lệch tương đối / dung sai mức A) trên mọi thống kê được tính vào mức A. Càng nhỏ càng gần bài (SUA_DOI.md V4)."""
    c = b[b.chan]; x = (c.lech_pt.abs() / c.nguong_pt).to_numpy(float); return float(np.where(np.isfinite(x), x, np.inf).mean())


def chot_cach(bai, da, nguon=()):
    """Chọn bản chính rồi GHI XUỐNG CHON_<bài>.json (giờ, lý do, vân tay mẫu, mã băm code và bảng đầu vào), sau đó mới phát vé.
    da: mọi cách đã thử, mỗi cách một dict có stt, cach, vi, bang (từ xet_muc_A), qua, lech, dong (DataFrame có cert, nam). Hàm tự chọn, chỉ nhìn các bảng mẫu:
      có cách đạt mức A → bản chính là cách ĐẦU TIÊN đạt; các cách khác cũng đạt được mở theo để báo hết (mục 4 của THIET_KE.md);
      không cách nào đạt → lấy cách có do_gan() nhỏ nhất, bằng nhau thì cách đứng trước, ghi nhãn "mẫu chưa khớp"; KHÔNG mở cách nào khác.
    Trả (cách được chọn, danh sách cách được mở). Gắn vé vào x["ve"]."""
    qua = [x for x in da if x["qua"]]; diem = [do_gan(x["bang"]) for x in da]; chinh = qua[0] if qua else da[int(np.argmin(diem))]; mo = qua or [chinh]
    for x, q in zip(da, diem): x["ve"], x["do_gan"] = None, q
    tam = duong_dan()["TAM"]; f = duong_dan()["RA"] / f"CHON_{bai}.json"; cu = json.loads(f.read_text(encoding="utf-8")) if f.exists() else []
    moi = dict(bai=bai, gio=time.strftime("%d/%m/%Y %H:%M:%S"), giay=time.time(), gia=la_gia(), stt=chinh["stt"], cach=chinh["cach"], vi=chinh["vi"], mau_khop=bool(qua), nhan_mau="mẫu khớp" if qua else "mẫu chưa khớp", cho_lech_dau_tien=chinh["lech"], do_gan=chinh["do_gan"], van_tay=van_tay(chinh["dong"]),
               quy_tac="cách đầu tiên đạt mức A" if qua else "không cách nào đạt mức A: cách gần nhất theo trung bình (độ lệch / dung sai)", duoc_mo=[x["stt"] for x in mo], do_gan_tung_cach={x["stt"]: x["do_gan"] for x in da},
               ma_code={t: sha(CODE / t) for t in ("loi.py", "4_dung_VW.py" if bai == "VW" else "5_dung_JIO.py")}, ma_bang={t: sha(tam / f"{t}.parquet") for t in nguon if (tam / f"{t}.parquet").exists()}, ghi_chu="Ghi TRƯỚC khi hồi quy nào có biến nóng được chạy. Lựa chọn chỉ dựa vào số dòng và thống kê mô tả.")
    luu(f"CHON_{bai}.json", cu + [moi]); doc_lai = json.loads(f.read_text(encoding="utf-8"))[-1]
    if doc_lai["van_tay"] != moi["van_tay"] or doc_lai["stt"] != moi["stt"]: raise ChuaChot(f"không ghi được {f}")
    for x in mo: x["ve"] = Ve(_KHOA, bai, x["cach"], van_tay(x["dong"]))
    return chinh, mo


def mo_lai(bai, dong):
    """Bước 6 và 7 xin lại vé của bản chính. Mẫu dựng lại phải trùng từng khoá với mẫu đã chốt, và mọi bảng phải còn đúng mã băm lúc chốt; không thì None (bảng trong tam/ đã đổi, phải chạy lại bước 4 hoặc 5)."""
    f = duong_dan()["RA"] / f"CHON_{bai}.json"
    if not f.exists(): return None
    k = json.loads(f.read_text(encoding="utf-8"))[-1]; tam = duong_dan()["TAM"]
    if any(not (tam / f"{t}.parquet").exists() or sha(tam / f"{t}.parquet") != h for t, h in k["ma_bang"].items()): return None
    return Ve(_KHOA, bai, k["cach"], k["van_tay"]) if k["van_tay"] == van_tay(dong) and k["gia"] == la_gia() else None


def muc_lech(goc, dung_):
    """Độ lệch tương đối so với số gốc, theo ba bậc của SUA_DOI.md V4."""
    if not goc or not np.isfinite(goc): return np.nan, ""
    x = 100 * (dung_ / goc - 1); return float(x), "dưới 10%" if abs(x) < 10 else "10–20%" if abs(x) <= 20 else "trên 20%"


def doc_so_goc(b, lo, hi, goc):
    """Đặt số dựng lại cạnh số in trong bài thành lời. lo, hi: khoảng 95% của số dựng lại; goc: số in trong bài. Chỉ tả vị trí, không nói bài nào sai.
    Khoảng chứa 0, không chứa số gốc: chỉ được gọi là "mất" khi hệ số chưa sang phía bên kia số 0 (người dùng, 24/12)."""
    k0, kg, sang = lo <= 0 <= hi, lo <= goc <= hi, b * goc < 0
    if k0 and kg: return "khoảng chứa cả 0 lẫn số gốc: chưa đủ dữ liệu để nói"
    if k0: return "khoảng chứa 0, không chứa số gốc, hệ số đã sang phía bên kia số 0: không gọi là mất" if sang else "mất: khoảng chứa 0, không chứa số gốc"
    if kg: return "còn: khoảng không chứa 0 và chứa số gốc"
    return "đổi dấu: khoảng nằm hẳn ở phía bên kia số 0" if sang else f"còn cùng dấu, {'nhỏ' if abs(b) < abs(goc) else 'lớn'} hơn số gốc: khoảng không chứa 0, không chứa số gốc"


def xep_hang(b, se, goc, khoang=None, them=True, mau=""):
    """Nhãn B, C, D của MỘT hồi quy. goc = (hệ số, sai số) in trong bài. khoang: khoảng mức B ghi sẵn; không có thì dùng 0,5 sai số gốc.
    them: điều kiện kèm theo (với VW: NPL năm trước và ROA). mau: chỗ mẫu lệch bài, trống nếu mẫu khớp. Mức B và C đòi mẫu khớp trước (mục 4), nên mẫu lệch thì nhãn là D. Nhãn không chặn bước nào."""
    b0, s0 = goc; trong = (khoang[0] <= b <= khoang[1]) if khoang else abs(b - b0) <= 0.5 * s0
    se_ok = abs(se / s0 - 1) <= 0.20 + 1e-12; lech = abs(b - b0) / s0; dau = np.sign(b) == np.sign(b0)
    if trong and se_ok and them and not mau: return "B", "sát"
    vi = ([f"mẫu chưa khớp ({mau})"] if mau else []) + [m for ok, m in ((trong, "hệ số ngoài khoảng mức B"), (se_ok, f"sai số lệch {100 * (se / s0 - 1):+.0f}%"), (them, "biến kiểm soát lệch")) if not ok]
    if dau and lech <= 1 + 1e-12 and not mau: return "C", "; ".join(vi)
    return "D", "; ".join(vi + ([] if dau else ["trái dấu"]) + ([f"lệch {lech:.1f} sai số gốc"] if lech > 1 else []))


def hang_ca_bai(cac_hang):
    """Mức của cả bài = mức thấp nhất trong các hồi quy quyết định."""
    return max(cac_hang, key="BCD".index)


# ================================================================== 4. khử hiệu ứng cố định
def ma_hoa(x):
    c, u = pd.factorize(np.asarray(x)); return c.astype(np.int64), len(u)


def cat_duoi(x, p=0.01, goc=None):
    """Cắt đuôi ở phân vị p và 1−p (kiểu phân vị mặc định của R và numpy). goc: mẫu dùng để tính phân vị, nếu khác x."""
    x = np.asarray(x, float); lo, hi = np.nanquantile(np.asarray(x if goc is None else goc, float), [p, 1 - p]); return np.clip(x, lo, hi)


def bo_dong_le(cert):
    """Mặt nạ giữ ngân hàng có từ hai dòng trở lên. Dòng lẻ bị hiệu ứng ngân hàng nuốt hết, chỉ làm n phình."""
    c, G = ma_hoa(cert); return np.bincount(c, minlength=G)[c] > 1


def bo_dong_le_lap(cert, nam):
    """Như trên nhưng xét cả ngân hàng lẫn năm, lặp tới khi không còn gì để bỏ (SUA_DOI.md V5)."""
    c, G = ma_hoa(cert); t, T = ma_hoa(nam); giu = np.ones(len(c), bool)
    while True:
        moi = giu & (np.bincount(c[giu], minlength=G)[c] > 1) & (np.bincount(t[giu], minlength=T)[t] > 1)
        if (moi == giu).all(): return giu
        giu = moi


class Khu:
    """Khử chính xác: hiệu ứng ngân hàng, hiệu ứng năm (tuỳ chọn), các cột phụ Z (đường cong thời gian, biến kiểm soát).
    Cách làm: trừ trung bình từng ngân hàng, rồi chiếu vuông góc lên phần còn lại của năm và Z (định lý Frisch–Waugh–Lovell). Cột thừa tự bị loại."""
    def __init__(self, nh, nam=None, Z=None, tol=1e-10):
        self.g, self.G = ma_hoa(nh); self.n = len(self.g); self.dem = np.bincount(self.g, minlength=self.G).astype(float)
        self.xep = bool((np.diff(self.g) >= 0).all()); self.dau = np.flatnonzero(np.r_[True, np.diff(self.g) != 0]) if self.xep else None
        C = []
        if nam is not None:
            t, T = ma_hoa(nam); D = np.zeros((self.n, T)); D[np.arange(self.n), t] = 1; C.append(D[:, 1:])
        if Z is not None and np.size(Z): C.append(np.asarray(Z, float).reshape(self.n, -1))
        self.Q = np.zeros((self.n, 0))
        if C:
            A0 = np.column_stack(C); s0 = np.sqrt((A0 ** 2).sum(0)); A = self.trong(A0); s = np.sqrt((A ** 2).sum(0)); ok = s > 1e-9 * np.maximum(s0, 1e-300); A = A[:, ok] / s[ok]
            if A.shape[1]:
                lam, U = np.linalg.eigh(A.T @ A); gi = lam > lam.max() * tol; Q = self.trong(A @ (U[:, gi] / np.sqrt(lam[gi]))); lam, U = np.linalg.eigh(Q.T @ Q); self.Q = Q @ (U / np.sqrt(lam))          # trực giao hoá hai lần thì Q'Q = I tới sai số máy, nhanh hơn QR
        self.hang = self.Q.shape[1]

    da_mo = False                                                              # chỉ mo_nong() bật; UocLuong từ chối cột nóng khi còn False

    def mo_nong(self, ve, mau):
        """Mở quyền tính hệ số của nóng cho đúng bộ dòng này. Đòi vé của chot_cach() (mục 3)."""
        can_ve(ve, mau)
        if len(mau) != self.n: raise ChuaChot("Vé của mẫu khác số dòng với phần khử.")
        self.da_mo = True; return self

    def dat_nam_cum(self, nam):
        """Ghi nhớ biến năm để phân cụm (tính một lần, dùng cho mọi lần tráo)."""
        t, T = ma_hoa(nam); m = lambda c, k: sp.csr_matrix((np.ones(self.n), (c, np.arange(self.n))), shape=(k, self.n)); o, H = ma_hoa(self.g * T + t)
        self.nam_cum, self.M_nam, self.M_o = (t, T), m(t, T), None if H == self.n else m(o, H)

    def tong_nh(self, X):
        """Tổng theo ngân hàng, từng cột."""
        X = np.asarray(X, float)
        if self.xep: return np.add.reduceat(X, self.dau, axis=0)
        return np.bincount(self.g, X, self.G) if X.ndim == 1 else np.column_stack([np.bincount(self.g, X[:, j], self.G) for j in range(X.shape[1])])

    def trong(self, X):
        """Trừ trung bình của từng ngân hàng."""
        X = np.asarray(X, float); m = self.tong_nh(X); return X - (m / self.dem)[self.g] if X.ndim == 1 else X - (m / self.dem[:, None])[self.g]

    def __call__(self, X):
        R = self.trong(X)
        for _ in range(2 if self.hang else 0): R = R - self.Q @ (self.Q.T @ R)          # lần hai để dọn sai số làm tròn
        return R


# ================================================================== 5. ước lượng và sai số cụm
class UocLuong:
    """y = X b + (hiệu ứng ngân hàng, năm, cột phụ trong Khu) + phần dư.

    Sai số, hàm V(cum, kieu, dem_nh):
      cum    "nh" cụm theo ngân hàng (VW, ghi chú Bảng 4) | "hai" cụm hai chiều ngân hàng và năm (JIO, tr. 20)
      kieu   "fixest"      G/(G−1) với G là số cụm nhỏ nhất, dùng chung cho cả ba phần [mặc định của R fixest; nhiều khả năng JIO dùng, xem GHI_CHU.md]
             "tung_chieu"  mỗi phần có G/(G−1) riêng [statsmodels, sandwich của R, Cameron–Gelbach–Miller 2011]
             "khong"       không nhân hệ số mẫu nhỏ nào
      dem_nh False: hiệu ứng ngân hàng nằm gọn trong cụm ngân hàng nên không tính vào số tham số [Stata xtreg/reghdfe, fixest]
             True : đếm hết, như hồi quy đủ biến giả"""
    def __init__(self, khu, y, X, ten, nam, y_san=None, X_san=None):
        """y_san, X_san: biến kết quả và các cột X đã khử sẵn bằng đúng khu này (để chạy nhiều lần không phải khử lại)."""
        if any(cot_nong(c) for c in ten) and not khu.da_mo: raise ChuaChot("Cách hiểu chưa được chốt nên không được tính hệ số của nóng.")
        X = np.asarray(X, float).reshape(khu.n, -1); self.khu, self.ten = khu, list(ten); self.k = X.shape[1]; self.n = khu.n
        if getattr(khu, "nam_cum", None) is None: khu.dat_nam_cum(nam)
        self.t, self.T = khu.nam_cum; self.y, self.X = khu(y) if y_san is None else y_san, khu(X) if X_san is None else X_san; s = np.sqrt((self.X ** 2).sum(0)); goc = np.sqrt((X ** 2).sum(0))
        if (s <= 1e-9 * np.maximum(goc, 1e-300)).any(): raise ValueError(f"cột bị hiệu ứng cố định nuốt hết: {[c for c, a, b in zip(self.ten, s, goc) if a <= 1e-9 * max(b, 1e-300)]}")
        self.Ai = np.linalg.inv((self.X / s).T @ (self.X / s)) / s / s[:, None]; self.b = self.Ai @ (self.X.T @ self.y); self.u = self.y - self.X @ self.b
        self.df = {"nh": khu.G - 1, "hai": min(khu.G, self.T) - 1}; self.V_sua = False
        self.r2_trong = 1 - float(self.u @ self.u) / float(self.y @ self.y)     # R² "trong nhóm": phần còn lại sau khi khử, được X giải thích bao nhiêu

    def __getitem__(self, ten): return self.ten.index(ten)

    def nhan(self, G, dem_nh=False):
        K = self.k + self.khu.hang + (self.khu.G if dem_nh else 1); return G / (G - 1) * (self.n - 1) / (self.n - K)

    def tong_cum(self, S):
        """Tổng của S theo ngân hàng, theo năm, và theo từng ô ngân hàng–năm."""
        return self.khu.tong_nh(S), self.khu.M_nam @ S, S if self.khu.M_o is None else self.khu.M_o @ S

    def V(self, cum="nh", kieu="fixest", dem_nh=False):
        S = self.X * self.u[:, None]; a, b, ab = self.tong_cum(S); Ga, Gb, Gab = self.khu.G, self.T, len(ab)
        f = (lambda G: 1.0) if kieu == "khong" else (lambda G: self.nhan(G, dem_nh)) if kieu == "tung_chieu" or cum == "nh" else (lambda G: self.nhan(min(Ga, Gb), dem_nh))
        M = f(Ga) * a.T @ a if cum == "nh" else f(Ga) * a.T @ a + f(Gb) * b.T @ b - f(Gab) * ab.T @ ab
        V = self.Ai @ M @ self.Ai
        if cum == "hai":                                                       # ma trận hai chiều có thể có trị riêng âm: đưa về 0 như fixest
            s = np.sqrt(np.abs(np.diag(V))); s[s == 0] = 1; lam, U = np.linalg.eigh(V / s / s[:, None])
            if lam.min() < 0: self.V_sua = True; V = (U * np.clip(lam, 0, None)) @ U.T * s * s[:, None]
        return V

    def se(self, cum="nh", kieu="fixest", dem_nh=False): return np.sqrt(np.diag(self.V(cum, kieu, dem_nh)))

    def anh_huong(self, d):
        """Phần đóng góp của từng dòng vào sai số của d'b."""
        return (self.X @ (self.Ai @ np.asarray(d, float))) * self.u


def p_hai_phia(b, se, df): return float(2 * tdist.sf(abs(b) / se, df)) if se > 0 else np.nan


def cot_nong(ten): return any(ten.startswith(k) for k in ("ngay", "gdd", "edd", "nong"))


def hoi_quy(ve, mau, y, X, ten, nam_fe=False, Z=None):
    """Hồi quy trên một mẫu. Có biến nóng mà không có vé hợp lệ của đúng mẫu này thì ném ChuaChot.
    UocLuong cũng tự từ chối cột nóng khi phần khử chưa được mở, nên gọi thẳng UocLuong không đi vòng được."""
    khu = Khu(mau.cert.to_numpy(), mau.nam.to_numpy() if nam_fe else None, Z)
    if any(cot_nong(c) for c in ten): khu.mo_nong(ve, mau)
    return UocLuong(khu, y, X, ten, mau.nam.to_numpy())


# ================================================================== 6. đường cong thời gian
def nut_ns(nam, kieu="phan_vi", df=4):
    """Năm nút: hai biên và df−1 nút trong. "phan_vi": phân vị đều của biến năm trong mẫu, mỗi dòng ngân hàng–năm tính một lần (mặc định của R ns). "deu": chia đều theo năm."""
    x = np.asarray(nam, float); q = np.arange(1, df) / df; lo, hi = x.min(), x.max()
    if kieu not in ("phan_vi", "deu"): raise ValueError(kieu)
    return np.r_[lo, np.quantile(x, q) if kieu == "phan_vi" else lo + (hi - lo) * q, hi]


def ns(nam, nut):
    """Cơ sở của đường cong bậc ba tự nhiên với các nút cho sẵn, đã bỏ hằng số. Cộng với hằng số thì trùng không gian cột của R ns(nam, df = số nút − 1).
    Tính trên các năm khác nhau rồi trực giao hoá, nên không lo cột gần trùng. Nút của giai đoạn khác cho ít cột hơn thì cột thừa tự rụng."""
    x = np.asarray(nam, float); u, c = np.unique(x, return_inverse=True); k = np.unique(np.asarray(nut, float)); K = len(k); z = lambda a: np.clip(u - a, 0, None) ** 3
    d = [(z(k[j]) - z(k[-1])) / (k[-1] - k[j]) for j in range(K - 1)]; B = np.column_stack([u] + [d[j] - d[K - 2] for j in range(K - 2)])
    B = B - B.mean(0); B = B / np.sqrt((B ** 2).sum(0)).clip(1e-300); U, s, _ = np.linalg.svd(B, full_matrices=False)
    return (U[:, s > s.max() * 1e-9] * np.sqrt(len(u)))[c]


# ================================================================== 7. tác động +1°C
def mot_do(m, muc_tang, V, df):
    """Tác động của +1°C = tổng (hệ số × mức tăng trung bình của biến đó khi mọi giờ trong năm nóng thêm 1°C). Sai số theo delta, coi mức tăng là số cho sẵn (JIO tr. 20–21).
    muc_tang: dict tên cột → mức tăng. Luôn trả riêng phần từ GDD và phần từ EDD."""
    d = np.array([muc_tang.get(c, 0.0) for c in m.ten], float); f = lambda v: (float(v @ m.b), float(np.sqrt(max(v @ V @ v, 0))))
    la = lambda k: np.array([d[i] if c.startswith(k) else 0.0 for i, c in enumerate(m.ten)]); (a, sa), (g, sg), (e, se_) = f(d), f(la("gdd")), f(la("edd"))
    return dict(tac_dong=a, se=sa, t=a / sa if sa > 0 else np.nan, p=p_hai_phia(a, sa, df), df=df, phan_gdd=g, se_gdd=sg, phan_edd=e, se_edd=se_, d=d)


# ================================================================== 8. gán thời tiết hạt cho ngân hàng, tráo năm, đoạn năm liền
class BanDo:
    """Bản đồ thời tiết: mảng hạt × năm × biến, đọc từ bảng dài (fips, nam, các cột)."""
    def __init__(self, d, cot, hat=None):
        self.cot = list(cot); self.hat = np.sort(d.fips.unique()) if hat is None else np.asarray(hat); self.n0, n1 = int(d.nam.min()), int(d.nam.max()); self.nam = np.arange(self.n0, n1 + 1)
        i = pd.Series(np.arange(len(self.hat)), index=self.hat).reindex(d.fips).to_numpy(); ok = ~np.isnan(i); d = d[ok]; i = i[ok].astype(int); j = d.nam.to_numpy() - self.n0
        if pd.Series(i * len(self.nam) + j).duplicated().any(): raise ValueError("bảng nhiệt có dòng trùng hạt và năm")
        self.M = np.full((len(self.hat), len(self.nam), len(self.cot)), np.nan); self.M[i, j] = d[self.cot].to_numpy(float)
        self.vt = pd.Series(np.arange(len(self.hat)), index=self.hat)

    def them(self, ten, f):
        """Thêm một biến tính ở cấp hạt, ví dụ mưa bình phương."""
        self.M = np.concatenate([self.M, f(self)[:, :, None]], 2); self.cot.append(ten); return self

    def __getitem__(self, c): return self.M[:, :, self.cot.index(c)]


class Gan:
    """Ma trận gán: mỗi dòng của mẫu là một tổ hợp hạt. du = dòng có đủ trọng số và mọi hạt của nó đều có trong bản đồ."""
    def __init__(self, W, nam, du):
        self.W, self.du = W.tocsr(), np.asarray(du, bool); self.nam = np.asarray(nam); self.theo_nam = [(int(t), np.flatnonzero(self.nam == t)) for t in np.unique(self.nam)]
        self.khoi = {t: self.W[i] for t, i in self.theo_nam}

    def con(self, chon):
        """Chỉ giữ một số dòng (mặt nạ hoặc chỉ số)."""
        return Gan(self.W[chon], self.nam[chon], self.du[chon])

    def cot(self, bd, cot, ve_nam):
        """Giá trị của các biến cho từng dòng; ve_nam(t) = năm của bản đồ dùng cho năm kết quả t. Hạt thiếu số thì dòng đó thành thiếu."""
        jj = [bd.cot.index(c) for c in cot]; X = np.full((len(self.nam), len(jj)), np.nan)
        for t, i in self.theo_nam:
            s = ve_nam(t) - bd.n0
            if not 0 <= s < len(bd.nam): continue
            X[i] = self.khoi[t] @ bd.M[:, s, jj]
        X[~self.du] = np.nan; return X


def gan_tru_so(fips, nam, bd):
    """Gán theo hạt trụ sở: mỗi dòng đúng một hạt, trọng số 1."""
    i = bd.vt.reindex(np.asarray(fips)).to_numpy(); ok = ~np.isnan(i); r = np.flatnonzero(ok)
    return Gan(sp.csr_matrix((np.ones(len(r)), (r, i[ok].astype(int))), shape=(len(i), len(bd.hat))), nam, ok)


def gan_mang(cert, nam, nam_trong_so, ts, cot, bd):
    """Gán theo mạng chi nhánh: trọng số `cot` của bảng trong_so ở năm nam_trong_so (mỗi dòng một năm). Dòng có hạt không nằm trong bản đồ thì tính là thiếu."""
    m = pd.DataFrame({"cert": np.asarray(cert), "nam": np.asarray(nam_trong_so), "r": np.arange(len(cert))}).merge(ts[["cert", "nam", "fips", cot]], on=["cert", "nam"]); m = m[m[cot] != 0]
    c = bd.vt.reindex(m.fips).to_numpy(); xau = np.isnan(c) | m[cot].isna().to_numpy(); du = np.zeros(len(cert), bool); du[m.r.to_numpy()] = True; du[m.r.to_numpy()[xau]] = False; g = ~xau
    return Gan(sp.csr_matrix((m[cot].to_numpy(float)[g], (m.r.to_numpy()[g], c[g].astype(int))), shape=(len(cert), len(bd.hat))), nam, du)


def hoan_vi(R, nam, seed=HAT_GIONG, nhanh=0):
    """R hoán vị năm lấy ĐỀU từ mọi hoán vị, không loại hoán vị nào, kể cả hoán vị giữ nguyên mọi năm (SUA_DOI.md V1). nhanh: số thứ tự dòng ngẫu nhiên, để hai giai đoạn được tráo độc lập với nhau."""
    y = np.array(list(nam)); r = np.random.default_rng([seed, 15, nhanh]); return [dict(zip(y.tolist(), y[r.permutation(len(y))].tolist())) for _ in range(R)]


def hoan_vi_cu(R, nam, seed=HAT_GIONG, bo_qua=0):
    """NHÁNH ĐỐI CHIẾU, không dùng để quyết định: fa_core.pis(), bắt mọi năm phải đổi chỗ. bo_qua: bỏ qua ngần ấy hoán vị đầu, để hai giai đoạn dài bằng nhau không dùng chung một kiểu tráo."""
    return fc.pis(seed, R + bo_qua, nam)[bo_qua:]


def hoan_vi_khoi(R, nam, dai, seed=HAT_GIONG):
    """Tráo theo khối `dai` năm liền (QUY_TAC_CHIA_DU_LIEU.md, R2): cắt dãy năm thành các khối bằng nhau tính từ năm đầu, đổi chỗ các khối, giữ thứ tự năm trong khối.
    Ít cách xếp (từ 1.000 trở xuống) thì liệt kê đủ, trừ cách giữ nguyên: p = (1 + số vượt)/(1 + số lượt) khi đó đúng bằng số cách vượt chia cho mọi cách xếp. Nhiều hơn thì lấy R cách, đều từ mọi cách xếp."""
    y = np.array(list(nam)); n, d = divmod(len(y), dai)
    if d or (np.diff(y) != 1).any(): raise ValueError(f"{len(y)} năm không cắt được thành các khối {dai} năm liền")
    if dai == 1: return hoan_vi(R, nam, seed)
    K = y.reshape(n, dai); r = np.random.default_rng([seed, 15, 0, dai]); P = list(itertools.permutations(range(n)))[1:] if factorial(n) <= 1000 else [r.permutation(n) for _ in range(R)]
    return [dict(zip(y.tolist(), K[list(p)].ravel().tolist())) for p in P]


def doan_lien(nam, dau, cuoi): return fc.windows(nam, dau, cuoi)


def p_trao(that, gia):
    """p hai phía: (1 + số lần tráo có |thống kê| ≥ |thống kê thật|) / (1 + số lần tráo). Bằng nhau cũng tính là vượt."""
    gia = np.asarray(gia, float); return float((1 + (np.abs(gia) >= abs(that) * (1 - SAI_SO_BANG)).sum()) / (1 + len(gia)))


def khoang_ty_le(k, n): return (0.0 if k == 0 else float(betad.ppf(.025, k, n - k + 1))), (1.0 if k == n else float(betad.ppf(.975, k + 1, n - k)))


def thong_ke_trao(that, se_that, gia, se_gia, df):
    """Các số mục 5.1 đòi: hệ số thật, p tráo hai phía, và tỷ lệ lần tráo mà sai số gốc của bài gọi là "có ý nghĩa 5%" (đúng ra khoảng 5%)."""
    gia, se_gia = np.asarray(gia, float), np.asarray(se_gia, float); c = tdist.ppf(.975, df); k = int((np.abs(gia) > c * se_gia).sum()); lo, hi = khoang_ty_le(k, len(gia))
    return dict(tac_dong=float(that), se_goc=float(se_that), p_goc=p_hai_phia(that, se_that, df), p_trao=p_trao(that, gia), so_lan=len(gia), ty_le_goi_co_y_nghia=k / len(gia), ty_le_lo=lo, ty_le_hi=hi,
                tb_trao=float(gia.mean()), sd_trao=float(gia.std(ddof=1)), q025=float(np.quantile(gia, .025)), q975=float(np.quantile(gia, .975)))


# ================================================================== 9. bảng chéo cho phép tráo
class BangCheo:
    """Mỗi lần tráo chỉ đổi "năm t dùng bản đồ s nào". Viết biến thời tiết sau khi tráo là tổng của các cột con (t, s, j): dòng của năm t, bản đồ s, biến j.
    Lập sẵn tích chéo của mọi cặp cột con (đã khử hiệu ứng) thì mỗi lần tráo chỉ còn cộng 18 × 18 ô. Kết quả trùng với chạy lại hồi quy (có phép thử).
    Phần khử ngân hàng lập một lần; phần khử năm, đường cong, biến kiểm soát khác nhau thì gọi dat_khu()."""
    def __init__(self, gan, bd, cot, tre, nam_ban_do, khu):
        self.cot, self.S, self.J = list(cot), len(nam_ban_do), len(cot); self.T = len(gan.theo_nam); self.nam = [t for t, _ in gan.theo_nam]; self.i = [i for _, i in gan.theo_nam]
        s = np.asarray(nam_ban_do) - bd.n0; jj = [bd.cot.index(c) for c in cot]; self.vt = {int(y): k for k, y in enumerate(nam_ban_do)}; self.tre = tre
        self.P = [(gan.khoi[t] @ bd.M[:, s][:, :, jj].reshape(len(bd.hat), -1)).reshape(len(i), self.S * self.J) for t, i in gan.theo_nam]
        if any(np.isnan(p).any() for p in self.P): raise ValueError("bản đồ thời tiết có hạt thiếu số trong các năm đem tráo")
        self.L = self.S * self.J; L = self.L; self.cd = np.concatenate([np.sqrt((p ** 2).mean(0)).reshape(self.S, self.J) for p in self.P]).mean(0); self.cd[self.cd == 0] = 1; tl = np.tile(self.cd, self.S)
        self.P = [p / tl for p in self.P]; F = np.zeros((khu.G, self.T * L)); r = 1 / np.sqrt(khu.dem)          # chia cỡ từng biến cho dễ nghịch đảo; trả lại cỡ cũ ở tinh()
        for a, i in enumerate(self.i): F[khu.g[i], a * L:(a + 1) * L] = self.P[a] * r[khu.g[i]][:, None]        # mỗi ngân hàng có tối đa một dòng mỗi năm
        self.G0 = -(F.T @ F)
        for a in range(self.T): self.G0[a * L:(a + 1) * L, a * L:(a + 1) * L] += self.P[a].T @ self.P[a]

    def dat_khu(self, khu):
        """Bảng chéo sau khi khử thêm năm, đường cong, biến kiểm soát nằm trong khu."""
        QE = np.concatenate([khu.Q[i].T @ p for i, p in zip(self.i, self.P)], 1) if khu.hang else np.zeros((0, self.T * self.L)); return self.G0 - QE.T @ QE

    def cheo_y(self, y_khu):
        """Tích của mọi cột con với biến kết quả đã khử."""
        return np.concatenate([p.T @ y_khu[i] for i, p in zip(self.i, self.P)])

    def vi_tri(self, anh_xa):
        """Đổi danh sách dict (năm thời tiết → năm bản đồ) thành bảng số R × T: năm kết quả thứ mấy dùng bản đồ thứ mấy."""
        return np.array([[self.vt[f[t - self.tre]] for t in self.nam] for f in anh_xa])

    def chi_so(self, s, cot):
        """Vị trí các cột con cho từng cách gán năm; s là kết quả của vi_tri(). Trả R × T × số biến."""
        j = np.array([self.cot.index(c) for c in cot]); return np.arange(self.T)[None, :, None] * self.L + s[:, :, None] * self.J + j[None, None, :]

    def tich(self, G, I1, I2):
        """X1' M X2 cho từng lần tráo (R × k1 × k2)."""
        R, T, k1 = I1.shape; k2 = I2.shape[2]; O = np.empty((R, k1, k2))
        for a in range(k1):
            for b in range(k2): O[:, a, b] = G[I1[:, :, a][:, :, None], I2[:, :, b][:, None, :]].sum((1, 2))
        return O


# ================================================================== 10. D0, D1, D0 − D1, 16 hồi quy, Shapley
YEU_TO = ("nhiet", "gan", "thoi_gian", "kiem_soat")                            # bốn lựa chọn được đổi (SUA_DOI.md mục 2); bit = 1 nghĩa là theo đầu VW
TEN_YEU_TO = dict(nhiet="Đo nhiệt", gan="Gán địa bàn", thoi_gian="Trừ yếu tố thời gian", kiem_soat="Biến kiểm soát")
MUC = 0.05                                                                     # mọi phép kiểm ở mức 5%, khoảng 95%


def co_lai(D0, D1):
    """|D0| − |D1|: dương là khoảng cách giữa hai cách làm co lại khi dùng chung mẫu, âm là giãn ra. Chỉ để mô tả (SUA_DOI.md V2): trị tuyệt đối không trơn ở 0 nên không có p, không có khoảng.
    Ví dụ D0 = +1, D1 = −2: D0 − D1 = +3 nhưng khoảng cách giãn thêm 1."""
    return abs(D0) - abs(D1)


def ma_tran_shapley(k):
    """Ma trận A (k × 2^k): phần đóng góp của lựa chọn j = tổng A[j, m] × giá trị của tổ hợp m. Bit j của m bật = lựa chọn j theo đầu VW.
    Công thức đóng của trung bình qua mọi thứ tự đổi; cộng k phần lại đúng bằng giá trị tổ hợp đầy trừ tổ hợp rỗng."""
    A = np.zeros((k, 2 ** k))
    for j in range(k):
        for m in range(2 ** k):
            if m >> j & 1: continue
            s = bin(m).count("1"); w = factorial(s) * factorial(k - s - 1) / factorial(k); A[j, m | 1 << j] += w; A[j, m] -= w
    return A


def shapley_tung_thu_tu(v, k):
    """Tính lại bằng cách đi qua từng thứ tự đổi (24 thứ tự khi k = 4). Chỉ để đối chiếu với ma_tran_shapley."""
    o = np.zeros((factorial(k), k))
    for r, p in enumerate(itertools.permutations(range(k))):
        m = 0
        for j in p: o[r, j] = v[m | 1 << j] - v[m]; m |= 1 << j
    return o


class MotCach:
    """Một cách làm chạy trên một bộ dòng, đã đọc ra tác động +1°C ở năm t−1 (bp).
    X: cột nóng đứng trước, rồi tới cột mưa (nếu có). d: mức tăng khi +1°C, 0 cho mưa.
    khu: phần khử (ngân hàng, năm hoặc đường cong, biến kiểm soát của VW), đã mở bằng vé. y_khu: biến kết quả đã khử bằng đúng khu này."""
    def __init__(self, khu, cert, nam, y, X, ten, d, y_khu=None, X_khu=None):
        self.m = UocLuong(khu, y, X, ten, nam, y_khu, X_khu); self.ten = list(ten); self.cert, self.nam, self.n, self.so_nh = np.asarray(cert), np.asarray(nam), khu.n, khu.G; self._dat(d)

    def _dat(self, d):
        self.d = np.asarray(d, float); self.ma = float(self.d @ self.m.b); self.s = (self.m.X @ (self.m.Ai @ self.d)) * self.m.u          # s: phần đóng góp của từng dòng vào sai số
        self.phan = {k: float(sum(self.d[i] * self.m.b[i] for i, c in enumerate(self.ten) if c.startswith(k))) for k in ("ngay", "gdd", "edd")}

    def voi_tang(self, d):
        """Giữ nguyên bộ hệ số, chỉ đổi mức tăng khi +1°C (dùng cho D★: mức tăng lấy trung bình trên tập dòng khác)."""
        o = copy.copy(self); o._dat(d); return o


# ------------------------------------------------------------------ cách (i): gộp vào một hồi quy
class Gop:
    """Cách (i) của SUA_DOI.md mục 2b. Gộp mọi cách làm cần so vào MỘT hồi quy: mỗi cách một khối, có bộ hệ số và hiệu ứng riêng.
    Hệ số ra y như chạy riêng từng khối; cái được thêm là sai số của một tổ hợp giữa các khối, vì cùng ngân hàng hay cùng năm ở hai khối được coi là liên quan nhau.
    Sai số cụm hai chiều (ngân hàng, năm), nhân G/(G−1) với G là số cụm nhỏ nhất; phân phối t với số năm − 1 = 17 bậc tự do."""
    def __init__(self, cach):
        self.cach = list(cach); self.cert, uC = pd.factorize(np.concatenate([c.cert for c in cach])); self.nam, uN = pd.factorize(np.concatenate([c.nam for c in cach]))
        self.G, self.T = len(uC), len(uN); self.v = np.cumsum([0] + [c.n for c in cach]); self.o, uO = pd.factorize(self.cert.astype(np.int64) * self.T + self.nam); self.H = len(uO)
        n, K, g = int(self.v[-1]), sum(c.m.k + c.m.khu.hang + 1 for c in cach), min(self.G, self.T); self.f = g / (g - 1) * (n - 1) / (n - K); self.df = g - 1; self.sua_am = 0

    def tong(self, he_so, s=None):
        """Tổng phần đóng góp vào sai số theo ngân hàng, theo năm, theo ô ngân hàng–năm, cho từng tổ hợp (một dòng của he_so)."""
        H = np.atleast_2d(np.asarray(he_so, float)); s = [c.s for c in self.cach] if s is None else s; R = len(H); B, N, O = np.zeros((self.G, R)), np.zeros((self.T, R)), np.zeros((self.H, R))
        for i in range(len(self.cach)):
            k = slice(self.v[i], self.v[i + 1])
            for r in np.flatnonzero(H[:, i]): z = H[r, i] * s[i]; B[:, r] += np.bincount(self.cert[k], z, self.G); N[:, r] += np.bincount(self.nam[k], z, self.T); O[:, r] += np.bincount(self.o[k], z, self.H)
        return B, N, O

    def se(self, he_so):
        """Sai số của tổng he_so[c] × tác động của cách c. Phương sai hai chiều âm thì lấy số lớn hơn của hai phương sai một chiều (đếm vào sua_am)."""
        b, t, o = ((x ** 2).sum(0) for x in self.tong(he_so)); V = b + t - o; am = V <= 0; self.sua_am += int(am.sum()); return np.sqrt(self.f * np.where(am, np.maximum(b, t), V))


# ------------------------------------------------------------------ cách (ii): tráo năm có ràng buộc
class TraoD:
    """Một cách làm dưới dạng bảng chéo, để tráo năm nhanh. bc: BangCheo; G, e: bảng chéo và tích với biến kết quả SAU khi khử; ten: các cột.
    tang: mảng năm kết quả × năm bản đồ × cột; tang[t, s] = phần góp của các dòng năm t vào mức tăng trung bình khi +1°C, nếu năm t dùng bản đồ s (0 cho mưa).
    Vì vậy mỗi lượt tráo tính lại CẢ mức tăng trên thời tiết đã tráo, không chỉ hệ số (SUA_DOI.md V1)."""
    def __init__(self, bc, G, e, ten, tang):
        self.bc, self.G, self.ten, self.e = bc, G, list(ten), e; self.tang = np.asarray(tang, float) / bc.cd[[bc.cot.index(c) for c in ten]]
        that = np.array([[bc.vt[t - bc.tre] for t in bc.nam]]); self.I0 = bc.chi_so(that, ten)[0]; self.g0 = np.stack([G[:, self.I0[:, j]].sum(1) for j in range(len(ten))], 1)          # tích của mọi cột con với thời tiết THẬT
        self.d = self._d(that)[0]; self.A0 = self.g0[self.I0].sum(0); self.b = np.linalg.solve(self.A0, e[self.I0].sum(0)); self.ma = float(self.d @ self.b)

    def _d(self, s): return self.tang[np.arange(self.bc.T)[None, :], s].sum(1)

    def voi_tang(self, tang):
        """Cùng hệ số, mức tăng lấy trên tập dòng khác (D★)."""
        o = copy.copy(self); o.tang = np.asarray(tang, float) / self.bc.cd[[self.bc.cot.index(c) for c in self.ten]]; o.d = o._d(np.array([[self.bc.vt[t - self.bc.tre] for t in self.bc.nam]]))[0]; o.ma = float(o.d @ o.b); return o._giai() if hasattr(self, "A") else o

    def trao(self, s):
        """s: bảng vị trí năm (R × T) của các hoán vị. Trả một bản sao mang kết quả tráo. Với mỗi hoán vị tính sẵn hai thứ, dùng cho mọi giả thuyết:
        a = tác động ước lượng khi thời tiết bị tráo, trên biến kết quả gốc;   K = tác động ước lượng khi lấy từng cột thời tiết THẬT làm biến kết quả.
        Trừ X_thật · b khỏi biến kết quả rồi tráo thì tác động ra đúng a − K b, nên không phải chạy lại."""
        o = copy.copy(self); o.s, o.I = s, self.bc.chi_so(s, self.ten); k = len(self.ten); o.A = np.empty((len(s), k, k))
        for p in range(k):
            for q in range(p, k): o.A[:, p, q] = o.A[:, q, p] = self.G[o.I[:, :, p][:, :, None], o.I[:, :, q][:, None, :]].sum((1, 2))
        return o._giai()

    def _giai(self):
        self.L = np.linalg.solve(self.A, self._d(self.s)[:, :, None])[:, :, 0]; self.K = np.einsum("rj,rjq->rq", self.L, self.g0[self.I].sum(1)); self.a = np.einsum("rj,rj->r", self.L, np.stack([self.e[self.I[:, :, j]].sum(1) for j in range(len(self.ten))], 1)); return self

    def lat(self, s):
        """Chỉ giữ một phần các lượt tráo (s: slice). Dùng để tráo mọi độ dài khối trong một lần rồi tách ra."""
        o = copy.copy(self); o.a, o.K = self.a[s], self.K[s]; return o

    def nhieu(self):
        """Tác động ở từng lần tráo sau khi trừ đúng phần thời tiết mà chính cách làm này ước lượng được."""
        return self.a - self.K @ self.b


def bang_tang(gan, bd, cap, nam_ban_do):
    """Mảng `tang` cho TraoD: năm kết quả × năm bản đồ × cột. gan: ma trận gán của TẬP DÒNG đem lấy trung bình; cap: với mỗi cột một cặp (cột sau khi +1°C, cột gốc), None thì mức tăng bằng 0 (mưa)."""
    s = np.asarray(nam_ban_do) - bd.n0; n = len(gan.nam); o = np.zeros((len(gan.theo_nam), len(s), len(cap))); M = np.nan_to_num(bd.M)
    for a, (t, i) in enumerate(gan.theo_nam):
        w = np.asarray(gan.khoi[t].sum(0)).ravel()
        for j, c in enumerate(cap):
            if c: o[a, :, j] = w @ (M[:, s, bd.cot.index(c[0])] - M[:, s, bd.cot.index(c[1])]) / n
    return o


class KiemTrao:
    """Cách (ii) của SUA_DOI.md mục 2b: kiểm Σ h_c · θ_c = d, với θ_c là tác động +1°C của cách làm c (D0, D1: hai khối; D0 − D1: bốn khối).

    Bước 1, ràng buộc: gộp các khối thành một hệ, giải bình phương nhỏ nhất với ĐÚNG MỘT ràng buộc Σ h_c · θ_c = d.
       θ của bên GDD, EDD là ΔG·b_G + ΔE·b_E; giả thuyết chỉ nói về tổng đó nên hướng còn lại của (b_G, b_E) và hệ số mưa vẫn tự do.
    Bước 2, trừ toàn bộ phần thời tiết theo nghiệm có ràng buộc khỏi biến kết quả của từng khối.
    Bước 3, tráo năm trên phần còn lại; mọi khối dùng chung một hoán vị. Phân phối của tổ hợp cho biết hiệu lệch khỏi d bao nhiêu là do may rủi.
    Với thời tiết thật, tổ hợp tính trên phần còn lại đúng bằng D − d. Mọi thứ tuyến tính theo d nên p của mọi d tính được ngay, và khoảng tin cậy là các d không bị bác bỏ."""
    def __init__(self, khoi, h):
        self.khoi, self.h = list(khoi), np.asarray(h, float); self.w = [g * np.linalg.solve(k.A0, k.d) for g, k in zip(self.h, self.khoi)]; m = sum(g * k.d @ w for g, k, w in zip(self.h, self.khoi, self.w)); self.w = [w / m for w in self.w]
        self.D = float(sum(g * k.ma for g, k in zip(self.h, self.khoi))); self.co = max(abs(k.ma) for k in self.khoi); self.gm = -sum(g * k.K @ w for g, k, w in zip(self.h, self.khoi, self.w)); self.al = self.goc([k.a for k in self.khoi], [k.b for k in self.khoi], self.D)

    def goc(self, a, b, D):
        """Tổ hợp ở từng lần tráo khi ép về d = 0. Tuyến tính theo biến kết quả, nên bước hiệu chuẩn dùng lại được cho phần cộng thêm."""
        return sum(g * (x - k.K @ (y - w * D)) for g, k, x, y, w in zip(self.h, self.khoi, a, b, self.w))

    def tac_dong_rang_buoc(self, d=0.0):
        """Tác động của từng khối theo nghiệm có ràng buộc. Với D0 = 0 hay D1 = 0 thì hai khối ra cùng một số: tác động chung."""
        return [float(k.d @ (k.b - w * (self.D - d))) for k, w in zip(self.khoi, self.w)]

    def p(self, d=0.0):
        """p hai phía của giả thuyết "tổ hợp = d". d có thể là một dãy số."""
        d = np.atleast_1d(np.asarray(d, float)); t = np.abs(self.D - d); dem = np.array([(np.abs(self.al + self.gm * x) >= u - SAI_SO_BANG * max(u, self.co)).sum() for x, u in zip(d, t)]); r = (1 + dem) / (1 + len(self.al)); return float(r[0]) if len(r) == 1 else r

    def khoang(self, buoc=0.05, toi_da=6):
        """Khoảng 95% = mọi d có p(d) > 5%, dò trên lưới cách nhau 0,05 bp (SUA_DOI.md đòi tới 0,1 bp), lấy hai đầu ngoài cùng.
        Dò rộng dần; tới hết mà đầu vẫn chưa bị bác bỏ thì trả vô cùng ở đầu đó."""
        if 1 / (1 + len(self.al)) > MUC: return -np.inf, np.inf                # quá ít cách xếp (khối 6 năm: 6 cách) thì không giá trị nào bị bác bỏ được
        r = 8 * max(float(np.std(self.al)), buoc)
        for _ in range(toi_da):
            m = int(np.ceil(r / buoc)); l = self.D + buoc * np.arange(-m, m + 1); giu = np.concatenate([(np.abs(self.al[:, None] + self.gm[:, None] * z) >= np.abs(self.D - z)).sum(0) for z in np.array_split(l, 1 + len(l) // 2000)]); nhan = (1 + giu) / (1 + len(self.al)) > MUC + 1e-12; i = np.flatnonzero(nhan)
            if not nhan[0] and not nhan[-1]: return float(l[i[0]]), float(l[i[-1]])
            r *= 2
        return (-np.inf if nhan[0] else float(l[i[0]])), (np.inf if nhan[-1] else float(l[i[-1]]))


def khoang_doi(uoc, gia, muc=1 - MUC):
    """Khoảng cho từng phần đóng góp (SUA_DOI.md mục 2c): phân vị 2,5% và 97,5% của phần đóng góp tráo, dời về giá trị ước lượng."""
    a = (1 - muc) / 2; lo, hi = np.quantile(gia, [a, 1 - a]); return float(uoc + lo), float(uoc + hi)


# ------------------------------------------------------------------ quán tính của phần dư theo vùng
def quan_tinh_vung(u, nam, vung):
    """Tương quan giữa phần dư trung bình của một vùng năm nay và năm trước, gộp mọi vùng, cân theo số dòng. Chỉ để cảnh báo (SUA_DOI.md mục 2c).
    Phần dư đã trừ hiệu ứng ngân hàng và chỉ có 18 năm nên số này thấp hơn quán tính thật; vì vậy phải so với đúng số này tính trên dữ liệu giả."""
    v, V = ma_hoa(vung); t = np.asarray(nam) - np.min(nam); T = int(t.max()) + 1; o = v * T + t; n = np.bincount(o, minlength=V * T).reshape(V, T).astype(float); M = np.bincount(o, u, V * T).reshape(V, T) / np.maximum(n, 1)
    tb = (n * M).sum(1, keepdims=True) / np.maximum(n.sum(1, keepdims=True), 1); M = np.where(n > 0, M - tb, 0.0); w = np.minimum(n[:, 1:], n[:, :-1]); a, b = M[:, 1:], M[:, :-1]; m = np.sqrt((w * a * a).sum() * (w * b * b).sum()); return float((w * a * b).sum() / m) if m > 0 else np.nan


if __name__ == "__main__":                                                     # chay.sh gọi ở hai dòng đầu: loi.py kiem_bam, rồi loi.py khoa_dau_vao
    if sys.argv[1:] == ["kiem_bam"]: kiem_bam(); sys.exit(0)
    if sys.argv[1:] != ["khoa_dau_vao"]: dung("dùng: python3 -B loi.py kiem_bam | khoa_dau_vao")
    print("Đầu vào của lần chạy này: " + "; ".join(f"{k} = {v}" for k, v in khoa_dau_vao().items()), flush=True)
