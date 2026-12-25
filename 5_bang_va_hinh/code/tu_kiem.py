"""Tự kiểm trên kết quả giả, rồi ghi TU_KIEM.md và tu_kiem/.
Dùng: python3 code/tu_kiem.py <thư mục ket_qua_gia>   (chạy từ thư mục nào cũng được)
Không sửa thư mục đầu vào: mọi phép thử đổi số, xoá tệp làm trên bản sao tạm."""
import contextlib
import csv
import io
import json
import os
import platform
import random
import re
import shutil
import sys
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ.setdefault("MPLBACKEND", "Agg")
for _b in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):  # đã chạy nhiều tiến trình thì mỗi tiến trình một luồng
    os.environ.setdefault(_b, "1")
DAY = Path(__file__).resolve().parent
sys.path.insert(0, str(DAY))
import kiem_nguoc as KN  # noqa: E402

BANG = [f"T{i}" for i in range(1, 7)]
HINH = [f"H{i}" for i in range(1, 6)]
DAU_RA = [f"{b}.{d}" for b in BANG for d in ("docx", "csv")] + [f"{h}.{d}" for h in HINH for d in ("png", "pdf")]
CAU = "p này chưa đủ tin cậy, không gọi là có ý nghĩa thống kê"


def sao(goc, dich, kd):
    """Bản sao đủ bốn nguồn; kd: lấy r16_khong_dat làm r16."""
    for t in ("r12", "r14", "r18"):
        shutil.copytree(goc / t, dich / t)
    shutil.copytree(goc / ("r16_khong_dat" if kd else "r16"), dich / "r16")


def chay(vao, ra):
    import chay as C
    for t in ("R18", "R12", "R16", "R14"):
        os.environ.pop("P9_" + t, None)
    sys.argv = ["chay.py", str(vao), str(ra)]
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        return C.main()


def o_docx(ra):
    """{(bảng, bảng con, hàng, cột): chữ}"""
    k = KN.Kiem(".", ra)
    kq = {}
    for b in BANG:
        for i in range(2 if b == "T1" else 1):
            try:
                for y, h in enumerate(k.bang(b, i)):
                    for x, s in enumerate(h):
                        kq[(b, i, y, x)] = s
            except IndexError:
                pass
    return kq


def chu_docx(p):
    from docx import Document
    d = Document(str(p))
    return "\n".join([q.text for q in d.paragraphs] + [c.text for t in d.tables for r in t.rows for c in r.cells]
                     + [q.text for s in d.sections for q in s.header.paragraphs])


# ------------------------------------------------------------ các việc
def viec_nen(a):
    """Lần chạy đủ tệp: đủ đầu ra, từng ô khớp, luật chữ, số trong hình khớp tệp gốc."""
    goc, kd = a
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        sao(goc, t / "v", kd)
        ma = chay(t / "v", t / "r")
        thieu = [f for f in DAU_RA if not (t / "r" / f).is_file()]
        kq = KN.Kiem(t / "v", t / "r").chay()
        loi = []
        for b in BANG:
            s = chu_docx(t / "r" / f"{b}.docx")
            loi += luat_chu(b, s, kd and b != "T1")
            if "DỮ LIỆU GIẢ" not in s:
                loi.append(f"{b}: thiếu nhãn DỮ LIỆU GIẢ")
        so, l2 = xet_hinh(t / "v", kd)
        return {"kd": kd, "ma": ma, "thieu": thieu, "o": kq, "loi": loi + l2, "diem": so}


def luat_chu(ten, s, phai_canh_bao):
    loi, con = [], s.replace(CAU, "")
    if phai_canh_bao != (CAU in s):
        loi.append(f"{ten}: câu cảnh báo {'thiếu' if phai_canh_bao else 'thừa'}")
    if "*" in s:
        loi.append(f"{ten}: có dấu sao")
    for tu in (r"\bcó ý nghĩa\b", r"\brõ\b", r"\bđịnh trước\b", r"\bđăng ký trước\b", r"\bđầu tiên\b", r"không có tác động", r"\bnan\b", r"\binf\b"):
        if re.search(tu, con, re.I):
            loi.append(f"{ten}: có chữ {tu}")
    if re.search(r"(?<![\w–])-\d", con):
        loi.append(f"{ten}: dấu trừ gõ bằng gạch nối")
    return loi


