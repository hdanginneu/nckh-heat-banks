# Giao diện giữa các phần của r15 (để nhiều người viết song song mà ghép được)

Đọc `THIET_KE.md` và `SUA_DOI.md` trước. Tệp này chỉ nói phần nào ghi bảng gì, cột gì.

## Đường dẫn (biến môi trường)
**Đổi 24/12/2026, 15:20 (người B, theo điều người dùng chốt trong ngày):** `R15_THO`, `R15_TAM`, `R15_RA` không còn mặc định trong code. Thiếu một biến thì mọi tệp code dừng. Cột "Mặc định" dưới đây là giá trị mà **`chay.sh` phải tự đặt**. Khi `R15_GIA=1`, ba biến còn lại cũng không tự tìm tới tệp thật. Tệp đổi: `code/duong_dan.py`.
| Biến | Mặc định (do `chay.sh` đặt) | Chứa gì |
|---|---|---|
| `R15_THO` | `~/Downloads/r15_dung_lai_sat/tho` | tệp gốc đã tải |
| `R15_TAM` | `~/Downloads/r15_dung_lai_sat/tam` | bảng trung gian, ghi tạm để chạy tiếp |
| `R15_RA` | `~/Downloads/r15_ket_qua` | kết quả |
| `R15_NHIET_NHOM` | tệp `heat_county_year.parquet` của nhóm (như `paths("heat")` trong `fa_core.py`) | `days_gt30_year` PRISM, 1981–2025 |
| `R15_TMAX_NGAY` | thư mục có `county_daily_tmax_1981_2025.npy` và `weight_counties.csv` | Tmax ngày PRISM theo hạt, để đếm ngày > 29°C và dịch +1°C |
| `R15_GIA` = 1 | tắt | đang chạy dữ liệu giả: bỏ kiểm băm, báo cáo in dòng "DỮ LIỆU GIẢ" |
Mọi bước gọi `loi.duong_dan()` để lấy đường dẫn; không viết cứng đường dẫn ở chỗ khác. Mã hạt luôn là chuỗi 5 chữ số.

## Bảng trung gian trong `tam/` (parquet)
1. `vw_nam`: một dòng mỗi `cert` × `nam` (2000–2021), từ báo cáo quý 4. Cột: `cert`, `nam`, `fips` (hạt trụ sở), `fips_bea` (mã gộp của BEA), `cb` (0/1), `bkclass`, `stalp`; nghìn USD: `ts` (tài sản), `ts_bq` (tài sản bình quân của FDIC), `du_no`, `du_phong`, `lai` (lãi cả năm), `von1`, `rwa`; tỷ lệ FDIC tính sẵn: `roa_fdic`, `von1_rwa_fdic`; nợ xấu nghìn USD, hậu tố `_q4` và `_tb4` (trung bình bốn quý): `nx_a_*` (≥ 90 ngày + ngừng tính lãi), `nx_b_*` (thêm bất động sản siết nợ), `nx_c_*` (thêm 30–89 ngày); `so_quy`.
2. `vi_mo`: `fips`, `nam`, `gdp_tt` (% thay đổi GDP thực mọi ngành), `that_nghiep` (%). Và `cpi_nam`: `nam`, `lp_loi`, `lp_chung` (%).
3. `jio_nam`: một dòng mỗi `cert` × `nam` (1990–2019), ngân hàng thương mại ở 48 bang. Cột: `nx_tb4`, `du_no_nn_tb4` (nghìn USD, trung bình bốn quý, vay nông nghiệp không bảo đảm bằng đất), `ty_le_bp` (chưa cắt đuôi), `so_quy`, `co_bao` (có báo quá hạn và ngừng tính lãi hay không), `nguon_qh` (cột thường hay cột "SM" của ngân hàng nhỏ), `vay_nn_ngoai` (tỷ lệ vay nông nghiệp nước ngoài), `ts`.
4. `nhiet_nam`: `fips`, `nam` (1951–2023), từ nClimGrid. Cho mỗi mùa `m12` (tháng 1–12) và `m311` (tháng 3–11): `gdd_*`, `edd_*`, `gdd_*_p1`, `edd_*_p1` (sau khi cộng 1°C vào cả Tmin và Tmax), `mua_*` (mm). Thêm `ngay30`, `ngay29` (Tmax > 30, > 29, cả năm).
5. `nhiet_prism`: `fips`, `nam` (1981–2025): `ngay30`, `ngay29` từ Tmax ngày PRISM. `ngay30` phải trùng `days_gt30_year` của nhóm; lệch thì dừng.
6. `trong_so`: `cert`, `nam` (năm của SOD), `fips`, `so_cn` (số chi nhánh loại 11, 12, 24), `so_cn_moi_loai`, `p` (tỷ lệ chi nhánh), `g` (tỷ phần GDP nông–lâm–ngư của hạt, trung bình 2001–2019), `wa` (p×g chia tổng), `wb` (p×g), `wc` (trung bình p và g). Cột `loc_loai` = 1 nếu năm đó lọc được theo loại chi nhánh.
7. `mot_hat`: `cert`, `mot_hat` (0/1): trung bình đúng một hạt trong suốt mẫu.
8. `dem_hang.csv`: mỗi bước lọc còn bao nhiêu dòng, bao nhiêu ngân hàng, cho từng bài.

