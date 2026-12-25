# Đặc tả r16 (bản sạch, 24/12/2026)

> **Thứ tự hiệu lực (24/12/2026):** các mục ghi ngày 24/12 ở cuối `DAC_TA.md` đứng trên `QUY_TAC_CHIA_DU_LIEU.md`, rồi mới tới phần còn lại.

Gộp mọi mục còn hiệu lực thành một bản, đủ để viết lại gói này từ đầu mà không xem code. Bản cũ nhiều lớp: `DAC_TA_LICH_SU.md`; mục nào ở đó khác bản này hoặc khác `QUY_TAC_CHIA_DU_LIEU.md` (bản 2) thì không còn dùng. Hai tệp lệch nhau thì theo `QUY_TAC_CHIA_DU_LIEU.md`.

**Người viết lại:** đọc tệp này, `QUY_TAC_CHIA_DU_LIEU.md` và `PLAN.md`. Thử trên `du_lieu_gia_chung/`. **Không mở `dap_an/`, `code/`, `PHUONG_PHAP.md` trước khi bản của mình ra số.**

**Phạm vi (người dùng chốt 24/12/2026, 02:32).** Bài có ba phần: vì sao các bài trước nói khác nhau (r15, r17, r14); cách tính nào tin được (đo báo nhầm, tráo khối); hồi quy 30 năm, log tỷ số, vùng × năm, thước nóng tự học đặt cạnh 29°C. **Đã bỏ khỏi r16:** rừng ngẫu nhiên và mở mùa hè 2025. Người dùng tự chạy mọi thứ; khi viết code chỉ thử ngắn trên dữ liệu giả.

Thiết kế đặt sau khi nhóm đã thấy kết quả của hai mẫu cũ. Không gọi là "định trước". Chỉ cách đọc là khoá trước.

## 1. Đầu vào (r18 dựng, thư mục `R18_RA`)

- `bang30.parquet`, một dòng một `cert` × `year` (1995–2024). Dùng các cột: `hq_state`, `hq_fips`, `division`, `cb_l1`, `vao_mau`, `ly_do_loai`; `A`, `A_l1`, `O`, `O_l1`, `TL`, `TL_l1`; `DSHR` (điểm %); `DLA`, `DLO`, `DLR` (100 × thay đổi log); `trang_thai_A`; `NPL_tong`, `NPL_nn`, `NCO` (bp); `FS` (0–1), `z_quy_mo`, `z_thanh_khoan`, `z_vi_do`, `nen_nam_dau`, `nen_nam_cuoi`, `FS_9294`, `FS_t4_t2`; `mua_z`, `mua_z2` (lệch so với 1981–1994, 100 mm; trung bình của bình phương từng hạt); `C0`, `C0_chac`; `log_ts_l1`, `thanh_khoan_l1`, `du_no_ts_l1` (chỉ cho đối chứng).
- `W30.npz` (dòng khớp `bang30`, cột khớp `hat.csv`): tỷ phần tiền gửi; chia lại cho tổng bằng 1. `G30.npz`: `G` (độ–ngày trên 29°C, hạt × 1981–2025; chỉ dùng tới 2024), `N30`, `mua_z`, `nam`. `don_vi.json`: `do_ngay_1C` = D.
- `nen_nua_sau.parquet`, `nen_tu_2001.parquet`: `cert`, `FS`, `z_*`, `nen_nam_cuoi`, `C0`, `C0_chac`. `muc_nam.parquet`: `TL`, `xoa_no_rong`, `cb`, `thuong_mai` từng năm tới 2025; chỉ dùng tới 2024, cho tỷ trọng năm t − 2.
- `co_phu.parquet` (có thì dùng): `ct_tru_so`, `ct_tien_gui`; `C0_gop`, `C0_gop_chac`, `C0_thap`, `C0_cao`, `C0_hai_dau_chac`; `bo_cot_nn`, `tp_sxnn_l1`. Mã băm từng tệp phải khớp `NGUON.json`.
- `hang_so.json`, `quan_tinh_nong.json`. Của r12, có thì dùng: `thuoc_tu_hoc.parquet` (`county_fips`, `year`, `H_hoc`, `H_29`).

## 2. Mẫu, biến, mô hình

