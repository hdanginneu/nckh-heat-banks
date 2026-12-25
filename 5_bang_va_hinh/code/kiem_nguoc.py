"""Đọc ngược từng .docx, so TỪNG Ô với tệp gốc. Độc lập với code chính: không nhập mô-đun nào của nó,
đọc tệp gốc bằng csv, làm tròn bằng số nguyên trên phân số đúng (nửa thì lên).
Dùng: python3 kiem_nguoc.py <thư mục kết quả> <thư mục ra> [tệp ghi chi tiết .csv]"""
import csv
import json
import os
import sys
from fractions import Fraction
from pathlib import Path

from docx import Document

GACH, TRU, CHUA = "\u2013", "\u2212", "chưa có kết quả"


def tron(s, le):
    """Chuỗi số gốc -> chữ kiểu Việt Nam."""
    s = "" if s is None else str(s).strip()
    if s.lower() in ("", "nan", "inf", "-inf"):
        return GACH
    f = Fraction(s)
    n = (abs(f) * 10 ** le * 2 + 1) // 2
    n = int(n)
    t, d = divmod(n, 10 ** le)
    nhom = []
    while t >= 1000:
        nhom.insert(0, "%03d" % (t % 1000))
        t //= 1000
    kq = ".".join([str(t)] + nhom) + ("," + str(d).zfill(le) if le else "")
    return (TRU if f < 0 else "") + kq


hs = lambda s: tron(s, 3)
dem = lambda s: tron(s, 0)


def kp(s):
    return "< 0,001" if s not in ("", None) and 0 <= Fraction(s) < Fraction(1, 2000) else tron(s, 3)


def kh(a, b):
    return GACH if GACH in (hs(a), hs(b)) else "[" + hs(a) + "; " + hs(b) + "]"


def tram(s, le=1):
    return GACH if tron(s, 1) == GACH else tron(str(Fraction(str(s)) * 100), le) + "%"