## Ai viết gì
- **Người A (dữ liệu):** `0_kiem_tep.py`, `1_ngan_hang.py`, `2_nhiet.py`, `3_trong_so.py`, `gia_tep.py` (sinh tệp thô giả **đúng tên tệp, tên cột, kiểu, ký hiệu thiếu** như tệp thật), `thu_du_lieu.py` (phép thử của phần này).
- **Người B (ước lượng):** `loi.py` (đường dẫn, băm, nhật ký, khử hiệu ứng cố định, sai số cụm một và hai chiều, đường cong spline, +1°C theo delta, tráo năm, đoạn năm liền, kiểm D = 0, D0 và D1, 16 hồi quy, Shapley), `4_dung_VW.py`, `5_dung_JIO.py`, `6_trao_nam.py`, `7_duong_di.py`, `gia_bang.py` (sinh thẳng các bảng trung gian giả), `thu_uoc_luong.py`.
- **Người ghép:** `8_bao_cao.py`, `chay.sh`, `TU_KIEM.md`, chạy từ tệp thô giả đến báo cáo.
- `fa_core.py` chép nguyên từ `~/Downloads/r9_bao_dong_gia/code`, không sửa.

## Thêm ngày 23/12/2026
- `7_duong_di.py` làm theo `SUA_DOI.md` mục 2 (D0, D1, 16 hồi quy), không theo mục 5.3 cũ. Nó cần ở cùng một chỗ, cho mỗi `cert` × `nam`: cả hai loại nợ xấu (nông nghiệp theo JIO, toàn ngân hàng theo VW), nhiệt theo cả hai cách gán cho **cả** số ngày nóng **và** GDD/EDD, mưa theo cả hai cách gán. Người A bảo đảm `jio_nam` và `vw_nam` ghép được với nhau bằng `cert` × `nam`.
- Số ngày nóng gán theo mạng chi nhánh cũng dùng trọng số `wa` của năm t−1.

## Thêm ngày 23/12/2026, 00:50: chi nhánh 1994–2019 ĐÃ CÓ cột loại chi nhánh
Người dùng đồng ý tải thêm từ API chính thức của FDIC. Tệp: `tho/sod/api/sod_YYYY_OOOOOO.csv` (mỗi năm nhiều phần, OOOOOO là vị trí bắt đầu, mỗi phần tối đa 10.000 dòng, đọc hết các phần của một năm rồi gộp), tổng số dòng đúng ghi trong `tho/sod/tong_YYYY.json` (`meta.total`). Cột: `BKCLASS, BRNUM, BRSERTYP, CERT, DEPSUMBR, ID, RSSDID, STALPBR, STCNTYBR, UNINUMBR, YEAR`. `STCNTYBR` là số nguyên, phải thêm số 0 ở đầu cho đủ 5 chữ số.
Thứ tự ưu tiên khi đọc: tệp API này, rồi `sod/SOD_YYYY.csv`, rồi mới tới parquet không có loại chi nhánh. Khi có tệp API thì `loc_loai` = 1 cho 1994–2019. `0_kiem_tep.py` không còn báo thiếu nhóm này.

## Người A thêm, 23/12/2026, 00:51 (người B đọc giúp mục này)
Các cột đã nêu ở trên giữ nguyên tên và nghĩa. Dưới đây là phần **thêm**, vì khi mở tệp thật thấy có chỗ hai bài không nêu mà chỉ phân xử được bằng số mô tả.

**Đường dẫn.** Đã có `code/duong_dan.py`, hàm `duong_dan()` trả một dict với khoá `THO, TAM, RA, NHIET_NHOM, TMAX_NGAY, SOD_DU_PHONG, GIA`, đọc đúng các biến môi trường và mặc định ở bảng trên. Trong `loi.py` chỉ cần `from duong_dan import duong_dan`. Thêm biến `R15_SOD_DU_PHONG` (thư mục parquet chi nhánh 1994–2005 không có loại chi nhánh).

**`vw_nam`, cột thêm:**
- `cblr`: 1 nếu ngân hàng chọn chuẩn vốn đơn giản, 0 nếu không, trống trước 2020. **Đếm trên tệp thật:** quý 4/2020 có 1.903 dòng và quý 4/2021 có 1.758 dòng chọn chuẩn này; ở các dòng đó FDIC ghi tài sản có rủi ro = 0 (bảng của mình đổi thành trống) và tỷ lệ `RBC1RWAJ` để trống. Tổng 3.661 dòng, đã nhiều hơn 2.753 dòng bài VW loại vì thiếu dữ liệu. Nên cả hai cách "để thiếu" và "dùng `von1_rwa_fdic`" đều làm n hụt gần 3%.
- `von1_rwa_id`: tỷ lệ vốn cấp 1 của FDIC dưới tên khác (`IDT1RWAJR`). FDIC ghi **0** chứ không để trống cho ngân hàng chọn chuẩn đơn giản. Đây là cách hiểu thứ ba cho dòng cuối bảng 2.2: "lấy đúng số FDIC cho tải về, kể cả số 0". Phân xử bằng n và trung bình, độ lệch chuẩn của an toàn vốn (16,5052; 9,3197).
- `nx_c_*` = (a) + bất động sản siết nợ + quá hạn 30–89 ngày (cộng dồn). Thêm `nx_d_*` = (a) + quá hạn 30–89 ngày, không có bất động sản siết nợ; và `nx_f_*` = "tổng tài sản không sinh lời" do chính FDIC cộng (`NPERF`, gồm cả tài sản không phải khoản vay).
- Mọi cột `_tb4` để trống nếu năm đó không đủ bốn quý.
- `von1` = `RBCT1J`, `rwa` = `RWAJ`: trên tệp thật 100 × von1 / rwa trùng `von1_rwa_fdic` ở mọi dòng có số.

