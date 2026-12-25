"""thu_du_lieu.py [thư_mục_nháp] [--nhanh] — thử phần dữ liệu (0_, 1_, 2_, 3_) trên DỮ LIỆU GIẢ do gia_tep.py sinh. Không đọc dữ liệu thật.

1. Công thức: GDD, EDD với nhiệt không đổi; so với tích phân mịn và với cách đếm từng điểm viết riêng; trọng số chi nhánh × GDP với số tính tay.
2. Chạy cả đường ống từ tệp thô giả rồi so từng bảng, từng cột với đáp án trong dap_an/ (đáp án tính bằng code riêng trong gia_tep.py).
3. Bộ tệp giả không có nhiễu: hồi quy bằng code viết riêng ở đây trên các bảng dựng được phải trả lại đúng tác động đã cài.
4. Phá từng tệp một: code phải dừng và nói đúng chỗ hỏng. Ngắt giữa chừng rồi chạy tiếp phải ra đúng bảng cũ.
Kết quả ghi ở <thư_mục_nháp>/thu_du_lieu.csv. Mã thoát 0 = mọi phép đạt. Bản đủ khoảng 5 phút. --nhanh, khoảng một phút: chỉ làm mục 1, 2, 3 trên bộ nhỏ không nhiễu, bỏ bộ 600 hạt, 3.000 ngân hàng và bỏ mục 4."""
import importlib.util, json, math, os, re, shutil, signal, subprocess, sys, tempfile, time
from pathlib import Path
import numpy as np, pandas as pd

O = Path(__file__).resolve().parent; KQ = []; doi_so = [a for a in sys.argv[1:] if not a.startswith("--")]; NHAP = Path(doi_so[0] if doi_so else tempfile.mkdtemp(prefix="r15_thu_")).resolve(); NHANH = "--nhanh" in sys.argv
if (Path.home() / "Downloads/r15_dung_lai_sat").resolve() in [NHAP, *NHAP.parents]: sys.exit("DỪNG: không thử trong thư mục dữ liệu thật.")
NHAP.mkdir(parents=True, exist_ok=True); sys.path.insert(0, str(O))
for k in [k for k in os.environ if k.startswith("R15_")]: del os.environ[k]                 # không để lẫn đường dẫn của cửa sổ Terminal đang mở
os.environ |= {"R15_GIA": "1", "R15_THO": str(NHAP / "khong_co/tho"), "R15_TAM": str(NHAP / "tam_cong_thuc"), "R15_RA": str(NHAP / "ra_cong_thuc")}


def ket(ten, mong, ra, dat):
    KQ.append(dict(phep_thu=ten, phai_ra=str(mong), da_ra=str(ra), dat=bool(dat))); print(f"{'ĐẠT      ' if dat else 'KHÔNG ĐẠT'} {ten}: phải ra {mong}; đã ra {ra}", flush=True)
    pd.DataFrame(KQ).assign(du_lieu="DỮ LIỆU GIẢ").to_csv(NHAP / "thu_du_lieu.csv", index=False)


def nap(ten):
    s = importlib.util.spec_from_file_location("t_" + ten[0], O / ten); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


def gia(thu_muc, *ds):
    r = subprocess.run([sys.executable, "-B", str(O / "gia_tep.py"), str(thu_muc), *ds], capture_output=True, text=True)
    if r.returncode: sys.exit(f"gia_tep.py hỏng:\n{r.stdout[-2000:]}{r.stderr[-3000:]}")


def mt(g, **them):
    e = {k: v for k, v in os.environ.items() if not k.startswith("R15_")}
    for d in (Path(g) / "moi_truong.sh").read_text(encoding="utf-8").splitlines(): k, v = d.replace("export ", "").split("=", 1); e[k] = v.strip('"')
    e |= {k: str(v) for k, v in them.items()}; return {k: v for k, v in e.items() if v != "BO"}


def chay(e, *lenh):
    r = subprocess.run([sys.executable, "-B", str(O / lenh[0]), *lenh[1:]], capture_output=True, text=True, env=e); return r.returncode, r.stdout + "\n".join(l for l in r.stderr.splitlines() if "sysctlbyname" not in l)


