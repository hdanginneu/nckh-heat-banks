# RQ3 v5 — Toàn cảnh bài và phân việc đọc hiểu

**Họp nhóm tối 20/12/2026 · Hạn đọc hiểu: tối thứ Ba 22/12/2026**

- **Người soạn:** Claude Code, theo yêu cầu của Hdang.
- **Trạng thái:** [ĐỀ XUẤT]. Khung bài theo đề xuất của đội agent ngày 18/12 (`r5/synthesis.md`): **KB-B dựng trên khung KB-A**. Hdang và nhóm chốt ngày 23/12.
- **Nhãn:**
  - [SỐ] = kết quả đã chạy, có nguồn;
  - [DIỄN GIẢI] = suy ra từ số;
  - [CHỜ] = đang chạy, có số khoảng sáng 21/12;
  - [CẦN NGUỒN] = chưa có trích dẫn.
- **Tên nguồn viết tắt:**
  - "R1", "J07", "L05"… là các mục trong các tệp `REPORT.md` trên nhánh GitHub;
  - "synthesis", "bank_axis"… là sáu báo cáo của đội agent ngày 17–18/12.

  Đường dẫn đầy đủ ở Phần 2.0.

---

# PHẦN 0. HAI QUYẾT ĐỊNH PHẢI CHỐT (đọc trước)

| Mã | Quyết định | Phương án | Đề xuất (đội agent và Claude) | Căn cứ mới (Mac, 17–20/12) |
|---|---|---|---|---|
| **D1** | Chọn kịch bản bài | **KB-A** Xương sống ngân hàng · **KB-B** "Null vỡ ở đâu?" · **KB-C** Ai trả hoá đơn · **KB-D** Data science (rải, không đứng riêng) | **KB-B trên khung KB-A**; KB-C thành mục mô tả; KB-D rải vào | Có một kết quả ngân hàng lặp lại ngoài mẫu với kế hoạch viết trước (J07). Trục "ai trả" đã kích hoạt quy tắc lùi (xem D2) |
| **D2** | Quy tắc lùi của bản thảo (§5.2): sổ cái chỉ là kết quả chính nếu CI90 chung của tỷ lệ bù rộng ≤ 30 điểm % | **A (S0+)**: làm theo quy tắc · **B (S1′)**: đổi quy tắc sau khi thấy kết quả, ghi công khai | **A**, khớp với D1 = KB-B trên KB-A | [SỐ] CI90 thật đã có: **rộng 38 điểm %** (J01, cân, hạn–nhiệt; L07 cho 51 điểm %) → **quy tắc chắc chắn kích hoạt** |

**Điều kiện lùi của D1 (synthesis):** nếu phân tầng theo mức phủ (K2) và chu kỳ (L03) đều không có công suất, bài lùi về **KB-A thuần**: chuỗi cận trên + một kết quả lượng tín dụng lặp lại được. K2 cho 0; L03 [CHỜ] sáng 21/12.

---

# PHẦN 1. TOÀN CẢNH BÀI

## 1.1 Bài hỏi gì, trả lời gì (đọc mục này là đủ nắm ý)

**Câu hỏi (KB-B trên KB-A).** Ngân hàng cộng đồng cho vay nông nghiệp Mỹ có bị ảnh hưởng khi một mùa nóng làm vùng nông nghiệp mất doanh thu không? Nếu trung bình là không:
- **trong điều kiện nào thì bắt đầu bị ảnh hưởng** ("null vỡ ở đâu");
- **vì sao không**: bảo hiểm cây trồng đã đỡ, hay ngân hàng tự điều chỉnh?

**Tiêu đề gợi ý (bank_axis):** "Hot Seasons and Agricultural Banks: Insured Away or Lent Away?"

**Câu trả lời đến hôm nay:**
1. **Cú sốc là thật và kéo dài (Q0).** Nắng nóng làm doanh thu trồng trọt giảm, và giảm kéo dài 3–4 năm; bồi thường bảo hiểm gần như chỉ trả trong năm đầu.
2. **Ngân hàng không ghi nhận lỗ đo được (Q1).** NCO, nợ xấu, quá hạn không tăng; dự phòng còn giảm.
3. **Ngân hàng điều chỉnh bằng lượng, không bằng giá (Q3).** Dư nợ NN giảm ngay năm nóng, lãi suất không tăng. Kết quả lượng **được xác nhận ngoài mẫu với kế hoạch viết trước** (J07).
4. **"Null" chưa vỡ ở điều kiện nào đã thử (KB-B).** Ít bảo hiểm, năm NN suy thoái, nhiệt cực đoan, đồng cỏ/PRF: họ thống kê viết trước (L05) không tìm thấy chỗ vỡ.
5. **Vì sao (Q5) chưa trả lời được.** Bảo hiểm bù một phần (sổ cái cấp hạt), nhưng phép phân biệt "bảo hiểm đỡ" với "ngân hàng tự siết" chưa đủ công suất.

