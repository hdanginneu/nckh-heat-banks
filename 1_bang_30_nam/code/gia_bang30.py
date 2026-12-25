"""gia_bang30.py — sinh BẢNG RA GIẢ của r18, đúng tên tệp, tên cột, kiểu số như mục 3 của DAC_TA.md, để r16 và r14 thử code khi chưa có bảng thật.
Tệp này tự đứng một mình, không đọc dữ liệu nào. Mọi con số đều bịa, không lấy từ kết quả nào trong mẫu; muốn biết phép kiểm chịu được tới đâu thì quét các tham số dưới đây.
Trong thư mục ra có DU_LIEU_GIA.txt, và NGUON.json có "du_lieu_gia": true.

  python3 -B gia_bang30.py THƯ_MỤC [--nh 700] [--hat 400] [--hat_giong 1] [các tham số dưới đây]

Nhiệt của hạt = mức thường của hạt × (1 + 0,32 × soc), soc = phần chung cả nước + phần chung của vùng + phần riêng của hạt. Phần riêng giống nhau giữa hai hạt theo exp(−km / --km). Cả ba phần có quán tính --qt_nhiet giữa các năm.
  --phan_nhiet 0.5,0.7,0.5   độ lệch chuẩn của ba phần: cả nước, vùng, hạt
Thay đổi log của vay nông nghiệp có bốn nguồn nhiễu, không nguồn nào dính tới nhiệt:
  --soc_vung 0.02      cú sốc chung của mọi ngân hàng trong vùng × năm
  --soc_vung_fs 0.01   cú sốc vùng × năm nhân tỷ trọng nông nghiệp nền, cho mỗi 10 điểm %. Đây là phần làm phép kiểm H × FarmShare báo nhầm
  --nhieu 0.12         nhiễu của từng ngân hàng;  --qt_nh 0  quán tính của nhiễu đó
  --qt_soc 0.3         quán tính giữa các năm của hai cú sốc vùng
Tác động thật của nóng, mặc định KHÔNG có:
  --giam_A 0           mọi ngân hàng cùng giảm vay nông nghiệp bao nhiêu % khi nóng thêm 1°C (chênh lệch theo tỷ trọng nông nghiệp trên thang log bằng 0)
  --giam_A_nn 0        giảm THÊM bao nhiêu % cho mỗi 10 điểm % tỷ trọng nông nghiệp nền (chênh lệch thật)

Có cài: dòng bị loại với nhiều lý do; ngân hàng mới vào, ra giữa kỳ, đứt năm; vay nông nghiệp 0–0, 0–dương, dương–0; ô thiếu; quá hạn trống; hạt không có số ngô–đậu tương."""
import argparse, hashlib, json, time
from pathlib import Path
import numpy as np, pandas as pd, scipy.sparse as sp

COT = ["cert", "rssdid", "year", "hq_state", "hq_fips", "division", "cb_l1", "vao_mau", "ly_do_loai", "SHR", "SHR_l1", "DSHR", "A", "A_l1", "O", "O_l1", "TL", "TL_l1", "DLA", "DLO", "DLR", "trang_thai_A", "NPL_tong", "NPL_nn", "NCO", "FS",
       "quy_mo_nen", "thanh_khoan_nen", "vi_do", "z_quy_mo", "z_thanh_khoan", "z_vi_do", "nen_nam_dau", "nen_nam_cuoi", "FS_9294", "log_ts_l1", "thanh_khoan_l1", "du_no_ts_l1", "mua_z", "mua_z2", "C0", "C0_chac", "von_nen", "z_von", "FS_t4_t2", "von_l1"]
COT_NUA = ["cert", "FS", "quy_mo_nen", "thanh_khoan_nen", "vi_do", "z_quy_mo", "z_thanh_khoan", "z_vi_do", "nen_nam_dau", "nen_nam_cuoi", "vao_tu", "C0", "C0_chac", "von_nen", "z_von"]
# lý do loại, ĐÚNG THỨ TỰ như chung.py của r18 (tu_kiem.py so hai danh sách)
LY_DO = ["không có báo cáo cuối năm t−1", "năm t−1 không phải ngân hàng thương mại", "năm t−1 không phải ngân hàng cộng đồng", "Connecticut", "chưa đủ ba báo cáo nền trước năm t−1", "thiếu biến nền",
         "không có tiền gửi chi nhánh ngày 30/6 năm t−1", "tiền gửi không ghép được với hạt nào có nhiệt và mưa", "thiếu vay nông nghiệp hoặc tổng dư nợ ở t hay t−1", "tổng dư nợ không dương ở t hay t−1"]
