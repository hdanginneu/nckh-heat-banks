# P6 · Bản đồ lựa chọn r14

## Chạy tự kiểm

Từ thư mục này, Python 3.12, macOS hoặc Linux. Dùng môi trường đã có đủ thư viện hoặc tạo môi trường tách biệt bên ngoài gói.

```bash
python3.12 -m venv ../venv_r14
source ../venv_r14/bin/activate
python -m pip install -r requirements.txt
bash chay.sh
```

Dòng cuối là lệnh mặc định. Chỉ tạo dữ liệu giả trong thư mục tạm và tự dọn. Xem TU_KIEM.md trước khi diễn giải T4. Máy khác có thể dùng biến PYTHON trỏ tới Python phù hợp. Một lượt tự kiểm thường dưới một phút trên máy phát triển. Với dữ liệu thật, thời gian phụ thuộc số ngân hàng, số nhóm và loại hiệu ứng. Mỗi bản ghi ước lượng sơ bộ bằng thời gian chuẩn bị và xử lý một nhóm × 48. Máy đông bộ nhớ có thể chạy nhanh hơn, nhóm BANG thường tốn thời gian hơn B3.

## Hợp đồng ghép với r18

Giữ nguyên bảng gốc. Chuẩn bị bản xuất có kiểm chứng theo các trường dưới đây. Không điền xác nhận nếu chưa kiểm được bước tương ứng. Đường dẫn mặc định là ~/Downloads/r18_ket_qua. Các tên chưa có trong tài liệu r18 được đề xuất trong GHI_CHU.md.

- `bang30.parquet` theo mô tả r18, một khóa cert nguyên × year, chỉ 1995–2024. Cần các cột trong COT của code/doc_r18.py. Tỷ trọng SHR, DSHR theo điểm %, FS trong [0,1], NPL_tong và NPL_nn đã là bp. Dòng thiếu kết quả có thể để trống. Khi có ly_do_loai, dùng nó để tách các trường hợp mà W đã loại mất Connecticut.
- `W30.npz` dạng scipy sparse, cùng thứ tự dòng với bang30 và cột với `hat.csv` có mã fips 5 chữ số. Hàng hợp lệ có tổng bằng 1. Phải lọc CT từ tiền gửi gốc trước mọi chuẩn hóa ở r18, kể cả khi W cuối đã mất cột 09.
- `G30.npz` có G và nam, hạt × năm đủ 1981–2024, được phép có thêm 2025 ở phần thời tiết. G là tổng phần Tmax vượt 29°C tháng 4–9. N30 là số ngày Tmax trên 30°C cả năm, cùng thứ tự. Nếu thiếu N30 trong G30, thêm `N30.npz` gồm N30, nam và fips kiểu chuỗi. Thiếu cả hai thì dừng. Không nội suy N30 từ GDD.
- `don_vi.json` cần do_ngay_1C và ngay_gt30_1C dương, cùng mốc 1981–1994. Bản mô tả r18 chưa có khóa thứ hai.
- Trong `NGUON.json`, du_lieu_gia phải là false đối với lần chạy thật. tep_ra là từ điển tên tệp → SHA-256 cho bang30, W30, hat.csv, G30. r14 cũng băm những tệp bổ sung, mã, kế hoạch, nhật ký hiệu chuẩn và đầu vào r16 đã dùng.
- `hang_so.json` cần các thuộc tính bên dưới. Đây là **hợp đồng đề xuất**, xác nhận phải do quy trình r18 sinh ra sau khi kiểm. Mưa là độ lệch mùa vụ so với trung bình hạt, đơn vị 100 mm, cột mua_z2 theo r18.

```json
{
  "nam_nen": [1991, 1993],
  "nam_thoi_tiet": [1981, 1994],
  "nam_don_vi": [1981, 1994],
  "nguong_chinh": 29,
  "don_vi_mua": "100mm",
  "mua_tru_trung_binh": true,
  "trong_so_tre": 1,
  "ct_truoc_chuan_hoa": true
}
```

Nếu r18 chưa tạo N30, trưởng nhóm có thể dùng tiện ích sau với cùng nguồn nhiệt ngày bằng °C, cùng địa giới. Tệp NPY có trục ngày từ 01/01/1981 đến hết 2024 hoặc 2025 rồi trục hạt, CSV thứ tự có FIPS ở cột 1. Mọi ngày sau 2024 đều nằm ngoài phép đếm. Chạy tại bước chuẩn bị dữ liệu. Công cụ tạo thư mục tách biệt, xuất N30.npz và in hệ số tăng của N30 để r18 đưa vào don_vi.json. Không ghi đè đầu vào.

```bash
python code/tao_n30.py Tmax.npy weight_counties.csv hat.csv ../bo_sung_n30
```

## Dành cho trưởng nhóm sau khi duyệt

1. Kiểm BAN_GIAO.json trước khi tạo tệp mới. Tại thư mục gói, dùng `shasum -a 256 PLAN.md > PLAN.sha256` trên Mac sau khi thống nhất kế hoạch. Không sửa nội dung đã băm.
2. Nếu có kết quả r16, đặt `chon_khoi.json` trong R16_RA, gồm do_dai_khoi (số nguyên), nam_cuoi_nhiet (tối đa 2024), dung_ket_qua_ngan_hang và du_lieu_gia (cả hai phải là false). Chỉ khi đúng 5 mới in p. Thiếu kết quả chọn khối thì chỉ mô tả. Nếu có cấu hình chung đã xác nhận, đặt thêm giao.csv và/hoặc mh_rieng.csv với ma_hq,he_so_1C,so_dong. Cần cùng định nghĩa, mã và mẫu. Lệch số dòng hoặc hệ số trên 1e−8 thì dừng. Thiếu bảng sẽ ghi chưa đối chiếu.
3. Chạy `bash chay.sh --that` sau khi đã chuẩn bị đủ các tệp. Biến R18_RA, R16_RA, R14_RA ghi đè các đường dẫn mặc định tương ứng trong ~/Downloads. Mặc định khối 5. Cờ `--khoi 6` dùng cho đối chiếu nếu tương ứng r16. Chỉ liệt kê khi độ dài chia hết 30 và có từ 2 tới 7 khối. Nếu ngắn hơn dẫn tới hàng triệu hoán vị, dừng để thống nhất phương án với r16. Không tự giảm số hoán vị.
4. Khi ngắt, gọi lại cùng lệnh với cùng tệp. Các lô mô phỏng và từng nhóm cấu hình đã hoàn thành được dùng lại. Chỉ chạy một tiến trình cho cùng R14_RA. Nếu nghi cache hỏng, dùng R14_RA mới. Thư mục mặc định ~/Downloads/r14_ket_qua/<mã lần chạy> có `hieu_chuan.csv` và hai thư mục sau.

| Bản | Cách lấy mẫu | Cách đọc |
|---|---|---|
| giao | Cả HQ, CN, MH trên các dòng một hạt | Kiểm chính theo P6. Hai mã CN, MH trùng số. Cần đọc cả số cấu hình trùng |
| mh_rieng | HQ và CN trên mẫu rộng, MH trên tập con | Phép đối chiếu riêng theo yêu cầu Hữu Anh. Khác biệt do cả mẫu lẫn cách gán |

Mỗi thư mục có hoi_quy.csv, o.csv, BAO_CAO_r14.md, lua_chon.csv, mau_dong_mat.csv, cat_*.csv, duong_V_J.csv, thoi_gian.txt và các điểm lưu tạm. Các cột p bỏ trống khi chưa đạt điều kiện. Không gộp hai họ kiểm hoặc lựa bản theo mức ý nghĩa.
