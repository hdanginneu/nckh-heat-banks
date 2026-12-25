"""ro_ri.py — bảng kiểm rò rỉ của r18, theo mục "Máy phải tự kiểm" của QUY_TAC_CHIA_DU_LIEU.md. Bước 7 chạy trước mọi phép kiểm khác; HỎNG một dòng là dừng, không có tệp nào ra thư mục kết quả.

Cách kiểm: không tin nhãn năm trong bảng. Tính LẠI từ số trung gian mà chỉ đưa vào các năm được phép, rồi so với bảng; và thay mọi số của các năm bị cấm bằng số bịa rồi tính lại, hằng số phải y nguyên.
Số thứ tự dòng 1–7 đúng như trong quy tắc. Dòng 3 (phần học, phần chấm) không áp dụng: gói này không học và không chấm.
GAI là danh sách rò rỉ cố ý gài, mỗi cái phải làm HỎNG đúng một dòng; gai_ro_ri.py dùng danh sách này trên dữ liệu giả."""
import copy, importlib
import scipy.sparse as sp
import hang_so
from chung import *

KHONG_CHAY = "phép kiểm không chạy được"; BIEN = ("FS", "quy_mo_nen", "thanh_khoan_nen", "von_nen"); DONG = {1: "biến nền đo trước năm gốc", 2: "hằng số thời tiết chỉ tới 1994, thước chính 29°C", 3: "phần học và phần chấm tách nhau", 4: "đổi số ở các năm sau thì hằng số không đổi", 5: "bỏ cột kết quả ngân hàng thì số để chọn khối không đổi", 6: "vay nông nghiệp năm 2025 không nằm trong bảng nào", 7: "gài rò rỉ thì bảng này phải báo HỎNG"}


def doc():
    """Mọi thứ cần để kiểm, đọc từ thư mục tạm của lần chạy."""
    t, ra = tam(), tam() / "ra"; pq = pd.read_parquet; cs = lambda p: pd.read_csv(p, dtype={"fips": str})
    return dict(d=pq(t / "nh.parquet"), W0=pq(t / "dia_ban.parquet"), nen=pq(t / "nen.parquet"), usda=pq(t / "usda_hat_nam.parquet"), K=dict(np.load(t / "khi_hau.npz")), goc=doc_json(t / "nhom_goc.json"), B=pq(ra / "bang30.parquet"), P=pq(ra / "co_phu.parquet"), N01=pq(ra / "nen_tu_2001.parquet"), N06=pq(ra / "nen_nua_sau.parquet"), W=sp.load_npz(ra / "W30.npz").tocsr(),
                H=cs(ra / "hat.csv"), G30=dict(np.load(ra / "G30.npz")), DV=doc_json(ra / "don_vi.json"), HH=cs(ra / "hang_so_hat.csv"), CS=cs(ra / "ngo_dau_hat.csv"), MN=pq(ra / "muc_nam.parquet"), QT=doc_json(ra / "quan_tinh_nong.json"))


def gan(a, b, n=1e-9):
    a, b = np.asarray(a, float), np.asarray(b, float); return a.shape == b.shape and bool(np.allclose(a, b, rtol=n, atol=n, equal_nan=True))


def nen_lai(X, moc, dau, vd):
    """Tính lại biến nền của từng ngân hàng CHỈ từ các báo cáo tới năm (năm gốc đầu tiên − 1). dau: {cert: năm nóng đầu tiên trong mẫu}."""
    M2 = importlib.import_module("2_nen"); d = X["d"]; q = d[d.cert.isin(dau.index)]; q = q[q.nam <= q.cert.map(dau) - 2]; r = M2.nen(q, moc, M2.trung_vi(d)).set_index("cert"); r["vi_do"] = r.hq_nen.map(vd); return r


