# Ghi chú r15: chỗ phải tự hiểu thêm, chỗ đổi giao diện, điều thấy khi mở tệp thật

Tệp này do người viết code ghi. Người A = phần dữ liệu. Người B = phần ước lượng.

## 1. Điều thấy khi mở tệp thật (người A, 23/12/2026; chỉ đếm và xem cấu trúc)

**Báo cáo FDIC (128 quý, 1990–2021)**
- Mọi quý: gần như mọi ngân hàng thương mại có đúng một trong hai bộ cột quá hạn vay nông nghiệp. Không có dòng nào có cả hai. Không có thời điểm nào các ngân hàng nhỏ chuyển sang cột thường.
  - 1990–2000: khoảng 8–12% ngân hàng thương mại báo ở cột thường (`P9AG`, `NAAG`), còn lại ở cột "SM".
  - Từ quý 1/2001: chỉ còn khoảng 2% (ngân hàng có văn phòng nước ngoài) báo ở cột thường.
  - Quá hạn 30–89 ngày (`P3…`) chỉ có từ quý 1/2001, ở cả hai bộ cột.
  - Dòng không có cả hai bộ: 3 dòng trong 32 năm. Vậy "không phải báo" đã bị ghi thành 0 và không tách được khỏi 0 thật.
- `ROA` = 100 × `NETINC` / `ASSET5` ở quý 4, đúng ở mọi dòng. `RBC1RWAJ` = 100 × `RBCT1J` / `RWAJ`, đúng ở mọi dòng có số. `NCLNLS` = `P9LNLS` + `NALNLS`, đúng ở mọi dòng. `NPERF` = `P9ASSET` + `NAASSET` + `ORE`.
- Ngân hàng chọn chuẩn vốn đơn giản (1.903 dòng quý 4/2020, 1.758 dòng quý 4/2021): `RWAJ` = 0, `RBC1RWAJ` trống, `IDT1RWAJR` = 0.
- Mã hạt trụ sở dùng mã hiện nay. Connecticut vẫn là 8 hạt cũ. Mỗi năm 2001–2011 có một dòng ở Delaware trống số hạt.

**Chi nhánh**
- 1987–1993 (SAS): có loại chi nhánh. 1987 trùng một cặp CERT–BRNUM. Năm mã hạt cũ hoặc gõ sai, đã có bảng đổi trong `chung.py`.
- 1994–2019 (API): đủ dòng, không trùng. Riêng năm 1996 có 781 chi nhánh mang mã 13 và chỉ 62 mang mã 12; năm trước và năm sau thì ngược lại. Có vẻ năm đó chi nhánh trong cửa hàng được ghi mã 13. Vẫn lọc đúng ba mã 11, 12, 24 như bài; số chi nhánh bị bỏ dưới 1%.

**BEA** (`CAGDP2`): 63 hạt bị che số nông nghiệp suốt 2001–2019, 1.171 hạt có đủ 19 năm. Không có ô âm, 17 ô bằng 0. 23 vùng gộp ở Virginia và một ở Hawaii; tra được tên của mọi thành viên.

**Nhiệt NOAA**: 3.107 hạt; không có ô thiếu và không có ngày Tmax < Tmin ở bảy năm đã dò. Thiếu thành phố Lexington, Virginia. DC nằm dưới mã Maryland. Bảng mã bang của NOAA ghi ngược tên Indiana và Illinois; cột chữ cái thì đúng.

**Nhiệt PRISM của nhóm**: 3.109 hạt, Connecticut theo 9 vùng quy hoạch mới. Số ngày trên 30°C dựng lại từ Tmax ngày trùng bảng của nhóm ở 139.905/139.905 hạt–năm.

**Cỡ mẫu**: xem bảng trong `GIAO_DIEN.md`, mục "Người A thêm, 01:00".

