# Phương pháp của gói r15 (để viết phần Methods)

<!-- Người A: đầu -->
## Phần dữ liệu (người A viết 23/12/2026, theo đúng code `0_` đến `3_`)

Phần này không có số nào từ lần thử. Mọi số cần trích (cỡ mẫu từng bước lọc, số hạt không ghép được, số dòng trùng …) lấy từ các tệp trong `tam/` của lần chạy trên dữ liệu thật; tên tệp ghi ở từng mục. Phần dữ liệu không dùng số ngẫu nhiên nên không có hạt giống.

**Về nguồn.** "JIO" là Jaromczyk, Ifft & Ortiz-Bobea, bản 24/7/2026: đã mở bản chữ rút từ PDF, đối chiếu tr. 12–18 và Bảng 1, 2, 3. "VW" là Vollmar & Wening 2024: phần này dựa vào `THIET_KE.md`, người viết chưa mở lại bài (**chưa kiểm**). Các bài khác nêu dưới đây được dẫn lại từ JIO, **chưa kiểm** bản gốc.

### A1. Bảng ngân hàng × năm cho VW — `1_ngan_hang.py vw`
- **Đầu vào:** báo cáo tài chính quý của FDIC, 2000–2021, mọi tổ chức có bảo hiểm, kể cả ngân hàng tiết kiệm. Khoá: số CERT.
- **Bước 1.** Đọc đủ các phần của từng quý. Bỏ dòng trùng y hệt. Dừng nếu cùng CERT mà số khác nhau, hoặc nếu số dòng khác tổng do FDIC báo.
- **Bước 2.** Lấy số cuối năm từ báo cáo quý 4. Hạt trụ sở = mã bang (từ `STALP`) ghép `CNTYNUM`. `STCNTY` trả tên hạt nên không dùng.
- **Bước 3.** Nợ xấu, nghìn USD: (a) `NCLNLS`, tức quá hạn từ 90 ngày cộng ngừng tính lãi; (b) = (a) + `ORE`; (c) = (b) + `P3LNLS`; thêm (d) = (a) + `P3LNLS` và (f) = `NPERF`. Mỗi cách có số quý 4 và trung bình bốn quý. Trung bình chỉ tính khi đủ bốn quý.
- **Bước 4.** Vốn cấp 1 = `RBCT1J`, tài sản có rủi ro = `RWAJ`. Ngân hàng chọn chuẩn vốn đơn giản từ 2020 có `RWAJ` = 0: coi là trống. Giữ thêm hai tỷ lệ do FDIC tính, `RBC1RWAJ` (trống ở các dòng này) và `IDT1RWAJR` (bằng 0 ở các dòng này).
- **Bước 5.** Cờ ngân hàng cộng đồng: `CB` ở quý 4 của năm t.
- **Kết quả:** `vw_nam`; số dòng sau từng bước lọc ở `dem_hang.csv`; tên chính thức của mọi mã FDIC ở `ma_fdic.csv`.

### A2. Biến vĩ mô — `1_ngan_hang.py vw`
- **GDP hạt:** 100 × (GDP thực năm t / năm t−1 − 1), mọi ngành, bảng CAGDP1 hoặc CAGDP9 của BEA. Dòng số liệu được chọn bằng lời mô tả "chained dollars", không bằng số thứ tự.
- **Vùng gộp của BEA:** BEA gộp một số thành phố độc lập của Virginia vào hạt bên cạnh, và gộp Maui với Kalawao. Danh sách thành viên đọc từ tên vùng trong tệp. Mỗi hạt nhận tốc độ tăng của cả vùng.
- **Thất nghiệp hạt:** bảng LAUS theo năm của BLS. Tệp hiện nay ghi Connecticut theo 9 vùng quy hoạch mới. Tám hạt cũ được ghép lại: tổng số người thất nghiệp chia tổng lực lượng lao động của các vùng tương ứng.
- **Lạm phát:** % thay đổi của trung bình 12 tháng, CPI lõi và CPI chung.

### A3. Bảng ngân hàng × năm cho JIO — `1_ngan_hang.py jio`
- **Mẫu:** ngân hàng thương mại (lớp `N`, `NM`, `SM`) có trụ sở ở 48 bang và DC, 1990–2019.
- **Khoản vay:** `LNAG`, vay sản xuất nông nghiệp không bảo đảm bằng đất.
- **Nợ xấu một quý** = quá hạn từ 90 ngày + ngừng tính lãi. Dùng bộ cột thường (`P9AG` + `NAAG`) nếu có đủ cả hai, không thì bộ cột của ngân hàng nhỏ (`P9AGSM` + `NAAGSM`). Không có bộ nào đủ thì để trống, không đổi thành 0. Cột `nguon_qh` ghi bộ đã dùng.
- **Biến kết quả, bp** = 10.000 × (trung bình bốn quý của nợ xấu) / (trung bình bốn quý của dư nợ): tỷ số của hai trung bình, đúng lời văn JIO tr. 13. Chưa cắt đuôi ở bước này.
- **Thứ tự lọc:** từng có vay nông nghiệp trong 1990–2019 → đủ bốn quý → có báo quá hạn và ngừng tính lãi → vay nông nghiệp lớn hơn 0 → tỷ lệ vay nông nghiệp nước ngoài dưới ngưỡng. Số dòng mỗi bước ở `dem_hang.csv`.
- `dem_khong_nx.csv` đếm số dòng có nợ xấu bằng 0 theo năm, cỡ ngân hàng và tỷ trọng vay nông nghiệp.

