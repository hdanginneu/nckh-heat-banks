# Đối chiếu bản thảo `BAI_BAO_RQ3_v5_draft.docx` với kết quả chạy trên Mac (20/12/2026)

Người soạn: Claude Code. Chỉ đối chiếu, không sửa bản thảo. Nguồn bên Mac: các tệp `REPORT.md` trong `_claude_pap/rq3_v5_*`.

**Lưu ý:** sáu báo cáo mà Hdang dẫn (r5/synthesis.md, r4/review_referees.md, r5/bank_axis.md, r5/ds_hte.md, r6/agree_clash.md, deliverables/04_tai_lieu_hop_19_12.md) **không có trên máy này**: chỉ tệp `.docx` được đính kèm. Phần đối chiếu với các kịch bản KB-A…KB-D, điểm phản biện 57/100 và 4 lỗi FATAL **chưa làm được**.

## 1. Bản thảo là gì

- Bản thảo do agent khác viết ngày 17–18/12, theo **kịch bản S1** ("Hoá đơn của một mùa nóng"): một sổ cái chia 100 USD doanh thu trồng trọt mất cho bốn bên:
  - ngân sách: khoảng 22 USD;
  - phí bảo hiểm nông dân đã đóng: khoảng 19 USD;
  - không được bù: khoảng 59 USD;
  - ngân hàng: cận ≤ 1,1 USD.
- Bản thảo đã có:
  - tổng quan tài liệu;
  - bối cảnh thể chế (FCIP, SRA, trợ giá 62,2%);
  - hai quy ước ngân sách (s ≈ 0,532);
  - mục Việt Nam;
  - mục "Minh bạch về quy trình phân tích".
- Số gắn nhãn `[Mac …]` lấy từ bản tóm tắt ngày 17–18/12, **chưa đối chiếu tệp gốc**. Bản thảo còn nhiều chỗ `[CHỜ]`.

## 2. Phát hiện quan trọng nhất: quy tắc đọc sổ cái đã kích hoạt

- **Quy tắc của chính bản thảo (mục 5.2):** sổ cái chỉ là kết quả chính nếu thoả cả hai điều kiện:
  1. CI90 chung của tỷ lệ bù rộng **≤ 30 điểm %**;
  2. BEA không đếm trùng bồi thường.

  Nếu không thoả, bài lùi về S0 (trọng tâm dòng ngân hàng). Ghi chú cuối bản thảo mới **suy ra** là quy tắc gần như chắc chắn kích hoạt, vì khi đó chưa có CI90.
- **Bây giờ đã có CI90 thật** (reframe2 J01; round4 L07):

| Mẫu / bản | ρ t..t+1 | CI90 | Độ rộng |
|---|---|---|---|
| J01, cân, hạn–nhiệt, 2006–2020 | 0,41 | [0,27; 0,65] | **38 điểm %** |
| J01, cân, mọi nguyên nhân | 0,46 | [0,32; 0,70] | 38 điểm % |
| L07, cân, hạn–nhiệt, 2006–2019 | 0,50 | [0,33; 0,84] | 51 điểm % |

- → **Quy tắc đã kích hoạt** (38 > 30), dù điều kiện BEA đạt (dòng 140).
- Nhóm phải chọn giữa:
  - **A (S0+):** theo đúng quy tắc;
  - **B (S1′):** đổi quy tắc sau khi thấy kết quả, và ghi công khai trong mục "Minh bạch".

  Hai lựa chọn này nằm ở cuối bản thảo.
- **Hệ quả cho tài liệu họp hôm nay** (`RQ3_v5_TOAN_CANH_VA_PHAN_VIEC_20261220`): tài liệu đó đặt "ai gánh" làm trục chính mà **không biết quy tắc này**. Phải thêm quyết định A/B vào danh sách câu hỏi mở.

## 3. Các chỗ `[CHỜ]` trong bản thảo mà Mac đã có số

