# Đặc tả r18: bảng 30 năm dùng chung cho RQ3 và RQ2 (bản sạch, 24/12/2026)

Bản này gộp mọi mục còn hiệu lực, đủ để viết lại gói từ đầu mà không cần xem code. Bản cũ nhiều lớp: `DAC_TA_LICH_SU.md`. Quy tắc về chia dữ liệu và rò rỉ: `QUY_TAC_CHIA_DU_LIEU.md` (bản 2), **đứng trên tệp này**. Lý do của từng lựa chọn: `PLAN.md`.

Lời người dùng (23/12, 19:33–19:39): "trước đây nhóm định nhưng mà đâu có lí do gì cụ thể hợp lí để mà giải thích được cho quyết định này… bạn phải làm mọi thứ dựa trên lập luận suy luận mà ra để mọi quyết định lựa chọn đều có thể bảo vệ được"; "đây coi như mình đang chạy lại từ đầu nên bạn phải cho tất cả mọi thứ nhất quán liền mạch logic chặt chẽ từ đầu đến cuối tất cả mọi thứ không một chỗ hở." (23/12, 21:26): "data leak là vấn đề quan trọng nhất đấy, cái đấy phải kiểm soát cho thật tốt".

Thiết kế đặt **sau** khi nhóm đã thấy kết quả của hai mẫu cũ (1995–2006 và 2007–2024). Bài và mọi tài liệu phải nói đúng thứ tự này. Người dùng bỏ hai bảng cũ khỏi bài.

r18 dựng **một** bảng ngân hàng × năm nóng t, 1995–2024, từ số gốc. r16 (RQ3) và r14 (bản đồ lựa chọn) chỉ đọc bảng này. r18 không tính số nào nối nóng với ngân hàng.

> **Ai viết lại độc lập từ tệp này:** thử trên `du_lieu_gia_chung/`. Không mở `dap_an/`, `code/`, `PHUONG_PHAP.md` trước khi bản của mình chạy xong.

## 1. Tệp vào

Thư mục gốc `R18_THO`, mặc định `~/Downloads/r15_dung_lai_sat/tho/`. Mọi đường dẫn đổi được bằng biến môi trường (danh sách trong `README.md`); đường dẫn tương đối hiểu theo thư mục đang đứng khi gõ lệnh. Tệp chỉ có trên mây thì dừng, không tự tải.

| Tệp | Cột cần | Điều phải biết |
|---|---|---|
| `fdic/tai_chinh/fin_YYYY1231_OOOOO.csv`, YYYY = 1990…2025; `tong_YYYY1231.json` (`meta.total` = số dòng FDIC báo) | `CERT`, `RSSDID`, `STALP`, `CNTYNUM`, `BKCLASS`, `CB`, `ASSET`, `LNLSGR`, `LNAG`, `LNREAG`, `NCLNLS`, `NTLNLS`, `CHBAL`, `SC`, `EQ`, `P9AG`, `NAAG`, `P9AGSM`, `NAAGSM`, `REPDTE` | tiền tính bằng nghìn USD. Ô trống là **thiếu**, không phải 0. Trang sau có thể lặp lại dòng của trang trước |
| `fdic/tu_dien_risview_properties.yaml` | tên chính thức của từng mã trường | tên khác mong đợi thì dừng |
| `sod/api/sod_YYYY_OOOOOO.csv`, YYYY = 1994…2023; `sod/tong_YYYY.json` | `YEAR`, `CERT`, `BRNUM`, `STCNTYBR`, `STALPBR`, `DEPSUMBR` | tiền gửi chi nhánh ngày 30/6 |
| `nass/qs.crops_NGÀY.txt.gz` | nơi chốn: `STATE_ANSI` (hai chữ số), `ASD_CODE` (khu thống kê), `COUNTY_ANSI` (ba chữ số), `COUNTY_NAME`; thời gian và số: `YEAR`, `VALUE`; các cột để lọc ở mục 2.6 | tệp lớn, đọc từng dòng, cách nhau bằng dấu tab. Mã hạt = `STATE_ANSI` + `COUNTY_ANSI`. `STATE_FIPS_CODE` bằng `STATE_ANSI` ở mọi dòng có cả hai. Dòng nhóm gộp có `COUNTY_ANSI` trống. `ASD_CODE` = 98 ở cấp khu là "OTHER DISTRICTS AND COUNTIES COMBINED" |
| bảng nhiệt hạt × năm (`R18_NHIET`) | `county_fips`, `year`, `gdd_ex29`, `days_gt30_year` | 3.109 hạt, 1981–2025 |
| bảng mưa hạt × năm (`R18_MUA`) | `county_fips`, `year`, `ppt_season` | mm, tháng 4–9 |
| Tmax ngày (`R18_TMAX_NGAY`) | `county_daily_tmax_1981_2025.npy` (ngày × hạt, °C), `weight_counties.csv` (cột đầu là mã hạt, đúng thứ tự cột) | thứ tự hạt không theo mã |
| bản đồ hạt 2024 (`R18_TIGER`, tệp zip) | `GEOID`, `INTPTLAT`, `INTPTLON` trong tệp dbf | |
| hai bảng cũ của nhóm (`R18_PANEL_V3`, `R18_PANEL_E41`) | `panel_v3`: `idrssd`, `year`, `farmland_l1`, `agprod_l1`, `totloans_l1`; `panel_e41`: `idrssd`, `year`, `FS10_l1` (= 10·A/TL ở t−1), `totloans_l1` | `idrssd` là `RSSDID`; chỉ để so; thiếu thì ghi "chưa so được" |