### A4. Nhiệt và mưa theo hạt × năm — `2_nhiet.py noaa`
- **Đầu vào:** NOAA nClimGrid-Daily, trung bình hạt theo ngày: Tmin, Tmax, mưa, mọi năm có tệp.
- **Phương pháp:** nội suy hai nửa sóng sin trong ngày, đếm thời gian theo bậc 1°C, rồi tính độ–ngày. JIO tr. 14–15 dẫn Ortiz-Bobea (2021) và Schlenker & Roberts (2009) (**chưa kiểm** hai bản gốc).
- **Bước 1.** Nửa ngày đầu đi từ Tmin(t) lên Tmax(t), nửa sau từ Tmax(t) về Tmin(t+1): T(s) = đầu + (cuối − đầu) × (1 − cos(πs/48))/2, với s = 0, 1, …, 47. Mỗi ngày 96 điểm, cách nhau 15 phút.
- **Bước 2.** z_k = số ngày ở bậc (k, k+1], tức số điểm ở bậc đó chia 96.
- **Bước 3.** Độ–ngày từ h tới H = Σ z_k × (k − h + 1), k = h, …, H − 1 (công thức in ở JIO tr. 15). GDD: h = 10, H = 30. EDD: h = 30, H = 60.
- **Hai chỗ bảng giữ nhiều cách hiểu.** (i) Nhiệt trên 30°C góp 20 vào GDD (`gdd_`), hoặc góp 0 đúng như công thức in (`gdd_b_`). (ii) Công thức theo bậc tính dôi từ 0 đến 1 mỗi ngày so với cộng thẳng phần vượt ngưỡng; bản cộng thẳng là `gdd_lt_`, `edd_lt_`. Chọn cách nào là việc của bước 5, chỉ bằng thống kê mô tả.
- **+1°C:** cộng 1°C vào cả Tmin và Tmax của mọi ngày rồi tính lại từ đầu (cột `_p1`).
- **Mùa:** tháng 1–12 và tháng 3–11. **Số ngày nóng:** Tmax > 30 và > 29°C, cả năm và riêng tháng 3–11. Tác động +1°C của số ngày trên 30°C = (số ngày trên 29) − (số ngày trên 30).
- **Trường hợp riêng:** năm nhuận tính đủ 366 ngày; ngày 31/12 dùng Tmin ngày 1/1 năm sau, năm cuối không có thì dùng Tmin của chính ngày đó; ngày Tmax < Tmin giữ nguyên hai số và đếm; hạt–năm có ô thiếu thì để trống cả năm. Thành phố Lexington, Virginia không có trong tệp: lấy số của hạt Rockbridge bao quanh.

### A5. Số ngày nóng từ PRISM — `2_nhiet.py prism`
- **Đầu vào:** Tmax ngày theo hạt do nhóm dựng từ PRISM, 1981–2025.
- Đếm số ngày Tmax > 30 và > 29°C. Cột trên 30°C phải trùng bảng sẵn có của nhóm ở mọi hạt–năm, lệch một ô là dừng.
- Tám hạt cũ của Connecticut: lấy trung bình Tmax ngày của các vùng mới chiếm phần lớn hạt đó, rồi mới đếm ngày. Các dòng này có `ghep` = 1.

### A6. Trọng số theo mạng chi nhánh — `3_trong_so.py`
- **Đầu vào:** Summary of Deposits của FDIC, 1987–2019; GDP nông–lâm–ngư theo hạt, bảng CAGDP2 của BEA.
- **Chi nhánh:** loại 11, 12, 24 (đủ dịch vụ kiên cố, đủ dịch vụ trong cửa hàng, văn phòng cho vay), ở 48 bang và DC. Tên ba loại ở JIO tr. 13–14.
- **p** = số chi nhánh của ngân hàng i ở hạt c năm t / tổng số chi nhánh của ngân hàng đó năm t.
- **g** = GDP nông–lâm–ngư của hạt c / tổng của mọi hạt có chi nhánh ngân hàng i năm t. GDP là trung bình các năm có số trong 2001–2019, cố định theo thời gian.
- **Ba cách ghép:** wa = p·g / Σ p·g; wb = p·g; wc = (p + g)/2.
- **GDP bị che "(D)":** trung bình các năm có số. Hạt bị che cả giai đoạn nhận g = 0; mọi hạt của ngân hàng đều bị che thì dùng p cho cả ba cách.
- **Vùng gộp của BEA:** tính p, g và trọng số cho cả vùng, rồi chia cho từng hạt theo số chi nhánh.
- **Ngân hàng một hạt:** số hạt trung bình qua mọi năm có chi nhánh bằng đúng 1.
- **Connecticut:** bước này chỉ ghi cờ (`co_ct`, `tien_gui_ct`), nhận bằng mã bắt đầu bằng 09, trước mọi phép ghép và chuẩn hoá. Việc loại dòng làm ở bước so hai cách làm.

