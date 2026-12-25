"""7a_hieu_chuan.py — chọn cách kiểm D = 0 và độ dài khối tráo, đo độ tin của cách đã chọn, TRÊN DỮ LIỆU GIẢ, trong chính lần chạy của người dùng (SUA_DOI.md mục 2c, V6, CHỐT CHÍN ĐIỂM; QUY_TAC_CHIA_DU_LIEU.md, R2). Không đọc một dòng dữ liệu thật nào.
PHẢI chạy TRƯỚC bước 4, 5, 6, 7: việc chọn làm trước mọi bước mở kết quả ngân hàng.

  python3 -B 7a_hieu_chuan.py tat_ca [số tiến trình]     làm hết, chạy tiếp được khi đứt
  python3 -B 7a_hieu_chuan.py VIỆC [k n]                 một việc, phần thứ k trong n phần (k từ 0). VIỆC: giai, chon, luc, moi, nhay, tong

Quy tắc, ghi trước khi có số hiệu chuẩn nào:
  Bốn hiệu: D0, D1, D0 − D1 (có phép kiểm) và D★ (chỉ có khoảng, dựng bằng cách đã chọn cho D0). Hai loại nợ. Hai cách kiểm: (i) gộp, (ii) tráo có ràng buộc theo khối năm liền, với hai độ dài khối đem chọn: 2 năm (ii2) và 3 năm (ii3). Tráo từng năm (ii1) đo cạnh, không được chọn. Khối 6 năm chỉ có 6 cách xếp, p nhỏ nhất 1/6, nên không bao giờ bác bỏ ở mức 5%: không cần đo.
  giai  Tác động thật = a × nhiệt kiểu V + b × nhiệt kiểu J. Giải a, b một lần trên nhiều bộ thời tiết giả sao cho hiệu cần kiểm bằng 0 và mức chung bằng 5 bp, riêng cho D0 = 0, D1 = 0, D0 − D1 = 0 (giả thuyết thứ ba dùng nghiệm của D1 = 0, lý do ghi ở giai_he()).
        Nhiễu bị triệt tiêu bằng cách trừ hai lần chạy có cùng nhiễu: có tác động trừ không tác động. 900 bộ: 600 để giải, 300 để kiểm lại; phần lệch còn lại phải dưới 0,1 bp, không thì dừng.
  chon  1.000 bộ, cú sốc vùng quán tính 0,7. Một cách (với (ii) là một độ dài khối) ĐẠT ở một phép kiểm khi tỷ lệ báo nhầm nằm trong 2,5%–7,5% ở CẢ hai tình huống (hai tác động cùng bằng 0; cùng bằng 5 bp) và CẢ hai loại nợ.
        Độ dài khối của (ii): khối NGẮN NHẤT đạt. Không khối nào đạt thì (ii) không đạt.
  luc   D nhỏ nhất phát hiện được với công suất 80%. Lưới D = bội số ghi sẵn của sai số cách (i) đo ngay trong từng bộ khi không có tác động, vì độ lớn nhiễu khác nhau giữa các bộ.
        Chỉ một cách đạt thì dùng cách đó. Cả hai đạt thì dùng cách có D nhỏ hơn, trung bình hai loại nợ, sau khi chỉnh cho cả hai báo nhầm đúng 5% (ngưỡng p lấy ở việc `chon`, gộp hai tình huống); chênh dưới 5% thì dùng (ii). Không cách nào đạt: vẫn dùng (ii) với khối 3 năm, nhưng đánh dấu p chưa đủ tin cậy (người dùng chốt 24/12, thay cho "chưa kiểm được, không in p"). Khối dự phòng là khối dài hơn trong hai khối đem chọn, vì giữ được nhiều quán tính hơn; đặt cố định ở đây, không nhìn tỷ lệ đo được.
  moi   1.000 bộ MỚI, hạt giống chưa dùng: đo lại tỷ lệ báo nhầm của cách đã chọn và độ phủ của mọi khoảng. Báo nhầm ra ngoài mốc ở đây thì giữ cách đã chọn nhưng cũng đánh dấu p chưa đủ tin cậy; không đổi sang cách khác. Khoảng nào phủ ngoài 92,5%–97,5% ở một trong hai tình huống thì không được in.
  nhay  chỉ để báo, không dùng để chọn: quán tính 0,5 và 0,85; tác động 15 bp.

Người viết tự hiểu thêm (SUA_DOI.md không nói):
- "Nhiệt kiểu V" = số ngày trên 30°C ở hạt trụ sở; "nhiệt kiểu J" = GDD + EDD theo mạng chi nhánh; đều ở năm t−1. Mỗi loại được chia cỡ để hệ số 1 ứng với 5 bp cho mỗi +1°C, và trừ trung bình của từng ngân hàng (hiệu ứng ngân hàng nuốt phần đó).
- Tham số nhiễu không lấy từ kết quả trong mẫu mà quét một dải: mỗi bộ rút riêng (hàm tham_so). Quán tính cú sốc vùng giữ đúng 0,7 mà SUA_DOI.md đã định.
- D = δ khác 0 (việc `luc`): với D0 và D1, giải lại a, b để hiệu bằng δ và mức chung vẫn 5 bp. Với D0 − D1, giữ a, b của giả thuyết đó và cộng thêm tác động riêng cho các dòng nằm ngoài phần chung I, vì hiệu này là phần do khác mẫu.
- Giá trị thật của D★ và của từng phần đóng góp là trung bình của chúng qua các bộ thời tiết ở việc `giai`.
- Cỡ mặc định là cỡ thật (3.100 hạt, 13.500 ngân hàng) nên không cần bước so cỡ thu nhỏ với cỡ thật. Đặt R15_HC_CO, R15_HC_BO để thử nhanh; kết quả thử không được bước 7 chấp nhận khi chạy dữ liệu thật."""
import hashlib, json, os, subprocess, sys, time
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import loi as L, gia_bang as G
D7 = L.nap("7_duong_di.py"); VW, JIO = D7.VW, D7.JIO

