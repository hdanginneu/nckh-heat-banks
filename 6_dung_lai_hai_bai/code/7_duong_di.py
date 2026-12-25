"""7_duong_di.py — so hai cách làm theo SUA_DOI.md: mục 2, 2a, 2b, 2c, VÒNG 3 (V1, V2, V4, V5) và CHỐT CHÍN ĐIỂM. Thay hẳn mục 5.3 của THIET_KE.md.

Không trừ hai số in trên giấy. Cả hai cách làm chạy trên dữ liệu của nhóm và đọc bằng cùng một thước: tác động của +1°C ở năm t−1 lên CÙNG một loại nợ xấu, đơn vị bp, năm kết quả 2002–2019.
  CHÍNH    nợ xấu vay sản xuất nông nghiệp (định nghĩa JIO)
  LẶP LẠI  nợ xấu toàn ngân hàng (định nghĩa VW, đổi sang bp)
V = cách làm của VW, J = cách làm của JIO. Dấu ở mọi chỗ là V trừ J. θ_m(S, E): hệ số ước lượng trên tập S, mức tăng khi +1°C lấy trung bình trên tập E. S_V, S_J: mẫu riêng; I: phần chung của hai mẫu.
  D0 = θ_V(S_V, S_V) − θ_J(S_J, S_J)        mỗi bên trên mẫu của mình
  D★ = θ_V(S_V, I) − θ_J(S_J, I)            giữ hai bộ hệ số, đưa +1°C về cùng tập I (luôn ở phụ lục)
  D1 = θ_V(I, I) − θ_J(I, I)                ước lượng lại trên I; phép kiểm CHÍNH
  D0 − D1 = (D0 − D★) + (D★ − D1)
  |D0| − |D1| chỉ để mô tả: không có p, không có khoảng.
Mười sáu hồi quy: đổi bốn lựa chọn (đo nhiệt, gán địa bàn, trừ yếu tố thời gian, biến kiểm soát), đi từ J sang V, trung bình qua 24 thứ tự (Shapley), tất cả trên ĐÚNG MỘT tập khoá K.
  K là I sau khi đòi thêm đủ số cho cả 16 hồi quy rồi bỏ dòng lẻ. K nhỏ hơn I thì tính lại hai đầu trên K và báo riêng phần do co từ I xuống K.
  Thêm thước đo M: số ngày trên 30°C chỉ trong mùa của J. Phần "đo nhiệt" = cửa sổ tháng (V − M) + cách đo (M − J). Cách tách này đi theo một thứ tự. Luôn ở phụ lục.
Phần đóng góp chỉ vào bảng chính khi khoảng 95% của D1, dựng bằng cách kiểm đã chọn, không chứa 0. Xét riêng từng loại nợ.

Connecticut: dòng ngân hàng–năm nào có trụ sở ở đó, hoặc có chi nhánh hay tiền gửi ở đó trong năm của trọng số dùng cho dòng ấy, thì bị loại khỏi MỌI hồi quy ở bước này. Nhận diện trên bảng trọng số gốc, tính một lần (dong_ct).
Nguồn nhiệt (mục 2a): bản chính lấy mọi thứ từ NOAA nClimGrid cho cả hai bên. Chạy thêm một bản chỉ đổi số ngày nóng của phía VW sang PRISM.
Kiểm (mục 2b): (i) gộp vào một hồi quy, sai số cụm hai chiều, t với 17 bậc tự do; (ii) tráo có ràng buộc theo KHỐI năm liền, mọi cách làm dùng chung một hoán vị.
  Độ dài khối là 2 năm (9 khối) hoặc 3 năm (6 khối, đếm đủ 720 cách), do hiệu chuẩn trên số giả chọn. Khối 6 năm (6 cách) và tráo từng năm chỉ in cạnh (QUY_TAC_CHIA_DU_LIEU.md, R2).
Mức tăng khi +1°C: tính từ nhiệt ngày 1981–1994 của từng hạt, rồi lấy trung bình trên các dòng đang dùng (QUY_TAC_CHIA_DU_LIEU.md, R1). Bản tính trên chính các năm trong mẫu, tính lại ở mỗi lượt tráo, chạy cạnh làm đối chứng.
Trước mọi kết quả, bước này in bảng kiểm rò rỉ (kiem_ro_ri.csv); hỏng một dòng là dừng.
Dùng cách nào (mục 2c, V6) do 7a_hieu_chuan.py quyết theo quy tắc ghi sẵn, trên dữ liệu GIẢ, trong chính lần chạy này (R15_RA/hieu_chuan/D_hieu_chuan.json). Mỗi p đi kèm tỷ lệ báo nhầm đo trên dữ liệu giả. Không cách nào đạt mốc 2,5–7,5% thì vẫn in p của khối 3 năm, kèm câu "p này chưa đủ tin cậy, không gọi là có ý nghĩa thống kê"; mọi câu đọc đổi thành không kết luận (người dùng chốt 24/12).

Nhãn A–D của bước 4 và 5 KHÔNG chặn bước này (V4). Nhãn dưới mức B hoặc trái dấu với bài gốc thì gọi phần so sánh là "hai đặc tả mô phỏng trên dữ liệu chung".

Quy ước (những chỗ SUA_DOI.md không nói):
- Mỗi loại nợ có MỘT biến kết quả dùng chung cho mọi hồi quy: cắt đuôi theo bài đã định nghĩa nó (nông nghiệp 0,5% và 99,5%; toàn ngân hàng 1% và 99%), phân vị tính trên hợp của hai mẫu riêng.
- Biến kiểm soát của VW cắt đuôi 1% và 99% trên mẫu riêng của cách VW rồi giữ nguyên giá trị đó ở mọi tập. "Nợ xấu năm trước" là chính loại nợ đang xét, cắt cùng ngưỡng với biến kết quả.
- Mưa đi theo cách gán địa bàn (hạt trụ sở hoặc mạng chi nhánh), năm t−1.
- Mọi dòng có trọng số 1. Dòng lẻ (ngân hàng hoặc năm chỉ có một dòng) bị bỏ, lặp tới khi ổn định.
- "Vùng" trong phép đo quán tính của phần dư là bang đặt trụ sở."""
import copy, sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import t as tdist
sys.path.insert(0, str(Path(__file__).resolve().parent))
import loi as L
VW, JIO = L.nap("4_dung_VW.py"), L.nap("5_dung_JIO.py")

NAM_D = (2002, 2019); NAM_NHIET = list(range(NAM_D[0] - 1, NAM_D[1])); LOAI = dict(nn="nợ xấu vay sản xuất nông nghiệp", nh="nợ xấu toàn ngân hàng"); VAI = dict(nn="CHÍNH", nh="LẶP LẠI")
DAY = 2 ** len(L.YEU_TO) - 1                                                   # DAY: mọi lựa chọn theo V; 0: mọi lựa chọn theo J
NONG = dict(V=["ngay30"], M=["ngaym30"], J=["gdd", "edd"]); TANG = dict(ngay30="ngay29", ngaym30="ngaym29", gdd="gdd_p1", edd="edd_p1"); MUA = ["mua", "mua2"]          # TANG: cột sau khi cộng 1°C (đếm trên 30 sau khi cộng 1°C cũng là đếm trên 29)
KIEM = {"D0": (("v0", "j0"), (1, -1)), "D1": (("v1", "j1"), (1, -1)), "D0 − D1": (("v0", "j0", "v1", "j1"), (1, -1, -1, 1)), "D★": (("vs", "js"), (1, -1))}
BA_PHEP = ("D0", "D1", "D0 − D1")                                              # ba giả thuyết có phép kiểm riêng; D★ chỉ có khoảng, dựng bằng cách đã chọn cho D0
KHOA_KHOI = {f"ii{k}": k for k in (*L.KHOI_CHON, *L.KHOI_IN)}                    # tên các bản của cách (ii) theo độ dài khối: ii2, ii3 đem chọn; ii1 (từng năm), ii6 chỉ in cạnh
CHON_DUOC = ("i",) + tuple(f"ii{k}" for k in L.KHOI_CHON); TEN_CACH = dict(i="gộp vào một hồi quy, sai số cụm hai chiều", ii="tráo có ràng buộc", ii1="tráo từng năm, có ràng buộc", ii2="tráo khối 2 năm, có ràng buộc", ii3="tráo khối 3 năm, có ràng buộc", ii6="tráo khối 6 năm, có ràng buộc")