### A7. Cách kiểm và ngưỡng của phần dữ liệu
Các ngưỡng này là phép kiểm code, không phụ thuộc kết quả nào: đủ dòng so với tổng của FDIC; không trùng khoá; tên chính thức của mã FDIC phải chứa cụm đã ghi trong code; số ngày PRISM trùng tuyệt đối; tỷ lệ thất nghiệp tính lại lệch không quá 0,06 điểm % ở ít nhất 99% số hạt; không quá 1% chi nhánh trống loại. Không đạt thì dừng và in lý do. Đặt ngày 23/12/2026, sau khi nhóm đã thấy kết quả r9–r11, trước khi có hệ số nào của r15.
Các cách hiểu về mẫu (bốn quý đều có vay nông nghiệp, năm của trọng số, ngân hàng một hạt) được đề xuất sau khi đếm số dòng trên tệp thật ngày 23/12/2026 và so với số quan sát in trong hai bài; chưa nhìn hệ số nào của r15.

### A8. Hạn chế của phần dữ liệu
1. JIO tính nhiệt theo ô lưới PRISM 4 km, chỉ trên đất trồng trọt và đồng cỏ (NLCD 2016). Ở đây nội suy trên nhiệt trung bình của cả hạt, không có mặt nạ đất. Làm vậy san bớt chỗ nóng nhất trong hạt, nên EDD nhiều khả năng thấp hơn.
2. JIO không nêu tháng của mùa vụ ở đặc tả chính. Bảng 3 của họ dùng mùa riêng từng vùng như một đặc tả khác.
3. FDIC ghi 0 cho cả "không có nợ xấu" và có thể cả "không phải báo". Tệp không tách được hai trường hợp.
4. FDIC và BEA sửa số liệu cũ theo thời gian. Bản GDP đang dùng mới hơn bản mà VW có thể đã dùng.
5. Chi nhánh năm 1996 có nhiều dòng mang mã 13 thay cho 12, có vẻ do ghi mã khác năm trước và năm sau. Vẫn lọc đúng ba mã như bài.
6. Ghép tám hạt cũ của Connecticut từ vùng mới chỉ là gần đúng.
<!-- Người A: cuối -->

<!-- Người B: đầu -->
## Phần ước lượng (người B viết 23/12/2026, theo đúng code `4_` đến `7a_` và `loi.py`)

Phần này không có số nào từ lần thử. Mọi số cần trích lấy từ thư mục kết quả của lần chạy trên dữ liệu thật; tên tệp ghi ở từng mục.
**Thời điểm.** Mọi phép ở đây lập sau khi nhóm đã thấy kết quả r9, r9b, r10, r11, và trước khi có hệ số nào của r15 trên dữ liệu thật.
**Về nguồn.** Bài JIO: đã mở bản chữ rút từ PDF, đối chiếu Bảng 1, 2, 5, 8 và mục 5. Bài VW: số in lấy theo `THIET_KE.md`, người viết code chưa mở lại (**chưa kiểm**; phải so lại Bảng 3 và 4 trước khi trích). Các nguồn phương pháp khác ghi "chưa kiểm" ở chỗ nêu tên.

### B1. Chọn cách hiểu khi bài không nêu một chi tiết — `4_dung_VW.py`, `5_dung_JIO.py`
- **Đầu vào:** các bảng ở phần A. **Mẫu:** VW 2002–2021; JIO 1990–2019.
- **Bước 1.** Lập nhiều nhất 12 cách hiểu mỗi bài: đổi từng chi tiết một, rồi ghép các cách gần nhất. Với mỗi cách chỉ dựng mẫu và tính số quan sát, trung bình, độ lệch chuẩn.
- **Bước 2.** Mức A: số quan sát lệch không quá 2%, trung bình của nợ xấu và của biến nóng không quá 3%, độ lệch chuẩn không quá 5% so với số in trong bài.
- **Bước 3.** Chọn cách đầu tiên đạt mức A theo thứ tự đã ghi. Không cách nào đạt thì chọn cách có trung bình của (độ lệch tương đối / dung sai) nhỏ nhất; bằng nhau thì lấy cách đứng trước.
- **Bước 4.** Ghi lựa chọn, giờ, mã băm của mẫu và của code vào `CHON_VW.json` hoặc `CHON_JIO.json`. Chỉ sau đó code mới cho tính hệ số của biến nóng. Không cách nào đạt mức A thì chỉ mở hệ số của cách đã chọn.
- **Lý do:** chọn theo hệ số thì kết quả dựng lại sẽ giống bài gốc hoặc giống điều mong đợi vì cách chọn, không phải vì dữ liệu.
- **Ngưỡng** do nhóm đặt ngày 22/12/2026, không lấy từ bài nào.
- **Tệp:** `CACH_HIEU.csv`, `bang_mau_VW.csv`, `bang_mau_JIO.csv`.

