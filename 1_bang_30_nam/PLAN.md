# r18: bảng 30 năm 1995–2024, mỗi lựa chọn và lý do

**Gói này làm gì.** Từ các tệp gốc công khai, dựng một bảng: mỗi dòng là một ngân hàng ở một năm. Bảng cho biết ngân hàng cho nông dân vay bao nhiêu, nợ xấu bao nhiêu, và năm đó nơi ngân hàng hoạt động nóng bao nhiêu. Gói r16 và r14 chỉ đọc bảng này. Gói này **không** tính mối liên hệ nào giữa nóng và ngân hàng.

**Khi nào các quy tắc này được đặt.** Ngày 23 và 24/12/2026, **sau** khi nhóm đã thấy kết quả của hai mẫu cũ (1995–2006 và 2007–2024). Hai bảng cũ không còn dùng trong bài. Bài viết phải nói câu này.

**Quy tắc cao nhất** về chia dữ liệu là `QUY_TAC_CHIA_DU_LIEU.md` (bản 2). Hai câu gốc của nó:
1. Thước đo và hằng số thời tiết lấy từ trước năm 1995. Từ 1995 trở đi chỉ để đo và chấm.
2. Biến nền của mỗi ngân hàng đo trước năm gốc của chính ngân hàng đó.

**Vài chữ dùng nhiều lần.**
- *Năm t*: năm có mùa hè đang xét. *Năm t−1*: năm liền trước, còn gọi là *năm gốc*, vì kết quả là thay đổi từ t−1 tới t.
- *Báo cáo cuối năm*: số liệu ngày 31/12 mà ngân hàng nộp, do FDIC công bố.
- *Tỷ trọng vay nông nghiệp*: (vay sản xuất nông nghiệp + vay bảo đảm bằng đất nông nghiệp) chia cho tổng dư nợ.
- *Biến nền*: đặc điểm của ngân hàng, đo một lần lúc đầu rồi giữ nguyên.
- *Nhóm gốc*: các ngân hàng có nền đúng 1991–1993 và đủ điều kiện vào mẫu năm 1995, xét bằng thông tin tới 31/12/1994.
- *Độ–ngày trên 29°C*: mỗi ngày lấy phần nhiệt độ cao nhất vượt 29°C, rồi cộng các ngày. Ngày 31°C góp 2, ngày 28°C góp 0.
- *Rò rỉ*: một con số được phép biết trước lại chứa thông tin của lúc sau.

Chữ **[chưa kiểm]** nghĩa là chưa mở nguồn ra đọc. Trước khi đưa vào bài phải mở nguồn.

## 1. Mẫu: năm nào, ngân hàng nào