# ================================================================== 1. công thức
def cong_thuc():
    N, W, C = nap("2_nhiet.py"), nap("3_trong_so.py"), sys.modules["chung"]
    def tinh(a, b, s): B, L = N.dem_bac(np.atleast_2d(a), np.atleast_2d(b), np.atleast_2d(s)); return {k: float(v[0]) for k, v in N.do_ngay(B, L, "x").items()}
    for ngay in (365, 366):
        for T, g, e in ((25., 15, 0), (35., 20, 5), (10., 0, 0), (30., 20, 0), (9., 0, 0), (60., 20, 30), (-20., 0, 0)):
            v = np.full(ngay, T); r = tinh(v, v, v); g1, e1 = min(max(T + 1 - 10, 0), 20), min(max(T + 1 - 30, 0), 30); lech = max(abs(r["gdd_x"] - g * ngay), abs(r["edd_x"] - e * ngay), abs(r["gdd_lt_x"] - g * ngay), abs(r["edd_lt_x"] - e * ngay), abs(r["gdd_x_p1"] - g1 * ngay), abs(r["edd_x_p1"] - e1 * ngay), abs(r["gdd_lt_x_p1"] - g1 * ngay), abs(r["edd_lt_x_p1"] - e1 * ngay))
            if ngay == 365 or T in (25., 35.): ket(f"Nhiệt không đổi {T:g}°C, {ngay} ngày: GDD, EDD, và sau +1°C", f"{g * ngay}, {e * ngay}; sau +1°C {g1 * ngay:g}, {e1 * ngay:g}", f"{r['gdd_x']:.10g}, {r['edd_x']:.10g}; {r['gdd_x_p1']:.10g}, {r['edd_x_p1']:.10g}", lech < 1e-7)
    v = np.full(365, 25.4); r = tinh(v, v, v); ket("Nhiệt không đổi 25,4°C: đếm theo bậc làm tròn lên, bản liên tục thì không", "16 và 15,4 mỗi ngày", f"{r['gdd_x'] / 365:.10g} và {r['gdd_lt_x'] / 365:.10g}", abs(r["gdd_x"] / 365 - 16) < 1e-9 and abs(r["gdd_lt_x"] / 365 - 15.4) < 1e-9)
    # ngày ngẫu nhiên: so với tích phân mịn và với vòng lặp từng điểm
    r = np.random.default_rng(3); n = 3000; a = r.uniform(-15, 28, n); b = a + r.uniform(0, 22, n); s = a + r.normal(0, 4, n); b[:50] = a[:50] - 1; m = 4000; u = (1 - np.cos(np.pi * (np.arange(m) + .5) / m)) / 2; xa = {}
    for c, (h, H) in dict(gdd_lt_x=(10, 30), edd_lt_x=(30, 60), gdd_lt_x_p1=(9, 29), edd_lt_x_p1=(29, 59)).items(): xa[c] = np.array([(np.clip(p + (q - p) * u, h, H).mean() + np.clip(q + (t - q) * u, h, H).mean()) / 2 - h for p, q, t in zip(a, b, s)])
    B, L = N.dem_bac(a[:, None], b[:, None], s[:, None]); R = N.do_ngay(B, L, "x"); d = max(float(np.max(np.abs(R[c] - xa[c]) - np.abs(s - a) / 192)) for c in xa); ket("3.000 ngày ngẫu nhiên, 96 điểm một ngày so với tích phân 8.000 điểm", "lệch không quá |Tmin mai − Tmin nay|/192 + 0,02", f"vượt phần đầu nhiều nhất {d:.4f}", d < .02)
    doi = np.r_[R["gdd_x"] - R["gdd_lt_x"], R["edd_x"] - R["edd_lt_x"]]; trong = (np.minimum(np.minimum(a, b), s) > 10) & (np.maximum(np.maximum(a, b), s) < 30); tb = float((R["gdd_x"] - R["gdd_lt_x"])[trong].mean()); ket("Phần dôi do đếm theo bậc 1°C, mỗi ngày", "từ 0 đến 1; trung bình gần 0,5 khi cả ngày nằm trong 10–30°C", f"từ {doi.min():.3f} đến {doi.max():.3f}; trung bình {tb:.3f}", doi.min() > -1e-9 and doi.max() <= 1 and abs(tb - .5) < .05)
    def tung_diem(p, q, t):
        g = e = gb = 0
        for i in range(96):
            x, y, j = (p, q, i) if i < 48 else (q, t, i - 48); k = math.ceil(round(x + (y - x) * (1 - math.cos(math.pi * j / 48)) / 2, 9)) - 1
            if k >= 10: g += min(k - 10 + 1, 20); gb += k - 10 + 1 if k < 30 else 0
            if k >= 30: e += min(k - 30 + 1, 30)
        return g / 96, e / 96, gb / 96
    q = np.array([tung_diem(*z) for z in zip(a[:600], b[:600], s[:600])]); q1 = np.array([tung_diem(*z) for z in zip(a[:600] + 1, b[:600] + 1, s[:600] + 1)]); d = max(np.abs(q[:, 0] - R["gdd_x"][:600]).max(), np.abs(q[:, 1] - R["edd_x"][:600]).max(), np.abs(q[:, 2] - R["gdd_b_x"][:600]).max(), np.abs(q1[:, 0] - R["gdd_x_p1"][:600]).max(), np.abs(q1[:, 1] - R["edd_x_p1"][:600]).max()); ket("600 ngày, công thức tr. 15 của JIO tính bằng vòng lặp từng điểm, kể cả sau +1°C", "trùng", f"lệch nhiều nhất {d:.1e}", d < 1e-9)
    # trọng số
    s = pd.DataFrame({"cert": [1] * 4 + [2] * 3 + [3] * 3 + [4] * 2 + [5] * 5, "loai": [11, 11, 12, 11, 11, 24, 23, 11, 11, 11, 11, 11, 11, 11, 11, 11, 12], "fips": ["19001"] * 3 + ["19003"] + ["19001"] * 3 + ["19001", "19003", "19005"] + ["19005", "19005"] + ["51015", "51790", "51790", "51820", "19001"]}); G = pd.Series({"19001": 1., "19003": 3., "51907": 2., "19005": np.nan}); w = W.tinh_trong_so(s, G, {f: "51907" for f in ("51015", "51790", "51820")}).set_index(["cert", "fips"])
    x = w.loc[1]; ket("Chi nhánh 3:1, GDP 1:3", "wa = 0,5 và 0,5; wb = 0,1875 và 0,1875; wc = 0,5 và 0,5", f"{x.wa.tolist()}; {x.wb.tolist()}; {x.wc.tolist()}", np.allclose(x.wa, .5, atol=1e-15) and np.allclose(x.wb, .1875, atol=1e-15) and np.allclose(x.wc, .5, atol=1e-15))
    x = w.loc[2]; ket("Ngân hàng một hạt, có một chi nhánh loại 23", "mọi trọng số bằng 1; đếm 2 trên 3 chi nhánh", f"{x[['p', 'g', 'wa', 'wb', 'wc']].to_numpy().tolist()[0]}; {x.so_cn.iloc[0]} trên {x.so_cn_moi_loai.iloc[0]}", (x[["p", "g", "wa", "wb", "wc"]] == 1).all().all() and x.so_cn.iloc[0] == 2 and x.so_cn_moi_loai.iloc[0] == 3)
    x = w.loc[3]; ket("Ba hạt, một hạt bị che GDP cả giai đoạn", "wa = 0,25; 0,75; 0", x.wa.tolist(), np.allclose(x.wa, [.25, .75, 0]) and x.thieu_gdp.tolist() == [0, 0, 1])
    x = w.loc[4]; ket("Mọi hạt đều bị che GDP", "dùng tỷ lệ chi nhánh", x.wa.tolist(), np.allclose(x.wa, 1) and np.allclose(x.wb, 1))
    x = w.loc[5].wa; ket("Vùng gộp Virginia (4 chi nhánh, GDP 2) và một hạt (1 chi nhánh, GDP 1)", "vùng 8/9 chia theo chi nhánh 1:2:1; hạt 1/9", {k: round(v, 4) for k, v in x.items()}, np.allclose(x[["51015", "51790", "51820", "19001"]], [2 / 9, 4 / 9, 2 / 9, 1 / 9]))
    k = C.chuan_ma(pd.Series([1001, "01001", 51515.0, None, "x12", 46113, 72127])).tolist(); ket("Đổi mã hạt", "01001, 01001, 51019, trống, trống, 46102, 72127", k, k == ["01001", "01001", "51019", "", "", "46102", "72127"])


