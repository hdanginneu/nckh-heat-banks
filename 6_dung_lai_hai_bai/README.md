# r15: cách chạy

```
cd ~/Downloads/r15_dung_lai_sat
bash chay.sh het
```

Lệnh này dựng lại hai bài về nóng và nợ xấu ngân hàng, tráo năm thời tiết, rồi so hai cách làm trên cùng một thước. Đứt giữa chừng thì gõ lại đúng lệnh đó, phần đã xong được dùng lại. **Chỉ khi dòng cuối là `== XONG` thì mới là xong.** Dòng `== CHƯA XONG` luôn nói phải làm gì tiếp.

| Lệnh | Làm gì |
|---|---|
| `bash chay.sh vw` | bài Vollmar–Wening |
| `bash chay.sh jio` | bài Jaromczyk và cộng sự |
| `bash chay.sh het` | cả hai, rồi so hai cách làm. Gõ `bash chay.sh` cũng vậy |

Chạy `vw` trước rồi `het` sau cũng được, không phải tính lại phần `vw`.

## Khoá gói

Phải làm một lần trước khi chạy dữ liệu thật, sau khi trưởng nhóm đã đọc và đồng ý với bản code này. Chưa khoá thì `chay.sh` không chạy.

```
shasum -a 256 THIET_KE.md SUA_DOI.md GIAO_DIEN.md QUY_TAC_CHIA_DU_LIEU.md chay.sh code/*.py > PLAN.sha256
```

Sau đó không sửa tệp nào trong danh sách này. Sửa một tệp thì phải khoá lại. Sửa `loi.py`, `gia_bang.py`, `4_`, `5_`, `7_` hay `7a_` thì phần hiệu chuẩn cũng phải chạy lại từ đầu.

## Cần có

- Python 3 với numpy, pandas, scipy, statsmodels, patsy, pyarrow, openpyxl. `chay.sh` tự kiểm.
- Tệp gốc ở `~/Downloads/r15_dung_lai_sat/tho`, và nhiệt PRISM của nhóm. Bước đầu tiên kiểm đủ tệp; thiếu tệp nào thì nói tên và chỗ lấy.
- Cắm sạc, đừng gập màn hình. Lệnh tự giữ cho máy không ngủ, nhưng gập màn hình thì máy vẫn ngủ.

Để ở chỗ khác thì đặt biến `R15_THO` (tệp gốc), `R15_TAM` (bảng trung gian), `R15_RA` (kết quả) trước lệnh. Không sửa code. Số tiến trình: `R15_TIEN_TRINH`, mặc định 4.

## Thời gian

Đo trên số giả cỡ thật, một tiến trình, trong lúc máy còn chạy việc khác:

| Phần | Thời gian |
|---|---|
| Bước 1, 2, 3: đọc và dựng bảng | khoảng 4 phút rưỡi |
| Bước 4, 5: dựng lại hai bài | dưới nửa phút |
| Bước 6, bài Vollmar–Wening | hơn nửa phút |
| Bước 6, bài Jaromczyk | được một nửa sau 13 phút thì bị ngắt; ước cả bước khoảng 25–30 phút |
| Bước 7a, 7 và mô phỏng | **chưa đo ở cỡ thật**, có thể là phần lâu nhất |

## Thứ tự các bước

1. Kiểm mã băm, khoá đường dẫn đầu vào.
2. Bước 0: đủ tệp gốc chưa.
3. Tự kiểm code trên dữ liệu giả, ngay trên máy này. Hỏng một phép là dừng.
4. Bước 7a: chọn cách kiểm trên dữ liệu giả, **trước** khi mở số liệu ngân hàng.
5. Bước 1, 2, 3: bảng ngân hàng, nhiệt, trọng số chi nhánh.
6. Bước 4, 5: chọn cách hiểu chỉ bằng số dòng và thống kê mô tả, ghi xuống tệp, rồi mới tính hệ số của nóng.
7. Bước 6: tráo năm. Bước 7: so hai cách làm.
8. Mô phỏng: phép tráo năm báo nhầm bao nhiêu trên dữ liệu giả.
9. Bước 8: báo cáo.