| Chỗ trong bản thảo | Số đã có | Nguồn trên Mac |
|---|---|---|
| CI90 chung của ρ; CI theo từng cửa sổ, cân và không cân | Xem bảng mục 2. ρ theo cửa sổ (L07): 0,94 / 0,50 / 0,40 / 0,25; CI95 t..t+3 [0,07; 0,52] | reframe2 J01; round4 L07 |
| Quy ước dấu của tương quan | corr(β*_I, β*_R) < 0, tương đương corr(β*_I, −β*_R) > 0 cùng độ lớn (−0,35 đến −0,52 tuỳ bản) | J01 |
| SD phần dư của nhiệt cấp hạt (mục 1, Phụ lục A) | 0,174σ thô hạt ≈ 40 ngày–độ. First stage theo σ phần dư: doanh thu hai năm −6,5% doanh thu gốc | J01 |
| Cơ sở của cận 1,1 USD | Cận AR với k trung vị (1,20); Wald 0,96–1,87 USD; 0,5–3,7 USD theo phân vị k; công thức không phụ thuộc FarmShare | reframe R3(C); reframe2 J02 |
| Đơn vị của tập AR | AR 90% của b: [−0,125; 0,435], b = phản ứng y với ΔR, đọc cho ngân hàng 100% NN | posthoc bước 3 |
| Tác động tuyệt đối θ(β1) + 2,5·θ(β2) | C1 +0,057 [−0,077; 0,191]; C4 +0,559; lãi suất +0,021 [−0,094; 0,135]; Δ dư nợ NN −0,591 (p 0,001); tỷ trọng NN −0,167 (p 0,10) | J03 |
| +0,559 khác +0,44 vì sao | +0,44 = 2,5·β2; +0,559 = β1 + 2,5·β2, với β1 = +0,121 | J03 |
| Đơn vị của 0,66% | LAG = 100·Δln dư nợ NN (%) từ t−1 đến t; FS25: −1,7% (chênh FS25−FS0) / −2,11% (tuyệt đối) | reframe R1; J03 |
| "Ngăn kéo" (mục 5.5, 6.5) | Vay SX NN −0,98% (p 0,019); vay đất NN không đổi; tỷ phần đất +0,14 điểm % (p 0,08); quá hạn + ngừng dồn tích vay SX không tăng. **TDR NN: không làm được** (tệp 07 không có cột TDR) | reframe2 J04 |
| Chạy lại Vollmar & Wening từng bước | S0 +0,020 (p hoán vị 0,53; SE cụm p < 0,001) → S1 FE division×năm +0,007 (mất) → … | reframe2 J05 |
| Vì sao tổng dư nợ có xu hướng trước | Nằm ở phần phi NN; giảm từ −0,32 xuống −0,13 (p 0,38) khi kiểm soát nóng lên dài hạn × năm; kết quả NN không đổi | reframe2 J06 |
| Kiểm âm tính NCO phi NN | h0 +0,005 [−0,005; 0,016]; h2 −0,018 [−0,040; 0,004]; h6 −0,013 [−0,061; 0,035] | reframe R5 |
| τ_c theo hạt (dịch chuyển bảo hiểm) | τ_ARPA 0,194; τ_EU08 0,252; FB2014 không dùng được | reframe R2; reframe2 J08 |
| Phân tầng theo mức phủ bảo hiểm (K2) | Không thấy tác động mạnh hơn ở vùng phủ thấp | reframe3 K2; L05-S1 |
| Nợ xấu NN, P2, quá hạn 30–89 NN | **Đang chạy (M07)**; tệp 07 đã khôi phục, khớp panel_v3 54.337/54.337 | round4 M07 |

## 4. Chỗ bản thảo và tài liệu họp hôm nay lệch nhau