- **A** (mẫu rộng): `vao_mau` = 1 và đủ kết quả, nhiệt, mưa, bốn biến nền. **C** (chính): các dòng của A có `C0_chac` ≥ 0,5.
- FS10 = 10 × FS. H = Σ hạt w × (G − trung bình 1981–1994 của hạt) / D, đơn vị +1°C.
- C̃ = (C0 − trung bình) / độ lệch chuẩn, tính trên mỗi ngân hàng một lần (dòng đầu) trong tập dòng của phép. C̄ = Σ C̃·FS10 / Σ FS10 trên các dòng.
- **Mô hình A:** y trên H × {FS10, z quy mô, z thanh khoản, z vĩ độ}, H; hiệu ứng ngân hàng, vùng × năm; mưa, mưa²; năm × {FS10, ba z}. Hệ số báo: H × FS10.
- **Mô hình C:** thêm H × C̃ × FS10, H × C̃ và năm × {C̃, C̃ × FS10}. Hệ số báo: hệ số H × FS10 + C̄ × hệ số H × C̃ × FS10.
- Không dùng biến nào của năm t − 1 ở mô hình chính.
- Cắt đuôi kết quả ở phân vị 1 và 99 của mẫu của phép, một lần, giữ qua mọi lần tráo. Log tỷ số, ΔlogA, ΔlogO không cắt trong phép 6.

## 3. p và khoảng

- **p chính:** xếp lại sáu khối 5 năm, đủ 720 cách; p = số cách có |hệ số| ≥ |hệ số thật| / 720; bằng nhau (sai lệch tương đối 1e-10) tính là vượt. Cả bản đồ nhiệt của một năm đi cùng nhau; chỉ nhiệt đổi chỗ, mưa giữ nguyên.
- **Khoảng 90%:** mọi β mà sau khi trừ β·H·FS10 khỏi kết quả, p tính lại vẫn > 0,10.
- **In cạnh, đủ năm độ dài:** khối 1, 2, 3 năm bằng 1.999 lượt lấy đều từ mọi cách xếp, p = (1 + số vượt)/2.000; khối 6 năm đủ 120 cách. Báo cáo tự viết câu nói kết luận ở mức 5% có đổi theo độ dài không, dưới kết quả chính và ở tóm tắt. Đoạn 30 năm liền trong 1981–2024: chỉ mô tả.
- Không dùng "hệ số ± bội số độ lệch chuẩn".

## 4. Chọn độ dài khối, trước khi đọc bất cứ cột kết quả nào

1. Đo từ nhiệt thật 1981–2024 (không đọc 2025): quán tính năm liền nhau của phần riêng hạt (sau khi trừ trung bình hạt và vùng–năm), phần vùng, phần cả nước, kèm khoảng 95% lấy mẫu lại theo khối năm; cỡ từng phần; mức giống nhau theo khoảng cách.
2. Bảng giả: khung thật (khoá dòng, trọng số, FarmShare, C̃, mưa), nhiệt giả ba phần theo số đo, sai số giả gồm phần riêng ngân hàng có quán tính, nhiễu, cú sốc vùng × năm và cú sốc vùng × năm × FS10 có quán tính. Không có tác động. Thông số sai số quét một dải: quán tính 0; 0,3; 0,5; 0,7; cỡ cú sốc nhân FS10 bằng 0,05 và 0,30 độ lệch chuẩn của sai số riêng.
3. Chạy đúng mô hình C. Ít nhất 2.000 nền nhiệt độc lập; khoảng 95% còn cắt 2,5% hay 7,5% thì tăng tới 8.000. Thu nhỏ bảng thì so với ít nhất 200 bộ cỡ thật; code hiện dùng cả bảng.
4. **Quy tắc:** độ dài ngắn nhất trong {1, 2, 3, 5, 6} có tỷ lệ p ≤ 0,05 trong 2,5–7,5% ở mọi ô, với quán tính nhiệt ở mức đo được. In thêm ở đầu trên của khoảng, và khi β1 ≠ 0.
5. Ra khác 5, hoặc không độ dài nào đạt: làm theo mục cuối tệp này (“KHI KHÔNG ĐỘ DÀI KHỐI NÀO ĐẠT”), không dừng. Phải thử cả ba nhánh.
6. Khoá độ dài xong, cùng số giả, ở độ dài vừa khoá: đo báo nhầm của phép kiểm 25 mùa hè 1995–2019 (độ dài khác 5: 24 mùa hè 1996–2019) và phép kiểm mức chênh hai nửa (hai nửa cùng bằng 0; cùng bằng nhau, khác 0). Ra ngoài 2,5–7,5% thì phép đó không in p.
7. Xuất `chon_khoi.json`: `do_dai_khoi` (độ dài đang dùng), `dat`, `quy_tac_chon` (null khi không độ dài nào đạt), `ty_le_bao_nham` (theo từng độ dài: nhỏ nhất, lớn nhất qua các ô), `nam_cuoi_nhiet`, `dung_ket_qua_ngan_hang` = false, `du_lieu_gia`.

