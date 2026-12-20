# RQ3 v5 — Toàn cảnh bài và phân việc đọc hiểu

**Họp nhóm tối 20/12/2026 · Hạn đọc hiểu: tối thứ Ba 22/12/2026**

Người soạn: Claude Code, theo yêu cầu của Hdang. Trạng thái: **[ĐỀ XUẤT]**. Hướng bài và phân công chờ Hdang và nhóm chốt ngày 23/12.

**Cách đọc nhãn trong tài liệu:**
- **[SỐ]**: kết quả đã chạy ra, có tệp nguồn ghi trong ngoặc.
- **[DIỄN GIẢI]**: điều nhóm suy ra từ số, còn tranh luận được.
- **[CHỜ]**: đang chạy, có số khoảng sáng 21/12.
- **[CẦN NGUỒN]**: con số chưa có trích dẫn.

Tên tệp nguồn viết tắt; đường dẫn đầy đủ ở Phần 2.0.

---

# PHẦN 1. TOÀN CẢNH BÀI

## 1.1 Bài hỏi gì, trả lời gì (đọc mục này là đủ nắm ý)

**Câu hỏi.** Khi một mùa nóng làm vùng nông nghiệp Mỹ mất doanh thu, **khoản mất đó rơi vào ai**: nông dân, bảo hiểm cây trồng (Nhà nước trợ cấp phí), hay ngân hàng cộng đồng cho vay nông nghiệp? Và ngân hàng **phản ứng thế nào**?

**Câu trả lời đến hôm nay:**
1. **Nắng nóng làm doanh thu trồng trọt giảm, và giảm kéo dài 3–4 năm**, trong khi bồi thường bảo hiểm gần như chỉ trả trong năm đầu.
2. **Ngân hàng gần như không chịu lỗ tín dụng.** NCO, nợ xấu và quá hạn không tăng; dự phòng còn giảm.
3. **Bảo hiểm bù một phần đáng kể**, chủ yếu trong năm xảy ra cú sốc. Phần bù nhỏ dần khi tính khung thời gian dài hơn, vì doanh thu tiếp tục giảm thêm 2–3 năm sau.
4. **Dư nợ cho vay NN của ngân hàng giảm ngay trong năm nóng**, chủ yếu ở vay sản xuất NN, rồi phục hồi khoảng một nửa vào năm sau. Đồng thời thanh khoản tăng.

**Điều chưa trả lời được, và là điều quyết định bài "có ích" đến đâu:** dư nợ NN giảm là do **ngân hàng siết (cung)** hay do **nông dân vay ít đi (cầu)**? Ví dụ, nông dân có tiền bảo hiểm, hoặc mùa màng kém nên cần ít vốn lưu động hơn. Hai cách giải thích này dẫn tới hai thông điệp chính sách khác hẳn nhau (mục 1.5, Q7).

## 1.2 Đi từ đâu đến đây

- **v3/v4 (PAP v3 đóng băng 13/11/2026):** câu hỏi "nhiệt có gây tổn thất tín dụng không".
  - Kết quả xác nhận: C1 (NCO) **?**, C2 **0**, C3 **0**, C4 thanh khoản **+**, C5 **?**.
  - Bản thảo v4: "tác động lớn nhất có thể là bao nhiêu" (`RESULTS_RQ3_v3.md`, `BAI_BAO_RQ3_v4.md`).
- **v5 (17–20/12/2026):** dùng lại đúng đặc tả v4.
  - Câu hỏi được mở rộng thành "ai gánh khoản mất".
  - Thêm dữ liệu bảo hiểm (RMA), thu nhập nông trại (BEA), và các thành phần dư nợ.
- **Hầu hết phân tích v5 là LÀM SAU (post hoc).** Chỉ hai phần có kế hoạch viết trước và khoá hash SHA-256 trước khi chạy:
  - **J07:** xác nhận trên mẫu ngoài 1995–2006;
  - **L05:** 5 thống kê dị biệt.
- **Kiểm chứng:**
  - v4 tái lập trùng tuyệt đối (145/145 job).
  - Tệp dữ liệu nợ xấu NN (tệp 07) bị hỏng ngày 15/10 đã được khôi phục ngày 20/12, khớp panel_v3 trên 54.337/54.337 dòng.
  - Toàn bộ v5 đang được chạy lại từ đầu để so khớp.