## 1.2 Đi từ đâu đến đây

- **v3/v4 (PAP v3 đóng băng 13/11/2026):** câu hỏi "nhiệt có gây tổn thất tín dụng không". Kết quả xác nhận: C1 (NCO) **?**, C2 **0**, C3 **0**, C4 thanh khoản **+**, C5 **?** (`RESULTS_RQ3_v3.md`).
- **Bản thảo v5 (17/12, đội agent)** theo kịch bản "Hoá đơn của một mùa nóng" (sổ cái ai trả):
  - đã có tổng quan tài liệu, bối cảnh bảo hiểm, mục Việt Nam, mục "Minh bạch";
  - phản biện giả lập chấm khoảng 57/100 và nêu 4 lỗi FATAL (`review_referees`).
- **18/12:** đội agent đề xuất bốn kịch bản KB-A…KB-D và chọn KB-B trên KB-A (`synthesis`), kèm danh sách việc L00–L09 cho máy Mac.
- **18–20/12 (Mac):** đã chạy các đợt R, J, K, L, và khôi phục tệp 07 (nợ xấu NN), khớp panel_v3 54.337/54.337 dòng. Toàn bộ đang được chạy lại từ đầu để so khớp.
- **Chỉ hai phần có kế hoạch viết trước và khoá hash trước khi chạy:**
  - **J07:** xác nhận lượng tín dụng trên mẫu 1995–2006;
  - **L05:** 5 thống kê "null vỡ ở đâu".

  Ngoài ra còn hai kế hoạch nội bộ (15/10 và 13/11) **không đăng ký công khai**. Mọi phân tích khác là **làm sau**.

## 1.3 Đơn vị: đọc mọi con số cho đúng

- **Nhiệt (H):** ngày–độ trên 29°C, Tmax, tháng 4–9 (PRISM), trung bình theo trọng số tiền gửi của địa bàn chi nhánh, năm t−1. **1σ thô = 234,8 ngày–độ.**
- **σ phần dư:**
  - Sau FE ngân hàng + division×năm, nhiệt chỉ còn dao động **0,21σ thô (≈ 49 ngày–độ)**, tương ứng một mùa nóng "1 trong 4 năm".
  - Ở cấp hạt là **0,174σ (≈ 40 ngày–độ)**.
  - +1σ thô là ngoại suy khoảng 5 lần.
  - Bài báo cáo theo σ phần dư (posthoc bước 2; J01).
- **FS10:** tỷ trọng cho vay NN trước kỳ / 10 điểm %. **β2** = hệ số Nhiệt × FS10: chênh lệch giữa ngân hàng nhiều và ít nông nghiệp trong cùng vùng–năm, **không phải tác động tuyệt đối**. Tác động tuyệt đối ở FS25 = β1 + 2,5·β2.
- **Suy luận:** hoán vị năm thời tiết (R = 1000). Sai số chuẩn cụm quá hẹp với cú sốc tương quan không gian (J05).

## 1.4 Chuỗi Q0–Q5 (khung KB-A): mỗi câu đã trả lời đến đâu

| | Câu hỏi | Trả lời đến hôm nay | Trạng thái |
|---|---|---|---|
| **Q0** | Cú sốc có tới địa bàn ngân hàng? | **Có, và kéo dài** (chi tiết dưới) | ✅ (L01 đo nhiệt mới [CHỜ]) |
| **Q1** | Ngân hàng có lỗ? | **Không phát hiện**, cận trên hẹp | ✅ (M07 nợ xấu NN [CHỜ]) |
| **Q2** | Lỗ có bị hoãn ("ngăn kéo")? | Gợi ý yếu; TDR không có dữ liệu | ⚠️ |
| **Q3** | Giá hay lượng? | **Lượng giảm, giá không tăng**; lượng lặp lại ngoài mẫu | ✅ **mạnh nhất** |
| **Q4** | Sức chống chịu? | Thanh khoản tăng, lợi nhuận và vốn không đổi | ✅ (mô tả) |
| **Q5** | Vì sao: bảo hiểm đỡ, ngân hàng đóng cổng, hay nước không tới? | Bảo hiểm bù một phần; phân biệt hai giả thuyết chưa đủ công suất | ❌ còn mở |

### Q0. Cú sốc ở phía nông trại. Độ chắc: **cao**

- [SỐ] Cấp hạt, mẫu chung 2006–2019, có cân trọng số, theo +1σ thô; đơn vị: phần của doanh thu gốc một năm (L07):

| Khung thời gian | t | t..t+1 | t..t+2 | t..t+3 |
|---|---|---|---|---|
| Doanh thu mất, cộng dồn | 16% | 34% | 44% | 55% |
| Bồi thường hạn/nóng, cộng dồn | 15% | 17% | 17% | 14% |

