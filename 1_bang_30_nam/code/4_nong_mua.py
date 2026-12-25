"""4_nong_mua.py — nhiệt, mưa và ý nghĩa của +1°C theo hạt × năm 1981–2025 -> khi_hau.npz, hat.csv, hang_so_hat.csv, quan_tinh_nong.json.

1. G = độ–ngày Tmax trên 29°C, tháng 4–9, lấy ở bảng nhiệt của nhóm (gdd_ex29), rồi DỰNG LẠI từ Tmax từng ngày. Lệch quá 0,01 độ–ngày ở bất cứ hạt–năm nào thì dừng.
   N30 = số ngày Tmax trên 30°C, CẢ NĂM (days_gt30_year), cũng dựng lại từ Tmax ngày; lệch một ngày ở bất cứ đâu là dừng. N30 dành cho gói r14, không phải thước chính.
2. dG = số độ–ngày tăng thêm khi MỌI ngày tháng 4–9 nóng thêm 1°C: tổng theo ngày của max(T + 1 − 29, 0) − max(T − 29, 0). Ngày dưới 28°C góp 0, ngày từ 29°C trở lên góp 1, ở giữa góp T − 28.
   dN30 = số ngày tăng thêm vượt 30°C khi mọi ngày trong năm nóng thêm 1°C = số ngày có 29 < T ≤ 30.
3. mua_z = (mưa tháng 4–9, mm − trung bình 1981–1994 của chính hạt) / 100. Đơn vị: 100 mm. KHÔNG chia độ lệch chuẩn: độ lệch chuẩn tính từ 14 năm quá nhiễu.
   mua_sd = cùng độ lệch đó chia độ lệch chuẩn 1981–1994 của hạt, chỉ để chạy đối chứng. Cột z có sẵn trong bảng của nhóm lấy mốc 1981–2004, chồng lên mẫu, nên không dùng.
4. Toạ độ hạt: điểm trong hạt (INTPTLAT, INTPTLON) của bản đồ 2024 của Cục Điều tra Dân số.
5. Quán tính của nhiệt -> quan_tinh_nong.json, để gói r16 chọn độ dài khối khi tráo năm. Chỉ đọc nhiệt 1981–2024 và toạ độ hạt; KHÔNG đọc nhiệt 2025 và KHÔNG đọc số nào của ngân hàng.
   X = G trừ trung bình của hạt (1981–2024) rồi trừ trung bình của vùng × năm. Tương quan trễ k = 1…5 gộp mọi hạt: γ(k)/γ(0), với γ(k) = trung bình theo năm của Σ_hạt X(t)·X(t−k).
   Trừ trung bình 44 năm làm mọi γ(k) thấp đi cùng một lượng, bằng phương sai của trung bình 44 năm. Lượng này tính từ chính γ(0…5) rồi cộng trả lại (hàm bu_lech).
   Khoảng 95%: lấy mẫu lại 2.000 lần theo khối 4 năm liền nhau (4 = số năm mũ 1/3, làm tròn), cả nước một năm đi cùng nhau; khoảng = điểm giữa ± t(số khối − 1) × độ lệch chuẩn của các lần lấy mẫu × căn(số khối/(số khối − 1)). Dùng t thay cho 1,96 vì chỉ có 11 khối.
   In thêm: quán tính của trung bình vùng và cả nước (ít chuỗi, chỉ để mô tả); độ lệch chuẩn của ba phần cả nước, vùng, hạt; tương quan giữa hai hạt theo khoảng cách. Các số này để dựng nhiệt giả."""
import struct, zipfile
from scipy.stats import t as phan_phoi_t
import hang_so
from chung import *

MUA = range(4, 10); NAMG = np.array(list(NAM_G))
TRE, SO_LAN, HAT_GIONG = 5, 2000, 18; MOC_KM = [0, 50, 100, 150, 200, 300, 400, 500, 750, 1000, 1500, 2000, 6000]


def do_ngay(v, nguong=NGUONG): return np.maximum(v - nguong, 0).sum(0)


