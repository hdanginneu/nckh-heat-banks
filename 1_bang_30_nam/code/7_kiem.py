"""7_kiem.py — chạy bảng kiểm rò rỉ (ro_ri.py) TRƯỚC, hỏng một dòng là dừng; rồi mới ghi hang_so.json và chạy các phép kiểm ở mục 4 của DAC_TA.md trên bảng vừa dựng -> các bảng csv trong kiem/.
Không có phép nào nối thời tiết với kết quả của ngân hàng. Không phép nào đọc vay nông nghiệp của năm 2025.

Cách đánh dấu "lệch xa các cặp năm khác" (phép 2): với từng thước đo, lấy trung vị của mọi cặp năm và độ lệch tuyệt đối trung vị (MAD); điểm lệch = |giá trị − trung vị| / (1,4826 × MAD); trên 3,5 thì đánh dấu.
Dùng trung vị chứ không dùng trung bình, vì chính cặp năm bị đứt gãy sẽ kéo trung bình và độ lệch chuẩn về phía nó. Mốc 3,5 theo Iglewicz và Hoaglin 1993 (chưa kiểm bản gốc). MAD bằng 0 thì đánh dấu mọi giá trị khác trung vị.
Dấu này chỉ để nhìn kỹ. Không cặp năm nào bị bỏ hay bị sửa vì nó."""
import scipy.sparse as sp
import hang_so, ro_ri
from chung import *

QT = (.05, .25, .5, .75, .95)


def pheu(B, P0):
    """Phép 1. Từ mọi tổ chức có báo cáo tới mẫu cuối, theo năm; cộng ngang phải khớp."""
    T = P0.set_index("nam"); g = pd.crosstab(B.year, B.ly_do_loai).reindex(columns=[*LY_DO, ""], fill_value=0); T = T.join(g.rename(columns={"": "vao_mau"})); T.loc["cả kỳ"] = T.sum(); T = T.astype(int)
    if not (T.moi_to_chuc == T.drop(columns="moi_to_chuc").sum(axis=1)).all(): dung("phép kiểm 1: bảng dòng không khớp tổng")
    q = B[B.vao_mau == 1]; nh = q.groupby("year").cert.nunique(); T["ngan_hang_vao_mau"] = [int(nh.get(i, 0)) if i != "cả kỳ" else q.cert.nunique() for i in T.index]; return T.rename_axis("nam").reset_index()


def diem_lech(v):
    v = pd.Series(v, dtype=float); tv = v.median(); mad = (v - tv).abs().median() * 1.4826
    return (v - tv).abs() / mad if mad > 1e-12 else ((v - tv).abs() > 1e-9).map({True: np.inf, False: 0.})


def no_xau(d, B):
    """Nợ xấu, xoá nợ gộp (phần vạn của số ở t−1) và bộ cột của nợ xấu vay nông nghiệp, từng năm. Dùng tỷ lệ gộp vì trung bình của từng ngân hàng bị vài ngân hàng có mẫu số rất nhỏ kéo lệch."""
    tr = d[["cert", "nam", "TL", "LNAG"]].assign(nam=d.nam + 1).rename(columns=dict(TL="TL0", LNAG="L0")); x = d.merge(tr, on=["cert", "nam"], how="left"); mau = set(zip(B.cert[B.vao_mau == 1], B.year[B.vao_mau == 1])); R = []
    gop = lambda v, a, b: (lambda q: 1e4 * q[a].sum() / q[b].sum() if q[b].sum() > 0 else np.nan)(v[v[a].notna() & (v[b] > 0)])
    for nhom, q in (("ngân hàng thương mại", x[x.tm == 1]), ("tổ chức khác", x[x.tm == 0]), ("mẫu cuối", x[[k in mau for k in zip(x.cert, x.nam)]])):
        t = pd.DataFrame([dict(nhom=nhom, nam=y, NPL_tong_gop=gop(v, "nx", "TL0"), NCO_gop=gop(v, "nco", "TL0"), NPL_nn_gop=gop(v, "nx_nn", "L0"), NPL_nn_bang_0_pt=100 * (v.nx_nn[(v.L0 > 0) & v.nx_nn.notna()] == 0).mean(), bo_cot_thuong_pt=100 * (v.bo_cot_nn == "thường").mean(), bo_cot_nho_pt=100 * (v.bo_cot_nn == "nhỏ").mean(), khong_bao_pt=100 * (v.bo_cot_nn == "").mean()) for y, v in q.groupby("nam")])
        lien = t.nam.diff() == 1; R.append(t.assign(**{f"doi_{a}": t[b].diff().where(lien) for a, b in (("NPL_tong", "NPL_tong_gop"), ("NCO", "NCO_gop"), ("NPL_nn", "NPL_nn_gop"), ("NPL_nn_bang_0", "NPL_nn_bang_0_pt"), ("bo_cot_thuong", "bo_cot_thuong_pt"))}))
    return pd.concat(R, ignore_index=True)


