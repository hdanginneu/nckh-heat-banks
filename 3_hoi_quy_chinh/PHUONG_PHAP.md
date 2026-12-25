# Phương pháp của r16

Tệp này mô tả đúng những gì code làm, để nhóm dựa vào đó viết phần Methods. Không có con số kết quả nào ở đây; số lấy từ `BAO_CAO.md` và các tệp csv của lần chạy trên dữ liệu thật.

Thiết kế được lập **sau khi** nhóm đã thấy kết quả của r9, r9b, r10, r11 trên hai mẫu cũ, nên 30 năm này không phải số liệu chưa ai nhìn. Trong bài phải nói rõ điều này. Chỉ cách đọc (mục 5) được ghi trước lần chạy trên bảng 30 năm.

Code được viết với sự hỗ trợ của AI. Việc này khai báo riêng trong bài.

**[chưa kiểm]**: chưa mở bài gốc khi viết tệp này. Nhóm phải mở ra kiểm trước khi trích.

## 1. Dữ liệu, mẫu, năm

Đầu vào là bảng 30 năm do gói r18 dựng (`PHUONG_PHAP.md` của r18 mô tả nguồn và cách dựng):

| Tệp | Dùng làm gì |
|---|---|
| `bang30.parquet` | ngân hàng × năm 1995–2024: kết quả, biến nền, cờ vào mẫu |
| `W30.npz`, `hat.csv` | tỷ phần tiền gửi 30/6 năm t − 1 của từng ngân hàng ở từng hạt |
| `G30.npz` | độ–ngày Tmax trên 29°C tháng 4–9, và mưa, từng hạt; dùng 1981–2024 |
| `don_vi.json`, `hang_so.json` | số độ–ngày của +1°C; năm dùng cho từng hằng số |
| `quan_tinh_nong.json` | quán tính của nhiệt, để đối chiếu với số r16 tự đo |
| `nen_nua_sau.parquet`, `nen_tu_2001.parquet` | biến nền đo lại ở 2006–2008 và 1997–1999 |
| `muc_nam.parquet`, `co_phu.parquet` | tỷ trọng năm t − 2 cho phép 2; tách dòng Connecticut, ba cách khác đo ngô–đậu tương, bộ cột nợ xấu vay nông nghiệp |
| `thuoc_tu_hoc.parquet` của r12 (nếu có) | thước nóng tự học, chỉ để đối chứng |

| Năm | Dùng để |
|---|---|
| 1981–1994 | trung bình của hạt cho nhiệt và mưa; đơn vị +1°C; kịch bản năm nóng |
| 1991–1993 | biến nền của ngân hàng có từ đầu mẫu; ngô–đậu tương |
| 1994 | chỉ là năm gốc của thay đổi 1994→1995 |
| 1995–2024 | mẫu; sáu khối 5 năm |
| 2025 | không dùng ở phép nào |

- Đơn vị quan sát: ngân hàng cộng đồng *i*, mùa hè *t*. Ai ở trong mẫu quyết bằng thông tin năm t − 1; dòng thiếu báo cáo ở năm t thì mất, và được đếm.
- **Mẫu A:** dòng r18 cho vào mẫu, đủ kết quả, mưa, biến nền. **Mẫu C:** các dòng của A mà ít nhất nửa tiền gửi nằm ở hạt có số ngô–đậu tương.

**Biến.**

- s = A / (A + O). A là vay nông nghiệp (đất nông nghiệp cộng sản xuất nông nghiệp), O là vay còn lại.
- ΔSHR = 100 × (s_t − s_{t−1}), điểm %. Tốc độ tăng dư nợ: 100 × (log A_t − log A_{t−1}), chỉ có khi A dương ở cả hai năm.
- FarmShare: trung bình của s ở ba báo cáo cuối năm liền nhau đầu tiên kể từ 1991, kết thúc trước năm t − 1. FS10 = 10 × FarmShare.
- Nhiệt: H_it = Σ_c w_ic,t−1 × (G_ct − Ḡ_c) / D. G là độ–ngày của hạt c. Ḡ_c là trung bình của hạt trong **1981–1994**. D là số độ–ngày của +1°C, cũng tính trên 1981–1994.
- Mưa: độ lệch so với trung bình 1981–1994 của hạt, đơn vị 100 mm, gộp theo tiền gửi; và trung bình theo tiền gửi của bình phương độ lệch ở từng hạt.
- C̃: tỷ trọng ngô–đậu tương 1991–1993 theo địa bàn ở năm đầu của ngân hàng trong mẫu, chuẩn hoá trên tập ngân hàng.