def tu_tmax():
    """Dựng G, dG, N30, dN30 từ Tmax ngày. Đọc từng năm một nên không cần nhiều bộ nhớ."""
    F = {f.name: f for f in tep_vao("Tmax ngày")}; T = np.load(F["county_daily_tmax_1981_2025.npy"], mmap_mode="r"); f = pd.read_csv(F["weight_counties.csv"], dtype=str).iloc[:, 0].str.strip().str.zfill(5).to_numpy(); ng = pd.date_range(f"{NAMG[0]}-01-01", f"{NAMG[-1]}-12-31")
    if T.shape != (len(ng), len(f)) or len(set(f)) != len(f): dung(f"Tmax ngày có cỡ {T.shape}, cần ({len(ng)}, {len(f)}) và mỗi hạt một cột")
    G, dG, N, dN = (np.zeros((len(f), len(NAMG))) for _ in range(4)); yy, mm = ng.year.to_numpy(), ng.month.to_numpy()
    for t, y in enumerate(NAMG):
        i = np.flatnonzero(yy == y); ca = np.asarray(T[i[0]:i[-1] + 1], float); v = ca[(mm[i] >= MUA[0]) & (mm[i] <= MUA[-1])]
        if not ((ca > -60) & (ca < 60)).all(): dung(f"Tmax ngày năm {y} có ô trống hoặc ngoài khoảng −60 đến 60°C")
        G[:, t] = do_ngay(v); dG[:, t] = do_ngay(v + 1) - G[:, t]; N[:, t] = (ca > 30).sum(0); dN[:, t] = ((ca > 29) & (ca <= 30)).sum(0)
    return f, G, dG, N, dN


def luoi(p, cot, hat, ten):
    d = pd.read_parquet(p, columns=["county_fips", "year", cot]); d["county_fips"] = d.county_fips.astype(str).str.strip().str.zfill(5)
    if d.duplicated(["county_fips", "year"]).any(): dung(f"{ten}: có hạt–năm bị trùng")
    if set(d.county_fips) != set(hat): dung(f"{ten}: danh sách hạt khác tệp Tmax ngày")
    v = d.pivot(index="county_fips", columns="year", values=cot).reindex(index=hat, columns=NAMG).to_numpy(float)
    if not np.isfinite(v).all(): dung(f"{ten}: thiếu {int((~np.isfinite(v)).sum())} ô hạt–năm")
    return v


def toa_do(p):
    """Đọc thẳng bảng thuộc tính (dbf) trong tệp zip của bản đồ, không cần thư viện bản đồ."""
    z = zipfile.ZipFile(p); b = z.read(next(n for n in z.namelist() if n.endswith(".dbf"))); n, dau, dai = struct.unpack("<IHH", b[4:12]); C, k, o = {}, 32, 1
    while b[k] != 13: ten = b[k:k + 11].split(b"\0")[0].decode(); C[ten] = (o, b[k + 16]); o += b[k + 16]; k += 32
    lay = lambda r, c: r[C[c][0]:C[c][0] + C[c][1]].decode("latin-1").strip(); R = [b[dau + i * dai:dau + (i + 1) * dai] for i in range(n)]
    return pd.DataFrame([(lay(r, "GEOID"), float(lay(r, "INTPTLAT")), float(lay(r, "INTPTLON"))) for r in R], columns=["fips", "vi_do", "kinh_do"])


def dong_gop(X):
    """Ma trận (trễ 0…5) × năm: Σ_hạt X(t)·X(t−k), chia số hạt. Năm chưa có t−k thì trống."""
    T = X.shape[1]; A = np.full((TRE + 1, T), np.nan)
    for k in range(TRE + 1): A[k, k:] = (X[:, k:] * X[:, :T - k]).mean(0)
    return A


def bu_lech(g, T):
    """g: γ(0…5) đo trên chuỗi đã trừ trung bình T năm. V = phương sai của trung bình T năm = (γ0 + 2Σ(1 − k/T)γk)/T, với γ là số THẬT = số đo + V; giải ra V rồi cộng trả. Trả tương quan trễ 1…5."""
    w = 1 - np.arange(1, TRE + 1) / T; V = (g[..., 0] + 2 * (g[..., 1:] * w).sum(-1)) / T / (1 - (1 + 2 * w.sum()) / T); return (g[..., 1:] + V[..., None]) / (g[..., 0] + V)[..., None]


