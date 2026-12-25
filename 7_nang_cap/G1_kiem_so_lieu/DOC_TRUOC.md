# G1. Kiểm số liệu cho phần nâng cấp bài

**Người làm:** Hữu Anh. Dùng AI để hỗ trợ được, nhưng Hữu Anh mở tệp và chịu trách nhiệm kết quả.

## Vì sao có việc này
Bài hiện dùng 30 mùa hè, 1995–2024. Nhóm muốn thử lại kết quả trên những năm **chưa ai trong nhóm xem**, từ khoảng 1960 đến 1989. Trước khi viết kế hoạch, cần biết số liệu cũ có dùng được không.

## Luật quan trọng nhất
**Chỉ kiểm cấu trúc. Không xem kết quả.** Trên các năm trước 1990:
- Không ghép số liệu ngân hàng với nhiệt độ.
- Không tính, không vẽ, không in mức hay thay đổi của dư nợ nông nghiệp.
- Không nhờ AI "xem thử".

Lỡ xem rồi thì báo ngay. Báo thì còn ghi rõ trong bài được; giấu thì phần này mất giá trị.

Hai chương trình trong gói chỉ in số ngân hàng, tỷ lệ ô trống và tỷ lệ số 0.

## Việc 1. Kho 1959–2025 của Fed New York (làm trước)
1. Vào https://www.newyorkfed.org/research/banking_research/balance-sheets-income-statements
2. Tải **Call Reports Balance Sheets** (tệp zip khoảng 479 MB; giải nén ra lớn hơn nhiều, nên để trống vài chục GB). Chưa cần tải Income Statements.
3. Giải nén, rồi chạy trong thư mục gói này:

```
python3 kiem_kho_nyfed.py "đường dẫn tới tệp .dta"
```

4. Xong khi thấy `== XONG`. Kết quả ở thư mục `KET_QUA`.
5. Mở `KET_QUA` và trả lời vào `TRA_LOI.md`:
   - Từ năm nào gần như mọi ngân hàng có số vay nông nghiệp?
   - Có năm nào số ngân hàng, tỷ lệ trống hoặc tỷ lệ số 0 nhảy mạnh không? Đối chiếu với phần Documentation trên trang tải xem năm đó có đổi mẫu khai không.
   - Mã hạt có đổi theo thời gian không, hay chỉ là địa chỉ cuối cùng của ngân hàng? Xem mục `ma_hat` trong `0_tom_tat.json`.
   - Bốn năm 1995, 2000, 2005, 2010 có khớp với số FDIC của nhóm không? Xem `2_doi_chieu_fdic.csv`.

Đã biết trước từ tài liệu: kho có cột `ln_agr` (vay **sản xuất** nông nghiệp) từ cuối 1959. Kho **không có cột riêng** cho vay có bảo đảm bằng đất nông nghiệp, trong khi bài hiện tại cộng cả hai khoản.

## Việc 2. Năm tệp của Fed Chicago
Để biết khoản vay có đất nông nghiệp bảo đảm có từ năm nào.
1. Vào https://www.chicagofed.org/banking/financial-institution-reports/commercial-bank-data-complete-1976-2000
2. Tải cột **4th Quarter** của 1976, 1980, 1984, 1988, 1990, tổng khoảng 100 MB. Để cả năm tệp zip vào một thư mục, không cần giải nén.
3. Chạy:

```
python3 kiem_chicago.py "thư mục chứa năm tệp zip"
```

4. Ghi vào `TRA_LOI.md`: mã `RCON1420` có ở những năm nào, bao nhiêu phần trăm trống.

Chương trình này **chưa được thử trên tệp thật**. Nếu lỗi khi đọc tệp, gửi nguyên thông báo lỗi.

## Việc 3. Bốn bài định dựng lại cần số liệu gì
Điền `MAU_SO_LIEU_4_BAI.csv`, mỗi loại số liệu một dòng. Đọc phần số liệu trong bốn PDF: BREI, LIU, IS, HPP.
- Ghi trang PDF và một câu gốc ngắn cho từng dòng.
- Tìm trang tải thật, rồi ghi: công khai hay phải mua, có từ năm nào đến năm nào.
- **Chưa tải số liệu.** Chỉ cần biết lấy được hay không.
- Không tìm thấy thì ghi "chưa tìm thấy", đừng đoán.

Gợi ý hai chỗ bắt đầu: https://www.ffiec.gov/data/cra/flat-files (cho vay nông trại nhỏ, từ 1996) và https://droughtmonitor.unl.edu (hạn hán, từ 2000).

## Nộp lại
Một tệp `G1_Huu_Anh_nop.zip` gồm: thư mục `KET_QUA`, `TRA_LOI.md`, `MAU_SO_LIEU_4_BAI.csv` đã điền. **Không gửi tệp số liệu gốc**, giữ trên máy Hữu Anh.

Xong Việc 1 thì gửi luôn, không chờ đủ cả ba.

## Khi vướng
- `DỪNG: thiếu cột bắt buộc`: gửi nguyên dòng đó, không tự đổi tên cột.
- Máy hết bộ nhớ: ghi lại dung lượng RAM của máy và gửi thông báo.
- Thiếu thư viện: `python3 -m pip install pandas numpy`
