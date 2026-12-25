# Thay đổi so với THIET_KE.md

> **Bản mới 23/12/2026, 11:05: có mục "VÒNG 3" ở cuối tệp, bắt buộc. Sau nó là mục "CHỐT CHÍN ĐIỂM", đứng trên tất cả.**

Quyết **trước khi có dòng code nào và trước khi thấy số nào** của r15. `THIET_KE.md` giữ nguyên, không sửa. Bản 1: 22/12/2026, 19:38. **Bản 2: 23/12/2026, 00:45, theo lời người dùng (phản biện vòng 2); mục 2 dưới đây thay hẳn mục 5.3 của THIET_KE.md.** **Bản 3: 23/12/2026, 10:05, theo lời người dùng: thêm mục 2a, 2b, 2c. Lúc ghi bản 3, code của mục 2 đã có bản nháp nhưng chưa phép hiệu chuẩn nào chạy, kể cả trên dữ liệu giả.**

## 1. Thứ tự
Làm liền hai bài: Vollmar–Wening (VW) rồi Jaromczyk (JIO). Phần VW có tình huống giả nào không đạt thì ghi rõ, không giấu.

## 2. So hai bài (thay mục 5.3)

**Không trừ hai số in trên giấy.** VW in điểm % mỗi ngày nóng, trên nợ xấu toàn ngân hàng. JIO in bp mỗi +1°C, trên nợ xấu vay nông nghiệp. Khác đơn vị thì hiệu không có nghĩa.

**Đưa về cùng một thước.** Mọi hồi quy ở mục này đọc bằng: tác động của **+1°C ở năm t−1**, lên **cùng một loại nợ xấu**, đơn vị **bp**, năm kết quả **2002–2019**.
- Với số ngày trên 30°C: +1°C thêm (số ngày Tmax > 29) − (số ngày Tmax > 30), trung bình trên các dòng đang dùng.
- Với GDD và EDD: +1°C thêm phần tăng trung bình của từng biến khi cộng 1°C vào Tmin và Tmax. Chỉ dùng trễ một năm.

**Loại nợ xấu.** Làm hai lần, tách riêng, không gộp:
- **CHÍNH:** nợ xấu **vay sản xuất nông nghiệp** theo định nghĩa của JIO (trung bình bốn quý của quá hạn ≥ 90 ngày + ngừng tính lãi, chia dư nợ trung bình bốn quý), bp.
- **LẶP LẠI:** nợ xấu **toàn ngân hàng** theo định nghĩa của VW (cuối năm t chia dư nợ t−1), đổi sang bp.

**D0** = tác động theo cách làm VW − tác động theo cách làm JIO, khi mỗi bên giữ mẫu ngân hàng của mình nhưng đã cùng loại nợ, cùng +1°C ở t−1, cùng 2002–2019, cùng thang bp.

**D1** = như D0, thêm điều kiện hai bên dùng **đúng cùng các cặp ngân hàng–năm**. Phần D0 − D1 là do khác mẫu.

**Trên D1 chỉ đổi bốn lựa chọn, 2⁴ = 16 hồi quy (không phải 128):**

| Lựa chọn | Đầu VW | Đầu JIO |
|---|---|---|
| Đo nhiệt | số ngày trên 30°C cả năm | GDD và EDD cả năm |
| Gán địa bàn | hạt trụ sở | mạng chi nhánh, trọng số p×g |
| Trừ yếu tố thời gian | hiệu ứng năm | đường cong spline bốn thành phần |
| Biến kiểm soát | bộ biến của VW ở cột 2; "nợ xấu năm trước" là chính loại nợ đang xét | mưa bậc một và bậc hai |

Phần đóng góp của mỗi lựa chọn: trung bình qua mọi thứ tự đổi (Shapley, 24 thứ tự), cộng lại đúng bằng D1.

