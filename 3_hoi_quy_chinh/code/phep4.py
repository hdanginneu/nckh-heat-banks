"""Phép 4 — SO TRONG CÙNG BANG, CÙNG NĂM: hiệu ứng bang × năm thay cho vùng × năm, trên đúng các dòng cũ, cùng mức cắt đuôi.
Bang–năm chỉ có một ngân hàng thì dòng đó không đóng góp gì cho hệ số; các ô đó được đếm và in ra."""
from chung import *
from phep7 import cap


def o_mot_ngan_hang(s):
    k = s.groupby("state_year").size(); m = k[k == 1]; b = s.groupby("hq_state").idrssd.nunique()
    return dict(so_bang_nam=len(k), bang_nam_chi_mot_ngan_hang=len(m), dong_khong_dong_gop=int(m.sum()), bang_co_mot_o_nhu_vay=", ".join(sorted({i.rsplit("_", 1)[0] for i in m.index})), so_bang=len(b), so_bang_tu_2_ngan_hang=int((b >= 2).sum()))


def main():
    b = Buoc("phep4"); M = nap(); R, D = [], []
    for ten, spec, cay in CAC_COT:
        r, T = cap(M, ten, spec, cay, "DSHR", TK(M, dong(M, cay=cay), spec).chuan, dict(fe="bang")); R.append(r); D.append(dict(cot=ten, **o_mot_ngan_hang(T.s))); b.ghi("p4_bang_nam.csv", R); b.ghi("p4_o_mot_ngan_hang.csv", D)
        log(f"phép 4 {ten}: {o(r)} (mô hình chính {r['so_goc']:+.3f}) → {r['doc']}")
    b.xong()


if __name__ == "__main__": main()
