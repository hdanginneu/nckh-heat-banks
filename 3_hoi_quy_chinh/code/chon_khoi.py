"""chon_khoi.py — CHỌN ĐỘ DÀI KHỐI khi tráo, và đo báo nhầm của phép kiểm chính. Chạy TRƯỚC khi đọc bất cứ cột kết quả nào của ngân hàng.
  chon_khoi.py chuan_bi → đo quán tính của nhiệt 1981–2024, ghi danh sách ngân hàng của bảng giả (mặc định: mọi ngân hàng của mô hình chính)
  chon_khoi.py chay k n → tiến trình thứ k trong n tiến trình; khối nào có tệp rồi thì bỏ qua, nên đứt thì chạy lại là tiếp
  chon_khoi.py xet      → khoảng 95% nào còn cắt mốc 2,5% hay 7,5% thì ghi việc chạy thêm (tới 8.000 nền)
  chon_khoi.py dinh     → áp quy tắc cho mô hình chính, khoá độ dài khối của lần chạy (ck_quyet.json). Sau đó chay và xet chạy lần nữa cho các phép kèm theo, ở đúng độ dài vừa khoá
  chon_khoi.py gop      → bảng đủ, ghi chon_khoi.json
Quy tắc ra độ dài khác 5: dùng độ dài đó làm p chính và báo rõ. Không độ dài nào đạt: vẫn chạy tiếp với 5 năm, nhưng dat = false và báo cáo ghi p chưa đủ tin cậy. Mốc 2,5–7,5% không nới.
Bảng giả lấy KHUNG THẬT của lần chạy (khoá dòng, mạng tiền gửi, FarmShare, ngô–đậu tương, mưa); nhiệt và kết quả là giả (so_gia.py), không có tác động nào của nóng.
Mỗi nền: một bản đồ nhiệt giả, một bộ sai số cho mỗi ô; chạy đúng mô hình chính (lớp TK, cột C), rồi tính p cho đủ năm độ dài khối. Mỗi nền cho mỗi ô đúng một bộ, nên các bộ trong một ô độc lập và khoảng 95% tính theo số nền.
Quy tắc: lấy độ dài NGẮN NHẤT có báo nhầm ở mức 5% nằm trong 2,5–7,5% ở mọi ô của lưới (quán tính sai số 0; 0,3; 0,5; 0,7 × hai cỡ cú sốc), với quán tính của nhiệt ở đúng mức đo được.
Kèm, ở cùng mức đó: phép kiểm trên mẫu ngắn của tổn thất cộng dồn (25 mùa hè 1995–2019; độ dài khối khác 5 thì 24 mùa hè 1996–2019), và phép kiểm mức chênh hai nửa mẫu khi hai nửa cùng bằng 0 và cùng bằng nhau, khác 0."""
import sys
from chung import *
from so_gia import NhietGia, SaiSo, do_nhiet

TAM, HATC = OUT / "tam_chon_khoi", 20261225; O = [(q, c) for c in tham_so.CK_SOC for q in tham_so.QT_LUOI]; MOT = {"chinh": 25, "phu": 25, "du_co": 5}      # số nền trong mỗi tệp
NHAN = {"diem": "mức đo được", "hi": "đầu trên của khoảng 95%"}; MUC5 = .05


