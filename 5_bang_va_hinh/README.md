# P9: code sinh bảng và hình

Đọc các tệp kết quả rồi sinh 6 bảng (T1–T6, mỗi bảng `.docx` và `.csv`) và 5 hình (H1–H5, mỗi hình `.png` 300 dpi và `.pdf`). Không tính lại hồi quy; chỉ đọc, chọn, xếp, làm tròn.

## Chạy

    bash chay.sh <thư mục kết quả> <thư mục ra>

- Không đối số: tìm `ket_qua_gia/` ở thư mục đang đứng, cạnh `chay.sh`, rồi thư mục cha; ghi ra `ra/`.
- **Gói này không kèm `ket_qua_gia/`** (mục 6 của phiếu không liệt kê). Đặt thư mục đó cạnh `chay.sh`, hoặc đưa đường dẫn.
- Trỏ từng nguồn bằng biến, có biến thì dùng biến:

      P9_R18=/a/r18 P9_R12=/b/r12 P9_R16=/c/r16 P9_R14=/d/r14 bash chay.sh . ra_that

- Cần python3 với numpy, pandas, matplotlib, python-docx; không cần mạng. Nếu `python3` mặc định thiếu thư viện: `PYTHON=/đường/dẫn/python3 bash chay.sh ...`
- Chạy lại thì ghi đè các tệp T1–T6, H1–H5 trong thư mục ra.

Trường hợp không đạt trong gói sinh bằng:

    P9_R16=ket_qua_gia/r16_khong_dat bash chay.sh ket_qua_gia ra_khong_dat

## Khi có bản thật: xem gì trước

1. `nhat_ky_chay.txt` trong thư mục ra: phần nào "xong", phần nào "chưa có kết quả", và mục "Cần để ý" báo các nguồn lệch nhau (đơn vị +1°C, số dòng).
2. Nhãn DỮ LIỆU GIẢ phải biến mất. Nhãn gắn theo từng nguồn; còn nhãn ở bảng nào là nguồn của bảng đó còn dấu giả.
3. Đọc ngược từng ô: `python3 code/kiem_nguoc.py <thư mục kết quả> <thư mục ra>`. Mọi nguồn phải nằm chung một thư mục, tên `r12 r14 r16 r18`.

Mã thoát: 0 là xong, kể cả khi thiếu tệp; 1 là có phần hỏng vì lý do khác.

## Trong gói

| Tệp | Là gì |
|---|---|
| `code/chay.py` | chạy lần lượt mọi bảng, hình; ghi nhật ký |
| `code/nguon.py` | đọc tệp, tìm dấu giả, đọc độ dài khối từ `chon_khoi.json` |
| `code/dinh_dang.py` | số kiểu Việt Nam |
| `code/bang.py`, `code/xuat_bang.py` | nội dung bảng; ghi `.docx`, `.csv` |
| `code/hinh.py` | năm hình |
| `code/kiem_nguoc.py` | đọc ngược `.docx`, so từng ô với tệp gốc; không dùng code ở trên |
| `code/tu_kiem.py` | chạy mọi phép thử trên `ket_qua_gia/`, sinh `TU_KIEM.md` |
| `tu_kiem/` | kết quả so từng ô; phần ghi chú nhìn bằng mắt |
| `ra_dat/`, `ra_khong_dat/` | bảng và hình từ hai trường hợp giả |
