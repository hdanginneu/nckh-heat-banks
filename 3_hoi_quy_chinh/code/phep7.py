"""Phép 7 — CÚ SỐC RIÊNG CỦA NGÂN HÀNG NÔNG NGHIỆP TRONG TỪNG VÙNG. Thay năm × FarmShare (chung cả nước) bằng vùng × năm × FarmShare; mọi thứ khác giữ nguyên, trên đúng các dòng cũ.
Mô hình chính chưa trừ cú sốc từng năm chỉ đánh vào ngân hàng nông nghiệp của một vùng (ví dụ giá ngô giảm ở Trung Tây). Ở đây phần đó bị trừ hết;
hệ số chỉ còn dựa vào chênh lệch nhiệt giữa các ngân hàng cùng vùng, cùng năm, khác FarmShare. Mức cắt đuôi, thang ngô–đậu tương và điểm đọc lấy từ mô hình chính, nên hai cột chỉ khác đúng một điều."""
from chung import *


def cap(M, ten, spec, cay, y, chuan, thay, idx=None):
    """Chạy mô hình chính (chỉ hệ số) và mô hình đã thay (đầy đủ) trên cùng dòng, cùng mức cắt. thay: tham số khác của TK, ví dụ fs_nam='vung' hoặc fe='bang'."""
    idx = dong(M, y, cay=cay) if idx is None else idx; kc = ("DLR",) if y == "DLR" else (); T0 = TK(M, idx, spec, ys=(y,), chuan=chuan, khong_cat=kc); g = float(T0.chay([IDENT])[0][0, 0]); a = T0.con_lai()
    T = TK(M, idx, spec, ys=(y,), chuan=T0.chuan, khong_cat=kc, **thay); r = T.du().dong(y, cot=ten); c = T.con_lai(); assert T.chuan["cat"] == T0.chuan["cat"]
    r.update(con_lai_cua_he_so=c["cua_he_so_chinh"] / a["cua_he_so_chinh"], con_lai_cua_HxFS10=c["cua_HxFS10"] / a["cua_HxFS10"], **doc(r, g)); return r, T


def main():
    b = Buoc("phep7"); M = nap(); R, D = [], []
    for ten, spec, cay in CAC_COT:
        ic = dong(M, cay=cay); chuan = TK(M, ic, spec).chuan; il = dong(M, "DLR", cay=cay)
        for y, idx, nhan in (("DSHR", ic, "tỷ trọng"), ("DLR", il, "log tỷ số"), ("DSHR", il, "tỷ trọng, trên dòng của phép log")):
            r, T = cap(M, ten, spec, cay, y, chuan, dict(fs_nam="vung"), idx); r["ten_y"] = nhan; R.append(r); b.ghi("p7_vung_nam_farmshare.csv", R); log(f"phép 7 {ten}, {nhan}: {o(r)} (mô hình chính {r['so_goc']:+.3f}), biến thiên còn {r['con_lai_cua_he_so']:.0%} → {r['doc']}")
            if y == "DSHR" and idx is ic or y == "DLR": D.append(dict(cot=ten, dong=nhan, **dem_vung_nam(T.s))); b.ghi("p7_vung_nam_du_hai_muc.csv", D)
    b.xong()


if __name__ == "__main__": main()