# ================================================================== 2. so bảng với đáp án
def so_bang(ten, a, b, khoa, cot, moc=1e-9):
    """a: bảng của đường ống, b: đáp án. So khoá, ô trống, giá trị."""
    if a.duplicated(khoa).any() or b.duplicated(khoa).any(): return ket(ten, "không trùng khoá", "trùng khoá", False)
    g = a[khoa + cot].merge(b[khoa + cot], on=khoa, how="outer", suffixes=("", "_d"), indicator=True); le = int((g._merge != "both").sum()); g = g[g._merge == "both"]; hong = []; lon = 0.
    for c in cot:
        x, y = g[c], g[c + "_d"]
        if x.dtype == object or y.dtype == object: k = int((x.fillna("") != y.fillna("")).sum()); hong += [f"{c}: {k} ô khác chữ"] if k else []; continue
        x, y = x.to_numpy(float), y.to_numpy(float); tr = int((np.isnan(x) != np.isnan(y)).sum()); d = np.abs(x - y) / np.maximum(1, np.abs(y)); d = float(np.nanmax(d)) if (~np.isnan(d)).any() else 0.; lon = max(lon, d)
        if tr or d > moc: hong.append(f"{c}: {tr} ô trống lệch, sai số tương đối {d:.1e}")
    ket(ten, f"{len(b):,} dòng × {len(cot)} cột trùng hết", f"{len(g):,} dòng ghép được, {le} dòng lẻ" + ("; " + "; ".join(hong[:6]) if hong else f", lệch nhiều nhất {lon:.0e}"), not hong and le == 0 and len(b) > 0)


def duong_ong(g, ten):
    e = mt(g); shutil.rmtree(Path(g) / "tam", ignore_errors=True); t0 = time.time()
    for b in (("0_kiem_tep.py", "vw"), ("0_kiem_tep.py", "jio"), ("1_ngan_hang.py",), ("2_nhiet.py",), ("3_trong_so.py",)):          # nhiệt giả ở đây chỉ từ 1988: đủ cho từng bài, chưa đủ cho het
        c, ra = chay(e, *b)
        if c: ket(f"{ten}: chạy {' '.join(b)}", "xong", f"mã {c}: {ra[-600:]}", False); return False
    ket(f"{ten}: chạy 0_ đến 3_ từ tệp thô giả", "xong cả bốn bước", f"xong, {time.time() - t0:.0f} giây", True); return True


def doc(g, ten): return pd.read_parquet(Path(g) / "tam" / f"{ten}.parquet"), pd.read_parquet(Path(g) / "dap_an" / f"{ten}.parquet")