Cổng khi đọc, sai là **dừng và nói rõ**: đủ tệp mọi năm; đúng cột; bỏ dòng trùng **y hệt mọi cột**, còn cùng `CERT` cùng năm mà khác số thì dừng; số dòng bằng số FDIC báo; ngân hàng thương mại không có số tiền âm (vốn `EQ` và xoá nợ ròng `NTLNLS` được phép âm); vay nông nghiệp không lớn hơn tổng dư nợ; cùng ngân hàng cùng số chi nhánh mà khác nội dung thì dừng; dựng lại `gdd_ex29` từ Tmax ngày lệch không quá 0,01; dựng lại `days_gt30_year` phải trùng; bảng nhiệt, mưa đủ ô.

## 2. Định nghĩa

Ký hiệu: i ngân hàng, c hạt, t năm nóng, t−1 năm gốc. A = `LNAG` + `LNREAG` (thiếu nếu một ô trống). TL = `LNLSGR`. O = TL − A.

### 2.1 Dòng của bảng
Tổ chức có báo cáo 31/12 năm t, t = 1995…2024, là ngân hàng thương mại (`BKCLASS` thuộc N, NM, SM) ở t **hoặc** t−1, trụ sở ở 48 bang hoặc DC. Trụ sở (bang, hạt, vùng) lấy ở báo cáo t−1; không có báo cáo t−1 thì lấy ở t. Mã hạt trụ sở = mã bang (từ `STALP`) + `CNTYNUM` ba chữ số, đã đổi mã như mục 2.5; trống thì để rỗng. `division` là chín vùng của Cục Điều tra Dân số. "t−1" là **đúng** năm liền trước, không phải báo cáo trước đó gần nhất. Dòng bị loại vẫn nằm trong bảng.

### 2.2 Vào mẫu
`vao_mau` = 1 khi không mắc lý do nào. `ly_do_loai` là lý do **đầu tiên** mắc phải, theo đúng thứ tự và đúng chữ này:
1. `không có báo cáo cuối năm t−1`
2. `năm t−1 không phải ngân hàng thương mại`
3. `năm t−1 không phải ngân hàng cộng đồng` (`CB` khác 1)
4. `Connecticut` (trụ sở ở CT, hoặc có tiền gửi > 0 ở mã **gốc** bắt đầu bằng 09, ngày 30/6 năm t−1)
5. `chưa đủ ba báo cáo nền trước năm t−1`
6. `thiếu biến nền`
7. `không có tiền gửi chi nhánh ngày 30/6 năm t−1`
8. `tiền gửi không ghép được với hạt nào có nhiệt và mưa`
9. `thiếu vay nông nghiệp hoặc tổng dư nợ ở t hay t−1`
10. `tổng dư nợ không dương ở t hay t−1`

Thiếu biến kiểm soát ở t−1 không phải lý do loại. Năm t chỉ làm mất dòng qua lý do 9, 10 và qua việc không còn báo cáo; phải đếm và in từng năm.

### 2.3 Biến nền
Báo cáo dùng được: ngân hàng thương mại, có A, `CHBAL`, `SC`, TL > 0, `ASSET` > 0. Với năm mốc M, lấy năm q ≥ M nhỏ nhất sao cho q, q+1, q+2 đều dùng được (**liền nhau**). Mọi biến nền là trung bình ba năm:
- `FS` = A/TL (0–1); `quy_mo_nen` = log `ASSET` − trung vị log `ASSET` của ngân hàng thương mại cộng đồng 48 bang + DC cùng năm; `thanh_khoan_nen` = (`CHBAL` + `SC`)/`ASSET`; `von_nen` = `EQ`/`ASSET`; A nền = A.
- `vi_do` = vĩ độ hạt trụ sở ở báo cáo q+2, **chỉ tra trong các hạt có trong bảng nhiệt** (`hat.csv`). Trụ sở ngoài 48 bang, hay trống mã hạt ở báo cáo đó, thì trống. Điều này không đổi mẫu chính: trụ sở ngoài 48 bang không có dòng trong bảng. `nen_nam_dau` = q, `nen_nam_cuoi` = q+2.
- Vào mẫu khi q + 2 < t − 1.

