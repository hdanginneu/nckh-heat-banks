# L05 — Kế hoạch viết trước (18/12/2026), 5 thống kê. Viết và băm TRƯỚC khi ước lượng bất kỳ thống kê nào dưới đây

**Phạm vi:** mọi thống kê chưa từng được ước lượng trên dữ liệu thật. Riêng các thành phần như LAG_h0 và NCO thì đã có trong các đợt làm sau trước, với đặc tả không tương tác.

**Đặc tả chung:** như v4.
- V3Design qua D5: FE ngân hàng + division×năm, mưa z và z², kiểm soát ngân hàng t−1, năm×{FS10, z}.
- Khối nhiệt [X×FS10, X×z_size, X×z_liq, X×z_lat, X] cho mỗi biến nhiệt X. Biến tương tác nhóm vào bằng cách tách X thành X·1{nhóm}, FE dùng chung.
- Hoán vị năm thời tiết, derangement 2006–2024, seed 20261115, R = 1000. Mọi biến nhóm giữ cố định khi hoán vị.
- Năm sốc 2007–2024 (2007–2023 với LAG_h0; theo khả năng dữ liệu). Winsor y 1%/99% trong mẫu.
- **Đơn vị:** H = nhiệt σ thô (234,8 ngày–độ); FS10 = FarmShare_pre / 10 điểm %.

## Năm thống kê

| # | Thống kê θ | Outcome (đơn vị) | Định nghĩa nhóm / biến |
|---|---|---|---|
| S1 | β2[H×FS10×LowCov] = β2(LowCov) − β2(còn lại) | LAG_h0 = 100·Δln dư nợ NN (đất + SX) t−1 → t, % | LowCov = ngân hàng ở tam phân vị dưới của sh75 footprint (TB 2001–05 ở hạt, cân theo footprint 2006; như K2) |
| S2 | β2(Downturn) − β2(không) | NCOc_h2 = NCO cộng dồn t..t+2 / dư nợ t−1, điểm % | Downturn_t = 1 nếu doanh thu trồng trọt toàn quốc BEA (CAINC45 dòng 60) năm t−1 < TB các năm t−6..t−2; trong mẫu là 2016–2020 |
| S3 | β2 | TAIL = 100·1{NCOag_t > p95}, điểm % xác suất | NCOag_t = NCO NN năm t / dư nợ NN t−1 (panel_v3); p95 tính trên các dòng năm 2006 (năm trước mẫu; dữ liệu NCO NN bắt đầu từ 2006 nên không dùng được 2001–05) |
| S4 | β2 của TOP5×FS10 | NCOc_h2 | TOP5 = 1{nhiệt phần dư ≥ p95 trong mẫu}, với nhiệt phần dư = H sau FE ngân hàng + division×năm; tính lại cho từng nhiệt hoán vị |
| S5 | [β2(Pasture, sau) − β2(Pasture, trước)] − [β2(khác, sau) − β2(khác, trước)] | LAG_h0 | Pasture = tam phân vị trên của tỷ trọng thu từ chăn nuôi (BEA dòng 20 / dòng 10, TB 2001–05 ở hạt, cân theo footprint 2006); sau = năm ≥ 2016 |

## Ngưỡng Δ, quy tắc, đa kiểm định, placebo

- **Δ** = 0,10·SD(y) / 2,5, tính trên mẫu ước lượng của từng thống kê, không dùng nhiệt (quy ước SESOI của P2).
- **p_RI** hai phía, tính từ phân phối hoán vị của θ.
- **Westfall–Young step-down (maxT)** trên |θ*/sd*| của 5 thống kê, dùng cùng π.
- **Phân loại:**
  - "+" hoặc "−" nếu p_WY < 0,05 (theo dấu θ).
  - "0" (tương đương) nếu CI90 = θ ± 1,645·sd·max(1, κ) nằm trong (−Δ, Δ).
  - "?" trong mọi trường hợp còn lại.
- **Placebo:** cùng thống kê với outcome một năm trước cú sốc, cụ thể:
  - S1, S5: LAG_m1 = 100·Δln dư nợ NN t−2 → t−1.
  - S2, S4: NCO năm t−1 / dư nợ t−2 (phase1).
  - S3: TAIL ở năm t−1.
  - Placebo có p_RI < 0,10 thì thống kê bị gắn "**nghi vấn**". Không đổi phân loại, nhưng phải báo.
- **Báo cáo:** đủ 5 thống kê như trên, kể cả khi không có gì. Không thêm hay đổi thống kê sau khi thấy kết quả.

**Khoá:** SHA-256 của kế hoạch này, của `L05_run.py`, của lõi (`rf3.py`, `rf2.py`) và của các tệp dữ liệu đọc vào được ghi vào `L05_PLAN.sha256` và REPORT.md, kèm giờ, trước khi chạy. `L05_run.py` từ chối chạy nếu bất kỳ hash nào khác.