- [SỐ] Theo σ phần dư: doanh thu hai năm giảm **6,5% doanh thu gốc** (J01).
- [SỐ] Theo footprint ngân hàng: log doanh thu hai năm giảm 0,11–0,14 cho +1σ thô (F hoán vị 9,7–12,9). Cấp hạt của v4: −0,125 [−0,164; −0,086] (posthoc bước 3; bản thảo §6.1).
- [DIỄN GIẢI] Khoản mất kéo dài về sau gần như không ai bù. Ngưỡng 29°C lấy từ Schlenker & Roberts (2009). Phần "nóng làm giảm năng suất" đã được biết; phần **kéo dài nhiều năm và lệch thời điểm với bồi thường** cần Mai kiểm tài liệu [CẦN NGUỒN].

### Q1. Ngân hàng có lỗ? Độ chắc: **cao** (không phát hiện, cận hẹp)

- [SỐ] C1 (NCO cộng dồn 7 năm): −0,0120 [−0,0426; 0,0186], p 0,54. Tuyệt đối ở FS25: +0,057 [−0,077; 0,191] (J03).
- [SỐ] Quy ra tiền: **chênh lệch** tổn thất giữa ngân hàng nhiều và ít nông nghiệp không vượt khoảng **1,1 USD trên 100 USD doanh thu mất**:
  - 0,96–1,87 USD tuỳ cận;
  - 0,5–3,7 USD theo hệ số k.

  Đây là cận của chênh lệch tương đối, **không phải phần ngân hàng gánh** (R3; J02).
- [SỐ] NCO phi NN không đổi (kiểm âm tính, R5). Dự phòng giảm, không hồi lại; NPL, ALLL, trích lập giảm (K1).
- [SỐ] Tái lập Vollmar & Wening: hệ số +0,020 chỉ có ý nghĩa với SE cụm (p < 0,001); p hoán vị 0,53; mất hẳn khi thêm FE division×năm (J05).
- [CHỜ] Nợ xấu NN, nợ xấu vay SX NN (P2), nợ xấu phi NN (M07).

### Q2. Lỗ có bị hoãn? Độ chắc: **thấp**

- [SỐ] Vay SX NN −0,98% (p 0,019); vay đất NN không đổi; **tỷ phần vay đất trong sổ NN +0,14 điểm % (p 0,08)** (J04).
  - Giả thuyết "hoãn" (H-H, bank_axis) dự đoán vay SX giảm và vay đất tăng: **khớp một nửa, tín hiệu yếu.**
- [SỐ] Quá hạn + ngừng dồn tích của vay SX không tăng (cận trên CI90 0,017 điểm %).
- TDR NN: **không làm được** (tệp 07 không có cột TDR). [CHỜ] Quá hạn 30–89 tách riêng (M07).

### Q3. Giá hay lượng? Độ chắc: **khá cao**

- [SỐ] **Giá:** lãi suất vay SX NN không tăng: +0,014 (p 0,40). Loại trừ mức tăng trên khoảng 10,5 điểm cơ bản ở FS25 theo σ thô (≈ 2,2 bp theo σ phần dư) (bản thảo §6.4; J03).
- [SỐ] **Lượng (mẫu 2007–2024, R1):**
  - tỷ trọng cho vay NN **−0,118 điểm %** (p 0,001);
  - tăng trưởng log dư nợ NN **−0,66%** (p 0,018).

  Giảm mạnh ở quý 2–3; năm sau phục hồi khoảng một nửa.
- [SỐ] **Xác nhận viết trước J07 (1995–2006):** tỷ trọng NN **−0,102** (p 0,042) → XÁC NHẬN. J07 xác nhận **tỷ trọng**, không phải tăng trưởng dư nợ.
- [SỐ] USD, theo σ phần dư: ngân hàng trung vị có FS ≥ 25% cho vay NN ít hơn khoảng **66–104 nghìn USD** (0,3–0,5% sổ NN) (L08).
- **Giới hạn:**
  - Ba lead của tăng trưởng dư nợ NN đều âm (tổng −0,73), nên chưa loại trừ được xu hướng trước nhỏ.
  - Tổng dư nợ có xu hướng trước ở phần phi NN; xu hướng này biến mất khi kiểm soát tốc độ ấm lên dài hạn, và kết quả NN không đổi (J06).
- [DIỄN GIẢI] Lượng giảm mà giá không tăng thì **không** phù hợp với siết bằng lãi suất; phù hợp với **cầu giảm** hoặc **siết bằng điều kiện ngoài lãi suất**. Không viết "ngân hàng cắt tín dụng".

### Q4. Sức chống chịu. Độ chắc: **mô tả**

