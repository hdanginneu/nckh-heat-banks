# r18: dựng bảng 30 năm 1995–2024 cho RQ3 và RQ2

**Một lệnh:**

```
bash ~/Downloads/r18_bang_30_nam/chay.sh
```

Kết quả ra `~/Downloads/r18_ket_qua/`. Mở `BAO_CAO_r18.md` trước. Bị ngắt, hay gập máy, thì gõ lại đúng lệnh đó: bước nào xong rồi thì được dùng lại.

**Mất bao lâu.** Khoảng 1–2 phút. Đo ngày 24/12/2026 trên máy này bằng bộ tệp có đủ số dòng, mã và năm của tệp thật nhưng mọi số tiền và thời tiết đều bịa (`code/gia_lai.py`): 1 phút. Lần đầu cộng thêm thời gian băm khoảng 2 GB tệp vào. Cả gói chạy một luồng, không cần mạng.

**Chạy trước r16 và r14.** Hai gói đó đọc thư mục `r18_ket_qua`. Chưa có `NGUON.json` trong thư mục đó nghĩa là lần chạy chưa trọn.

## Tệp vào

Đã có đủ trên máy này. Thiếu tệp thì gói dừng và in tên từng loại tệp còn thiếu cùng cách lấy.

| Thứ | Ở đâu | Thiếu thì |
|---|---|---|
| FDIC cuối năm 1990–2021, chi nhánh 1994–2019, USDA | `~/Downloads/r15_dung_lai_sat/tho/` | `python3 ~/Downloads/r15_dung_lai_sat/tai_du_lieu.py` |
| FDIC cuối năm 2022–2025, chi nhánh 2020–2023 | như trên | `python3 ~/Downloads/r18_bang_30_nam/code/tai_bo_sung.py` |
| Bảng nhiệt, bảng mưa hạt × năm | thư mục của nhóm (repo hoặc `~/mnt`) | lấy lại từ OneDrive của nhóm |
| Nhiệt độ cao nhất từng ngày; bản đồ hạt 2024 | `~/Desktop/RQ3_RAW_BO_SUNG_20261222/`, mục 09 và 08 | như trên; bản đồ hạt có ở trang của Cục Điều tra Dân số |
| Hai bảng cũ `panel_v3`, `panel_e41` | thư mục của nhóm | không bắt buộc; báo cáo ghi "chưa so được" |

Để chỗ khác thì đặt biến môi trường: `R18_THO`, `R18_NHIET`, `R18_MUA`, `R18_TMAX_NGAY`, `R18_TIGER`, `R18_PANEL_V3`, `R18_PANEL_E41`; thư mục tạm `R18_TAM`, thư mục kết quả `R18_RA`. Ghi đường dẫn đầy đủ hay tương đối đều được; tương đối thì tính từ thư mục đang đứng khi gõ lệnh. Tệp chỉ có trên mây thì gói dừng, không tự tải.

## Tệp ra

| Tệp | Là gì |
|---|---|
| `BAO_CAO_r18.md` | báo cáo do code viết: mẫu, đứt gãy theo năm, so với bảng cũ, phần không ghép được, mã băm |
| `bang30.parquet` | một dòng mỗi ngân hàng–năm, cả dòng bị loại kèm một lý do |
| `W30.npz`, `hat.csv`, `G30.npz` | trọng số ngân hàng × hạt; danh sách hạt; độ–ngày, số ngày trên 30°C và mưa của hạt |
| `nen_tu_2001.parquet`, `nen_nua_sau.parquet` | biến nền đo lại cho mẫu từ 2001 và cho 2010–2024 |
| `don_vi.json` | số độ–ngày và số ngày trên 30°C của +1°C |
| `hang_so.json`, `hang_so_hat.csv` | mọi hằng số, và năm dùng để tính |
| `muc_nam.parquet` | số tuyệt đối mọi báo cáo 1990–2025; r16 lấy tổn thất cộng dồn ở đây |
| `de_danh_2025.parquet` | **đừng mở.** Vay nông nghiệp cuối 2025, để ngoài |
| `quan_tinh_nong.json` | các mùa hè gần nhau giống nhau tới đâu; r16 dùng để chọn độ dài khối khi tráo năm |
| `co_phu.parquet`, `ngo_dau_hat.csv`, `kiem/` | cờ, phần không ghép được, bộ cột nợ xấu, các cách tính ngô–đậu tương để so, các bảng của báo cáo |
| `NGUON.json` | mã lần chạy, mã băm mọi tệp vào, tệp code, tệp ra |

