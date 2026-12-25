"""thu_ghep.py [thư_mục_nháp] [--chi=nhóm,nhóm] — thử phần ghép (chay.sh, khoa.py, buoc.py, 8_bao_cao.py) trên DỮ LIỆU GIẢ, từ tệp thô tới báo cáo. Không đọc dữ liệu thật.

HOME được đổi sang thư mục nháp trong mọi phép thử, nên các đường dẫn mặc định của chay.sh không thể trỏ tới tệp thật. Phép thử chế độ dữ liệu thật chạy trên một bản sao của gói, và chỉ tới chỗ phải dừng.
Nhóm: het (chạy trọn, so từng số trong báo cáo với tệp csv bằng code viết riêng), lai (gọi lại), hai_lan (hai lần chạy cùng lúc), ngat (ngắt rồi chạy tiếp), chet (lệnh bên trong chết đột ngột), thieu (thiếu tệp), cu (kết quả cũ, bảng đổi), khoa_goi (PLAN.sha256, biến thử), rieng (vw rồi jio), chinh (hiệu chuẩn đạt mốc), gdd (tác động chỉ ở GDD), cot (mọi cột của báo cáo, bằng số bịa khác nhau từng ô), dau (dấu của bước, tự kiểm, nhật ký, bảng rò rỉ).
Kết quả: <thư_mục_nháp>/thu_ghep.csv. Khoảng 10 phút. Mã 0 = mọi phép đạt."""
import fcntl, hashlib, json, os, re, shutil, signal, site, subprocess, sys, tempfile, time
from pathlib import Path
import numpy as np, pandas as pd

O = Path(__file__).resolve().parent; GOI = O.parent; TS = [a for a in sys.argv[1:] if not a.startswith("--")]; CHI = next((a.split("=")[1].split(",") for a in sys.argv if a.startswith("--chi=")), None)
NHAP = Path(TS[0] if TS else tempfile.mkdtemp(prefix="r15_thu_ghep_")).resolve(); KQ = []
if (Path.home() / "Downloads").resolve() in [NHAP, *NHAP.parents]: sys.exit("DỪNG: không thử trong Downloads, nơi có dữ liệu thật và kết quả thật.")
NHAP.mkdir(parents=True, exist_ok=True); NHA_GIA = NHAP / "nha_gia"; NHA_GIA.mkdir(exist_ok=True)
SACH = {k: v for k, v in os.environ.items() if not k.startswith("R15_")} | {"HOME": str(NHA_GIA), "TMPDIR": str(NHAP / "tmp"), "PYTHONUSERBASE": site.getuserbase()}; (NHAP / "tmp").mkdir(exist_ok=True)
NHO = dict(R15_HC_CO="150,700", R15_HC_BO="giai=6,chon=4,luc=2,moi=4,nhay=2", R15_R="99", R15_MP_BO="3", R15_BO_TU_KIEM="1", R15_TIEN_TRINH="1"); KHO = NHAP / "tho_nho"


def ket(ten, mong, ra, dat):
    KQ.append(dict(phep_thu=ten, phai_ra=str(mong), da_ra=str(ra), dat=bool(dat), du_lieu="DỮ LIỆU GIẢ")); print(f"{'ĐẠT      ' if dat else 'KHÔNG ĐẠT'} {ten}: phải ra {mong}; đã ra {ra}", flush=True); pd.DataFrame(KQ).to_csv(NHAP / "thu_ghep.csv", index=False)


