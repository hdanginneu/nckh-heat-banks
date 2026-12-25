# Phương pháp dựng bảng 1995–2024 (để viết phần Data và Methods)

Tệp này mô tả đúng những gì code làm. Không có số nào từ lần thử trên dữ liệu giả. Số cho bài lấy từ `BAO_CAO_r18.md` của lần chạy trên dữ liệu thật. Việc dùng AI hỗ trợ viết code được khai báo riêng trong bài. Nguồn ghi **chưa kiểm** là nguồn chưa mở ra đọc; phải mở trước khi trích.

## a. Tên phương pháp

1. **Gán thời tiết cho ngân hàng theo mạng chi nhánh.** Thời tiết của ngân hàng là trung bình thời tiết các hạt nơi có chi nhánh, trọng số là tiền gửi. Cách này giống kiểu gán "shift-share": phần của ngân hàng ở mỗi hạt đo trước, cú sốc của hạt đến sau (tài liệu về shift-share: **chưa kiểm**).
2. **Độ–ngày vượt ngưỡng** để đo nóng: cộng phần nhiệt độ cao nhất trong ngày vượt 29°C. Ngưỡng theo Schlenker và Roberts (2009) (**chưa kiểm** trong gói này; người trong nhóm phải mở bản gốc trước khi trích). Bài đó dùng năng suất tới 2005, trùng năm với mẫu, nhưng không dùng số liệu ngân hàng.
3. **Biến nền cố định**: đặc điểm ngân hàng đo ở ba báo cáo đầu, trước năm gốc của kết quả.
4. **Hằng số lấy từ trước mẫu**: mức thường của hạt, đơn vị +1°C, hằng số chuẩn hoá không dùng số nào từ năm 1995 trở đi.
5. **Bảng kiểm rò rỉ**: tính lại hằng số chỉ từ các năm được phép; thay số của các năm sau bằng số bịa rồi tính lại; và cố ý gài rò rỉ trên dữ liệu giả để thử chính phép kiểm.
6. **Đánh dấu cặp năm lệch** bằng trung vị và độ lệch tuyệt đối trung vị (Iglewicz và Hoaglin 1993, **chưa kiểm**).
7. **Lấy mẫu lại theo khối năm** (moving block bootstrap) cho khoảng 95% của quán tính (tài liệu gốc: **chưa kiểm**).

## b. Đầu vào, mẫu, năm

| Nguồn | Dùng để | Năm |
|---|---|---|
| FDIC, báo cáo tài chính cuối năm (API BankFind, tệp `financials`) | vay nông nghiệp, tổng dư nợ, tài sản, vốn, tiền mặt, chứng khoán, nợ xấu, xoá nợ, lớp tổ chức, cờ ngân hàng cộng đồng, trụ sở | 31/12 các năm 1990–2025 |
| FDIC, Summary of Deposits | tiền gửi từng chi nhánh theo hạt | 30/6 các năm 1994–2023 |
| PRISM, nhiệt độ cao nhất từng ngày, gộp theo hạt | độ–ngày trên 29°C, số ngày trên 30°C, ý nghĩa của +1°C | 1981–2025 |
| PRISM, mưa tháng, gộp theo hạt | mưa tháng 4–9 | 1981–2025 |
| USDA NASS, Quick Stats, khảo sát hằng năm cấp hạt | diện tích trồng | 1991–1993, 1997–1999, 2006–2008 |
| Cục Điều tra Dân số, bản đồ hạt 2024 | toạ độ hạt | 2024 |

| Khoảng năm | Dùng để |
|---|---|
| 1981–1994 | mức thường của hạt về nhiệt và mưa; đơn vị +1°C; năm nóng phân vị 90 |
| 1991–1993 | biến nền của ngân hàng; ngô–đậu tương |
| 1994 | năm gốc của thay đổi 1994→1995. Không nằm trong nền của ngân hàng có từ đầu mẫu |
| 1995–2024 | mẫu |
| 1981–2024 | quán tính của nhiệt, chỉ để chọn độ dài khối |
| 2025 | không phép nào của bài dùng số ngân hàng năm 2025. Tệp FDIC 2025 vẫn được đọc để kiểm đủ dòng; vay nông nghiệp 2025 bị xoá khỏi mọi bảng |

Đơn vị quan sát: ngân hàng × năm nóng t, t = 1995…2024. Mẫu gồm ngân hàng thương mại cộng đồng (theo báo cáo 31/12 năm t−1), trụ sở ở 48 bang hoặc DC, không có trụ sở hay tiền gửi ở Connecticut, có đủ ba báo cáo nền trước năm t−1. Số dòng ở từng bước: báo cáo, mục 1.

