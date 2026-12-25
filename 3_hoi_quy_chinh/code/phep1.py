"""Phép 1 — TỪ NHIỆT THÔ TỚI MÔ HÌNH CHÍNH, mỗi cột khác cột trước đúng một điều:
thô → A: nhiệt trừ trung bình của chính hạt (cùng dòng). A → B: bỏ dòng không có số ngô–đậu tương. B → C: thêm ngô–đậu tương vào mô hình (cùng dòng). C là mô hình chính.
Mỗi tập dòng tính mức cắt đuôi 1%/99% riêng (như r9), nên A → B còn đổi cả mức cắt; cột he_so_cat_nhu_A cho biết phần đó lớn bao nhiêu.
Kèm: các dòng mất từ A sang B theo lý do; phần chênh giữa nhiệt thô và nhiệt lệch; mô hình chính khi đổi mức "đủ số ngô–đậu tương"."""
import copy
from chung import *
from b1_cong import COT, mo_hinh

KHAC = {"tho": "gốc: nhiệt thô", "A": "so với thô: nhiệt trừ trung bình của chính hạt", "B": "so với A: bỏ dòng không có số ngô–đậu tương", "C": "so với B: thêm ngô–đậu tương vào mô hình. MÔ HÌNH CHÍNH",
        "A_xh": "so với A: thêm xu hướng thẳng từng bang, và xu hướng đó × FarmShare", "C_xh": "so với C: thêm xu hướng thẳng từng bang, và xu hướng đó × FarmShare"}


def phan_chenh(M):
    """Phần chênh = nhiệt thô − nhiệt lệch, và phần đó × FS10: độ lệch chuẩn trong từng ngân hàng, và sau khi khử mọi biến khác của mô hình A. Chỉ là độ nhạy với việc ngân hàng đổi địa bàn, không phải bằng chứng ngân hàng tránh nóng."""
    T = TK(M, dong(M), "goc"); D = M.fp(T.s)(IDENT) - T.ham_nhiet()(IDENT); X = np.column_stack([D, D * T.s.FS10.to_numpy(float)]); trong, het = T.ab.within(X), T.ab.resid(X)
    return [dict(bien=t, sd_trong_ngan_hang=float(trong[:, j].std()), sd_sau_khi_khu_het=float(het[:, j].std())) for j, t in enumerate(("nhiệt thô − nhiệt lệch", "phần đó × FS10"))]


def dong_mat(M):
    """Dòng mất từ A sang B theo lý do. Hạt không có số USDA là không biết, không phải bằng 0."""
    a, c = dong(M), dong(M, cay=True); m = M.B.loc[a.difference(c)]; x = m.C0_chac.fillna(0); ly = np.where(x <= 0, "không hạt nào của ngân hàng có số USDA", f"tiền gửi ở hạt có số USDA dưới {tham_so.C_CHAC:.0%}")
    t = m.assign(ly_do=ly).groupby("ly_do").agg(so_dong=("year", "size"), so_ngan_hang=("idrssd", "nunique"), tien_gui_o_hat_co_so_TB=("C0_chac", "mean")).reset_index(); assert t.so_dong.sum() == len(a) - len(c), "tổng các lý do không bằng số dòng mất"; return t


def nam_nong(M):
    """Kịch bản năm nóng, chỉ in cạnh: phân vị 90 của nhiệt lệch 1981–1994, tính cho mạng tiền gửi ở năm đầu của từng ngân hàng trong mẫu C. Đơn vị: +1°C."""
    i = M.B.loc[dong(M, cay=True)].sort_values("year").drop_duplicates("idrssd").index.to_numpy(); j = np.array(NAM_HS) - 1981; G = np.nan_to_num(M.G)[:, j]; h = np.asarray(M.W[i] @ (G - G.mean(1, keepdims=True))) / M.sd; return dict(phan_vi_90=float(np.quantile(h, .9)), nam="1981–1994", so_ngan_hang=len(i))


def main():
    b = Buoc("phep1"); M = nap(); R, khoa_ = [], {}
    for cot in COT:
        T = mo_hinh(M, cot); r = T.du(doan=True, du_dai=True).dong("DSHR", cot=cot, khac=KHAC[cot]); khoa_[cot] = r["khoa_dong"]
        if cot == "A": cat_A = {"cat": T.chuan["cat"]}
        r["he_so_cat_nhu_A"] = float(TK(M, T.s.index, COT[cot]["spec"], chuan=cat_A).chay([IDENT])[0][0, 0]) if cot in ("B", "C") else np.nan
        R.append(r); b.ghi("p1_cac_cot.csv", R); log(f"phép 1 {cot}: {o(r)}, đoạn liền {r['p_doan']:.3f}")
    if khoa_["tho"] != khoa_["A"] or khoa_["B"] != khoa_["C"]: sys.exit("DỪNG: hai cột phải cùng dòng mà khoá ngân hàng–năm khác nhau.")
    b.ghi("p1_kich_ban_nam_nong.json", nam_nong(M)); b.ghi("p1_phan_chenh_nhiet.csv", phan_chenh(M)); b.ghi("p1_dong_mat.csv", dong_mat(M)); K = []
    for ten, muc in (("có bất kỳ hạt nào có số", 1e-9), (f"từ {tham_so.C_CHAC:.0%} tiền gửi (chính)", tham_so.C_CHAC), ("từ 90% tiền gửi", .9)):
        N = copy.copy(M); N.B = M.B.assign(C=M.B.C0.where(M.B.C0_chac >= muc)); r = TK(N, dong(N, cay=True), "gon").du().dong("DSHR", muc_du_so=ten); K.append(r); b.ghi("p1_muc_du_so_cay_trong.csv", K); log(f"phép 1, C, {ten}: {o(r)}")
    b.xong()


if __name__ == "__main__": main()
