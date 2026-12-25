"""thu_uoc_luong.py [thư_mục_nháp] [--nhanh] [--bo=200] [--tien_trinh=2] [--chi=nhóm,nhóm] [--sao=TỆP.csv] — thử phần ước lượng (loi.py, bước 4, 5, 6, 7, 7a) trên DỮ LIỆU GIẢ. Không đọc dữ liệu thật.

1. Công thức: hồi quy, sai số cụm, đường cong, tráo năm, hai cách kiểm D, chia phần đóng góp; mỗi thứ so với một cách tính khác viết riêng ở đây (biến giả đầy đủ, statsmodels, patsy, đếm hết hoán vị).
2. Quy tắc: chốt cách hiểu trước khi mở hệ số, nhãn mức tái lập, chọn cách kiểm, phần đóng góp nằm ở bảng nào, loại Connecticut.
3. Chạy bước 4 → 7a trên bảng giả, so với đích tính bằng code riêng trong gia_bang.py; ngắt giữa chừng rồi chạy tiếp.
4. Mô phỏng (--bo bộ mỗi tình huống, mặc định 200): độ phủ, tỷ lệ báo nhầm, xu hướng chung. --nhanh bỏ mục này.
Tình huống nào không ra như mong đợi thì vẫn in KHÔNG ĐẠT, không nới mốc. Dòng "BÁO" là số chỉ để báo, không có mốc đạt.
Kết quả: <thư_mục_nháp>/thu_uoc_luong.csv (phep_thu, phai_ra, da_ra, dat, du_lieu). Mã thoát 0 = mọi phép có mốc đều đạt."""
import itertools, json, os, subprocess, sys, tempfile, time
from pathlib import Path
import numpy as np, pandas as pd

O = Path(__file__).resolve().parent; TS = [a for a in sys.argv[1:] if not a.startswith("--")]; CO = {a.split("=")[0]: a.partition("=")[2] for a in sys.argv[1:] if a.startswith("--")}
NHAP = Path(TS[0] if TS else tempfile.mkdtemp(prefix="r15_thu_ul_")).resolve(); NHANH = "--nhanh" in CO; SO_BO = int(CO.get("--bo", 200)); TT = int(CO.get("--tien_trinh", 2)); KQ = []
if (Path.home() / "Downloads").resolve() in [NHAP, *NHAP.parents]: sys.exit("DỪNG: không thử trong Downloads, nơi có dữ liệu thật và kết quả thật.")
NHAP.mkdir(parents=True, exist_ok=True); sys.path.insert(0, str(O))
for k in [k for k in os.environ if k.startswith("R15_")]: del os.environ[k]                 # không để lẫn đường dẫn của cửa sổ Terminal đang mở
os.environ |= {"R15_GIA": "1", "R15_THO": str(NHAP / "khong_co"), "R15_TAM": str(NHAP / "tam"), "R15_RA": str(NHAP / "ra"), "OMP_NUM_THREADS": "1", "VECLIB_MAXIMUM_THREADS": "1"}
import loi as L, gia_bang as G
VW, JIO, B6, D7 = (L.nap(t) for t in ("4_dung_VW.py", "5_dung_JIO.py", "6_trao_nam.py", "7_duong_di.py")); H7 = L.nap("7a_hieu_chuan.py")
KHONG = dict(vw=0.0, gd1=(0.0,) * 4, gd2=(0.0,) * 4)


def ket(ten, mong, ra, dat):
    KQ.append(dict(phep_thu=ten, phai_ra=str(mong), da_ra=str(ra), dat=bool(dat) if dat is not None else "BÁO")); print(f"{'BÁO      ' if dat is None else 'ĐẠT      ' if dat else 'KHÔNG ĐẠT'} {ten}: phải ra {mong}; đã ra {ra}", flush=True)
    pd.DataFrame(KQ).assign(du_lieu="DỮ LIỆU GIẢ").to_csv(NHAP / "thu_uoc_luong.csv", index=False)


def nem(loai, f):
    """f() có ném đúng loại lỗi không."""
    try: f()
    except loai: return True
    except SystemExit: return loai is SystemExit
    return False


lech = lambda a, b: float(np.max(np.abs(np.asarray(a, float) - np.asarray(b, float))))


# ================================================================== 1. công thức
def bien_gia(*cot):
    """Biến giả đầy đủ (cột đầu giữ hết, các cột sau bỏ một mức)."""
    o = []
    for i, c in enumerate(cot): z = pd.get_dummies(pd.Series(np.asarray(c))).to_numpy(float); o.append(z if i == 0 else z[:, 1:])
    return np.column_stack(o)


def ols(y, X):
    b = np.linalg.lstsq(X, y, rcond=None)[0]; return b, y - X @ b


def mau_nho(seed=1, nh=60, T=12, k=4):
    """Bảng không cân, có dòng lẻ bị bỏ, thứ tự dòng xáo trộn."""
    r = np.random.default_rng(seed); d = pd.DataFrame([(c, 2000 + t) for c in range(nh) for t in range(T) if r.random() < .8], columns=["cert", "nam"]); d = d[L.bo_dong_le(d.cert)].sample(frac=1, random_state=3).reset_index(drop=True); n = len(d)
    X = r.normal(size=(n, k)) + r.normal(size=nh)[d.cert][:, None] + r.normal(size=T)[d.nam - 2000][:, None]; y = X @ r.normal(size=k) + r.normal(size=nh)[d.cert] + r.normal(size=T)[d.nam - 2000] + r.normal(size=n) * (1 + np.abs(X[:, 0])); return d, y, X


def thu_hoi_quy():
    import statsmodels.api as sm
    from statsmodels.stats.sandwich_covariance import cov_cluster, cov_cluster_2groups
    from patsy import dmatrix
    d, y, X = mau_nho(); k = X.shape[1]; ten = ["gdd1", "edd1", "a", "b"]; ve = L.ve_gia(d); S = np.asarray(dmatrix("cr(x, df=4, constraints='center') - 1", dict(x=d.nam.to_numpy(float))))
    for nhan, nam_fe, Z in (("ngân hàng + năm (VW cột 2)", True, None), ("ngân hàng (VW cột 1)", False, None), ("ngân hàng + đường cong (JIO)", False, L.ns(d.nam, L.nut_ns(d.nam)))):
        r = L.hoi_quy(ve, d, y, X, ten, nam_fe=nam_fe, Z=Z); F = np.column_stack([X, bien_gia(d.cert, d.nam) if nam_fe else bien_gia(d.cert), *([] if Z is None else [Z])]); b, u = ols(y, F); ket(f"Hồi quy nhanh so với đủ biến giả, {nhan}: hệ số và phần dư", "lệch dưới 1e-8", f"{lech(r.b, b[:k]):.1e}; {lech(r.u, u):.1e}", max(lech(r.b, b[:k]), lech(r.u, u)) < 1e-8)
        m = sm.OLS(y, F).fit(); g, t = pd.factorize(d.cert)[0], pd.factorize(d.nam)[0]; V1 = cov_cluster(m, g)[:k, :k]; ket(f"Sai số cụm ngân hàng so với statsmodels, {nhan}", "lệch tương đối dưới 1e-8", f"{lech(r.V('nh', 'tung_chieu', True) / V1, 1):.1e}", lech(r.V("nh", "tung_chieu", True) / V1, 1) < 1e-8)
        V2 = cov_cluster_2groups(m, g, t)[0][:k, :k]; ket(f"Sai số cụm hai chiều so với statsmodels, {nhan}", "lệch tương đối dưới 1e-8", f"{lech(r.V('hai', 'tung_chieu', True) / V2, 1):.1e}", lech(r.V("hai", "tung_chieu", True) / V2, 1) < 1e-8)
        # kiểu fixest: công thức viết thẳng, G nhỏ nhất dùng chung, hiệu ứng ngân hàng nằm trong cụm nên chỉ tính 1 tham số
        n, Ga, Gb = len(d), d.cert.nunique(), d.nam.nunique(); A = np.linalg.pinv(F.T @ F)[:k]; q = (F @ A.T) * u[:, None]; gom = lambda c: pd.DataFrame(q).groupby(np.asarray(c)).sum().to_numpy(); a, bb = gom(d.cert), gom(d.nam); K = np.linalg.matrix_rank(F) - Ga + 1; G_ = min(Ga, Gb); V3 = (a.T @ a + bb.T @ bb - q.T @ q) * G_ / (G_ - 1) * (n - 1) / (n - K); s = np.sqrt(np.diag(V3))
        ket(f"Sai số hai chiều kiểu R fixest so với công thức viết thẳng, {nhan}", "lệch tương đối dưới 1e-8", f"{lech(r.se('hai') / s, 1):.1e}", lech(r.se("hai") / s, 1) < 1e-8)
    # tác động +1°C
    r = L.hoi_quy(ve, d, y, X, ten); V = r.V("hai"); a = L.mot_do(r, dict(gdd1=200., edd1=27.), V, r.df["hai"]); w = np.array([200., 27., 0, 0]); ket("Tác động +1°C: tổng, phần GDD, phần EDD, sai số delta", "đúng công thức tay", f"{a['tac_dong']:.6f} ({a['se']:.6f})", max(abs(a["tac_dong"] - w @ r.b), abs(a["phan_gdd"] - 200 * r.b[0]), abs(a["phan_edd"] - 27 * r.b[1]), abs(a["phan_gdd"] + a["phan_edd"] - a["tac_dong"]), abs(a["se"] - np.sqrt(w @ V @ w))) < 1e-9)
    x = np.repeat(np.arange(1990, 2020), np.random.default_rng(2).integers(1, 9, 30)).astype(float); nut = L.nut_ns(x); g = np.quantile(x, [.25, .5, .75]); P = np.asarray(dmatrix("cr(x, knots=k, lower_bound=a, upper_bound=b) - 1", dict(x=x, k=g, a=x.min(), b=x.max()))); B = np.column_stack([np.ones(len(x)), L.ns(x, nut)])
    cung = lambda A, B: float(np.abs(A - B @ np.linalg.lstsq(B, A, rcond=None)[0]).max() / np.abs(A).max()); ket("Đường cong: nút ở phân vị 25, 50, 75 của biến năm, cộng hai biên", str(g.tolist()), str(nut[1:-1].tolist()), lech(nut[1:-1], g) == 0); ket("Đường cong: không gian cột trùng patsy cr() cùng nút", "hai chiều đều dưới 1e-9, 5 cột kể cả hằng số", f"{cung(P, B):.1e}; {cung(B, P):.1e}; hạng {np.linalg.matrix_rank(B)}", max(cung(P, B), cung(B, P)) < 1e-9 and np.linalg.matrix_rank(B) == 5)
    t = np.linspace(-6, 6, 4001); f = L.ns(np.r_[x, 1980, 1981, 1982, 2027, 2028, 2029], nut)[-6:]; ket("Đường cong là đường thẳng ngoài hai biên", "sai phân bậc hai dưới 1e-9", f"{max(np.abs(np.diff(f[:3], 2, axis=0)).max(), np.abs(np.diff(f[3:], 2, axis=0)).max()):.1e}", max(np.abs(np.diff(f[:3], 2, axis=0)).max(), np.abs(np.diff(f[3:], 2, axis=0)).max()) < 1e-9)
    n1, n2 = L.nut_ns(np.r_[1990.:2020.], "deu"), L.nut_ns(np.r_[2005.:2020.]); ket("Nút chia đều theo năm; nút đặt lại trong giai đoạn 2005–2019", "1997,25; 2004,5; 2011,75 | 2008,5; 2012; 2015,5", f"{n1[1:-1].tolist()} | {n2[1:-1].tolist()}", lech(n1[1:-1], [1997.25, 2004.5, 2011.75]) < 1e-9 and lech(n2[1:-1], [2008.5, 2012, 2015.5]) < 1e-9)
    c = np.array([1, 1, 2, 3, 3]); n = np.array([1, 2, 1, 1, 1]); ket("Bỏ dòng lẻ lặp tới khi ổn định (ngân hàng lẫn năm)", "chỉ còn ngân hàng 3 và dòng 1 không cứu được", L.bo_dong_le_lap(c, n).tolist(), L.bo_dong_le_lap(c, n).tolist() == [False, False, False, True, True])


def thu_trao():
    x, y = np.array([1, 2, 4, 8, 16.]), np.array([1, 3, 9, 27, 81.]); P = list(itertools.permutations(range(5))); s = {p: float((x - x.mean()) @ y[list(p)]) for p in P}; ghep = lambda p, q: tuple(p[i] for i in q)
    def dem(loc): return sum(L.p_trao(s[p], [s[ghep(p, q)] for q in P if loc(q)]) <= .05 for p in P)
    moi = sum((np.sum([abs(s[ghep(p, q)]) >= abs(s[p]) * (1 - 1e-10) for q in P])) / 120 <= .05 for p in P); cu = dem(lambda q: all(a != b for a, b in zip(q, range(5)))); ket("Đếm hết 120 hoán vị của 5 năm: số thứ tự có p ≤ 0,05", "6 (đều từ mọi hoán vị); 24 (cách cũ, mọi năm phải đổi chỗ)", f"{moi}; {cu}", (moi, cu) == (6, 24))
    ket("p = (1 + số vượt)/(1 + số lượt), bằng nhau cũng tính là vượt, sai lệch tương đối 1e-10", "4/5 và 2/5", f"{L.p_trao(2.0, [2.0 * (1 - 1e-12), -2.0, 1.0, 3.0])}; {L.p_trao(2.0, [2.0 * (1 - 1e-8), 1, 1, 3])}", L.p_trao(2.0, [2.0 * (1 - 1e-12), -2.0, 1.0, 3.0]) == .8 and L.p_trao(2.0, [2.0 * (1 - 1e-8), 1, 1, 3]) == .4)
    Q = L.hoan_vi(12000, range(4)); d = pd.Series([tuple(q.values()) for q in Q]).value_counts(); chi = float(((d - 500) ** 2 / 500).sum()); ket("hoan_vi(): 4 năm, 12.000 lượt, 24 hoán vị xuất hiện đều nhau, có cả hoán vị giữ nguyên", "24 loại; thống kê khi bình phương dưới 49,7 (mức 0,1%, 23 bậc)", f"{len(d)} loại; {chi:.1f}; giữ nguyên {d.get((0, 1, 2, 3), 0)} lượt", len(d) == 24 and chi < 49.7)
    c = np.mean([sum(a == b for a, b in q.items()) for q in L.hoan_vi(4000, range(18))]); c0 = max(sum(a == b for a, b in q.items()) for q in L.hoan_vi_cu(200, range(18))); ket("Số năm đứng yên trung bình mỗi lượt: cách mới khoảng 1, nhánh đối chiếu đúng 0", "1 ± 0,06; 0", f"{c:.3f}; {c0}", abs(c - 1) < .06 and c0 == 0)
    a, b = L.hoan_vi(50, range(15), nhanh=1), L.hoan_vi(50, range(15), nhanh=2); ket("Hai giai đoạn tráo độc lập, chạy lại ra đúng dãy cũ", "khác nhau; giống nhau", f"{sum(list(p.values()) == list(q.values()) for p, q in zip(a, b))} lượt trùng", sum(list(p.values()) == list(q.values()) for p, q in zip(a, b)) == 0 and a == L.hoan_vi(50, range(15), nhanh=1))
    y18 = list(D7.NAM_NHIET); K = {k: L.hoan_vi_khoi(500, y18, k) for k in (1, 2, 3, 6)}; lien = lambda f, k: all([f[y18[a + b]] for b in range(k)] == list(range(f[y18[a]], f[y18[a]] + k)) and (f[y18[a]] - y18[0]) % k == 0 for a in range(0, 18, k)); goc = {y: y for y in y18}
    ket("Tráo khối, 18 năm 2001–2018: số lượt; khối giữ nguyên thứ tự năm bên trong; mỗi năm dùng đúng một lần", "500 lượt với khối 1 và 2 năm; đủ 719 và 5 cách khác cách thật với khối 3 và 6 năm, không trùng", {k: len(v) for k, v in K.items()}, [len(K[k]) for k in (1, 2, 3, 6)] == [500, 500, 719, 5] and all(lien(f, k) and sorted(f.values()) == y18 for k in K for f in K[k]) and all(len({tuple(f.values()) for f in K[k]}) == len(K[k]) and goc not in K[k] for k in (3, 6)))
    f = L.hoan_vi_khoi(9000, y18, 2); vt = pd.crosstab([g[y18[0]] for g in f], [g[y18[-2]] for g in f]).to_numpy(); chi = float(((vt[~np.eye(9, dtype=bool)] - 125) ** 2 / 125).sum()); ket("Tráo khối 2 năm lấy đều: khối nào đứng đầu, khối nào đứng cuối", "72 cặp đều nhau; khi bình phương dưới 112 (mức 0,1%, 71 bậc)", f"{chi:.0f}", chi < 112 and np.trace(vt) == 0)
    ket("p của khối 3 năm khi đếm đủ: 36 cách trên 720 (kể cả cách thật) là đúng 5%; 18 năm không cắt được thành khối 5 năm", "0,05; ném lỗi", L.p_trao(1.0, [2.0] * 35 + [0.0] * 684), L.p_trao(1.0, [2.0] * 35 + [0.0] * 684) == .05 and nem(ValueError, lambda: L.hoan_vi_khoi(9, y18, 5)))
    w = L.doan_lien(range(2001, 2021), 1981, 2025), L.doan_lien(range(1988, 2020), 1981, 2023), L.doan_lien(range(1988, 2020), 1951, 2023); ket("Số đoạn năm liền: VW 1981–2025; JIO 1981–2023; JIO 1951–2023", "51; 23; 83", "; ".join(str(len(z)) for z in w), [len(z) for z in w] == [51, 23, 83])