def so_0_no_xau_nn(B, P):
    """Trong mẫu, ngân hàng có vay sản xuất nông nghiệp ở t−1: tỷ lệ NPL_nn bằng đúng 0, tách theo vay đó tới 5% hay trên 5% dư nợ."""
    s = B[["year", "NPL_nn"]].assign(tp=P.tp_sxnn_l1)[(B.vao_mau == 1) & B.NPL_nn.notna()]; R = []
    for y, v in s.groupby("year"): a, b = v[v.tp <= .05], v[v.tp > .05]; R.append((y, len(a), 100 * (a.NPL_nn == 0).mean(), len(b), 100 * (b.NPL_nn == 0).mean()))
    return pd.DataFrame(R, columns=["nam", "nh_toi_5", "bang_0_toi_5_pt", "nh_tren_5", "bang_0_tren_5_pt"])


def dut_gay(d, B):
    """Phép 2. d: nh.parquet; B: bang30. Dừng ở cặp 2023/2024: thay đổi vay nông nghiệp của năm 2025 để ngoài."""
    d = d[d.bang.isin(CHU48) & (d.nam < DE_DANH)]; R = []
    for nhom, q in (("ngân hàng thương mại", d[d.tm == 1]), ("tổ chức khác", d[d.tm == 0])):
        q = q.assign(s=100 * q.A / q.TL.where(q.TL > 0)); T = q.groupby("nam").agg(so=("cert", "size"), tong_A=("A", "sum"), o_trong=("A", lambda v: 100 * v.isna().mean())); c = q[q.A.notna()]; T["ty_trong_gop"] = 100 * c.groupby("nam").A.sum() / c.groupby("nam").TL.sum()
        l = q.set_index(["cert", "nam"])[["s", "A"]]; k = q[["cert", "nam"]].copy(); k["nam"] -= 1; tr = l.reindex(pd.MultiIndex.from_frame(k)); q = q.assign(ds=q.s.to_numpy() - tr.s.to_numpy(), a0=tr.A.to_numpy())
        for y in range(NAM_BC[1], DE_DANH):
            if y not in T.index or y - 1 not in T.index: continue
            a, b, v = T.loc[y], T.loc[y - 1], q[q.nam == y]; w = v.ds.dropna(); co = v.A.notna() & v.a0.notna(); r = dict(nhom=nhom, cap=f"{y - 1}/{y}", nam=y, so_to_chuc=int(a.so), doi_so_to_chuc_pt=100 * (a.so / b.so - 1), tong_A_ty_USD=a.tong_A / 1e6, doi_tong_A_pt=100 * (a.tong_A / b.tong_A - 1) if b.tong_A > 0 else np.nan, ty_trong_gop=a.ty_trong_gop, doi_ty_trong_gop=a.ty_trong_gop - b.ty_trong_gop, o_trong_pt=a.o_trong, doi_o_trong=a.o_trong - b.o_trong, so_cap=len(w))
            r |= {f"DSHR_p{int(100 * z):02d}": w.quantile(z) if len(w) else np.nan for z in QT}; r["DSHR_bang_0_pt"] = 100 * (w == 0).mean() if len(w) else np.nan; r["tu_0_len_duong_pt"] = 100 * ((v.a0 == 0) & (v.A > 0))[co].mean() if co.any() else np.nan; r["tu_duong_ve_0_pt"] = 100 * ((v.a0 > 0) & (v.A == 0))[co].mean() if co.any() else np.nan; R.append(r)
    s = B[B.vao_mau == 1]
    for y, v in s.groupby("year"): R.append(dict(nhom="mẫu cuối", cap=f"{y - 1}/{y}", nam=y, so_to_chuc=len(v), tong_A_ty_USD=v.A.sum() / 1e6, doi_tong_A_pt=100 * (v.A.sum() / v.A_l1.sum() - 1) if v.A_l1.sum() > 0 else np.nan, ty_trong_gop=100 * v.A.sum() / v.TL.sum(), doi_ty_trong_gop=100 * (v.A.sum() / v.TL.sum() - v.A_l1.sum() / v.TL_l1.sum()), so_cap=len(v), **{f"DSHR_p{int(100 * z):02d}": v.DSHR.quantile(z) for z in QT}, DSHR_bang_0_pt=100 * (v.DSHR == 0).mean(), tu_0_len_duong_pt=100 * (v.trang_thai_A == "0-duong").mean(), tu_duong_ve_0_pt=100 * (v.trang_thai_A == "duong-0").mean()))
    T = pd.DataFrame(R).merge(no_xau(d, B), on=["nhom", "nam"], how="left"); co25 = (T.nam >= DE_DANH).any()
    if co25: dung("bảng đứt gãy chạm năm 2025, là năm để ngoài")
    DO = [c for c in T if c.startswith(("doi_", "DSHR_", "tu_"))]; co = []
    for nhom, v in T.groupby("nhom", sort=False):
        Z = pd.DataFrame({c: diem_lech(v[c]) for c in DO if v[c].notna().sum() >= 5}); co.append(Z.apply(lambda r: "; ".join(c for c in Z if r[c] > 3.5), axis=1))
    T["lech_xa"] = pd.concat(co).reindex(T.index).fillna(""); return T


