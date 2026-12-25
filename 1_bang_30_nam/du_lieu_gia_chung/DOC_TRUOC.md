# Bộ dữ liệu giả chung của r18

**DỮ LIỆU GIẢ. Mọi con số đều bịa.** Đúng tên tệp, tên cột, ô trống và các bẫy của tệp thật. 209 hạt, 232 tổ chức, hạt giống 2412.

- `tho/`: tệp FDIC, chi nhánh, USDA. `nhom/`: nhiệt, mưa, Tmax ngày, bản đồ hạt, hai bảng cũ.
- `moi_truong.sh`: đặt các biến môi trường ghi trong `DAC_TA.md`.
- `MA_BAM.txt`: mã SHA-256 từng tệp. Kiểm: `cd du_lieu_gia_chung && shasum -a 256 -c MA_BAM.txt`.
- Có thêm tệp chi nhánh năm 2024 làm bẫy: bảng 1995–2024 chỉ được đọc tới 30/6/2023.

Người viết lại độc lập làm theo `DAC_TA.md` và `QUY_TAC_CHIA_DU_LIEU.md`, chạy trên bộ này. **Không mở `dap_an/` trước khi bản của mình chạy xong.** Xong rồi so từng cột của mục 3 trong `DAC_TA.md`, chênh quá sai số số học (tương đối 10⁻⁹) là phải tìm nguyên nhân; không bên nào mặc nhiên đúng.
