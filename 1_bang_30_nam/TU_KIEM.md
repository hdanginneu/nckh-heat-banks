# Tự kiểm r18

**DỮ LIỆU GIẢ. Mọi số trong tệp này đến từ tệp gốc giả, chỉ để biết code đúng. Không số nào là kết quả.**

Tệp này do `code/tu_kiem.py` sinh ra lúc 24/12/2026 10:20:56, mất 401 giây. Kết quả: **104/104 phép đạt**.

## Đã kiểm cái gì, bằng cách nào

- **Tệp gốc giả** (`gia_tho.py`): đúng tên, cột, dấu nháy, ô trống của tệp thật, kèm 32 ngân hàng bẫy, phủ đủ mười lý do loại, và các hạt USDA tính tay. Mỗi bẫy có đáp án ghi tay trước khi chạy.
- **Bản độc lập** (`ban_doc_lap.py`): viết lại cả gói từ tệp gốc tới bảng cuối bằng từ điển và vòng lặp, không dùng chung một hàm nào. So từng ô.
- **Tính tay**: vài con số tính thẳng từ tệp gốc trong `tu_kiem.py`.
- **Bộ đọc của gói r14** (`doi_chieu_p6/doc_r18.py`, chép nguyên văn từ gói của Hữu Anh): phải đọc trọn tệp ra. Bộ này do người khác viết.
- **Làm hỏng code**: cài từng lỗi dễ mắc vào một bản chép của gói. Phép kiểm phải bắt được lỗi đó. Lỗi thuộc loại rò rỉ thì bảng kiểm rò rỉ phải báo HỎNG đúng dòng và gói phải dừng.
- **Giới hạn:** bản chính và bản độc lập do cùng một người viết và cùng theo một đặc tả. Hiểu sai đặc tả theo cùng một kiểu thì cả hai cùng sai. Vì vậy nhóm có thêm một bản do đồng đội viết lại từ `DAC_TA.md`.

## A. Chạy trọn, đáp án ghi tay, bản độc lập

| Phép kiểm | Kết quả | Ghi chú |
|---|---|---|
| bộ giả 1: chay.sh chạy trọn | đạt |  |
| bộ giả 1: 80 đáp án ghi tay | đạt |  |
| bộ giả 1: khớp bản độc lập ở 110 mục | đạt |  |
| bộ giả 2: chay.sh chạy trọn | đạt |  |
| bộ giả 2: 80 đáp án ghi tay | đạt |  |
| bộ giả 2: khớp bản độc lập ở 110 mục | đạt |  |
| báo cáo ghi DỮ LIỆU GIẢ, ngày giờ, mã lần chạy, mã băm của mọi tệp code và mọi tệp vào | đạt |  |
| có sẵn tệp chi nhánh 2024 nhưng gói không đọc | đạt |  |
| cùng nhiệt, ngân hàng khác hẳn: quan_tinh_nong.json không đổi một byte (không đọc số nào của ngân hàng) | đạt |  |
| gia_bang30.py: đúng tên tệp, cột, thứ tự cột, kiểu của bảng do gói dựng | đạt |  |
| bộ đọc của gói r14 đọc trọn tệp do gói dựng, giữ đủ mọi dòng của mẫu | đạt | 7179 dòng |
| bộ đọc của gói r14 đọc trọn tệp của gia_bang30.py, giữ đủ mọi dòng của mẫu | đạt | 12887 dòng |
| số ngày trên 30°C trùng công cụ tao_n30.py của gói r14, mọi hạt, 1981–2024 | đạt |  |

## B. Tính tay