### B2. Dựng lại VW — `4_dung_VW.py`
- **Mô hình:** NPL(b,t) = β·Nóng(c, t−1) + γ'X(b,t) + μ_b + δ_t + ε. Cột 1 chỉ có μ_b và thêm lạm phát. Cột 2 có cả μ_b và δ_t.
- **Biến:** NPL = 100 × tài sản không sinh lời năm t / dư nợ năm t−1. Nóng = số ngày Tmax > 30°C ở hạt trụ sở năm t−1, nguồn PRISM. X gồm ROA, an toàn vốn, NPL(t−1), tỷ lệ cho vay (t−1), tăng trưởng dư nợ, dự phòng (t−1), thay đổi GDP hạt, thất nghiệp hạt. Biến ngân hàng cắt đuôi ở 1% và 99%.
- **Ước lượng:** bình phương nhỏ nhất, khử hiệu ứng cố định bằng định lý Frisch–Waugh–Lovell: trừ trung bình từng ngân hàng rồi chiếu vuông góc lên phần còn lại của biến giả năm. Kết quả chính xác, không lặp.
- **Sai số:** cụm theo ngân hàng, nhân G/(G−1) × (n−1)/(n−K). K không đếm hiệu ứng ngân hàng.

### B3. Dựng lại JIO — `5_dung_JIO.py`
- **Mô hình:** d(i,t) = Σ_ℓ [β_G,ℓ GDD(i,t−ℓ) + β_E,ℓ EDD(i,t−ℓ) + θ_1,ℓ Mưa + θ_2,ℓ Mưa²] + α_i + s(t) + ε. d là nợ xấu vay sản xuất nông nghiệp, bp, cắt đuôi ở 0,5% và 99,5%.
- **s(t):** đường cong bậc ba tự nhiên có 4 hàm cơ sở, ba nút trong ở phân vị 25, 50, 75 của biến năm trong mẫu, hai nút ở biên (mặc định của `ns()` trong R). Báo thêm bản nút chia đều theo năm; khi chia giai đoạn thì thêm bản giữ nút của 1990–2019. Không có hiệu ứng năm, đúng như bài.
- **Sai số:** cụm hai chiều theo ngân hàng và năm: V = V_ngân hàng + V_năm − V_ô, phân phối t với số cụm nhỏ nhất trừ 1 bậc tự do (Cameron, Gelbach & Miller 2011, **chưa kiểm**). Ma trận có trị riêng âm thì đưa trị đó về 0.
- **Tác động +1°C** = Σ_ℓ [β_G,ℓ ΔGDD_ℓ + β_E,ℓ ΔEDD_ℓ]. Δ là mức tăng trung bình trên đúng các dòng của hồi quy khi cộng 1°C vào Tmin và Tmax mọi ngày. Sai số theo phương pháp delta, coi Δ là số cho sẵn. Luôn báo riêng phần từ GDD và phần từ EDD.
- **Chín hồi quy trên năm gốc:** ngân hàng một hạt (làm trước, vì không phụ thuộc cách ghép trọng số); Bảng 2 cột 1 đến 6; Bảng 8 cột 2 và 3. Cột 2 (chỉ t−1) và cột 5 (t−1 và t−2) là hai đích ngang hàng. Sau cùng tính cột 2 và cột 5 trên 2002–2019.

### B4. Nhãn mức tái lập
- **B:** mẫu khớp, hệ số trong khoảng số gốc ± nửa sai số chuẩn gốc (các khoảng đã làm tròn ghi ở mục 4 của `THIET_KE.md`), sai số chuẩn lệch không quá 20%. VW thêm: NPL(t−1) trong ±0,02 và ROA trong ±0,03.
- **C:** mẫu khớp, cùng dấu, lệch không quá một sai số chuẩn gốc. **D:** còn lại.
- **Câu đọc cạnh nhãn** đặt khoảng 95% của số dựng lại cạnh 0 và số gốc. Khoảng chứa 0, không chứa số gốc thì chỉ gọi là "mất" khi hệ số chưa sang phía bên kia số 0.
- **Số gốc** hiện do máy chép từ PDF hoặc từ trang tạp chí, chưa có người nhìn lại; bảng ghi "máy chép, chưa kiểm".
- Nhãn chỉ mô tả, không quyết định bước nào được chạy. Nhãn dưới B hoặc trái dấu thì phần so sánh gọi là "hai đặc tả mô phỏng trên dữ liệu chung". Bảng: `muc_tai_lap.csv`.

