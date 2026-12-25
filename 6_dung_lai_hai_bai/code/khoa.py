"""khoa.py <thư mục kết quả> <thư mục tam> <phần> <lệnh…> — người trông của chay.sh. Không tính gì.
  1. Giữ khoá ở cả hai thư mục, để không có hai lần chạy cùng ghi vào một chỗ. Khoá do hệ điều hành giữ, tự mở khi mọi tiến trình của lần chạy đã tắt; không bao giờ phải xoá tay tệp khoá.
  2. Giữ máy không ngủ trong lúc chạy (caffeinate, chỉ trên macOS). Gập màn hình thì máy vẫn ngủ.
  3. Chép mọi thứ in ra màn hình vào <thư mục kết quả>/chay_log.txt.
  4. Bấm Ctrl-C hay đóng cửa sổ thì tắt mọi tiến trình con.
  5. In dòng cuối cùng, luôn là "== XONG …" hoặc "== CHƯA XONG …", kể cả khi lệnh bên trong chết đột ngột. Dòng đó cũng nằm trong TRANG_THAI.txt.
Mã thoát: 0 = xong; 4 = đang có lần chạy khác; 130 = bị ngắt; còn lại là mã của bước dừng."""
import fcntl, os, select, shutil, signal, subprocess, sys, time
from pathlib import Path

RA, TAM, PHAN, LENH = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], sys.argv[4:]
gio = lambda: time.strftime("%d/%m/%Y %H:%M:%S")


def noi(m, f=None):
    try: print(m, flush=True)
    except OSError: pass                                                       # cửa sổ đã đóng thì vẫn phải ghi được vào nhật ký
    if f: f.write((m + "\n").encode()); f.flush()


def khoa(thu_muc):
    thu_muc.mkdir(parents=True, exist_ok=True); f = os.open(thu_muc / "khoa.lock", os.O_RDWR | os.O_CREAT, 0o644)
    try: fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError: noi(f"DỪNG: một lần chạy r15 khác đang dùng {thu_muc}. Chờ lần đó kết thúc rồi hãy gõ lại lệnh.\n== CHƯA XONG: lần gọi này không chạy gì, lần chạy kia vẫn tiếp tục."); sys.exit(4)
    return f


K = [khoa(p) for p in dict.fromkeys((RA.resolve(), TAM.resolve()))]; log = open(RA / "chay_log.txt", "ab"); tt = RA / "TRANG_THAI.txt"; t0 = time.time()
lai = f"bash chay.sh {PHAN}"; noi(f"== {gio()} bắt đầu: {lai}", log)
if sys.platform == "darwin" and shutil.which("caffeinate"): subprocess.Popen(["caffeinate", "-i", "-w", str(os.getpid())], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
con = subprocess.Popen(LENH, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, start_new_session=True, pass_fds=K, env={**os.environ, "R15_KHOA": str(os.getpid())})
bi_ngat = []; tt.write_text(f"ĐANG CHẠY phần {PHAN}, từ {gio()}, tiến trình {con.pid}\n", encoding="utf-8")


def tat(sig, *_):
    bi_ngat.append(sig)
    for s, cho in ((signal.SIGTERM, 5), (signal.SIGKILL, 5)):
        try: os.killpg(con.pid, s)
        except ProcessLookupError: break
        except PermissionError: pass                                           # macOS báo lỗi này khi trong nhóm chỉ còn tiến trình đã chết
        het = time.time() + cho
        while time.time() < het and con.poll() is None: time.sleep(.1)


for s in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP): signal.signal(s, tat)
while not bi_ngat:
    if not select.select([con.stdout], [], [], 1)[0]:
        if con.poll() is None: continue
        break                                                                  # lệnh chính đã chết mà tiến trình con còn giữ đường ống: không chờ nữa, tắt hết ở dưới
    d = os.read(con.stdout.fileno(), 65536)
    if not d: break
    log.write(d); log.flush()
    try: sys.stdout.buffer.write(d); sys.stdout.buffer.flush()
    except OSError: pass
ma = con.wait(); ma = 128 - ma if ma < 0 else ma                             # bị giết bởi tín hiệu n thì báo 128 + n, như mọi lệnh shell
try: os.killpg(con.pid, signal.SIGKILL)                                        # tiến trình nào của lần chạy còn sót thì tắt nốt
except (ProcessLookupError, PermissionError): pass
bc = RA / "BAO_CAO.md"; phut = (time.time() - t0) / 60
if bi_ngat: ma, cuoi = 130, f"== CHƯA XONG: bị ngắt lúc {gio()}. Gõ lại đúng lệnh cũ để chạy tiếp: {lai}. Phần đã xong được dùng lại."
elif ma == 0 and bc.exists() and bc.stat().st_mtime >= t0 - 2: cuoi = f"== XONG phần {PHAN.upper()} lúc {gio()}, {phut:.0f} phút. Báo cáo: {bc}"
elif ma == 0: ma, cuoi = 1, f"== CHƯA XONG: lệnh chạy hết nhưng không có báo cáo mới ở {bc}."
else: cuoi = f"== CHƯA XONG: dừng với mã {ma} lúc {gio()}. Đọc dòng DỪNG hoặc dòng lỗi ở trên, sửa đúng chỗ đó rồi gõ lại: {lai}. Phần đã xong được dùng lại. Đừng sửa code để vượt."
tt.write_text(cuoi + "\n", encoding="utf-8"); noi(cuoi, log); sys.exit(ma)