## c. Các bước

Ký hiệu: i ngân hàng, c hạt, t năm. A = vay sản xuất nông nghiệp (LNAG) + vay bảo đảm bằng đất nông nghiệp (LNREAG). TL = tổng dư nợ (LNLSGR). O = TL − A.

**Bước 1. Đọc báo cáo.** Bỏ dòng trùng y hệt. Hai dòng cùng ngân hàng, cùng năm mà số khác nhau thì dừng. Số dòng phải bằng số FDIC báo. Ô trống giữ là thiếu. A chỉ có khi cả hai cột có số.

**Bước 2. Biến nền.** Báo cáo dùng được = là ngân hàng thương mại, có A, tiền mặt, chứng khoán, TL > 0, tài sản > 0. Lấy năm q nhỏ nhất, q ≥ 1991, sao cho q, q+1, q+2 đều dùng được.
- FS_i = trung bình ba năm của A/TL.
- Quy mô = trung bình ba năm của [log tài sản − trung vị log tài sản của ngân hàng cộng đồng năm đó].
- Thanh khoản = trung bình ba năm của (CHBAL + SC)/ASSET. Vốn = trung bình ba năm của EQ/ASSET.
- Vĩ độ = vĩ độ hạt trụ sở ở báo cáo q+2, tra trong các hạt có nhiệt; trụ sở ngoài 48 bang hay trống mã hạt thì trống. Chọn trụ sở chứ không chọn chi nhánh vì đây chỉ là biến kiểm soát và cùng báo cáo với các biến nền khác.
- Dòng (i, t) được vào mẫu khi q + 2 < t − 1.
- Bản cho mẫu từ 2001: tìm từ 1997. Bản nửa sau 2010–2024: tìm từ 2006. Bản để so: tìm từ 1992.
- Đối chứng: FS_i,t(t−4…t−2) = trung bình A/TL ở 31/12 các năm t−4, t−3, t−2; trống khi thiếu một năm.

**Bước 3. Nhóm gốc và chuẩn hoá.** Nhóm gốc G₀ gồm ngân hàng có q = 1991 và đủ mọi điều kiện vào mẫu năm 1995 theo thông tin tới 31/12/1994: thương mại, cộng đồng, ở 48 bang hoặc DC, không dính Connecticut, có tiền gửi 30/6/1994 ghép được với hạt, có A và TL > 0 cuối 1994. Với mỗi biến nền x: z_i = (x_i − trung bình của x trong G₀)/độ lệch chuẩn của x trong G₀, áp cho mọi ngân hàng. Bản từ 2001 và bản nửa sau: thay 1991, 1995 bằng 1997, 2001 và 2006, 2010.

**Bước 4. Trọng số địa bàn.** D_ic(t−1) là tiền gửi của ngân hàng i ở hạt c ngày 30/6 năm t−1, theo mã hạt khai báo, sau khi đổi mười mã cũ. M là tập hạt có nhiệt và mưa.
- Connecticut nhận bằng hai chữ số đầu 09 của mã gốc, trước mọi phép chia: có tiền gửi ở đó là loại dòng.
- Phần không ghép được: m_it = 1 − Σ_{c∈M} D_ic / Σ_c D_ic. Mẫu số là mọi tiền gửi.
- Trọng số: w_ict = D_ic / Σ_{c∈M} D_ic với c ∈ M.

**Bước 5. Nhiệt, mưa.** T_cd là nhiệt độ cao nhất ngày d ở hạt c.
- G_ct = Σ_{d, tháng 4–9} max(T_cd − 29, 0). N_ct = số ngày trong cả năm có T_cd > 30.
- Mức thường: Ḡ_c = trung bình G_ct với t = 1981…1994. P_ct = tổng mưa tháng 4–9 (mm), P̄_c = trung bình 1981–1994.
- Mưa: R_ct = (P_ct − P̄_c)/100. Của ngân hàng: Σ_c w_ict R_ct và Σ_c w_ict R_ct². Bản đối chứng thay 100 bằng độ lệch chuẩn 1981–1994 của hạt.
- Nhiệt của ngân hàng: Σ_c w_ict (G_ct − Ḡ_c). Phép trừ và phép gán này làm ở gói r16 từ `W30.npz`, `G30.npz`.
- Ý nghĩa của +1°C: ΔG_ct = Σ_{d, tháng 4–9} [max(T_cd + 1 − 29, 0) − max(T_cd − 29, 0)]. u = trung bình 14 năm 1981–1994 của Σ_{i∈G₀} Ā_i Σ_c w_ic ΔG_ct / Σ_{i∈G₀} Ā_i, với Ā_i là A trung bình 1991–1993 và w_ic từ tiền gửi 30/6/1994. Hệ số hồi quy nhân với u thì đọc là "khi mọi ngày tháng 4–9 nóng thêm 1°C". Với N: thay ΔG bằng số ngày trong năm có 29 < T ≤ 30.
- Năm nóng phân vị 90: phân vị 90 có trọng số Ā_i của Σ_c w_ic (G_ct − Ḡ_c), trên i ∈ G₀ và t = 1981…1994.

