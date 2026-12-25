# Phương pháp P5B · Một thước kiểm độ bền

Đây là mô tả quy trình thực thi. AI hỗ trợ viết và kiểm mã. Nhóm cần duyệt thiết kế, xác nhận nguồn và công bố việc sử dụng AI. Các tham số do gói đề xuất được phân biệt với quy tắc của nhóm trong GHI_CHU.md. Lệnh chạy đầy đủ là `bash chay.sh da-duyet`.

## 1. Lập bảng hạt–năm

`doc_du_lieu.py` dùng NASS SURVEY, thống kê YIELD cấp COUNTY, YEAR, TOTAL, mọi lớp và phương thức sản xuất, BU / ACRE. Chọn CORN dùng cho GRAIN và SOYBEANS mọi mục đích. Chỉ lấy giá trị dương hữu hạn, không đổi số bị ẩn thành 0. Hạt có mã FIPS 5 chữ số, không nhận dòng gộp thiếu mã. Đổi mã NASS 29193 thành 29186 theo bảng mã của gói, cần kiểm lại trước khi dùng thật. Loại mã 09 do Connecticut đổi địa giới. Ghi số hạt và số dòng bị loại theo nguồn trong ct.json. Số nhiệt là số hạt–năm, số BEA là ô có số, số RMA đếm sau gộp.

Thời tiết dùng Tmax ngày hạt và tổng mưa tháng 4–9. Kiểm mưa và nhiệt 29°C dựng lại sai lệch tối đa dưới 0,01 so với hai bảng tham chiếu, dừng nếu thiếu hoặc trùng. Mưa được trừ mức trung bình theo hạt, chia 100 mm rồi thêm bình phương. Trong điều chỉnh tham số, mốc mưa là phần khớp của từng vòng. Khi chấm dùng mốc 1981–1994. Khi khớp toàn giai đoạn dài, mô hình học trừ trung bình mưa 1951–1994. Các hệ số mưa, hiệu ứng hạt và nhóm × năm được khử riêng từng tập. Không thêm xu hướng riêng theo hạt vào cửa sổ hai năm.

## 2. Học và khóa

`chung.py` và `b1_hoc.py` sử dụng hồi quy bình phương nhỏ nhất không âm (NNLS) có phạt sai phân. Với k từ 23 đến 37°C bước 2 và m từ tháng 4 đến tháng 9, đặt

$$
X_{ctmk}=\sum_{d\in m}\max(T^{max}_{ctd}-k,0),\qquad H_{ct}=\sum_{m,k}X_{ctmk}b_{mk},\quad b_{mk}\ge0.
$$

Thước chuẩn có sáu hệ số 1 ở ngưỡng 29°C và 0 ở nơi khác. Tmax hạt đại diện đỉnh ngày, khác với tích lũy thời lượng trong ngày. Lưới bước 2°C bao quanh mốc chính và giới hạn số tham số. Ràng buộc hệ số mô tả tác hại tích lũy tăng và lồi, không thể học vùng nhiệt có lợi.

Với mỗi cây, loại dần dòng đơn lẻ ở hạt hoặc nhóm × năm. Trừ luân phiên các trung bình nhóm trên cùng tập dòng đến sai lệch dưới 10⁻¹¹ lần thang ban đầu (sàn 1), tối đa 1.000 vòng, rồi khử mưa và bình phương bằng bình phương nhỏ nhất. Dùng nguyên tắc Frisch–Waugh–Lovell cho cả log năng suất y và 48 đặc trưng. Cách làm riêng tạo hiệu ứng cây × hạt, cây × vùng × năm và hệ số mưa riêng cây. Xếp chồng hai cây, mỗi hàng chia cho căn số dòng của cây để mỗi cây có tổng trọng số như nhau. Gọi kết quả là X̃, ỹ.

$$
\min_{b\ge0}\ \|\tilde y+\tilde X b\|^2+\lambda\,s\,\|Db\|^2,
\qquad s=\|\tilde X\|_F^2/48.
$$