# bang: (mã FIPS, vùng, vĩ độ, kinh độ gần đúng của tâm bang)
BANG = {"IL": ("17", "East North Central", 40, -89), "IN": ("18", "East North Central", 40, -86), "OH": ("39", "East North Central", 40, -83), "WI": ("55", "East North Central", 44, -90), "AL": ("01", "East South Central", 33, -87), "KY": ("21", "East South Central", 37, -85),
        "MS": ("28", "East South Central", 33, -90), "TN": ("47", "East South Central", 36, -86), "NY": ("36", "Middle Atlantic", 43, -75), "PA": ("42", "Middle Atlantic", 41, -78), "CO": ("08", "Mountain", 39, -105), "MT": ("30", "Mountain", 47, -110), "ID": ("16", "Mountain", 44, -114),
        "MA": ("25", "New England", 42, -72), "VT": ("50", "New England", 44, -73), "CA": ("06", "Pacific", 37, -120), "WA": ("53", "Pacific", 47, -120), "GA": ("13", "South Atlantic", 33, -83), "NC": ("37", "South Atlantic", 35, -79), "VA": ("51", "South Atlantic", 37, -78),
        "IA": ("19", "West North Central", 42, -93), "KS": ("20", "West North Central", 38, -98), "NE": ("31", "West North Central", 41, -99), "MN": ("27", "West North Central", 46, -94), "ND": ("38", "West North Central", 47, -100),
        "TX": ("48", "West South Central", 31, -99), "OK": ("40", "West South Central", 35, -97), "AR": ("05", "West South Central", 35, -92)}
NAM_G, NAM = np.arange(1981, 2026), np.arange(1995, 2025); HS = NAM_G <= 1994                       # hằng số thời tiết chỉ lấy từ 1981–1994
Z4 = (("z_quy_mo", "quy_mo_nen"), ("z_thanh_khoan", "thanh_khoan_nen"), ("z_vi_do", "vi_do"), ("z_von", "von_nen"))


def ar(rng, n, rho, *shape):
    """Chuỗi n năm có quán tính rho, độ lệch chuẩn 1."""
    e = rng.standard_normal((n, *shape)); x = e.copy()
    for t in range(1, n): x[t] = rho * x[t - 1] + np.sqrt(1 - rho ** 2) * e[t]
    return x


def km_giua(vi, kinh):
    a, o = np.radians(np.asarray(vi, float)), np.radians(np.asarray(kinh, float)); h = np.sin((a[:, None] - a) / 2) ** 2 + np.cos(a)[:, None] * np.cos(a) * np.sin((o[:, None] - o) / 2) ** 2; return 2 * 6371 * np.arcsin(np.sqrt(np.clip(h, 0, 1)))