def bang_cu(B):
    """Phép 3. So SHR_l1 với hai bảng cũ theo rssdid và năm. Trả (tóm tắt, theo năm), hoặc bảng rỗng nếu không có tệp cũ."""
    R, theo_nam = [], []; moi = B[B.rssdid.notna() & (B.rssdid > 0)].assign(rssdid=lambda x: x.rssdid.astype("int64")); trung = moi.duplicated(["rssdid", "year"], keep=False); moi = moi[~trung].set_index(["rssdid", "year"])
    for nhom, ten in (("bảng cũ panel_v3", "panel_v3"), ("bảng cũ panel_e41", "panel_e41")):
        p = tep_vao(nhom)
        if not p: R.append((ten, "chưa so được: không có tệp", None)); continue
        if ten == "panel_v3": o = pd.read_parquet(p[0], columns=["idrssd", "year", "farmland_l1", "agprod_l1", "totloans_l1"]); o["cu"] = 100 * (o.farmland_l1 + o.agprod_l1) / o.totloans_l1.where(o.totloans_l1 > 0)
        else: o = pd.read_parquet(p[0], columns=["idrssd", "year", "FS10_l1", "totloans_l1"]); o["cu"] = 10 * o.FS10_l1
        o["rssdid"] = pd.to_numeric(o.idrssd).astype("int64"); o["year"] = o.year.astype("int64"); o = o.drop_duplicates(["rssdid", "year"]).set_index(["rssdid", "year"]); c = o.index.intersection(moi.index); a, b = o.loc[c], moi.loc[c]; ds = (a.cu - b.SHR_l1).abs(); co = ds.notna(); k = co & (ds <= .1); lech = co & ~k
        chi_cu = o.index.difference(moi.index); nam_moi = moi.index[moi.index.get_level_values(1).isin(o.index.get_level_values(1).unique())]; tl = (a.totloans_l1 / b.TL_l1.where(b.TL_l1 > 0) - 1).abs() > .001
        A_cu = a.cu * a.totloans_l1 / 100; da = (A_cu - b.A_l1).abs() > np.maximum(.001 * b.A_l1, 1.5)
        D = [("dòng ở bảng cũ", len(o)), ("có ở cả hai bảng", len(c)), ("… SHR(t−1) trùng trong 0,1 điểm %", int(k.sum())), ("… lệch quá 0,1 điểm %", int(lech.sum())), ("     lệch: tổng dư nợ khác quá 0,1%, vay nông nghiệp như nhau", int((lech & tl & ~da).sum())), ("     lệch: vay nông nghiệp khác quá 0,1%, tổng dư nợ như nhau", int((lech & ~tl & da).sum())), ("     lệch: cả hai cùng khác", int((lech & tl & da).sum())), ("     lệch: không rõ", int((lech & ~tl & ~da).sum())),
             ("… bảng cũ trống SHR(t−1)", int((a.cu.isna() & b.SHR_l1.notna()).sum())), ("… bảng mới trống SHR(t−1)", int((a.cu.notna() & b.SHR_l1.isna()).sum())), ("… cả hai trống", int((a.cu.isna() & b.SHR_l1.isna()).sum())), ("có ở cả hai, bảng mới cho vào mẫu", int((b.vao_mau == 1).sum())), *[(f"có ở cả hai, bảng mới loại vì: {l}", int(n)) for l, n in b[b.vao_mau == 0].ly_do_loai.value_counts().items()],
             ("chỉ có ở bảng cũ (không phải ngân hàng thương mại ở t hay t−1, trụ sở ngoài 48 bang, hoặc không có báo cáo cuối năm t)", len(chi_cu)), ("chỉ có ở bảng mới, trong các năm của bảng cũ", len(nam_moi.difference(o.index))), ("     trong đó bảng mới cho vào mẫu", int((moi.loc[nam_moi.difference(o.index)].vao_mau == 1).sum()))]
        R += [(ten, *x) for x in D]; t = pd.DataFrame(dict(nam=c.get_level_values(1), co=co.to_numpy(), k=k.to_numpy())).groupby("nam").agg(ca_hai=("co", "sum"), trung=("k", "sum")).reset_index(); theo_nam.append(t.assign(bang=ten))
    R.append(("bảng mới", "dòng không so được vì trống hoặc trùng mã rssdid", int(len(B) - len(moi)))); return pd.DataFrame(R, columns=["bang", "muc", "so_dong"]).astype({"so_dong": "Int64"}), (pd.concat(theo_nam, ignore_index=True) if theo_nam else pd.DataFrame(columns=["nam", "ca_hai", "trung", "bang"]))