def tuong_quan_tre(X):
    """Điểm giữa và khoảng 95% của tương quan trễ 1…5, khối năm liền nhau."""
    T = X.shape[1]; A = dong_gop(X); dai = round(T ** (1 / 3)); nk = int(np.ceil(T / dai)); r = np.random.default_rng(HAT_GIONG); i = (r.integers(0, T - dai + 1, (SO_LAN, nk))[:, :, None] + np.arange(dai)).reshape(SO_LAN, -1)[:, :T]; g = np.nanmean(A, 1); d = bu_lech(g, T); m = bu_lech(np.stack([np.nanmean(A[k][i], 1) for k in range(TRE + 1)], 1), T)
    h = phan_phoi_t.ppf(.975, nk - 1) * np.sqrt(nk / (nk - 1)) * m.std(0, ddof=1); return dict(tho=(g[1:] / g[0]).tolist(), diem=d.tolist(), lo=(d - h).tolist(), hi=(d + h).tolist()), dict(so_lan=SO_LAN, dai_khoi=dai, so_khoi=nk, hat_giong=HAT_GIONG)


def khoang_cach(vi, kinh):
    a, o = np.radians(np.asarray(vi, float)), np.radians(np.asarray(kinh, float)); h = np.sin((a[:, None] - a) / 2) ** 2 + np.cos(a)[:, None] * np.cos(a) * np.sin((o[:, None] - o) / 2) ** 2; return 2 * 6371 * np.arcsin(np.sqrt(np.clip(h, 0, 1)))


def chon_L(km, v, do, o, dem):
    """Độ dài L sao cho: phần riêng của hạt giống nhau theo exp(−km/L), rồi trừ trung bình vùng, thì tương quan trung bình ở từng khoảng cách (dưới 1.500 km) gần số đo nhất; mỗi khoảng nặng như nhau.
    Khớp thẳng exp vào số đã trừ trung bình vùng sẽ ra L quá ngắn, vì phép trừ đó làm tương quan ở xa thành âm."""
    n = np.bincount(v); dung_o = (dem > 0) & (np.array(MOC_KM[1:]) <= 1500); i, j = np.triu_indices(len(v), 1)

    def ly_thuyet(L):
        C = np.exp(-km / L); S = np.stack([C[v == k].mean(0) for k in range(len(n))]); B = np.stack([S[:, v == k].mean(1) for k in range(len(n))], 1); A = C - S[v] - S[v].T + B[np.ix_(v, v)]; s = np.sqrt(np.maximum(np.diag(A), 1e-12)); return np.bincount(o, (A / s[:, None] / s)[i, j], len(dem)) / np.maximum(dem, 1)
    sai = lambda L: float(((ly_thuyet(L) - do)[dung_o] ** 2).sum()); D = np.geomspace(40, 2500, 24); k = int(np.argmin([sai(L) for L in D])); D2 = np.geomspace(D[max(k - 1, 0)], D[min(k + 1, 23)], 9); L = float(D2[int(np.argmin([sai(L) for L in D2]))]); return L, ly_thuyet(L)


def quan_tinh_nong(G, vung, vi, kinh):
    T = G.shape[1]; Y = G - G.mean(1, keepdims=True); v = pd.factorize(np.asarray(vung))[0]; V = np.stack([Y[v == k].mean(0) for k in range(v.max() + 1)]); X = Y - V[v]; N = Y.mean(0, keepdims=True); R, lm = {}, {}
    for ten, Z in (("hat_tru_vung_nam", X), ("trung_binh_vung", V), ("trung_binh_ca_nuoc", N)): R[ten], lm = tuong_quan_tre(Z)
    i, j = np.triu_indices(len(G), 1); km = khoang_cach(vi, kinh)[i, j]; tq = [np.corrcoef(Z)[i, j] for Z in (X, Y)]; o = np.digitize(km, MOC_KM[1:-1]); dem = np.bincount(o, minlength=len(MOC_KM) - 1); KC = [dict(tu_km=MOC_KM[k], den_km=MOC_KM[k + 1], so_cap=int(dem[k]), hat_tru_vung_nam=float(tq[0][o == k].mean()), hat_chi_tru_trung_binh_hat=float(tq[1][o == k].mean())) for k in range(len(dem)) if dem[k]]
    L, khop = chon_L(khoang_cach(vi, kinh), v, np.bincount(o, tq[0], len(dem)) / np.maximum(dem, 1), o, dem)
    for r in KC: r["khop_hat_tru_vung_nam"] = float(khop[MOC_KM.index(r["tu_km"])])
    h = R["hat_tru_vung_nam"]; return dict(do_gi="độ–ngày Tmax trên 29°C, tháng 4–9, cấp hạt", khong_doc_ket_qua_ngan_hang=True, nam_dau=int(NAMG[0]), nam_cuoi=int(NAMG[0]) + T - 1, so_nam=T, so_hat=len(G), so_vung=len(V), tre=list(range(1, TRE + 1)), chinh=dict(diem=h["diem"][0], lo=h["lo"][0], hi=h["hi"][0]), **R, lay_mau_lai=lm,
        do_lech_chuan=dict(ca_nuoc=float(N.std()), vung_tru_ca_nuoc=float((V[v] - N).std()), hat_tru_vung_nam=float(X.std())), theo_khoang_cach=KC, khop_khoang_cach=dict(cong_thuc="phần riêng của hạt giống nhau theo exp(−km/L) TRƯỚC khi trừ trung bình vùng × năm", L_km=L, lech_lon_nhat=max(abs(r["hat_tru_vung_nam"] - r["khop_hat_tru_vung_nam"]) for r in KC if r["den_km"] <= 1500)))