**Thêm 23/12/2026, 11:10 (người A, chỉ đếm)**
- Lớp `NC` và `OI` luôn trống cờ `CB`. Lớp `OI` (chi nhánh có bảo hiểm của ngân hàng nước ngoài, 9–31 dòng một quý) còn trống quỹ dự phòng, lãi, vốn, tài sản có rủi ro. Vì trống `CB` nên lớp này không vào mẫu cộng đồng.
- Ngân hàng tiết kiệm (`SB`, `SL`) trống `LNAG` ở các quý đã dò của 1995 và 2008, có số ở quý 4/2020. Không ảnh hưởng JIO vì bài chỉ lấy ngân hàng thương mại.
- `CAGDP1` (bản 5/2/2026) có thêm 9 vùng quy hoạch mới của Connecticut, chỉ có số năm 2024. Tám hạt cũ có đủ số 2001–2023. Vậy GDP của VW ở Connecticut không bị mất.
- Hạt Broomfield, Colorado (08014) không có GDP năm 2001, nên thiếu tăng trưởng năm 2002.
- Kiểm lại toàn bộ tệp thật bằng các hàm đọc của `0_kiem_tep.py`: đủ tệp, đủ cột, đủ dòng; 3.215 tệp trùng mã băm lúc tải.

## 2. Chỗ người A phải tự hiểu thêm
Ghi ngay ở phần đầu của từng tệp `1_ngan_hang.py`, `2_nhiet.py`, `3_trong_so.py`, dưới dòng "Cách hiểu của người viết". Ba chỗ đáng chú ý nhất:
1. Hạt bị BEA che GDP nông nghiệp suốt 2001–2019 nhận g = 0, nên mất trọng số khi ngân hàng còn hạt khác có số. Bài không nêu cách xử lý. Số ngân hàng–năm bị ảnh hưởng được in ở `ghi_chu_du_lieu.csv`.
2. Vùng gộp của BEA ở Virginia: trọng số tính cho cả vùng rồi chia theo số chi nhánh.
3. Cách đếm theo bậc 1°C làm GDD cao hơn tích phân thật từ 0 đến 1 mỗi ngày. Bảng có cả hai bản.

**Thêm 23/12/2026, 19:20 (người A)**
- Chạy các hàm đọc trên mọi tệp thật, chỉ xem cấu trúc: 128 quý FDIC, 1.180.162 dòng, không trùng, mọi cột số đọc ra số; 33 năm chi nhánh, không trùng, không trống tiền gửi hay mã hạt; 2.628 tệp NOAA, mỗi tệp 3.107 hạt, không có ô thiếu, không có ngày Tmax < Tmin; 21 năm thất nghiệp, mỗi năm ghép được đủ 8 hạt cũ của Connecticut.
- Connecticut: trong cả 33 năm, mọi ngân hàng có chi nhánh ở đó đều có dòng trong `trong_so`. Vậy hai cờ `co_ct`, `tien_gui_ct` không bỏ sót ngân hàng nào vì thiếu trọng số.
- Đã mở bản chữ của bài JIO để đối chiếu tr. 12–18: công thức độ–ngày, ba loại chi nhánh, cách tính p và g, thứ tự lọc đều đúng như code. Bảng 3 (tr. 40) dùng mùa riêng cho từng vùng khí hậu như một đặc tả khác; nên đặc tả chính nhiều khả năng dùng một mùa chung cho mọi nơi [suy luận]. Lời văn vẫn không nêu tháng.
- Chưa có điểm nào của VÒNG 3 hay CHỐT CHÍN ĐIỂM thuộc phần dữ liệu mà không làm được. Một chỗ chữ và code khác nhau: đặc tả nói "tiền gửi trong trọng số", còn trọng số của r15 đếm chi nhánh; vì vậy có cả hai cờ (xem `GIAO_DIEN.md`).