def khong_ghep(B, P):
    """Phép 4. Tỷ phần tiền gửi không ghép được với hạt có nhiệt và mưa, tính trước khi chuẩn hoá. Tính trên mọi dòng có tiền gửi, và riêng trên mẫu cuối."""
    x = P.assign(bang=B.hq_state, mat=P.tp_khong_ghep * P.tien_gui); x = x[x.tien_gui > 0]; R = []
    for cot in ("year", "bang"):
        for k, v in x.groupby(cot):
            m = v[v.vao_mau == 1]; tt = lambda q: 100 * q.mat.sum() / q.tien_gui.sum() if len(q) else np.nan
            R.append((("năm" if cot == "year" else "bang trụ sở"), k, len(v), tt(v), 100 * v.tien_ct.sum() / v.tien_gui.sum(), 100 * v.tien_ngoai_48.sum() / v.tien_gui.sum(), len(m), tt(m), int((m.tp_khong_ghep > .05).sum()), int((m.tp_khong_ghep > .5).sum()), m.tp_khong_ghep.max() * 100 if len(m) else np.nan))
    return pd.DataFrame(R, columns=["theo", "gia_tri", "dong", "khong_ghep_pt", "o_connecticut_pt", "ngoai_48_bang_pt", "dong_mau", "mau_khong_ghep_pt", "mau_dong_mat_tren_5pt", "mau_dong_mat_tren_50pt", "mau_mat_nhieu_nhat_pt"])


