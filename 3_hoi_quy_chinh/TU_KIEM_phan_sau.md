## 2. Kiểm bằng cách nào

- **Hai bảng giả.** `du_lieu_gia.py` (phát triển từ bộ sinh của r9): ngân hàng vào mẫu muộn, mạng chi nhánh đổi giữa kỳ, nền 1992–1994 khác nền chính, ngân hàng không có vay nông nghiệp, từ 0 lên dương và dương về 0, thiếu số, đứt năm, hạt thiếu số ngô–đậu tương, Connecticut (trụ sở, và chỉ có chi nhánh), vùng nhiều chăn nuôi ít ngô–đậu tương, bang chỉ có vài ngân hàng, cú sốc vùng–năm có quán tính. Tác động chung và tác động chênh theo FarmShare bật tắt riêng. `gia_bang30.py` do gói r18 viết, để biết hai gói khớp tên tệp và tên cột. Ngoài tệp này, `chay.sh` còn chạy trọn một lần trên **tệp ra do chính `chay.sh` của r18 dựng** từ bộ tệp gốc giả chung (`dap_an/ket_qua` của r18), bước chọn khối không đặt sẵn, bằng một và bằng hai tiến trình; hai lần cho bảng báo nhầm giống từng byte.
- **Bản viết độc lập** (`doc_lap.py`) không dùng tệp code nào khác của gói. Nó tự đọc bảng, hồi quy bằng ma trận biến giả đầy đủ và phân tích QR, tự xếp khối, dò khoảng bằng cách thử từng giá trị β, cộng sai số cụm theo nhóm. Từng con số ở `TU_KIEM_doi_chieu.csv`. Bản này do cùng một người viết với gói, nên hiểu sai đặc tả thì hai bản có thể cùng sai. Lần này nó bắt được một lỗi thật ở phép 2: thiếu tích của nền t − 4 đến t − 2 với ngô–đậu tương.
- **So thẳng với code khoá của r9:** hàm `job()`, lớp sai số chuẩn. **So với code P6 của r14**, không sửa: bộ đọc bảng và 288 hồi quy trùng định nghĩa.
- **Kết quả biết trước:** gài tác động đã biết rồi xem phép có ra đúng số đó không.
- **Chạy cả gói bằng `chay.sh`** như người dùng: ba nhánh của quy tắc chọn khối (ra 5; ra 3; không độ dài nào đạt, trên bảng giả của r18), mỗi nhánh chạy tới báo cáo; rò rỉ gài vào tệp, bảng sai luật, thiếu tệp, mở hai lần, ngắt giữa chừng, chạy tiếp, mất một phần kết quả, tệp đầu vào đổi giữa chừng.
- **Trong các lần chạy đó, tỷ lệ báo nhầm của bước chọn khối được đặt sẵn** (`tu_kiem.py dat_san`), vì người dùng tự chạy mọi mô phỏng cỡ đủ, và để thử đủ ba nhánh. Phần tính thật của bước này kiểm riêng: so từng p với hồi quy thẳng, và xoá cột kết quả rồi chạy lại. Ngoài tệp này, `chay.sh` đã chạy trọn một lần **không đặt sẵn gì**, ở cỡ rất nhỏ (150 ngân hàng, 50 nền rồi tự tăng lên 75): bước chọn khối tính thật, khoá độ dài, đo các phép kèm theo, rồi chạy tới báo cáo. Ở cỡ đủ (2.000–8.000 nền) thì chưa chạy lần nào.

## 3. Mỗi điểm bắt buộc nằm ở đâu

