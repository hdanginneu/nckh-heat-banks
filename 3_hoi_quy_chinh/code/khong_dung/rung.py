"""Phép 10 — RỪNG NGẪU NHIÊN: tổn thất ròng khi nóng có khác nhau giữa các nhóm ngân hàng không? Không gọi là dự báo, nên được học ở khối sau rồi chấm ở khối trước.
Cách tìm nhóm theo bước 6 của r9 (rừng kiểu R-learner, rồi BLP và GATES), khác ở chỗ chia dữ liệu theo QUY_TAC_CHIA_DU_LIEU.md, mục R3:
  F1 chia theo ngân hàng, năm phần: cách thường làm; cùng một năm nằm ở cả phần học lẫn phần chấm nên cú sốc chung của năm có thể rò rỉ.
  F2 chia theo khối năm: sáu khối 5 năm, trùng khối tráo; bỏ thêm h = 1 năm ở mỗi bên khối chấm.
  F3 giữ lại cả khối năm lẫn ngân hàng: 6 khối × 3 phần ngân hàng, cũng bỏ 1 năm mỗi bên. KẾT LUẬN ĐỌC Ở F3.
Mọi bước làm trong phần học: mức cắt đuôi, trọng số, cây, điểm chia năm nhóm. Hiệu ứng ngân hàng, vùng × năm và các biến kiểm soát trừ RIÊNG ở phần học và ở phần chấm.
Năm biến đầu vào đều đo ở biến nền (FarmShare, quy mô, thanh khoản, vĩ độ, mức nóng thường của địa bàn 1981–1994), không đổi theo năm. Vì vậy mỗi ngân hàng chỉ mang một điểm học: z = Σ T·Y / Σ T², trọng số Σ T²
(T, Y: nhiệt và tổn thất đã khử). Mỗi cây rút 30% số ngân hàng. Thông số cố định trước, không tinh chỉnh.
  rung.py gia k n   → số giả, chạy TRƯỚC khi đọc tổn thất thật: (a) mọi ngân hàng chịu như nhau, để lấy ngưỡng 5% và đo báo nhầm; (b) cài sẵn mức chênh tăng dần, để biết F3 thấy được từ mức nào với xác suất 80%
  rung.py gop_gia
  rung.py that k n  → kết quả của lần chạy: thời tiết thật và 199 cách xếp khối; mỗi cách học lại từ đầu, giữ nguyên cách chia
  rung.py gop_that"""
import sys
from chung import *
from so_gia import SaiSo
S6 = importlib.import_module("6_hoc_may")

TAM, HATR = OUT / "tam_rung", 20261224; F_TEN = {"F1": "theo ngân hàng", "F2": "theo khối năm", "F3": "giữ lại cả khối năm lẫn ngân hàng"}; CUM = ("cụm ngân hàng", "cụm năm"); H_NAM = 1; CHUNG = .10; MOT = {"khong": 20, "muc": 20, "that": 20}
KIEU = [(.3, tham_so.CK_SOC[0]), (.7, tham_so.CK_SOC[-1])]                       # hai kiểu sai số giả (quán tính, cỡ cú sốc vùng × năm × FS10): quét hai đầu, không lấy từ tổn thất trong mẫu


