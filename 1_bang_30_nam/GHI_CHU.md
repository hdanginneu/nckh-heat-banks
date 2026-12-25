# Ghi chú của người viết code r18

Chỗ nào đặc tả (`DAC_TA.md`) sai, thiếu, hoặc phải hiểu thêm thì ghi ở đây, kèm cách đã làm và lý do. Số đếm trong tệp này là số về **cấu trúc tệp** (năm, mã, ô trống), không phải kết quả.

## 1. Chỗ đặc tả chưa đúng hoặc chưa đủ

1. **Bảng `bang30` không có số của năm t+1**, mà tổn thất cộng dồn cần các năm sau. Đã thêm `muc_nam.parquet`: số tuyệt đối của từng ngân hàng ở mọi báo cáo 1990–2025. r16 lấy tổn thất cộng dồn từ tệp này (từ 24/12, 10:06 chỉ tới năm 2024). Riêng vay nông nghiệp (và O = TL − A) của năm 2025 để trống ở đây, vì bài không dùng số đó; số nằm ở `de_danh_2025.parquet` và không gói nào đọc.
2. **"Hiệp hội tiết kiệm không báo vay nông nghiệp trước 2012" chỉ đúng với lớp SL và SB.** Tới 2010 hai lớp này trống hoàn toàn; năm 2011 trống 93–94%; từ 2012 không trống. Ngân hàng tiết kiệm do bang cấp phép (lớp SI) có số gần như đủ suốt 1990–2025 (trống dưới 0,5% ở bốn năm đầu, sau đó không trống). Vì vậy tỷ lệ ô trống chung là 10–17% chứ không phải 100% của nhóm tiết kiệm. Vẫn loại cả ba lớp; lý do viết lại trong `PLAN.md`.
3. **"Các cây chính"** chưa nói là cây nào. Đã dùng mọi cây USDA xếp vào nhóm FIELD CROPS có diện tích trồng cấp hạt trong ba năm đo, để không phải tự chọn danh sách. Khoai tây và rau nằm ở nhóm khác của USDA. Cỏ khô không có diện tích **trồng** cấp hạt, chỉ có vài dòng cấp bang, nên không có trong mẫu số: hạt trồng nhiều cỏ khô sẽ có tỷ trọng ngô–đậu tương trông cao hơn.
4. **"Không coi là 0" cần một ngoại lệ.** Ở các năm đang dùng, số cấp hạt không có ô nào bị che và không có số 0 nào. Hạt không trồng đậu tương thì đơn giản là không có dòng. Bỏ hết các hạt đó sẽ mất gần như cả miền Tây. Cách làm: chỉ coi là 0 khi sổ của USDA khép kín (các hạt có tên cộng lại bằng đúng tổng của khu thống kê, và khu không có nhóm gộp), hoặc khi USDA không lập ước tính cây đó ở bang. Hạt có ngô hay đậu tương nằm trong nhóm gộp luôn để trống. Cây khác bị giấu: xem mục 7.
5. **Biến mưa của nhóm lấy mốc 1981–2004** (đã dò ra từ cột trung bình trong chính tệp đó), chồng lên mười năm của mẫu. Đã tính lại từ mưa gốc theo mốc 1981–1994, đơn vị 100 mm. **Cột vẫn tên `mua_z` nhưng không còn là số chuẩn hoá.**
6. **`mua_z2` là trung bình có trọng số của bình phương ở từng hạt.** Bảng cũ lấy bình phương của trung bình. Lý do ở `PLAN.md` mục 3. Với ngân hàng một hạt thì hai cách trùng nhau.
7. **Thanh khoản không có tiền bán vốn liên ngân hàng (fed funds sold).** Bảng cũ có cộng. Tệp FDIC đã tải không có cột này. Muốn thêm thì phải tải lại 36 năm. Tôi không thêm vì cột này chỉ là biến kiểm soát và phần còn lại đo cùng một thứ. Đây là chỗ khác bảng cũ, không phải lỗi.

## 1b. Chỗ quy tắc bản 2 phải hiểu thêm (24/12/2026)