def hoan_vi(R, seed=L.HAT_GIONG, cac=tuple(KHOA_KHOI)): return {k: L.hoan_vi_khoi(R, NAM_NHIET, KHOA_KHOI[k], seed) for k in cac}


# ------------------------------------------------------------------ Connecticut: danh sách dòng bị loại, tính một lần
def dong_ct(B, cj):
    """Mọi cặp cert × nam (2002–2019) phải loại, kèm lý do. Nhìn trên bảng gốc, trước khi ghép và trước khi chuẩn hoá trọng số."""
    ts = B["trong_so"]; thieu = [c for c in ("co_ct", "tien_gui_ct") if c not in ts]
    if thieu: L.dung(f"bảng trong_so thiếu cột {thieu}. Chạy lại 3_trong_so.py bản mới.")
    g = pd.concat([B[t].loc[B[t].nam.between(*NAM_D), ["cert", "nam", "fips", "stalp"]] for t in ("vw_nam", "jio_nam")]); g["tru_so"] = g.fips.fillna("").astype(str).str.startswith("09") | (g.stalp == "CT"); d = g.groupby(["cert", "nam"], as_index=False).tru_so.max()
    c = ts[(ts.co_ct == 1) | (ts.tien_gui_ct > 0) | ts.fips.astype(str).str.startswith("09")][["cert", "nam"]].drop_duplicates(); c = set(zip(c.cert, c.nam)); d["chi_nhanh"] = [k in c for k in zip(d.cert, JIO.nam_trong_so(d.nam, 1, cj["tre"]))]
    d = d[d.tru_so | d.chi_nhanh].reset_index(drop=True); d["ly_do"] = np.where(d.tru_so, "trụ sở", "chỉ có chi nhánh"); return d[["cert", "nam", "ly_do"]]


# ------------------------------------------------------------------ ghép dữ liệu
def ghep(B, cv, cj, nguon_ngay="nclim", ct=None, nen=L.NEN_THOI_TIET):
    """Một bảng cert × nam 2002–2019 có đủ thứ cho hai cách làm và hai loại nợ, cùng thời tiết t−1 theo hai cách gán. cv, cj: cách hiểu đã chốt của VW và JIO.
    nguon_ngay: "nclim" = số ngày nóng lấy từ NOAA như mọi biến khác (bản chính); "prism" = riêng số ngày nóng lấy từ PRISM. ct: danh sách của dong_ct().
    nen: (năm đầu, năm cuối) của nhiệt dùng để tính mức tăng khi +1°C cho từng hạt; None = tính trên chính thời tiết trong mẫu (bản đối chứng)."""
    ct = dong_ct(B, cj) if ct is None else ct; v = B["vw_nam"]; w = VW.bien_ngan_hang(v, cv); w["o_VW"] = (v.cb == 1).to_numpy() & ((v.mau_vw == 1).to_numpy() if "mau_vw" in v else True); w = VW.ghep_vi_mo(w[w.nam.between(*NAM_D)].copy(), B["vi_mo"]).replace([np.inf, -np.inf], np.nan)
    p = B["nhiet_prism"]; w["y_nh"], w["yl_nh"] = 100 * w.npl, 100 * w.npl_tre
    j = B["jio_nam"]; j = j[j.nam.between(NAM_D[0] - 1, NAM_D[1])]; ok = j[(j.so_quy == 4) & (j.co_bao == 1) & (j.du_no_nn_tb4 > 0) & j.ty_le_bp.notna()][["cert", "nam", "ty_le_bp"]]
    jl, _ = JIO.loc_ngan_hang(B["jio_nam"], cj["nguong"], cj["nguon"], cj["nn"]); jl = jl[jl.nam.between(*NAM_D)][["cert", "nam"]].assign(o_JIO=True)
    d = w.merge(ok.rename(columns=dict(ty_le_bp="y_nn")), on=["cert", "nam"], how="left").merge(ok.assign(nam=ok.nam + 1).rename(columns=dict(ty_le_bp="yl_nn")), on=["cert", "nam"], how="left").merge(jl, on=["cert", "nam"], how="outer").merge(ct, on=["cert", "nam"], how="left")
    d["o_JIO"], d["o_VW"] = d.o_JIO.eq(True), d.o_VW.eq(True); ung = d.o_JIO | d.o_VW; la = d.ly_do.notna(); mat = d[ung & la]; giu = d[ung & ~la].cert.unique()
    dem = [dict(ly_do=k, dong=int((mat.ly_do == k).sum()), ngan_hang=int(mat[mat.ly_do == k].cert.nunique()), ngan_hang_mat_han=int((~pd.Series(mat[mat.ly_do == k].cert.unique()).isin(giu)).sum())) for k in ("trụ sở", "chỉ có chi nhánh")]; dem.append(dict(ly_do="cả hai", dong=len(mat), ngan_hang=int(mat.cert.nunique()), ngan_hang_mat_han=int((~pd.Series(mat.cert.unique()).isin(giu)).sum())))
    d = d[~la].drop(columns="ly_do").sort_values(["cert", "nam"], ignore_index=True); m, g = cj["mua"], cj["gdd"]; e = "lt_" if g == "lt_" else ""
    t = {f"gdd_{g}{m}": "gdd", f"edd_{e}{m}": "edd", f"mua_{m}": "mua", f"gdd_{g}{m}_p1": "gdd_p1", f"edd_{e}{m}_p1": "edd_p1", "ngay30": "ngay30", "ngay29": "ngay29"}
    if m != "m12" and nguon_ngay == "nclim": t |= {f"ngay30_{m}": "ngaym30", f"ngay29_{m}": "ngaym29"}
    if nguon_ngay not in ("nclim", "prism"): raise ValueError(nguon_ngay)
    n = B["nhiet_nam"]
    def lay(a, b):
        h = n.loc[n.nam.between(a, b), ["fips", "nam", *t]].rename(columns=t); return h if nguon_ngay == "nclim" else h.drop(columns=["ngay30", "ngay29"]).merge(p.loc[p.nam.between(a, b), ["fips", "nam", "ngay30", "ngay29"]], on=["fips", "nam"], how="outer")
    bd = L.BanDo(lay(NAM_NHIET[0], NAM_NHIET[-1]), list(t.values())).them("mua2", lambda b: b["mua"] ** 2)
    G = dict(ts=L.gan_tru_so(d.fips, d.nam, bd), mg=L.gan_mang(d.cert, d.nam, JIO.nam_trong_so(d.nam, 1, cj["tre"]), JIO.bang_trong_so(B["trong_so"], cj["tre"]), cj["tron"], bd)); X = {k: pd.DataFrame(g.cot(bd, bd.cot, lambda t: t - 1), columns=bd.cot) for k, g in G.items()}
    thieu = np.isnan(bd.M).any(1); cong = lambda b: np.column_stack([(b[TANG[c]] - b[c]).mean(1) if c in TANG else np.zeros(len(b.hat)) for c in bd.cot]); nam_nen = None
    if nen:                                                                    # mức tăng của từng hạt trên các năm nền; hạt thiếu số ở một năm nền thì coi là thiếu
        z = L.BanDo(lay(*nen), list(t.values()), bd.hat); nam_nen = (int(z.nam[0]), int(z.nam[-1]))
        if nam_nen != tuple(nen): L.dung(f"bảng nhiệt không có đủ các năm nền {nen[0]}–{nen[1]} (chỉ có {nam_nen[0]}–{nam_nen[1]})")
        inc = cong(z); thieu = thieu | np.isnan(inc)
    thieu = thieu.astype(float); T = {k: pd.DataFrame(g.W @ thieu > 0, columns=bd.cot) for k, g in G.items()}          # dòng có hạt thiếu số ở bất kỳ năm nào đem tráo thì không dùng được cho phép tráo
    tang = {k: pd.DataFrame(np.where(g.du[:, None], g.W @ inc, np.nan), columns=bd.cot) if nen else pd.DataFrame({c: X[k][TANG[c]] - X[k][c] if c in TANG else 0.0 for c in bd.cot}) for k, g in G.items()}          # mức tăng khi +1°C của từng dòng
    return dict(d=d, bd=bd, G=G, X=X, thieu=T, tang=tang, nen=nen, nam_nen=nam_nen, mua=m, ct=dem, co_M="ngaym30" in bd.cot, nho={})