def usda(B, P, CS, DB):
    """Phép 5. Tiền gửi của mẫu (năm đầu mỗi ngân hàng) nằm ở hạt có trạng thái USDA nào."""
    s = B[B.vao_mau == 1].sort_values(["cert", "year"]).drop_duplicates("cert"); m = DB.assign(year=DB.nam_sod + 1).merge(s[["cert", "year"]], on=["cert", "year"]); m["w"] = m.tien / m.groupby("cert").tien.transform("sum"); m["tt"] = m.fips.map(CS.set_index("fips").trang_thai).fillna("hạt ngoài bảng nhiệt")
    R = [("tỷ phần tiền gửi, trung bình các ngân hàng, %", k, 100 * v / len(s)) for k, v in m.groupby("tt").w.sum().sort_values(ascending=False).items()]; D = B[B.vao_mau == 1]; pc = P.loc[D.index]
    for ten, a in (("tỷ trọng chính (C0)", D.C0_chac), ("bản để so, có chia nhóm gộp (C0_gop)", pc.C0_gop_chac), ("hai đầu, mọi hạt biết cả ngô và đậu tương (C0_thap, C0_cao)", pc.C0_hai_dau_chac)): R += [(ten, "ngân hàng–năm có ít nhất một phần tiền gửi ở hạt có số", int((a > 0).sum())), (ten, "ngân hàng–năm có từ 50% tiền gửi ở hạt có số", int((a >= .5).sum())), (ten, "ngân hàng–năm không có hạt nào có số", int((~(a > 0)).sum()))]
    x = B.assign(gop=P.C0_gop, thap=P.C0_thap, cao=P.C0_cao).loc[s.index]
    for ten, a, b in (("C0_gop − C0", x.gop, x.C0), ("C0_cao − C0_thap", x.cao, x.thap)): v = (a - b).dropna(); R += [("chênh giữa hai cách, trung bình các ngân hàng có cả hai", ten, v.mean()), ("chênh giữa hai cách, trị tuyệt đối, phân vị 95", ten, v.abs().quantile(.95))]
    return pd.DataFrame(R, columns=["nhom", "muc", "gia_tri"])


def quan_tinh_vay(B):
    """Phép 6, phần chỉ để biết: tương quan giữa ΔSHR của t và t−1 trong mẫu, sau khi trừ trung bình ngân hàng và trung bình vùng × năm (trừ xen kẽ tới khi ổn định)."""
    s = B[(B.vao_mau == 1)][["cert", "year", "division", "DSHR"]].copy(); g1, g2 = pd.factorize(s.cert)[0], pd.factorize(s.division + s.year.astype(str))[0]; v = s.DSHR.to_numpy(float).copy()
    for _ in range(200):
        c = v.copy()
        for g in (g1, g2): v -= (np.bincount(g, v) / np.bincount(g))[g]
        if np.abs(v - c).max() < 1e-10: break
    k = pd.Series(v, index=pd.MultiIndex.from_frame(s[["cert", "year"]])); tr = k.reindex(pd.MultiIndex.from_arrays([s.cert, s.year - 1])).to_numpy(); ok = ~np.isnan(tr); return float(np.corrcoef(v[ok], tr[ok])[0, 1]) if ok.sum() > 2 else np.nan, int(ok.sum())


def bien_co(d, B, P):
    """Phép 7. Ngân hàng mới, sáp nhập, đứt năm, đổi hạt, đổi lớp, biến mất."""
    x = P.assign(m=P.vao_mau == 1); C = ["ngan_hang_moi", "du_no_tang_tren_30", "du_no_giam_tren_30", "dut_nam", "doi_hat_tru_so", "doi_lop"]; T = x.groupby("year")[C].sum().add_prefix("moi_dong__").join(x[x.m].groupby("year")[C].sum().add_prefix("mau__"))
    cd = d[(d.tm == 1) & (d.cb == 1) & d.bang.isin(CHU48)]; co = set(zip(d.cert, d.nam)); T["cong_dong_t1_khong_con_bao_cao_t"] = [sum((c, y) not in co for c in cd.cert[cd.nam == y - 1]) for y in T.index]; T["cong_dong_t1"] = [int((cd.nam == y - 1).sum()) for y in T.index]; return T.fillna(0).astype(int).rename_axis("nam").reset_index()


def connecticut(B, P):
    s = P.assign(ld=B.ly_do_loai); ca = (s.ct_tru_so == 1) | (s.ct_tien_gui == 1); f = lambda k: (int(k.sum()), int(s.cert[k].nunique()))
    return pd.DataFrame([("trụ sở ở Connecticut", *f(s.ct_tru_so == 1)), ("chỉ có chi nhánh ở Connecticut", *f((s.ct_tru_so == 0) & (s.ct_tien_gui == 1))), ("bị loại vì đúng lý do Connecticut (qua được các lý do xét trước)", *f(s.ld == "Connecticut")), ("… trong đó chỉ có chi nhánh", *f((s.ld == "Connecticut") & (s.ct_tru_so == 0)))], columns=["muc", "dong", "ngan_hang"])