- [SỐ] Thanh khoản tăng trong năm nóng: C4 +0,175, p_WY 0,002. Nhưng **không lặp lại ở 1995–2006** (z −2,17) và yếu khi bỏ West South Central.
- [SỐ] NIM, ROA, vốn Tier 1 không đổi; tiền gửi có xu hướng trước. Rời mẫu không liên quan nhiệt × FarmShare (K1; bản thảo §6.6).

### Q5. Vì sao? Độ chắc: **còn mở**

- [SỐ] **Sổ cái cấp hạt (KB-C, nay là mục mô tả):**
  - tỷ lệ bồi thường / doanh thu mất giảm theo khung thời gian: **94% → 50% → 40% → 25%** (L07, mẫu 2006–2019; CI95 ở t..t+3 là [7%; 52%]);
  - trên mẫu 2006–2021, t..t+1 là **41% [24%; 76%]** (R3);
  - bác "bù đủ 100%" (p 0,007);
  - trợ cấp trực tiếp không bù (CI [−15%; 10%]);
  - bản không cân, mọi nguyên nhân cho 118–128% với CI rất rộng.
- [SỐ] **Phép phân biệt "bảo hiểm đỡ" (H-Đ) với "ngân hàng tự siết" (H-T)** theo bank_axis §2.3 là dấu của tương tác mức phủ bảo hiểm trên **lượng tín dụng**:
  - nếu bảo hiểm đỡ: dư nợ giảm nhiều hơn ở nơi phủ cao;
  - nếu ngân hàng tự siết: dư nợ giảm nhiều hơn ở nơi phủ thấp.

  Kết quả: K2 và L05-S1 cho 0 với CI rộng → **chưa phân biệt được**, đúng như công suất dự báo (6–34%).
- **Chưa chạy:**
  - tiền gửi quý 1 năm sau theo mức phủ (dấu hiệu của "bảo hiểm đỡ");
  - tương tác vốn thấp (dấu hiệu của "tự siết");
  - số khoản vay nông trại nhỏ.

## 1.5 KB-B: "null vỡ ở đâu?"

| Trục điều kiện | Phép | Kết quả |
|---|---|---|
| (a) Ít bảo hiểm | L05-S1 (viết trước); K2 | **0** (biên tương đương ≈ 1,3%, rộng gấp đôi hiệu ứng chính) |
| (a) Đồng cỏ / PRF sau 2016 | L05-S5 (viết trước); L04 | **0**; L04 [CHỜ] |
| (b) Chu kỳ NN xấu | L05-S2 (viết trước); L03 | **0**; L03 [CHỜ] |
| (c) Đuôi: NCO NN > p95 | L05-S3 (viết trước) | −0,57 điểm %, p 0,047 nhưng p_WY 0,39 → **?** |
| (c) Nhiệt cực đoan top 5% | L05-S4 (viết trước) | **0** |
| (c) Đuôi, phân tích làm sau | L02 | Không đọc được: lead h = −3 cũng âm (xu hướng trước) |
| ML phân tầng (KB-D) | K4 DML | Không có phân tầng đáng tin (khớp mô phỏng của ds_hte: forest không có công suất ở cỡ tín hiệu này) |
| Cảnh báo sớm (KB-D) | K5 | Nhiệt không thêm thông tin dự báo: ΔAUC +0,003 [−0,004; 0,009] |

**Kết luận theo quy tắc của synthesis:** họ viết trước **không thấy chỗ vỡ ở cả ba trục**, nghĩa là null bền và cận trên mạnh hơn. Đây là kết quả có nghĩa, không phải thất bại. Nhưng biên tương đương rộng: nó chỉ loại trừ được các hiệu ứng lớn.

## 1.6 Kết quả xấu và giới hạn (bắt buộc viết)

1. **Đo phơi nhiễm là hạn chế số một:** dùng FarmShare t−1 làm C1 dịch từ −0,012 sang −0,064; bỏ quan sát rò rỉ làm C1 dịch khoảng 1Δ (bản thảo §6.6, §8).
2. C2 "tương đương 0" chỉ giữ ở 52,6% lần lặp hoán vị → không kết luận. C3 bị cờ placebo. C4 không lặp lại ở 1995–2006.
3. Tổng dư nợ, tiền gửi và đuôi phân phối có xu hướng trước. Chỉ dư nợ NN dùng được.
4. Bỏ FE ngân hàng làm C1 đổi dấu, vì khi đó nhiệt đo khí hậu nền (R5).
5. Phần lớn là phân tích làm sau. Chỉ J07, L05 viết trước có khoá hash.
6. Không có TDR. Hệ thống Tín dụng Nông nghiệp (Farm Credit System) không nằm trong mẫu.

## 1.7 Câu hỏi mở và việc còn thiếu

