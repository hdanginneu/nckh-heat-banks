"""6_bang.py — ghép mọi thứ thành bảng ngân hàng × năm nóng t, 1995–2024 -> ra/ (danh sách TEP_RA và TEP_THEM trong chung.py).

Một dòng: tổ chức có báo cáo cuối năm t, là ngân hàng thương mại ở t HOẶC ở t−1, trụ sở ở 48 bang hoặc DC. Dòng bị loại vẫn nằm trong bảng, với đúng một lý do (danh sách LY_DO trong chung.py, xét theo thứ tự).
Mọi thứ dùng để chọn mẫu đo TRƯỚC năm nóng t: lớp, cờ cộng đồng, trụ sở ở báo cáo 31/12 năm t−1; tiền gửi ở 30/6 năm t−1; nền trước năm t−1. Hai lý do cần số của năm t (thiếu vay, dư nợ không dương) chỉ vì không có kết quả thì không có gì để đo; số dòng mất vì năm t đếm riêng ở 7_kiem.py.
Trụ sở, bang, vùng: theo báo cáo t−1; ngân hàng không có báo cáo t−1 thì theo báo cáo t (những dòng này đều bị loại).
Biến kiểm soát đo ở t−1 (log tài sản, thanh khoản, dư nợ/tài sản, vốn) chỉ dành cho bản đối chứng, nên thiếu chúng KHÔNG làm mất dòng.
Hằng số chuẩn hoá và số độ–ngày của +1°C lấy từ "nhóm gốc" (hang_so.py): với bản chính chỉ dùng thông tin tới 31/12/1994.
Vay nông nghiệp của năm 2025 để ngoài: để trống ở muc_nam.parquet, nằm riêng ở de_danh_2025.parquet.
Không cắt đuôi biến nào ở đây: r16 làm việc đó và nói rõ."""
import scipy.sparse as sp
import hang_so
from chung import *

pos = lambda x: x.where(x > 0)


def dung_dong(d, nam=NAM):
    """d: nh.parquet. Trả bảng dòng với số của t và của đúng năm t−1 (không phải báo cáo trước đó gần nhất)."""
    a = d[d.nam.isin(nam)].copy(); b = d.assign(nam=d.nam + 1).set_index(["cert", "nam"]); b.columns = [f"{c}_l1" for c in b.columns]
    x = a.join(b, on=["cert", "nam"]); co = x.tm_l1.notna(); x["co_l1"] = co
    for c in ("bang", "fips", "fips_goc"): x[f"{c}_hq"] = x[f"{c}_l1"].where(co, x[c])
    x["la_tm"] = (x.tm == 1) | (x.tm_l1 == 1); x["trong_48"] = x.bang_hq.isin(CHU48)
    pheu = x.groupby("nam").agg(moi_to_chuc=("cert", "size"), khong_phai_nhtm=("la_tm", lambda s: int((~s).sum()))); pheu["nhtm_ngoai_48_bang_va_DC"] = (x.la_tm & ~x.trong_48).groupby(x.nam).sum()
    return x[x.la_tm & x.trong_48].sort_values(["cert", "nam"]).reset_index(drop=True), pheu


def ghep_dia_ban(x, W0, hat, co_khi_hau):
    """Trọng số tiền gửi. W0: dia_ban.parquet. Ghi phần không ghép được TRƯỚC, rồi mới chia lại cho tổng phần ghép được. Trả (ma trận dòng × hạt đã chuẩn hoá, bảng phụ, trọng số thô)."""
    m = W0.assign(nam=W0.nam_sod + 1).merge(x[["cert", "nam"]].assign(dong=np.arange(len(x))), on=["cert", "nam"], how="inner"); ci = pd.Series(np.arange(len(hat)), index=hat).reindex(m.fips).to_numpy(); m["cot"] = ci
    m["ghep"] = m.cot.notna() & np.append(co_khi_hau, False)[np.where(np.isnan(ci), len(hat), ci).astype(int)]; n = len(x); gop = lambda dk: np.bincount(m.dong[dk], m.tien[dk], n)
    P = pd.DataFrame(dict(tien_gui=gop(m.tien > 0), tien_ghep=gop(m.ghep), tien_ct=gop(m.fips_goc.str[:2] == "09"), tien_ngoai_48=gop(~m.fips_goc.str[:2].isin(FIPS48)))); P["so_hat"] = np.bincount(m.dong, minlength=n); P["tp_khong_ghep"] = 1 - P.tien_ghep / P.tien_gui.where(P.tien_gui > 0)
    g = m[m.ghep]; W = sp.csr_matrix((g.tien.to_numpy(float) / P.tien_ghep.to_numpy()[g.dong], (g.dong.to_numpy(), g.cot.to_numpy(int))), shape=(n, len(hat))); W.sum_duplicates(); W.sort_indices(); m["w_tho"] = m.tien / P.tien_gui.to_numpy()[m.dong]; return W, P, m


