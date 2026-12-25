"""tu_kiem.py — tự kiểm cả gói trên TỆP GỐC GIẢ và viết TU_KIEM.md. Không đụng tới dữ liệu thật.
Dùng: python3 -B tu_kiem.py [thư mục làm việc còn trống]   (không ghi thì dùng thư mục tạm của máy). Khoảng 6 phút khi máy rảnh, tới 12 phút khi máy bận.

A. Chạy trọn chay.sh trên hai bộ tệp giả; so từng dòng với đáp án ghi tay của các bẫy; so từng ô với bản viết độc lập; cho bộ đọc của gói r14 (P6, chép nguyên văn ở doi_chieu_p6/) đọc tệp ra.
B. Tính tay: vài con số tính thẳng trong tệp này từ số gốc.
C. Chạy lại, ngắt giữa chừng, đổi tệp giữa chừng.
D. Cổng: tệp hỏng thì phải DỪNG và nói đúng lý do.
E. Cố ý làm hỏng code, mỗi lần một lỗi dễ mắc: phép kiểm phải bắt được. Lỗi thuộc loại rò rỉ thì bảng kiểm rò rỉ phải báo HỎNG đúng dòng."""
import importlib, json, os, shutil, signal, subprocess, sys, tempfile, time
from pathlib import Path
import numpy as np, pandas as pd

CODE = Path(__file__).resolve().parent; GOI = CODE.parent; sys.path.insert(0, str(CODE)); sys.dont_write_bytecode = True
import gia_tho, gia_bang30                                          # noqa: E402
KQ = []; T0 = time.time()


def ghi(phan, ten, dat, them=""):
    KQ.append((phan, ten, bool(dat), str(them))); print(f"{'đạt      ' if dat else 'KHÔNG ĐẠT'} [{phan}] {ten}" + (f" — {them}" if them else ""), flush=True)


def chay(env, goi=GOI, cho=600, cwd=None):
    e = {k: v for k, v in os.environ.items() if not k.startswith("R18_")} | env; r = subprocess.run(["bash", str(goi / "chay.sh")], env=e, capture_output=True, text=True, timeout=cho, cwd=cwd); return r.returncode, r.stdout + r.stderr


def bang(env): return pd.read_parquet(Path(env["R18_RA"]) / "bang30.parquet").set_index(["cert", "year"])
def ma_ra(env): return json.loads((Path(env["R18_RA"]) / "NGUON.json").read_text())["tep_ra"]


def dap_an(goc, B):
    D = json.loads((goc / "dap_an.json").read_text()); sai = []
    for k, v in D.items():
        c, y = map(int, k.split("|")); r = B.ly_do_loai.get((c, y))
        if r != v: sai.append(f"{k}: phải là {v!r}, ra {r!r}")
    return len(D), sai


def doc_lap(env):
    r = subprocess.run([sys.executable, "-B", str(CODE / "ban_doc_lap.py")], env={**os.environ, **env}, capture_output=True, text=True); L = [x for x in r.stdout.splitlines() if x.startswith(("khớp", "LỆCH"))]; return r.returncode, len(L), [x for x in L if x.startswith("LỆCH")] or ([] if L else [r.stderr[-400:]])


# ------------------------------------------------------------------ B
def quan_tinh_gia(M4, ra, h):
    """quan_tinh_nong.json: so với bản viết riêng trong gia_bang30.py, và thử trên nhiệt giả biết trước quán tính."""
    q = json.loads((ra / "quan_tinh_nong.json").read_text()); G = np.load(ra / "G30.npz")["G"][:, :44]; H = pd.read_csv(ra / "hat.csv"); k = gia_bang30.do_quan_tinh(G, H.division, H.vi_do, H.kinh_do); T = ("hat_tru_vung_nam", "trung_binh_vung", "trung_binh_ca_nuoc")
    h("quán tính trễ 1–5 và tương quan theo khoảng cách: khớp bản viết riêng", all(np.allclose(q[t][c], k[t][c], atol=1e-9) for t in T for c in ("tho", "diem")) and len(q["theo_khoang_cach"]) == len(k["theo_khoang_cach"]) and all(np.isclose(a[c], b[c]) for a, b in zip(q["theo_khoang_cach"], k["theo_khoang_cach"]) for c in b) and all(np.isclose(q["do_lech_chuan"][c], k["do_lech_chuan"][c]) for c in k["do_lech_chuan"])); h("khoảng 95%: hai bản, hai dãy số ngẫu nhiên khác nhau, lệch dưới 0,02", all(abs(q["hat_tru_vung_nam"][c][i] - k["hat_tru_vung_nam"][c][i]) < .02 for c in ("lo", "hi") for i in range(5)))
    r = np.random.default_rng(7); n = 240; vi, kinh = r.uniform(32, 46, n), r.uniform(-104, -80, n); vung = np.array([f"{int(a > 39)}{int(b > -92)}" for a, b in zip(vi, kinh)]); R = np.linalg.cholesky(np.exp(-M4.khoang_cach(vi, kinh) / 250) + 1e-9 * np.eye(n))
    for rho in (0., .3, .5, .7):
        D, phu, SL = [], np.zeros(5), 60; cu = M4.SO_LAN; M4.SO_LAN = 300; that = rho ** np.arange(1, 6)
        for _ in range(SL):
            e = R @ r.standard_normal((n, 45)); X = e.copy()
            for t in range(1, 45): X[:, t] = rho * X[:, t - 1] + np.sqrt(1 - rho ** 2) * e[:, t]
            v = pd.factorize(vung)[0]; X = X - X.mean(1, keepdims=True); X = X - np.stack([X[v == j].mean(0) for j in range(4)])[v]; o, _ = M4.tuong_quan_tre(X); D.append(o["diem"]); phu += (np.array(o["lo"]) <= that) & (that <= np.array(o["hi"]))
        M4.SO_LAN = cu; tb = np.mean(D, 0); h(f"nhiệt giả có quán tính {str(rho).replace('.', ',')}: trung bình {SL} bộ của điểm giữa trễ 1 đúng tới 0,02" + (", khoảng 95% chứa số thật ở ít nhất 85% số bộ" if rho <= .5 else " (khoảng 95% hẹp hơn mức đúng, chỉ ghi lại)"), abs(tb[0] - rho) < .02 and (rho > .5 or phu[0] / SL >= .85), f"trễ 1: {tb[0]:.3f}, khoảng chứa số thật {phu[0] / SL:.0%}; trễ 2: {tb[1]:.3f}, {phu[1] / SL:.0%}")
    L = [M4.quan_tinh_nong(R @ r.standard_normal((n, 45)), vung, vi, kinh)["khop_khoang_cach"]["L_km"] for _ in range(8)]; h("tương quan theo khoảng cách: nhiệt giả tắt dần theo 250 km, trung bình 8 bộ của L sai không quá 15%", abs(np.mean(L) / 250 - 1) < .15, f"L trung bình {np.mean(L):.0f} km")