**Bước 6. Ngô–đậu tương.** Với hạt c, năm y trong 1991–1993. ND_cy = diện tích trồng ngô + đậu tương; T_cy = tổng diện tích trồng có số của mọi cây nhóm FIELD CROPS, trừ cỏ khô.
- *Biết chắc một cây* = hạt có số riêng; hoặc hạt không có dòng, khu thống kê không có nhóm gộp, bang không có dòng gộp nhiều khu thay cho khu đó, và |tổng của khu − tổng các hạt có tên| không quá 100 mẫu Anh nhân (số hạt có tên + 1), tức mức làm tròn của USDA; hoặc USDA không lập ước tính cây đó ở bang. Phải biết chắc cả ngô và đậu tương.
- *Cây khác bị giấu.* V_cy = tổng, trên các cây khác mà hạt không có số riêng, của số lớn nhất hạt có thể có: số của nhóm gộp trong khu, hoặc của dòng gộp nhiều khu, hoặc phần chênh của sổ. Khi đó tỷ trọng thật nằm giữa C_thấp = ND/(T + V) và C_cao = ND/T.
- C_cy = (C_thấp + C_cao)/2 khi C_cao − C_thấp ≤ 0,10; quá thì để trống. Sai số nhiều nhất 0,05.
- Bang–năm mà các cây khác chỉ có số của cả bang chiếm quá 5% diện tích trồng của bang: để trống.
- C_c = trung bình các năm tính được.
- Để so: C_gộp chia đều nhóm gộp cho các hạt không có tên; và C_thấp, C_cao gán cho ngân hàng trên mọi hạt biết ngô và đậu tương.

 Ngân hàng: C0_i = Σ D_ic C_c / Σ D_ic trên các hạt có C, ở năm đầu của ngân hàng trong mẫu; `C0_chac` = tỷ phần tiền gửi ở các hạt đó. Bản từ 2001 dùng 1997–1999, bản nửa sau dùng 2006–2008.

**Bước 7. Biến kết quả và kiểm soát.**
- SHR = 100·A/TL; ΔSHR = SHR_t − SHR_{t−1}.
- ΔlogA, ΔlogO, và Δlog(A/O) = ΔlogA − ΔlogO, nhân 100. Trống khi A hoặc O không dương.
- Nợ xấu toàn ngân hàng = 10.000·NCLNLS_t/TL_{t−1}. Xoá nợ ròng = 10.000·NTLNLS_t/TL_{t−1}. Nợ xấu vay sản xuất nông nghiệp = 10.000·(quá hạn từ 90 ngày + ngừng tính lãi)_t/LNAG_{t−1}; dùng cặp cột P9AG, NAAG nếu có đủ, không thì cặp P9AGSM, NAAGSM. Cặp cột đổi hàng loạt ở 2000/2001 nên đây chỉ là kết quả phụ; cột `bo_cot_nn` ghi mỗi dòng dùng cặp nào.
- Kiểm soát của hồi quy chính: biến nền nhân năm. Chỉ ở bản đối chứng: log tài sản, (CHBAL + SC)/ASSET, TL/ASSET, EQ/ASSET ở t−1.

