# Ghi chú r16

## 1. Chép gì, từ đâu

Chép nguyên văn từng byte, không sửa:

| Tệp trong `code/` | Nguồn | Dùng ở |
|---|---|---|
| `fa_core.py` | `~/Downloads/r9_bao_dong_gia/code/` | khử hiệu ứng cố định, gộp nhiệt hạt về ngân hàng, đoạn năm liền, cắt đuôi |
| `3_song_sot.py` | `~/Downloads/r9_bao_dong_gia/code/` | hàm `job`: cổng so mô hình |
| `gia_bang30.py` | gói r18, `code/` | chỉ khi thử: bảng giả do r18 viết |

- Bản xu hướng bang theo `~/Downloads/r9b_kiem_bo_sung/code/1_phep_trao_cho_vay.py`: xu hướng thẳng từng bang, và xu hướng đó × FarmShare. Viết lại trong lớp `TK`.
- Bốn kiểu sai số chuẩn ở phép 9 viết lại theo lớp `SEs` của r9 (bỏ phần Conley); tự kiểm so hai bản.
- Công thức quán tính của nhiệt giống r18; bước chọn khối dừng nếu hai bên đo lệch nhau trên cùng 1981–2024.
- `khoa.py` viết theo ý của r12.
- Không dùng code nào của r10 và r11. Các tệp chép từ r9 còn lời gọi kiểm `PLAN.sha256`; r16 không gọi phần đó.
- Bản hai mẫu của r16 (đạt 40/40 tối 23/12) đã bỏ. Người dùng quyết định chạy lại trên một bảng 30 năm.

## 2. FarmShare và FS10 được dựng thế nào

- **Bảng 30 năm (dùng ở đây).** r18 tính trung bình tỷ trọng vay nông nghiệp ở ba báo cáo cuối năm liền nhau đầu tiên kể từ 1991. Ngân hàng vào mẫu ở năm t khi cả ba báo cáo đều trước năm t − 1. `FS10 = 10 × FarmShare`, nên một đơn vị là 10 điểm %.
- **Các bảng cũ của nhóm** (đọc trong `rq3_v2/_v2_build.py`, `rq3_v5_posthoc/jobs.py`, `rq3_e41/04_build_panel_ext.py`): ba quan sát đầu khi là ngân hàng cộng đồng, tính từ 2005 hoặc từ 1994, và **chồng** lên những năm đầu của mẫu. Bảng mới không còn chỗ chồng.

## 3. Chỗ làm khác đặc tả, và vì sao

1. **Quán tính của nhiệt giả tách ba phần.** Đặc tả nói đo sau khi trừ trung bình hạt và trung bình vùng–năm. Phần chung của vùng cũng đi vào nhiệt × FarmShare, vì mô hình chính chỉ trừ năm × FarmShare chung cả nước. Vì vậy nhiệt giả dùng quán tính đo riêng cho phần cả nước, phần vùng và phần riêng của hạt.
2. **Bước chọn khối dùng cả bảng, không thu nhỏ.** Đo giờ trên bảng giả cỡ thật thấy kịp. Mỗi nền nhiệt cho mỗi ô đúng một bộ kết quả, nên các bộ độc lập và khoảng 95% tính theo số nền. Phần dựng mảnh ở bước này dùng số 32 bit cho nhanh; các phép thật dùng 64 bit.
3. **Phép 9 trừ tác động ước lượng được trước khi đếm báo nhầm.** Khi xếp sáu khối, trung bình một khối vẫn nằm đúng chỗ. Không trừ thì một phần tác động thật bị đếm là báo nhầm.
4. **Bỏ cách tráo cũ của r9** (năm nào cũng phải đổi chỗ) khỏi các bảng. VÒNG 3 giữ nó để ra lại p cũ; nay không còn cổng số cũ nào. Phép thử 5 năm (6 so với 24 thứ tự) vẫn ở tự kiểm.
5. **Tổn thất cộng dồn: cộng tỷ lệ từng năm,** không cộng số tiền rồi chia cho dư nợ năm t − 1 như r9. Vay giảm sau năm nóng thì số tiền tổn thất các năm sau tự nhỏ đi, dù khoản vay không tốt hơn. Cận trên “đã loại trừ” vì vậy thấp giả.
6. **Không so nhóm giữ và nhóm mất về chăn nuôi.** Bảng r18 không có biến này.
7. **Không chia nhóm theo vốn.** r16 không có phép nào chia theo vốn; `z_von` của r18 để cho gói khác dùng.