def luat_bang(B, W, H, G):
    """Các luật bảng phải giữ. Sai một luật là dừng, không ghi ra thư mục kết quả."""
    s = B[B.vao_mau == 1]; w = np.asarray(W.sum(1)).ravel(); m = B.vao_mau.to_numpy() == 1; gan = lambda a, b: bool(np.allclose(a.to_numpy(float), b.to_numpy(float), rtol=1e-9, atol=1e-9, equal_nan=True)); q = B.set_index(["cert", "year"]); tr = q.reindex(pd.MultiIndex.from_arrays([B.cert, B.year - 1])); co = tr.A.notna().to_numpy() & B.A_l1.notna().to_numpy()
    dau = B[B.nen_nam_cuoi == B.year - 2]; co3 = dau.FS_t4_t2.notna()
    L = [("không trùng khoá ngân hàng–năm", not B.duplicated(["cert", "year"]).any()), ("đúng các cột cố định", list(B) == COT_BANG), ("đủ 30 năm 1995–2024, không năm nào khác", set(B.year) == set(NAM)), ("W khớp số dòng và số hạt", W.shape == (len(B), len(H)) and G["G"].shape == G["N30"].shape == G["mua_z"].shape == (len(H), len(NAM_G))), ("trọng số không âm; tổng bằng 1 ở mọi dòng trong mẫu, bằng 0 hoặc 1 ở dòng khác", W.nnz == 0 or bool((W.data >= 0).all() and np.allclose(w[m], 1) and np.all(np.isclose(w, 1) | (w == 0)))),
         ("mẫu: ba báo cáo nền liền nhau, đều trước năm t−1, không sớm hơn 1991", bool((s.nen_nam_cuoi < s.year - 1).all() and (s.nen_nam_cuoi - s.nen_nam_dau == SO_BC_NEN - 1).all() and (s.nen_nam_dau >= NEN_CHINH).all())), ("mẫu: cờ cộng đồng ở t−1 bằng 1", bool((s.cb_l1 == 1).all())), ("mẫu: không có Connecticut", bool((s.hq_state != "CT").all() and not s.hq_fips.str.startswith("09").any())),
         ("mẫu: đủ mọi biến cần cho hồi quy chính", not s[["SHR", "SHR_l1", "DSHR", "A", "A_l1", "TL", "TL_l1", "FS", "z_quy_mo", "z_thanh_khoan", "z_vi_do", "mua_z", "mua_z2", "NPL_tong", "NCO"]].isna().any().any()), ("dòng trong mẫu không có lý do loại, dòng ngoài mẫu có đúng một", bool(((B.ly_do_loai == "") == (B.vao_mau == 1)).all() and B.ly_do_loai.isin([*LY_DO, ""]).all())),
         ("A + O = TL", gan((B.A + B.O), B.TL.where(B.A.notna()))), ("ΔSHR = SHR − SHR(t−1)", gan(B.DSHR, B.SHR - B.SHR_l1)), ("Δlog(A/O) = ΔlogA − ΔlogO", gan(B.DLR, B.DLA - B.DLO)), ("số trễ bằng đúng số của dòng năm trước", bool(np.array_equal(tr.A.to_numpy()[co], B.A_l1.to_numpy()[co]))), ("ở năm đầu tiên được vào mẫu, tỷ trọng ba năm gần bằng đúng tỷ trọng nền", bool(co3.all()) and gan(dau.FS, dau.FS_t4_t2)),
         ("FS trong 0–1, tỷ trọng trong 0–100", bool(B.FS.dropna().between(0, 1).all() and B.FS_t4_t2.dropna().between(0, 1).all() and B.SHR.dropna().between(0, 100).all())), ("C0 trong 0–1, chỉ có khi tỷ phần tiền gửi có số > 0", bool(B.C0.dropna().between(0, 1 + 1e-9).all() and (B.C0.notna() == (B.C0_chac > 0)).all())), ("mỗi ngân hàng một bộ biến nền", bool((B.groupby("cert")[["FS", "z_quy_mo", "z_thanh_khoan", "z_vi_do", "z_von", "FS_9294", "C0"]].nunique() <= 1).all().all()))]
    T = pd.DataFrame(L, columns=["luat", "dat"]); hong = T[~T.dat].luat.tolist()
    if hong: ghi_csv(T, kiem("luat_bang.csv")); dung(f"bảng phạm luật: {hong}")
    return T