### 2a. Cùng một nguồn nhiệt
- **CHÍNH:** trong mục 2 này, cả hai cách làm lấy nhiệt từ **cùng một nguồn, NOAA nClimGrid**: số ngày trên 30°C, số ngày trên 29°C, GDD, EDD và mưa. Nhờ vậy phần "đo nhiệt" chỉ là khác cách đo, không lẫn khác nguồn.
- **Chạy thêm:** phía VW lấy số ngày nóng từ **PRISM** (nguồn của bài gốc), phía JIO giữ NOAA. In cạnh bản chính, không thay kết luận.
- Phần dựng lại bài VW (mục 2 của THIET_KE.md) vẫn dùng PRISM như bài gốc.

### 2b. Ba phép kiểm
Với mỗi loại nợ, kiểm thẳng ba giả thuyết, không suy phép này từ phép kia:
1. **D0 = 0**;
2. **D1 = 0**;
3. **D0 − D1 = 0**: phần do hai bên dùng khác mẫu ngân hàng có khác 0 không. Không được kết luận "khác mẫu là quan trọng" chỉ vì D0 rõ còn D1 không rõ.

Phép tráo năm thông thường xoá cả hai tác động nên không trả lời các câu này. Thử hai cách:
- **(i) gộp:** đưa mọi cách làm cần so vào một hồi quy (D0 − D1 cần bốn khối), sai số cụm hai chiều ngân hàng và năm, phân phối t với 17 bậc tự do;
- **(ii) tráo có ràng buộc:** ước lượng với ràng buộc đúng giả thuyết đang kiểm, trừ tác động đó khỏi biến kết quả, rồi tráo năm (cả bản đồ một năm đi cùng nhau, mọi khối dùng chung một hoán vị).

### 2c. Mốc, cách chọn, khoảng tin cậy: ghi trước khi hiệu chuẩn

**Dữ liệu giả để chọn.** Tác động bằng nhau ở hai bên và **khác 0**: 5 bp cho +1°C (cỡ số của JIO cho 2005–2019). Cú sốc vùng của nợ xấu có quán tính 0,7. 18 năm, hai bên có một phần ngân hàng chung. Ít nhất **1.000 bộ** cho mỗi phép kiểm và mỗi loại nợ. Dùng cỡ thu nhỏ được, nếu 200 bộ cỡ thật cho tỷ lệ không khác quá sai số mô phỏng. Quán tính 0,5 và 0,85, và tác động 0 hoặc 15 bp, chạy thêm chỉ để báo, không dùng để chọn.

**"Quanh 5%" nghĩa là từ 2,5% tới 7,5%.** Đây là tiêu chuẩn của Bradley (1978, *British Journal of Mathematical and Statistical Psychology* 31: 144–152), cũng là mốc r14 đã dùng. In cả khoảng 95% của tỷ lệ đếm được.

**Chọn riêng cho từng phép kiểm.** Một cách **đạt** ở một phép kiểm khi tỷ lệ báo nhầm nằm trong khoảng đó ở **cả hai** loại nợ.

| Kết quả hiệu chuẩn | Dùng cách nào |
|---|---|
| Chỉ một cách đạt | cách đó |
| **Cả hai đạt** | cách bắt được hiệu nhỏ hơn: so D nhỏ nhất phát hiện được với công suất 80%, trung bình hai loại nợ, **sau khi đã chỉnh để cả hai báo nhầm đúng 5%**. Chênh nhau dưới 5% thì dùng (ii), vì nó không dựa vào công thức sai số với chỉ 18 năm |
| Không cách nào đạt | ghi **"chưa kiểm được"**; in D nhưng không in p và không in khoảng. Không hạ chuẩn |

Cách không được chọn vẫn in ở phụ lục, ghi rõ tỷ lệ báo nhầm của nó.