**`vi_mo`:** có dòng cho từng hạt thật. Hạt nằm trong vùng gộp của BEA nhận tốc độ của cả vùng. Thêm cột `fips_bea`.

**`jio_nam`, cột thêm:** `fips`, `stalp`, `bkclass`, `tung_co_nn` (1 nếu ngân hàng từng có vay nông nghiệp khác 0 trong 1990–2019). `nx_tb4`, `du_no_nn_tb4`, `ty_le_bp` để trống khi không đủ bốn quý hoặc có quý không báo; dòng vẫn còn trong bảng để đếm. Lọc của bài: `tung_co_nn == 1`, `so_quy == 4`, `co_bao == 1`, `vay_nn_ngoai < 0.2` (hoặc 0.1), rồi `ty_le_bp` không trống. **Đếm trên tệp thật:** trong mọi quý 1990–2021, gần như mọi ngân hàng thương mại đều có đúng một trong hai bộ cột (thường hoặc "SM"); vậy "không phải báo" đã được FDIC ghi thành 0 và không tách được khỏi 0 thật. Bảng `dem_khong_nx.csv` đếm số dòng bằng 0 theo năm, cỡ ngân hàng và tỷ trọng vay nông nghiệp.
- Dư nợ trung bình trong Bảng 1 của JIO (nhỏ nhất 0,57; lớn nhất 15.314.626,39) không phải bội số của 0,25, nên có vẻ họ đã đổi sang giá cố định. Đừng dùng dư nợ trung bình để xét mức A.

**`nhiet_nam`, cột thêm** (mỗi cột đều có bản `_p1` sau khi cộng 1°C):
- `gdd_*`, `edd_*`: đúng công thức in ở tr. 15 của JIO, mỗi khoảng 15 phút ở bậc (k, k+1] được tính k − h + 1; nhiệt trên 30°C góp đủ 20 vào GDD (cách hiểu (a)). Đếm theo bậc làm số lớn hơn tích phân thật khoảng 0,5 cho mỗi ngày nằm trong khoảng 10–30°C, tức khoảng 100 mỗi năm (chừng 4% của 2.458).
- `gdd_b_*`: như trên nhưng nhiệt trên 30°C góp 0 (cách hiểu (b)).
- `gdd_lt_*`, `edd_lt_*`: cùng các điểm 15 phút nhưng cộng thẳng phần nhiệt vượt ngưỡng, không làm tròn lên bậc. Vì 4% lớn hơn ngưỡng 3% của mức A, nên coi đây là một cách hiểu nữa và phân xử bằng trung bình GDD, độ lệch chuẩn, số lớn nhất. Không phân xử bằng hệ số.
- `so_ngay_*`: số ngày cộng vào.
- Bình phương mưa: bảng chỉ có `mua_*`. Bài nêu bình phương Tmax được tính ở cấp hạt trước khi gộp lên ngân hàng (ghi chú Bảng 4), không nêu cho mưa.

**`nhiet_prism`:** bản đồ PRISM của nhóm dùng 9 vùng quy hoạch mới của Connecticut (09110…09190), còn FDIC dùng 8 hạt cũ (09001…09015). Bảng có thêm dòng cho 8 hạt cũ, ghép từ vùng mới tương ứng, cột `ghep` = 1.

**`trong_so`:** chỉ tính chi nhánh ở 48 bang và DC. Thêm `so_hat` (số hạt của ngân hàng năm đó), `thieu_gdp` (1 nếu hạt không có GDP nông nghiệp suốt 2001–2019). Hạt trong vùng gộp của BEA (Virginia): GDP là của cả vùng, nên trọng số được tính cho cả vùng rồi chia cho từng hạt theo số chi nhánh.

**`mot_hat`:** thêm `so_hat_tb` (số hạt trung bình của ngân hàng trong các năm có ở `jio_nam`) và `so_nam`. Bài định nghĩa mức tập trung bằng "the average number of counties in a bank's footprint over the sample period" (ghi chú Bảng 5).

**`dem_hang.csv`:** cột `bai, buoc, dong, ngan_hang, ghi_chu`.

## Người A thêm, 23/12/2026, 01:00: cỡ mẫu dò được trên tệp thật (CHỈ ĐẾM dòng, không tính nợ xấu, không đụng tới nhiệt)
Quy tắc 4 của `THIET_KE.md` cho phép chọn cách hiểu bằng số quan sát. Ba điều dưới đây khớp số dòng trong bài gần như tuyệt đối, nên người B đưa chúng vào danh sách cách hiểu.