| Mã | Câu hỏi / việc | Ai |
|---|---|---|
| D1, D2 | Phần 0 | Cả nhóm, Hdang chốt |
| Q-a | Q5 (vì sao) chưa trả lời được: chấp nhận báo "chưa phân biệt được, kèm MDE", hay chạy thêm tiền gửi quý 1 theo mức phủ và tương tác vốn thấp? | Thịnh đề xuất, Hdang chốt |
| Q-b | Phản biện giả lập đòi kiểm β₂ khi thêm H × quy mô, H × vốn, H × nông thôn: **chưa chạy** | Thịnh thiết kế, máy Mac chạy |
| Q-c | Nếu L03, L04 (sáng 21/12) cũng 0: lùi về KB-A thuần? | Cả nhóm |
| Q-d | Bốn lỗi FATAL của phản biện giả lập: (1) headline 22/19/59 (xử lý bằng D2 = A); (2) định nghĩa s; (3) câu "1,1 USD" phải viết là chênh lệch tương đối (đã có tác động tuyệt đối J03); (4) mục "Minh bạch" phải báo đủ các phép định trước | Hdang, Thịnh, Khánh |
| Q-e | Khoảng 70–87 chỗ [CHỜ] và số [Mac] trong bản thảo: phần lớn đã có số, xem `DOI_CHIEU_BAN_THAO_v5_VOI_KET_QUA_MAC_20261220.md` mục 3 | Thịnh, Khánh |
| Q-f | [CẦN NGUỒN]: "doanh thu mất kéo dài nhiều năm" đã có ai đo chưa; các dòng [chưa kiểm] trong agree_clash | Mai |

## 1.8 Dàn ý bài theo KB-B trên KB-A (đề xuất)

| Mục | Nội dung | Người viết (theo HANDOFF_v3, S10) |
|---|---|---|
| Tóm tắt, 1. Giới thiệu | Câu hỏi 1.1. Mở bằng Basel/ECB (tổn thất trước và sau bảo hiểm) + FDIC, không mở bằng "giám sát Mỹ ngày càng quan tâm" (Mỹ đã rút năm 2025). Đóng góp: (i) chuỗi cận trên cho tổn thất ngân hàng; (ii) lượng tín dụng giảm, xác nhận ngoài mẫu; (iii) null bền qua các điều kiện viết trước; (iv) suy luận hoán vị cho thấy kết quả kiểu SE cụm không đứng vững | Hdang |
| 2. Tổng quan tài liệu | Theo bản thảo §2 + bảng đồng ý / xung đột (agree_clash): Jaromczyk, Heil–Pogach–Polson, FDIC 2022-03 đồng ý; Vollmar & Wening, CEPR DP22128 xung đột bề mặt; Islam & Singh, Liu cùng chiều với kết quả lượng. Lỗi bad control khi kiểm soát bồi thường | Mai |
| 3. Bối cảnh thể chế | Bảo hiểm cây trồng (cơ chế "đê"), ngân hàng cộng đồng, vay SX và vay đất | Mai + Hữu Anh |
| 4. Dữ liệu | Call Report, tệp 07 đã khôi phục, PRISM và hai đơn vị σ, RMA, BEA (bồi thường ở dòng 140), Bảng 1 | Hữu Anh |
| 5. Thiết kế | Đặc tả v4; hoán vị năm; Δ và TOST; J07, L05 viết trước; giả thuyết H-Đ / H-T / H-K / H-H và dự đoán có thể bác bỏ (bank_axis §2.3); công suất (bank_axis §3) | Thịnh |
| 6. Kết quả | 6.1 Q0; 6.2 Q1; 6.3 Q2; 6.4 Q3 (+ J07); 6.5 Q4; 6.6 KB-B: null vỡ ở đâu; 6.7 Q5 và sổ cái cấp hạt (mô tả); 6.8 Độ vững | Khánh (bảng/hình), Thịnh (kiểm số) |
| 7. Thảo luận · 8. Hạn chế · 9. Kết luận | Theo 1.4–1.6; mục Việt Nam giữ từ bản thảo §7.3 | Hdang (+ Thịnh cho mục 8) |
| Phụ lục | Hash và thời điểm khoá; sổ cái làm trước / làm sau; bảng theo h; σ thô; tái lập | Thịnh, Khánh |

---

# PHẦN 2. PHÂN VIỆC TỪNG NGƯỜI

## 2.0 Tài nguyên chung: ở đâu, vào bằng cách nào