class Kiem:
    def __init__(self, vao, ra):
        self.ra, self.kq = Path(ra), []
        self.d = {t: Path(os.environ.get("P9_" + t.upper()) or Path(vao) / t) for t in ("r12", "r14", "r16", "r18")}

    def tep(self, t, f):
        with open(self.d[t] / f, encoding="utf-8-sig", newline="") as h:
            return list(csv.DictReader(h))

    def mot(self, f, **dk):
        x = [r for r in self.tep("r16", f) if all(r[a] == b for a, b in dk.items())]
        assert len(x) == 1, (f, dk, len(x))
        return x[0]

    def o(self, bang, hang, cot, thay, dung, goc):
        thay = thay.replace("\u00a0", " ").strip()
        self.kq.append([bang, hang, cot, thay, dung, goc, "khớp" if thay == dung else "LỆCH"])

    def bang(self, ma, i=0):
        """Các hàng thân bảng, bỏ hàng tiêu đề; hàng nhóm (gộp ô) trả về một phần tử."""
        t = Document(str(self.ra / (ma + ".docx"))).tables[i]
        kq = []
        for r in t.rows:
            if r._tr.trPr is not None and any(e.tag.endswith("tblHeader") for e in r._tr.trPr):
                continue
            tc = []
            for c in r.cells:
                if not tc or c._tc is not tc[-1]._tc:
                    tc.append(c)
            kq.append([c.text.replace("\u00a0", " ") for c in tc])
        return kq

    def hang(self, bang, ten, thay, dung, goc, cot):
        assert len(thay) == len(dung) == len(cot), (bang, ten, thay, dung)
        for a, b, c in zip(thay, dung, cot):
            self.o(bang, ten, c, a, b, goc)

    def so_hang(self, ma, thay, dung):
        self.o(ma, "(cả bảng)", "số hàng", str(thay), str(dung), "đếm")

    # ---- từng bảng
    def t1(self):
        d = self.tep("r18", "kiem/1_pheu.csv")
        cot = [c for c in d[0] if c != "nam"]
        ca = [r for r in d if r["nam"] == "cả kỳ"][0]
        a, b = self.bang("T1", 0), self.bang("T1", 1)
        self.so_hang("T1.A", len(a), len(cot))
        for h, c in zip(a, cot):
            if c not in ("moi_to_chuc", "khong_phai_nhtm", "nhtm_ngoai_48_bang_va_DC", "vao_mau", "ngan_hang_vao_mau"):
                self.o("T1.A", c, "tên lý do", h[1], "Loại: " + c, "tên cột 1_pheu.csv")
            self.o("T1.A", c, "cả kỳ", h[2], dem(ca[c]), "1_pheu.csv, cả kỳ")
        self.so_hang("T1.B", len(b), len(d))
        for h, r in zip(b, d):
            self.hang("T1.B", r["nam"], h, [r["nam"].replace("cả", "Cả")] + [dem(r[c]) for c in cot], "1_pheu.csv", ["nam"] + cot)

    def t2(self):
        d, b = self.tep("r12", "T7_nang_suat.csv"), self.bang("T2")
        self.so_hang("T2", len(b), 2)
        for h, cay in zip(b, ("ngo", "dau")):
            dung = [{"ngo": "Ngô", "dau": "Đậu tương"}[cay]]
            for nh in ("region", "state"):
                r = [x for x in d if (x["cay"], x["nhom"], x["mua"], x["tu"], x["den"]) == (cay, nh, "1", "1995", "2024")]
                assert len(r) == 1
                dung += [hs(r[0]["beta_1C"]), kp(r[0]["p_khoi"]), dem(r[0]["so_dong"])]
            self.hang("T2", cay, h, dung, "T7_nang_suat.csv",
                      ["cay"] + [f"{n} {c}" for n in ("vùng×năm", "bang×năm") for c in ("beta_1C", "p_khoi", "so_dong")])

    def t3(self):
        b = self.bang("T3")
        nguon = [("p1_cac_cot.csv", lambda c: dict(cot=c)), ("p6_log_ty_so.csv", lambda c: dict(cot=c, ban="chính", y="DLR")),
                 ("p7_vung_nam_farmshare.csv", lambda c: dict(cot=c, ten_y="tỷ trọng")),
                 ("p7_vung_nam_farmshare.csv", lambda c: dict(cot=c, ten_y="log tỷ số"))]
        dau = ["Tỷ trọng vay", "Log tỷ số vay", "Vùng × năm × FarmShare: tỷ", "Vùng × năm × FarmShare: log"]
        self.so_hang("T3", len(b), 10)
        for i, ((f, dk), ten) in enumerate(zip(nguon, dau)):
            for j, c in enumerate("AC"):
                r = self.mot(f, **dk(c))
                self.o("T3", ten, c + " hệ số, khoảng, p", b[i][1 + j].replace("\n", " | ") if b[i][0].startswith(ten) else "sai hàng",
                       " | ".join([hs(r["he_so"]), kh(r["ci90_lo"], r["ci90_hi"]),
                                   ("p = " + kp(r["p_khoi"])).replace("= <", "<")]), f)
                self.o("T3", ten, c + " số dòng; ngân hàng", b[5 + i][1 + j] if b[5 + i][0].startswith(ten) else "sai hàng",
                       dem(r["n"]) + "; " + dem(r["so_NH"]), f)
        k = self.khoi()
        v = k["ty_le_bao_nham"][str(k["do_dai_khoi"])]
        for j, c in enumerate("AC"):
            self.o("T3", f"báo nhầm khối {k['do_dai_khoi']}", c,
                   b[9][1 + j] if f"khối {k['do_dai_khoi']} năm" in b[9][0] else "sai hàng",
                   tram(v["nho_nhat"]) + GACH + tram(v["lon_nhat"]), "chon_khoi.json")

    def khoi(self):
        return json.loads((self.d["r16"] / "chon_khoi.json").read_text("utf-8"), parse_float=str)

    def t4(self):
        T, S = "p8_hai_nua.csv", "p2_nen_khac.csv"
        n4, L, N = "t − 4 đến t − 2", "p8_nen_do_lai.csv", "dc_ngo_dau_khac.csv"
        D = "dc_doi_chung.csv"
        nen = lambda nhom, nam, bien: (S, dict(nhom=nhom, nam_dung=nam, bien_nen=bien), "he_so", "p_khoi", "n", True)
        lai = lambda nam, bien: (L, dict(khoang_nam=nam, bien_nen=bien), "he_so", None, "n", False)
        dc = lambda b: (D, dict(ban=b), "he_so", "p_khoi", "n", True)
        ngo = lambda b, m: (N, dict(ban=b, mau=m), "he_so", "p_khoi", "n", True)
        ban = {
            "Mẫu 30 năm, nền chính": ("p1_cac_cot.csv", {}, "he_so", "p_khoi", "n", True),
            "Nửa đầu 1995–2009": (T, {}, "he_so_nua_dau", None, "n_dau", False),
            "Nửa sau 2010–2024": (T, {}, "he_so_nua_sau", None, "n_sau", False),
            "Mức chênh, nửa sau trừ nửa đầu": (T, {}, "chenh", "p_chenh", None, False),
            "Bang × năm thay cho vùng × năm": ("p4_bang_nam.csv", {}, "he_so", "p_khoi", "n", True),
            "Thêm xu hướng thẳng từng bang": ("p1_cac_cot.csv", {"_xh": 1}, "he_so", "p_khoi", "n", True),
            "Nền chính, cùng dòng (t − 4 đến t − 2)": nen(n4, "mọi năm", "nền chính"),
            "Nền trung bình t − 4 đến t − 2": nen(n4, "mọi năm", "trung bình t − 4 đến t − 2"),
            "Nền chính, cùng dòng (1992–1994)": nen("1992–1994", "mọi năm", "nền chính"),
            "Nền 1992–1994": nen("1992–1994", "mọi năm", "nền 1992–1994"),
            "Nền chính, cùng dòng (1992–1994); bỏ năm 1995": nen("1992–1994", "bỏ năm 1995", "nền chính"),
            "Nền 1992–1994; bỏ năm 1995": nen("1992–1994", "bỏ năm 1995", "nền 1992–1994"),
            "2010–2024: nền chính": lai("2010–2024", "nền chính"),
            "2010–2024: nền 2006–2008": lai("2010–2024", "nền 2006–2008"),
            "2001–2024: nền chính": lai("2001–2024", "nền chính"),
            "2001–2024: nền 1997–1999": lai("2001–2024", "nền 1997–1999"),
            "Thước tự học, theo đơn vị của r12": dc("thước nóng tự học của r12"),
            "Thước 29°C, cùng dòng, cùng đơn vị đó": (D, dict(ban="thước nóng tự học của r12"), "so_goc", None, "n", False),
            "Trừ trung bình 1995–2024": dc("trừ trung bình 1995–2024"),
            "Thêm ba biến của năm t − 1": dc("thêm ba biến của năm t − 1"),
            "Mưa chia cho độ lệch chuẩn": dc("mưa chia cho độ lệch chuẩn"),
        }
        for g in ("chia đều phần gộp", "đầu thấp", "đầu cao"):
            for m in ("cùng dòng", "mẫu riêng"):
                ban[f"Ngô–đậu tương, {g}; {m}"] = ngo(f"ngô–đậu tương, {g}", m)
        co_hoc = any(r["ban"].startswith("thước nóng tự học") for r in self.tep("r16", D))
        if not co_hoc:
            ban.pop("Thước tự học, theo đơn vị của r12")
            ban.pop("Thước 29°C, cùng dòng, cùng đơn vị đó")
            ban["Thước tự học"] = None
        b = [h for h in self.bang("T4") if len(h) > 1]
        self.so_hang("T4", len(b), len(ban))
        for h in b:
            ten = h[0]
            if ten not in ban:
                self.o("T4", ten, "tên hàng", ten, "(không có trong bảng kiểm)", "")
                continue
            m = ban[ten]
            for j, c in enumerate("AC"):
                o = h[1 + 4 * j: 5 + 4 * j]
                if m is None:
                    dung, f = [CHUA, GACH, GACH, GACH], "dc_doi_chung.csv không có dòng này"
                else:
                    f, dk, cx, cp, cn, ci = m
                    cot = c + "_xh" if "_xh" in dk else c
                    x = [r for r in self.tep("r16", f) if r["cot"] == cot and r["y"] == "DSHR"
                         and all(r[a] == v for a, v in dk.items() if a != "_xh")]
                    if not x and f == N and c == "A":
                        dung = [GACH] * 4
                    else:
                        assert len(x) == 1, (ten, c, len(x))
                        r = x[0]
                        dung = [hs(r[cx]), kh(r["ci90_lo"], r["ci90_hi"]) if ci else GACH, kp(r[cp]) if cp else GACH,
                                dem(r[cn]) if cn else GACH]
                self.hang("T4", ten, o, dung, f, [f"{c} {z}" for z in ("hệ số", "khoảng", "p", "số dòng")])

    def t5(self):
        k, b = self.khoi(), self.bang("T5")
        self.so_hang("T5", len(b), len(k["ty_le_bao_nham"]))
        for h, (L, v) in zip(b, sorted(k["ty_le_bao_nham"].items(), key=lambda x: int(x[0]))):
            dd = int(L) == k["do_dai_khoi"]
            c = "p_khoi" if dd else "p_nam" if L == "1" else f"p_khoi_{L}_nam"
            dung = [L + " năm" + (" (đang dùng)" if dd else ""), tram(v["nho_nhat"]) + GACH + tram(v["lon_nhat"]),
                    "có" if v["dat"] else "không"]
            for x in ("A", "C", "A_xh", "C_xh"):
                r = self.mot("p1_cac_cot.csv", cot=x)
                dung.append(kp(r[c]) if c in r else CHUA)
            self.hang("T5", L + " năm", h, dung, "chon_khoi.json; p1_cac_cot.csv", ["khối", "báo nhầm", "trong mốc", "A", "C", "A_xh", "C_xh"])

    def t6(self):
        d, nh = self.tep("r16", "p9_gioi_han_ton_that.csv"), None
        b = self.bang("T6")
        self.so_hang("T6", len([h for h in b if len(h) > 1]), len(d) // 2)
        for h in b:
            if len(h) == 1:
                nh = h[0]
                continue
            for j, c in enumerate("AC"):
                r = [x for x in d if x["cot"] == c and x["nhom"].lower() == nh.lower() and x["so_nam_cong_don"] + " năm" == h[0]]
                assert len(r) == 1
                r = r[0]
                pt = r["da_loai_tru_tren_pct"]
                self.hang("T6", nh + ", " + h[0], h[1 + 5 * j: 6 + 5 * j],
                          [hs(r["he_so"]), kh(r["ci90_lo"], r["ci90_hi"]), kp(r["p_khoi"]), hs(r["da_loai_tru_tren_bp"]),
                           tron(pt, 1) + ("%" if tron(pt, 1) != GACH else "")], "p9_gioi_han_ton_that.csv",
                          [f"{c} {z}" for z in ("hệ số", "khoảng", "p", "đầu trên bp", "đầu trên %")])

    def chay(self):
        for m in (self.t1, self.t2, self.t3, self.t4, self.t5, self.t6):
            try:
                m()
            except (AssertionError, IndexError, KeyError, OSError) as e:
                self.kq.append([m.__name__.upper(), "", "", "", "", repr(e), "LỆCH"])
        return self.kq


def tom_tat(kq):
    t = {}
    for r in kq:
        x = t.setdefault(r[0].split(".")[0], [0, 0])
        x[0] += 1
        x[1] += r[-1] != "khớp"
    return t


if __name__ == "__main__":
    kq = Kiem(sys.argv[1], sys.argv[2]).chay()
    if len(sys.argv) > 3:
        with open(sys.argv[3], "w", encoding="utf-8", newline="") as h:
            w = csv.writer(h, lineterminator="\n")
            w.writerow("bang,hang,cot,o_trong_docx,tinh_lai_tu_tep_goc,tep_goc,ket_qua".split(","))
            w.writerows(kq)
    for m, (n, l) in tom_tat(kq).items():
        print(f"{m}: so {n} ô, lệch {l}")
    for r in kq:
        if r[-1] != "khớp":
            print("LỆCH", r)
    sys.exit(any(r[-1] != "khớp" for r in kq))