def cac_mau(B, NL):
    """Số dòng của từng mẫu mà r16 dùng, và nền đo lại. NL: [(năm đầu, mốc nền, bảng nền)]."""
    s = B[B.vao_mau == 1]; hai = set(s.cert[s.year < NUA_SAU]) & set(s.cert[s.year >= NUA_SAU]); h = s[s.cert.isin(hai)]; R = [("cả mẫu", s), (f"nửa đầu {NAM[0]}–{NUA_SAU - 1}", s[s.year < NUA_SAU]), (f"nửa sau {NUA_SAU}–{NAM[-1]}, nền chính", s[s.year >= NUA_SAU]), ("mức chênh hai nửa: chỉ ngân hàng có ở cả hai nửa, nền chính", h)]
    for tu, moc, N in NL:
        n = N.set_index("cert"); q = s[(s.year >= tu) & (s.year >= s.cert.map(n.vao_tu))]; R.append((f"{tu}–{NAM[-1]}, nền đo lại từ {moc}", q))
        if (q.cert.map(n.nen_nam_cuoi) >= q.year - 1).any() or not (N.vao_tu >= np.maximum(tu, N.nen_nam_cuoi + 2)).all(): dung(f"nền đo lại từ {moc} phạm quy tắc 'trước năm t−1'")
    return pd.DataFrame([(k, len(v), v.cert.nunique(), int(v.year.min()) if len(v) else None, int(v.year.max()) if len(v) else None) for k, v in R], columns=["mau", "dong", "ngan_hang", "nam_dau", "nam_cuoi"])


def nen_cu_dan(B, P, d):
    """Tương quan thứ hạng (Spearman) giữa tỷ trọng nông nghiệp nền và tỷ trọng ở năm t−2, từng năm, trong mẫu. Cho biết nền đã cũ tới đâu. Riêng nhóm có nền đúng 1991–1993: tuổi của nền tăng đều một năm mỗi năm."""
    v = d.assign(s=100 * d.A / d.TL.where(d.TL > 0)).set_index(["cert", "nam"]).s; s = B[B.vao_mau == 1][["cert", "year", "FS", "nen_nam_dau"]].copy(); s["t2"] = v.reindex(pd.MultiIndex.from_arrays([s.cert, s.year - 2])).to_numpy(); s = s[s.t2.notna()]; tq = lambda q: q.FS.rank().corr(q.t2.rank()) if len(q) > 2 else np.nan
    return pd.DataFrame([(y, len(q), tq(q), int((q.nen_nam_dau == NEN_CHINH).sum()), tq(q[q.nen_nam_dau == NEN_CHINH])) for y, q in s.groupby("year")], columns=["nam", "ngan_hang", "tuong_quan_hang", "ngan_hang_nen_9193", "tuong_quan_hang_nen_9193"])


def mat_o_nam_t(B, d, NN, W0, H, co_hat):
    """Ngân hàng đủ điều kiện theo thông tin năm t−1 mà không có dòng trong mẫu, vì năm t không có số. Không tránh được, phải in ra."""
    x = hang_so.xet_t1(d, NN[NN.moc == NEN_CHINH].assign(vi_do=lambda q: q.hq_nen.map(H.set_index("fips").vi_do)), W0, co_hat, list(NAM)); k = pd.MultiIndex.from_frame(x); b = d.set_index(["cert", "nam"]); x["bc"] = k.isin(b.index); m = B.set_index(["cert", "year"]).vao_mau; x["mau"] = m.reindex(k).fillna(0).to_numpy() == 1
    x["trong"] = x.bc & ~x.mau; T = x.groupby("year").agg(du_dieu_kien_t1=("cert", "size"), khong_con_bao_cao_t=("bc", lambda v: int((~v).sum())), co_bao_cao_nhung_thieu_so_t=("trong", "sum"), vao_mau=("mau", "sum")).astype(int); T.loc["cả kỳ"] = T.sum()
    if not (T.du_dieu_kien_t1 == T.khong_con_bao_cao_t + T.co_bao_cao_nhung_thieu_so_t + T.vao_mau).all() or T.vao_mau["cả kỳ"] != int(B.vao_mau.sum()): dung("bảng 'mất ở năm t' không khớp mẫu")
    return T.rename_axis("nam").reset_index()