| Lựa chọn | Quy tắc | Vì sao | Nếu làm khác thì sao | Kiểm ở đâu |
|---|---|---|---|---|
| Năm đầu | 1995 | Vụ đầu tiên theo Luật Cải cách Bảo hiểm Mùa màng Liên bang 1994, luật đưa vào mức phủ thảm hoạ **[chưa kiểm, phải mở luật trước khi trích]**. Mức trợ giá sau này còn đổi, nhất là từ 2001 **[chưa kiểm]**, nên chỉ được viết "cùng một luật khung, mức trợ giá có đổi". **Nói thật về thứ tự:** 1995 cũng là năm đầu của mẫu cũ 1995–2006. Năm này có trước, lý do viết sau | Bắt đầu sớm hơn thì gộp hai chế độ bảo hiểm khác nhau. **Không** được viết là vì thiếu số: nhóm đã tải báo cáo FDIC từ 1990, nên mẫu từ 1994 với nền 1990–1992 vẫn làm được. Tệp chi nhánh từng năm nhóm tải từ 1994; tệp 1987–1993 của FDIC cũng đã có trên máy nhưng gói không đọc, vì năm gốc đầu tiên là 1994. Bắt đầu muộn hơn thì mất năm | `kiem/cac_mau.csv` |
| Năm cuối | 2024 | 1995–2024 là 30 mùa hè, chia vừa đúng sáu khối 5 năm mà r16 dùng khi tráo. Năm 2025 để ngoài. Nhóm từng định giữ 2025 để mở một lần sau cùng; ngày 24/12/2026 người dùng bỏ phần mở đó khỏi bài. Bài phải nói thẳng: có số năm 2025 mà không dùng, và quyết định này đặt sau khi đã thấy số tới 2024 | Thêm 2025 thì có 31 mùa hè, không chia đều thành khối nào. **Không** được viết "dừng ở 2024 vì cần báo cáo của năm sau": thay đổi tỷ trọng chỉ cần số của chính năm đó | bảng kiểm rò rỉ, dòng 6 |
| Phần để ngoài | Vay nông nghiệp cuối năm 2025 bị xoá khỏi mọi bảng. Nợ xấu và xoá nợ năm 2025 vẫn nằm trong `muc_nam.parquet` | Trước đây tổn thất cộng dồn 7 năm của mùa hè 2019 cần số này. Theo đặc tả r16 (24/12, 10:06), người dùng bỏ hẳn 2025 và tổn thất còn cộng tới 6 năm, nên **không phép nào của bài còn dùng số ngân hàng 2025**. r18 giữ nguyên tệp vì tên và cột đã cố định | Xoá thêm dòng 2025 ở đây thì đổi giao diện mà các gói khác đang đọc | vay nông nghiệp 2025 bị xoá khỏi `muc_nam.parquet`, nằm riêng ở `de_danh_2025.parquet` |
| Một nguồn cho cả kỳ | Báo cáo cuối năm của FDIC, 1990–2025 | Cùng tên biến, cùng một nơi chuẩn hoá. Hai bảng cũ của nhóm nối nhiều tệp ở 2000/2001 và 2004/2005; chỗ nối có thể bị nhầm là một thay đổi thật | Nối nhiều nguồn thì phải chứng minh chỗ nối không tạo ra kết quả | báo cáo, mục 2 (đứt gãy) và mục 3 (so với bảng cũ) |
| Chia đôi để so | 1995–2009 và 2010–2024 | Chia đôi 30 năm thì không phải chọn mốc nào | Chọn một mốc theo sự kiện thì phải biện hộ cho mốc đó | `kiem/cac_mau.csv` |
| Mức chênh hai nửa | Cùng nền 1991–1993, chỉ ngân hàng có ở cả hai nửa (cờ `ca_hai_nua`) | Khi đó hai nửa chỉ còn khác thời kỳ, không khác ngân hàng và không khác cách đo nền | Đổi cả nền lẫn ngân hàng thì không biết chênh vì đâu. Bản nền 2006–2008 in cạnh để thấy phần do nền cũ | `co_phu.parquet` |
| Bang | 48 bang liền nhau và thủ đô | Bảng nhiệt chỉ có các nơi này | Alaska, Hawaii không có nhiệt cùng cách đo | báo cáo, mục 1 |
| Loại ngân hàng | Ngân hàng thương mại (lớp N, NM, SM của FDIC) ở năm t−1 | Hiệp hội tiết kiệm và ngân hàng tiết kiệm liên bang (lớp SL, SB) để trống ô vay nông nghiệp gần như hết trước 2012, rồi có số ở mọi tổ chức từ 2012. Nếu lấy cả hai lớp này thì mẫu đổi thành phần đúng vào 2011/2012. Ngân hàng tiết kiệm do bang cấp phép (lớp SI) có số suốt kỳ, nhưng vẫn loại: giữ một loại tổ chức tiết kiệm mà bỏ hai loại kia thì không có lý do nào để nêu | Coi ô trống là 0 thì tỷ trọng nhảy lên giả ở 2012 | báo cáo, mục 2, bảng "Tổ chức khác" |
| Ngân hàng cộng đồng | Cờ `CB` của FDIC bằng 1 ở năm **t−1** | Ngân hàng cộng đồng cho vay quanh nơi có chi nhánh, nên nhiệt của địa bàn đo đúng cái họ chịu. Dùng t−1 để không chọn mẫu theo điều xảy ra trong hay sau mùa nóng | Dùng cờ của năm t: ngân hàng lớn lên hay bị mua vì cú nóng sẽ bị lấy ra khỏi mẫu, làm lệch kết quả | bảng kiểm rò rỉ, dòng 1; tự kiểm E |
| Trụ sở, bang, vùng | Theo báo cáo cuối năm t−1 | Cùng lý do: đo trước mùa nóng | Ngân hàng dời trụ sở trong năm t bị tính sang vùng mới | tự kiểm B, ngân hàng 90006 |
| Dòng mất vì năm t | Ngân hàng đủ điều kiện ở t−1 nhưng cuối năm t không còn báo cáo, hoặc để trống vay nông nghiệp, thì mất. **Đếm và in từng năm** | Không có số thì không có gì để đo. Đây là chỗ duy nhất năm t quyết định ai ở trong mẫu | Giấu đi thì người đọc không biết mẫu chỉ gồm ngân hàng sống tới cuối năm | báo cáo, mục 1; `kiem/1_mat_o_nam_t.csv` |
| Connecticut | Loại dòng có trụ sở **hoặc** có tiền gửi ở Connecticut, nhận trên mã hạt gốc | Bang này đổi từ tám hạt sang chín vùng mới. Bảng nhiệt dùng mã mới, tệp chi nhánh trước 2023 dùng mã cũ, và không có phép đổi một–một | Giữ lại thì ngân hàng ở đây mất nhiệt tới 2022 rồi đột nhiên có nhiệt vào 2023. Lọc sau khi đã chia trọng số thì ngân hàng có chi nhánh ở đó lọt vào mẫu mà không ai thấy | báo cáo, mục 1; bảng kiểm rò rỉ, dòng cuối |
| Không loại vì sáp nhập, đứt năm | Chỉ đếm và đánh cờ | Sáp nhập có thể là hậu quả của mùa nóng xấu. Loại nó là chọn mẫu theo kết quả | Mất các ngân hàng gặp khó | báo cáo, mục 7; cờ ở `co_phu.parquet` |
| Không đòi 1.000 mẫu Anh ngô–đậu tương | Mẫu chính không có điều kiện này | Điều kiện cũ đo bằng diện tích bảo hiểm 1995–1998, nằm trong mẫu. **Nhóm chốt ngày 24/12.** Nếu muốn dùng, `ngo_dau_hat.csv` có sẵn diện tích trồng bình quân 1991–1993 (`ngo_dau_tb`), đo trước mẫu | Dùng số 1995–1998 để chọn mẫu là rò rỉ | `ngo_dau_hat.csv` |