def tinh_tay(goc, env):
    B = bang(env); ra = Path(env["R18_RA"]); P = pd.read_parquet(ra / "co_phu.parquet").set_index(["cert", "year"]); X = pd.concat([pd.read_csv(f, dtype={"REPDTE": str}) for f in sorted((goc / "tho/fdic/tai_chinh").glob("fin_*.csv"))]).drop_duplicates(); X["y"] = X.REPDTE.str[:4].astype(int); X = X.set_index(["CERT", "y"]); g = lambda c, y, k: float(X.loc[(c, y), k]); gan = lambda a, b: abs(a - b) < 1e-9 * max(1, abs(b))
    s = lambda c, y: (g(c, y, "LNAG") + g(c, y, "LNREAG")) / g(c, y, "LNLSGR"); h = lambda t, d, v="": ghi("B", t, d, v)
    h("ô trống năm 1992 không phải 0, và nền phải liền ba năm: FS của 90003 = trung bình 1993, 1994, 1995", gan(B.FS[90003, 2000], (s(90003, 1993) + s(90003, 1994) + s(90003, 1995)) / 3) and B.nen_nam_cuoi[90003, 2000] == 1995); h("đứt báo cáo nhiều lần: nền của 90029 là 1997–1999", (B.nen_nam_dau[90029, 2005], B.nen_nam_cuoi[90029, 2005]) == (1997, 1999)); h("tỷ trọng ba năm gần của 90001 ở năm 2010 = trung bình 2006, 2007, 2008", gan(B.FS_t4_t2[90001, 2010], np.mean([s(90001, y) for y in (2006, 2007, 2008)]))); h("vốn: nền 1991–1993 và ở t−1 của 90001", gan(B.von_nen[90001, 1995], np.mean([g(90001, y, "EQ") / g(90001, y, "ASSET") for y in (1991, 1992, 1993)])) and gan(B.von_l1[90001, 2000], g(90001, 1999, "EQ") / g(90001, 1999, "ASSET")))
    N1, N6 = (pd.read_parquet(ra / f"{t}.parquet").set_index("cert") for t in ("nen_tu_2001", "nen_nua_sau")); h("nền của mẫu từ 2001 là 1997–1999, của nửa sau là 2006–2008 (90001)", gan(N1.FS[90001], np.mean([s(90001, y) for y in (1997, 1998, 1999)])) and gan(N6.FS[90001], np.mean([s(90001, y) for y in (2006, 2007, 2008)])) and (N1.vao_tu[90001], N6.vao_tu[90001]) == (2001, 2010)); h("nền chính của 90001 là 1991–1993, bản để so là 1992–1994", gan(B.FS[90001, 1995], np.mean([s(90001, y) for y in (1991, 1992, 1993)])) and gan(B.FS_9294[90001, 1995], np.mean([s(90001, y) for y in (1992, 1993, 1994)])))
    h("nợ xấu, xoá nợ, tỷ trọng: chia đúng mẫu số t−1", gan(B.NPL_tong[90001, 2000], 1e4 * g(90001, 2000, "NCLNLS") / g(90001, 1999, "LNLSGR")) and gan(B.NCO[90001, 2000], 1e4 * g(90001, 2000, "NTLNLS") / g(90001, 1999, "LNLSGR")) and gan(B.DSHR[90001, 2000], 100 * (s(90001, 2000) - s(90001, 1999))))
    nn = lambda c, a, b: 1e4 * (g(c, 2000, a) + g(c, 2000, b)) / g(c, 1999, "LNAG"); h("quá hạn vay NN: bộ cột nhỏ (90012), bộ cột thường (90013)", gan(B.NPL_nn[90012, 2000], nn(90012, "P9AGSM", "NAAGSM")) and gan(B.NPL_nn[90013, 2000], nn(90013, "P9AG", "NAAG"))); h("quá hạn vay NN: bộ thường thiếu một ô thì dùng trọn bộ nhỏ, không ghép chéo (90014); không báo thì trống (90015)", gan(B.NPL_nn[90014, 2000], nn(90014, "P9AGSM", "NAAGSM")) and np.isnan(B.NPL_nn[90015, 2000]))
    h("40% tiền gửi ở Puerto Rico: ghi 0,4 trước khi chuẩn hoá (90017)", abs(P.tp_khong_ghep[90017, 2000] - .4) < 1e-4, f"{P.tp_khong_ghep[90017, 2000]:.5f}"); h("trạng thái vay NN: 0→dương, dương→0, 0→dương (90020)", [B.trang_thai_A[90020, y] for y in (2003, 2004, 2005)] == ["0-duong", "duong-0", "0-duong"] and np.isnan(B.DLA[90020, 2004])); h("sáp nhập: có cờ dư nợ tăng trên 30% (90024), dòng vẫn ở trong mẫu", P.du_no_tang_tren_30[90024, 2006] == 1 and B.vao_mau[90024, 2006] == 1)
    h("đổi hạt trụ sở trong năm 2005: dòng 2005 còn ở Iowa, dòng 2006 ở Kansas; vĩ độ nền không đổi (90006)", (B.hq_state[90006, 2005], B.hq_state[90006, 2006]) == ("IA", "KS") and B.xs(90006).vi_do.nunique() == 1); h("đứt báo cáo năm 2010: năm 2011 không có số trễ, có cờ đứt năm (90007)", np.isnan(B.A_l1[90007, 2011]) and P.dut_nam[90007, 2011] == 1)
    import scipy.sparse as sp
    b = pd.read_parquet(ra / "bang30.parquet"); W = sp.load_npz(ra / "W30.npz").tocsr(); H = pd.read_csv(ra / "hat.csv", dtype={"fips": str}).fips.tolist(); w = lambda c, y: {H[j]: round(v, 3) for j, v in zip(*(lambda r: (r.indices, r.data))(W[int(b.index[(b.cert == c) & (b.year == y)][0])]))}
    h("trọng số lấy ở 30/6 năm t−1: dòng 2005 dùng tệp 2004 (70% Iowa, 30% Kansas), dòng 2006 dùng tệp 2005 (90006)", w(90006, 2005) == {"19001": .7, "20003": .3} and w(90006, 2006) == {"20003": 1.}); h("mã hạt cũ Bedford 51515 và Dade 12025 ghép về mã mới (90011, 90026)", w(90011, 2000) == {"51001": .5, "51019": .5} and w(90026, 2000) == {"12086": 1.})
    M4 = importlib.import_module("4_nong_mua"); v = np.array([[27.5], [28.], [28.4], [29.], [31.5]]); h("+1°C: ngày 27,5; 28; 28,4; 29; 31,5°C góp 0; 0; 0,4; 1; 1 → 2,4", gan(float((M4.do_ngay(v + 1) - M4.do_ngay(v))[0]), 2.4));
    tmax = np.load(goc / "nhom/tmax/county_daily_tmax_1981_2025.npy").astype(float); f = [x.zfill(5) for x in (goc / "nhom/tmax/weight_counties.csv").read_text().split()[1:]]; ng = pd.date_range("1981-01-01", "2025-12-31"); Z = np.load(ra / "G30.npz"); i, j = H.index("19001"), f.index("19001"); r = pd.read_parquet(goc / "nhom/ppt_county_year.parquet"); r = r[r.county_fips == "19001"].set_index("year").ppt_season
    h("số ngày trên 30°C năm 2003 của hạt 19001 đếm thẳng từ Tmax ngày; mưa 2003 = lệch so với trung bình 1981–1994, chia 100", Z["N30"][i, 22] == (tmax[ng.year == 2003, j] > 30).sum() and gan(float(Z["mua_z"][i, 22]), (r[2003] - r.loc[1981:1994].mean()) / 100)); DV = json.loads((ra / "don_vi.json").read_text()); q = tmax[ng.year <= 1994]; mm = ng.month[ng.year <= 1994]; q6 = q[(mm >= 4) & (mm <= 9)]
    h("+1°C, bản mỗi hạt nặng như nhau, tính thẳng từ Tmax ngày 1981–1994", gan(DV["de_so"]["moi_hat_nhu_nhau"]["do_ngay_1C"], float((np.maximum(q6 - 28, 0) - np.maximum(q6 - 29, 0)).sum(0).mean() / 14)) and gan(DV["de_so"]["moi_hat_nhu_nhau"]["ngay_gt30_1C"], float(((q > 29) & (q <= 30)).sum(0).mean() / 14)), f"{DV['de_so']['moi_hat_nhu_nhau']['do_ngay_1C']:.2f} độ–ngày")
    N = json.loads((ra / "hang_so.json").read_text()); h("hang_so.json có đủ tám khoá mà gói r14 đòi, đúng giá trị", {k: N.get(k) for k in ("nam_nen", "nam_thoi_tiet", "nam_don_vi", "nguong_chinh", "don_vi_mua", "mua_tru_trung_binh", "trong_so_tre", "ct_truoc_chuan_hoa")} == dict(nam_nen=[1991, 1993], nam_thoi_tiet=[1981, 1994], nam_don_vi=[1981, 1994], nguong_chinh=29, don_vi_mua="100mm", mua_tru_trung_binh=True, trong_so_tre=1, ct_truoc_chuan_hoa=True))
    DG = pd.read_csv(ra / "kiem/2_dut_gay.csv"); M = pd.read_parquet(ra / "muc_nam.parquet"); h("năm 2025 để ngoài: bảng đứt gãy dừng ở 2024; muc_nam trống vay nông nghiệp 2025 nhưng còn nợ xấu; không cặp năm nào khác bị trống theo", DG.nam.max() == 2024 and M[M.year == 2025].A.isna().all() and M[M.year == 2025].no_xau.notna().all() and M[(M.year == 2024) & (M.thuong_mai == 1)].A.notna().mean() > .9)
    quan_tinh_gia(M4, ra, h)
    C = pd.read_csv(ra / "ngo_dau_hat.csv", dtype={"fips": str}).set_index("fips"); h("USDA: hạt có số ngô bị che (39005) để trống, không phải 0", np.isnan(C.C["39005"]) and C.trang_thai["39005"] == "bị ẩn"); tt = C.trang_thai.value_counts(); h("USDA: có đủ sáu trạng thái, và chỉ hạt 'có số' mới có tỷ trọng", len(tt) == 6 and (C.C.notna() == (C.trang_thai == "có số")).all(), "; ".join(f"{k} {n}" for k, n in tt.items())); h("USDA: hạt bang không có ước tính đậu tương vẫn đọc được từ ngô (Montana)", C.loc[[f for f in C.index if f[:2] == "30"]].C.notna().any()); h("USDA: sổ của khu không khép thì hạt không có dòng là không biết, không phải 0 (13001)", np.isnan(C.C["13001"]) and C.trang_thai["13001"] == "sổ USDA không khép"); h("USDA: Maine, ngô chỉ có số của bang: không biết, không phải 0", C.loc[[f for f in C.index if f[:2] == "23"]].C.isna().all())
    co = [x for x in ("54001", "54003", "54005", "54007") if x in C.index]; cho = {"54001": 50 / 65, "54003": np.nan, "54005": (30 / 32 + 30 / 33) / 2, "54007": np.nan}
    h("USDA, tính tay: đủ mọi cây thì C là số đúng (54001); yến mạch giấu ít thì C là điểm giữa (54005); lúa mì giấu nhiều thì để trống, không phải 1 (54003, 54007)", len(co) == 4 and all(np.isclose(C.C[x], cho[x], equal_nan=True) for x in co) and gan(C.C_thap["54003"], .8) and gan(C.C_cao["54003"], 1.) and C.trang_thai["54003"] == "cây khác bị giấu quá nhiều"); bg = lambda s: C.loc[[x for x in C.index if x[:2] == s]]
    h("USDA: đậu tương của cả bang nằm trong dòng gộp nhiều khu (mã khu 98) là không biết, không phải 0 (Bắc Carolina)", bg("37").C.isna().all() and (bg("37").trang_thai == "chỉ có trong nhóm gộp").all()); h("USDA: cây chỉ có số bang chiếm quá 5% thì cả bang để trống (lạc ở Alabama); chiếm rất ít thì không (lúa mạch đen ở Illinois)", bg("01").C.isna().all() and bg("17").C.notna().any())
    h("bộ cột nợ xấu vay nông nghiệp: 90032 đổi từ bộ thường sang bộ nhỏ năm 2001, có cờ, và NPL_nn lấy đúng bộ mới", (P.bo_cot_nn[90032, 2000], P.bo_cot_nn[90032, 2001]) == ("thường", "nhỏ") and gan(B.NPL_nn[90032, 2001], 1e4 * (g(90032, 2001, "P9AGSM") + g(90032, 2001, "NAAGSM")) / g(90032, 2000, "LNAG"))); x = DG[(DG.nam == 2001)].set_index("nhom").lech_xa.fillna(""); h("bảng đứt gãy đánh dấu cặp 2000/2001 vì đổi bộ cột", "doi_bo_cot_thuong" in x["ngân hàng thương mại"], x["ngân hàng thương mại"])
    h("dư nợ bằng 0 cuối năm 2005: TL đọc là 0, không phải trống; mất đúng dòng 2005 và 2006 (90030)", B.TL[90030, 2005] == 0 and B.TL_l1[90030, 2006] == 0 and np.isnan(B.SHR[90030, 2005]) and [B.vao_mau[90030, y] for y in (2004, 2005, 2006, 2007)] == [1, 0, 0, 1]); h("trụ sở trống mã hạt ở báo cáo nền thứ ba: không có vĩ độ, loại vì thiếu biến nền (90031)", np.isnan(B.vi_do[90031, 1995]) and not np.isnan(B.FS[90031, 1995]))
    T = pd.read_csv(ra / "kiem/3_bang_cu.csv"); T = T[T.bang == "panel_v3"].assign(muc=lambda x: x.muc.str.strip()).set_index("muc").so_dong; h("so bảng cũ: dòng cài lệch được xếp đúng loại", T["lệch: không rõ"] == 0 and T["lệch: cả hai cùng khác"] == 0 and 0 < T["lệch: tổng dư nợ khác quá 0,1%, vay nông nghiệp như nhau"] <= 40 and 0 < T["lệch: vay nông nghiệp khác quá 0,1%, tổng dư nợ như nhau"] <= 25)