def nhan(W, M, nam):
    """Σ_hạt w(dòng, hạt) × M(hạt, năm của dòng). M: hạt × năm 1981–2025."""
    y = np.asarray(nam) - NAM_G[0]; r = np.empty(W.shape[0])
    for t in np.unique(y): i = np.flatnonzero(y == t); r[i] = W[i] @ M[:, t]
    return r


def ngo_dau_nh(m, dong, C):
    """Ngô–đậu tương của ngân hàng theo trọng số tiền gửi THÔ của các dòng đã chọn: (trung bình ở các hạt có số, tỷ phần tiền gửi ở các hạt có số)."""
    q = m[m.dong.isin(dong)]; v = C.reindex(q.fips).to_numpy(float); co = ~np.isnan(v); w = q.w_tho.to_numpy(); g = q.dong.to_numpy(); n = m.dong.max() + 1
    ch, tu = np.bincount(g[co], w[co], n), np.bincount(g[co], w[co] * v[co], n); r = pd.DataFrame(dict(dong=dong)); ch, tu = ch[r.dong], tu[r.dong]; r["C0"] = np.divide(tu, ch, out=np.full(len(r), np.nan), where=ch > 0); r["C0_chac"] = np.minimum(ch, 1.); return r


COT_N = ["FS", "quy_mo_nen", "thanh_khoan_nen", "nen_nam_dau", "nen_nam_cuoi", "hq_nen", "A_nen", "von_nen", "vi_do"]


def nen_do_lai(moc, tu, NN, d, W0, co_hat, B, m, CS, hau_to):
    """Biến nền đo lại cho một mẫu bắt đầu ở năm `tu`: cùng hàm, cùng quy tắc "trước năm t−1", hằng số chuẩn hoá từ nhóm gốc của chính mốc đó, ngô–đậu tương của đúng ba năm nền."""
    N = NN[NN.moc == moc].reset_index(drop=True); N["vao_tu"] = np.maximum(tu, N.nen_nam_cuoi + 2); q = B[(B.vao_mau == 1) & (B.year >= tu)].merge(N[["cert", "vao_tu"]], on="cert"); q = q[q.year >= q.vao_tu]; goc = hang_so.nhom_goc(d, N, W0, co_hat, moc)
    if len(goc) < 2: dung(f"nhóm gốc của nền {moc}–{moc + 2} chỉ có {len(goc)} ngân hàng")
    hs = hang_so.chuan(N, N.cert.isin(goc)); hang_so.ap(N, hs); ii = pd.Series(B.index, index=pd.MultiIndex.from_frame(B[["cert", "year"]])); dau = q.sort_values(["cert", "year"]).drop_duplicates("cert"); i = ii.reindex(pd.MultiIndex.from_frame(dau[["cert", "year"]])).to_numpy()
    r = ngo_dau_nh(m, i, CS[f"C{hau_to}"]) if len(i) else pd.DataFrame(dict(C0=[], C0_chac=[])); N["C0"], N["C0_chac"] = N.cert.map(dict(zip(dau.cert, r.C0))), N.cert.map(dict(zip(dau.cert, r.C0_chac))); return N[COT_NUA], goc, hs


