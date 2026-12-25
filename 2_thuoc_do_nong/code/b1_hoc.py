"""Khớp NNLS có phạt chênh lệch bậc một và khóa trọng số."""
import numpy as np
from scipy.optimize import nnls
from chung import CROPS, check, residuals, put, sha, get

I = np.eye(48).reshape(6, 8, 48)
DIFF = np.vstack([np.diff(I, axis=a).reshape(-1, 48) for a in (0, 1)])
SHAPES = {'chung_thang': np.tile(np.eye(8), (6, 1)), 'rieng_thang': np.eye(48)}
GRID = [(form, p) for form in SHAPES for p in (0.000001, 0.001, 0.1, 10.)]


def fit_sets(d, tr, va=None):
    check(np.max(d['year'][tr]) <= 1994, 'Học sau 1994')
    if va is not None:
        check(np.min(abs(d['year'][tr, None] - d['year'][va])) >= 2, 'Thiếu khoảng đệm')
        check(np.max(d['year'][va]) <= 1994, 'Chọn tham số sau 1994')
    base = d['rain'][:, tr].mean(1)
    A, Y, test, counties = [], [], [], {}
    for key in CROPS:
        ok = np.isfinite(d[key][:, tr]).sum(1) >= tr.sum() / 2
        counties[key] = d['fips'][ok].tolist()
        x, y, _ = residuals(d, key, tr, ok, 'region', d['X'], base)
        A.append(x / np.sqrt(len(y)))
        Y.append(-y / np.sqrt(len(y)))
        if va is not None:
            test.append(residuals(d, key, va, ok, 'region', d['X'], base)[:2])
    return np.vstack(A), np.concatenate(Y), test, counties


def solve(x, y, form, p):
    M = SHAPES[form]
    scale = np.sum(x*x) / 48
    Z = np.vstack((x, np.sqrt(p * scale) * DIFF)) @ M
    target = np.r_[y, np.zeros(len(DIFF))]
    return M @ nnls(Z, target, maxiter=2000)[0]


def train(d):
    # Chỉ chuyển lát lịch sử vào bước chọn hạt, dạng và mức phạt.
    hist = d['year'] <= 1994
    years = d['year'][hist]
    check(len(years) in (14, 44) and np.array_equal(years, np.arange(years[0], 1995)), 'Sai chuỗi năm học')
    d = dict(year=years, fips=d['fips'], region=d['region'],
             **{k: d[k][:, hist] for k in ['rain', 'X', *CROPS]})
    hist = np.ones(len(years), dtype=bool)
    losses = []
    for start in d['year'][hist][::2]:
        va = np.isin(d['year'], [start, start+1])
        tr = hist & ((d['year'] < start-1) | (d['year'] > start+2))
        x, y, test, _ = fit_sets(d, tr, va)
        err = []
        for form, p in GRID:
            b = solve(x, y, form, p)
            err.append(np.mean([np.mean((v + u @ b)**2) for u, v in test]))
        losses.append(err)
    idx = np.argmin(np.mean(losses, axis=0))
    form, p = GRID[idx]
    x, y, _, counties = fit_sets(d, hist)
    b = solve(x, y, form, p)
    check(np.sum(b) > 0, 'Trọng số đều bằng 0, không đủ dữ liệu để kiểm lại ngưỡng')
    return dict(b=b.tolist(), form=form, penalty=p, folds=losses,
                grid=GRID, counties=counties, years=d['year'][hist].tolist())


def lock(d, out):
    path = out / 'trong_so.json'
    marker = out / 'trong_so.sha256'
    if marker.exists():
        check(sha(path) == marker.read_text(), 'Trọng số thay đổi sau khi khóa')
        return get(path)
    model = train(d)
    put(path, model)
    tmp = marker.with_suffix('.tmp')
    tmp.write_text(sha(path))
    tmp.replace(marker)
    return get(path)