**Khoảng tin cậy 95% dựng bằng cách đảo chính phép kiểm được chọn:** khoảng gồm mọi giá trị d mà phép kiểm "D = d" không bác bỏ ở mức 5%.
- Cách (i): D ± t(0,975; 17) × sai số.
- Cách (ii): với từng d, ép hiệu bằng d, trừ tác động, tráo, tính p; hai đầu khoảng tìm tới 0,1 bp. Khoảng có thể lệch, không đối xứng.
- Khoảng cho D0 − D1 dựng y như vậy.
- **Từng phần đóng góp (Shapley):** trừ tác động ước lượng của chính từng hồi quy trong 16 hồi quy, tráo chung một hoán vị, lấy phân vị 2,5% và 97,5% của phần đóng góp tráo rồi dời về giá trị ước lượng.
- **Kiểm độ phủ trên dữ liệu giả:** khoảng nào phủ giá trị thật trong 92,5%–97,5% số bộ mới được in là "khoảng 95%". Không thì không in khoảng.

**Khi chạy thật:** in quán tính của phần dư theo vùng và cho biết nó gần thiết lập giả nào. Cao hơn 0,85 thì ghi cảnh báo rằng phép kiểm có thể báo nhầm nhiều hơn mức đã đo. Chỉ để cảnh báo, không đổi cách kiểm.

**Độ nhạy, trên dữ liệu giả cỡ thật:** báo **D nhỏ nhất phát hiện được với công suất 80%**, riêng cho D0, D1 và D0 − D1, riêng cho hai loại nợ.

**Cách đọc:**
- Báo từng phần theo bp, **có dấu, kèm khoảng**. Phần trăm chỉ in khi mọi phần cùng dấu.
- D không khác 0 rõ thì viết: "chưa thấy hai cách làm cho kết quả khác nhau; phép này chỉ bắt được hiệu từ … bp trở lên". Không viết là hai bài giống nhau.
- Không viết "chủ yếu vì X". Không viết bài nào sai.
- Đây là hai **cách làm** chạy trên dữ liệu của mình, không phải số của hai bài gốc.

## 3. Dữ liệu
Người dùng đồng ý cho tải sáu bộ dữ liệu công khai; thêm chi nhánh năm 1987 vì cú sốc 1988 dùng trọng số năm trước. Dữ liệu tải về chỉ được kiểm cấu trúc. Người dùng tự chạy dữ liệu thật.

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

---

# VÒNG 3 (người dùng, 23/12/2026, khoảng 10:55; bắt buộc; chỗ nào khác các mục trên thì theo mục này)

Nguồn: lời người dùng (nguyên văn trong `NHAT_KY_VIET.md`) và `~/Downloads/Phan_bien_vong_3_RQ3_23-12-2026.md`. Các phép này lập **sau** khi nhóm đã thấy kết quả r9, r9b, r10, r11: không gọi là "định trước". Tệp nào viết rồi thì sửa tiếp, không viết lại từ đầu. Mỗi điểm dưới đây cần một phép thử trong bộ tự kiểm và một dòng trong `TU_KIEM.md`.

## V1. Tráo năm
- Mỗi lượt lấy **đều từ mọi hoán vị** của các năm trong mẫu: `rng.permutation(n)`. Không loại hoán vị nào, kể cả hoán vị giữ nguyên mọi năm. Khi tráo trong từng giai đoạn thì lấy đều và độc lập trong từng giai đoạn. Cả bản đồ thời tiết của một năm đi cùng nhau.
- **p = (1 + số lượt có thống kê ≥ số thật) / (1 + số lượt).** Bằng nhau cũng tính là vượt, so với sai lệch cho phép tương đối 1e-10: lượt giữ nguyên phải cho lại đúng số thật, không được rơi mất vì làm tròn.
- `fa_core.pis()` bắt mọi năm phải đổi chỗ. Giữ nó làm **nhánh đối chiếu**, in cạnh, không dùng để quyết định. Cổng nào phải ra lại p đã in của r9, r9b, r10 thì vẫn dùng đúng dãy cũ.
- Kiểm: 5 năm với x = (1, 2, 4, 8, 16), y = (1, 3, 9, 27, 81): đếm đủ 120 hoán vị ra **6** thứ tự có p ≤ 0,05; cách cũ ra **24** (đã tính lại, đúng).
- Cách tráo này không chữa được quán tính giữa các năm; vẫn in phép đoạn năm liền ở chỗ đã có.
- Mỗi lượt tính lại **cả** mức tăng trung bình khi +1°C trên thời tiết đã tráo, không chỉ hệ số. Mọi khối của D dùng chung một hoán vị.