def dung_bang(d, nam, NN, W0, K, H, co, T3):
    """Bảng của các năm nóng `nam`, tới bước chọn mẫu. Trả (bảng, dòng gốc, W, bảng phụ, tiền gửi từng hạt, bảng đếm, hàm gán thời tiết của hạt cho dòng, cờ Connecticut)."""
    hat = H.fips.to_numpy(); x, pheu = dung_dong(d, nam); W, P, m = ghep_dia_ban(x, W0, hat, co); co_w = P.tien_ghep > 0
    B = pd.DataFrame(dict(cert=x.cert, rssdid=x.rssdid, year=x.nam, hq_state=x.bang_hq, hq_fips=x.fips_hq, division=x.bang_hq.map(VUNG), cb_l1=x.cb_l1))
    for c in ("A", "O", "TL"): B[c], B[f"{c}_l1"] = x[c].astype(float), x[f"{c}_l1"].astype(float)
    B["SHR"], B["SHR_l1"] = 100 * B.A / pos(B.TL), 100 * B.A_l1 / pos(B.TL_l1); B["DSHR"] = B.SHR - B.SHR_l1; lg = lambda c: 100 * (np.log(pos(B[c])) - np.log(pos(B[f"{c}_l1"]))); B["DLA"], B["DLO"] = lg("A"), lg("O"); B["DLR"] = B.DLA - B.DLO
    a0, a1 = B.A_l1, B.A; B["trang_thai_A"] = np.select([a0.isna() | a1.isna(), (a0 == 0) & (a1 == 0), (a0 == 0) & (a1 > 0), (a0 > 0) & (a1 == 0)], ["thieu", "0-0", "0-duong", "duong-0"], "duong-duong")
    B["NPL_tong"], B["NCO"], B["NPL_nn"] = 1e4 * x.nx / pos(B.TL_l1), 1e4 * x.nco / pos(B.TL_l1), 1e4 * x.nx_nn / pos(x.LNAG_l1)
    B["log_ts_l1"], B["thanh_khoan_l1"], B["du_no_ts_l1"], B["von_l1"] = np.log(pos(x.ts_l1)), x.tien_ck_l1 / pos(x.ts_l1), x.TL_l1 / pos(x.ts_l1), x.von_l1 / pos(x.ts_l1)
    B = B.join(NN[NN.moc == NEN_CHINH].set_index("cert")[COT_N], on="cert"); B["FS_9294"] = B.cert.map(NN[NN.moc == NEN_SO].set_index("cert").FS); B["FS_t4_t2"] = T3.set_index(["cert", "nam"]).FS_t4_t2.reindex(pd.MultiIndex.from_frame(B[["cert", "year"]])).to_numpy()
    tb = lambda M: np.where(co_w, nhan(W, M, B.year), np.nan); B["mua_z"], B["mua_z2"] = tb(K["mua_z"]), tb(K["mua_z"] ** 2)                 # trung bình của bình phương ở từng hạt, vì mưa lệch gây hại ở từng hạt
    ct_ts, ct_tg = (x.bang_hq == "CT") | (x.fips_goc_hq.str[:2] == "09"), P.tien_ct > 0
    DK = [~x.co_l1, x.tm_l1 != 1, x.cb_l1 != 1, ct_ts | ct_tg, ~(B.nen_nam_cuoi < B.year - 1), B[["FS", "quy_mo_nen", "thanh_khoan_nen", "vi_do"]].isna().any(axis=1), ~(P.tien_gui > 0), ~co_w, B[["A", "A_l1", "TL", "TL_l1"]].isna().any(axis=1), ~((B.TL > 0) & (B.TL_l1 > 0))]
    B["ly_do_loai"] = np.select([k.to_numpy(bool) for k in DK], LY_DO, ""); B["vao_mau"] = (B.ly_do_loai == "").astype(int); return B, x, W, P, m, pheu, tb, (ct_ts, ct_tg)