D lấy hiệu của hai tháng kề nhau tại cùng ngưỡng và hai ngưỡng kề nhau trong cùng tháng. Hệ số s giữ cường độ phạt tương đối theo năng lượng cột. Ghép thêm hàng √(λs)D với đích 0, giải scipy.optimize.nnls, tối đa 2.000 vòng. Dấu cộng vì đích là log năng suất, nhiệt tác hại làm năng suất giảm. Không có thành phần phạt về ngưỡng chuẩn.

Mốc phạt 10⁻⁶ được thêm sau khi T4 trượt với lưới bắt đầu ở 0,001. Hai dạng gồm chung một bộ tám hệ số cho mọi tháng hoặc 48 hệ số riêng. Lưới λ = 10⁻⁶, 10⁻³, 0,1, 10 bao quát gần tự do đến làm trơn mạnh. Chia 1981–1994 thành khối hai năm liền, xét lần lượt bảy khối, bỏ năm sát hai phía. Dạng học dài có 22 khối với cùng quy tắc. Mỗi cây yêu cầu tối thiểu nửa số năm khớp có năng suất hợp lệ theo từng hạt để giảm ảnh hưởng của hạt quá thưa. Khoảng đệm một năm hạn chế phụ thuộc sát ranh giới phần khớp và phần thử. Tối thiểu hóa trung bình sai số bình phương trên từng khối, hai cây nặng ngang nhau. Nếu bằng nhau lấy ứng viên sớm hơn trong lưới, xét chung tháng trước. Khớp lại trên toàn khoảng học. Không dùng dữ liệu ngân hàng hoặc đích sau 1994. Khóa bộ hệ số, mẫu hạt và sai số từng khối vào trong_so.json, kèm trong_so.sha256. Nếu toàn bộ trọng số bằng 0 thì dừng.

## 3. Chấm, không điều chỉnh lại thước

`b2_cham.py` dùng hai thước trên cùng dòng, riêng từng cây, từng cách khử vùng × năm hoặc bang × năm trong 1995–2024. Hai cột nhiệt và đích đã khử hạt, nhóm × năm và mưa. Với một cột h, ghi β = h′y / h′h và R² riêng phần = (h′y)² / [(h′h)(y′y)]. R² đo phần biến động còn lại sau các yếu tố kiểm soát mà từng thước giải thích trong tập chấm. Độ dốc quy đổi được ước lượng tại tập chấm để mô tả liên hệ, không đưa ngược vào thước. Đây không phải R² dự báo tuyệt đối với mọi hệ số khóa từ quá khứ. So sánh bằng R² học trừ R² chuẩn, trung bình hai cây cho điểm chung. Đọc dấu beta riêng vì R² bình phương tương quan.

Bốc có hoàn lại 999 lượt các năm, giữ tất cả hạt của cùng năm và cùng xáo trộn cho hai cây, hai thước. Tính lại tỷ số từ tổng tích theo năm. Khoảng 90% là phân vị 5% và 95% của hiệu. Đây là khoảng có điều kiện trên phần dư và thước đã khóa. Không phản ánh bất định học, khử hiệu ứng hay phụ thuộc nối tiếp. Hạt giống bằng 20261223 cộng số năm thực có. Dùng số lượt này để cân đối chi phí và độ phân giải ở hai đuôi.

Tập bảo hiểm dùng hạt hợp lệ của ít nhất một cây, bồi thường chia trách nhiệm bảo hiểm dương sau gộp hạt–năm. Dùng cột đánh số từ 0 là 1, 3, 5, 13, 20, 26 của sobcov. Ô trách nhiệm (20) trống được coi là 0 chỉ khi số hợp đồng tính phí (13) và bồi thường (26) đều bằng 0. Bỏ mã 0088, 0048, 0332, 1191, 0061, 0063, 0076, 0116, 9999 theo đặc tả cũ để loại các sản phẩm khác loại cây trồng mục tiêu. `b3_doi_chieu.py` đối chiếu bằng log tiền bán cây trồng dương CAINC45 dòng 60. BEA phân bổ từ bang xuống hạt. Bảng RMA và BEA kết thúc ở 2022 trong bộ được mô tả. Chỉ chấm giai đoạn có số từ 1995, ghi lại năm thực có trong cham.csv và doi_chieu.csv.

