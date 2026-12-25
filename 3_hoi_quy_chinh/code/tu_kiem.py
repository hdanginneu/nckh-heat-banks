"""tu_kiem.py — tự kiểm toàn gói trên DỮ LIỆU GIẢ rồi ghi TU_KIEM.md. Không đọc tệp thật nào.
  python3 -B tu_kiem.py <thư mục làm việc>        chạy hết (khoảng 8 phút)
  python3 -B tu_kiem.py trong                      phần thử công thức, do lệnh trên tự gọi
  python3 -B tu_kiem.py dat_san <ra5|ra3|khong>    đặt sẵn p cho bước chọn khối, để thử đủ ba nhánh của quy tắc và để chạy nhanh phần sau (mỗi nhánh chạy tới báo cáo); chỉ chạy được trên dữ liệu giả"""
import json, os, re, shutil, signal, subprocess, sys, time
from itertools import permutations
from pathlib import Path
import numpy as np, pandas as pd
DAY = Path(__file__).resolve().parent; GOI = DAY.parent; KQ_ = []; chung_tin = "p này chưa đủ tin cậy, không gọi là có ý nghĩa thống kê"; NGUYEN_VAN = {"fa_core.py", "3_song_sot.py", "gia_bang30.py"}


def ghi(diem, ten, dat, ct): KQ_.append(dict(diem=diem, ten=ten, dat=bool(dat), chi_tiet=ct)); print(("ĐẠT   " if dat else "TRƯỢT ") + f"[{diem}] {ten}: {ct}", flush=True)