1. **"Năm 1994 không nằm trong biến nền nào"** chỉ đúng với ngân hàng có từ đầu mẫu. Ngân hàng lập năm 1992 có ba năm đầu là 1992–1994; theo câu "ngân hàng mới: ba năm đầu, vào mẫu từ năm thứ năm" thì đó là nền của nó, và nó vào từ 1996. Năm gốc của nó là 1995, nên vẫn đúng câu gốc số 2. Đã làm theo cách này.
2. **Ba báo cáo nền phải liền nhau.** Bản trước cho phép bỏ qua ô trống rồi lấy báo cáo kế tiếp (1991, 1993, 1994). Như vậy nền chạm 1994 dù ngân hàng có từ đầu, và bộ đọc của gói r14 dừng khi gặp nền như thế. Nay lùi tới ba năm liền nhau kế tiếp. Trên tệp thật (đếm ngày 24/12, chỉ cấu trúc), 258.895 dòng ngân hàng thương mại 1990–2025 không có ô trống nào ở vay nông nghiệp, tổng dư nợ, tài sản, vốn, tiền mặt, chứng khoán, nợ xấu, xoá nợ hay cờ cộng đồng. Vì vậy thay đổi này chỉ chạm tới ngân hàng đứt năm báo cáo, có dư nợ bằng 0, hay đổi loại.
3. **Hằng số chuẩn hoá "tính trên chính các ngân hàng có nền 1991–1993".** Nếu lấy mọi ngân hàng từng vào mẫu thì việc ngân hàng nào có mặt lại phụ thuộc các năm sau. Đã dùng "nhóm gốc": đủ điều kiện vào mẫu 1995 xét bằng thông tin tới 31/12/1994. Nhóm này cũng dùng để tính +1°C.
4. **+1°C trước đây tính trên các dòng của mẫu.** Nay chỉ trên 1981–1994. Công cụ `tao_n30.py` của gói r14 tính số ngày bằng trung bình mọi hạt, còn ở đây nặng theo vay nông nghiệp nền, để hai đơn vị trong `don_vi.json` cùng một cách. Bản mỗi hạt nặng như nhau in ở `de_so`.
5. **Bỏ lý do loại "thiếu biến kiểm soát ở t−1".** Hồi quy chính không còn dùng các biến này, nên không được để chúng quyết ai ở trong mẫu. Báo cáo in số dòng trong mẫu bị trống từng biến.
6. **Bảng đứt gãy theo năm trước đây in cả cặp 2024/2025**, tức là in thay đổi vay nông nghiệp của năm để ngoài. Đã cắt ở 2023/2024 và có cổng chặn.
7. **Quán tính của nhiệt trước đây tính tới 2025.** Nay dừng ở 2024.
8. **Dòng 3 của bảng kiểm rò rỉ** (phần học, phần chấm) không áp dụng cho gói này. Báo cáo ghi đúng như vậy, không ghi ĐẠT.
9. **Mở năm 2025: đã bỏ.** Tôi đã viết và thử lệnh dựng bảng 2025, rồi người dùng bỏ phần này khỏi bài (24/12, 02:32). Code chuyển sang `code/khong_dung/`, không lệnh nào gọi tới. `QUY_TAC_CHIA_DU_LIEU.md` (R7) và trục thời gian của nó vẫn ghi "mở một lần sau cùng"; chỗ đó nay không còn đúng. Tệp quy tắc có mười một bản giống hệt nhau ở các gói và các thư mục giao cho đồng đội; sửa riêng bản ở đây thì các gói đọc hai luật khác nhau. Tôi không sửa. `DAC_TA.md` mục 2.9 nói rõ quyết định sau thay phần nào. **Câu đề nghị cho người giữ tệp**, thay dòng 2025 của trục thời gian và cả mục R7 về phần để dành: "2025: không phép nào của bài dùng số ngân hàng năm 2025 (người dùng quyết ngày 24/12/2026, 02:32 và 10:06, sau khi đã thấy số tới 2024). Bài nói thẳng là có số 2025 mà không dùng."
10. **Lý do dừng ở 2024 yếu đi khi không mở 2025.** Trước đây lý do là để dành. Nay chỉ còn: 30 mùa hè chia đúng sáu khối 5 năm, và quyết định đặt sau khi đã thấy số tới 2024. `PLAN.md` ghi đúng như vậy. Nhóm nên chuẩn bị câu trả lời khi bị hỏi vì sao có số 2025 mà không dùng.

## 2. Chỗ đặc tả để ngỏ, đã quyết