<!-- Người B: đầu -->
## 3. Chỗ người B phải tự hiểu thêm (23/12/2026)
Hai bài và đặc tả không nói các điểm dưới đây. Mọi điểm quyết trước khi có số thật nào.

**Bước 4 và 5**
1. Dòng thử thứ nhất đổi định nghĩa nợ xấu, dòng sau đổi từng cái một trên nền đã chọn, dòng cuối ghép các cách gần nhất. "Gần nhất" đo bằng đúng thống kê mà cột "Phân xử bằng" của thiết kế chỉ định.
2. Mức A của JIO đòi cả GDD lẫn EDD, và đòi n cùng độ lệch chuẩn của năm hồi quy quyết nhãn.
3. Hồi quy nào có n lệch quá 2% hoặc độ lệch chuẩn lệch quá 5% so với cột của nó thì nhãn là D, lý do "mẫu chưa khớp". Hệ số vẫn được tính và in.
4. Nhãn của cả bài là nhãn thấp nhất trong các hồi quy quyết nhãn: VW cột 1 và 2; JIO một hạt, cột 2, cột 5, hai giai đoạn.
5. Sai số hai chiều của JIO: nhân G/(G−1) với G là số cụm nhỏ nhất, t với G−1 bậc tự do, như R `fixest`. Bài không nêu phần mềm. Bản "mỗi chiều một hệ số" in cạnh ở `he_so.csv`.
6. Lạm phát lõi hay chung ở cột 1 của VW: chọn theo độ lệch chuẩn. Cả hai đều được in.

**Bước 7**
7. Mỗi loại nợ có một biến kết quả chung cho mọi hồi quy. Ngưỡng cắt đuôi tính trên hợp của hai mẫu riêng.
8. Phần chung I = giao của hai mẫu riêng, bỏ dòng lẻ. D★ và D1 lấy trung bình mức tăng trên đúng I này.
9. Nợ xấu nông nghiệp chỉ có ở ngân hàng thương mại (`jio_nam`). Vì vậy với loại nợ này, mẫu riêng của cách VW không có ngân hàng tiết kiệm.
10. Dòng Connecticut: trụ sở nhìn theo `fips` và `stalp` của năm t; chi nhánh nhìn ở năm của trọng số dùng cho dòng đó. Dùng cả `co_ct` và `tien_gui_ct`.
11. Phần góp của 16 hồi quy ở hai bản chạy thêm (PRISM, nút chia đều) luôn ở phụ lục, kể cả khi D1 của bản đó khác 0.
12. Tách "cửa sổ tháng" và "cách đo" khi mùa là tháng 3–11: có số, không có khoảng, vì độ phủ của phép tách này chưa được đo. Bản PRISM không có M theo mùa, vì bảng PRISM chỉ đếm cả năm. Khi đó báo cáo ghi “không tách được”, không in số 0 (sửa ở P13).

**Hiệu chuẩn (7a)**
13. Chạy thẳng ở cỡ thật (3.100 hạt, 13.500 ngân hàng). Nhờ vậy bỏ được bước so cỡ thu nhỏ với cỡ thật.
14. "Nhiệt kiểu J" = GDD + EDD theo mạng chi nhánh, hai phần cùng hệ số.
15. **Giả thuyết D0 − D1 = 0 không giải riêng a, b, mà dùng nghiệm của D1 = 0.** SUA_DOI.md V6 bảo giải riêng. Không làm được: khi tác động như nhau ở mọi ngân hàng thì D0 − D1 gần bằng 0 với mọi a, b, nên phương trình đó gần như 0 = 0. Bản đầu giải thẳng đã cho a và b lớn, trái dấu nhau. Nghiệm của D1 = 0 vẫn phải qua mốc "lệch dưới 0,1 bp" cho D0 − D1. Đổi lúc 19:28 ngày 23/12, sau khi nhìn a và b của một lần thử 20 bộ. Lần thử đó cũng in tỷ lệ báo nhầm, nhưng lý do đổi là a và b, không phải các tỷ lệ này.
16. D0 − D1 = δ khác 0 (đo độ nhạy): cộng tác động riêng cho các dòng ngoài I, dấu dương ở dòng chỉ có trong mẫu VW, dấu âm ở dòng chỉ có trong mẫu JIO.
17. Chỉnh cỡ khi so độ nhạy: ngưỡng p là phân vị 5% của p ở việc `chon`, gộp hai tình huống.
18. Lưới D = 1,5; 2; 2,5; 3; 3,5; 4; 5; 7 lần độ lệch chuẩn của D khi không có tác động.
19. "Khoảng nào phủ ngoài mốc thì không in" áp cho từng loại nợ, và đòi đạt ở cả hai tình huống.