**Mỗi dòng bị loại có đúng một lý do**, là lý do đầu tiên mắc phải theo thứ tự cố định (danh sách `LY_DO` trong `code/chung.py`). Thứ tự đi từ "không có gì để đo" tới "thiếu một biến". Đổi thứ tự không đổi mẫu cuối, chỉ đổi nhãn của dòng mắc nhiều lý do. Thiếu biến kiểm soát ở t−1 **không** còn là lý do loại, vì hồi quy chính không dùng các biến đó.

## 2. Biến nền

| Lựa chọn | Quy tắc | Vì sao | Nếu làm khác thì sao | Kiểm ở đâu |
|---|---|---|---|---|
| Đo ở đâu | Ba báo cáo cuối năm **liền nhau** đầu tiên dùng được kể từ 1991, lấy trung bình | Một báo cáo thì dễ trúng năm lạ. Năm 1991 là năm muộn nhất cho phép có đủ ba báo cáo mà vẫn vào mẫu từ 1995 | Một năm: nhiễu hơn. Năm năm: phải lùi về 1989, trước năm đầu nhóm đã tải (1990), và nền càng dài càng cũ | `kiem/nen.csv` |
| Liền nhau | Có ô trống hay đứt năm ở giữa thì lùi tới ba năm liền nhau kế tiếp | Ghép 1991, 1993, 1994 thì nền của ngân hàng này trải dài hơn và chạm năm 1994. Ngân hàng có từ đầu phải có nền đúng 1991–1993 | Bộ đọc của r14 cũng dừng khi nền bắt đầu ở 1991 mà không hết ở 1993 | tự kiểm A, ngân hàng 90003 và 90029 |
| Khi nào ngân hàng được vào mẫu | Cả ba báo cáo phải **trước** năm t−1 | Kết quả là thay đổi từ t−1 tới t. Nếu năm t−1 nằm trong biến nền thì cùng một con số ở cả hai vế, và phép hồi quy tự tạo ra một mối liên hệ giả | Nền 1992–1994 với năm 1995 mắc đúng lỗi này. Cột `FS_9294` giữ bản đó để r16 in xem lệch bao nhiêu | bảng kiểm rò rỉ, dòng 1 |
| Hệ quả | Ngân hàng có từ trước: nền 1991–1993, vào từ 1995. Ngân hàng mới: ba năm đầu, vào từ năm thứ năm | Suy ra từ các dòng trên. Ngân hàng lập năm 1992 có nền 1992–1994 và vào từ 1996: năm gốc của nó là 1995 nên không phạm quy tắc | — | tự kiểm A, ngân hàng 90002 |
| Ô trống | Không coi là 0 | Ô trống nghĩa là không báo | Coi là 0 thì ngân hàng nông nghiệp thành ngân hàng không cho nông dân vay | tự kiểm A và E |
| Mẫu từ 2001 | Nền 1997–1999 (`nen_tu_2001.parquet`) | Năm gốc đầu tiên là 2000 nên ba báo cáo phải kết thúc ở 1999 | — | bảng kiểm rò rỉ, dòng 1 |
| Nửa sau, bản in cạnh | Nền 2006–2008 (`nen_nua_sau.parquet`) | Năm gốc đầu tiên là 2009 nên phải kết thúc ở 2008 | — | như trên |
| Nền cũ dần | In tương quan thứ hạng giữa tỷ trọng nền và tỷ trọng ở từng năm t−2 | Nền 1991–1993 là bản chính vì đo sau thì có thể đã bị nóng làm đổi. Nhưng nền càng cũ càng kém đúng, nên phải cho thấy cũ tới đâu | Không in thì người đọc sẽ hỏi | báo cáo, mục 1; `kiem/nen_cu_dan.csv` |
| Bản đối chứng ba năm gần | `FS_t4_t2` = trung bình tỷ trọng ở t−4, t−3, t−2 | Mới hơn nền 1991–1993 mà vẫn không chứa năm gốc t−1. **Có thể đã bị nóng của các năm trước làm đổi**, nên chỉ là đối chứng | Dùng làm bản chính thì tác động của mùa hè cũ lẫn vào biến chia nhóm | luật của bảng: ở năm đầu tiên được vào mẫu, số này bằng đúng tỷ trọng nền |
| Quy mô | Log tổng tài sản trừ trung vị của ngân hàng cộng đồng cùng năm | Ngân hàng vào mẫu ở năm khác nhau. So với bạn cùng năm thì lạm phát không làm ngân hàng mới trông lớn hơn | Dùng số tuyệt đối thì "quy mô" lẫn với "năm vào mẫu" | bản viết độc lập |
| Thanh khoản | (tiền mặt và tiền gửi tại tổ chức khác + chứng khoán) / tài sản | Phần tài sản có thể đổi ra tiền nhanh. Hai cột này có số ở mọi ngân hàng thương mại, mọi năm | Khác bảng cũ: không cộng tiền bán vốn liên ngân hàng, vì tệp gốc đã tải không có cột đó | bản viết độc lập |
| Vốn | Vốn chủ sở hữu / tài sản, cùng ba báo cáo nền | r16 chia nhóm ngân hàng theo vốn; vốn ở t−1 có thể đã bị nóng làm đổi nên chỉ là đối chứng (`von_l1`) | — | bản viết độc lập |
| Vĩ độ | Vĩ độ hạt trụ sở ở báo cáo nền thứ ba, tra trong `hat.csv` (các hạt có trong bảng nhiệt). Trụ sở ngoài 48 bang hay trống mã hạt thì để trống | Nhóm **chọn** trụ sở: cùng một báo cáo với các biến nền khác, một ngân hàng một điểm. Biến này chỉ là biến kiểm soát; nơi ngân hàng gặp nóng thì đã đo bằng chi nhánh | Tính theo chi nhánh cũng làm được (tệp chi nhánh 1987–1993 có trên máy), nhưng phải đọc thêm một nguồn khuôn khác chỉ cho một biến kiểm soát. Dùng trụ sở của từng năm thì biến nền không còn cố định | tự kiểm B |
| Chuẩn hoá | Trừ trung bình, chia độ lệch chuẩn của **nhóm gốc**, rồi áp nguyên cho mọi ngân hàng vào sau. Bản từ 2001 và bản nửa sau có nhóm gốc riêng, chọn cùng cách | Hằng số không chứa thông tin sau 1994 | Tính trên mọi ngân hàng từng vào mẫu thì hằng số biết trước ai sẽ xuất hiện tới 2024. Chỉ đổi thang của hệ số, không đổi dấu hay p, nhưng quy tắc phải giữ ở mọi chỗ | bảng kiểm rò rỉ, dòng 2 và 4 |

