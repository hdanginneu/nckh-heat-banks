"""Đối chứng — MỖI BẢN ĐỔI ĐÚNG MỘT LỰA CHỌN của mô hình chính, trên cùng các dòng, cùng cách tráo. Không bản nào thay bản chính.
(1) Trừ trung bình của hạt trong 1995–2024 thay cho 1981–1994.  (2) Thêm log tài sản, thanh khoản, dư nợ/tài sản của năm t − 1: tổng dư nợ t − 1 nằm ở cả hai vế, và ba biến này có thể đã bị nóng các năm trước làm đổi.
(3) Mưa chia cho độ lệch chuẩn 1981–1994 của hạt: 14 năm thì độ lệch chuẩn còn nhiễu.  (4) Thước nóng tự học của r12 (thuoc_tu_hoc.parquet) đặt cạnh 29°C; 29°C luôn là thước chính.
    r12 tính số độ–ngày của +1°C bằng trung bình đều mọi hạt, r18 có thể dùng trung bình khác. Hai số chỉ khác nhau một hệ số nhân, tính được từ H_29. Vì vậy hai thước được so ở cùng đơn vị của r12: hệ số 29°C chia cho hệ số nhân đó.
(5) Ba cách khác đo tỷ trọng ngô–đậu tương (co_phu.parquet của r18), chỉ ở cột C: chia đều diện tích nằm trong nhóm gộp; đầu thấp và đầu cao khi có cây khác bị giấu. Mỗi cách chạy hai lần: trên đúng các dòng của mô hình chính, và trên mẫu riêng của cách đo đó (rộng hơn, vì gồm cả hạt mà bản chính để trống).
Mức cắt đuôi tính trên đúng các dòng đó; thang ngô–đậu tương và điểm đọc là của mô hình chính (cột C, ΔSHR), như ở phép 6, nên cùng một hồi quy có cùng một con số ở mọi bảng. Riêng (5) thang và điểm đọc tính lại theo cách đo mới; hệ số không phụ thuộc thang."""
import copy
from chung import *


def doc_tu_hoc(M, tep=None):
    """Đọc thước tự học, kiểm H_29 của r12 tỷ lệ đúng với nhiệt của r18. Trả về (trạng thái, bản đồ nhiệt của thước tự học hoặc None, hệ số nhân: H_29 của r12 / nhiệt của r18)."""
    if tep is None and not co_tep(TU_HOC.name): return "chưa chạy: " + ("thuoc_tu_hoc.parquet của r12 xuất hiện sau khi lần chạy này đã bắt đầu nên không dùng" if TU_HOC.exists() else "không thấy thuoc_tu_hoc.parquet của r12"), None, None
    d = pd.read_parquet(tep or TU_HOC); thieu = {"county_fips", "year", "H_hoc", "H_29"} - set(d)
    if thieu: return f"không dùng được: thiếu cột {sorted(thieu)}", None, None
    d["fips"] = d.county_fips.astype(str).str.replace(r"\.0$", "", regex=True).str.zfill(5); w = np.unique(M.W[dong(M).to_numpy()].indices); hs = np.array(NAM_HS) - 1981; bd = {}
    if d.duplicated(["fips", "year"]).any(): return "không dùng được: trùng khoá hạt × năm", None, None
    for c in ("H_hoc", "H_29"): bd[c] = d.pivot(index="fips", columns="year", values=c).reindex(index=M.cty, columns=range(1981, 2026)).to_numpy(float)
    a = bd["H_29"][w][:, :44]; g = M.G[w][:, :44] / M.sd
    if np.isnan(a).any() or np.isnan(bd["H_hoc"][w][:, :44]).any(): return f"không dùng được: thiếu số ở {int(np.isnan(a).any(1).sum())} hạt có tiền gửi", None, None
    a, g = a - a[:, hs].mean(1, keepdims=True), g - g[:, hs].mean(1, keepdims=True); k = float((a * g).sum() / (g * g).sum()); lech = float(np.abs(a - k * g).max())
    if lech > 1e-3 or not .5 < k < 2: return f"không dùng được: H_29 của r12 không tỷ lệ với nhiệt của r18 (lệch tới {lech:.3g} lần +1°C, hệ số nhân {k:.3g}). Hai gói phải dùng cùng nguồn nhiệt", None, None
    return f"đã chạy; H_29 của r12 khớp nhiệt của r18 (lệch lớn nhất {lech:.1e}; +1°C của r12 bằng {1 / k:.3f} lần của r18)", bd["H_hoc"], k