# ------------------------------------------------------------------ phần 1: công thức, chạy trong tiến trình riêng có đủ biến môi trường
def trong():
    import copy, b0_kiem_dau_vao; b0_kiem_dau_vao.main()
    from chung import IDENT, TK, NAM, NAM_HS, NUA, LIN, RAIN, CTRL, F, HaiNua, dong, nap, nap_nen, voi_nhiet, p_vuot, p_du, khoang, xep_khoi, trao_nam, cach_xep
    import chung, tham_so, chon_khoi, so_gia, doi_chung, phep3, phep5, phep6, phep9, ro_ri, bao_cao
    # ---- xếp khối, tráo năm, p, khoảng
    x, y = np.array([1., 2, 4, 8, 16]), np.array([1., 3, 9, 27, 81]); tk = lambda o: abs(np.corrcoef(x[list(o)], y)[0, 1]); P5 = list(permutations(range(5)))
    dem = sum(np.mean([tk(b) >= tk(a) * (1 - 1e-10) for b in P5]) <= .05 for a in P5); DC = [b for b in P5 if all(b[i] != i for i in range(5))]                     # cách cũ: a là thời tiết "thật", chỉ so với các hoán vị mà năm nào cũng đổi chỗ so với a
    cu = sum((1 + sum(tk([a[b[i]] for i in range(5)]) >= tk(a) * (1 - 1e-10) for b in DC)) / (1 + len(DC)) <= .05 for a in P5); ghi("V1", "5 năm, đủ 120 hoán vị", dem == 6 and cu == 24, f"cách mới {dem} thứ tự có p ≤ 0,05 (đúng ra 6); cách cũ {cu} (đúng ra 24)")
    n = pd.Series([tuple(h) for h in trao_nam(4, 60000)]).value_counts(); chi = float(((n - 2500) ** 2 / 2500).sum()); ghi("V1", "tráo từng năm lấy đều từ mọi hoán vị, có cả hoán vị giữ nguyên", len(n) == 24 and chi < 49.7 and (0, 1, 2, 3) in n.index, f"4 năm, 60.000 lượt: đủ {len(n)}/24 hoán vị, khi bình phương {chi:.0f} (ngưỡng 0,1% là 49,7)")
    ok = True
    for T, d, m in ((30, 5, 720), (25, 5, 120), (30, 6, 120)): P = xep_khoi(T, d); ok &= len(P) == m == len(set(map(tuple, P))) and (P[0] == np.arange(T)).all() and (np.sort(P, 1) == np.arange(T)).all() and (np.diff(P.reshape(m, -1, d), axis=2) == 1).all() and (P.reshape(m, -1, d)[:, :, 0] % d == 0).all()
    ghi("M2", "xếp khối", ok, "720 cách cho 30 năm khối 5; 120 cách cho 25 năm khối 5 và 30 năm khối 6; hàng đầu là cách thật; trong mỗi khối năm vẫn liền nhau và đúng thứ tự")
    ghi("V1, M2", "bằng nhau thì tính là vượt; p nhỏ nhất", p_vuot(-.3, np.array([.3 * (1 - 1e-13), .1, -.2])) == .5 and p_du(np.array([[5.], [1.], [-5 * (1 - 1e-13)], [2.]]))[0] == .5 and p_du(np.r_[9., np.ones(719)][:, None])[0] == 1 / 720, "tráo năm: (1 + 1)/(1 + 3); khối: 2/4; cách thật đứng một mình thì p = 1/720")
    rng = np.random.default_rng(8); l = 0
    for _ in range(30):
        z = rng.normal(size=(2, 30)); z -= z.mean(1, keepdims=True); P = xep_khoi(30, 5); th = (z[1] * z[0][P]).sum(1) / (z[0] @ z[0]) + (g := (z[0] * z[0][P]).sum(1) / (z[0] @ z[0])) * 2.0; lo, hi = khoang(th, g); pb = lambda b: np.mean(np.abs(th - b * g) >= abs(th[0] - b) * (1 - 1e-12)); e = 1e-7; l += not (pb(lo + e) > .10 and pb(hi - e) > .10 and pb(lo - e) <= .10 + 1e-9 and pb(hi + e) <= .10 + 1e-9)
    ghi("M2", "khoảng 90% khớp với phép kiểm", l == 0, "30 bộ: p của mọi β ngay trong khoảng trên 0,10, ngay ngoài khoảng từ 0,10 trở xuống")
    def phu(tac_dong, D, hat):
        """Hai chuỗi 30 năm có quán tính 0,25 và 0,7, tác động đã biết: khoảng mới và khoảng 'hệ số ± 1,6449 × độ lệch chuẩn' chứa số thật bao nhiêu lần."""
        r = np.random.default_rng(hat); P = xep_khoi(30, 5); m = c = 0
        for _ in range(D): u = so_gia.ar(r, .25, 30); v = so_gia.ar(r, .7, 30); u -= u.mean(); v = v - v.mean() + tac_dong * u; th, g = (v * u[P]).sum(1) / (u @ u), (u * u[P]).sum(1) / (u @ u); lo, hi = khoang(th, g); m += lo <= tac_dong <= hi; c += abs(th[0] - tac_dong) <= 1.6449 * th[1:].std(ddof=1)
        return m / D, c / D
    a, b = phu(0.0, 3000, 91), phu(1.5, 3000, 92); ghi("R2", "độ phủ của khoảng 90% dựng bằng cách đảo chính phép tráo", all(.86 < q[0] < .93 for q in (a, b)) and b[1] > .97, f"{a[0]:.1%} khi không có tác động, {b[0]:.1%} khi tác động lớn; cách cũ (hệ số ± bội số độ lệch chuẩn, nay đã bỏ) {a[1]:.1%} và {b[1]:.1%}, tức là quá rộng khi có tác động")
    # ---- chọn độ dài khối
    H = lambda v: pd.DataFrame([dict(do_dai=d, bao_nham=q) for d, qs in v.items() for q in qs]); ck = chon_khoi; kq = [ck.chon(H(v)) for v in ({1: (.05, .15), 2: (.05, .09), 3: (.06, .085), 5: (.05, .06), 6: (.05, .055)}, {1: (.05, .15), 3: (.06, .07), 5: (.05, .06)}, {3: (.05, .09), 5: (.02, .06)})]
    ghi("K4", "quy tắc: ngắn nhất đạt ở mọi ô; ba nhánh", kq == [5, 3, None] and "đúng độ dài" in ck.cau_ket(5) and "khác 5 năm" in ck.cau_ket(3) and chung.CHUA_TIN in ck.cau_ket(None), "ra 5; ra độ dài khác thì dùng độ dài đó và nói là khác 5; không độ dài nào đạt (báo nhầm quá thấp cũng là không đạt) thì giữ 5 và ghi p chưa đủ tin cậy")
    c = ck.con_cat_moc(pd.DataFrame(dict(lo=[.03, .06, .02, .08], hi=[.05, .08, .03, .1]))); ghi("K2", "khoảng 95% còn cắt mốc 2,5% hay 7,5% thì chạy thêm", list(c) == [False, True, True, False], "thử bốn khoảng")
    M = nap(); MK = nap(khung=True); cb = json.load(open(chung.OUT / "ck_chuan_bi.json", encoding="utf-8")); do = cb["nhiet"]; may = ck.May(MK, cb); p = {(x[0], x[1], x[2], x[3]): x[4] for x in may.mot_nen(3, "diem")}; rng = np.random.default_rng([ck.HATC, 0, 3]); G3 = may.sinh(rng, "diem"); E3 = may.sai(rng, ck.O); T = TK(voi_nhiet(MK, G3), may.idx, "gon", ys=("a", "b"), y_moi=dict(a=E3[:, 0], b=E3[:, 7])); l = 0
    for d in (5, 6): P = xep_khoi(30, d); th = T.chay([T.pm(q) for q in P])[0]; l = max(l, np.abs(p_du(th) - [p[("chính", d, *ck.O[0])], p[("chính", d, *ck.O[7])]]).max())
    ghi("K1", "bước chọn khối chạy đúng hàm hồi quy chính", l < 1e-12, f"p của khối 5 và 6 năm so với dựng nhiệt rồi hồi quy thẳng từng cách xếp, hai ô của lưới: lệch {l:.0e}")
    r = np.random.default_rng(5); sinh = so_gia.NhietGia(MK, dict(do, ca_nuoc=dict(diem=.4), vung=dict(diem=.4), hat=dict(diem=.4), L_km=300, co=dict(ca_nuoc=.5, vung=.7, hat=.5))); q = [so_gia.do_nhiet(voi_nhiet(MK, sinh(r)), so_lan=2) for _ in range(25)]; qt = np.mean([x["hat"]["diem"] for x in q]); km = np.median([x["L_km"] for x in q])
    ghi("K1, K3", "nhiệt giả: đo lại ra đúng số đã đặt", abs(qt - .4) < .03 and 200 <= km <= 400, f"đặt quán tính 0,40 và 300 km; đo lại trung bình {qt:.2f} và {km:.0f} km (25 bản đồ)")
    sB = MK.B.loc[may.idx]; e = np.stack([may.sai(r, [(0.7, 0.0), (0.7, .3)]) for _ in range(20)]); d1 = (e[:, :, 1] - e[:, :, 0]) / np.maximum(sB.FS10.to_numpy(float), 1e-12); k = sB.FS10.to_numpy(float) > 0; bn = pd.DataFrame(dict(id=sB.idrssd, y=sB.year, v=e[0, :, 0])); tr = bn.merge(bn.assign(y=bn.y + 1), on=["id", "y"]); vn = sB.div_year.to_numpy()
    ghi("K1", "sai số giả: cỡ và cấu trúc", abs(e[:, :, 0].std() - (1 + 1 / 9) ** .5) < .06 and abs(d1[:, k].std() - .3) < .05 and pd.Series(d1[0][k]).groupby(vn[k]).std().max() < 1e-9, f"độ lệch chuẩn phần không nhân FarmShare {e[:, :, 0].std():.2f} (đúng ra 1,05), cú sốc vùng × năm × FS10 {d1[:, k].std():.2f} (đặt 0,30), như nhau trong vùng–năm; tương quan năm liền của một ngân hàng {np.corrcoef(tr.v_x, tr.v_y)[0, 1]:.2f}")
    import tempfile
    with tempfile.TemporaryDirectory() as td: f = ro_ri.xoa_ket_qua(td); con = set(pd.read_parquet(f).columns); N = chung.Bang30(khung=True, tep=f); giu = chung._M[True], ck.TAM; ck.TAM = Path(td) / "a"; chung._M[True] = N; ck.chay(0, 3); chung._M[True] = giu[0]; ck.TAM = Path(td) / "b"; ck.chay(0, 3); a, b = ({x.name: x.read_bytes() for x in (Path(td) / q).glob("*.csv")} for q in "ab"); ck.TAM = giu[1]
    ghi("K3, rò rỉ 5", "xoá hẳn các cột kết quả khỏi bảng thì bước chọn khối ra cùng số", a == b and len(a) >= 2 and not con & set(chung.COT_KET_QUA), f"{len(a)} khối tính lại trên bảng còn {len(con)} cột, giống từng byte")
    # ---- cách đọc
    d = lambda b, lo, hi, c=-.12: chung.doc(dict(he_so=b, ci90_lo=lo, ci90_hi=hi), c); CA = [(d(-.01, -.05, .03), "MẤT"), (d(-.07, -.15, .01), "chưa đủ dữ liệu"), (d(-.10, -.18, -.02), "CÒN:"), (d(-.05, -.08, -.02), "CÒN CÙNG DẤU nhưng nhỏ"), (d(.10, .05, .15), "ĐỔI DẤU"), (d(.30, -.01, .60), "CHỨA 0, không chứa số gốc"), (d(.13, -.05, .25), "CHỨA 0, không chứa số gốc"), (d(.02, -.03, .06), "MẤT")]
    ghi("Cách đọc", "phép 2, 4, 7, 8: năm trường hợp", all(a["doc"].startswith(b) and bao_cao.ngan(a["doc"]) for a, b in CA), "khoảng chứa 0 mà không chứa số gốc: mất; chứa cả hai: chưa đủ dữ liệu; không chứa 0, chứa số gốc: còn")
    d3 = [phep3.doc3(*v, -.10, -.05) for v in ((-.07, -.12, -.02), (-.30, -.35, -.25), (-.12, -.16, -.08), (.05, .01, .09))]; ghi("Cách đọc", "phép 3: bốn trường hợp", [bao_cao.ngan(x) for x in d3] == ["nằm trong dải", "vượt dải", "vượt dải, chưa chắc", "ngoài dải, phía trên"], "; ".join(bao_cao.ngan(x) for x in d3))
    d6 = [phep6.doc6(dict(he_so=b, ci90_lo=lo, ci90_hi=hi, p_khoi=p)) for b, lo, hi, p in ((-1, -1.5, -.5, .01), (-1, -2.1, .1, .3), (1, .5, 1.5, .01), (-1, -1.9, -.1, .08))]; ghi("Cách đọc", "phép 6: bốn trường hợp", [bao_cao.ngan(x) for x in d6] == ["không chỉ do phép chia", "chưa loại được phép chia", "log tỷ số ngược dấu", "chưa kết luận"], "; ".join(bao_cao.ngan(x) for x in d6))
    # ---- máy tính nhanh ở mọi dạng mô hình
    B = M.B; S = nap_nen("nen_nua_sau.parquet", NUA["2010–2024"]); ic = dong(M, cay=True); l = 0; ten = 0
    for N, idx, k, T in ((M, ic, dict(fs_nam="vung"), 30), (M, ic, dict(fe="bang"), 30), (M, ic, dict(so_hang="chung"), 30), (M, ic, dict(so_hang="don"), 30), (M, ic, dict(nhiet="tho"), 30), (S, dong(S, cay=True, years=NUA["2010–2024"]), dict(years=NUA["2010–2024"], nguon=NAM), 15), (M, dong(M, years=NAM[:25]), dict(years=NAM[:25]), 25), (M, dong(M, cay=True, loc=B.year != 1995), dict(nam_tb=NAM), 30), (M, dong(M, cay=True, them=CTRL), dict(kiem_soat="t1"), 30)):
        T_ = TK(N, idx, "gon" if T != 25 else "goc", **k); P = np.vstack([xep_khoi(T, 5)[[0, 5, 77]], trao_nam(T, 3)]) if T != 15 else np.vstack([xep_khoi(30, 5)[[0, 100, 719]], trao_nam(30, 3)])[:, 15:]; a, b = T_.xep(P), T_.chay([T_.pm(p) for p in P]); e = T_.xep(P[:3], dai=5)[0]; l = max(l, np.abs(e - a[0][:3]).max()); l = max(l, np.abs(a[0] - b[0]).max(), np.abs(a[1] / b[1] - 1).max()); ten += 1
    ghi("Máy tính nhanh", "so với bản dựng nhiệt rồi hồi quy từng lần", l < 1e-9, f"{ten} dạng mô hình (vùng × năm × FarmShare, bang × năm, một số hạng nhiệt, thiết kế phổ biến, nhiệt thô, nửa mẫu lấy thời tiết từ cả 30 năm, 25 năm, bỏ một năm và trừ trung bình trong mẫu, thêm biến t − 1), gộp theo khối hay không, lệch lớn nhất {l:.0e}")
    # ---- độ dài khối khác 5, và khi không độ dài nào đạt
    Q_ = chung.OUT / "ck_quyet.json"; l = 0; dat_ = lambda d, dat=True: Q_.write_text(json.dumps(dict(do_dai_khoi=d, quy_tac_chon=d if dat else None, dat=dat, ty_le_bao_nham={})), encoding="utf-8"); T_ = TK(M, ic, "gon"); goc = T_.du(du_dai=True).dong("DSHR"); HN = HaiNua(M, ic, "gon", ys=("DSHR",)); ok = goc["dai_khoi"] == 5; TD = {}
    for d in (1, 2, 3, 6):
        dat_(d); r = T_.du(du_dai=True).dong("DSHR"); P = chung.xep_chinh(30); ok &= r["dai_khoi"] == d and r["p_khoi"] == goc["p_nam" if d == 1 else f"p_khoi_{d}_nam"] and (d == 1 or r["p_khoi_5_nam"] == goc["p_khoi"]) and (P[0] == np.arange(30)).all() and (r["ci90_lo"] <= 0 <= r["ci90_hi"]) == (r["p_khoi"] > .10) and chung.nam_tt() == NAM[1:25] and chung.xep_chinh(24).shape[1] == 24
        a, b, h = HN.chenh(P[:40]); T1 = [TK(M, HN.idx[k], "gon", ys=("DSHR",), chuan=HN.chuan, years=y, nguon=NAM) for k, y in ((HN.dau, NAM[:15]), (~HN.dau, NAM[15:]))]; ca = [t._tung_lan([IDENT], 1) for t in T1]; XV = [next(c) for c in ca]; bc = np.linalg.solve(sum(x.T @ x for x, _ in XV), sum(x.T @ t.y for (x, _), t in zip(XV, T1)))
        for t, (x, _) in zip(T1, XV): t.y = t.y - x @ bc
        q = [t.chay([t.pm(p) for p in P[:40, k]])[0] for t, k in zip(T1, (slice(0, 15), slice(15, 30)))]; l = max(l, np.abs(q[1] - q[0] - h).max()); TD[d] = r["so_cach_xep"]
    ghi("Chốt 02:42", "độ dài khối khác 5: p chính, khoảng 90%, mức chênh hai nửa", ok and l < 1e-9, f"khối 1, 2, 3, 6 năm: p chính bằng đúng p của độ dài đó ở bản in cạnh, khoảng chứa 0 đúng khi p > 0,10; mức chênh hai nửa so với tính thẳng lệch {l:.0e}; tổn thất cộng dồn chuyển sang 24 mùa hè 1996–2019")
    dat_(5, False); a = [chung.doc(dict(he_so=b, ci90_lo=lo, ci90_hi=hi), -.12)["doc"] for b, lo, hi in ((-.01, -.05, .03), (-.10, -.18, -.02), (.10, .05, .15), (-.07, -.15, .01))] + [phep6.doc6(dict(he_so=b, ci90_lo=lo, ci90_hi=hi, p_khoi=p)) for b, lo, hi, p in ((-1, -1.5, -.5, .01), (1, .5, 1.5, .01), (-1, -2, .1, .3))] + [phep3.doc3(-.30, -.35, -.25, -.10, -.05), phep3.doc3(-.07, -.1, 0, -.10, -.05)]; k = [x.startswith("KHÔNG KẾT LUẬN") for x in a]; giu, bao_cao.DAT = bao_cao.DAT, False; bat = []
    for x in ("Kết quả rõ ở cột C.", "p có ý nghĩa thống kê.", f"{chung.CHUA_TIN}."):
        try: bao_cao.soat_chu(x); bat.append(False)
        except SystemExit: bat.append(True)
    bao_cao.DAT = giu; ghi("Chốt 02:42", "không độ dài nào đạt: câu đọc và chữ trong báo cáo", k == [True] * 3 + [False] + [True] * 2 + [False, True, False] and all(bao_cao.ngan(x) for x in a) and bat == [True, True, False], "câu nào dựa vào p hay khoảng để khẳng định thì thành “không kết luận”; “chưa đủ dữ liệu”, “chưa loại được”, “nằm trong dải” giữ nguyên; báo cáo có chữ “có ý nghĩa” hay “rõ” ngoài câu bắt buộc thì dừng"); Q_.unlink()
    # ---- bỏ hẳn năm 2025: thay mọi số 2025 bằng số bịa thì không gì đổi
    import phep2; mg = chung.doc_muc_nam(["A", "TL"]); nk = ro_ri.nam_ket_qua(); g5 = np.load(chung.TEP["G30.npz"]); w5 = F.windows(NAM, last=2024); ghi("Bỏ 2025", "không số nào của năm 2025 vào được phép nào", mg.year.max() == 2024 and max(nk.values()) == 2024 and np.isnan(M.G[:, 44]).all() and np.isnan(M.mua[:, 44]).all() and np.isfinite(g5["G"][:, 44]).any() and pd.read_parquet(chung.MUC_NAM).year.max() == 2025 and max(max(q.values()) for *_, q in w5) == 2024 and len(w5) == 29 and not ro_ri.k6b(nk | dict(NCO=2025), M)[0], "tệp của r18 có 2025 ở nhiệt, mưa và số dư từng năm, nhưng r16 bỏ ngay khi nạp; 29 đoạn 30 năm liền đều nằm trong 1981–2024; gài số 2025 thì dòng 6b báo hỏng")
    # ---- phép 7
    T = TK(M, ic, "gon"); s = T.s; h = T.ham_nhiet()(IDENT); fs = s.FS10.to_numpy(float); rng = np.random.default_rng(77); D = 60; e = rng.normal(0, 1.0, (len(s), D)); vn = pd.Series(h).groupby(s.div_year.to_numpy()).transform("mean").to_numpy()
    def chay(Y): k = [f"y{j}" for j in range(D)]; return [TK(M, ic, "gon", ys=k, y_moi={a: Y[:, j] for j, a in enumerate(k)}, khong_cat=k, chuan=T.chuan, fs_nam=v).chay([IDENT])[0][0] for v in ("chung", "vung")]
    a = {t: chay(e + z[:, None]) for t, z in (("soc", -.4 * vn * fs), ("khong", 0 * h), ("that", -.12 * h * fs))}; tb = lambda v: f"{v.mean():+.3f} (sai số {v.std() / D ** .5:.3f})"; gan0 = lambda v, m=0: abs(v.mean() - m) < 4 * v.std() / D ** .5
    ghi("C4", "phép 7: cú sốc vùng–năm chỉ đánh ngân hàng nông nghiệp, đi cùng nhiệt của vùng, không có tác động thật", abs(a["soc"][0].mean()) > .1 and gan0(a["soc"][1]), f"mô hình chính lệch tới {tb(a['soc'][0])}; phép 7 {tb(a['soc'][1])}")
    ghi("C4", "phép 7: không có cú sốc đó", gan0(a["khong"][0]) and gan0(a["khong"][1]) and a["khong"][1].std() > a["khong"][0].std(), f"cả hai quanh 0: {tb(a['khong'][0])} và {tb(a['khong'][1])}; độ lệch chuẩn {a['khong'][0].std():.3f} → {a['khong'][1].std():.3f}, phép 7 kém chính xác hơn")
    ghi("C4", "phép 7: có tác động thật −0,12", gan0(a["that"][1], -.12), f"phép 7 ra {tb(a['that'][1])}")
    # ---- phép 3, phép 6: tác động chung, không có chênh lệch theo FarmShare
    A, O = B.A_l1.to_numpy(float).copy(), B.O_l1.to_numpy(float).copy(); hB = np.full(len(B), np.nan); idx = dong(M); TA = TK(M, idx, "goc"); hB[idx.to_numpy()] = TA.ham_nhiet()(IDENT); g = np.log1p(-.0066) * hB; f10 = B.FS10.to_numpy(float); np.seterr(divide="ignore", invalid="ignore"); cot = ["A", "O", "TL", "DSHR", "DLA", "DLO", "DLR"]; giu = B[cot].copy()
    def dat_du_no(them, r, sd=3.0):
        q = np.random.default_rng(r); B["A"], B["O"] = A * np.exp(g + them + q.normal(0, sd, len(B)) / 100), O * np.exp(q.normal(2, sd, len(B)) / 100); B["TL"] = B.A + B.O; B["DSHR"] = np.where(np.isfinite(hB), 100 * (B.A / B.TL - A / (A + O)), np.nan)
        ok = (A > 0) & (O > 0) & np.isfinite(hB); B["DLA"], B["DLO"] = np.where(ok, 100 * np.log(B.A / np.where(ok, A, 1)), np.nan), np.where(ok, 100 * np.log(B.O / np.where(ok, O, 1)), np.nan); B["DLR"] = B.DLA - B.DLO
    K = []; dat_du_no(0, 0, 0.0); chinh_xac = float(TK(M, dong(M, "DLR"), "goc", ys=("DLR",), khong_cat=("DLR",)).chay([IDENT])[0][0, 0]); NR = 40
    for r in range(NR): dat_du_no(0, r); il = dong(M, "DLR"); q = TK(M, il, "goc", ys=("DLR", "DSHR"), khong_cat=("DLR",)); phep6.dang_thuc(TK(M, il, "goc", ys=phep6.YS, khong_cat=phep6.KC)); K.append(q.chay([IDENT])[0][0])
    K = np.array(K); ghi("V3", "phép 6: mọi ngân hàng cùng giảm 0,66%", abs(K[:, 1].mean()) > 4 * K[:, 1].std() / NR ** .5 and gan0(K[:, 0]) and abs(chinh_xac) < 1e-9, f"tỷ trọng vẫn ra {K[:, 1].mean():+.3f} (sai số {K[:, 1].std() / NR ** .5:.3f}) do phép chia; log tỷ số {K[:, 0].mean():+.3f} (sai số {K[:, 0].std() / NR ** .5:.3f}), và {chinh_xac:.0e} khi không có nhiễu; đẳng thức ba hồi quy đúng tới 1e-10 ở cả {NR} bộ")
    v = phep3.dung_lai(np.array([.25, 0.0]), 1.0, 100 * np.log(1 - .0066)); ghi("V3", "phép 6: ví dụ trong đặc tả", abs(v[0] + .1238) < 1e-3 and v[1] == 0, f"ngân hàng 25% giảm {-v[0]:.4f} điểm %, ngân hàng 0% không đổi")
    dat_du_no(0, 3, .5); _, d1 = phep3.mot(M, "A", "goc", False); dat_du_no(-.02 * hB * (f10 - 2.5), 3, .5); _, d2 = phep3.mot(M, "A", "goc", False)
    ghi("Phép 3", "chỉ có mức giảm chung thì hệ số thật nằm trong dải; thêm phần chênh lệch lớn thì ra ngoài dải", d1["dai_lo"] <= d1["he_so_that"] <= d1["dai_hi"] and not d2["dai_lo"] <= d2["he_so_that"] <= d2["dai_hi"], f"chung: {d1['he_so_that']:+.3f} trong [{d1['dai_lo']:+.3f}; {d1['dai_hi']:+.3f}]; có chênh lệch: {d2['he_so_that']:+.3f}, dải [{d2['dai_lo']:+.3f}; {d2['dai_hi']:+.3f}]")
    ghi("Phép 3", "mức giảm chung, và mức giảm đều cần có, đo lại đúng số đã gài", abs(d1["pct_1C"] + .66) < .06 and abs(d1["giam_deu_can_co_pct_1C"] + .66) < .12, f"gài −0,66% cho +1°C; hồi quy tốc độ tăng ra {d1['pct_1C']:+.3f}%, mức giảm đều cần có {d1['giam_deu_can_co_pct_1C']:+.3f}%"); B[cot] = giu
    # ---- phép 2: gài số của cuối năm 1994 vào cả hai vế
    y0, f0 = B.DSHR.copy(), B.FS_9294.copy(); e = pd.Series(np.random.default_rng(4).normal(0, 12, B.idrssd.nunique()), index=B.idrssd.unique()); e = B.idrssd.map(e); h5 = B[B.year == 1995].drop_duplicates("idrssd").set_index("idrssd").heat; e = e.where(B.idrssd.isin(h5.index[h5 > h5.median()]), 0); chong = {}
    for t, dau in (("khong", 0), ("co", 1)):
        B["FS_9294"] = B.farmshare_pre + dau * e / 300; B["DSHR"] = y0 - dau * e.where(B.year == 1995, 0); h_ = {}
        for nam, loc in (("mọi", B.FS_9294.notna()), ("bỏ", B.FS_9294.notna() & (B.year != 1995))):
            i = dong(M, loc=loc); L = [B.loc[i, m].to_numpy(float) for m in LIN]
            for nen, F0 in (("a", L[0]), ("b", 10 * B.loc[i, "FS_9294"].to_numpy(float))): h_[nam, nen] = float(TK(M, i, "goc", LINs=[F0] + L[1:]).chay([IDENT])[0][0, 0])
        chong[t] = h_["mọi", "b"] - h_["mọi", "a"] - h_["bỏ", "b"] + h_["bỏ", "a"]
    B["DSHR"], B["FS_9294"] = y0, f0; ghi("R1, phép 2", "phần do nền chồng lên kết quả", abs(chong["khong"]) < 1e-12 and abs(chong["co"]) > .005, f"hai nền giống hệt thì bằng {chong['khong']:.0e}; gài sai số của cuối năm 1994, chỉ ở nơi nóng hơn trong năm 1995, vào cả nền lẫn ΔSHR 1995 thì ra {chong['co']:+.3f}")
    # ---- phép 8: mức chênh hai nửa
    y1 = TK(M, ic, "gon").Y[:, 0]; HN = HaiNua(M, ic, "gon", ys=("a",), y_moi=dict(a=y1), khong_cat=("a",)); a0, s0_, d0 = HN.chenh(); T8 = TK(M, HN.idx, "gon", chuan=HN.chuan, ys=()); X8 = T8.ham_nhiet()(IDENT)[:, None] * np.column_stack(T8.cols); them = X8 @ np.array([-3., 2, 1, -1, 4, 2, -2]); G0 = M.G; HN.dat(G0, np.column_stack([y1[ic.isin(HN.idx)], y1[ic.isin(HN.idx)] + them, y1[ic.isin(HN.idx)] + them * ~HN.dau])); d3 = HN.chenh()[2]; thang8 = max(1, np.abs(d3).max())
    ghi("R2, phép 8", "mức chênh hai nửa: trừ tác động chung rồi mới tráo", abs(d0[0, 0] - (s0_ - a0)[0]) < 1e-10 and np.abs(d3[:, 0] - d3[:, 1]).max() / thang8 < 1e-9 and np.abs(d3[:, 0] - d3[:, 2]).max() > .1, "cách thật bằng đúng hiệu hai hệ số; thêm một tác động chung lớn vào cả hai nửa thì mức chênh của cả 720 cách không đổi; thêm vào riêng nửa sau thì đổi")
    # ---- đối chứng: thước tự học của r12
    f12 = chung.OUT / "r12_thu.parquet"; tt = [doi_chung.doc_tu_hoc(M)]; g_ = pd.DataFrame(M.G[:, :44] / M.sd, index=M.cty, columns=range(1981, 2025)).rename_axis("county_fips").reset_index().melt("county_fips", var_name="year", value_name="H_29"); g_.assign(H_hoc=g_.H_29).to_parquet(f12); tt.append(doi_chung.doc_tu_hoc(M, f12)); g_.assign(H_hoc=g_.H_29 * 1.1, H_29=g_.H_29 * 1.1).to_parquet(f12); tt.append(doi_chung.doc_tu_hoc(M, f12)); g_.assign(H_hoc=g_.H_29, H_29=g_.H_29 + (g_.year == 2000) * .1).to_parquet(f12); tt.append(doi_chung.doc_tu_hoc(M, f12)); f12.unlink()
    b1, b2, b3 = (float(TK(N, ic, "gon").chay([IDENT])[0][0, 0]) for N in (M, voi_nhiet(M, tt[1][1], 1.0), voi_nhiet(M, tt[2][1], 1.0))); ghi("Giao diện r12", "thước tự học: thiếu tệp, khớp, khác đơn vị, lệch", tt[0][0].startswith("chưa chạy") and tt[1][0].startswith("đã chạy") and abs(b1 / b2 - 1) < 1e-9 and abs(tt[2][2] - 1.1) < 1e-9 and abs(b1 / tt[2][2] / b3 - 1) < 1e-9 and tt[3][0].startswith("không dùng được") and tt[3][1] is None, "thiếu tệp: ghi 'chưa chạy', không dừng; H_hoc = H_29 thì hệ số trùng bản chính, kể cả khi r12 tính +1°C khác r18 một hệ số nhân 1,1; H_29 lệch nhiệt của r18 ở một năm thì không dùng và nói vì sao")
    # ---- phép 5
    P = np.vstack([xep_khoi(30, 5)[:4], trao_nam(30, 3)]); l = 0
    np.testing.assert_allclose([v[1].std() for v in [phep5.Sinh(M).khoi(3, "ty_le", 0, 4)[0]]], [(25 ** 2 * (1 + 1 / 9 + .09 * np.mean(phep5.TK(M, dong(M), "goc", ys=()).s.FS10 ** 2)) + 12 ** 2 * (1 + 1 / 9)) ** .5], rtol=.15)
    for i in range(4): T5 = phep5.mo_hinh(M, i); do = T5.do_xep(P); Y = np.random.default_rng(i).normal(size=(T5.n, 3)); a, _ = T5.xep(P, T5.ab.resid(Y), do); T5.y = T5.ab.resid(Y); l = max(l, np.abs(a - T5.chay([T5.pm(p) for p in P])[0]).max())
    ghi("C1", "phép 5: tính một lần rồi dùng lại cho mọi bộ kết quả giả", l < 1e-10, f"lệch hồi quy trực tiếp nhiều nhất {l:.0e} ở bốn mô hình")
    ghi("chay.sh", "phép 5 chia việc cho 1–13 tiến trình: khối nào cũng có đúng một tiến trình làm", all(sorted(v for k in range(n) for v in phep5.phan(k, n)) == sorted(phep5.viec()) for n in range(1, 14)), f"{len(phep5.viec())} khối")
    # ---- phép 9
    T9 = TK(M, dong(M, "NPL_tong"), "goc", ys=("NPL_tong",), so_hang="don", kiem_soat="t1"); s9 = T9.s.copy(); q = M.hat.set_index("fips"); s9["hq_lat"], s9["hq_lon"] = q.vi_do.reindex(s9.hq_county_fips_l1).to_numpy(), q.kinh_do.reindex(s9.hq_county_fips_l1).to_numpy(); r9 = F.SEs(s9); si = np.random.default_rng(1).normal(size=(len(s9), 3)) * (1 + s9.year.to_numpy()[:, None] % 3); a = phep9.SaiSo(s9); j = [r9.names.index(k) for k in ("cụm ngân hàng", "cụm hạt", "cụm bang", "hai chiều ngân hàng & năm")]; l = max(np.abs(a(si)[i] / r9(si[:, i])[j] - 1).max() for i in range(3))
    ghi("M3, phép 9", "bốn kiểu sai số chuẩn so với lớp SEs khoá của r9", l < 1e-10 and np.allclose(a.crit, r9.crit[j]), f"lệch tương đối {l:.0e}; ngưỡng t trùng")
    P = np.vstack([xep_khoi(30, 5)]); do = T9.do_xep(P, 5); xx, V = next(T9._tung_lan([IDENT], 1)); rng = np.random.default_rng(12); kq = {}
    def nham(y): y = T9.ab.resid(y[:, None]); th, se, crit = phep9.t_moi_cach(T9, P, y - xx @ (V @ (xx.T @ y)), do); return (np.abs(th[1:, None] / se[1:]) > crit).mean(0)
    vn = pd.factorize(T9.s.div_year)[0]; h9 = T9.ham_nhiet()(IDENT); doc_ = np.array([nham(rng.normal(size=T9.n)) for _ in range(30)]).mean(0); soc = [rng.normal(size=T9.n) + 1.5 * phep_ar(rng, T9.s) for _ in range(6)]; coi = np.array([nham(y) for y in soc]).mean(0); lech = max(np.abs(nham(soc[0]) - nham(soc[0] + 3.0 * h9)).max(), 0)
    ghi("M3, phép 9", "đếm báo nhầm", .02 < doc_[0] < .08 and coi[0] > .25 and lech < 1e-9, f"nhiễu độc lập từng ngân hàng: cụm ngân hàng báo nhầm {doc_[0]:.1%}; thêm cú sốc vùng–năm có quán tính: {coi[0]:.0%}, cụm bang {coi[2]:.0%}, hai chiều {coi[3]:.0%}; thêm tác động thật vào cùng kết quả thì tỷ lệ báo nhầm không đổi ({lech:.0e})")
    json.dump(KQ_, open(os.environ["TK_RA"], "w", encoding="utf-8"), ensure_ascii=False)


