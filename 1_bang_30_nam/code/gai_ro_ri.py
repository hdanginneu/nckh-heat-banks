"""gai_ro_ri.py — dòng 7 của bảng kiểm rò rỉ: trước khi đụng tới dữ liệu thật, dựng một bộ tệp gốc GIẢ nhỏ, chạy sáu bước đầu của chính bộ code này trên đó, rồi cố ý gài từng loại rò rỉ (danh sách GAI trong ro_ri.py).
Bảng kiểm phải ĐẠT khi chưa gài và phải HỎNG đúng dòng khi đã gài. Có một loại không bắt được thì dừng: phép kiểm không bắt được lỗi thì chữ ĐẠT của nó không có nghĩa.
Bộ giả nằm trong thư mục tạm, xoá ngay sau khi thử. Số của nó không vào báo cáo, chỉ có chữ ĐẠT hay HỎNG."""
import shutil, subprocess
from chung import *

BUOC = ["0_kiem_tep", "1_ngan_hang", "2_nen", "3_dia_ban", "4_nong_mua", "5_ngo_dau", "6_bang"]


def con():
    import ro_ri
    X = ro_ri.doc(); R, _ = ro_ri.kiem(X); hong = [t for _, t, a, _ in R if a is False]; print("KQ" + json.dumps(dict(hong=hong, gai=[(str(k), t, bool(b), h) for k, t, b, h in ro_ri.thu_gai(X)]), ensure_ascii=False))


def lam():
    import gia_tho
    g = tam() / "gai"; shutil.rmtree(g, ignore_errors=True); g.mkdir(parents=True); e, *_ = gia_tho.sinh(g, hat_giong=7, nh=90, hat_moi_bang=3); env = {k: v for k, v in os.environ.items() if not k.startswith("R18_")} | e
    for lenh in [[f"{b}.py"] for b in BUOC] + [["gai_ro_ri.py", "--con"]]:
        r = subprocess.run([sys.executable, "-B", *lenh], cwd=CODE, env=env, capture_output=True, text=True)
        if r.returncode: dung(f"thử gài rò rỉ: bước {lenh[0]} trên dữ liệu giả không chạy được: {(r.stdout + r.stderr)[-500:]}")
    k = json.loads(next(l for l in r.stdout.splitlines() if l.startswith("KQ"))[2:]); T = pd.DataFrame(k["gai"], columns=["dong", "ro_ri_co_y_gai", "bat_duoc", "cac_dong_bao_hong"]); ghi_csv(T, kiem("gai_ro_ri.csv")); shutil.rmtree(g)
    if k["hong"]: dung(f"bảng kiểm rò rỉ HỎNG trên dữ liệu giả khi chưa gài gì: {k['hong']}")
    if not T.bat_duoc.all(): dung(f"bảng kiểm rò rỉ KHÔNG bắt được: {T[~T.bat_duoc].ro_ri_co_y_gai.tolist()}")
    noi(f"  gài {len(T)} loại rò rỉ trên dữ liệu giả: bảng kiểm báo HỎNG đúng dòng ở cả {len(T)}")


if __name__ == "__main__": con() if sys.argv[1:] == ["--con"] else buoc("gai_ro_ri", ["kiem/gai_ro_ri.csv"], lam)