class May:
    """Mô hình chính trên khung thật, nhận nhiệt giả và kết quả giả. nho=True: chỉ các ngân hàng trong danh sách của bước chuẩn bị (mặc định là tất cả)."""
    def __init__(self, M, cb, nho=True, phu=False):
        idx = dong(M, None, cay=True); idx = idx[M.B.idrssd.loc[idx].isin(set(cb["ngan_hang"])).to_numpy()] if nho else idx; s = M.B.loc[idx]; hat = np.unique(M.W[idx.to_numpy()].indices)
        self.sinh, self.sai, self.idx, self.phu = NhietGia(M, cb["nhiet"], hat), SaiSo(s), idx, phu; self.T = TK(M, idx, "gon", ys=()); self.M = M; self.T.kieu = np.float32
        if phu: NT = nam_tt(); self.d = khoi(); self.k25 = s.year.isin(NT).to_numpy(); self.T25 = TK(M, idx[self.k25], "gon", ys=(), years=NT); self.P25 = xep_chinh(len(NT)); self.H = HaiNua(M, idx, "gon", chuan=self.T.chuan); self.kh = idx.isin(self.H.idx); self.T25.kieu = self.H.T[0].kieu = self.H.T[1].kieu = np.float32
        self.xep = {d: cach_xep(30, d, TS["R_NAM"]) for d in tham_so.DO_DAI_THU}

    def mot_nen(self, i, muc):
        """Một nền nhiệt. Trả về danh sách (phép, độ dài khối, quán tính sai số, cỡ cú sốc, p)."""
        rng = np.random.default_rng([HATC, int(muc == "hi"), i]); G = self.sinh(rng, muc); cat = lambda Y: np.clip(Y, *np.quantile(Y, [.01, .99], axis=0)); R = []; T = self.T; T.M = voi_nhiet(self.M, G); T.bo_manh(); E = self.sai(rng, O); h = T.ham_nhiet()(IDENT)
        if not self.phu:
            V = np.linalg.inv(T.XX(np.arange(30)[None])[0]); b1 = 3 * V[4, 4] ** .5; j = [k for k, (q, c) in enumerate(O) if q in (.3, .7) and c == tham_so.CK_SOC[-1]]; Y = T.ab.resid(cat(np.column_stack([E, E[:, j] + (b1 * h)[:, None]]))); ten = [("chính", *o) for o in O] + [("chính, có tác động chung", *O[k]) for k in j]; self.b0 = T.xep(np.arange(30)[None], y=Y)[0][0]
            for d in tham_so.DO_DAI_THU: P, du = self.xep[d]; th = T.xep(P, y=Y, dai=d)[0]; p = p_du(th) if du else p_vuot(self.b0, th); R += [(a, d, q, c, float(v)) for (a, q, c), v in zip(ten, p)]
        else:
            T5 = self.T25; T5.M = T.M; T5.bo_manh(); p = p_du(T5.xep(self.P25, y=T5.ab.resid(cat(E[self.k25])), dai=self.d)[0]); R += [(ten_tt(), self.d, q, c, float(v)) for (q, c), v in zip(O, p)]
            f = h[self.kh] * self.M.B.FS10.loc[self.H.idx].to_numpy(float); x, V = next(T._tung_lan([IDENT], 1)); b2 = 3 * float(T.c @ V @ T.c) ** .5; e = E[self.kh]; self.H.dat(G, cat(np.column_stack([e, e + (b2 * f)[:, None]]))); p = p_du(self.H.chenh()[2])
            R += [(a, self.d, q, c, float(v)) for (a, q, c), v in zip([("hai nửa cùng bằng 0", *o) for o in O] + [("hai nửa cùng bằng nhau, khác 0", *o) for o in O], p)]
        return R