## 3. Địa bàn và thời tiết

| Lựa chọn | Quy tắc | Vì sao | Nếu làm khác thì sao | Kiểm ở đâu |
|---|---|---|---|---|
| Địa bàn của ngân hàng | Tiền gửi chi nhánh theo hạt, ngày 30/6 năm t−1 | Đó là lần khai báo cuối cùng trước mùa nóng năm t. Tiền gửi cho biết ngân hàng thật sự hoạt động ở đâu | Tệp 30/6 năm t nằm giữa mùa nóng. Chỉ dùng trụ sở thì sai với ngân hàng nhiều hạt | bảng kiểm rò rỉ, dòng 1; tự kiểm B, ngân hàng 90006 |
| Tiền gửi không ghép được | Ghi tỷ phần mất **trước**, rồi mới chia lại cho tổng bằng 1. Không đặt ngưỡng loại, trừ khi mất hết | Chia lại trước thì phần mất bị che. Ngưỡng nào cũng phải biện hộ; ở đây in thẳng phần mất để người đọc xét | Đặt ngưỡng 98% như bảng cũ: thêm một con số phải giải thích | báo cáo, mục 4 |
| Mã hạt đổi | Đổi mã cũ sang mã của bảng nhiệt theo một bảng mười dòng, mỗi dòng có lý do | Hạt nhập vào hạt khác hoặc đổi tên thì đất vẫn ở đó | Bỏ qua thì ngân hàng ở đó bị tính là không có địa bàn | báo cáo, mục 4, in từng trường hợp |
| Thước đo nóng | Độ–ngày trên 29°C, tháng 4–9. **Luôn là thước chính của bài** (người dùng chốt 23/12, 21:39) | Lấy từ nghiên cứu đã công bố: Schlenker và Roberts 2009, khoảng 29°C với ngô, 30°C với đậu tương **[người trong nhóm phải mở bản gốc trước khi trích]**. Hạn chế: bài đó dùng năng suất tới 2005, trùng năm với mẫu, nhưng không dùng số liệu ngân hàng | Thước tự học của r12 chỉ để kiểm độ bền, không thay 29°C | dựng lại từ nhiệt độ từng ngày; bảng kiểm rò rỉ, dòng 2 |
| Số ngày trên 30°C (`N30`) | Đếm cả năm | Chỉ để r14 so với cách đo của bài khác | Không phải thước chính | dựng lại từ nhiệt độ từng ngày, phải trùng từng hạt–năm |
| Mức thường của hạt | Trung bình **1981–1994**. r16 trừ số này; `G30.npz` giữ số gốc | Hạt miền Nam luôn nóng hơn. Ngân hàng mở chi nhánh về phía nam sẽ trông như gặp một mùa hè nóng, dù thời tiết không đổi. Lấy trước 1995 để mức thường không chứa chính các mùa hè đang đo | Trừ trung bình của các năm trong mẫu thì mỗi mùa hè góp một phần vào mức mà nó bị so. r16 chạy bản đó làm đối chứng | `hang_so_hat.csv`; bảng kiểm rò rỉ, dòng 2 và 4 |
| Mưa | Mưa tháng 4–9 trừ trung bình 1981–1994 của hạt, đơn vị 100 mm. Cột vẫn tên `mua_z` | Cùng mốc với nhiệt. **Không chia độ lệch chuẩn**, vì độ lệch chuẩn tính từ 14 năm quá nhiễu | Bản chia độ lệch chuẩn 1981–1994 (`mua_sd` trong `co_phu.parquet`) để chạy đối chứng. Cột có sẵn của nhóm lấy mốc 1981–2004, chồng lên mẫu | bảng kiểm rò rỉ, dòng 2 |
| Mưa bậc hai | Trung bình của **bình phương ở từng hạt**, không phải bình phương của trung bình | Cả mưa quá nhiều lẫn quá ít đều hại cây, và hại ở từng hạt. Hạt này lụt, hạt kia hạn thì trung bình bằng 0 nhưng cả hai đều mất mùa | Bình phương sau khi gộp sẽ báo ngân hàng đó gặp mưa bình thường | bản viết độc lập |
| Đơn vị đọc kết quả | Số độ–ngày tăng thêm khi mọi ngày tháng 4–9 nóng thêm 1°C. Tính từ nhiệt độ từng ngày 1981–1994, trên nhóm gốc, tiền gửi 30/6/1994, nặng theo vay nông nghiệp nền | Người đọc hiểu "+1°C" chứ không hiểu "90 độ–ngày". Nặng theo vay nông nghiệp để con số nói về nơi có vay nông nghiệp. Một con số chung cho cả ba câu hỏi và mọi mẫu con | Tính trên các năm của mẫu thì đơn vị đổi theo mẫu. Ba cách tính khác in cạnh trong `don_vi.json` | tự kiểm B; bảng kiểm rò rỉ, dòng 2 và 4 |
| Năm nóng phân vị 90 | Phân vị 90 của độ lệch so với mức thường, trên nhóm gốc × 14 năm 1981–1994 | Cho biết một mùa hè nóng hiếm gặp thì lệch bao nhiêu. Chỉ in cạnh | — | `don_vi.json` |

