"""6_trao_nam.py [vw] [jio] — mục 5.1 (tráo năm) và 5.2 (đoạn năm liền) của THIET_KE.md, sửa theo SUA_DOI.md V1 và V4. Không ghi gì thì làm cả hai bài.

Nhãn A, B, C, D của bước 4 và 5 KHÔNG chặn bước này; nhãn được chép vào bảng kết quả. Chỉ dừng khi chưa có kết quả bước 4, 5, hoặc khi mẫu dựng lại không còn trùng từng khoá với mẫu đã chốt.

Tráo năm: giữ nguyên ngân hàng, cả bản đồ thời tiết của một năm đi cùng nhau. Mỗi lượt lấy ĐỀU từ mọi hoán vị, không loại hoán vị nào. R = 1.000, hạt giống 20261222. p = (1 + số lượt có |thống kê| ≥ |số thật|) / (1 + số lượt).
  VW : nóng của năm t lấy từ bản đồ π(t−1), t−1 thuộc 2001–2020. Biến kiểm soát giữ nguyên.
  JIO: GDD, EDD, mưa, mưa bình phương đi cùng một π. Trễ l lấy bản đồ π(t) − l. Trọng số chi nhánh giữ của năm thật. Mức tăng trung bình khi +1°C cũng tính lại trên thời tiết đã tráo ở mỗi lượt.
  Bảng 8 của JIO: tráo đều và độc lập trong từng giai đoạn; số chính là HIỆU của hai giai đoạn.
Nhánh đối chiếu (cột p_trao_cu, ty_le_cu): pis() của fa_core.py, bắt mọi năm phải đổi chỗ. Chỉ in cạnh, không dùng để quyết định.
Đoạn năm liền: gán cho mẫu một đoạn năm khác, xuôi và ngược, bằng windows() của fa_core.py. Giữ được quán tính và xu hướng ấm lên, điều mà phép tráo phá mất.
  Các đoạn chồng lên nhau nên không độc lập: p của phép này chỉ để tham khảo.
Với mỗi hồi quy báo: tác động thật, p tráo hai phía, và tỷ lệ lần tráo mà sai số gốc của bài gọi là "có ý nghĩa 5%" (đúng ra khoảng 5%).

Ghi tạm từng khối 100 lần tráo vào ra/tam_trao, nên bị ngắt thì chạy lại sẽ làm tiếp."""
import hashlib, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import loi as L
VW, JIO = L.nap("4_dung_VW.py"), L.nap("5_dung_JIO.py"); KHOI = 100


def mo_bai(bai, noi):
    """Dựng lại bản chính đã chốt và xin lại vé. Trả None nếu bước trước chưa chạy hoặc bảng trong tam/ đã đổi."""
    k = L.doc_ket_qua(f"muc_{bai}.json"); truoc = 4 if bai == "VW" else 5
    if k is None: noi(f"DỪNG phần {bai}: chưa có muc_{bai}.json. Chạy bước {truoc} trước."); return None
    if bai == "VW": B = VW.doc_bang(); m, _ = VW.dung_mau(B, k["cach"]); M = dict(m=m, nhiet=B["nhiet_prism"], lp=k["lp"])
    else: B = JIO.doc_bang(); M = JIO.dung_mau(B, k["cach"])
    ve = L.mo_lai(bai, M["m"])
    if ve is None: noi(f"DỪNG phần {bai}: mẫu dựng lại không trùng mẫu đã chốt trong CHON_{bai}.json. Các bảng trong tam/ đã đổi; chạy lại bước {truoc}."); return None
    noi(f"{bai}: cách đã chốt là cách {k['ban_chinh']}, nhãn {k['muc']}, {k['nhan_mau']}; mẫu dựng lại trùng từng khoá."); return dict(ve=ve, M=M, k=k)


def bo_hat_thieu(M, ve, gan, bd, noi):
    """Khi tráo, mọi dòng đều có thể nhận bản đồ của mọi năm. Dòng có hạt thiếu số ở một năm bất kỳ của bản đồ vì vậy bị bỏ khỏi cả số thật lẫn mọi lượt tráo ở bước này, để hai bên cùng mẫu. gan: các ma trận gán (mỗi trễ một cái).
    Bảng nClimGrid thật không có ô thiếu nên thường không mất dòng nào; mất bao nhiêu thì in ra. Trả (mặt nạ giữ, vé cho mẫu còn lại)."""
    hat = np.isnan(bd.M).any((1, 2)).astype(float); xau = np.any([(g.W @ hat > 0) & g.du for g in gan], axis=0)
    if xau.any(): noi(f"  bỏ {int(xau.sum()):,} dòng có hạt thiếu số nhiệt ở một năm nào đó của bản đồ ({int(hat.sum())} hạt); tác động thật ở bước này tính trên mẫu còn lại nên có thể lệch chút so với bước 4, 5")
    return ~xau, ve.mau_con(M["m"][~xau]) if xau.any() else ve