def kiem(X):
    """[(dòng của quy tắc, phép kiểm, đạt, ghi chú)]"""
    R = []; ghi = lambda k, t, dat, m="": R.append((k, t, bool(dat), str(m))); B, G30, K = X["B"], X["G30"], X["K"]; s = B[B.vao_mau == 1]; vd = X["H"].set_index("fips").vi_do; nam = G30["nam"]; hs = np.isin(nam, list(NAM_HS)); hat = X["H"].fips.to_numpy(); co = np.isfinite(G30["G"]).all(1) & np.isfinite(G30["mua_mm"]).all(1)
    g = X["goc"][str(NEN_CHINH)]; cert = np.array(g["cert"]); nn = X["nen"][X["nen"].moc == NEN_CHINH].set_index("cert"); n0 = B.drop_duplicates("cert"); so_dv = [X["DV"]["do_ngay_1C"], X["DV"]["ngay_gt30_1C"], X["DV"]["nam_nong_p90"]["do_ngay"]]; ra_dv = lambda D: [D["do_ngay"]["u"], D["ngay_gt30"]["u"], D["do_ngay"]["p90"]]; da = dict(nam_nen=[int(nn.nen_nam_dau.loc[cert].min()), int(nn.nen_nam_cuoi.loc[cert].max())])
    dv = lambda k: hang_so.don_vi({a: (b[co] if b.ndim == 2 else b) for a, b in k.items()}, hang_so.trong_so(X["W0"], cert, NAM_SOD[0], hat[co]), nn.A_nen.loc[cert].to_numpy(float))

    def d1():
        NB = {NEN_CHINH: (n0, s.groupby("cert").year.min(), "bản chính"), NEN_2001: (X["N01"], None, "mẫu từ 2001"), NEN_NUA_SAU: (X["N06"], None, "nửa sau 2010–2024")}
        for moc, (n, dau, ten) in NB.items():
            n = n.set_index("cert"); ho = 0 if dau is not None else int((n.vao_tu < np.maximum(moc + SO_BC_NEN + 1, n.nen_nam_cuoi + 2)).sum())                # cả năm được vào mẫu ghi trong bảng cũng phải đúng
            if dau is None: q = s[s.year >= s.cert.map(n.vao_tu)]; dau = q.groupby("cert").year.min()
            n = n.loc[dau.index]; ho += int((~(n.nen_nam_cuoi < dau - 1)).sum()); r = nen_lai(X, moc, dau, vd).reindex(dau.index); sai = [c for c in (*BIEN, "vi_do", "nen_nam_dau", "nen_nam_cuoi") if not gan(n[c], r[c])]
            ghi(1, f"{ten}: năm cuối của nền nhỏ hơn năm gốc đầu tiên của từng ngân hàng", ho == 0, f"{len(dau):,} ngân hàng, {ho} phạm; nền muộn nhất {int(n.nen_nam_cuoi.max())}"); ghi(1, f"{ten}: tính lại biến nền chỉ từ báo cáo trước năm gốc thì ra đúng số trong bảng", not sai, "" if not sai else "lệch ở " + ", ".join(sai))
        v = X["d"].assign(s=lambda x: (x.A / x.TL.where(x.TL > 0)).where((x.tm == 1) & (x.ts > 0) & x.tien_ck.notna())).set_index(["cert", "nam"]).s; lay = lambda k: v.reindex(pd.MultiIndex.from_arrays([B.cert, B.year - k])).to_numpy(); ghi(1, "tỷ trọng ba năm gần chỉ gồm t−4, t−3, t−2 (không có năm gốc t−1)", gan(B.FS_t4_t2, (lay(4) + lay(3) + lay(2)) / 3))
        for moc, hau in ((NEN_CHINH, ""), (NEN_2001, "_9799"), (NEN_NUA_SAU, "_0608")):
            u = X["usda"]; u = u[(u.moc == moc)]; dung_nam = set(u.nam) == set(CUA_SO_CAY[moc]); cao, thap = u.ngo_dau_dt / u.tong_dt.where(u.tong_dt > 0), u.ngo_dau_dt / (u.tong_dt + u.giau).where(u.tong_dt > 0); ok = u.ngo.isin(["co_so", "khong"]) & u.dau.isin(["co_so", "khong"]) & (cao - thap <= CHENH_C + 1e-12) & (u.le_bang <= LE_BANG + 1e-12) & np.isfinite(u.giau); c = ((cao + thap) / 2)[ok & (u.nam <= moc + SO_BC_NEN - 1)].groupby(u.fips).mean(); ghi(1, f"ngô–đậu tương chỉ từ {moc}–{moc + 2}", dung_nam and gan(X["CS"][f"C{hau}"], X["CS"].fips.map(c)))
        m = X["W0"]; m = m[m.fips.isin(hat[co])]; t1 = m.groupby(["cert", "nam_sod"]).tien.sum(); j = pd.Series(np.arange(len(hat)), index=hat); i = pd.Series(np.arange(len(B)), index=pd.MultiIndex.from_arrays([B.cert, B.year - 1])); a = i.reindex(pd.MultiIndex.from_frame(m[["cert", "nam_sod"]])).to_numpy(); c = ~np.isnan(a)
        W = sp.csr_matrix(((m.tien / t1.reindex(pd.MultiIndex.from_frame(m[["cert", "nam_sod"]])).to_numpy()).to_numpy()[c], (a[c].astype(int), j.reindex(m.fips).to_numpy()[c])), shape=X["W"].shape); da["tre1"] = tre1 = abs(W - X["W"]).max() < 1e-9; ghi(1, "trọng số tiền gửi của năm t lấy ở 30/6 năm t−1", tre1)
        du = set(map(tuple, hang_so.xet_t1(X["d"], X["nen"][X["nen"].moc == NEN_CHINH].assign(vi_do=lambda x: x.hq_nen.map(vd)), X["W0"], set(hat[co]), list(NAM)).itertuples(index=False))); co_t = B.A.notna() & (B.TL > 0); ky = [(c, y) in du for c, y in zip(B.cert, B.year)]; ghi(1, "ai ở trong mẫu quyết bằng thông tin năm t−1; năm t chỉ có thể làm mất dòng vì không có số để đo", ((np.array(ky) & co_t) == (B.vao_mau == 1)).all())

    def d2():
        tb = G30["mua_mm"][:, hs].mean(1); da["mua"] = mua = gan(G30["mua_z"], (G30["mua_mm"] - tb[:, None]) / 100, 1e-8); ghi(2, "mưa = lệch so với trung bình 1981–1994 của hạt, đơn vị 100 mm", mua and gan(G30["mua_z"][:, hs].mean(1), 0 * tb, 1e-8)); H2 = hang_so.hat(G30["G"][:, hs], G30["N30"][:, hs], G30["mua_mm"][:, hs], nam[hs]); ghi(2, "mức thường của hạt tính lại chỉ từ 1981–1994 thì ra đúng số đã ghi", all(gan(X["HH"][c], H2[c]) for c in H2))
        g2 = hang_so.nhom_goc(X["d"][X["d"].nam <= 1994], nn.assign(vi_do=nn.hq_nen.map(vd)).reset_index(), X["W0"][X["W0"].nam_sod <= 1994], set(hat[co]), NEN_CHINH)
        cat = {k: (x[:, hs] if x.ndim == 2 else x[hs] if k == "nam" else x) for k, x in K.items()}; D, nd = dv(cat)
        ghi(2, "nhóm gốc chọn lại chỉ từ số tới 31/12/1994 thì ra đúng nhóm đã dùng", np.array_equal(cert, g2), f"{len(cert):,} ngân hàng"); da["nd"] = nd; da["don_vi"] = don_vi = gan(so_dv, ra_dv(D)) and nd == list(NAM_HS); ghi(2, "+1°C và năm nóng phân vị 90 tính lại chỉ từ 1981–1994 thì ra đúng số đã ghi", don_vi); da["chinh"] = chinh = float(K["nguong"]) == 29; ghi(2, "thước chính là 29°C", chinh, f"ngưỡng dùng khi dựng lại từ Tmax ngày: {float(K['nguong']):g}")
        z_ok = lambda n, hh: all(gan(n[z], (n[c] - hh[c]["trung_binh"]) / hh[c]["do_lech_chuan"]) for z, c in hang_so.COT_Z); nn_ = {k: x.assign(vi_do=x.hq_nen.map(vd)).set_index("cert") for k, x in X["nen"].groupby("moc")}; hz = lambda k, bo: {c: dict(trung_binh=a, do_lech_chuan=b) for c, (a, b) in hang_so.chuan(bo, np.array(X["goc"][str(k)]["cert"])).items()}
        ghi(2, "chuẩn hoá biến nền: hằng số chỉ từ nhóm gốc của mỗi bản nền, áp nguyên cho ngân hàng khác", all(z_ok(n, hz(k, nn_[k])) for k, n in ((NEN_CHINH, n0), (NEN_2001, X["N01"]), (NEN_NUA_SAU, X["N06"]))))

    def d3():
        R.append((3, "không áp dụng: gói này không học và không chấm", None, ""))

    def d4():
        r = np.random.default_rng(4); bia = {k: (np.where(hs, x, r.uniform(0, 900, x.shape)) if x.ndim == 2 else x) for k, x in K.items()}; ghi(4, "thay nhiệt và mưa từ 1995 bằng số bịa: mức thường của hạt, +1°C, năm nóng phân vị 90 không đổi", gan(ra_dv(dv(bia)[0]), so_dv) and all(gan(X["HH"][c], x) for c, x in hang_so.hat(bia["G"], bia["N30"], bia["mua_mm"], nam).items()))
        M2 = importlib.import_module("2_nen"); d2 = X["d"].copy(); sau = (d2.nam >= 1995).to_numpy()
        for c in ("ts", "TL", "A", "LNAG", "LNREAG", "tien_ck", "von"): d2[c] = d2[c].astype(float).mask(sau, r.uniform(1e4, 1e6, len(d2)))
        n2 = M2.nen(d2, NEN_CHINH); n2["vi_do"] = n2.hq_nen.map(vd); ghi(4, "thay số ngân hàng từ 1995 bằng số bịa: hằng số chuẩn hoá của bản chính không đổi", all(gan([g["hang_so"][c]["trung_binh"], g["hang_so"][c]["do_lech_chuan"]], x) for c, x in hang_so.chuan(n2.set_index("cert"), cert).items()))

    def d5():
        M4 = importlib.import_module("4_nong_mua"); qt = np.isin(nam, list(NAM_QT)); Y = G30["G"][:, qt]; Y = Y - Y.mean(1, keepdims=True); vg = pd.factorize(X["H"].division)[0]; Y = Y - np.stack([Y[vg == k].mean(0) for k in range(vg.max() + 1)])[vg]; o, _ = M4.tuong_quan_tre(Y); ghi(5, "quán tính của nhiệt tính lại chỉ từ nhiệt và bảng hạt (không mở tệp ngân hàng nào) thì ra đúng số đã ghi", gan(o["diem"], X["QT"]["hat_tru_vung_nam"]["diem"]) and gan(o["lo"], X["QT"]["hat_tru_vung_nam"]["lo"]))

    def d6():
        ghi(6, "bảng chính chỉ có 1995–2024", set(B.year) == set(NAM), f"{int(B.year.min())}–{int(B.year.max())}"); q = X["MN"][X["MN"].year >= DE_DANH]; ghi(6, "bảng số tuyệt đối để trống vay nông nghiệp năm 2025", q[["A", "O", "LNAG", "LNREAG"]].isna().all().all(), f"{len(q):,} dòng năm 2025, vẫn có nợ xấu và xoá nợ"); ghi(6, "số để chọn độ dài khối không dùng nhiệt 2025", X["QT"]["nam_cuoi"] == NAM_QT[-1] and X["QT"]["so_nam"] == len(NAM_QT), f"{X['QT']['nam_dau']}–{X['QT']['nam_cuoi']}")

    def dct():
        c9 = X["W0"][X["W0"].fips_goc.str[:2] == "09"]; k9 = set(zip(c9.cert, c9.nam_sod + 1)); da["ct"] = ct = not any((c, y) in k9 for c, y in zip(s.cert, s.year)) and not ((s.hq_state == "CT") | s.hq_fips.str.startswith("09")).any() and abs(X["W"][s.index.to_numpy()][:, np.char.startswith(hat.astype(str), "09")]).sum() == 0
        ghi("CT", "Connecticut loại theo mã gốc của tiền gửi, trước mọi phép chuẩn hoá trọng số", ct, f"{len(k9):,} ngân hàng–năm có tiền gửi ở Connecticut trong tệp gốc")

    for k, f in ((1, d1), (2, d2), (3, d3), (4, d4), (5, d5), (6, d6), ("CT", dct)):
        try: f()
        except Exception as e: ghi(k, f"{KHONG_CHAY} ({type(e).__name__}: {str(e)[:80]}); không kiểm được thì coi là HỎNG", False)
    return R, {**dict.fromkeys(("mua", "tre1", "don_vi", "chinh", "ct"), False), "nd": [], **da}


