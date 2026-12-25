# GHI CHÚ P9

Không có số giả nào trong tệp này; số giả chỉ nằm ở `TU_KIEM.md`, `tu_kiem/`, `ra_dat/`, `ra_khong_dat/`, đều mang nhãn DỮ LIỆU GIẢ.

## Đã làm

- Code sinh 6 bảng, 5 hình bằng một lệnh `bash chay.sh`; chạy đủ ở cả hai trường hợp giả (`ra_dat/`, `ra_khong_dat/`).
- Bộ kiểm riêng đọc ngược từng `.docx`, so từng ô với tệp gốc; thử đổi số, xoá tệp, thay số ngẫu nhiên. Kết quả ở `TU_KIEM.md`.
- Chạy được trên Windows và Linux.

## Chưa làm

- **Thịnh chưa tự mở từng hình ra nhìn** (mục 7 của phiếu). Mới có AI nhìn.
- Chưa thử trên macOS.
- Chưa có người đọc lại code và ghi chú này.
- Chưa chạy trên số thật (theo C4).

## Chỗ không chắc

Mỗi hàng là một cột mà tệp không nói rõ nghĩa. Cần trưởng nhóm xác nhận.

| # | Cột | Hai cách hiểu | Đã chọn | Ảnh hưởng |
|---|---|---|---|---|
| 1 | r12 `beta_1C` | (a) thay đổi của log năng suất; (b) đã là % | (a), in ba chữ số, ghi "log năng suất" | T2: nếu (b) thì sai đơn vị ở chú thích |
| 2 | r12 `mua` | (a) 1 = có kiểm soát mưa; (b) nghĩa khác | (a), chỉ in dòng `mua` = 1 | T2: nếu (b) thì lấy sai dòng |
| 3 | r12 `se`, `p_cu` | không rõ đơn vị của `se`, không rõ `p_cu` tính cách nào | không in; p trong bảng là `p_khoi` | T2 |
| 4 | r14 `he_so_1C` | nợ xấu tính bằng (a) điểm cơ bản; (b) điểm % | (a); tỷ trọng là điểm % | H4: chú thích đơn vị |
| 5 | r14, các mã lựa chọn `MH`, `B3`, `tb` | không thấy tệp nào giải nghĩa `MH`, `B3`; `tb` hiểu là trung bình hai năm | in nguyên mã | H4: chú thích, nên thay bằng tên đầy đủ |
| 6 | r14, `TB` và `SS` trong mã | (a) trung bình và chênh lệch giữa ngân hàng (theo R5); (b) nghĩa khác | (a) | H4: tên của sáu ô |
| 7 | r16 `bao_nham_khoi` và `bao_nham_trao_nam` | (a) nhiệt xếp lại theo khối; (b) theo từng năm | (a), vì BAO_CAO.md dùng cột này | H1 |
| 8 | FarmShare | (a) tỷ trọng vay nông nghiệp ở ba năm nền 1991–1993; (b) mẫu số khác | (a), tổng dư nợ | chú thích T3, T4, T6 |
| 9 | r16 `da_loai_tru_tren_*` | (a) đầu trên của khoảng 90%, đổi sang FarmShare 25% so với 0%; (b) mức đã bị loại trừ | (a), tên cột trung tính "Đầu trên" | T6 |

**Các nguồn phải khớp nhau.** Trong gói giả, đơn vị +1°C (độ–ngày) của r18, r16, r12, r14 khác nhau, và mẫu cuối của T1 khác mẫu A của T3. Có thể chỉ vì mỗi thư mục giả sinh từ một lần chạy khác. Ở bản thật, xem mục "Cần để ý" trong `nhat_ky_chay.txt`; còn báo lệch thì chưa nên dùng bảng. T3 chỉ in số độ–ngày của +1°C khi r16 dùng đúng tệp `don_vi.json` của r18.

## Chỗ đặc tả mơ hồ và cách tôi hiểu