def cac_phan(nh, nam):
    """Các phần học và chấm. nh: mã ngân hàng 0…; nam: năm thứ mấy của mẫu (0–29). Trả về {F: [(dòng học, dòng chấm), …]}."""
    r = np.random.default_rng([HATR, 7]); p5 = (r.permutation(nh.max() + 1) % 5)[nh]; p3 = (r.permutation(nh.max() + 1) % tham_so.RUNG_PHAN_NH)[nh]; xa = lambda k: (nam < 5 * k - H_NAM) | (nam >= 5 * k + 5 + H_NAM); i = lambda m: np.where(m)[0]
    return dict(F1=[(i(p5 != j), i(p5 == j)) for j in range(5)], F2=[(i(xa(k)), i(nam // 5 == k)) for k in range(6)], F3=[(i(xa(k) & (p3 != j)), i((nam // 5 == k) & (p3 == j))) for k in range(6) for j in range(tham_so.RUNG_PHAN_NH)])


def khu(s): return Absorb(s.idrssd, s.div_year, np.column_stack([s[RAIN].to_numpy(float), year_x(s.year.to_numpy(), [s[m].to_numpy(float) for m in LIN])]))


def hoc(T, Y, g, X, hat):
    """Học trên phần học. T, Y: đã khử, trong phần học; g: ngân hàng của từng dòng; X: năm biến nền của mọi ngân hàng. Trả về điểm đoán cho MỌI ngân hàng, bốn điểm chia nhóm và trung bình, đều chỉ dựa vào phần học."""
    from sklearn.ensemble import RandomForestRegressor
    n = len(X); w = np.bincount(g, T * T, n); co = np.where(w > w.max() * 1e-9)[0]; z = np.bincount(g, T * Y, n)[co] / w[co]
    m = RandomForestRegressor(n_estimators=S6.RF["n_estimators"], max_features=S6.RF["max_features"], min_samples_leaf=max(20, len(co) // 100), max_samples=int(S6.RF["max_samples"] * len(co)), n_jobs=1, random_state=hat).fit(X[co], z, sample_weight=w[co])
    tau = m.predict(X); return dict(tau=tau, chia=np.quantile(tau[co], [.2, .4, .6, .8]), tb=float(tau[co].mean()), hoc_o=co)


def danh_gia(T, Y, tau, tb, q, cum):
    """BLP và GATES trên phần chấm gộp lại. q: nhóm 0–4. Không có ngân hàng nào ở nhóm đầu hoặc nhóm cuối thì t = 0: không báo 'có nhóm'."""
    D = np.column_stack([T * (q == j) for j in range(5)]); co = (D ** 2).sum(0) > 0; r = dict(khong_chia_duoc=bool(not (co[0] and co[4]))); a = np.array([-1, 0, 0, 0, 1.])[co]; X = np.column_stack([T, T * (tau - tb)])
    for ten, c in cum.items():
        if r["khong_chia_duoc"] or (X[:, 1] ** 2).sum() < 1e-20: r.update({f"t_BLP_{ten}": 0., f"t_GATES_{ten}": 0.}); continue
        b, V = S6.ols_t(X, Y, c); g, Vg = S6.ols_t(D[:, co], Y, c); r.update({f"t_BLP_{ten}": b[1] / np.sqrt(V[1, 1]), f"t_GATES_{ten}": (a @ g) / np.sqrt(a @ Vg @ a), "GATES_chenh": float(a @ g)})
    return r


class DuLieu:
    def __init__(self, that=False):
        M = self.M = nap(khung=not that); s = self.s = M.B.loc[dong(M, "NCO" if that else None)]; self.nh = pd.factorize(s.idrssd)[0]; self.nam = s.year.to_numpy() - NAM[0]; self.hf = M.fp(s, center=NAM_HS); self.h = self.hf(IDENT)
        G = np.nan_to_num(M.G)[:, np.array(NAM_HS) - 1981].mean(1); nen = (M.W[s.index.to_numpy()] @ G) / M.sd; d = pd.DataFrame(np.column_stack([s[LIN].to_numpy(float), nen]), columns=[*LIN, "nen"]).assign(g=self.nh); self.X = d.sort_index().groupby("g").first().to_numpy(); self.X[:, 4] = d.groupby("g").nen.first().to_numpy()
        self.phan = cac_phan(self.nh, self.nam); self.cum = {"cụm ngân hàng": self.nh, "cụm năm": self.nam}; self.y = s.NCO.to_numpy(float) if that else None; self.sai = SaiSo(s); f = self.X[:, 0]; self.cao = (f >= np.quantile(f, .8))[self.nh]
        self.P = np.vstack([np.arange(30), xep_khoi(30, 5)[1:][np.random.default_rng([HATR, 1]).choice(719, TS["RUNG_SO_XEP"], replace=False)]])

    def bo(self, loai, a, b, i):
        """Nhiệt và kết quả thô của một bộ. loai 'khong': mọi ngân hàng chịu như nhau; 'muc': 20% ngân hàng nhiều nông nghiệp nhất chịu thêm; 'that': kết quả của lần chạy, cách xếp thứ i."""
        if loai == "that": return self.hf({t: NAM[j] for t, j in zip(NAM, self.P[i])}), self.y
        e = self.sai(np.random.default_rng([HATR, 2, a, i]), [KIEU[a]])[:, 0]; return self.h, e + self.h * (CHUNG + (tham_so.RUNG_MUC[b] * self.cao if loai == "muc" else 0))      # các mức dùng chung sai số của cùng (a, i)

    def mot_phan(self, H, Y, tr, te, hat):
        """Một phần: khử và cắt đuôi riêng cho phần học, học, rồi mới đụng tới phần chấm. Trả về tham số học của từng cột, và T, Y đã khử của phần chấm."""
        a, cat = khu(self.s.iloc[tr]), np.quantile(Y[tr], [.01, .99], axis=0); tH, tY = a.resid(H[tr]), a.resid(np.clip(Y[tr], *cat)); g = self.nh[tr]; m = [dict(hoc(tH[:, c], tY[:, c], g, self.X, hat), cat=cat[:, c]) for c in range(H.shape[1])]
        b = khu(self.s.iloc[te]); return m, b.resid(H[te]), b.resid(np.clip(Y[te], *cat))

    def chay_lo(self, viec, cach):
        """Chạy một lô bộ cho các cách chia nêu ở `cach`. Mỗi phần chỉ dựng ma trận khử một lần cho cả lô."""
        bo = [self.bo(*v) for v in viec]; H, Y = (np.column_stack([b[j] for b in bo]) for j in (0, 1)); R = []
        for F_ in cach:
            n = len(self.nh); T_, Y_, tau, tb = (np.zeros((n, len(bo)), np.float32) for _ in range(4)); q = np.zeros((n, len(bo)), np.int8)
            for j, (tr, te) in enumerate(self.phan[F_]):
                hoc_, T_[te], Y_[te] = self.mot_phan(H, Y, tr, te, HATR + j)
                for c, m in enumerate(hoc_): v = m["tau"][self.nh[te]]; tau[te, c], tb[te, c], q[te, c] = v, m["tb"], np.searchsorted(m["chia"], v)
            for c, v in enumerate(viec): R.append(dict(zip(("loai", "kieu", "muc", "bo"), v)) | dict(chia=F_) | danh_gia(T_[:, c].astype(float), Y_[:, c].astype(float), tau[:, c].astype(float), tb[:, c].astype(float), q[:, c], self.cum))
        return R


def viec(pha):
    """Các lô: (loại, kiểu sai số, mức, lô thứ mấy, danh sách bộ)."""
    lo = lambda loai, a, b, n: [(loai, a, b, k, list(range(k * MOT[loai], min(n, (k + 1) * MOT[loai])))) for k in range(-(-n // MOT[loai]))]
    if pha == "that": return lo("that", 0, 0, TS["RUNG_SO_XEP"] + 1)
    return [x for a in range(len(KIEU)) for x in lo("khong", a, 0, TS["RUNG_SO_BO"])] + [x for a in range(len(KIEU)) for b in range(len(tham_so.RUNG_MUC)) for x in lo("muc", a, b, TS["RUNG_SO_BO_MUC"])]


def tep(v): return TAM / f"r_{v[0]}_{v[1]}_{v[2]}_{v[3]:03d}.csv"


def chay(pha, k, n):
    kiem_lan_chay(); TAM.mkdir(exist_ok=True); V = [v for j, v in enumerate(viec(pha)) if j % n == k and not tep(v).exists()]
    if not V: return
    D = DuLieu(pha == "that")
    for dem, v in enumerate(V): ghi_vao(tep(v), pd.DataFrame(D.chay_lo([(v[0], v[1], v[2], i) for i in v[4]], ("F3",) if v[0] == "muc" else tuple(F_TEN)))); log(f"rừng ngẫu nhiên ({'số giả' if pha == 'gia' else 'kết quả của lần chạy'}), tiến trình {k + 1}/{n}: {dem + 1}/{len(V)} lô")


def gom(pha):
    thieu = [v for v in viec(pha) if not tep(v).exists()]
    if thieu: sys.exit(f"DỪNG: rừng ngẫu nhiên còn thiếu {len(thieu)} lô. Gõ lại  bash chay.sh  để chạy tiếp.")
    return pd.concat([pd.read_csv(tep(v)) for v in viec(pha)], ignore_index=True)


THU = [f"t_{a}_{c}" for a in ("BLP", "GATES") for c in CUM]; CHINH = "t_GATES_cụm năm"


def gop_gia():
    b = Buoc("rung_gia"); d = gom("gia"); b.ghi("p10_so_gia_tung_bo.csv", d); R, L = [], []; k0 = d[d.loai == "khong"]
    for (F_, a), g in k0.groupby(["chia", "kieu"]):
        for c in THU: k = int((g[c].abs() > 1.96).sum()); lo, hi = cp_interval(k, len(g)); R.append(dict(chia=F_, cach_chia=F_TEN[F_], quan_tinh=KIEU[a][0], soc=KIEU[a][1], phep_thu=c[2:].replace("_", " "), ty_le_vuot_196=k / len(g), lo=lo, hi=hi, nguong_dung_5pct=float(np.quantile(g[c].abs(), .95)), so_bo=len(g), so_bo_khong_chia_duoc=int(g.khong_chia_duoc.sum())))
    ng = max(r["nguong_dung_5pct"] for r in R if r["chia"] == "F3" and r["phep_thu"] == CHINH[2:].replace("_", " "))                    # ngưỡng của F3: lấy số lớn hơn trong hai kiểu sai số
    for (a, m), g in d[d.loai == "muc"].groupby(["kieu", "muc"]): k = int((g[CHINH].abs() > ng).sum()); lo, hi = cp_interval(k, len(g)); L.append(dict(quan_tinh=KIEU[a][0], soc=KIEU[a][1], muc_chenh=tham_so.RUNG_MUC[m], xac_suat_thay=k / len(g), lo=lo, hi=hi, so_bo=len(g), nguong_t=ng))
    L = pd.DataFrame(L); ok = L.groupby("muc_chenh").xac_suat_thay.min(); ok = ok[[bool((ok[ok.index >= m] >= .8).all()) for m in ok.index]]; b.ghi("p10_bao_nham.csv", R); b.ghi("p10_muc_thay_duoc.csv", L); b.ghi("p10_muc_nho_nhat.json", dict(muc=float(ok.index.min()) if len(ok) else None, muc_lon_nhat_da_thu=max(tham_so.RUNG_MUC), don_vi="độ lệch chuẩn của tổn thất ròng đã khử, cho +1°C, giữa 20% ngân hàng nhiều nông nghiệp nhất và số còn lại", nguong_t=ng))
    log("rừng, số giả, mức nhỏ nhất F3 thấy được với xác suất 80%: " + (f"{ok.index.min()} độ lệch chuẩn" if len(ok) else f"không mức nào tới {max(tham_so.RUNG_MUC)}") + "\n" + L.round(2).to_string(index=False)); b.xong()


def gop_that():
    b = Buoc("rung_that"); d = gom("that"); b.ghi("p10_that_tung_cach_xep.csv", d); M = nap(); s = M.B.loc[dong(M, "NCO")]; ab = khu(s); u = ab.resid(winsor(s.NCO)); sd = float(np.sqrt(u @ u / (len(u) - ab.ng - ab.K - ab.Zw.shape[1]))); m = json.load(open(OUT / "p10_muc_nho_nhat.json", encoding="utf-8")); Q = []
    for F_, g in d.groupby("chia"):
        g = g.sort_values("bo"); assert list(g.bo) == list(range(TS["RUNG_SO_XEP"] + 1))
        for c in THU: Q.append(dict(chia=F_, cach_chia=F_TEN[F_], phep_thu=c[2:].replace("_", " "), t_that=float(g[c].iloc[0]), p_khoi_boc_tham=float(p_vuot(g[c].iloc[0], g[c].iloc[1:])), so_cach_xep=len(g) - 1, GATES_chenh_bp=float(g.GATES_chenh.iloc[0]) if "GATES_chenh" in g and pd.notna(g.GATES_chenh.iloc[0]) else np.nan))
    p = next(q for q in Q if q["chia"] == "F3" and "t_" + q["phep_thu"].replace(" ", "_", 1) == CHINH); co = m["muc"] is not None; muc = (m["muc"] if co else m["muc_lon_nhat_da_thu"]) * sd
    doc_ = f"F3 thấy các nhóm chịu khác nhau (p = {p['p_khoi_boc_tham']:.3f})" if p["p_khoi_boc_tham"] <= .05 else (f"chưa thấy; phép này chỉ thấy được mức từ {muc:.1f} bp cho +1°C trở lên" if co else f"chưa thấy; ngay cả mức {muc:.1f} bp cho +1°C (lớn nhất đã thử) phép này cũng chưa thấy được với xác suất 80%")
    doc_ = doc_.replace(".", ","); b.ghi("p10_ket_qua_that.csv", Q); b.ghi("p10_ket_luan.json", dict(doc=doc_, do_lech_chuan_ton_that_bp=sd, muc_thay_duoc_bp=muc if co else None)); b.xong(); log("rừng, F3: " + doc_)


if __name__ == "__main__": chay(sys.argv[1], int(sys.argv[2]), int(sys.argv[3])) if sys.argv[1] in ("gia", "that") else dict(gop_gia=gop_gia, gop_that=gop_that)[sys.argv[1]]()