## 4. Ngô và đậu tương

| Lựa chọn | Quy tắc | Vì sao | Nếu làm khác thì sao | Kiểm ở đâu |
|---|---|---|---|---|
| Đo khi nào | Đúng ba năm của biến nền: 1991–1993. Bản từ 2001: 1997–1999. Nửa sau: 2006–2008 | Trước mẫu, nên nông dân đổi cây vì nóng không làm đổi biến này. Năm 1994 là năm gốc nên cũng không được dùng | Bản trước lấy 1990–1994, có chứa năm gốc. Diện tích bảo hiểm 1995–1998 mà nhóm dùng trước đây nằm trong mẫu | bảng kiểm rò rỉ, dòng 1 |
| Tử số, mẫu số | Diện tích trồng ngô + đậu tương, chia tổng diện tích trồng **mọi** cây USDA xếp vào nhóm FIELD CROPS có số trồng cấp hạt. Trừ cỏ khô, vì cỏ khô không có diện tích trồng cấp hạt | Để USDA quyết danh sách cây, ta không phải chọn "năm cây lớn" hay "bảy cây lớn" | Chọn năm cây thì phải biện hộ vì sao năm | `kiem/cay_usda.csv` in danh sách |
| Hạt không có số | Để trống: chỉ có trong nhóm gộp, bị che, không có dòng, sổ không khép | USDA gộp các hạt nhỏ vào một dòng chung. Ta biết có diện tích ở đó nhưng không biết của hạt nào | Coi là 0 thì hạt trồng ít ngô bị ghi là không trồng | báo cáo, mục 5 |
| Khi nào mới được coi là 0 | Hạt không có dòng, khu thống kê không có nhóm gộp, **và** các hạt có tên cộng lại bằng đúng tổng của khu | Khi đó chính sổ của USDA nói phần còn lại bằng 0. Bang mà USDA không lập ước tính cây đó cũng vậy | Bỏ hết các hạt này thì mất gần như cả miền Tây, nơi có lúa mì mà không có đậu tương | tự kiểm B và E |
| Gán cho ngân hàng | Theo tiền gửi ở năm đầu của ngân hàng trong mẫu; ghi thêm tỷ phần tiền gửi ở hạt có số (`C0_chac`) | Cố định theo ngân hàng, đo trước cú nóng đầu tiên của ngân hàng trong mẫu | Tính lại hằng năm thì việc đổi địa bàn lẫn vào biến này | tự kiểm E |
| Cây khác bị giấu | Lúa mì, yến mạch hay cây khác của hạt cũng có thể nằm trong nhóm gộp. Tính hai đầu: `C_cao` coi phần giấu là 0; `C_thap` coi hạt nhận trọn số của mọi nhóm gộp có thể chứa nó. Hai đầu cách nhau quá **0,10** thì để trống; không quá thì C là điểm giữa | Ngô và đậu tương nằm trong nhóm gộp thì không coi là 0; cây khác cũng phải vậy. Coi là 0 thì C luôn bị đẩy lên, và bị đẩy ở nhiều hạt hơn trong các năm sau, khi USDA gộp nhiều hơn. **Vì sao 0,10:** khi đó C sai nhiều nhất 0,05, phương sai của sai số nhiều nhất 0,0025, bằng 3% phương sai của một tỷ trọng trải đều từ 0 tới 1. Hệ số của r16 với C bị kéo về 0 không quá khoảng 3%, nếu sai số không đi cùng C | Mức này đặt ngày 24/12/2026, **trước** khi đếm nó giữ lại bao nhiêu hạt. Báo cáo in số hạt giữ lại ở mức 0,05 và 0,20, và tỷ lệ phương sai tính trên C thật | báo cáo, mục 5; `kiem/cay_bi_giau.csv`; tự kiểm B, hạt 54001–54007 |
| Cây chỉ có số bang | Có cây USDA chỉ công bố cho cả bang, ví dụ lạc ở Alabama 1991–1993. Ở bang–năm mà các cây khác loại này chiếm quá **5%** diện tích trồng thì để trống | Không biết chúng nằm ở hạt nào nên không tính được hai đầu cho từng hạt. Dùng cùng mức sai 0,05, xét trung bình cả bang. Mức này đặt sau khi đã thấy loại cây này chiếm bao nhiêu ở từng bang, chưa nhìn số ngân hàng nào | Bỏ qua thì hạt trồng nhiều lạc bị ghi là gần như chỉ trồng ngô và đậu tương | như trên |
| Nhóm gộp nhiều khu | Dòng khu 98 "OTHER DISTRICTS AND COUNTIES COMBINED" cũng là nhóm gộp: khu không có dòng riêng mà bang có dòng này thì ngô, đậu tương ở đó là không biết | Số của các khu nằm chung một dòng | Bản trước coi là 0 | tự kiểm B (Bắc Carolina) và E |
| Hai đầu cho ngân hàng | `C0_thap`, `C0_cao` trong `co_phu.parquet`, tính trên mọi hạt biết cả ngô và đậu tương, kể cả hạt bị bỏ vì cây khác | r16 chạy lại với hai đầu và với `C0_gop` để biết kết quả có phụ thuộc cách xử lý này không | Chỉ chạy một bản thì người đọc không biết | báo cáo, mục 5 |
| Bản để so | `C0_gop` trong `co_phu.parquet`: chia đều diện tích của nhóm gộp cho các hạt không có tên | Cho biết việc bỏ trống các hạt đó ảnh hưởng bao nhiêu. Không dùng làm bản chính vì là số ta ước | — | báo cáo, mục 5 |

