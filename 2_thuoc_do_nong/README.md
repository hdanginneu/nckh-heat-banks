# P5B · r12 | Hữu Anh | 24/12/2026

Gói gửi trưởng nhóm để chạy trên máy của nhóm. Bản giao chỉ được thử bằng dữ liệu giả, chưa có kết quả nghiên cứu. Mở PLAN.md và GHI_CHU.md trước khi duyệt.

## Kiểm tra trong một lệnh

Cần Python 3.10 trở lên với NumPy, pandas, SciPy, pyarrow. Đã thử trên Python 3.12. Không cần XGBoost. Nếu thiếu thư viện, cài vào môi trường dự án bằng `python3 -m pip install -r requirements.txt`. Trong thư mục P5 chạy

```bash
bash chay.sh
```

Không tham số hoặc `tu-kiem` chỉ sinh dữ liệu giả trong thư mục tạm. Dòng “Bẫy mong đợi HỎNG” là bẫy đã bị chặn. Xem T1–T14 và mã thoát. Có thể đặt đường dẫn trình thông dịch bằng biến PYTHON. Gói không tự cài hoặc tải dữ liệu.

Để xác minh gói ngay khi giải nén, chạy `python3 kiem_ban_giao.py .` trước khi tạo tệp mới trong thư mục. Bộ kiểm đi kèm giống bản do nhóm gửi. Mã phiếu trong BAN_GIAO.json là P5 theo yêu cầu của P5B.

## Trên máy trưởng nhóm

Sau khi trưởng nhóm duyệt, tạo tệp khóa kế hoạch theo lệnh dưới trên macOS. Chưa có tệp khóa trong bản giao. Chạy lệnh ngắn nếu chỉ cần phần mở bài. Lệnh đủ đã bao gồm phần này.

```bash
shasum -a 256 PLAN.md > PLAN.sha256
bash chay.sh da-duyet nang-suat
bash chay.sh da-duyet
```

Lệnh ngắn là tùy chọn. Lệnh đủ chạy cả phần ngắn và dùng lại nếu cùng phiên bản, cùng nguồn, cùng mã băm. Kết quả trong `~/Downloads/r12_ket_qua/chuan` hoặc `$RQ3_R12_OUT/chuan`. Nếu chuyển sang nguồn NOAA dùng thư mục con `noaa`. Đọc BAO_CAO_r12.md khi hiện XONG và có xong_day_du.json. Báo cáo ngắn là BAO_CAO_NANG_SUAT_r12.md. Chỉ chuyển thuoc_tu_hoc.parquet sang r16 sau lần chạy đủ. R12 không hồi quy ngân hàng.

Lưu điểm tiếp tục từng lượt mô phỏng, từng khối kết quả mở bài, bước khóa mô hình, bảng điểm, BEA, bảng xuất và báo cáo. Gõ lại lệnh sau ngắt. Gói sẽ đọc lại đầu vào và kiểm tra rò rỉ, chỉ làm tiếp phần kết quả còn thiếu. Không sửa tệp trong thư mục chạy. Nếu đổi dữ liệu, mã hay kế hoạch, chọn RQ3_R12_OUT mới và đối chiếu lý do với nhóm trước khi chạy. Không tự gộp hai lần. Một thư mục chỉ được một tiến trình dùng tại một thời điểm. Chạy trên macOS hoặc Linux vì mã khóa dùng fcntl. Nếu dừng vì kiểm tra dữ liệu, xem thông báo HỎNG và chuan/kiem_loi.csv nếu có. Không sử dụng bản xuất dở.

| Tình huống khi chạy đủ | Tệp cho r16 |
|---|---|
| Đạt ở 1981–1994 | `chuan/thuoc_tu_hoc.parquet` |
| Chỉ đạt ở 1951–1994 và NOAA đủ đến 2024 | `noaa/thuoc_tu_hoc.parquet` |
| Trượt cả hai hoặc thiếu nguồn dự phòng | Không có tệp giao. Xem lý do trong `chuan/ket_cuc.json` |

Đọc `chuan/BAO_CAO_r12.md` và `chuan/hieu_chuan.csv` để xem dòng đo được tách khỏi lưới quét. Luôn giữ 29°C. Cờ đạt của r16 đánh giá độ tin cậy của p khối, độc lập với cổng học thước. Gói không có số liệu nghiên cứu hay bảng kết quả mẫu.

## Nguồn cần có

Cấu hình mặc định nằm đầu code/doc_du_lieu.py. Thay đổi RQ3_REPO và RQ3_MNT hoặc đặt từng biến sau thành đường dẫn tuyệt đối. Dùng bộ cùng nguồn từ kho của nhóm.