def chuan_bi():
    b = Buoc("chon_khoi_chuan_bi"); M = nap(khung=True); assert M.khung and not set(M.B.columns) & {DOI_TEN.get(c, c) for c in COT_KET_QUA}; do = do_nhiet(M); s = M.B.loc[dong(M, None, cay=True)].drop_duplicates("idrssd"); rng = np.random.default_rng([HATC, 1]); n = TS["CK_NGAN_HANG"]
    if len(s) <= 1.2 * n: nh = sorted(s.idrssd)
    else: nh = sorted(np.concatenate([rng.choice(np.sort(g.idrssd.to_numpy()), max(8, round(n * len(g) / len(s))) if len(g) > 8 else len(g), replace=False) for _, g in s.groupby("division")]))
    q = json.load(open(TEP["quan_tinh_nong.json"], encoding="utf-8")); r18 = (q.get("chinh") or {}).get("diem"); cung = q.get("nam_cuoi") == do["nam_cuoi"]
    b.ghi("ck_chuan_bi.json", dict(ngan_hang=nh, so_ngan_hang_ca_bang=len(s), nhiet=do)); Q = [dict(phan=t, quan_tinh=do[k]["diem"], lo=do[k]["lo"], hi=do[k]["hi"], phan_do_lech_chuan=do["co"][k]) for k, t in (("hat", "riêng của hạt (trừ trung bình hạt và trung bình vùng–năm)"), ("vung", "chung của vùng (trừ trung bình cả nước)"), ("ca_nuoc", "chung cả nước"))]; b.ghi("ck_quan_tinh_nhiet.csv", Q)
    b.ghi("ck_so_voi_r18.json", dict(r16_do=do["hat"]["diem"], r18_do=r18, cung_so_nam=cung, lech=None if r18 is None else do["hat"]["diem"] - r18, L_km=do["L_km"], L_km_r18=(q.get("khop_khoang_cach") or {}).get("L_km")))
    if cung and r18 is not None and abs(do["hat"]["diem"] - r18) > .02: sys.exit(f"DỪNG: quán tính của nhiệt r16 đo {do['hat']['diem']:.3f}, r18 đo {r18:.3f}, trên cùng 1981–2024. Một trong hai bên sai.")
    log("quán tính của nhiệt 1981–2024: " + "; ".join(f"{x['phan']} {x['quan_tinh']:.2f} [{x['lo']:.2f}; {x['hi']:.2f}]" for x in Q) + f"; bảng giả dùng {len(nh)}/{len(s)} ngân hàng"); b.xong()


def so_nen():
    """Số nền phải chạy cho từng loại việc. them_*.json do bước xet ghi. Các phép kèm theo ("phu") chỉ chạy sau khi đã khoá độ dài khối."""
    them = {}; n = {("chinh", "diem"): TS["CK_NEN"], ("chinh", "hi"): TS["CK_NEN"], ("du_co", "diem"): TS["CK_NEN_CO_THAT"]} | ({("phu", "diem"): TS["CK_NEN"]} if da_xong("chon_khoi_dinh") else {})
    for f in TAM.glob("them_*.json"): them |= json.load(open(f, encoding="utf-8"))
    cb = json.load(open(OUT / "ck_chuan_bi.json", encoding="utf-8"))
    if len(cb["ngan_hang"]) == cb["so_ngan_hang_ca_bang"]: n.pop(("du_co", "diem"))                # bảng thu nhỏ đã là cả bảng thì không có gì để so
    return {k: them.get("_".join(k), v) for k, v in n.items()}