def dau_lan_chay(m, cach, R, that):
    """Dấu của lần chạy: bộ dòng, cách hiểu, số lần tráo, mọi con số trong mẫu, kết quả với thời tiết thật, và mã băm của code. Đổi thứ nào thì khối ghi tạm cũ cũng bị bỏ."""
    return "|".join([L.van_tay(m), str(cach), f"R{R}", hashlib.sha1(m.select_dtypes("number").to_numpy(float).tobytes()).hexdigest(), str([float(x) for x in that]), L.sha(L.CODE / "loi.py"), L.sha(Path(__file__).resolve())])


def lam_theo_khoi(ten, dau, n, ham, noi):
    """Chạy ham(i) cho i = 0..n−1, ghi tạm từng khối. dau: dấu của dữ liệu và cách làm; khác dấu thì không dùng lại khối cũ."""
    th = L.duong_dan()["RA"] / "tam_trao"; th.mkdir(parents=True, exist_ok=True); ra = []
    for a in range(0, n, KHOI):
        f = th / f"{ten}_{a:05d}_{hashlib.sha1(dau.encode()).hexdigest()[:12]}.npy"; m = min(n, a + KHOI) - a
        if f.exists(): x = np.load(f)
        if not f.exists() or len(x) != m: x = np.array([ham(i) for i in range(a, a + m)]); t = f.with_suffix(".tam.npy"); np.save(t, x); t.replace(f)
        ra.append(x)
        if (a // KHOI) % 5 == 4: noi(f"  {ten}: {a + m}/{n}")
    return np.concatenate(ra)


# ------------------------------------------------------------------ VW
def chuan_bi_vw(mo, noi=print):
    """Hai hồi quy của Bảng 4. Biến kiểm soát không bị tráo nên đưa vào phần khử; hệ số và sai số của nóng không đổi (định lý Frisch–Waugh–Lovell)."""
    m, ve = mo["M"]["m"], mo["ve"]; L.can_ve(ve, m); bd = L.BanDo(mo["M"]["nhiet"], ["ngay30"]); gan = L.gan_tru_so(m.fips, m.nam, bd); giu, ve = bo_hat_thieu(mo["M"], ve, [gan], bd, noi); m, gan = m[giu], gan.con(giu); y = m.npl.to_numpy(); H = {}
    for c in (1, 2): khu = L.Khu(m.cert, m.nam if c == 2 else None, m[VW.KIEM_SOAT + ([mo["M"]["lp"]] if c == 1 else [])].to_numpy(float)).mo_nong(ve, m); H[f"cot{c}"] = (khu, khu(y))
    def mot(ve_nam):
        X = gan.cot(bd, ["ngay30"], ve_nam); o = []
        for khu, ys in H.values(): r = L.UocLuong(khu, None, X, ["nong"], m.nam.to_numpy(), ys); o += [r.b[0], r.se("nh")[0]]
        return o
    return mot, dict(df=next(iter(H.values()))[0].G - 1, bd=bd, n=len(m), nam=sorted(set((m.nam - 1).tolist())))


def lam_vw(mo, R, noi):
    mot, t = chuan_bi_vw(mo, noi); that = mot(lambda y: y - 1); dau = dau_lan_chay(mo["M"]["m"], mo["k"]["cach"], R, that); P, P0 = L.hoan_vi(R, t["nam"]), L.hoan_vi_cu(R, t["nam"]); G = lam_theo_khoi("VW_trao", dau, R, lambda i: mot(lambda y: P[i][y - 1]), noi); G0 = lam_theo_khoi("VW_trao_cu", dau, R, lambda i: mot(lambda y: P0[i][y - 1]), noi)
    W = L.doan_lien(t["nam"], t["bd"].n0, int(t["bd"].nam[-1])); D = lam_theo_khoi("VW_doan", dau, len(W), lambda i: mot(lambda y: W[i][2][y - 1]), noi); ra = []
    for j, c in enumerate(("cot1", "cot2")):
        a, b, c0 = (L.thong_ke_trao(that[2 * j], that[2 * j + 1], z[:, 2 * j], z[:, 2 * j + 1], t["df"]) for z in (G, D, G0))
        ra.append(dict(hoi_quy=c, dai_luong="hệ số ngày nóng", don_vi="điểm % mỗi ngày", nut="", n=t["n"], **a, p_trao_cu=c0["p_trao"], ty_le_cu=c0["ty_le_goi_co_y_nghia"], p_doan=b["p_trao"], so_doan=len(W), ty_le_doan=b["ty_le_goi_co_y_nghia"]))
    return pd.DataFrame(ra), dict(trao=G, trao_cu=G0, doan=D)


# ------------------------------------------------------------------ JIO
HAI = ("gd1", "gd2")


def chuan_bi_jio(mo, noi=print):
    M, ve = mo["M"], mo["ve"]; L.can_ve(ve, M["m"]); giu, ve = bo_hat_thieu(M, ve, list(M["gan"].values()), M["bd"], noi); M = {**M, "m": M["m"][giu].reset_index(drop=True), "gan": {l: g.con(giu) for l, g in M["gan"].items()}}; bd, tatca = M["bd"], list(JIO.BIEN) + ["edd_p1", "gdd_p1"]; H = []; nut0 = {k: L.nut_ns(M["m"].iloc[JIO.chon_dong(M, "tre12")].nam, k) for k in ("phan_vi", "deu")}
    for ten, tre in JIO.HOI_QUY.items():
        i = JIO.chon_dong(M, ten); m = M["m"].iloc[i]; bien = JIO.ten_bien(ten); cot = [6 * l + k for l in tre for k in range(4)]; p1 = [6 * l + 4 + k for l in tre for k in (0, 1)]          # sáu cột mỗi trễ: bốn biến rồi EDD, GDD sau khi +1°C
        for nut, k in JIO.cac_nut(ten, m, nut0): khu = L.Khu(m.cert, None, L.ns(m.nam, k)).mo_nong(ve.mau_con(m), m); khu.dat_nam_cum(m.nam.to_numpy()); H.append(dict(ten=ten, nut=nut, i=i, m=m, khu=khu, y=khu(m.y.to_numpy()), cot=cot, p1=p1, bien=bien, df=min(khu.G, m.nam.nunique()) - 1))
    cap = [(a, next(b for b in H if b["ten"] == "gd2" and b["nut"] == a["nut"])) for a in H if a["ten"] == "gd1"]
    for a, b in cap:                                                           # hiệu hai giai đoạn: hai mẫu khác năm nhưng chung ngân hàng, nên cụm ngân hàng cộng qua cả hai mẫu
        c, u = pd.factorize(np.concatenate([a["m"].cert, b["m"].cert])); a["ma_nh"], b["ma_nh"], a["so_nh"] = c[:len(a["m"])], c[len(a["m"]):], len(u)
    def thoi_tiet(ve_nam): return np.concatenate([M["gan"][l].cot(bd, tatca, ve_nam[l]) for l in (0, 1, 2)], 1)
    def uoc(h, X):
        """Hệ số, rồi tác động +1°C với mức tăng trung bình tính trên đúng thời tiết đang dùng (thật hay đã tráo). Ba cột của d: cả hai, riêng GDD, riêng EDD."""
        Z = X[h["i"]]; r = L.UocLuong(h["khu"], None, Z[:, h["cot"]], h["bien"], None, h["y"]); V = r.V("hai"); d = np.zeros((len(h["bien"]), 3))
        for q in range(0, len(h["p1"]), 2): j = 2 * q; a = (Z[:, h["p1"][q:q + 2]] - Z[:, h["cot"][j:j + 2]]).mean(0); d[j, 2], d[j + 1, 1] = a          # BIEN xếp EDD trước, GDD sau
        d[:, 0] = d[:, 1] + d[:, 2]; return r, d, d.T @ r.b, np.sqrt(np.clip(np.einsum("ij,jk,ki->i", d.T, V, d), 0, None))
    def mot(nam_ca, nam_hai):
        """nam_ca, nam_hai: ba hàm năm → năm bản đồ (trễ 0, 1, 2) cho các hồi quy cả giai đoạn và cho hai nửa giai đoạn. Trả mỗi hồi quy 6 số (tác động, phần GDD, phần EDD và ba sai số), rồi hiệu hai giai đoạn."""
        X = thoi_tiet(nam_ca); X2 = X if nam_hai is None else thoi_tiet(nam_hai); o, s = [], {}
        for j, h in enumerate(H):
            r, d, a, se = uoc(h, X2 if h["ten"] in HAI else X); o += [*a, *se]
            if h["ten"] in HAI: s[h["ten"], h["nut"]] = (r.anh_huong(d[:, 0]), r, a[0])
        for a, b in cap:
            (s1, r1, t1), (s2, r2, t2) = s["gd1", a["nut"]], s["gd2", a["nut"]]; nh = np.bincount(a["ma_nh"], s1, a["so_nh"]) - np.bincount(b["ma_nh"], s2, a["so_nh"]); nam = np.r_[a["khu"].M_nam @ s1, b["khu"].M_nam @ s2]; n = r1.n + r2.n; T = len(nam); K = r1.k + r2.k + r1.khu.hang + r2.khu.hang + 2
            v = nh @ nh + nam @ nam - s1 @ s1 - s2 @ s2; v = v if v > 0 else max(nh @ nh, nam @ nam); o += [t1 - t2, np.sqrt(v * T / (T - 1) * (n - 1) / (n - K))]
        return o
    return mot, H, cap


def lam_jio(mo, R, noi):
    mot, H, cap = chuan_bi_jio(mo, noi); M = mo["M"]; bd = M["bd"]; nam = list(range(*JIO.NAM_JIO)) + [JIO.NAM_JIO[1]]; g1, g2 = [y for y in nam if y <= JIO.CHIA], [y for y in nam if y > JIO.CHIA]
    that = mot([lambda t: t, lambda t: t - 1, lambda t: t - 2], None); dau = dau_lan_chay(M["m"], mo["k"]["cach"], R, that) + str([(h["ten"], h["nut"]) for h in H]); P, P1, P2 = L.hoan_vi(R, nam), L.hoan_vi(R, g1, nhanh=1), L.hoan_vi(R, g2, nhanh=2); Q, Q1, Q2 = L.hoan_vi_cu(R, nam), L.hoan_vi_cu(R, g1), L.hoan_vi_cu(R, g2, bo_qua=R); tre = lambda f: [lambda t, l=l: f[t] - l for l in (0, 1, 2)]
    G = lam_theo_khoi("JIO_trao", dau, R, lambda i: mot(tre(P[i]), tre({**P1[i], **P2[i]})), noi); G0 = lam_theo_khoi("JIO_trao_cu", dau, R, lambda i: mot(tre(Q[i]), tre({**Q1[i], **Q2[i]})), noi); W = L.doan_lien(range(nam[0] - 2, nam[-1] + 1), bd.n0, int(bd.nam[-1])); D = lam_theo_khoi("JIO_doan", dau, len(W), lambda i: mot([lambda t, l=l: W[i][2][t - l] for l in (0, 1, 2)], None), noi); ra = []
    def dong(ten, luong, nut, n, a, s, df): x, z, c = (L.thong_ke_trao(that[a], that[s], q[:, a], q[:, s], df) for q in (G, D, G0)); ra.append(dict(hoi_quy=ten, dai_luong=luong, don_vi="bp", nut=nut, n=n, **x, p_trao_cu=c["p_trao"], ty_le_cu=c["ty_le_goi_co_y_nghia"], p_doan=z["p_trao"], so_doan=len(W), ty_le_doan=z["ty_le_goi_co_y_nghia"]))
    for j, h in enumerate(H):
        for k, luong in enumerate(("+1°C", "+1°C, phần GDD", "+1°C, phần EDD")): dong(h["ten"], luong, h["nut"], len(h["m"]), 6 * j + k, 6 * j + 3 + k, h["df"])
    for j, (a, b) in enumerate(cap): q = 6 * len(H) + 2 * j; dong("gd1 − gd2", "+1°C, hiệu hai giai đoạn", a["nut"], len(a["m"]) + len(b["m"]), q, q + 1, len(nam) - 1)
    return pd.DataFrame(ra), dict(trao=G, trao_cu=G0, doan=D)


def chay(bai=("VW", "JIO"), R=None, noi=print, ghi=True):
    R = R or L.R_TRAO; kq = {}
    for b in bai:
        mo = mo_bai(b, noi)
        if mo is None: continue
        d, tho = (lam_vw if b == "VW" else lam_jio)(mo, R, noi); d.insert(0, "nhan_tai_lap", mo["k"]["muc"]); d["hat_giong"] = L.HAT_GIONG; kq[b] = d; noi(f"\n{b}: tráo năm R = {R}; đoạn năm liền {int(d.so_doan.iloc[0])} đoạn (chồng nhau, không độc lập)\n" + d[["hoi_quy", "dai_luong", "nut", "tac_dong", "se_goc", "p_goc", "p_trao", "p_trao_cu", "ty_le_goi_co_y_nghia", "p_doan", "ty_le_doan", "n"]].to_string(index=False, float_format=lambda v: f"{v:.4g}"))
        if ghi: L.luu_theo_bai("trao_nam.csv", d, b); np.savez_compressed(L.duong_dan()["RA"] / f"trao_nam_{b}.npz", **tho)
    return kq


if __name__ == "__main__":
    L.kiem_bam(); L.kiem_loai_du_lieu(); L.can_hieu_chuan(); nk = L.NhatKy("6_trao_nam"); b = [a.upper() for a in sys.argv[1:] if a.upper() in ("VW", "JIO")] or ["VW", "JIO"]; kq = chay(b, noi=nk); nk.xong()
    if len(kq) < len(b): sys.exit(L.DUNG_CONG)