def the_gioi(seed=5, C=120, N=500, **k):
    nen = G.Nen(C=C, n_nh=N, hat_giong=seed, **{**dict(nhiet=(1981, 2023)), **k}); return nen, G.rut(nen, seed)


def thu_D():
    """Bảng chéo, hai cách kiểm, khoảng, D★, chia phần: so với chạy thẳng từng hồi quy bằng biến giả hoặc bằng công thức khác."""
    nen, b = the_gioi(); cv, cj = VW.CACH0, JIO.CACH0
    for mua, nen_t in (("m12", None), ("m12", L.NEN_THOI_TIET), ("m311", L.NEN_THOI_TIET)):
        nhan = "mức tăng tính trong mẫu" if nen_t is None else "mức tăng tính từ 1981–1994"; Q = D7.ghep(b, cv, {**cj, "mua": mua}, nen=nen_t); tap = D7.tap_dong(Q, "nn"); P = [dict(zip(D7.NAM_NHIET, D7.NAM_NHIET))] + L.hoan_vi(12, D7.NAM_NHIET); B = D7.bien(Q, "nn", tap); F = D7.dung_khoi(Q, "nn", tap, B, "GIẢ", P); d = Q["d"]
        if mua == "m12":
            # mức tăng của từng dòng tính từ 1981–1994, viết riêng bằng pandas từ bảng gốc
            nn_ = b["nhiet_nam"]; nn_ = nn_[nn_.nam.between(1981, 1994)]; nn_ = pd.DataFrame(dict(fips=nn_.fips, ngay30=nn_.ngay29 - nn_.ngay30, gdd=nn_.gdd_m12_p1 - nn_.gdd_m12, edd=nn_.edd_m12_p1 - nn_.edd_m12)).groupby("fips").mean(); w_ = b["trong_so"].join(nn_, on="fips"); w_[["gdd", "edd"]] = w_[["gdd", "edd"]].mul(w_.wa, axis=0); w_ = w_.groupby(["cert", "nam"])[["gdd", "edd"]].sum(); TG = dict(ngay30=nn_.ngay30.reindex(d.fips).to_numpy(), **{c: w_[c].reindex(pd.MultiIndex.from_arrays([d.cert, d.nam - 1])).to_numpy() for c in ("gdd", "edd")})
            # từng lượt tráo: dựng lại thời tiết, mức tăng và hồi quy từ đầu, bằng biến giả
            def thang(k, pi, tap_tang=None, y=None):
                i = tap[dict(v0="V", vs="V", j0="J", js="J", v1="I", j1="I")[k]]; E = tap[tap_tang or ("I" if k in ("vs", "js") else dict(v0="V", j0="J", v1="I", j1="I")[k])]; v = k[0] == "v"; g = Q["G"]["ts" if v else "mg"]; X = pd.DataFrame(g.cot(Q["bd"], Q["bd"].cot, lambda t: pi[t - 1]), columns=Q["bd"].cot); ten = ["ngay30"] if v else ["gdd", "edd", "mua", "mua2"]; tg = np.array([((X[D7.TANG[c]] - X[c]).iloc[E].mean() if nen_t is None else np.mean(TG[c][E])) if c in D7.TANG else 0. for c in ten]); yy = B["y"][i] if y is None else y
                Z = np.column_stack([bien_gia(d.cert.iloc[i], d.nam.iloc[i]), B["ks"][i]]) if v else np.column_stack([bien_gia(d.cert.iloc[i]), L.ns(d.nam.iloc[i], L.nut_ns(d.nam.iloc[i]))]); X_ = X[ten].iloc[i].to_numpy(); s = X_.std(0); be = ols(yy, np.column_stack([X_ / s, Z]))[0][:len(ten)] / s; return float(tg @ be), be, X_, tg
            cl = max(abs(F["T"][k].a[r] - thang(k, P[r])[0]) for k in F["T"] for r in (0, 1, 2, 7)); ket(f"Bảng chéo so với chạy lại hồi quy trên thời tiết đã tráo, {nhan} (sáu khối, bốn lượt)", "lệch dưới 1e-6 bp", f"{cl:.1e}", cl < 1e-6)
            ket("Lượt giữ nguyên mọi năm cho lại đúng số thật", "lệch tương đối dưới 1e-10", f"{max(abs(F['T'][k].a[0] / F['K'][k].ma - 1) for k in F['T']):.1e}", max(abs(F["T"][k].a[0] / F["K"][k].ma - 1) for k in F["T"]) < 1e-10)
            dt = np.array([F["T"]["v0"]._d(F["T"]["v0"].s)[r][0] for r in range(13)]); ket(f"Mức tăng khi +1°C theo lượt tráo, {nhan}", "khác nhau giữa các lượt" if nen_t is None else "không đổi", f"từ {dt.min() * F['T']['v0'].bc.cd[0]:.3f} tới {dt.max() * F['T']['v0'].bc.cd[0]:.3f} ngày", dt.std() > 1e-6 * dt.mean() if nen_t is None else dt.std() < 1e-12 * dt.mean())
            if nen_t is None: continue
            for ten in ("D0", "D1", "D0 − D1"):
                kh, h = D7.KIEM[ten]; q = L.KiemTrao([F["T"][k] for k in kh], h); z = [thang(k, P[0]) for k in kh]; dd = .7
                # nghiệm có ràng buộc, giải bằng hệ KKT trên toàn bộ biến giả của mọi khối
                XX, yy, hh = [], [], []
                for k, (_, _, X_, tg), g in zip(kh, z, h): i = tap[dict(v0="V", j0="J")[k] if k[1] == "0" else "I"]; Z = np.column_stack([bien_gia(d.cert.iloc[i], d.nam.iloc[i]), B["ks"][i]]) if k[0] == "v" else np.column_stack([bien_gia(d.cert.iloc[i]), L.ns(d.nam.iloc[i], L.nut_ns(d.nam.iloc[i]))]); QZ = np.linalg.svd(Z, full_matrices=False); U = QZ[0][:, QZ[1] > 1e-9 * QZ[1][0]]; m = lambda a: a - U @ (U.T @ a); XX.append(m(X_)); yy.append(m(B["y"][i])); hh.append(g * tg)
                nk = [x.shape[1] for x in XX]; K = sum(nk); A = np.zeros((K + 1, K + 1)); r = np.zeros(K + 1); o = 0
                for x, y_, g in zip(XX, yy, hh): j = slice(o, o + x.shape[1]); A[j, j], r[j], A[K, j], A[j, K] = x.T @ x, x.T @ y_, g, g; o += x.shape[1]
                r[K] = dd; sc = np.sqrt(np.r_[np.diag(A)[:K], 1]); be = (np.linalg.solve(A / sc / sc[:, None], r / sc) / sc)[:K]; tay = [float(sum(h_ * b_ for h_, b_ in zip(g / abs(s_), c_))) for g, c_, s_ in zip(hh, np.split(be, np.cumsum(nk)[:-1]), np.ones(len(hh)))]; may = [g * v for g, v in zip(h, q.tac_dong_rang_buoc(dd))]
                ket(f"{ten}: tác động từng khối khi ép hiệu bằng 0,7 bp, so với giải hệ có ràng buộc viết riêng", "lệch dưới 1e-6; tổng đúng 0,7", f"{lech(tay, may):.1e}; {sum(may):.9f}", lech(tay, may) < 1e-6 and abs(sum(may) - dd) < 1e-9)
                ph = [y_ - x @ c_ for x, y_, c_ in zip(XX, yy, np.split(be, np.cumsum(nk)[:-1]))]; tk = lambda r_: sum(g * thang(k, P[r_], y=u)[0] for g, k, u in zip(h, kh, ph)); al = q.al + q.gm * dd; ket(f"{ten}: thống kê trên phần còn lại ở lượt giữ nguyên bằng D − d, và ở lượt tráo bằng chạy lại hồi quy trên phần còn lại", "lệch dưới 1e-6", f"{abs(al[0] - (q.D - dd)):.1e}; {max(abs(al[r_] - tk(r_)) for r_ in (0, 3, 9)):.1e}", max(abs(al[0] - (q.D - dd)), max(abs(al[r_] - tk(r_)) for r_ in (0, 3, 9))) < 1e-6)
            PK = D7.hoan_vi(99); F3 = D7.dung_khoi(Q, "nn", tap, B, "GIẢ", PK, du=False); k3 = D7.kiem_D(F3, False, D7.BA_PHEP); lk = 0
            for a, x in PK.items(): k1 = D7.kiem_D(D7.dung_khoi(Q, "nn", tap, B, "GIẢ", x, du=False), False, D7.BA_PHEP); lk = max(lk, *(abs(k1[t]["p_ii"] - k3[t][f"p_{a}"]) for t in D7.BA_PHEP))
            ket("Tráo bốn độ dài khối trong một lần rồi tách ra, so với chạy riêng từng độ dài", "p trùng; khối 6 năm: p nhỏ nhất 1/6, khoảng vô hạn", f"{lk:.1e}; khoảng {L.KiemTrao([F3['T'][k].lat(F3['lat']['ii6']) for k in ('v1', 'j1')], (1, -1)).khoang()}", lk < 1e-12 and min(k3[t]["p_ii6"] for t in D7.BA_PHEP) >= 1 / 6 - 1e-12 and L.KiemTrao([F3["T"][k].lat(F3["lat"]["ii6"]) for k in ("v1", "j1")], (1, -1)).khoang() == (-np.inf, np.inf))
            F2 = D7.dung_khoi(Q, "nn", tap, B, "GIẢ", L.hoan_vi_khoi(399, D7.NAM_NHIET, 3), du=False)
            for ten in D7.KIEM: kh, h = D7.KIEM[ten]; q = L.KiemTrao([F2["T"][k] for k in kh], h); lo, hi = q.khoang(); trong, ngoai = q.p(np.linspace(lo, hi, 9)), q.p([lo - .1, hi + .1]); ket(f"{ten}: khoảng của cách (ii) là đảo của phép kiểm", "p ở hai đầu trên 0,05; ra ngoài 0,1 bp thì p ≤ 0,05", f"p hai đầu {trong[0]:.4f}, {trong[-1]:.4f}; ngoài {ngoai[0]:.4f}, {ngoai[1]:.4f}", min(trong[0], trong[-1]) > .05 and max(ngoai) <= .05)
            # cách (i): hồi quy gộp viết thẳng
            import statsmodels.api as sm
            from statsmodels.stats.sandwich_covariance import cov_cluster_2groups
            for ten in ("D0", "D1", "D0 − D1", "D★"):
                kh, h = D7.KIEM[ten]; hang, yy, cc, nn, w = [], [], [], [], []
                for k, g in zip(kh, h): i = tap[dict(v="V", j="J")[k[0]] if k[1] in "0s" else "I"]; _, _, X_, tg = thang(k, P[0]); Z = np.column_stack([bien_gia(d.cert.iloc[i], d.nam.iloc[i]), B["ks"][i]]) if k[0] == "v" else np.column_stack([bien_gia(d.cert.iloc[i]), L.ns(d.nam.iloc[i], L.nut_ns(d.nam.iloc[i]))]); s = X_.std(0); hang.append(np.column_stack([X_ / s, Z])); w.append(np.r_[g * tg / s, np.zeros(Z.shape[1])]); yy.append(B["y"][i]); cc.append(d.cert.iloc[i]); nn.append(d.nam.iloc[i])
                n = sum(len(x) for x in hang); K = sum(x.shape[1] for x in hang); W = np.zeros((n, K)); a = c = 0
                for x in hang: W[a:a + len(x), c:c + x.shape[1]] = x; a += len(x); c += x.shape[1]
                w = np.concatenate(w); m = sm.OLS(np.concatenate(yy), W).fit(); g1, g2 = pd.factorize(np.concatenate(cc))[0], pd.factorize(np.concatenate(nn))[0]; g = L.Gop([F["K"][k] for k in kh]); s1 = float(g.se(h)[0]); V = cov_cluster_2groups(m, g1, g2, use_correction=False)[0]; s2 = float(np.sqrt(w @ V @ w * g.f)); ket(f"{ten}: cách (i) so với một hồi quy gộp đủ biến giả, sai số hai chiều của statsmodels", "D lệch dưới 1e-6, sai số lệch tương đối dưới 1e-6, 17 bậc tự do", f"{abs(w @ m.params - sum(x * F['K'][k].ma for x, k in zip(h, kh))):.1e}; {abs(s1 / s2 - 1):.1e}; {g.df}", abs(w @ m.params - sum(x * F["K"][k].ma for x, k in zip(h, kh))) < 1e-6 and abs(s1 / s2 - 1) < 1e-6 and g.df == 17)
            r = D7.tinh(Q, "nn", "GIẢ", P); z = r["D"]; ket("D0 − D1 = (D0 − D★) + (D★ − D1)", "lệch dưới 1e-10", f"{abs(z['D0 − D1']['D'] - (z['D0']['D'] - z['D★']['D']) - (z['D★']['D'] - z['D1']['D'])):.1e}", abs(z["D0 − D1"]["D"] - (z["D0"]["D"] - z["D★"]["D"]) - (z["D★"]["D"] - z["D1"]["D"])) < 1e-10); tay = thang("v0", P[0], "I")[0] - thang("j0", P[0], "I")[0]; ket("D★: hệ số của hai mẫu riêng, mức tăng trên I, so với tính thẳng", "lệch dưới 1e-6", f"{abs(tay - z['D★']['D']):.1e}", abs(tay - z["D★"]["D"]) < 1e-6)
        kq = D7.tinh(Q, "nn", "GIẢ", P); v = [c.ma for c in F["C"].values()]; A = L.ma_tran_shapley(4); tt = L.shapley_tung_thu_tu(v, 4); ket(f"Shapley, mùa {mua}: công thức đóng so với đi qua 24 thứ tự; mọi thứ tự và tổng bốn phần đều bằng V − J", "lệch dưới 1e-8", f"{lech(A @ v, tt.mean(0)):.1e}; {lech(tt.sum(1), v[15] - v[0]):.1e}; {abs(sum(z['phan'] for z in kq['phan']) - (v[15] - v[0])):.1e}", max(lech(A @ v, tt.mean(0)), lech(tt.sum(1), v[15] - v[0]), abs(sum(z["phan"] for z in kq["phan"]) - (v[15] - v[0]))) < 1e-8 and len(tt) == 24)
        ket(f"Mùa {mua}: phần nhiệt = cửa sổ tháng + cách đo", "cộng đúng; cửa sổ tháng bằng 0 khi mùa là cả năm, khác 0 khi là tháng 3–11", f"{kq['tach_nhiet'][0]['phan']:.4f} + {kq['tach_nhiet'][1]['phan']:.4f} = {kq['phan'][0]['phan']:.4f}; {len(F['M'])} hồi quy có M", abs(sum(z["phan"] for z in kq["tach_nhiet"]) - kq["phan"][0]["phan"]) < 1e-8 and (kq["tach_nhiet"][0]["phan"] == 0 and not F["M"] if mua == "m12" else kq["tach_nhiet"][0]["phan"] != 0 and len(F["M"]) == 8))
        if mua == "m311":
            pi = np.zeros(2)
            for S in itertools.product((0, 1), repeat=3): s = sum(S); wS = [1 / 4, 1 / 12, 1 / 12, 1 / 4][s]; g = lambda nh: F["C"][(1 if nh == "V" else 0) | S[0] << 1 | S[1] << 2 | S[2] << 3].ma if nh != "M" else F["M"][S[0] | S[1] << 1 | S[2] << 2].ma; pi += wS * np.array([g("V") - g("M"), g("M") - g("J")])
            ket("Tách phần nhiệt so với cộng tay tám cặp với trọng số Shapley 1/4, 1/12, 1/12, 1/4", "lệch dưới 1e-10", f"{lech(pi, [z['phan'] for z in kq['tach_nhiet']]):.1e}", lech(pi, [z["phan"] for z in kq["tach_nhiet"]]) < 1e-10)
            kp_ = D7.tinh(D7.ghep(b, cv, {**cj, "mua": mua}, "prism", nen=nen_t), "nn", "GIẢ", P, khoang_ii=False); ket("Mùa 3–11, ngày nóng lấy từ PRISM (không có thước đo M)", "vẫn chia bốn phần, không tách phần nhiệt", f"{len(kp_['phan'])} phần; tách: {kp_['tach_nhiet']}", len(kp_["phan"]) == 4 and kp_["tach_nhiet"] is None)
        # từng hồi quy trong 16 (và 8): dựng lại thời tiết bằng pandas từ bảng gốc, hồi quy đủ biến giả
        h = b["nhiet_nam"]; n30, n29 = ("ngay30", "ngay29") if mua == "m12" else ("ngay30_m311", "ngay29_m311"); h = pd.DataFrame(dict(fips=h.fips, nam=h.nam + 1, V=h.ngay30, V1=h.ngay29, M=h[n30], M1=h[n29], G=h[f"gdd_{mua}"], G1=h[f"gdd_{mua}_p1"], E=h[f"edd_{mua}"], E1=h[f"edd_{mua}_p1"], R=h[f"mua_{mua}"], R2=h[f"mua_{mua}"] ** 2)); i = tap["K"]; k = d.iloc[i][["cert", "nam"]].reset_index(drop=True); cotX = list(h.columns[2:])
        ts_ = k.merge(b["vw_nam"][["cert", "nam", "fips"]], on=["cert", "nam"], how="left").merge(h, on=["fips", "nam"], how="left"); w = b["trong_so"][["cert", "nam", "fips", "wa"]].assign(nam=lambda x: x.nam + 1).merge(h, on=["fips", "nam"], how="left"); w[cotX] = w[cotX].mul(w.wa, axis=0); mg_ = k.merge(w.groupby(["cert", "nam"])[cotX].sum().reset_index(), on=["cert", "nam"], how="left"); lm = []
        h0 = b["nhiet_nam"]; h0 = h0[h0.nam.between(1981, 1994)]; nh_ = pd.DataFrame(dict(fips=h0.fips, V=h0.ngay29 - h0.ngay30, M=h0[n29] - h0[n30], G=h0[f"gdd_{mua}_p1"] - h0[f"gdd_{mua}"], E=h0[f"edd_{mua}_p1"] - h0[f"edd_{mua}"])).groupby("fips").mean(); nc_ = nh_.reindex(k.merge(b["vw_nam"][["cert", "nam", "fips"]], on=["cert", "nam"], how="left").fips); w = b["trong_so"][["cert", "nam", "fips", "wa"]].join(nh_, on="fips"); w[list("VMGE")] = w[list("VMGE")].mul(w.wa, axis=0); nm_ = w.groupby(["cert", "nam"])[list("VMGE")].sum().reindex(pd.MultiIndex.from_arrays([k.cert, k.nam - 1]))
        for z in kq["hq16"]:
            X = ts_ if z["gan"] else mg_; ten = dict(V=["V"], M=["M"], J=["G", "E"])[z["nhiet"]]; ph = [X[c].to_numpy() for c in ten] + ([] if z["ks"] else [X.R.to_numpy(), X.R2.to_numpy()]); X_ = np.column_stack(ph); sd = X_.std(0); Z = [bien_gia(k.cert, k.nam) if z["tg"] else np.column_stack([bien_gia(k.cert), L.ns(k.nam, L.nut_ns(k.nam))])] + ([B["ks"][i]] if z["ks"] else []); be = ols(B["y"][i], np.column_stack([X_ / sd, *Z]))[0][:len(ph)] / sd; lm.append(abs(sum(be[j] * (nc_ if z["gan"] else nm_)[c].mean() for j, c in enumerate(ten)) - z["tac_dong"]))
        ket(f"Mùa {mua}: từng hồi quy trong {len(lm)} hồi quy so với dựng lại thời tiết bằng pandas từ bảng gốc và hồi quy đủ biến giả", "lệch dưới 1e-6 bp", f"{max(lm):.1e}", max(lm) < 1e-6 and len(lm) == (16 if mua == "m12" else 24))
        ket(f"Mùa {mua}: 16 hồi quy" + (" và 8 hồi quy của M" if mua == "m311" else "") + " dùng đúng một tập khoá K", "một mã băm, cùng số dòng", f"{kq['ma_K'][:10]}…, n = {kq['n_K']}", len({z["n"] for z in kq["hq16"]}) == 1 and kq["hq16"][0]["n"] == kq["n_K"])
    F["C"][3] = F["K"]["v0"]; ket("Một hồi quy lệch tập khoá thì dừng", "ném lỗi", "", nem(RuntimeError, lambda: D7.ma_K(F)))
    ket("|D0| − |D1| khi D0 = +1, D1 = −2", "−1 (giãn thêm 1), trong khi D0 − D1 = +3", L.co_lai(1, -2), L.co_lai(1, -2) == -1)
    # K nhỏ hơn I: bỏ số ngày nóng PRISM ở vài hạt không phải trụ sở của ai
    p = b["nhiet_prism"]; mg = set(b["trong_so"].fips) - set(b["vw_nam"].fips) - {f for f in p.fips.unique() if f[:2] == "09"}; b2 = {**b, "nhiet_prism": p[~p.fips.isin(mg)]}; Q = D7.ghep(b2, cv, cj, "prism"); r = D7.tinh(Q, "nn", "GIẢ", P); co = r["n_K"] < r["n_I"]
    ket("K nhỏ hơn I (mạng chi nhánh có hạt không có số PRISM): tính lại hai đầu trên K, báo phần do co mẫu", "bốn phần cộng bằng V − J trên K; V − J trên K = D1 + phần co", f"I {r['n_I']}, K {r['n_K']}; phần co {r['co_I_K']:+.4f}", co and abs(sum(z["phan"] for z in r["phan"]) - r["V_J_K"]) < 1e-8 and abs(r["V_J_K"] - r["D"]["D1"]["D"] - r["co_I_K"]) < 1e-12 and len({z["n"] for z in r["hq16"]}) == 1 and r["hq16"][0]["n"] == r["n_K"])