### Theo QUY TẮC BẢN 2 (người B, 24/12/2026, 02:20; quyết và ghi ở đây TRƯỚC khi chạy lại phép hiệu chuẩn nào)
20. **Khối của phép (ii).** 18 năm của biến nóng ở phần D là 2001–2018 (nóng ở t−1, kết quả ở 2002–2019), không phải 2002–2019 như chữ của quy tắc. Khối cắt từ 2001: 2 năm thì 9 khối, 3 năm thì 6 khối. Thứ tự năm trong khối giữ nguyên. Khối 3 năm đếm đủ 720 cách; khối 2 năm lấy đều ngẫu nhiên từ 362.880 cách.
21. **Chọn giữa 2 và 3 năm.** Quy tắc chỉ nói "bằng số giả, mốc 2,5–7,5%", không nói khi cả hai đạt. Lấy khối NGẮN NHẤT đạt, đúng quy tắc của gói r16. Chọn riêng cho từng phép kiểm, như mục 2c. Sau đó mới so (i) với (ii) theo mục 2c như cũ. Khối 6 năm và tráo từng năm chỉ in cạnh, không bao giờ được chọn.
22. **Khoảng của phần đóng góp** dùng độ dài khối đã chọn cho D1. Không độ dài nào đạt ở D1 thì dùng khối 3 năm. Mốc độ phủ 92,5–97,5% vẫn quyết có in hay không.
23. **Mức tăng +1°C của phần D** tính từ nhiệt ngày 1981–1994 của từng hạt (quy tắc R1, điểm 2), rồi lấy trung bình trên các dòng đang dùng. Vì vậy mức tăng không đổi theo lượt tráo. Bản cũ (mức tăng tính trên chính các năm trong mẫu, tính lại mỗi lượt như V1) thành bản đối chứng, in cạnh. Bước 4, 5, 6 dựng lại bài gốc nên giữ mức tăng trong mẫu như bài.
24. **Tham số nhiễu của dữ liệu giả.** Bản trước đặt một bộ số cố định, trong đó hệ số nợ xấu năm trước 0,42 trùng số in của bài VW, tức là từ kết quả trong mẫu. Nay mỗi bộ rút tham số từ một dải: độ lớn các loại nhiễu từ 0,5 tới 2 lần (đều theo thang loga); quán tính riêng của ngân hàng 0,2–0,7; quán tính của nhiệt 0–0,5; xu hướng ấm 0,1–0,4°C mỗi thập kỷ. Quán tính cú sốc vùng vẫn là 0,7 khi chọn, như mục 2c.
25. **D nhỏ nhất bắt được** đo bằng bội số của sai số cách (i) trong từng bộ, vì độ lớn nhiễu nay là một dải. Báo cáo nhân bội số đó với sai số của dữ liệu thật. Sai số thật nằm ngoài dải đã thử thì in ra.
26. **Thứ tự.** Hiệu chuẩn chạy trước bước 4, 5, 6 (quy tắc R2: trước mọi bước mở kết quả ngân hàng). Chạy dữ liệu thật mà chưa có hiệu chuẩn thì bước 4, 5, 6, 7 dừng.
27. **Thước 30°C và các biến kiểm soát t, t−1 ở phần D** giữ theo hai bài, vì D so hai cách làm của hai bài. Mọi chỗ khác quy tắc nằm trong `khac_quy_tac.csv`, do code ghi ra.
28. **Khoảng của phép (i)** vẫn là D ± t × sai số. Quy tắc R2 đòi khoảng dựng từ phép tráo khối, nhưng mục "Việc của r15" ghi rõ phép (i) giữ nguyên.