# ------------------------------------------------------------------ C, D
def sao(goc, dich):
    """Bản chép của bộ tệp giả, để làm hỏng mà không đụng bộ chính."""
    shutil.copytree(goc / "tho", dich / "tho"); shutil.copytree(goc / "nhom", dich / "nhom"); shutil.copy(goc / "LA_DU_LIEU_GIA.txt", dich); e = {"R18_GIA": "1"}
    for d in (goc / "moi_truong.sh").read_text().splitlines(): k, v = d[7:].split("=", 1); e[k] = v.strip('"').replace(str(goc), str(dich))
    return e


def chay_tiep(goc, env, lam):
    a = ma_ra(env); m, o = chay(env); ghi("C", "gọi lại chay.sh: tám bước đều dùng lại, tệp ra không đổi một byte", m == 0 and o.count("dùng lại") == 8 and {k: v for k, v in ma_ra(env).items() if k != "BAO_CAO_r18.md"} == {k: v for k, v in a.items() if k != "BAO_CAO_r18.md"})
    d = lam / "ngat"; d.mkdir(); e = sao(goc, d); p = subprocess.Popen(["bash", str(GOI / "chay.sh")], env={**{k: v for k, v in os.environ.items() if not k.startswith("R18_")}, **e}, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, start_new_session=True)
    for l in p.stdout:
        if "5_ngo_dau: bắt đầu" in l: os.killpg(p.pid, signal.SIGKILL); break                                    # chỉ nhóm tiến trình do chính phép thử này mở
    p.wait(); chua = not (Path(e["R18_RA"]) / "NGUON.json").exists(); m, o = chay(e); b = {k: v for k, v in ma_ra(e).items() if k != "BAO_CAO_r18.md" and not k.startswith("kiem/")}; ghi("C", "bị giết ở bước 5: chưa có NGUON.json; gọi lại thì dùng lại năm bước đầu, ra đúng kết quả cũ", chua and m == 0 and o.count("dùng lại") == 5 and b == {k: v for k, v in a.items() if k in b}, f"dùng lại {o.count('dùng lại')} bước")
    f = sorted((d / "tho/fdic/tai_chinh").glob("fin_2012*"))[-1]; cu = f.read_bytes(); f.write_text("\n".join(f.read_text().splitlines()[:-1]) + "\n"); m, o = chay(e); R = Path(e["R18_RA"]); k = subprocess.run([sys.executable, "-B", "-c", "import sys; from pathlib import Path; sys.path.insert(0, sys.argv[1]); import doc_r18; doc_r18.doc(Path(sys.argv[2]), gia=True)", str(CODE / "doi_chieu_p6"), str(R)], capture_output=True, text=True)
    ghi("C", "đã có kết quả trọn, đổi tệp vào cho hỏng rồi chạy lại: gói dừng, kết quả cũ mất NGUON.json, lời dừng nói rõ đó là bản cũ, bộ đọc của r14 từ chối", m != 0 and not (R / "NGUON.json").exists() and (R / "NGUON_cu.json").exists() and not (R / "BAO_CAO_r18.md").exists() and "lần chạy CŨ" in o and k.returncode != 0 and "NGUON.json" in k.stderr); f.write_bytes(cu); m, o = chay(e); ghi("C", "sửa lại tệp vào rồi chạy lại: ra đúng kết quả cũ, hết dấu bản cũ", m == 0 and (R / "NGUON.json").exists() and not (R / "NGUON_cu.json").exists() and all(v == a[t] for t, v in ma_ra(e).items() if t.endswith((".parquet", ".npz"))))
    t = {k: os.path.relpath(v, d) if v.startswith("/") else v for k, v in e.items()}; m, o = chay(t, cwd=d); ghi("C", "đặt mọi đường dẫn R18_* kiểu tương đối: đọc và ghi đúng cùng thư mục như khi đặt tuyệt đối", m == 0 and o.count("dùng lại") == 8 and str(R) in o and not (CODE / "tam").exists() and not (CODE / "ra").exists(), f"dùng lại {o.count('dùng lại')} bước")
    f = sorted((d / "tho/fdic/tai_chinh").glob("fin_2005*"))[0]; f.write_text(f.read_text().replace('"IOWA"', '"X"') + ""); os.utime(f, (1, 1)); r = subprocess.run([sys.executable, "-B", str(CODE / "6_bang.py")], env={**os.environ, **e}, capture_output=True, text=True); ghi("C", "tệp vào đổi sau khi kiểm: bước lẻ tự dừng", r.returncode == 2 and "đã đổi hoặc mất" in r.stdout)
    q = subprocess.run([sys.executable, "-B", str(CODE / "khoa.py"), str(d / "tam/khoa.lock"), "sleep", "0"], env={**os.environ, **e}); giu = subprocess.Popen([sys.executable, "-B", str(CODE / "khoa.py"), str(d / "tam/khoa.lock"), "sleep", "20"]); time.sleep(1); m, o = chay(e); giu.kill(); giu.wait(); ghi("C", "hai lần chạy cùng lúc: lần thứ hai tự dừng", q.returncode == 0 and m == 4 and "đang chạy ở một cửa sổ khác" in o)