def phep_ar(rng, s):
    """Cú sốc vùng–năm có quán tính 0,7."""
    import so_gia
    v = pd.factorize(s.division)[0]; return so_gia.ar(rng, .7, v.max() + 1, 30)[v, s.year.to_numpy() - 1995]


def dat_san(kieu):
    """Ghi sẵn p cho bước chọn khối của lần chạy đang mở (đã qua bước chuẩn bị): 'ra5': khối 1, 2, 3 năm báo nhầm nhiều; 'ra3': khối 1, 2 năm; 'khong': mọi độ dài. Chỉ trên dữ liệu giả."""
    import chung; from chung import GIA, ghi_vao, tham_so; import chon_khoi as ck
    if not GIA: sys.exit("DỪNG: chỉ dùng trên dữ liệu giả.")
    ck.TAM.mkdir(exist_ok=True); n = ck.so_nen() | {("phu", "diem"): chung.TS["CK_NEN"]}; dai = 3 if kieu == "ra3" else 5; tt = "24 mùa hè 1996–2019" if dai == 3 else "25 mùa hè 1995–2019"; hong = {"ra5": {1, 2, 3}, "ra3": {1, 2}, "khong": set(tham_so.DO_DAI_THU)}[kieu]
    for v in [(a, m, k) for (a, m), so in n.items() for k in range(-(-so // ck.MOT[a]))]:
        N, i0 = n[v[:2]], v[2] * ck.MOT[v[0]]; o = [("chính", l, q, c) for l in tham_so.DO_DAI_THU for q, c in ck.O] if v[0] != "phu" else [(a, dai, q, c) for a in (tt, "hai nửa cùng bằng 0", "hai nửa cùng bằng nhau, khác 0") for q, c in ck.O]
        ghi_vao(ck.tep(v), pd.DataFrame([(i, a, l, q, c, (((i % N) + .5) / N) / (3 if v[0] != "phu" and l in hong and q == .7 else 1)) for i in range(i0, i0 + ck.MOT[v[0]]) for a, l, q, c in o], columns=["nen", "phep", "do_dai", "quan_tinh_sai_so", "soc", "p"]))


# ------------------------------------------------------------------ phần 2: chạy cả gói như người dùng
P6 = Path("/private/tmp/claude-501/s/915332757914/scratchpad/nghiem_thu/goc/Huu_Anh_P5_P6_20261223/P6_Huu_Anh_20261223/code")


def lenh(moi, *a, **k): return subprocess.run(["bash", str(GOI / k.pop("tep", "chay.sh"))], env=moi, capture_output=True, text=True, **k)


def bam_lai(X):
    """Sửa NGUON.json của bảng giả cho khớp tệp vừa bị sửa, để thử các cổng đứng sau cổng mã băm."""
    import hashlib
    d = json.load(open(X / "NGUON.json", encoding="utf-8")); d["tep_ra"] = {n: hashlib.sha256((X / n).read_bytes()).hexdigest() for n in d["tep_ra"]}; json.dump(d, open(X / "NGUON.json", "w", encoding="utf-8"))


def mo_dau(moi, kieu="ra5"):
    """Mở một lần chạy rồi đặt sẵn p cho bước chọn khối."""
    m = moi | dict(RQ3_R9_OUT=moi["R16_OUT"])
    for c in (["b0_kiem_dau_vao.py"], ["chon_khoi.py", "chuan_bi"], ["tu_kiem.py", "dat_san", kieu]): r = subprocess.run([sys.executable, "-B", str(DAY / c[0]), *c[1:]], env=m, capture_output=True, text=True); assert r.returncode == 0, r.stdout + r.stderr[-2000:]


def so_p6(goc, out):
    """So giao.csv, mh_rieng.csv với chính code của P6, không sửa. Trả về (số hồi quy, lệch lớn nhất, số lần khác số dòng)."""
    ma = f"""import sys, numpy as np, pandas as pd; from pathlib import Path; sys.path.insert(0, {str(P6)!r})
from doc_r18 import doc; from bd_core import *; from mo_phong import cat
b, maps, unit, audit = doc(Path({str(goc)!r}), gia=True); P = gia_toc(khoi(5))[:1]; o = [0, 0., 0]
for mode in ("giao", "mh_rieng"):
    r = pd.read_csv(Path({str(out)!r}) / (mode + ".csv")).set_index("ma_hq")
    for y in Y:
        va = np.isfinite(b[Y[y]]).all(axis=1).to_numpy() & (b.mh.to_numpy() if mode == "giao" else True); data = cat(b.loc[va, Y[y]].to_numpy(float)); keep = b[va]
        for c in ("TB", "SS"):
            for f in ("NAM", "VUNG", "BANG"):
                for k in ("0", "1"):
                    for a in ("HQ", "CN", "MH"):
                        sel = keep.mh.to_numpy() if a == "MH" and mode != "giao" else np.ones(len(keep), bool); d = keep[sel]; v = fit(Khu(d, f, k, c), co_so(d, maps["GDD", "CN" if a == "MH" else a][d.index.to_numpy()], "t", 5), d.FS.to_numpy() * 10, c, data[sel], P)[0] * unit["GDD"]
                        for D, q in zip(("MUC", "DOI") if y == "SHR" else (y,), v): m = r.loc["_".join((y, c, "GDD_t", a, f, k, D))]; o = [o[0] + 1, max(o[1], abs(m.he_so_1C - q)), o[2] + int(m.so_dong != len(d))]
print("KQ", *o)"""
    r = subprocess.run([sys.executable, "-B", "-c", ma], capture_output=True, text=True); d = [x for x in r.stdout.splitlines() if x.startswith("KQ")]; assert d, r.stdout[-500:] + r.stderr[-1500:]; a, b, c = d[0].split()[1:]; return int(a), float(b), int(c)


def main():
    from du_lieu_gia import tao
    import doc_lap, gia_bang30
    W = Path(sys.argv[1]).resolve(); shutil.rmtree(W, ignore_errors=True); W.mkdir(parents=True); t0 = time.time(); G = W / "gia"; bien = tao(G, NB=int(os.environ.get("ST_BANKS", "320")), qt=.35)
    moi = {k: v for k, v in os.environ.items() if not k.startswith(("RQ3_", "R16_", "R18_", "R12_"))} | bien | dict(R12_RA=str(W / "khong_co"), PYTHONDONTWRITEBYTECODE="1", OMP_NUM_THREADS="1", VECLIB_MAXIMUM_THREADS="1", R16_OUT=str(W / "ra"), R16_R_NAM="99", R16_CK_NEN="50", R16_CK_NEN_TOI_DA="50", R16_CK_NEN_CO_THAT="5", R16_CK_NGAN_HANG="200", R16_P5_SO_BO="50", R16_P5_R_NAM="99", R16_SE_R_NAM="99", R16_TIEN_TRINH="1")
    m1 = moi | dict(R16_OUT=str(W / "tam")); mo_dau(m1); r = subprocess.run([sys.executable, "-B", __file__, "trong"], env=m1 | dict(RQ3_R9_OUT=str(W / "tam"), TK_RA=str(W / "trong.json")), capture_output=True, text=True); print(r.stdout, end=""); assert r.returncode == 0, r.stderr[-3000:]; KQ_.extend(json.load(open(W / "trong.json", encoding="utf-8")))
    # ---- quy tắc chọn khối: hai nhánh còn lại (nhánh ra 5 là lần chạy chính ở dưới; nhánh không độ dài nào đạt chạy trên bảng giả của r18, cuối tệp)
    # ---- bảng r18 có rò rỉ, sai luật, thiếu tệp thì dừng
    X = W / "gia_sai"; shutil.copytree(G, X); sai = []; bg = pd.read_parquet(G / "bang30.parquet"); i5 = bg.index[bg.vao_mau == 1][5]; js = json.load(open(G / "hang_so.json", encoding="utf-8"))
    for ten, bang_, hs, dau in (("nền chứa năm gốc", bg.assign(nen_nam_cuoi=np.where(bg.cert == bg.cert[i5], bg[(bg.cert == bg.cert[i5]) & (bg.vao_mau == 1)].year.min() - 1, bg.nen_nam_cuoi)), js, "ở dòng 1"), ("hằng số thời tiết tới 2024", bg, js | dict(nam_thoi_tiet=[1981, 2024]), "ở dòng 2"), ("có dòng năm 2025", pd.concat([bg.iloc[:-1], bg.iloc[[-1]].assign(year=2025, vao_mau=0)]), js, "ở dòng 6"), ("ΔSHR sai", bg.assign(DSHR=np.where(bg.index == i5, 9.0, bg.DSHR)), js, "không đúng luật"), ("còn ngân hàng Connecticut", bg.assign(vao_mau=np.where((bg.hq_state == "CT") & (bg.nen_nam_cuoi < bg.year - 1), 1, bg.vao_mau)), js, "không đúng luật")):
        bang_.to_parquet(X / "bang30.parquet"); json.dump(hs, open(X / "hang_so.json", "w", encoding="utf-8")); bam_lai(X); m = moi | dict(R18_RA=str(X), R16_OUT=str(W / "ra_sai")); shutil.rmtree(W / "ra_sai", ignore_errors=True); mo_dau(m); r = lenh(m); sai.append(r.returncode != 0 and dau in r.stdout and "== XONG" not in r.stdout and not list((W / "ra_sai").glob("p1_*"))); sai[-1] or print("   lọt:", ten, r.stdout[-600:])
    ghi("Rò rỉ 7", "gài rò rỉ vào tệp của r18 thì chay.sh dừng đúng dòng", all(sai[:3]), "nền chứa năm gốc: dòng 1; hằng số thời tiết tới 2024: dòng 2; có dòng năm 2025: dòng 6"); ghi("Cổng", "bảng r18 sai luật thì dừng ở cổng", all(sai[3:]), "ΔSHR không khớp số dư; còn ngân hàng Connecticut")
    bg.assign(DSHR=bg.DSHR + 1e-9).to_parquet(X / "bang30.parquet"); r = lenh(moi | dict(R18_RA=str(X), R16_OUT=str(W / "ra_bam"))); ghi("Giao diện r18", "tệp của r18 không khớp mã băm trong NGUON.json thì dừng", r.returncode != 0 and "không khớp mã băm" in r.stdout and "== XONG" not in r.stdout, f"mã thoát {r.returncode}")
    (X / "G30.npz").unlink(); r = lenh(moi | dict(R18_RA=str(X), R16_OUT=str(W / "ra_thieu"))); ghi("chay.sh", "thiếu tệp đầu vào thì dừng, nói thiếu gì và lấy ở đâu", r.returncode != 0 and "thiếu ['G30.npz']" in r.stdout and "r18" in r.stdout and "== XONG" not in r.stdout, f"mã thoát {r.returncode}")
    # ---- ngắt giữa chừng, mở lần thứ hai, chạy tiếp
    mo_dau(moi)
    p = subprocess.Popen(["bash", str(GOI / "chay.sh")], env=moi, stdout=open(W / "lan1.txt", "w"), stderr=subprocess.STDOUT, start_new_session=True)
    while not (W / "ra/xong_phep1.json").exists() and p.poll() is None: time.sleep(.5)
    r = lenh(moi); ghi("chay.sh", "mở lần thứ hai khi lần đầu đang chạy", r.returncode == 4 and "đang chạy ở một cửa sổ khác" in r.stdout, f"mã thoát {r.returncode}"); os.killpg(p.pid, signal.SIGTERM); p.wait(); time.sleep(1); chu = open(W / "lan1.txt", encoding="utf-8").read(); ghi("chay.sh", "bị ngắt giữa chừng", "== XONG" not in chu and not (W / "ra/BAO_CAO.md").exists(), "không in XONG, không có báo cáo")
    t1 = time.time(); r = lenh(moi); (W / "lan2.txt").write_text(r.stdout + r.stderr, encoding="utf-8"); assert r.returncode == 0, r.stdout[-3000:] + r.stderr[-2000:]; ghi("chay.sh", "gõ lại thì chạy tiếp tới hết", "đã xong từ trước: phep1" in r.stdout and "== XONG" in r.stdout and (W / "ra/BAO_CAO.md").exists(), f"bước đã xong được giữ, phần còn lại chạy hết trong {time.time() - t1:.0f} giây")
    r = lenh(moi | dict(R18_RA=str(X))); ghi("chay.sh", "chạy tiếp với R18_RA trỏ sang bảng khác", r.returncode != 0 and "trộn hai bảng" in r.stdout and "== XONG" not in r.stdout, f"dừng, mã thoát {r.returncode}")
    shutil.copytree(X, W / "tuong_doi", dirs_exist_ok=True); r = subprocess.run(["bash", str(GOI / "chay.sh")], env=moi | dict(R18_RA="tuong_doi", R16_OUT="ra_td"), cwd=W, capture_output=True, text=True); ghi("chay.sh", "đường dẫn tương đối tính từ chỗ gõ lệnh", (W / "ra_td/chay_log.txt").exists() and not (GOI / "code/ra_td").exists() and "thiếu ['G30.npz']" in r.stdout, "không tạo thư mục trong code/")
    O = W / "ra"; doc = lambda f: pd.read_csv(O / f); tt = chu.index("ro_ri.py") < chu.index("b1_cong.py") and chu.index("chon_khoi.py gop") < chu.index("ro_ri.py"); ghi("R7", "thứ tự mở: chọn khối, bảng kiểm rò rỉ, rồi mới tới cổng và kết quả", tt, "đọc từ nhật ký của lần chạy")
    a = (O / "p5_tung_bo.csv").read_bytes(); [x.unlink() for x in sorted((O / "tam_phep5").glob("*_*"))[::3]]; (O / "xong_phep5.json").unlink(); r = lenh(moi)
    ghi("chay.sh", "mất một phần ba số khối của phép 5 rồi chạy lại", r.returncode == 0 and (O / "p5_tung_bo.csv").read_bytes() == a, "chỉ tính lại phần mất, bảng ra giống từng byte")
    m = moi | dict(R16_OUT=str(W / "ra3")); mo_dau(m, "ra3"); r = lenh(m); ok = r.returncode == 0 and "== XONG" in r.stdout; ct = r.stdout[-1200:]
    if ok:
        d3 = lambda f: pd.read_csv(W / "ra3" / f); a, b3, g3, h3 = d3("p1_cac_cot.csv"), (W / "ra3/BAO_CAO.md").read_text(encoding="utf-8"), d3("p9_gioi_han_ton_that.csv"), d3("p8_hai_nua.csv"); b_ = doc("p1_cac_cot.csv"); c3 = json.load(open(W / "ra3/chon_khoi.json", encoding="utf-8"))
        ok = (a.p_khoi == b_.p_khoi_3_nam).all() and (a.p_khoi_5_nam == b_.p_khoi).all() and np.allclose(a.he_so, b_.he_so, rtol=1e-12, atol=0) and set(a.dai_khoi) == {3} and set(g3[g3.nhom.str.startswith("cộng")].nam) == {"1996–2019"} and c3["do_dai_khoi"] == 3 and c3["dat"] and "khác 5 năm đặt lúc đầu" in b3 and "10 khối 3 năm" in b3 and "khối 3 năm (chính)" in b3 and set(h3.so_cach_xep) == {100}; ct = "chạy tới báo cáo; p chính là p khối 3 năm và trùng cột khối 3 năm của lần chạy ra 5; hệ số không đổi; tổn thất cộng dồn trên 1996–2019; báo cáo nói là khác 5"
    ghi("Chốt 02:42", "quy tắc ra 3 năm: chay.sh chạy trọn với khối 3 năm", ok, ct)
    k = doc_lap.so(G, O); ghi("Bản độc lập", "so với doc_lap.py (tự đọc bảng, biến giả đầy đủ, QR, tự xếp khối, tự dò khoảng)", k.dat.all(), f"{len(k)} con số: hệ số của phép 1, 2, 3, 4, 6, 7, 8, 9 và các bản đối chứng, gồm ba cách khác đo ngô–đậu tương; p của đủ năm độ dài khối và hai đầu khoảng 90%; p mức chênh hai nửa; p đoạn liền; bốn kiểu sai số và tỷ lệ báo nhầm; tổn thất cộng dồn; số dòng. Lệch lớn nhất {k.lech.max():.0e}"); k.to_csv(W / "doi_chieu_doc_lap.csv", index=False)
    if not k.dat.all(): print(k[~k.dat].to_string())
    # ---- cùng dòng, cùng mức cắt
    p1, p2, p6, p7, p4, h8, n8, g9 = map(doc, ("p1_cac_cot.csv", "p2_nen_khac.csv", "p6_log_ty_so.csv", "p7_vung_nam_farmshare.csv", "p4_bang_nam.csv", "p8_hai_nua.csv", "p8_nen_do_lai.csv", "p9_gioi_han_ton_that.csv")); kh = lambda d, **q: set(d.loc[np.logical_and.reduce([d[c] == v for c, v in q.items()])].khoa_dong); mot = lambda d, *c: d.groupby(list(c)).khoa_dong.nunique().eq(1).all()
    ghi("Cùng dòng", "so bằng mã băm của khoá ngân hàng–năm, không so số dòng", kh(p1, cot="tho") == kh(p1, cot="A") and kh(p1, cot="B") == kh(p1, cot="C") == kh(p4, cot="C") == kh(p7, cot="C", ten_y="tỷ trọng") and mot(p6, "cot", "ban") and mot(p2, "cot", "nhom", "nam_dung", "y") and mot(n8, "cot", "y", "khoang_nam") and mot(g9, "cot", "nhom"), "nhiệt thô = A; B = C = phép 4 = phép 7; bốn kết quả của phép 6; các nền của phép 2 và của phép 8; sáu mốc tổn thất")
    ghi("R1.5", "mức cắt đuôi như nhau giữa các ô phải so", p2.groupby(["cot", "nhom", "y"]).cat_duoi.nunique().eq(1).all(), "mỗi nhóm của phép 2 chỉ có một mức cắt; mức cắt tính một lần, không tính lại khi tráo"); q = doc("p6_dem_0_duong.csv"); q = q[(q.nhom_FarmShare == "mọi nhóm") & (q.khoan == "vay nông nghiệp")]; ghi("V3", "bảng đếm 0 và dương", all(q[q.cot == c].so_dong.sum() == p1[p1.cot == c].n.iloc[0] for c in "AC") and {"0-0", "0-duong", "duong-0", "duong-duong"} <= set(q.loai) and q.loai.str.contains("thiếu").any(), "bốn loại chuyển cộng lại đúng số dòng của A và C; thiếu số là loại riêng")
    cd = doc("cong_mang_co_dinh.csv"); ghi("V4", "mạng tiền gửi và biến nền cố định: nhiệt thô trùng nhiệt lệch", (cd.lech_tuong_doi_lon_nhat < 1e-8).all(), f"lệch tương đối {cd.lech_tuong_doi_lon_nhat.max():.0e}"); jb = doc("cong_so_voi_job_r9.csv"); ghi("Cổng", "mô hình của r16 so với job() khoá của r9, trên bảng 30 năm", jb.dat.all(), f"{len(jb)} lần so, lệch lớn nhất {(jb.job_r9 / jb.r16 - 1).abs().max():.0e}")
    d = doc("dong_vao_mau.csv").set_index("buoc").dong; ct = -d[d.index.str.startswith("loại: Connecticut")].sum(); ghi("C2", "Connecticut do r18 loại một lần, mọi phép dùng chung", ct == bg.ly_do_loai.str.startswith("Connecticut").sum() and d["mẫu rộng (A)"] == p1[p1.cot == "A"].n.iloc[0], f"{ct} dòng bị loại, tách trụ sở và chỉ có chi nhánh; bảng dòng cộng khớp từ mọi dòng xuống mẫu cuối")
    ghi("R2, phép 8", "hai nửa: không p riêng từng nửa; bỏ từng năm đủ 30", not {"p_khoi", "p_nam"} & (set(h8) | set(n8)) and set(h8.so_cach_xep) == {720} and doc("p8_bo_tung_nam.csv").groupby("cot").size().eq(30).all(), "chỉ mức chênh có p, từ 720 cách; bản nền đo lại và bản từ 2001 chỉ có hệ số"); g = g9[g9.nhom.str.startswith("cộng")]; ghi("R2, phép 9", "đường tổn thất 1–6 năm, không dùng năm 2025", sorted(g.so_nam_cong_don.unique()) == list(range(1, 7)) and set(g.so_cach_xep) == {120} and set(g.nam) == {"1995–2019"}, "cùng 25 mùa hè 1995–2019, năm khối, 120 cách; mùa hè 2019 cộng 2019–2024")
    ghi("M1", "một mẫu 1995–2024", set(p1.nam) == {"1995–2024"} and set(p1.so_cach_xep) == {720} and p1.p_khoi.min() >= 1 / 720 - 1e-12, "mọi cột của phép 1 dùng năm 1995–2024, 720 cách xếp"); c = json.load(open(O / "chon_khoi.json", encoding="utf-8")); ghi("Giao diện r14", "chon_khoi.json đủ khoá mà r14 đọc", c["do_dai_khoi"] == 5 and c["dat"] is True and set(c["ty_le_bao_nham"]) == {"1", "2", "3", "5", "6"} and c["nam_cuoi_nhiet"] == 2024 and c["dung_ket_qua_ngan_hang"] is False and c["du_lieu_gia"] is True, "do_dai_khoi, dat, ty_le_bao_nham, nam_cuoi_nhiet, dung_ket_qua_ngan_hang, du_lieu_gia (r14 chỉ nhận khi du_lieu_gia là false)")
    if P6.exists(): a = so_p6(G, O); ghi("Giao diện r14", "giao.csv, mh_rieng.csv so với code của P6, không sửa", a[0] == 288 and a[1] < 1e-8 and a[2] == 0, f"{a[0]} hồi quy, lệch lớn nhất {a[1]:.0e}, số dòng trùng hết")
    # ---- báo cáo và chữ trong code
    b, pl = ((O / f).read_text(encoding="utf-8") for f in ("BAO_CAO.md", "BAO_CAO_PHU_LUC.md")); ghi("Báo cáo", "nhãn dữ liệu giả, dấu vết, độ dài, không có ô trống lạ", all("DỮ LIỆU GIẢ" in x and "Mã băm" in x and not re.findall(r"\bnan\b", x) for x in (b, pl)) and len(b.split()) < 1500, f"báo cáo chính {len(b.split())} từ, phụ lục {len(pl.split())} từ"); dk_ = b[b.index("## 1."):b.index("## 2.")]; ghi("Thứ tự", "bảng chính: 1, 6, 7, 8, 4; A in cạnh C; p của đủ năm độ dài khối và câu tự viết", dk_.index("**1. Ước lượng gốc") < dk_.index("6. Log tỷ số") < dk_.index("6. Tỷ trọng, cùng dòng") < dk_.index("7. Vùng") < dk_.index("8. Hai nửa") < dk_.index("4. Bang") and "| khối 6 năm |" in dk_ and b.count("ở mức 5%") >= 2, "đọc từ BAO_CAO.md")
    import importlib.util as iu; os.environ.update({k: v for k, v in moi.items() if k.startswith(("R18_", "RQ3_", "R12_", "R16_"))} | dict(RQ3_R9_OUT=str(O))); from bao_cao import cau_do_dai; q = lambda *v: pd.Series(dict(p_nam=v[0], p_khoi_2_nam=v[1], p_khoi_3_nam=v[2], p_khoi=v[3], p_khoi_6_nam=v[4])); x = cau_do_dai(q(.01, .02, .04, .06, .07)); ghi("K2", "câu tự viết khi kết luận đổi theo độ dài khối", "đổi theo độ dài khối" in x and "khối 1, 2, 3 năm cho p ≤ 0,05" in x and "khối 5, 6 năm cho p > 0,05" in x and "giống nhau" in cau_do_dai(q(.01, .02, .04, .03, .04)), "nêu độ dài nào ra gì; giống nhau cũng viết ra")
    ma = "".join(x.read_text(encoding="utf-8") for x in DAY.glob("*.py") if x.name not in NGUYEN_VAN | {"tu_kiem.py", "gop_giao.py"}) + (GOI / "chay.sh").read_text(encoding="utf-8"); cu = [x for x in ("234.8", "234,8", "97525", "90887", "79700", "74879", "0.128", "0,128", "0.11778", "0.10243", "90 độ–ngày", "sobcov", "panel_v3", "panel_e41") if x in ma]; ghi("M1", "không còn mẫu, cổng, thước đo của bản cũ trong code của r16", not cu, "tìm các số và tên tệp cũ: không thấy" if not cu else str(cu)); ghi("C1", "không in nhãn cũ", "đứng vững" not in (ma + b + pl).lower(), "không có trong code của r16 và trong báo cáo"); ghi("Phạm vi", "không còn rừng ngẫu nhiên và mùa hè 2025", not {"rung.py", "mo_2025.py"} & {x.name for x in DAY.glob("*.py")} and not re.search(r"rung|mo_2025|du_kien", (GOI / "chay.sh").read_text(encoding="utf-8")) and "rừng" not in (b + pl).lower(), "gỡ khỏi chay.sh và báo cáo; code cũ ở code/khong_dung/"); ghi("Bản khoá", "fa_core.py, 3_song_sot.py", all(not (g := Path.home() / "Downloads/r9_bao_dong_gia/code" / n).exists() or g.read_bytes() == (DAY / n).read_bytes() for n in ("fa_core.py", "3_song_sot.py")), "giống từng byte bản của r9 trong ~/Downloads")
    # ---- bảng giả của r18, có thước tự học của r12
    gia_bang30.sinh(W / "gia18", nh=350, so_hat=400, giam_A=1.0, giam_A_nn=.6, qt_nhiet=.35); (W / "r12").mkdir(); g = np.load(W / "gia18/G30.npz"); dv = json.load(open(W / "gia18/don_vi.json"))["do_ngay_1C"]; hat = pd.read_csv(W / "gia18/hat.csv", dtype={"fips": str}).fips; x = pd.DataFrame(g["G"][:, :44] / dv * 1.2, columns=range(1981, 2025)).assign(county_fips=hat).melt("county_fips", var_name="year", value_name="H_29"); x.assign(H_hoc=x.H_29 + np.random.default_rng(1).normal(0, .05, len(x)), year=x.year.astype(int))[["county_fips", "year", "H_hoc", "H_29"]].to_parquet(W / "r12/thuoc_tu_hoc.parquet")
    m = moi | dict(R18_RA=str(W / "gia18"), R12_RA=str(W / "r12"), R16_OUT=str(W / "ra18")); mo_dau(m, "khong"); r = lenh(m); ok = r.returncode == 0 and "== XONG" in r.stdout; b = (W / "ra18/BAO_CAO.md").read_text(encoding="utf-8") if ok else r.stdout[-1500:]; ghi("Giao diện r18, r12", "chạy trọn trên bảng giả do chính r18 viết (gia_bang30.py), có thước tự học", ok and "đã chạy; H_29 của r12 khớp" in b and "Thước nóng tự học của r12, log tỷ số" in b, "đủ mọi bước tới báo cáo; thước tự học in cạnh bản 29°C, cùng dòng, cùng cách tráo" if ok else b)
    if ok: c = json.load(open(W / "ra18/chon_khoi.json", encoding="utf-8")); q = re.sub(chung_tin, "", b, flags=re.I); pq = (W / "ra18/BAO_CAO_PHU_LUC.md").read_text(encoding="utf-8")
    ghi("Chốt 02:42", "không độ dài nào đạt: chay.sh vẫn chạy trọn, báo cáo ghi p chưa đủ tin cậy", ok and c["dat"] is False and c["do_dai_khoi"] == 5 and c["quy_tac_chon"] is None and set(c["ty_le_bao_nham"]) == {"1", "2", "3", "5", "6"} and len(re.findall(chung_tin, b, flags=re.I)) >= 2 and b.lower().index("chưa đủ tin cậy") < b.index("## 1.") and not re.search(r"có ý nghĩa|\brõ\b", q + pq, flags=re.I) and "Báo nhầm trên số giả" in b, "câu “chưa đủ tin cậy” ở tóm tắt và ngay dưới kết quả chính; đủ p và tỷ lệ báo nhầm của năm độ dài; không còn chữ “có ý nghĩa” hay “rõ” nào khác; chon_khoi.json ghi dat = false")
    os.utime(G / "bang30.parquet", (1, 1)); r = lenh(moi); ghi("chay.sh", "tệp đầu vào đổi sau khi đã bắt đầu", r.returncode != 0 and "bang30.parquet đã đổi" in r.stdout and "== XONG" not in r.stdout, f"mã thoát {r.returncode}")
    viet(time.time() - t0); shutil.copy(W / "doi_chieu_doc_lap.csv", GOI / "TU_KIEM_doi_chieu.csv"); print("TỰ KIỂM", "ĐẠT" if all(x["dat"] for x in KQ_) else "THẤT BẠI", f"{sum(x['dat'] for x in KQ_)}/{len(KQ_)}"); sys.exit(0 if all(x["dat"] for x in KQ_) else 1)


def viet(giay):
    import hashlib
    h = hashlib.sha256("".join(hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(DAY.glob("*.py")) + [GOI / "chay.sh"]).encode()).hexdigest()[:16]; dau = GOI / "TU_KIEM_phan_sau.md"
    t = ["# Tự kiểm r16", "", f"Tệp này do `code/tu_kiem.py` ghi lúc {time.strftime('%d/%m/%Y %H:%M:%S')}, chạy {giay / 60:.0f} phút. Mã băm chung của code: `{h}`. Kết quả: **{sum(x['dat'] for x in KQ_)}/{len(KQ_)} phép thử đạt**.", "", "**DỮ LIỆU GIẢ. Mọi con số trong tệp này đến từ dữ liệu giả, chỉ để biết code chạy đúng. Không số nào là kết quả nghiên cứu.**", "",
         "## 1. Đã kiểm gì", "", "Cột “Điểm” ghi mục của `DAC_TA_LICH_SU.md` (V: vòng 3, C: chốt chín điểm, M: mẫu 30 năm, K: độ dài khối), của `QUY_TAC_CHIA_DU_LIEU.md` bản 2 (R), hoặc hai mục cuối của `DAC_TA.md` (“Chốt 02:42”, “Bỏ 2025”).", "", "| Điểm | Phép thử | Đạt | Số liệu giả cho thấy |", "|---|---|---|---|"] + [f"| {x['diem']} | {x['ten']} | {'đạt' if x['dat'] else '**TRƯỢT**'} | {x['chi_tiet'].replace('|', '/')} |" for x in KQ_]
    (GOI / "TU_KIEM.md").write_text("\n".join(t) + "\n\n" + (dau.read_text(encoding="utf-8") if dau.exists() else ""), encoding="utf-8")


if __name__ == "__main__": trong() if sys.argv[1:] == ["trong"] else dat_san(sys.argv[2]) if sys.argv[1] == "dat_san" else main()
