# Tự kiểm gói r15

<!-- Người A: đầu -->
## Phần dữ liệu (người A) — DỮ LIỆU GIẢ

Chạy lại lúc 19:15 ngày 23/12/2026 trên code hiện có: **102/102 phép đạt**. Lệnh: `python3 -B thu_du_lieu.py THƯ_MỤC_NHÁP` (1–5 phút tuỳ máy có bận không); thêm `--nhanh` thì khoảng một phút, 50 phép. Từng phép, phải ra gì và đã ra gì: `THƯ_MỤC_NHÁP/thu_du_lieu.csv`.

**Đã kiểm gì, bằng cách nào**

| Việc | Cách kiểm | Kết quả trên DỮ LIỆU GIẢ |
|---|---|---|
| GDD, EDD khi nhiệt không đổi | 25°C: 15 × số ngày và 0. 35°C: 20 × và 5 × số ngày. Thêm năm mức nhiệt khác, năm 365 và 366 ngày, cả sau +1°C | đạt, lệch dưới 1e-7 cho cả năm |
| 25,4°C cả năm | đếm theo bậc làm tròn lên 16 mỗi ngày, bản liên tục 15,4 | đạt |
| Ngày ngẫu nhiên (3.000 ngày) | so với tích phân 8.000 điểm một ngày | đạt; đếm theo bậc dôi 0–1 mỗi ngày, trung bình 0,5 |
| Công thức tr. 15 của JIO (600 ngày) | vòng lặp từng điểm, viết riêng | lệch dưới 1e-9 |
| Chi nhánh 3:1, GDP 1:3 | tính tay | wa = 0,5 và 0,5 |
| Ngân hàng một hạt | phơi nhiễm dưới mọi cách ghép; các ngân hàng cùng hạt | bằng nhau, dưới 1e-10 |
| Tám bảng trung gian, từ tệp thô giả | so với đáp án tính bằng code khác trong `gia_tep.py`, ở hai bộ giả. Các cột phụ của nhiệt (`gdd_b_`, `gdd_lt_`, `edd_lt_`, mọi cột `_p1`) không có trong đáp án này, chỉ kiểm ở mức công thức | các cột có đáp án đều trùng; lệch lớn nhất 4e-14 |
| Tác động cài sẵn, bộ không nhiễu | hồi quy bằng code viết riêng trên các bảng dựng được | VW 0,0021 ra 0,0021; bốn hệ số JIO lệch dưới 0,0005 |
| VÒNG 3, V5: số ngày trên 30 và 29°C trong tháng 3–11 | so với đáp án; không bao giờ nhiều hơn cả năm | đạt |
| CHỐT CHÍN ĐIỂM: cờ Connecticut | so với đáp án; có ngân hàng chỉ có văn phòng loại 23 ở Connecticut | đạt |
| 18 phép phá tệp gốc | mỗi lần hỏng một tệp; phải dừng và nói đúng chỗ | đạt cả 18 |
| Quên `R15_GIA`; ghi nhầm thư mục | phải dừng | đạt |
| Chạy lại, ngắt giữa chừng, bảng trung gian hỏng | dùng lại phần đã xong; bảng trùng từng byte | đạt |
| Phép thử có bắt được lỗi không | cài lỗi cố ý vào bản sao: 10 lỗi trước 11:29, 8 lỗi mới lúc 19:16 | bắt được cả 18; riêng lỗi "lấy nhầm GDP danh nghĩa" bị chặn vì không tìm thấy dòng số liệu, không phải vì so số |

**Đã kiểm trên tệp thật, chỉ cấu trúc** (không tính trung bình, không ghép nhiệt với ngân hàng): `0_kiem_tep.py het khong_bam` báo đủ tệp cho cả hai phần. Các hàm đọc chạy hết 128 quý FDIC, 33 năm chi nhánh, 2.628 tệp NOAA, 21 năm thất nghiệp; không có dòng trùng, ô nhiệt thiếu hay ngày Tmax < Tmin.

**Chỉ kiểm được khi người dùng chạy dữ liệu thật**
- Các bảng dựng từ số thật có khớp Bảng 1 và Bảng 3 của hai bài không (mức A).
- Đọc theo lời mô tả của BEA, theo mẫu LAUS đã đúng với tệp đang có. Tải bản mới có mẫu khác thì code dừng.
- EDD thấp hơn bài bao nhiêu vì không có ô lưới và mặt nạ đất.

**Phép này không bắt được:** lỗi mà cả đường ống và đáp án cùng hiểu sai như nhau, ví dụ ý nghĩa của một mã FDIC. Chỗ này chỉ dựa vào tên chính thức trong từ điển và các đẳng thức đã đếm trên tệp thật (`GHI_CHU.md` mục 1).
<!-- Người A: cuối -->