def thu_ro_ri():
    """Bảng kiểm rò rỉ: bản sạch thì đạt hết; gài từng loại rò rỉ thì đúng dòng đó phải HỎNG và phải dừng (QUY_TAC_CHIA_DU_LIEU.md, mục tự kiểm, dòng 7)."""
    nen, b = the_gioi(seed=5); cj = JIO.CACH0; Q = D7.ghep(b, VW.CACH0, cj); hc = dict(kiem_tach_roi=dict(cam_doc=True, trung=True), nhiet_toi=2021, gio="g", giay=100.); ch = [dict(giay=200., gio="a"), dict(giay=300., gio="b")]; hong = lambda *a: [x[0] for x in D7.dong_ro_ri(*a) if x[4] is False]; du = lambda *a: [x[0] for x in D7.dong_ro_ri(*a)]
    ket("Bảng kiểm rò rỉ, bản sạch, chế độ dữ liệu thật", "đủ 9 dòng, không dòng nào HỎNG", (du(Q, hc, cj, ch, False), hong(Q, hc, cj, ch, False)), du(Q, hc, cj, ch, False) == [str(i) for i in range(1, 10)] and not hong(Q, hc, cj, ch, False))
    # gài: mức tăng tính trong mẫu; tính từ 1990–2003; hiệu chuẩn đọc bảng; tính lại không trùng; năm kết quả 2020; nhiệt 2025 trong hiệu chuẩn; cắt đuôi tính lại trên một mẫu con; hiệu chuẩn chạy sau khi mở hệ số
    d2 = {**Q, "d": Q["d"].assign(nam=np.where(Q["d"].nam == 2019, 2020, Q["d"].nam)), "nho": {}}; cu = D7.bien
    def bien_sai(Q_, l, t, them=None): o = cu(Q_, l, t, them); i = t["V"][Q_["d"].nam.iloc[t["V"]] > 2010]; y = Q_["d"][f"y_{l}"]; o["y"] = o["y"].copy(); o["y"][i] = y.iloc[i].clip(*np.nanquantile(y.iloc[i], [.01, .99])); return o
    r = {"mức tăng tính trong mẫu": hong(D7.ghep(b, VW.CACH0, cj, nen=None), hc, cj, ch, False), "mức tăng tính từ 1990–2003": hong(D7.ghep(b, VW.CACH0, cj, nen=(1990, 2003)), hc, cj, ch, False), "hiệu chuẩn được phép đọc bảng": hong(Q, {**hc, "kiem_tach_roi": dict(cam_doc=False, trung=True)}, cj, ch, False), "bỏ bảng ngân hàng thì hiệu chuẩn ra số khác": hong(Q, {**hc, "kiem_tach_roi": dict(cam_doc=True, trung=False)}, cj, ch, False), "năm kết quả 2020": hong(d2, hc, cj, ch, False), "nhiệt 2025 trong hiệu chuẩn": hong(Q, {**hc, "nhiet_toi": 2025}, cj, ch, False), "chưa có hiệu chuẩn": hong(Q, None, cj, ch, False), "hiệu chuẩn sau khi mở hệ số": hong(Q, {**hc, "giay": 250.}, cj, ch, False)}
    try: D7.bien = bien_sai; r["cắt đuôi tính lại trên một mẫu con"] = hong(Q, hc, cj, ch, False)
    finally: D7.bien = cu
    mong = {"mức tăng tính trong mẫu": ["2"], "mức tăng tính từ 1990–2003": ["2"], "hiệu chuẩn được phép đọc bảng": ["5"], "bỏ bảng ngân hàng thì hiệu chuẩn ra số khác": ["5"], "năm kết quả 2020": ["6"], "nhiệt 2025 trong hiệu chuẩn": ["6"], "chưa có hiệu chuẩn": ["5", "9"], "hiệu chuẩn sau khi mở hệ số": ["9"], "cắt đuôi tính lại trên một mẫu con": ["7"]}
    for k in mong: ket(f"Gài rò rỉ: {k}", f"HỎNG đúng dòng {', '.join(mong[k])}", r[k], r[k] == mong[k])
    f = L.duong_dan()["RA"] / "kiem_ro_ri.csv"; f.unlink(missing_ok=True); im = lambda *_: None; L.bang_ro_ri("sạch", D7.dong_ro_ri(Q, hc, cj, ch, False), im); x = nem(SystemExit, lambda: L.bang_ro_ri("hỏng", D7.dong_ro_ri(Q, None, cj, ch, False), im)); y = pd.read_csv(f); ket("Hỏng một dòng thì dừng; bảng ghi ra tệp trước khi dừng; có tệp khac_quy_tac.csv", "dừng; ghi cả hai bước", y.groupby("buoc").size().to_dict(), x and y.groupby("buoc").size().to_dict() == {"sạch": 9, "hỏng": 9} and (L.duong_dan()["RA"] / "khac_quy_tac.csv").exists())
    try: L.CAM_DOC = True; k = nem(RuntimeError, lambda: L.doc("vw_nam"))
    finally: L.CAM_DOC = False
    os.environ["R15_GIA"] = "0"; k2 = nem(SystemExit, L.can_hieu_chuan); os.environ["R15_GIA"] = "1"; ket("Trong hiệu chuẩn, gọi đọc bảng thì ném lỗi; dữ liệu thật mà chưa hiệu chuẩn thì bước 4, 5, 6 dừng", "ném lỗi; dừng", "", k and k2)
    x = [sum(D7.TANG[c] in Q["bd"].cot for c in z) for z in (D7.NONG["V"], D7.NONG["J"])]; hh = b["nhiet_nam"].copy(); m = hh.nam.between(1995, 2023); hh.loc[m, ["ngay29", "gdd_m12_p1", "edd_m12_p1"]] += 50.; Q2 = D7.ghep({**b, "nhiet_nam": hh}, VW.CACH0, cj); ket("Đổi nhiệt +1°C của 1995–2023 thì mức tăng dùng ở phần D không đổi", "trùng từng số", x, all(Q2["tang"][g][c].equals(Q["tang"][g][c]) for g in ("ts", "mg") for c in ("ngay30", "gdd", "edd")))
    m = pd.DataFrame(dict(cert=[1, 1], nam=[2002, 2021])); L.luu("CHON_RR.json", [dict(gio="a", giay=1., stt=1, quy_tac="q", van_tay=L.van_tay(m))]); f = lambda x: L.ro_ri_dung_lai("thử", "RR", x, (2002, 2021), 1, im); a = f(m); ket("Bảng kiểm rò rỉ của bước 4, 5: mẫu sạch; mẫu có dòng 2025; mẫu khác mẫu đã chốt", "đạt; dừng; dừng", a.dat.tolist(), "HỎNG" not in a.dat.tolist() and nem(SystemExit, lambda: f(m.assign(nam=[2002, 2025]))) and nem(SystemExit, lambda: f(m.iloc[:1])))
    # bỏ hẳn cột kết quả ngân hàng: hiệu chuẩn ra y hệt
    kq = []
    for ten, bo_cot in (("du", ()), ("bo", ("nx_", "ty_le_bp", "lai", "roa"))):
        tam = NHAP / f"hcr_{ten}/tam"; tam.mkdir(parents=True, exist_ok=True); G.ghi({t: (v[[c for c in v if not c.startswith(bo_cot)]] if bo_cot and t in ("vw_nam", "jio_nam") else v) for t, v in b.items()}, tam); e = {"R15_TAM": str(tam), "R15_RA": str(NHAP / f"hcr_{ten}/ra"), "R15_HC_CO": "150,700", "R15_HC_BO": "giai=20,chon=10,luc=10,moi=10,nhay=10"}
        for lenh in (("giai",), ("gom", "giai"), ("chon",), ("gom", "chon")): ma, s_ = chay("7a_hieu_chuan.py", *lenh, mt=e)
        kq.append((NHAP / f"hcr_{ten}/ra/hieu_chuan/viec_chon.json").read_text(encoding="utf-8") if ma == 0 else s_)
    ket("Bỏ hẳn các cột kết quả ngân hàng khỏi bảng: việc chọn cách kiểm và độ dài khối ra y hệt", "hai tệp trùng từng ký tự", f"{len(kq[0])} ký tự", kq[0] == kq[1] and "bao_nham" in kq[0])


