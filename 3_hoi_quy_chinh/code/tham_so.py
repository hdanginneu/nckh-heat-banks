"""tham_so.py — mọi con số chọn trước của gói, kèm lý do. Đổi số nào thì chay.sh dừng và đòi chạy lại từ đầu trong một thư mục kết quả mới."""
NAM_DAU, NAM_CUOI = 1995, 2024   # mẫu của bảng r18 (lý do của hai mốc: PLAN.md của r18)
HS_DAU, HS_CUOI = 1981, 1994     # các năm dùng để tính mọi hằng số thời tiết: trước mẫu, nên không có số nào của mẫu lọt vào
KHOI = 5                         # độ dài khối năm khi tráo, trước khi kiểm lại. chon_khoi.py ra độ dài khác thì dùng độ dài đó làm p chính và báo rõ; không độ dài nào đạt thì giữ số này và ghi p chưa đủ tin cậy
DO_DAI_THU = [1, 2, 3, 5, 6]     # các độ dài chia hết 30 mà còn từ 120 cách xếp trở lên (10 năm chỉ còn 6 cách, 15 năm còn 2)
DAT_LO, DAT_HI = .025, .075      # báo nhầm được chấp nhận: lệch không quá một nửa so với mức 5%
R_NAM = 1999                     # số lượt lấy ngẫu nhiên khi không đếm đủ được (khối 1, 2, 3 năm). p nhỏ nhất là 1/2.000
# ---- chọn độ dài khối (chon_khoi.py): bảng giả đúng cấu trúc, không đọc kết quả ngân hàng
CK_NEN = 2000                    # số nền nhiệt giả độc lập cho mỗi mức quán tính của nhiệt. Sai số khoảng 0,5 điểm %
CK_NEN_TOI_DA = 8000             # khoảng 95% còn cắt mốc 2,5% hay 7,5% thì tăng tới số này rồi xét con số cuối
CK_NGAN_HANG = 1000000           # số ngân hàng tối đa của bảng giả. Lớn hơn mọi bảng thật nên luôn dùng CẢ bảng; đo giờ trên bảng giả cỡ thật thấy kịp, nên không thu nhỏ
CK_NEN_CO_THAT = 200             # chỉ dùng khi phải thu nhỏ (thử trên dữ liệu giả): số nền chạy trên bảng đủ cỡ để so
QT_LUOI = [0, .3, .5, .7]        # quán tính của sai số: không đo được nếu không nhìn kết quả ngân hàng, nên thử cả lưới. 0,7 là mức giả định
CK_SOC = [.05, .30]              # độ lệch chuẩn của cú sốc vùng × năm × FarmShare, cho mỗi 10 điểm % FarmShare, tính theo độ lệch chuẩn của sai số riêng từng ngân hàng (= 1). Quét hai đầu: nhỏ, và lớn tới mức cú sốc vùng quyết định sai số của hệ số
RIENG = (.75 ** .5, .5)          # sai số riêng của ngân hàng = 0,87 × phần có quán tính + 0,5 × nhiễu từng năm; bình phương cộng lại bằng 1
# ---- phép 5
P5_SO_BO = 2000                  # số bộ kết quả giả cho mỗi thiết lập (đặc tả đòi ít nhất 1.000). Sai số khoảng 0,5 điểm %
P5_R_NAM = 999                   # số lượt tráo từng năm trong mỗi bộ (đặc tả đòi 999)
P5_SD_TY_TRONG = [1.5, 4.0]      # độ lệch chuẩn giả định của ΔSHR (điểm %): quét một dải, không lấy từ kết quả trong mẫu
P5_SD_LOG = [(8, 5), (25, 12)]   # độ lệch chuẩn giả định của ΔlogA và ΔlogO (%): quét một dải
# ---- phép 9
SE_R_NAM = 999                   # số lượt tráo từng năm khi đo báo nhầm của sai số thường; tráo khối thì dùng đủ 719 cách
SXNN_MIN = .05                   # nợ xấu vay nông nghiệp: bản kèm chỉ giữ dòng có vay sản xuất nông nghiệp năm t − 1 trên 5% tổng dư nợ; dưới mức đó mẫu số quá nhỏ, và số 0 chưa rõ là không có nợ xấu hay không phải khai (mức do r18 đề nghị)
C_CHAC = .5                      # tỷ phần tiền gửi ở hạt có số USDA, từ mức này trở lên thì tỷ trọng ngô–đậu tương nói về phần lớn địa bàn của ngân hàng
