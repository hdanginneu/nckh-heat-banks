"""Phép 5 — PHÉP KIỂM CHÍNH BÁO NHẦM BAO NHIÊU LẦN KHI β2 = 0 MÀ β1 KHÁC 0. Chỉ kết quả là giả; vế phải (nhiệt thật, mạng tiền gửi, FarmShare, mưa, năm, khoá dòng) lấy từ bảng của lần chạy.
  phep5.py chay k n  → tiến trình thứ k trong n tiến trình; khối nào có tệp rồi thì bỏ qua, nên đứt thì chạy lại là tiếp
  phep5.py gop       → gom thành bảng
Hai thang. (i) Tỷ trọng: ΔSHR = β1·H + 0·H×FarmShare + sai số. (ii) Tỷ lệ: mọi ngân hàng cùng giảm vay nông nghiệp một tỷ lệ vì nóng, vay khác không đổi vì nóng, rồi mới tính ΔSHR (trên tỷ trọng đầu năm thật) và log tỷ số.
Ở (ii) với tỷ trọng thì đây là "tỷ lệ ra p ≤ 0,05 chỉ vì phép chia"; với log tỷ số thì đó là tỷ lệ báo nhầm và phải quanh 5%.
Các mức: 0; một nửa, một và hai lần của cỡ 0,12 điểm % và 0,66%. Lấy hai cỡ này vì chúng tương đương nhau ở ngân hàng FarmShare 25% (0,25 × 0,75 × 0,66 ≈ 0,12) và cùng cỡ với hệ số nhóm từng thấy.
Sai số giả do so_gia.py sinh. Cỡ và quán tính của nó KHÔNG đo từ kết quả trong mẫu; quét một dải: hai cỡ độ lệch chuẩn × hai kiểu (quán tính 0,3 và cú sốc vùng × năm × FarmShare nhỏ; quán tính 0,7 và cú sốc lớn).
Cách tính: X'MX của mỗi cách xếp tính một lần; với mỗi bộ kết quả giả chỉ còn phải tính các mảnh X'My rồi cộng lại."""
import sys
from chung import *
from so_gia import SaiSo

TAM = OUT / "tam_phep5"; LO, HAT5 = 50, 20261223
MUC = {"ty_trong": [0, -.06, -.12, -.24], "ty_le": [0, .33, .66, 1.32]}; KIEU = [(q, c, k) for q, c in ((.3, tham_so.CK_SOC[0]), (.7, tham_so.CK_SOC[-1])) for k in range(2)]      # (quán tính, cỡ cú sốc, cỡ độ lệch chuẩn thứ mấy)
MO = [("A", "goc", False, "DSHR"), ("C", "gon", True, "DSHR"), ("A", "goc", False, "DLR"), ("C", "gon", True, "DLR")]


def ten_kieu(k): q, c, j = KIEU[k]; return dict(quan_tinh=q, soc=c, sd_ty_trong=tham_so.P5_SD_TY_TRONG[j], sd_logA=tham_so.P5_SD_LOG[j][0], sd_logO=tham_so.P5_SD_LOG[j][1])


def mo_hinh(M, i):
    """Mô hình chính của cột, chưa có kết quả. Thang ngô–đậu tương lấy từ mẫu ΔSHR của cột đó."""
    ten, spec, cay, y = MO[i]; chuan = {k: v for k, v in TK(M, dong(M, cay=cay), spec, ys=()).chuan.items() if k != "cat"}; return TK(M, dong(M, y, cay=cay), spec, ys=(), chuan=chuan)


class Sinh:
    """Sinh kết quả giả trên mọi dòng của A; cột C và phép log lấy đúng các dòng của mình trong đó. Bốn mức tác động dùng chung sai số, để chênh giữa các mức không lẫn may rủi."""
    def __init__(self, M): T = TK(M, dong(M), "goc", ys=()); s = T.s; self.idx, self.h, self.sai = s.index, T.ham_nhiet()(IDENT), SaiSo(s); self.s0 = np.clip((s.A_l1 / s.TL_l1).to_numpy(float), 0, 1)

    def khoi(self, kieu, thang, k, D):
        rng = np.random.default_rng([HAT5, kieu, list(MUC).index(thang), k]); h, K = self.h, ten_kieu(kieu); o = lambda soc: np.column_stack([self.sai(rng, [(K["quan_tinh"], soc)]) for _ in range(D)])      # h = 1 nghĩa là nóng thêm 1°C
        if thang == "ty_trong": e = K["sd_ty_trong"] * o(K["soc"]); return {m: (e + m * h[:, None], None) for m in MUC[thang]}
        e = K["sd_logA"] * o(K["soc"]) - K["sd_logO"] * o(0.0); s0 = self.s0[:, None]; r = {}
        for m in MUC[thang]: lr = e + 100 * (np.log1p(-m / 100) * h)[:, None]; q = np.exp(lr / 100); s1 = s0 * q / (s0 * q + 1 - s0); r[m] = (100 * (s1 - s0), lr)
        return r


