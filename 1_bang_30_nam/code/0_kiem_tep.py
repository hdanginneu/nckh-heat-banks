"""0_kiem_tep.py — kiểm đủ tệp vào, băm từng tệp, đặt mã cho lần chạy -> lan_chay.json. Thiếu tệp thì in hết mọi thứ còn thiếu và chỗ lấy, rồi dừng.
Mã lần chạy = 12 chữ đầu của mã băm gộp mọi tệp code và mọi tệp vào: cùng code, cùng dữ liệu thì cùng mã."""
from chung import *

LAY_TIEP = {"nhiệt": "bảng nhiệt hạt × năm do nhóm dựng từ PRISM (heat_county_year.parquet), ở OneDrive hoặc repo của nhóm. Đặt R18_NHIET nếu để chỗ khác",
            "mưa": "bảng mưa hạt × năm của nhóm (ppt_county_year.parquet), ở repo của nhóm. Đặt R18_MUA nếu để chỗ khác",
            "Tmax ngày": "Tmax từng ngày của từng hạt (county_daily_tmax_1981_2025.npy và weight_counties.csv). Đặt R18_TMAX_NGAY trỏ tới thư mục chứa hai tệp",
            "bản đồ hạt": "https://www2.census.gov/geo/tiger/TIGER2024/COUNTY/tl_2024_us_county.zip . Đặt R18_TIGER nếu để chỗ khác",
            "USDA": "https://www.nass.usda.gov/datasets/ , tệp qs.crops_<ngày>.txt.gz, đặt vào thư mục nass/"}


def lenh_tai(nhom, y):
    r15 = 'python3 "$HOME/Downloads/r15_dung_lai_sat/tai_du_lieu.py"'
    return f'python3 "{CODE / "tai_bo_sung.py"}"   (cần thư mục ~/Downloads/r15_dung_lai_sat)' if (nhom == "FDIC" and y >= 2022) or (nhom == "chi nhánh" and y >= 2020) else r15


def tim():
    d = duong_dan(); T = d["THO"]; co, thieu = [], []

    def them(nhom, p, lay):
        if Path(p).exists(): co.append((nhom, Path(p)))
        else: thieu.append((nhom, str(p), lay))
    them("từ điển FDIC", T / "fdic/tu_dien_risview_properties.yaml", lenh_tai("", 0))
    for y in NAM_BC:
        them("FDIC", T / f"fdic/tai_chinh/tong_{y}1231.json", lenh_tai("FDIC", y)); F = {T / f"fdic/tai_chinh/fin_{y}1231_00000.csv", *(T / "fdic/tai_chinh").glob(f"fin_{y}1231_*.csv")}      # trang đầu luôn phải có; đủ các trang sau hay không thì bước 1 so số dòng với FDIC
        for f in sorted(F): them("FDIC", f, lenh_tai("FDIC", y))
    for y in NAM_SOD:
        them("chi nhánh", T / f"sod/tong_{y}.json", lenh_tai("chi nhánh", y)); F = {T / f"sod/api/sod_{y}_000000.csv", *(T / "sod/api").glob(f"sod_{y}_*.csv")}
        for f in sorted(F): them("chi nhánh", f, lenh_tai("chi nhánh", y))
    F = sorted((T / "nass").glob("qs.crops_*.txt.gz")); them("USDA", F[-1] if F else T / "nass/qs.crops_<ngày>.txt.gz", LAY_TIEP["USDA"])
    for nhom, p in (("nhiệt", d["NHIET"]), ("mưa", d["MUA"]), ("Tmax ngày", d["TMAX_NGAY"] / "county_daily_tmax_1981_2025.npy"), ("Tmax ngày", d["TMAX_NGAY"] / "weight_counties.csv"), ("bản đồ hạt", d["TIGER"])): them(nhom, p, LAY_TIEP[nhom])
    khong = [(n, str(p)) for n, p in (("bảng cũ panel_v3", d["PANEL_V3"]), ("bảng cũ panel_e41", d["PANEL_E41"])) if not p.exists() or tren_may(p)]      # chỉ để so, thiếu thì vẫn chạy
    co += [(n, p) for n, p in (("bảng cũ panel_v3", d["PANEL_V3"]), ("bảng cũ panel_e41", d["PANEL_E41"])) if p.exists() and not tren_may(p)]; return co, thieu, khong