def hang_so_json(X, da, R):
    """hang_so.json: chỉ gọi khi mọi dòng đã ĐẠT; từng giá trị lấy từ phép kiểm vừa chạy, không phải từ lời khai trong code."""
    g = X["goc"]; return dict(nam_nen=da["nam_nen"], nam_thoi_tiet=[NAM_HS[0], NAM_HS[-1]] if da["mua"] else None, nam_don_vi=[da["nd"][0], da["nd"][-1]] if da["don_vi"] else None, nguong_chinh=29 if da["chinh"] else None, don_vi_mua="100mm" if da["mua"] else None, mua_tru_trung_binh=da["mua"], trong_so_tre=1 if da["tre1"] else None, ct_truoc_chuan_hoa=da["ct"],
        nam_quan_tinh=[X["QT"]["nam_dau"], X["QT"]["nam_cuoi"]], do_ngay_1C=X["DV"]["do_ngay_1C"], ngay_gt30_1C=X["DV"]["ngay_gt30_1C"], nam_nong_p90=X["DV"]["nam_nong_p90"], bien_nen={k: {a: b for a, b in v.items() if a != "cert"} for k, v in g.items()}, ngo_dau={str(m): [v[0], v[-1]] for m, v in CUA_SO_CAY.items()}, hang_so_tung_hat="hang_so_hat.csv: mức thường và độ lệch chuẩn của độ–ngày, số ngày trên 30°C, mưa (mm), 1981–1994",
        cat_duoi="không cắt đuôi ở r18; r16 tính ngưỡng một lần trên mẫu của từng phép", kiem_ro_ri=[dict(dong=k, phep=t, ket_qua="không áp dụng" if d is None else "ĐẠT" if d else "HỎNG") for k, t, d, _ in R])