CO_THAT, BO_THAT = (3100, 13500), dict(giai=900, chon=1000, luc=300, moi=1000, nhay=200)                    # số hạt, số ngân hàng | số bộ của từng việc
CO = tuple(int(x) for x in os.environ["R15_HC_CO"].split(",")) if os.environ.get("R15_HC_CO") else CO_THAT
BO = {**BO_THAT, **({k: int(v) for k, v in (z.split("=") for z in os.environ["R15_HC_BO"].split(","))} if os.environ.get("R15_HC_BO") else {})}
GOC = dict(giai=1_000_000, chon=2_000_000, luc=3_000_000, moi=4_000_000, nhay=5_000_000)                       # hạt giống của bộ thứ i = GOC + i; năm dải không chồng nhau
R_HC, MOI_KHOI, MUC_BP, LE = 499, 10, 5.0, 0.1                                 # số hoán vị mỗi bộ; số bộ mỗi tệp tạm; mức chung (bp); phần lệch tối đa khi giải (bp)
MOC, MOC_PHU, HOA = (0.025, 0.075), (0.925, 0.975), 0.05                        # mốc báo nhầm; mốc độ phủ; chênh dưới 5% thì coi là hoà
LUOI = (1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 5.0, 7.0); NHAY = (("quán tính 0,5", 0.5, 1.0), ("quán tính 0,85", 0.85, 1.0), ("tác động 15 bp", 0.7, 3.0))
VIEC = ("giai", "chon", "luc", "moi", "nhay"); KHONG = dict(vw=0.0, gd1=(0.0,) * 4, gd2=(0.0,) * 4, nhiet=(L.NEN_THOI_TIET[0], 2021)); DON_VI = ("V", "J", "H"); SAU = ("v0", "j0", "v1", "j1", "vs", "js")
CACH = D7.CHON_DUOC; DU_PHONG = f"ii{max(L.KHOI_CHON)}"; CANH = ("ii1",)                                           # đem chọn | chỉ đo cạnh
HIEU = {t: np.array([dict(zip(*D7.KIEM[t])).get(k, 0) for k in SAU], float) for t in D7.KIEM}                  # mỗi hiệu là tổ hợp nào của sáu tác động


def thu_muc(): p = L.duong_dan()["RA"] / "hieu_chuan"; (p / "bo").mkdir(parents=True, exist_ok=True); return p


# ------------------------------------------------------------------ một bộ giả
DAI_LON, DAI = (0.5, 2.0), dict(npl_tre=(0.2, 0.7), nn_quan_tinh=(0.2, 0.7), quan_tinh=(0.0, 0.5), xu_huong=(0.1, 0.4))          # dải quét: bội số của độ lớn nhiễu (đều theo thang loga) | quán tính riêng của nợ xấu, quán tính và xu hướng của nhiệt


def tham_so(hat):
    """Tham số nhiễu của bộ mang hạt giống này. Không số nào lấy từ kết quả ngân hàng trong mẫu (QUY_TAC_CHIA_DU_LIEU.md, R2)."""
    r = np.random.default_rng([hat, 77]); o = {k: float(r.uniform(*v)) for k, v in DAI.items()}; return o | {k: G.MAC[k] * float(np.exp(r.uniform(*np.log(DAI_LON)))) for k in ("npl_rieng", "npl_vung", "npl_nam", "nn_rieng", "nn_vung", "nn_nam")}