| Bản | M | Năm nóng đầu | Ở đâu |
|---|---|---|---|
| chính | 1991 | 1995 | `bang30.parquet` |
| để so (chạm năm gốc 1994) | 1992 | – | chỉ cột `FS_9294` |
| mẫu từ 2001 | 1997 | 2001 | `nen_tu_2001.parquet` |
| nửa sau | 2006 | 2010 | `nen_nua_sau.parquet` |

`FS_t4_t2` của dòng (i, t) = trung bình A/TL ở 31/12 các năm t−4, t−3, t−2; trống khi một trong ba không dùng được. Chỉ để đối chứng.

### 2.4 Nhóm gốc và chuẩn hoá
Nhóm gốc của một bản nền (M, năm nóng đầu F = M + 4): ngân hàng có q = M và ở năm F không mắc lý do nào **khi chỉ xét thông tin tới 31/12 năm F−1** (lý do 1–8; A và TL > 0 ở F−1). Không đòi có báo cáo năm F. z = (giá trị − trung bình của nhóm gốc)/độ lệch chuẩn của nhóm gốc (chia n−1), mỗi ngân hàng một lần, áp cho **mọi** ngân hàng: `z_quy_mo`, `z_thanh_khoan`, `z_vi_do`, `z_von`.

### 2.5 Địa bàn, nhiệt, mưa
- Trọng số của dòng (i, t): tiền gửi > 0 ngày 30/6 năm t−1, cộng theo hạt sau khi đổi mã. Ghi tỷ phần không ghép được trên **mọi** tiền gửi trước, rồi mới chia cho phần ghép được. Dòng không có tiền gửi ghép được thì cả dòng bằng 0.
- Đổi mã cũ → mới: 12025→12086, 46113→46102, 51515→51019, 51560→51005, 51780→51083, 51123→51800, 46131→46071, 29193→29186, 32025→32510, 30113→30031. In số dòng và số tiền từng trường hợp.
- `G` = Σ max(Tmax − 29, 0), tháng 4–9. `N30` = số ngày Tmax > 30, cả năm. Hạt × năm 1981–2025, số gốc, chưa trừ gì.
- `mua_z` của hạt = (mưa tháng 4–9 − trung bình 1981–1994 của hạt)/100, tính từ mm. **Không chia độ lệch chuẩn**, dù tên cột cũ có chữ z. Của ngân hàng: `mua_z` = Σ w × giá trị hạt; `mua_z2` = Σ w × (giá trị hạt)². Bản đối chứng `mua_sd`, `mua_sd2`: thay 100 bằng độ lệch chuẩn 1981–1994 (chia n−1).
- +1°C, một con số cho mọi mẫu: với hạt c, năm y trong 1981–1994, số độ–ngày tăng thêm khi mọi ngày tháng 4–9 nóng thêm 1°C (với N30: số ngày cả năm có 29 < Tmax ≤ 30). Gán cho ngân hàng nhóm gốc 1991 bằng tiền gửi 30/6/1994, trung bình theo A nền, rồi trung bình 14 năm.
- Năm nóng phân vị 90: phân vị 90 có trọng số A nền của độ lệch so với mức thường 1981–1994, trên nhóm gốc × 14 năm; giá trị nhỏ nhất mà tổng trọng số từ dưới lên đạt 90%.

### 2.6 Ngô–đậu tương
Dòng USDA dùng: `SOURCE_DESC` SURVEY; `GROUP_DESC` FIELD CROPS; `STATISTICCAT_DESC` AREA PLANTED; `UNIT_DESC` ACRES; `PRODN_PRACTICE_DESC` ALL PRODUCTION PRACTICES; `UTIL_PRACTICE_DESC` ALL UTILIZATION PRACTICES; `DOMAIN_DESC` TOTAL; `REFERENCE_PERIOD_DESC` YEAR; `FREQ_DESC` ANNUAL; ba cấp COUNTY, AGRICULTURAL DISTRICT, STATE. Mỗi cây × nơi × năm lấy dòng ALL CLASSES (đậu khô: DRY EDIBLE, INCL CHICKPEAS); không có thì cộng các loại. Bỏ CHICKPEAS, FIELD CROP TOTALS và HAY & HAYLAGE (chỉ có số cấp bang). Không cộng dòng nào hai lần. "Mọi cây" của một khoảng ba năm = mọi cây có ít nhất một dòng cấp hạt trong ba năm đó.