def so_het(g):
    cai = json.loads((Path(g) / "dap_an/cai_san.json").read_text(encoding="utf-8"))
    v, d = doc(g, "vw_nam"); so_bang("Bảng vw_nam", v, d, ["cert", "nam"], [c for c in d if c not in ("cert", "nam")])
    m, d = doc(g, "vi_mo"); m = m[m.fips.isin(d.fips)]; so_bang("Bảng vi_mo (GDP thực, thất nghiệp, vùng gộp BEA, Connecticut)", m, d, ["fips", "nam"], ["fips_bea", "gdp_tt", "that_nghiep"])
    c, d = doc(g, "cpi_nam"); so_bang("Bảng cpi_nam", c, d, ["nam"], ["lp_loi", "lp_chung"])
    j, dj = doc(g, "jio_nam"); so_bang("Bảng jio_nam", j, dj, ["cert", "nam"], ["fips", "stalp", "so_quy", "so_quy_nn", "co_bao", "nguon_qh", "du_no_nn_tb4", "nx_tb4", "vay_nn_ngoai", "ty_le_bp"])
    n, d = doc(g, "nhiet_nam"); x = [c for c in d if c not in ("fips", "nam", "thieu")]; thieu = d[d.thieu == 1]; d[x] = d[x].astype(float).where(d.thieu == 0); so_bang("Bảng nhiet_nam (GDD, EDD, mưa, ngày trên 29 và 30°C)", n, d, ["fips", "nam"], x)
    o = n.merge(thieu[["fips", "nam"]], on=["fips", "nam"]); ket("Hạt–năm có một ô nhiệt thiếu (-999.99)", "một dòng, mọi cột trống", f"{len(o)} dòng, {int(o[x].isna().sum().sum())}/{len(x)} cột trống", len(o) == 1 and o[x].isna().all().all())
    p, d = doc(g, "nhiet_prism"); so_bang("Bảng nhiet_prism (có 8 hạt cũ của Connecticut)", p, d, ["fips", "nam"], ["ngay30", "ngay29", "ghep"])
    w, d = doc(g, "trong_so"); so_bang("Bảng trong_so (chi nhánh SAS và API, mã hạt cũ, (D), vùng gộp)", w, d, ["cert", "nam", "fips"], ["so_cn", "so_cn_moi_loai", "p", "g", "wa", "wb", "wc", "co_ct", "tien_gui_ct"], 1e-12)
    u = d.drop_duplicates(["cert", "nam"]); a = [int((u.co_ct == 1).sum()), int(((u.co_ct == 0) & (u.tien_gui_ct > 0)).sum())]; ket("Cờ Connecticut (đã so ở bảng trong_so)", "bộ giả có cả hai loại trường hợp", f"{a[0]} ngân hàng–năm; thêm {a[1]} chỉ có tiền gửi ở loại chi nhánh không được đếm", min(a) > 0)
    a = int((n.ngay30_m311 < n.ngay30).sum()); ket("Ngày trên 30°C trong tháng 3–11 so với cả năm", "không bao giờ nhiều hơn, và có hạt–năm ít hơn", f"{a} hạt–năm ít hơn", a > 0 and (n.ngay30_m311.fillna(0) <= n.ngay30.fillna(0)).all() and (n.ngay29_m311.fillna(0) <= n.ngay29.fillna(0)).all())
    # tính chất của trọng số
    s = w.groupby(["cert", "nam"])[["p", "g", "wa", "wc"]].sum(); ket("Tổng p, g, wa, wc của mỗi ngân hàng–năm", "1", f"lệch nhiều nhất {np.abs(s - 1).to_numpy().max():.0e}", np.abs(s - 1).to_numpy().max() < 1e-12)
    h = w.merge(n[["fips", "nam", "gdd_m12", "edd_m12", "mua_m12"]], on=["fips", "nam"]); mot = h[h.so_hat == 1]; K = ["gdd_m12", "edd_m12", "mua_m12"]; l = max(np.nanmax(np.abs(mot[c] * mot[k] - mot[c] * mot.wa)) for c in K for k in ("wb", "wc", "p")); tr = mot.assign(z=mot.gdd_m12 * mot.wa).groupby(["fips", "nam"]).z.agg(["min", "max"]); ket("Ngân hàng một hạt: phơi nhiễm dưới mọi cách ghép trọng số, và giữa các ngân hàng cùng hạt", "bằng nhau, lệch dưới 1e-10", f"{len(mot):,} dòng, lệch {l:.0e} và {(tr['max'] - tr['min']).max():.0e}", len(mot) > 0 and l < 1e-10 and (tr["max"] - tr["min"]).max() < 1e-10)
    mh = pd.read_parquet(Path(g) / "tam/mot_hat.parquet"); tb = d.groupby(["cert", "nam"]).fips.nunique().groupby("cert").agg(["mean", "size"]); mm = mh.set_index("cert").loc[tb.index]; ket("Bảng mot_hat", "số hạt trung bình và cờ đúng", f"{len(mh):,} ngân hàng, {int(mh.mot_hat.sum()):,} đúng một hạt", len(mh) == len(tb) and np.allclose(mm.so_hat_tb, tb["mean"]) and (mm.mot_hat == (tb["mean"] == 1)).all() and (mm.so_nam == tb["size"]).all())
    q = w[w.cert.isin(cai["nhieu_chi_nhanh_trong_vung_gop"])]; a = int((q[q.fips.isin(["51015", "51790"])].groupby(["cert", "nam"]).size() == 2).sum()); ket("Ngân hàng có chi nhánh ở hai thành viên của một vùng gộp Virginia và ở hạt khác", "có trong bộ giả (trọng số đã so ở bảng trong_so)", f"{a} ngân hàng–năm", a > 0)
    k = j[j.so_quy_nn >= 1][["cert", "nam"]].assign(z=1); z = w.merge(k, on=["cert", "nam"], how="left"); ket("Cột trong_bang", "1 trước 1990; từ 1990 theo vay nông nghiệp; có cả 0 và 1", f"{int((z.trong_bang == 0).sum()):,} dòng 0", ((z.trong_bang == 1) == ((z.nam < 1990) | (z.z == 1))).all() and z.trong_bang.nunique() == 2)
    # các trường hợp khó: chắc chắn có trong bộ giả, không chỉ "nếu có thì đúng"
    J = dj.set_index(["cert", "nam"]); jj = j.set_index(["cert", "nam"]); a = int((j.so_quy < 4).sum()); ket("Ngân hàng thiếu quý", "có, và tỷ lệ nợ xấu để trống", f"{a:,} dòng, {int(j.ty_le_bp[j.so_quy < 4].notna().sum())} dòng có số", a > 0 and j.ty_le_bp[j.so_quy < 4].isna().all())
    a = [tuple(x) for x in cai["ngan_hang_quy_khong_bao"] if tuple(x) in jj.index]; ket("Quý trống cả hai bộ cột quá hạn nông nghiệp", "co_bao = 0, nợ xấu trống, không thành 0", f"{len(a)} dòng", len(a) > 0 and all(jj.loc[x, "co_bao"] == 0 and np.isnan(jj.loc[x, "nx_tb4"]) for x in a))
    ket("Đổi bộ cột quá hạn giữa năm 2008", "nguồn 'lan'", jj.loc[(cai["doi_bo_cot_quy3_2008"], 2008), "nguon_qh"], jj.loc[(cai["doi_bo_cot_quy3_2008"], 2008), "nguon_qh"] == "lan")
    a = [int(jj.loc[(c, 2003), "so_quy"]) for c in cai["tiet_kiem_thanh_thuong_mai_quy3_2003"] if (c, 2003) in jj.index]; ket("Ngân hàng tiết kiệm thành thương mại từ quý 3/2003", "nhiều nhất hai quý được tính", a, len(a) > 0 and max(a) <= 2)
    a = [round(float(jj.loc[(cai[k], 2004), "vay_nn_ngoai"]), 2) for k in ("vay_nuoc_ngoai_30", "vay_nuoc_ngoai_15")]; ket("Vay nông nghiệp nước ngoài", "0,30 và 0,15", a, a == [.3, .15])
    vv = v.set_index(["cert", "nam"]).fips; a = [c for c, y in cai["doi_tru_so"].items() if (int(c), y) in vv.index and (int(c), y - 1) in vv.index]; b = sum(vv[int(c), cai["doi_tru_so"][c]] != vv[int(c), cai["doi_tru_so"][c] - 1] for c in a); ket("Ngân hàng chuyển trụ sở sang hạt khác", "hạt đổi đúng năm", f"{b}/{len(a)}", len(a) > 0 and b == len(a))
    a = v[~v.bkclass.isin(["N", "NM", "SM", "NC"])]; ket("Ngân hàng tiết kiệm có trong bảng VW, không có trong bảng JIO", "có; 0", f"{a.cert.nunique()}; {int((~j.bkclass.isin(['N', 'NM', 'SM'])).sum())}", len(a) > 0 and j.bkclass.isin(["N", "NM", "SM"]).all())
    a = v.merge(j, on=["cert", "nam"], how="inner"); ket("vw_nam ghép được với jio_nam bằng cert × nam", "mọi dòng thương mại đủ quý 4 của 2000–2019 ở 48 bang, DC", f"{len(a):,}", len(a) == int((v.nam.le(2019) & v.bkclass.isin(["N", "NM", "SM"]) & v.stalp.isin(set(j.stalp))).sum()))
    # số đếm từng bước lọc, tính lại từ đáp án
    q = pd.read_csv(Path(g) / "tam/dem_hang.csv").set_index("buoc"); s = dj[dj.cert.isin(dj.cert[dj.so_quy_nn > 0])]; k1 = len(s); s = s[s.so_quy == 4]; k2 = len(s); s = s[s.co_bao == 1]; k3 = len(s); s = s[s.so_quy_nn == 4]; k4 = len(s); s = s[s.vay_nn_ngoai < .2]; k5 = len(s); kq = [int(q.loc[b, "dong"]) for b in ("từng có vay nông nghiệp trong 1990–2019", "đủ bốn quý", "có báo quá hạn và ngừng tính lãi", "vay nông nghiệp > 0 ở cả bốn quý", "vay nông nghiệp nước ngoài dưới 20%")]; ket("dem_hang.csv, phần JIO", [k1, k2, k3, k4, k5], kq, kq == [k1, k2, k3, k4, k5] and k1 > k2 > k3 > k4 > k5)
    co = set(map(tuple, d[["cert", "nam"]].drop_duplicates().to_numpy())); P = list(map(tuple, s[["cert", "nam"]].to_numpy())); m0 = [sum(all((c, y - i) in co for i in range(l + 1)) for c, y in P) for l in range(3)]; bn = set(map(tuple, dj[dj.so_quy_nn > 0][["cert", "nam"]].to_numpy())); u = lambda c, y: (c, y) in co and (y < 1990 or (c, y) in bn); m1 = [sum(all(u(c, y - i - 1) for i in range(l + 1)) for c, y in P) for l in range(3)]
    ten = ("cột năm t", "cột t−1", "cột t−1 và t−2"); kq = [int(q.loc[f"trọng số của {h}, {t}", "dong"]) for h in ("chính năm t−ℓ", "năm t−ℓ−1") for t in ten]; ket("dem_hang.csv, cỡ mẫu JIO theo năm của trọng số", m0 + m1, kq, kq == m0 + m1)
    dv = pd.read_parquet(Path(g) / "dap_an/vw_nam.parquet"); l = set("HI AK PR GU".split()); s = dv[(dv.nam >= 2002) & ~dv.stalp.isin(l) & (dv.bkclass != "NC")]; b = s[s.cb == 1]; kq = [int(q.loc[t, "dong"]) for t in ("bỏ lớp NC, không có bảo hiểm", "ngân hàng cộng đồng")]; ket("dem_hang.csv, phần VW", [len(s), len(b)], kq, kq == [len(s), len(b)] and int((v.mau_vw[v.nam >= 2002] == 1).sum()) == len(s))