def xet_hinh(vao, kd):
    """Lấy số từ chính các đối tượng đã vẽ, so với tệp gốc đọc bằng csv."""
    import hinh as H
    from matplotlib.text import Text
    from nguon import Nguon, doc_khoi
    ng = Nguon(vao)
    k = doc_khoi(ng)
    f = {h: H.HAM[h](ng, k, True) for h in HINH}
    loi, dem = [], {}
    doc = lambda p: list(csv.DictReader(open(vao / p, encoding="utf-8-sig", newline="")))

    def so(h, ve, goc):
        ve, goc = sorted(ve), sorted(goc)
        dem[h] = dem.get(h, 0) + len(goc)
        if len(ve) != len(goc) or any(abs(a - b) > 1e-9 for a, b in zip(ve, goc)):
            loi.append(f"{h}: số đã vẽ khác tệp gốc ({len(ve)} và {len(goc)} điểm)")
    d = doc("r16/p9_bao_nham_sai_so_thuong.csv")
    for a, tk in zip(f["H1"].axes, ("phổ biến", "chính")):
        so("H1", [p.get_height() for p in a.patches],
           [float(r["bao_nham_khoi"]) * 100 for r in d if r["thiet_ke"] == tk and r["y"] != "NPL_nn5"])
    d = [r for r in doc("r16/ck_bang.csv") if r["bang"] != "đủ cỡ" and (r["phep"], r["quan_tinh_nhiet"]) == ("chính", "mức đo được")]
    a = f["H2"].axes[0]
    so("H2", [y for l in a.lines if l.get_linestyle() == "None" for y in l.get_ydata()], [float(r["bao_nham"]) * 100 for r in d])
    j = json.loads((vao / "r16/chon_khoi.json").read_text("utf-8"))["ty_le_bao_nham"]
    so("H2", [y for l in a.lines if l.get_marker() == "_" for y in l.get_ydata()],
       [v[x] * 100 for v in j.values() for x in ("nho_nhat", "lon_nhat")])
    d, p1 = doc("r16/p8_bo_tung_nam.csv"), {r["cot"]: float(r["he_so"]) for r in doc("r16/p1_cac_cot.csv")}
    for a, c in zip(f["H3"].axes, "AC"):
        q = [l for l in a.lines if l.get_marker() == "o"][0]
        so("H3", [x * 1000 + y for x, y in zip(q.get_xdata(), q.get_ydata())],
           [float(r["nam_bo"]) * 1000 + float(r["he_so"]) for r in d if r["cot"] == c])
        so("H3", [l.get_ydata()[0] for l in a.lines if l.get_marker() != "o"], [p1[c], 0.0])
    d = doc("r14/hoi_quy.csv")
    for i, o in enumerate(("SHR_TB", "NPL_TB", "NPLNN_TB", "SHR_SS", "NPL_SS", "NPLNN_SS")):
        x = sorted((r for r in d if r["o"] == o), key=lambda r: float(r["he_so_1C"]))
        a, b = f["H4"].axes[2 * i: 2 * i + 2]
        so("H4", [y for l in a.lines if l.get_marker() == "o" for y in l.get_ydata()], [float(r["he_so_1C"]) for r in x])
        if [round(y, 12) for l in a.lines if l.get_marker() == "o" for y in l.get_ydata()] != [round(float(r["he_so_1C"]), 12) for r in x]:
            loi.append("H4: chưa xếp từ nhỏ tới lớn")
        # vạch ở phần dưới: đúng vị trí của từng lựa chọn
        ma = [(c, m) for c, ms in H.CHON4 for m in ms]
        for (c, m), v in zip(ma, b.collections):
            so("H4", [s[0][0] for s in v.get_segments()], [n for n, r in enumerate(x) if r[c] == m])
    # H5: mọi điểm và khoảng của phần trên lấy lại từ tệp
    tep = [("p1_cac_cot.csv", lambda r, c: r["cot"] in (c, c + "_xh")), ("p4_bang_nam.csv", None), ("p2_nen_khac.csv", None),
           ("dc_doi_chung.csv", None), ("dc_ngo_dau_khac.csv", None),
           ("p7_vung_nam_farmshare.csv", lambda r, c: r["cot"] == c and r["ten_y"] == "tỷ trọng")]
    for i, c in enumerate("AC"):
        a = f["H5"].axes[i]
        y = [r for t, h in tep for r in doc("r16/" + t) if r["y"] == "DSHR" and (h(r, c) if h else r["cot"] == c)]
        rong = [float(r["he_so"]) for r in doc("r16/p8_nen_do_lai.csv") if r["y"] == "DSHR" and r["cot"] == c]
        n = [r for r in doc("r16/p8_hai_nua.csv") if r["y"] == "DSHR" and r["cot"] == c][0]
        rong += [float(n[x]) for x in ("he_so_nua_dau", "he_so_nua_sau", "chenh")]
        rong += [float(r["so_goc"]) for r in doc("r16/dc_doi_chung.csv")
                 if r["y"] == "DSHR" and r["cot"] == c and r["ban"].startswith("thước nóng")]
        diem = [l for l in a.lines if l.get_marker() in ("o", "s")]
        so("H5", [l.get_xdata()[0] for l in diem if l.get_markerfacecolor() != "white"], [float(r["he_so"]) for r in y])
        so("H5", [l.get_xdata()[0] for l in diem if l.get_markerfacecolor() == "white"], rong)
        so("H5", [x for l in a.lines if l.get_marker() == "|" for x in l.get_xdata()],
           [float(r[z]) for r in y for z in ("ci90_lo", "ci90_hi")])
        a = f["H5"].axes[2 + i]
        y = [r for r in doc("r16/p6_log_ty_so.csv") if (r["cot"], r["ban"], r["y"]) == (c, "chính", "DLR")]
        y += [r for r in doc("r16/p7_vung_nam_farmshare.csv") if (r["cot"], r["ten_y"]) == (c, "log tỷ số")]
        so("H5", [l.get_xdata()[0] for l in a.lines if l.get_marker() == "o"], [float(r["he_so"]) for r in y])
        so("H5", [x for l in a.lines if l.get_marker() == "|" for x in l.get_xdata()],
           [float(r[z]) for r in y for z in ("ci90_lo", "ci90_hi")])
    for h, g in f.items():
        g.set_dpi(300)
        g.canvas.draw()
        kh = g.bbox
        ngoai = set()       # nhãn trục nằm ngoài khoảng đang xem: matplotlib không vẽ
        for a in g.axes:
            for tr, (u, v) in ((a.xaxis, sorted(a.get_xlim())), (a.yaxis, sorted(a.get_ylim()))):
                ngoai |= {id(z) for q in tr.get_major_ticks() if not u - 1e-9 <= q.get_loc() <= v + 1e-9 for z in (q.label1, q.label2)}
        chu = [t for t in g.findobj(Text) if t.get_visible() and t.get_text().strip() and id(t) not in ngoai]
        hop = [(t, t.get_window_extent()) for t in chu]
        for n, (t, b) in enumerate(hop):
            for u, c in hop[n + 1:]:
                w, z = min(b.x1, c.x1) - max(b.x0, c.x0), min(b.y1, c.y1) - max(b.y0, c.y0)
                if w > 3 and z > 0.25 * min(b.height, c.height):
                    loi.append(f"{h}: chữ đè nhau: {t.get_text()[:25]} / {u.get_text()[:25]}")
        for t in chu:
            if t.get_fontsize() < 8:
                loi.append(f"{h}: chữ {t.get_fontsize()} điểm: {t.get_text()[:30]}")
            b = t.get_window_extent()
            if (b.x0 < kh.x0 or b.x1 > kh.x1 or b.y0 < kh.y0 or b.y1 > kh.y1):
                loi.append(f"{h}: chữ bị cắt: {t.get_text()[:30]}")
        for a in g.axes:
            b = a.get_tightbbox()
            if b.x0 < kh.x0 or b.x1 > kh.x1 or b.y0 < kh.y0 or b.y1 > kh.y1:
                loi.append(f"{h}: phần vẽ bị cắt ở mép")
        s = "\n".join(t.get_text() for t in chu)
        loi += luat_chu(h, s, kd and h == "H5")
        if "DỮ LIỆU GIẢ" not in s:
            loi.append(f"{h}: thiếu nhãn DỮ LIỆU GIẢ")
        H.plt.close(g)
    return dem, loi


