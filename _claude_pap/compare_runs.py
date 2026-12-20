"""compare_runs.py <thư mục _claude_pap CŨ> <thư mục _claude_pap MỚI> — so mọi tệp kết quả của lần chạy lại với bản cũ cùng đường dẫn.
Chỉ đọc. In bảng Markdown ra stdout. So: .npz (từng mảng), .csv/.tsv/.parquet (cột số: chênh lệch tuyệt đối lớn nhất; cột chữ: khớp hay không),
.json (mọi số, bỏ trường thời gian chạy), còn lại (.md .txt .png .log) chỉ ghi có/không. Ngưỡng 'khớp': chênh lệch ≤ 1e-9 (tương đối theo độ lớn)."""
import sys, json
from pathlib import Path
import numpy as np, pandas as pd
np.seterr(all="ignore")

OLD, NEW = Path(sys.argv[1]), Path(sys.argv[2])
DIRS = ["rq3_v5/repro_v4/out_20261217", "rq3_v5/audit/out", "rq3_v5_posthoc/out", "rq3_v5_reframe/out", "rq3_v5_reframe2/out", "rq3_v5_reframe3/out", "rq3_v5_round4/out"]
SKIP_KEYS = {"secs", "seconds", "time", "elapsed", "t_run", "started", "finished", "date", "today"}
TOL = 1e-9


def rel(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    if a.shape != b.shape: return np.inf
    m = ~(np.isnan(a) & np.isnan(b))
    if (np.isnan(a[m]) != np.isnan(b[m])).any(): return np.inf
    m &= ~np.isnan(a)
    if not m.any(): return 0.0
    return float(np.max(np.abs(a[m] - b[m]) / np.maximum(1.0, np.abs(b[m]))))


def nums(o, pre=""):
    if isinstance(o, dict):
        for k, v in o.items():
            if str(k).lower() not in SKIP_KEYS: yield from nums(v, f"{pre}.{k}")
    elif isinstance(o, list):
        for i, v in enumerate(o): yield from nums(v, f"{pre}[{i}]")
    elif isinstance(o, bool) or o is None: yield pre, str(o)
    elif isinstance(o, (int, float)): yield pre, float(o)
    else: yield pre, str(o)


def cmp(fo, fn):
    s = fn.suffix.lower()
    try:
        if s == ".npz":
            a, b = np.load(fn, allow_pickle=True), np.load(fo, allow_pickle=True)   # chỉ tệp do chính các script v5 ghi
            if set(a.files) != set(b.files): return "KHÁC (tên mảng)", np.inf
            d = max([(rel(a[k], b[k]) if a[k].dtype.kind in "fiub" else (0.0 if str(a[k].tolist()) == str(b[k].tolist()) else np.inf)) for k in a.files] or [0.0]); return ("khớp" if d <= TOL else "KHÁC"), d
        if s in (".csv", ".tsv", ".parquet"):
            rd = (lambda f: pd.read_parquet(f)) if s == ".parquet" else (lambda f: pd.read_csv(f, sep="\t" if s == ".tsv" else ","))
            a, b = rd(fn), rd(fo)
            if list(a.columns) != list(b.columns) or len(a) != len(b): return f"KHÁC (khung {a.shape} vs {b.shape})", np.inf
            d = 0.0
            for c in a.columns:
                if pd.api.types.is_numeric_dtype(a[c]) and pd.api.types.is_numeric_dtype(b[c]): d = max(d, rel(a[c], b[c]))
                elif not a[c].astype(str).equals(b[c].astype(str)): d = np.inf
            return ("khớp" if d <= TOL else "KHÁC"), d
        if s == ".json":
            a, b = dict(nums(json.load(open(fn)))), dict(nums(json.load(open(fo))))
            if set(a) != set(b): return "KHÁC (khoá)", np.inf
            d = 0.0
            for k in a:
                if isinstance(a[k], float) and isinstance(b[k], float): d = max(d, rel([a[k]], [b[k]]))
                elif a[k] != b[k]: d = np.inf
            return ("khớp" if d <= TOL else "KHÁC"), d
        return "có cả hai (không so nội dung)", np.nan
    except Exception as ex:
        return f"không đọc được: {type(ex).__name__}", np.nan


rows = []
for D in DIRS:
    n, o = NEW / D, OLD / D
    fs = {p.relative_to(n) for p in n.rglob("*") if p.is_file()} if n.exists() else set()
    fo = {p.relative_to(o) for p in o.rglob("*") if p.is_file()} if o.exists() else set()
    for r in sorted(fs | fo):
        if any(x in ("logs", "cache", "__pycache__") for x in r.parts) or r.suffix in (".log",): continue
        if r not in fo: rows.append((D, str(r), "MỚI (không có bản cũ)", np.nan)); continue
        if r not in fs: rows.append((D, str(r), "THIẾU trong lần chạy mới", np.nan)); continue
        st, d = cmp(o / r, n / r); rows.append((D, str(r), st, d))
T = pd.DataFrame(rows, columns=["thu_muc", "tep", "ket_qua", "chenh_lech_tuong_doi_max"])
print(f"# So sánh lần chạy lại với kết quả cũ\n\nCũ: `{OLD}`  \nMới: `{NEW}`  \nKhớp = chênh lệch tương đối ≤ {TOL:g}.\n")
print("## Tóm tắt theo thư mục\n")
S = T.assign(k=T.ket_qua.str.split(" ").str[0]).pivot_table(index="thu_muc", columns="k", values="tep", aggfunc="count", fill_value=0)
print(S.to_string())
for lab, m in (("KHÁC", T.ket_qua.str.startswith("KHÁC")), ("THIẾU trong lần chạy mới", T.ket_qua.str.startswith("THIẾU")),
               ("Không đọc được", T.ket_qua.str.startswith("không đọc")), ("MỚI", T.ket_qua.str.startswith("MỚI"))):
    print(f"\n## {lab} ({int(m.sum())} tệp)\n")
    if m.any(): print(T[m].to_string(index=False))
print(f"\n## Khớp: {int((T.ket_qua == 'khớp').sum())} tệp; có cả hai nhưng không so nội dung: {int(T.ket_qua.str.startswith('có cả hai').sum())} tệp.")