def tap_dong(Q, loai):
    """Bốn tập dòng của một loại nợ: V, J (mẫu riêng), I (phần chung), K (tập khoá của 16 hồi quy). Chỉ số tính trên Q["d"]."""
    d, X, T = Q["d"], Q["X"], Q["thieu"]; y, yl = d[f"y_{loai}"], d[f"yl_{loai}"]; ks = [c for c in VW.KIEM_SOAT if c != "npl_tre"]; co = lambda k, cot: (X[k][cot].notna().all(axis=1) & ~T[k][cot].any(axis=1)).to_numpy(); c_, n_ = d.cert.to_numpy(), d.nam.to_numpy()
    dd = [x for c in NONG["J"] for x in (c, TANG[c])] + MUA; ng = ["ngay30", "ngay29"]; tat = Q["bd"].cot
    def bo(k): i = np.flatnonzero(k); return i[L.bo_dong_le_lap(c_[i], n_[i])] if len(i) else i
    kv = (d.o_VW & d[ks].notna().all(axis=1) & y.notna() & yl.notna()).to_numpy() & co("ts", ng); kj = (d.o_JIO & y.notna()).to_numpy() & co("mg", dd); V, J = bo(kv), bo(kj); z = np.zeros(len(d), bool); a, b = z.copy(), z.copy(); a[V] = True; b[J] = True
    I = bo(a & b); z[I] = True; K = bo(z & co("ts", tat) & co("mg", tat)); return dict(V=V, J=J, I=I, K=K, hop=kv | kj, kv=kv, bang_nhau=len(I) == len(K))


def bien(Q, loai, tap, them=None):
    """Biến kết quả (bp) và biến kiểm soát đã cắt đuôi. them: hai mảng (năm t, năm t−1) cộng vào nợ xấu trước khi cắt đuôi; chỉ dùng để cài tác động trên dữ liệu giả."""
    d = Q["d"]; y, yl = d[f"y_{loai}"], d[f"yl_{loai}"]
    if them is not None:
        if not L.la_gia(): raise RuntimeError("chỉ được cài thêm tác động trên dữ liệu giả")
        y, yl = y + them[0], yl + them[1]
    p = 0.005 if loai == "nn" else 0.01; ng = np.nanquantile(y[tap["hop"]], [p, 1 - p]); o = dict(y=y.clip(*ng).to_numpy(), npl_tre=yl.clip(*ng).to_numpy())
    for c in VW.KIEM_SOAT:
        if c != "npl_tre": o[c] = (d[c] if c in ("gdp", "that_nghiep") else d[c].clip(*np.nanquantile(d.loc[tap["kv"], c], [.01, .99]))).to_numpy(float)
    return dict(y=o["y"], ks=np.column_stack([o[c] for c in VW.KIEM_SOAT]), nguong=(float(ng[0]), float(ng[1])))


# ------------------------------------------------------------------ hồi quy và bảng chéo của một tập dòng
def tang_that(Q, tap, ten, g, cot):
    """Mức tăng trung bình khi +1°C trên tập dòng `ten`; 0 cho mưa."""
    k = ("that", id(tap), ten, g, tuple(cot))
    if k not in Q["nho"]: Q["nho"][k] = Q["tang"][g][list(cot)].iloc[tap[ten]].mean().to_numpy(float)
    return Q["nho"][k]


def tang_trao(Q, tap, ten, g, cot):
    """Như trên nhưng cho mọi cặp (năm kết quả, năm bản đồ). Mức tăng tính từ các năm nền thì không đổi theo bản đồ; tính trong mẫu (bản đối chứng) thì tính lại ở từng lượt tráo."""
    k = ("trao", id(tap), ten, g, tuple(cot))
    if k not in Q["nho"] and Q["nen"]: v, n_ = Q["tang"][g][list(cot)].iloc[tap[ten]], Q["d"].nam.iloc[tap[ten]].to_numpy(); Q["nho"][k] = np.repeat((v.groupby(n_).sum() / len(v)).to_numpy()[:, None, :], len(NAM_NHIET), 1)
    if k not in Q["nho"]: Q["nho"][k] = L.bang_tang(Q["G"][g].con(tap[ten]), Q["bd"], [(TANG[c], c) if c in TANG else None for c in cot], NAM_NHIET)
    return Q["nho"][k]


class BoDong:
    """Một tập dòng của một loại nợ. Phần khử, biến kết quả đã khử và bảng chéo chỉ lập một lần rồi dùng chung cho các hồi quy trên tập đó."""
    def __init__(self, Q, tap, ten, B, ve, kieu_nut="phan_vi"):
        self.Q, self.tap, self.ten, self.i, self.nut = Q, tap, ten, tap[ten], kieu_nut; self.d = Q["d"].iloc[self.i]; self.cert, self.nam = self.d.cert.to_numpy(), self.d.nam.to_numpy(); self.mau = self.d[["cert", "nam"]]
        self.ve = L.ve_gia(self.mau) if ve == "GIẢ" else ve.mau_con(self.mau); self._bc, self._khu, self._G, self._X = {}, {}, {}, {}; self._dat(B)

    def _dat(self, B): self.y, self.ks, self._y = B["y"][self.i], B["ks"][self.i], {}

    def doi_bien(self, B):
        """Cùng tập dòng và thời tiết, biến kết quả khác. Phần nào không dính tới biến kiểm soát (có nợ xấu năm trước) thì dùng lại."""
        o = copy.copy(self); o._khu, o._G, o._X = ({k: v for k, v in x.items() if not k[-1]} for x in (self._khu, self._G, self._X)); o._dat(B); return o

    def khu(self, nam_fe, ks):
        """Ngân hàng + (hiệu ứng năm hoặc đường cong) + (biến kiểm soát của VW nếu ks). Trả phần khử đã mở bằng vé và biến kết quả đã khử."""
        k = (nam_fe, ks)
        if k not in self._khu:
            Z = ([] if nam_fe else [L.ns(self.nam, L.nut_ns(self.nam, self.nut))]) + ([self.ks] if ks else []); u = L.Khu(self.cert, self.nam if nam_fe else None, np.column_stack(Z) if Z else None).mo_nong(self.ve, self.mau); u.dat_nam_cum(self.nam); self._khu[k] = u
        if k not in self._y: self._y[k] = self._khu[k](self.y)
        return self._khu[k], self._y[k]

    def cach(self, nhiet, gan, tg, ks):
        """Một hồi quy. nhiet: "V", "M" hoặc "J"; gan, tg, ks: 1 = theo V (hạt trụ sở, hiệu ứng năm, biến kiểm soát của VW), 0 = theo J (mạng chi nhánh, đường cong, mưa)."""
        g = "ts" if gan else "mg"; ten = NONG[nhiet] + ([] if ks else MUA); u, yk = self.khu(tg, ks); k = (g, tuple(ten), tg, ks)
        if k not in self._X: self._X[k] = u(self.Q["X"][g][ten].to_numpy(float)[self.i])
        c = L.MotCach(u, self.cert, self.nam, None, self.Q["X"][g][ten].to_numpy(float)[self.i], ten, tang_that(self.Q, self.tap, self.ten, g, ten), yk, self._X[k]); c.g, c.khoa = g, (tg, ks); return c

    def to_hop(self, m): return self.cach("V" if m & 1 else "J", m >> 1 & 1, m >> 2 & 1, m >> 3 & 1)          # thứ tự bit theo L.YEU_TO

    def trao(self, c, cot, *P):
        """TraoD của hồi quy c, một bản cho mỗi bộ hoán vị trong P. cot: các cột thời tiết đưa vào bảng chéo."""
        k = (c.g, tuple(cot))
        if k not in self._bc: self._bc[k] = L.BangCheo(self.Q["G"][c.g].con(self.i), self.Q["bd"], cot, 1, NAM_NHIET, L.Khu(self.cert))
        bc = self._bc[k]; kk = k + c.khoa
        if kk not in self._G: self._G[kk] = bc.dat_khu(c.m.khu)
        t = L.TraoD(bc, self._G[kk], bc.cheo_y(c.m.y), c.ten, tang_trao(self.Q, self.tap, self.ten, c.g, c.ten)); r = [t.trao(bc.vi_tri(p)) for p in P]; return r if len(r) > 1 else r[0]