<!-- Người B: đầu -->
## Phần ước lượng (người B) — DỮ LIỆU GIẢ

Mọi số trong mục này là số thử trên **DỮ LIỆU GIẢ**, ngày 23 và 24/12/2026. Không số nào được trích vào bài. Số để trích lấy từ lần chạy của người dùng.

Lệnh: `python3 -B thu_uoc_luong.py THƯ_MỤC_NHÁP` (khoảng 25 phút khi máy đang bận, một tiến trình); thêm `--nhanh` thì bỏ mô phỏng (khoảng 15 phút); `--nhanh` và bỏ nhóm `buoc` thì khoảng 3 phút. Từng phép, phải ra gì và đã ra gì: `THƯ_MỤC_NHÁP/thu_uoc_luong.csv`.
**Kết quả lần cuối, 24/12/2026, 15:26–15:56:**
- các nhóm nhanh, **124/124 đạt**. Sau khi nâng số bộ `giai`, chạy lại các nhóm có dùng 7a: 45/45 đạt;
- nhóm `buoc` (chạy bước 4 → 7a → 7 từ đầu tới cuối): **28/28 đạt**. Sau lần này còn sửa: hai chỗ nhỏ trong `thu_uoc_luong.py`, và số bộ của việc `giai` trong `7a_hieu_chuan.py` (300 thành 900);
- mô phỏng 200 bộ: **17/18 đạt, 1 KHÔNG ĐẠT** (mục 3);
- `thu_du_lieu.py --nhanh` của người A, chạy lại vì `duong_dan.py` đã đổi: 50/50 đạt;
- từ tệp thô giả tới bước 7 (bước 0, 1, 2, 3, 4, 5, 6, 7; nhiệt 1981–2021): chạy hết, mã 0.

**Lỗi thật bắt được hôm nay:** bảng phụ lục của `7_duong_di.py` dùng hai lần tên cột `vai`, nên bước 7 hỏng ngay khi có cách kiểm được chọn. Lỗi có từ bản sửa 02:13 ngày 24/12; nhóm `buoc` khi đó chưa chạy hết. Đã sửa và chạy lại.

### 1. Đã kiểm gì, bằng cách nào

| Việc | So với cái gì | Kết quả |
|---|---|---|
| Hồi quy nhanh (khử hiệu ứng ngân hàng, năm, đường cong) | hồi quy đủ biến giả | hệ số và phần dư lệch dưới 1e-8 |
| Sai số cụm một chiều và hai chiều | `statsmodels`; công thức viết thẳng cho kiểu R `fixest` | lệch tương đối dưới 1e-8 |
| Cả bước 4 và 5 | R `fixest` 0.14.2, chỉ dùng lúc thử (`thu/nguoi_B/R/`), trên code sáng 23/12; không chạy lại trên bản cuối | JIO: hệ số lệch 1e-12, sai số 1e-10. VW: hệ số 5e-14, sai số 1e-5 vì `fixest` tự bỏ ngân hàng chỉ có một dòng |
| Đường cong thời gian | `patsy` cr() cùng nút, xét không gian cột hai chiều | trùng, dưới 1e-9; ba nút trong đúng phân vị 25, 50, 75 |
| Tác động +1°C, phần GDD, phần EDD, sai số delta | công thức tay | trùng |
| Bước 4 và 5 chạy hết trên bảng giả | code viết riêng trong `gia_bang.py`, không dùng `loi.py` | 19 hệ số VW, 9 hồi quy JIO: lệch dưới 1e-6 sai số chuẩn |
| Giấu một cách hiểu khác cách đầu danh sách | bước 5 phải tìm ra chỉ bằng số dòng và thống kê mô tả | tìm ra |
| Bảng tráo nhanh | dựng lại thời tiết và chạy lại hồi quy từ đầu ở từng lượt | lệch dưới 1e-6 bp |
| Bước 6: mỗi lượt dùng bản đồ năm nào | dựng lại lượt đã ghi: π(t−1) cho VW; π(t) − ℓ cho JIO; hai giai đoạn tráo riêng | trùng |
| Cách (i), hồi quy gộp | một hồi quy đủ biến giả cho 2 và 4 khối, sai số hai chiều của `statsmodels` | lệch dưới 1e-6 |
| Cách (ii), tráo có ràng buộc | giải hệ có ràng buộc viết riêng; chạy lại hồi quy trên phần còn lại | lệch dưới 1e-6 |
| Khoảng của cách (ii) | p ở hai đầu và ở ngoài 0,1 bp | đúng là đảo của phép kiểm |
| Từng hồi quy trong 16 (và 8 hồi quy có M) | dựng lại thời tiết bằng `pandas` từ bảng gốc, hồi quy đủ biến giả | lệch dưới 1e-6 bp |