8. **Bỏ hẳn năm 2025** (người dùng chốt 10:06 ngày 24/12). Ngoài tổn thất, bản mô tả “đoạn 30 năm liền” cũng chỉ còn lấy trong 1981–2024, vì đặc tả nói nhiệt 2025 không dùng ở phép nào. Số đoạn giảm từ 31 còn 29.

9. **Hai việc r18 đòi thêm sáng 24/12** (mục 2.6, 2.7 của `DAC_TA.md` bên r18, sau bản soi độc lập): chạy lại mô hình C với `C0_gop`, `C0_thap`, `C0_cao`; và bản nợ xấu vay nông nghiệp chỉ gồm dòng `tp_sxnn_l1` > 0,05. Đã thêm vào `doi_chung.py` và `phep9.py`. `co_phu.parquet` không có các cột này thì ghi “chưa chạy”, không dừng.
10. **Bước 0 so mã băm từng tệp của r18 với `NGUON.json`.** Lệch là dừng. Nhờ vậy không đọc nhầm một thư mục r18 đang ghi dở hay đã bị sửa.

## 4. Chỗ tự hiểu đặc tả

1. **Lưới quyết định độ dài khối** gồm tám ô: bốn mức quán tính của sai số × hai cỡ cú sốc vùng × năm × FarmShare (0,05 và 0,30 độ lệch chuẩn của sai số riêng, cho mỗi 10 điểm % FarmShare). Đặc tả đòi quét một dải mà không nêu số. Hai số này đặt trước khi thấy bảng báo nhầm và không sửa sau đó. Quán tính của nhiệt ở lưới này là mức đo được; đầu trên của khoảng chỉ in thêm.
2. **Các mức ở phép 5** (0,06; 0,12; 0,24 điểm % và 0,33; 0,66; 1,32%) giữ số của CHỐT CHÍN ĐIỂM, nay tính cho +1°C. Hai cỡ giữa tương đương nhau: 0,25 × 0,75 × 0,66 ≈ 0,12.
3. **Cỡ sai số ở phép 5** quét một dải (`tham_so.py`), không đo từ phần dư của kết quả trong mẫu như bản trước. Tỷ lệ “ra p ≤ 0,05 chỉ vì phép chia” phụ thuộc mạnh vào cỡ này, nên phải đọc cả khoảng, không đọc một ô.
4. **Phép 5 đọc tỷ trọng đầu năm thật**, vì đặc tả đòi dựng lại tỷ trọng trên cơ cấu đầu kỳ thật. Vì vậy nó chạy sau cổng.
5. **“Đủ số ngô–đậu tương”** là ít nhất nửa tiền gửi ở hạt có số USDA (`C0_chac` ≥ 0,5). r18 giao cả `C0` lẫn `C0_chac` và không tự đặt mức.
6. **Tác động chung bị trừ ở phép 8** là cả bộ hệ số nhiệt (bảy cột ở mô hình C), không phải chỉ hệ số chính. Nhờ vậy cách thật luôn bằng đúng hiệu hai hệ số.
7. **Đoạn 30 năm liền** (trong 1981–2024) giữ trung bình 1981–1994 của hạt, theo câu “hằng số giữ nguyên”. r9b tính lại trung bình trong từng đoạn.
8. **Nền t − 4 đến t − 2:** đưa thêm vào hồi quy cả biến đó lẫn tích của nó với ngô–đậu tương, vì cả hai đổi theo năm. Bản độc lập bắt được chỗ thiếu này.
9. **Các hồi quy xuất cho r14** là phần hai gói định nghĩa giống nhau: thước 29°C, nóng cùng năm, hiệu ứng năm, vùng × năm, bang × năm. Mô hình chính của r16 không nằm trong bản đồ của r14.
10. **“Vay khác tăng theo năm”** (phép 3): mọi ngân hàng tăng vay khác đúng bằng trung vị của năm đó trong mẫu.
11. **Dải của phép 3** đi từ nhỏ nhất tới lớn nhất của 12 bản: ba mức giảm × hai cách cho vay khác × có hay không cắt đuôi.
12. **Khi không độ dài khối nào đạt** (chốt 02:42): đặc tả chỉ cấm chữ “có ý nghĩa” và “rõ”. Code làm chặt hơn: mọi câu đọc dựa vào p hay vào khoảng để khẳng định đều thành “KHÔNG KẾT LUẬN”. Lý do: câu “chênh lệch không chỉ do phép chia” cũng là một lời khẳng định dựa vào p, dù không có hai chữ kia. Báo cáo còn hai chữ đó thì code dừng.
13. **Tỷ lệ báo nhầm in cạnh p** là số nhỏ nhất và lớn nhất qua tám ô của lưới, với quán tính của nhiệt ở mức đo được. Mức chênh hai nửa và đường tổn thất có tỷ lệ riêng. Các mô hình khác (phép 4, 6, 7, đối chứng) dùng cùng phép kiểm nhưng không đo riêng; đặc tả chỉ đòi đo ở mô hình C.
14. **Các phép kèm theo ở bước chọn khối** (mẫu ngắn, hai nửa) chạy sau khi độ dài đã khoá, ở đúng độ dài đó. Khóa độ dài chỉ dựa vào mô hình C.
15. **Khối 1, 2, 3 năm làm p chính:** cách thật được thêm vào 1.999 lượt lấy đều. p và khoảng 90% vì vậy vẫn khớp nhau như khi đếm đủ.
16. **Đơn vị +1°C của r12 và r18 không giống nhau.** r12 lấy trung bình đều mọi hạt; r18 lấy trung bình theo dư nợ nông nghiệp nền. Hai số chỉ khác nhau một hệ số nhân. r16 tính hệ số đó từ `H_29` rồi so hai thước ở cùng đơn vị của r12.

