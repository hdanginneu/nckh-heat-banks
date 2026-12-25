"""Bước 1 — CỔNG. Sai một điều thì dừng, không chạy gì tiếp.
Đây là bước đầu tiên đọc kết quả ngân hàng, nên chạy sau bước chọn khối và bảng kiểm rò rỉ.
(1) Bảng của r18 đúng luật đã ghi: khoá không trùng, đủ 30 năm, biến nền kết thúc trước năm t − 1, ngân hàng cộng đồng ở t − 1, không còn Connecticut, các cột thay đổi tính lại được từ số dư.
(2) Mô hình trong chung.py cho đúng hệ số của job() khoá trong r9, trên cùng dòng, cùng nhiệt. job() luôn có ba biến của năm t − 1, nên so ở bản đối chứng có ba biến đó; mô hình chính chỉ bớt ba cột này.
(3) Máy tính nhanh cho đúng hệ số của bản tính thẳng, ở vài cách xếp khối và vài lượt tráo năm.
(4) Mạng tiền gửi và biến nền cố định theo năm thì nhiệt thô và nhiệt trừ trung bình hạt phải cho cùng hệ số, tới 1e-8.
In kèm: từ mọi dòng của bảng xuống mẫu cuối, mất bao nhiêu dòng vì lý do nào."""
from chung import *

COT = {"tho": dict(spec="goc", nhiet="tho"), "A": dict(spec="goc"), "B": dict(spec="goc", cay=True), "C": dict(spec="gon", cay=True), "A_xh": dict(spec="goc", xu_huong=True), "C_xh": dict(spec="gon", cay=True, xu_huong=True)}


def mo_hinh(M, cot, y="DSHR", **them):
    k = dict(COT[cot]); idx = dong(M, y, k.pop("cay", False)); return TK(M, idx, k.pop("spec"), ys=(y,), **k, **them)


def luat_bang(M):
    """Các luật của bảng r18, kiểm trên các dòng vào mẫu. Trả về bảng: luật, số dòng sai."""
    B = M.B; s = B[B.vao]; R = []; ghi = lambda ten, sai, xem="": R.append(dict(luat=ten, so_dong_xet=len(s), so_dong_sai=int(np.sum(sai)), dat=not np.any(sai), ghi_chu=xem)); gan = lambda a, b: (~np.isclose(a.to_numpy(float), np.asarray(b, float), rtol=1e-6, atol=1e-6, equal_nan=True)); lg = lambda a, b: 100 * np.log(a.where(a > 0) / b.where(b > 0))
    ghi("mỗi ngân hàng–năm một dòng", B.duplicated(["idrssd", "year"])); ghi("chỉ có năm 1995–2024", ~s.year.isin(NAM)); ghi("năm nào của mẫu cũng có dòng", [t not in set(s.year) for t in NAM]); ghi("ngân hàng cộng đồng ở năm t − 1", s.cb_l1 != 1)
    ghi("nền bắt đầu từ 1991 trở đi", ~(s.nen_nam_dau >= 1991)); ghi("nền kết thúc trước năm t − 1", ~(s.nen_nam_cuoi < s.year - 1), "không có số nào nằm ở cả biến nền lẫn kết quả")
    ct = dinh_ct(M); ghi("không còn ngân hàng dính Connecticut", ct[B.vao.to_numpy()], "trụ sở, hoặc có tiền gửi ở hạt có mã bắt đầu bằng 09"); ghi("mọi dòng vào mẫu có trọng số tiền gửi", M.tong_w[B.vao.to_numpy()] <= 0, f"tổng trọng số trước khi chia lại: nhỏ nhất {M.tong_w[B.vao.to_numpy()].min():.4f}"); ghi("mọi hạt có tiền gửi đều có số nhiệt", s.heat.isna())
    ghi("ΔSHR = 100 × (A/TL − A₋₁/TL₋₁)", gan(s.DSHR, 100 * (s.A / s.TL.where(s.TL > 0) - s.A_l1 / s.TL_l1.where(s.TL_l1 > 0)))); ghi("O = TL − A", gan(s.O, s.TL - s.A)); ghi("ΔlogA = 100 × log(A/A₋₁), trống khi không dương", gan(s.DLA, lg(s.A, s.A_l1))); ghi("ΔlogO, như trên", gan(s.DLO, lg(s.O, s.O_l1)))
    du = s[["DLA", "DLO"]].notna().all(axis=1); ghi("Δlog tỷ số = ΔlogA − ΔlogO", gan(s.DLR.where(du), (s.DLA - s.DLO).where(du)) | (s.DLR.notna() & ~du).to_numpy()); mu = mua(M, s.index); ghi("mưa = trung bình theo tiền gửi của mưa ở các hạt (lệch khỏi 1981–1994, đơn vị 100 mm)", gan(s.ppt_season_z, mu[:, 0])); ghi("mưa bậc hai = trung bình theo tiền gửi của bình phương mưa ở từng hạt", gan(s.ppt_z2, mu[:, 1])); ghi("FarmShare từ 0 tới 1", ~s.farmshare_pre.between(0, 1))
    ghi("SHR = 100 × A/TL, ở năm t và t − 1", gan(s.SHR, 100 * s.A / s.TL.where(s.TL > 0)) | gan(s.SHR_l1, 100 * s.A_l1 / s.TL_l1.where(s.TL_l1 > 0))); ghi("tỷ trọng ngô–đậu tương từ 0 tới 1, hoặc trống", s.C.notna() & ~s.C.between(0, 1))
    if co_tep("muc_nam.parquet"):
        m = doc_muc_nam(["A", "TL"]); v = pd.Series((m.A / m.TL.where(m.TL > 0)).to_numpy(float), index=pd.MultiIndex.from_arrays([pd.to_numeric(m.cert).astype("int64").astype(str), m.year])); f = np.mean([v.reindex(pd.MultiIndex.from_arrays([s.idrssd, s.year - k])).to_numpy(float) for k in (4, 3, 2)], axis=0); co = np.isfinite(f) & s.FS_t4_t2.notna().to_numpy()
        ghi("tỷ trọng nền ba năm t − 4 đến t − 2 tính lại từ số dư từng năm", co & gan(s.FS_t4_t2, f), f"so được {int(co.sum())} dòng")
    return R