### B5. Tráo năm thời tiết và đoạn năm liền — `6_trao_nam.py`
- **Phép kiểm hoán vị theo năm.** Giữ nguyên ngân hàng và biến kiểm soát. Mỗi lượt lấy đều một hoán vị π từ mọi hoán vị của các năm, kể cả hoán vị giữ nguyên. Năm t nhận cả bản đồ thời tiết của năm π. VW: tráo trên 2001–2020 (năm của cú sốc). JIO: trễ ℓ lấy bản đồ π(t) − ℓ, trọng số chi nhánh giữ của năm thật.
- Mỗi lượt ước lượng lại hệ số và tính lại mức tăng khi +1°C trên thời tiết đã tráo.
- **p = (1 + số lượt có |thống kê| ≥ |thống kê thật|) / (1 + R)**, R = 1.000, hạt giống 20261222. Lấy từ mọi hoán vị thì phép kiểm đúng cỡ khi các năm đổi chỗ được cho nhau (Hemerik & Goeman 2018, **chưa kiểm**). Bắt mọi năm phải đổi chỗ thì không có bảo đảm đó; cách cũ ấy chỉ in cạnh để đối chiếu.
- **Hai giai đoạn của Bảng 8:** tráo độc lập trong từng giai đoạn; thống kê chính là hiệu hai giai đoạn.
- **Đoạn năm liền:** thay cả đoạn năm của mẫu bằng một đoạn năm khác, xuôi và ngược. Giữ được quán tính và xu hướng ấm lên. Các đoạn chồng nhau nên p chỉ để tham khảo.
- **Khác quy tắc chung của bài:** bước này tráo từng năm, không tráo theo khối. Quy tắc khối của câu hỏi này chỉ đặt cho phần so D. Quán tính giữa các năm có thể làm phép tráo từng năm báo nhầm nhiều hơn 5%; phần mô phỏng đo mức đó.
- Bảng: `trao_nam.csv`.

### B6. So hai cách làm trên cùng thước đo — `7_duong_di.py`
- **Đại lượng:** θ_m(S, E) = tác động của +1°C ở năm t−1 lên cùng một loại nợ xấu, bp, năm kết quả 2002–2019. Hệ số ước lượng trên tập S. **Mức tăng của biến nhiệt khi +1°C tính từ nhiệt ngày 1981–1994 của từng hạt** (trước mọi năm kết quả), gán cho ngân hàng theo đúng cách gán của từng cách làm, rồi lấy trung bình trên các dòng của tập E. Bản tính mức tăng trên chính các năm trong mẫu, như bài JIO làm, chạy cạnh làm đối chứng. m = V (cách của VW) hoặc J (cách của JIO).
- V: số ngày trên 30°C ở hạt trụ sở; hiệu ứng năm; tám biến kiểm soát, trong đó nợ xấu năm trước là chính loại nợ đang xét. J: GDD và EDD theo mạng chi nhánh; đường cong bốn thành phần; mưa bậc một và hai. Cả hai có hiệu ứng ngân hàng.
- **Hai loại nợ, tách riêng:** nợ xấu vay sản xuất nông nghiệp (chính) và nợ xấu toàn ngân hàng (lặp lại).
- **Nguồn nhiệt:** NOAA nClimGrid cho cả hai bên; chạy thêm bản phía V lấy số ngày nóng từ PRISM.
- **Loại Connecticut** ở mọi hồi quy của bước này: trụ sở ở đó, hoặc có chi nhánh hay tiền gửi ở đó trong năm của trọng số. Lý do: FDIC dùng 8 hạt cũ, bản đồ mới dùng 9 vùng quy hoạch. Danh sách ở `ct_loai.csv`.
- **Bốn hiệu, V trừ J.** S_V, S_J: mẫu riêng; I: phần chung.
  D0 = θ_V(S_V,S_V) − θ_J(S_J,S_J); D★ = θ_V(S_V,I) − θ_J(S_J,I); D1 = θ_V(I,I) − θ_J(I,I).
  D0 − D1 = (D0 − D★) + (D★ − D1): đổi tập tính +1°C, rồi ước lượng lại.
  |D0| − |D1| chỉ để mô tả, vì trị tuyệt đối không trơn ở 0.