## 1.3 Đơn vị: đọc mọi con số cho đúng

- **Nhiệt (H):** số ngày–độ trên 29°C, Tmax, tháng 4–9 (PRISM). Lấy trung bình theo trọng số tiền gửi của các hạt ngân hàng hoạt động, năm t−1. **1σ thô = 234,8 ngày–độ.** [SỐ] (posthoc REPORT, bước 2)
- **σ phần dư:** sau khi trừ FE ngân hàng và FE division×năm, nhiệt chỉ còn dao động **0,21σ thô (≈ 49 ngày–độ)**, tương ứng một mùa nóng "1 trong 4 năm". Cú +1σ thô tương đương sự kiện khoảng 1 trong 1.300 năm, tức ngoại suy khoảng 5 lần. [SỐ] (posthoc bước 2)
  - → **Bài v5 báo cáo theo σ phần dư; σ thô để ở phụ lục.** Để đổi từ σ thô sang σ phần dư, nhân với khoảng 0,2.
- **FS10:** tỷ trọng cho vay NN trước kỳ / 10 điểm %. "Ngân hàng FS25" là ngân hàng có 25% dư nợ cho vay NN.
- **β2:** hệ số tương tác Nhiệt × FS10, đo "ngân hàng càng nông nghiệp thì phản ứng thêm bao nhiêu".
- **Suy luận:** hoán vị năm thời tiết (derangement, R = 1000, seed 20261115). p_RI là p hoán vị. Không dùng sai số chuẩn cụm làm suy luận chính, vì chúng quá hẹp; lý do xem mục 1.4.

## 1.4 Bốn phát hiện chính

### F0. Nắng nóng làm mất doanh thu trồng trọt, và khoản mất kéo dài. Độ chắc: **cao**

- [SỐ] Cấp hạt, mẫu chung 2006–2019, có cân trọng số theo doanh thu gốc, tính theo +1σ thô nhiệt hạt. Đơn vị: phần của doanh thu gốc một năm (round4 L07, `L07_rho.csv`):

| Khung thời gian | t | t..t+1 | t..t+2 | t..t+3 |
|---|---|---|---|---|
| Doanh thu mất, cộng dồn | 16% | 34% | 44% | 55% |
| Bồi thường hạn/nóng, cộng dồn | 15% | 17% | 17% | 14% |

- [SỐ] Theo σ phần dư (một mùa nóng điển hình, khoảng 40 ngày–độ ở cấp hạt): doanh thu hai năm giảm **6,5% doanh thu gốc** (reframe2 J01).
- [SỐ] Theo footprint của ngân hàng: log doanh thu trồng trọt hai năm giảm 0,11–0,14 cho +1σ thô (p hoán vị 0,002–0,003; F hoán vị 9,7–12,9), gần mức −0,125 cấp hạt của v4 (posthoc REPORT bước 3).
- [DIỄN GIẢI] Doanh thu tiếp tục giảm thêm 2–3 năm sau cú sốc, trong khi bồi thường dừng ở năm t. Đây là lý do tỷ lệ bù (F3) giảm dần khi tính khung thời gian dài hơn: **phần mất kéo dài về sau gần như không ai bù, nên rơi vào nông dân**.
- [CHỜ] L01: dựng biến nhiệt theo trọng số doanh thu cây trồng thay cho trọng số tiền gửi, có kết quả sáng 21/12.
- Lưu ý đơn vị: +1σ thô là ngoại suy (mục 1.3). Muốn đọc theo một mùa nóng điển hình thì nhân các con số trong bảng với khoảng 0,17.

### F1. Ngân hàng gánh rất ít. Độ chắc: **cao** (kết quả 0 với cận hẹp)

- [SỐ] NCO cộng dồn 7 năm: loại trừ mức tăng trên 0,047 điểm % dư nợ, ở FS25 với +1σ thô (`RESULTS_RQ3_v3.md` §2).
- [SỐ] Quy ra tiền: ngân hàng chịu nhiều nhất **khoảng 1,1 USD NCO trên 100 USD doanh thu nông trại mất**.
  - Khoảng 0,96–1,87 USD tuỳ cách lấy cận.
  - Khoảng 0,5–3,7 USD theo hệ số doanh thu/dư nợ (k).
  - Nguồn: reframe REPORT R3(C), reframe2 REPORT J02.