def cong(goc, lam):
    fin, sod = "tho/fdic/tai_chinh/fin_20100101", "tho/sod/api/"; d = lam / "cong"; d.mkdir(); e = sao(goc, d); F = lambda y, t="00000": d / f"tho/fdic/tai_chinh/fin_{y}1231_{t}.csv"

    def thu(ten, tep, sua, cau):
        cu = tep.read_bytes() if tep.exists() else None; sua(tep); m, o = chay(e); ghi("D", ten, m != 0 and "CHƯA XONG" in o and all(c in o for c in cau), next((x[9:150] for x in o.splitlines() if "DỪNG:" in x), "")); tep.write_bytes(cu)
    dong = lambda p: p.read_text().splitlines()
    thu("thiếu báo cáo FDIC 2023: nói thiếu gì và in lệnh tải", F(2023), lambda p: p.unlink(), ["thiếu", "fin_20231231", "tai_bo_sung.py"]); thu("cùng CERT, cùng năm, số khác nhau: dừng, không tự chọn", F(2010), lambda p: p.write_text("\n".join(dong(p) + [dong(p)[1].replace('"NM"', '"SM"').replace('"N"', '"SM"') if '"SM"' not in dong(p)[1] else dong(p)[1].replace('"SM"', '"NM"')]) + "\n"), ["cùng CERT nhưng số khác nhau"])
    thu("tệp FDIC tải thiếu dòng", F(2012), lambda p: p.write_text("\n".join(dong(p)[:-1]) + "\n"), ["FDIC báo"]); s = d / "tho/sod/api/sod_2010_000000.csv"; thu("tệp chi nhánh tải thiếu dòng", s, lambda p: p.write_text("\n".join(dong(p)[:-1]) + "\n"), ["FDIC báo"]); y = d / "tho/fdic/tu_dien_risview_properties.yaml"; thu("mã trường đổi nghĩa trong từ điển FDIC", y, lambda p: p.write_text(p.read_text().replace("RE AGRICULTURAL", "RE CONSTRUCTION")), ["LNREAG", "có thể đã đổi nghĩa"])
    h = Path(e["R18_NHIET"]); thu("bảng nhiệt khác Tmax ngày", h, lambda p: (lambda x: x.assign(gdd_ex29=np.where((x.year == 2012) & (x.county_fips == "19001"), x.gdd_ex29 + 1, x.gdd_ex29)).to_parquet(p))(pd.read_parquet(p)), ["không khớp bảng nhiệt"]); r = Path(e["R18_MUA"]); thu("bảng mưa thiếu một hạt–năm", r, lambda p: pd.read_parquet(p).iloc[1:].to_parquet(p), ["bảng mưa", "thiếu 1 ô"]); u = next((d / "tho/nass").glob("*.gz")); thu("tệp USDA bị cụt", u, lambda p: p.write_bytes(p.read_bytes()[:-5000]), ["đọc tệp USDA bị lỗi"])
    m, o = chay({k: v for k, v in e.items() if k != "R18_GIA"}); ghi("D", "dữ liệu giả mà quên khai là giả: dừng", m != 0 and "là dữ liệu GIẢ nhưng" in o); m, o = chay({k: v for k, v in e.items() if k not in ("R18_TAM", "R18_RA")} | {"R18_TAM": str(d / "tam3")}); ghi("D", "dữ liệu giả mà để thư mục kết quả mặc định: dừng", m != 0 and "phải đặt R18_TAM và R18_RA" in o); m, o = chay(e | {"R18_PANEL_V3": str(d / "khong_co.parquet")}); t = (Path(e["R18_RA"]) / "BAO_CAO_r18.md").read_text() if m == 0 else ""; ghi("D", "thiếu bảng cũ của nhóm: vẫn chạy, báo cáo ghi 'chưa so được'", m == 0 and "chưa so được" in t)