NGO = (("chia đều phần gộp", "C0_gop", "C0_gop_chac"), ("đầu thấp", "C0_thap", "C0_hai_dau_chac"), ("đầu cao", "C0_cao", "C0_hai_dau_chac"))


def thang_goc(M):
    """Thang ngô–đậu tương và điểm đọc của mô hình chính (cột C, ΔSHR): bộ số dùng chung cho mọi hồi quy có cùng biến nền và cùng cách đo ngô–đậu tương."""
    return {k: v for k, v in TK(M, dong(M, cay=True), "gon", ys=()).chuan.items() if k != "cat"}


def ngo_dau_khac(M):
    """Chạy lại mô hình chính với ba cách khác đo ngô–đậu tương."""
    R = []; kc = ("DLR",); tg = thang_goc(M)
    for y in ("DSHR", "DLR"):
        i0 = dong(M, y, cay=True); goc = float(TK(M, i0, "gon", ys=(y,), khong_cat=kc, chuan=tg).chay([IDENT])[0][0, 0])
        for ten, c, chac in NGO:
            N = copy.copy(M); N.B = M.B.assign(C=M.B[c]); i = i0[M.B[c].loc[i0].notna().to_numpy()]; T = TK(M, i, "gon", ys=(y,), khong_cat=kc, chuan=tg); g = float(T.chay([IDENT])[0][0, 0])
            r = TK(N, i, "gon", ys=(y,), khong_cat=kc, chuan={"cat": T.chuan["cat"]}).du().dong(y, cot="C", ban=f"ngô–đậu tương, {ten}", mau="cùng dòng"); r.update(doc(r, g)); R.append(r)
            N = copy.copy(M); N.B = M.B.assign(C=M.B[c].where(M.B[chac] >= tham_so.C_CHAC)); r = TK(N, dong(N, y, cay=True), "gon", ys=(y,), khong_cat=kc).du().dong(y, cot="C", ban=f"ngô–đậu tương, {ten}", mau="mẫu riêng"); r.update(doc(r, goc)); R.append(r)
            log(f"đối chứng C, {y}, ngô–đậu tương {ten}: cùng dòng {o(R[-2])} (bản chính {g:+.3f}) → {R[-2]['doc']}; mẫu riêng {o(R[-1])}")
    return R


def main():
    b = Buoc("doi_chung"); M = nap(); R = []; tt, Hh, kk = doc_tu_hoc(M); b.ghi("dc_thuoc_tu_hoc.json", dict(trang_thai=tt, da_chay=Hh is not None, he_so_nhan=kk)); log("thước tự học của r12: " + tt)
    tg = thang_goc(M)
    for ten, spec, cay in CAC_COT:
        for y in ("DSHR", "DLR"):
            kc = ("DLR",); i0 = dong(M, y, cay=cay); T0 = TK(M, i0, spec, ys=(y,), khong_cat=kc, chuan=tg); g0 = float(T0.chay([IDENT])[0][0, 0]); i1 = dong(M, y, cay=cay, them=CTRL); T1 = T0 if len(i1) == len(i0) else TK(M, i1, spec, ys=(y,), khong_cat=kc, chuan=tg); g1 = float(T1.chay([IDENT])[0][0, 0])
            BAN = [("trừ trung bình 1995–2024", M, i0, T0, g0, dict(nam_tb=NAM)), ("thêm ba biến của năm t − 1", M, i1, T1, g1, dict(kiem_soat="t1")), ("mưa chia cho độ lệch chuẩn", M, i0, T0, g0, dict(mua=mua_chia_do_lech_chuan(M, i0)))] + ([("thước nóng tự học của r12", voi_nhiet(M, Hh, 1.0), i0, T0, g0 / kk, {})] if Hh is not None else [])
            for ban, N, i, T, g, k in BAN: r = TK(N, i, spec, ys=(y,), khong_cat=kc, chuan=T.chuan, **k).du(du_dai=ban.startswith("thước")).dong(y, cot=ten, ban=ban); r.update(doc(r, g)); R.append(r); log(f"đối chứng {ten}, {y}, {ban}: {o(r)} (bản chính {g:+.3f}) → {r['doc']}")
            b.ghi("dc_doi_chung.csv", R)
    co = {c for _, *q in NGO for c in q} <= set(M.B); b.ghi("dc_ngo_dau.json", dict(da_chay=co, trang_thai="đã chạy" if co else "chưa chạy: co_phu.parquet của r18 không có các cột C0_gop, C0_thap, C0_cao"))
    if co: b.ghi("dc_ngo_dau_khac.csv", ngo_dau_khac(M))
    b.xong()


if __name__ == "__main__": main()