- [SỐ] Dự phòng giảm trong năm nóng và không hồi lại về sau (`RESULTS_RQ3_v3.md`). NPL, ALLL và trích lập giảm; NIM, ROA, vốn Tier 1 không đổi (reframe3 REPORT K1).
- [SỐ] Quá hạn và ngừng dồn tích của vay SX NN không tăng; cận trên CI90 ở h3 là 0,017 điểm % (reframe2 J04).
- [CHỜ] Nợ xấu NN (≥ 90 ngày + ngừng dồn tích), nợ xấu vay SX NN (P2), quá hạn 30–89 ngày NN, nợ xấu phi NN: M07, có kết quả sáng 21/12.

### F2. Dư nợ NN giảm ngay trong năm nóng. Độ chắc: **khá**, nhưng có giới hạn

- [SỐ] Mẫu chính 2007–2024, β2 theo +1σ thô × FS10 (reframe REPORT R1):
  - tỷ trọng cho vay NN **−0,118 điểm %** (p 0,001);
  - tăng trưởng log dư nợ NN **−0,66%** (p 0,018), khoảng −1,7% ở ngân hàng FS25.
- [SỐ] Mức giảm nằm ở **vay sản xuất NN** (−0,98%, p 0,019); vay đất NN không đổi (reframe2 J04). Giảm mạnh nhất ở quý 2–3; năm sau phục hồi khoảng một nửa.
- [SỐ] **Xác nhận viết trước J07 (mẫu 1995–2006):** tỷ trọng cho vay NN **−0,102** (p 0,042) → XÁC NHẬN. Lưu ý: J07 xác nhận **tỷ trọng NN**, không phải tăng trưởng dư nợ NN (reframe2 J07).
- [SỐ] Quy ra USD, theo 1σ phần dư (một mùa nóng điển hình), ở ngân hàng trung vị có FS ≥ 25%: dư nợ NN ít hơn khoảng **66–104 nghìn USD**, tức khoảng 0,3–0,5% sổ NN (round4 REPORT L08).
  - Cảnh báo kèm theo: con số tuyệt đối gồm cả β1 (có xu hướng theo vùng); bản tỷ trọng NN không có ý nghĩa ở dạng tuyệt đối.
- **Giới hạn [SỐ]:**
  - Ba lead của tăng trưởng dư nợ NN đều âm (tổng −0,73, không có ý nghĩa), nên **chưa loại trừ được một xu hướng trước nhỏ**.
  - Hệ số ở quý 1, trước mùa nóng, đã âm: −0,31 (p 0,04).
  - Nguồn: reframe R1.
- [DIỄN GIẢI] "Ngân hàng siết tín dụng" **chưa được chứng minh**; xem Q7.

### F3. Bảo hiểm bù một phần, giảm dần theo thời gian. Độ chắc: **trung bình** (CI rộng, nhạy với định nghĩa)

- [SỐ] Tỷ lệ bù ρ = bồi thường / doanh thu mất, trên mẫu chung 2006–2019, có cân trọng số, nguyên nhân hạn/nóng: **94% (năm t) → 50% (t..t+1) → 40% (t..t+2) → 25% (t..t+3, CI95 7–52%)** (round4 REPORT L07, hình `L07_rho.png`).
- [SỐ] Trên mẫu dài hơn 2006–2021: t..t+1 là **41% (CI95 24–76%)**. Giả thuyết "bù đủ 100%" bị bác (p 0,007). Trợ cấp trực tiếp (BEA dòng 130) không bù gì: CI [−15%; 10%] (reframe R3).
- **Giới hạn [SỐ]:** ρ **nhạy với cách định nghĩa**. Bản không cân, tính mọi nguyên nhân bồi thường, cho 118–128% với CI rất rộng (reframe R3; reframe2 J01).
- [CẦN NGUỒN] "Nhà nước trợ cấp khoảng 60% phí bảo hiểm": hiện chưa có trích dẫn.
- [DIỄN GIẢI] Phần doanh thu mất không được bảo hiểm bù và không rơi vào ngân hàng thì **nông dân gánh**.

## 1.5 Kết quả xấu và giới hạn (bắt buộc viết trong bài)