def sua_csv(p, chon, cot, gia_tri):
    with open(p, encoding="utf-8-sig", newline="") as h:
        r = csv.DictReader(h)
        ten, d = r.fieldnames, list(r)
    x = [q for q in d if all(q[a] == b for a, b in chon.items())]
    assert len(x) == 1, (p, chon, len(x))
    x[0][cot] = gia_tri
    with open(p, "w", encoding="utf-8", newline="") as h:
        w = csv.DictWriter(h, ten, lineterminator="\n")
        w.writeheader()
        w.writerows(d)


DOI = [  # (tệp, dòng, cột, số mới, {bảng: số ô phải đổi}, hình phải đổi)
    ("r18/kiem/1_pheu.csv", {"nam": "2001"}, "Connecticut", "7", {"T1": 1}, ""),
    ("r12/T7_nang_suat.csv", {"cay": "ngo", "nhom": "state", "mua": "1", "tu": "1995"}, "beta_1C", "0.98765", {"T2": 1}, ""),
    ("r16/p1_cac_cot.csv", {"cot": "C"}, "he_so", "0.98765", {"T3": 1, "T4": 1}, "H3 H5"),
    ("r16/p1_cac_cot.csv", {"cot": "A"}, "p_khoi_2_nam", "0.777", {"T5": 1}, ""),
    ("r16/p6_log_ty_so.csv", {"cot": "A", "ban": "chính", "y": "DLR"}, "ci90_hi", "9.8765", {"T3": 1}, "H5"),
    ("r16/p7_vung_nam_farmshare.csv", {"cot": "C", "ten_y": "tỷ trọng"}, "p_khoi", "0.4321", {"T3": 1}, ""),
    ("r16/dc_doi_chung.csv", {"cot": "A", "y": "DSHR", "ban": "mưa chia cho độ lệch chuẩn"}, "he_so", "0.5555", {"T4": 1}, "H5"),
    ("r16/p8_nen_do_lai.csv", {"cot": "C", "y": "DSHR", "bien_nen": "nền 2006–2008"}, "he_so", "0.4444", {"T4": 1}, "H5"),
    ("r16/p9_gioi_han_ton_that.csv", {"cot": "C", "y": "NCO_4n"}, "he_so", "8.7654", {"T6": 1}, ""),
    ("r16/p9_gioi_han_ton_that.csv", {"cot": "A", "y": "NCO_2n"}, "he_so", "", {"T6": 1}, ""),
    ("r16/p8_bo_tung_nam.csv", {"cot": "A", "nam_bo": "2003"}, "he_so", "-0.05", {}, "H3"),
    ("r16/p9_bao_nham_sai_so_thuong.csv", {"thiet_ke": "chính", "y": "DSHR", "sai_so_chuan": "cụm bang"}, "bao_nham_khoi", "0.33", {}, "H1"),
    ("r14/hoi_quy.csv", {"ma_hq": "SHR_TB_GDD_t_HQ_B3_0_MUC"}, "he_so_1C", "3.21", {}, "H4"),
]