def thu_ct():
    """Connecticut: danh sách loại so với đếm viết riêng; không dòng nào lọt; bước 4 và 5 vẫn giữ Connecticut."""
    nen, b = the_gioi(seed=6, N=900)
    for tre in ("nam_tre", "nam_truoc"):
        cj = {**JIO.CACH0, "tre": tre}; ct = D7.dong_ct(b, cj); lui = {"nam_tre": 1, "nam_truoc": 2}[tre]; ts = b["trong_so"]; co = {(c, n) for c, n, a, t in zip(ts.cert, ts.nam, ts.co_ct, ts.tien_gui_ct) if a == 1 or t > 0}; tay = {}
        for bang in ("vw_nam", "jio_nam"):
            for c, n, f in zip(b[bang].cert, b[bang].nam, b[bang].fips):
                if 2002 <= n <= 2019 and (f[:2] == "09" or (c, n - lui) in co): tay[c, n] = "trụ sở" if f[:2] == "09" else tay.get((c, n), "chỉ có chi nhánh")
        may = dict(zip(zip(ct.cert, ct.nam), ct.ly_do)); ket(f"Danh sách dòng loại vì Connecticut ({tre}), so với đếm viết riêng", f"{len(tay)} dòng, có cả hai lý do", f"{len(may)} dòng: {pd.Series(may.values()).value_counts().to_dict()}", tay == may and len(set(may.values())) == 2)
    Q = [D7.ghep(b, VW.CACH0, cj, n, ct) for n in ("nclim", "prism")]; lot = 0; sau = set()
    for q in Q:
        k = set(zip(q["d"].cert, q["d"].nam)); lot += len(k & set(may)); sau.add(len(k))
        for g in q["G"].values(): j = [i for i, f in enumerate(q["bd"].hat) if f[:2] == "09"]; lot += int((abs(g.W[:, j]).sum(1) > 0).sum())
    ket("Sau khi loại: không dòng nào còn trụ sở hay trọng số ở Connecticut, ở cả hai cách gán và cả hai nguồn nhiệt", "0 dòng lọt, cùng một bảng dòng", f"{lot} dòng lọt; {sau}", lot == 0 and len(sau) == 1)
    d = pd.DataFrame(Q[0]["ct"]).set_index("ly_do"); ket("Số dòng mất tách theo hai lý do cộng lại đúng", "trụ sở + chỉ có chi nhánh = cả hai", d.dong.to_dict(), d.dong["trụ sở"] + d.dong["chỉ có chi nhánh"] == d.dong["cả hai"] and (d.dong > 0).all())
    m, _ = VW.dung_mau(b, VW.CACH0); M = JIO.dung_mau(b, JIO.CACH0)["m"]; f = b["jio_nam"].set_index(["cert", "nam"]).fips; ket("Bước 4 và 5 KHÔNG bỏ Connecticut", "còn dòng ở Connecticut trong cả hai mẫu", f"VW {int((m.fips.str[:2] == '09').sum())}, JIO {int((f.reindex(pd.MultiIndex.from_frame(M[['cert', 'nam']])).str[:2] == '09').sum())}", (m.fips.str[:2] == "09").any() and (f.reindex(pd.MultiIndex.from_frame(M[["cert", "nam"]])).str[:2] == "09").any())
    ket("Bảng trọng số bản cũ, thiếu cột co_ct: dừng", "dừng, nói rõ phải chạy lại 3_trong_so.py", "", nem(SystemExit, lambda: D7.dong_ct({**b, "trong_so": ts.drop(columns="co_ct")}, JIO.CACH0)))


def thu_gan():
    """Ngân hàng một hạt; tác động chỉ ở GDD; thiếu quý; hai cách chỉ khác thước đo nhiệt."""
    nen, b = the_gioi(seed=7, C=150, N=900, **KHONG); mot = [JIO.dung_mau(b, {**JIO.CACH0, "tron": t})["m"] for t in ("wa", "wb", "wc")]; c = [x for x in mot[0].columns if x[:3] in ("gdd", "edd", "mua")]; i = (mot[0].mot_hat == 1) & (mot[0].du == 2)
    d = max(lech(mot[0].loc[i, c] / mot[0].loc[i, c].abs().max(), m.loc[i, c] / mot[0].loc[i, c].abs().max()) for m in mot[1:]); ket("Ngân hàng một hạt: ba cách ghép p và g cho cùng thời tiết", "lệch tương đối dưới 1e-10", f"{d:.1e} trên {int(i.sum())} dòng", d < 1e-10)
    be = .025; n2, b2 = the_gioi(seed=8, C=300, N=1500, **{**KHONG, "gd1": (be, 0, 0, 0), "gd2": (be, 0, 0, 0), "nn_rieng": 1.0, "nn_vung": 0.0, "nn_nam": 0.0, "nn_lech": 0.0, "nn_nhip": 0.0}); M = JIO.dung_mau(b2, JIO.CACH0); m = M["m"].iloc[JIO.chon_dong(M, "tre1")]; a = JIO.chay_mot(L.ve_gia(M["m"]), M, "tre1", L.nut_ns(m.nam))[2]; that = be * JIO.muc_tang(m, "tre1")["gdd1"]
    ket("Tác động chỉ ở GDD: phần GDD chiếm hết, phần EDD quanh 0", f"GDD {that:.2f}, EDD 0 (trong 5% của tổng)", f"GDD {a['phan_gdd']:.3f}, EDD {a['phan_edd']:.3f}", abs(a["phan_gdd"] - that) < .05 * that and abs(a["phan_edd"]) < .05 * that)
    j = b["jio_nam"].copy(); k_ = JIO.loc_ngan_hang(j)[0].query("nguon_qh == 'thuong'").head(5); j.loc[j.set_index(["cert", "nam"]).index.isin(list(zip(k_.cert, k_.nam))), "nguon_qh"] = "lan"; d_ = JIO.loc_ngan_hang(j, nguon="thuong")[0]; ket("Cách hiểu “chỉ cột thường”, đã đặt 5 dòng thành “lan”", "chỉ còn dòng “thuong”", d_.nguon_qh.value_counts().to_dict(), len(k_) == 5 and set(d_.nguon_qh) == {"thuong"})
    j = b["jio_nam"]; d1, dem = JIO.loc_ngan_hang(j); ba = j[(j.so_quy < 4) & (j.tung_co_nn == 1)]; dem = dict((x, y) for x, y, _ in dem); mat = dem["từng có vay nông nghiệp trong 1990–2019"] - dem["đủ bốn quý"]; ket("Ngân hàng–năm thiếu một quý bị loại ở JIO và có đếm", f"{len(ba)} dòng", f"{mat} dòng; còn sót {len(set(zip(ba.cert, ba.nam)) & set(zip(d1.cert, d1.nam)))}", mat == len(ba) > 0 and not set(zip(ba.cert, ba.nam)) & set(zip(d1.cert, d1.nam)))
    # hai cách chỉ khác thước đo nhiệt: mọi ngân hàng có đúng một hạt là hạt trụ sở, không có yếu tố chung theo năm; số ngày nóng biến động độc lập với GDD, EDD; nợ xấu chỉ theo số ngày nóng (5 bp cho +1°C)
    n3 = G.Nen(C=300, n_nh=1500, hat_giong=9, nhiet=(1981, 2023), **KHONG); n3.doi[:] = 9999; n3.hq = np.repeat(n3.hq[:, :1], G.T, 1); b3 = G.rut(n3, 9, nn_vung=0.0, nn_nam=0.0, nn_rieng=8.0, nn_lech=0.0, nn_nhip=0.0); t = b3["trong_so"].drop_duplicates(["cert", "nam"]).copy(); t["fips"] = n3.kh.fips[n3.hq[np.searchsorted(n3.cert, t.cert), 0]]; t["wa"] = 1.0; ct = t.fips.str[:2] == "09"; t["co_ct"], t["tien_gui_ct"] = ct.astype(int), ct * 1.0; b3["trong_so"] = t
    h = b3["nhiet_nam"].copy(); h["ngay30"] = 60 + 10 * np.random.default_rng(4).standard_normal(len(h)); h["ngay29"] = h.ngay30 + 12; b3["nhiet_nam"] = h; Q = D7.ghep(b3, VW.CACH0, JIO.CACH0); r = D7.tinh(Q, "nn", "GIẢ", L.hoan_vi(99, D7.NAM_NHIET), them=(5 / 12 * Q["X"]["ts"].ngay30, 0 * Q["d"].y_nn), khoang_ii=False); ph = {z["yeu_to"]: z["phan"] for z in r["phan"]}
    ket("Hai cách chỉ khác nhau ở thước đo nhiệt: phần nhiệt nhận gần hết hiệu", "V − J khoảng 5; phần nhiệt từ 90% tới 110% của V − J; gán địa bàn đúng 0", f"V − J = {r['V_J_K']:.2f}; " + ", ".join(f"{k} {v:.2f}" for k, v in ph.items()), .9 <= ph["nhiet"] / r["V_J_K"] <= 1.1 and abs(ph["gan"]) < 1e-8 and abs(r["V_J_K"] - 5) < 1)