1. **Tổng dư nợ và tiền gửi có xu hướng trước cú sốc.**
   - Lead của tổng dư nợ là −0,32 (p 0,027), nằm ở phần phi NN.
   - Xu hướng này giảm còn −0,13 (p 0,38) khi kiểm soát tốc độ ấm lên dài hạn của từng vùng. Kiểm soát này không làm đổi kết quả NN.
   - → Chỉ dư nợ NN dùng được làm kết quả (reframe2 J06).
2. **Đuôi phân phối:** xác suất NCO NN vượt p90/p95 giảm ở h0. Nhưng lead h = −3 cũng âm cỡ tương đương (−0,70, p 0,034), nên không đọc là tác động (round4 L02).
3. **L05 (viết trước): không có phát hiện sau hiệu chỉnh Westfall–Young.**
   - 4/5 thống kê "tương đương 0". Nhưng biên tương đương của S1 và S5 khoảng 1,3%, **rộng gấp đôi hiệu ứng F2**, nên chỉ loại trừ được các hiệu ứng lớn.
   - Không thấy tác động mạnh hơn ở: vùng ít bảo hiểm; năm NN suy thoái; nhiệt cực đoan top 5%; sau khi mở rộng PRF (round4 L05).
4. **Không thấy dị biệt** theo độ phủ bảo hiểm (K2), quy mô ngân hàng (K3), hay theo DML (K4). Nhiệt không cải thiện dự báo NCO NN: ΔAUC +0,003 [−0,004; 0,009] (K5) (reframe3 REPORT).
5. **Tái lập kiểu Vollmar & Wening:**
   - Đặc tả gốc ra +0,020 trên 10 ngày nóng: có ý nghĩa với sai số chuẩn cụm (p < 0,001), nhưng **p hoán vị = 0,53**.
   - Khi thêm FE division×năm thì mất hẳn.
   - Kiểu Heil–Pogach–Polson (sốc doanh thu, sai số chuẩn cụm bang) cho hệ số "có ý nghĩa" nhưng rất nhỏ: +0,004, t 3 (reframe2 J05; round4 L06).
6. **Từ v3:**
   - C2 "tương đương 0" chỉ đạt với biên khoảng 1e−6.
   - C3 bị cờ placebo.
   - C4 (thanh khoản +0,175, p 0,002) có ý nghĩa nhưng nhỏ hơn ngưỡng đáng kể 0,213.
   - Bỏ FE ngân hàng thì C1 đổi dấu, vì khi đó nhiệt đo khí hậu nền chứ không còn là cú sốc (`RESULTS_RQ3_v3.md`; reframe R5).
7. **Không làm được:** TDR NN (nợ cơ cấu lại), vì tệp 07 không có cột TDR.

## 1.6 Câu hỏi mở (nhóm thảo luận, Hdang chốt 23/12)

| Mã | Câu hỏi | Đề xuất của Claude |
|---|---|---|
| Q1 | Trục bài: "ai gánh + phản ứng tín dụng" thay cho "tổn thất lớn nhất là bao nhiêu"? | Đổi |
| Q2 | Báo cáo theo σ phần dư làm chính? | Có |
| Q3 | F2 có làm kết quả chính được không, khi phần lớn là làm sau và chỉ J07 xác nhận tỷ trọng NN? | Được, nếu viết rõ giới hạn |
| Q4 | Trình bày ρ thế nào: một con số (41%) hay cả đường theo khung thời gian (94→25%)? | Cả đường, kèm bản không cân |
| Q5 | M07 vào bài chính hay phụ lục? | Quyết khi có số (21/12) |
| Q6 | Chia sẻ code/kết quả v5: nhánh GitHub đã tạo (Phần 2.0). Có gộp vào nhánh chính không? | Hdang quyết |
| **Q7** | **Dư nợ NN giảm là cung (ngân hàng siết) hay cầu (nông dân vay ít)?** Cần thêm phân tích: (a) lãi suất cho vay theo h (biến P1 đã dựng lại); (b) dư nợ giảm có mạnh hơn ở nơi được bồi thường nhiều không; (c) quy mô toàn quốc so với tổng bồi thường | **Làm trước khi viết.** Kết quả quyết định thông điệp của bài |

## 1.7 Dàn ý bài v5 (đề xuất)

