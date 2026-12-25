"""buoc_xong.py <tên bước> — mã thoát 0 nếu bước đó đã xong trong đúng lần chạy này và tệp kết quả còn nguyên; 1 nếu chưa."""
import sys
from chung import da_xong
sys.exit(0 if da_xong(sys.argv[1]) else 1)
