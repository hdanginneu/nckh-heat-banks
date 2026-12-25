"""Phép 6 — LOG TỶ SỐ. Δlog(s/(1−s)) = Δlog A − Δlog O, với A là vay nông nghiệp, O là vay còn lại.
Nếu mọi ngân hàng cùng giảm A một tỷ lệ thì ΔSHR vẫn chênh theo FarmShare (do phép chia), còn log tỷ số thì không chênh. Vì vậy hệ số H × FarmShare của log tỷ số không bị phép chia làm lệch.
Ba hồi quy Δlog(A/O), ΔlogA, ΔlogO dùng cùng dòng, cùng vế phải, không cắt đuôi, nên mọi hệ số của hồi quy thứ nhất phải bằng hiệu hai hồi quy sau (tới 1e-10), sai thì dừng.
Dòng thứ tư là ΔSHR trên đúng các dòng đó: phép log bỏ ngân hàng có A = 0 hoặc O = 0, nên phải biết kết quả đổi vì đổi dòng hay vì đổi thang. Bản nhạy: bỏ dòng có |ΔlogA| hoặc |ΔlogO| trên phân vị 99, áp cho cả bốn."""
from chung import *
from phep3 import muc_can

YS = ("DLR", "DLA", "DLO", "DSHR"); TEN = {"DLR": "log tỷ số A/O", "DLA": "log A (vay nông nghiệp)", "DLO": "log O (vay khác)", "DSHR": "tỷ trọng, cùng các dòng"}; KC = ("DLR", "DLA", "DLO")
NHOM, NHAN = [-1, 0, .025, .10, .225, .275, 1.01], ["đúng 0", "trên 0 tới 2,5%", "2,5–10%", "10–22,5%", "22,5–27,5%", "trên 27,5%"]


def dem_chuyen(M):
    """Đếm 0→0, 0→dương, dương→0, dương→dương của A (nhãn của r18, kiểm lại bằng số dư) và của O, trên mọi dòng của A và của C, theo nhóm FarmShare. Thiếu số là loại riêng, không phải 0: đếm trên các dòng bị loại."""
    B = M.B; R = []; dau = lambda v: np.where(v > 0, "duong", np.where(v == 0, "0", "am"))
    for ten, _, cay in CAC_COT:
        x = B.loc[dong(M, cay=cay)]; f = pd.cut(x.farmshare_pre, NHOM, labels=NHAN).astype(str); A = pd.Series(dau(x.A_l1), index=x.index) + "-" + dau(x.A)
        if (A != x.trang_thai_A).any(): sys.exit("DỪNG: trang_thai_A của r18 không khớp số dư A ở hai đầu năm.")
        for q, k in (("vay nông nghiệp", A), ("vay khác", pd.Series(dau(x.O_l1), index=x.index) + "-" + dau(x.O))):
            t = pd.crosstab(f, k); t.loc["mọi nhóm"] = t.sum(); R.append(t.stack().rename("so_dong").reset_index().set_axis(["nhom_FarmShare", "loai", "so_dong"], axis=1).assign(cot=ten, khoan=q)); assert t.loc["mọi nhóm"].sum() == len(x)
    n = B[~B.vao & (B.trang_thai_A == "thieu")]; R.append(pd.DataFrame([dict(nhom_FarmShare="mọi nhóm", loai="thiếu số ở một trong hai năm (ngoài mẫu)", so_dong=len(n), cot="mọi dòng của bảng", khoan="vay nông nghiệp")])); return pd.concat(R)[["cot", "khoan", "nhom_FarmShare", "loai", "so_dong"]]


def dang_thuc(T):
    """Kiểm đẳng thức từng hệ số với thời tiết thật."""
    b = T.chay([IDENT], day_du=True)[2][0]; d = np.abs(b[:, 0] - (b[:, 1] - b[:, 2])).max() / max(1, np.abs(b[:, :3]).max())
    if d > 1e-10: sys.exit(f"DỪNG: hệ số của log tỷ số lệch hiệu hai hồi quy log {d:.1e}, quá 1e-10.")
    return float(d)


def doc6(r):
    """Cách đọc khoá trước (DAC_TA.md, V3)."""
    k0 = r["ci90_lo"] <= 0 <= r["ci90_hi"]
    if r["he_so"] < 0 and r["p_khoi"] <= .05: return can_than("chênh lệch không chỉ do phép chia", "hệ số âm, p từ 0,05 trở xuống")
    if k0: return "chưa loại được cách giải thích do phép chia"
    if quyet()["dat"] is False: return can_than("", "khoảng không chứa 0")
    return "log tỷ số ngược dấu: vay nông nghiệp so với vay khác tăng nhiều hơn ở ngân hàng nông nghiệp" if r["he_so"] > 0 else "khoảng không chứa 0 nhưng p khối trên 0,05: chưa kết luận"


def hai_muc(s):
    """Hai mức FarmShare có thật trong mẫu: phân vị 10 và 90 của các dòng dùng được; tỷ lệ vùng–năm có từ 5 ngân hàng trở lên quanh mỗi mức."""
    lo, hi = np.quantile(s.farmshare_pre, [.1, .9]); f = s.farmshare_pre.to_numpy(float); n = s.div_year.nunique()
    t = lambda m: float((pd.Series(np.abs(f - m) <= QUANH).groupby(s.div_year.to_numpy()).sum() >= 5).sum() / n); return dict(FS_p10=float(lo), FS_p90=float(hi), vung_nam_du_5_o_p10=t(lo), vung_nam_du_5_o_p90=t(hi))


def main():
    b = Buoc("phep6"); M = nap(); R, K = [], []; b.ghi("p6_dem_0_duong.csv", dem_chuyen(M))
    for ten, spec, cay in CAC_COT:
        chuan = TK(M, dong(M, cay=cay), spec).chuan; il = dong(M, "DLR", cay=cay); s = M.B.loc[il]; cao = (s.DLA.abs() > s.DLA.abs().quantile(.99)) | (s.DLO.abs() > s.DLO.abs().quantile(.99)); hm = hai_muc(s)
        for ban, idx, xh in (("chính", il, False), ("thêm xu hướng bang", il, True), ("bỏ 1% dòng thay đổi lớn nhất", il[~cao.to_numpy()], False)):
            T = TK(M, idx, spec, ys=YS, chuan=chuan, xu_huong=xh, khong_cat=KC); lech = dang_thuc(T); q = T.du(doan=ban == "chính", du_dai=ban == "chính")
            for y in YS:
                r = q.dong(y, cot=ten, ban=ban, ten_y=TEN[y]); r["chenh_p90_p10_cho_1C"] = r["he_so"] * 10 * (hm["FS_p90"] - hm["FS_p10"]); r["doc"] = doc6(r) if y == "DLR" else ""; R.append(r)
            b.ghi("p6_log_ty_so.csv", R); log(f"phép 6 {ten} ({ban}): log tỷ số {o(R[-4])}; tỷ trọng cùng dòng {R[-1]['he_so']:+.3f}, p {R[-1]['p_khoi']:.3f}; đẳng thức lệch {lech:.0e}" + (f" → {R[-4]['doc']}" if ban == "chính" else ""))
            if ban == "chính": K.append(dict(cot=ten, **hm, he_so_ty_trong=R[-1]["he_so"], giam_deu_can_co_pct_1C=muc_can(M, idx, spec, chuan, R[-1]["he_so"]), dang_thuc_lech=lech)); b.ghi("p6_kem_theo.csv", K)
    b.xong()


if __name__ == "__main__": main()