### 2. Từng điểm của VÒNG 3 và CHỐT CHÍN ĐIỂM

| Điểm | Phép thử | Kết quả |
|---|---|---|
| V1: lấy đều từ mọi hoán vị | đếm hết 120 hoán vị của ví dụ 5 năm | 6 thứ tự có p ≤ 0,05; cách cũ 24. Đúng số người dùng đưa |
| V1: `hoan_vi()` | 12.000 lượt trên 4 năm | đủ 24 loại, đều nhau, có hoán vị giữ nguyên |
| V1: bằng nhau tính là vượt; lượt giữ nguyên cho lại đúng số thật; mức tăng tính lại mỗi lượt | tính tay và chạy lại từ đầu | đạt |
| V2: D★; D0 − D1 = (D0 − D★) + (D★ − D1) | tính thẳng; đẳng thức | dưới 1e-6; dưới 1e-10 |
| V2: D0 = +1, D1 = −2 | \|D0\| − \|D1\| | −1; không in p, không in khoảng |
| V3: đủ sáu cột Bảng 2; cột 2 ngang cột 5; mức B của cột 2 là 1,7–4,3 | so từng số in trong bài | đạt |
| V4: nhãn không chặn bước nào | cho đích sai hẳn và trái dấu | bước 4–7 vẫn chạy hết, nhãn D, chỉ mở một cách hiểu, phần so sánh mang tên "hai đặc tả mô phỏng trên dữ liệu chung" |
| V4: ghi lựa chọn trước, tính hệ số nóng sau | đòi hệ số khi chưa chốt, theo ba lối | bị từ chối cả ba |
| V5: 16 hồi quy cùng tập khoá K | cho một hồi quy lệch khoá; cho K nhỏ hơn I | dừng; báo riêng phần do co mẫu |
| V5: Shapley từ J sang V; tách phần nhiệt qua M | đi hết 24 thứ tự; cộng tay | cộng đúng V − J, dưới 1e-8. Mùa cả năm thì phần cửa sổ tháng đúng bằng 0 |
| V6: hai tác động bằng nhau theo +1°C, không theo hệ số | giải a, b trên hai phần ba số bộ, kiểm trên phần còn lại, cỡ thật | 130 bộ của bản mức tăng 1981–1994: lệch lớn nhất 0,042 bp, sai số 0,058 (mốc 0,1). Vì sai số lớn, số bộ nâng từ 300 lên 900 |
| V6: quy tắc chọn; đo lại trên bộ mới | kết quả từng bộ dựng tay, có cả các mép 2,5%, 7,5%, 92,5% | đạt |
| Bản 2: tráo khối 2 và 3 năm; khối 6 năm và từng năm chỉ in cạnh | đếm số cách xếp; kiểm thứ tự năm trong khối; so chạy riêng từng độ dài | 3 năm: đủ 719 cách khác cách thật; lệch 0 |
| Bản 2: mức tăng +1°C từ 1981–1994 | tính riêng bằng `pandas`; đổi nhiệt 1995–2023 | trùng; mức tăng không đổi |
| Bản 2: bảng kiểm rò rỉ | gài chín loại rò rỉ | đúng dòng tương ứng báo HỎNG và dừng |
| Bản 2: bỏ hẳn cột kết quả ngân hàng | chạy lại bước chọn cách kiểm | hai tệp trùng từng ký tự |
| 24/12: không cách nào đạt mốc báo nhầm | kết quả dựng tay; ép kết quả rồi chạy cả bước 7 | vẫn in p của khối 3 năm, kèm tỷ lệ báo nhầm và câu "p này chưa đủ tin cậy"; không câu nào khẳng định; phần đóng góp xuống phụ lục |
| 24/12: hệ số đã sang phía bên kia số 0 thì không gọi là "mất" | chín vị trí của khoảng | đạt |
| 24/12: chạy tiếp với đường dẫn đầu vào khác | đổi `R15_TAM`, đổi `R15_THO` | dừng, nói đường dẫn nào đổi |
| 24/12: bảng đổi số mà khoá không đổi | nhân một cột với 1,01 | bước 6 và 7 dừng |
| 24/12: chạy tay một tệp code khi chưa đặt đường dẫn | mười tệp | tệp nào cũng dừng |
| 24/12: không dùng số ngân hàng 2025 | thêm một dòng năm 2025 | dừng |
| Chốt: phần đóng góp chỉ vào bảng chính khi khoảng của D1 không chứa 0 | sáu trường hợp, có trường hợp đúng mép 0 | đạt |
| Chốt: D★ và M luôn ở phụ lục | đọc `duong_di.csv` | đạt |
| Chốt: loại Connecticut | đếm viết riêng; tìm dòng lọt ở cả hai cách gán, cả hai nguồn nhiệt | trùng; 0 dòng lọt |