| Phép kiểm | Kết quả | Ghi chú |
|---|---|---|
| ô trống năm 1992 không phải 0, và nền phải liền ba năm: FS của 90003 = trung bình 1993, 1994, 1995 | đạt |  |
| đứt báo cáo nhiều lần: nền của 90029 là 1997–1999 | đạt |  |
| tỷ trọng ba năm gần của 90001 ở năm 2010 = trung bình 2006, 2007, 2008 | đạt |  |
| vốn: nền 1991–1993 và ở t−1 của 90001 | đạt |  |
| nền của mẫu từ 2001 là 1997–1999, của nửa sau là 2006–2008 (90001) | đạt |  |
| nền chính của 90001 là 1991–1993, bản để so là 1992–1994 | đạt |  |
| nợ xấu, xoá nợ, tỷ trọng: chia đúng mẫu số t−1 | đạt |  |
| quá hạn vay NN: bộ cột nhỏ (90012), bộ cột thường (90013) | đạt |  |
| quá hạn vay NN: bộ thường thiếu một ô thì dùng trọn bộ nhỏ, không ghép chéo (90014); không báo thì trống (90015) | đạt |  |
| 40% tiền gửi ở Puerto Rico: ghi 0,4 trước khi chuẩn hoá (90017) | đạt | 0.39999 |
| trạng thái vay NN: 0→dương, dương→0, 0→dương (90020) | đạt |  |
| sáp nhập: có cờ dư nợ tăng trên 30% (90024), dòng vẫn ở trong mẫu | đạt |  |
| đổi hạt trụ sở trong năm 2005: dòng 2005 còn ở Iowa, dòng 2006 ở Kansas; vĩ độ nền không đổi (90006) | đạt |  |
| đứt báo cáo năm 2010: năm 2011 không có số trễ, có cờ đứt năm (90007) | đạt |  |
| trọng số lấy ở 30/6 năm t−1: dòng 2005 dùng tệp 2004 (70% Iowa, 30% Kansas), dòng 2006 dùng tệp 2005 (90006) | đạt |  |
| mã hạt cũ Bedford 51515 và Dade 12025 ghép về mã mới (90011, 90026) | đạt |  |
| +1°C: ngày 27,5; 28; 28,4; 29; 31,5°C góp 0; 0; 0,4; 1; 1 → 2,4 | đạt |  |
| số ngày trên 30°C năm 2003 của hạt 19001 đếm thẳng từ Tmax ngày; mưa 2003 = lệch so với trung bình 1981–1994, chia 100 | đạt |  |
| +1°C, bản mỗi hạt nặng như nhau, tính thẳng từ Tmax ngày 1981–1994 | đạt | 60.94 độ–ngày |
| hang_so.json có đủ tám khoá mà gói r14 đòi, đúng giá trị | đạt |  |
| năm 2025 để ngoài: bảng đứt gãy dừng ở 2024; muc_nam trống vay nông nghiệp 2025 nhưng còn nợ xấu; không cặp năm nào khác bị trống theo | đạt |  |
| quán tính trễ 1–5 và tương quan theo khoảng cách: khớp bản viết riêng | đạt |  |
| khoảng 95%: hai bản, hai dãy số ngẫu nhiên khác nhau, lệch dưới 0,02 | đạt |  |
| nhiệt giả có quán tính 0,0: trung bình 60 bộ của điểm giữa trễ 1 đúng tới 0,02, khoảng 95% chứa số thật ở ít nhất 85% số bộ | đạt | trễ 1: -0.006, khoảng chứa số thật 92%; trễ 2: 0.001, 97% |
| nhiệt giả có quán tính 0,3: trung bình 60 bộ của điểm giữa trễ 1 đúng tới 0,02, khoảng 95% chứa số thật ở ít nhất 85% số bộ | đạt | trễ 1: 0.297, khoảng chứa số thật 93%; trễ 2: 0.087, 87% |
| nhiệt giả có quán tính 0,5: trung bình 60 bộ của điểm giữa trễ 1 đúng tới 0,02, khoảng 95% chứa số thật ở ít nhất 85% số bộ | đạt | trễ 1: 0.494, khoảng chứa số thật 93%; trễ 2: 0.243, 88% |
| nhiệt giả có quán tính 0,7: trung bình 60 bộ của điểm giữa trễ 1 đúng tới 0,02 (khoảng 95% hẹp hơn mức đúng, chỉ ghi lại) | đạt | trễ 1: 0.692, khoảng chứa số thật 93%; trễ 2: 0.476, 87% |
| tương quan theo khoảng cách: nhiệt giả tắt dần theo 250 km, trung bình 8 bộ của L sai không quá 15% | đạt | L trung bình 239 km |
| USDA: hạt có số ngô bị che (39005) để trống, không phải 0 | đạt |  |
| USDA: có đủ sáu trạng thái, và chỉ hạt 'có số' mới có tỷ trọng | đạt | có số 268; chỉ có trong nhóm gộp 32; không có dòng 25; cây khác bị giấu quá nhiều 17; sổ USDA không khép 6; bị ẩn 1 |
| USDA: hạt bang không có ước tính đậu tương vẫn đọc được từ ngô (Montana) | đạt |  |
| USDA: sổ của khu không khép thì hạt không có dòng là không biết, không phải 0 (13001) | đạt |  |
| USDA: Maine, ngô chỉ có số của bang: không biết, không phải 0 | đạt |  |
| USDA, tính tay: đủ mọi cây thì C là số đúng (54001); yến mạch giấu ít thì C là điểm giữa (54005); lúa mì giấu nhiều thì để trống, không phải 1 (54003, 54007) | đạt |  |
| USDA: đậu tương của cả bang nằm trong dòng gộp nhiều khu (mã khu 98) là không biết, không phải 0 (Bắc Carolina) | đạt |  |
| USDA: cây chỉ có số bang chiếm quá 5% thì cả bang để trống (lạc ở Alabama); chiếm rất ít thì không (lúa mạch đen ở Illinois) | đạt |  |
| bộ cột nợ xấu vay nông nghiệp: 90032 đổi từ bộ thường sang bộ nhỏ năm 2001, có cờ, và NPL_nn lấy đúng bộ mới | đạt |  |
| bảng đứt gãy đánh dấu cặp 2000/2001 vì đổi bộ cột | đạt | doi_bo_cot_thuong |
| dư nợ bằng 0 cuối năm 2005: TL đọc là 0, không phải trống; mất đúng dòng 2005 và 2006 (90030) | đạt |  |
| trụ sở trống mã hạt ở báo cáo nền thứ ba: không có vĩ độ, loại vì thiếu biến nền (90031) | đạt |  |
| so bảng cũ: dòng cài lệch được xếp đúng loại | đạt |  |