## 2. Mô hình chính

Bình phương nhỏ nhất với hiệu ứng cố định:

> ΔSHR_it = β2·H·FS10 + Σ_k γ_k·H·Z_k + β1·H + [δ1·H·C̃·FS10 + δ2·H·C̃] + θ'X_it + Σ_y 1[t = y]·λ_y'(FS10, Z, [C̃, C̃·FS10]) + α_i + μ_vùng,t + ε_it

- Phần trong ngoặc vuông chỉ có ở cột C, là mô hình chính.
- Z: quy mô, thanh khoản, vĩ độ, đo ở kỳ nền. X: chỉ mưa bậc một và bậc hai. **Không có biến nào của năm t − 1.** Vùng: chín phân vùng của Cục Điều tra Dân số Mỹ.
- Số được báo: β2 ở cột A; β2 + δ1·C̄ ở cột C, với C̄ là trung bình của C̃ cân theo FarmShare.
- Cách đọc: nóng thêm 1°C thì ngân hàng có FarmShare cao hơn 10 điểm % đổi thêm bao nhiêu điểm %.
- Kết quả cắt đuôi ở phân vị 1 và 99, mức tính một lần trên mẫu của phép, giữ nguyên qua mọi lần tráo.
- Hiệu ứng cố định và biến kiểm soát được khử theo định lý Frisch–Waugh–Lovell [chưa kiểm].

## 3. Suy luận: xếp lại khối năm

**Vì sao.** Trong một năm, thời tiết cả nước đi cùng nhau. Số lần gán thời tiết độc lập gần với số năm, không phải số dòng. Phép này thuộc loại suy luận ngẫu nhiên hoá (Fisher) [chưa kiểm], với hoán vị theo khối để giữ sự giống nhau giữa các năm liền nhau.

**Các bước.**

1. Chia 1995–2024 thành sáu khối 5 năm liền nhau.
2. Xếp lại sáu khối theo mọi thứ tự: 6! = 720 cách, kể cả cách thật. Trong khối, thứ tự năm giữ nguyên.
3. Với mỗi cách, năm t nhận trọn bản đồ nhiệt của năm được gán. Ngân hàng, mạng tiền gửi, mưa và kết quả giữ nguyên.
4. Tính lại nhiệt của ngân hàng và chạy lại cả hồi quy.

**p hai phía** = số cách có |hệ số| ≥ |hệ số thật| / 720. Bằng nhau tính là vượt, với sai lệch tương đối 10⁻¹⁰. Không có số ngẫu nhiên.

Bước chọn khối ra độ dài d khác 5 thì mọi chỗ “khối 5 năm” ở tệp này đọc là khối d năm. Với d = 6 vẫn đếm đủ (120 cách). Với d = 1, 2, 3: cách thật cộng 1.999 lượt lấy đều từ mọi cách xếp, p = (1 + số lượt vượt) / 2.000. Bài phải ghi độ dài và cách tính của lần chạy thật; báo cáo in cả hai.

**Khoảng 90%** (đảo phép kiểm): mọi giá trị β mà khi trừ β·H·FS10 khỏi kết quả rồi kiểm lại, p vẫn trên 0,10. Khoảng chứa 0 đúng khi p > 0,10.

**In kèm:** p của khối 1, 2, 3 năm (1.999 lượt lấy đều từ mọi cách xếp; p = (1 + số lượt vượt) / 2.000, cách cộng 1 theo Phipson và Smyth 2010 [chưa kiểm]) và khối 6 năm (đủ 120 cách). p đoạn liền: gán cho mẫu một đoạn 30 năm liền khác trong 1981–2024, xuôi hoặc ngược (29 đoạn); các đoạn chồng nhau gần hết nên chỉ mô tả. p khối khi thêm xu hướng thẳng của từng bang và xu hướng đó × FarmShare.