**Trạng thái của MỘT CÂY ở mỗi hạt–năm**, xét theo thứ tự; dòng đầu tiên đúng thì dừng. "Chặn trên" là diện tích nhiều nhất hạt có thể có mà ta không thấy. Khu của hạt–năm: khu ghi ở dòng của hạt năm đó; hạt không có dòng nào năm đó thì lấy khu gặp nhiều nhất trong tệp.

| Tình huống | Trạng thái | Chặn trên |
|---|---|---|
| hạt có dòng, số bị che (chữ như `(D)`) | `an` | vô hạn |
| hạt có số riêng | `co_so` | 0 |
| khu có dòng `OTHER (COMBINED) COUNTIES` | `gop` | số của dòng đó |
| khu có dòng tổng, \|tổng của khu − tổng các hạt có tên\| ≤ 100 × (số hạt có tên + 1) | `khong` | 0 |
| khu có dòng tổng, chênh nhiều hơn thế | `ho` | phần chênh |
| khu có hạt có tên nhưng không có dòng tổng | `ho` | số của dòng khu 98 nếu bang có, không thì vô hạn |
| khu không có dòng nào của cây, bang có dòng khu 98 | `gop_khu` | số của dòng khu 98 |
| khu không có dòng nào, tổng các khu bằng số của bang (sai số 100 × (số khu + 1)) | `khong` | 0 |
| như trên nhưng không bằng, hoặc thiếu số để so | `ho` | phần chênh, hoặc vô hạn |
| USDA chỉ có số của cả bang | `chi_bang` (với ngô, đậu tương: `ho`) | xem điều 3 |
| USDA không có dòng nào của cây đó ở bang | `khong` | 0 |

Ký hiệu của hạt–năm: ND = ngô + đậu tương có số; T = tổng mọi cây có số; V = tổng chặn trên của các cây khác, không kể loại `chi_bang`. `C_cao` = ND/T, `C_thap` = ND/(T + V).

**C của hạt–năm** = (`C_thap` + `C_cao`)/2, chỉ khi đủ ba điều; không đủ thì trống, không phải 0:
1. ngô và đậu tương đều là `co_so` hoặc `khong`, và T > 0;
2. `C_cao` − `C_thap` ≤ 0,10;
3. ở bang đó, năm đó, các cây khác ngô và đậu tương mà USDA chỉ có số của cả bang chiếm không quá 5% tổng diện tích trồng của bang (cả hai lấy từ dòng cấp STATE, trên mọi cây sau khi bỏ ba loại ở trên).

Lý do của 0,10 và 5%: `PLAN.md` mục 4. C của hạt = trung bình các năm tính được trong ba năm nền: 1991–1993 (`C`), 1997–1999 (`C_9799`), 2006–2008 (`C_0608`). `C_thap`, `C_cao` của hạt (chỉ bản 1991–1993) = trung bình trên đúng các năm của C; hạt không có C thì trên mọi năm đủ điều 1. `C_gop` để so: chia đều số của mỗi nhóm gộp cho các hạt trong khu không có dòng của cây đó, cho mọi cây; trống khi ngô hay đậu tương là `an` hoặc `gop_khu`.

`C0` của ngân hàng = trung bình C theo tiền gửi ở năm đầu tiên vào mẫu, trên các hạt có C; `C0_chac` = tỷ phần **mọi** tiền gửi nằm ở các hạt đó, nên chỉ đếm hạt có mẫu số đủ. Trống khi không hạt nào có C. Trong `co_phu`: `C0_gop`, `C0_gop_chac` theo `C_gop`; `C0_thap`, `C0_cao`, `C0_hai_dau_chac` theo hai đầu, trên mọi hạt có hai đầu.

**r16 cần làm:** chạy lại hồi quy có C với `C0_gop`, `C0_thap`, `C0_cao` làm phép kiểm, in cạnh bản chính.