## 4. Cổng trước khi học thước dùng để chấm

**Khung.** `main.vao_cong` và `khung.khung_that` chỉ lấy hạt có quan sát của ít nhất một cây tới 1994, ô có số, nhiệt, mưa, bang, vùng và tọa độ hạt. Học 1981–1994 trước. Nếu trượt thì đếm NASS 1951–1994 theo năm, cây, bang và điều kiện 22/44 năm. Thử lại với nClimGrid khi đủ dữ liệu. `noaa.py` ghép hai chữ số mã NCEI qua bảng FIPS, quy 24511 về 11001, dùng đúng ngày lịch và kiểm phần ngày thừa dưới −900. Giới hạn kiểm sai đơn vị là −60 < Tmax < 60°C và 0 ≤ mưa < 2.000 mm/ngày. Tránh tạo bước nhảy giả tại 1995 bằng cách dùng cùng nguồn NOAA cả khi học và chấm ở nhánh dài. Nếu thiếu 2024 thì không xuất thước. Phần mở bài luôn dùng nguồn chuẩn.

**Đo tín hiệu.** Với từng cây và từng sự thật h trong bộ 29°C cả mùa, 33°C cả mùa và 29°C tháng 7–8, dùng u là cột nhiệt đã khử hiệu ứng và mưa, v là log năng suất tương ứng. `mo_phong.do_muc` đo độ dốc a = u′v/(u′u). Đặt cường độ gây hại b = max(0, −a). Tín hiệu in ra bằng b nhân căn trung bình u². Dốc dương cho tín hiệu gây hại bằng 0. Thước đo dùng để thử năng lực phân biệt, chưa xác định cơ chế sinh học.

**Đo nhiễu.** Phần dư sau khi khử thêm 48 cột nhiệt bằng SVD, giữ trị kỳ dị lớn hơn 10⁻⁹ lần trị lớn nhất, cho các mômen sau.

- Phương sai và tích trễ 1, 2 năm để đo phụ thuộc thời gian.
- Tích giữa các hạt cùng bang hoặc khác bang theo các khoảng km [0,100), [100,250), [250,500), [500,1000). Tính khoảng cách cung tròn với bán kính 6.371 km. Bỏ thông tin ô có tối đa 2.000 cặp quan sát bằng cách đặt cả mômen đích và mômen mô phỏng ở ô đó về 0.
- Đưa 6 lần mô phỏng từng thành phần qua cùng phép khử để điều chỉnh ảnh hưởng của khử hiệu ứng. Dùng NNLS khớp mômen đã chia cho phương sai thực đo. Chọn chung tầm 100, 200, 400 hoặc 800 km và hệ số tự hồi quy 0, 0,2, 0,4 hoặc 0,6 theo tổng sai số bình phương của hai cây. Lưới hữu hạn giúp giới hạn chi phí. Ba hệ số không âm là các phương sai. Căn tổng là mức nhiễu σ, chia từng phương sai cho tổng để ra tỷ phần.

**Sinh và xét.** Với mỗi nguồn nhiễu, trộn số chuẩn chung và riêng hai cây theo căn tỷ phần. Tỷ phần chung bằng tương quan phần dư trên ô cả hai khác 0, chặn trong [0, 0,99]. Tạo AR(1) với hệ số ρ và hệ số phần mới √(1−ρ²). Ghép thành phần bang, hạt gần và riêng theo căn tỷ phần. Thành phần gần dùng Cholesky của exp(−khoảng cách/tầm) cộng 10⁻⁶ trên đường chéo để ổn định. Cộng 0,3 lần cú sốc vùng, được khử bởi vùng × năm. Đây là giả định kỹ thuật. T8 thử lại khi tăng cú sốc vùng.