def bam(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def sinh(g, *ds):
    if (g / "moi_truong.sh").exists(): return g
    r = subprocess.run([sys.executable, "-B", str(O / "gia_tep.py"), str(g), "--hat", "250", "--nh", "900", "--nam_nhiet", "1981-2021", *ds], capture_output=True, text=True, env=SACH)
    if r.returncode: sys.exit("gia_tep.py hỏng: " + r.stderr[-2000:])
    return g


def mt(g, viec, **them):
    """Môi trường của một lần chạy: tệp thô của bộ g, thư mục tam và ra riêng cho từng việc."""
    e = dict(SACH) | NHO
    for d in (g / "moi_truong.sh").read_text(encoding="utf-8").splitlines(): k, v = d.replace("export ", "").split("=", 1); e[k] = v.strip('"')
    e |= {"R15_TAM": str(NHAP / viec / "tam"), "R15_RA": str(NHAP / viec / "ra")} | {k: str(v) for k, v in them.items()}; return {k: v for k, v in e.items() if v != "BO"}


def chay(e, phan, goi=GOI):
    r = subprocess.run(["bash", str(goi / "chay.sh"), phan], capture_output=True, text=True, env=e, cwd=NHAP); return r.returncode, r.stdout + r.stderr
def cuoi(s): return s.strip().splitlines()[-1] if s.strip() else ""
def cu_the(viec): return NHAP / viec / "ra"


def goc():
    """Lần chạy trọn đầu tiên; các nhóm khác chép lại bảng và hiệu chuẩn của nó để khỏi tính lại."""
    e = mt(sinh(KHO), "goc")
    if not (cu_the("goc") / "BAO_CAO.md").exists(): t = time.time(); goc.kq = (*chay(e, "het"), time.time() - t)
    return e


def chep(viec, bo=()):
    """Chép kết quả của lần chạy trọn sang một chỗ mới, trừ những thứ trong bo, để thử tiếp từ giữa chừng."""
    goc(); shutil.rmtree(NHAP / viec, ignore_errors=True); shutil.copytree(NHAP / "goc", NHAP / viec); r = cu_the(viec); (r / "DAU_VAO.json").unlink()
    for b in bo:
        for p in r.glob(b): shutil.rmtree(p) if p.is_dir() else p.unlink()
    return mt(KHO, viec)


# ------------------------------------------------------------------ các nhóm
def so_viet(x, k): v = round(float(x), k); s = f"{abs(v):.{k}f}"; a, _, b = s.partition("."); a = " ".join([a[max(0, i - 3):i] for i in range(len(a), 0, -3)][::-1]); return ("−" if v < 0 else "") + a + ("," + b if b else "")          # viết riêng, không dùng hàm của 8_bao_cao.py
def hang(md, dau): return [[c.strip() for c in d.strip().strip("|").split(" | ")] for d in md.splitlines() if d.startswith("| " + dau)]


def nhom_het():
    e = goc(); c, s, t = getattr(goc, "kq", (0, (cu_the("goc") / "chay_log.txt").read_text(encoding="utf-8"), 0)); r = cu_the("goc"); ket("bash chay.sh het, từ tệp thô giả tới báo cáo", "mã 0, dòng cuối '== XONG'", f"mã {c}; {cuoi(s)[:60]}; {t:.0f} giây", c == 0 and cuoi(s).startswith("== XONG phần HET")); tep = ("BAO_CAO.md", "BAO_CAO_PHU_LUC.md", "CACH_HIEU.csv", "he_so.csv", "duong_di.csv", "RUN_LOG.txt", "MA_BAM_TEP_VAO.csv"); ket("Đủ tệp của mục 7 trong thiết kế", "có đủ", [x for x in tep if not (r / x).exists()] or "đủ", all((r / x).exists() for x in tep))
    b = (r / "BAO_CAO.md").read_text(encoding="utf-8"); sai, n = [], 0
    tl = pd.read_csv(r / "muc_tai_lap.csv"); tl = tl[(tl.bai == "VW") | (tl.quyet_nhan.astype(str) == "True")]; tb = b.split("## 3.")[1].split("## 4.")[0]; H = [x for x in hang(tb, "VW") + hang(tb, "JIO")]
    for h, (_, z) in zip(H, tl.iterrows()): k = 4 if z.bai == "VW" else 2; mong = [f"{so_viet(z.goc, k)} ({so_viet(z.se_goc, k)})", f"{so_viet(z.dung, k)} ({so_viet(z.se_dung, k)})", z.nhan]; n += 3; sai += [x for x, y in zip((h[1], h[2], h[6]), mong) if x != y]
    dung_so = len(H) == len(tl) == 7
    tr = pd.read_csv(r / "trao_nam.csv"); tr = tr[tr.dai_luong.isin(["hệ số ngày nóng", "+1°C", "+1°C, hiệu hai giai đoạn"]) & tr.nut.fillna("phân vị đều").eq("phân vị đều")].set_index("hoi_quy"); tb = b.split("## 4.")[1].split("## 5.")[0]; T = {x[0]: x for x in hang(tb, "VW") + hang(tb, "JIO")}
    for ten, m in (("VW, Bảng 4 cột 1", "cot1"), ("VW, Bảng 4 cột 2", "cot2"), ("JIO, ngân hàng một hạt", "mot_hat"), ("JIO, Bảng 2 cột 2 (t−1)", "tre1"), ("JIO, Bảng 2 cột 5 (t−1 và t−2)", "tre12"), ("JIO, 1990–2004", "gd1"), ("JIO, 2005–2019", "gd2"), ("JIO, hiệu hai giai đoạn", "gd1 − gd2")): z = tr.loc[m]; n += 3; sai += [f"{ten}: {x} khác {y}" for x, y in ((T[ten][1], so_viet(z.tac_dong, 4 if m[:3] == "cot" else 2)), (T[ten][3], so_viet(z.p_trao, 3)), (T[ten][4].split(" (")[0], so_viet(z.p_doan, 3))) if x != y]
    t3 = tl[tl.bai == "JIO"].set_index("ma").n_dung; it = [int(t3[m] - tr.n[m]) for m in t3.index if m in tr.index and t3[m] != tr.n[m]]; cau = f"Tác động ở {len(it)} hồi quy khác mục 3"; ket("Mục 4 dùng ít dòng hơn mục 3 thì báo cáo nói rõ", "có câu giải thích khi và chỉ khi số dòng khác nhau", f"{len(it)} hồi quy khác số dòng, nhiều nhất {max(it, default=0)}; {'có' if 'khác mục 3' in tb else 'không có'} câu", (cau in tb and f"nhiều nhất {max(it)} dòng" in tb) if it else "khác mục 3" not in tb)
    d = pd.read_csv(r / "duong_di.csv"); d = d[d.ban == "bản chính"]; tb = b.split("## 5.")[1].split("## 6.")[0]
    for lo, t in (("nn", "nông nghiệp"), ("nh", "toàn ngân hàng")):
        x = d[d.loai_no == lo].set_index("ten").bp
        for h, m in (("D0", "mẫu riêng"), ("D1", "phần chung I"), ("D0 − D1", None)):
            z = next(q for q in hang(tb, t) if q[0] == f"{t}, {h}"); p = d[(d.loai_no == lo) & (d.ten == h)].p.iloc[0]; n += 2; sai += [f"{t} {h}: {z[3]}, {z[5]}"] * (z[3] != so_viet(x[h], 2) or z[5] != so_viet(p, 3))
            if m: n += 2; sai += [f"{t} {h} hai cách"] * (z[1] != so_viet(x[f"cách VW, {m}"], 2) or z[2].split(" (")[0] != so_viet(x[f"cách JIO, {m}"], 2)); sai += [f"{t} {h}: V − J khác D"] * int(abs(x[f"cách VW, {m}"] - x[f"cách JIO, {m}"] - x[h]) > 1e-6)
    ket("Từng số ở ba bảng của báo cáo so với tệp csv, đọc và viết số bằng code riêng", "không số nào khác", f"{n} số, khác {len(sai)}: {sai[:3]}", dung_so and not sai)
    sys.path.insert(0, str(O)); os.environ.update({k: v for k, v in e.items() if k.startswith("R15_")}); import loi as L; B8 = L.nap("8_bao_cao.py"); so_d = B8.so_dong(b); ket("Độ dài báo cáo, ước theo 56 dòng mỗi trang", "không quá hai trang", f"{so_d:.0f} dòng", so_d <= 112)
    i = [b.find(x) for x in ("DỮ LIỆU GIẢ", "## 1. Kiểm rò rỉ", "## 2. Tóm tắt", "## 3. Mức tái lập")]; ket("Thứ tự: nhãn dữ liệu giả, bảng kiểm rò rỉ, rồi mới tới kết quả", "đúng thứ tự", i, i == sorted(i) and i[0] > 0)
    pl = (r / "BAO_CAO_PHU_LUC.md").read_text(encoding="utf-8"); tho_ = re.findall(r"\| *[+-]?\d+\.\d+(?:e[+-]?\d+)? *(?=\|)|\([+-]\d+\.\d+%\)", pl); ket("Số trong bảng phụ lục viết kiểu Việt", "không ô nào còn dấu chấm thập phân", f"{len(tho_)} ô {tho_[:3]}", not tho_); cam = [x for x in ("định trước", "pre-specified", "chủ yếu vì") if x in (b + pl).lower()]; ket("Chữ không được dùng", "không có", cam or "không có", not cam)
    dd = pd.read_csv(r / "duong_di.csv"); thieu = [x[:60] for x in dd.doc.dropna().unique() if x.replace("|", "\\|") not in pl]; ket("Mọi câu ở cột doc của duong_di.csv có nguyên văn trong phụ lục", "đủ", f"thiếu {len(thieu)}", not thieu); yeu = dd[(dd.ban == "bản chính") & (dd.du_tin_cay.astype(str) == "False")]; tt = b.split("## 2.")[1].split("## 3.")[0]; ket("p chưa đủ tin cậy thì phần tóm tắt nhắc lại câu cảnh báo", "có câu", f"{len(yeu)} hiệu chưa đủ tin cậy", len(yeu) > 0 and "p này chưa đủ tin cậy, không gọi là có ý nghĩa thống kê" in tt)
    t = pd.read_csv(r / "MA_BAM_TEP_VAO.csv"); tho = Path(e["R15_THO"]); m = t[~t.tep.str.startswith("[")].sample(20, random_state=1); ket("Mã băm tệp đầu vào, tính lại 20 tệp", "trùng", "", all(bam(tho / x.tep) == x.sha256 for x in m.itertuples())); ma = [bam(O / x) in pl for x in ("loi.py", "8_bao_cao.py", "7_duong_di.py")]; ket("Phụ lục có mã băm của code đang chạy", "có", ma, all(ma))
    x = (r / "CHON_VW.json"), (r / "hieu_chuan/D_hieu_chuan.json"); g1, g2 = json.loads(x[0].read_text())[0]["giay"], json.loads(x[1].read_text())["giay"]; ket("Hiệu chuẩn xong trước khi mở hệ số nóng đầu tiên", "giờ hiệu chuẩn trước giờ chốt cách hiểu", f"cách nhau {g1 - g2:.0f} giây", g2 < g1)


def nhom_lai():
    e = goc(); r = cu_the("goc"); tep = [p for p in r.rglob("*") if p.is_file() and p.suffix in (".csv", ".json", ".npz") and "dau" not in p.parts]; a = {p: bam(p) for p in tep}; t = time.time(); c, s = chay(e, "het"); n = s.count("đã xong từ trước, dùng lại"); k = s.count("đã làm xong lúc"); doi = [p.name for p in tep if bam(p) != a[p]]; ket("Gọi lại khi đã xong hết", "bảy bước 4–7, 7a, mô phỏng và năm bước dữ liệu đều dùng lại; không tệp số nào đổi", f"mã {c}; {n} và {k} bước dùng lại; {len(doi)} tệp đổi {doi[:3]}; {time.time() - t:.0f} giây", c == 0 and n == 7 and k >= 5 and not doi)


def nhom_hai_lan():
    shutil.rmtree(NHAP / "hai", ignore_errors=True); e = mt(sinh(KHO), "hai"); r = cu_the("hai"); r.mkdir(parents=True, exist_ok=True); f = open(r / "khoa.lock", "w"); fcntl.flock(f, fcntl.LOCK_EX); c, s = chay(e, "vw"); f.close(); ket("Thư mục kết quả đang bị một lần chạy khác giữ", "mã 4, dòng cuối '== CHƯA XONG', không chạy bước nào", f"mã {c}; {cuoi(s)[:50]}", c == 4 and cuoi(s).startswith("== CHƯA XONG") and "0_kiem_tep" not in s)
    p = subprocess.Popen(["bash", str(GOI / "chay.sh"), "vw"], env=e, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); het = time.time() + 60
    while time.time() < het and not (r / "TRANG_THAI.txt").exists(): time.sleep(.1)
    c, s = chay({**e, "R15_RA": str(NHAP / "hai/ra_khac")}, "vw"); ket("Lần thứ hai dùng thư mục kết quả khác nhưng chung thư mục tam", "bị từ chối, mã 4", f"mã {c}", c == 4 and p.poll() is None)
    p.send_signal(signal.SIGTERM); m = p.wait(30); tt = (r / "TRANG_THAI.txt").read_text(encoding="utf-8"); con = subprocess.run(["bash", "-c", f"exec 8>'{r}/khoa.lock'; python3 -c 'import fcntl; fcntl.flock(8, fcntl.LOCK_EX | fcntl.LOCK_NB)'"], capture_output=True, pass_fds=()).returncode; ket("Ngắt lần chạy đang dở", "mã 130, TRANG_THAI ghi CHƯA XONG, khoá mở ra ngay", f"mã {m}; {tt[:30]}; khoá {'mở' if con == 0 else 'còn giữ'}", m == 130 and tt.startswith("== CHƯA XONG") and con == 0)


def nhom_chet():
    e = chep("chet", ("hieu_chuan", "dau", "BAO_CAO*", "CHON*", "muc_*")); r = cu_the("chet"); p = subprocess.Popen(["bash", str(GOI / "chay.sh"), "vw"], env=e, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); het = time.time() + 240
    while time.time() < het and not list((r / "hieu_chuan").glob("bo/giai_*.json")): time.sleep(.1)
    q = re.findall(r"tiến trình (\d+)", (r / "TRANG_THAI.txt").read_text(encoding="utf-8")); [os.kill(int(x), signal.SIGKILL) for x in q]; m = p.wait(60); tt = (r / "TRANG_THAI.txt").read_text(encoding="utf-8"); het = time.time() + 10
    def con(x):                                                                # nhóm tiến trình còn ai sống không; hỏi thẳng hệ điều hành nên không phụ thuộc máy nhanh hay chậm
        try: os.killpg(int(x), 0); return True
        except OSError: return False
    while time.time() < het and any(map(con, q)): time.sleep(.2)
    sot = [x for x in q if con(x)]; [os.killpg(int(x), signal.SIGKILL) for x in sot]; ket("Lệnh bên trong chết đột ngột (kill -9)", "mã khác 0, vẫn có dòng cuối CHƯA XONG, không còn tiến trình con nào", f"mã {m}; {tt[:50].strip()}; còn sót {len(sot)} nhóm", bool(q) and not sot and m != 0 and tt.startswith("== CHƯA XONG"))


def nhom_ngat():
    e = chep("ngat", ("trao_nam*", "tam_trao", "dau/6_*", "dau/7.json", "duong_di*", "BAO_CAO*")); r = cu_the("ngat"); p = subprocess.Popen(["bash", str(GOI / "chay.sh"), "het"], env={**e, "R15_R": "300"}, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True); het = time.time() + 240
    while time.time() < het and len(list((r / "tam_trao").glob("JIO_trao_0*.npy"))) < 1: time.sleep(.05)
    p.send_signal(signal.SIGINT); s = p.communicate(timeout=60)[0]; da = len(list((r / "tam_trao").glob("*.npy"))); ket("Ctrl-C giữa lúc tráo năm của JIO", "mã 130, dòng cuối '== CHƯA XONG', có báo cách chạy tiếp, không có báo cáo", f"mã {p.returncode}; {cuoi(s)[:45]}; đã có {da} khối", p.returncode == 130 and cuoi(s).startswith("== CHƯA XONG") and "bash chay.sh het" in cuoi(s) and not (r / "BAO_CAO.md").exists())
    giu = {f: f.stat().st_mtime_ns for f in (r / "tam_trao").glob("*.npy")}; c, s = chay({**e, "R15_R": "300"}, "het"); lai = sum(f.exists() and f.stat().st_mtime_ns == v for f, v in giu.items()); moi = chep("ngat2", ("trao_nam*", "tam_trao", "dau/6_*", "dau/7.json", "duong_di*", "BAO_CAO*")); c2, _ = chay({**moi, "R15_R": "300"}, "het"); a, b = (pd.read_csv(cu_the(v) / "trao_nam.csv") for v in ("ngat", "ngat2")); ket("Gõ lại lệnh sau khi bị ngắt", "chạy tiếp, dùng lại các khối đã có, kết quả y hệt lần chạy không bị ngắt", f"mã {c}, {c2}; dùng lại {lai}/{len(giu)} khối; {'y hệt' if a.equals(b) else 'KHÁC'}", c == c2 == 0 and lai == len(giu) > 0 and a.equals(b) and bam(cu_the("ngat") / "duong_di.csv") == bam(cu_the("ngat2") / "duong_di.csv"))


def nhom_thieu():
    g = NHAP / "tho_thieu"; shutil.rmtree(g, ignore_errors=True); g.mkdir(); [os.symlink(p, g / p.name) for p in sinh(KHO).iterdir() if p.name != "tho"]; (g / "tho").mkdir(); [os.symlink(p, g / "tho" / p.name) for p in (KHO / "tho").iterdir() if p.name != "bls"]; (g / "tho/bls").mkdir(); [os.symlink(p, g / "tho/bls" / p.name) for p in (KHO / "tho/bls").iterdir() if "2010" not in p.name]
    e = mt(KHO, "thieu", R15_THO=g / "tho"); c, s = chay(e, "vw"); ket("Thiếu một tệp thất nghiệp", "dừng ở bước 0, nói tên tệp và chỗ lấy, dòng cuối CHƯA XONG, chưa chạy bước nào khác", f"mã {c}; có tên tệp: {'BLS_2010.xlsx' in s}; {cuoi(s)[:40]}", c == 2 and "BLS_2010.xlsx" in s and "Lấy ở đâu" in s and cuoi(s).startswith("== CHƯA XONG") and "7a_hieu_chuan" not in s)
    ra = []
    for ten, xoa, phan, mong, chu in (("1981–1987", range(1981, 1988), "het", 2, "1981"), ("1981–1987", range(1981, 1988), "jio", 0, ""), ("1985", (1985,), "jio", 2, "1985"), ("không năm nào", (), "het", 0, "")):
        n = g / "tho/nclimgrid"; n.unlink() if n.is_symlink() else shutil.rmtree(n); n.mkdir(); [os.symlink(p, n / p.name) for p in (KHO / "tho/nclimgrid").iterdir() if p.name not in {str(y) for y in xoa}]; b = g / "tho/bls"; shutil.rmtree(b) if not b.is_symlink() else b.unlink(); os.symlink(KHO / "tho/bls", b)
        (NHAP / "thieu/tam").mkdir(parents=True, exist_ok=True); x = subprocess.run([sys.executable, "-B", str(O / "0_kiem_tep.py"), phan], capture_output=True, text=True, env=e); y = next((z for z in x.stdout.splitlines() if "Nhiệt và mưa ngày" in z), ""); ra.append((f"thiếu {ten}, {phan}", x.returncode, x.returncode == mong and (not chu or chu in y and "THIẾU" in y)))
    ket("Nhiệt NOAA thiếu năm: bước kiểm tệp", "het đòi từ 1981, jio đòi từ 1988, không cho thủng năm ở giữa", "; ".join(f"{a}: mã {b}" for a, b, _ in ra), all(d for *_, d in ra))


def nhom_cu():
    e = chep("cu"); r = cu_the("cu"); b8 = lambda p="het": (lambda x: (x.returncode, x.stdout + x.stderr))(subprocess.run([sys.executable, "-B", str(O / "8_bao_cao.py"), p], capture_output=True, text=True, env=e)); subprocess.run([sys.executable, "-B", str(O / "loi.py"), "khoa_dau_vao"], env=e, capture_output=True); c0, _ = b8(); p = r / "he_so.csv"; cu = p.read_text(encoding="utf-8"); d = cu.splitlines(); d[1] = d[1].replace("0", "1", 1); p.write_text("\n".join(d) + "\n", encoding="utf-8"); c1, s1 = b8(); p.write_text(cu, encoding="utf-8"); c2, _ = b8(); ket("Sửa tay một số trong he_so.csv rồi viết báo cáo", "từ chối; trả lại như cũ thì viết được", f"mã {c0}, {c1}, {c2}; {s1.strip()[-120:]}", (c0, c2) == (0, 0) and c1 != 0 and "chưa đủ kết quả" in s1)
    t = NHAP / "cu/tam/jio_nam.parquet"; d = pd.read_parquet(t); d["ty_le_bp"] *= 1.01; d.to_parquet(t, index=False); c1, s1 = b8(); ket("Bảng trung gian đổi sau khi đã chạy", "báo cáo từ chối kết quả JIO cũ", f"mã {c1}", c1 != 0 and "dựng lại bài JIO" in s1); c, s = chay(e, "jio"); ket("Gõ lại lệnh khi bảng trung gian đã bị đổi", "bước 1 dựng lại bảng đúng như cũ, bước 5 dùng lại", f"mã {c}; {cuoi(s)[:30]}", c == 0 and bam(t) == bam(NHAP / "goc/tam/jio_nam.parquet"))
    c, s = chay({**e, "R15_THO": str(NHAP / "tho_thieu_x")}, "vw"); ket("Chạy tiếp với đường dẫn đầu vào khác", "dừng, nói đường dẫn nào đổi", f"mã {c}", c != 0 and "THO: lần trước" in s and cuoi(s).startswith("== CHƯA XONG"))


def nhom_khoa_goi():
    g = NHAP / "goi_sao"; shutil.rmtree(g, ignore_errors=True); shutil.copytree(GOI, g, ignore=shutil.ignore_patterns("__pycache__")); (g / "PLAN.sha256").unlink(missing_ok=True); that = dict(SACH); khong = lambda s: "khoa_dau_vao" not in s and "0_kiem_tep" not in s; ra = []
    c, s = chay(that, "vw", g); ra.append(("chưa có PLAN.sha256", c == 1 and "chưa có PLAN.sha256" in s and khong(s) and cuoi(s) == "== CHƯA XONG.")); lenh = re.search(r"```\n(shasum[^\n]*)\n```", (GOI / "README.md").read_text(encoding="utf-8")); subprocess.run(["bash", "-c", f"cd '{g}' && {lenh[1]}"], check=True); du = (g / "PLAN.sha256").read_text(encoding="utf-8")
    c, s = chay(that, "vw", g); ra.append(("lệnh khoá gói trong README lập được PLAN đủ tệp; thiếu dữ liệu thì dừng ở bước 0", "Kiểm băm: khớp" in s and "khoa_dau_vao" in s and c != 0)); (g / "PLAN.sha256").write_text("\n".join(x for x in du.splitlines() if "6_trao_nam" not in x) + "\n", encoding="utf-8"); c, s = chay(that, "vw", g); ra.append(("PLAN thiếu một tệp code", c == 1 and "code/6_trao_nam.py" in s and khong(s)))
    (g / "PLAN.sha256").write_text(du, encoding="utf-8"); f = g / "code/6_trao_nam.py"; f.write_text(f.read_text(encoding="utf-8") + "\n", encoding="utf-8"); c, s = chay(that, "vw", g); ra.append(("code đổi sau khi khoá", c == 1 and "tệp khác bản đã băm: code/6_trao_nam.py" in s and khong(s))); c, s = chay({**that, "R15_R": "99"}, "vw", g); ra.append(("còn biến chỉ dùng để thử", c == 1 and "R15_R=99" in s and khong(s)))
    c, s = chay({**that, "R15_GIA": "1", "R15_THO": "/x"}, "vw"); ra.append(("R15_GIA=1 mà thiếu đường dẫn", c == 1 and "chưa đặt R15_TAM" in s and khong(s))); c, s = chay(that, "abc"); ra.append(("tên phần sai", c == 1 and "vw | jio | het" in s))
    c, s = chay({**mt(sinh(KHO), "quen", R15_GIA="BO"), **{k: "" for k in NHO}}, "vw", g); (g / "code/6_trao_nam.py").write_text((O / "6_trao_nam.py").read_text(encoding="utf-8"), encoding="utf-8"); e = {k: v for k, v in mt(KHO, "quen", R15_GIA="BO").items() if k not in NHO}; c, s = chay(e, "vw", g); ra.append(("tệp thô giả nhưng quên R15_GIA", c != 0 and "dữ liệu GIẢ nhưng R15_GIA không bằng 1" in s and "7a_hieu_chuan" not in s))
    for t, d in ra: ket(f"Khoá gói và chế độ dữ liệu: {t}", "dừng đúng chỗ, chưa đọc số nào", "đúng" if d else "SAI: " + s[-200:], d)


def nhom_rieng():
    e = chep("rieng", ("dau/4.json", "dau/5.json", "dau/6_*", "dau/7.json", "CHON*", "muc_*", "CACH_HIEU.csv", "he_so.csv", "trao_nam*", "duong_di*", "BAO_CAO*", "bang_mau*", "tam_trao", "kiem_ro_ri.csv")); r = cu_the("rieng"); shutil.rmtree(NHAP / "rieng/tam"); c, s = chay(e, "vw"); b = (r / "BAO_CAO.md").read_text(encoding="utf-8"); ket("bash chay.sh vw một mình", "có VW, không có JIO, nói rõ phần so chưa chạy", f"mã {c}; {cuoi(s)[:30]}", c == 0 and "Bài VW: nhãn" in b and "Bài JIO: nhãn" not in b and "chưa chạy. Lệnh: `bash chay.sh het`" in b and not (NHAP / "rieng/tam/jio_nam.parquet").exists())
    hs = pd.read_csv(r / "he_so.csv", dtype=str, keep_default_na=False); c, s = chay(e, "jio"); b = (r / "BAO_CAO.md").read_text(encoding="utf-8"); ket("rồi bash chay.sh jio", "báo cáo có cả hai bài", f"mã {c}", c == 0 and "Bài VW: nhãn" in b and "Bài JIO: nhãn" in b and "chưa chạy. Lệnh" in b); h2 = pd.read_csv(r / "he_so.csv", dtype=str, keep_default_na=False); h2 = h2[h2.bai == "VW"][list(hs)].reset_index(drop=True); ket("Dòng VW trong tệp csv chung sau khi JIO ghi thêm", "y nguyên từng ký tự", f"{len(hs)} dòng", h2.equals(hs)); c, s = chay(e, "het"); a, g = (pd.read_csv(x / "duong_di.csv") for x in (r, cu_the("goc"))); ket("rồi bash chay.sh het", "bước 4, 5, 6 dùng lại; phần so trùng lần chạy trọn", f"mã {c}; {s.count('đã xong từ trước, dùng lại')} bước dùng lại", c == 0 and s.count("đã xong từ trước, dùng lại") == 6 and a.equals(g))


def nhom_chinh():
    """Ép kết quả hiệu chuẩn thành đạt mốc, để thấy cách báo cáo viết khi p dùng được và khi phần đóng góp được lên bảng chính."""
    goc(); shutil.rmtree(NHAP / "chinh", ignore_errors=True); r = cu_the("chinh"); (r / "dau").mkdir(parents=True); shutil.copytree(cu_the("goc") / "hieu_chuan", r / "hieu_chuan"); shutil.copy(cu_the("goc") / "mo_phong_buoc6.csv", r); shutil.copy(cu_the("goc") / "dau/mo_phong.json", r / "dau"); e = mt(sinh(NHAP / "tho_5", "--hat_giong", "5"), "chinh"); p = r / "hieu_chuan/D_hieu_chuan.json"; h = json.loads(p.read_text(encoding="utf-8")); h["khoi_phan"] = "ii3"
    for z in h["kiem"].values(): z.update(dat=True, cach="ii3", ly_do="chỉ cách (ii) với khối 3 năm đạt mốc báo nhầm; khối ngắn hơn không đạt")
    for l in ("nn", "nh"): [z.update(in_khoang=True) for z in [*h["khoang"][l].values(), *h["phan"][l].values()]]
    p.write_text(json.dumps(h, ensure_ascii=False), encoding="utf-8"); subprocess.run([sys.executable, "-B", str(O / "buoc.py"), "ghi", "7a"], env=e, check=True); c, s = chay(e, "het"); b = (r / "BAO_CAO.md").read_text(encoding="utf-8"); d = pd.read_csv(r / "duong_di.csv"); d1 = d[(d.ban == "bản chính") & (d.ten == "D1")].set_index("loai_no"); ph = d[(d.ban == "bản chính") & (d.muc == "phần của V − J") & ~d.ten.str.startswith("Tổng")]; ok = c == 0 and "chưa đủ tin cậy" not in b.split("## 2.")[1].split("## 3.")[0]; mo = []
    for l in ("nn", "nh"): ngoai = not d1.lo[l] <= 0 <= d1.hi[l]; q = ph[ph.loai_no == l]; mo.append(f"{l}: khoảng D1 {'không ' if ngoai else ''}chứa 0, phần góp ở bảng {q.bang.iloc[0]}"); ok &= (q.bang == ("chính" if ngoai else "phụ lục")).all() and all((f"{x.ten} {so_viet(x.bp, 2)} bp [{so_viet(x.lo, 2)}; {so_viet(x.hi, 2)}]" in b) == ngoai for x in q.itertuples())
    ket("Hiệu chuẩn đạt mốc: khoảng 95% được in, phần đóng góp nằm đúng bảng theo D1", "đúng quy tắc, tóm tắt không có câu cảnh báo p", "; ".join(mo), ok); sys.path.insert(0, str(O)); os.environ.update({k: v for k, v in e.items() if k.startswith("R15_")}); import loi as L; n = L.nap("8_bao_cao.py").so_dong(b); ket("Độ dài báo cáo ở trường hợp này", "không quá hai trang", f"{n:.0f} dòng", n <= 112)


def nhom_gdd():
    g = sinh(NHAP / "tho_gdd", "--nhieu", "0", "--jio", "0.02,0,0.018,0", "--hat_giong", "9"); goc(); shutil.rmtree(NHAP / "gdd", ignore_errors=True); r = cu_the("gdd"); r.mkdir(parents=True); shutil.copytree(cu_the("goc") / "hieu_chuan", r / "hieu_chuan"); (r / "dau").mkdir(); shutil.copy(cu_the("goc") / "dau/7a.json", r / "dau"); c, s = chay(mt(g, "gdd"), "jio"); h = pd.read_csv(r / "he_so.csv"); h = h[(h.bai == "JIO") & (h.ban_chinh.astype(str) == "True")].set_index(["hoi_quy", "bien"]).he_so
    a, b1, c1 = (h["tre12", x] for x in ("+1°C, phần GDD", "+1°C, phần EDD", "+1°C")); ket("Tác động chỉ cài ở GDD (0,02 và 0,018), không cài ở EDD, không nhiễu, chạy từ tệp thô qua bước 5", "phần GDD chiếm hết, phần EDD quanh 0 (dưới 3% phần GDD)", f"mã {c}; GDD {a:.2f}, EDD {b1:.3f}, cộng {c1:.2f} bp", c == 0 and abs(b1) < .03 * abs(a))
    sys.path.insert(0, str(O)); os.environ.update({k: v for k, v in mt(g, "gdd").items() if k.startswith("R15_")}); import loi as L; J = L.nap("5_dung_JIO.py"); M = J.dung_mau(J.doc_bang(), json.loads((r / "muc_JIO.json").read_text())["cach"]); m = M["m"].iloc[J.chon_dong(M, "tre12")].merge(pd.read_parquet(g / "dap_an/jio_nam.parquet")[["cert", "nam", "luon_0", "ty_le_bp"]].rename(columns=dict(ty_le_bp="goc")), on=["cert", "nam"]); bien = J.ten_bien("tre12")
    def hq(d, y, tg):                                                          # hồi quy viết riêng: trừ trung bình ngân hàng rồi bình phương nhỏ nhất
        n, _ = pd.factorize(d.cert); tru = lambda x: x - np.column_stack([np.bincount(n, z) / np.bincount(n) for z in x.T])[n]; X = np.column_stack([d[bien].to_numpy(float), tg(d)]); return dict(zip(bien, np.linalg.lstsq(tru(X), tru(d[[y]].to_numpy(float))[:, 0], rcond=None)[0]))
    k5 = hq(m, "y", lambda d: L.ns(d.nam, L.nut_ns(d.nam, "phan_vi"))); lech = max(abs(k5[x] - h["tre12", x]) for x in bien); ket("Hệ số của bước 5 trên bảng dựng từ tệp thô, so với hồi quy viết riêng ở đây", "lệch dưới 1e-8", f"{lech:.0e}", lech < 1e-8)
    z = hq(m[(m.luon_0 == 0) & (m.goc > 0)], "goc", lambda d: pd.get_dummies(d.nam).to_numpy(float)[:, 1:]); ket("Cùng bảng đó, thay đường cong bằng hiệu ứng năm, chưa cắt đuôi", "GDD 0,02 và 0,018; EDD 0 và 0; lệch dưới 0,0003", {x: round(float(z[x]), 5) for x in ("gdd1", "gdd2", "edd1", "edd2")}, max(abs(z["gdd1"] - .02), abs(z["gdd2"] - .018), abs(z["edd1"]), abs(z["edd2"])) < 3e-4); print(f"  (với đường cong bốn thành phần thì hai hệ số GDD là {h['tre12', 'gdd1']:.4f} và {h['tre12', 'gdd2']:.4f}: dao động theo năm cài trong dữ liệu giả không nằm trọn trong đường cong)")


def nhom_cot():
    """Thay mọi con số trong tệp kết quả bằng số bịa đôi một khác nhau rồi viết lại ba bảng và câu mô phỏng: in nhầm cột nào cũng lộ, kể cả hai cột vốn bằng nhau trên dữ liệu giả."""
    e = goc(); sys.path.insert(0, str(O)); os.environ.update({k: v for k, v in e.items() if k.startswith("R15_")}); import loi as L; B = L.nap("8_bao_cao.py"); sai, dem = [], 0
    class Gia(B.KetQua):
        def __init__(self): self.ra, self.tam = cu_the("goc"), NHAP / "goc/tam"; self.dau = {b: dict(luc="", chay_giay=0) for b in ("7a", "4", "5", "6_vw", "6_jio", "7", "mo_phong", "tu_kiem")}; self.dem, self.kho = 0, {}
        def moi(self): self.dem += 1; return (-1) ** self.dem * (1 + self.dem * .37)
        def ty(self): return .001 + (abs(self.moi()) * 7919 % 989) / 1000
        def csv(self, t, bai=None):
            if t not in self.kho:
                d = pd.read_csv(self.ra / t); co = lambda v: np.isfinite(pd.to_numeric(v, errors="coerce"))
                for c in {"muc_tai_lap.csv": ["goc", "se_goc", "dung", "se_dung", "lech_pt"], "trao_nam.csv": ["tac_dong"], "duong_di.csv": ["bp", "phan_gdd", "phan_edd"], "he_so.csv": ["he_so"]}.get(t, []): d[c] = [self.moi() if co(v) else v for v in d[c]]
                if t == "muc_tai_lap.csv":
                    for c in ("n_goc", "n_dung"): d[c] = [1000 + int(abs(self.moi()) * 100) for _ in d[c]]
                if t == "trao_nam.csv":
                    for c in ("p_goc", "p_trao", "p_doan", "ty_le_goi_co_y_nghia", "ty_le_lo", "ty_le_hi"): d[c] = [self.ty() for _ in d[c]]
                if t == "duong_di.csv": m = d.muc == "hiệu"; d[["lo", "hi", "p"]] = d[["lo", "hi", "p"]].astype(float); d.loc[m, "lo"] = [-50 - abs(self.moi()) for _ in range(m.sum())]; d.loc[m, "hi"] = [50 + abs(self.moi()) for _ in range(m.sum())]; d.loc[m, "p"] = [self.ty() for _ in range(m.sum())]
                if t == "mo_phong_buoc6.csv": f = lambda: f"{abs(self.moi()) % 90:.1f}"; d["da_ra"] = [f"{f()}% (khoảng 95% của tỷ lệ: {f()}–{f()}%), 200 bộ" if "bộ" in str(x) else x for x in d.da_ra]
                self.kho[t] = d
            d = self.kho[t]; return d[d.bai == bai].copy() if bai else d.copy()
        def json(self, t):
            d = super().json(t)
            if t == "hieu_chuan/D_hieu_chuan.json":
                for h, z in d["kiem"].items():
                    for l in ("nn", "nh"):
                        for c, q in z[l].items():
                            if isinstance(q, dict) and "bao_nham_moi" in q: s = sum(map(ord, h + l + c)); q["bao_nham_moi"] = {"0": (s % 83) / 1000, "5": (s % 79 + 100) / 1000}
            return d
    def so(ten, ra, mong):
        nonlocal dem; dem += 1; sai.extend([f"{ten}: in {ra}, đúng ra {mong}"] * (ra != mong))
    K = Gia(); v = so_viet; ng = lambda x: f"{int(x):,}".replace(",", "."); p3 = lambda x: v(x, 3) if x >= .001 else "< 0,001"; pt = lambda x: v(100 * x, 1) + "%"
    tl, hs = K.csv("muc_tai_lap.csv"), K.csv("he_so.csv"); tl = tl[(tl.bai == "VW") | (tl.quyet_nhan.astype(str) == "True")]; md = B.muc_tai_lap(K); H = hang(md, "VW") + hang(md, "JIO")
    for h, z in zip(H, tl.itertuples()):
        k = 4 if z.bai == "VW" else 2; so(h[0] + ", số gốc", h[1], f"{v(z.goc, k)} ({v(z.se_goc, k)})"); so(h[0] + ", dựng lại", h[2], f"{v(z.dung, k)} ({v(z.se_dung, k)})"); so(h[0] + ", lệch", h[4].split("%")[0], v(z.lech_pt, 0)); so(h[0] + ", n", h[5], f"{ng(z.n_goc)} → {ng(z.n_dung)}")
        if z.bai == "JIO": q = hs[(hs.bai == "JIO") & (hs.hoi_quy == z.ma) & (hs.ban_chinh.astype(str) == "True")].drop_duplicates("bien", keep="last").set_index("bien").he_so; so(h[0] + ", GDD; EDD", h[3], f"{v(q['+1°C, phần GDD'], 2)}; {v(q['+1°C, phần EDD'], 2)}")
    tr = K.csv("trao_nam.csv"); tr = tr[tr.dai_luong.isin(["hệ số ngày nóng", "+1°C", "+1°C, hiệu hai giai đoạn"]) & tr.nut.fillna("phân vị đều").eq("phân vị đều")]; md = B.muc_trao(K); T = {x[0]: x for x in hang(md, "VW") + hang(md, "JIO")}
    for z in tr.itertuples():
        if z.hoi_quy in B.HQ6: h = T[B.HQ6[z.hoi_quy]]; [so(f"{h[0]}, cột {i + 1}", h[i], x) for i, x in enumerate((v(z.tac_dong, 4 if z.bai == "VW" else 2), p3(z.p_goc), p3(z.p_trao), f"{p3(z.p_doan)} ({z.so_doan} đoạn)", f"{pt(z.ty_le_goi_co_y_nghia)} ({pt(z.ty_le_lo)}–{pt(z.ty_le_hi)})"), 1)]
    mp, mong = K.csv("mo_phong_buoc6.csv"), []
    for th, cach in (("Không tác động", "tráo năm, đều"), ("Xu hướng chung", "tráo năm, đều"), ("Xu hướng chung", "đoạn năm liền")):
        for b in ("VW", "JIO"): x = mp[mp.phep_thu.str.startswith(f"{th}, cách {b}") & mp.phep_thu.str.contains(f"theo {cach}")].da_ra.iloc[0]; a = re.findall(r"[\d.]+", x.replace("95%", "")); mong.append(f"{a[0]}% ({a[1]}–{a[2]})".replace(".", ","))
    so("câu mô phỏng", re.findall(r"[\d,]+% \([\d,]+–[\d,]+\)", B.muc_mo_phong(K)), mong)
    d = K.csv("duong_di.csv"); d = d[d.ban == "bản chính"]; md = B.muc_so(K); hc = K.json("hieu_chuan/D_hieu_chuan.json")
    for l, t in (("nn", "nông nghiệp"), ("nh", "toàn ngân hàng")):
        x = d[d.loai_no == l]
        for h, m in (("D0", "mẫu riêng"), ("D1", "phần chung I"), ("D0 − D1", None)):
            q = next(z for z in hang(md, t) if z[0] == f"{t}, {h}"); r = x[(x.muc == "hiệu") & (x.ten == h)].iloc[0]; bn = hc["kiem"][h][l][r.cach]["bao_nham_moi"]; [so(f"{t}, {h}, cột {i + 1}", q[i], y) for i, y in ((3, v(r.bp, 2)), (4, f"[{v(r.lo, 2)}; {v(r.hi, 2)}]"), (5, p3(r.p)), (7, f"{pt(bn['0'])}; {pt(bn['5'])}"))]
            if m: a, b = (x[(x.muc == "tác động") & (x.ten == f"cách {y}, {m}")].iloc[0] for y in ("VW", "JIO")); so(f"{t}, {h}, cách VW", q[1], v(a.bp, 2)); so(f"{t}, {h}, cách JIO", q[2], f"{v(b.bp, 2)} ({v(b.phan_gdd, 2)}; {v(b.phan_edd, 2)})")
    ket("Mọi cột của ba bảng và câu mô phỏng, khi mỗi ô là một số bịa khác nhau", "106 ô, không ô nào in nhầm", f"{dem} ô, nhầm {len(sai)}: {sai[:3]}", dem == 106 and not sai)


def nhom_dau():
    """Các chỗ phải dừng hoặc phải tính lại của chay.sh, buoc.py, khoa.py, 8_bao_cao.py mà nhóm khác không canh."""
    e = chep("dau"); r = cu_the("dau"); py = lambda *a, **t: subprocess.run([sys.executable, "-B", *map(str, a)], capture_output=True, text=True, env={**e, **t}, cwd=O); xong = lambda *b, **t: [py("buoc.py", "xong", x, **t).returncode == 0 for x in b]; BA = ("4", "5", "6_vw", "6_jio", "7")
    a, b = xong(*BA), xong("6_vw", "6_jio", "7", R15_R="100"); ket("Đổi số lượt tráo", "dấu của bước 6 và 7 hết hiệu lực; chưa đổi thì còn", f"trước {a}; sau {b}", all(a) and not any(b))
    p = r / "hieu_chuan/D_hieu_chuan.json"; cu = p.read_bytes(); p.write_bytes(cu + b" "); b = xong(*BA); p.write_bytes(cu); ket("Đổi tệp hiệu chuẩn", "dấu của bước 4 đến 7 hết hiệu lực; trả lại thì còn", f"{b}; {xong(*BA)}", not any(b) and all(xong(*BA)))
    p = r / "muc_VW.json"; cu = p.read_bytes(); p.unlink(); x = py("buoc.py", "ghi", "4"); p.write_bytes(cu); ket("Ghi dấu khi thiếu một tệp ra", "từ chối, nói tên tệp", f"mã {x.returncode}; {x.stderr.strip()[-80:]}", x.returncode != 0 and "muc_VW.json" in x.stderr)
    py("loi.py", "khoa_dau_vao"); p = r / "kiem_ro_ri.csv"; cu = p.read_text(encoding="utf-8"); p.write_text(cu.replace("ĐẠT", "HỎNG", 1), encoding="utf-8"); x = py("8_bao_cao.py", "het"); p.write_text(cu, encoding="utf-8"); y = py("8_bao_cao.py", "het"); s = x.stdout + x.stderr; ket("Bảng kiểm rò rỉ có một dòng HỎNG", "không viết báo cáo; trả lại thì viết được", f"mã {x.returncode}, {y.returncode}; {s.strip()[-90:]}", x.returncode != 0 and "HỎNG" in s and y.returncode == 0)
    s = (cu_the("goc") / "chay_log.txt").read_text(encoding="utf-8"); ket("Nhật ký chay_log.txt của lần chạy trọn", "có đủ từ dòng đầu tới dòng cuối", f"{len(s.splitlines())} dòng", "0_kiem_tep.py het" in s and "8_bao_cao.py het" in s and "== XONG phần HET" in s)
    ra = []
    for ten, ma in (("hỏng", 1), ("đạt", 0)):                                  # hai tệp thử được thay bằng bản rút gọn, chỉ để xem chay.sh làm gì với kết quả của chúng
        g = NHAP / f"goi_tu_kiem_{ma}"; shutil.rmtree(g, ignore_errors=True); shutil.copytree(GOI, g, ignore=shutil.ignore_patterns("__pycache__")); viec = f"tu_kiem_{ma}"; shutil.rmtree(NHAP / viec, ignore_errors=True)
        for t in ("thu_du_lieu", "thu_uoc_luong"): (g / f"code/{t}.py").write_text(f"import sys, pathlib\np = pathlib.Path(sys.argv[1]); p.mkdir(parents=True, exist_ok=True); (p / '{t}.csv').write_text('a\\n1\\n')\nprint('{'KHÔNG ĐẠT' if ma else 'ĐẠT'} phép thử rút gọn'); sys.exit({ma})\n", encoding="utf-8")
        (g / "code/7a_hieu_chuan.py").write_text("import sys; sys.exit('tới bước 7a')\n", encoding="utf-8"); c, s = chay(mt(KHO, viec, R15_BO_TU_KIEM="BO"), "vw", g); ra.append((ten, c, "tới bước 7a" in s, "không qua phép tự kiểm" in s, (cu_the(viec) / "dau/tu_kiem.json").exists()))
    ket("Tự kiểm của chay.sh", "hỏng thì dừng, không ghi dấu, không tới bước 7a; đạt thì ghi dấu rồi đi tiếp", ra, ra[0][1] != 0 and ra[0][2:] == (False, True, False) and ra[1][2:] == (True, False, True))


if __name__ == "__main__":
    t0 = time.time(); V = dict(het=nhom_het, lai=nhom_lai, hai_lan=nhom_hai_lan, ngat=nhom_ngat, chet=nhom_chet, thieu=nhom_thieu, cu=nhom_cu, khoa_goi=nhom_khoa_goi, rieng=nhom_rieng, chinh=nhom_chinh, gdd=nhom_gdd, cot=nhom_cot, dau=nhom_dau)
    for t in CHI or V:
        try: V[t]()
        except (Exception, SystemExit) as x:
            import traceback; traceback.print_exc(); ket(f"Nhóm {t} chạy hết", "không lỗi", f"{type(x).__name__}: {x}", False)
    k = sum(x["dat"] for x in KQ); print(f"\nDỮ LIỆU GIẢ. {k}/{len(KQ)} phép đạt, {time.time() - t0:.0f} giây. Bảng: {NHAP / 'thu_ghep.csv'}"); sys.exit(0 if k == len(KQ) else 1)