**VW, mẫu gốc.** Mọi tổ chức có báo cáo quý 4, trụ sở ở 48 bang hoặc DC, bỏ lớp `NC` (không có bảo hiểm): 143.125 dòng / 10.326 ngân hàng; bài: 143.126 / 10.326. `vw_nam` có cột `mau_vw` = 1 cho các dòng này.
**VW, Connecticut.** Sau khi giữ ngân hàng cộng đồng và đủ dữ liệu t−1, t−2 thì còn 128.036 / 9.326. Bỏ thêm ngân hàng ở Connecticut thì còn 127.196 / 9.260; bài: 127.195 / 9.259. Cách giải thích hợp lý: bản đồ hạt từ 2022 dùng 9 vùng quy hoạch mới của Connecticut, không khớp mã cũ của FDIC, nên các dòng đó mất nhiệt. Trong `nhiet_prism`, dòng Connecticut có `ghep` = 1; bỏ các dòng `ghep` = 1 là ra cách hiểu "không ghép Connecticut".
**VW, vốn.** Con số trên chỉ ra được nếu KHÔNG bỏ 3.519 dòng của ngân hàng chọn chuẩn vốn đơn giản. Bỏ chúng thì n hụt khoảng 2,1–2,8%. Vậy cột vốn nên dùng là `von1_rwa_id` (FDIC ghi 0 cho các dòng này), trừ khi trung bình và độ lệch chuẩn của an toàn vốn nói khác.

**JIO, mẫu và năm của trọng số.** Bài: 167.141 → 164.632 → 162.154 (cột t; t−1; t−1 và t−2). Ba cách hiểu ở mục 3.2:

| Cách hiểu | t | t−1 | t−2 |
|---|---|---|---|
| Vay nông nghiệp trung bình năm > 0; trọng số của chính năm t−ℓ (a) | 175.446 | 174.880 | 173.985 |
| Vay nông nghiệp > 0 ở CẢ BỐN quý; trọng số của chính năm t−ℓ (a) | 168.216 | 167.852 | 167.169 |
| Vay nông nghiệp > 0 ở CẢ BỐN quý; trọng số của năm **t−ℓ−1**, và chi nhánh chỉ tính ở các cặp ngân hàng–năm có vay nông nghiệp (c) | **167.152** | **164.520** | **162.160** |

Cách (c) hợp với lời văn tr. 13: "After sub-setting to bank-years found in our panel, we filter to only branches…". Nó cần chi nhánh từ 1987 (nhiệt 1988 × trọng số 1987), đúng như `SUA_DOI.md` mục 3 đã dự liệu. Để dựng được cách này:
- `jio_nam` có thêm `so_quy_nn` (số quý có vay nông nghiệp > 0). Lọc `so_quy_nn == 4` thay cho "trung bình > 0".
- `trong_so` có thêm `trong_bang` = 1 nếu năm đó ngân hàng có vay nông nghiệp ở ít nhất một quý (các năm 1987–1989 không có báo cáo tài chính trong bộ đã tải, coi là 1). Cách (c): dùng dòng `trong_bang == 1` của năm t−ℓ−1, và một dòng (i, t) ở cột "t−1 và t−2" phải có trọng số ở đủ các năm t−1, t−2, t−3.
- Ngân hàng một hạt: `mot_hat` tính bằng số hạt trung bình qua mọi năm có chi nhánh 1987–2019. Khi đó mẫu một hạt có 64.385 dòng; bài: 64.404. Tính trên các dòng của mẫu thì ra 66.000–70.000.
- Chia giai đoạn (đã bỏ ngân hàng chỉ có một dòng): 98.732 và 62.530; bài: 99.994 và 61.853. Lệch 1,3% và 1,1%, chưa rõ vì sao.

## Thêm ngày 23/12/2026, 01:05: thất nghiệp hạt và CAGDP1 ĐÃ CÓ (người dùng chép từ Drive). Cấu trúc thật, đã kiểm:
- `tho/bls/BLS_YYYY.xlsx`, 2001–2025, mỗi tệp một trang tính tên `laucntyYY`. Dòng 1 là tên bảng, **dòng 2 là tiêu đề**, dữ liệu từ dòng 3. Cột: `LAUS Code`, `State FIPS Code`, `County FIPS Code`, `County Name/State Abbreviation`, `Year`, `Labor Force`, `Employed`, `Unemployed`, `Unemployment Rate (%)`. Mã hạt = 2 số bang + 3 số hạt, đệm số 0. Mỗi năm 3.218–3.221 hạt, không trùng, có cả Puerto Rico (72). Tỷ lệ không phải số ở 7 hạt năm 2005 và 2006, 78 hạt năm 2020: coi là thiếu. Trong thư mục còn tệp zip gốc, bỏ qua.
- `tho/bea/CAGDP1.zip`, tệp `CAGDP1__ALL_AREAS_2001_2024.csv`, cập nhật 5/2/2026. Dòng `LineCode` 1: "Real GDP (thousands of chained 2017 dollars)" = **GDP thực mọi ngành theo hạt, dùng thay CAGDP9 được**. Dòng 2 là chỉ số lượng, dòng 3 là GDP danh nghĩa. Thiếu ghi "(NA)" và "(NM)". Cuối tệp có bốn dòng ghi chú. Có đủ mã gộp của BEA: 15901, 51901, 51903, 51907, 51911, 51913, 51918, 51919, 51921, 51923, 51929, 51931, 51933, 51939, 51941, 51942, 51944, 51945, 51947, 51949, 51951, 51953, 51955, 51958.
- **Phải ghi trong báo cáo:** đây là bản GDP mới hơn bản bài VW dùng (BEA đã sửa số 2020–2023), nên trung bình và độ lệch chuẩn của biến GDP có thể lệch chút.
- `0_kiem_tep.py` không còn báo thiếu hai nhóm này.