def anh(ra):
    return {h: (ra / f"{h}.png").read_bytes() for h in HINH}


def nhe():
    """Các phép thử đổi số, xoá tệp chỉ cần so hình cũ với hình mới, nên vẽ 80 dpi cho nhanh; bản gốc vẫn thử ở 300 dpi."""
    from matplotlib.figure import Figure
    if not hasattr(Figure, "_goc"):
        Figure._goc = Figure.savefig
    Figure.savefig = lambda s, p, **k: Figure._goc(s, p, **({**k, "dpi": 80} if "dpi" in k else k))


def nang():
    from matplotlib.figure import Figure
    if hasattr(Figure, "_goc"):
        Figure.savefig = Figure._goc


def viec_doi(a):
    """Một nhóm phép đổi số; mỗi nhóm có một lần chạy gốc để so."""
    goc, ds = a
    kq = []
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        sao(goc, t / "v", False)
        chay(t / "v", t / "r0")
        o0, a0 = o_docx(t / "r0"), anh(t / "r0")
        for tep, chon, cot, moi, bang, hinh in ds:
            cu = (t / "v" / tep).read_bytes()
            sua_csv(t / "v" / tep, chon, cot, moi)
            ma = chay(t / "v", t / "r1")
            o1, a1 = o_docx(t / "r1"), anh(t / "r1")
            doi = [(k, o0.get(k), o1.get(k)) for k in sorted(set(o0) | set(o1)) if o0.get(k) != o1.get(k)]
            n = {}
            for k, _, _ in doi:
                n[k[0]] = n.get(k[0], 0) + 1
            hd = " ".join(h for h in HINH if a0[h] != a1[h])
            lech = sum(r[-1] != "khớp" for r in KN.Kiem(t / "v", t / "r1").chay())
            kq.append({"tep": tep, "dong": "; ".join(chon.values()), "cot": cot, "moi": moi or "(để trống)",
                       "doi": "; ".join(f"{k[0]}: {x} → {y}" for k, x, y in doi).replace("\n", " | "), "hinh": hd,
                       "dat": ma == 0 and n == bang and hd == hinh and lech == 0})
            (t / "v" / tep).write_bytes(cu)
    return kq