# ------------------------------------------------------------------ rò rỉ cố ý gài: (dòng phải HỎNG, tên, cách gài). Bắt được nghĩa là phép kiểm chạy và báo sai; phép kiểm bị lỗi giữa chừng không tính
def _sao(X): return {k: (v.copy() if hasattr(v, "copy") and not isinstance(v, dict) else copy.deepcopy(v)) for k, v in X.items()}


def _nen_cham(X):
    M2 = importlib.import_module("2_nen"); x = M2.nen(X["d"], NEN_SO).set_index("cert"); k = X["B"].cert.map(x.FS); X["B"]["FS"] = k.where(X["B"].nen_nam_dau == 1991, X["B"].FS)


def _nhan_dung_so_sai(X): y = X["d"][X["d"].nam == 1994].assign(s=lambda x: x.A / x.TL).set_index("cert").s; b = X["B"]; b["FS"] = b.FS + .25 * (b.cert.map(y) - b.FS).where(b.nen_nam_dau == 1991, 0).fillna(0)
def _nam_cuoi(X): X["B"].loc[:, "nen_nam_cuoi"] = X["B"].nen_nam_cuoi + 1
def _nua(X): X["N06"]["vao_tu"] = X["N06"].vao_tu.where(X["N06"].nen_nam_cuoi != 2008, 2009)
def _tre3(X): v = X["d"].assign(s=lambda x: x.A / x.TL).set_index(["cert", "nam"]).s; b = X["B"]; f = lambda k: v.reindex(pd.MultiIndex.from_arrays([b.cert, b.year - k])).to_numpy(); X["B"]["FS_t4_t2"] = (f(3) + f(2) + f(1)) / 3
def _cay(X): X["CS"]["C"] = X["CS"]["C_9799"]
def _w0(X): X["W0"]["nam_sod"] = X["W0"].nam_sod - 1
def _mau(X): b = X["B"]; i = b.index[(b.vao_mau == 1) & (b.DSHR < 0)][:3]; b.loc[i, "vao_mau"] = 0
def _mua(X): g = X["G30"]; g["mua_z"] = (g["mua_mm"] - g["mua_mm"].mean(1, keepdims=True)) / 100
def _dv(X): K = X["K"]; s = K["nam"] >= 1995; X["DV"]["do_ngay_1C"] = float(K["dG"][:, s].mean())
def _z(X): b = X["B"]; u = b[b.vao_mau == 1].drop_duplicates("cert"); b["z_quy_mo"] = (b.quy_mo_nen - u.quy_mo_nen.mean()) / u.quy_mo_nen.std()
def _nguong(X): X["K"]["nguong"] = np.array(30.)
def _muc_hat(X): g = X["G30"]; X["HH"]["G_tb"] = g["G"].mean(1)
def _qt(X): X["QT"]["hat_tru_vung_nam"]["diem"][0] += .05
def _qt25(X): X["QT"]["nam_cuoi"], X["QT"]["so_nam"] = 2025, 45
def _d25(X): b = X["B"]; X["B"] = pd.concat([b, b[b.year == 2024].assign(year=2025, vao_mau=0)], ignore_index=True); W = X["W"]; X["W"] = sp.vstack([W, W[np.flatnonzero(b.year == 2024)]]).tocsr()
def _m25(X): m = X["MN"]; k = m.year == 2025; m.loc[k, "A"] = 1.; m.loc[k, "O"] = 1.
def _ct(X): w = X["W0"]; b = X["B"]; r = b[b.vao_mau == 1].iloc[0]; k = (w.cert == r.cert) & (w.nam_sod == r.year - 1); w.loc[k, "fips_goc"] = "09001"