Mỗi lượt tạo log năng suất giả −bH + σe trên các năm học và 30 mùa rút có hoàn lại từ thời tiết và mẫu thiếu của các năm học. Cùng một lượt dùng chung nhiễu và thời tiết cho mọi ô. `Cong` dùng QR và tổng tích để lặp phép học và chấm theo vùng nhanh hơn. Trọng số toàn 0 trong mô phỏng tính là không phát hiện. Cận dưới 90% của chênh lệch R² hai cây phải dương và cả hai hệ số học phải âm mới ghi nhận phát hiện. Chạy đủ 100 lượt mỗi ô, tỷ lệ p = số phát hiện / 100 và sai số Monte Carlo √[p(1−p)/100]. Sai số ước lượng bằng 0 ở biên chưa bảo đảm xác suất tổng thể ở biên.

Chỉ ba dòng **đo được** quyết định theo 5% và 80% trong PLAN. Các dòng **quét** kết hợp σ ∈ {0,05 / 0,10 / 0,15 / 0,25} và tín hiệu ∈ {0,01 / 0,02 / 0,04 / 0,08} để thử độ nhạy từ thấp đến cao. Hạt giống gốc S = 20261223. Hiệu chuẩn dùng [S,5], mô phỏng dùng [S,năm bắt đầu,100+j] với j từ 0 đến 99. Cổng kiểm khả năng phân biệt trong các tình huống mô phỏng đã chọn. Cấu trúc nhiễu đo từ ít năm và thời tiết lặp lại làm hạn chế khả năng suy rộng.

## 5. Mở bài, tráo khối và đơn vị báo cáo

`nang_suat.py` khớp log năng suất theo H29 từng cây trên 1981–2024 và 1995–2024. Giữ hạt có ít nhất 7 năm đủ số trong 1981–1994. Khử hạt và vùng × năm hoặc bang × năm. Mỗi tổ hợp chạy có và không có mưa, bao gồm bình phương độ lệch mưa. Sai số cụm là căn của max(V_bang, V_năm, V_bang + V_năm − V_bang×năm). Mỗi V bằng tổng bình phương các tổng ảnh hưởng theo cụm nhân G/(G−1) với G là số cụm. Ảnh hưởng dòng i là phần dư nhân phần tử i của X(X′X)⁻¹e₁ với X đã khử hiệu ứng. Báo sai số để tham khảo.

Tráo cả nhiệt và mưa cùng năm, dùng chung một hoán vị toàn quốc, giữ đích và mẫu dòng. Ước lượng lại sau mỗi lần tráo. Gọi B là số |β*| ≥ |β| × (1−10⁻¹⁰), kể cả hòa trong dung sai tính toán.

- 1995–2024 cần đủ 30 năm. Trong từng khối giữ nguyên thứ tự năm để bảo toàn phụ thuộc gần. Với L = 5 có 6! = 720 cách. Khi số cách ≤ 5.040, đếm đủ N cách gồm cả gốc và dùng p = B/N. Nếu nhiều hơn thì rút đều N = 1.999 lần, hạt giống [S,6,L], p = (B+1)/(N+1). Ngưỡng đếm và số lượt rút cân bằng độ phân giải với thời gian.
- Tráo từng năm N = 1.000 lần với [S,4] và công thức cộng 1. Bản cũ [S,3] chỉ giữ cách không có năm đứng yên, dùng để đối chiếu. Giai đoạn 44 năm chỉ mô tả, không dùng p khối. Với dat=true, báo khi hai p ở khác phía mức 5%. Khi thiếu xác nhận, chỉ mô tả dấu và in p. Xem quy tắc JSON trong README.
- Tráo chung bảo toàn cặp nóng–mưa. Giả định các khối hoán đổi được có thể yếu khi có xu hướng dài hạn. Hiệu chuẩn của r16 chưa bảo đảm tỷ lệ sai tương tự với năng suất. Tổng mưa không đo được thời điểm thiếu nước.
- Với mỗi thước k, `b4_xuat.units` tính sₖ = trung bình đều Hₖ(Tmax+1) − Hₖ(Tmax) trên hạt thời tiết ngoài Connecticut và năm 1981–1994. Chia Hₖ cho sₖ để giao r16. Trong bảng mở bài, beta_1C = beta × s₂₉. Đây là biến đổi theo mức tăng trung bình, từng hạt có thể tăng khác nhau.