# ================================================================== 2. quy tắc
def thu_quy_tac():
    d, y, X = mau_nho(); khu = L.Khu(d.cert); ket("Đòi hệ số nóng khi chưa chốt cách hiểu", "ném ChuaChot ở cả ba lối: hoi_quy không vé, gọi thẳng UocLuong, tự tạo vé", "", nem(L.ChuaChot, lambda: L.hoi_quy(None, d, y, X, ["gdd1", "a", "b", "c"])) and nem(L.ChuaChot, lambda: L.UocLuong(khu, y, X, ["nong", "a", "b", "c"], d.nam)) and nem(L.ChuaChot, lambda: L.Ve(object(), "VW", {}, "x")))
    ket("Vé của mẫu này không mở được mẫu khác; hồi quy không có biến nóng thì không cần vé", "ném ChuaChot; chạy được", "", nem(L.ChuaChot, lambda: L.hoi_quy(L.ve_gia(d), d.iloc[1:], y[1:], X[1:], ["nong", "a", "b", "c"])) and L.hoi_quy(None, d, y, X, ["a", "b", "c", "e"]).k == 4)
    os.environ["R15_GIA"] = "0"; k = nem(L.ChuaChot, lambda: L.ve_gia(d)); k2 = nem(RuntimeError, lambda: D7.bien(dict(d=pd.DataFrame(dict(y_nn=[1.], yl_nn=[1.]))), "nn", {}, (0, 0))); os.environ["R15_GIA"] = "1"; ket("Khi không ở chế độ dữ liệu giả: không cấp vé thử, không cho cài tác động", "ném lỗi cả hai", "", k and k2)
    f = L.dong_A; cach = lambda s, n, tb: dict(stt=s, cach=dict(x=s), vi=f"cách {s}", dong=d[["cert", "nam"]], **dict(zip(("bang", "qua", "lech"), L.xet_muc_A([f("n", 100, n, .02), f("tb", 100, tb, .03)])))); mo = lambda da: (lambda r: (r[0]["stt"], [x["stt"] for x in da if x["ve"]]))(L.chot_cach("THU", da)); p = L.duong_dan()["RA"] / "CHON_THU.json"
    r1 = mo([cach(1, 110, 100), cach(2, 101, 101), cach(3, 100, 100)]); j = json.loads(p.read_text())[-1]; r2 = mo([cach(1, 110, 100), cach(2, 104, 100), cach(3, 100, 106), cach(4, 100, 109)]); j2 = json.loads(p.read_text())[-1]
    ket("Chốt cách: có cách đạt thì lấy cách ĐẦU TIÊN đạt và mở mọi cách đạt", "chọn 2, mở 2 và 3", r1, r1 == (2, [2, 3])); ket("Không cách nào đạt: lấy cách gần nhất (trung bình của độ lệch / dung sai), bằng nhau thì cách đứng trước, không mở cách khác", "chọn 2, chỉ mở 2, nhãn 'mẫu chưa khớp'", (*r2, j2["nhan_mau"]), r2 == (2, [2]) and j2["nhan_mau"] == "mẫu chưa khớp" and not j2["mau_khop"])
    ket("Tệp CHON ghi giờ, vân tay mẫu, mã băm code và giữ cả các lần trước", "đủ", f"{len(json.loads(p.read_text()))} lần ghi", all(j[k] for k in ("gio", "van_tay", "ma_code", "quy_tac")) and len(json.loads(p.read_text())) >= 2)
    ket("Xin lại vé: đúng mẫu đã chốt thì được, mẫu khác thì không", "được; không", "", L.mo_lai("THU", d) is not None and L.mo_lai("THU", d.iloc[1:]) is None)
    x = L.xep_hang; k = L.DICH_JIO["khoang_B"]["tre1"]; ket("Nhãn B cho Bảng 2 cột 2 của JIO: 1,7–4,3 (số gốc 3,04; sai số 2,61)", "B, B, C, C, D (trái dấu), D (mẫu lệch)", [x(b, 2.61, (3.04, 2.61), k, mau=m)[0] for b, m in ((1.7, ""), (4.3, ""), (4.4, ""), (.5, ""), (-.1, ""), (3.04, "n lệch"))], [x(b, 2.61, (3.04, 2.61), k, mau=m)[0] for b, m in ((1.7, ""), (4.3, ""), (4.4, ""), (.5, ""), (-.1, ""), (3.04, "n lệch"))] == ["B", "B", "C", "C", "D", "D"])
    kb = L.DICH_VW["khoang_B"]; r = [x(.0013, .0002, (.0014, .0002), kb["cot1"])[0], x(.0014, .00025, (.0014, .0002), kb["cot1"])[0], x(.0014, .0002, (.0014, .0002), kb["cot1"], False)[0], x(.0009, .0004, (.0007, .0004), kb["cot2"])[0], x(.0012, .0004, (.0007, .0004), kb["cot2"])[0]]; ket("Nhãn VW: trong khoảng; sai số lệch 25%; biến kiểm soát lệch; cột 2 ở mép; lệch 1,25 sai số gốc", "B, C, C, B, D", r, r == ["B", "C", "C", "B", "D"])
    H = L.DICH_JIO["hoi_quy"]; ket("Đích JIO có đủ sáu cột Bảng 2; cột 2 ngang hàng cột 5", "−0,37; 3,04; 3,96; 2,46; 6,71; 7,03 và n của từng cột", [H[t][0] for t in ("nam_t", "tre1", "tre2", "tre01", "tre12", "tre012")], [H[t][:3] for t in ("nam_t", "tre1", "tre2", "tre01", "tre12", "tre012")] == [(-.37, 2.03, 167141), (3.04, 2.61, 164632), (3.96, 2.68, 162154), (2.46, 2.88, 164632), (6.71, 3.17, 162154), (7.03, 3.67, 162154)] and {"tre1", "tre12"} <= set(L.CHINH_JIO))
    ket("Ba bậc độ lệch", "dưới 10%, 10–20%, trên 20%", [L.muc_lech(1, v)[1] for v in (1.09, .85, 1.21)], [L.muc_lech(1, v)[1] for v in (1.09, .85, 1.21)] == ["dưới 10%", "10–20%", "trên 20%"])
    bn = lambda a, b, c, e: dict(nn={"0": a, "5": b}, nh={"0": c, "5": e}); tot, xau, mep = bn(.05, .05, .05, .05), bn(.05, .05, .05, .08), bn(.025, .075, .05, .05); C = lambda i, k2, k3, a=1, b=1: H7.chon_cach(dict(i=i, ii2=k2, ii3=k3), dict(i=dict(nn=a, nh=a), ii2=dict(nn=b, nh=b), ii3=dict(nn=b, nh=b)))[::2]
    r = [C(tot, xau, xau, 9, 1), C(xau, tot, tot, 1, 9), C(xau, xau, tot, 1, 9), C(xau, xau, xau), C(tot, tot, tot, 10, 10.4), C(tot, xau, tot, 10, 10.4), C(tot, tot, tot, 10, 10.6), C(tot, tot, xau, 10, 9), C(bn(.024, .05, .05, .05), bn(.05, .05, .05, .076), xau), C(mep, xau, xau)]
    ket("Quy tắc chọn cách kiểm và độ dài khối: chỉ (i) đạt; cả hai khối đạt thì lấy khối ngắn; chỉ khối 3 năm đạt; không cách nào (khối 3 năm, p chưa đủ tin cậy); hoà dưới 5% (khối 2, rồi khối 3); (i) nhạy hơn 6%; (ii) nhạy hơn; hỏng ở một ô; đúng mép 2,5% và 7,5%", "i, ii2, ii3, ii3 không đạt, ii2, ii3, i, ii2, ii3 không đạt, i", r, r == [("i", True), ("ii2", True), ("ii3", True), ("ii3", False), ("ii2", True), ("ii3", True), ("i", True), ("ii2", True), ("ii3", False), ("i", True)])
    q = [H7.tham_so(i) for i in range(400)]; ket("Tham số nhiễu của dữ liệu giả rút từ một dải, chạy lại ra đúng số cũ", "độ lớn 0,5–2 lần; quán tính trong dải; trải khắp dải", f"npl_rieng từ {min(x['npl_rieng'] for x in q):.2f} tới {max(x['npl_rieng'] for x in q):.2f}", q[7] == H7.tham_so(7) and all(v[0] <= x[k] <= v[1] for x in q for k, v in H7.DAI.items()) and all(.5 <= x[k] / G.MAC[k] <= 2 for x in q for k in ("npl_rieng", "npl_vung", "npl_nam", "nn_rieng", "nn_vung", "nn_nam")) and max(x["npl_rieng"] for x in q) / min(x["npl_rieng"] for x in q) > 3.5)
    z = H7.D80([1, 2, 3, 4], [.2, .15, .7, .9]); ket("D nhỏ nhất có công suất 80%: nối thẳng trên lưới, ép không giảm; ngoài lưới thì không có số", "3,5; None", (z, H7.D80([1, 2], [.2, .5])), abs(z - 3.5) < 1e-12 and H7.D80([1, 2], [.2, .5]) is None)
    c = lambda lo, hi, b="bản chính", tin=True: D7.cho_phan(dict(lo=lo, hi=hi, tin=tin), b)[0]; r = [c(-1., 2.), c(.1, 2.), c(-3., -.2), c(None, None), c(0., 2.), c(.1, 2., "nút chia đều theo năm"), c(.1, 2., tin=False)]; ket("Phần đóng góp nằm ở đâu: khoảng D1 chứa 0; không chứa (hai phía); chưa kiểm được; đúng mép 0; bản chạy thêm; p chưa đủ tin cậy", "phụ lục, chính, chính, phụ lục, phụ lục, phụ lục, phụ lục", r, r == ["phụ lục", "chính", "chính", "phụ lục", "phụ lục", "phụ lục", "phụ lục"])
    d_ = [L.doc_so_goc(*z).split(":")[0] for z in ((.01, -.03, .05, .12), (-.02, -.06, .02, .12), (.07, -.01, .15, .12), (.10, .02, .18, .12), (.05, .02, .08, .12), (-.10, -.15, -.05, .12), (.3, .2, .4, .12), (.02, -.02, .06, -.12), (-.02, -.06, .02, -.12))]
    m_ = ["mất", "khoảng chứa 0, không chứa số gốc, hệ số đã sang phía bên kia số 0", "khoảng chứa cả 0 lẫn số gốc", "còn", "còn cùng dấu, nhỏ hơn số gốc", "đổi dấu", "còn cùng dấu, lớn hơn số gốc", "khoảng chứa 0, không chứa số gốc, hệ số đã sang phía bên kia số 0", "mất"]; ket("Câu đọc so với số gốc: hệ số đã sang phía bên kia số 0 thì không gọi là mất, kể cả khi khoảng chứa 0; số gốc âm thì đối xứng", "chín câu đúng quy tắc", d_, d_ == m_)
    # giải tác động cho V6
    r_ = np.random.default_rng(1); M = np.zeros((3, 22)); M[0, :6], M[1, :6], M[2, :6] = [4.65, 4.69, 4.65, 4.73, 4.65, 4.67], [3.81, 4.94, 3.82, 4.92, 3.81, 4.92], [.1, -.3, 0, 0, .1, -.3]; s = {t: np.array(H7.giai_he(M, t)) @ M[:, :6] for t in D7.BA_PHEP}; s3 = {t: np.array(H7.giai_he(M, t, 3.0)) @ M[:, :6] @ H7.HIEU[t] for t in D7.BA_PHEP}
    ket("Giải a, b: hiệu bằng 0 và mức chung 5 bp; hoặc hiệu bằng 3 bp", "D0: 5 và 5; D1: 5 và 5; |D0 − D1| dưới 0,1; ba hiệu bằng 3 (sai số của hiệu thứ ba dưới 0,1)", f"{s['D0'][:2].round(6)}, {s['D1'][2:4].round(6)}, {s['D0 − D1'] @ H7.HIEU['D0 − D1']:.4f}; {[round(float(v), 4) for v in s3.values()]}", lech(s["D0"][:2], 5) < 1e-9 and lech(s["D1"][2:4], 5) < 1e-9 and abs(s["D0 − D1"] @ H7.HIEU["D0 − D1"]) < .1 and lech(list(s3.values()), 3) < .1)


def thu_gom_hc():
    """Phần gom của 7a_hieu_chuan.py, với kết quả từng bộ dựng tay: cách đã chọn phải đạt lại trên bộ mới; khoảng nào phủ ngoài mốc thì không được in (SUA_DOI.md 2c, V6). Rồi câu chữ mà bước 7 viết ra từ các kết quả đó."""
    n = 1000; hai = ("nn", "nh"); cu = {k: getattr(H7, k) for k in ("doc_khoi", "gom_nhay", "ghi", "kiem_tach_roi")}; tm = H7.thu_muc(); D = D7.BA_PHEP; ts = lambda k: [0.01] * k + [0.5] * (n - k)
    # số bộ báo nhầm trên 1.000: [hiệu][cách] ở lượt chọn; lượt đo lại; công suất ở tám điểm lưới
    ca = H7.CACH; chon = {"D0": dict(i=50, ii2=60, ii3=60, ii1=90), "D1": dict(i=90, ii2=90, ii3=60, ii1=90), "D0 − D1": dict(i=90, ii2=20, ii3=20, ii1=50)}; lai = {"D0": dict(i=50, ii2=100, ii3=50), "D1": dict(i=50, ii2=50, ii3=70), "D0 − D1": dict(i=50, ii2=50, ii3=50)}; suc = dict(i=[0, 0, 0, 0, 0, 1, 1, 1], ii2=[0, 0, 1, 1, 1, 1, 1, 1], ii3=[0, 0, 1, 1, 1, 1, 1, 1])
    phu = {("nn", "D1"): 950, ("nh", "D1"): 900, ("nn", "D0"): 950, ("nh", "D0"): 950}; phu_phan = dict(nhiet=950, gan=500, thoi_gian=925, kiem_soat=976)
    kh = lambda i, k, that: (that - 1, that + 1) if i < k else (that + 1, that + 2); g = dict(he={}, lech={}, sai_so_lech={}, so_bo_giai=200, so_bo_kiem=100, D_sao=dict(nn=.3, nh=.4), phan={l: dict(nhiet=1., gan=2., thoi_gian=-3., kiem_soat=.5) for l in hai})
    ch = dict(so_bo=n, bao_nham={l: {t: {c: {"0": chon[t][c], "5": chon[t][c]} for c in (*ca, "ii1")} for t in D} for l in hai}, sai_so={l: {t: [1., 1.5, 2.] for t in D} for l in hai}, nguong={l: {t: {c: .05 for c in ca} for t in D} for l in hai}, quan_tinh={l: dict(v0=.6, j0=.5) for l in hai})
    def mot(i, l, s):
        o = {}
        for t in D7.KIEM:
            goc = "D0" if t == "D★" else t; that = g["D_sao"][l] if t == "D★" and s == "5" else 0.; k = 950 if s == "0" else phu.get((l, goc), 950); o[t] = {}
            for c in ca: o[t][f"p_{c}"] = ts(lai[goc][c])[i]; o[t][f"lo_{c}"], o[t][f"hi_{c}"] = kh(i, k, that)
        return o
    def mot_phan(i, l, s):                                                     # khoảng của khối 2 năm luôn phủ 95%; khoảng của khối 3 năm (khối được chọn cho D1) phủ theo phu_phan
        o = []
        for y in L.YEU_TO: v = 0. if s == "0" else g["phan"][l][y]; o.append(dict(zip(("lo_ii2", "hi_ii2", "lo_ii3", "hi_ii3"), (*kh(i, 950, v), *kh(i, phu_phan[y], v)))))
        return o
    rm = [{l: {"0": mot(i, l, "0"), "5": mot(i, l, "5"), "phan0": mot_phan(i, l, "0"), "phan5": mot_phan(i, l, "5")} for l in hai} for i in range(n)]; rl = [{l: {t: [{f"p_{c}": .01 if suc[c][j] else .5 for c in ca} for j in range(8)] for t in D} for l in hai} for _ in range(20)]
    try:
        for t, x in (("giai", g), ("chon", ch)): (tm / f"viec_{t}.json").write_text(json.dumps(x), encoding="utf-8")
        H7.kiem_tach_roi = lambda: dict(cam_doc=True, trung=True); H7.doc_khoi, H7.ghi = lambda v: dict(luc=rl, moi=rm)[v], lambda *_: None; H7.gom_nhay = lambda: {r: {l: {k: dict(tb=v) for k in ("v0", "j0")} for l in hai} for r, v in (("0.5", .4), ("0.85", .8))}; h = H7.tong()
    finally:
        for k, v in cu.items(): setattr(H7, k, v)
        for t in ("giai", "chon"): (tm / f"viec_{t}.json").unlink(missing_ok=True)
    q = h["kiem"]; ket("Gom hiệu chuẩn, D0: mọi cách đạt; khối ngắn nhất là 2 năm và nhạy hơn (i) nên được chọn, nhưng trên bộ mới báo nhầm 10%", "giữ ii2, đánh dấu chưa đủ tin cậy; nêu 'bộ mới'; không đổi sang cách khác", (q["D0"]["cach"], q["D0"]["dat"], q["D0"]["dat_luc_chon"]), (q["D0"]["cach"], q["D0"]["dat"], q["D0"]["dat_luc_chon"]) == ("ii2", False, True) and "trên bộ mới" in q["D0"]["ly_do"])
    ket("Gom hiệu chuẩn, D1: chỉ khối 3 năm đạt và đạt lại. D0 − D1: (i) báo nhầm 9%, hai khối 2%", "ii3, đạt; ii3, chưa đủ tin cậy; khoảng của phần đóng góp dùng khối 3 năm", (q["D1"]["cach"], q["D1"]["dat"], q["D0 − D1"]["cach"], q["D0 − D1"]["dat"], h["khoi_phan"]), q["D1"]["cach"] == h["khoi_phan"] == "ii3" and q["D1"]["dat"] is True and q["D0 − D1"]["cach"] == "ii3" and q["D0 − D1"]["dat"] is False and "không cách nào" in q["D0 − D1"]["ly_do"])
    z = h["khoang"]; r = {(l, t): z[l][t]["in_khoang"] for l in hai for t in D7.KIEM}; ket("Khoảng được in: D1 phủ 95% ở loại nợ này; ở loại kia 95% khi hai tác động bằng 0 nhưng 90% khi bằng 5 bp; mọi khoảng khác phủ 95%", "mọi khoảng trừ D1 của nh", [k for k, v in r.items() if not v], [k for k, v in r.items() if not v] == [("nh", "D1")]); f = {y: h["phan"]["nn"][y]["in_khoang"] for y in L.YEU_TO}; ket("Khoảng của phần đóng góp: độ phủ 95%; 50%; đúng mép 92,5%; 97,6%", "in; không; in; không", f, list(f.values()) == [True, False, True, False])
    ket("D nhỏ nhất bắt được 80%: công suất từ 0 lên 1 giữa hai điểm lưới 2 và 2,5 lần sai số, bắt đầu từ 6% ở D = 0", f"2 + 0,5 × (0,8 − 0,06)/0,94 = {2 + .37 / .94:.4f} lần sai số; × 1,5 bp", f"{q['D1']['nn']['ii3']['D80_se']:.4f}; {q['D1']['nn']['ii3']['D80']:.4f} bp", abs(q["D1"]["nn"]["ii3"]["D80_se"] - (2 + .37 / .94)) < 1e-9 and abs(q["D1"]["nn"]["ii3"]["D80"] - 1.5 * (2 + .37 / .94)) < 1e-9)
    # bước 7 viết gì
    a = dict(D=2., se=1.8, p_i=.01, p_ii1=.04, p_ii2=.01, p_ii3=.3, lo_i=.5, hi_i=3.5, lo_ii2=1., hi_ii2=3., lo_ii3=-1., hi_ii3=5.); m1, m2, m3, m4, m5 = (D7.doc_mot_hieu(t, l, x, h) for t, l, x in (("D1", "nn", a), ("D1", "nh", {**a, "p_ii3": .02, "se": 9.}), ("D0", "nn", a), ("D★", "nn", a), ("D0 − D1", "nn", {**a, "p_ii3": .02})))
    ket("Câu viết khi D1 không khác 0 rõ: dùng p và khoảng của đúng cách được chọn, có 'chưa thấy', có 'chỉ bắt được hiệu từ … bp trở lên', có 'không có nghĩa là hai bài giống nhau'", "p = 0,3; khoảng [−1; 5]", f"p = {m1['p']}; [{m1['lo']}; {m1['hi']}]", m1["p"] == .3 and (m1["lo"], m1["hi"]) == (-1., 5.) and all(t in m1["doc"] for t in ("chưa thấy", "chỉ bắt được hiệu từ 4,3 bp trở lên", "Không có nghĩa là hai bài giống nhau")))
    ket("Đổi độ dài khối mà kết luận ở mức 5% đổi thì câu chữ phải nói ra; sai số thật ngoài dải đã thử thì có cảnh báo", "ĐỔI với p 0,040; 0,010; 0,300; không đổi ở trường hợp sau; cảnh báo chỉ khi sai số 9 bp", "", "mức 5% ĐỔI (1 năm: p = 0,040, 2 năm: p = 0,010, 3 năm: p = 0,300)" in m1["doc"] and "không đổi" in m2["doc"] and "nằm ngoài dải" in m2["doc"] and "nằm ngoài dải" not in m1["doc"])
    ket("Khoảng phủ ngoài mốc thì vẫn in p, không in khoảng; D★ dùng cách và khoảng của D0, không có p", "p = 0,02 và không khoảng; ii2, khoảng [1; 3], không p", (m2["p"], m2["lo"], m4["cach"], m4["p"], m4["lo"], m4["hi"]), m2["p"] == .02 and m2["lo"] is None and "độ phủ" in m2["doc"] and (m4["cach"], m4["p"], m4["lo"], m4["hi"]) == ("ii2", None, 1., 3.))
    khong = ("cho kết quả khác nhau", "khác 0:", "có nghĩa là", "bắt được"); ket("Cách kiểm báo nhầm ra ngoài mốc: vẫn in p, kèm tỷ lệ báo nhầm đo trên bộ mới và câu cảnh báo; không câu nào khẳng định, kể cả khi p ≤ 0,05", "p = 0,010 và 0,020; 'KHÔNG KẾT LUẬN'; báo nhầm 10,0% và 5,0%", (m3["p"], m5["p"], m3["tin"], m5["tin"], m1["tin"]), (m3["p"], m5["p"], m3["tin"], m5["tin"], m1["tin"]) == (.01, .02, False, False, True) and all(x["doc"].startswith("KHÔNG KẾT LUẬN") and D7.CAU_YEU in x["doc"] and not any(k in x["doc"] for k in khong) for x in (m3, m5)) and "báo nhầm 10,0% khi hai tác động cùng bằng 0 và 10,0%" in m3["doc"] and "báo nhầm 5,0%" in m5["doc"]); ket("Cách kiểm đạt mốc thì p cũng đi kèm tỷ lệ báo nhầm, không có câu cảnh báo", "báo nhầm 7,0%", "", "báo nhầm 7,0%" in m1["doc"] and "chưa đủ tin cậy" not in m1["doc"])
    e_ = D7.doc_mot_hieu("D1", "nn", a, None); ket("Chưa có hiệu chuẩn: không p, không khoảng", "chưa kiểm được", e_["cach"], e_["cach"] == "chưa kiểm được" and all(e_[k] is None for k in ("p", "lo", "hi")))
    w = D7.doc_quan_tinh(dict(v0=.9, j0=.45), "nn", h); ket("Quán tính phần dư: 0,90 cao hơn mức của thiết lập 0,85 (0,80); 0,45 gần thiết lập 0,5 nhất (0,40)", "có cảnh báo; không cảnh báo, gần 0,5", (bool(w["v0"]["canh_bao"]), bool(w["j0"]["canh_bao"]), w["j0"]["gan_thiet_lap"]), bool(w["v0"]["canh_bao"]) and not w["j0"]["canh_bao"] and w["j0"]["gan_thiet_lap"] == .5)
    h2 = json.loads(json.dumps(h)); h2["quan_tinh"]["0.7"]["nn"]["v0"]["tb"] = .2; w = D7.doc_quan_tinh(dict(v0=.5, j0=.45), "nn", h2); h3 = json.loads(json.dumps(h)); h3["kiem"]["D1"]["nn"]["ii3"]["D80_se"] = None; x = D7.doc_mot_hieu("D1", "nn", a, h3)["doc"]; ket("Ba mức quán tính trên dữ liệu giả không tăng dần thì không xếp gần mức nào; công suất không tới 80% trong lưới thì nói mức lớn nhất đã thử", "None, không cảnh báo; 'chưa bắt được cả hiệu 12,6 bp'", (w["v0"]["gan_thiet_lap"], w["v0"]["canh_bao"]), w["v0"]["gan_thiet_lap"] is None and not w["v0"]["canh_bao"] and w["j0"]["gan_thiet_lap"] == .5 and "chưa bắt được cả hiệu 12,6 bp" in x)