## V2. D★ và cách báo
θ_m(S, E) là tác động của +1°C theo cách làm m, hệ số ước lượng trên tập S, mức tăng của biến nhiệt lấy trung bình trên tập E. S_V, S_J là mẫu riêng của hai cách; I là các cặp ngân hàng–năm chung. Quy ước dấu ở mọi chỗ: **V trừ J**.

| | Công thức | Trả lời câu gì |
|---|---|---|
| D0 | θ_V(S_V, S_V) − θ_J(S_J, S_J) | mỗi bên trên mẫu của mình thì lệch bao nhiêu |
| **D★** | θ_V(S_V, I) − θ_J(S_J, I) | giữ hai bộ hệ số, đưa +1°C về cùng tập I |
| D1 | θ_V(I, I) − θ_J(I, I) | ước lượng lại trên I thì còn lệch bao nhiêu |

- D0 − D1 = (D0 − D★) + (D★ − D1): phần đầu do đổi tập tính +1°C, phần sau do ước lượng lại. Kiểm đẳng thức tới 1e-10.
- Ba phép kiểm ở 2b giữ nguyên; **D1 là phép kiểm chính**. D★ có khoảng dựng bằng đúng cách đã chọn cho D0 (cùng hệ số, chỉ khác mức tăng), và độ phủ của nó cũng phải qua mốc ở 2c.
- **|D0| − |D1|** chỉ để mô tả: khoảng cách co lại hay giãn ra bao nhiêu bp. **Không có p, không có khoảng**, vì trị tuyệt đối không trơn ở 0 nên sai số thường không dùng được. Ví dụ cần thử: D0 = +1, D1 = −2 thì D0 − D1 = +3 nhưng khoảng cách giãn thêm 1.

## V3. Đích của Jaromczyk
Bảng 2, trang 39 (đã mở bài để đối chiếu):

| Cột | Nhiệt | +1°C (SE), bp | N |
|---|---|---|---|
| 1 | t | −0,37 (2,03) | 167.141 |
| **2** | **t−1** | **3,04 (2,61)** | **164.632** |
| 3 | t−2 | 3,96 (2,68) | 162.154 |
| 4 | t và t−1 | 2,46 (2,88) | 164.632 |
| **5** | **t−1 và t−2** | **6,71 (3,17)** | **162.154** |
| 6 | t, t−1 và t−2 | 7,03 (3,67) | 162.154 |

- Cột 2 và cột 5 là **hai đích ngang hàng**. D dùng nhiệt năm t−1 nên cột 2 gần D hơn. Không được lấy 6,71 chia hai. Bốn cột còn lại dựng luôn để soi lỗi.
- Khoảng của mức B cho cột 2 theo đúng quy tắc của cột 5 (số in ± nửa SE): **1,7–4,3**.
- Dựng trên năm gốc 1990–2019 trước, sau đó mới tính trên 2002–2019.

## V4. Mức khớp là nhãn, không phải cửa chặn
- **Dừng** chỉ khi tệp thiếu hay hỏng, khoá trùng, công thức không qua phép kiểm, hoặc tổng dòng không khớp nhật ký tải.
- Mức A, B, C, D là **nhãn mức tái lập**, in ở đầu báo cáo cùng số gốc, số dựng lại, độ lệch (dưới 10%, 10–20%, trên 20%) và lý do nếu biết. Nhãn nào cũng **không** chặn bước 6 và 7.
- Vẫn giữ luật quan trọng nhất: chọn cách hiểu **chỉ** bằng số dòng và thống kê mô tả, ghi lựa chọn xuống tệp kèm giờ và mã băm **rồi mới** được tính hệ số nóng. Không cách hiểu nào đạt mức A thì lấy cách gần nhất: trung bình của (độ lệch tương đối / dung sai mức A) trên mọi thống kê đích; bằng nhau thì lấy cách đứng trước trong danh sách. Ghi nhãn "mẫu chưa khớp". Không mở hệ số của cách hiểu nào khác.
- Trái dấu, hoặc nhãn dưới mức B: vẫn ghi đủ số, gọi phần so sánh là **"hai đặc tả mô phỏng trên dữ liệu chung"**, không có câu nào kết luận về bài gốc.