def lam():
    X = ro_ri.doc(); R, da = ro_ri.kiem(X); ghi_csv(pd.DataFrame([(k, t, "không áp dụng" if a is None else "ĐẠT" if a else "HỎNG", g) for k, t, a, g in R], columns=["dong", "phep", "ket_qua", "ghi_chu"]), kiem("ro_ri.csv")); hong = [f"dòng {k}: {t}" for k, t, a, _ in R if a is False]
    if hong: [noi(f"  HỎNG {h}") for h in hong]; dung(f"bảng kiểm rò rỉ HỎNG {len(hong)} chỗ. Không ghi kết quả nào. Xem {kiem('ro_ri.csv')}")
    noi(f"  bảng kiểm rò rỉ: {sum(a is True for _, _, a, _ in R)} phép, ĐẠT hết"); ra = tam() / "ra"; ghi_json(ro_ri.hang_so_json(X, da, R), ra / "hang_so.json")
    B, P, W, H, G, d, CS, DB = (X[k] for k in ("B", "P", "W", "H", "G30", "d", "CS", "W0")); co_hat = set(H.fips[np.isfinite(G["G"]).all(1) & np.isfinite(G["mua_mm"]).all(1)])
    ghi_csv(luat_bang(B, W, H, G), kiem("luat_bang.csv")); ghi_csv(pheu(B, pd.read_csv(kiem("pheu_dau.csv"))), kiem("1_pheu.csv")); ghi_csv(mat_o_nam_t(B, d, X["nen"], DB, H, co_hat), kiem("1_mat_o_nam_t.csv")); ghi_csv(dut_gay(d, B), kiem("2_dut_gay.csv")); ghi_csv(so_0_no_xau_nn(B, P), kiem("2_so_0_no_xau_nn.csv")); a, b = bang_cu(B); ghi_csv(a, kiem("3_bang_cu.csv")); ghi_csv(b, kiem("3_bang_cu_theo_nam.csv")); ghi_csv(khong_ghep(B, P), kiem("4_khong_ghep.csv")); ghi_csv(usda(B, P, CS, DB), kiem("5_usda.csv"))
    r, n = quan_tinh_vay(B); ghi_json(dict(r=r, so_cap=n), kiem("6_quan_tinh_vay.json")); ghi_csv(bien_co(d, B, P), kiem("7_bien_co.csv")); ghi_csv(connecticut(B, P), kiem("connecticut.csv")); ghi_csv(cac_mau(B, [(TU_2001, NEN_2001, X["N01"]), (NUA_SAU, NEN_NUA_SAU, X["N06"])]), kiem("cac_mau.csv")); ghi_csv(nen_cu_dan(B, P, d), kiem("nen_cu_dan.csv"))
    s = B[B.vao_mau == 1]; DC = ("log_ts_l1", "thanh_khoan_l1", "du_no_ts_l1", "von_l1", "FS_t4_t2", "von_nen"); ghi_csv(pd.DataFrame([(c, int(s[c].isna().sum()), int(s.cert[s[c].isna()].nunique())) for c in DC], columns=["bien", "dong_trong_trong_mau", "ngan_hang"]), kiem("trong_o_doi_chung.csv")); noi("  bảng giữ đủ mọi luật; đã ghi các phép kiểm")


RA_KIEM = ["ro_ri.csv", "luat_bang.csv", "1_pheu.csv", "1_mat_o_nam_t.csv", "2_dut_gay.csv", "2_so_0_no_xau_nn.csv", "3_bang_cu.csv", "3_bang_cu_theo_nam.csv", "4_khong_ghep.csv", "5_usda.csv", "6_quan_tinh_vay.json", "7_bien_co.csv", "connecticut.csv", "cac_mau.csv", "nen_cu_dan.csv", "trong_o_doi_chung.csv"]
if __name__ == "__main__": buoc("7_kiem", ["ra/hang_so.json", *[f"kiem/{t}" for t in RA_KIEM]], lam)