Tình huống khác trong mục 6 của thiết kế: ngân hàng một hạt cho cùng thời tiết dưới mọi cách ghép (dưới 1e-10); tác động chỉ ở GDD thì phần GDD chiếm hết; dòng thiếu quý bị loại và có đếm; hai cách làm chỉ khác thước đo nhiệt thì phần nhiệt nhận 90–110% của hiệu. Đứt giữa chừng rồi chạy tiếp ra đúng kết quả cũ (bước 6 và 7a).

**Phép thử có bắt được lỗi không.** Cài lỗi cố ý vào bản sao (`thu/nguoi_B/dot_bien.py`, 46 lỗi). Chạy lại trên code hôm nay 33 lỗi: bắt được cả 33. Mười ba lỗi còn lại nằm ở chỗ code không đổi, đã bị bắt ở lượt 23/12 hoặc rạng sáng 24/12; hôm nay không chạy lại.

### 3. Mô phỏng, 200 bộ mỗi tình huống

Mỗi bộ 300 hạt, 1.200–1.500 ngân hàng. Khoảng trong ngoặc là khoảng 95% của tỷ lệ đếm được. Cỡ này chỉ đủ để thấy lỗi lớn.

| Tình huống | Đo gì | Kết quả |
|---|---|---|
| Tác động VW 0,0014 mỗi ngày, nhiễu độc lập | khoảng 95% của bài phủ số thật | cột 1: 92,0% (87,3–95,4); cột 2: 94,0% (89,8–96,9). Đạt |
| như trên, có cú sốc chung của cả vùng | như trên, chỉ báo | cột 1: **55,0%** (47,8–62,0); cột 2: **83,0%** (77,1–87,9). Sai số cụm theo ngân hàng không tính tới cú sốc vùng |

Tỷ lệ p ≤ 0,05 khi thật ra không có tác động, %:

| | Tráo từng năm | Khối 2 năm | Khối 3 năm | Đoạn năm liền 1951–2023 | Sai số của bài |
|---|---|---|---|---|---|
| Không xu hướng, cách VW | 5,5 (đạt) | 4,5 | 4,5 | 3,0 | 10,5 (6,6–15,6) |
| Không xu hướng, cách JIO | 7,5 (4,3–12,1; đạt) | 5,0 | 4,5 | 2,5 | 6,0 |
| Nhiệt và nợ xấu cùng có xu hướng, cách VW | 9,0 (5,4–13,9) | 7,0 | 5,5 | 4,5 | 17,5 (12,5–23,5; đạt) |
| Nhiệt và nợ xấu cùng có xu hướng, cách JIO | 8,5 (5,0–13,3) | 5,0 | 7,0 | 4,0 | 8,0 (4,6–12,7) **KHÔNG ĐẠT** |

- **Dòng không đạt.** Thiết kế nói khi có xu hướng chung thì sai số gốc phải báo nhầm quá 5%. Ở cách JIO đếm được 8,0%, nhưng đầu dưới của khoảng là 4,6%, nên 200 bộ chưa đủ để nói vậy. Có thể vì đường cong thời gian đã lấy bớt xu hướng chung; chưa thử điều này. Giữ mốc, không sửa.
- **Tráo từng năm** chịu xu hướng kém hơn: ở cách VW đầu dưới của khoảng là 5,4%, tức báo nhầm quá 5%. Bước 6 dùng cách này theo `SUA_DOI.md` V1, nên phải đọc cùng cột đoạn năm liền.
- **Hai độ dài khối ở phần D**, khi không có quán tính và xu hướng: 12 tỷ lệ (ba phép kiểm, hai loại nợ, hai khối) từ 3,5% tới 7,5%, khoảng nào cũng chứa 5%. Đạt cả 12.

### 4. Hiệu chuẩn hai cách kiểm: chỉ là lượt thử

Chưa có lượt đủ cỡ nào của bản tráo khối: người dùng yêu cầu không chạy lâu. Code chạy đúng được biết từ lượt rất nhỏ (150 hạt, 700 ngân hàng, 20 bộ) trong nhóm `buoc`; tỷ lệ của lượt đó không có nghĩa. Bản dùng để quyết định là 1.000 bộ trong lần chạy của người dùng. Không mốc hay quy tắc nào bị đổi sau khi thấy các số này.