# ================================================================== 3. chạy các bước trên bảng giả
def chay(*lenh, mt=None):
    r = subprocess.run([sys.executable, "-B", str(O / lenh[0]), *lenh[1:]], capture_output=True, text=True, env={**os.environ, **(mt or {})}); return r.returncode, r.stdout + "\n".join(l for l in r.stderr.splitlines() if "sysctl" not in l)


def thu_dau_vao():
    """Đường dẫn và bảng đầu vào: chạy tiếp với đầu vào khác thì dừng; bảng đổi số thì dừng; chạy tay một tệp code mà không đặt đường dẫn thì dừng; không nhận số ngân hàng 2025."""
    import shutil
    g, k = NHAP / "dv", NHAP / "dv_khac"; [shutil.rmtree(x, ignore_errors=True) for x in (g, k)]; m = {"R15_TAM": str(g / "tam"), "R15_RA": str(g / "ra"), "R15_R": "19"}; r = [chay(*t, mt=m) for t in (("gia_bang.py", "tao", "--n_nh", "900", "--C", "200"), ("4_dung_VW.py",), ("5_dung_JIO.py",))]; ket("Bảng giả nhỏ, bước 4 và 5 chạy hết", "mã 0", [x[0] for x in r], [x[0] for x in r] == [0, 0, 0])
    shutil.copytree(g / "tam", k / "tam"); mk = {**m, "R15_TAM": str(k / "tam")}; r = [chay("4_dung_VW.py", mt=mk), chay("6_trao_nam.py", "vw", mt=mk), chay("7a_hieu_chuan.py", "tat_ca", "1", mt={**m, "R15_THO": str(NHAP / "tho_khac"), "R15_HC_CO": "150,700", "R15_HC_BO": "giai=10,chon=10,luc=10,moi=10,nhay=10"}), chay("loi.py", "khoa_dau_vao", mt=mk), chay("loi.py", "khoa_dau_vao", mt=m)]; ket("Chạy tiếp trong cùng thư mục kết quả nhưng đổi R15_TAM (bước 4, 6, và lệnh khoá ở đầu chay.sh) hoặc R15_THO (7a); đường dẫn cũ thì khoá cho qua", "bốn lần đổi đều dừng với mã 1, nói đường dẫn nào đã đổi; lần cuối mã 0", [x[0] for x in r], [x[0] for x in r] == [1] * 4 + [0] and "TAM: lần trước" in r[0][1] and "TAM: lần trước" in r[1][1] and "THO: lần trước" in r[2][1])
    e = {x: y for x, y in os.environ.items() if not x.startswith("R15_")}; ra = {}
    for t in ("4_dung_VW.py", "5_dung_JIO.py", "6_trao_nam.py", "7_duong_di.py", "7a_hieu_chuan.py", "gia_bang.py", "0_kiem_tep.py", "1_ngan_hang.py", "2_nhiet.py", "3_trong_so.py"): x = subprocess.run([sys.executable, "-B", str(O / t), *(["tao"] if t == "gia_bang.py" else [])], capture_output=True, text=True, env=e); ra[t[:2].strip("_")] = (x.returncode, "DỪNG" in x.stdout + x.stderr)
    ket("Chạy tay từng tệp code khi không đặt đường dẫn nào", "tệp nào cũng dừng, không trỏ tới dữ liệu thật", ra, all(a != 0 and b for a, b in ra.values()) and len(ra) == 10)
    t = pd.read_csv(g / "ra/muc_tai_lap.csv"); ket("Bảng so với số gốc có cột nguồn của số gốc và câu đọc; dữ liệu thật thì ghi 'máy chép, chưa kiểm'", "đủ; đúng chữ", t.nguon_so_goc.unique().tolist(), t.doc.notna().all() and set(t.nguon_so_goc) == {"đích giả"} and L.NGUON_SO_GOC == "máy chép, chưa kiểm")
    for ten, bang, cot, b6 in (("vw_nam", "VW", "lai", "vw"), ("nhiet_nam", "JIO", "gdd_m12", "jio")):
        f = g / f"tam/{ten}.parquet"; cu = f.read_bytes(); v = pd.read_parquet(f); v.assign(**{cot: v[cot] * 1.01}).to_parquet(f, index=False); r = [chay("6_trao_nam.py", b6, mt=m), chay("7_duong_di.py", mt=m)]; f.write_bytes(cu); ket(f"Bảng {ten} đổi SỐ mà khoá không đổi sau khi đã chốt cách hiểu của {bang}: bước 6 và 7", f"đều dừng với mã {L.DUNG_CONG}", [x[0] for x in r], [x[0] for x in r] == [L.DUNG_CONG] * 2)
    f = g / "tam/vw_nam.parquet"; v = pd.read_parquet(f); pd.concat([v, v.iloc[:1].assign(nam=2025)]).to_parquet(f, index=False); r = chay("4_dung_VW.py", mt=m); ket("Bảng ngân hàng có một dòng năm 2025", "dừng với mã 1", r[0], r[0] == 1 and "số ngân hàng năm 2025" in r[1])