def dung_khoi(Q, loai, tap, B, ve, P, kieu_nut="phan_vi", du=True, bo=None):
    """Mọi thứ phải tính cho một loại nợ. ve: vé, hoặc chữ "GIẢ" trong các phép thử. du: có chạy 16 hồi quy (và 8 hồi quy của M) hay không. P: danh sách hoán vị năm, hoặc dict tên → danh sách (mỗi độ dài khối một dãy, kết quả tách theo F["lat"]); None thì bỏ phần tráo. bo: bốn BoDong của lần trước, để dùng lại khi chỉ đổi biến kết quả."""
    lat = {"ii": slice(None)}
    if isinstance(P, dict): v = np.cumsum([0] + [len(x) for x in P.values()]); lat = {k: slice(int(a), int(b)) for k, a, b in zip(P, v, v[1:])}; P = [x for y in P.values() for x in y]
    if bo is None: bo = {k: BoDong(Q, tap, k, B, ve, kieu_nut) for k in ("V", "J", "I")}; bo["K"] = bo["I"] if tap["bang_nhau"] else BoDong(Q, tap, "K", B, ve, kieu_nut)
    else: bo = {k: bo[k].doi_bien(B) for k in ("V", "J", "I")} | ({} if tap["bang_nhau"] else {"K": bo["K"].doi_bien(B)}); bo.setdefault("K", bo["I"])
    ngay, dd = NONG["V"], NONG["J"] + MUA; ca = ngay + (NONG["M"] if Q["co_M"] else []) + dd; ci = lambda x: ca if du and tap["bang_nhau"] else x
    K = dict(v0=bo["V"].to_hop(DAY), j0=bo["J"].to_hop(0), v1=bo["I"].to_hop(DAY), j1=bo["I"].to_hop(0)); T = {} if P is None else dict(v0=bo["V"].trao(K["v0"], ngay, P), j0=bo["J"].trao(K["j0"], dd, P), v1=bo["I"].trao(K["v1"], ci(ngay), P), j1=bo["I"].trao(K["j1"], ci(dd), P))
    for a, b in (("vs", "v0"), ("js", "j0")): c = K[b]; K[a] = c.voi_tang(tang_that(Q, tap, "I", c.g, c.ten)); T |= {} if P is None else {a: T[b].voi_tang(tang_trao(Q, tap, "I", c.g, c.ten))}          # D★: cùng hệ số, mức tăng lấy trên I
    F = dict(bo=bo, K=K, T=T, C={}, TC={}, M={}, TM={}, thieu=[], lat=lat)
    if du:
        for loai_, noi_, tc, khoa in [("C", "to_hop", "TC", range(DAY + 1))] + ([("M", "cach", "TM", range(DAY // 2 + 1))] if Q["co_M"] else []):
            for m in khoa:
                try: c = bo["K"].to_hop(m) if loai_ == "C" else bo["K"].cach("M", m & 1, m >> 1 & 1, m >> 2 & 1); F[loai_][m] = c; F[tc][m] = None if P is None else bo["K"].trao(c, ca, P)
                except (ValueError, np.linalg.LinAlgError) as e: F["thieu"].append(f"{'tổ hợp' if loai_ == 'C' else 'tổ hợp có M'} {m:04b}: {e}")
    return F


def ma_K(F):
    """Mã băm bộ khoá của từng hồi quy trong 16 (và 8). Khác nhau thì dừng: chia phần trên những tập khoá khác nhau là vô nghĩa."""
    h = {f"{a}{m}": L.van_tay(pd.DataFrame(dict(cert=c.cert, nam=c.nam))) for a in "CM" for m, c in F[a].items()}
    if len(set(h.values())) > 1: raise RuntimeError(f"các hồi quy không cùng tập khoá K: {h}")
    return next(iter(h.values()), None)


def kiem_D(F, khoang_ii=True, cac=tuple(KIEM), T0=None):
    """D, sai số, p và khoảng theo cả hai cách kiểm cho từng hiệu trong `cac`. T0: bảng tráo của nhánh đối chiếu (mọi năm phải đổi chỗ), chỉ để in cạnh."""
    K, T, ra = F["K"], F["T"], {}
    for ten in cac:
        kh, h = KIEM[ten]; g = L.Gop([K[k] for k in kh]); se = float(g.se(h)[0]); Z = {c: L.KiemTrao([T[k].lat(s) for k in kh], h) for c, s in F["lat"].items()}; q = next(iter(Z.values())); D = float(sum(a * K[k].ma for a, k in zip(h, kh)))
        if abs(D - q.D) > 1e-6 * max(1, q.co): raise RuntimeError(f"{ten}: hai đường tính ra hai số khác nhau ({D}, {q.D})")
        c = tdist.ppf(.975, g.df) * se; ra[ten] = dict(D=D, se=se, df=g.df, p_i=L.p_hai_phia(D, se, g.df), lo_i=D - c, hi_i=D + c, sua_am=g.sua_am, chung=q.tac_dong_rang_buoc(0.0))
        for a, z in Z.items(): lo, hi = z.khoang() if khoang_ii else (np.nan, np.nan); ra[ten] |= {f"p_{a}": z.p(0.0), f"lo_{a}": lo, f"hi_{a}": hi}
        if T0: ra[ten]["p_ii_cu"] = L.KiemTrao([T0[k] for k in kh], h).p(0.0)
    return ra


def chia_phan(F, co_M, ca_nam=True):
    """Bốn phần đóng góp, đi từ J sang V, cộng lại bằng V − J trên K; phần nhiệt tách thành cửa sổ tháng (V − M) và cách đo (M − J) với cùng trọng số Shapley. Khoảng: trừ tác động của chính từng hồi quy rồi tráo chung một hoán vị; mỗi độ dài khối một khoảng (lo_ii2, lo_ii3…). ca_nam: mùa của J là cả năm. Mùa ngắn hơn mà không có M (nguồn PRISM) thì không tách phần nhiệt: trả None."""
    A = L.ma_tran_shapley(len(L.YEU_TO)); n = DAY + 1; th = np.array([F["C"][m].ma for m in range(n)]); ng = np.stack([F["TC"][m].nhieu() for m in range(n)]); phi, N = A @ th, A @ ng; V_J = th[DAY] - th[0]
    if abs(phi.sum() - V_J) > 1e-8 * max(1, np.abs(th).max()): raise RuntimeError("các phần đóng góp không cộng lại đúng bằng V − J trên K")
    def muc(y, a, b):
        z = dict(yeu_to=y, phan=float(a))
        for k, s in F["lat"].items(): z[f"lo_{k}"], z[f"hi_{k}"] = L.khoang_doi(a, b[s])
        return z
    phan = [muc(y, phi[j], N[j]) for j, y in enumerate(L.YEU_TO)]; w = {m: A[0, m] for m in range(n)}          # A[0]: hàng của "đo nhiệt"; bit 0 bật là V, tắt là J
    if co_M:
        tM, nM = np.array([F["M"][m].ma for m in range(n // 2)]), np.stack([F["TM"][m].nhieu() for m in range(n // 2)]); wv = np.array([w[2 * m + 1] for m in range(n // 2)])
        cua, do = wv @ (th[1::2] - tM), wv @ (tM - th[0::2]); nc, nd = wv @ (ng[1::2] - nM), wv @ (nM - ng[0::2])
    elif not ca_nam: return phan, None, float(V_J)
    else: cua, do, nc, nd = 0.0, phi[0], 0 * N[0], N[0]                        # mùa của J là cả năm: M trùng thước đo của V
    if abs(cua + do - phi[0]) > 1e-8 * max(1, np.abs(th).max()): raise RuntimeError("hai phần của nhiệt không cộng lại đúng bằng phần nhiệt")
    return phan, [muc("cua_so", cua, nc), muc("cach_do", do, nd)], float(V_J)


def tinh(Q, loai, ve, P, kieu_nut="phan_vi", du=True, khoang_ii=True, P0=None, them=None, tap=None, bo=None):
    """Mọi con số của một loại nợ: D0, D★, D1, D0 − D1 với cả hai cách kiểm và hai khoảng; |D0| − |D1|; 16 hồi quy, phần đóng góp; quán tính phần dư theo bang. Trả thêm F để dùng lại."""
    tap = tap or tap_dong(Q, loai); B = bien(Q, loai, tap, them); F = dung_khoi(Q, loai, tap, B, ve, P, kieu_nut, du, bo); K = F["K"]; T0 = None
    if P0 is not None: bo_ = F["bo"]; ca = NONG["V"] + (NONG["M"] if Q["co_M"] else []) + NONG["J"] + MUA; ci = lambda x: ca if du and tap["bang_nhau"] else x; T0 = dict(v0=bo_["V"].trao(K["v0"], NONG["V"], P0), j0=bo_["J"].trao(K["j0"], NONG["J"] + MUA, P0), v1=bo_["I"].trao(K["v1"], ci(NONG["V"]), P0), j1=bo_["I"].trao(K["j1"], ci(NONG["J"] + MUA), P0)); T0 |= {a: T0[b].voi_tang(tang_trao(Q, tap, "I", K[b].g, K[b].ten)) for a, b in (("vs", "v0"), ("js", "j0"))}
    ra = kiem_D(F, khoang_ii, T0=T0); D0, Ds, D1, D01 = (ra[k]["D"] for k in ("D0", "D★", "D1", "D0 − D1"))
    if abs(D01 - ((D0 - Ds) + (Ds - D1))) > 1e-10 * max(1, max(abs(c.ma) for c in K.values())): raise RuntimeError("D0 − D1 không bằng (D0 − D★) + (D★ − D1)")
    kq = dict(D=ra, tach=dict(do_doi_tap_tinh=D0 - Ds, do_uoc_luong_lai=Ds - D1), khoang_cach=L.co_lai(D0, D1), cach={k: dict(tac_dong=c.ma, n=c.n, so_nh=c.so_nh, **{f"phan_{a}": b for a, b in c.phan.items()}) for k, c in K.items()}, n_I=len(tap["I"]), n_K=len(tap["K"]), F=F, tap=tap)
    kq["quan_tinh"] = {k: L.quan_tinh_vung(K[k].m.u, K[k].nam, F["bo"][b].d.fips.fillna("00000").str[:2]) for k, b in (("v0", "V"), ("j0", "J"))}
    if du:
        kq["ma_K"], kq["thieu"] = ma_K(F), F["thieu"]
        kq["hq16"] = [dict(m=m, nhiet="V" if m & 1 else "J", gan=m >> 1 & 1, tg=m >> 2 & 1, ks=m >> 3 & 1, tac_dong=c.ma, se=float(L.Gop([c]).se([1])[0]), n=c.n, so_nh=c.so_nh, **{f"phan_{a}": b for a, b in c.phan.items()}) for m, c in F["C"].items()] + [dict(m=m, nhiet="M", gan=m & 1, tg=m >> 1 & 1, ks=m >> 2 & 1, tac_dong=c.ma, se=float(L.Gop([c]).se([1])[0]), n=c.n, so_nh=c.so_nh, **{f"phan_{a}": b for a, b in c.phan.items()}) for m, c in F["M"].items()]
        kq["phan"], kq["tach_nhiet"], kq["V_J_K"] = (None, None, None) if F["thieu"] else chia_phan(F, Q["co_M"], Q["mua"] == "m12"); kq["co_I_K"] = None if F["thieu"] else kq["V_J_K"] - D1
        if Q["co_M"]: X = Q["X"]["ts"].iloc[tap["K"]]; kq["ngay_khac"] = float((X.ngay30 - X.ngaym30).mean())
    return kq


# ------------------------------------------------------------------ đọc hiệu chuẩn và viết thành lời
ma_code = L.ma_code


def hieu_chuan(noi=print):
    """Kết quả của 7a_hieu_chuan.py trong CHÍNH thư mục kết quả này, và phải do đúng bản code này lập ra."""
    h = L.doc_ket_qua("hieu_chuan/D_hieu_chuan.json")
    if h is None: noi("Chưa có hieu_chuan/D_hieu_chuan.json trong thư mục kết quả: mọi phép kiểm sẽ ghi 'chưa kiểm được'. Chạy 7a_hieu_chuan.py trước."); return None
    if h["ma_code"] != ma_code(): noi("Hiệu chuẩn trong thư mục kết quả do một bản code khác lập ra, nên không dùng: mọi phép kiểm sẽ ghi 'chưa kiểm được'. Chạy lại 7a_hieu_chuan.py."); return None
    if not h.get("du_so_bo"): noi(f"Hiệu chuẩn chỉ có {h.get('so_bo')} bộ giả, ít hơn mức tối thiểu 1.000: " + ("chấp nhận vì đang chạy dữ liệu giả." if L.la_gia() else "không dùng.")); return h if L.la_gia() else None
    return h


so = lambda x, k=1: f"{x:.{k}f}".replace(".", ",").replace("-", "−")


CAU_YEU = "p này chưa đủ tin cậy, không gọi là có ý nghĩa thống kê"


def ty_le_bao_nham(h, loai, c):
    """Tỷ lệ báo nhầm của cách c, đo trên bộ giả mới, ở hai tình huống, viết thành chữ."""
    b = h[loai][c]["bao_nham_moi"]; return f"trên dữ liệu giả cách này báo nhầm {so(100 * b['0'])}% khi hai tác động cùng bằng 0 và {so(100 * b['5'])}% khi cùng bằng 5 bp (đúng ra 5%)"


def doc_mot_hieu(ten, loai, a, hc):
    """Áp kết quả hiệu chuẩn cho một hiệu: dùng cách nào, p nào, khoảng nào, câu nào được viết. D★ dùng cách đã chọn cho D0 và không có p. tin: cách đó có đạt mốc báo nhầm không."""
    if hc is None: return dict(cach="chưa kiểm được", tin=None, p=None, lo=None, hi=None, doc=f"chưa kiểm được (chưa có hiệu chuẩn dùng được của lần chạy này); {ten} = {so(a['D'], 2)} bp")
    h = hc["kiem"]["D0" if ten == "D★" else ten]; c, tin = h["cach"], bool(h["dat"])
    k = hc["khoang"][loai][ten]; lo, hi = (a[f"lo_{c}"], a[f"hi_{c}"]) if k["in_khoang"] else (None, None); them = "" if k["in_khoang"] else f"; không in khoảng: độ phủ trên dữ liệu giả ngoài 92,5%–97,5% ({k['mo_ta']})"
    if ten == "D★": return dict(cach=c, tin=tin, p=None, lo=lo, hi=hi, doc=f"giữ hai bộ hệ số, +1°C tính trên cùng tập dòng: {so(a['D'], 2)} bp" + them)
    p, d80 = a[f"p_{c}"], h[loai][c]["D80_se"]; duoi = f"p = {so(p, 3)}, cách ({c}): {TEN_CACH[c]}"; nm = h[loai][c]["luoi_max"]; bat = (f"phép này chỉ bắt được hiệu từ {so(d80 * a['se'])} bp trở lên (công suất 80%: {so(d80)}" if d80 is not None else f"phép này chưa bắt được cả hiệu {so(nm * a['se'])} bp, mức lớn nhất đã thử (công suất dưới 80% ở {so(nm)}") + " lần sai số, bội số đo trên dữ liệu giả, sai số của dữ liệu này)"
    if not tin: s = f"KHÔNG KẾT LUẬN: {ten} = {so(a['D'], 2)} bp ({duoi}); {CAU_YEU}: {h['ly_do']}"
    elif p <= L.MUC: s = f"hai cách làm cho kết quả khác nhau trên dữ liệu này: {ten} = {so(a['D'], 2)} bp ({duoi})" if ten != "D0 − D1" else f"phần do hai bên dùng mẫu ngân hàng khác nhau khác 0: {so(a['D'], 2)} bp ({duoi})"
    else: s = (f"chưa thấy hai cách làm cho kết quả khác nhau ({duoi}); {bat}. Không có nghĩa là hai bài giống nhau" if ten != "D0 − D1" else f"chưa thấy việc dùng mẫu ngân hàng khác nhau làm đổi hiệu ({duoi}); {bat}")
    them = f"; {ty_le_bao_nham(h, loai, c)}" + them; pk = {k: a[f"p_ii{k}"] for k in (1, *L.KHOI_CHON) if f"p_ii{k}" in a}; khac = len({q <= L.MUC for q in pk.values()}) > 1; them += "; " + ("p theo độ dài khối" if not tin else "đổi độ dài khối thì kết luận ở mức 5% ĐỔI" if khac else "đổi độ dài khối thì kết luận ở mức 5% không đổi") + " (" + ", ".join(f"{k} năm: p = {so(q, 3)}" for k, q in pk.items()) + ")" if pk else ""
    lo_, hi_ = h[loai].get("se_5", -np.inf), h[loai].get("se_95", np.inf); them += "" if lo_ <= a["se"] <= hi_ else f"; sai số {so(a['se'], 2)} bp nằm ngoài dải {so(lo_, 2)}–{so(hi_, 2)} bp đã thử trên dữ liệu giả, nên tỷ lệ báo nhầm đã đo có thể không đúng cho dữ liệu này"
    return dict(cach=c, tin=tin, p=p, lo=lo, hi=hi, doc=s + them)


def cho_phan(d1, ten_ban):
    """Phần đóng góp nằm ở bảng nào (CHỐT CHÍN ĐIỂM). d1: kết quả doc_mot_hieu của D1. Trả (bảng, lý do)."""
    if d1["lo"] is None: return "phụ lục", "D1 chưa kiểm được hoặc không có khoảng 95% dùng được"
    if not d1["tin"]: return "phụ lục", "phép kiểm D1 báo nhầm ra ngoài 2,5%–7,5% trên dữ liệu giả nên p chưa đủ tin cậy"
    t = f"khoảng 95% của D1 là [{so(d1['lo'], 2)}; {so(d1['hi'], 2)}]"
    if d1["lo"] <= 0 <= d1["hi"]: return "phụ lục", t + ", có chứa 0"
    return ("chính", t + ", không chứa 0") if ten_ban == "bản chính" else ("phụ lục", t + ", không chứa 0, nhưng đây là bản chạy thêm")


def doc_quan_tinh(qt, loai, hc):
    """So quán tính phần dư theo bang với đúng số đó trên dữ liệu giả ở ba mức 0,5; 0,7; 0,85. Chỉ để cảnh báo. Ba số trên dữ liệu giả không tăng dần thì không nói gần mức nào."""
    ra = {}
    for k, ten in (("v0", "cách VW"), ("j0", "cách JIO")):
        moc = {float(r): z[loai][k] for r, z in (hc or {}).get("quan_tinh", {}).items()}
        if not moc: ra[k] = dict(ten=ten, do_duoc=qt[k]); continue
        v = [moc[r]["tb"] for r in sorted(moc)]; tang = all(x < y for x, y in zip(v, v[1:])); gan = min(moc, key=lambda r: abs(moc[r]["tb"] - qt[k])) if tang else None; vuot = qt[k] > max(v); ra[k] = dict(ten=ten, do_duoc=qt[k], gan_thiet_lap=gan, moc={str(r): z["tb"] for r, z in moc.items()}, canh_bao="phần dư theo bang có quán tính cao hơn mọi mức đã thử trên dữ liệu giả (0,5; 0,7; 0,85): phép kiểm có thể báo nhầm nhiều hơn mức đã đo" if vuot else "")
    return ra


# ------------------------------------------------------------------ chạy
def mo_cua(noi, B=None):
    """Cần kết quả của bước 4 và 5, và mẫu dựng lại phải trùng từng khoá với mẫu đã chốt. Nhãn B, C hay D không chặn."""
    k = {b: L.doc_ket_qua(f"muc_{b}.json") for b in ("VW", "JIO")}
    for b, buoc in (("VW", 4), ("JIO", 5)):
        if k[b] is None: noi(f"DỪNG: chưa có muc_{b}.json. Chạy bước {buoc} trước."); return None
    B = B or {**VW.doc_bang(), **JIO.doc_bang()}; ve = L.mo_lai("VW", VW.dung_mau(B, k["VW"]["cach"])[0]); vj = L.mo_lai("JIO", JIO.dung_mau(B, k["JIO"]["cach"])["m"])
    if ve is None or vj is None: noi("DỪNG: mẫu dựng lại không trùng mẫu đã chốt trong CHON_VW.json hoặc CHON_JIO.json. Các bảng trong tam/ đã đổi; chạy lại bước 4 và 5."); return None
    return B, k, ve


BAN = (("bản chính", "nclim", "phan_vi", L.NEN_THOI_TIET), ("phía VW lấy số ngày nóng từ PRISM", "prism", "phan_vi", L.NEN_THOI_TIET), ("nút chia đều theo năm", "nclim", "deu", L.NEN_THOI_TIET), ("mức tăng +1°C tính trên các năm trong mẫu", "nclim", "phan_vi", None))
TEN_TACH = dict(cua_so="Đo nhiệt: cửa sổ tháng (V − M)", cach_do="Đo nhiệt: cách đo (M − J)")


def dong_ro_ri(Q, hc, cj, chon, gia):
    """Các dòng của bảng kiểm rò rỉ trước bước 7, theo mục "Máy phải tự kiểm" của QUY_TAC_CHIA_DU_LIEU.md. Chỉ xét bản chính. hc: hiệu chuẩn; chon: lựa chọn cách hiểu cuối cùng của hai bài; gia: đang chạy dữ liệu giả."""
    d = Q["d"]; nn = Q["nam_nen"]; ts = JIO.nam_trong_so(d.nam, 1, cj["tre"]); lui = int((d.nam - ts).min()); o = [("1", "biến nền của ngân hàng", "đo trước năm gốc", "phần D không dùng biến nền nào; biến kiểm soát theo bài gốc, xem khac_quy_tac.csv", None)]
    o.append(("2", "năm lớn nhất của nhiệt dùng cho mức tăng +1°C", "từ 1994 trở về trước", "các năm trong mẫu" if nn is None else f"{nn[0]}–{nn[1]}", nn is not None and nn[1] <= 1994)); o += [("3", "phần học và phần chấm", "tách rời", "phần D không học gì từ dữ liệu", None), ("4", "đổi số ở phần chấm thì tham số học không đổi", "không đổi", "phần D không học gì từ dữ liệu", None)]
    k = (hc or {}).get("kiem_tach_roi", {}); o.append(("5", "hiệu chuẩn, chọn cách kiểm và độ dài khối không nhìn dữ liệu ngân hàng", "cấm đọc bảng; tính lại một bộ khi không có bảng nào thì ra y hệt", "chưa có hiệu chuẩn" if not k else f"cấm đọc: {k.get('cam_doc')}; tính lại: {'trùng' if k.get('trung') else 'KHÔNG trùng'}", None if hc is None and gia else bool(k.get("cam_doc") and k.get("trung"))))
    nh = (int(Q["bd"].nam[0]), int(Q["bd"].nam[-1])); kq = (int(d.nam.min()), int(d.nam.max())); o.append(("6", "năm kết quả và năm nóng của phần D", f"trong {NAM_D[0]}–{NAM_D[1]} và {NAM_NHIET[0]}–{NAM_NHIET[-1]}, không có 2025", f"{kq[0]}–{kq[1]} và {nh[0]}–{nh[1]}; hiệu chuẩn dùng nhiệt GIẢ tới {(hc or {}).get('nhiet_toi', '—')}", kq[0] >= NAM_D[0] and kq[1] <= NAM_D[1] and nh == (NAM_NHIET[0], NAM_NHIET[-1]) and (hc is None or hc["nhiet_toi"] <= 2024)))
    ok, thay = True, []
    for l in LOAI:                                                             # ngưỡng cắt đuôi: một lần, trên hợp của hai mẫu riêng; mọi hồi quy nhận cùng một cột đã cắt
        t = tap_dong(Q, l); b = bien(Q, l, t); y = d[f"y_{l}"].to_numpy(); p = 0.005 if l == "nn" else 0.01; ng = np.nanquantile(y[t["hop"]], [p, 1 - p]); i = np.unique(np.concatenate([t[x] for x in "VJIK"])); ok &= bool(np.allclose(ng, b["nguong"], rtol=0, atol=1e-9) and np.array_equal(b["y"][i], np.clip(y[i], *ng))); thay.append(f"{l}: {so(b['nguong'][0], 2)} và {so(b['nguong'][1], 2)} bp")
    o.append(("7", "ngưỡng cắt đuôi của biến kết quả", "tính một lần trên hợp của hai mẫu, giữ nguyên ở mọi hồi quy và mọi lượt tráo", "; ".join(thay), ok)); o.append(("8", "mạng chi nhánh gán cho năm kết quả t", "của năm t−1 hoặc sớm hơn", f"của năm t−{lui}" + ("; cách hiểu này của bài JIO dùng trọng số năm t" if lui < 1 else ""), True if lui >= 1 else None))
    s = [c["giay"] for c in chon if c]; o.append(("9", "hiệu chuẩn xong trước khi mở hệ số nóng đầu tiên", "giờ hiệu chuẩn trước giờ chốt cách hiểu của cả hai bài", "chưa có hiệu chuẩn" if hc is None else hc["gio"] + " | " + ", ".join(c["gio"] for c in chon if c), None if gia else hc is not None and len(s) == 2 and hc["giay"] < min(s))); return o


def chay(B=None, noi=print, ghi=True, R=None):
    mo = mo_cua(noi, B)
    if mo is None: return None
    B, k, ve = mo; hc = hieu_chuan(noi); cv, cj = k["VW"]["cach"], k["JIO"]["cach"]
    if hc is None and not L.la_gia(): noi("DỪNG: chạy dữ liệu thật thì phải có hiệu chuẩn trước."); return None
    P, P0 = hoan_vi(R or L.R_TRAO), L.hoan_vi_cu(R or L.R_TRAO, NAM_NHIET); dong, phu, tho = [], [], {}; ct = dong_ct(B, cj); Q = {z: ghep(B, cv, cj, z[0], ct, z[1]) for z in {(b[1], b[3]) for b in BAN}}; QC = Q[BAN[0][1], BAN[0][3]]; L.bang_ro_ri("bước 7", dong_ro_ri(QC, hc, cj, [(L.doc_ket_qua(f"CHON_{b}.json") or [None])[-1] for b in ("VW", "JIO")], L.la_gia()), noi); kp = (hc or {}).get("khoi_phan", "ii3")
    noi("Phép tráo của cách (ii): " + "; ".join(f"{TEN_CACH[a]}: {len(x)} lượt, p nhỏ nhất có thể {so(1 / (1 + len(x)), 4)}" for a, x in P.items()) + ". Chỉ khối 2 và 3 năm được đem chọn")
    sat = all(k[b]["muc"] == "B" for b in k) and not any(k[b]["trai_dau"] for b in k); goi = "hai cách làm chạy trên dữ liệu của nhóm" if sat else L.TEN_DAC_TA; ten_nhiet = "Đo nhiệt" if cj["mua"] == "m12" else "Cửa sổ thời gian và cách đo nhiệt"; ten_yt = {**L.TEN_YEU_TO, "nhiet": ten_nhiet}
    noi(f"Tên gọi phần so sánh: {goi} (nhãn VW: {k['VW']['muc']}, nhãn JIO: {k['JIO']['muc']}" + (", có hệ số trái dấu với bài gốc" if any(k[b]["trai_dau"] for b in k) else "") + "). Phần này không kết luận gì về hai bài gốc.")
    noi("Connecticut, dòng bị loại khỏi mọi hồi quy của bước này: " + "; ".join(f"{z['ly_do']}: {z['dong']:,} dòng, {z['ngan_hang']:,} ngân hàng ({z['ngan_hang_mat_han']:,} mất hẳn)" for z in QC["ct"]))
    cau_M = "Mùa của cách hiểu JIO đã chốt là tháng 1–12, nên thước đo M trùng thước đo của cách VW và phần \"cửa sổ tháng\" bằng 0 theo cách dựng." if cj["mua"] == "m12" else "Mùa của cách hiểu JIO đã chốt là tháng 3–11, nên có thêm thước đo M: số ngày trên 30°C chỉ trong các tháng đó. Tách theo một thứ tự: V → M → J."; noi(cau_M)
    for ban, nguon, nut, nen in BAN:
        for loai, ten in LOAI.items():
            r = tinh(Q[nguon, nen], loai, ve, P, nut, P0=P0); q = dict(loai_no=loai, ten_loai=ten, vai=VAI[loai], ban=ban, ten_so_sanh=goi); c = r["cach"]; r["doc"] = {}; n = {x: dict(n_vw=c["v" + x]["n"], n_jio=c["j" + x]["n"], nh_vw=c["v" + x]["so_nh"], nh_jio=c["j" + x]["so_nh"]) for x in "01"}; chinh = "chính" if ban == "bản chính" else "in cạnh"
            for x, t2, b in (("0", "mẫu riêng", chinh), ("s", "hệ số từ mẫu riêng, +1°C trên phần chung I", "phụ lục"), ("1", "phần chung I", chinh)):
                for y, t in (("v", "cách VW"), ("j", "cách JIO")): dong.append(dict(**q, bang=b, muc="tác động", ten=f"{t}, {t2}", bp=c[y + x]["tac_dong"], **{"n_vw" if y == "v" else "n_jio": c[y + x]["n"], "nh_vw" if y == "v" else "nh_jio": c[y + x]["so_nh"]}, **{f"phan_{a}": c[y + x][f"phan_{a}"] for a in ("ngay", "gdd", "edd")}))
            for t, a in r["D"].items():
                z = r["doc"][t] = doc_mot_hieu(t, loai, a, hc); dong.append(dict(**q, bang="phụ lục" if t == "D★" else chinh, muc="hiệu", ten=t, bp=a["D"], lo=z["lo"], hi=z["hi"], p=z["p"], cach=z["cach"], du_tin_cay=z["tin"], doc=z["doc"], **n["1" if t == "D1" else "0"]))
                if z["cach"] in CHON_DUOC and t != "D★":
                    for x in ("i", *KHOA_KHOI): z_ = hc["kiem"][t][loai].get(x, {}); bn, bm = z_.get("bao_nham", {}), z_.get("bao_nham_moi", {}); phu.append(dict(**q, ten=t, cach=x, ten_cach=TEN_CACH[x], dung_de="đem chọn" if x in CHON_DUOC else "chỉ in cạnh", duoc_chon=x == z["cach"], du_tin_cay=z["tin"] if x == z["cach"] else None, bp=a["D"], se=a["se"] if x == "i" else None, p=a[f"p_{x}"], p_nho_nhat=1 / (1 + len(P[x])) if x in P else None, lo=a[f"lo_{x}"], hi=a[f"hi_{x}"], p_doi_cho_het=a["p_ii_cu"] if x == "ii1" else None, bao_nham_2_tac_dong_0=bn.get("0"), bao_nham_2_tac_dong_5=bn.get("5"), bao_nham_moi_0=bm.get("0"), bao_nham_moi_5=bm.get("5"), phuong_sai_am=a["sua_am"]))
            dong += [dict(**q, bang="phụ lục", muc="tách D0 − D1", ten="do đổi tập tính +1°C (D0 − D★)", bp=r["tach"]["do_doi_tap_tinh"], **n["0"]), dict(**q, bang="phụ lục", muc="tách D0 − D1", ten="do ước lượng lại trên I (D★ − D1)", bp=r["tach"]["do_uoc_luong_lai"], **n["1"]), dict(**q, bang=chinh, muc="mô tả", ten="|D0| − |D1|", bp=r["khoang_cach"], doc="chỉ để mô tả: khoảng cách giữa hai cách làm " + ("co lại" if r["khoang_cach"] > 0 else "giãn ra") + f" {so(abs(r['khoang_cach']), 2)} bp khi dùng chung mẫu. Không có p, không có khoảng", **n["0"])]
            nk = dict(n_vw=r["n_K"], n_jio=r["n_K"]); b16, vi16 = cho_phan(r["doc"]["D1"], ban); r["cho_phan"] = dict(bang=b16, ly_do=vi16, khoi_cua_khoang=kp)
            for z in (r["phan"] or []) + (r["tach_nhiet"] or []): z["lo"], z["hi"] = z[f"lo_{kp}"], z[f"hi_{kp}"]          # khoảng của phần đóng góp dùng độ dài khối mà hiệu chuẩn đã chọn cho D1
            kh = lambda z: f"[{so(z['lo'], 2)}; {so(z['hi'], 2)}]" if z["lo"] is not None else "(không in khoảng)"; nhan_hq = lambda z: " | ".join((f"{ten_nhiet}: {dict(V='VW', J='JIO', M='ngày trên 30°C trong mùa của JIO')[z['nhiet']]}", f"{ten_yt['gan']}: {'VW' if z['gan'] else 'JIO'}", f"{ten_yt['thoi_gian']}: {'VW' if z['tg'] else 'JIO'}", f"{ten_yt['kiem_soat']}: {'VW' if z['ks'] else 'JIO'}"))
            if r["phan"] is None: dong.append(dict(**q, bang="phụ lục", muc="phần của V − J", ten="không chia được", doc="thiếu " + "; ".join(r["thieu"]), **nk)); cung = False; duoc = {}
            else:
                cung = len({np.sign(z["phan"]) for z in r["phan"]}) == 1; duoc = {y: bool(hc and hc["phan"][loai][y]["in_khoang"]) for y in L.YEU_TO}; duoc |= dict(cua_so=False, cach_do=duoc["nhiet"] and cj["mua"] == "m12")
                ly = lambda y: "" if duoc[y] else ("không in khoảng: chưa có hiệu chuẩn dùng được" if hc is None else "không in khoảng: phần này bằng 0 theo cách dựng" if y == "cua_so" and cj["mua"] == "m12" else "không in khoảng: chưa đo độ phủ cho cách tách này" if y in TEN_TACH else f"không in khoảng: độ phủ trên dữ liệu giả ngoài 92,5%–97,5% ({hc['phan'][loai][y]['mo_ta']})")
                if r["n_K"] != r["n_I"]: dong.append(dict(**q, bang=b16, ly_do_bang=vi16, muc="co mẫu", ten="V − J trên K trừ D1 (co từ I xuống K)", bp=r["co_I_K"], doc=f"I có {r['n_I']:,} dòng, K có {r['n_K']:,} dòng", **nk))
                dong.append(dict(**q, bang=b16, ly_do_bang=vi16, muc="phần của V − J", ten="Tổng: V − J trên K", bp=r["V_J_K"], ma_K=r["ma_K"], **nk))
                for z in r["phan"]: y = z["yeu_to"]; dong.append(dict(**q, bang=b16, ly_do_bang=vi16, muc="phần của V − J", ten=ten_yt[y], bp=z["phan"], lo=z["lo"] if duoc[y] else None, hi=z["hi"] if duoc[y] else None, phan_tram=100 * z["phan"] / r["V_J_K"] if cung else None, doc=ly(y), ma_K=r["ma_K"], **nk))
                if r["tach_nhiet"] is None: dong.append(dict(**q, bang="phụ lục", muc="tách phần nhiệt", ten="không tách được", doc="mùa của cách hiểu JIO là tháng 3–11 mà bảng ngày nóng PRISM chỉ đếm cả năm, nên không có thước đo M", ma_K=r["ma_K"], **nk))
                for z in r["tach_nhiet"] or []: y = z["yeu_to"]; dong.append(dict(**q, bang="phụ lục", muc="tách phần nhiệt", ten=TEN_TACH[y], bp=z["phan"], lo=z["lo"] if duoc[y] else None, hi=z["hi"] if duoc[y] else None, doc="; ".join(x for x in (ly(y), cau_M) if x), ma_K=r["ma_K"], **nk))
            for z in r["hq16"]: dong.append(dict(**q, bang="phụ lục" if z["nhiet"] == "M" else b16, ly_do_bang="cột đếm ngày trong mùa của J luôn ở phụ lục" if z["nhiet"] == "M" else vi16, muc="hồi quy có M" if z["nhiet"] == "M" else "16 hồi quy", ten=nhan_hq(z), bp=z["tac_dong"], se=z["se"], n_vw=z["n"], n_jio=z["n"], nh_vw=z["so_nh"], nh_jio=z["so_nh"], ma_K=r["ma_K"], **{f"phan_{a}": z[f"phan_{a}"] for a in ("ngay", "gdd", "edd")}))
            r["qt"] = doc_quan_tinh(r["quan_tinh"], loai, hc); tho[f"{ban}|{loai}"] = {a: r.get(a) for a in ("D", "tach", "khoang_cach", "cach", "n_I", "n_K", "ma_K", "V_J_K", "co_I_K", "phan", "tach_nhiet", "hq16", "thieu", "ngay_khac", "cho_phan", "qt", "doc")} | dict(phan_tram_in=cung, in_khoang_phan=duoc)
            noi(f"\n{ten.upper()} ({VAI[loai]}), {ban}: tác động +1°C ở t−1, bp, {NAM_D[0]}–{NAM_D[1]}"); noi(f"  mẫu riêng: cách VW {so(c['v0']['tac_dong'], 2)} (n {c['v0']['n']:,}), cách JIO {so(c['j0']['tac_dong'], 2)} (n {c['j0']['n']:,}). Phần chung I (n {r['n_I']:,}): cách VW {so(c['v1']['tac_dong'], 2)}, cách JIO {so(c['j1']['tac_dong'], 2)}")
            for t, a in r["D"].items(): noi(f"  {t} = {so(a['D'], 2)} {kh(r['doc'][t])}. {r['doc'][t]['doc']}")
            noi(f"  D0 − D1 = {so(r['tach']['do_doi_tap_tinh'], 2)} (đổi tập tính +1°C) + {so(r['tach']['do_uoc_luong_lai'], 2)} (ước lượng lại). |D0| − |D1| = {so(r['khoang_cach'], 2)} bp, chỉ để mô tả")
            if r["phan"] is None: noi("  Không chia phần: thiếu " + "; ".join(r["thieu"]))
            else: noi(f"  V − J trên K (n {r['n_K']:,}) = {so(r['V_J_K'], 2)}, đi từ J sang V: " + "; ".join(f"{ten_yt[z['yeu_to']]} {so(z['phan'], 2)} " + (kh(z) if duoc[z["yeu_to"]] else "(không in khoảng)") + (f" ({so(100 * z['phan'] / r['V_J_K'], 0)}%)" if cung else "") for z in r["phan"]) + ("" if cung else ". Các phần khác dấu nên không in phần trăm") + f". Để ở {'bảng chính' if b16 == 'chính' else 'phụ lục'}: {vi16}")
            if r.get("ngay_khac") is not None: noi(f"  số ngày trên 30°C ngoài mùa của JIO: trung bình {so(r['ngay_khac'], 2)} ngày mỗi năm")
            for z in r["qt"].values(): noi(f"  quán tính phần dư theo bang, {z['ten']}: {so(z['do_duoc'], 2)}" + ("" if "gan_thiet_lap" not in z else f", gần thiết lập giả {so(z['gan_thiet_lap'], 2)} nhất" if z["gan_thiet_lap"] else ", không xếp được gần mức nào vì số này trên dữ liệu giả không tăng đều theo quán tính") + (f". CẢNH BÁO: {z['canh_bao']}" if z.get("canh_bao") else ""))
    if ghi:
        L.luu("duong_di.csv", pd.DataFrame(dong)); L.luu("duong_di_phu_luc.csv", pd.DataFrame(phu) if phu else pd.DataFrame(columns=["loai_no", "ban", "ten", "cach", "duoc_chon", "bp", "p"]));          # rỗng khi không hiệu nào có cách kiểm đạt mốc
        L.luu("ct_loai.csv", ct)
        L.luu("duong_di.json", dict(gia=L.la_gia(), co_hieu_chuan=hc is not None, so_lan_trao={a: len(x) for a, x in P.items()}, hat_giong=L.HAT_GIONG, nam_nen=QC["nam_nen"], ten_so_sanh=goi, nhan={b: k[b]["muc"] for b in k}, connecticut=QC["ct"], cau_M=cau_M, ghi_chu="Đây là hai CÁCH LÀM chạy trên dữ liệu của nhóm, không phải số của hai bài gốc.", ket_qua=tho))
    return dong, tho


if __name__ == "__main__":
    L.kiem_bam(); L.kiem_loai_du_lieu(); nk = L.NhatKy("7_duong_di"); r = chay(noi=nk); nk.xong()
    if r is None: sys.exit(L.DUNG_CONG)