# ------------------------------------------------------------------ E
HONG = [  # (lỗi, tệp, đoạn đúng, đoạn sai, dòng của bảng kiểm rò rỉ phải HỎNG; "" là lỗi không thuộc loại rò rỉ)
    ("ô vay nông nghiệp trống bị coi là 0", "1_ngan_hang.py", "A=x.LNAG + x.LNREAG,", "A=x.LNAG.fillna(0) + x.LNREAG.fillna(0),", ""), ("nền được phép chạm năm t−1", "6_bang.py", "~(B.nen_nam_cuoi < B.year - 1)", "~(B.nen_nam_cuoi < B.year)", "1"), ("cờ cộng đồng lấy ở năm t", "6_bang.py", "x.cb_l1 != 1,", "x.cb != 1,", "1"),
    ("loại ngân hàng xét ở năm t", "6_bang.py", "x.tm_l1 != 1,", "x.tm != 1,", "1"), ("trễ là báo cáo liền trước, không phải đúng năm t−1", "6_bang.py", 'b = d.assign(nam=d.nam + 1)', 'b = d.assign(nam=d.sort_values(["cert", "nam"]).groupby("cert").nam.shift(-1).fillna(9999).astype(int))', ""), ("trọng số lấy 30/6 năm t", "6_bang.py", "W0.assign(nam=W0.nam_sod + 1)", "W0.assign(nam=W0.nam_sod)", "1"),
    ("nền ghép ba báo cáo không liền nhau", "2_nen.py", "return (g.shift(-1) == q.nam + 1) & (g.shift(-2) == q.nam + 2)", "return g.shift(-2) <= q.nam + 3", ""), ("tỷ trọng ba năm gần có chứa năm t−1", "2_nen.py", "nam=x.nam + 4", "nam=x.nam + 3", "1"), ("chuẩn hoá biến nền trên mọi ngân hàng từng vào mẫu", "6_bang.py", "HS = {NEN_CHINH: hang_so.chuan(n1, goc)}", "HS = {NEN_CHINH: hang_so.chuan(n1, sorted(set(B[s].cert)))}", "2"),
    ("nền nửa sau chạm năm t−1", "6_bang.py", "N.nen_nam_cuoi + 2)", "N.nen_nam_cuoi + 1)", "1"), ("mức thường của mưa lấy năm của mẫu 1995–2024", "hang_so.py", "s = np.isin(nam, list(NAM_HS)); tb, sd", "s = np.isin(nam, list(NAM)); tb, sd", "2"), ("mưa chia độ lệch chuẩn thay vì 100 mm", "4_nong_mua.py", "mua_z=lm / 100", "mua_z=lm / C.mua_sd_mm.to_numpy()[:, None]", "2"),
    ("+1°C tính trên các năm của mẫu", "hang_so.py", 's = np.isin(K["nam"], list(NAM_HS)); nam =', 's = np.isin(K["nam"], list(NAM)); nam =', "2"), ("+1°C tính cả năm thay vì tháng 4–9", "4_nong_mua.py", "dG[:, t] = do_ngay(v + 1) - G[:, t]", "dG[:, t] = do_ngay(ca + 1) - do_ngay(ca)", ""), ("số ngày thêm trên 30°C chỉ đếm tháng 4–9", "4_nong_mua.py", "dN[:, t] = ((ca > 29) & (ca <= 30)).sum(0)", "dN[:, t] = ((v > 29) & (v <= 30)).sum(0)", ""),
    ("quán tính của nhiệt đọc cả năm 2025", "4_nong_mua.py", "list(NAM_QT)", "list(NAM_G)", "6"), ("quán tính: quên trừ trung bình vùng × năm", "4_nong_mua.py", "X = Y - V[v];", "X = Y;", "5"), ("bảng số tuyệt đối để lộ vay nông nghiệp 2025", "6_bang.py", "MN.loc[g25, VN] = np.nan", "pass", "6"), ("ngô–đậu tương tính cả năm gốc 1994", "chung.py", "CUA_SO_CAY = {m: range(m, m + SO_BC_NEN)", "CUA_SO_CAY = {m: range(m, m + SO_BC_NEN + (m == NEN_CHINH))", ""),
    ("phần không ghép được tính sau khi chuẩn hoá", "6_bang.py", 'P["tp_khong_ghep"] = 1 - P.tien_ghep / P.tien_gui.where(P.tien_gui > 0)', 'P["tp_khong_ghep"] = 0. * P.tien_gui', ""), ("Connecticut nhận theo mã cũ, bỏ sót mã mới", "6_bang.py", 'm.fips_goc.str[:2] == "09"', 'm.fips_goc.isin(["09001", "09003"])', "CT"), ("quên đổi mã hạt", "chung.py", "def doi_ma(f): return f.replace({k: v[0] for k, v in DOI_MA.items()})", "def doi_ma(f): return f", ""),
    ("USDA: hạt trong nhóm gộp coi là 0", "5_ngo_dau.py", 'return "gop", vo_han(gop[k])', 'return "khong", 0.', ""), ("USDA: không kiểm sổ khép kín", "5_ngo_dau.py", 'return ("khong", 0.) if khep(lech_khu(k), ke.get(k, (0, 0))[1]) else ("ho", vo_han(lech_khu(k)))', 'return "khong", 0.', ""),
    ("USDA: bỏ qua dòng gộp nhiều khu (mã khu 98)", "5_ngo_dau.py", 'if k98 in TK: return "gop_khu", vo_han(TK[k98])', 'pass', ""), ("USDA: cây khác bị giấu coi là 0", "5_ngo_dau.py", "sum(v for t, v in khac if t != \"chi_bang\")", "0.", ""), ("USDA: không xét cây chỉ có số bang", "5_ngo_dau.py", "D.append((*(\"ho\" if tt(c)[0] == \"chi_bang\" else tt(c)[0] for c in NGO_DAU), sum(v for t, v in khac if t != \"chi_bang\"), le.get((s, y), 0.)))", "D.append((*(\"ho\" if tt(c)[0] == \"chi_bang\" else tt(c)[0] for c in NGO_DAU), sum(v for t, v in khac if t != \"chi_bang\"), 0.))", ""),
    ("quên loại dòng dư nợ bằng 0", "6_bang.py", "~((B.TL > 0) & (B.TL_l1 > 0))", "~(B.TL_l1 >= 0)", ""), ("quên loại dòng thiếu vĩ độ nền", "6_bang.py", 'B[["FS", "quy_mo_nen", "thanh_khoan_nen", "vi_do"]].isna()', 'B[["FS", "quy_mo_nen", "thanh_khoan_nen"]].isna()', ""), ("quá hạn: ghép chéo hai bộ cột", "1_ngan_hang.py", "np.where(a, x.P9AG + x.NAAG, np.where(b, x.P9AGSM + x.NAAGSM, np.nan))", "(x.P9AG.fillna(x.P9AGSM) + x.NAAG.fillna(x.NAAGSM)).to_numpy()", ""),
    ("C0 lấy ở năm cuối của ngân hàng trong mẫu", "6_bang.py", 'dau = B[s].sort_values(["cert", "year"]).drop_duplicates("cert")', 'dau = B[s].sort_values(["cert", "year"]).drop_duplicates("cert", keep="last")', "")]
