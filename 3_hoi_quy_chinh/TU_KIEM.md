# Tự kiểm r16

Tệp này do `code/tu_kiem.py` ghi lúc 24/12/2026 14:04:40, chạy 17 phút. Mã băm chung của code: `7624bc8605783f90`. Kết quả: **67/67 phép thử đạt**.

**DỮ LIỆU GIẢ. Mọi con số trong tệp này đến từ dữ liệu giả, chỉ để biết code chạy đúng. Không số nào là kết quả nghiên cứu.**

## 1. Đã kiểm gì

Cột “Điểm” ghi mục của `DAC_TA_LICH_SU.md` (V: vòng 3, C: chốt chín điểm, M: mẫu 30 năm, K: độ dài khối), của `QUY_TAC_CHIA_DU_LIEU.md` bản 2 (R), hoặc hai mục cuối của `DAC_TA.md` (“Chốt 02:42”, “Bỏ 2025”).

| Điểm | Phép thử | Đạt | Số liệu giả cho thấy |
|---|---|---|---|
| V1 | 5 năm, đủ 120 hoán vị | đạt | cách mới 6 thứ tự có p ≤ 0,05 (đúng ra 6); cách cũ 24 (đúng ra 24) |
| V1 | tráo từng năm lấy đều từ mọi hoán vị, có cả hoán vị giữ nguyên | đạt | 4 năm, 60.000 lượt: đủ 24/24 hoán vị, khi bình phương 19 (ngưỡng 0,1% là 49,7) |
| M2 | xếp khối | đạt | 720 cách cho 30 năm khối 5; 120 cách cho 25 năm khối 5 và 30 năm khối 6; hàng đầu là cách thật; trong mỗi khối năm vẫn liền nhau và đúng thứ tự |
| V1, M2 | bằng nhau thì tính là vượt; p nhỏ nhất | đạt | tráo năm: (1 + 1)/(1 + 3); khối: 2/4; cách thật đứng một mình thì p = 1/720 |
| M2 | khoảng 90% khớp với phép kiểm | đạt | 30 bộ: p của mọi β ngay trong khoảng trên 0,10, ngay ngoài khoảng từ 0,10 trở xuống |
| R2 | độ phủ của khoảng 90% dựng bằng cách đảo chính phép tráo | đạt | 88.7% khi không có tác động, 89.2% khi tác động lớn; cách cũ (hệ số ± bội số độ lệch chuẩn, nay đã bỏ) 87.7% và 98.9%, tức là quá rộng khi có tác động |
| K4 | quy tắc: ngắn nhất đạt ở mọi ô; ba nhánh | đạt | ra 5; ra độ dài khác thì dùng độ dài đó và nói là khác 5; không độ dài nào đạt (báo nhầm quá thấp cũng là không đạt) thì giữ 5 và ghi p chưa đủ tin cậy |
| K2 | khoảng 95% còn cắt mốc 2,5% hay 7,5% thì chạy thêm | đạt | thử bốn khoảng |
| K1 | bước chọn khối chạy đúng hàm hồi quy chính | đạt | p của khối 5 và 6 năm so với dựng nhiệt rồi hồi quy thẳng từng cách xếp, hai ô của lưới: lệch 0e+00 |
| K1, K3 | nhiệt giả: đo lại ra đúng số đã đặt | đạt | đặt quán tính 0,40 và 300 km; đo lại trung bình 0.40 và 300 km (25 bản đồ) |
| K1 | sai số giả: cỡ và cấu trúc | đạt | độ lệch chuẩn phần không nhân FarmShare 1.05 (đúng ra 1,05), cú sốc vùng × năm × FS10 0.30 (đặt 0,30), như nhau trong vùng–năm; tương quan năm liền của một ngân hàng 0.56 |
| K3, rò rỉ 5 | xoá hẳn các cột kết quả khỏi bảng thì bước chọn khối ra cùng số | đạt | 2 khối tính lại trên bảng còn 27 cột, giống từng byte |
| Cách đọc | phép 2, 4, 7, 8: năm trường hợp | đạt | khoảng chứa 0 mà không chứa số gốc: mất; chứa cả hai: chưa đủ dữ liệu; không chứa 0, chứa số gốc: còn |
| Cách đọc | phép 3: bốn trường hợp | đạt | nằm trong dải; vượt dải; vượt dải, chưa chắc; ngoài dải, phía trên |
| Cách đọc | phép 6: bốn trường hợp | đạt | không chỉ do phép chia; chưa loại được phép chia; log tỷ số ngược dấu; chưa kết luận |
| Máy tính nhanh | so với bản dựng nhiệt rồi hồi quy từng lần | đạt | 9 dạng mô hình (vùng × năm × FarmShare, bang × năm, một số hạng nhiệt, thiết kế phổ biến, nhiệt thô, nửa mẫu lấy thời tiết từ cả 30 năm, 25 năm, bỏ một năm và trừ trung bình trong mẫu, thêm biến t − 1), gộp theo khối hay không, lệch lớn nhất 8e-14 |
| Chốt 02:42 | độ dài khối khác 5: p chính, khoảng 90%, mức chênh hai nửa | đạt | khối 1, 2, 3, 6 năm: p chính bằng đúng p của độ dài đó ở bản in cạnh, khoảng chứa 0 đúng khi p > 0,10; mức chênh hai nửa so với tính thẳng lệch 2e-15; tổn thất cộng dồn chuyển sang 24 mùa hè 1996–2019 |
| Chốt 02:42 | không độ dài nào đạt: câu đọc và chữ trong báo cáo | đạt | câu nào dựa vào p hay khoảng để khẳng định thì thành “không kết luận”; “chưa đủ dữ liệu”, “chưa loại được”, “nằm trong dải” giữ nguyên; báo cáo có chữ “có ý nghĩa” hay “rõ” ngoài câu bắt buộc thì dừng |
| Bỏ 2025 | không số nào của năm 2025 vào được phép nào | đạt | tệp của r18 có 2025 ở nhiệt, mưa và số dư từng năm, nhưng r16 bỏ ngay khi nạp; 29 đoạn 30 năm liền đều nằm trong 1981–2024; gài số 2025 thì dòng 6b báo hỏng |
| C4 | phép 7: cú sốc vùng–năm chỉ đánh ngân hàng nông nghiệp, đi cùng nhiệt của vùng, không có tác động thật | đạt | mô hình chính lệch tới -0.255 (sai số 0.002); phép 7 +0.002 (sai số 0.003) |
| C4 | phép 7: không có cú sốc đó | đạt | cả hai quanh 0: +0.002 (sai số 0.002) và +0.002 (sai số 0.003); độ lệch chuẩn 0.013 → 0.020, phép 7 kém chính xác hơn |
| C4 | phép 7: có tác động thật −0,12 | đạt | phép 7 ra -0.118 (sai số 0.003) |
| V3 | phép 6: mọi ngân hàng cùng giảm 0,66% | đạt | tỷ trọng vẫn ra -0.026 (sai số 0.001) do phép chia; log tỷ số -0.011 (sai số 0.008), và 3e-17 khi không có nhiễu; đẳng thức ba hồi quy đúng tới 1e-10 ở cả 40 bộ |
| V3 | phép 6: ví dụ trong đặc tả | đạt | ngân hàng 25% giảm 0.1240 điểm %, ngân hàng 0% không đổi |
| Phép 3 | chỉ có mức giảm chung thì hệ số thật nằm trong dải; thêm phần chênh lệch lớn thì ra ngoài dải | đạt | chung: -0.027 trong [-0.028; -0.024]; có chênh lệch: -0.224, dải [-0.010; +0.003] |
| Phép 3 | mức giảm chung, và mức giảm đều cần có, đo lại đúng số đã gài | đạt | gài −0,66% cho +1°C; hồi quy tốc độ tăng ra -0.622%, mức giảm đều cần có -0.678% |
| R1, phép 2 | phần do nền chồng lên kết quả | đạt | hai nền giống hệt thì bằng 0e+00; gài sai số của cuối năm 1994, chỉ ở nơi nóng hơn trong năm 1995, vào cả nền lẫn ΔSHR 1995 thì ra -0.009 |
| R2, phép 8 | mức chênh hai nửa: trừ tác động chung rồi mới tráo | đạt | cách thật bằng đúng hiệu hai hệ số; thêm một tác động chung lớn vào cả hai nửa thì mức chênh của cả 720 cách không đổi; thêm vào riêng nửa sau thì đổi |
| Giao diện r12 | thước tự học: thiếu tệp, khớp, khác đơn vị, lệch | đạt | thiếu tệp: ghi 'chưa chạy', không dừng; H_hoc = H_29 thì hệ số trùng bản chính, kể cả khi r12 tính +1°C khác r18 một hệ số nhân 1,1; H_29 lệch nhiệt của r18 ở một năm thì không dùng và nói vì sao |
| C1 | phép 5: tính một lần rồi dùng lại cho mọi bộ kết quả giả | đạt | lệch hồi quy trực tiếp nhiều nhất 5e-16 ở bốn mô hình |
| chay.sh | phép 5 chia việc cho 1–13 tiến trình: khối nào cũng có đúng một tiến trình làm | đạt | 24 khối |
| M3, phép 9 | bốn kiểu sai số chuẩn so với lớp SEs khoá của r9 | đạt | lệch tương đối 3e-16; ngưỡng t trùng |
| M3, phép 9 | đếm báo nhầm | đạt | nhiễu độc lập từng ngân hàng: cụm ngân hàng báo nhầm 4.2%; thêm cú sốc vùng–năm có quán tính: 71%, cụm bang 39%, hai chiều 15%; thêm tác động thật vào cùng kết quả thì tỷ lệ báo nhầm không đổi (0e+00) |
| Rò rỉ 7 | gài rò rỉ vào tệp của r18 thì chay.sh dừng đúng dòng | đạt | nền chứa năm gốc: dòng 1; hằng số thời tiết tới 2024: dòng 2; có dòng năm 2025: dòng 6 |
| Cổng | bảng r18 sai luật thì dừng ở cổng | đạt | ΔSHR không khớp số dư; còn ngân hàng Connecticut |
| Giao diện r18 | tệp của r18 không khớp mã băm trong NGUON.json thì dừng | đạt | mã thoát 1 |
| chay.sh | thiếu tệp đầu vào thì dừng, nói thiếu gì và lấy ở đâu | đạt | mã thoát 1 |
| chay.sh | mở lần thứ hai khi lần đầu đang chạy | đạt | mã thoát 4 |
| chay.sh | bị ngắt giữa chừng | đạt | không in XONG, không có báo cáo |
| chay.sh | gõ lại thì chạy tiếp tới hết | đạt | bước đã xong được giữ, phần còn lại chạy hết trong 135 giây |
| chay.sh | chạy tiếp với R18_RA trỏ sang bảng khác | đạt | dừng, mã thoát 1 |
| chay.sh | đường dẫn tương đối tính từ chỗ gõ lệnh | đạt | không tạo thư mục trong code/ |
| R7 | thứ tự mở: chọn khối, bảng kiểm rò rỉ, rồi mới tới cổng và kết quả | đạt | đọc từ nhật ký của lần chạy |
| chay.sh | mất một phần ba số khối của phép 5 rồi chạy lại | đạt | chỉ tính lại phần mất, bảng ra giống từng byte |
| Chốt 02:42 | quy tắc ra 3 năm: chay.sh chạy trọn với khối 3 năm | đạt | chạy tới báo cáo; p chính là p khối 3 năm và trùng cột khối 3 năm của lần chạy ra 5; hệ số không đổi; tổn thất cộng dồn trên 1996–2019; báo cáo nói là khác 5 |
| Bản độc lập | so với doc_lap.py (tự đọc bảng, biến giả đầy đủ, QR, tự xếp khối, tự dò khoảng) | đạt | 90 con số: hệ số của phép 1, 2, 3, 4, 6, 7, 8, 9 và các bản đối chứng, gồm ba cách khác đo ngô–đậu tương; p của đủ năm độ dài khối và hai đầu khoảng 90%; p mức chênh hai nửa; p đoạn liền; bốn kiểu sai số và tỷ lệ báo nhầm; tổn thất cộng dồn; số dòng. Lệch lớn nhất 2e-12 |
| Cùng dòng | so bằng mã băm của khoá ngân hàng–năm, không so số dòng | đạt | nhiệt thô = A; B = C = phép 4 = phép 7; bốn kết quả của phép 6; các nền của phép 2 và của phép 8; sáu mốc tổn thất |
| R1.5 | mức cắt đuôi như nhau giữa các ô phải so | đạt | mỗi nhóm của phép 2 chỉ có một mức cắt; mức cắt tính một lần, không tính lại khi tráo |
| V3 | bảng đếm 0 và dương | đạt | bốn loại chuyển cộng lại đúng số dòng của A và C; thiếu số là loại riêng |
| V4 | mạng tiền gửi và biến nền cố định: nhiệt thô trùng nhiệt lệch | đạt | lệch tương đối 1e-14 |
| Cổng | mô hình của r16 so với job() khoá của r9, trên bảng 30 năm | đạt | 8 lần so, lệch lớn nhất 0e+00 |
| C2 | Connecticut do r18 loại một lần, mọi phép dùng chung | đạt | 285 dòng bị loại, tách trụ sở và chỉ có chi nhánh; bảng dòng cộng khớp từ mọi dòng xuống mẫu cuối |
| R2, phép 8 | hai nửa: không p riêng từng nửa; bỏ từng năm đủ 30 | đạt | chỉ mức chênh có p, từ 720 cách; bản nền đo lại và bản từ 2001 chỉ có hệ số |
| R2, phép 9 | đường tổn thất 1–6 năm, không dùng năm 2025 | đạt | cùng 25 mùa hè 1995–2019, năm khối, 120 cách; mùa hè 2019 cộng 2019–2024 |
| M1 | một mẫu 1995–2024 | đạt | mọi cột của phép 1 dùng năm 1995–2024, 720 cách xếp |
| Giao diện r14 | chon_khoi.json đủ khoá mà r14 đọc | đạt | do_dai_khoi, dat, ty_le_bao_nham, nam_cuoi_nhiet, dung_ket_qua_ngan_hang, du_lieu_gia (r14 chỉ nhận khi du_lieu_gia là false) |
| Giao diện r14 | giao.csv, mh_rieng.csv so với code của P6, không sửa | đạt | 288 hồi quy, lệch lớn nhất 1e-11, số dòng trùng hết |
| Báo cáo | nhãn dữ liệu giả, dấu vết, độ dài, không có ô trống lạ | đạt | báo cáo chính 1307 từ, phụ lục 1228 từ |
| Thứ tự | bảng chính: 1, 6, 7, 8, 4; A in cạnh C; p của đủ năm độ dài khối và câu tự viết | đạt | đọc từ BAO_CAO.md |
| K2 | câu tự viết khi kết luận đổi theo độ dài khối | đạt | nêu độ dài nào ra gì; giống nhau cũng viết ra |
| M1 | không còn mẫu, cổng, thước đo của bản cũ trong code của r16 | đạt | tìm các số và tên tệp cũ: không thấy |
| C1 | không in nhãn cũ | đạt | không có trong code của r16 và trong báo cáo |
| Phạm vi | không còn rừng ngẫu nhiên và mùa hè 2025 | đạt | gỡ khỏi chay.sh và báo cáo; code cũ ở code/khong_dung/ |
| Bản khoá | fa_core.py, 3_song_sot.py | đạt | giống từng byte bản của r9 trong ~/Downloads |
| Giao diện r18, r12 | chạy trọn trên bảng giả do chính r18 viết (gia_bang30.py), có thước tự học | đạt | đủ mọi bước tới báo cáo; thước tự học in cạnh bản 29°C, cùng dòng, cùng cách tráo |
| Chốt 02:42 | không độ dài nào đạt: chay.sh vẫn chạy trọn, báo cáo ghi p chưa đủ tin cậy | đạt | câu “chưa đủ tin cậy” ở tóm tắt và ngay dưới kết quả chính; đủ p và tỷ lệ báo nhầm của năm độ dài; không còn chữ “có ý nghĩa” hay “rõ” nào khác; chon_khoi.json ghi dat = false |
| chay.sh | tệp đầu vào đổi sau khi đã bắt đầu | đạt | mã thoát 1 |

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