GAI = [(1, "bản chính lấy nền 1992–1994, chạm năm gốc 1994", _nen_cham), (1, "nhãn ghi 1991–1993 nhưng số có trộn năm 1994", _nhan_dung_so_sai), (1, "năm cuối của nền trùng năm gốc", _nam_cuoi), (1, "nửa sau cho vào sớm một năm", _nua), (1, "tỷ trọng ba năm gần có chứa năm gốc t−1", _tre3), (1, "ngô–đậu tương lấy 1997–1999 thay cho 1991–1993", _cay), (1, "trọng số lấy tiền gửi 30/6 của chính năm t", _w0), (1, "bỏ vài dòng khỏi mẫu theo kết quả của năm t", _mau),
       (2, "mưa trừ trung bình của cả 1981–2025", _mua), (2, "+1°C tính trên các năm từ 1995", _dv), (2, "chuẩn hoá biến nền trên mọi ngân hàng từng vào mẫu", _z), (2, "đổi thước chính sang 30°C", _nguong), (2, "mức thường của hạt lấy cả các năm sau 1994", _muc_hat), (5, "sửa quán tính của nhiệt", _qt), (6, "thêm dòng năm 2025 vào bảng chính", _d25), (6, "mở vay nông nghiệp 2025 ở bảng số tuyệt đối", _m25), (6, "quán tính của nhiệt có dùng năm 2025", _qt25), ("CT", "một ngân hàng trong mẫu có tiền gửi ở mã cũ của Connecticut", _ct)]


def thu_gai(X):
    """Gài từng loại rò rỉ vào bản chép của X. Trả [(dòng phải HỎNG, tên, có bắt được đúng dòng, các dòng HỎNG)]."""
    R = []
    for k, ten, f in GAI: Y = _sao(X); f(Y); h = sorted({str(a) for a, t, d, _ in kiem(Y)[0] if d is False and not t.startswith(KHONG_CHAY)}); R.append((k, ten, str(k) in h, ", ".join(h)))
    return R