| Mục | Nội dung | Người viết (theo HANDOFF_v3, S10) |
|---|---|---|
| Tóm tắt, 1. Giới thiệu | Câu hỏi "ai gánh"; đóng góp: (i) cận trên chặt cho tổn thất ngân hàng; (ii) dư nợ NN giảm và câu hỏi cung/cầu; (iii) suy luận hoán vị năm thời tiết, cho thấy các kết quả kiểu sai số chuẩn cụm không đứng vững | Hdang |
| 2. Tổng quan tài liệu | 2.1 Sốc thời tiết và tín dụng NN; 2.2 Ghi nhận tổn thất trễ; **2.3 Bảo hiểm cây trồng như người gánh rủi ro** (mới); **2.4 Tín dụng sau sốc: cung hay cầu** (mới); 2.5 Giả thuyết | Mai |
| 3. Dữ liệu | Ngân hàng (Call Report; tệp 07 đã khôi phục); nhiệt và hai đơn vị σ; outcome; **bảo hiểm RMA và BEA** (mới); Bảng 1 | Hữu Anh |
| 4. Phương pháp | Đặc tả v4; hoán vị năm; WY, TOST; CI Fieller cho ρ; tập Anderson–Rubin cho pass-through; **J07, L05 viết trước**; **tách xác nhận và làm sau** | Thịnh |
| 5. Kết quả | **5.1 F0: sốc phía nông trại** (doanh thu mất và kéo dài, bồi thường chỉ ở năm t); 5.2 F1; 5.3 F2 (+ Q7); 5.4 Thanh khoản, bảng cân đối; 5.5 F3, ai gánh 100 USD; 5.6 Dị biệt (L05); 5.7 Nợ xấu NN (M07) [CHỜ]; 5.8 Độ vững | Khánh (bảng/hình), Thịnh (kiểm số) |
| 6. Thảo luận · 7. Hạn chế · 8. Kết luận | Theo 1.4–1.6 | Hdang (+ Thịnh cho mục 7) |
| Phụ lục | Hash và thời điểm khoá; sổ cái PAP (đăng ký / làm sau); bảng theo h; σ thô; hướng dẫn tái lập | Thịnh, Khánh |

---

# PHẦN 2. PHÂN VIỆC TỪNG NGƯỜI

## 2.0 Tài nguyên chung: ở đâu, vào bằng cách nào

| Tài nguyên | Ở đâu | Cách vào |
|---|---|---|
| **Tài liệu này** | Google Drive › NCKH - NEU › **RQ3 v5 — Họp 20-12-2026 (ĐỌC TRƯỚC)** | https://drive.google.com/drive/folders/1wna81XtM8TF9BtHAWSTetegHXByYXE6o |
| **Code + báo cáo kết quả v5** (REPORT.md từng đợt, bảng csv, hình) | GitHub, nhánh **`rq3-v5-hop-20261220`** | https://github.com/hdanginneu/nckh-heat-banks/tree/rq3-v5-hop-20261220 · đọc trên web, hoặc `git fetch origin && git checkout rq3-v5-hop-20261220` |
| Code v3 đóng băng, PAP v3, kết quả xác nhận v3 | cùng repo: `_claude_pap/rq3_v3/`, `_claude_pap/PAP_v3.md`, `_claude_pap/RESULTS_RQ3_v3.md` | như trên |
| Dữ liệu đầu vào (407 MB, có MANIFEST) | Google Drive › NCKH - NEU › HANDOFF v3 (07-11-2026) › `_handoff_v3` › `data_inputs` | tải về, đặt theo README §2–4 của repo |
| **Tệp 07 đã khôi phục** (`07_ffiec_ag_bank_year.parquet`, 936.780 byte, SHA-256 `3c180ab2…6112d9bf7c`) | Thư mục Drive của tài liệu này › `du_lieu_bo_sung` | **Bản 07 trong `data_inputs` cũ là bản HỎNG (6 KB)**: dùng bản này thay thế |
| Dữ liệu bảo hiểm RMA (sobcov, sobtpu) đã tải | Thư mục Drive của tài liệu này › `du_lieu_bo_sung/rma_download` | đặt vào `_claude_pap/rq3_v5_reframe/rma_download/` và `_claude_pap/rq3_v5_reframe2/rma_download/` |
| Bản thảo v4 | Google Drive › NCKH - NEU › `_TEAM_DRIVE_RQ3_2026-11-16` › `01_Bai_bao` › `BAI_BAO_RQ3_v4.md` / `.docx` | |
| Tài liệu tham khảo | Google Drive › NCKH - NEU › `Danh sách bài báo mới`; danh mục `DANH_MUC_TAI_LIEU_THAM_KHAO_2026-11-04.xlsx` | |
| Quyết định của nhóm | repo: `DECISIONS.md` | |
| Quy ước làm việc | repo: `docs/QUY_UOC_HE_THONG.md`, `HANDOFF_v3.md` | |