def khong_tron():
    """Không cho dữ liệu giả và dữ liệu thật dùng chung thư mục tạm hay thư mục kết quả."""
    d = duong_dan(); la_gia = (d["THO"].parent / "LA_DU_LIEU_GIA.txt").exists(); ten = "GIẢ" if d["GIA"] else "THẬT"; mac = {k: v for k, v in (("R18_TAM", Path.home() / "Downloads/r18_tam"), ("R18_RA", Path.home() / "Downloads/r18_ket_qua"))}
    if la_gia != d["GIA"]: sys.exit(f"DỪNG: {d['THO']} là dữ liệu {'GIẢ' if la_gia else 'THẬT'} nhưng lần chạy này khai là dữ liệu {ten}. Mở cửa sổ Terminal mới để bỏ các biến R18_* rồi chạy lại.")
    if d["GIA"] and (d["TAM"].resolve() == mac["R18_TAM"].resolve() or d["RA"].resolve() == mac["R18_RA"].resolve()): sys.exit("DỪNG: chạy thử trên dữ liệu giả thì phải đặt R18_TAM và R18_RA sang thư mục khác.")
    if d["TAM"].resolve() == d["RA"].resolve(): sys.exit("DỪNG: R18_TAM và R18_RA phải là hai thư mục khác nhau.")
    d["TAM"].mkdir(parents=True, exist_ok=True); f = d["TAM"] / "LOAI_DU_LIEU.txt"
    if f.exists() and f.read_text(encoding="utf-8").strip() != ten: sys.exit(f"DỪNG: {d['TAM']} đang chứa bảng dựng từ dữ liệu {f.read_text(encoding='utf-8').strip()}, còn lần chạy này là dữ liệu {ten}.")
    f.write_text(ten + "\n", encoding="utf-8"); n = d["RA"] / "NGUON.json"
    if n.exists() and bool(doc_json(n).get("du_lieu_gia")) != d["GIA"]: sys.exit(f"DỪNG: {d['RA']} đang chứa kết quả của loại dữ liệu khác (thật/giả). Đổi R18_RA hoặc đổi tên thư mục đó.")
    if (d["RA"] / "DU_LIEU_GIA.txt").exists() and not d["GIA"]: sys.exit(f"DỪNG: {d['RA']} đang chứa kết quả của dữ liệu GIẢ. Đổi tên thư mục đó rồi chạy lại.")


def cat_ket_qua_cu(ma):
    """Thư mục kết quả đang giữ bản của mã lần chạy khác: đổi tên hai tệp mà người đọc và các gói sau mở trước tiên. Nếu lần chạy này dừng giữa chừng thì không ai nhầm bản cũ là bản mới."""
    ra = duong_dan()["RA"]; n = ra / "NGUON.json"
    if not n.exists() or doc_json(n).get("ma_lan_chay") == ma: return
    cu = doc_json(n).get("ma_lan_chay"); b = ra / "BAO_CAO_r18.md"
    if b.exists(): os.replace(b, ra / "BAO_CAO_r18_cu.md")
    os.replace(n, ra / "NGUON_cu.json"); noi(f"thư mục kết quả đang giữ bản của lần chạy khác ({cu}): NGUON.json đổi tên thành NGUON_cu.json, báo cáo thành BAO_CAO_r18_cu.md. r16 và r14 sẽ không nhận thư mục này cho tới khi lần chạy {ma} xong")


def main():
    khong_tron(); co, thieu, khong = tim(); may = [str(p) for _, p in co if tren_may(p)]
    if thieu:
        noi(f"DỪNG: còn thiếu {len(thieu)} tệp."); nhom = {}
        for n, p, l in thieu: nhom.setdefault((n, l), []).append(p)
        for (n, l), P in nhom.items(): noi(f"  {n}: thiếu {len(P)} tệp, ví dụ {P[0]}\n      cách lấy: {l}")
        sys.exit(2)
    if may: dung("các tệp sau mới chỉ có trên mây; trong Finder bấm chuột phải, chọn 'Always Keep on This Device' rồi chạy lại:\n  " + "\n  ".join(may))
    f = tam() / "bam_nho.json"; nho = doc_json(f) if f.exists() else {}; T = []
    for nhom, p in co:
        s = p.stat(); k = f"{p}|{s.st_size}|{s.st_mtime_ns}"
        if k not in nho: nho[k] = bam(p)
        T.append(dict(nhom=nhom, ten=p.name, duong_dan=str(p), dung_luong=s.st_size, sua_luc=time.strftime("%d/%m/%Y %H:%M:%S", time.localtime(s.st_mtime)), sua_ns=s.st_mtime_ns, sha256=nho[k]))
    ghi_json(nho, f); C = bam_code(); g = duong_dan()["GIA"]; ma = hashlib.sha256(json.dumps([sorted(C.items()), sorted((t["nhom"], t["ten"], t["sha256"]) for t in T), g]).encode()).hexdigest()[:12]; q = tam() / "lan_chay.json"
    cu = doc_json(q) if q.exists() else {}; luc = cu["bat_dau"] if cu.get("ma") == ma else time.strftime("%d/%m/%Y %H:%M:%S")
    ghi_json(dict(ma=ma, du_lieu_gia=g, loai="GIẢ" if g else "THẬT", bat_dau=luc, may=dict(python=sys.version.split()[0], numpy=np.__version__, pandas=pd.__version__), code=C, tep_vao=T, bang_cu_khong_co=khong), q)
    noi(f"đủ tệp: {len(T)} tệp, {sum(t['dung_luong'] for t in T) / 1e9:.2f} GB; dữ liệu {'GIẢ' if g else 'THẬT'}; mã lần chạy {ma}")
    cat_ket_qua_cu(ma)
    for n, p in khong: noi(f"  không có {n} ({p}): phần so với bảng cũ sẽ ghi 'chưa so được'")


if __name__ == "__main__": main()