def do_quan_tinh(G, vung, vi, kinh):
    """Như quan_tinh_nong.json của gói, viết riêng bằng vòng lặp để tu_kiem.py so hai bản."""
    n, T = G.shape; Y = pd.DataFrame(G).sub(G.mean(1), axis=0); V = Y.groupby(np.asarray(vung)).mean(); X = (Y - V.loc[np.asarray(vung)].to_numpy()).to_numpy(); N = Y.mean().to_numpy()[None]; r = np.random.default_rng(5); L = round(T ** (1 / 3)); K = -(-T // L)

    def tre(Z, nam):
        g = []
        for k in range(6): q = [t for t in nam if t >= k]; g.append(sum(float(Z[:, t] @ Z[:, t - k]) for t in q) / len(q) / len(Z))
        v = [1 - k / T for k in range(1, 6)]; bu = (g[0] + 2 * sum(a * b for a, b in zip(v, g[1:]))) / (T - 1 - 2 * sum(v)); return np.array(g[1:]) / g[0], np.array([(x + bu) / (g[0] + bu) for x in g[1:]])
    R = {}
    for ten, Z in (("hat_tru_vung_nam", X), ("trung_binh_vung", V.to_numpy()), ("trung_binh_ca_nuoc", N)):
        tho, d = tre(Z, range(T)); m = np.array([tre(Z, [t + j for t in r.integers(0, T - L + 1, K) for j in range(L)][:T])[1] for _ in range(300)]); h = {11: 2.2281, 12: 2.2010}.get(K, 2.) * np.sqrt(K / (K - 1)) * m.std(0, ddof=1); R[ten] = dict(tho=tho.tolist(), diem=d.tolist(), lo=(d - h).tolist(), hi=(d + h).tolist())
    D = km_giua(vi, kinh)[np.triu_indices(n, 1)]; C = [np.corrcoef(Z)[np.triu_indices(n, 1)] for Z in (X, Y.to_numpy())]; M = [0, 50, 100, 150, 200, 300, 400, 500, 750, 1000, 1500, 2000, 6000]; h = R["hat_tru_vung_nam"]
    KC = [dict(tu_km=a, den_km=b, so_cap=int(((D >= a) & (D < b)).sum()), hat_tru_vung_nam=float(C[0][(D >= a) & (D < b)].mean()), hat_chi_tru_trung_binh_hat=float(C[1][(D >= a) & (D < b)].mean())) for a, b in zip(M, M[1:]) if ((D >= a) & (D < b)).any()]
    return dict(khong_doc_ket_qua_ngan_hang=True, nam_dau=1981, nam_cuoi=1980 + T, so_nam=T, so_hat=n, so_vung=len(V), tre=[1, 2, 3, 4, 5], chinh=dict(diem=h["diem"][0], lo=h["lo"][0], hi=h["hi"][0]), **R, theo_khoang_cach=KC, do_lech_chuan=dict(ca_nuoc=float(N.std()), vung_tru_ca_nuoc=float((V.loc[np.asarray(vung)].to_numpy() - N).std()), hat_tru_vung_nam=float(X.std())))


def sinh(ra, nh=700, so_hat=400, hat_giong=1, giam_A=0., giam_A_nn=0., qt_nhiet=.3, phan_nhiet=(.5, .7, .5), km=300., soc_vung=.02, soc_vung_fs=.01, qt_soc=.3, nhieu=.12, qt_nh=0.):
    rng = np.random.default_rng([hat_giong, 18]); ra = Path(ra); ra.mkdir(parents=True, exist_ok=True); bang = sorted(BANG)
    # ---- hạt, nhiệt, mưa
    b = [bang[i % len(bang)] for i in range(so_hat)]; dem = {}; ma = []
    for s in b: dem[s] = dem.get(s, 0) + 1; ma.append(BANG[s][0] + f"{2 * dem[s] - 1:03d}")
    H = pd.DataFrame(dict(fips=ma, bang=b, division=[BANG[s][1] for s in b], vi_do=[BANG[s][2] + v for s, v in zip(b, rng.uniform(-1.5, 1.5, so_hat))], kinh_do=[BANG[s][3] + v for s, v in zip(b, rng.uniform(-2, 2, so_hat))])).sort_values("fips", ignore_index=True)
    vung = sorted(H.division.unique()); iv = H.division.map({v: i for i, v in enumerate(vung)}).to_numpy(); muc = np.clip(520 - 28 * (H.vi_do.to_numpy() - 31), 15, None)
    goc = np.linalg.cholesky(np.exp(-km_giua(H.vi_do, H.kinh_do) / km) + 1e-9 * np.eye(so_hat))
    soc = phan_nhiet[0] * ar(rng, 45, qt_nhiet)[:, None] + phan_nhiet[1] * ar(rng, 45, qt_nhiet, len(vung))[:, iv] + phan_nhiet[2] * ar(rng, 45, qt_nhiet, so_hat) @ goc.T; G = np.clip(muc[:, None] * (1 + .32 * soc.T), 0, None)
    mm = np.clip(550 + 110 * rng.standard_normal(so_hat)[:, None] + 90 * (-.4 * soc + .9 * rng.standard_normal((45, so_hat))).T, 10, None)                # mưa tháng 4–9, mm
    mz = (mm - mm[:, HS].mean(1, keepdims=True)) / 100; N30 = np.clip(np.round(5 + .15 * G + 4 * rng.standard_normal(G.shape)), 0, 200)
    cs = np.clip(.75 - .045 * np.abs(H.vi_do.to_numpy() - 41) + rng.normal(0, .15, so_hat), 0, 1); cs[rng.random(so_hat) < .15] = np.nan          # hạt không có số USDA
    lech = G - G[:, HS].mean(1, keepdims=True); dv = float(np.average(np.clip(35 + muc * .16, 5, 170)))                                                  # số độ–ngày của +1°C, bịa
    # ---- ngân hàng
    sv, svf = soc_vung * ar(rng, 45, qt_soc, len(vung)), soc_vung_fs * ar(rng, 45, qt_soc, len(vung))                                              # hai cú sốc vùng × năm, không dính tới nhiệt
    D, Wr, Wc, Wv, MN = [], [], [], [], []; hang = 0; nen, NS, cs0 = {}, {1997: {}, 2006: {}}, {}
    for i in range(nh):
        cert = 1000 + 7 * i; c0 = int(rng.integers(so_hat)); gan = np.flatnonzero(H.bang == H.bang[c0]); k = 1 if rng.random() < .55 else int(rng.integers(2, 6)); hs = np.unique(np.r_[c0, rng.choice(gan, min(k, len(gan)), replace=False)]) if k > 1 else np.array([c0])
        w0 = rng.dirichlet(np.ones(len(hs)) * 2); dau = 1991 if rng.random() < .8 else int(rng.integers(1992, 2020)); cuoi = 2025 if rng.random() < .55 else int(rng.integers(dau + 1, 2025))
        lon, tk_xau, ct = rng.random() < .1, rng.random() < .03, rng.random() < .015; khong_nn = rng.random() < .22; s0 = 0. if khong_nn else float(np.clip(rng.gamma(1.1, 13), .05, 85)); TS = np.exp(rng.normal(11.3, 1.1)) * (30 if lon else 1); tlv = np.clip(rng.normal(.6, .12), .2, .9); tk = np.clip(rng.normal(.32, .1), .03, .7); vn = np.clip(rng.normal(.1, .025), .03, .3)
        nam = [y for y in range(dau, cuoi + 1) if not (rng.random() < .004 and y > dau)]; A, O, dong = {}, {}, {}; e_nh = nhieu * ar(rng, 45, qt_nh); v0 = iv[c0]; a, o = TS * tlv * s0 / 100, TS * tlv * (1 - s0 / 100); fs_goc = s0 / 100; hq = (H.bang[c0], H.fips[c0], H.division[c0]) if not ct else ("CT", "09001", "New England")
        for y in nam:
            if y > nam[0]:
                nong = float(w0 @ lech[hs, y - 1981]) / dv; a = a * np.exp(.03 + e_nh[y - 1981] + sv[y - 1981, v0] + svf[y - 1981, v0] * 10 * fs_goc - (giam_A + giam_A_nn * 10 * fs_goc) / 100 * nong); o = o * np.exp(rng.normal(.05, .1))
            if khong_nn and rng.random() < .01: a = float(rng.integers(5, 200))
            elif not khong_nn and s0 < 1 and rng.random() < .03: a = 0.
            A[y], O[y] = float(np.round(a)), float(np.round(o)); T = np.round((a + o) / np.clip(tlv + rng.normal(0, .03), .1, .95)); dong[y] = (T, np.clip(tk + rng.normal(0, .03), .01, .9), np.clip(vn + rng.normal(0, .005), .01, .5))
            if a == 0 and not khong_nn: a = float(rng.integers(20, 300))
        sh = {y: 100 * A[y] / (A[y] + O[y]) if A[y] + O[y] > 0 else np.nan for y in nam}

        def nen_tu(y0):
            """Ba báo cáo liền nhau đầu tiên kể từ y0."""
            d = next((y for y in nam if y >= y0 and y + 1 in A and y + 2 in A), None); q = [] if d is None else [d, d + 1, d + 2]
            return None if d is None else dict(FS=float(np.mean([sh[y] / 100 for y in q])), quy_mo_nen=float(np.mean([np.log(dong[y][0]) - 11.3 for y in q])), thanh_khoan_nen=float(np.mean([dong[y][1] for y in q])), von_nen=float(np.mean([dong[y][2] for y in q])), vi_do=float(H.vi_do[c0]), nen_nam_dau=d, nen_nam_cuoi=d + 2)
        nen[cert], n92 = nen_tu(1991), nen_tu(1992); vao_dau = None
        for m in NS: NS[m][cert] = nen_tu(m)
        for y in nam:
            co1 = y - 1 in A; L1 = A[y - 1] + O[y - 1] if co1 else np.nan; nx, xn = (float(np.round(L1 * rng.gamma(1.2, .009))), float(np.round(L1 * rng.normal(.002, .004)))) if co1 else (0., 0.); ln = .45 * A[y - 1] if co1 else np.nan; nn = float(0 if rng.random() < .55 else np.round(ln * rng.gamma(1, .015))) if co1 else 0.; T0, k0, v_0 = dong[y]; giau = y == 2025
            MN.append(dict(cert=cert, year=y, bang=hq[0], fips=hq[1], lop_fdic="NM", thuong_mai=1, cb=0. if lon else 1., tai_san=T0, TL=A[y] + O[y], LNAG=np.nan if giau else .45 * A[y], LNREAG=np.nan if giau else .55 * A[y], A=np.nan if giau else A[y], O=np.nan if giau else O[y], no_xau=nx, no_xau_nn=nn, xoa_no_rong=xn, tien_va_chung_khoan=k0 * T0, von=v_0 * T0, A_giau=A[y] if giau else np.nan))
            if not NAM[0] <= y <= NAM[-1]: continue
            r = dict(cert=cert, rssdid=500000 + 13 * i, year=y, hq_state=hq[0], hq_fips=hq[1], division=hq[2]); n = nen[cert]; r |= n or {}; r["FS_9294"] = n92["FS"] if n92 else np.nan; r["FS_t4_t2"] = float(np.mean([sh[y - j] / 100 for j in (4, 3, 2)])) if all(y - j in A for j in (4, 3, 2)) else np.nan
            r["A"], r["O"], r["TL"], r["SHR"] = A[y], O[y], A[y] + O[y], sh[y]; thieu = rng.random() < .002
            if co1:
                T1, k1, v1 = dong[y - 1]; r |= dict(cb_l1=0. if lon else 1., A_l1=A[y - 1], O_l1=O[y - 1], TL_l1=L1, SHR_l1=sh[y - 1], log_ts_l1=np.log(T1), thanh_khoan_l1=k1, du_no_ts_l1=L1 / T1, von_l1=v1, NPL_tong=1e4 * nx / L1, NCO=1e4 * xn / L1, NPL_nn=1e4 * nn / ln if ln > 0 else np.nan)
            if thieu: r["A"] = r["O"] = r["SHR"] = np.nan
            co_w = not (rng.random() < .003); ghep = not tk_xau or y > 2005
            if co_w and ghep and not ct:
                for c, v in zip(hs, w0): Wr.append(hang); Wc.append(c); Wv.append(v)
                r["mua_z"] = float(w0 @ mz[hs, y - 1981]); r["mua_z2"] = float(w0 @ mz[hs, y - 1981] ** 2)
            dk = [not co1, tk_xau and y < 2003 and y % 2 == 0, bool(lon), bool(ct), n is None or n["nen_nam_cuoi"] >= y - 1, False, not co_w, not ghep, thieu, False]; j = next((q for q, x in enumerate(dk) if x), None)
            r["ly_do_loai"], r["vao_mau"] = ("" if j is None else LY_DO[j]), int(j is None); D.append(r); hang += 1
            if j is None and vao_dau is None:
                vao_dau = y; co = ~np.isnan(cs[hs]); cs0[cert] = (float(w0[co] @ cs[hs][co] / w0[co].sum()) if co.any() else np.nan, float(w0[co].sum()))
    B = pd.DataFrame(D); B["C0"] = B.cert.map({k: v[0] for k, v in cs0.items()}); B["C0_chac"] = B.cert.map({k: v[1] for k, v in cs0.items()})
    pos = lambda x: x.where(x > 0); B["DSHR"] = B.SHR - B.SHR_l1; B["DLA"] = 100 * (np.log(pos(B.A)) - np.log(pos(B.A_l1))); B["DLO"] = 100 * (np.log(pos(B.O)) - np.log(pos(B.O_l1))); B["DLR"] = B.DLA - B.DLO
    a, c = B.A_l1, B.A; B["trang_thai_A"] = np.select([a.isna() | c.isna(), (a == 0) & (c == 0), (a == 0) & (c > 0), (a > 0) & (c == 0)], ["thieu", "0-0", "0-duong", "duong-0"], "duong-duong")
    s = B.vao_mau == 1; hs_z = {}

    def z(X, u, moc):
        """Hằng số chuẩn hoá lấy trên ngân hàng có nền đúng ba năm đầu, rồi áp nguyên cho mọi ngân hàng khác."""
        for k, v in Z4: tb, sd = float(u[v].mean()), float(u[v].std(ddof=1)); X[k] = (X[v] - tb) / sd; hs_z.setdefault(str(moc), {})[v] = dict(trung_binh=tb, do_lech_chuan=sd)
    z(B, B[s & (B.year == 1995)].drop_duplicates("cert"), 1991); B = B[COT]; W = sp.csr_matrix((Wv, (Wr, Wc)), shape=(len(B), so_hat))
    # ---- nền đo lại cho mẫu từ 2001 và cho nửa sau
    NEN = {}
    for m, ten, y0 in ((1997, "nen_tu_2001.parquet", 2001), (2006, "nen_nua_sau.parquet", 2010)):
        N = pd.DataFrame([dict(cert=k, **v, vao_tu=max(y0, v["nen_nam_cuoi"] + 2)) for k, v in NS[m].items() if v]); d = B[(B.vao_mau == 1) & (B.year >= y0)].merge(N[["cert", "vao_tu"]], on="cert"); d = d[d.year >= d.vao_tu]; z(N, N[N.cert.isin(d.cert[d.year == y0])], m)
        N["C0"] = N.cert.map({k: v[0] for k, v in cs0.items()}).where(N.cert.isin(d.cert)); N["C0_chac"] = N.cert.map({k: v[1] for k, v in cs0.items()}).where(N.cert.isin(d.cert)); NEN[ten] = N[COT_NUA]
    N = NEN["nen_nua_sau.parquet"]; MN = pd.DataFrame(MN)
    # ---- ghi
    B.to_parquet(ra / "bang30.parquet", index=False); sp.save_npz(ra / "W30.npz", W); H.to_csv(ra / "hat.csv", index=False); np.savez(ra / "G30.npz", G=G, N30=N30, nam=NAM_G, mua_z=mz, mua_mm=mm); [v.to_parquet(ra / t, index=False) for t, v in NEN.items()]
    q = MN[MN.year == 2025]; q[["cert", "year"]].assign(LNAG=.45 * q.A_giau, LNREAG=.55 * q.A_giau, A=q.A_giau, O=q.TL - q.A_giau).to_parquet(ra / "de_danh_2025.parquet", index=False); MN.drop(columns="A_giau").to_parquet(ra / "muc_nam.parquet", index=False)
    ct_ = B.hq_state == "CT"; B[["cert", "year", "vao_mau"]].assign(ct_tru_so=ct_.astype(int), ct_tien_gui=ct_.astype(int), mua_sd=np.nan, mua_sd2=np.nan, C0_gop=(.95 * B.C0).fillna(.4), C0_gop_chac=1., C0_thap=.95 * B.C0, C0_cao=np.minimum(1.05 * B.C0, 1), C0_hai_dau_chac=B.C0_chac, bo_cot_nn="nhỏ", tp_sxnn_l1=.45 * B.A_l1 / B.TL_l1.where(B.TL_l1 > 0)).to_parquet(ra / "co_phu.parquet", index=False)
    pd.DataFrame(dict(fips=H.fips, G_tb=G[:, HS].mean(1), G_sd=G[:, HS].std(1, ddof=1), N30_tb=N30[:, HS].mean(1), mua_tb_mm=mm[:, HS].mean(1), mua_sd_mm=mm[:, HS].std(1, ddof=1))).to_csv(ra / "hang_so_hat.csv", index=False)
    (ra / "quan_tinh_nong.json").write_text(json.dumps(do_quan_tinh(G[:, NAM_G <= 2024], H.division, H.vi_do, H.kinh_do) | dict(khop_khoang_cach=dict(cong_thuc="số cài sẵn", L_km=km)), ensure_ascii=False, indent=1), encoding="utf-8")
    ghi = lambda t, o: (ra / t).write_text(json.dumps(o, ensure_ascii=False, indent=1), encoding="utf-8")
    ghi("don_vi.json", dict(do_ngay_1C=dv, ngay_gt30_1C=round(.15 * dv, 3), nam_dau=1981, nam_cuoi=1994, cach_tinh="SỐ BỊA, sinh bởi gia_bang30.py", du_lieu_gia=True)); (ra / "DU_LIEU_GIA.txt").write_text("DỮ LIỆU GIẢ, sinh bởi gia_bang30.py. Không được dùng làm kết quả.\n", encoding="utf-8")
    ghi("hang_so.json", dict(nam_nen=[1991, 1993], nam_thoi_tiet=[1981, 1994], nam_don_vi=[1981, 1994], nguong_chinh=29, don_vi_mua="100mm", mua_tru_trung_binh=True, trong_so_tre=1, ct_truoc_chuan_hoa=True, bien_nen=hs_z, du_lieu_gia=True, ghi_chu="SỐ BỊA, sinh bởi gia_bang30.py"))
    bam = {t: hashlib.sha256((ra / t).read_bytes()).hexdigest() for t in ("bang30.parquet", *NEN, "W30.npz", "hat.csv", "G30.npz", "don_vi.json", "hang_so.json", "hang_so_hat.csv", "muc_nam.parquet", "co_phu.parquet", "de_danh_2025.parquet", "quan_tinh_nong.json")}
    ghi("NGUON.json", dict(ma_lan_chay="gia_" + hashlib.sha256(repr(sorted(bam.items())).encode()).hexdigest()[:12], du_lieu_gia=True, loai="GIẢ", luc=time.strftime("%d/%m/%Y %H:%M:%S"), tep_vao=[], tep_ra=bam, lenh=dict(nh=nh, hat=so_hat, hat_giong=hat_giong, giam_A=giam_A, giam_A_nn=giam_A_nn, qt_nhiet=qt_nhiet, phan_nhiet=list(phan_nhiet), km=km, soc_vung=soc_vung, soc_vung_fs=soc_vung_fs, qt_soc=qt_soc, nhieu=nhieu, qt_nh=qt_nh)))
    return B, N, W


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("thu_muc"); [p.add_argument(f"--{k}", type=int, default=v) for k, v in dict(nh=700, hat=400, hat_giong=1).items()]; p.add_argument("--phan_nhiet", type=lambda x: tuple(map(float, x.split(","))), default=(.5, .7, .5))
    [p.add_argument(f"--{k}", type=float, default=v) for k, v in dict(giam_A=0., giam_A_nn=0., qt_nhiet=.3, km=300., soc_vung=.02, soc_vung_fs=.01, qt_soc=.3, nhieu=.12, qt_nh=0.).items()]; a = vars(p.parse_args()); B, N, W = sinh(a.pop("thu_muc"), a.pop("nh"), a.pop("hat"), a.pop("hat_giong"), **a)
    print(f"DỮ LIỆU GIẢ: {len(B):,} dòng, {B.cert.nunique():,} ngân hàng, vào mẫu {int(B.vao_mau.sum()):,}; nền nửa sau {len(N):,} ngân hàng; W {W.shape}"); print(B.ly_do_loai.replace("", "(vào mẫu)").value_counts().to_string())