def dinh_ct(M):
    c = np.char.startswith(M.cty.astype(str), "09"); return (M.B.hq_state.astype(str) == "CT").to_numpy() | (np.asarray(M.W @ c.astype(float)).ravel() > 0)


def bang_dong(M):
    """Từ mọi ngân hàng thương mại xuống mẫu cuối: số dòng và số ngân hàng mất vì từng lý do (nhãn do r18 ghi, mỗi dòng một lý do), rồi tới các dòng thiếu biến ở r16."""
    B = M.B; R = [dict(buoc="mọi dòng của bảng", dong=len(B), ngan_hang=B.idrssd.nunique())]; r = B[~B.vao]
    for l, g in r.groupby(r.ly_do_loai.fillna("").replace("", "không ghi lý do")): R.append(dict(buoc=f"loại: {l}", dong=-len(g), ngan_hang=g.idrssd.nunique()))
    if co_tep("co_phu.parquet"):
        p = B[["idrssd", "year", "ly_do_loai"]].merge(pd.read_parquet(CO_PHU, columns=["cert", "year", "ct_tru_so", "ct_tien_gui"]).assign(idrssd=lambda x: pd.to_numeric(x.cert).astype("int64").astype(str)), on=["idrssd", "year"]); p = p[p.ly_do_loai.astype(str).str.startswith("Connecticut")]
        for ten, k in (("trụ sở", p.ct_tru_so == 1), ("chỉ có chi nhánh", (p.ct_tru_so != 1) & (p.ct_tien_gui == 1))): R.append(dict(buoc=f"   trong đó Connecticut, {ten}", dong=-int(k.sum()), ngan_hang=p[k].idrssd.nunique()))
    a, c = dong(M), dong(M, cay=True); R += [dict(buoc="loại: thiếu kết quả, mưa hoặc biến nền", dong=len(a) - int(B.vao.sum()), ngan_hang=B.loc[B.index[B.vao].difference(a)].idrssd.nunique()), dict(buoc="mẫu rộng (A)", dong=len(a), ngan_hang=B.loc[a].idrssd.nunique()), dict(buoc="loại: thiếu số ngô–đậu tương", dong=len(c) - len(a), ngan_hang=B.loc[a.difference(c)].idrssd.nunique()), dict(buoc="mẫu của mô hình chính (C)", dong=len(c), ngan_hang=B.loc[c].idrssd.nunique())]
    x = pd.DataFrame(R); m = x.buoc.str.startswith(("mọi", "loại")); assert x.dong[m].sum() == len(c), "bảng dòng không cộng khớp"; return x