def viec(): return [(i, kieu, thang, k) for i in range(len(MO)) for kieu in range(len(KIEU)) for thang in MUC if not (MO[i][3] == "DLR" and thang == "ty_trong") for k in range(-(-TS["P5_SO_BO"] // LO))]


def phan(k, n):
    """Phần việc của tiến trình k trong n tiến trình. Mỗi tiến trình ôm trọn một mô hình; từ 8 tiến trình trở lên thì chia nhỏ tiếp từng mô hình. Tiến trình thừa thì không có việc."""
    m = len(MO); return [v for j, v in enumerate(viec()) if (v[0] % n == k if n <= m else v[0] == k % m and j % (n // m) == k // m)]


def tep(v): return TAM / f"kq_{v[0]}_{v[1]}_{v[2]}_{v[3]:03d}.csv"


def chay(k, n):
    kiem_lan_chay(); TAM.mkdir(exist_ok=True); V = [v for v in phan(k, n) if not tep(v).exists()]
    if not V: return
    M = nap(); G = Sinh(M); d5 = khoi(); P, Q = xep_chinh(30), trao_nam(30, TS["P5_R_NAM"], 5); PQ = np.vstack([P, Q]); m0 = len(P); cu = None
    for dem, v in enumerate(V):
        i, kieu, thang, kh = v
        if i != cu: T = None; T = mo_hinh(M, i); do = tuple(np.concatenate(q) for q in zip(T.do_xep(P, d5), T.do_xep(Q))); T._K = None; T._manh = lambda: None; vt = G.idx.get_indexer(T.s.index); cu = i; log(f"phép 5: xong phần dùng chung của {MO[i][0]} {MO[i][3]}")
        kq = []
        for m, (shr, lr) in G.khoi(kieu, thang, kh, min(LO, TS["P5_SO_BO"] - kh * LO)).items():
            Y = lr[vt] if MO[i][3] == "DLR" else shr[vt]
            if MO[i][3] == "DSHR": Y = np.clip(Y, *np.quantile(Y, [.01, .99], axis=0))
            th, _ = T.xep(PQ, T.ab.resid(Y), do); kq.append(pd.DataFrame(dict(cot=MO[i][0], ket_qua=MO[i][3], **ten_kieu(kieu), thang=thang, muc=m, khoi=kh, bo=np.arange(Y.shape[1]), he_so=th[0], p_khoi=p_du(th[:m0]), p_nam=p_vuot(th[0], th[m0:]))))
        ghi_vao(tep(v), pd.concat(kq))
        if dem % 20 == 0: log(f"phép 5, tiến trình {k + 1}/{n}: {dem + 1}/{len(V)} khối")


def gop():
    b = Buoc("phep5"); thieu = [v for v in viec() if not tep(v).exists()]
    if thieu: sys.exit(f"DỪNG: phép 5 còn thiếu {len(thieu)} khối. Gõ lại  bash chay.sh  để chạy tiếp.")
    d = pd.concat([pd.read_csv(tep(v)) for v in viec()], ignore_index=True); b.ghi("p5_tung_bo.csv", d); R = []; kh = ["cot", "ket_qua", *ten_kieu(0), "thang", "muc"]
    for k, g in d.groupby(kh):
        r = dict(zip(kh, k), so_bo=len(g), he_so_TB=g.he_so.mean(), he_so_sd=g.he_so.std())
        for c in ("khoi", "nam"):
            for a in (.05, .10): x = int((g[f"p_{c}"] <= a + 1e-12).sum()); lo, hi = cp_interval(x, len(g)); q = f"{c}_{int(100 * a):02d}"; r.update({f"ty_le_{q}": x / len(g), f"lo_{q}": lo, f"hi_{q}": hi})
        r["ten"] = "tỷ lệ ra p ≤ 0,05 chỉ vì phép chia" if r["ket_qua"] == "DSHR" and r["thang"] == "ty_le" and r["muc"] else "tỷ lệ báo nhầm"; R.append(r)
    R = pd.DataFrame(R); assert (R.so_bo == TS["P5_SO_BO"]).all(); b.ghi("p5_bao_nham.csv", R); b.xong(); log("phép 5:\n" + R[["cot", "ket_qua", "quan_tinh", "soc", "sd_ty_trong", "thang", "muc", "he_so_TB", "ty_le_khoi_05", "ty_le_khoi_10", "ty_le_nam_05"]].round(3).to_string(index=False))


if __name__ == "__main__": chay(int(sys.argv[2]), int(sys.argv[3])) if sys.argv[1] == "chay" else gop()