## Người A thêm, 23/12/2026, 11:10: lệnh, tệp phụ, chạy tiếp (người ghép và người viết báo cáo đọc mục này)
**Lệnh, theo thứ tự.** `python3 -B 0_kiem_tep.py [vw|jio|het] [khong_bam]` → `1_ngan_hang.py [vw|jio]` → `2_nhiet.py [prism|noaa] [năm đầu-năm cuối]` → `3_trong_so.py`. Không ghi gì thì làm hết. Phần VW cần `1_ngan_hang.py vw` và `2_nhiet.py prism`. Phần JIO cần `1_ngan_hang.py jio`, `2_nhiet.py noaa`, `3_trong_so.py` (chạy sau `1_ … jio`). Mã thoát khác 0 thì dừng cả `chay.sh`: 2 = thiếu hoặc sai tệp, đã in rõ tệp nào; 1 = lẫn dữ liệu thật với dữ liệu giả, hoặc lỗi khác.

**Chạy tiếp.** Mỗi bước ghi dấu ở `tam/dau/*.json` (băm của code phần dữ liệu, tên, dung lượng và giờ sửa của tệp vào, băm của bảng ra). Dấu khớp thì bước đó in "dùng lại" và không tính lại. Đặt `R15_LAM_LAI=1` để tính lại từ đầu. `2_nhiet.py` còn ghi riêng từng năm ở `tam/nhiet/`.

**Tệp phụ trong `tam/`, để báo cáo chép lại, không gõ số bằng tay:**
- `kiem_tep.csv`: `nhom, can_cho, trang_thai, chi_tiet, lay_o_dau`.
- `ma_fdic.csv`: `ma, ten_chinh_thuc, dung_lam_gi, tu_buoc`. Tên chính thức lấy từ từ điển của FDIC.
- `dem_hang.csv`: `bai, buoc, dong, ngan_hang, ghi_chu, tu_buoc`. So với bảng ở đầu tệp này thì thêm cột `tu_buoc` ở cuối: bước nào ghi dòng đó. Bước khác muốn ghi thêm dòng thì gọi `chung.ghi_dem("tên bước", [...])`.
- `ghi_chu_du_lieu.csv`: `tu_buoc, muc, gia_tri, ghi_chu`: số dòng trùng, ô thiếu, hạt không ghép được, năm không lọc được loại chi nhánh.
- `dem_khong_nx.csv`: `nam, co_ngan_hang, ty_trong_nn, so_dong, so_dong_nx_bang_0`.
- `LOAI_DU_LIEU.txt`: THẬT hoặc GIẢ. `nhat_ky_du_lieu.txt`: mọi dòng đã in, có ngày giờ.

**Mã hạt trống.** `fips` là chuỗi rỗng khi trụ sở ở lãnh thổ ngoài 50 bang và DC (Puerto Rico, Guam …) hoặc khi FDIC để trống số hạt (Delaware, mỗi năm một dòng 2001–2011). Các dòng Delaware này vẫn có `mau_vw` = 1 nhưng không ghép được với nhiệt. `cb` trống ở lớp `NC` và `OI`.

**Bộ tệp thô giả.** `python3 -B gia_tep.py THƯ_MỤC` rồi `source THƯ_MỤC/moi_truong.sh`; đáp án ở `THƯ_MỤC/dap_an/`. `thu_du_lieu.py THƯ_MỤC_NHÁP` tự sinh hai bộ, chạy 0_ đến 3_, so với đáp án, phá từng tệp, rồi ghi `THƯ_MỤC_NHÁP/thu_du_lieu.csv` (`phep_thu, phai_ra, da_ra, dat, du_lieu`).

## Người A thêm, 23/12/2026, 11:45: cột mới theo VÒNG 3 và CHỐT CHÍN ĐIỂM (người B đọc trước khi viết bước 7)
- `nhiet_nam` có thêm `ngay30_m311`, `ngay29_m311`: số ngày Tmax > 30 và > 29°C chỉ trong tháng 3–11, cho thước đo M ở mục V5. Mùa của J là tháng 1–12 thì M chính là `ngay30`, `ngay29`. Tác động +1°C của M = `ngay29_m311` − `ngay30_m311`.
- `trong_so` có thêm hai cột, giá trị giống nhau ở mọi dòng của cùng `cert` × `nam`:
  - `co_ct`: 1 nếu năm đó ngân hàng có chi nhánh **được đếm** (loại 11, 12, 24) ở Connecticut, tức là Connecticut có mặt trong trọng số.
  - `tien_gui_ct`: tổng tiền gửi (nghìn USD) của **mọi loại** chi nhánh ở Connecticut năm đó.
  Cả hai nhận theo mã hạt bắt đầu bằng 09, trước khi ghép và chuẩn hoá.