## V5. Mười sáu hồi quy
- Cả 16 dùng **đúng một tập khoá** K: cùng loại nợ, cùng trọng số dòng, cùng năm, là phần chung sau khi tạo biến trễ, bỏ ô thiếu và bỏ (lặp tới khi ổn định) ngân hàng chỉ còn một dòng. K nhỏ hơn I thì tính lại cả hai đầu trên K và báo riêng phần do co từ I xuống K. In mã băm của K cho từng hồi quy; khác nhau thì dừng.
- Đi **từ J sang V**: xuất phát ở J, thay dần bằng V; tổng bốn phần = V − J trên K, đúng tới 1e-8. Thiếu một tổ hợp thì không chia phần cho loại nợ đó và nói rõ thiếu gì.
- **Thêm một thước đo M: số ngày trên 30°C chỉ trong mùa của J**, nhân với ba lựa chọn kia thành 8 hồi quy trên cùng K. Phần nhiệt tách thành "cửa sổ tháng" (V − M) và "cách đo" (M − J), cùng trọng số Shapley, cộng lại đúng bằng phần nhiệt. Ghi rõ: cách tách này đi theo một thứ tự.
- Mùa của J là các tháng của cách hiểu JIO đã chọn. **Bài không nêu tháng** (tr. 14–15); THIET_KE.md chỉ còn 1–12 và 3–11. Nếu là 1–12 thì M trùng với thước đo của V và phần "cửa sổ tháng" bằng 0 theo cách dựng: in câu đó ra. Nếu là 3–11 thì in số ngày khác nhau. Khi mùa của J không phải cả năm, gọi phần nhiệt là "cửa sổ thời gian và cách đo nhiệt".

## V6. Thử D = 0
- Hai tình huống, cả hai đều dùng để chọn: **hai tác động cùng bằng 0** và **cùng bằng 5 bp**. Một cách kiểm chỉ đạt khi báo nhầm trong 2,5%–7,5% ở **cả hai** tình huống và cả hai loại nợ.
- Bằng nhau nghĩa là **tác động dự báo của +1°C** bằng nhau, không phải hệ số bằng nhau. Cách cài: tác động thật = a × nhiệt kiểu V + b × nhiệt kiểu J; giải a, b một lần trên nhiều bộ thời tiết giả **không có nhiễu** sao cho hiệu cần kiểm bằng 0 và mức chung bằng 5 bp. Giải riêng cho D0 = 0, D1 = 0 và D0 − D1 = 0. In phần lệch còn lại; phải dưới 0,1 bp.
- Chọn xong thì đo lại tỷ lệ báo nhầm và độ phủ trên **bộ giả mới, hạt giống chưa dùng**; báo cáo in số của lượt mới này. Ra ngoài mốc ở lượt mới thì ghi "chưa kiểm được".
- Mọi lượt chạy đủ nằm trong `chay.sh` của người dùng. Lúc viết chỉ chạy lượng nhỏ để biết code đúng và để đo giờ.

---

# CHỐT CHÍN ĐIỂM (người dùng, 23/12/2026, 11:14; ghi vào đây lúc 11:17; bắt buộc; khác mục nào ở trên, kể cả VÒNG 3, thì theo mục này)

Lời người dùng: "oke chốt cả 9 đi và tiếp tục chạy tất cả các công việc đang dở". Từ đây thiết kế chỉ mở lại khi có **lỗi code** hoặc **số liệu mâu thuẫn**. Chốt sau khi đã thấy kết quả r9–r11, trước khi r12, r14, r15, r16 chạy trên dữ liệu thật: không gọi là "định trước".