class Bo:
    """Một bộ dữ liệu giả không có tác động nào cài sẵn, kèm các tác động đơn vị (năm t và năm t−1) để cộng vào biến kết quả."""
    def __init__(self, nen, hat, rho=0.7):
        self.hat = hat; b = G.rut(nen, hat, rho=rho, **tham_so(hat)); self.Q = Q = D7.ghep(b, VW.CACH0, JIO.CACH0); n = b["_nhiet"]; i = np.searchsorted(nen.cert, Q["d"].cert.to_numpy()); t = Q["d"].nam.to_numpy() - G.N0; X = Q["tang"]; self.u, s = {}, slice(D7.NAM_D[0] - 1 - G.N0, D7.NAM_D[1] + 1 - G.N0)
        for k, h, d in (("V", n["ngay_ts"], X["ts"].ngay30), ("J", n["gdd_mg"] + n["edd_mg"], X["mg"].gdd + X["mg"].edd)): h = np.nan_to_num(h); h = (h - h[:, s].mean(1, keepdims=True)) * MUC_BP / float(d.mean()); self.u[k] = (h[i, t], h[i, t - 1])
        self.tap = {l: D7.tap_dong(Q, l) for l in D7.LOAI}; self.bo, self.uH = {}, {}
        for l, tap in self.tap.items(): r = np.zeros(len(i)); I = set(tap["I"].tolist()); r[[x for x in tap["V"] if x not in I]] = 1; r[[x for x in tap["J"] if x not in I]] = -1; self.uH[l] = tuple(r * z for z in self.u["J"])          # H: tác động chỉ ở dòng ngoài phần chung

    def chay(self, loai, he, P, du=False):
        """Chạy mọi hồi quy với tác động he = (a, b, h) theo ba đơn vị V, J, H."""
        u = [self.u["V"], self.u["J"], self.uH[loai]]; them = tuple(sum(c * z[j] for c, z in zip(he, u)) for j in (0, 1)) if any(he) else None; F = D7.dung_khoi(self.Q, loai, self.tap[loai], D7.bien(self.Q, loai, self.tap[loai], them), "GIẢ", P, du=du, bo=self.bo.get(loai)); self.bo.setdefault(loai, F["bo"]); return F

    def hoan_vi(self, cac=("ii2", "ii3")): return D7.hoan_vi(R_HC, self.hat, cac)


def bo_giai(nen, i, _):
    """Sáu tác động và 16 tác động khi không có tác động nào, rồi khi có đúng một đơn vị V, J, H. Lấy hiệu để nhiễu triệt tiêu."""
    b = Bo(nen, GOC["giai"] + i); o = {}
    for l in D7.LOAI: g = lambda he: [c.ma for F in [b.chay(l, he, None, du=True)] for c in [*(F["K"][k] for k in SAU), *(F["C"][m] for m in range(16))]]; nen0 = np.array(g((0, 0, 0))); o[l] = [(np.array(g(tuple(float(q == k) for q in DON_VI))) - nen0).tolist() for k in DON_VI]
    return o


def giai_he(M, ten, delta=0.0):
    """M: 3 × 22, kỳ vọng của sáu tác động và 16 tác động cho mỗi đơn vị. Trả (a, b, h) sao cho hiệu `ten` bằng delta và mức chung bằng 5 bp.
    Mức chung là trung bình các tác động có mặt trong hiệu đó.
    D0 − D1 = 0: lấy nghiệm của D1 = 0. Lý do: khi tác động như nhau ở mọi ngân hàng thì D0 − D1 gần 0 với MỌI a, b (vài phần nghìn bp), nên giải thẳng phương trình đó là chia cho nhiễu và có thể ra a, b rất lớn trái dấu nhau.
    Nghiệm của D1 = 0 vẫn phải qua phép kiểm "lệch dưới 0,1 bp" cho D0 − D1. D0 − D1 = delta khác 0 thì giữ a, b đó và thêm h."""
    s = M[:, :6]; c = HIEU[ten]; k = HIEU["D1"] if ten == "D0 − D1" else c; m = (k != 0) / 2; d = 0.0 if ten == "D0 − D1" else delta; ab = np.linalg.solve(np.array([[s[0] @ k, s[1] @ k], [s[0] @ m, s[1] @ m]]), [d, MUC_BP]); h = delta / (s[2] @ c) if ten == "D0 − D1" and delta else 0.0; return (float(ab[0]), float(ab[1]), float(h))


def kiem_gon(F, cac, khoang=False): return {t: {k: a[k] for k in ["D", "se", "p_i", "lo_i", "hi_i", *(f"p_{c}" for c in F["lat"])] + ([f"{e}_{c}" for c in F["lat"] for e in ("lo", "hi")] if khoang else [])} for t, a in D7.kiem_D(F, khoang, cac).items()}


def qt(F): return {k: L.quan_tinh_vung(F["K"][k].m.u, F["K"][k].nam, F["bo"][b].d.fips.str[:2]) for k, b in (("v0", "V"), ("j0", "J"))}


def bo_chon(nen, i, g):
    b = Bo(nen, GOC["chon"] + i); P = b.hoan_vi(("ii2", "ii3", "ii1")); o = {}
    for l in D7.LOAI: F = b.chay(l, (0, 0, 0), P); o[l] = {"0": kiem_gon(F, D7.BA_PHEP), "qt": qt(F), "5": {t: kiem_gon(b.chay(l, g["he"][l][t], P), (t,))[t] for t in D7.BA_PHEP}}
    return o


def bo_luc(nen, i, g):
    """Mỗi bộ: đo sai số cách (i) khi không có tác động, rồi cài hiệu δ = bội số × sai số đó."""
    b = Bo(nen, GOC["luc"] + i); P = b.hoan_vi(); o = {}
    for l in D7.LOAI: s = {t: z["se"] for t, z in kiem_gon(b.chay(l, (0, 0, 0), P), D7.BA_PHEP).items()}; o[l] = {t: [kiem_gon(b.chay(l, giai_he(np.array(g["M"][l]), t, m * s[t]), P), (t,))[t] for m in LUOI] for t in D7.BA_PHEP}
    return o