**Bước 8. Quán tính của nhiệt.** Không đọc số nào của ngân hàng, không đọc nhiệt 2025.
- X_ct = G_ct trừ trung bình của hạt trong 1981–2024, rồi trừ trung bình của vùng × năm.
- γ(k) = trung bình theo năm t của (1/n) Σ_c X_ct X_c,t−k, với k = 0…5, n là số hạt.
- Trừ trung bình T = 44 năm làm mọi γ(k) thấp đi một lượng V bằng phương sai của trung bình T năm. V giải từ V = (1/T)[(γ(0)+V) + 2 Σ_{k=1..5} (1 − k/T)(γ(k)+V)]. Tương quan trễ k = (γ(k)+V)/(γ(0)+V).
- Khoảng 95%: lấy có hoàn lại các khối 4 năm liền nhau (4 = T^(1/3), làm tròn), 11 khối; tính lại tương quan; 2.000 lần; hạt giống 18. Khoảng = điểm giữa ± t_{0,975; 10} × độ lệch chuẩn của 2.000 số × √(11/10). Các hạt cùng năm luôn đi cùng nhau.
- Giống nhau theo khoảng cách: tương quan qua 44 năm của X giữa hai hạt, trung bình theo khoảng cách tâm hạt. Độ dài L: giả sử phần riêng của hạt giống nhau theo exp(−km/L), tính xem sau khi trừ trung bình vùng thì tương quan ở từng khoảng cách phải là bao nhiêu, rồi chọn L khớp nhất với số đo ở các khoảng dưới 1.500 km.
- Gói r16 dùng các số này để dựng nhiệt giả và chọn độ dài khối khi tráo năm. Số 5 năm có trước quy tắc chọn; xem `PLAN.md` mục 6.

**Bước 9. Nền đã cũ tới đâu.** Với từng năm t: tương quan thứ hạng Spearman giữa FS_i và A/TL ở 31/12 năm t−2, trên các ngân hàng trong mẫu năm t.

## d. Cách kiểm và ngưỡng

| Kiểm | Ngưỡng | Đặt khi nào |
|---|---|---|
| Bảng kiểm rò rỉ | hỏng một dòng là dừng; so số tới sai số tương đối 10⁻⁹ (mưa 10⁻⁸) | 23–24/12/2026, trước khi dựng bảng thật |
| Gài rò rỉ trên dữ liệu giả | phải báo HỎNG đúng dòng ở mọi loại đã gài | như trên; chạy lại ở mỗi lần dựng bảng |
| Số dòng mỗi tệp bằng số FDIC báo | đúng bằng | trước khi dựng bảng |
| Dựng lại độ–ngày từ nhiệt độ ngày | lệch không quá 0,01 độ–ngày ở mọi hạt–năm; số ngày trên 30°C phải trùng | như cổng của gói r12 |
| Bảng dòng cộng khớp | đúng bằng, từng năm | trước khi dựng bảng |
| Luật của bảng | sai một là dừng | trước khi dựng bảng |
| Hai đầu của tỷ trọng ngô–đậu tương | cách nhau không quá 0,10; cây chỉ có số bang không quá 5% diện tích của bang | 24/12/2026, sau khi soi lại gói, trước khi dựng bảng thật. Mức 0,10 đặt trước khi đếm nó giữ bao nhiêu hạt; mức 5% đặt sau khi thấy tỷ phần loại cây này ở từng bang; không nhìn số ngân hàng nào |
| Cặp năm lệch xa | 3,5 lần MAD | trước khi có bảng thật; chỉ để nhìn |
| Trùng với bảng cũ | 0,1 điểm % | theo đặc tả; chỉ để tin rằng đọc đúng số |

Mọi quy tắc ở gói này đặt ngày 23 và 24/12/2026, **sau** khi nhóm đã thấy kết quả hồi quy của hai mẫu cũ, và **trước** khi bảng 30 năm được dựng từ dữ liệu thật.

## e. Tệp code sinh ra từng số

Lệnh: `bash chay.sh`. Khoảng 95% của quán tính dùng hạt giống 18 (`4_nong_mua.py`). Bộ giả để thử gài rò rỉ dùng hạt giống 7 (`gai_ro_ri.py`); số bịa trong bảng kiểm dùng hạt giống 4 (`ro_ri.py`). Mọi số khác không dùng số ngẫu nhiên.