| Biến | Tệp hoặc thư mục |
|---|---|
| RQ3_PATH_TMAX | county_daily_tmax_1981_2025.npy, Celsius, ngày từ 01/01/1981 × hạt. Chấp nhận kết thúc 2024 hay 2025, chỉ tính đến 2024 |
| RQ3_PATH_HAT | weight_counties.csv, có tiêu đề, FIPS ở cột đầu theo thứ tự cột nhiệt |
| RQ3_PATH_HEAT | heat_county_year.parquet, county_fips, year, gdd_ex29 |
| RQ3_PATH_MUA_THANG | ppt_county_month.parquet, county_fips, year, month, ppt_mm |
| RQ3_PATH_MUA_NAM | ppt_county_year.parquet, county_fips, year, ppt_season |
| RQ3_PATH_NASS | tệp USDA NASS Quick Stats về crops dạng TSV nén gzip, ví dụ qs.crops_20261222.txt.gz |
| RQ3_PATH_BEA | thư mục CAINC45_XX_1969_2022.csv từng bang, bản cập nhật 16/11/2023. Chỉ cần khi chạy đủ |
| RQ3_RMA_DIRS | các thư mục USDA RMA Summary of Business, phân cách bằng dấu hai chấm, chứa sobcov_1995.zip tới sobcov_2022.zip. Chỉ cần khi chạy đủ |
| RQ3_PATH_BAN_DO | ZIP TIGER 2024 chứa DBF với GEOID, INTPTLAT, INTPTLON. Chỉ cần khi chạy đủ |
| RQ3_NOAA | Gốc nClimGrid, mặc định `~/Downloads/r15_dung_lai_sat/tho/nclimgrid` |
| RQ3_PATH_CHON_KHOI | Tệp JSON tùy chọn. Mặc định là `$R16_RA/chon_khoi.json`, R16_RA mặc định `~/Downloads/r16_ket_qua` |

## Tệp chọn khối

Tên khóa theo phiếu. Cần `du_lieu_gia=false`, `dung_ket_qua_ngan_hang=false`, `nam_cuoi_nhiet` nguyên trong 1981–2024 và `do_dai_khoi` là ước nguyên dương của 30 hoặc null. Tệp mới phải có cả hai trường sau.

| Trường | Kiểu và ý nghĩa |
|---|---|
| `dat` | Boolean. Chỉ true khi đã chọn được độ dài và phép chọn của r16 đạt |
| `ty_le_bao_nham` | Đối tượng JSON. Khóa là số năm viết dưới dạng chuỗi. Giá trị là tỷ lệ trong [0,1], hoặc `{nho_nhat, lon_nhat}` như r16 ghi. Phải có độ dài đã chọn nếu độ dài khác null |

Nếu dat=false, báo cáo vẫn in p, các tỷ lệ và cảnh báo. Khi null, dùng 5 năm để minh họa. Tệp cũ thiếu cả hai trường mới chỉ cho phép đọc mô tả. Thiếu tệp thì dùng 5 năm và ghi “chưa có bước chọn khối”. Thiếu một trong hai trường hoặc sai kiểu thì dừng. Khi r16 cập nhật tệp, chọn thư mục đầu ra mới.

## Nhánh NOAA

Đặt `doc/us-state-codes_ncei-to-fips.csv` hoặc cùng tên ở gốc NOAA. Dùng các cột NCEI_code và FIPS_code. Mỗi năm có hai loại tệp `YYYY/tmax-YYYYMM-cty-scaled.csv` và `YYYY/prcp-YYYYMM-cty-scaled.csv` từ tháng 04 đến 09. CSV không tiêu đề, gồm 6 trường nhận dạng và 31 cột ngày. Các tháng phải cùng danh sách và thứ tự hạt. Không nối PRISM vào NOAA khi thiếu 2024.

Lệnh phụ `bash chay.sh dem-1951` dành cho người quản lý nguồn để xem khóa NASS và số tệp NOAA. Khóa có thể bao gồm ô ẩn hoặc bằng 0. Khi chạy đủ, số hạt được đếm lại trên năng suất hợp lệ. Chưa dùng lệnh phụ với dữ liệu nhóm trong lần bàn giao.

## Phạm vi xác minh

Xem `TU_KIEM.md` để biết các lần chạy rút gọn. Không dùng thời gian tự kiểm để dự báo thời gian chạy thật. Gói chỉ cần các thư viện trong requirements.txt, không tự tải thêm dữ liệu. Không đưa thư mục kết quả vào thư mục mã khi kiểm mã băm.