| Điểm | Bản thảo | Tài liệu họp 20/12 | Nên theo |
|---|---|---|---|
| Trục chính | Sổ cái, kèm quy tắc lùi | "Ai gánh" làm trục chính | **Bản thảo**: thêm quyết định A/B |
| Phần ngân sách (22/19/59) | Có, hai quy ước | Không có | Bản thảo (nếu chọn B thì bỏ khỏi vị trí kết quả chính) |
| Q7 cung hay cầu | Đã có giá: lãi suất vay SX không tăng (+0,014, p 0,40; loại trừ tăng > 10,5 bp ở FS25), kèm khảo sát AgLetter | Ghi "lãi suất cần làm" | **Bản thảo**: giá không tăng trong khi lượng giảm → phù hợp với cầu giảm hoặc siết phi giá, **không** phù hợp với siết bằng giá |
| Thanh khoản C4 | Có ý nghĩa nhưng **không lặp lại ở 1995–2006** (z −2,17) và yếu khi bỏ West South Central | Ghi "thanh khoản tăng", không kèm giới hạn | **Bản thảo** |
| C2 tương đương | Chỉ giữ ở 52,6% lần lặp hoán vị → "không kết luận" | "chỉ đạt với biên 1e−6" | Thống nhất: không kết luận |
| Kế hoạch viết trước | Ngoài J07, L05 còn có: kế hoạch nội bộ 15/10 (first stage, bồi thường năm t) và 13/11 (C1–C5, Δ) | Chỉ nêu J07, L05 | **Bản thảo** (ghi rõ không đăng ký công khai) |
| F0 (doanh thu mất kéo dài) | Có (doanh thu t+1 cũng giảm); chưa có t+2, t+3 | Có đủ t..t+3 (L07) | Bổ sung L07 vào bản thảo |
| Hạn chế số một | **Đo phơi nhiễm FarmShare** (đổi cách đo làm C1 dịch gần 1Δ) | Không nêu | **Bản thảo** |
| Việt Nam | Có mục 7.3 | Không có | Bản thảo |

## 5. Số khớp giữa hai bên (không cần sửa)

- 41% [24; 76]
- 1,1 USD (0,6–2,2)
- LAG −0,66 (p 0,018)
- Tỷ trọng −0,12 (p 0,001)
- First stage cấp hạt −0,125 [−0,164; −0,086]
- σ phần dư 0,21 (49 ngày–độ)
- C1 −0,0120 [−0,0426; 0,0186]
- C4 +0,1753
- C1 đổi dấu khi bỏ FE ngân hàng, về −0,005 khi kiểm soát khí hậu nền
- Placebo nhiệt năm sau sạch (p ≥ 0,40)

## 6. Việc cần làm

1. Hdang gửi lại sáu tệp `.md` (r4, r5, r6, deliverables) để đối chiếu với KB-A…KB-D và phản biện giả lập.
2. Nhóm quyết **A (S0+) hay B (S1′)**, với số CI90 thật ở mục 2.
3. Thay các nhãn `[Mac …, chưa đối chiếu file gốc]` và `[CHỜ]` trong bản thảo bằng số ở mục 3, kèm tên tệp nguồn. Việc của Thịnh và Khánh, theo tài liệu phân việc.
4. Sửa tài liệu họp 20/12 theo mục 4: thêm quyết định A/B, sửa Q7 (đã có bằng chứng giá), thêm giới hạn của C4, thêm hạn chế đo phơi nhiễm.

---

# PHẦN II (bổ sung tối 20/12): đối chiếu với sáu báo cáo của đội agent

Đã đọc: `r5/synthesis.md`, `r4/review_referees.md`, `r5/bank_axis.md`, `r5/ds_hte.md`, `r6/agree_clash.md`, `deliverables/04_tai_lieu_hop_19_12.md`.

## 7. Bốn kịch bản và đề xuất của cố vấn (synthesis.md, sáng 18/12)

| Kịch bản | Câu hỏi | Vị trí trong đề xuất |
|---|---|---|
| **KB-A** Xương sống ngân hàng | Ngân hàng NN có bị ảnh hưởng khi trời nóng không, qua kênh nào, nếu không thì vì sao (chuỗi Q0–Q5) | **Khung** |
| **KB-B** "Null vỡ ở đâu?" | Trong điều kiện nào thì nhiệt bắt đầu làm ngân hàng lỗ: (a) ít bảo hiểm / PRF; (b) chu kỳ xấu; (c) cú sốc ở đuôi | **Câu hỏi chính, dựng trên KB-A** |
| **KB-C** Ai trả hoá đơn (S1′) | Nông dân, ngân hàng hay ngân sách gánh | **Mục mô tả**, không làm trục, vì quy tắc lùi đã kích hoạt |
| **KB-D** Data science | Chỉ số nhiệt mù với ngân hàng; ML phân tầng; cảnh báo sớm | **Rải vào** ba kịch bản trên |