def viec_xao(a):
    """Thay MỌI số thực trong các tệp nguồn của bảng bằng số ngẫu nhiên, đổi cả độ dài khối: từng ô vẫn phải khớp."""
    goc, hat = a
    rd = random.Random(hat)
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        sao(goc, t / "v", hat % 2 == 1)
        n = 0
        for p in list((t / "v/r16").glob("*.csv")) + [t / "v/r12/T7_nang_suat.csv"]:
            if p.name in ("p5_tung_bo.csv", "p5_bao_nham.csv", "ck_bang.csv"):
                continue
            with open(p, encoding="utf-8-sig", newline="") as h:
                r = list(csv.reader(h))
            for q in r[1:]:
                for i, x in enumerate(q):
                    if re.fullmatch(r"-?\d+\.\d+(e-?\d+)?", x):
                        q[i] = repr(rd.random() if r[0][i].startswith("p_") else rd.uniform(-1500, 1500) * 10 ** -rd.randint(0, 5))
                        n += 1
            with open(p, "w", encoding="utf-8", newline="") as h:
                csv.writer(h, lineterminator="\n").writerows(r)
        p = t / "v/r16/chon_khoi.json"
        j = json.loads(p.read_text("utf-8"))
        j["do_dai_khoi"] = (6, 3)[hat % 2]
        for v in j["ty_le_bao_nham"].values():
            v["nho_nhat"], v["lon_nhat"] = sorted((rd.random(), rd.random()))
        p.write_text(json.dumps(j, ensure_ascii=False), "utf-8")
        ma = chay(t / "v", t / "r")
        kq = KN.Kiem(t / "v", t / "r").chay()
        s = chu_docx(t / "r/T3.docx") + chu_docx(t / "r/T5.docx")
        khoi = f"khối {j['do_dai_khoi']} năm" in s and f"{j['do_dai_khoi']} năm (đang dùng)" in s and "5 năm (đang dùng)" not in s
        return {"hat": hat, "thay": n, "o": len(kq), "lech": [r for r in kq if r[-1] != "khớp"], "khoi": j["do_dai_khoi"],
                "dat": ma == 0 and khoi and all(r[-1] == "khớp" for r in kq)}


def viec_xoa(a):
    """Xoá từng tệp (hoặc cả thư mục): không chết, đủ đầu ra; phần không cần tệp đó ra y như cũ."""
    goc, ds = a
    kq = []
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        sao(goc, t / "v", True)
        chay(t / "v", t / "r0")
        o0, a0 = o_docx(t / "r0"), anh(t / "r0")
        for tep in ds:
            p = t / "v" / tep
            p.rename(t / "cat")
            ma = chay(t / "v", t / "r1")
            thieu = [f for f in DAU_RA if not (t / "r1" / f).is_file()]
            o1, a1 = o_docx(t / "r1"), anh(t / "r1")
            doi, ghi = [], []
            for b in BANG:
                x = {k: v for k, v in o0.items() if k[0] == b}
                y = {k: v for k, v in o1.items() if k[0] == b}
                if x != y:
                    doi.append(b)
                if "chưa có kết quả" in chu_docx(t / "r1" / f"{b}.docx"):
                    ghi.append(b)
            hd = [h for h in HINH if a0[h] != a1[h]]
            nk = (t / "r1/nhat_ky_chay.txt").read_text("utf-8")
            kq.append({"tep": tep, "doi": doi + hd, "ghi": ghi + [h for h in HINH if f"{h}: chưa có kết quả" in nk],
                       # mọi bảng đổi nội dung phải có chữ "chưa có kết quả"
                       "dat": ma == 0 and not thieu and set(doi) <= set(ghi)})
            (t / "cat").rename(p)
    return kq