- Đề nghị quy tắc loại Connecticut ở bước 7 và hiệu chuẩn của nó: bỏ dòng ngân hàng–năm khi `fips` trụ sở bắt đầu bằng `09` hoặc `stalp` là `CT` (lý do "trụ sở"), hoặc khi `co_ct` = 1 hay `tien_gui_ct` > 0 ở năm của trọng số dùng cho dòng đó (lý do "chỉ có chi nhánh"). Phần dữ liệu chỉ ghi cờ, **không** bỏ dòng nào; bước 4, 5, 6 giữ nguyên Connecticut theo cách hiểu của từng bài.
- `SUA_DOI.md` viết "có tiền gửi ở Connecticut trong trọng số dùng cho năm đó", nhưng trọng số của r15 là số chi nhánh chứ không phải tiền gửi. Vì vậy có cả hai cột để hai cách đọc đều làm được; dùng cả hai là cách loại rộng nhất.
- `gia_bang.py` cần thêm bốn cột này để bảng giả khớp giao diện.

<!-- Người B: đầu -->
## Người B thêm, 23/12/2026, 19:50: lệnh, tệp ra, mã thoát của phần ước lượng (người ghép và người viết báo cáo đọc mục này)
**Có thêm một tệp so với phân công ban đầu:** `7a_hieu_chuan.py`. Lý do: phép hiệu chuẩn phải nằm trong lệnh của người dùng, và phải xong trước khi bước 7 đọc dữ liệu thật.

**Lệnh, theo thứ tự.** `7a_hieu_chuan.py tat_ca [số tiến trình]` → `4_dung_VW.py` → `5_dung_JIO.py` → `6_trao_nam.py [vw] [jio]` → `7_duong_di.py`. **Từ 24/12: 7a phải xong TRƯỚC bước 4** (quy tắc bản 2, R2: chọn cách kiểm trước mọi bước mở kết quả ngân hàng). Với dữ liệu thật, bước 4, 5, 6, 7 tự dừng (mã 3) khi chưa có hiệu chuẩn đủ cỡ của đúng bản code; bước 7 còn so giờ. 7a không đọc `tam/` nên chạy trước hay song song với bước 0–3 đều được. Đứt thì gọi lại đúng lệnh cũ: 7a dùng lại các khối trong `ra/hieu_chuan/bo/`, bước 6 dùng lại `ra/tam_trao/`. Bước 4, 5, 7 tính lại từ đầu (vài phút).
**Đổi code thì hiệu chuẩn phải chạy lại.** 7a ghi mã băm của `loi.py`, `gia_bang.py`, `4_`, `5_`, `7_`, `7a_`; bước 7 từ chối hiệu chuẩn của bản code khác, hoặc chưa đủ 1.000 bộ, hoặc chưa đủ cỡ. Vì vậy phải khoá code rồi mới chạy thật.
**Khoá đường dẫn đầu vào.** `ra/DAU_VAO.json` ghi loại dữ liệu và mọi đường dẫn đầu vào ở lần gọi đầu (7a, 4, 5, 6, 7). Chạy tiếp với đường dẫn khác thì dừng, mã 1. `chay.sh` nên gọi `python3 -B loi.py khoa_dau_vao` ở dòng đầu, trước bước 0, để bước 1–3 cũng không kịp ghi đè `tam/`.
**Bảng đổi số.** `CHON_*.json` giữ mã băm của các bảng lúc chốt. Bước 6 và 7 băm lại; khác thì dừng, mã 3, kể cả khi bộ khoá không đổi.
**Số ngân hàng 2025.** `loi.doc()` dừng nếu `vw_nam`, `jio_nam` hay `trong_so` có năm 2025.
**Thử từ tệp thô giả.** Phần so D cần nhiệt 1981–1994, nên phải sinh tệp thô bằng `gia_tep.py THƯ_MỤC --nam_nhiet 1981-2021`. Với mặc định 1988–2021, bước 0 của `het` báo thiếu năm; nếu bỏ qua bước 0 thì bước 7 dừng và nói "bảng nhiệt không có đủ các năm nền". Sau bước 3, chạy `gia_bang.py dich` để có đích giả.
**Mã thoát:** 0 = xong; 1 = lỗi dữ liệu, sai mã băm, hoặc đổi đường dẫn đầu vào; 3 = bước 6 hoặc 7 tự dừng vì chưa có kết quả bước 4, 5, hoặc bảng trong `tam/` đã đổi sau khi chốt cách hiểu. Nhãn A–D KHÔNG làm bước nào dừng.
**Biến môi trường thêm:** `R15_R` (số lượt tráo ở bước 6 và 7, mặc định 1000). `R15_HC_CO`, `R15_HC_BO` chỉ để thử nhanh 7a; kết quả thử bị bước 7 từ chối khi chạy dữ liệu thật. Cờ `R15_EDD_KHONG_CHAN` của bản nháp đã bỏ.