### 2.7 Kết quả
`SHR` = 100·A/TL; `DSHR` = `SHR` − `SHR_l1`; `DLA`, `DLO` = 100 × thay đổi log của A, O (trống khi không dương); `DLR` = `DLA` − `DLO`. `NPL_tong` = 10⁴·`NCLNLS`_t/TL_{t−1}; `NCO` = 10⁴·`NTLNLS`_t/TL_{t−1}; `NPL_nn` = 10⁴·(quá hạn ≥ 90 ngày + ngừng tính lãi của vay sản xuất nông nghiệp)_t/`LNAG`_{t−1}: dùng cặp `P9AG`, `NAAG` nếu đủ cả hai, không thì cặp `P9AGSM`, `NAAGSM`, không ghép chéo. Cột `bo_cot_nn` trong `co_phu` ghi cặp đã dùng ở năm t: `thường`, `nhỏ`, hoặc rỗng. `NPL_nn` chỉ là kết quả phụ: 2000/2001 phần lớn ngân hàng dùng cặp thường chuyển sang cặp nhỏ, và số 0 ở cặp nhỏ chưa rõ là không có nợ xấu hay không phải khai (`PLAN.md` mục 5). Đối chứng ở t−1: `log_ts_l1`, `thanh_khoan_l1`, `du_no_ts_l1`, `von_l1`. Không cắt đuôi biến nào.

### 2.8 Quán tính của nhiệt
Chỉ đọc nhiệt và bảng hạt, không đọc số nào của ngân hàng. X = `G` 1981–**2024** (T = 44 năm), trừ trung bình hạt, rồi trừ trung bình vùng × năm (trung bình đơn các hạt trong vùng).
- γ(k), k = 0…5: với mỗi năm t có đủ t−k, lấy trung bình trên các hạt của X_ct·X_c,t−k; rồi trung bình các năm đó. `tho` = γ(k)/γ(0).
- Bù phần lệch do trừ trung bình: V = (γ(0) + 2Σ_{k=1..5}(1 − k/T)γ(k)) / T / (1 − (1 + 2Σ_{k=1..5}(1 − k/T))/T). `diem` = (γ(k) + V)/(γ(0) + V), trễ 1…5.
- Khoảng 95% (`lo`, `hi`): 2.000 lần lấy có hoàn lại 11 khối 4 năm liền nhau; mỗi lần tính lại `diem`; khoảng = `diem` ± t₀,₉₇₅ với 10 bậc tự do × độ lệch chuẩn của 2.000 số × √(11/10). Dùng số ngẫu nhiên nên hai bản chỉ cần giống nhau trong 0,02.
- Cùng cách cho trung bình vùng và trung bình cả nước, để mô tả. Độ lệch chuẩn của ba phần: cả nước, vùng trừ cả nước, hạt trừ vùng × năm.
- Tương quan qua các năm giữa hai hạt, trung bình theo khoảng cách (0, 50, 100, 150, 200, 300, 400, 500, 750, 1.000, 1.500, 2.000, 6.000 km).

### 2.9 Năm 2025
Vay nông nghiệp cuối 2025 (`LNAG`, `LNREAG`, A, O) không nằm trong bảng nào, chỉ ở `de_danh_2025.parquet`. Nợ xấu, xoá nợ, tổng dư nợ, tài sản năm 2025 vẫn có ở `muc_nam.parquet`. Bài không mở và không dùng vay nông nghiệp năm 2025 (người dùng chốt 24/12, 02:32). Đặc tả r16 ghi thêm lúc 10:06 cùng ngày: bỏ hẳn 2025, tổn thất cộng dồn chỉ tới 6 năm. Vì vậy không phép nào của bài dùng số ngân hàng 2025; các dòng 2025 của `muc_nam.parquet` giữ lại chỉ để không đổi giao diện.

**Chỗ này khác `QUY_TAC_CHIA_DU_LIEU.md`.** Tệp quy tắc viết ngày 23/12, trục thời gian và R7 còn ghi "để dành, mở một lần sau cùng". Quyết định của người dùng ngày 24/12 đến sau và thay phần đó; mọi phần khác của tệp quy tắc còn nguyên.

## 3. Giao diện: tên tệp và cột cố định
Thư mục ra `R18_RA`, mặc định `~/Downloads/r18_ket_qua/`. `NGUON.json` ghi sau cùng: chưa có nó là kết quả chưa trọn.