### Chọn độ dài khối (`chon_khoi.py`, `so_gia.py`)

Mô phỏng Monte Carlo, chạy trước khi đọc bất cứ cột kết quả nào.

1. **Đo nhiệt thật 1981–2024.** Trừ trung bình của hạt, rồi tách ba phần: trung bình cả nước; trung bình vùng trừ cả nước; phần riêng của hạt. Với mỗi phần: độ lệch chuẩn, và tương quan giữa hai năm liền nhau có bù phần lệch do chuỗi ngắn. Khoảng 95% bằng lấy mẫu lại theo khối 4 năm (moving block bootstrap [chưa kiểm]). Phần riêng của hạt giảm dần theo exp(−km / L); L chọn sao cho tương quan theo khoảng cách, sau khi trừ trung bình vùng, gần số đo nhất.
2. **Nhiệt giả** của hạt c = trung bình thật + độ lệch chuẩn thật × tổng ba phần giả, mỗi phần tự hồi quy bậc một với quán tính đo được.
3. **Sai số giả** của ngân hàng i năm t = 0,87·u_it + 0,5·e_it + (1/3)·v_rt + κ·w_rt·FS10_i. u, v, w tự hồi quy bậc một với hệ số ρ; e là nhiễu từng năm; r là vùng. ρ ∈ {0; 0,3; 0,5; 0,7}, κ ∈ {0,05; 0,30}. Không có tác động nào của nhiệt.
4. Khung (khoá dòng, mạng tiền gửi, FarmShare, C̃, mưa) là khung thật, đủ mọi ngân hàng của mẫu C.
5. Cắt đuôi, chạy đúng mô hình C, tính p cho khối 1, 2, 3, 5, 6 năm.
6. 2.000 nền nhiệt độc lập; mỗi nền cho mỗi ô một bộ. Khoảng 95% theo Clopper–Pearson [chưa kiểm]. Khoảng còn cắt mốc 2,5% hay 7,5% thì tăng tới 8.000 nền.
7. **Quy tắc:** độ dài ngắn nhất có tỷ lệ p ≤ 0,05 trong 2,5–7,5% ở cả tám ô (ρ, κ), với quán tính của nhiệt ở mức đo được. Độ dài được khoá ở đây (`ck_quyet.json`), trước khi đọc cột kết quả nào. Ra khác 5 thì dùng độ dài đó. Không độ dài nào đạt thì giữ 5 năm, ghi `dat` = false; báo cáo in p kèm tỷ lệ báo nhầm và ghi p chưa đủ tin cậy, không gọi là có ý nghĩa thống kê. Mốc không nới.
8. Sau khi khoá, đo báo nhầm của hai phép kèm theo ở đúng độ dài đó: phép kiểm trên mẫu ngắn của tổn thất cộng dồn, và phép kiểm mức chênh hai nửa.

In thêm: quán tính của nhiệt ở đầu trên của khoảng; trường hợp có tác động chung β1 ≠ 0. Mốc 2,5–7,5% theo Bradley (1978) [chưa kiểm: mới xem trang dẫn lại].

Số 5 có trước, quy tắc viết sau; xem `PLAN.md`, mục 3.

## 4. Các phép

**Phép 1.** Bốn cột: nhiệt thô; A, trừ trung bình hạt, cùng dòng; B, chỉ dòng có số ngô–đậu tương; C, thêm ngô–đậu tương, cùng dòng với B. Mô hình C chạy thêm với hai mức “đủ số ngô–đậu tương” khác.

**Phép 6: log tỷ số.** Khi A và O dương ở cả hai năm: Δlog(s/(1−s)) = Δlog A − Δlog O. Ba hồi quy cùng dòng, cùng vế phải, không cắt đuôi; hệ số thứ nhất phải bằng hiệu hai hệ số sau, tới 10⁻¹⁰. Lý do: mọi ngân hàng cùng giảm A một tỷ lệ g thì tỷ trọng giảm khoảng s(1 − s)·g, nhiều hơn khi s lớn hơn (với s dưới một nửa), dù không ai phản ứng mạnh hơn ai. Log tỷ số thì giảm như nhau. ΔSHR chạy lại trên đúng các dòng đó. Bản nhạy bỏ dòng có |Δlog A| hoặc |Δlog O| trên phân vị 99.