def lam():
    f, G2, dG, N, dN = tu_tmax(); nhiet = tep_vao("nhiệt")[0]; G = luoi(nhiet, "gdd_ex29", f, "bảng nhiệt"); lech = float(np.abs(G - G2).max())
    if lech > 1e-2: dung(f"dựng lại độ–ngày từ Tmax ngày không khớp bảng nhiệt, lệch lớn nhất {lech:.3f}")
    if (luoi(nhiet, "days_gt30_year", f, "bảng nhiệt") != N).any(): dung("dựng lại số ngày trên 30°C từ Tmax ngày không khớp bảng nhiệt")
    P = luoi(tep_vao("mưa")[0], "ppt_season", f, "bảng mưa")
    if (P < 0).any(): dung("bảng mưa có số âm")
    if not 100 < P.mean() < 1500: dung(f"mưa tháng 4–9 trung bình {P.mean():.1f}: có vẻ không phải mm")
    td = toa_do(tep_vao("bản đồ hạt")[0]).set_index("fips"); thieu = [x for x in f if x not in td.index]
    if thieu: dung(f"bản đồ hạt thiếu toạ độ của {len(thieu)} hạt, ví dụ {thieu[:3]}")
    H = pd.DataFrame(dict(fips=f, bang=[CHU_TU_MA[x[:2]] for x in f])); H["division"] = H.bang.map(VUNG); H["vi_do"], H["kinh_do"] = td.vi_do.reindex(f).to_numpy(), td.kinh_do.reindex(f).to_numpy()
    if H.division.isna().any(): dung("bảng nhiệt có hạt ngoài 48 bang và DC")
    o = np.argsort(f); H = H.iloc[o].reset_index(drop=True); G, dG, N, dN, P = (x[o] for x in (G, dG, N, dN, P)); C = hang_so.hat(G, N, P, NAMG)
    if (C.mua_sd_mm <= 0).any(): dung(f"có {int((C.mua_sd_mm <= 0).sum())} hạt mưa không đổi trong 1981–1994")
    lm = P - C.mua_tb_mm.to_numpy()[:, None]; ghi_csv(H, tam() / "hat.csv"); ghi_csv(pd.concat([H[["fips"]], C], axis=1), tam() / "hang_so_hat.csv")
    thay_tep(tam() / "khi_hau.npz", lambda q: np.savez(q, G=G, dG=dG, N30=N, dN30=dN, mua_z=lm / 100, mua_sd=lm / C.mua_sd_mm.to_numpy()[:, None], mua_mm=P, nam=NAMG, nguong=NGUONG)); q = quan_tinh_nong(G[:, np.isin(NAMG, list(NAM_QT))], H.division, H.vi_do, H.kinh_do); q["lech_lon_nhat_khi_dung_lai_G"] = lech; ghi_json(q, tam() / "quan_tinh_nong.json")
    noi(f"  nhiệt: {len(f):,} hạt × {len(NAMG)} năm; dựng lại từ Tmax ngày lệch nhiều nhất {lech:.1e}; quán tính tính trên {q['nam_dau']}–{q['nam_cuoi']}")


if __name__ == "__main__": buoc("4_nong_mua", ["khi_hau.npz", "hat.csv", "hang_so_hat.csv", "quan_tinh_nong.json"], lam)
