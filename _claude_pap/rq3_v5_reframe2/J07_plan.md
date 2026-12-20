# J07 — Kế hoạch xác nhận R1 trên mẫu ngoài 1995–2006 (viết 18/12/2026, TRƯỚC khi ước lượng)

**Bối cảnh.** R1 (rq3_v5_reframe, làm sau) thấy tỷ trọng cho vay NN giảm trong năm nóng ở mẫu chính 2007–2024: β2 = −0,118 điểm %, sd hoán vị 0,034, p 0,001. R1 là phân tích làm sau, chọn sau khi thấy dữ liệu 2007–2024. Kế hoạch này kiểm lại đúng một kết quả đó trên các năm sốc 1995–2006, chưa dùng trong R1.

**Câu hỏi duy nhất.** Ở mẫu 1995–2006, tỷ trọng cho vay NN có giảm trong năm nóng ở ngân hàng FarmShare cao hơn không?

**Kết quả chính (duy nhất).**
- β2 của SHR_h0 = 100·[AG/TL năm t − AG/TL năm t−1], điểm %.
- AG = vay đất NN (RCON1420) + vay SX NN (RCON1590); TL = tổng dư nợ.
- Mức năm lấy từ `rq3_e41/out/cr_1994_2004.parquet` (1994–2004) và phase1 (2005–2006).
- β2 là hệ số của H×FS10. Đơn vị: điểm % tỷ trọng trên +1σ thô nhiệt (H của panel_e41) × FarmShare +10 điểm %.

**Mẫu.**
- `rq3_e41/out/panel_e41.parquet` (ngân hàng cộng đồng, năm sốc 1995–2006), dùng nguyên FS10, z, mưa, kiểm soát và div_year của E41.
- Bỏ dòng thiếu SHR_h0, FS10 hoặc z.
- Winsor SHR_h0 ở 1% và 99% trong mẫu.

**Đặc tả.** Như v4 (V3Design qua lớp D5 của rq3_v5_posthoc, đã kiểm trùng V3Design ≤ 8·10⁻¹⁷): FE ngân hàng + division×năm, mưa z và z², kiểm soát ngân hàng t−1, năm×{FS10, z}; khối nhiệt [H×FS10, H×z_size, H×z_liq, H×z_lat, H].

**Suy luận.**
- Hoán vị năm thời tiết trong 1995–2006 (derangement), seed 20261116, khối 10, R = 1000, đúng như E41.
- Nhiệt hoán vị dựng lại bằng `W_e41.npz` và `G_e41.npz`.
- Kiểm tra trước: nhiệt dựng lại với π = đồng nhất phải trùng cột heat (báo sai khác lớn nhất).
- p_RI hai phía = (1 + #|β*| ≥ |β̂|)/(1 + R). CI90 = β̂ ± 1,645·sd·max(1, κ).

**Quy tắc quyết định (viết trước).**
- **XÁC NHẬN** nếu β̂2 < 0 và p_RI ≤ 0,05. Ngược lại là **KHÔNG XÁC NHẬN**.
- Báo kèm (không dùng để quyết định): z của hiệu so với mẫu chính, tính bằng (β̂_E41 − (−0,118)) / √(sd_adj² + 0,0335²).

**Báo cáo.** Đúng một kết quả chính như trên, kể cả khi không xác nhận. Không thử biến hay đặc tả khác trong J07.

**Khoá.** SHA-256 của kế hoạch này, của `J07_run.py`, của `rf2.py` và của các tệp dữ liệu được ghi vào `J07_plan.sha256` trước khi chạy. `J07_run.py` từ chối chạy nếu bất kỳ hash nào khác.