| Tài nguyên | Ở đâu | Cách vào |
|---|---|---|
| **Tài liệu này** | Google Drive › NCKH - NEU › **RQ3 v5 — Họp 20-12-2026 (ĐỌC TRƯỚC)** | https://drive.google.com/drive/folders/1wna81XtM8TF9BtHAWSTetegHXByYXE6o |
| **Bản thảo v5** (`BAI_BAO_RQ3_v5_draft.docx`) và **sáu báo cáo của đội agent** (synthesis, review_referees, bank_axis, ds_hte, agree_clash, 04_tai_lieu_hop_19_12) | Thư mục Drive của tài liệu này › `tai_lieu_agent_18_12` | Hdang tải lên trước họp |
| **Code + báo cáo kết quả Mac** (REPORT.md từng đợt, bảng csv, hình) | GitHub, nhánh **`rq3-v5-hop-20261220`** | https://github.com/hdanginneu/nckh-heat-banks/tree/rq3-v5-hop-20261220 |
| **Bảng đối chiếu** bản thảo ↔ kết quả Mac (chỗ [CHỜ] nào đã có số, ở tệp nào) | cùng nhánh: `docs/DOI_CHIEU_BAN_THAO_v5_VOI_KET_QUA_MAC_20261220.md` | như trên |
| Code v3 đóng băng, PAP v3, kết quả xác nhận v3 | cùng repo: `_claude_pap/rq3_v3/`, `_claude_pap/PAP_v3.md`, `_claude_pap/RESULTS_RQ3_v3.md` | như trên |
| Dữ liệu đầu vào (407 MB, có MANIFEST) | Google Drive › NCKH - NEU › HANDOFF v3 (07-11-2026) › `_handoff_v3` › `data_inputs` | tải về, đặt theo README §2–4 của repo |
| **Tệp 07 đã khôi phục** (936.780 byte, SHA-256 `3c180ab2…6112d9bf7c`) và dữ liệu RMA đã tải | Thư mục Drive của tài liệu này › `du_lieu_bo_sung` | **Bản 07 trong `data_inputs` cũ là bản HỎNG (6 KB)** |
| Bản thảo v4 (cũ) | Google Drive › NCKH - NEU › `_TEAM_DRIVE_RQ3_2026-11-16` › `01_Bai_bao` | |
| Tài liệu tham khảo | Google Drive › NCKH - NEU › `Danh sách bài báo mới`; `DANH_MUC_TAI_LIEU_THAM_KHAO_2026-11-04.xlsx` | |
| Quyết định, quy ước | repo: `DECISIONS.md`, `docs/QUY_UOC_HE_THONG.md`, `HANDOFF_v3.md` | |

**Bản đồ thư mục kết quả Mac** (trong `_claude_pap/` trên nhánh GitHub; mỗi thư mục có `REPORT.md`):

| Thư mục | Đợt | Phục vụ câu nào |
|---|---|---|
| `rq3_v5/audit/`, `rq3_v5/repro_v4/` | Kiểm tra dữ liệu; tái lập v4 (145/145) | Tái lập |
| `rq3_v5_posthoc/` (`out/REPORT.md`) | Bước 0–7: đơn vị σ, cận trên, pass-through | Q0, Q1 |
| `rq3_v5_reframe/` | R1 dư nợ NN; R2 RMA; R3 sổ cái; R4 nóng lên dài hạn; R5 kiểm âm tính | Q3, Q5 |
| `rq3_v5_reframe2/` | J01 ρ; J02 USD; J03 tuyệt đối; J04 ngăn kéo; J05 V&W; J06 xu hướng trước; **J07 xác nhận**; J08 RMA; J09 bảng | Q1–Q3, Q5 |
| `rq3_v5_reframe3/` | K1 trục ngân hàng; K2–K3 dị biệt; K4 DML; K5 cảnh báo sớm | Q4, KB-B, KB-D |
| `rq3_v5_round4/` | **L05 viết trước**; L02 đuôi; L06 HPP; L07 ρ; L08 USD; M07; L01, L03, L04, L09 [CHỜ] | KB-B, Q5 |

## 2.1 Phần chung: ai cũng đọc trước (~2 giờ)

1. Tài liệu này: Phần 0 và Phần 1.
2. `synthesis.md` (đội agent, 18/12): mục 0–3 (bốn kịch bản, đề xuất, danh sách cắt).
3. `04_tai_lieu_hop_19_12.md`: kết quả đáng tin nhất / yếu nhất, hai lựa chọn A/B.
4. Bản thảo `BAI_BAO_RQ3_v5_draft.docx`: Tóm tắt, mục 1, 6.4–6.5, 7. Đọc để biết văn bản hiện có; khung sẽ đổi theo D1.
5. `review_referees.md`: mục 0 và mục 3 (việc phải làm trước khi nộp).

---

## 2.2 Hdang: trưởng nhóm; Giới thiệu, Thảo luận, Kết luận; chốt D1, D2

**Đầu mục việc:**
- Chủ trì họp.
- Chuẩn bị quyết định D1, D2 và Q-a…Q-c.
- Hỏi giảng viên: "đổi trục sau khi quy tắc tự đặt kích hoạt có chấp nhận được không, nếu công khai?". Câu này chỉ cần hỏi nếu nhóm nghiêng về B.