- **Trụ sở là của báo cáo t−1**, cả bang, hạt và vùng. Đặc tả chỉ ghi `hq_state`, `hq_fips`. Mọi thứ dùng để chọn mẫu đều đo ở t−1 thì trụ sở cũng vậy.
- **Dòng nào có trong bảng:** tổ chức có báo cáo năm t và là ngân hàng thương mại ở t **hoặc** ở t−1. Nếu chỉ lấy theo năm t thì ngân hàng đổi sang tiết kiệm trong năm t biến mất khỏi bảng mà không có lý do nào được ghi.
- **Ngân hàng đổi sang tiết kiệm trong năm t, từ 2012:** dòng của năm đó vẫn ở trong mẫu, vì loại xét ở t−1 và có số vay nông nghiệp. Trước 2012 thì dòng đó mất vì "thiếu vay nông nghiệp".
- **`C0` chỉ có ở ngân hàng từng vào mẫu**, vì định nghĩa là "năm đầu của ngân hàng trong mẫu".
- **`nen_nua_sau.parquet` và `nen_tu_2001.parquet` có một dòng mỗi ngân hàng**, thêm cột `vao_tu` (năm sớm nhất được vào mẫu đó). Dòng thuộc mẫu đó = `vao_mau` bằng 1 và `year ≥ vao_tu`. `C0` trong tệp này lấy ở năm đầu của ngân hàng trong mẫu đó và theo diện tích trồng của đúng ba năm nền, nên khác `C0` của `bang30`.
- **Ngân hàng trong mẫu mà A = 0** vẫn giữ. `DLA`, `DLR`, `NPL_nn` của họ để trống.

## 3. Điều cần biết khi đọc bảng

- **Ngân hàng biến mất trong năm t không có dòng.** Sáp nhập hay đóng cửa trước 31/12 năm t thì không còn báo cáo để đo. Nếu mùa nóng làm ngân hàng yếu bị mua lại thì bảng không thấy điều đó. Báo cáo mục 7 đếm số ngân hàng này theo năm.
- **Ngân hàng mới chỉ vào từ năm thứ năm.** Kết luận không nói gì về bốn năm đầu của một ngân hàng.
- **Trọng số là tiền gửi, không phải tiền cho vay.** Không có số cho vay theo hạt cho mọi ngân hàng.
- **Tiền gửi bằng 0 ở Connecticut không làm mất dòng.** Chi nhánh có tiền gửi 0 không góp trọng số nên không kéo thời tiết nơi đó vào.
- **Cờ `CB` do FDIC đặt.** Cách FDIC đặt cờ cho các năm cũ: **chưa kiểm**. Nếu FDIC tính lại cờ cho các năm cũ bằng định nghĩa đặt về sau thì cờ của năm t−1 vẫn tính từ số của năm t−1, nhưng định nghĩa thì mới hơn.
- **Dấu "lệch xa"** ở mục 2 của báo cáo có thể bật với những thay đổi rất nhỏ, khi thước đo đó hầu như không đổi ở các năm khác. Đọc con số trước khi đọc dấu.
- **Trụ sở trống mã hạt:** 11 dòng, đều của **một** ngân hàng thương mại ở Delaware (số FDIC 57203), 2001–2011. Báo cáo nền thứ ba của nó rơi vào khoảng này nên không có vĩ độ, và nó bị loại ở mọi năm vì "thiếu biến nền". `hq_fips` để trống. Dòng vẫn dùng được khi có tiền gửi, vì nhiệt gán theo chi nhánh; bản gán theo trụ sở của r14 tự bỏ các dòng này.
- **Vĩ độ chỉ tra trong các hạt có nhiệt.** Đặc tả cũ ghi "vĩ độ hạt trụ sở", đọc theo chữ thì ngân hàng có trụ sở ở Alaska lúc đo nền vẫn có vĩ độ. Trên tệp thật, không ngân hàng nào có nền từ 1991 đo ở ngoài 48 bang rồi sau đó chuyển vào, nên hai cách hiểu cho cùng một mẫu chính (người soi đếm). `DAC_TA.md` 2.3 đã ghi đúng cách code làm.
- **`rssdid`** lấy ở năm t. So với bảng cũ theo mã này; ngân hàng đổi mã sẽ rơi vào nhóm "chỉ có ở một bảng".

## 3b. Quán tính của nhiệt: chỗ đã phải sửa