## 5. Kết quả của ngân hàng và biến kiểm soát

| Biến | Công thức | Vì sao |
|---|---|---|
| `SHR`, `DSHR` | 100 × A / TL; thay đổi từ t−1 tới t, điểm % | Đo cơ cấu cho vay |
| `DLA`, `DLO`, `DLR` | 100 × thay đổi log của A, của O = TL − A, và hiệu hai số | Khi mọi ngân hàng cùng giảm vay nông nghiệp một tỷ lệ thì `DLR` giống nhau ở mọi ngân hàng, còn `DSHR` thì khác. Trống khi A hoặc O không dương: không cộng thêm 1 vào tiền |
| `trang_thai_A` | 0–0, 0–dương, dương–0, dương–dương, thiếu | Phép log bỏ mọi dòng có số 0. Phải biết đã bỏ bao nhiêu và loại nào |
| `NPL_tong`, `NCO` | Phần vạn của TL ở t−1 | Mẫu số lấy trước mùa nóng. Chia cho dư nợ của t thì mẫu số cũng đổi vì nóng |
| `NPL_nn` | Phần vạn của vay sản xuất nông nghiệp ở t−1 | Như trên. Mỗi ngân hàng dùng trọn một bộ cột, không ghép ô của hai bộ. **Chỉ là kết quả phụ**, vì hai lý do ngay dưới |