## C. Chạy lại, bị ngắt, đổi tệp

| Phép kiểm | Kết quả | Ghi chú |
|---|---|---|
| gọi lại chay.sh: tám bước đều dùng lại, tệp ra không đổi một byte | đạt |  |
| bị giết ở bước 5: chưa có NGUON.json; gọi lại thì dùng lại năm bước đầu, ra đúng kết quả cũ | đạt | dùng lại 5 bước |
| đã có kết quả trọn, đổi tệp vào cho hỏng rồi chạy lại: gói dừng, kết quả cũ mất NGUON.json, lời dừng nói rõ đó là bản cũ, bộ đọc của r14 từ chối | đạt |  |
| sửa lại tệp vào rồi chạy lại: ra đúng kết quả cũ, hết dấu bản cũ | đạt |  |
| đặt mọi đường dẫn R18_* kiểu tương đối: đọc và ghi đúng cùng thư mục như khi đặt tuyệt đối | đạt | dùng lại 8 bước |
| tệp vào đổi sau khi kiểm: bước lẻ tự dừng | đạt |  |
| hai lần chạy cùng lúc: lần thứ hai tự dừng | đạt |  |

## D. Cổng: tệp hỏng thì dừng

| Phép kiểm | Kết quả | Ghi chú |
|---|---|---|
| thiếu báo cáo FDIC 2023: nói thiếu gì và in lệnh tải | đạt | DỪNG: còn thiếu 1 tệp. |
| cùng CERT, cùng năm, số khác nhau: dừng, không tự chọn | đạt | DỪNG: fin_20101231: cùng CERT nhưng số khác nhau, ví dụ [1014]. Không tự chọn dòng nào; tải lại năm này hoặc hỏi FDIC. |
| tệp FDIC tải thiếu dòng | đạt | DỪNG: fin_20121231: có 308 tổ chức, FDIC báo 309. Tệp tải chưa đủ: tải lại năm này bằng lệnh ở mục 'Tệp vào' của README.md |
| tệp chi nhánh tải thiếu dòng | đạt | DỪNG: chi nhánh 2010: có 674 dòng, FDIC báo 675. Tệp tải chưa đủ: tải lại năm này bằng lệnh ở mục 'Tệp vào' của README.md |
| mã trường đổi nghĩa trong từ điển FDIC | đạt | DỪNG: mã LNREAG có tên chính thức 'RE CONSTRUCTION', không có cụm 'RE AGRICULTURAL' như mong đợi: mã có thể đã đổi nghĩa |
| bảng nhiệt khác Tmax ngày | đạt | DỪNG: dựng lại độ–ngày từ Tmax ngày không khớp bảng nhiệt, lệch lớn nhất 1.000 |
| bảng mưa thiếu một hạt–năm | đạt | DỪNG: bảng mưa: thiếu 1 ô hạt–năm |
| tệp USDA bị cụt | đạt | DỪNG: đọc tệp USDA bị lỗi (EOFError: Compressed file ended before the end-of-stream marker was reached). Có thể tệp tải chưa đủ. |
| dữ liệu giả mà quên khai là giả: dừng | đạt |  |
| dữ liệu giả mà để thư mục kết quả mặc định: dừng | đạt |  |
| thiếu bảng cũ của nhóm: vẫn chạy, báo cáo ghi 'chưa so được' | đạt |  |

