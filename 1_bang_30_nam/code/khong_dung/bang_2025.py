"""bang_2025.py — mở kết quả để dành: thay đổi tỷ trọng cho vay năm 2025. Chạy bằng lệnh riêng `bash chay_2025.sh`, MỘT lần, sau cùng.

Chỉ chạy khi đủ bốn điều, thiếu một là dừng:
1. thư mục kết quả của r18 đã trọn và chưa bị sửa (mã băm khớp NGUON.json), và là của đúng lần chạy đang nằm trong thư mục tạm;
2. r16 đã khoá khoảng dự kiến: tệp khoang_du_kien_2025.json trong thư mục kết quả của r16, có "ma_lan_chay_r18" bằng mã của lần chạy này và "du_lieu_gia" cùng loại;
3. có tệp chi nhánh 30/6/2024 của FDIC (tới 24/12/2026 chưa tải; cần người dùng đồng ý);
4. chưa mở lần nào với lần chạy này. Code hay dữ liệu đổi rồi mở lại thì mọi lần mở trước vẫn được ghi trong NGUON_2025.json.
Dựng bảng bằng ĐÚNG hàm của bảng chính (dung_bang trong 6_bang.py), hằng số lấy nguyên từ lần chạy chính. Ra nam_2025/: bang_2025.parquet (cùng cột bang30), W_2025.npz, NGUON_2025.json (giờ mở, mã băm). Không tính số nào nối nóng với ngân hàng: r16 làm, và chỉ báo 2025 nằm trong hay ngoài khoảng."""
import importlib
import scipy.sparse as sp
import hang_so
from chung import *

NAM_CN = DE_DANH - 1


def main():
    D = duong_dan(); ra = D["RA"]; L = lan_chay(); f = ra / "NGUON.json"; dich = ra / "nam_2025"
    if not f.exists(): dung("chưa có kết quả trọn của r18. Chạy trước: bash chay.sh")
    N = doc_json(f); hong = [t for t, h in N["tep_ra"].items() if not (ra / t).exists() or bam(ra / t) != h]
    if N["ma_lan_chay"] != L["ma"] or hong: dung(f"thư mục kết quả của r18 không phải của lần chạy này hoặc đã bị sửa {hong[:3]}. Chạy lại: bash chay.sh")
    cu25 = doc_json(dich / "NGUON_2025.json") if (dich / "NGUON_2025.json").exists() else {}
    if cu25.get("ma_lan_chay") == L["ma"]: dung(f"năm 2025 đã mở lúc {cu25['mo_luc']}. Chỉ mở một lần.")
    truoc = cu25.get("cac_lan_mo_truoc", []) + ([{k: cu25[k] for k in ("ma_lan_chay", "mo_luc", "dong", "vao_mau")}] if cu25 else [])          # code hay dữ liệu đã đổi sau lần mở trước: vẫn cho mở, nhưng ghi lại, và bài phải nói đã xem
    r16 = Path(os.environ.get("R16_RA") or Path.home() / "Downloads/r16_ket_qua").expanduser() / "khoang_du_kien_2025.json"
    if not r16.exists(): dung(f"r16 chưa khoá khoảng dự kiến cho 2025: không thấy {r16}. Phải có khoảng này TRƯỚC khi mở số 2025")
    k = doc_json(r16)
    if k.get("ma_lan_chay_r18") != L["ma"] or k.get("du_lieu_gia") is not L["du_lieu_gia"]: dung(f"{r16} thuộc lần chạy khác của r18, hoặc khác loại dữ liệu thật/giả")
    S = D["THO"] / "sod"; tep = [S / f"tong_{NAM_CN}.json", *sorted((S / "api").glob(f"sod_{NAM_CN}_*.csv"))]
    if not tep[0].exists() or len(tep) < 2: dung(f"thiếu tệp chi nhánh 30/6/{NAM_CN} của FDIC trong {S / 'api'}. Tệp này chưa tải và chỉ được tải khi người dùng đồng ý. Địa chỉ: https://api.fdic.gov/banks/sod, bộ lọc YEAR:{NAM_CN}, cùng cột và cùng cách đặt tên với các năm trước (xem code/tai_bo_sung.py)")
    if any(tren_may(p) for p in tep): dung(f"tệp chi nhánh {NAM_CN} mới chỉ có trên mây")
    M3, M6 = importlib.import_module("3_dia_ban"), importlib.import_module("6_bang"); y, bo = M3.doc_nam(NAM_CN, tep); y = y[y.tien > 0].groupby(["cert", "nam_sod", "fips_goc", "fips"], as_index=False).agg(tien=("tien", "sum"), so_chi_nhanh=("tien", "size"))
    d = pd.read_parquet(tam() / "nh.parquet"); K = dict(np.load(tam() / "khi_hau.npz")); H = pd.read_csv(tam() / "hat.csv", dtype={"fips": str}); NN = pd.read_parquet(tam() / "nen.parquet"); NN["vi_do"] = NN.hq_nen.map(H.set_index("fips").vi_do); co = np.isfinite(K["G"]).all(1) & np.isfinite(K["mua_mm"]).all(1)
    B, x, W, P, m, pheu, tb, _ = M6.dung_bang(d, [DE_DANH], NN, y, K, H, co, pd.read_parquet(tam() / "tre3.parquet")); g = doc_json(tam() / "nhom_goc.json")[str(NEN_CHINH)]["hang_so"]; hang_so.ap(B, {v: (h["trung_binh"], h["do_lech_chuan"]) for v, h in g.items()})
    cu = pd.read_parquet(ra / "bang30.parquet", columns=["cert", "C0", "C0_chac"]).drop_duplicates("cert").set_index("cert"); B["C0"], B["C0_chac"] = B.cert.map(cu.C0), B.cert.map(cu.C0_chac)
    ghi_pq(B[COT_BANG], dich / "bang_2025.parquet"); thay_tep(dich / "W_2025.npz", lambda q: sp.save_npz(q, W)); luc = time.strftime("%d/%m/%Y %H:%M:%S")
    ghi_json(dict(ma_lan_chay=L["ma"], du_lieu_gia=L["du_lieu_gia"], mo_luc=luc, cac_lan_mo_truoc=truoc, khoang_du_kien=dict(tep=str(r16), sha256=bam(r16)), tep_vao=[dict(ten=p.name, dung_luong=p.stat().st_size, sha256=bam(p)) for p in tep], dong=len(B), vao_mau=int(B.vao_mau.sum()), ly_do_loai={a: int(b) for a, b in B.ly_do_loai.value_counts().items() if a}, tep_ra={t: bam(dich / t) for t in ("bang_2025.parquet", "W_2025.npz")}), dich / "NGUON_2025.json")
    if truoc: noi(f"  LƯU Ý: đây là lần mở thứ {len(truoc) + 1}. Bài phải nói số 2025 đã được xem từ {truoc[0]['mo_luc']}.")
    noi(f"đã mở năm 2025 lúc {luc}: {len(B):,} dòng, vào mẫu {int(B.vao_mau.sum()):,}. Kết quả ở {dich}")


if __name__ == "__main__": main()
