# r16: cách chạy

```
cd ~/Downloads/r16_BAN_SUA
bash chay.sh
```

Chạy **sau** r18, vì r16 chỉ đọc bảng 30 năm do r18 dựng. Một lệnh chạy từ đầu đến cuối: kiểm tệp, chọn độ dài khối trên dữ liệu giả, bảng kiểm rò rỉ, cổng, các phép, báo cáo. Đứt giữa chừng thì gõ lại đúng lệnh đó, phần đã xong được giữ. Chỉ khi thấy dòng `== XONG` thì mới là xong.

**Đọc trước:** `BAO_CAO.md`, rồi `PLAN.md` mục 5 (cách đọc). `BAO_CAO_PHU_LUC.md` là phần chi tiết.

**Xem dòng đầu của phần tóm tắt.** Dòng đó cho biết phép kiểm chính báo nhầm bao nhiêu trên số giả. Ghi “KHÔNG đạt” thì các p trong báo cáo không được gọi là có ý nghĩa thống kê. Quy tắc cũng có thể chọn khối khác 5 năm; báo cáo sẽ nói.

## Cần có

- Python 3 với numpy, pandas, scipy, pyarrow.
- Kết quả của r18 ở `~/Downloads/r18_ket_qua/`: `bang30.parquet`, `nen_nua_sau.parquet`, `nen_tu_2001.parquet`, `W30.npz`, `hat.csv`, `G30.npz`, `don_vi.json`, `hang_so.json`, `quan_tinh_nong.json`, `NGUON.json`; và `muc_nam.parquet`, `co_phu.parquet` nếu có. Ở chỗ khác thì đặt biến `R18_RA` trước lệnh. Không sửa code.
- Nếu muốn in cạnh thước nóng tự học: `thuoc_tu_hoc.parquet` của r12 ở `~/Downloads/r12_ket_qua/chuan/`, hoặc đặt biến `R12_RA`. Phải có **trước** khi bắt đầu r16. Thiếu thì báo cáo ghi “chưa chạy”.
- Khoảng 12 GB bộ nhớ trống khi chạy bốn tiến trình. Máy ít hơn thì đặt `R16_TIEN_TRINH=2`.

## Thời gian

Ước lượng: khoảng **2 giờ**; khoảng **5 giờ** nếu bước chọn khối phải tăng từ 2.000 lên 8.000 nền.

| Phần | Ước lượng |
|---|---|
| Chọn độ dài khối, 2.000 nền | 1,5 giờ |
| Tăng tới 8.000 nền, nếu cần | thêm tới 3 giờ |
| Phép 5 | 10–20 phút |
| Các bước còn lại | 15 phút |

Cách đo (24/12/2026): bảng giả 135 nghìn dòng, 7.300 ngân hàng, 3.000 hạt. Chạy vài đơn vị của từng bước nặng rồi nhân lên: mỗi nền nhiệt khoảng 1,1 giây; mỗi khối 50 bộ của phép 5 khoảng 2 giây. Hai tiến trình cùng lúc chỉ nhanh hơn một tiến trình khoảng 1,3 lần. Các bước còn lại lấy từ một lần chạy ở cùng cỡ với bản code trước. **Chưa chạy trọn ở cỡ thật**; máy khác hoặc máy đang bận thì khác.

## Kết quả ở đâu

`~/Downloads/r16_ket_qua/` (đổi bằng biến `R16_OUT`). Tệp của r18 không bị sửa. Hai báo cáo do code sinh ra từ đúng lần chạy đó, không gõ số bằng tay.

| Tệp | Nội dung |
|---|---|
| `ck_*`, `chon_khoi.json` | chọn độ dài khối, quán tính của nhiệt. `chon_khoi.json`: `do_dai_khoi` là độ dài đang dùng, `dat` là có đạt mốc báo nhầm không, `ty_le_bao_nham` theo từng độ dài |
| `ro_ri.csv` | bảng kiểm rò rỉ |
| `cong_*.csv`, `dong_vao_mau.csv` | cổng; từ mọi dòng của bảng xuống mẫu cuối |
| `p1_*` | từ nhiệt thô tới mô hình chính; dòng mất |
| `p6_*`, `p7_*` | log tỷ số; vùng × năm × FarmShare |
| `p8_*` | hai nửa mẫu; nền đo lại; bỏ từng năm |
| `p9_*` | báo nhầm của sai số thường; tổn thất cộng dồn |
| `p4_*`, `p3_*`, `p5_*`, `p2_*` | bang × năm; do phép chia; báo nhầm của phép kiểm chính; nền đo lúc khác |
| `dc_*` | các bản đối chứng, gồm thước tự học của r12 và ba cách khác đo ngô–đậu tương |
| `giao.csv`, `mh_rieng.csv` | hồi quy trùng định nghĩa với r14; r14 đọc cùng `chon_khoi.json` |
| `n_*` | việc nhỏ |
| `lan_chay.json` | mã băm của từng tệp code và từng tệp đầu vào |

Trong các bảng: `he_so` là hệ số chính; `ci90_lo`, `ci90_hi` là khoảng dùng để đọc; `p_khoi` là p chính, với độ dài khối ghi ở `dai_khoi`; `p_nam` là khối 1 năm; `p_khoi_2_nam`, `p_khoi_3_nam`… là các độ dài khác; `p_doan` chỉ mô tả; `khoa_dong` giống nhau nghĩa là cùng đúng các dòng.

## Khi dừng

- **“bảng kiểm rò rỉ HỎNG”:** xem `ro_ri.csv`. Thường là lỗi ở bảng của r18.
- **“không khớp mã băm r18”:** kết quả r18 chưa trọn hoặc đã bị sửa. Chạy lại r18.
- **DỪNG ở cổng luật của bảng:** lỗi nằm ở bảng của r18. Xem `cong_luat_bang.csv`, đừng sửa code để vượt.
- **“code đã đổi” hoặc “tệp đầu vào đã đổi”:** đổi tên thư mục kết quả rồi chạy lại từ đầu, để không trộn hai lần chạy. Chạy lại r18 hoặc r12 thì cũng phải làm vậy.
- **“đang chạy ở một cửa sổ khác”:** chờ lần kia xong.

## Tự kiểm trên dữ liệu giả

`python3 -B code/tu_kiem.py <một thư mục trống>` (khoảng 8 phút) rồi xem `TU_KIEM.md`.

## Cho người viết bản độc lập

Đọc `DAC_TA.md`, thử trên `du_lieu_gia_chung/`. Không mở `dap_an/` trước khi bản của mình ra số.