**Bản đồ thư mục v5 trên nhánh GitHub.** Đọc theo thứ tự; mỗi thư mục có `REPORT.md`:

| Thư mục (trong `_claude_pap/`) | Đợt | Nội dung |
|---|---|---|
| `rq3_v5/audit/` | Kiểm tra dữ liệu | `BAO_CAO_DU_LIEU_20261217.md`: tệp hỏng, tệp dataless |
| `rq3_v5/repro_v4/` | Tái lập v4 | `out_20261217/compare.json`: trùng 145/145 |
| `rq3_v5_posthoc/` | Bước 0–7 | `out/REPORT.md`: đơn vị σ, cận trên, pass-through |
| `rq3_v5_reframe/` | R1–R5 | `REFRAME_FEASIBILITY.md` (vì sao hỏi "ai gánh"), `REPORT.md` (R1 dư nợ NN, R3 tỷ lệ bù, R5 vì sao C1 đổi dấu) |
| `rq3_v5_reframe2/` | J01–J09 | `REPORT.md`: J01 ρ, J02 USD, J04 thành phần dư nợ, J05 V&W, J06 xu hướng trước, **J07 xác nhận**, J08 RMA, J09 bảng; `J07_plan.md` |
| `rq3_v5_reframe3/` | K1–K5 | `REPORT.md`: trục ngân hàng, dị biệt, DML, cảnh báo sớm |
| `rq3_v5_round4/` | L, M07 | `REPORT.md`: **L05 viết trước**, L07 ρ, L08 USD, L06, L02, M07; `L05_PLAN.md` |
| `_claude_pap/` (gốc) | Chạy lại | `RUN_V5_FULL.sh`, `verify_v5.py`, `MANIFEST_V5.sha256` |

## 2.1 Phần chung: ai cũng đọc trước (~1,5 giờ)

1. Tài liệu này, Phần 1.
2. `_claude_pap/RESULTS_RQ3_v3.md`: kết quả xác nhận v3 và các câu được phép viết.
3. `_claude_pap/rq3_v5_reframe/REFRAME_FEASIBILITY.md`.
4. `_claude_pap/rq3_v5_reframe2/REPORT.md`, mục **J07**.
5. Bản thảo v4 (Drive), lướt mục 1, 5, 6 để thấy cái gì thay đổi.

---

## 2.2 Hdang: trưởng nhóm; Giới thiệu, Thảo luận, Kết luận

**Đầu mục việc (20–22/12):**
- Chủ trì họp, giao phần.
- Đọc đủ phần chung + phần dưới đây.
- Chuẩn bị quyết định Q1–Q7.

**Cần hiểu rõ:**
- Vì sao bài chuyển từ "tổn thất lớn nhất" sang "ai gánh".
- F0–F3 đứng trên bằng chứng nào, đâu là xác nhận và đâu là làm sau.
- Q7 (cung/cầu) quyết định thông điệp như thế nào.

**Cần đánh giá:**
- Đóng góp của bài viết được trong 3 câu không?
- Có đủ chất cho cuộc thi NCKH khi kết quả chính thức chủ yếu là 0 không?
- Có nên chờ phân tích Q7 rồi mới viết không?

**Đọc ở đâu:**
1. `_claude_pap/rq3_v5_posthoc/out/REPORT.md`: bước 2 (đơn vị), bước 3 (pass-through).
2. `_claude_pap/rq3_v5_reframe/REPORT.md`: R1, R3.
3. `_claude_pap/rq3_v5_round4/REPORT.md`: L05, L07, L08.
4. `DECISIONS.md`.

**Nộp trước 22/12:** phiếu phản hồi (mục 2.8) + ý kiến sơ bộ về Q1–Q7.

## 2.3 Mai: Tổng quan tài liệu, giả thuyết, tài liệu tham khảo

**Đầu mục việc:**
- Hiểu khung "ai gánh".
- Rà xem tài liệu hiện có đã đủ dựng mục 2.3 (bảo hiểm cây trồng) và 2.4 (tín dụng sau sốc: cung hay cầu) chưa.
- Tìm nguồn cho các con số [CẦN NGUỒN].