**Phương án lùi:** nếu K2 (phân tầng theo mức phủ) và L03 (chu kỳ) đều không có công suất, bài lùi về **KB-A thuần** (chuỗi cận trên + một kết quả lượng tín dụng lặp lại được).

## 8. Kết quả Mac đã trả lời gì cho KB-A / KB-B

### KB-A: chuỗi Q0–Q5 (bank_axis §4)

| Câu hỏi | Kết quả trên Mac | Trạng thái |
|---|---|---|
| Q0 Cú sốc có tới địa bàn? | First stage mạnh (F hoán vị 9,7–12,9). Thêm (L07): doanh thu mất kéo dài tới t+3, bồi thường dừng ở năm t | ✅ (L01 đo nhiệt mới: đang chạy) |
| Q1 Ngân hàng có lỗ? | C1 null. Tuyệt đối FS25: +0,057 [−0,077; 0,191] (J03). NCO phi NN null (R5). V&W mất ý nghĩa khi thêm FE division×năm; p hoán vị 0,53 (J05) | ✅ không phát hiện; M07 (nợ xấu NN) đang chạy |
| Q2 Lỗ có bị hoãn (ngăn kéo)? | Vay SX NN −0,98% (p 0,019); vay đất **không đổi**; tỷ phần đất **+0,14 (p 0,08)**; quá hạn + ngừng dồn tích vay SX không tăng (J04). Giả thuyết H-H dự đoán "1590 giảm, 1420 tăng": khớp một nửa, tín hiệu yếu. **TDR: không làm được** | ⚠️ gợi ý yếu; M07 (quá hạn 30–89 riêng) đang chạy |
| Q3 Giá và lượng? | Lãi suất không tăng (loại trừ > 10,5 bp ở FS25). Lượng: tỷ trọng NN −0,118, **xác nhận ngoài mẫu J07 (viết trước): −0,102, p 0,042**. USD: −66 đến −104 nghìn ở ngân hàng FS ≥ 25% trung vị, σ phần dư (L08) | ✅ **kết quả mạnh nhất** |
| Q4 Sức chống chịu | Thanh khoản tăng; NPL, ALLL, trích lập giảm; NIM, ROA, Tier 1 không đổi; tiền gửi có xu hướng trước (K1) | ✅ (C4 không lặp lại 1995–2006) |
| Q5 Vì sao: đê, đóng cổng, hay nước không tới? | Đường cong ρ có CI (L07: 94 → 50 → 40 → 25%). Phép phân biệt sạch nhất theo bank_axis §2.3 là **dấu của tương tác mức phủ trên lượng tín dụng**: K2 và L05-S1 cho null, CI rộng → **chưa phân biệt được** H-Đ với H-T (công suất 6–34% như bank_axis §3 dự báo). Tiền gửi Q1 t+1 theo mức phủ (B05) và tương tác vốn thấp (c″): **chưa chạy** | ❌ còn mở |

### KB-B: "null vỡ ở đâu?"

| Trục điều kiện | Phép | Kết quả |
|---|---|---|
| (a) Ít bảo hiểm | L05-S1 (viết trước), K2 | **0** (tương đương, nhưng biên ≈ 1,3% rộng gấp đôi hiệu ứng chính); K2 null |
| (a) PRF / đồng cỏ | L05-S5 (viết trước) | **0**; L04 (chi tiết) đang chạy |
| (b) Chu kỳ xấu | L05-S2 (viết trước) | **0**; L03 (chi tiết, ×lãi suất) đang chạy |
| (c) Đuôi | L05-S3 (p95: −0,57, p 0,047, p_WY 0,39 → **?**), L05-S4 top 5% → **0**, L02 | L02 hỏng vì lead h = −3 cũng âm (xu hướng trước) |
| ML phân tầng (KB-D) | K4 DML | Không có phân tầng đáng tin. Khớp mô phỏng ds_hte: forest không có công suất ở cỡ tín hiệu này. **M1–M3 (hiệu chỉnh hoán vị) chưa chạy** |
| Cảnh báo sớm (KB-D) | K5 | Nhiệt không thêm thông tin dự báo: ΔAUC +0,003 [−0,004; 0,009] |