### Theo các điều người dùng chốt trong ngày 24/12 (người B, 24/12/2026, 15:20; ghi trước khi chạy lại phép hiệu chuẩn nào)
29. **Không cách nào đạt mốc báo nhầm.** Nhật ký chốt là vẫn in p, kèm tỷ lệ báo nhầm và câu cảnh báo, nhưng không nói in p của cách nào. Lấy cách (ii) với khối 3 năm, cố định. Lý do: khối dài hơn giữ nhiều quán tính hơn, đếm đủ được 720 cách, và đó cũng là khối dự phòng đã ghi ở điểm 22. Điều này thay câu "chưa kiểm được, không in p" ở mục 2c và V6 của `SUA_DOI.md`.
30. **Cách (i) đạt mà không khối nào đạt** thì dùng (i), như mục 2c. Câu cảnh báo chỉ in khi cả (i) lẫn hai khối đều không đạt, hoặc khi cách đã chọn ra ngoài mốc ở lượt đo lại.
31. **Lượt đo lại hỏng** thì giữ nguyên cách đã chọn, đánh dấu chưa đủ tin cậy. Không đổi sang cách khác, vì đổi lúc đó là chọn theo bộ dùng để kiểm.
32. **Khoảng 95%** vẫn theo mốc độ phủ 92,5–97,5%, kể cả khi p chưa đủ tin cậy: điều chốt mới chỉ nói về p. Phần đóng góp thì xuống phụ lục khi p của D1 chưa đủ tin cậy.
33. **Mọi p của D0, D1, D0 − D1** đều in kèm tỷ lệ báo nhầm của lượt đo lại, kể cả khi đạt.
34. **Câu đọc so với số gốc** (`loi.doc_so_goc`) dùng khoảng 95% theo sai số của chính cách làm trong bài. Nó chỉ tả vị trí. Nhãn B, C, D vẫn là số dùng để nói mức tái lập.
35. **Số bộ của việc giải a, b: 900 thay cho 300** (15:59). Lý do: mức tăng +1°C nay tính từ 1981–1994, nên phần lệch giữa các bộ thời tiết lớn hơn trước. Xem 130 bộ giả cỡ thật đã có: với 300 bộ thì sai số của phần lệch khoảng 0,047 bp, sát mốc 0,1 bp, và lần chạy có thể dừng chỉ vì ít bộ. Với 900 bộ thì khoảng 0,027 bp. Mốc 0,1 bp giữ nguyên. Việc này không đụng tới tỷ lệ báo nhầm nào.

**Điều thấy khi thử hiệu chuẩn trên DỮ LIỆU GIẢ (người B, 23/12/2026, 20:00; trên bản code cũ, tráo từng năm). Không mốc nào, không quy tắc nào bị đổi sau khi thấy các số này.** Số cụ thể ở `TU_KIEM.md`.
- **Phép kiểm D1 có thể kết thúc ở "chưa kiểm được"** (từ 24/12: "p chưa đủ tin cậy"). Cách (i) báo nhầm quá 7,5%. Cách (ii) báo nhầm sát mép 7,5%, nên đạt hay không tuỳ lần chạy. Nguyên nhân là quán tính và xu hướng: khi bỏ cả hai thì cách (ii) báo nhầm quanh 5%.
- **Khoảng của phần "Gán địa bàn" phủ rất thấp, khoảng một nửa số bộ.** Đã tìm nguyên nhân: ngân hàng mở thêm hạt làm mức nhiệt theo mạng chi nhánh nhảy bậc. Bậc này do trọng số của năm thật tạo ra nên còn nguyên ở mọi lượt tráo; phân phối tráo vì vậy hẹp hơn sai số thật. Cho mạng chi nhánh đứng yên thì độ phủ trở lại 90–95%. Đây là hạn chế của cách dựng khoảng ở mục 2c, không phải lỗi code. Code xử lý đúng quy tắc: không in khoảng này.
- D0 − D1, cách (ii): đạt mốc ở lượt chọn nhưng ra ngoài mốc ở lượt đo lại, trong lần thử cỡ nhỏ. Chưa rõ vì sao; khi không có quán tính và xu hướng thì cách này báo nhầm quanh 5%.
<!-- Người B: cuối -->