BUOC_LE = ["0_kiem_tep", "1_ngan_hang", "2_nen", "3_dia_ban", "4_nong_mua", "5_ngo_dau", "6_bang", "7_kiem"]


def lam_hong(goc, env, lam):
    def ban_hong(i, tep, cu, moi):
        g = lam / f"hong{i}"; g.mkdir(); shutil.copytree(CODE, g / "code", ignore=shutil.ignore_patterns("__pycache__")); shutil.copy(GOI / "chay.sh", g); p = g / "code" / tep; s = p.read_text(encoding="utf-8"); p.write_text(s.replace(cu, moi), encoding="utf-8"); return g, s.count(cu)
    for i, (ten, tep, cu, moi, dong) in enumerate(HONG):
        g, n = ban_hong(i, tep, cu, moi)
        if n != 1: ghi("E", ten, False, f"phép thử đã cũ: đoạn cần thay xuất hiện {n} lần trong {tep}"); continue
        e = env | {"R18_TAM": str(g / "tam"), "R18_RA": str(g / "ra")}; o, m = "", 0                       # chạy từng bước, bỏ bước gài rò rỉ, để thấy chính bảng kiểm bắt lỗi
        for b in BUOC_LE:
            r = subprocess.run([sys.executable, "-B", f"{b}.py"], cwd=g / "code", env={**{k: v for k, v in os.environ.items() if not k.startswith("R18_")}, **e}, capture_output=True, text=True); o += r.stdout + r.stderr; m = r.returncode
            if m: break
        if dong:
            f = g / "tam/kiem/ro_ri.csv"; h = pd.read_csv(f, dtype=str).query("ket_qua == 'HỎNG'") if f.exists() else pd.DataFrame(dict(dong=[], phep=[])); ghi("E", f"rò rỉ: {ten}", m == 2 and dong in set(h.dong), f"cần HỎNG ở dòng {dong}; bảng kiểm báo HỎNG ở dòng {', '.join(sorted(set(h.dong))) or '(không)'}, gói dừng"); continue
        if m: c = next((x[9:130] for x in o.splitlines() if "DỪNG:" in x), "dừng, không có lời giải thích"); ghi("E", ten, "DỪNG:" in o, f"gói tự dừng: {c}"); continue
        shutil.copytree(g / "tam/ra", g / "ra"); shutil.copytree(g / "tam/kiem", g / "ra/kiem"); _, sai = dap_an(goc, bang(e)); _, _, lech = doc_lap(e); ghi("E", ten, bool(sai or lech), f"đáp án ghi tay bắt {len(sai)}, bản độc lập bắt {len(lech)} mục")
    g, _ = ban_hong("_gai", "hang_so.py", 's = np.isin(K["nam"], list(NAM_HS)); nam =', 's = np.isin(K["nam"], list(NAM)); nam ='); m, o = chay(env | {"R18_TAM": str(g / "tam"), "R18_RA": str(g / "ra")}, g); ghi("E", "code có rò rỉ mà chạy bằng chay.sh: dừng ngay ở bước thử gài, trước khi đọc báo cáo ngân hàng nào", m != 0 and "bảng kiểm rò rỉ HỎNG trên dữ liệu giả" in o and "1_ngan_hang: bắt đầu" not in o)