| Chỗ | Cách tôi làm | Cách khác |
|---|---|---|
| T3, hàng "vùng × năm × FarmShare" không nói kết quả nào | in hai hàng: tỷ trọng và log tỷ số | chỉ in tỷ trọng |
| T2 khi `dat` = false: báo nhầm đo trên khung ngân hàng, không phải khung năng suất | vẫn in câu "p này chưa đủ tin cậy…" | bỏ câu này ở T2 |
| T6, mẫu 25 mùa hè có phép kiểm riêng, có thể đạt khi `dat` = false | vẫn in câu cảnh báo, kèm báo nhầm riêng của mẫu đó | chỉ cảnh báo hàng 1995–2024 |
| T4 "các bản đối chứng" | chỉ tỷ trọng; không in log, nhiệt thô, cột B, bản "bỏ 1%" của p6 | in hết |
| T4, hai nửa mẫu | không in khoảng và p của từng nửa; phép so hai nửa không đạt thì chỉ in mức chênh (theo R1) | – |
| T5, độ dài khối 1 năm | `p_nam` là khối 1 năm, `p_khoi` là độ dài đang dùng | – |
| T6 | thêm hàng tổn thất cùng năm, 1995–2024 | chỉ 1 tới 6 năm |
| H1 không nói thiết kế nào | vẽ cả hai; bỏ kết quả thứ tư trong tệp (`NPL_nn5`) | chỉ thiết kế chính |
| H2, điểm từng ô thử | chỉ ô thử có `bang` "thu nhỏ", `phep` "chính", quán tính nhiệt đo được | vẽ mọi ô |
| H5 "trên một trục" | A và C hai cột cạnh nhau; log tỷ số có trục riêng vì khác đơn vị | dồn chung một trục |
| Nhãn DỮ LIỆU GIẢ | gắn theo từng nguồn mà bảng, hình dùng | một nguồn giả thì gắn tất cả |
| Thiếu `chon_khoi.json` | T3, T5, H2 ghi "chưa có kết quả"; bảng khác vẫn in, kèm câu cảnh báo | – |

Thước tự học: tệp có hệ số gốc riêng, theo đơn vị của r12, nên đặt cạnh hàng 29°C cùng đơn vị, không so với ước lượng gốc. Ở trường hợp đạt, r16 giả ghi thước này chưa chạy, nên bảng in "chưa có kết quả".

Cột thêm ở cuối các CSV đầu ra (C5): `nhan_du_lieu` và, khi cần, `canh_bao`. CSV giữ số chưa làm tròn. Gói thêm thư mục `tu_kiem/`; không kèm `ket_qua_gia/`.

## Đề nghị

1. Trưởng nhóm trả lời chín hàng ở "Chỗ không chắc", trước hết là 1, 2, 4, 5.
2. r12 xuất thêm khoảng 90% cho năng suất để T2 có khoảng như các bảng khác; hiện tệp không có nên T2 chỉ in hệ số và p.
3. Kèm một tệp giải nghĩa mã của r14 để H4 in tên đầy đủ.
4. Chạy r12, r14, r16 trên cùng một `don_vi.json` của r18.
5. Thử `bash chay.sh` một lần trên máy Mac với kết quả giả trước khi chạy bản thật.

## Trưởng nhóm trả lời và sửa khi ghép (24/12/2026)

1 (a) log năng suất. 2 (a) có kiểm soát mưa. 4 (a) điểm cơ bản. 5: MH là chỉ ngân hàng ở một hạt; B3 là xu hướng chung bậc ba theo thời gian. 6 (a), chênh lệch là 25% so với 0%. 7 (a). 8 (a). 9 (a). T3 in cả hai hàng: đúng. T2 và T6 có in câu cảnh báo: đúng. H5 tách trục log tỷ số: đúng.
Sửa `code/hinh.py`: H4 in tên đầy đủ, bỏ hai hàng NPL, NPLNN vì trùng tên ô. Không đổi số nào.
Đơn vị +1°C của r12 (77,5 độ–ngày, bình quân các hạt có năng suất) khác r18 (74,9, bình quân ngân hàng nặng theo vay nông nghiệp) ngay cả ở bản thật; dòng LỆCH này là đúng thiết kế, chú thích T2 phải nói.