def bo_moi(nen, i, g):
    """Bộ mới: báo nhầm, độ phủ của bốn hiệu và của bốn phần đóng góp, ở hai tình huống."""
    b = Bo(nen, GOC["moi"] + i); P = b.hoan_vi(); o = {}
    for l in D7.LOAI:
        F = b.chay(l, (0, 0, 0), P, du=True); o[l] = {"0": kiem_gon(F, tuple(D7.KIEM), True), "phan0": D7.chia_phan(F, False)[0], "5": {}}
        for t in D7.BA_PHEP:
            F = b.chay(l, g["he"][l][t], P, du=t == "D1"); o[l]["5"] |= kiem_gon(F, (t, "D★") if t == "D0" else (t,), True)
            if t == "D1": o[l]["phan5"] = D7.chia_phan(F, False)[0]
    return o


def bo_nhay(nen, i, g):
    o = {}
    for q, (ten, rho, nhan) in enumerate(NHAY):
        b = Bo(nen, GOC["nhay"] + 100_000 * q + i, rho); P = b.hoan_vi(("ii2", "ii3", "ii1")); o[ten] = {}
        for l in D7.LOAI: F = b.chay(l, (0, 0, 0), P); o[ten][l] = {"0": kiem_gon(F, D7.BA_PHEP), "qt": qt(F), "5": {t: kiem_gon(b.chay(l, tuple(nhan * x for x in g["he"][l][t]), P), (t,))[t] for t in D7.BA_PHEP}}
    return o


# ------------------------------------------------------------------ chạy từng khối, ghi tạm, đọc lại
def dau(viec):
    """Dấu của một việc: code, cỡ, tham số, và kết quả của các việc trước mà nó cần. Đổi thứ nào thì khối tạm cũ không được dùng lại."""
    p = thu_muc(); can = dict(giai=(), chon=("giai",), luc=("giai",), moi=("giai",), nhay=("giai",))[viec]; return hashlib.sha1(json.dumps([viec, CO, R_HC, MOI_KHOI, D7.ma_code()] + [L.sha(p / f"viec_{c}.json") for c in can]).encode()).hexdigest()[:12]


def tep_khoi(viec, c, d): return thu_muc() / "bo" / f"{viec}_{c:04d}_{d}.json"