<!-- Người ghép: đầu -->
## 4. Chỗ người ghép phải tự hiểu thêm (24/12/2026; quyết trước khi có số thật nào)
36. **Thứ tự bước 0 và 7a.** Bước 0 (đủ tệp) chạy trước hiệu chuẩn, để thiếu tệp thì biết ngay chứ không phải sau mấy giờ. Bước 0 chỉ đếm và so cấu trúc. Các bước dựng bảng ngân hàng (1, 2, 3) chạy sau 7a.
37. **Tự kiểm trên máy người dùng.** `SUA_DOI.md` V4 cho dừng khi "công thức không qua phép kiểm". Vì vậy `chay.sh` chạy các phép thử nhanh trên dữ liệu giả một lần, đúng máy và đúng bản thư viện đó.
38. **`vw` và `jio` chạy riêng vẫn cần hiệu chuẩn**, vì bước 4, 5, 6 đòi nó xong trước (quy tắc bản 2, R2).
39. **Mô phỏng phép tráo của bước 6 nằm trong `chay.sh`,** 200 bộ mỗi tình huống như mục 6 của thiết kế, vì bài có thể trích các tỷ lệ này. Có dòng không đạt thì vẫn chạy tiếp và in ra: đó là số đo.
40. **Bảng "cách đọc" ở mục 5.3 của `THIET_KE.md` không dùng**, vì `SUA_DOI.md` mục 2 thay cả mục đó. Báo cáo in p tráo của từng hồi quy và không viết câu nào kiểu "kết quả của bài đó không phân biệt được với thời tiết ngẫu nhiên". Muốn dùng câu này thì trưởng nhóm phải quyết lại.
41. **"Tối đa hai trang"** được ước bằng số dòng: 56 dòng một trang, 100 ký tự một dòng chữ, 125 ký tự một dòng bảng, dòng trống tính nửa. Quá thì ba khối được chuyển xuống phụ lục: D1 ở các bản chạy thêm; cách kiểm được chọn thế nào; tỷ lệ báo nhầm của phép tráo năm. Báo cáo nói rõ khối nào đã chuyển.
42. **Câu ở cột `doc`** trong phần tóm tắt giữ nguyên kết luận và cảnh báo, chỉ bỏ các đoạn đã có trong bảng. Đủ câu nằm ở phụ lục.
43. **Báo cáo dừng** khi thiếu dấu của một bước hoặc có dòng rò rỉ HỎNG. Quá dài hay có chữ không nên dùng thì chỉ cảnh báo, để người dùng không mất báo cáo sau nhiều giờ chạy.
44. **Khoá cả thư mục kết quả lẫn thư mục bảng trung gian,** nên hai lần chạy khác thư mục kết quả nhưng chung `tam/` cũng không chồng lên nhau.
45. **`PLAN.sha256`** đòi thêm `QUY_TAC_CHIA_DU_LIEU.md` và `chay.sh` ngoài các tệp đã nêu. Người viết code không tạo tệp này; lệnh nằm trong `README.md`.
<!-- Người ghép: cuối -->