**Phép 7: vùng × năm × FarmShare.** Thay các biến năm × FarmShare bằng vùng × năm × FarmShare, cùng dòng, cùng mức cắt. Làm cho A, C và log tỷ số. In phần độ chính xác còn lại so với mô hình chính, và số vùng–năm có từ 5 ngân hàng quanh cả hai mức FarmShare 0% và 25% (± 2,5 điểm %).

**Phép 8: độ bền.**

1. Hai nửa 1995–2009 và 2010–2024: hai hồi quy riêng, cùng nền 1991–1993, chỉ các ngân hàng có mặt ở cả hai nửa, cùng mức cắt và thang. In hai hệ số và mức chênh; không in p cho từng nửa.
2. p của mức chênh: ước lượng một bộ hệ số nhiệt chung cho hai nửa (gộp X'MX và X'My), trừ phần do nhiệt khỏi kết quả, rồi xếp lại sáu khối trên cả 30 năm. Thống kê là hiệu hai hệ số; 720 cách. Tỷ lệ báo nhầm đo ở bước chọn khối khi hai nửa cùng bằng 0 và cùng bằng nhau, khác 0. Ra ngoài 2,5–7,5% thì không in p.
3. Nền đo lại 2006–2008 cho nửa sau, và nền 1997–1999 cho 2001–2024: chỉ hệ số, trên đúng các dòng có đủ hai nền.
4. Bỏ lần lượt từng năm: 30 hồi quy, giữ mức cắt và thang của mô hình chính.

**Phép 9: báo nhầm của sai số chuẩn thông thường, và tổn thất.**

1. Hai thiết kế: “phổ biến” (kết quả trên H, hiệu ứng ngân hàng và năm, mưa, ba biến năm t − 1); và mô hình C.
2. Ba kết quả: ΔSHR; nợ xấu toàn ngân hàng; nợ xấu vay nông nghiệp, điểm cơ bản. Kết quả thứ ba là phụ, vì bộ cột FDIC dùng để tính đổi ở 2000/2001. In kèm số dòng theo năm và bộ cột, và bản chỉ giữ dòng có vay sản xuất nông nghiệp năm t − 1 trên 5% tổng dư nợ.
3. Trừ phần do nhiệt thật ước lượng được khỏi kết quả. Gán lại nhiệt theo 719 cách xếp khối khác cách thật.
4. Mỗi cách tính t với bốn sai số: cụm ngân hàng, cụm hạt trụ sở, cụm bang, hai chiều ngân hàng và năm (Cameron, Gelbach và Miller [chưa kiểm]). Hệ số nhỏ mẫu G/(G − 1), bậc tự do G − 1; hai chiều lấy số cụm nhỏ hơn.
5. Tỷ lệ |t| vượt ngưỡng 5% là tỷ lệ báo nhầm. Đúng ra phải quanh 5%.
6. Tổn thất ròng cộng dồn 1 tới 6 năm: cộng tỷ lệ tổn thất trên dư nợ đầu năm của từng năm. Cả đường trên cùng một tập ngân hàng–năm 1995–2019 có đủ sáu năm (mùa hè 2019 cộng 2019–2024); năm khối, 120 cách. Độ dài khối khác 5 thì dùng 24 mùa hè 1996–2019. Tổn thất cùng năm chạy thêm trên 1995–2024. “Đã loại trừ”: đầu trên của khoảng 90%, tính cho ngân hàng FarmShare 25%, chia cho tổn thất trung bình một năm của ngân hàng FarmShare 15–35%.

**Phép 4: bang × năm.** Thay vùng × năm bằng bang × năm, cùng dòng. Bang–năm chỉ có một ngân hàng thì dòng đó không đóng góp; các ô đó được đếm.

**Phép 3: đối chứng do phép chia.**

