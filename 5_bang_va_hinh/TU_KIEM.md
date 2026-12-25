# TỰ KIỂM P9

**DỮ LIỆU GIẢ. Không số nào dưới đây là kết quả nghiên cứu.**

Tệp này do `code/tu_kiem.py` sinh ra. Máy chạy: Windows, Python 3.14.6, numpy 2.4.6, pandas 3.0.3, matplotlib 3.11.2.

## 1. Một lệnh ra đủ 6 bảng và 5 hình

| Trường hợp | Đủ 22 tệp, không lỗi |
|---|---|
| đạt (`dat` = true) | ĐẠT |
| không đạt (`dat` = false) | ĐẠT |

## 2. Đọc ngược từng `.docx`, so từng ô với tệp gốc

`code/kiem_nguoc.py` không dùng mô-đun nào của code chính: tự đọc tệp gốc, tự làm tròn. Từng ô nằm ở `tu_kiem/tung_o_dat.csv` và `tu_kiem/tung_o_khong_dat.csv`.

| Bảng | Đạt: số ô so | lệch | Không đạt: số ô so | lệch |
|---|---:|---:|---:|---:|
| T1 | 523 | 0 | 523 | 0 |
| T2 | 15 | 0 | 15 | 0 |
| T3 | 19 | 0 | 19 | 0 |
| T4 | 209 | 0 | 217 | 0 |
| T5 | 36 | 0 | 36 | 0 |
| T6 | 71 | 0 | 71 | 0 |

Phép thử mạnh hơn: thay mọi số thực trong tệp nguồn bằng số ngẫu nhiên và đổi độ dài khối, rồi so lại từng ô. Một con số hay độ dài khối viết cứng trong code sẽ lộ ra ở đây.

| Lần | số đã thay | khối | số ô so | lệch | |
|---|---:|---:|---:|---:|---|
| 1 | 2220 | 3 năm | 881 | 0 | ĐẠT |
| 2 | 2168 | 6 năm | 873 | 0 | ĐẠT |

## 3. Số trong hình

Lấy lại số từ chính các điểm, cột, vạch đã vẽ rồi so với tệp gốc. Cùng lúc kiểm: chữ không nhỏ hơn 8 điểm, không bị cắt ở mép.

| Hình | số giá trị đã so (đạt; không đạt) |
|---|---|
| H1 | 24; 24 |
| H2 | 50; 50 |
| H3 | 64; 64 |
| H4 | 8064; 8064 |
| H5 | 122; 130 |

Luật chữ (nhãn DỮ LIỆU GIẢ; câu cảnh báo chỉ khi `dat` = false; không dấu sao; không chữ bị cấm; dấu trừ thật): ĐẠT.

## 4. Đổi một số thì đúng ô đó đổi

| Tệp | Dòng | Cột | Số mới | Ô đổi trong bảng | Hình đổi | |
|---|---|---|---|---|---|---|
| r12/T7_nang_suat.csv | ngo; state; 1; 1995 | beta_1C | 0.98765 | T2: −0,022 → 0,988 | – | ĐẠT |
| r14/hoi_quy.csv | SHR_TB_GDD_t_HQ_B3_0_MUC | he_so_1C | 3.21 | – | H4 | ĐẠT |
| r16/dc_doi_chung.csv | A; DSHR; mưa chia cho độ lệch chuẩn | he_so | 0.5555 | T4: −0,144 → 0,556 | H5 | ĐẠT |
| r16/p1_cac_cot.csv | C | he_so | 0.98765 | T3: −0,145 / [−0,173; −0,115] / p = 0,001 → 0,988 / [−0,173; −0,115] / p = 0,001; T4: −0,145 → 0,988 | H3 H5 | ĐẠT |
| r16/p1_cac_cot.csv | A | p_khoi_2_nam | 0.777 | T5: 0,010 → 0,777 | – | ĐẠT |
| r16/p6_log_ty_so.csv | A; chính; DLR | ci90_hi | 9.8765 | T3: −0,559 / [−0,752; −0,372] / p = 0,001 → −0,559 / [−0,752; 9,877] / p = 0,001 | H5 | ĐẠT |
| r16/p7_vung_nam_farmshare.csv | C; tỷ trọng | p_khoi | 0.4321 | T3: −0,166 / [−0,229; −0,100] / p = 0,001 → −0,166 / [−0,229; −0,100] / p = 0,432 | – | ĐẠT |
| r16/p8_bo_tung_nam.csv | A; 2003 | he_so | -0.05 | – | H3 | ĐẠT |
| r16/p8_nen_do_lai.csv | C; DSHR; nền 2006–2008 | he_so | 0.4444 | T4: −0,126 → 0,444 | H5 | ĐẠT |
| r16/p9_bao_nham_sai_so_thuong.csv | chính; DSHR; cụm bang | bao_nham_khoi | 0.33 | – | H1 | ĐẠT |
| r16/p9_gioi_han_ton_that.csv | C; NCO_4n | he_so | 8.7654 | T6: −0,952 → 8,765 | – | ĐẠT |
| r16/p9_gioi_han_ton_that.csv | A; NCO_2n | he_so | (để trống) | T6: −0,504 → – | – | ĐẠT |
| r18/kiem/1_pheu.csv | 2001 | Connecticut | 7 | T1: 1 → 7 | – | ĐẠT |