**Cần hiểu rõ:**
- Tỷ lệ bù ρ là gì, vì sao giảm theo khung thời gian.
- Vì sao kết quả kiểu Vollmar & Wening không đứng vững với hoán vị.
- Hai mốc chính sách bảo hiểm: ARPA 2000 và enterprise unit 2008–09.

**Cần đánh giá:**
- Có bài nào đã đo tỷ lệ bù của bảo hiểm cây trồng để so với 41% / 25%?
- Có bài nào tách cung/cầu tín dụng NN sau thiên tai, để làm phương pháp cho Q7?
- Nguồn cho "trợ cấp phí khoảng 60%"?
- Giả thuyết H1–H4 cũ cần viết lại thế nào?

**Đọc ở đâu:**
1. `_claude_pap/rq3_v5_reframe/REFRAME_FEASIBILITY.md`.
2. `_claude_pap/rq3_v5_reframe/REPORT.md`, R3 (tỷ lệ bù, BEA dòng 140).
3. `_claude_pap/rq3_v5_reframe2/REPORT.md`, J05 (V&W), J08 (RMA, ARPA, enterprise unit).
4. `_claude_pap/rq3_v5_round4/REPORT.md`, L06 (kiểu Heil–Pogach–Polson), L07.
5. Drive "Danh sách bài báo mới" + bảng danh mục tài liệu.

**Nộp trước 22/12:** phiếu phản hồi + danh sách nguồn đề xuất cho 2.3, 2.4 (mỗi nguồn 1 dòng: tác giả–năm–ý dùng).

## 2.4 Hữu Anh: Dữ liệu

**Đầu mục việc:**
- Hiểu mọi nguồn dữ liệu v5 và đơn vị.
- Kiểm định nghĩa các biến mới.
- Kiểm bản tệp 07 trên Drive phát hành.

**Cần hiểu rõ:**
- Cách dựng nhiệt và hai đơn vị σ.
- Tệp 07: hỏng ra sao, đã khôi phục và kiểm khớp thế nào.
- RMA: `sobcov`/`sobtpu`. Từ 2012, các ô nhỏ bị gộp vào mã hạt 999, nên chỉ còn khoảng 2.300 hạt. Tỷ lệ enterprise unit giảm từ 0,416 (2016) xuống 0,266 (2023).
- BEA CAINC45: bồi thường bảo hiểm nằm ở dòng 140, không ở dòng 60.

**Cần đánh giá:**
- Định nghĩa outcome M07 (nợ xấu = quá hạn ≥ 90 ngày + ngừng dồn tích, mẫu số = dư nợ NN t−1) có đúng mã Call Report không?
- Có lấy được TDR NN từ nguồn khác không?
- Bảng 1 (`J09_bang1_mo_ta.csv`) còn thiếu gì?
- Có cách nào dễ hiểu để giải thích "σ phần dư" cho người đọc không?

**Đọc ở đâu:**
1. `_claude_pap/rq3_v5/audit/BAO_CAO_DU_LIEU_20261217.md`.
2. `_claude_pap/rq3_v5_round4/REPORT.md`, M07 (khôi phục tệp 07, cách kiểm khớp); code `_claude_pap/rq3_v5_round4/M07_ag_npl.py`.
3. `_claude_pap/rq3_v5_reframe2/REPORT.md`, J04, J08.
4. `_claude_pap/rq3_v3/DATA_DICTIONARY_v3.md`, `_claude_pap/rq3_v3/data/codebook_v3.csv`.
5. `_claude_pap/rq3_v5_reframe2/out/J09/`.

**Nộp trước 22/12:** phiếu phản hồi + danh sách biến cần sửa hoặc bổ sung.

## 2.5 Thịnh: Phương pháp, sổ cái PAP, kiểm số

**Đầu mục việc:**
- Hiểu đủ bộ suy luận.
- Lập danh sách: cái gì đã đăng ký trước, cái gì làm sau.
- Kiểm 3–5 con số chính bằng cách đọc code.