## E. Cố ý làm hỏng code

| Phép kiểm | Kết quả | Ghi chú |
|---|---|---|
| ô vay nông nghiệp trống bị coi là 0 | đạt | đáp án ghi tay bắt 6, bản độc lập bắt 30 mục |
| rò rỉ: nền được phép chạm năm t−1 | đạt | cần HỎNG ở dòng 1; bảng kiểm báo HỎNG ở dòng 1, gói dừng |
| rò rỉ: cờ cộng đồng lấy ở năm t | đạt | cần HỎNG ở dòng 1; bảng kiểm báo HỎNG ở dòng 1, gói dừng |
| rò rỉ: loại ngân hàng xét ở năm t | đạt | cần HỎNG ở dòng 1; bảng kiểm báo HỎNG ở dòng 1, gói dừng |
| trễ là báo cáo liền trước, không phải đúng năm t−1 | đạt | gói tự dừng: DỪNG: bảng kiểm rò rỉ HỎNG 1 chỗ. Không ghi kết quả nào. Xem /private/tmp/claude-501/s/915332757914/scratchpad/r18/thu/tk |
| rò rỉ: trọng số lấy 30/6 năm t | đạt | cần HỎNG ở dòng 1; bảng kiểm báo HỎNG ở dòng 1, gói dừng |
| nền ghép ba báo cáo không liền nhau | đạt | gói tự dừng: DỪNG: bảng kiểm rò rỉ HỎNG 2 chỗ. Không ghi kết quả nào. Xem /private/tmp/claude-501/s/915332757914/scratchpad/r18/thu/tk |
| rò rỉ: tỷ trọng ba năm gần có chứa năm t−1 | đạt | cần HỎNG ở dòng 1; bảng kiểm báo HỎNG ở dòng 1, gói dừng |
| rò rỉ: chuẩn hoá biến nền trên mọi ngân hàng từng vào mẫu | đạt | cần HỎNG ở dòng 2; bảng kiểm báo HỎNG ở dòng 2, 4, gói dừng |
| rò rỉ: nền nửa sau chạm năm t−1 | đạt | cần HỎNG ở dòng 1; bảng kiểm báo HỎNG ở dòng 1, gói dừng |
| rò rỉ: mức thường của mưa lấy năm của mẫu 1995–2024 | đạt | cần HỎNG ở dòng 2; bảng kiểm báo HỎNG ở dòng 2, 4, gói dừng |
| rò rỉ: mưa chia độ lệch chuẩn thay vì 100 mm | đạt | cần HỎNG ở dòng 2; bảng kiểm báo HỎNG ở dòng 2, gói dừng |
| rò rỉ: +1°C tính trên các năm của mẫu | đạt | cần HỎNG ở dòng 2; bảng kiểm báo HỎNG ở dòng 2, 4, gói dừng |
| +1°C tính cả năm thay vì tháng 4–9 | đạt | đáp án ghi tay bắt 0, bản độc lập bắt 1 mục |
| số ngày thêm trên 30°C chỉ đếm tháng 4–9 | đạt | đáp án ghi tay bắt 0, bản độc lập bắt 1 mục |
| rò rỉ: quán tính của nhiệt đọc cả năm 2025 | đạt | cần HỎNG ở dòng 6; bảng kiểm báo HỎNG ở dòng 5, 6, gói dừng |
| rò rỉ: quán tính: quên trừ trung bình vùng × năm | đạt | cần HỎNG ở dòng 5; bảng kiểm báo HỎNG ở dòng 5, gói dừng |
| rò rỉ: bảng số tuyệt đối để lộ vay nông nghiệp 2025 | đạt | cần HỎNG ở dòng 6; bảng kiểm báo HỎNG ở dòng 6, gói dừng |
| ngô–đậu tương tính cả năm gốc 1994 | đạt | gói tự dừng: DỪNG: bảng kiểm rò rỉ HỎNG 1 chỗ. Không ghi kết quả nào. Xem /private/tmp/claude-501/s/915332757914/scratchpad/r18/thu/tk |
| phần không ghép được tính sau khi chuẩn hoá | đạt | đáp án ghi tay bắt 0, bản độc lập bắt 1 mục |
| rò rỉ: Connecticut nhận theo mã cũ, bỏ sót mã mới | đạt | cần HỎNG ở dòng CT; bảng kiểm báo HỎNG ở dòng 1, CT, gói dừng |
| quên đổi mã hạt | đạt | đáp án ghi tay bắt 4, bản độc lập bắt 37 mục |
| USDA: hạt trong nhóm gộp coi là 0 | đạt | đáp án ghi tay bắt 0, bản độc lập bắt 14 mục |
| USDA: không kiểm sổ khép kín | đạt | đáp án ghi tay bắt 0, bản độc lập bắt 10 mục |
| USDA: bỏ qua dòng gộp nhiều khu (mã khu 98) | đạt | đáp án ghi tay bắt 0, bản độc lập bắt 14 mục |
| USDA: cây khác bị giấu coi là 0 | đạt | đáp án ghi tay bắt 0, bản độc lập bắt 13 mục |
| USDA: không xét cây chỉ có số bang | đạt | đáp án ghi tay bắt 0, bản độc lập bắt 9 mục |
| quên loại dòng dư nợ bằng 0 | đạt | gói tự dừng: DỪNG: bảng kiểm rò rỉ HỎNG 1 chỗ. Không ghi kết quả nào. Xem /private/tmp/claude-501/s/915332757914/scratchpad/r18/thu/tk |
| quên loại dòng thiếu vĩ độ nền | đạt | gói tự dừng: DỪNG: bảng kiểm rò rỉ HỎNG 1 chỗ. Không ghi kết quả nào. Xem /private/tmp/claude-501/s/915332757914/scratchpad/r18/thu/tk |
| quá hạn: ghép chéo hai bộ cột | đạt | đáp án ghi tay bắt 0, bản độc lập bắt 1 mục |
| C0 lấy ở năm cuối của ngân hàng trong mẫu | đạt | đáp án ghi tay bắt 0, bản độc lập bắt 5 mục |
| code có rò rỉ mà chạy bằng chay.sh: dừng ngay ở bước thử gài, trước khi đọc báo cáo ngân hàng nào | đạt |  |