def goi(x):
    nang() if x[0] == "viec_nen" else nhe()
    return globals()[x[0]](x[1])


def main():
    goc = Path(sys.argv[1]).resolve()
    t0 = time.time()
    xoa = [f"r16/{p.name}" for p in sorted((goc / "r16").iterdir()) if p.name in {
        "chon_khoi.json", "lan_chay.json", "ck_bang.csv", "p1_cac_cot.csv", "p2_nen_khac.csv", "p4_bang_nam.csv", "p6_log_ty_so.csv",
        "p7_vung_nam_farmshare.csv", "p8_bo_tung_nam.csv", "p8_hai_nua.csv", "p8_nen_do_lai.csv", "p9_gioi_han_ton_that.csv",
        "p9_bao_nham_sai_so_thuong.csv", "dc_doi_chung.csv", "dc_ngo_dau_khac.csv", "dc_thuoc_tu_hoc.json"}]
    xoa += ["r18/kiem/1_pheu.csv", "r18/don_vi.json", "r12/T7_nang_suat.csv", "r14/hoi_quy.csv", "r18", "r12", "r14", "r16"]
    N = max(2, min(12, (os.cpu_count() or 4) - 2))
    viec = [("viec_nen", (goc, False)), ("viec_nen", (goc, True)), ("viec_xao", (goc, 1)), ("viec_xao", (goc, 2))]
    viec += [("viec_xoa", (goc, xoa[i::12])) for i in range(12)] + [("viec_doi", (goc, DOI[i::7])) for i in range(7)]
    viec.sort(key=lambda v: v[0] in ("viec_nen", "viec_xao"))
    with ProcessPoolExecutor(N) as ex:
        ra = list(zip([v[0] for v in viec], ex.map(goi, viec)))
    nen = [r for v, r in ra if v == "viec_nen"]
    xao = [r for v, r in ra if v == "viec_xao"]
    doi = [x for v, r in ra if v == "viec_doi" for x in r]
    bo = sorted((x for v, r in ra if v == "viec_xoa" for x in r), key=lambda x: xoa.index(x["tep"]))
    goi_ = DAY.parent
    (goi_ / "tu_kiem").mkdir(exist_ok=True)
    for r in nen:
        with open(goi_ / "tu_kiem" / f"tung_o_{'khong_dat' if r['kd'] else 'dat'}.csv", "w", encoding="utf-8", newline="") as h:
            w = csv.writer(h, lineterminator="\n")
            w.writerow("bang,hang,cot,o_trong_docx,tinh_lai_tu_tep_goc,tep_goc,ket_qua,nhan".split(","))
            w.writerows(q + ["DỮ LIỆU GIẢ"] for q in r["o"])
    D = lambda x: "ĐẠT" if x else "**HỎNG**"
    n1 = [not r["thieu"] and r["ma"] == 0 for r in nen]
    n2 = [all(q[-1] == "khớp" for q in r["o"]) for r in nen]
    n3 = [not r["loi"] for r in nen]
    import matplotlib
    import numpy
    import pandas
    L = ["# TỰ KIỂM P9", "", "**DỮ LIỆU GIẢ. Không số nào dưới đây là kết quả nghiên cứu.**", "",
         f"Tệp này do `code/tu_kiem.py` sinh ra. Máy chạy: {platform.system()}, Python {platform.python_version()}, numpy "
         f"{numpy.__version__}, pandas {pandas.__version__}, matplotlib {matplotlib.__version__}.", "",
         "## 1. Một lệnh ra đủ 6 bảng và 5 hình", "", "| Trường hợp | Đủ 22 tệp, không lỗi |", "|---|---|"]
    ten = lambda r: "không đạt (`dat` = false)" if r["kd"] else "đạt (`dat` = true)"
    L += [f"| {ten(r)} | {D(x)} |" for r, x in zip(nen, n1)]
    L += ["", "## 2. Đọc ngược từng `.docx`, so từng ô với tệp gốc", "",
          "`code/kiem_nguoc.py` không dùng mô-đun nào của code chính: tự đọc tệp gốc, tự làm tròn. "
          "Từng ô nằm ở `tu_kiem/tung_o_dat.csv` và `tu_kiem/tung_o_khong_dat.csv`.", "",
          "| Bảng | Đạt: số ô so | lệch | Không đạt: số ô so | lệch |", "|---|---:|---:|---:|---:|"]
    s = [KN.tom_tat(r["o"]) for r in nen]
    L += [f"| {b} | {s[0].get(b, [0, 0])[0]} | {s[0].get(b, [0, 0])[1]} | {s[1].get(b, [0, 0])[0]} | {s[1].get(b, [0, 0])[1]} |" for b in BANG]
    L += ["", "Phép thử mạnh hơn: thay mọi số thực trong tệp nguồn bằng số ngẫu nhiên và đổi độ dài khối, rồi so lại từng ô. "
          "Một con số hay độ dài khối viết cứng trong code sẽ lộ ra ở đây.", "",
          "| Lần | số đã thay | khối | số ô so | lệch | |", "|---|---:|---:|---:|---:|---|"]
    L += [f"| {r['hat']} | {r['thay']} | {r['khoi']} năm | {r['o']} | {len(r['lech'])} | {D(r['dat'])} |" for r in xao]
    L += ["", "## 3. Số trong hình", "",
          "Lấy lại số từ chính các điểm, cột, vạch đã vẽ rồi so với tệp gốc. Cùng lúc kiểm: chữ không nhỏ hơn 8 điểm, không bị cắt ở mép.", "",
          "| Hình | số giá trị đã so (đạt; không đạt) |", "|---|---|"]
    L += [f"| {h} | {nen[0]['diem'].get(h)}; {nen[1]['diem'].get(h)} |" for h in HINH]
    L += ["", f"Luật chữ (nhãn DỮ LIỆU GIẢ; câu cảnh báo chỉ khi `dat` = false; không dấu sao; không chữ bị cấm; dấu trừ thật): "
          f"{D(all(n3))}."] + [f"- {x}" for r in nen for x in r["loi"]]
    L += ["", "## 4. Đổi một số thì đúng ô đó đổi", "", "| Tệp | Dòng | Cột | Số mới | Ô đổi trong bảng | Hình đổi | |", "|---|---|---|---|---|---|---|"]
    v = lambda x: str(x).replace("|", "/")
    L += [f"| {x['tep']} | {v(x['dong'])} | {x['cot']} | {x['moi']} | {v(x['doi']) or '–'} | {x['hinh'] or '–'} | {D(x['dat'])} |"
          for x in sorted(doi, key=lambda x: (x["tep"], x["cot"]))]
    L += ["", "## 5. Xoá thử từng tệp, từng thư mục", "",
          "Đạt là: không chết, vẫn đủ 22 tệp, bảng nào đổi nội dung thì có ghi “chưa có kết quả”. Cột “Phần bị ảnh hưởng” là mọi bảng, hình khác đi; "
          "phần còn lại ra y như cũ.", "", "| Xoá | Phần bị ảnh hưởng | Phần có ghi “chưa có kết quả” | |", "|---|---|---|---|"]
    L += [f"| {x['tep']} | {' '.join(x['doi']) or '–'} | {' '.join(x['ghi']) or '–'} | {D(x['dat'])} |" for x in bo]
    het = all(n1 + n2 + n3) and all(x["dat"] for x in xao + doi + bo)
    L += ["", f"**Kết luận phần máy kiểm: {'ĐẠT' if het else 'HỎNG'}.**", ""]
    tay = goi_ / "tu_kiem" / "phan_nhin.md"
    if tay.is_file():
        L += [tay.read_text("utf-8").strip(), ""]
    (goi_ / "TU_KIEM.md").write_text("\n".join(L), "utf-8")
    print("\n".join(x for x in L if "HỎNG" in x or "Kết luận" in x or x.startswith("- ")), f"\n{time.time() - t0:.0f} giây")
    for r in xao:
        print(r["lech"][:5])
    return int(not het)


if __name__ == "__main__":
    sys.exit(main())
