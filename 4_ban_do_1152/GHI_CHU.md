# Ghi chú P6 gửi Hdang

## Đã làm

Đưa lưới, phép khử và bảng tra của r14 sang 30 mùa hè. Giữ mã trong đặc tả chín bài. Tách riêng hai chế độ theo yêu cầu Hữu Anh. Đã có trình đọc r18, kiểm CT và năm nền, hiệu chuẩn, báo cáo tự sinh, kiểm chéo statsmodels, phục hồi sau ngắt và tiện ích N30. Xem hai danh sách cấu hình tại giao/ và mh_rieng/. Cột cuối pham_vi chỉ giải thích mẫu của từng dòng trong danh sách thiết kế.

## Chưa làm

Chưa có r18 hay r16 thật trong gói giao. Chưa chạy hoặc kiểm kết quả thật. Chưa đối chiếu r17 cuối. Không tạo PLAN.sha256. Không ghép lại các phép của bản cũ bị thay bởi phiếu P6 như hai nửa mẫu, cổng khớp hệ số cũ hay đường Brei dùng hạn hán. Phần V–J là so hai đầu theo mục 4 P6, không gộp thành kiểm thứ bảy, không suy diễn Shapley từ hai đầu. Không tự chọn khối thay r16.

## Chỗ không chắc

Mô tả r18 ghi G mà chưa có N30. Chỉ biết G không suy ra N30. Thiếu N30, đơn vị +1°C hoặc thông tin xử lý CT trước chuẩn hóa thì dừng. Giao diện hang_so.json, chon_khoi.json, N30.npz và tên khóa ngày tăng là đề xuất trao đổi dữ liệu, chưa xác nhận với người viết r18 và r16. Mốc trong NGUON và hang_so do bên tạo bảng chịu trách nhiệm. Nếu chỉ có W đã lọc, không thể tái dựng tiền gửi CT từng bị loại. Bảng nguyên nhân sẽ gộp trường hợp chỉ có cờ CT của r18 với nhánh chi nhánh. Đếm tách năm t và t−1 cần lý do loại chi tiết hơn.

## Chỗ đặc tả mơ hồ và cách tôi hiểu

- MH theo bảng cũ là mức lọc wmax ≥ 0,999. Trên mẫu giao, MH và CN trùng từng hệ số theo đại số. Danh sách mã không lặp, số ước lượng phân biệt có thể nhỏ hơn 1.152. Trên bản mh_rieng, MH dùng giao con sau bước cắt đuôi chung theo đúng ngoại lệ cũ. Giữ hai kết quả cạnh nhau.
- Theo dòng ngoại lệ của mục 3 P6, dùng z trung bình làm thống kê kiểm theo §4 danh sách cũ và bước 9 PHUONG_PHAP cũ. Trung vị vẫn là con số mô tả. Tỷ lệ cùng dấu tính theo dấu trung vị. Không coi p_trao là p của trung vị. Cột thêm z_tb, so_hq ở cuối o.csv.
- Theo R5 và mục cuối SUA_DOI, chỉ in p khi r16 xác nhận khối 5. Họ Holm được xác định riêng cho từng bản. Nếu suy diễn đồng thời cả hai bản, cần xử lý lựa chọn giữa các họ.
- T4 kiểm tín hiệu dương kéo dài. Kiểm bổ sung cho riêng năm t cho kết quả yếu ở cả hai mẫu. Đã ghi cả lần chưa đạt ở TU_KIEM.md. Không thay thống kê hay chọn lại hạt giống.
- Tệp báo cáo tái tạo từ CSV của lần chạy. Lịch sử mức báo nhầm giả cũ nằm ở TU_KIEM.md theo quy tắc giới hạn số thử nghiệm trong gói giao. Không trộn giá trị lịch sử vào tính toán mới.

## Đề nghị

Hdang xác nhận hợp đồng N30, mốc chuẩn, thứ tự W và hồ sơ r16 trước khi chạy. Nếu muốn ưu tiên câu hỏi về toàn bộ ngân hàng, cần quyết định giữa bỏ mức MH, tách MH thành phân tích con, hoặc giữ hai đầu ra đang có. Kiểm trường hợp chỉ có tác động chung trong SS, quán tính theo bang và quan hệ mưa–nhiệt trước khi diễn giải kinh tế. Không chọn cấu hình sau khi xem p.

## Trưởng nhóm sửa khi ghép (24/12/2026)

`code/main.py` đọc thêm khóa `dat` của `chon_khoi.json`; `code/tu_kiem.py` thêm phép thử cho hai trường hợp; `PLAN.md` thêm phần chốt bản `giao`; thêm `chay_that.sh`. Không đổi phép tính nào.