## Cái gì chỉ kiểm được khi có dữ liệu thật

Các mục này nằm trong `chay.sh` và in ra báo cáo của lần chạy thật. Trước khi dùng bảng, đọc theo thứ tự sau.

1. **Bảng kiểm rò rỉ có ĐẠT hết không.** Đầu báo cáo. Hỏng một dòng thì gói đã dừng và không có báo cáo.
2. **Bảng mới có đọc đúng số không.** Báo cáo mục 3: tỷ trọng vay nông nghiệp ở t−1 trùng bảng cũ trong 0,1 điểm % ở bao nhiêu dòng. Lệch nhiều thì phải hiểu vì sao trước khi đi tiếp.
3. **Có đứt gãy ở 2000/2001 hay 2011/2012 không.** Báo cáo mục 2. Dữ liệu giả không có đứt gãy thật trong số tiền nên không thử được điều này; chỉ có đổi bộ cột nợ xấu vay nông nghiệp năm 2001 được cài và được đánh dấu. Trên dữ liệu thật, đọc cả bảng tỷ lệ số 0 của `NPL_nn` ở hai phía mốc 5%.
4. **Phần tiền gửi không ghép được** của mẫu cuối. Báo cáo mục 4.
5. **Bao nhiêu ngân hàng có số ngô–đậu tương, và C lệch bao nhiêu giữa các cách tính.** Báo cáo mục 5. Dòng "phương sai sai số tối đa / phương sai của C" lớn hơn 3% nhiều thì phải nói trong bài.
6. **Biến nền 1991–1993 cũ tới đâu.** Báo cáo mục 1, bảng tương quan thứ hạng.
7. **Bao nhiêu ngân hàng mất vì năm t không còn báo cáo.** Báo cáo mục 1.
8. **Các mùa hè gần nhau giống nhau tới đâu.** Báo cáo mục 6. r16 lấy số này để thử lại độ dài khối; r16 tự dừng nếu khối 5 năm không đạt.

## Đã thử gì với tệp thật

Chỉ các cổng đọc tệp, kết quả ghi đạt hay không đạt: đủ cột, đủ dòng so với số FDIC báo, không trùng, bảng nhiệt và mưa đủ ô, dựng lại độ–ngày và số ngày trên 30°C từ nhiệt độ ngày, tệp USDA có đủ ba khoảng năm và không có dòng trùng. Mọi cổng này đều đạt ngày 23 và 24/12/2026. Chưa ghép ngân hàng thật với thời tiết thật và chưa tính biến nào từ dữ liệu thật.

Ngoài ra đã chạy trọn gói trên **bộ lai** (`code/gia_lai.py`): giữ mã ngân hàng, mã hạt, năm, lớp, cờ và chỗ trống của tệp thật, còn mọi số tiền, nhiệt và mưa đều bịa. Gói chạy trọn, bảng kiểm rò rỉ và mọi luật của bảng đều đạt, bộ đọc của gói r14 đọc được. Từ bộ này biết hai điều về cấu trúc: sau bảng đổi mã, mọi mã hạt của chi nhánh trong 48 bang (trừ Connecticut) đều có trong bảng nhiệt; và có 11 dòng trụ sở ở Delaware, 2001–2011, trống mã hạt.