## 6. Tra số về mã nguồn

| Tệp | Mã sinh và nội dung |
|---|---|
| lan_chay.json, ct.json, kiem_ro_ri*.csv, kiem_loi.csv | main.py, doc_du_lieu.py và chung.py ghi cấu hình, số loại, kiểm tra và lỗi nếu có |
| muc_nhieu_*.json, mo_phong_*.json, hieu_chuan.csv | mo_phong.py và main.py ghi mômen đã khớp, lượt, số lần, tỷ lệ, sai số và trường hợp |
| hat_1951_1994*.csv, hat_1951_1994.json, nguon_noaa_*.json | noaa.py và main.py đếm hạt, năm và ghi dấu vết tệp dự phòng |
| ket_cuc.json, trong_so.json, trong_so.sha256 | main.py quyết định nhánh, b1_hoc.py khóa danh sách hạt, dạng, λ, sai số và hệ số |
| cham.csv, doi_chieu.csv | b2_cham.py và b3_doi_chieu.py ghi năm, số quan sát, β thô, R², chênh lệch và khoảng 90% |
| don_vi.json, thuoc_tu_hoc.parquet | b4_xuat.py ghi hai s theo thứ tự học, chuẩn và bảng county_fips, year, H_hoc, H_29 |
| mo_bai_*.json, T7_nang_suat.csv | nang_suat.py ghi hệ số, sai số cụm, số cách, cờ đếm đủ và ba p |
| BAO_CAO_NANG_SUAT_r12.md, BAO_CAO_r12.md | b5_bao_cao.py đọc lại bảng và siêu dữ liệu, sinh cả nhận định và cảnh báo |

Các thuật toán FWL, NNLS, bootstrap năm và kiểm định hoán vị được mô tả theo mã. Chưa kiểm nguồn lý thuyết gốc cho từng kỹ thuật. Mốc, lưới và quy tắc ra quyết định cụ thể là lựa chọn của nhóm trong phiếu P5B và PLAN.

## 7. Giới hạn và nguồn cần đối chiếu

Nắng nóng thường đi kèm khô hạn. Tổng mưa không kiểm soát hết thời điểm thiếu nước. Năng suất là trung bình hạt, tỷ lệ bồi thường chịu tác động hợp đồng bảo hiểm và tiền bán gồm giá lẫn lượng. Không diễn giải thành tác động nhân quả lên từng người vay. Hạn chế số năm, tương quan thời gian và khả năng giống cây thay đổi đặc biệt quan trọng ở nhánh học dài.

Các tài liệu dưới đây trích theo phiếu và gói cũ, **chưa kiểm bản gốc trong lượt lập trình này**. Nhóm cần mở bản gốc trước khi trích dẫn.

- [Schlenker & Roberts (2009)](https://doi.org/10.1073/pnas.0906865106) là căn cứ cho mốc khoảng 29°C với ngô, 30°C với đậu tương. Nghiên cứu dùng năng suất đến 2005, trùng một phần mẫu thời gian, không dùng kết quả ngân hàng.
- [Crane-Droesch (2018)](https://doi.org/10.1088/1748-9326/aae159) cung cấp bối cảnh học máy và năng suất với hiệu ứng địa phương. Lưới NNLS và tiêu chí mô phỏng là triển khai cho bài này.
- [BEA, tài liệu phương pháp](https://www.bea.gov/sites/default/files/methodologies/BEA-Local-Area-Personal-Income-and-Employment-Concepts-and-Methods.pdf#page=53) về phân bổ doanh thu. Cần xác nhận đúng phiên bản dữ liệu.