**Tệp trong `R15_RA`:**
| Tệp | Nội dung |
|---|---|
| `CHON_VW.json`, `CHON_JIO.json` | lựa chọn cách hiểu, ghi TRƯỚC mọi hồi quy có biến nóng: giờ, cách, lý do, nhãn mẫu, vân tay mẫu, mã băm code và bảng. Là một danh sách, lần cuối nằm cuối |
| `CACH_HIEU.csv` | mọi cách hiểu đã thử, cả cách không mở (`chưa mở`) |
| `bang_mau_VW.csv`, `bang_mau_JIO.csv` | bảng mẫu của từng cách; `ban_chinh` = 1 là cách đã chốt |
| `muc_tai_lap.csv` | **dùng cho đầu báo cáo**: số gốc, số dựng lại, lệch %, bậc lệch (dưới 10%, 10–20%, trên 20%), nhãn, lý do, trái dấu, n gốc và n dựng. Cột `doc`: câu đọc so với số gốc (chỉ ghi "mất" khi hệ số chưa sang phía bên kia số 0). Cột `nguon_so_goc`: hiện là "máy chép, chưa kiểm"; báo cáo phải in chữ này cạnh số gốc. JIO: cột `quyet_nhan` = 1 là năm hồi quy quyết nhãn |
| `muc_VW.json`, `muc_JIO.json` | nhãn của cả bài, chỗ lệch đầu tiên |
| `he_so.csv` | mọi hệ số; với JIO có dòng `+1°C`, `+1°C, phần GDD`, `+1°C, phần EDD` cho từng bản nút; `tre1_0219`, `tre12_0219` là hai đặc tả trên 2002–2019 |
| `kiem_ro_ri.csv` | bảng kiểm rò rỉ của bước 7, chín dòng, cột `dat`: ĐẠT, HỎNG hoặc `không áp dụng`. **Báo cáo in bảng này trước mọi kết quả.** Hỏng một dòng thì bước 7 dừng với mã 1 |
| `khac_quy_tac.csv` | những chỗ gói này theo bài gốc nên khác `QUY_TAC_CHIA_DU_LIEU.md`: `o_dau, quy_tac, goi_nay_lam, ly_do`. Báo cáo chép vào |
| `trao_nam.csv` | `p_trao` (đều từ mọi hoán vị, dùng số này), `p_trao_cu` (nhánh đối chiếu), `p_doan` (đoạn năm liền), `ty_le_goi_co_y_nghia` |
| `duong_di.csv` | bước 7. Cột `bang`: `chính`, `phụ lục`, `in cạnh` (ba bản chạy thêm: PRISM; nút chia đều; mức tăng +1°C tính trên các năm trong mẫu); `ly_do_bang`; `muc`: tác động, hiệu, tách D0 − D1, mô tả, co mẫu, phần của V − J, tách phần nhiệt, 16 hồi quy, hồi quy có M; `doc` là câu được phép viết. Ô `p`, `lo`, `hi` trống nghĩa là KHÔNG được in, lý do ở `doc`. Cột `du_tin_cay`: `False` nghĩa là không cách kiểm nào báo nhầm trong 2,5–7,5%; khi đó p vẫn có, `doc` bắt đầu bằng "KHÔNG KẾT LUẬN" và có câu "p này chưa đủ tin cậy, không gọi là có ý nghĩa thống kê". Báo cáo phải lặp câu đó ở phần tóm tắt và không tự viết câu khẳng định nào |
| `duong_di_phu_luc.csv` | mọi cách kiểm cạnh nhau. Cột `cach`: `i` (gộp), `ii2`, `ii3` (tráo khối 2 và 3 năm; cột `dung_de` = đem chọn), `ii1` (tráo từng năm), `ii6` (khối 6 năm; `dung_de` = chỉ in cạnh); `p_nho_nhat` là p nhỏ nhất có thể; tỷ lệ báo nhầm của từng cách (`ii6` không đo vì không thể bác bỏ ở mức 5%) |
| `duong_di.json` | mọi con số thô, `ten_so_sanh` (tên phải dùng cho phần so sánh), số dòng Connecticut bị loại, quán tính phần dư |
| `ct_loai.csv` | danh sách cert × năm bị loại vì Connecticut, kèm lý do |
| `hieu_chuan/D_hieu_chuan.json`, `bao_nham.csv`, `cong_suat.csv`, `do_phu.csv`, `nhay.csv` | hiệu chuẩn trên DỮ LIỆU GIẢ của chính lần chạy này. Trong json: `kiem[hiệu].cach` là `i`, `ii2` hoặc `ii3`; `kiem[hiệu].dat` = false là p chưa đủ tin cậy (không cách nào đạt thì `cach` = `ii3`); `khoi_phan` là độ dài khối của khoảng phần đóng góp; `D80_se` là D nhỏ nhất bắt được tính bằng bội số của sai số (bước 7 nhân với sai số của dữ liệu thật); `kiem_tach_roi` cho biết hiệu chuẩn không đọc bảng nào |