## 5. Điều cần báo nhóm

- **Mẫu C nhỏ hơn dự tính trước đây.** r18 nay để trống tỷ trọng ngô–đậu tương ở nhiều hạt hơn. Phải đọc A cạnh C, và đọc hệ số “mẫu riêng” ở bản đối chứng.
- **Bước chọn khối có thể ra “không độ dài nào đạt”.** Trong một lần thử ngắn trên bảng giả có quán tính của nhiệt gần 0,5 và cú sốc lớn, khối 5 năm báo nhầm quanh mốc trên của khoảng cho phép. Nếu dữ liệu thật cũng vậy thì quy tắc ra “không độ dài nào đạt”. Nếu quán tính thật thấp thì quy tắc có thể chọn khối ngắn hơn. Từ 02:42 ngày 24/12 cả hai trường hợp đều không dừng: ra khác 5 thì dùng độ dài đó; không độ dài nào đạt thì vẫn chạy với 5 năm và báo cáo ghi p chưa đủ tin cậy.
- **r12 và r14 chưa đọc khoá `dat`.** `chon_khoi.json` ghi `do_dai_khoi` = 5 cả khi không độ dài nào đạt, vì đó là độ dài đang dùng. `cong_r16` trong `main.py` của P6 và `doc_khoi` trong `nang_suat.py` của r12 thấy số 5 là in p, không biết phép kiểm trượt. Hai gói đó phải thêm: `dat` là false thì in kèm câu “p này chưa đủ tin cậy”.
- **Bước 6 của r9 không chạy đúng ý định ghi trong code.** `max_samples=0.3` viết với ý “mỗi cây rút 30% số dòng”. Từ scikit-learn 1.9, khi có trọng số, nó là 0,3 × **tổng trọng số** (đã đọc mã nguồn bản 1.9.0 trên máy này). Trọng số ở đó là bình phương nhiệt đã khử, nên mỗi cây học trên ít dòng hơn hẳn. Câu “không tìm được nhóm dễ tổn thương” của r9 vì vậy có thể yếu hơn vẻ ngoài. Bài mới không còn dùng rừng ngẫu nhiên; ghi lại để không ai trích câu đó.
- **Phép 6 bỏ mọi ngân hàng không có vay nông nghiệp.** Phải đọc cùng dòng “tỷ trọng, cùng dòng với log tỷ số”.
- **Phép 7 bỏ phần lớn biến thiên giữa các vùng.** “Chưa đủ dữ liệu để nói” ở đó không có nghĩa là kết quả chính sai.
- **Tỷ lệ báo nhầm ở phép 9 là của đúng bảng này,** với một bộ kết quả duy nhất.
- **Tổn thất cộng dồn** chỉ tính được cho ngân hàng còn nộp báo cáo đủ sáu năm. Điều này phụ thuộc vào chuyện xảy ra sau mùa hè, không tránh được, và phải nói ra.