# ================================================================== 3. tìm lại tác động đã cài, bộ không nhiễu
def trong_nhom(M, *nhom):
    """Bỏ hiệu ứng cố định bằng chiếu lặp."""
    M = M - M.mean(0)
    for _ in range(3000):
        cu = M.copy()
        for g in nhom: n = np.bincount(g); M = M - np.column_stack([np.bincount(g, c) for c in M.T])[g] / n[g][:, None]
        if np.abs(M - cu).max() < 1e-11: break
    return M


def hoi_quy(d, y, X):
    M = trong_nhom(d[[y] + X].to_numpy(float), pd.factorize(d.cert)[0], pd.factorize(d.nam)[0]); sd = M.std(0); b, *_ = np.linalg.lstsq(M[:, 1:] / sd[1:], M[:, 0], rcond=None); return pd.Series(b / sd[1:], X), float((M[:, 0] - M[:, 1:] @ (b / sd[1:])).std())


def tim_lai(g):
    cai = json.loads((Path(g) / "dap_an/cai_san.json").read_text(encoding="utf-8")); T = Path(g) / "tam"; P = lambda t: pd.read_parquet(T / f"{t}.parquet"); v = P("vw_nam"); a = v
    for l in (1, 2): k = v[["cert", "nam", "du_no", "ts", "du_phong", "nx_a_q4"]].copy(); k["nam"] += l; a = a.merge(k.rename(columns={c: f"{c}_{l}" for c in k.columns[2:]}), on=["cert", "nam"])
    n = P("nhiet_prism")[["fips", "nam", "ngay30"]]; n["nam"] += 1; a = a.merge(n, on=["fips", "nam"]).merge(P("vi_mo"), on=["fips", "nam"]); a = a[(a.nam >= 2002) & (a.nx_a_q4 > 0)]
    a = a.assign(y=100 * a.nx_a_q4 / a.du_no_1, roa=100 * a.lai / a.ts_bq, von=100 * a.von1 / a.rwa, npl_tre=100 * a.nx_a_q4_1 / a.du_no_2, cho_vay=100 * a.du_no_1 / a.ts_2, tang_no=100 * (a.du_no / a.du_no_1 - 1), du_phong_=100 * a.du_phong_1 / a.du_no_2)
    X = ["ngay30", "roa", "von", "npl_tre", "cho_vay", "tang_no", "du_phong_", "gdp_tt", "that_nghiep"]; a = a.dropna(subset=X + ["y"]); b, u = hoi_quy(a, "y", X); H = cai["he_so_kiem_soat_vw"]; dg = pd.Series([cai["tham_so"]["vw"], H["roa"], H["von"], H["npl_tre"], H["cho_vay"], H["tang_no"], H["du_phong"], H["gdp"], H["that_nghiep"]], X); kc = (b - dg).abs()
    ket("Không nhiễu, VW: hệ số ngày nóng từ tệp thô tới hồi quy", f"{dg.ngay30}, lệch dưới 1%", f"{b.ngay30:.6f} ({len(a):,} dòng, phần dư {u:.0e})", kc.ngay30 < .01 * abs(dg.ngay30)); ket("Không nhiễu, VW: tám biến kiểm soát", "lệch dưới 1% hoặc dưới 0,0001", f"lệch nhiều nhất {kc.drop('ngay30').max():.1e} ở {kc.drop('ngay30').idxmax()}", (kc < np.maximum(.01 * dg.abs(), 1e-4)).all())
    h = P("trong_so").merge(P("nhiet_nam")[["fips", "nam", "gdd_m12", "edd_m12"]], on=["fips", "nam"], how="left"); h["G"], h["E"] = h.wa * h.gdd_m12, h.wa * h.edd_m12; h = h.groupby(["cert", "nam"])[["G", "E"]].agg(lambda s: s.sum(min_count=len(s))).reset_index(); j = P("jio_nam"); j = j[(j.ty_le_bp > 0) & (j.so_quy_nn == 4)]
    for l in (1, 2): k = h.rename(columns={"G": f"G{l}", "E": f"E{l}"}); k["nam"] = k.nam + l; j = j.merge(k, on=["cert", "nam"])
    X = ["G1", "E1", "G2", "E2"]; j = j.dropna(subset=X); b, u = hoi_quy(j, "ty_le_bp", X); dg = np.array(cai["tham_so"]["jio"]); ket("Không nhiễu, JIO: GDD(t−1), EDD(t−1), GDD(t−2), EDD(t−2)", f"{dg.tolist()}, lệch dưới 0,0005", f"{[round(x, 5) for x in b]} ({len(j):,} dòng, phần dư {u:.2f} bp do làm tròn nghìn USD)", (np.abs(b - dg) < 5e-4).all())
    b2, _ = hoi_quy(j, "ty_le_bp", ["G1", "G2"])
    ket("Bỏ hẳn EDD khỏi hồi quy thì hệ số phải lệch (phép thử có sức phân biệt)", "lệch hơn 0,0005", f"{[round(x, 5) for x in b2]}", np.abs(b2 - dg[[0, 2]]).max() > 5e-4)