| Số | Tệp code | Tệp kết quả |
|---|---|---|
| Đọc FDIC, tên chính thức của mã trường | `1_ngan_hang.py` | `muc_nam.parquet`, `kiem/ma_fdic.csv` |
| Biến nền, tỷ trọng ba năm gần | `2_nen.py` | `kiem/nen.csv`, các cột nền của `bang30.parquet` |
| Tiền gửi theo hạt, đổi mã | `3_dia_ban.py` | `kiem/doi_ma_hat.csv` |
| Nhiệt, mưa, quán tính | `4_nong_mua.py` | `G30.npz`, `hat.csv`, `quan_tinh_nong.json` |
| Mức thường của hạt, nhóm gốc, +1°C | `hang_so.py` | `hang_so_hat.csv`, `don_vi.json` |
| Ngô–đậu tương; cây khác bị giấu | `5_ngo_dau.py` | `ngo_dau_hat.csv`, `kiem/cay_bi_giau.csv` |
| Nợ xấu gộp, bộ cột nợ xấu vay nông nghiệp, số 0 hai phía mốc 5% | `7_kiem.py` | `kiem/2_dut_gay.csv`, `kiem/2_so_0_no_xau_nn.csv` |
| Bảng, trọng số, nền đo lại | `6_bang.py` | `bang30.parquet`, `W30.npz`, `nen_tu_2001.parquet`, `nen_nua_sau.parquet` |
| Bảng kiểm rò rỉ; mọi hằng số và năm dùng để tính | `ro_ri.py`, `gai_ro_ri.py`, `7_kiem.py` | `kiem/ro_ri.csv`, `kiem/gai_ro_ri.csv`, `hang_so.json` |
| Các phép kiểm khác | `7_kiem.py` | `kiem/` |
| Báo cáo | `8_bao_cao.py` | `BAO_CAO_r18.md`, `NGUON.json` |

## f. Hạn chế

1. Trọng số là tiền gửi, không phải tiền cho vay. Ngân hàng nhận tiền ở hạt này mà cho vay ở hạt khác thì nhiệt gán bị lệch.
2. Tệp chi nhánh ghi tiền gửi theo nơi ngân hàng khai. Một số ngân hàng có thể ghi dồn tiền gửi về trụ sở **[chưa kiểm]**.
3. Ngân hàng sáp nhập hay đóng cửa trong năm t không có kết quả của năm đó. Báo cáo đếm từng năm.
4. Mẫu chỉ gồm ngân hàng thương mại cộng đồng đã hoạt động ít nhất bốn năm. Không nói gì về ngân hàng lớn, tổ chức tiết kiệm, hay hệ thống tín dụng nông trại (Farm Credit System).
5. Biến nền 1991–1993 cũ dần theo thời gian. Bảng tương quan thứ hạng cho biết cũ tới đâu; bản dùng t−4 đến t−2 là đối chứng, nhưng bản đó có thể đã bị nóng các năm trước làm đổi.
6. Tỷ trọng ngô–đậu tương không có ở hạt mà USDA chỉ công bố trong nhóm gộp. USDA thường gộp các hạt trồng ít **[chưa kiểm]**, nên mẫu có biến này có thể thiên về vùng trồng nhiều. Hạt có cây khác nằm trong nhóm gộp thì C là điểm giữa của hai đầu, sai nhiều nhất 0,05; cách nhau xa hơn thì trống. USDA gộp nhiều hơn ở các năm sau, nên ba khoảng năm có số ở những hạt khác nhau: so C, C_9799, C_0608 với nhau phải so trên cùng các hạt. Danh sách cây USDA khảo sát dài ra theo thời gian, nên mẫu số cũng không hoàn toàn giống nhau.
7. Mức thường của hạt và +1°C tính từ 14 năm. Khí hậu ấm dần thì mùa hè cuối mẫu lệch dương nhiều hơn so với mức thường; hồi quy có hiệu ứng năm trừ phần chung của cả vùng.
8. Ngưỡng 29°C lấy từ nghiên cứu dùng năng suất tới 2005, trùng năm với mẫu, dù không dùng số ngân hàng.
9. Mức trợ giá bảo hiểm đổi trong kỳ, nhất là từ 2001 **[chưa kiểm]**. Vì vậy có bản từ 2001 và hai nửa mẫu.
10. Tệp FDIC là bản hiện hành. Số của năm cũ có thể gồm phần ngân hàng nộp sửa sau, và cờ ngân hàng cộng đồng của năm cũ có thể do FDIC đặt lại về sau **[chưa kiểm]**. Nếu vậy thì "thông tin của năm t−1" ở đây là thông tin về năm t−1 theo bản hiện hành, không chắc là đúng thứ người ta biết lúc đó.
11. Quy tắc chọn năm đặt sau khi đã thấy kết quả của hai mẫu cũ. Năm đầu 1995 trùng năm đầu của mẫu cũ.
12. Nợ xấu vay nông nghiệp đọc từ hai cặp cột khác nhau, và phần lớn ngân hàng dùng cặp thường chuyển sang cặp ngân hàng nhỏ đúng năm 2001. Số 0 ở cặp nhỏ có thể là "không phải khai" **[chưa kiểm]**. Vì vậy không kết luận nào dựa riêng vào biến này.