| Điểm | Code | Phép thử ở mục 1 |
|---|---|---|
| V1 tráo từ mọi hoán vị | `chung.trao_nam`, `cach_xep`, `p_vuot`; in cạnh | các dòng V1 |
| V2, C3 thứ tự, bảng chính | `chay.sh`, `bao_cao.py` | dòng “Thứ tự” |
| V3 log tỷ số | `phep6.py` | các dòng V3; “Cách đọc” phép 6 |
| V4 mạng cố định | `b1_cong.co_dinh` | dòng V4 |
| V5 | C1 thay | dòng C1 |
| V6 dòng mất vì thiếu số cây trồng | `phep1.dong_mat`; phần theo hạt ở r18 | “Bản độc lập” đếm lại |
| V7 độ phủ | ở r18; ngưỡng đã bỏ theo C2 | – |
| C1 bỏ nhãn cũ, phép 5 rút gọn | `phep5.py` | các dòng C1 |
| C2 Connecticut | r18 loại; cổng `b1_cong` kiểm lại | dòng C2, dòng “Cổng” |
| C4 phép 7 | `phep7.py` | ba dòng C4 |
| C5 không làm 1988–1994 | – | dòng M1 “một mẫu” |
| M1 một mẫu, bỏ số cũ, đơn vị +1°C | `chung.py` | các dòng M1 |
| M2 xếp khối, khoảng | `chung.xep_khoi`, `khoang` | các dòng M2, R2 |
| K1–K3 chọn độ dài khối | `so_gia.py`, `chon_khoi.py` | các dòng K |
| Chốt 02:42: ra khác 5, hoặc không độ dài nào đạt (thay điểm dừng K4) | `chon_khoi.dinh`, `chung.khoi`, `xep_chinh`, `can_than`, `bao_cao.soat_chu` | các dòng “Chốt 02:42” |
| K5 viết thật về số 5 | `PLAN.md` mục 3, `PHUONG_PHAP.md` mục 3 | đọc bằng mắt |
| R1 nền, hằng số, biến kiểm soát, đối chứng | `chung.TK`, `phep2.py`, `doi_chung.py` | R1, “Bản độc lập” |
| R2 hai nửa, đường tổn thất 25 mùa hè | `chung.HaiNua`, `phep8.py`, `phep9.py` | các dòng R2 |
| R4 29°C là thước chính, thước r12 in cạnh | `doi_chung.py` | “Giao diện r12” |
| Bảng kiểm rò rỉ (dòng 3, 4 không áp dụng) | `ro_ri.py` | “Rò rỉ 7”, “K3, rò rỉ 5” |
| Bỏ hẳn năm 2025 | `chung.doc_muc_nam`, `Bang30`, `phep9.them_ton_that`, `ro_ri.k6b` | “Bỏ 2025”, “R2, phép 9” |
| Ba cách khác đo ngô–đậu tương; nợ xấu vay nông nghiệp bản trên 5% (r18 đòi) | `doi_chung.ngo_dau_khac`, `phep9.py` | “Bản độc lập” tính lại |
| Giao diện với r14 | `chon_khoi.py`, `xuat_r14.py` | “Giao diện r14” |

## 4. Chỉ kiểm được khi có dữ liệu thật

- Bảng thật của r18 có qua bảng kiểm rò rỉ và cổng luật của bảng không.
- **Quy tắc chọn khối ra độ dài nào trên khung thật và quán tính thật của nhiệt, hay không độ dài nào đạt.** Không đạt thì gói vẫn chạy, nhưng p không được gọi là có ý nghĩa thống kê.
- Số vùng–năm có đủ ngân hàng quanh cả 0% và 25% FarmShare ở phép 7.
- Thời gian chạy: mới đo từng phần nhỏ trên bảng giả cỡ gần thật, trên máy này.

Không tính con số nào từ dữ liệu thật khi viết gói này.

## 5. Chưa kiểm

- Gói chưa chạy lần nào trên dữ liệu thật.
- Dữ liệu giả đơn giản hơn dữ liệu thật, nên các tỷ lệ báo nhầm ở mục 1 không nói gì về dữ liệu thật.
- Quán tính giả định là tự hồi quy bậc một. Kiểu giống nhau khác giữa các năm (ví dụ chu kỳ dài) chưa được thử.