- **Ba giả thuyết kiểm thẳng:** D0 = 0; D1 = 0 (chính); D0 − D1 = 0.
- **Cách (i), hồi quy gộp.** Đưa 2 hoặc 4 hồi quy vào một hệ, mỗi khối có hệ số và hiệu ứng riêng. Phương sai của hiệu tính trên tổng đóng góp của mọi khối theo cụm ngân hàng và cụm năm, nên có cả hiệp phương sai giữa các khối. t với 17 bậc tự do. Phương sai hai chiều âm thì lấy số lớn hơn của hai phương sai một chiều.
- **Cách (ii), tráo có ràng buộc theo khối năm liền.** 18 năm nóng 2001–2018 cắt thành 9 khối 2 năm hoặc 6 khối 3 năm; đổi chỗ các khối, giữ thứ tự năm trong khối. Khối 3 năm đếm đủ 720 cách xếp. Khối 2 năm lấy đều ngẫu nhiên từ 362.880 cách. Độ dài khối do bước hiệu chuẩn chọn (B7). Khối 6 năm (6 cách, p nhỏ nhất 1/6) và tráo từng năm chỉ in cạnh. Lý do dùng khối: nhiệt và nợ xấu của các năm liền nhau giống nhau, nên các năm lẻ không đổi chỗ được cho nhau. (1) Ước lượng cả hệ với đúng một ràng buộc: hiệu bằng d. (2) Trừ phần thời tiết theo nghiệm đó khỏi biến kết quả. (3) Tráo trên phần còn lại, mọi cách làm dùng chung một hoán vị, tính lại hệ số. Mức tăng tính từ 1981–1994 nên không đổi theo lượt; ở bản đối chứng thì tính lại mỗi lượt. (4) So |D − d| với phân phối tráo. Khoảng 95% gồm mọi d không bị bác bỏ, dò cách nhau 0,05 bp.
- **Chia hiệu theo bốn lựa chọn** (đo nhiệt, gán địa bàn, trừ yếu tố thời gian, biến kiểm soát): 2⁴ = 16 hồi quy trên cùng một tập khoá K. Phần của mỗi lựa chọn là trung bình qua 24 thứ tự đổi từ J sang V (giá trị Shapley; Shorrocks 2013, **chưa kiểm**). Bốn phần cộng lại đúng bằng V − J trên K. K nhỏ hơn I thì báo riêng phần do co mẫu.
- **Khoảng của từng phần:** trừ tác động ước lượng của chính từng hồi quy, tráo khối chung một hoán vị, lấy phân vị 2,5% và 97,5% rồi dời về giá trị ước lượng. Độ dài khối là khối đã chọn cho D1; không khối nào đạt thì dùng khối 3 năm.
- **Tách phần nhiệt** qua thước đo M (số ngày trên 30°C chỉ trong mùa của J): cửa sổ tháng = V − M, cách đo = M − J, cùng trọng số Shapley. Cách tách này đi theo một thứ tự. Mùa của J là cả năm thì M trùng V và phần cửa sổ bằng 0 theo cách dựng.
- **Bảng chính hay phụ lục:** các phần đóng góp chỉ vào bảng chính khi phép kiểm D1 đạt mốc báo nhầm và khoảng 95% của D1 không chứa 0. D★ và M luôn ở phụ lục. Quy tắc ghi trước khi có hệ số nào của bước này.
- **Cắt đuôi:** ngưỡng của biến kết quả tính một lần trên hợp của hai mẫu riêng (0,5% và 99,5% với vay nông nghiệp; 1% và 99% với toàn ngân hàng), giữ nguyên ở mọi hồi quy và mọi lượt tráo.
- **Kiểm rò rỉ trước kết quả:** chín dòng, hỏng một dòng là dừng (`kiem_ro_ri.csv`). Những chỗ cố ý theo bài gốc nên khác quy tắc chia dữ liệu của bài: `khac_quy_tac.csv`.
- Bảng: `duong_di.csv`, `duong_di_phu_luc.csv`, `duong_di.json`.