- Bản đầu dùng công thức (T·r + 1)/(T − 3), vốn cho **một** chuỗi. Thử trên nhiệt giả nhiều hạt thì công thức này chỉnh quá tay: quán tính thật 0,7 ra khoảng 0,73. Với nhiều chuỗi gộp lại, chỉ còn phần lệch do trừ trung bình. Đã thay bằng cách tính lại đúng phần đó từ chính các tương quan đo được (hàm `bu_lech`).
- Khoảng lấy mẫu lại kiểu phân vị quá hẹp khi chỉ có hơn 40 năm. Đã đổi sang điểm giữa ± t nhân sai số lấy mẫu, bậc tự do = số khối − 1. Trên nhiệt giả, khoảng này gần mức 95% khi quán tính tới 0,5, và hẹp hơn mức đúng khi quán tính 0,7. Số cụ thể ở `TU_KIEM.md`.
- Bản đầu tìm độ dài L bằng cách khớp thẳng exp(−km/L) vào tương quan đã trừ trung bình vùng, ra L quá ngắn. Nay tính xem sau phép trừ đó thì tương quan phải là bao nhiêu rồi mới khớp (hàm `chon_L`).
- Hồi quy của r16 trừ thêm nhiều thứ khác (biến kiểm soát, năm × biến nền). Quán tính đo ở đây chỉ trừ trung bình hạt và vùng × năm, đúng như đặc tả.

## 4. Nguồn chưa mở ra đọc (**chưa kiểm**)

- Luật Cải cách Bảo hiểm Mùa màng Liên bang 1994: mức phủ thảm hoạ, năm vụ đầu tiên. Câu "từ vụ này việc nhận trợ cấp gắn với bảo hiểm" đã **bỏ** khỏi `PLAN.md`: theo trí nhớ, luật nông trại 1996 nới điều này, nên câu đó có thể chỉ đúng khoảng một năm. Muốn viết lại thì phải mở cả hai luật.
- Hướng dẫn của mẫu báo cáo FFIEC: ngân hàng nào phải khai mục nợ xấu vay nông nghiệp ở bộ cột nhỏ.
- Schlenker và Roberts 2009: ngưỡng 29°C với ngô, 30°C với đậu tương.
- Iglewicz và Hoaglin 1993: mốc 3,5 lần MAD.
- Bradley 1978: khoảng 2,5–7,5% cho tỷ lệ báo nhầm. Mới xem qua trang dẫn lại.
- Tài liệu về lấy mẫu lại theo khối, và về độ dài khối cỡ T mũ 1/3.

## 5. Tệp thêm, ngoài danh sách của đặc tả

| Tệp | Có gì |
|---|---|
| `nen_tu_2001.parquet` | biến nền 1997–1999 cho mẫu từ 2001, cùng cột với `nen_nua_sau.parquet` |
| `hang_so.json` | mọi hằng số và năm dùng để tính. Bước 7 ghi, sau khi bảng kiểm rò rỉ đã ĐẠT; giá trị lấy từ phép kiểm |
| `hang_so_hat.csv` | từng hạt: mức thường và độ lệch chuẩn 1981–1994 của độ–ngày, số ngày trên 30°C, mưa |
| `muc_nam.parquet` | số tuyệt đối theo ngân hàng × báo cáo, 1990–2025; vay nông nghiệp 2025 để trống |
| `de_danh_2025.parquet` | vay nông nghiệp cuối năm 2025, không gói nào đọc |
| `co_phu.parquet` | cùng thứ tự dòng với `bang30`: tỷ phần tiền gửi không ghép được, tiền gửi ở Connecticut, cờ nhóm gốc, cờ có ở cả hai nửa, mưa chia độ lệch chuẩn, bộ cột nợ xấu vay nông nghiệp (`bo_cot_nn`), tỷ phần vay sản xuất nông nghiệp ở t−1 (`tp_sxnn_l1`), ngô–đậu tương theo ba cách khác (`C0_gop`, `C0_thap`, `C0_cao`), cờ ngân hàng mới, sáp nhập, đứt năm, đổi hạt, đổi lớp, `C0_gop` |
| `quan_tinh_nong.json` | quán tính của nhiệt 1981–2024, trễ 1–5 năm, khoảng 95%; độ lệch chuẩn của ba phần cả nước, vùng, hạt; hai hạt cách nhau bao xa thì còn giống nhau. Khoá `chinh` là số r16 dùng |
| `ngo_dau_hat.csv` | tỷ trọng ngô–đậu tương, diện tích trồng bình quân và trạng thái của từng hạt, ba khoảng năm |
| `kiem/` | mọi bảng mà báo cáo đọc |

Bốn cột thêm ở cuối `bang30.parquet`: `von_nen`, `z_von` (vốn ở biến nền), `FS_t4_t2` (tỷ trọng ba năm gần), `von_l1` (vốn ở t−1). 42 cột cũ giữ nguyên tên và thứ tự.

## 6. Đã làm gì với tệp thật