## 5. Bảng kiểm rò rỉ, trước mọi kết quả, hỏng một dòng là dừng

Bảy dòng như cuối `QUY_TAC_CHIA_DU_LIEU.md`, thêm dòng 6b: mọi cột kết quả đọc từ r18 có năm lớn nhất là 2024. Dòng 3 và 4 ghi "không áp dụng": r16 không có bước học máy. Dòng 7 gài từng loại rò rỉ vào bản sao và phải thấy đúng dòng đó báo HỎNG.

## 6. Các phép, theo thứ tự quan trọng

1. **Từ nhiệt thô tới mô hình chính:** nhiệt thô (mô hình A); A; B (mô hình A trên dòng của C); C. Cặp cùng dòng so bằng khoá ngân hàng–năm. Kèm bản thêm xu hướng thẳng từng bang và xu hướng đó × FS10. Dòng mất từ A sang C theo lý do.
2. **(phép 6) Log tỷ số:** Δlog(A/O), ΔlogA, ΔlogO, ΔSHR trên cùng các dòng có cả bốn; hệ số thứ nhất = hiệu hai hệ số sau, tới 1e-10. Đếm 0→0, 0→dương, dương→0, dương→dương. Mức giảm đều tự nó tạo ra đúng hệ số tỷ trọng.
3. **(phép 7)** Vùng × năm × FS10 thay cho năm × FS10, cùng dòng, cùng mức cắt; cho ΔSHR và log tỷ số. In biến thiên còn lại và số vùng–năm có từ 5 ngân hàng quanh cả 0% và 25%.
4. **(phép 8) Hai nửa** 1995–2009 và 2010–2024: cùng nền chính, chỉ ngân hàng có ở cả hai nửa, cùng mức cắt và thang; hai hồi quy riêng; không p cho từng nửa. p của mức chênh: ước lượng một bộ hệ số nhiệt chung cho hai nửa, trừ phần do nhiệt khỏi kết quả, xếp lại sáu khối trên 30 năm, 720 cách. Nửa sau với nền 2006–2008 và bản từ 2001 với nền 1997–1999: chỉ hệ số, cùng dòng với nền chính. Bỏ từng năm: 30 hồi quy, giữ mức cắt và thang.
5. **(phép 9)** Tỷ lệ |t| vượt ngưỡng 5% của bốn sai số (cụm ngân hàng, hạt, bang; hai chiều ngân hàng và năm) trên 719 cách xếp, sau khi trừ tác động ước lượng được; hai thiết kế, ba kết quả; nợ xấu vay nông nghiệp thêm bản chỉ gồm dòng `tp_sxnn_l1` > 0,05, và số dòng theo năm × `bo_cot_nn`. Tổn thất ròng cộng dồn 1–6 năm (cộng tỷ lệ từng năm, `NCO` của bảng 30 năm), cùng một tập dòng 1995–2019, năm khối, 120 cách; tổn thất cùng năm trên 1995–2024.
6. **(phép 4)** Bang × năm thay vùng × năm, cùng dòng.
7. **(phép 3)** Mức giảm chung lấy từ hồi quy ΔlogA trên một số hạng H; dựng lại tỷ trọng s(1+g)/[s(1+g)+(1−s)(1+n)] trên s đầu năm thật; chạy lại mô hình; dải của 12 bản (ước lượng và hai đầu khoảng × n = 0 hoặc trung vị năm × có hay không cắt).
8. **(phép 5)** Báo nhầm khi β2 = 0, β1 ≠ 0: thang tỷ trọng {0; −0,06; −0,12; −0,24} điểm %, thang tỷ lệ {0; 0,33; 0,66; 1,32}%, cho +1°C; ít nhất 1.000 bộ mỗi ô; sai số quét một dải.
9. **(phép 2)** Nền t − 4 đến t − 2, đưa thêm chính biến đó và tích với C̃; nền 1992–1994; tương quan thứ hạng giữa nền và tỷ trọng năm t − 2.
10. **Đối chứng**, mỗi bản đổi một điều, cùng dòng: trừ trung bình 1995–2024; thêm ba biến năm t − 1; mưa chia cho độ lệch chuẩn 1981–1994; thước tự học của r12 (kiểm `H_29` tỷ lệ đúng với nhiệt của r18, so hai thước ở cùng đơn vị của r12; thiếu tệp thì ghi "chưa chạy"). Chỉ ở mô hình C: tỷ trọng ngô–đậu tương thay bằng `C0_gop`, `C0_thap`, `C0_cao`, trên cùng các dòng của mô hình chính (cùng mức cắt; C̃ và C̄ tính lại), và trên mẫu riêng (cột `_chac` tương ứng ≥ 0,5; mức cắt tính lại).
11. **Xuất cho r14:** `giao.csv`, `mh_rieng.csv` (`ma_hq`, `he_so_1C`, `so_dong`) cho các hồi quy trùng định nghĩa.