1. Hồi quy tốc độ tăng dư nợ trên **một** số hạng H, cùng hiệu ứng cố định và biến kiểm soát. Được mức phản ứng chung b và khoảng 90%.
2. Với mỗi dòng: 1 + g = exp(b·H / 100).
3. Tỷ trọng mới = s(1+g) / [s(1+g) + (1−s)(1+n)], với s là tỷ trọng thật ở t − 1. n = 0, hoặc n là trung vị tốc độ tăng vay khác của năm đó.
4. Đưa ΔSHR dựng lại qua đúng mô hình.
5. Dải là từ nhỏ nhất tới lớn nhất của 12 bản (ba giá trị b × hai giá trị n × có hay không cắt đuôi).

**Phép 5: báo nhầm khi có tác động chung.** Vế phải, kể cả nhiệt, là của lần chạy; chỉ kết quả là giả, β2 = 0.

- Thang tỷ trọng: ΔSHR = β1·H + sai số, β1 ∈ {0; −0,06; −0,12; −0,24} điểm % cho +1°C.
- Thang tỷ lệ: mọi ngân hàng giảm A theo {0; 0,33; 0,66; 1,32}% cho +1°C, rồi mới tính ΔSHR và log tỷ số trên tỷ trọng đầu năm thật. Ở ΔSHR đây là tỷ lệ ra p ≤ 0,05 chỉ vì phép chia. Ở log tỷ số đây là tỷ lệ báo nhầm.
- Sai số giả như bước chọn khối, với (ρ; κ) = (0,3; 0,05) và (0,7; 0,30). Độ lệch chuẩn giả định: ΔSHR 1,5 và 4 điểm %; Δlog A và Δlog O (8; 5)% và (25; 12)%. Các số này quét một dải, không đo từ kết quả.
- 2.000 bộ mỗi thiết lập; p khối đủ 720 cách, p tráo từng năm 999 lượt.

**Phép 2: đo nền lúc khác.** (a) Tương quan thứ hạng Spearman giữa FarmShare và tỷ trọng năm t − 2, từng năm. (b) FarmShare thay bằng trung bình t − 4 đến t − 2; thêm chính biến đó và tích với ngô–đậu tương làm biến kiểm soát. (c) Nền 1992–1994: phần do nền chồng lên kết quả của năm 1995 là hiệu của hai hiệu.

**Đối chứng.** Mỗi bản đổi một điều, cùng dòng: trừ trung bình 1995–2024; thêm log tài sản, thanh khoản, dư nợ/tài sản năm t − 1; mưa chia cho độ lệch chuẩn 1981–1994; thước nóng tự học của r12 (chỉ dùng khi `H_29` của r12 tỷ lệ đúng với nhiệt của r18; hai thước so ở cùng đơn vị +1°C của r12, tức hệ số 29°C chia cho hệ số nhân giữa hai cách tính +1°C).

Thêm ba cách khác đo tỷ trọng ngô–đậu tương, chỉ ở mô hình C: chia đều diện tích của nhóm gộp cho các hạt trong khu; đầu thấp và đầu cao khi có cây khác bị giấu (định nghĩa ở `PHUONG_PHAP.md` của r18). Mỗi cách chạy trên đúng các dòng của mô hình chính, và trên mẫu riêng gồm mọi dòng có ít nhất nửa tiền gửi ở hạt đo được theo cách đó. C̃ và C̄ tính lại theo cách đo mới.

**Việc nhỏ.** So nhóm giữ và nhóm mất khi đòi số ngô–đậu tương. Biến thiên nhiệt còn lại sau khi thêm xu hướng bang.

## 5. Ngưỡng và cách đọc: đặt lúc nào

| Quy tắc | Đặt khi nào |
|---|---|
| Cắt đuôi 1%/99% | từ r9 trở về trước |
| Mẫu 1995–2024, C là mô hình chính, 29°C là thước chính | sau khi thấy kết quả hai mẫu cũ, trước lần chạy trên bảng 30 năm |
| Khối 5 năm | như trên; có trước quy tắc chọn, sau một lần thử nhanh trên chuỗi giả |
| Quy tắc 2,5–7,5%, lưới ρ và κ | như trên; chỉ dựa vào dữ liệu giả và số đo của nhiệt |
| Cách xử lý khi ra khác 5 hoặc không độ dài nào đạt | 24/12/2026, 02:42, trước mọi lần chạy số thật |
| “Mất”, “còn”, “chưa đủ dữ liệu để nói”; cách đọc phép 3, 6, 8 | như trên |
| Khoảng 90% bằng cách đảo phép kiểm | như trên; sau khi thử hai cách trên dữ liệu giả |
| Số bộ mô phỏng | chọn theo sai số mô phỏng, lý do ở `code/tham_so.py` |