## Kết quả ở đâu

`~/Downloads/r15_ket_qua/`. Mọi số do code chép từ đúng lần chạy này; báo cáo từ chối kết quả của bản code khác hoặc bảng khác.

| Tệp | Nội dung |
|---|---|
| `BAO_CAO.md` | **đọc trước**, khoảng hai trang |
| `BAO_CAO_PHU_LUC.md` | mọi bảng chi tiết, mã băm của code |
| `muc_tai_lap.csv`, `he_so.csv` | số gốc cạnh số dựng lại; mọi hệ số |
| `CACH_HIEU.csv`, `CHON_VW.json`, `CHON_JIO.json` | mọi cách hiểu đã thử; cách đã chốt và giờ chốt |
| `trao_nam.csv` | tráo năm và đoạn năm liền |
| `duong_di.csv`, `duong_di_phu_luc.csv`, `ct_loai.csv` | so hai cách làm; mọi cách kiểm cạnh nhau; dòng bị loại vì Connecticut |
| `hieu_chuan/`, `mo_phong_buoc6.csv` | mô phỏng trên dữ liệu giả: tỷ lệ báo nhầm, độ phủ, độ nhạy |
| `kiem_ro_ri.csv`, `khac_quy_tac.csv` | bảng kiểm rò rỉ; chỗ làm theo bài gốc nên khác quy tắc của nhóm |
| `MA_BAM_TEP_VAO.csv`, `DAU_VAO.json` | mã băm từng tệp đầu vào; đường dẫn đã dùng |
| `RUN_LOG.txt`, `chay_log.txt`, `TRANG_THAI.txt` | nhật ký từng bước; mọi thứ đã in ra màn hình; đang chạy, xong hay chưa |

Tên cột của từng tệp: `GIAO_DIEN.md`. Cách làm để viết phần Methods: `PHUONG_PHAP.md`.

## Khi dừng

- **“chưa có PLAN.sha256”, “tệp khác bản đã băm”:** xem mục Khoá gói.
- **“một lần chạy r15 khác đang dùng …”:** chờ lần kia xong. Không phải xoá tệp khoá.
- **“THIẾU HOẶC SAI”:** tải đúng tệp ghi ở dòng “Lấy ở đâu”.
- **“đang chứa lần chạy trên đầu vào khác”:** đặt lại đường dẫn như cũ, hoặc đặt `R15_RA` sang thư mục mới.
- **“code không qua phép tự kiểm”:** gửi tệp nhật ký ghi trong câu đó cho người viết code. Đừng chạy tiếp.
- **“tác động giả giải ra vẫn lệch quá 0,1 bp”, “bảng kiểm rò rỉ hỏng”:** dừng lại hỏi, đừng sửa code để vượt.

Nhãn A, B, C, D không làm bước nào dừng. Nhãn D chỉ có nghĩa là chưa dựng lại được, không nói gì về bài gốc.

## Trước khi trích số vào bài

Số in trong hai bài đang ghi “máy chép, chưa kiểm”. Phải có người mở lại Bảng 3, 4 của Vollmar–Wening và Bảng 1, 2, 5, 8 của Jaromczyk để so với `muc_tai_lap.csv` và `bang_mau_*.csv`.

## Thử trên dữ liệu giả

```
D="$(mktemp -d)"
python3 -B code/thu_ghep.py "$D/ghep"
```

Chạy từ tệp thô giả tới báo cáo, ngắt giữa chừng, chạy hai lần cùng lúc, thiếu tệp. Hai bộ thử còn lại: `code/thu_du_lieu.py`, `code/thu_uoc_luong.py`. Kết quả các lần thử lúc viết code: `TU_KIEM.md`.