### B7. Hiệu chuẩn cách kiểm và độ dài khối trên dữ liệu giả — `7a_hieu_chuan.py`
- **Thứ tự:** chạy trước mọi bước mở kết quả ngân hàng. Bước này bị cấm đọc bảng số liệu; code tính lại một bộ khi không có bảng nào và đòi ra y hệt.
- **Vì sao cần:** chỉ có 18 năm, và cú sốc của nợ xấu có quán tính. Không cách nào chắc chắn báo nhầm đúng 5%.
- **Dữ liệu giả:** cỡ thật (3.100 hạt, 13.500 ngân hàng). Nhiệt có quán tính và xu hướng ấm lên khác nhau giữa các vùng. Cú sốc vùng và cú sốc cả nước của nợ xấu có quán tính 0,7 (mức giả định). Tham số nhiễu không lấy từ kết quả trong mẫu mà quét một dải, mỗi bộ rút riêng: độ lớn từng loại nhiễu từ 0,5 tới 2 lần mức gốc trong `gia_bang.py` (đều theo thang loga); quán tính riêng của nợ xấu 0,2–0,7; quán tính của nhiệt 0–0,5; xu hướng ấm 0,1–0,4°C mỗi thập kỷ.
- **Tác động cài vào** = a × (số ngày trên 30°C ở hạt trụ sở) + b × (GDD + EDD theo mạng chi nhánh). a, b được giải sao cho tác động dự báo của +1°C ở hai cách bằng nhau và bằng 5 bp. Giải bằng hiệu giữa hai lần chạy cùng nhiễu, có và không có tác động; 900 bộ thời tiết giả: 600 để giải, 300 để kiểm lại; phần lệch phải dưới 0,1 bp, không thì dừng. Hệ số bằng nhau chưa đủ, vì hai thước đo khác nhau. Với D0 − D1 dùng nghiệm của D1 = 0.
- **Hai tình huống:** hai tác động cùng bằng 0; cùng bằng 5 bp. 1.000 bộ. Khối 3 năm: đủ 719 cách khác cách thật; khối 2 năm: 499 cách.
- **Đạt** khi tỷ lệ báo nhầm nằm trong 2,5%–7,5% (tiêu chuẩn của Bradley 1978, **chưa kiểm**) ở cả hai tình huống và cả hai loại nợ.
- **Chọn độ dài khối:** khối ngắn nhất đạt. Không khối nào đạt thì cách (ii) không đạt.
- **Chọn giữa (i) và (ii):** một cách đạt thì dùng cách đó. Cả hai đạt thì dùng cách có D nhỏ nhất phát hiện được (công suất 80%, đã chỉnh cho báo nhầm đúng 5%) nhỏ hơn, tính trung bình hai loại nợ; chênh dưới 5% thì dùng (ii). Không cách nào đạt thì vẫn in p của cách (ii) với khối 3 năm, kèm tỷ lệ báo nhầm đo được và câu "p này chưa đủ tin cậy, không gọi là có ý nghĩa thống kê"; mọi câu đọc đổi thành không kết luận. Dùng khối dài hơn trong hai khối vì nó giữ nhiều quán tính hơn; đặt cố định trước, không nhìn tỷ lệ đo được.
- **Đo lại** trên 1.000 bộ mới với hạt giống khác. Báo nhầm ra ngoài mốc ở đây thì giữ cách đã chọn nhưng cũng ghi là chưa đủ tin cậy. Tỷ lệ in cạnh mỗi p là tỷ lệ của lượt đo lại này. Khoảng nào phủ giá trị thật ngoài 92,5%–97,5% thì không in.
- **Độ nhạy:** D nhỏ nhất phát hiện được với công suất 80%, nối thẳng trên lưới tám điểm, 300 bộ. Lưới tính bằng bội số của sai số cách (i) đo trong từng bộ. Khi viết kết quả, bội số được nhân với sai số của dữ liệu thật; sai số thật nằm ngoài dải 5%–95% đã thử thì báo cáo nói ra.
- **Chỉ để báo:** quán tính 0,5 và 0,85; tác động 15 bp; 200 bộ mỗi thiết lập. Khi chạy thật, quán tính của phần dư theo bang được so với cùng số đó ở ba mức quán tính trên dữ liệu giả.
- **Hạt giống:** bộ thứ i dùng GOC + i. GOC ở các việc giai, chon, luc, moi, nhay lần lượt là 1, 2, 3, 4, 5 triệu.
- **Thời điểm:** mốc 2,5–7,5%, quy tắc chọn giữa (i) và (ii), hai tình huống được ghi trong `SUA_DOI.md` trước lần hiệu chuẩn đầu tiên. Việc đổi từ tráo từng năm sang khối 2 và 3 năm ghi ngày 23–24/12/2026, SAU khi đã thấy vài lượt thử nhỏ của phép tráo từng năm trên dữ liệu giả; trước mọi hệ số của r15 trên dữ liệu thật. Quy tắc "vẫn in p kèm cảnh báo khi không cách nào đạt" ghi ngày 24/12/2026, cũng SAU các lượt thử đó và trước mọi hệ số trên dữ liệu thật; bản trước quy tắc này là không in p. Không gọi là "định trước".
- Bảng: thư mục `hieu_chuan/`.

### B8. Tệp, lệnh, hạt giống
| Số trong bài | Tệp | Lệnh | Hạt giống |
|---|---|---|---|
| dựng lại VW, JIO | `muc_tai_lap.csv`, `he_so.csv` | `4_dung_VW.py`, `5_dung_JIO.py` | không dùng số ngẫu nhiên |
| p tráo năm | `trao_nam.csv` | `6_trao_nam.py` | 20261222 |
| D0, D★, D1, phần đóng góp | `duong_di.csv` | `7_duong_di.py` | 20261222 |
| tỷ lệ báo nhầm của phép tráo năm ở bước 6 | `mo_phong_buoc6.csv` | `thu_uoc_luong.py … --chi=mo_phong`, do `chay.sh` gọi | bộ thứ i: 7.000.000 + i (độ phủ), 8.000.000 + i (báo nhầm), 9.000.000 + i (năm đổi chỗ được); bản đồ hạt và ngân hàng giả: 21 |
| tỷ lệ báo nhầm, độ phủ, độ nhạy | `hieu_chuan/*.csv` | `7a_hieu_chuan.py tat_ca` | 1.000.000 đến 5.200.199; tham số nhiễu của bộ mang hạt h: [h, 77] |