**`NPL_nn` có hai chỗ yếu, bài phải nói.**
1. **Đổi bộ cột năm 2001.** Trong tệp thật, 12,5% ngân hàng thương mại dùng bộ cột thường năm 2000, còn 1,7% năm 2001; phần lớn chuyển sang bộ ngân hàng nhỏ đúng năm đó. Thay đổi của `NPL_nn` ở 2000/2001 có thể do cách báo cáo. Hiệu ứng năm chỉ trừ được phần chung. Cột `bo_cot_nn` trong `co_phu.parquet` ghi mỗi dòng dùng bộ nào; báo cáo mục 2 in tỷ lệ từng năm.
2. **Số 0 chưa rõ nghĩa.** Số 0 ở bộ cột nhỏ có thể là không có nợ xấu, hoặc là ngân hàng không phải khai mục đó. Từ điển của FDIC chỉ ghi "SMALL BKS", không ghi ai phải khai. Theo trí nhớ, mẫu báo cáo đòi khai khi vay sản xuất nông nghiệp vượt 5% tổng dư nợ **[chưa kiểm, phải mở hướng dẫn của mẫu FFIEC]**. Báo cáo mục 2 in tỷ lệ số 0 ở hai phía của mốc 5%.

**Quy tắc cho tới khi mở được hướng dẫn đó:** không kết luận nào của bài dựa riêng vào `NPL_nn`. In nó thì phải in kèm bảng bộ cột, và một bản chỉ gồm dòng có vay sản xuất nông nghiệp ở t−1 trên 5% dư nợ (cột `tp_sxnn_l1`). Kết quả nợ xấu chính là `NPL_tong` và `NCO`, có cùng một cột suốt kỳ.

| Biến | Công thức | Vì sao |
|---|---|---|
| Kiểm soát, **bản chính** | Biến nền nhân năm: `FS`, `z_quy_mo`, `z_thanh_khoan`, `z_vi_do` | Đo trước mọi năm gốc nên không thể bị nóng làm đổi |
| Kiểm soát, **chỉ đối chứng** | log tài sản, thanh khoản, dư nợ/tài sản, vốn, đều ở t−1 | Tổng dư nợ t−1 nằm ở cả hai vế, và các số này có thể đã bị nóng các năm trước làm đổi |

**Không cắt đuôi biến nào ở gói này.** Cắt đuôi phụ thuộc vào mẫu của từng hồi quy, nên r16 tính ngưỡng một lần trên mẫu của phép đó và nói rõ.

## 6. Độ dài khối khi tráo năm (r16 dùng)

Muốn biết một con số có phải do may rủi, r16 tráo thời tiết giữa các năm rồi tính lại. Nếu các mùa hè gần nhau giống nhau thì phải tráo cả khối năm liền, không tráo từng năm.