Nội dung từng quy tắc: `PLAN.md`, mục 3 và 5.

## 6. Tệp, lệnh, hạt giống

Mọi số do một lệnh tạo ra: `bash chay.sh`.

| Số | Tệp code | Tệp kết quả | Hạt giống |
|---|---|---|---|
| Chọn khối, quán tính của nhiệt | `chon_khoi.py`, `so_gia.py` | `ck_*` (độ dài đã khoá: `ck_quyet.json`), `chon_khoi.json` | [20261225, mức quán tính nhiệt, nền]; khoảng của quán tính: [20261115, 101] |
| Bảng kiểm rò rỉ | `ro_ri.py` | `ro_ri.csv` | không dùng cho kết quả |
| Cổng, số dòng | `b1_cong.py` | `cong_*.csv`, `dong_vao_mau.csv` | không dùng, trừ vài lượt tráo thử |
| Phép 1, 6, 7, 8, 4, 3, 2, đối chứng | `phep1.py` …, `doi_chung.py` | `p1_*` …, `dc_*` | khối 5 và 6 năm: không dùng; khối 1 năm: [20261115, 16, 30, 0]; khối 2 và 3 năm: thêm độ dài khối |
| Phép 9 | `phep9.py` | `p9_*.csv` | như trên, nhánh 9 |
| Phép 5 | `phep5.py` | `p5_*.csv` | [20261223, kiểu sai số, thang, khối]; tráo từng năm: nhánh 5 |
| Đối chiếu với r14 | `xuat_r14.py` | `giao.csv`, `mh_rieng.csv` | không dùng |

Phiên bản Python và thư viện, mã băm của code và của từng tệp đầu vào: `lan_chay.json`.

## 7. Hạn chế

- Thiết kế đặt sau khi đã thấy kết quả của hai mẫu cũ, và 30 năm mới gồm chính các năm đó. p ở đây không có ý nghĩa như p của một kế hoạch lập trước.
- Ngưỡng 29°C lấy từ một bài dùng năng suất tới 2005, trùng năm với mẫu. Đó là năng suất mùa màng, không phải số liệu ngân hàng.
- Chỉ có sáu khối. p khối không thể nhỏ hơn 1/720; ở 25 mùa hè không nhỏ hơn 1/120.
- Xếp khối giữ được sự giống nhau trong khối, không giữ được giữa hai khối. Nó cũng coi các khối đổi chỗ được cho nhau: số ngân hàng giảm dần qua 30 năm và xu hướng dài của cả thời tiết lẫn vay nông nghiệp làm giả định này yếu đi. Vì vậy có bước mô phỏng trên khung thật và bản thêm xu hướng bang.
- Quán tính của sai số và cỡ cú sốc trong mô phỏng là giả định, quét một dải. Mức thật có thể nằm ngoài dải.
- Nền 1991–1993 đã cũ ở cuối mẫu. Phép 2 đo mức cũ đi, không sửa được nó.
- Luật bảo hiểm giữ một khung từ 1995 nhưng mức trợ giá đổi trong kỳ. Phép 8 cho thấy hai nửa, không tách được nguyên nhân.
- Phép 6 bỏ ngân hàng không có vay nông nghiệp ở một trong hai năm.
- Phép 7 trừ luôn phần tác động thật nằm ở cấp vùng. Độ chính xác giảm.
- Phép 3 giả định mọi ngân hàng cùng một phản ứng theo tỷ lệ, ước lượng trên ngân hàng có dư nợ dương.
- Phép 9: tỷ lệ báo nhầm là của một bộ kết quả duy nhất. Tổn thất cộng dồn chỉ tính được cho ngân hàng còn tồn tại đủ sáu năm.
- Hạt không có số USDA là không biết, không phải không trồng.
- Không phép nào tách được nông dân bớt vay với ngân hàng bớt cho vay. “Không rõ” không có nghĩa là “không có tác động”.
