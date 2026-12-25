# Dữ liệu cần tải (sau buổi họp 23/12)

Để hết vào `~/Downloads/r15_dung_lai_sat/tho/`, ngoài OneDrive. "Chưa thấy ghi" nghĩa là trang không nêu dung lượng. Máy của mình không mở được trang FDIC, nên các dòng FDIC dựa vào danh mục data.gov và trang giới thiệu.

## Đợt 1: đủ để dựng Vollmar–Wening

| # | Tệp | Năm | Trang tải | Dung lượng |
|---|---|---|---|---|
| 1 | Báo cáo tài chính từng ngân hàng, **gồm cả ngân hàng tiết kiệm**, quý 4 | 2000–2021 | [FDIC, tải cả khối](https://www.fdic.gov/foia/ris-data-bulk-download) (CSV hoặc SAS), hoặc [API của FDIC](https://api.fdic.gov/banks/docs/) | chưa thấy ghi |
| 2 | Từ điển mã trường FDIC | – | [risview_properties.yaml](https://api.fdic.gov/banks/risview_properties.yaml) | nhỏ |
| 3 | Danh sách ngân hàng cộng đồng, cờ `CB`, có hạt trụ sở | 2001–2021 (trang có từ quý 1/1984) | [FDIC Community Banking Reference Data](https://www.fdic.gov/community-banking-research-program/community-banking-reference-data-combined-historical-and-current), các tệp "Download Data File" | chưa thấy ghi |
| 4 | GDP thực theo hạt, `CAGDP9.zip`, bản 11/2024 | 2001–2021 | [BEA, bản lưu](https://apps.bea.gov/regional/histdata/releases/1124gdplocal/CAGDP9.zip) | chưa thấy ghi |
| 5 | Thất nghiệp theo hạt, trung bình năm | 2002–2021 | [BLS LAUS](https://www.bls.gov/lau/tables.htm), mục County Data | chưa thấy ghi |
| 6 | CPI lõi và CPI chung, theo năm | 2001–2021 | bls.gov, mục CPI | rất nhỏ |

**Không phải tải:** số ngày trên 30°C theo hạt 1981–2025, đã có trên Mac (`heat_county_year.parquet`, cột `days_gt30_year`).

## Đợt 2: thêm để dựng Jaromczyk và cộng sự

| # | Tệp | Năm | Trang tải | Dung lượng |
|---|---|---|---|---|
| 7 | Như dòng 1, nhưng **cả bốn quý** | 1990–2019 | như dòng 1 | chưa thấy ghi |
| 8 | Chi nhánh ngân hàng, Summary of Deposits | 1994–2019 | [FDIC SOD, tải cả khối](https://www.fdic.gov/foia/summary-deposits-data-bulk-download). Xem trên Mac trước: nhóm có thể đã có tệp gốc | chưa thấy ghi |
| 9 | Chi nhánh ngân hàng, bản lịch sử | 1987–1993 (dùng 1988–1993) | [zip SAS của FDIC](https://www.fdic.gov/foia/sod/soddata/sas/historic-sod-1987-to-1993.zip) | chưa thấy ghi |
| 10 | GDP theo ngành và hạt, `CAGDP2.zip`, bản 11/2024. Đúng bản tác giả dùng | 2001–2019 | [BEA, bản lưu](https://apps.bea.gov/regional/histdata/releases/1124gdplocal/CAGDP2.zip) | chưa thấy ghi |
| 11 | Nhiệt ngày theo hạt NOAA nClimGrid: Tmin, Tmax, mưa, **đủ 12 tháng** | tối thiểu 1981–2019 cho `het` (1988–2019 nếu chỉ chạy `jio`), không thủng năm nào; nên lấy 1951–2023 | [kho mở của NOAA](https://noaa-nclimgrid-daily-pds.s3.amazonaws.com), thư mục `access/averages/NĂM/`, tệp `...-cty-scaled.csv` | tính từ 1,09 MB mỗi tệp Tmax đã xem: khoảng 1,3 GB (tối thiểu), 2,9 GB (nên lấy) |

## Chỉ tải nếu bản nhanh không khớp

| # | Tệp | Năm | Trang tải | Dung lượng |
|---|---|---|---|---|
| 12 | Nhiệt ngày theo ô lưới 4 km, dựng từ PRISM (Schlenker) | 1988–2019 | [Zenodo 10625288](https://zenodo.org/records/10625288), mỗi năm một tệp `yearNĂM.tgz` | 2,3 GB mỗi năm, khoảng 74 GB cho 32 năm. Tải và xử lý từng năm rồi xoá |
| 13 | Bản đồ đất trồng trọt, đồng cỏ 2016 | 2016 | USGS, Annual NLCD Collection 1 | chưa kiểm |

## Lưu ý
- **Dòng 1 quan trọng nhất.** Tệp nhóm đang có thiếu nợ xấu toàn ngân hàng trước 2005 và thiếu ngân hàng tiết kiệm trước 2012. Tệp FDIC này dự kiến bù cả hai, cần xác nhận khi mở.
- **Dòng 9:** mở xem có cột loại chi nhánh không. Nếu không, các năm đó dùng mọi chi nhánh và phải ghi rõ.
- **Dòng 4 và 10:** BEA đã ngừng loạt này, chỉ còn bản lưu. Nên tải sớm.
- Mã bang trong tên hạt của NOAA là mã riêng của NCEI, không phải mã FIPS. Bảng đổi: `doc/us-state-codes_ncei-to-fips.csv` trong cùng kho.