**Báo cáo nên giữ:** không gõ lại câu ở cột `doc`; phần đóng góp lấy theo cột `bang`; D★ và mọi dòng có M luôn ở phụ lục.
**Đọc `vw_nam`, `jio_nam`, `trong_so`, `nhiet_nam` đúng các cột người A thêm lúc 11:45** (`ngay30_m311`, `ngay29_m311`, `co_ct`, `tien_gui_ct`). Loại Connecticut theo đúng đề nghị của người A, dùng cả hai cờ.
**Thử:** `python3 -B thu_uoc_luong.py THƯ_MỤC_NHÁP [--nhanh] [--bo=200] [--tien_trinh=2]`; bảng `thu_uoc_luong.csv` cùng cột với `thu_du_lieu.csv`. Nhóm riêng: `--chi=hoi_quy,trao,D,ro_ri,ct,gan,quy_tac,gom_hc,dau_vao,buoc,mo_phong`. `--sao=TỆP.csv` chép bảng kết quả ra chỗ khác.
**Nếu báo cáo hay bài trích tỷ lệ báo nhầm của bước 6** (sai số của bài, tráo năm, tráo khối, đoạn năm liền, khi nợ xấu và nhiệt cùng có xu hướng) thì `chay.sh` phải chạy nhóm `mo_phong`: `python3 -B thu_uoc_luong.py "${TMPDIR:-/tmp}/r15_mo_phong" --chi=mo_phong --tien_trinh=N --sao="$R15_RA/mo_phong_buoc6.csv"`. Hạt giống cố định; đứt thì gọi lại là chạy tiếp, miễn thư mục nháp còn. Tệp này không chịu ghi nháp trong Downloads. Nhóm này có thể trả mã 1 vì một mốc của thiết kế không đạt với 200 bộ (xem `TU_KIEM.md`); `chay.sh` không được dừng vì mã đó, chỉ cần tệp `--sao`.
<!-- Người B: cuối -->

<!-- Người ghép: đầu -->
## Người ghép thêm, 24/12/2026: chay.sh, dấu của từng bước, báo cáo
**Tệp mới trong `code/`:** `khoa.py` (giữ khoá, chép màn hình vào nhật ký, ngắt sạch, in dòng cuối), `buoc.py` (dấu của bước 4 đến 7, mã băm tệp vào), `8_bao_cao.py`, `thu_ghep.py`.

**Thứ tự trong `chay.sh`:** `loi.py kiem_bam` → `khoa.py` → `loi.py khoa_dau_vao` → `0_kiem_tep.py` → tự kiểm (`thu_du_lieu.py --nhanh`, các nhóm nhanh của `thu_uoc_luong.py`) → `7a` → `1`, `2`, `3` → (chỉ khi `R15_GIA=1`: `gia_bang.py dich`) → `4`, `6 vw`, `5`, `6 jio` → `7` (chỉ với `het`) → mô phỏng bước 6 → `buoc.py bam_vao` → `8`. `vw` và `jio` chỉ chạy bước của bài đó, nhưng vẫn chạy 7a, vì bước 4, 5, 6 đòi hiệu chuẩn xong trước.

**Biến thêm:** `R15_TIEN_TRINH` (số tiến trình ở 7a và mô phỏng, mặc định 4). `R15_MP_BO` (số bộ mô phỏng, mặc định 200) và `R15_BO_TU_KIEM=1` chỉ dùng khi `R15_GIA=1`. Chạy dữ liệu thật mà còn đặt `R15_R`, `R15_HC_CO`, `R15_HC_BO`, `R15_MP_BO` hay `R15_BO_TU_KIEM` thì `chay.sh` dừng.

**Dấu của bước 4 đến 7:** `ra/dau/<bước>.json`, bước là `tu_kiem`, `7a`, `4`, `5`, `6_vw`, `6_jio`, `7`, `mo_phong`. Dấu giữ mã băm của code, của bảng vào, của kết quả bước trước và của tệp ra. Lệch một thứ thì bước đó chạy lại, và `8_bao_cao.py` không nhận kết quả của nó. Dấu của bước 0 đến 3 vẫn ở `tam/dau/`.

**Đổi trong `loi.py`:** `PLAN.sha256` phải ghi đủ `THIET_KE.md`, `SUA_DOI.md`, `GIAO_DIEN.md`, `QUY_TAC_CHIA_DU_LIEU.md`, `chay.sh` và mọi `code/*.py`, thiếu một tệp là dừng; thêm lệnh `loi.py kiem_bam`; `luu_theo_bai()` chép dòng của bài kia y nguyên từng ký tự.
**Đổi trong `thu_uoc_luong.py`:** mô phỏng bị ngắt đúng lúc đang ghi thì bỏ dòng dở, bộ đó chạy lại.

**Tệp thêm trong `R15_RA`:** `BAO_CAO.md`, `BAO_CAO_PHU_LUC.md`, `MA_BAM_TEP_VAO.csv` (`tep, byte, sua, sha256, so_voi_nhat_ky_tai`), `mo_phong_buoc6.csv` (cùng cột với `thu_uoc_luong.csv`), `tu_kiem_du_lieu.csv`, `tu_kiem_uoc_luong.csv`, `chay_log.txt` (mọi thứ in ra màn hình), `TRANG_THAI.txt` (đang chạy, XONG hay CHƯA XONG), `khoa.lock`.
**Mã thoát của `chay.sh`:** 0 = xong; 4 = đang có lần chạy khác; 130 = bị ngắt; số khác = mã của bước dừng.
<!-- Người ghép: cuối -->