Nghĩa của từng cột: mục 3 của `DAC_TA.md`; công thức: `PHUONG_PHAP.md`.

## Khi gói dừng

Đọc dòng bắt đầu bằng "DỪNG:". Nếu thư mục kết quả đang giữ bản của lần chạy trước, lời dừng nói rõ: `NGUON.json` cũ đã đổi tên thành `NGUON_cu.json`, báo cáo cũ thành `BAO_CAO_r18_cu.md`, và r16, r14 sẽ không nhận thư mục đó. Đừng dùng số nào trong đó. Có chữ "HỎNG dòng …" nghĩa là bảng kiểm rò rỉ thấy một con số chứa thông tin của lúc sau: đừng dùng gì từ lần chạy đó, gửi nhật ký cho người viết code. Sửa đúng thứ nó nêu (thiếu tệp, tệp tải chưa đủ) rồi gõ lại lệnh. Đừng sửa code để vượt qua: các cổng đó chặn dữ liệu sai.

## Năm 2025

Bài không dùng thay đổi tỷ trọng cho vay năm 2025. Vay nông nghiệp cuối 2025 vì vậy bị xoá khỏi mọi bảng và nằm riêng ở `de_danh_2025.parquet`; không gói nào đọc tệp đó. Từ 24/12, 10:06, r16 cũng bỏ tổn thất năm 2025. Dòng 2025 trong `muc_nam.parquet` chỉ còn để không đổi tên tệp và cột.

## Đọc gì tiếp

- `QUY_TAC_CHIA_DU_LIEU.md`: quy tắc cao nhất về chia dữ liệu và rò rỉ.
- `PLAN.md`: từng lựa chọn, vì sao, làm khác thì sao.
- `PHUONG_PHAP.md`: để viết phần Data và Methods.
- `GHI_CHU.md`: chỗ đặc tả chưa đúng và cách đã làm.
- `TU_KIEM.md`: đã thử gì, trên **dữ liệu giả**.
- `DAC_TA.md`: đặc tả sạch, đủ để viết lại từ đầu. `DAC_TA_LICH_SU.md`: bản cũ nhiều lớp.
- `du_lieu_gia_chung/`, `dap_an/`: bộ dữ liệu giả chung và kết quả của code này trên bộ đó. **Người viết lại độc lập không được mở `dap_an/` trước khi xong bản của mình.**

Quy tắc chọn năm và chọn mẫu đặt sau khi nhóm đã thấy kết quả của hai mẫu cũ. Bài phải nói điều này.

## Cho người viết r16 và r14

Chưa có bảng thật thì sinh bảng giả cùng tên, cùng cột:

```
python3 -B code/gia_bang30.py THƯ_MỤC            # nhanh, bảng ra giả
python3 -B code/gia_tho.py THƯ_MỤC               # tệp gốc giả, rồi chạy cả gói
source THƯ_MỤC/moi_truong.sh && bash chay.sh
```

Cột `mua_z` nay là lệch so với trung bình 1981–1994, đơn vị 100 mm. Nhiệt: r16 và r14 tự trừ `G_tb` trong `hang_so_hat.csv` (trung bình 1981–1994). Mẫu từ 2001 và nửa sau: ghép `nen_tu_2001.parquet` hay `nen_nua_sau.parquet` theo `cert`, giữ dòng `vao_mau` = 1 và `year ≥ vao_tu`.

**Mới từ 24/12, sau bản soi:** `C0` chỉ tính trên hạt biết đủ mọi cây (sai nhiều nhất 0,05), nên `C0_chac` thấp hơn trước. Chạy thêm hồi quy với `C0_gop`, `C0_thap`, `C0_cao` trong `co_phu.parquet`. `NPL_nn` chỉ là kết quả phụ: in kèm `bo_cot_nn`, và bản chỉ gồm dòng `tp_sxnn_l1` > 0,05. Chép lại `code/gia_bang30.py`: `co_phu.parquet` giả nay có các cột này.

Tự kiểm cả gói, khoảng 6–12 phút: `python3 -B code/tu_kiem.py`.