Kiểm mã: mạng tiền gửi và biến nền cố định thì nhiệt thô và nhiệt lệch cho cùng hệ số, tới 1e-8.

## 7. Cách đọc, khoá trước

- **So với số gốc (hệ số chính cùng cột):** khoảng chứa 0 và số gốc: "chưa đủ dữ liệu để nói". Chứa 0, không chứa số gốc, con số gần 0 hơn: "mất". Không chứa 0, chứa số gốc: "còn". Không chứa cả hai: còn cùng dấu hoặc đổi dấu.
- **Phép 6:** âm và p ≤ 0,05: "chênh lệch không chỉ do phép chia". Khoảng chứa 0: "chưa loại được cách giải thích do phép chia".
- **Phép 3:** trong dải: chỉ được nói về cơ cấu dư nợ. Âm hơn cả dải: giảm không đều.
- Không câu nào nói đó là do ngân hàng siết hay do nông dân bớt vay. "Không rõ" không phải "không có tác động". Không dùng nhãn "đứng vững". Luôn báo A cạnh C.

## 8. Yêu cầu chung

- Người dùng tự chạy trên dữ liệu thật; mọi số trong báo cáo, kể cả số mô phỏng, đến từ lần chạy đó. Người viết code chỉ thử trên dữ liệu giả.
- Một lệnh `bash chay.sh`: hạt giống cố định, đứt thì chạy tiếp, không cho chạy hai lần cùng lúc, không in là xong khi có lỗi.
- Báo cáo do code sinh, in ngày giờ, mã băm của code và của tệp vào, dữ liệu thật hay giả.
- `TU_KIEM.md` có đối chiếu với bản viết độc lập; số ở đó ghi nhãn DỮ LIỆU GIẢ. `PHUONG_PHAP.md` không chứa số từ dữ liệu giả. Không tạo `PLAN.sha256`.
- Không sửa r9, r9b, r10, r11.

---

# KHI KHÔNG ĐỘ DÀI KHỐI NÀO ĐẠT (người dùng chốt 24/12, 02:42, trước mọi lần chạy số thật; thay điểm dừng ở K4)
- Mốc 2,5–7,5% **không nới**. Bước chọn khối vẫn chạy trước khi đọc cột kết quả ngân hàng, và vẫn không nhìn kết quả.
- Quy tắc cho ra độ dài khác 5, hoặc không độ dài nào đạt: **không dừng nữa**. Vẫn in hệ số và p của đủ năm độ dài, mỗi p kèm tỷ lệ báo nhầm của nó. Không độ dài nào đạt thì báo cáo ghi ngay dưới kết quả chính và ở tóm tắt: "p này chưa đủ tin cậy, không gọi là có ý nghĩa thống kê"; không câu nào trong báo cáo được dùng chữ "có ý nghĩa" hay "rõ". Ra độ dài khác 5: dùng độ dài quy tắc chọn làm p chính và báo rõ là khác 5.
- `chon_khoi.json` thêm khoá `dat` (true/false) và `ty_le_bao_nham` theo từng độ dài.
- Trước mỗi p luôn in tỷ lệ báo nhầm thật, không chỉ chữ đạt hay trượt. Bradley (1978): "tiêu chuẩn rộng"; chưa mở bản gốc.
- Bảng kiểm rò rỉ hỏng thì **vẫn dừng** như cũ.

---

