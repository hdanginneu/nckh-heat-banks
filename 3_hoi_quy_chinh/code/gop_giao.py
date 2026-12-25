"""gop_giao.py — dựng du_lieu_gia_chung/ (một bộ bảng r18 GIẢ, hạt giống cố định, có mã băm) và dap_an/ (kết quả của code này trên bộ đó), để ghép với bản viết độc lập của đồng đội. Chỉ chạy khi thử; chay.sh không gọi.
Dùng: python3 -B gop_giao.py <thư mục tạm>
Bước chọn khối và phép 5 dùng số ngẫu nhiên riêng của gói, nên hai bản viết độc lập không thể ra cùng từng số: đáp án không kèm hai bước đó. Ở đây tỷ lệ báo nhầm của bước chọn khối được ĐẶT SẴN để chạy tiếp, không phải kết quả tính."""
import hashlib, os, shutil, subprocess, sys, time
from pathlib import Path
import gia_bang30
DAY = Path(__file__).resolve().parent; GOI = DAY.parent
CHEP = ["ro_ri.csv", "dong_vao_mau.csv", "ck_quan_tinh_nhiet.csv", "p1_cac_cot.csv", "p1_dong_mat.csv", "p1_muc_du_so_cay_trong.csv", "p1_kich_ban_nam_nong.json", "p2_nen_khac.csv", "p2_nen_cu_toi_dau.csv", "p2_phan_do_chong.csv", "p3_dai.csv", "p3_tung_ban.csv", "p4_bang_nam.csv", "p4_o_mot_ngan_hang.csv", "p6_log_ty_so.csv", "p6_dem_0_duong.csv", "p6_kem_theo.csv",
        "p7_vung_nam_farmshare.csv", "p7_vung_nam_du_hai_muc.csv", "p8_hai_nua.csv", "p8_nen_do_lai.csv", "p8_bo_tung_nam.csv", "p9_bao_nham_sai_so_thuong.csv", "p9_gioi_han_ton_that.csv", "dc_doi_chung.csv", "dc_ngo_dau_khac.csv", "p9_bo_cot_nn.csv", "giao.csv", "mh_rieng.csv"]


def main():
    W = Path(sys.argv[1]).resolve(); shutil.rmtree(W, ignore_errors=True); W.mkdir(parents=True); D, K = GOI / "du_lieu_gia_chung", GOI / "dap_an"; [shutil.rmtree(x, ignore_errors=True) for x in (D, K)]; K.mkdir()
    gia_bang30.sinh(D, nh=450, so_hat=300, hat_giong=20261224, giam_A=1.0, giam_A_nn=.6, qt_nhiet=.35); bam = [f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {f.name}" for f in sorted(D.iterdir())]; (D / "BAM.sha256").write_text("\n".join(bam) + "\n", encoding="utf-8")
    m = {k: v for k, v in os.environ.items() if not k.startswith(("RQ3_", "R16_", "R18_", "R12_"))} | dict(R18_RA=str(D), R12_RA=str(W / "khong_co"), R16_OUT=str(W / "ra"), RQ3_R9_OUT=str(W / "ra"), PYTHONDONTWRITEBYTECODE="1", OMP_NUM_THREADS="1", VECLIB_MAXIMUM_THREADS="1", R16_CK_NEN="50", R16_CK_NEN_TOI_DA="50", R16_P5_SO_BO="50", R16_P5_R_NAM="99", R16_TIEN_TRINH="1")
    for c in (["b0_kiem_dau_vao.py"], ["chon_khoi.py", "chuan_bi"], ["tu_kiem.py", "dat_san", "ra5"]): subprocess.run([sys.executable, "-B", str(DAY / c[0]), *c[1:]], env=m, check=True, capture_output=True)
    r = subprocess.run(["bash", str(GOI / "chay.sh")], env=m, capture_output=True, text=True); assert r.returncode == 0 and "== XONG" in r.stdout, r.stdout[-3000:]; [shutil.copy(W / "ra" / f, K / f) for f in CHEP]
    code = hashlib.sha256("".join(hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(DAY.glob("*.py"))).encode()).hexdigest()[:16]
    (K / "DOC_TRUOC.md").write_text("\n".join(["# Đáp án trên dữ liệu giả", "", "**NGƯỜI VIẾT LẠI KHÔNG ĐƯỢC MỞ các tệp csv ở đây trước khi bản của mình ra số.**", "", "**DỮ LIỆU GIẢ. Không số nào là kết quả nghiên cứu.**", "", f"Do `code/gop_giao.py` ghi lúc {time.strftime('%d/%m/%Y %H:%M:%S')}, từ `du_lieu_gia_chung/` (mã băm ở `BAM.sha256`), code `{code}`.", "",
        "- So được từng số: hệ số, p khối 5 và 6 năm, khoảng 90%, số dòng, các bảng đếm, tỷ lệ báo nhầm theo khối. Sai lệch cho phép 1e-6.", "- Không so được: `p_nam`, `p_khoi_2_nam`, `p_khoi_3_nam`, `bao_nham_trao_nam`, vì dùng dãy số ngẫu nhiên riêng của gói này. Chỉ nên gần nhau.", "- Không kèm bước chọn độ dài khối và phép 5, cũng vì số ngẫu nhiên. Trong lần chạy tạo ra đáp án, tỷ lệ báo nhầm của bước chọn khối được **đặt sẵn** để đi tiếp; nó không nói khối 5 năm có đạt trên bộ này hay không."]) + "\n", encoding="utf-8"); print("xong", len(CHEP), "tệp")


if __name__ == "__main__": main()