def viec(): return [(a, m, k) for (a, m), n in so_nen().items() for k in range(-(-n // MOT[a]))]


def tep(v): return TAM / f"kq_{v[0]}_{v[1]}_{v[2]:04d}.csv"


def chay(k, n):
    kiem_lan_chay(); TAM.mkdir(exist_ok=True); V = [v for j, v in enumerate(viec()) if j % n == k and not tep(v).exists()]; cb = json.load(open(OUT / "ck_chuan_bi.json", encoding="utf-8")); cu = None; M = nap(khung=True) if V else None
    for dem, v in enumerate(V):
        if v[0] != cu: may = None; may = May(M, cb, nho=v[0] != "du_co", phu=v[0] == "phu"); cu = v[0]
        i0 = v[2] * MOT[v[0]]; ghi_vao(tep(v), pd.DataFrame([(i, *x) for i in range(i0, i0 + MOT[v[0]]) for x in may.mot_nen(i, v[1])], columns=["nen", "phep", "do_dai", "quan_tinh_sai_so", "soc", "p"]))
        if dem % 10 == 0: log(f"chọn khối, tiến trình {k + 1}/{n}: {dem + 1}/{len(V)} khối")


def bang():
    n = so_nen(); BANG = "cả bảng" if ("du_co", "diem") not in n else "thu nhỏ"; R = []; thieu = [v for v in viec() if not tep(v).exists()]
    if thieu: sys.exit(f"DỪNG: bước chọn khối còn thiếu {len(thieu)} khối. Gõ lại  bash chay.sh  để chạy tiếp.")
    for (a, m), so in n.items():
        d = pd.concat([pd.read_csv(tep((a, m, k))) for k in range(-(-so // MOT[a]))])
        for (ph, l, q, c), g in d.groupby(["phep", "do_dai", "quan_tinh_sai_so", "soc"], sort=False):
            T = len(nam_tt()) if ph == ten_tt() else 30; x, N = int((g.p <= MUC5 + 1e-12).sum()), len(g); assert N == g.nen.nunique(); lo, hi = cp_interval(x, N); du = T // l <= 6
            R.append(dict(bang="đủ cỡ" if a == "du_co" else BANG, phep=ph, quan_tinh_nhiet=NHAN[m], do_dai=l, quan_tinh_sai_so=q, soc=c, so_nen=N, bao_nham=x / N, sai_so_mo_phong=(x / N * (1 - x / N) / N) ** .5, lo=lo, hi=hi, so_cach_xep=float(so_cach(T, l)), cach_tinh="đếm đủ" if du else f"{TS['R_NAM']} lượt lấy đều", p_nho_nhat=1 / so_cach(T, l) if du else 1 / (1 + TS["R_NAM"])))
    return pd.DataFrame(R)


def con_cat_moc(d): return ((d.lo < tham_so.DAT_LO) & (d.hi > tham_so.DAT_LO)) | ((d.lo < tham_so.DAT_HI) & (d.hi > tham_so.DAT_HI))


def luoi(d): return d[(d.bang != "đủ cỡ") & (d.phep == "chính") & (d.quan_tinh_nhiet == NHAN["diem"])]


def chon(d):
    """Quy tắc: độ dài ngắn nhất mà báo nhầm nằm trong 2,5–7,5% ở mọi ô của lưới. Không độ dài nào đạt thì trả về None."""
    ok = d.groupby("do_dai").bao_nham.apply(lambda v: v.between(tham_so.DAT_LO, tham_so.DAT_HI).all()); return int(ok.index[ok].min()) if ok.any() else None


def xet():
    lan = "phu" if da_xong("chon_khoi_dinh") else "chinh"; f = TAM / f"them_{lan}.json"
    if f.exists() or TS["CK_NEN_TOI_DA"] <= TS["CK_NEN"]: return
    d = bang(); them = {}; x = luoi(d) if lan == "chinh" else d[~d.phep.str.startswith("chính")]
    if con_cat_moc(x).any(): them[f"{lan}_diem"] = TS["CK_NEN_TOI_DA"]
    ghi_vao(f, them); log(f"chọn khối: khoảng 95% còn cắt mốc 2,5% hay 7,5% ở {list(them)}; tăng tới {TS['CK_NEN_TOI_DA']} nền" if them else "chọn khối: không ô nào cần chạy thêm")


def van_tay(M, cb, so=2):
    """p của vài nền đầu tiên, để bảng kiểm rò rỉ chạy lại trên bảng đã xoá hẳn các cột kết quả và so từng số."""
    may = May(M, cb); return [round(x[4], 12) for i in range(so) for x in may.mot_nen(i, "diem")]


def muc_bao_nham(d):
    """Tỷ lệ báo nhầm của từng độ dài khối: nhỏ nhất và lớn nhất qua các ô của lưới."""
    return {str(int(l)): dict(nho_nhat=float(g.min()), lon_nhat=float(g.max()), dat=bool(g.between(tham_so.DAT_LO, tham_so.DAT_HI).all())) for l, g in d.groupby("do_dai").bao_nham}


def cau_ket(c):
    """Câu báo kết quả của quy tắc. c: độ dài quy tắc chọn, None khi không độ dài nào đạt."""
    if c is None: return f"Không độ dài khối nào có tỷ lệ báo nhầm trong 2,5–7,5% ở mọi ô của lưới. Vẫn in hệ số và p của đủ năm độ dài, p chính giữ khối {tham_so.KHOI} năm; {CHUA_TIN}."
    if c != tham_so.KHOI: return f"Quy tắc chọn khối {c} năm, khác {tham_so.KHOI} năm đặt lúc đầu. p chính và khoảng 90% của lần chạy này dùng khối {c} năm."
    return f"Quy tắc chọn khối {c} năm, đúng độ dài đặt lúc đầu."


def dinh():
    """Áp quy tắc và khoá độ dài khối. Chưa đọc cột kết quả nào của ngân hàng."""
    b = Buoc("chon_khoi_dinh"); d = luoi(bang()); c = chon(d); b.ghi("ck_quyet.json", dict(do_dai_khoi=c or tham_so.KHOI, quy_tac_chon=c, dat=c is not None, ty_le_bao_nham=muc_bao_nham(d), lan_chay=b.L["ma"]))
    log("báo nhầm ở mức 5%, quán tính của nhiệt ở mức đo được (%):\n" + (100 * d.pivot_table(index="do_dai", columns=["soc", "quan_tinh_sai_so"], values="bao_nham")).round(1).to_string()); log(cau_ket(c)); b.xong()


def gop():
    b = Buoc("chon_khoi"); d = bang(); b.ghi("ck_bang.csv", d); q = quyet(); c = q["quy_tac_chon"]; KH = khoi(); cb = json.load(open(OUT / "ck_chuan_bi.json", encoding="utf-8")); vt = van_tay(nap(khung=True), cb); assert chon(luoi(d)) == c
    P = d[~d.phep.str.startswith("chính")]; phu = {ph: bool(g.bao_nham.between(tham_so.DAT_LO, tham_so.DAT_HI).all()) for ph, g in P.groupby("phep")}; mp = {ph: dict(nho_nhat=float(g.min()), lon_nhat=float(g.max())) for ph, g in P.groupby("phep").bao_nham}
    canh = [] if c == tham_so.KHOI else [cau_ket(c)]; hi = d[(d.phep == "chính") & (d.quan_tinh_nhiet == NHAN["hi"]) & (d.do_dai == KH)]
    if not hi.bao_nham.between(tham_so.DAT_LO, tham_so.DAT_HI).all(): canh.append(f"Nếu quán tính của nhiệt ở đầu trên của khoảng 95% thì khối {KH} năm báo nhầm từ {100 * hi.bao_nham.min():.1f}% tới {100 * hi.bao_nham.max():.1f}%, có ô ra ngoài mốc cho phép.".replace(".", ",", 2))
    ch = d[(d.phep == "chính, có tác động chung") & (d.quan_tinh_nhiet == NHAN["diem"]) & (d.do_dai == KH) & (d.bang != "đủ cỡ")]
    if len(ch) and not ch.bao_nham.between(tham_so.DAT_LO, tham_so.DAT_HI).all(): canh.append(f"Khi nóng có tác động chung như nhau ở mọi ngân hàng, dù không chênh theo FarmShare, khối {KH} năm báo nhầm từ {100 * ch.bao_nham.min():.1f}% tới {100 * ch.bao_nham.max():.1f}%, có ô ra ngoài mốc 2,5–7,5%. Trường hợp này không dùng để chọn độ dài khối, nhưng phải đọc cùng p chính.".replace(".", ",", 2))
    b.ghi("chon_khoi.json", dict(do_dai_khoi=KH, dat=q["dat"], quy_tac_chon=c, ty_le_bao_nham=q["ty_le_bao_nham"], nam_cuoi_nhiet=cb["nhiet"]["nam_cuoi"], dung_ket_qua_ngan_hang=False, du_lieu_gia=GIA, so_nen={"_".join(k): v for k, v in so_nen().items()}, phep_phu_dat=phu, phep_phu_bao_nham=mp, canh_bao=canh, van_tay=vt, lan_chay=b.L["ma"]))
    log("phép kèm theo: " + "; ".join(f"{k} {'đạt' if v else 'KHÔNG đạt'}" for k, v in phu.items()))
    for x in canh: log("CẢNH BÁO: " + x)
    b.xong()


if __name__ == "__main__":
    if sys.argv[1] == "chay": chay(int(sys.argv[2]), int(sys.argv[3]))
    else: dict(chuan_bi=chuan_bi, xet=xet, dinh=dinh, gop=gop)[sys.argv[1]]()