**Cần hiểu rõ:**
- Vì sao đội agent chọn KB-B trên KB-A.
- Vì sao quy tắc lùi kích hoạt (CI90 rộng 38 điểm %).
- Q3 và J07 là xương sống.
- Q5 còn mở.

**Cần đánh giá:**
- Câu hỏi 1.1 viết thành 3 câu đóng góp được không?
- Nếu L03, L04 cũng 0, bài KB-A thuần có đủ chất cho NEU không (phản biện ước 67–72)?
- Kế hoạch kỷ yếu để lấy điểm Công bố.

**Đọc ở đâu:**
1. `synthesis.md` toàn bộ.
2. `bank_axis.md` mục 0 và 4 (chuỗi Q0–Q5, tiêu đề).
3. `review_referees.md` mục 0, 2.4 ("điều gì làm tôi đổi ý"), 3.
4. `_claude_pap/rq3_v5_reframe2/REPORT.md` mục J07.
5. `_claude_pap/rq3_v5_round4/REPORT.md` mục L05.

**Nộp trước 22/12:** phiếu phản hồi + ý kiến sơ bộ D1, D2.

## 2.3 Mai: Tổng quan tài liệu, bối cảnh thể chế, tài liệu tham khảo

**Đầu mục việc:**
- Hiểu bảng đồng ý / xung đột.
- Kiểm các nguồn [chưa kiểm].
- Rà tài liệu cho Q0 (khoản mất kéo dài) và Q5 (bảo hiểm như "đê", cung/cầu tín dụng sau sốc).

**Cần hiểu rõ:**
- Vì sao kết quả của Vollmar & Wening không đứng vững với hoán vị (J05).
- Lỗi bad control khi kiểm soát bồi thường (Heil–Pogach–Polson; L06).
- Khác biệt estimand giữa các bài.

**Cần đánh giá:**
- Các dòng [chưa kiểm] trong agree_clash: số 309/353 FDIC, Basel RMA60, con số của Islam & Singh, FDIC 2022-03 "~6% doanh thu".
- Li et al. (2024) bản sửa 01/12/2026, Bảng 2A (mốc Δ của C1).
- Jaromczyk et al. (2026) Bảng 7 và Hình 5.
- Có bài nào đo "doanh thu mất kéo dài nhiều năm sau mùa nóng"?
- So tỷ lệ bù của bài với Jaromczyk (khoảng 30% cấp bang).

**Đọc ở đâu:**
1. `agree_clash.md` toàn bộ.
2. Bản thảo mục 2, 3.
3. `review_referees.md` R1-4, R2-2.
4. `_claude_pap/rq3_v5_reframe2/REPORT.md` J05, J08.
5. `_claude_pap/rq3_v5_round4/REPORT.md` L06, L07.
6. Drive "Danh sách bài báo mới".

**Nộp trước 22/12:** phiếu phản hồi + danh sách nguồn đã kiểm / chưa kiểm (mỗi dòng: tác giả–năm–trang–ý dùng).

## 2.4 Hữu Anh: Dữ liệu

**Đầu mục việc:**
- Hiểu mọi nguồn dữ liệu và mã Call Report của các kênh ngân hàng.
- Kiểm định nghĩa outcome M07.
- Điền Bảng 1.

**Cần hiểu rõ:**
- Bảng "mọi kênh ngân hàng" (bank_axis §1): kênh nào đã có, kênh nào thiếu mã.
- Tệp 07: hỏng ra sao, đã khôi phục và kiểm khớp thế nào.
- RMA: mã 999 từ 2012; tỷ lệ EU giảm từ 0,416 xuống 0,266.
- Hai đơn vị σ.

**Cần đánh giá:**
- Định nghĩa outcome M07 (nợ xấu = quá hạn ≥ 90 ngày + ngừng dồn tích; mẫu số = dư nợ NN t−1) có đúng mã không?
- Lấy TDR NN và số khoản vay nông trại nhỏ (RC-C Part II) ở đâu?
- Bảng 1 còn thiếu ô nào?

**Đọc ở đâu:**
1. `bank_axis.md` mục 1.
2. `_claude_pap/rq3_v5/audit/BAO_CAO_DU_LIEU_20261217.md`.
3. `_claude_pap/rq3_v5_round4/REPORT.md` M07 + `M07_ag_npl.py`.
4. `_claude_pap/rq3_v5_reframe2/REPORT.md` J04, J08, J09.
5. Bản thảo mục 4.

**Nộp trước 22/12:** phiếu phản hồi + danh sách biến / mã cần sửa hoặc bổ sung.

## 2.5 Thịnh: Phương pháp, công suất, kiểm số

