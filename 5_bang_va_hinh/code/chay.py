"""python3 chay.py <thư mục kết quả> <thư mục ra>: sinh T1–T6 và H1–H5."""
import sys
import traceback
from pathlib import Path

import bang as B
import hinh as H
import xuat_bang as X
from nguon import CHUA_CO, NHAN_GIA, Nguon, ThieuTep, doc_khoi

THIEU = (ThieuTep, KeyError)


def doi_chieu(ng, k):
    """Kiểm các nguồn có đi cùng nhau không. Chỉ ghi nhật ký, không sửa số."""
    def thu(ham):
        try:
            ham()
        except (ThieuTep, KeyError, TypeError, ValueError, IndexError) as e:
            ng.ghi(f"Không đối chiếu được: {e}")

    def lan():
        a, b = ng.json("r16", "chon_khoi.json").get("lan_chay"), ng.json("r16", "lan_chay.json").get("ma")
        if a != b:
            ng.ghi(f"LỆCH: chon_khoi.json thuộc lần chạy {a}, lan_chay.json ghi {b}.")

    def khoi():
        x = set(ng.csv("r16", "p1_cac_cot.csv")["dai_khoi"].dropna().astype(int))
        if k and x != {k.dai}:
            ng.ghi(f"LỆCH: p1_cac_cot.csv dùng khối {sorted(x)}, chon_khoi.json ghi {k.dai}.")

    def mau():
        d = ng.csv("r18", "kiem/1_pheu.csv")
        a = int(d.loc[d["nam"].astype(str) == "cả kỳ", "vao_mau"].iloc[0])
        p = ng.csv("r16", "p1_cac_cot.csv")
        b = int(p.loc[p["cot"] == "A", "n"].iloc[0])
        if a != b:
            ng.ghi(f"LỆCH: mẫu cuối của T1 (r18) là {a} dòng, mẫu A của T3 (r16) là {b} dòng. Bản thật phải giải thích được.")

    def don_vi():
        a = ng.json("r18", "don_vi.json")["do_ngay_1C"]
        t = ng.csv("r12", "T7_nang_suat.csv")
        b = sorted({round(float(x), 1) for x in t["beta_1C"] / t["beta"]})
        h = ng.csv("r14", "hoi_quy.csv")
        h = h[h["H"] == "GDD"]
        c = sorted({round(float(x), 1) for x in h["he_so_1C"] / h["he_so"]})
        if b != [round(a, 1)] or c != [round(a, 1)]:
            ng.ghi(f"LỆCH đơn vị +1°C (độ–ngày): r18 {round(a, 1)}; r12 suy ra {b[:5]}; r14 suy ra {c[:5]}.")
    for h in (lan, khoi, mau, don_vi):
        thu(h)


def main():
    if len(sys.argv) != 3:
        print("Dùng: python3 chay.py <thư mục kết quả> <thư mục ra>")
        return 2
    ng, ra = Nguon(sys.argv[1]), Path(sys.argv[2])
    ra.mkdir(parents=True, exist_ok=True)
    for m, duoi in [(m, d) for m in B.HAM for d in ("docx", "csv")] + [(m, d) for m in H.HAM for d in ("png", "pdf")]:
        (ra / f"{m}.{duoi}").unlink(missing_ok=True)   # không để lẫn bản của lần chạy trước
    k = doc_khoi(ng)
    canh = k is None or not k.dat
    trang_thai, hong = [], False

    def thieu(ma, e):
        nonlocal hong
        if isinstance(e, THIEU):
            ly = str(e) if isinstance(e, ThieuTep) else f"không có cột hoặc mục {e}"
        else:
            hong, ly = True, f"lỗi khi đọc ({type(e).__name__})"
            traceback.print_exc()
        ng.ghi(f"{ma}: {CHUA_CO}. Thiếu: {ly}")
        trang_thai.append(f"{ma}: {CHUA_CO} ({ly})")
        return ly

    for ma, ham in B.HAM.items():
        gia = any(ng.gia[t] for t in B.NGUON_BANG[ma])
        b = ly = None
        try:
            b = ham(ng, k)
            trang_thai.append(f"{ma}: xong")
        except Exception as e:  # một bảng hỏng không được chặn các phần khác
            ly = thieu(ma, e)
        cb = canh and b is not None and b.co_p
        X.ghi_docx(ra / f"{ma}.docx", B.TEN_BANG[ma], gia, b, cb, ly)
        X.ghi_csv(ra / f"{ma}.csv", b, gia, cb, ly)
    for ma, ham in H.HAM.items():
        gia = any(ng.gia[t] for t in H.NGUON_HINH[ma])
        try:
            f = ham(ng, k, gia)
            trang_thai.append(f"{ma}: xong")
        except Exception as e:
            f = H.trong(ma, thieu(ma, e), gia)
        f.savefig(ra / f"{ma}.png", dpi=300)
        f.savefig(ra / f"{ma}.pdf", metadata={"CreationDate": None})
        H.plt.close(f)
    doi_chieu(ng, k)
    dau = ["Nhật ký lần chạy"] + [f"{t}: {'có' if ng.thu_muc[t].is_dir() else 'KHÔNG THẤY THƯ MỤC'}"
                                 + (f"; {NHAN_GIA}" if ng.gia[t] else "") for t in ng.thu_muc]
    khoi = [f"Độ dài khối: {k.dai} năm; dat = {str(k.dat).lower()}" if k else f"chon_khoi.json: {CHUA_CO}"]
    chu = "\n".join(dau + khoi + [""] + trang_thai + ["", "Cần để ý:"] + (["- " + x for x in ng.nhat_ky] or ["- không có"])) + "\n"
    (ra / "nhat_ky_chay.txt").write_text(chu, "utf-8")
    print(chu)
    return int(hong)


if __name__ == "__main__":
    sys.exit(main())