**Đọc theo đúng quy tắc của synthesis.md:** "không thấy chỗ vỡ ở cả ba trục thì null bền, cận trên mạnh hơn". Họ viết trước L05 cho **không chỗ vỡ nào**. Nếu L03 và L04 (đang chạy) cũng không thấy, điều kiện lùi về **KB-A thuần** có thể kích hoạt, vì K2 không có công suất. Nhóm quyết sau khi có số sáng 21/12.

## 9. Trạng thái các lỗi FATAL và điều kiện "đổi ý" của phản biện giả lập (review_referees.md)

| Mục | Nội dung | Trạng thái sau đợt J–L |
|---|---|---|
| FATAL 1 | Headline 22/19/59 không qua quy tắc tự đặt | **CI90 thật đã có: 38 điểm % (> 30)** → quy tắc kích hoạt chắc chắn; nhóm quyết A/B |
| FATAL 2 | Định nghĩa s (0,532 vs 0,771) | Việc viết, chưa sửa |
| FATAL 3 | "≤ 1,1 USD/100" đặt sai loại | Đã rõ cơ sở (J02). **Tác động tuyệt đối đã có** (J03), nên có thể viết đúng loại |
| FATAL 4 | Mục "Minh bạch" không báo bốn phép định trước | Việc viết; phép theo mức phủ đầu kỳ đã có thêm K2, L05-S1 |
| Đổi ý #1 | CI90 chung của ρ | ✅ có (J01, L07) → theo A là đúng |
| Đổi ý #2 | Tác động tuyệt đối FS25 | ✅ có (J03, L08) |
| Đổi ý #3 | Phép theo mức phủ đầu kỳ, CI đủ hẹp | ⚠️ null, CI rộng |
| Đổi ý #4 | β₂ vững khi thêm H × quy mô / vốn / nông thôn | ❌ **chưa chạy** (K3 chỉ chia nhóm theo quy mô, không thêm tương tác kiểm soát) |
| Đổi ý #5 | Lượng tín dụng lặp lại 1995–2006, có kế hoạch viết trước | ✅ **J07 XÁC NHẬN**. Theo phản biện: "có thể là kết quả mới nhất của bài" |

## 10. Tài liệu họp tôi soạn hôm nay lệch khỏi đề xuất của đội

- Tài liệu `RQ3_v5_TOAN_CANH_VA_PHAN_VIEC_20261220` đặt **"ai gánh" (KB-C)** làm trục. Cố vấn đề xuất **KB-B trên khung KB-A**, KB-C chỉ là mục mô tả, và quy tắc lùi đã kích hoạt.
- Các phát hiện F0–F3 vẫn đúng, chỉ cần xếp lại vào đúng khung: **F0 = Q0, F1 = Q1, F2 = Q3, F3 = Q5(a)**. Thêm Q2 (ngăn kéo), Q4 (sức chống chịu) và bảng KB-B.
- Phần phân việc theo người và bản đồ tài nguyên giữ nguyên được.

## 11. Việc Mac còn thiếu để khép KB-A/KB-B (chưa chạy, chưa ai giao)

1. β₂ thêm H × quy mô, H × vốn, H × nông thôn (điều kiện đổi ý #4 của phản biện).
2. Tương tác vốn thấp (LowCap) trên dư nợ NN: phép c″ phân biệt "đóng cổng".
3. Tiền gửi Q1 t+1 theo mức phủ (B05): phép d phân biệt "đê đỡ".
4. K4 hiệu chỉnh hoán vị (M1), ổn định hai nửa bang (M2), kiểm rò rỉ K5 (M3).
5. Số khoản vay nông trại nhỏ (RC-C Part II).