| Lựa chọn | Quy tắc | Vì sao | Nếu làm khác thì sao | Kiểm ở đâu |
|---|---|---|---|---|
| Khối 5 năm | Lấy khối ngắn nhất trong 1, 2, 3, 5, 6 năm mà tỷ lệ báo nhầm nằm trong 2,5–7,5% ở mọi thiết lập giả | **Nói thật về thứ tự:** số 5 có trước, quy tắc viết sau. Ngày 23/12/2026 nhóm thử nhanh khối 1, 2, 3, 5 năm trên chuỗi giả đơn giản, thấy 5 năm giữ được tỷ lệ báo nhầm, chọn 5, rồi mới viết quy tắc này. Khối 6 năm lúc đó chưa thử | Khối quá ngắn thì cắt đứt sự giống nhau giữa các năm và báo nhầm nhiều. Khối quá dài thì còn ít cách xếp, p nhỏ nhất không xuống thấp được | bước chọn khối của r16 thử lại trên bảng đúng cấu trúc, trước khi đọc kết quả ngân hàng, và có quyền bác số 5. Ra độ dài khác thì dùng độ dài đó và nói rõ. Không độ dài nào đạt thì mốc vẫn **không nới**: r16 in đủ mọi p kèm tỷ lệ báo nhầm và ghi rằng p chưa đủ tin cậy (người dùng chốt 24/12, 02:42) |
| Khoảng 2,5–7,5% | Lệch không quá một nửa so với mức 5% | Theo Bradley (1978). **Mới xem qua trang dẫn lại, chưa mở bài gốc.** Phải mở bài gốc trước khi trích | Nới khoảng để giữ số 5 là chọn cách làm theo kết quả; không được làm | r16 |
| Đo sự giống nhau giữa các năm | Tương quan của nhiệt hạt giữa năm t và t−1 … t−5, **1981–2024**, sau khi trừ trung bình hạt và trung bình vùng × năm, kèm khoảng 95% | Hồi quy của r16 đã trừ hai thứ đó, nên phải đo quán tính của phần còn lại. Lấy mọi năm tới 2024 vì càng nhiều năm càng chắc; không đọc 2025 vì năm đó để ngoài. Đây là ngoại lệ có kê tên của quy tắc "chỉ lấy trước 1995": số này không nhìn kết quả ngân hàng | Đo trên kết quả của ngân hàng thì cách tráo bị chọn theo kết quả | `quan_tinh_nong.json`; bảng kiểm rò rỉ, dòng 5 và 6 |
| Khoảng 95% | Lấy mẫu lại theo khối 4 năm liền nhau, 2.000 lần, hạt giống 18; cả nước một năm đi cùng nhau | Năm là đơn vị độc lập nhỏ nhất, vì các hạt cùng năm giống nhau. Bốn năm = số năm mũ 1/3, làm tròn | Lấy mẫu lại theo hạt thì coi 3.109 hạt là 3.109 lần thử, khoảng sẽ hẹp giả | tự kiểm B: thử trên nhiệt giả biết trước quán tính |

## 7. Bảng kiểm rò rỉ

Chạy trước mọi phép kiểm khác. **Hỏng một dòng là dừng, không tệp nào ra thư mục kết quả.** Bảy dòng theo `QUY_TAC_CHIA_DU_LIEU.md`; dòng 3 (phần học, phần chấm) không áp dụng vì gói này không học gì.

| Cách kiểm | Vì sao kiểm như vậy |
|---|---|
| Tính lại biến nền, hằng số, +1°C mà chỉ đưa vào các năm được phép, rồi so với bảng | Nhãn "1991–1993" có thể đúng mà số bên trong vẫn sai. Phải thử chính con số |
| Thay mọi số từ 1995 bằng số bịa rồi tính lại hằng số: phải y nguyên | Hằng số nào nhúc nhích là có dùng số của các năm sau |
| Mỗi lần chạy, cố ý gài từng loại rò rỉ trên dữ liệu giả, **trước khi mở dữ liệu thật**: bảng kiểm phải báo HỎNG đúng dòng | Phép kiểm chưa từng báo lỗi thì chữ ĐẠT không có nghĩa |

## 8. Cách tự soát khác

1. Tổng số dòng phải khớp ở từng bước, từng năm.
2. Bảng phải giữ mọi luật (báo cáo, mục 8). Sai một luật thì dừng.
3. Cặp năm nào lệch xa các cặp khác thì được đánh dấu để nhìn: vay nông nghiệp, tỷ trọng, nợ xấu, xoá nợ, nợ xấu vay nông nghiệp và bộ cột của nó. Không cặp nào bị sửa hay bỏ vì dấu đó.
4. Mọi con số trong báo cáo do code đọc từ bảng của đúng lần chạy đó.
5. Lần chạy có mã khác lần trước thì `NGUON.json` cũ bị đổi tên ngay ở bước 0. Lần chạy dừng giữa chừng thì không ai đọc nhầm kết quả cũ.