def thu_buoc():
    e = lambda t, **k: {"R15_TAM": str(NHAP / t / "tam"), "R15_RA": str(NHAP / t / "ra"), "R15_R": "99", **k}; doc = lambda t, f: json.loads((NHAP / t / "ra" / f).read_text(encoding="utf-8")); m = e("buoc", R15_HC_CO="150,700", R15_HC_BO="giai=20,chon=20,luc=10,moi=20,nhay=10"); an = dict(tre="nam_truoc", nn="bon")
    k, s = chay("gia_bang.py", "tao", "--cach_JIO", json.dumps(an), mt=m); r4, s4 = chay("4_dung_VW.py", mt=m); r5, s5 = chay("5_dung_JIO.py", mt=m); ket("Bước 4 và 5 chạy hết trên bảng giả", "mã thoát 0", (k, r4, r5), (k, r4, r5) == (0, 0, 0))
    if (k, r4, r5) != (0, 0, 0): print(s[-1500:], s4[-3000:], s5[-3000:]); return
    g = json.loads((NHAP / "buoc/tam/dich_gia.json").read_text()); hs = pd.read_csv(NHAP / "buoc/ra/he_so.csv"); a = hs[(hs.bai == "VW") & hs.ban_chinh.astype(bool)]; z = [abs(x.he_so - g["VW"][x.hoi_quy][x.bien][0]) / g["VW"][x.hoi_quy][x.bien][1] for x in a.itertuples()] + [abs(x.se / g["VW"][x.hoi_quy][x.bien][1] - 1) for x in a.itertuples()]; ket("Bước 4 so với code viết riêng trong gia_bang.py: mọi hệ số và sai số của hai cột", "lệch dưới 1e-6 sai số chuẩn", f"{max(z):.1e} trên {len(a)} hệ số", max(z) < 1e-6 and len(a) == 19)
    b = hs[(hs.bai == "JIO") & hs.ban_chinh.astype(bool) & (hs.bien == "+1°C") & hs.goc.notna()]; z = [abs(x.he_so - g["JIO"]["hoi_quy"][x.hoi_quy][0]) / g["JIO"]["hoi_quy"][x.hoi_quy][1] for x in b.itertuples()] + [abs(x.se / g["JIO"]["hoi_quy"][x.hoi_quy][1] - 1) for x in b.itertuples()]; ket("Bước 5 so với code viết riêng: tác động +1°C và sai số hai chiều của chín hồi quy", "lệch dưới 1e-6 sai số chuẩn", f"{max(z):.1e} trên {len(b)} hồi quy", max(z) < 1e-6 and len(b) == 9)
    k5 = doc("buoc", "muc_JIO.json"); ch = pd.read_csv(NHAP / "buoc/ra/CACH_HIEU.csv"); ket("Bước 5 tìm ra cách hiểu đã giấu chỉ bằng số dòng và thống kê mô tả; mỗi bài thử nhiều nhất 12 cách; cách bị loại cũng được ghi, hệ số ghi 'chưa mở'", str(an), f"{ {x: k5['cach'][x] for x in an} }; {ch.groupby('bai').size().to_dict()} cách", all(k5["cach"][x] == v for x, v in an.items()) and ch.groupby("bai").size().max() <= 12 and (ch[(ch.bai == "JIO") & ~ch.qua_muc_A.astype(bool)].tac_dong_tre12 == "chưa mở").all())
    ket("Nhật ký: bảng mẫu, dòng ĐÃ CHỐT và bảng kiểm rò rỉ đứng trước mọi hệ số nóng", "đúng thứ tự ở cả hai bài", "", all(0 < s.find("ĐÃ CHỐT") < s.find(t) and s.find("BẢNG MẪU") < s.find(t) and 0 < s.find("KIỂM RÒ RỈ") < s.find(t) for s, t in ((s4, "BẢNG 4 DỰNG LẠI"), (s5, "TÁC ĐỘNG +1°C DỰNG LẠI")))); x = hs[(hs.bai == "JIO") & (hs.bien == "+1°C") & hs.ban_chinh.astype(bool)]; ket("Hai đặc tả trên 2002–2019 được tính sau cùng, không có nhãn", "tre1_0219, tre12_0219", x.hoi_quy.tolist()[-2:], x.hoi_quy.tolist()[-2:] == ["tre1_0219", "tre12_0219"] and x.goc.isna().tolist()[-2:] == [True, True])
    # nhãn không chặn: đích cố ý sai
    import shutil
    lk = e("lech"); shutil.copytree(NHAP / "buoc/tam", NHAP / "lech/tam", dirs_exist_ok=True); g2 = json.loads(json.dumps(g)); g2["VW"]["npl"][0] *= 1.3; g2["JIO"]["hoi_quy"] = {t: [-v[0], v[1], v[2] * 1.3, v[3]] for t, v in g2["JIO"]["hoi_quy"].items()}; g2["JIO"]["n"] = int(g["JIO"]["n"] * 1.3); (NHAP / "lech/tam/dich_gia.json").write_text(json.dumps(g2)); r = [chay(t, mt=lk) for t in ("4_dung_VW.py", "5_dung_JIO.py", "6_trao_nam.py", "7_duong_di.py")]; ch = pd.read_csv(NHAP / "lech/ra/CACH_HIEU.csv"); mo_ = (ch.muc != "không qua A, không mở").groupby(ch.bai).sum().to_dict()
    ket("Không cách nào đạt mức A và hệ số trái dấu: bước 4, 5, 6, 7 vẫn chạy hết; nhãn D; mỗi bài chỉ mở đúng một cách", "mã thoát 0 cả bốn; D và D; 1 và 1", f"{[x[0] for x in r]}; {doc('lech', 'muc_VW.json')['muc']}, {doc('lech', 'muc_JIO.json')['muc']}; {mo_}", [x[0] for x in r] == [0] * 4 and doc("lech", "muc_VW.json")["muc"] == doc("lech", "muc_JIO.json")["muc"] == "D" and mo_ == {"VW": 1, "JIO": 1})
    if r[3][0] == 0: j = doc("lech", "duong_di.json"); van = " ".join(x[1] for x in r).lower(); ket("Nhãn dưới B hoặc trái dấu: phần so sánh mang tên đã định, không có câu nào nói bài gốc sai hay 'chủ yếu vì'", L.TEN_DAC_TA, j["ten_so_sanh"], j["ten_so_sanh"] == L.TEN_DAC_TA and "bài gốc sai" not in van and "chủ yếu vì" not in van and "định trước" not in van)
    else: print(r[3][1][-3000:])
    # bảng trong tam/ đổi sau khi chốt
    v = pd.read_parquet(NHAP / "lech/tam/vw_nam.parquet"); v[v.cert != v.cert.iloc[0]].to_parquet(NHAP / "lech/tam/vw_nam.parquet"); r = chay("7_duong_di.py", mt=lk); ket("Bảng trong tam/ đổi sau khi đã chốt cách hiểu", f"dừng với mã {L.DUNG_CONG}, bảo chạy lại bước 4 và 5", r[0], r[0] == L.DUNG_CONG and "chạy lại bước 4 và 5" in r[1])
    v = pd.read_parquet(NHAP / "buoc/tam/jio_nam.parquet"); pd.concat([v, v.iloc[:3]]).to_parquet(NHAP / "lech/tam/jio_nam.parquet"); r = chay("5_dung_JIO.py", mt=lk); (NHAP / "lech/tam/jio_nam.parquet").unlink(); r2 = chay("5_dung_JIO.py", mt=lk); ket("Bảng có ba dòng trùng khoá; bảng bị thiếu", "đều dừng với mã 1, nói rõ bảng nào", f"{r[0]}, {r2[0]}", r[0] == r2[0] == 1 and "3 dòng trùng khoá" in r[1] and "thiếu bảng" in r2[1])
    # bước 6
    r6, s6 = chay("6_trao_nam.py", mt=m); t6 = pd.read_csv(NHAP / "buoc/ra/trao_nam.csv") if r6 == 0 else pd.DataFrame(); ket("Bước 6: đủ mọi hồi quy của hai bài, có hiệu hai giai đoạn của Bảng 8, có nhánh đối chiếu và đoạn năm liền", "mã 0; 'gd1 − gd2' có 4 bản nút; cột p_trao, p_trao_cu, p_doan", f"mã {r6}, {len(t6)} dòng", r6 == 0 and (t6.hoi_quy == "gd1 − gd2").sum() == 4 and {"p_trao", "p_trao_cu", "p_doan"} <= set(t6.columns) and set(JIO.HOI_QUY) | {"cot1", "cot2"} <= set(t6.hoi_quy))
    if r6 == 0:
        os.environ |= {k_: v_ for k_, v_ in m.items() if k_ in ("R15_TAM", "R15_RA")}; mo = B6.mo_bai("JIO", lambda *_: None); mot, HQ, cap = B6.chuan_bi_jio(mo); M = mo["M"]; f = L.hoan_vi(1, range(1990, 2020))[0]; o = np.array(mot([lambda t, l=l: f[t] - l for l in (0, 1, 2)], None)); lm = []
        for j, h in enumerate(HQ):
            if h["ten"] not in ("tre12", "gd1", "nam_t"): continue
            mm = h["m"].copy(); 
            for l in (0, 1, 2): mm[[f"{c}{l}" for c in ("edd", "gdd", "mua", "mua2", "edd_p1", "gdd_p1")]] = M["gan"][l].cot(M["bd"], ["edd", "gdd", "mua", "mua2", "edd_p1", "gdd_p1"], lambda t: f[t] - l)[h["i"]]
            be = JIO.ten_bien(h["ten"]); X = mm[be].to_numpy(); s = X.std(0); nut = dict(phan_vi=L.nut_ns, deu=lambda x: L.nut_ns(x, "deu")); 
            if "giữ nút" in h["nut"]: continue
            Z = np.column_stack([X / s, L.ns(mm.nam, L.nut_ns(mm.nam, "phan_vi" if "phân vị" in h["nut"] else "deu"))]); gm = Z - pd.DataFrame(Z).groupby(mm.cert.to_numpy()).transform("mean").to_numpy(); y = (mm.y - mm.groupby("cert").y.transform("mean")).to_numpy(); bb = ols(y, gm)[0][:len(be)] / s; tg = JIO.muc_tang(mm, h["ten"]); lm.append(abs(o[6 * j] - sum(tg.get(c, 0) * v for c, v in zip(be, bb))))
        ket("Bước 6, một lượt tráo của JIO: so với dựng lại thời tiết, mức tăng và hồi quy từ đầu", "lệch dưới 1e-6 bp", f"{max(lm):.1e} trên {len(lm)} hồi quy", max(lm) < 1e-6)
        # lượt 0, 7, 98 mà bước 6 đã ghi: đúng quy tắc năm nào dùng bản đồ nào
        z = np.load(NHAP / "buoc/ra/trao_nam_JIO.npz")["trao"]; f, f1, f2 = L.hoan_vi(99, range(1990, 2020)), L.hoan_vi(99, range(1990, 2005), nhanh=1), L.hoan_vi(99, range(2005, 2020), nhanh=2); lm = max(lech(z[i], mot([lambda t, l=l: f[i][t] - l for l in (0, 1, 2)], [lambda t, l=l: (f1[i][t] if t <= 2004 else f2[i][t]) - l for l in (0, 1, 2)])) for i in (0, 7, 98))
        ket("Bước 6, JIO: ba lượt tráo đã ghi dùng đúng bản đồ π(t) − l cho trễ l, hai giai đoạn tráo riêng", "lệch dưới 1e-9", f"{lm:.1e}", lm < 1e-9)
        z = np.load(NHAP / "buoc/ra/trao_nam_VW.npz")["trao"]; mo = B6.mo_bai("VW", lambda *_: None); mm, f = mo["M"]["m"], L.hoan_vi(99, range(2001, 2021)); nh = mo["M"]["nhiet"].set_index(["fips", "nam"]).ngay30; lm = 0
        for i in (0, 98):
            x = nh.reindex(pd.MultiIndex.from_arrays([mm.fips, [f[i][t - 1] for t in mm.nam]])).to_numpy(float); lm = max(lm, *(abs(z[i, 2 * (c - 1)] - L.hoi_quy(mo["ve"], mm, mm.npl.to_numpy(), np.column_stack([x, mm[VW.KIEM_SOAT + ([mo["M"]["lp"]] if c == 1 else [])]]), ["nong"] + VW.KIEM_SOAT + (["lam_phat"] if c == 1 else []), nam_fe=c == 2).b[0]) for c in (1, 2)))
        ket("Bước 6, VW: lượt tráo đã ghi dùng số ngày nóng của năm π(t−1) ở hạt trụ sở, biến kiểm soát giữ nguyên", "lệch dưới 1e-10 ở cả hai cột", f"{lm:.1e}", lm < 1e-10); os.environ |= {"R15_TAM": str(NHAP / "tam"), "R15_RA": str(NHAP / "ra")}
        t0 = time.time(); r = chay("6_trao_nam.py", mt=m); t1 = time.time() - t0; cu = t6.to_csv(); x = sorted((NHAP / "buoc/ra/tam_trao").glob("JIO_trao_0*.npy"))[0]; x.unlink(); r2 = chay("6_trao_nam.py", mt=m); ket("Bước 6 chạy lại: dùng khối đã có; mất một khối thì tính lại khối đó, ra đúng bảng cũ", "ba bảng giống nhau", f"chạy lại mất {t1:.0f} giây", r[0] == r2[0] == 0 and pd.read_csv(NHAP / "buoc/ra/trao_nam.csv").round(9).equals(t6.round(9)))
    # một hạt–năm thiếu số nhiệt
    os.environ |= {k_: v_ for k_, v_ in m.items() if k_ in ("R15_TAM", "R15_RA")}; mo = B6.mo_bai("JIO", lambda *_: None); M = mo["M"]; j = int(np.argmax(np.asarray((M["gan"][1].W > 0).sum(0)).ravel())); M["bd"].M[j, 5] = np.nan; tin = []; mot, HQ, _ = B6.chuan_bi_jio(mo, tin.append); o = np.array([mot([lambda t, l=l, f=f: f[t] - l for l in (0, 1, 2)], None) for f in L.hoan_vi(8, range(1990, 2020))]); co_hat = sum(len(h["m"]) for h in HQ); os.environ |= {"R15_TAM": str(NHAP / "tam"), "R15_RA": str(NHAP / "ra")}
    ket("Bước 6 khi một hạt thiếu số nhiệt ở một năm: bỏ các dòng có hạt đó khỏi cả số thật lẫn mọi lượt tráo, in số dòng mất", "không có ô trống trong kết quả; có dòng thông báo", tin[0].strip()[:80] if tin else "không thấy thông báo", np.isfinite(o).all() and len(tin) == 1 and co_hat > 0)
    # hiệu chuẩn và bước 7
    r7, s7 = chay("7_duong_di.py", mt=m); d = pd.read_csv(NHAP / "buoc/ra/duong_di.csv"); ket("Bước 7 khi chưa có hiệu chuẩn: in D, không in p, không in khoảng", "mọi p và khoảng để trống", f"mã {r7}", r7 == 0 and d.p.isna().all() and d.lo.isna().all() and "chưa kiểm được" in s7)
    ra_, sa = chay("7a_hieu_chuan.py", "tat_ca", str(TT), mt=m); ket("7a chạy hết ở cỡ rất nhỏ", "mã thoát 0, ghi đánh dấu chưa đủ số bộ", f"mã {ra_}", ra_ == 0 and doc("buoc", "hieu_chuan/D_hieu_chuan.json")["du_so_bo"] is False)
    if ra_: print(sa[-3000:]); return
    h1 = doc("buoc", "hieu_chuan/D_hieu_chuan.json"); kh = sorted((NHAP / "buoc/ra/hieu_chuan/bo").glob("*.json")); [x.unlink() for x in kh[::3]]; t0 = time.time(); r2, _ = chay("7a_hieu_chuan.py", "tat_ca", str(TT), mt=m); h2 = doc("buoc", "hieu_chuan/D_hieu_chuan.json"); h1.pop("gio"); h2.pop("gio"); ket("7a đứt giữa chừng (xoá một phần ba số khối) rồi chạy tiếp", "ra đúng kết quả cũ", f"tính lại {len(kh[::3])}/{len(kh)} khối", r2 == 0 and h1 == h2)
    ket("Hạt giống của năm việc hiệu chuẩn không chồng nhau; bộ dùng để chọn khác bộ dùng để đo lại", "các dải rời nhau", H7.GOC, all(b - a > max(H7.BO_THAT.values()) * 1 for a, b in zip(sorted(H7.GOC.values()), sorted(H7.GOC.values())[1:])))
    # ép kết quả hiệu chuẩn để thử phần in
    p = NHAP / "buoc/ra/hieu_chuan/D_hieu_chuan.json"; goc = p.read_text(encoding="utf-8"); h = json.loads(goc)
    for t in h["kiem"]: h["kiem"][t] |= dict(cach="ii3", dat=True)
    for l in ("nn", "nh"):
        for t in h["khoang"][l]: h["khoang"][l][t] = dict(in_khoang=True, mo_ta="thử")
        for y in h["phan"][l]: h["phan"][l][y]["in_khoang"] = y != "gan"
    p.write_text(json.dumps(h), encoding="utf-8"); r7, s7 = chay("7_duong_di.py", mt=m); d = pd.read_csv(NHAP / "buoc/ra/duong_di.csv"); c = d[(d.ban == "bản chính") & (d.loai_no == "nn")]; hi = c[c.muc == "hiệu"].set_index("ten"); ph = c[c.muc == "phần của V − J"].set_index("ten")
    ket("Bước 7 khi có cách kiểm được chọn: D0, D1, D0 − D1 có p và khoảng; D★ có khoảng, không có p, ở phụ lục; |D0| − |D1| không có p, không có khoảng", "đúng như vậy", hi[["bang", "p", "lo", "hi"]].round(2).to_dict("index"), r7 == 0 and hi.loc[["D0", "D1", "D0 − D1"], ["p", "lo", "hi"]].notna().all().all() and np.isnan(hi.p["D★"]) and pd.notna(hi.lo["D★"]) and hi.bang["D★"] == "phụ lục" and (hi.bang[["D0", "D1", "D0 − D1"]] == "chính").all() and c[c.muc == "mô tả"][["p", "lo", "hi"]].isna().all().all() and len(c[c.muc == "mô tả"]) == 1)
    co0 = hi.lo["D1"] <= 0 <= hi.hi["D1"]; ket("16 hồi quy và phần đóng góp nằm đúng bảng theo khoảng của D1; phần nào không đạt độ phủ thì không in khoảng", f"khoảng D1 {'có' if co0 else 'không'} chứa 0 → {'phụ lục' if co0 else 'chính'}; 'Gán địa bàn' không có khoảng", f"{ph.bang.unique()}; {ph.lo.notna().to_dict()}", set(ph.bang) == set(c[c.muc == "16 hồi quy"].bang) == {"phụ lục" if co0 else "chính"} and np.isnan(ph.lo["Gán địa bàn"]) and pd.notna(ph.lo["Đo nhiệt"]) and len(c[c.muc == "16 hồi quy"]) == 16)
    tr = ph[ph.index.isin(L.TEN_YEU_TO.values())]; ket("Phần trăm chỉ in khi bốn phần cùng dấu", "đúng ở mọi loại nợ và mọi bản", "", all((g.phan_tram.notna().all() if len(set(np.sign(g.bp))) == 1 else g.phan_tram.isna().all()) for _, g in d[(d.muc == "phần của V − J") & d.ten.isin(L.TEN_YEU_TO.values())].groupby(["ban", "loai_no"]))); ket("Có đủ bốn bản: chính, phía VW dùng PRISM, nút chia đều, mức tăng tính trong mẫu; mỗi bản hai loại nợ", "8", d.groupby(["ban", "loai_no"]).ngroups, d.groupby(["ban", "loai_no"]).ngroups == 8); x = pd.read_csv(NHAP / "buoc/ra/duong_di_phu_luc.csv"); ket("Phụ lục có đủ (i), khối 2, 3 năm đem chọn; tráo từng năm và khối 6 năm ghi là chỉ in cạnh, kèm p nhỏ nhất có thể", "5 dòng mỗi hiệu", x.groupby("cach")["dung_de"].first().to_dict(), x.groupby("cach")["dung_de"].first().to_dict() == dict(i="đem chọn", ii1="chỉ in cạnh", ii2="đem chọn", ii3="đem chọn", ii6="chỉ in cạnh") and abs(x[x.cach == "ii6"].p_nho_nhat.iloc[0] - 1 / 6) < 1e-9 and abs(x[x.cach == "ii3"].p_nho_nhat.iloc[0] - 1 / 720) < 1e-12)
    for t in h["kiem"]: h["kiem"][t] |= dict(dat=False, ly_do="thử")
    p.write_text(json.dumps(h), encoding="utf-8"); r7, s7 = chay("7_duong_di.py", mt=m); d2 = pd.read_csv(NHAP / "buoc/ra/duong_di.csv"); u = d2[(d2.muc == "hiệu") & (d2.ten != "D★")]; ket("Bước 7 khi không cách kiểm nào đạt mốc: vẫn chạy hết và in p; mọi dòng ghi chưa đủ tin cậy; 16 hồi quy và phần đóng góp xuống phụ lục", "24 dòng có p và câu cảnh báo", f"{len(u)} dòng; {sorted(set(d2[d2.muc.isin(['16 hồi quy', 'phần của V − J'])].bang))}", r7 == 0 and len(u) == 24 and u.p.notna().all() and (u.du_tin_cay.astype(str) == "False").all() and u.doc.str.contains(D7.CAU_YEU, regex=False).all() and u.doc.str.startswith("KHÔNG KẾT LUẬN").all() and set(d2[d2.muc.isin(["16 hồi quy", "phần của V − J"])].bang) == {"phụ lục"} and np.allclose(u.p, d[(d.muc == "hiệu") & (d.ten != "D★")].p))
    h["ma_code"]["loi.py"] = "khác"; p.write_text(json.dumps(h), encoding="utf-8"); r7, s7 = chay("7_duong_di.py", mt=m); ket("Hiệu chuẩn do bản code khác lập ra", "không dùng, ghi 'chưa kiểm được'", "", r7 == 0 and "do một bản code khác" in s7); p.write_text(goc, encoding="utf-8")
    os.environ |= {"R15_RA": m["R15_RA"], "R15_GIA": "0"}; x = D7.hieu_chuan(lambda *_: None); os.environ |= {"R15_RA": str(NHAP / "ra"), "R15_GIA": "1"}; ket("Hiệu chuẩn chưa đủ 1.000 bộ hoặc chưa đủ cỡ, khi chạy dữ liệu thật", "bị từ chối", x, x is None)