# BỎ HẲN NĂM 2025 (người dùng, 24/12, 10:06: "Bỏ 2025 đi"; đứng trên mọi mục trước)
Không phép nào của r16 dùng số liệu ngân hàng năm 2025, kể cả tổn thất. Tổn thất cộng dồn vì vậy chạy từ **1 đến 6 năm** (thay 1 đến 7), vẫn trên cùng 1995–2019, 5 khối: mùa hè 2019 cộng sáu năm là 2019–2024. Thêm vào bảng kiểm rò rỉ: mọi cột kết quả đọc từ r18 có năm lớn nhất là 2024. Sửa PLAN, PHUONG_PHAP, README, báo cáo cho khớp; nhiệt 2025 cũng không dùng ở phép nào.


## Sửa sau lượt soi độc lập (24/12/2026)

Đặt sau khi soi trên dữ liệu giả và trước khi có ai thấy kết quả ngân hàng của lần chạy 30 năm (lúc sửa, lần chạy thật còn ở bước chọn khối).

1. **Phép 2, nền t − 4 đến t − 2:** cột A chỉ thêm chính biến nền đó. Tích với ngô–đậu tương chỉ thêm ở cột C. Dòng không biết ngô–đậu tương không được coi là 0.
2. **Câu đọc:** khoảng chứa 0, không chứa số gốc, hệ số ngược dấu số gốc và không nhỏ hơn về độ lớn thì ghi “CHỨA 0, không chứa số gốc: con số đã sang phía bên kia số 0”, không ghi “MẤT”.
3. **Phép 3:** cắt đuôi ΔlogA ở 1% và 99% như mọi kết quả khác; hồi quy lấy mức chung của cột C giữ các biến năm × {C, C × FS10}. Ngoài dải thì tả là đổi thấp hơn hoặc cao hơn mức chung, vì mức chung có thể là tăng.
4. **Phép 6:** ΔSHR trên các dòng của log tỷ số dùng mức cắt đuôi của mẫu đầy đủ.
5. **Phép 9, thiết kế “phổ biến”:** hiệu ứng cố định ngân hàng và năm, mưa, ba biến kiểm soát của năm t − 1, một số hạng nhiệt không nhân FarmShare.
6. **Điểm đọc của C và thang:** lấy một lần từ mô hình chính (cột C, ΔSHR), dùng cho mọi phép cùng biến nền và cùng cách đo. Phép 8 với nền đo lại và ba cách khác đo ngô–đậu tương thì tính lại.
7. **Phép kèm theo báo nhầm ra ngoài 2,5–7,5%:** không in p nào, kể cả p tráo từng năm, ở mọi tệp và nhật ký.
8. **Tệp tuỳ chọn** (co_phu, muc_nam, thuoc_tu_hoc) khoá danh sách ở bước đầu; tệp xuất hiện sau thì bỏ qua.


## Làm rõ sau khi đối chiếu với bản Codex viết độc lập (24/12/2026, 15:19)

647/760 số trùng trong 1e-6: trọn phép 1, 6, 7, 4, 3, bỏ từng năm, ba bản đối chứng, tổn thất cột A. Hệ số ở các nhóm lệch trùng tới 1e-14 khi tính theo cách hiểu của bên kia. Chỗ đặc tả để ngỏ, ghi đúng theo những gì code đang làm:

1. **Phép 8:** mức cắt và thang tính trên các dòng của ngân hàng có ở cả hai nửa, không phải trên mẫu đủ. Tác động chung ước lượng với hiệu ứng ngân hàng riêng ở từng nửa.
2. **Phép 2, nền 1992–1994:** in cả bản đủ 30 năm và bản bỏ năm 1995. Nền này chạm năm gốc 1994 nên bản đủ năm chỉ để đo phần do nền chồng lên kết quả.
3. **Phép 2, nền t − 4 đến t − 2, cột C:** điểm đọc giữ theo nền chính.
4. **Phép 9, tổn thất cột C:** điểm đọc và thang tính lại trên dòng của phép tổn thất, **khác** câu chung ở điểm 6 mục “Sửa sau lượt soi”. Chênh trên dữ liệu giả dưới 0,01 điểm cơ bản.
5. **Phép 9, sai số thường:** hệ số nhỏ mẫu G/(G − 1), không nhân thêm (n − 1)/(n − k). Codex có nhân, nên tỷ lệ báo nhầm thấp hơn (ví dụ trên dữ liệu giả 24,3% so với 21,0% khi gom theo ngân hàng). Bài phải ghi rõ công thức và nên in cả hai.