## 5. Xoá thử từng tệp, từng thư mục

Đạt là: không chết, vẫn đủ 22 tệp, bảng nào đổi nội dung thì có ghi “chưa có kết quả”. Cột “Phần bị ảnh hưởng” là mọi bảng, hình khác đi; phần còn lại ra y như cũ.

| Xoá | Phần bị ảnh hưởng | Phần có ghi “chưa có kết quả” | |
|---|---|---|---|
| r16/chon_khoi.json | T3 T5 H2 H5 | T3 T4 T5 T6 H2 | ĐẠT |
| r16/ck_bang.csv | H2 | T5 | ĐẠT |
| r16/dc_doi_chung.csv | T4 H5 | T4 | ĐẠT |
| r16/dc_ngo_dau_khac.csv | T4 H5 | T4 | ĐẠT |
| r16/dc_thuoc_tu_hoc.json | – | – | ĐẠT |
| r16/lan_chay.json | H1 H2 H3 H5 | – | ĐẠT |
| r16/p1_cac_cot.csv | T3 T4 T5 H3 H5 | T3 T4 T5 | ĐẠT |
| r16/p2_nen_khac.csv | T4 H5 | T4 | ĐẠT |
| r16/p4_bang_nam.csv | T4 H5 | T4 | ĐẠT |
| r16/p6_log_ty_so.csv | T3 H5 | T3 | ĐẠT |
| r16/p7_vung_nam_farmshare.csv | T3 H5 | T3 | ĐẠT |
| r16/p8_bo_tung_nam.csv | H3 | H3 | ĐẠT |
| r16/p8_hai_nua.csv | T4 H5 | T4 | ĐẠT |
| r16/p8_nen_do_lai.csv | T4 H5 | T4 | ĐẠT |
| r16/p9_bao_nham_sai_so_thuong.csv | H1 | H1 | ĐẠT |
| r16/p9_gioi_han_ton_that.csv | T6 | T6 | ĐẠT |
| r18/kiem/1_pheu.csv | T1 | T1 | ĐẠT |
| r18/don_vi.json | – | – | ĐẠT |
| r12/T7_nang_suat.csv | T2 | T2 | ĐẠT |
| r14/hoi_quy.csv | H4 | H4 | ĐẠT |
| r18 | T1 | T1 | ĐẠT |
| r12 | T2 | T2 | ĐẠT |
| r14 | H4 | H4 | ĐẠT |
| r16 | T3 T4 T5 T6 H1 H2 H3 H5 | T3 T4 T5 T6 H1 H2 H3 H5 | ĐẠT |

**Kết luận phần máy kiểm: ĐẠT.**

## 6. Nhìn bằng mắt

**Người làm (Thịnh): CHƯA nhìn.** Mục 7 của phiếu đòi người làm tự mở từng hình; việc đó chưa làm lúc sinh tệp này.

AI (Claude Opus 5.6) đã nhìn, không thay cho người:
- H1–H5 của hai trường hợp, gồm bản chuyển sang xám của cả năm hình. Không thấy chữ đè, chữ bị cắt, chữ vỡ dấu; các nhóm vẫn phân biệt được khi không có màu.
- Ảnh trang của T1–T6, dựng từ `.docx` bằng Microsoft Word. Không tràn lề. T4 dài: cả bảng nằm ở trang 1, chú thích sang trang 2 (một phần hoặc toàn bộ).

Chỗ chật nhất: H4 (chữ nhỏ và nhiều vạch), H5 (nhiều hàng).

## 7. Chạy trên máy khác

- Linux (Ubuntu trong WSL, Python 3.12, pandas 2.3.3, matplotlib 3.10.7): cả hai trường hợp ra đủ tệp, đọc ngược từng ô không lệch.
- macOS: **chưa thử**, không có máy.

## 8. Các tệp giả không khớp nhau (DỮ LIỆU GIẢ)

Mỗi thư mục giả sinh từ một lần chạy khác nhau. Bản thật phải khớp; `nhat_ky_chay.txt` tự báo nếu lệch.

| Chỗ | Các số giả |
|---|---|
| Độ–ngày ứng với +1°C | r18: 68,8; báo cáo r16: 88,0 (đạt) và 80,1 (không đạt); suy ra từ r12: 77; suy ra từ r14: 75 |
| Mẫu cuối của T1 so với mẫu A của T3 | r18: 3.496 dòng; r16: 6.479 (đạt) và 6.229 (không đạt) |
