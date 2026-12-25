"""khoa.py <tệp khoá> <lệnh…> — giữ khoá rồi mới chạy lệnh, để không có hai lần chạy cùng lúc (chép ý từ r12, đổi tên gói).
Khoá do hệ điều hành giữ, tự mở khi mọi tiến trình của lần chạy đã tắt. Không bao giờ phải xoá tay tệp khoá."""
import fcntl, os, sys

f = os.open(sys.argv[1], os.O_RDWR | os.O_CREAT, 0o644)
try: fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
except OSError: print("DỪNG: r16 đang chạy ở một cửa sổ khác. Chờ lần đó kết thúc, đừng mở lần thứ hai.", flush=True); sys.exit(4)
os.dup2(f, 9); os.environ["R16_KHOA"] = str(os.getpid()); os.execvp(sys.argv[2], sys.argv[2:])