**Cần hiểu rõ:**
- Đặc tả v4 (FWL, các FE, khối nhiệt [H·FS10, H·z, H]).
- Hoán vị năm thời tiết và κ.
- Westfall–Young, TOST.
- CI Fieller theo hoán vị cho ρ: tương quan hoán vị −0,34, không phải −0,82 như bản cũ.
- Tập Anderson–Rubin cho pass-through.
- Cơ chế khoá hash của J07 và L05.

**Cần đánh giá:**
- Viết mục "tách xác nhận và làm sau" thế nào cho trung thực?
- F2 có đủ làm kết quả chính không (Q3)?
- Thiết kế kiểm định cho Q7 (cung/cầu)?
- Biên tương đương của L05 có hợp lý không?

**Đọc ở đâu:**
1. `_claude_pap/PAP_v3.md` §6–8.
2. `_claude_pap/rq3_v5_posthoc/out/REPORT.md`, bước 1–5.
3. `_claude_pap/rq3_v5_reframe2/J07_plan.md` + `J07_run.py`; `_claude_pap/rq3_v5_round4/L05_PLAN.md` + `L05_run.py`.
4. Code lõi: `_claude_pap/rq3_v5_posthoc/v5_core.py`, `_claude_pap/rq3_v5_reframe2/rf2.py`, `_claude_pap/rq3_v5_reframe3/rf3.py`.

**Nộp trước 22/12:** phiếu phản hồi + bản nháp danh sách kiểm định cho sổ cái (đăng ký / làm sau).

## 2.6 Khánh: Bảng/hình, tái lập, độ vững

**Đầu mục việc:**
- Hiểu toàn bộ chuỗi chạy.
- Thử chạy lại trên máy mình (ít nhất bước kiểm tra).
- Đề xuất bộ bảng/hình cuối.

**Cần hiểu rõ:**
- Thứ tự và phụ thuộc giữa các đợt (posthoc → reframe → reframe2 → reframe3 → round4).
- Cách kiểm bản bằng `verify_v5.py`.
- Đọc báo cáo so khớp `SO_SANH_VOI_BAN_CU.md` (Hdang gửi sau khi lần chạy lại xong).

**Cần đánh giá:**
- Bộ bảng đề xuất (B1 mô tả; B2 tổn thất ngân hàng; B3 dư nợ NN theo h + J07; B4 ai gánh 100 USD; B5 L05; B6 M07) và hình (H1 dư nợ NN h = −3..6; H2 ρ theo khung thời gian; H3 phân bổ khoản mất) có đủ và gọn không?
- Tệp nào báo "KHÁC" khi chạy lại?

**Đọc ở đâu:**
1. `_claude_pap/rq3_v5_reframe3/REPORT.md`.
2. `_claude_pap/rq3_v5_round4/REPORT.md`: L02, L06, L08.
3. `_claude_pap/rq3_v5_reframe2/out/J09/`, `_claude_pap/rq3_v5_round4/out/L07/L07_rho.png`.
4. `_claude_pap/RUN_V5_FULL.sh` (phần chú thích đầu tệp), `_claude_pap/RUN_V5_ALL.sh`, `_claude_pap/verify_v5.py`.

**Nộp trước 22/12:** phiếu phản hồi + phác thảo danh sách bảng/hình (tên, nội dung, nguồn số).

## 2.7 Lịch

| Thời điểm | Việc |
|---|---|
| Tối 20/12 | Họp: Hdang trình bày Phần 1 (15 phút), giao Phần 2 |
| Sáng 21/12 | Lần chạy lại toàn bộ xong; cập nhật [CHỜ] (M07…), gửi lại nhóm |
| 21–22/12 | Mỗi người đọc phần mình |
| **Tối 22/12** | **Hạn nộp phiếu phản hồi** (dán vào cuối tài liệu này hoặc gửi Hdang) |
| 23/12 | Hdang tổng hợp, chốt Q1–Q7, giao việc viết |

## 2.8 Phiếu phản hồi (mỗi người một phiếu)

```
Người: …                 Phần phụ trách: …
1. Đã đọc: …
2. Tóm tắt phần của tôi trong 3 câu, bằng lời của mình: …
3. Quyết định:  [ ] Chốt như đề xuất   [ ] Chốt có sửa   [ ] Không đồng ý
4. Đề xuất cải tiến (mỗi dòng: đề xuất + lý do + cần thêm số/phân tích gì): …
5. Chỗ chưa hiểu / số nghi ngờ (ghi tệp + mục): …
6. Ý kiến về Q1–Q7: …
```