- **`bang30.parquet`**, xếp theo `cert`, `year`, 46 cột theo thứ tự: `cert`, `rssdid`, `year`, `hq_state`, `hq_fips`, `division`, `cb_l1`, `vao_mau`, `ly_do_loai` (rỗng khi vào mẫu), `SHR`, `SHR_l1`, `DSHR` (điểm %), `A`, `A_l1`, `O`, `O_l1`, `TL`, `TL_l1` (nghìn USD), `DLA`, `DLO`, `DLR`, `trang_thai_A` (`0-0`, `0-duong`, `duong-0`, `duong-duong`, `thieu`), `NPL_tong`, `NPL_nn`, `NCO` (phần vạn), `FS`, `quy_mo_nen`, `thanh_khoan_nen`, `vi_do`, `z_quy_mo`, `z_thanh_khoan`, `z_vi_do`, `nen_nam_dau`, `nen_nam_cuoi`, `FS_9294`, `log_ts_l1`, `thanh_khoan_l1`, `du_no_ts_l1`, `mua_z` (**lệch so với trung bình 1981–1994, đơn vị 100 mm**), `mua_z2`, `C0`, `C0_chac`, `von_nen`, `z_von`, `FS_t4_t2` (0–1), `von_l1`.
- **`nen_tu_2001.parquet`**, **`nen_nua_sau.parquet`**, một dòng một ngân hàng: `cert`, `FS`, `quy_mo_nen`, `thanh_khoan_nen`, `vi_do`, `z_quy_mo`, `z_thanh_khoan`, `z_vi_do`, `nen_nam_dau`, `nen_nam_cuoi`, `vao_tu` (= max(năm nóng đầu, `nen_nam_cuoi` + 2)), `C0`, `C0_chac`, `von_nen`, `z_von`. Dòng thuộc mẫu đó: `vao_mau` = 1 và `year` ≥ `vao_tu`.
- **`W30.npz`** (scipy sparse; dòng khớp `bang30`, cột theo `hat.csv`); **`hat.csv`** (`fips`, `bang`, `division`, `vi_do`, `kinh_do`, xếp theo `fips`); **`G30.npz`** (`G`, `N30`, `mua_z`, `mua_mm`: hạt × năm; `nam` = 1981…2025).
- **`don_vi.json`**: `do_ngay_1C`, `ngay_gt30_1C`, `nam_dau` = 1981, `nam_cuoi` = 1994, `de_so`, `nam_nong_p90`, `cach_tinh`.
- **`hang_so.json`**: `nam_nen` = [1991, 1993], `nam_thoi_tiet` = [1981, 1994], `nam_don_vi` = [1981, 1994], `nguong_chinh` = 29, `don_vi_mua` = "100mm", `mua_tru_trung_binh` = true, `trong_so_tre` = 1, `ct_truoc_chuan_hoa` = true; và mọi hằng số khác kèm năm dùng để tính. **Chỉ ghi sau khi code đã kiểm từng điều trên số**, không chép từ tham số.
- **`hang_so_hat.csv`**: `fips`, `G_tb`, `G_sd`, `N30_tb`, `mua_tb_mm`, `mua_sd_mm` (1981–1994).
- **`muc_nam.parquet`** (số tuyệt đối, 1990–2025), **`de_danh_2025.parquet`**, **`co_phu.parquet`** (cùng thứ tự dòng với `bang30`: phần không ghép được, `ct_tru_so`, `ct_tien_gui`, `nhom_goc`, `ca_hai_nua`, `mua_sd`, `mua_sd2`, `bo_cot_nn`, `tp_sxnn_l1` = `LNAG`/`LNLSGR` ở t−1, `C0_gop`, `C0_gop_chac`, `C0_thap`, `C0_cao`, `C0_hai_dau_chac`, các cờ), **`quan_tinh_nong.json`**, **`ngo_dau_hat.csv`** (`fips`, `C`, `so_nam`, `trang_thai`, `C_gop`, `C_thap`, `C_cao`, `dien_tich_tb`, `ngo_dau_tb`, rồi `C`, `so_nam`, `trang_thai` có đuôi `_9799` và `_0608`), `kiem/`, `BAO_CAO_r18.md`. Hai bản viết độc lập so với nhau ở các tệp in đậm; cờ và bảng trong `kiem/` thì so số đếm.
- **`NGUON.json`**: khi một lần chạy có mã khác bắt đầu, bản cũ bị đổi tên thành `NGUON_cu.json` và báo cáo cũ thành `BAO_CAO_r18_cu.md`; không có `NGUON.json` thì bộ đọc phải từ chối. Các khoá: `ma_lan_chay`, `du_lieu_gia`, `tep_vao`, `tep_ra` (tên tệp → SHA-256), `code`.

**Phép thử bắt buộc:** bộ đọc `doc_r18.py` của gói r14 (P6, Hữu Anh; chép nguyên văn ở `code/doi_chieu_p6/`) phải đọc trọn tệp ra dựng từ dữ liệu giả, không sửa bộ đọc.