def so_voi_job(M):
    tho, lech = (lambda s: M.fp(s)), (lambda s: M.fp(s, center=NAM_HS)); R = []
    for cot, hf, spec, cay in (("tho", tho, "goc", False), ("A", lech, "goc", False), ("B", lech, "goc", True), ("C", lech, "gon", True)):
        for y in ("DSHR", "DLA"):
            i = dong(M, y, cay, them=CTRL); r, *_ = S3.job(M.B, hf, y, NAM, HAT, spec, i, R=2); k = {a: b for a, b in COT[cot].items() if a not in ("spec", "cay")}; T = TK(M, i, spec, ys=(y,), kiem_soat="t1", **k); b = float(T.chay([IDENT])[0][0, 0]); R.append(dict(cot=cot, y=y, job_r9=r["theta"], r16=b, n_job=r["n"], n_r16=T.n, dat=bool(abs(b / r["theta"] - 1) < 1e-7 and r["n"] == T.n)))
    return R


def so_nhanh(M):
    R = []
    for cot in ("A", "C", "C_xh"):
        T = mo_hinh(M, cot); P = np.vstack([xep_khoi(30, 5)[[0, 1, 100, 719]], trao_nam(30, 4)]); a, b = T.xep(P), T.chay([T.pm(p) for p in P]); e = T.xep(P[:4], dai=5)[0]; assert np.abs(e - a[0][:4]).max() < 1e-10; l = float(np.abs(a[0] - b[0]).max() / np.abs(b[0]).max()); lp = float(np.abs(a[1] / b[1] - 1).max()); R.append(dict(cot=cot, so_cach=len(P), lech_he_so=l, lech_do_chinh_xac=lp, dat=max(l, lp) < 1e-8))
    return R


def co_dinh(M):
    """Mạng tiền gửi, FarmShare và mọi biến nhân với nhiệt giữ nguyên ở năm đầu của từng ngân hàng: hệ số H và H × FS10 của nhiệt thô và nhiệt lệch phải trùng nhau."""
    idx = dong(M); s = M.B.loc[idx]; dau = s.sort_values("year").groupby("idrssd").apply(lambda g: g.index[0], include_groups=False); goc = s.idrssd.map(dau).to_numpy(); Wc = M.W
    L4 = [M.B.loc[goc, m].to_numpy(float) for m in LIN]; g = sp.csr_matrix((np.ones(len(idx)), (idx.to_numpy(), goc)), shape=(M.W.shape[0],) * 2); M.W = (g @ Wc).tocsr(); b = {}
    try:
        for nh in ("tho", "lech"): b[nh] = TK(M, idx, "goc", nhiet=nh, LINs=L4).chay([IDENT], day_du=True)[2][0][:, 0]
    finally: M.W = Wc
    l = np.abs(b["tho"] / b["lech"] - 1); return [dict(n=len(idx), tho_HxFS10=b["tho"][0], A_HxFS10=b["lech"][0], tho_H=b["tho"][4], A_H=b["lech"][4], lech_tuong_doi_lon_nhat=float(max(l[0], l[4])), dat=bool(max(l[0], l[4]) < 1e-8))]


def main():
    b = Buoc("b1_cong"); M = nap()
    for ten, tep, f, loi in (("luật của bảng r18", "cong_luat_bang.csv", luat_bang, "bảng của r18 không đúng luật đã ghi. Sửa ở r18, đừng sửa ở đây."), ("mô hình so với job() của r9", "cong_so_voi_job_r9.csv", so_voi_job, "mô hình của r16 lệch job() khoá của r9."),
                             ("máy tính nhanh", "cong_may_tinh_nhanh.csv", so_nhanh, "máy tính nhanh lệch bản tính thẳng."), ("mạng tiền gửi cố định", "cong_mang_co_dinh.csv", co_dinh, "mạng cố định mà nhiệt thô và nhiệt lệch không trùng nhau. Bốn chỗ cần xem: mẫu, số chia của nhiệt, ô nhiệt thiếu, biến tương tác đổi theo năm.")):
        R = f(M); b.ghi(tep, R); sai = [x for x in R if not x["dat"]]; log(f"cổng, {ten}: {len(R) - len(sai)}/{len(R)} đạt")
        if sai: print(pd.DataFrame(sai).to_string()); sys.exit(f"DỪNG: {loi} Xem {tep}.")
    x = bang_dong(M); b.ghi("dong_vao_mau.csv", x); log("số dòng:\n" + x.to_string(index=False)); b.xong()


if __name__ == "__main__": main()