- Phần giải tác động đã chạy đủ 300 bộ ở cỡ thật ngày 23/12: phần lệch lớn nhất 0,016 bp, mốc 0,1. Lúc đó mức tăng +1°C còn tính trong mẫu; bản tính từ 1981–1994 mới có 130 bộ (bản code 02:13 ngày 24/12): lệch lớn nhất 0,042 bp, sai số 0,058. Số bộ đã nâng lên 900 để sai số còn khoảng 0,027. Lệch quá 0,1 bp thì 7a tự dừng.
- Lượt thử 300 bộ cỡ nhỏ (600 hạt, 3.000 ngân hàng) ngày 23/12, code cũ, tráo từng năm: ở D1 cách (i) báo nhầm 9,2–13,5%, cách (ii) 6,8–8,0%. Vì vậy có thể lần chạy thật kết thúc ở "p chưa đủ tin cậy". Khoảng của phần "Gán địa bàn" phủ rất thấp nên nhiều khả năng không được in.
- Giờ chạy, ước từ các lượt đo ở cỡ thật ngày 23/12 (máy đang bận): tổng khoảng 7–9 giờ máy của một tiến trình; 4 tiến trình thì khoảng 2–2,5 giờ. Chưa đo trọn, và bản nay tráo thêm vài dãy nên có thể lâu hơn.

### 5. Chỉ kiểm được khi có dữ liệu thật
- Mẫu có đạt mức A không, nhãn B, C hay D.
- EDD từ nhiệt trung bình hạt thấp hơn bài JIO bao nhiêu. Lệch quá 3% thì nhãn là "mẫu chưa khớp", kể cả khi GDD khớp.
- Quán tính thật của phần dư theo bang gần thiết lập giả nào.
- **Số in trong hai bài: "máy chép, chưa kiểm".** Bài JIO: máy đã so lại Bảng 1, 2, 5, 8 với bản chữ rút từ PDF, trùng hết; chưa có người nhìn. Bài VW: code lấy theo `THIET_KE.md`, người viết code chưa mở lại bài. Người dùng phải so lại Bảng 3 và 4.

**Phép này không bắt được:** chỗ mà đặc tả hiểu sai bài gốc; thế giới giả khác xa dữ liệu thật (dữ liệu giả cộng thẳng tác động vào mức nợ xấu, còn dữ liệu thật có nhiều số 0).
<!-- Người B: cuối -->

## Phần ghép (24/12/2026, DỮ LIỆU GIẢ)

`code/thu_ghep.py` thử cả dây chuyền từ tệp thô giả tới báo cáo. Mọi nhóm đã đạt: `het`, `lai`, `hai_lan`, `ngat`, `chet`, `thieu`, `cu`, `khoa_goi`, `rieng` (chạy trước 17:05), `chinh` 2/2 và `gdd` 3/3 (chạy lại lúc 18:45).

**Đã làm thêm ở P13 (24–25/12/2026, Linux, DỮ LIỆU GIẢ):**
- Bản code nhận về: mọi nhóm trong một lượt, 40/40. Bản đã sửa: mọi nhóm, 50/50, chia thành bốn phần chạy song song. Có hai nhóm mới: `cot` và `dau`.
- Cài 35 lỗi cố ý vào `chay.sh`, `buoc.py`, `khoa.py`, `8_bao_cao.py`. Bộ thử cũ để lọt 14. Bộ thử mới bắt đủ 35, và bắt cả 3 lỗi đã sửa khi trả lại như cũ.
- Lần chạy cỡ thật trên số giả (3.100 hạt, 13.500 ngân hàng) đi trọn từ tệp thô qua bước 7 tới báo cáo, có bật tự kiểm: các bước tính cộng lại khoảng 46 phút với 6 tiến trình. Lần này bị tắt ngang giữa bước 6 rồi gõ lại lệnh; kết quả y hệt lần chạy không bị ngắt của bản nhận về. Số bộ hiệu chuẩn và mô phỏng đã giảm (`giai=60,chon=40,luc=20,moi=40,nhay=12`; mô phỏng 20 bộ), nên các tỷ lệ báo nhầm của lần đó không có nghĩa.
- Một AI khác (Codex) đã soi code: nêu 10 điểm, một điểm đúng một phần (thiếu năm nhiệt).

**Chưa làm:**
- Chưa chạy đủ số bộ hiệu chuẩn (1.000 bộ) trên bản đã sửa. Chưa chạy trên macOS sau khi sửa.