## 4. Bảng kiểm rò rỉ và các phép kiểm
**Chạy trước, hỏng một dòng là dừng, không ghi kết quả.** Kiểm trên con số, không kiểm nhãn:
1. Biến nền của cả ba bản, `FS_t4_t2`, ngô–đậu tương, trọng số tiền gửi, danh sách vào mẫu: tính lại chỉ từ các năm được phép, phải ra đúng số trong bảng; năm cuối của nền nhỏ hơn năm gốc đầu tiên của từng ngân hàng.
2. Mức thường của hạt, mưa, +1°C, nhóm gốc, hằng số chuẩn hoá: tính lại chỉ từ năm ≤ 1994 (bản từ 2001 và nửa sau: ≤ năm trước năm nóng đầu); thước chính là 29°C.
3. Phần học và phần chấm: không áp dụng ở gói này, ghi đúng như vậy.
4. Thay mọi số của các năm sau bằng số bịa: hằng số không đổi.
5. Quán tính của nhiệt tính lại chỉ từ nhiệt và bảng hạt.
6. Không dòng 2025 trong bảng chính; vay nông nghiệp 2025 trống ở `muc_nam`; quán tính dừng ở 2024.
7. Mỗi lần chạy, trước khi đọc dữ liệu thật: gài từng loại rò rỉ trên dữ liệu giả, bảng kiểm phải báo HỎNG đúng dòng.

**Các phép kiểm khác, in ra báo cáo:** (1) bảng dòng từ mọi tổ chức xuống mẫu cuối, theo năm, tổng phải khớp; số dòng mất vì năm t; tương quan thứ hạng giữa tỷ trọng nền và tỷ trọng ở t−2 từng năm. (2) Đứt gãy theo năm, dừng ở cặp 2023/2024; đánh dấu cặp lệch xa, nhìn kỹ 2000/2001 và 2011/2012; gồm cả nợ xấu, xoá nợ, `NPL_nn`, tỷ lệ số 0 và bộ cột của nó. (3) So `SHR_l1` với hai bảng cũ theo `rssdid` và năm. (4) Phần tiền gửi không ghép được theo năm và bang; bảng đổi mã hạt. (5) Hạt không có số USDA theo từng loại; từng khoảng năm có bao nhiêu hạt–năm có cây khác bị giấu, C lệch bao nhiêu so với `C_cao` và `C_gop`. (6) Quán tính của nhiệt; quán tính của tỷ trọng vay chỉ in để biết. (7) Ngân hàng mới, dư nợ nhảy trên 30%, đứt năm, đổi hạt, đổi lớp: đếm và đánh cờ, không loại.

## 5. Thử
Tệp gốc giả đúng tên, cột và bẫy của tệp thật: ngân hàng mới, đổi hạt, ô trống SM và không SM, hiệp hội tiết kiệm có số từ 2012, dòng trùng, hạt gộp, nhóm gộp nhiều khu, cây khác bị giấu, cây chỉ có số bang, sổ USDA không khép, dư nợ bằng 0, trụ sở trống mã hạt, đổi bộ cột nợ xấu, Connecticut hai hệ mã, đứt báo cáo. Đáp án của từng bẫy ghi tay trước khi chạy. Đối chiếu với một bản viết độc lập. Cố ý làm hỏng code để thử phép kiểm. Trên tệp thật chỉ kiểm cấu trúc. Thông số của dữ liệu giả không lấy từ kết quả trong mẫu.

`du_lieu_gia_chung/`: một bộ tệp gốc giả, hạt giống cố định, có mã băm, để hai bản viết độc lập chạy cùng một đầu vào. `dap_an/`: kết quả của code này trên bộ đó.

## 6. Tệp phải có
`PLAN.md`, `README.md`, `chay.sh` (một lệnh), `code/`, `TU_KIEM.md`, `PHUONG_PHAP.md`, `GHI_CHU.md`, `NHAT_KY_VIET.md`, `du_lieu_gia_chung/`, `dap_an/`. Không tạo `PLAN.sha256`.

---

# YÊU CẦU CHUNG CHO MỌI GÓI (lời người dùng, 23/12/2026, 10:08; bắt buộc, đứng trên mọi chỗ khác trong gói)

Nguyên văn: "chỉ cần viết code thôi nhé, còn việc chạy thực tế tôi sẽ tự chạy và lấy số liệu thật từ lần chạy của tôi, chỉ cần viết cho tôi xong toàn bộ code và code đảm bảo là đúng đủ và chuẩn chỉ logic từ đầu đến cuối, tôi chỉ việc chạy trên máy tôi thôi, và mọi báo cáo là dùng số liệu chạy trên máy tôi".