def bo_doc_p6(env, gia, lam):
    """Bộ đọc của gói r14, chép nguyên văn, phải đọc được tệp ra của gói và tệp của gia_bang30.py."""
    P = CODE / "doi_chieu_p6"
    for ten, ra in (("tệp do gói dựng", env["R18_RA"]), ("tệp của gia_bang30.py", str(gia))):
        r = subprocess.run([sys.executable, "-B", "-c", "import sys; from pathlib import Path; sys.path.insert(0, sys.argv[1]); import doc_r18; b, m, u, a = doc_r18.doc(Path(sys.argv[2]), gia=True); print('XONG', len(b), int(b.vao_mau.sum()))", str(P), ra], capture_output=True, text=True); x = next((l.split() for l in r.stdout.splitlines() if l.startswith("XONG")), None); n = int(pd.read_parquet(Path(ra) / "bang30.parquet").vao_mau.sum()); ghi("A", f"bộ đọc của gói r14 đọc trọn {ten}, giữ đủ mọi dòng của mẫu", r.returncode == 0 and x is not None and int(x[1]) == n, f"{x[1] if x else r.stderr[-200:]} dòng")
    g = Path(env["R18_TMAX_NGAY"]); r = subprocess.run([sys.executable, "-B", str(P / "tao_n30.py"), str(g / "county_daily_tmax_1981_2025.npy"), str(g / "weight_counties.csv"), str(Path(env["R18_RA"]) / "hat.csv"), str(lam / "n30p6")], capture_output=True, text=True); a = np.load(lam / "n30p6/N30.npz")["N30"] if r.returncode == 0 else None; ghi("A", "số ngày trên 30°C trùng công cụ tao_n30.py của gói r14, mọi hạt, 1981–2024", a is not None and np.array_equal(a, np.load(Path(env["R18_RA"]) / "G30.npz")["N30"][:, :44]))


def giao_dien(env, lam):
    a = lam / "bang30"; gia_bang30.sinh(a); r = Path(env["R18_RA"]); ch = importlib.import_module("chung"); x, y = pd.read_parquet(a / "bang30.parquet"), pd.read_parquet(r / "bang30.parquet"); k = lambda d: {c: ("số" if pd.api.types.is_numeric_dtype(d[c]) else "chữ") for c in d}
    ghi("A", "gia_bang30.py: đúng tên tệp, cột, thứ tự cột, kiểu của bảng do gói dựng", k(x) == k(y) and list(x) == list(y) == ch.COT_BANG and list(pd.read_parquet(a / "nen_nua_sau.parquet")) == list(pd.read_parquet(r / "nen_nua_sau.parquet")) == ch.COT_NUA and list(pd.read_csv(a / "hat.csv")) == list(pd.read_csv(r / "hat.csv")) and set(np.load(a / "G30.npz").files) == set(np.load(r / "G30.npz").files) and list(pd.read_parquet(a / "nen_tu_2001.parquet")) == ch.COT_NUA and all(list(pd.read_parquet(a / t)) == list(pd.read_parquet(r / t)) for t in ("muc_nam.parquet", "de_danh_2025.parquet")) and list(pd.read_csv(a / "hang_so_hat.csv")) == list(pd.read_csv(r / "hang_so_hat.csv")) and set(pd.read_parquet(a / "co_phu.parquet")) <= set(pd.read_parquet(r / "co_phu.parquet")) and gia_bang30.LY_DO == ch.LY_DO and all((a / t).exists() and (r / t).exists() for t in [*ch.TEP_RA, "hang_so.json", "quan_tinh_nong.json", "NGUON.json"]) and set(json.loads((a / "quan_tinh_nong.json").read_text())) <= set(json.loads((r / "quan_tinh_nong.json").read_text())) and all({"do_ngay_1C", "ngay_gt30_1C"} <= set(json.loads((q / "don_vi.json").read_text())) for q in (a, r))); return a


