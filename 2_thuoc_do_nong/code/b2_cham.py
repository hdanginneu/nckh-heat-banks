"""R² riêng phần ở giai đoạn chấm. Bootstrap theo cụm năm trên phần dư."""
from chung import A, CROPS, SEED, check, residuals
import numpy as np
import pandas as pd


def khoang(xy, xx, yy, boot=999, key=''):
    """Tổng tích theo từng năm → R² riêng phần của từng thước, dòng đầu là mẫu gốc, sau là các lượt bốc năm."""
    n = len(yy)
    rng = np.random.default_rng(SEED + n)
    weights = np.vstack((np.ones(n), rng.multinomial(n, np.ones(n)/n, size=boot)))
    a, b, c = weights @ xy, weights @ xx, weights @ yy
    check((b > 1e-18).all() and (c > 1e-18).all(), 'Không đủ biến thiên ' + key)
    return (a**2/(b*c[:, None])).T, [float(v) for v in a[0]/b[0]]


def score(d, model, key, group, boot=999):
    eligible = model['counties']
    names = eligible[key] if key in CROPS else eligible['ngo'] + eligible['dau']
    keep = np.isin(d['fips'], names)
    hist = (d['year'] >= 1981) & (d['year'] <= 1994)
    base = d['rain'][:, hist].mean(1)
    h = d['X'] @ np.column_stack((A, model['b']))
    x, y, t = residuals(d, key, d['year'] >= 1995, keep, group, h, base)
    years, idx = np.unique(d['year'][t], return_inverse=True)
    check(years.min() >= 1995 and years.max() <= 2024, 'Năm chấm sai')
    n = len(years)
    check(n >= 2, 'Thiếu năm chấm ' + key)
    sst = np.bincount(idx, y*y)
    xy = np.column_stack([np.bincount(idx, u*y) for u in x.T])
    xx = np.column_stack([np.bincount(idx, u*u) for u in x.T])
    r, beta = khoang(xy, xx, sst, boot, key)
    row = dict(dich=key, nhom=group, tu=int(years.min()), den=int(years.max()),
               so_nam=n, so_dong=len(y), beta_29=beta[0], beta_hoc=beta[1])
    return row, r, years


def summarize(row, r):
    delta = r[1] - r[0]
    lo, hi = np.quantile(delta[1:], [0.05, 0.95])
    return dict(**row, R2_29=r[0, 0], R2_hoc=r[1, 0], chenh=delta[0],
                duoi_90=lo, tren_90=hi)


def pair(d, model, group):
    crops = [score(d, model, k, group) for k in CROPS]
    check(np.array_equal(crops[0][2], crops[1][2]), 'Năm chấm hai cây khác nhau')
    years = crops[0][2]
    check(np.array_equal(years, np.arange(1995, 2025)), 'Chưa đủ 30 năm năng suất')
    rows = [summarize(row, r) for row, r, _ in crops]
    both = dict(dich='hai_cay', nhom=group, tu=1995, den=2024, so_nam=30,
                so_dong=sum(row['so_dong'] for row in rows))
    rows.append(summarize(both, (crops[0][1]+crops[1][1])/2))
    return rows


def run(d, model):
    rows = []
    for group in ['region', 'state']:
        rows.extend(pair(d, model, group))
    for group in ['region', 'state']:
        row, r, _ = score(d, model, 'rma', group)
        rows.append(summarize(row, r))
    return pd.DataFrame(rows)
