"""tai_bo_sung.py: tải tám phần FDIC còn thiếu cho bảng 30 năm, vào cùng thư mục tho/ của r15, cùng hàm tải (không ghi đè, chạy lại thì tải tiếp).
Báo cáo cuối năm 2022–2025 và chi nhánh 30/6 các năm 2020–2023. Người dùng đồng ý ngày 23/12/2026, 19:49.
Sau khi tải: đếm đủ dòng so với tổng của API, không trùng khoá, đúng cột như tệp các năm trước. Chỉ kiểm cấu trúc."""
import csv, json, os, sys, urllib.parse
from pathlib import Path
R15 = Path(os.environ.get("R15_GOC") or Path.home() / "Downloads/r15_dung_lai_sat"); sys.path.insert(0, str(R15)); sys.dont_write_bytecode = True
import tai_du_lieu as T

FIN, SOD = [f"{y}1231" for y in range(2022, 2026)], list(range(2020, 2024))
C_SOD = "YEAR,CERT,BRNUM,UNINUMBR,BRSERTYP,STCNTYBR,STALPBR,DEPSUMBR,BKCLASS,RSSDID"


def lay(nhom, goc, loc, cot, xep, f_tong, f_trang):
    q = {"filters": loc, "fields": cot, "sort_by": xep, "sort_order": "ASC", "limit": 10000}; u = goc + "?"
    if not T.tai(nhom, u + urllib.parse.urlencode({**q, "fields": "CERT", "limit": 1, "format": "json"}), f_tong): return None
    n = json.loads((T.THO / f_tong).read_text())["meta"]["total"]; tep = [(o, f_trang(o)) for o in range(0, n, 10000)]
    ok = [T.tai(nhom, u + urllib.parse.urlencode({**q, "offset": o, "format": "csv"}), t) for o, t in tep]
    return (n, [t for _, t in tep]) if ok and all(ok) else None


def dem(tep, khoa):
    n, bo, cot = 0, set(), None
    for t in tep:
        with open(T.THO / t, encoding="utf-8", newline="") as h:
            r = csv.DictReader(h); cot = cot or r.fieldnames
            for d in r: n += 1; bo.add(tuple(d[k] for k in khoa))
    return n, len(bo), cot


hong = []
cu_fin = dem(["fdic/tai_chinh/fin_20211231_00000.csv"], ["CERT"])[2]; cu_sod = dem(["sod/api/sod_2019_000000.csv"], ["UNINUMBR"])[2]
for ten, kq, khoa, cu in [(d, lay("fdic", "https://api.fdic.gov/banks/financials", f"REPDTE:{d}", ",".join(T.COT), "CERT", f"fdic/tai_chinh/tong_{d}.json", lambda o, d=d: f"fdic/tai_chinh/fin_{d}_{o:05d}.csv"), ["CERT"], cu_fin) for d in FIN] + \
                         [(f"SOD {y}", lay("sod", "https://api.fdic.gov/banks/sod", f"YEAR:{y}", C_SOD, "UNINUMBR", f"sod/tong_{y}.json", lambda o, y=y: f"sod/api/sod_{y}_{o:06d}.csv"), ["UNINUMBR"], cu_sod) for y in SOD]:
    if not kq: hong.append(ten); print(ten, "THIẾU"); continue
    n, tep = kq; dong, khac, cot = dem(tep, khoa); dat = n > 0 and dong == n == khac and set(cot) == set(cu); dat or hong.append(ten)
    print(ten, "tổng API", n, "| dòng", dong, "| khoá khác nhau", khac, "| cột như cũ", set(cot) == set(cu), "| MB", round(sum((T.THO / t).stat().st_size for t in tep) / 1e6, 1), "| ĐẠT" if dat else "| KHÔNG ĐẠT", flush=True)
T.gop()
print("HỎNG: " + ", ".join(hong) if hong else "XONG: đủ tám phần"); sys.exit(1 if hong else 0)