# ================================================================== 4. phá tệp
class Pha:
    """Tạm thay nội dung một tệp, hoặc cất một hay nhiều tệp; xong trả lại đúng nội dung và giờ sửa."""
    def __init__(self, p, noi_dung=None): self.p, self.moi = [Path(q) for q in (p if isinstance(p, list) else [p])], noi_dung
    def __enter__(self):
        for q in self.p: os.replace(q, str(q) + ".cat")
        if self.moi is not None: self.p[0].write_bytes(self.moi if isinstance(self.moi, bytes) else self.moi.encode("utf-8"))
    def __exit__(self, *_):
        for q in self.p: os.replace(str(q) + ".cat", q)


def pha(g):
    g = Path(g); tho = g / "tho"; nh = g / "nhap"; F = tho / "fdic/tai_chinh"
    def thu(ten, tep, moi, lenh, chu, can=()):
        shutil.rmtree(nh, ignore_errors=True); nh.mkdir()
        for c in can: shutil.copy(g / "tam" / c, nh / c)
        with Pha(tep, moi): c, ra = chay(mt(g, R15_TAM=nh), *lenh)
        d = next((l for l in ra.splitlines() if "DỪNG" in l or "THIẾU HOẶC SAI" in l), ra.strip().splitlines()[-1] if ra.strip() else ""); ket(f"Phá: {ten}", f"dừng, có chữ '{chu}'", f"mã {c}: {d[9:200]}", c == 2 and chu in ra)
    p = F / "fin_20030630_00000.csv"; s = p.read_text(encoding="utf-8"); L = s.splitlines(); cot = [c.strip('"') for c in L[0].split(",")]
    ca = sorted(F.glob("fin_20030630_*.csv")); thu("mất một quý FDIC, bước kiểm tệp", ca, None, ["0_kiem_tep.py", "vw"], p.name); thu("mất một quý FDIC, bước 1", ca, None, ["1_ngan_hang.py", "vw"], p.name); thu("mất phần 400 dòng đầu của một quý", p, None, ["1_ngan_hang.py", "vw"], "FDIC báo"); thu("mất dòng cuối của một quý", p, "\n".join(L[:-1]) + "\n", ["1_ngan_hang.py", "jio"], "FDIC báo"); thu("mất dòng cuối của một quý, bước kiểm tệp", p, "\n".join(L[:-1]) + "\n", ["0_kiem_tep.py", "vw"], "thiếu một phần")
    o = L[3].split(","); o[cot.index("ASSET")] = "123"; thu("cùng CERT nhưng số khác nhau", p, "\n".join(L + [",".join(o)]) + "\n", ["1_ngan_hang.py", "jio"], "cùng CERT"); thu("đổi tên cột P9AGSM", p, s.replace('"P9AGSM"', '"P9AGSMX"', 1), ["1_ngan_hang.py", "jio"], "P9AGSM"); thu("dòng thuộc quý khác", p, s.replace('"20030630"', '"20030331"', 3), ["1_ngan_hang.py", "jio"], "kỳ khác")
    p = tho / "fdic/tu_dien_risview_properties.yaml"; thu("từ điển đổi nghĩa mã LNAG", p, p.read_text(encoding="utf-8").replace("title: AGRICULTURAL LOANS\n", "title: LOANS TO FARMLAND\n"), ["1_ngan_hang.py", "jio"], "mã LNAG")
    thu("mất tệp thất nghiệp 2010", tho / "bls/BLS_2010.xlsx", None, ["1_ngan_hang.py", "vw"], "2010"); thu("tệp thất nghiệp 2010 thực ra là của 2011", tho / "bls/BLS_2010.xlsx", (tho / "bls/BLS_2011.xlsx").read_bytes(), ["0_kiem_tep.py", "vw"], "cột năm không phải 2010"); thu("mất GDP thực", tho / "bea/CAGDP1.zip", None, ["0_kiem_tep.py", "vw"], "CAGDP1.zip")
    J = ["jio_nam.parquet"]; f = sorted((tho / "sod/api").glob("sod_2005_*.csv"))[-1]; thu("mất phần cuối của chi nhánh 2005", f, None, ["3_trong_so.py"], "chi nhánh 2005", J); thu("mất chi nhánh 1987–1993", tho / "sod/historic-sod-1987-to-1993.zip", None, ["0_kiem_tep.py", "jio"], "historic-sod-1987-to-1993.zip")
    p = tho / "nclimgrid/2001/tmax-200107-cty-scaled.csv"; s = p.read_text(encoding="utf-8"); thu("mất một tháng nhiệt", p, None, ["2_nhiet.py", "noaa", "2000-2002"], p.name); thu("tệp tháng 7 chứa tháng 6", p, (tho / "nclimgrid/2001/tmax-200106-cty-scaled.csv").read_text(encoding="utf-8"), ["2_nhiet.py", "noaa", "2001-2001"], "không đúng cấu trúc"); thu("chữ cái bang không khớp mã bang của NOAA", p, s.replace("AL: ", "TX: ", 1), ["2_nhiet.py", "noaa", "2001-2001"], "không khớp bảng mã")
    q = g / "nhom/heat_county_year.parquet"; x = pd.read_parquet(q); x.loc[100, "days_gt30_year"] += 1; b = nh.parent / "x.parquet"; x.to_parquet(b, index=False); thu("bảng nhiệt của nhóm lệch một ngày ở một hạt–năm", q, b.read_bytes(), ["2_nhiet.py", "prism"], "khác days_gt30_year"); b.unlink()
    c, ra = chay(mt(g, R15_GIA="BO", R15_TAM=nh), "1_ngan_hang.py", "vw"); ket("Dữ liệu giả mà quên R15_GIA=1", "dừng", f"mã {c}: {ra.strip()[:90]}", c != 0 and "dữ liệu GIẢ" in ra)
    c, ra = chay(mt(g, R15_TAM=Path.home() / "Downloads/r15_dung_lai_sat/tam"), "1_ngan_hang.py", "vw"); ket("Dữ liệu giả ghi vào thư mục của dữ liệu thật", "dừng", f"mã {c}: {ra.strip()[:90]}", c != 0 and "R15_TAM" in ra)
    # GDP thực nằm ở dòng khác số thứ tự: phải tìm theo lời mô tả
    import zipfile, io
    p = tho / "bea/CAGDP1.zip"; z = zipfile.ZipFile(p); b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as f:
        for t in z.namelist(): s = z.read(t).decode("latin-1"); f.writestr(t, re.sub(r"CAGDP1,([123]),", lambda m: f"CAGDP1,{4 - int(m[1])},", s).encode("latin-1"))
    shutil.rmtree(nh, ignore_errors=True)
    with Pha(p, b.getvalue()): c, ra = chay(mt(g, R15_TAM=nh), "1_ngan_hang.py", "vw")
    ok = c == 0 and pd.read_parquet(nh / "vi_mo.parquet").equals(pd.read_parquet(g / "tam/vi_mo.parquet")); ket("Đảo số thứ tự dòng trong CAGDP1", "vẫn chọn đúng GDP thực, bảng vi_mo không đổi", "không đổi" if ok else f"mã {c}, khác", ok)
    # chi nhánh 2003 chỉ còn tệp dự phòng không có loại
    A = sorted((tho / "sod/api").glob("sod_2003_*.csv")); x = pd.concat([pd.read_csv(f, encoding="latin-1") for f in A]); (g / "nhom/sod_du_phong").mkdir(exist_ok=True); x[["YEAR", "STCNTYBR", "CERT", "BRNUM", "DEPSUMBR"]].to_parquet(g / "nhom/sod_du_phong/sod_2003.parquet", index=False)
    shutil.rmtree(nh, ignore_errors=True); nh.mkdir(); shutil.copy(g / "tam/jio_nam.parquet", nh)
    with Pha(A): c0, r0 = chay(mt(g, R15_TAM=nh), "0_kiem_tep.py", "jio"); c, ra = chay(mt(g, R15_TAM=nh), "3_trong_so.py")
    shutil.rmtree(g / "nhom/sod_du_phong")
    w = pd.read_parquet(nh / "trong_so.parquet") if c == 0 else pd.DataFrame({"nam": [], "loc_loai": []}); y = w[w.nam == 2003]; cu = pd.read_parquet(g / "tam/trong_so.parquet"); ok = c == 0 and c0 == 0 and "2003 dùng tệp dự phòng" in r0 and (y.loc_loai == 0).all() and (w[w.nam != 2003].loc_loai == 1).all() and (y.so_cn == y.so_cn_moi_loai).all() and y.so_cn.sum() > cu[cu.nam == 2003].so_cn.sum()
    ket("Chi nhánh 2003 chỉ có tệp dự phòng không có loại", "chạy được, loc_loai = 0 riêng 2003, đếm mọi loại, có ghi trong kiểm tệp", f"mã {c0}, {c}; loc_loai 2003 = {sorted(y.loc_loai.unique())}", ok)
    # chạy lại và chạy tiếp
    bam = lambda t: {p.name: p.read_bytes() for p in sorted((g / "tam").glob("*.parquet"))} if t is None else {p.name: p.read_bytes() for p in sorted(Path(t).glob("*.parquet"))}
    cu = bam(None); ra = "".join(chay(mt(g), b)[1] for b in ("1_ngan_hang.py", "2_nhiet.py", "3_trong_so.py")); k = ra.count("dùng lại"); ket("Chạy lại lần hai", "năm bước đều dùng lại bảng cũ, bảng không đổi", f"{k} bước dùng lại", k == 5 and bam(None) == cu)
    shutil.rmtree(nh, ignore_errors=True); nh.mkdir(); e = mt(g, R15_TAM=nh); tt = subprocess.Popen([sys.executable, "-B", str(O / "2_nhiet.py"), "noaa"], env=e, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    while tt.poll() is None and len(list((nh / "nhiet").glob("*.json"))) < 6: time.sleep(.05)
    tt.send_signal(signal.SIGKILL); tt.wait(); da = len(list((nh / "nhiet").glob("*.json"))); c, ra = chay(e, "2_nhiet.py", "noaa"); m = re.search(r"(\d+) năm dùng lại", ra); ok = c == 0 and (nh / "nhiet_nam.parquet").read_bytes() == cu["nhiet_nam.parquet"] and m and int(m[1]) >= 5; ket("Ngắt đột ngột khi đang tính nhiệt rồi chạy tiếp", "dùng lại các năm đã xong, bảng trùng từng byte", f"đã xong {da} năm khi bị ngắt; dùng lại {m[1] if m else 0} năm; {'trùng' if ok else 'khác'}", ok)
    (g / "tam/vw_nam.parquet").write_bytes(b"hong"); c, _ = chay(mt(g), "1_ngan_hang.py", "vw"); ket("Bảng trung gian bị hỏng", "tự dựng lại đúng bảng cũ", "đúng" if bam(None) == cu else "khác", c == 0 and bam(None) == cu); shutil.rmtree(nh, ignore_errors=True)


if __name__ == "__main__":
    t0 = time.time(); print("DỮ LIỆU GIẢ. Thư mục nháp:", NHAP); cong_thuc()
    if not NHANH:
        lon = NHAP / "bo_chinh"; gia(lon, "--hat_giong", "7")
        if duong_ong(lon, "Bộ chính, có nhiễu"): so_het(lon)
    nho = NHAP / "bo_khong_nhieu"; gia(nho, "--hat_giong", "11", "--hat", "250", "--nh", "900", "--nhieu", "0", "--vw", "0.0021", "--jio", "0.03,-0.05,0.018,0.04", "--phan", "400")
    if duong_ong(nho, "Bộ không nhiễu, tệp chia phần 400 dòng"): 
        so_het(nho); tim_lai(nho)
        if not NHANH: pha(nho)
    h = [k["phep_thu"] for k in KQ if not k["dat"]]; print(f"\nDỮ LIỆU GIẢ: {len(KQ) - len(h)}/{len(KQ)} phép đạt, {time.time() - t0:.0f} giây. Kết quả: {NHAP / 'thu_du_lieu.csv'}" + ("\nKHÔNG ĐẠT: " + "; ".join(h) if h else "")); sys.exit(1 if h else 0)