def so_khoi(viec): return -(-BO[viec] // MOI_KHOI)


def lam(viec, k=0, n=1):
    can = dict(giai=None, chon="giai", luc="giai", moi="giai", nhay="giai")[viec]; g = json.loads((thu_muc() / f"viec_{can}.json").read_text(encoding="utf-8")) if can else None; d = dau(viec); c_ = [c for c in range(so_khoi(viec)) if c % n == k and not tep_khoi(viec, c, d).exists()]
    if not c_: return
    nen = G.Nen(C=CO[0], n_nh=CO[1], hat_giong=15, **KHONG); ham = globals()[f"bo_{viec}"]; t0 = time.time()
    for j, c in enumerate(c_):
        r = [ham(nen, i, g) for i in range(c * MOI_KHOI, min(BO[viec], (c + 1) * MOI_KHOI))]; f = tep_khoi(viec, c, d); t = f.with_suffix(f".{k}.tam"); t.write_text(json.dumps(r, default=float), encoding="utf-8"); t.replace(f)
        if k == 0 and j % 5 == 0: print(f"  {viec}: {j + 1}/{len(c_)} khối của tiến trình 0, {time.time() - t0:.0f} giây", flush=True)


def doc_khoi(viec):
    d = dau(viec); f = [tep_khoi(viec, c, d) for c in range(so_khoi(viec))]; thieu = [x.name for x in f if not x.exists()]
    if thieu: L.dung(f"việc {viec} còn thiếu {len(thieu)}/{len(f)} khối. Chạy lại lệnh hiệu chuẩn, phần đã có sẽ được dùng lại.")
    return [r for x in f for r in json.loads(x.read_text(encoding="utf-8"))]


def ghi(ten, o): L.luu(f"hieu_chuan/{ten}", o)


# ------------------------------------------------------------------ gom kết quả của từng việc
def gom_giai():
    r = doc_khoi("giai"); n = len(r); nua = 2 * n // 3; o = dict(so_bo_giai=nua, so_bo_kiem=n - nua, he={}, lech={}, sai_so_lech={}, D_sao={}, phan={}, M={}); A = L.ma_tran_shapley(4)
    for l in D7.LOAI:
        X = np.array([x[l] for x in r]); M, M2 = X[:nua].mean(0), X[nua:]; o["M"][l] = M.tolist(); o["he"][l] = {t: giai_he(M, t) for t in D7.BA_PHEP}; o["lech"][l], o["sai_so_lech"][l] = {}, {}
        for t in D7.BA_PHEP: h = np.array(o["he"][l][t]); z = np.einsum("k,rkj,j->r", h, M2[:, :, :6], HIEU[t]); o["lech"][l][t], o["sai_so_lech"][l][t] = float(z.mean()), float(z.std(ddof=1) / np.sqrt(len(z)))
        tb = X.mean(0); o["D_sao"][l] = float(np.array(o["he"][l]["D0"]) @ tb[:, :6] @ HIEU["D★"]); o["phan"][l] = dict(zip(L.YEU_TO, (A @ (np.array(o["he"][l]["D1"]) @ tb[:, 6:])).tolist()))
    xau = [(l, t, o["lech"][l][t]) for l in o["lech"] for t in o["lech"][l] if abs(o["lech"][l][t]) >= LE]
    print("Giải tác động (bộ kiểm lại, bp): " + "; ".join(f"{l} {t}: lệch {o['lech'][l][t]:+.3f} (sai số {o['sai_so_lech'][l][t]:.3f}), a = {o['he'][l][t][0]:.3f}, b = {o['he'][l][t][1]:.3f}" for l in o["lech"] for t in o["lech"][l]))
    if xau and BO["giai"] >= BO_THAT["giai"]: L.dung(f"tác động giả giải ra vẫn lệch quá {LE} bp: {xau}")
    ghi("viec_giai.json", o); return o


def gom_chon():
    r = doc_khoi("chon"); o = dict(so_bo=len(r), bao_nham={}, sai_so={}, nguong={}, quan_tinh={}); ca = CACH + CANH
    for l in D7.LOAI:
        o["quan_tinh"][l] = {k: float(np.mean([x[l]["qt"][k] for x in r])) for k in ("v0", "j0")}; o["bao_nham"][l], o["sai_so"][l], o["nguong"][l] = {}, {}, {}
        for t in D7.BA_PHEP: p = {c: {s: np.array([x[l][s][t][f"p_{c}"] for x in r]) for s in ("0", "5")} for c in ca}; o["bao_nham"][l][t] = {c: {s: int((q <= L.MUC).sum()) for s, q in p[c].items()} for c in p}; o["sai_so"][l][t] = np.quantile([x[l]["0"][t]["se"] for x in r], [.05, .5, .95]).tolist(); o["nguong"][l][t] = {c: float(np.quantile(np.concatenate(list(p[c].values())), L.MUC, method="lower")) for c in p}
    ghi("viec_chon.json", o); return o


def D80(luoi, ty_le, dau_=L.MUC):
    """Hiệu nhỏ nhất có công suất 80%: nối thẳng giữa các điểm của lưới, sau khi ép tỷ lệ không giảm theo D. dau_: tỷ lệ ở D = 0. Không điểm nào tới 80% thì None."""
    x, y = np.r_[0.0, luoi], np.maximum.accumulate(np.r_[dau_, ty_le]); j = np.flatnonzero(y >= 0.8)
    if not len(j): return None
    j = j[0]; return float(x[j - 1] + (0.8 - y[j - 1]) / (y[j] - y[j - 1]) * (x[j] - x[j - 1])) if j else 0.0


def dat_moc(z): return all(MOC[0] - 1e-12 <= q <= MOC[1] + 1e-12 for y in z.values() for q in y.values())


def chon_khoi(bn):
    """Độ dài khối của cách (ii): khối ngắn nhất báo nhầm trong 2,5%–7,5% ở cả hai tình huống và cả hai loại nợ (QUY_TAC_CHIA_DU_LIEU.md, R2). Không khối nào đạt thì None."""
    return next((f"ii{k}" for k in sorted(L.KHOI_CHON) if dat_moc(bn[f"ii{k}"])), None)


def chon_cach(bn, d80):
    """Quy tắc 2c, V6 và R2, viết thành một hàm để thử riêng được. bn[cách][loại][tình huống] = tỷ lệ báo nhầm, cách thuộc i, ii2, ii3; d80[cách][loại] = D 80% đã chỉnh cỡ (None nếu ngoài lưới). Trả (cách, lý do, có đạt mốc hay không). Không cách nào đạt thì trả khối dự phòng, đạt = False."""
    k = chon_khoi(bn); it = dat_moc(bn["i"]); ten = lambda c: f"cách (ii) với khối {c[2:]} năm"
    if not it and not k: return DU_PHONG, f"không cách nào báo nhầm trong 2,5%–7,5% ở cả hai tình huống và cả hai loại nợ; in p của {ten(DU_PHONG)}", False
    if not k: return "i", "chỉ cách (i) đạt mốc báo nhầm", True
    if not it: return k, f"chỉ {ten(k)} đạt mốc báo nhầm" + ("" if k == f"ii{min(L.KHOI_CHON)}" else "; khối ngắn hơn không đạt"), True
    a, b = (float(np.mean([np.inf if v is None else v for v in d80[c].values()])) for c in ("i", k))
    if not np.isfinite(a) and not np.isfinite(b): return k, f"cả (i) và {ten(k)} đạt, cả hai không tới công suất 80% trong lưới: dùng (ii)", True
    if np.isfinite(a) and np.isfinite(b) and abs(a - b) / min(a, b) < HOA: return k, f"cả (i) và {ten(k)} đạt, D nhỏ nhất chênh nhau dưới 5%: dùng (ii)", True
    return ("i", f"cả (i) và {ten(k)} đạt, cách (i) bắt được hiệu nhỏ hơn", True) if a < b else (k, f"cả (i) và {ten(k)} đạt, cách (ii) bắt được hiệu nhỏ hơn", True)


def gom_nhay():
    r = doc_khoi("nhay"); d = []
    for ten, rho, nhan in NHAY:
        for l in D7.LOAI:
            for t in D7.BA_PHEP:
                for c in CACH + CANH:
                    for s, ts in (("0", "hai tác động bằng 0"), ("5", f"hai tác động bằng {MUC_BP * nhan:g} bp")): k = int(sum(x[ten][l][s][t][f"p_{c}"] <= L.MUC for x in r)); lo, hi = L.khoang_ty_le(k, len(r)); d.append(dict(thiet_lap=ten, loai_no=l, hieu=t, cach=c, tinh_huong=ts, so_bo=len(r), ty_le=k / len(r), lo=lo, hi=hi))
    q = {str(rho): {l: {k: dict(tb=float(np.mean([x[ten][l]["qt"][k] for x in r]))) for k in ("v0", "j0")} for l in D7.LOAI} for ten, rho, nhan in NHAY if nhan == 1.0}; ghi("nhay.csv", pd.DataFrame(d)); return q


def kiem_tach_roi():
    """Tính lại bộ đầu tiên của việc `chon` trong một tiến trình riêng mà thư mục tam/ không tồn tại, rồi so từng số với khối đã ghi. Trùng nghĩa là hiệu chuẩn không phụ thuộc vào bảng ngân hàng nào (QUY_TAC_CHIA_DU_LIEU.md, mục tự kiểm, dòng 5)."""
    f = tep_khoi("chon", 0, dau("chon")); e = {**os.environ, "R15_TAM": str(thu_muc() / "khong_co_bang_nao"), "R15_THO": str(thu_muc() / "khong_co_tep_nao")}; r = subprocess.run([sys.executable, "-B", str(Path(__file__).resolve()), "mot_bo"], capture_output=True, text=True, env=e)
    d = [x[7:] for x in r.stdout.splitlines() if x.startswith("MOT_BO ")]; return dict(cam_doc=bool(L.CAM_DOC), trung=bool(d) and json.loads(d[0]) == json.loads(f.read_text(encoding="utf-8"))[0], loi=r.stderr[-300:] if not d else "")


def tong():
    """Gom mọi việc, áp quy tắc, ghi D_hieu_chuan.json và các bảng csv."""
    p = thu_muc(); g, ch = (json.loads((p / f"viec_{t}.json").read_text(encoding="utf-8")) for t in ("giai", "chon")); rl, rm = doc_khoi("luc"), doc_khoi("moi"); n, nm = ch["so_bo"], len(rm); quan = gom_nhay(); quan["0.7"] = {l: {k: dict(tb=v) for k, v in ch["quan_tinh"][l].items()} for l in D7.LOAI}
    bang, cs, phu = [], [], []; h = dict(ghi_chu="Mọi số ở đây tính trên DỮ LIỆU GIẢ, trong lần chạy này.", gio=time.strftime("%d/%m/%Y %H:%M:%S"), giay=time.time(), nhiet_toi=KHONG["nhiet"][1], kiem_tach_roi=kiem_tach_roi(), dai_tham_so=dict(do_lon_nhieu=DAI_LON, **DAI), ma_code=D7.ma_code(), co=dict(hat=CO[0], ngan_hang=CO[1]), so_bo=min(n, nm), so_bo_tung_viec=BO, du_so_bo=min(n, nm) >= 1000 and CO[0] >= CO_THAT[0] and CO[1] >= CO_THAT[1], so_hoan_vi=R_HC, hat_giong=GOC, giai={k: g[k] for k in ("he", "lech", "sai_so_lech", "so_bo_giai", "so_bo_kiem", "D_sao", "phan")}, kiem={}, khoang={l: {} for l in D7.LOAI}, phan={l: {} for l in D7.LOAI}, quan_tinh=quan)
    ten_s = {"0": "hai tác động bằng 0", "5": f"hai tác động bằng {MUC_BP:g} bp"}; pt = lambda x: f"{100 * x:.1f}%".replace(".", ",")
    for t in D7.BA_PHEP:
        z = {l: {} for l in D7.LOAI}; adj = {c: {} for c in CACH}
        for l in D7.LOAI:
            z[l]["se_5"], z[l]["se_50"], z[l]["se_95"] = ss = ch["sai_so"][l][t]
            for c in CANH: bn = {s: ch["bao_nham"][l][t][c][s] / n for s in ("0", "5")}; z[l][c] = dict(bao_nham=bn); bang += [dict(hieu=t, loai_no=l, cach=c, vai="chỉ đo cạnh", dot="chọn", tinh_huong=ten_s[s], so_bo=n, ty_le=q, **dict(zip(("lo", "hi"), L.khoang_ty_le(round(q * n), n))), trong_moc=MOC[0] - 1e-12 <= q <= MOC[1] + 1e-12) for s, q in bn.items()]
            for c in CACH:
                bn = {s: ch["bao_nham"][l][t][c][s] / n for s in ("0", "5")}; bm = {s: float(np.mean([x[l][s][t][f"p_{c}"] <= L.MUC for x in rm])) for s in ("0", "5")}; P = np.array([[x[l][t][j][f"p_{c}"] for j in range(len(LUOI))] for x in rl]); tl, ta = (P <= L.MUC).mean(0), (P <= ch["nguong"][l][t][c]).mean(0); luoi = LUOI; adj[c][l] = D80(luoi, ta); d8 = D80(luoi, tl, bn["5"])
                z[l][c] = dict(bao_nham=bn, bao_nham_moi=bm, nguong_p_chinh=ch["nguong"][l][t][c], D80_se=d8, D80=None if d8 is None else d8 * ss[1], D80_chinh_co=adj[c][l], luoi_max=max(luoi)); cs += [dict(hieu=t, loai_no=l, cach=c, D_theo_sai_so=d, D_bp_o_sai_so_giua=d * ss[1], cong_suat=float(a), cong_suat_chinh_co=float(b), so_bo=len(rl)) for d, a, b in zip(luoi, tl, ta)]
                for dot, so_, q in (("chọn", n, bn), ("đo lại trên bộ mới", nm, bm)):
                    for s in ("0", "5"): lo, hi = L.khoang_ty_le(round(q[s] * so_), so_); bang.append(dict(hieu=t, loai_no=l, cach=c, vai="đem chọn", dot=dot, tinh_huong=ten_s[s], so_bo=so_, ty_le=q[s], lo=lo, hi=hi, trong_moc=MOC[0] - 1e-12 <= q[s] <= MOC[1] + 1e-12))
        cach, vi, dat = chon_cach(bnn := {c: {l: z[l][c]["bao_nham"] for l in z} for c in CACH}, adj); dat_chon = dat
        if dat:
            xau = [f"{l}, {ten_s[s]}: {pt(q)}" for l in z for s, q in z[l][cach]["bao_nham_moi"].items() if not MOC[0] - 1e-12 <= q <= MOC[1] + 1e-12]
            if xau: dat, vi = False, f"cách ({cach}) đạt ở lượt chọn nhưng báo nhầm ra ngoài 2,5%–7,5% trên bộ mới ({'; '.join(xau)})"
        else: vi += " (" + "; ".join(f"cách ({c}), {l}, {ten_s[s]}: {pt(q)}" for c in CACH for l in z for s, q in z[l][c]["bao_nham"].items()) + ")"
        h["kiem"][t] = dict(cach=cach, dat=dat, ly_do=vi, dat_luc_chon=dat_chon, khoi=chon_khoi(bnn), **z)
    h["khoi_phan"] = kp = h["kiem"]["D1"]["khoi"] or DU_PHONG   # độ dài khối cho khoảng của phần đóng góp: khối đã chọn cho D1; không khối nào đạt thì khối 3 năm
    TEN_PHAN = {k: f"tráo chung một hoán vị, {D7.TEN_CACH[k]}" for k in CACH[1:]}
    def mot_phu(l, ten, c, that, lay):
        """Độ phủ ở hai tình huống. that[s]: giá trị thật; lay(x, s): (lo, hi) của một bộ."""
        o = {s: float(np.mean([lay(x, s)[0] <= that[s] <= lay(x, s)[1] for x in rm])) for s in ("0", "5")}; phu.extend(dict(dai_luong=ten, loai_no=l, cach=c, tinh_huong=ten_s[s], gia_tri_that=that[s], so_bo=nm, do_phu=v, **dict(zip(("lo", "hi"), L.khoang_ty_le(round(v * nm), nm))), trong_moc=MOC_PHU[0] - 1e-12 <= v <= MOC_PHU[1] + 1e-12) for s, v in o.items()); return dict(phu=o, in_khoang=all(MOC_PHU[0] - 1e-12 <= v <= MOC_PHU[1] + 1e-12 for v in o.values()), mo_ta="; ".join(f"{ten_s[s]}: {pt(v)}" for s, v in o.items()))
    for l in D7.LOAI:
        for t in D7.KIEM:
            goc = "D0" if t == "D★" else t; that = {"0": 0.0, "5": g["D_sao"][l] if t == "D★" else 0.0}; ca = {c: mot_phu(l, t, c, that, lambda x, s, c=c: (x[l][s][t][f"lo_{c}"], x[l][s][t][f"hi_{c}"])) for c in CACH}; c = h["kiem"][goc]["cach"]; h["khoang"][l][t] = ca[c]
        for j, y in enumerate(L.YEU_TO): h["phan"][l][y] = mot_phu(l, f"phần: {L.TEN_YEU_TO[y]}", TEN_PHAN[kp], {"0": 0.0, "5": g["phan"][l][y]}, lambda x, s, j=j: (x[l][f"phan{s}"][j][f"lo_{kp}"], x[l][f"phan{s}"][j][f"hi_{kp}"]))
    cu = L.doc_ket_qua("hieu_chuan/D_hieu_chuan.json"); moi = json.loads(json.dumps(h, default=float)); bo_gio = lambda x: {k: v for k, v in (x or {}).items() if k not in ("gio", "giay")}
    if bo_gio(cu) == bo_gio(moi): h["gio"], h["giay"] = cu["gio"], cu["giay"]          # gọi lại mà không có gì mới thì giữ giờ của lần tính đầu
    ghi("bao_nham.csv", pd.DataFrame(bang)); ghi("cong_suat.csv", pd.DataFrame(cs)); ghi("do_phu.csv", pd.DataFrame(phu)); ghi("D_hieu_chuan.json", h); return h


def in_tong(h, noi=print):
    noi(f"HIỆU CHUẨN TRÊN DỮ LIỆU GIẢ: {h['so_bo']} bộ cho mỗi phép kiểm và mỗi loại nợ, {h['co']['hat']:,} hạt, {h['co']['ngan_hang']:,} ngân hàng" + ("" if h["du_so_bo"] else ". CHƯA ĐỦ cỡ hoặc số bộ: chỉ là bản thử"))
    for t, z in h["kiem"].items():
        noi(f"  {t}: " + f"dùng cách ({z['cach']}), {D7.TEN_CACH[z['cach']]}" + ("" if z["dat"] else ". P CHƯA ĐỦ TIN CẬY") + f" — {z['ly_do']}")
        for l in D7.LOAI:
            noi(f"    {l}: tráo từng năm (chỉ in cạnh) báo nhầm {100 * z[l]['ii1']['bao_nham']['0']:.1f}% / {100 * z[l]['ii1']['bao_nham']['5']:.1f}%")
            for c in CACH: q = z[l][c]; noi(f"    {l} ({c}): báo nhầm {100 * q['bao_nham']['0']:.1f}% / {100 * q['bao_nham']['5']:.1f}%; trên bộ mới {100 * q['bao_nham_moi']['0']:.1f}% / {100 * q['bao_nham_moi']['5']:.1f}%; D nhỏ nhất bắt được 80%: {'ngoài lưới' if q['D80'] is None else format(q['D80_se'], '.2f') + ' lần sai số, tức ' + format(q['D80'], '.2f') + ' bp ở sai số giữa dải'}")
    noi(f"  độ dài khối cho khoảng của phần đóng góp: {h['khoi_phan'][2:]} năm. Không đọc bảng nào: {h['kiem_tach_roi']}")
    for l in D7.LOAI: noi(f"  khoảng 95% được in, {l}: " + (", ".join([t for t in h["khoang"][l] if h["khoang"][l][t]["in_khoang"]] + [L.TEN_YEU_TO[y] for y in L.YEU_TO if h["phan"][l][y]["in_khoang"]]) or "không khoảng nào"))


def tat_ca(n, noi=print):
    """Chạy hết, theo thứ tự. Mỗi việc chia cho n tiến trình riêng; tiến trình nào hỏng thì dừng cả lệnh."""
    for v in VIEC:
        t = time.time(); con = [subprocess.Popen([sys.executable, "-B", str(Path(__file__).resolve()), v, str(k), str(n)]) for k in range(n)]; ma = [c.wait() for c in con]
        if any(ma): L.dung(f"việc {v}: có tiến trình dừng với mã {ma}. Chạy lại đúng lệnh này để làm tiếp.")
        if v in ("giai", "chon"): globals()[f"gom_{v}"]()
        noi(f"Hiệu chuẩn, việc {v}: {BO[v]} bộ, {time.time() - t:.0f} giây với {n} tiến trình")
    h = tong(); in_tong(h, noi); return h


if __name__ == "__main__":
    v = sys.argv[1] if len(sys.argv) > 1 else "tat_ca"; L.CAM_DOC = True       # từ đây tiến trình này không đọc được bảng nào trong tam/
    if v == "tat_ca": L.kiem_bam(); L.khoa_dau_vao()                                             # kiểm băm theo chế độ của người dùng, trước khi chuyển sang chế độ dữ liệu giả
    os.environ["R15_GIA"] = "1"                                                # chỉ trong tiến trình này: mọi bộ dữ liệu ở đây là giả, và tệp này không gọi hàm nào đọc thư mục tam/
    if v == "tat_ca": nk = L.NhatKy("7a_hieu_chuan"); tat_ca(int(sys.argv[2]) if len(sys.argv) > 2 else max(1, min(6, (os.cpu_count() or 2) - 2)), nk); nk.xong()
    elif v in VIEC: lam(v, *(int(x) for x in sys.argv[2:4]) if len(sys.argv) > 3 else (0, 1))
    elif v == "mot_bo": print("MOT_BO " + json.dumps(bo_chon(G.Nen(C=CO[0], n_nh=CO[1], hat_giong=15, **KHONG), 0, json.loads((thu_muc() / "viec_giai.json").read_text(encoding="utf-8"))), default=float))
    elif v == "gom": globals()[f"gom_{sys.argv[2]}"]()
    elif v == "tong": in_tong(tong())
    else: L.dung(f"không có việc {v}. Các việc: tat_ca, {', '.join(VIEC)}, gom giai, gom chon, tong")