def lam():
    d = pd.read_parquet(tam() / "nh.parquet"); K = dict(np.load(tam() / "khi_hau.npz")); H = pd.read_csv(tam() / "hat.csv", dtype={"fips": str}); hat = H.fips.to_numpy(); vd = H.set_index("fips").vi_do; CS = pd.read_csv(tam() / "ngo_dau_hat.csv", dtype={"fips": str}).set_index("fips"); NN = pd.read_parquet(tam() / "nen.parquet"); W0 = pd.read_parquet(tam() / "dia_ban.parquet"); L = lan_chay()
    NN["vi_do"] = NN.hq_nen.map(vd); mz = K["mua_z"]; co = np.isfinite(K["G"]).all(1) & np.isfinite(K["mua_mm"]).all(1); co_hat = set(hat[co]); B, x, W, P, m, pheu, tb, (ct_ts, ct_tg) = dung_bang(d, NAM, NN, W0, K, H, co, pd.read_parquet(tam() / "tre3.parquet")); s = B.vao_mau == 1
    if not s.any(): dung("không còn dòng nào trong mẫu")
    # hằng số từ nhóm gốc 1991–1993, áp nguyên cho mọi ngân hàng
    n1 = NN[NN.moc == NEN_CHINH].set_index("cert", drop=False).rename_axis(None); goc = hang_so.nhom_goc(d, n1, W0, co_hat, NEN_CHINH)
    if len(goc) < 2 or not n1.A_nen.loc[goc].sum() > 0: dung(f"nhóm gốc 1991–1993 chỉ có {len(goc)} ngân hàng, hoặc không ngân hàng nào cho vay nông nghiệp")
    HS = {NEN_CHINH: hang_so.chuan(n1, goc)}; hang_so.ap(B, HS[NEN_CHINH]); GOC = {NEN_CHINH: goc}
    # ngô–đậu tương ở năm đầu của ngân hàng trong mẫu
    dau = B[s].sort_values(["cert", "year"]).drop_duplicates("cert"); r = ngo_dau_nh(m, dau.index.to_numpy(), CS.C); r2 = ngo_dau_nh(m, dau.index.to_numpy(), CS.C_gop); k = B.cert.loc[r.dong].to_numpy(); B["C0"], B["C0_chac"] = B.cert.map(dict(zip(k, r.C0))), B.cert.map(dict(zip(k, r.C0_chac)))
    P["C0_gop"], P["C0_gop_chac"] = B.cert.map(dict(zip(k, r2.C0))), B.cert.map(dict(zip(k, r2.C0_chac))); r3, r4 = (ngo_dau_nh(m, dau.index.to_numpy(), CS[c]) for c in ("C_thap", "C_cao"))      # hai đầu: mọi hạt biết cả ngô và đậu tương, kể cả hạt bị bỏ vì cây khác bị giấu quá nhiều
    P["C0_thap"], P["C0_cao"], P["C0_hai_dau_chac"] = (B.cert.map(dict(zip(k, v))) for v in (r3.C0, r4.C0, r4.C0_chac))
    # nền đo lại: mẫu từ 2001 và nửa sau
    NL = {}
    for moc, tu, hau in ((NEN_2001, TU_2001, "_9799"), (NEN_NUA_SAU, NUA_SAU, "_0608")): NL[moc], GOC[moc], HS[moc] = nen_do_lai(moc, tu, NN, d, W0, co_hat, B, m, CS, hau)
    # ý nghĩa của +1°C, và năm nóng phân vị 90: chỉ 1981–1994
    Wg = hang_so.trong_so(W0, goc, NAM_SOD[0], hat[co]); DV, nam_dv = hang_so.don_vi({k: (v[co] if v.ndim == 2 else v) for k, v in K.items()}, Wg, n1.A_nen.loc[goc].to_numpy(float)); g, n = DV["do_ngay"], DV["ngay_gt30"]
    ten = dict(moi_ngan_hang_nhu_nhau="mỗi ngân hàng nặng như nhau", moi_hat_nhu_nhau="mỗi hạt nặng như nhau", nam_thap_nhat="năm thấp nhất", nam_cao_nhat="năm cao nhất")
    DV = dict(do_ngay_1C=g["u"], ngay_gt30_1C=n["u"], nam_dau=nam_dv[0], nam_cuoi=nam_dv[-1], so_ngan_hang=len(goc), don_vi=dict(do_ngay_1C="độ–ngày Tmax trên 29°C, tháng 4–9", ngay_gt30_1C="ngày có Tmax trên 30°C, cả năm"),
        cach_tinh="Với từng hạt và từng năm 1981–1994: cộng 1°C vào Tmax của mọi ngày (tháng 4–9 với độ–ngày, cả năm với số ngày trên 30°C), tính lại, trừ số ban đầu. Gán cho ngân hàng bằng tiền gửi 30/6/1994. Trung bình các ngân hàng của nhóm gốc (đủ điều kiện vào mẫu 1995 theo thông tin tới 31/12/1994, nền 1991–1993), trọng số là vay nông nghiệp bình quân 1991–1993, rồi trung bình 14 năm.",
        de_so={k: dict(do_ngay_1C=g[k], ngay_gt30_1C=n[k]) for k in ten}, nam_nong_p90=dict(cach_tinh="phân vị 90 của độ lệch so với mức thường 1981–1994, trên ngân hàng × năm 1981–1994 của nhóm gốc, cùng trọng số; chỉ in cạnh", do_ngay=g["p90"], ngay_gt30=n["p90"], do_ngay_tinh_theo_1C=g["p90"] / g["u"]), ma_lan_chay=L["ma"], du_lieu_gia=L["du_lieu_gia"])
    # bảng phụ và số tuyệt đối của mọi năm
    nam_co = d.groupby("cert").nam; dau_bc = nam_co.min(); truoc = d.sort_values(["cert", "nam"]).assign(tr=lambda q: q.groupby("cert").nam.shift()).set_index(["cert", "nam"]).tr; kho = pd.MultiIndex.from_frame(B[["cert", "year"]]); tr = truoc.reindex(kho).to_numpy(); R = B.TL / pos(B.TL_l1); hai = set(B.cert[s & (B.year < NUA_SAU)]) & set(B.cert[s & (B.year >= NUA_SAU)])
    PH = pd.concat([B[["cert", "year", "vao_mau"]], P.drop(columns=["tien_ghep"])], axis=1).assign(ct_tru_so=ct_ts.astype(int), ct_tien_gui=ct_tg.astype(int), nhom_goc=B.cert.isin(goc).astype(int), ca_hai_nua=B.cert.isin(hai).astype(int), mua_sd=tb(K["mua_sd"]), mua_sd2=tb(K["mua_sd"] ** 2), bo_cot_nn=x.bo_cot_nn.fillna(""), tp_sxnn_l1=x.LNAG_l1 / pos(x.TL_l1), ngan_hang_moi=(B.cert.map(dau_bc) > NEN_CHINH).astype(int), nam_bao_cao_dau=B.cert.map(dau_bc), dut_nam=(~np.isnan(tr) & (tr < B.year - 1)).astype(int), du_no_tang_tren_30=(R > 1.3).astype(int), du_no_giam_tren_30=(R < .7).astype(int),
        doi_hat_tru_so=((x.fips != x.fips_l1) & x.co_l1).astype(int), doi_lop=((x.lop != x.lop_l1) & x.co_l1).astype(int))
    MN = d[(d.tm == 1) | d.cert.isin(B.cert)].rename(columns=dict(nam="year", nx="no_xau", nco="xoa_no_rong", nx_nn="no_xau_nn", ts="tai_san", tien_ck="tien_va_chung_khoan", lop="lop_fdic", tm="thuong_mai", cb="cb"))[["cert", "year", "bang", "fips", "lop_fdic", "thuong_mai", "cb", "tai_san", "TL", "LNAG", "LNREAG", "A", "O", "no_xau", "no_xau_nn", "xoa_no_rong", "tien_va_chung_khoan", "von"]].reset_index(drop=True)
    VN = ["LNAG", "LNREAG", "A", "O"]; g25 = MN.year == DE_DANH; DD = MN.loc[g25, ["cert", "year", *VN]].copy(); MN[VN] = MN[VN].astype(float); MN.loc[g25, VN] = np.nan
    # ghi
    ra = tam() / "ra"; ghi_pq(B[COT_BANG], ra / "bang30.parquet"); ghi_pq(NL[NEN_2001], ra / "nen_tu_2001.parquet"); ghi_pq(NL[NEN_NUA_SAU], ra / "nen_nua_sau.parquet"); thay_tep(ra / "W30.npz", lambda q: sp.save_npz(q, W)); ghi_csv(H, ra / "hat.csv"); thay_tep(ra / "G30.npz", lambda q: np.savez(q, G=K["G"], N30=K["N30"], nam=K["nam"], mua_z=mz, mua_mm=K["mua_mm"])); ghi_json(DV, ra / "don_vi.json"); ghi_csv(pd.read_csv(tam() / "hang_so_hat.csv", dtype={"fips": str}), ra / "hang_so_hat.csv")
    ghi_pq(MN, ra / "muc_nam.parquet"); ghi_pq(DD, ra / "de_danh_2025.parquet"); ghi_pq(PH, ra / "co_phu.parquet"); ghi_csv(CS.reset_index(), ra / "ngo_dau_hat.csv"); ghi_json(doc_json(tam() / "quan_tinh_nong.json"), ra / "quan_tinh_nong.json"); ghi_csv(pheu.reset_index(), kiem("pheu_dau.csv"))
    ghi_json({str(k): dict(ba_nam_nen=[k, k + SO_BC_NEN - 1], dung_thong_tin_toi_nam=k + SO_BC_NEN, so_ngan_hang=len(GOC[k]), cert=GOC[k].tolist(), hang_so={v: dict(trung_binh=a, do_lech_chuan=b) for v, (a, b) in HS[k].items()}) for k in HS}, tam() / "nhom_goc.json")
    noi(f"  bảng: {len(B):,} dòng, {B.cert.nunique():,} ngân hàng; vào mẫu {int(s.sum()):,} dòng, {B[s].cert.nunique():,} ngân hàng; nhóm gốc {len(goc):,} ngân hàng; +1°C = {DV['do_ngay_1C']:.1f} độ–ngày, {DV['ngay_gt30_1C']:.1f} ngày trên 30°C")


if __name__ == "__main__": buoc("6_bang", [f"ra/{t}" for t in TEP_RA + TEP_THEM] + ["nhom_goc.json", "kiem/pheu_dau.csv"], lam)
