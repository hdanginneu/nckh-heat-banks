"""tao_bo_chung.py — dựng bộ dữ liệu giả CHUNG (hạt giống cố định) và đáp án của code này trên bộ đó, để ghép với bản viết lại độc lập của đồng đội.

  python3 -B tao_bo_chung.py [thư mục tạm còn trống]

- ../du_lieu_gia_chung/: tệp gốc giả, moi_truong.sh, MA_BAM.txt (SHA-256 từng tệp). Người viết lại CHỈ dùng thư mục này.
- ../dap_an/: đáp án ghi tay của các ngân hàng bẫy, và ket_qua/ là tệp ra của code này. Người viết lại không được mở trước khi xong.
Chỉ dùng cho việc đối chiếu, không nằm trong đường chạy thật."""
import hashlib, os, shutil, subprocess, sys, tempfile
from pathlib import Path
import gia_tho

CODE = Path(__file__).resolve().parent; GOI = CODE.parent; HAT_GIONG, NH, HAT = 2412, 200, 4
bam = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


def ma_bam(d, bo=()): F = sorted(p for p in d.rglob("*") if p.is_file() and p.name not in ("MA_BAM.txt", *bo)); (d / "MA_BAM.txt").write_text("".join(f"{bam(p)}  {p.relative_to(d)}\n" for p in F), encoding="utf-8"); return len(F)


def main():
    tam = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(tempfile.mkdtemp(prefix="r18_bo_chung_")); C, D = GOI / "du_lieu_gia_chung", GOI / "dap_an"
    for d in (C, D):
        if d.exists(): shutil.rmtree(d)
    e, H, X = gia_tho.sinh(C, HAT_GIONG, NH, HAT); D.mkdir(); shutil.move(C / "dap_an.json", D / "dap_an_bay.json")
    (C / "moi_truong.sh").write_text('# source du_lieu_gia_chung/moi_truong.sh  (chạy được ở bất cứ chỗ nào; tệp ra nằm cạnh thư mục này)\n_G="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" && pwd)"\n' + "".join(f'export {k}="{v.replace(str(C), "$_G") if k not in ("R18_TAM", "R18_RA") else "$_G/../thu_bo_chung/" + ("tam" if k == "R18_TAM" else "ra")}"\n' for k, v in e.items()), encoding="utf-8")
    (C / "DOC_TRUOC.md").write_text(f"""# Bộ dữ liệu giả chung của r18

**DỮ LIỆU GIẢ. Mọi con số đều bịa.** Đúng tên tệp, tên cột, ô trống và các bẫy của tệp thật. {len(H)} hạt, {X.CERT.nunique()} tổ chức, hạt giống {HAT_GIONG}.

- `tho/`: tệp FDIC, chi nhánh, USDA. `nhom/`: nhiệt, mưa, Tmax ngày, bản đồ hạt, hai bảng cũ.
- `moi_truong.sh`: đặt các biến môi trường ghi trong `DAC_TA.md`.
- `MA_BAM.txt`: mã SHA-256 từng tệp. Kiểm: `cd du_lieu_gia_chung && shasum -a 256 -c MA_BAM.txt`.
- Có thêm tệp chi nhánh năm 2024 làm bẫy: bảng 1995–2024 chỉ được đọc tới 30/6/2023.

Người viết lại độc lập làm theo `DAC_TA.md` và `QUY_TAC_CHIA_DU_LIEU.md`, chạy trên bộ này. **Không mở `dap_an/` trước khi bản của mình chạy xong.** Xong rồi so từng cột của mục 3 trong `DAC_TA.md`, chênh quá sai số số học (tương đối 10⁻⁹) là phải tìm nguyên nhân; không bên nào mặc nhiên đúng.
""", encoding="utf-8"); n = ma_bam(C)
    e |= dict(R18_TAM=str(tam / "tam"), R18_RA=str(D / "ket_qua")); r = subprocess.run(["bash", str(GOI / "chay.sh")], env={k: v for k, v in os.environ.items() if not k.startswith("R18_")} | e, capture_output=True, text=True)
    if r.returncode: sys.exit("DỪNG: code không chạy trọn trên bộ chung:\n" + (r.stdout + r.stderr)[-800:])
    k = subprocess.run([sys.executable, "-B", str(CODE / "ban_doc_lap.py")], env={**os.environ, **e}, capture_output=True, text=True); L = [x for x in k.stdout.splitlines() if x.startswith(("khớp", "LỆCH"))]
    (D / "DOC_TRUOC.md").write_text(f"""# Đáp án của r18 trên bộ dữ liệu giả chung

**Người viết lại độc lập KHÔNG được mở thư mục này trước khi bản của mình chạy xong.** Xem trước thì hai bản không còn độc lập.

**DỮ LIỆU GIẢ.** Các số ở đây không phải kết quả.

- `ket_qua/`: tệp ra của `chay.sh` trên `du_lieu_gia_chung/`, đúng tên và cột ở mục 3 của `DAC_TA.md`.
- `dap_an_bay.json`: lý do loại phải ra ở từng ngân hàng bẫy, ghi tay trước khi chạy. Khoá `cert|năm`; rỗng là vào mẫu; null là không được có dòng.
- Bản viết độc lập trong gói (`code/ban_doc_lap.py`) khớp {sum(x.startswith("khớp") for x in L)}/{len(L)} mục trên bộ này.
""", encoding="utf-8"); m = ma_bam(D); print(f"bộ chung: {n} tệp; đáp án: {m} tệp; bản độc lập khớp {sum(x.startswith('khớp') for x in L)}/{len(L)}"); sys.exit(0 if k.returncode == 0 else 1)


if __name__ == "__main__": main()