**Đầu mục việc:**
- Hiểu thiết kế, các giả thuyết có thể bác bỏ và công suất.
- Đối chiếu số [Mac] của dòng ngân hàng trong bản thảo với `REPORT.md`.
- Đề xuất cách xử lý Q-a, Q-b.

**Cần hiểu rõ:**
- Đặc tả v4, hoán vị năm, κ, Westfall–Young, TOST.
- CI Fieller theo hoán vị cho ρ.
- Tập Anderson–Rubin.
- Năm giả thuyết H-Đ, H-T, H-ĐT, H-K, H-H và bảng dự đoán (bank_axis §2.3).
- MDE (bank_axis §3).
- Cơ chế khoá hash J07, L05.
- Vì sao forest không có công suất (ds_hte).

**Cần đánh giá:**
- Mục "Minh bạch" viết thế nào cho trung thực (FATAL 4)?
- Có cần chạy β₂ với H × quy mô / vốn / nông thôn (Q-b) không?
- Thiết kế phép phân biệt Q5 còn lại.
- Biên tương đương của L05 có hợp lý không?

**Đọc ở đâu:**
1. `review_referees.md` mục 2 (phản biện phương pháp).
2. `bank_axis.md` mục 2–3.
3. `ds_hte.md`.
4. `_claude_pap/rq3_v5_round4/L05_PLAN.md`, `_claude_pap/rq3_v5_reframe2/J07_plan.md`.
5. `docs/DOI_CHIEU_BAN_THAO_v5_VOI_KET_QUA_MAC_20261220.md`.
6. Code lõi `v5_core.py`, `rf2.py`, `rf3.py`.

**Nộp trước 22/12:** phiếu phản hồi + bảng đối chiếu các số [Mac] dòng ngân hàng (khớp / lệch, ghi tệp nguồn).

## 2.6 Khánh: Bảng/hình, tái lập, độ vững

**Đầu mục việc:**
- Hiểu chuỗi chạy.
- Đọc báo cáo so khớp lần chạy lại.
- Đề xuất bộ bảng/hình theo khung Q0–Q5 + KB-B.

**Cần hiểu rõ:**
- Thứ tự và phụ thuộc giữa các đợt.
- `verify_v5.py`.
- `SO_SANH_VOI_BAN_CU.md` (Hdang gửi sau khi chạy xong).
- Thiết kế K5 và kiểm rò rỉ (ds_hte §5).

**Cần đánh giá:**
- Bộ bảng/hình đề xuất có đủ và gọn không:
  - B1 mô tả;
  - B2 Q1 tổn thất (C1–C3, NPL, tuyệt đối);
  - B3 Q3 giá và lượng theo h, kèm J07;
  - B4 Q2 ngăn kéo;
  - B5 KB-B (L05);
  - B6 sổ cái mô tả;
  - H1 dư nợ NN h = −3..6;
  - H2 CI trên thang Δ (bản thảo Hình 2);
  - H3 ρ theo khung thời gian.
- Tệp nào báo "KHÁC" khi chạy lại?

**Đọc ở đâu:**
1. `review_referees.md` mục 3.
2. Bản thảo các Bảng 2–7, Hình 2.
3. `_claude_pap/rq3_v5_reframe3/REPORT.md`.
4. `_claude_pap/rq3_v5_round4/REPORT.md` L02, L06–L08.
5. `ds_hte.md` mục 5.
6. `_claude_pap/RUN_V5_FULL.sh`, `verify_v5.py`.

**Nộp trước 22/12:** phiếu phản hồi + phác thảo danh sách bảng/hình (tên, nội dung, nguồn số).

## 2.7 Lịch

| Thời điểm | Việc |
|---|---|
| Tối 20/12 | Họp: Hdang trình bày Phần 0–1 (15 phút), giao Phần 2 |
| Sáng 21/12 | Lần chạy lại toàn bộ xong; có số L01, L03, L04, L09, M07; cập nhật tài liệu này |
| 21–22/12 | Mỗi người đọc phần mình |
| **Tối 22/12** | **Hạn nộp phiếu phản hồi** |
| 23/12 | Hdang chốt D1, D2, Q-a…Q-f; giao việc viết |

## 2.8 Phiếu phản hồi (mỗi người một phiếu)

```
Người: …                 Phần phụ trách: …
1. Đã đọc: …
2. Tóm tắt phần của tôi trong 3 câu, bằng lời của mình: …
3. Quyết định:  [ ] Chốt như đề xuất   [ ] Chốt có sửa   [ ] Không đồng ý
4. Ý kiến về D1 (KB-A / KB-B / KB-C) và D2 (A / B), kèm lý do: …
5. Đề xuất cải tiến (mỗi dòng: đề xuất + lý do + cần thêm số/phân tích gì): …
6. Chỗ chưa hiểu / số nghi ngờ (ghi tệp + mục): …
```