### B9. Hạn chế của phần ước lượng
1. Hai bài không nêu đủ chi tiết. Nhãn dưới B có thể chỉ do một chi tiết chưa biết.
2. Phép tráo đòi các khối năm đổi chỗ được cho nhau. Quán tính dài hơn khối và xu hướng làm điều này không đúng hẳn; mức sai được đo ở B7 nhưng chỉ trong thế giới giả đã dựng.
   Chỉ có 6 hoặc 9 khối, nên phép kiểm yếu; D nhỏ nhất bắt được cho biết yếu tới đâu.
3. Dữ liệu giả cộng thẳng tác động và cú sốc vào mức nợ xấu, nên có dòng nợ xấu âm. Dữ liệu thật có nhiều số 0 và lệch phải mạnh hơn.
4. +1°C là phép tính theo mô hình, giữ mọi biến khác. Mô hình có hiệu ứng năm chỉ dùng phần chênh lệch giữa các địa bàn, nên không đo tác động khi cả nước cùng ấm lên.
5. Kiểm soát ROA cùng năm có thể lấy mất một phần đường đi từ nóng tới nợ xấu. Giữ nguyên để đúng cách của VW.
6. Phần dựng lại và các biến kiểm soát của phần so D theo hai bài gốc, nên có chỗ dùng số trong mẫu (xem `khac_quy_tac.csv`).
7. Phần so sánh nói về hai cách làm trên dữ liệu của nhóm, 2002–2019, không có Connecticut. Không nói về hai bài gốc.
<!-- Người B: cuối -->

<!-- Người ghép: đầu -->
## Phần ghép (người ghép viết 24/12/2026, theo đúng `chay.sh`, `buoc.py`, `8_bao_cao.py`)

### C1. Một lần chạy — `bash chay.sh het`
- **Thứ tự:** kiểm mã băm của tài liệu và code → khoá đường dẫn đầu vào → kiểm đủ tệp gốc → tự kiểm code trên dữ liệu giả → chọn cách kiểm trên dữ liệu giả (B7) → dựng bảng (A1–A6) → chọn cách hiểu rồi mới hồi quy (B1–B4) → tráo năm (B5) → so hai cách làm (B6) → mô phỏng (C2) → báo cáo.
- **Lý do của thứ tự:** cách kiểm và độ dài khối được chọn khi chưa mở kết quả ngân hàng nào; cách hiểu được ghi xuống tệp khi chưa tính hệ số nóng nào.
- **Bảo đảm số trong báo cáo thuộc cùng một lần chạy:** mỗi bước ghi mã băm của code, bảng vào và tệp ra. Báo cáo chỉ nhận bước có mã băm còn khớp. Báo cáo do code viết từ các tệp csv, không gõ số bằng tay.

### C2. Mô phỏng phép tráo năm của bước 6 — `thu_uoc_luong.py --chi=mo_phong`
- **Câu hỏi:** sai số của hai bài, phép tráo năm và phép đoạn năm liền báo nhầm bao nhiêu khi thật ra không có tác động.
- **Dữ liệu giả:** 300 hạt, 1.200 ngân hàng (1.500 ở phần độ phủ), 200 bộ mỗi tình huống. Nhiệt có quán tính, trừ tình huống (4). Tình huống (2) và (3) có nhiệt 1951–2023 để làm phép đoạn năm liền.
- **Tình huống:** (1) tác động VW cài sẵn, nhiễu độc lập, và có thêm cú sốc vùng: đo độ phủ của khoảng 95% theo sai số của bài; (2) không có tác động; (3) không có tác động nhưng nhiệt và nợ xấu cùng có xu hướng; (4) không quán tính, không xu hướng: kiểm hai độ dài khối của phần D.
- **Mỗi bộ:** 399 lượt tráo. p tính như B5. Báo tỷ lệ p ≤ 0,05 kèm khoảng 95% của tỷ lệ.
- **Mốc:** mục 6 của `THIET_KE.md` (22/12/2026) ghi "khoảng 5%". Người viết code hiểu là: khoảng 95% của tỷ lệ đếm được có chứa 5%. Dòng nào không đạt vẫn in.
- **Hạn chế:** cỡ nhỏ hơn dữ liệu thật; 200 bộ chỉ thấy được lệch lớn.
<!-- Người ghép: cuối -->