# ================================================================== 4. mô phỏng
def doc_dong(f):
    """Các dòng đọc được của tệp ghi tạm. Dòng bị cắt nửa chừng (máy tắt đúng lúc đang ghi) thì bỏ, bộ đó sẽ được chạy lại."""
    o = []
    for x in f.read_text(encoding="utf-8").splitlines() if f.exists() else ():
        try: o.append(json.loads(x))
        except ValueError: pass
    return o


def mo_phong(k, n):
    """Tiến trình k trong n: chạy mọi tình huống, ghi từng bộ ra tệp."""
    f = NHAP / f"mo_phong_{k}.jsonl"; cu_ = doc_dong(f); da = {tuple(x["khoa"]) for x in cu_}
    if f.exists(): tam_ = f.with_suffix(".tam"); tam_.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in cu_), encoding="utf-8"); tam_.replace(f)          # bỏ dòng ghi dở của lần bị ngắt
    ra = open(f, "a", encoding="utf-8")
    TH = {"phủ, nhiễu độc lập": dict(npl_vung=0.0, npl_nam=0.0, gd1=(0.0,) * 4, gd2=(0.0,) * 4, C=300, n_nh=1500, nhiet=(1986, 2021)), "phủ, có cú sốc vùng": dict(gd1=(0.0,) * 4, gd2=(0.0,) * 4, C=300, n_nh=1500, nhiet=(1986, 2021)),
          "không tác động": dict(**KHONG, C=300, n_nh=1200, nhiet=(1951, 2023)), "xu hướng chung": dict(**KHONG, C=300, n_nh=1200, nhiet=(1951, 2023), no_xu_huong=.3, no_xu_huong_vung=.3),
          "năm đổi chỗ được": dict(**KHONG, C=300, n_nh=1200, nhiet=(1981, 2021), rho=0.0, xu_huong=0.0, quan_tinh=0.0, nn_quan_tinh=0.0, nn_nhip=0.0)}
    for ten, cf in TH.items():
        nen = None
        for i in range(k, SO_BO, n):
            if (ten, i) in da: continue
            nen = nen or G.Nen(hat_giong=21, **cf); r = dict(khoa=(ten, i))
            if ten.startswith("phủ"):
                b = G.rut(nen, 7_000_000 + i, chi="vw"); m, dem = VW.dung_mau(b, VW.CACH0); x = dict(mau=m, ve=L.ve_gia(m), lp="lp_loi")
                for c in (1, 2): h, se = VW.hoi_quy_bang4(x, c); r[f"cot{c}"] = (float(h.b[0]), float(se[0]), h.df["nh"])
            elif ten == "năm đổi chỗ được":
                b = G.rut(nen, 9_000_000 + i); Q = D7.ghep(b, VW.CACH0, JIO.CACH0); P = D7.hoan_vi(399, i, ("ii2", "ii3"))
                for loai in D7.LOAI: tap = D7.tap_dong(Q, loai); F = D7.dung_khoi(Q, loai, tap, D7.bien(Q, loai, tap), "GIẢ", P, du=False); r[loai] = {t: {c: z[f"p_{c}"] for c in ("ii2", "ii3")} for t, z in D7.kiem_D(F, False, D7.BA_PHEP).items()}
            else:
                b = G.rut(nen, 8_000_000 + i); Q = D7.ghep(b, VW.CACH0, JIO.CACH0, nen=None); P = L.hoan_vi(399, D7.NAM_NHIET, seed=i); P2, P3 = (L.hoan_vi_khoi(399, D7.NAM_NHIET, k_, seed=i) for k_ in (2, 3)); P0 = L.hoan_vi_cu(399, D7.NAM_NHIET, seed=i); W = L.doan_lien(D7.NAM_NHIET, 1951, 2023); nh = b["nhiet_nam"]; bd = L.BanDo(nh[["fips", "nam", "ngay30", "ngay29", "gdd_m12", "edd_m12", "mua_m12", "gdd_m12_p1", "edd_m12_p1"]].rename(columns=lambda c: c.replace("_m12", "")), ["ngay30", "ngay29", "gdd", "edd", "mua", "gdd_p1", "edd_p1"]).them("mua2", lambda z: z["mua"] ** 2); G2 = dict(ts=L.gan_tru_so(Q["d"].fips, Q["d"].nam, bd), mg=L.gan_mang(Q["d"].cert, Q["d"].nam, Q["d"].nam - 1, b["trong_so"], "wa", bd))
                for ten2, loai, tp, m_ in (("VW", "nh", "V", 15), ("JIO", "nn", "J", 0)):
                    tap = D7.tap_dong(Q, loai); bo = D7.BoDong(Q, tap, tp, D7.bien(Q, loai, tap), "GIẢ"); c = bo.to_hop(m_); cot = D7.NONG["V" if m_ else "J"] + ([] if m_ else D7.MUA); t, t0, t2, t3 = bo.trao(c, cot, P, P0, P2, P3); se = c.m.se("nh")[0] * abs(c.d[0]) if m_ else float(np.sqrt(c.d @ c.m.V("hai") @ c.d)); df = c.m.df["nh" if m_ else "hai"]; g = G2["ts" if m_ else "mg"].con(bo.i); dn = []
                    for _, _, w in W: X = g.cot(bd, cot, lambda y: w[y - 1]); X1 = g.cot(bd, [D7.TANG[z] for z in cot if z in D7.TANG], lambda y: w[y - 1]); u = L.UocLuong(c.m.khu, None, X, c.ten, None, c.m.y); dn.append(float((X1 - X[:, :X1.shape[1]]).mean(0) @ u.b[:X1.shape[1]]))
                    r[ten2] = dict(p_goc=L.p_hai_phia(c.ma, se, df), p_trao=L.p_trao(c.ma, t.a), p_cu=L.p_trao(c.ma, t0.a), p_k2=L.p_trao(c.ma, t2.a), p_k3=L.p_trao(c.ma, t3.a), p_doan=L.p_trao(c.ma, dn))
            ra.write(json.dumps(r, ensure_ascii=False, default=float) + "\n"); ra.flush()


def doc_mo_phong():
    con = [subprocess.Popen([sys.executable, "-B", str(Path(__file__).resolve()), str(NHAP), f"--mo_phong={k},{TT}", f"--bo={SO_BO}"]) for k in range(TT)]
    if any(c.wait() for c in con): ket("Mô phỏng chạy hết", "mã 0", "có tiến trình hỏng", False); return
    r = [x for f in NHAP.glob("mo_phong_*.jsonl") for x in doc_dong(f)]; r = list({tuple(x["khoa"]): x for x in r if x["khoa"][1] < SO_BO}.values()); lay = lambda t: [x for x in r if x["khoa"][0] == t]; from scipy.stats import t as tp
    pt = lambda k, n: f"{100 * k / n:.1f}% (khoảng 95% của tỷ lệ: {100 * L.khoang_ty_le(k, n)[0]:.1f}–{100 * L.khoang_ty_le(k, n)[1]:.1f}%), {n} bộ"; gom = lambda k, n, v: L.khoang_ty_le(k, n)[0] <= v <= L.khoang_ty_le(k, n)[1]
    for t, mocc in (("phủ, nhiễu độc lập", True), ("phủ, có cú sốc vùng", False)):
        x = lay(t); n = len(x)
        for c in ("cot1", "cot2"): k = sum(abs(z[c][0] - .0014) <= tp.ppf(.975, z[c][2]) * z[c][1] for z in x); tb = np.mean([z[c][0] for z in x]); ket(f"Tác động VW 0,0014 mỗi ngày, {t.split(', ')[1]}, {c}: khoảng 95% theo sai số của bài phủ số thật", "khoảng 95% số bộ" if mocc else "chỉ báo: sai số cụm theo ngân hàng không tính tới cú sốc chung của cả vùng", f"{pt(k, n)}; trung bình {tb:.5f}", gom(k, n, .95) if mocc else None)
    for t in ("không tác động", "xu hướng chung"):
        x = lay(t); n = len(x)
        for b, m in (("VW", "cách VW, nợ xấu toàn ngân hàng"), ("JIO", "cách JIO, nợ xấu nông nghiệp")):
            for p, ten in (("p_trao", "tráo năm, đều từ mọi hoán vị"), ("p_goc", "sai số của bài"), ("p_cu", "nhánh đối chiếu, mọi năm phải đổi chỗ"), ("p_k2", "tráo khối 2 năm"), ("p_k3", "tráo khối 3 năm"), ("p_doan", "đoạn năm liền 1951–2023")): k = sum(z[b][p] <= .05 for z in x); chan = p == "p_trao" and t == "không tác động"; ket(f"{t[0].upper() + t[1:]}, {m}: tỷ lệ p ≤ 0,05 theo {ten}", "khoảng 5% số bộ" if chan else "trên 5%, tức đầu dưới của khoảng phải trên 5%" if p == "p_goc" and t == "xu hướng chung" else "chỉ báo", pt(k, n), gom(k, n, .05) if chan else L.khoang_ty_le(k, n)[0] > .05 if p == "p_goc" and t == "xu hướng chung" else None)
    x = lay("năm đổi chỗ được"); n = len(x)
    for l in D7.LOAI:
        for t in D7.BA_PHEP:
            for c in ("ii2", "ii3"): k = sum(z[l][t][c] <= .05 for z in x); ket(f"Không quán tính, không xu hướng, D = 0: {D7.TEN_CACH[c]}, báo nhầm ở {t}, {D7.LOAI[l]}", "khoảng 5% số bộ", pt(k, n), gom(k, n, .05))


if __name__ == "__main__":
    if "--mo_phong" in CO: mo_phong(*(int(x) for x in CO["--mo_phong"].split(","))); sys.exit(0)
    t0 = time.time(); (NHAP / "ra").mkdir(exist_ok=True); (NHAP / "tam").mkdir(exist_ok=True); viec = dict(hoi_quy=thu_hoi_quy, trao=thu_trao, D=thu_D, ro_ri=thu_ro_ri, ct=thu_ct, gan=thu_gan, quy_tac=thu_quy_tac, gom_hc=thu_gom_hc, dau_vao=thu_dau_vao, buoc=thu_buoc) | ({} if NHANH else dict(mo_phong=doc_mo_phong)); chi = CO["--chi"].split(",") if "--chi" in CO else list(viec)
    for t in chi:
        try: viec[t]()
        except (Exception, SystemExit) as e:
            import traceback; traceback.print_exc(); ket(f"Nhóm phép thử {t} chạy hết", "không lỗi", f"{type(e).__name__}: {e}", False)
    co = [x for x in KQ if x["dat"] != "BÁO"]; dat = sum(x["dat"] for x in co); print(f"\nDỮ LIỆU GIẢ. {dat}/{len(co)} phép đạt, {len(KQ) - len(co)} dòng chỉ báo, {time.time() - t0:.0f} giây. Bảng: {NHAP / 'thu_uoc_luong.csv'}")
    if CO.get("--sao"): import shutil; Path(CO["--sao"]).parent.mkdir(parents=True, exist_ok=True); shutil.copy(NHAP / "thu_uoc_luong.csv", CO["--sao"])          # để báo cáo của lần chạy đọc
    sys.exit(0 if dat == len(co) else 1)