- **Mốc báo nhầm của phép kiểm D = 0:** giữ 2,5%–7,5%.
- **Phần đóng góp của 16 hồi quy** chỉ nằm ở bảng chính khi khoảng 95% của D1, dựng bằng cách kiểm đã chọn, **không chứa 0**. Còn lại, kể cả khi D1 "chưa kiểm được", thì để ở phụ lục. Code tự quyết và in lý do. Xét riêng từng loại nợ. Quy tắc này ghi trước khi có hệ số nào.
- **D★ và cột đếm ngày trên 30°C trong mùa của J** luôn ở phụ lục.
- **Connecticut bị loại giống nhau ở mọi mô hình.** Một dòng ngân hàng–năm bị loại khi ngân hàng có trụ sở ở Connecticut, hoặc có tiền gửi ở Connecticut (mã bắt đầu bằng 09, cả hệ cũ lẫn mới) trong trọng số dùng cho năm đó. Nhận diện trên trọng số **gốc**, trước khi ghép và trước khi chuẩn hoá. Danh sách dòng bị loại tính **một lần** rồi dùng cho mọi cách gán và mọi hồi quy. In số dòng và số ngân hàng mất, tách theo "trụ sở" và "chỉ có chi nhánh". Không còn ngưỡng độ phủ nào. Chỉ áp cho phần so D trên 2002–2019 (bước 7 và hiệu chuẩn của nó), cùng các dòng cho cả hai cách làm. **Không** áp vào các bước dựng lại bài gốc (4, 5, 6).

---

# CHỐNG RÒ RỈ DỮ LIỆU (người dùng, 23/12/2026, 21:26; ghi lúc 21:31)
r15 giữ 2002–2019 và dựng lại **đúng theo bài gốc**, kể cả chỗ bài gốc dùng số trong mẫu; ghi rõ những chỗ đó. Riêng phần so D: cắt đuôi tính một lần, giữ nguyên qua mọi lần tráo; chọn cách kiểm và mọi hiệu chuẩn chỉ dùng dữ liệu giả; xoá cột kết quả thì bước hiệu chuẩn ra y hệt (đưa vào tự kiểm). Không dùng thước đo nóng học từ r12.

---

# QUY TẮC BẢN 2 VÀ GIAO DIỆN CHUNG (24/12/2026, 01:58; bắt buộc; đứng trên mọi mục trước)

`QUY_TAC_CHIA_DU_LIEU.md` (bản 2, 23/12, 21:45) nằm cạnh tệp này. **Đọc trọn; chỗ nào trong đặc tả lệch thì theo nó.** Khác bản trước ở: biến kiểm soát chính chỉ là biến nền nhân năm (biến t−1 thành đối chứng); mưa đo bằng độ lệch 100 mm so với trung bình 1981–1994 của hạt, không chia độ lệch chuẩn; mức chênh hai nửa dùng cùng nền 1991–1993 trên cùng ngân hàng; nền t−4 đến t−2 làm đối chứng; chọn khối chỉ dùng nhiệt tới 2024; F3 phải có mức nhỏ nhất thấy được; khoảng dự kiến cho 2025; 29°C luôn là thước chính.
Thông số dữ liệu giả lấy từ trước 1995 hoặc quét một dải.

## Việc của r15
RQ1 có 18 mùa hè: phép tráo ở phần D chọn giữa **khối 2 năm và 3 năm** bằng số giả của RQ1, cùng mốc 2,5–7,5%; khối 6 năm chỉ in tham khảo; tráo từng năm in cạnh. Cách này thay "tráo đều mọi hoán vị" ở VÒNG 3 cho phép (ii); phép (i) gộp giữ nguyên. Dựng lại bài gốc thì theo đúng bài gốc và ghi rõ chỗ nào khác quy tắc.

> **NGƯỜI DÙNG NHẮC (24/12, 02:15):** "các tác nhân chỉ viết code thôi, còn việc chạy ra kết quả tôi tự chạy". Không chạy mô phỏng cỡ đủ, không chạy lâu để lấy số. Chỉ thử ngắn trên dữ liệu giả, vừa đủ để biết code đúng (mỗi lần thử tối đa vài phút). Mọi số cần cho báo cáo do `chay.sh` tính khi người dùng chạy.