Chỉ xem cấu trúc: tên cột, mã, số dòng, năm, tỷ lệ ô trống; đếm trạng thái của hạt trong tệp USDA ở ba khoảng năm; và thử các cổng đọc tệp (đủ dòng, không trùng, đủ ô, dựng lại độ–ngày và số ngày trên 30°C từ nhiệt độ ngày) để biết đạt hay không đạt. Đã chạy trọn gói trên bộ lai: mã, năm, chỗ trống thật; mọi số tiền và thời tiết bịa (`code/gia_lai.py`). Chưa dựng bảng nào từ số thật và chưa tính số nào nối thời tiết với ngân hàng.

## 7. Sửa sau bản soi độc lập (24/12/2026, sáng)

Chín điểm đều có thật. Cách sửa:

1. **Tỷ trọng ngô–đậu tương quá cao khi cây khác nằm trong nhóm gộp.** Tái hiện đúng số đếm của người soi (6.297, 5.771 và 4.928 hạt–năm ở ba khoảng). Nay tính hai đầu cho từng hạt; cách nhau quá 0,10 thì để trống, không thì lấy điểm giữa. Lý do ở `PLAN.md` mục 4. Khi sửa, thấy thêm hai chỗ hở cùng loại mà bản soi chưa nêu:
   - **Mã khu 98** là dòng gộp nhiều khu. Code cũ đọc nó như một khu bình thường, nên coi 143, 230 và 449 hạt–năm (ba khoảng) là không trồng ngô hay đậu tương, trong khi số của chúng nằm trong dòng này.
   - **Cây chỉ có số của bang**, nhiều nhất là lạc ở Alabama, Florida, Virginia 1991–1993. Không biết nằm ở hạt nào nên để trống cả bang–năm khi loại này chiếm quá 5% diện tích.
   - Độ phủ sau khi sửa, đếm trên tệp USDA thật (chỉ đếm ô có số): 4.534, 4.068 và 2.645 hạt–năm; 1.670, 1.594 và 1.225 hạt có C. Mức 0,10 đặt trước khi đếm; mức 5% đặt **sau** khi đã thấy loại cây này chiếm bao nhiêu ở từng bang và bang đó có bao nhiêu hạt; lý do là dùng cùng mức sai 0,05. Cả hai không nhìn số ngân hàng nào.
   - Hệ quả cho r16: mẫu chính của r16 (`C0_chac` ≥ 0,5) sẽ nhỏ hơn trước. Bao nhiêu thì chỉ biết khi chạy thật; báo cáo mục 5 in.
2. **Lý do chọn 1995.** Bỏ hai câu sai (nguồn bắt đầu từ 1990; tệp chi nhánh chỉ có từ 1994). Ghi thẳng 1995 trùng năm đầu của mẫu cũ.
3. **Bộ cột nợ xấu vay nông nghiệp đổi năm 2001.** Kiểm lại trên tệp thật: bộ thường 12,5% năm 2000, 1,7% năm 2001; mọi năm kề khác trong 1998–2012 có nhiều nhất 3 ngân hàng cộng đồng đổi kiểu này. Đã thêm cột, bảng và quy tắc dùng. Từ điển FDIC trên máy không nói ai phải khai bộ nhỏ, nên câu hỏi về số 0 **chưa trả lời được** ở đây.
4. **Kết quả cũ trông như còn đúng sau khi lần chạy mới dừng.** Bước 0 đổi tên `NGUON.json` và báo cáo cũ khi mã lần chạy khác. Thiếu tệp vào thì chưa tính được mã, nên chưa đổi tên; lời dừng vẫn nói thư mục đang giữ kết quả lần trước.
5. **Hai lý do loại chưa được thử.** Thêm ngân hàng bẫy 90030 (dư nợ 0 cuối 2005: dòng 2005 thử năm t, dòng 2006 thử năm t−1) và 90031 (trống mã hạt ở báo cáo nền thứ ba). Thêm 90032 đổi bộ cột năm 2001.
6. **Tên cột của USDA** ghi vào `DAC_TA.md` mục 1; tệp giả nay điền `STATE_FIPS_CODE`. Trên tệp thật cột này bằng `STATE_ANSI` ở mọi dòng diện tích trồng có cả hai.
7. **Vĩ độ:** ghi đúng quy tắc code làm, không đổi code.
8. **Tệp quy tắc còn ghi mở 2025:** xem mục 1b, điểm 9.
9. **Đường dẫn tương đối:** `chay.sh` đổi mọi biến `R18_*` thành đường dẫn đầy đủ trước khi làm việc khác.