## 6. Cách tổ chức code

- `chung.py`: đọc bảng, mô hình `TK`, xếp khối, khoảng, hai nửa mẫu, cách đọc. Đọc `khung=True` thì không cột kết quả nào được nạp.
- `so_gia.py`: đo nhiệt 1981–2024, sinh nhiệt giả và sai số giả. `chon_khoi.py` và `phep5.py` dùng chung.
- `ro_ri.py`: bảng kiểm bảy dòng và dòng 6b, tự gài lỗi để thử chính nó.
- `khong_dung/`: rừng ngẫu nhiên và phần mở mùa hè 2025, bỏ theo khung bài chốt lúc 02:32 ngày 24/12. Không bước nào gọi tới.
- **Máy tính nhanh.** Nhiệt của một dòng năm t chỉ phụ thuộc vào năm cho thời tiết s. Vì vậy X'MX và X'My của mọi cách xếp đều là tổng của 30 × 30 mảnh (t, s) tính một lần; khối dài thì gộp mảnh trước. Mỗi mô hình so lại với cách dựng nhiệt rồi hồi quy thẳng, lệch thì dừng.
- Mỗi bước ghi tệp kết quả trước, rồi mới ghi `xong_<bước>.json` kèm mã băm. Chạy lại thì bước nào còn nguyên mới được bỏ qua.
- Mọi bước kiểm lại code, tham số và tệp đầu vào có còn như lúc bắt đầu không.
- `du_lieu_gia.py`, `gia_bang30.py`, `doc_lap.py`, `gop_giao.py`, `tu_kiem.py` chỉ để thử; `chay.sh` không gọi.


## Lượt soi độc lập 24/12/2026

Hai người soi báo 18 điểm. Mô hình chính và các phép 1–9 khớp bản viết lại từ đặc tả: 445 số, lệch dưới 1e-12, trên hai bộ dữ liệu giả.

- **Đã sửa:** tám điểm ở mục cuối `DAC_TA.md`; chạy tiếp với bảng khác thì dừng; dòng 6b đòi mọi cột kết quả có số đúng tới 2024; dòng 1 xét cả tệp nền chưa lọc; báo cáo in hệ số của bản thêm xu hướng bang ở A và C; cảnh báo khi báo nhầm lúc nóng có tác động chung; đường dẫn tương đối; tệp chỉ có trên mây; cổng tính lại SHR, FS_t4_t2 và xét ngô–đậu tương trong 0–1.
- **Chưa sửa, không ảnh hưởng lần chạy thật:** bộ dữ liệu giả chung có mạng chi nhánh cố định, nên không thử được bước trừ trung bình 1981–1994. Người viết bản độc lập phải thử thêm bằng `du_lieu_gia.py`.
- **Cột A không nằm cạnh C ở hai chỗ của phụ lục** (tổn thất, bảng phép 5): đọc `p9_gioi_han_ton_that.csv` và `p5_bao_nham.csv`.
- **Dựa vào phép kiểm của r18:** FS_9294, NCO, NPL_tong không được r16 tính lại.