TEN = {"A": "Chạy trọn, đáp án ghi tay, bản độc lập", "B": "Tính tay", "C": "Chạy lại, bị ngắt, đổi tệp", "D": "Cổng: tệp hỏng thì dừng", "E": "Cố ý làm hỏng code"}


def viet():
    hong = [x for x in KQ if not x[2]]; W = ["# Tự kiểm r18", "", "**DỮ LIỆU GIẢ. Mọi số trong tệp này đến từ tệp gốc giả, chỉ để biết code đúng. Không số nào là kết quả.**", "", f"Tệp này do `code/tu_kiem.py` sinh ra lúc {time.strftime('%d/%m/%Y %H:%M:%S')}, mất {time.time() - T0:.0f} giây. Kết quả: **{len(KQ) - len(hong)}/{len(KQ)} phép đạt**" + ("." if not hong else f"; KHÔNG ĐẠT: {'; '.join(x[1] for x in hong)}."), "",
        "## Đã kiểm cái gì, bằng cách nào", "", "- **Tệp gốc giả** (`gia_tho.py`): đúng tên, cột, dấu nháy, ô trống của tệp thật, kèm 32 ngân hàng bẫy, phủ đủ mười lý do loại, và các hạt USDA tính tay. Mỗi bẫy có đáp án ghi tay trước khi chạy.", "- **Bản độc lập** (`ban_doc_lap.py`): viết lại cả gói từ tệp gốc tới bảng cuối bằng từ điển và vòng lặp, không dùng chung một hàm nào. So từng ô.", "- **Tính tay**: vài con số tính thẳng từ tệp gốc trong `tu_kiem.py`.", "- **Bộ đọc của gói r14** (`doi_chieu_p6/doc_r18.py`, chép nguyên văn từ gói của Hữu Anh): phải đọc trọn tệp ra. Bộ này do người khác viết.", "- **Làm hỏng code**: cài từng lỗi dễ mắc vào một bản chép của gói. Phép kiểm phải bắt được lỗi đó. Lỗi thuộc loại rò rỉ thì bảng kiểm rò rỉ phải báo HỎNG đúng dòng và gói phải dừng.", "- **Giới hạn:** bản chính và bản độc lập do cùng một người viết và cùng theo một đặc tả. Hiểu sai đặc tả theo cùng một kiểu thì cả hai cùng sai. Vì vậy nhóm có thêm một bản do đồng đội viết lại từ `DAC_TA.md`.", ""]
    for p, t in TEN.items():
        W += [f"## {p}. {t}", "", "| Phép kiểm | Kết quả | Ghi chú |", "|---|---|---|"] + [f"| {a} | {'đạt' if d else '**KHÔNG ĐẠT**'} | {m.replace('|', '/')} |" for q, a, d, m in KQ if q == p] + [""]
    f = GOI / "TU_KIEM_phan_sau.md"; (GOI / "TU_KIEM.md").write_text("\n".join(W) + "\n" + (f.read_text(encoding="utf-8") if f.exists() else ""), encoding="utf-8"); return not hong


def main():
    lam = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(tempfile.mkdtemp(prefix="r18_tu_kiem_")); lam.mkdir(parents=True, exist_ok=True)
    if any(lam.iterdir()): sys.exit(f"DỪNG: {lam} không trống. Chọn thư mục khác.")
    print(f"thư mục làm việc: {lam}"); ds = []
    for hg, nh in ((1, 420), (2, 260)):
        g = lam / f"bo{hg}"; env, *_ = gia_tho.sinh(g, hg, nh); m, o = chay(env); ghi("A", f"bộ giả {hg}: chay.sh chạy trọn", m == 0 and "== XONG" in o, "" if m == 0 else o[-300:])
        if m: viet(); sys.exit(1)
        n, sai = dap_an(g, bang(env)); ghi("A", f"bộ giả {hg}: {n} đáp án ghi tay", not sai, "; ".join(sai[:3])); m, n, l = doc_lap(env); ghi("A", f"bộ giả {hg}: khớp bản độc lập ở {n} mục", m == 0 and not l, "; ".join(l[:3])); ds.append((g, env))
    g, env = ds[0]; t = (Path(env["R18_RA"]) / "BAO_CAO_r18.md").read_text(); N = json.loads((Path(env["R18_RA"]) / "NGUON.json").read_text()); ghi("A", "báo cáo ghi DỮ LIỆU GIẢ, ngày giờ, mã lần chạy, mã băm của mọi tệp code và mọi tệp vào", "**DỮ LIỆU GIẢ" in t and N["ma_lan_chay"] in t and all(v in t for v in N["code"].values()) and all(x["sha256"] in t for x in N["tep_vao"]))
    g3 = lam / "bo3"; e3, *_ = gia_tho.sinh(g3, 1, 60); m, o = chay(e3); doc = lambda e: (Path(e["R18_RA"]) / "quan_tinh_nong.json").read_bytes(); ghi("A", "có sẵn tệp chi nhánh 2024 nhưng gói không đọc", list((g / "tho/sod/api").glob("sod_2024_*")) and not any("2024" in x["ten"] for x in N["tep_vao"] if x["nhom"] == "chi nhánh")); ghi("A", "cùng nhiệt, ngân hàng khác hẳn: quan_tinh_nong.json không đổi một byte (không đọc số nào của ngân hàng)", m == 0 and doc(e3) == doc(env) and len(bang(e3)) != len(bang(env)), "" if m == 0 else o[-200:])
    bo_doc_p6(env, giao_dien(env, lam), lam); tinh_tay(g, env); chay_tiep(g, env, lam); cong(g, lam); lam_hong(g, env, lam); ok = viet(); print(f"{sum(x[2] for x in KQ)}/{len(KQ)} đạt. Đã viết {GOI / 'TU_KIEM.md'}"); sys.exit(0 if ok else 1)


if __name__ == "__main__": main()