1. **Thử trên dữ liệu giả chỉ để biết code đúng.** Số từ lúc thử chỉ nằm trong `TU_KIEM.md`, có nhãn **DỮ LIỆU GIẢ**, không vào báo cáo, `PLAN.md` hay `README.md` như một kết quả.
2. **Phép mô phỏng mà bài sẽ trích số** (tỷ lệ báo nhầm, công suất, mức chênh nhỏ nhất bắt được, độ phủ của khoảng, phép 5 của r16, bản đếm quy tắc của r12, hiệu chuẩn D của r14 và r15) **phải nằm trong lệnh người dùng chạy**, có hạt giống cố định, chạy tiếp được khi đứt. Số trong báo cáo là số của lần chạy đó. Việc chọn cách kiểm vẫn theo đúng quy tắc đã ghi trước: `chay.sh` tự chạy hiệu chuẩn trên dữ liệu giả, tự áp quy tắc, rồi mới tới dữ liệu thật.
3. **Đủ từ đầu đến cuối:** kiểm tệp đầu vào, tính, bảng, báo cáo. **Một lệnh** `bash chay.sh`. Đứt giữa chừng thì gọi lại là chạy tiếp. Lỗi hay thiếu tệp thì dừng, nói rõ thiếu gì và lấy ở đâu. `README.md` có thời gian chạy ước lượng và cách đã đo.
4. **Báo cáo do code sinh ra** từ tệp kết quả của lần chạy, không gõ số bằng tay. In kèm: ngày giờ chạy, mã băm của code, mã băm (hoặc dung lượng và ngày sửa, nếu tệp quá lớn) của từng tệp đầu vào, và dữ liệu là thật hay giả. Báo cáo không được trộn số của lần chạy này với tệp kết quả cũ của lần khác.
5. **`TU_KIEM.md` nói rõ ba điều:** đã kiểm cái gì; kiểm bằng cách nào, gồm đối chiếu với một bản viết độc lập; cái gì chỉ kiểm được khi có dữ liệu thật.
6. **`PHUONG_PHAP.md`: phần nào trong bài cũng phải có phương pháp cụ thể.** Lời người dùng, 23/12, 10:42: "khi viết vào bài nghiên cứu thì chắc chắn là không thể bảo là AI làm cho chúng em được mà phải có methodlogy cụ thể như là thuật toán nào, phương pháp nào rồi các bước như nào để viết vào bài thì mới được". Viết sau khi code của gói đã xong, đúng theo những gì code làm, để nhóm dựa vào đó viết phần Methods:
   a. Tên phương pháp hoặc thuật toán, theo bài nào. Nguồn chưa mở ra đọc thì ghi "chưa kiểm".
   b. Đầu vào, mẫu, năm.
   c. Các bước theo thứ tự, công thức, tham số và lý do chọn.
   d. Cách kiểm và ngưỡng; ghi rõ đặt trước hay sau khi thấy kết quả nào.
   e. Tệp code, lệnh và hạt giống tạo ra từng số.
   f. Hạn chế.
   Tệp này không chứa số từ lần thử trên dữ liệu giả. Việc AI hỗ trợ viết code được khai báo riêng trong bài; tệp này không được viết như thể không có việc đó.


## 7. Làm rõ sau khi đối chiếu với bản viết độc lập (24/12/2026, 14:39)

Bản P3 của Thịnh viết chỉ từ đặc tả này. Trên dữ liệu giả, `bang30` trùng cả 43 cột so được, hai tệp nền, W30, G30, `don_vi` và mọi hằng số chuẩn hoá trùng trong 1e-8. Các chỗ đặc tả từng để ngỏ, nay ghi rõ theo đúng những gì code đã làm:

1. **2.8, khoảng 95%:** khối 4 năm **trượt**, bắt đầu ở bất kỳ năm nào trong 41 vị trí, không phải 11 khối cố định. Tích X_t·X_{t−k} đi theo năm t; không tạo cặp năm mới ở chỗ nối. Số vô hướng `diem` không phụ thuộc điều này.
2. **2.4:** ngân hàng có A = 0 vẫn thuộc nhóm gốc; chỉ cần có số A, và TL > 0.
3. **2.6:** không hạt nào có C thì `C0` trống, `C0_chac` = 0.
4. **2.3:** `FS` là trung bình ba tỷ số A/TL.
5. **2.6:** `dien_tich_tb`, `ngo_dau_tb` là trung bình mọi năm có số trong khoảng nền, kể cả năm không tính được C. Chỉ để mô tả.
6. **Tên:** `division` là tên tiếng Anh của chín vùng (East North Central…). `muc_nam` gồm ngân hàng thương mại, và tổ chức khác nếu có dòng trong `bang30`.
