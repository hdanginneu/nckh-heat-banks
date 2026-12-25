"""Dữ liệu theo thứ tự hạt × năm. Các cột nhiệt xếp tháng trước, ngưỡng sau."""
from pathlib import Path
import hashlib
import json
import numpy as np
import pandas as pd
from scipy import sparse

SEED = 20261223
K = np.arange(23, 38, 2)
A = np.tile((K == 29).astype(float), 6)
CROPS = ['ngo', 'dau']


def check(ok, msg):
    if not ok:
        raise ValueError('HỎNG · ' + msg)


def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for part in iter(lambda: f.read(2**20), b''):
            h.update(part)
    return h.hexdigest()


def put(path, x):
    temp = path.with_suffix('.tmp')
    temp.write_text(json.dumps(x, ensure_ascii=False, sort_keys=True,
                               allow_nan=False, indent=2), encoding='utf-8')
    temp.replace(path)


def get(path):
    return json.loads(path.read_text(encoding='utf-8'))


def days(temp):
    """Mảng hạt × năm × 183 ngày tháng 4–9."""
    check(temp.shape[-1] == 183, 'Số ngày mùa vụ')
    blocks = np.split(temp, [30, 61, 91, 122, 153], axis=-1)
    return np.stack([np.maximum(t - k, 0).sum(-1) for t in blocks for k in K], -1)


def audit(d, train, test):
    check(len(train) and np.max(train) <= 1994, 'Năm học vượt 1994')
    check(len(test) and np.min(test) >= 1995, 'Phần chấm bắt đầu sớm')
    check(not set(train).intersection(test), 'Trùng năm học và chấm')
    check(np.array_equal(d['year'], np.arange(train[0], 2025)), 'Chuỗi năm thiếu hoặc ngoài phạm vi')
    check(train[0] in (1951,1981) and np.array_equal(train, np.arange(train[0],1995)) and
          np.array_equal(test, np.arange(1995,2025)), 'Sai trục năm học hoặc chấm')
    check(np.array_equal(d['year'][d['base']], np.arange(1981,1995)), 'Sai mốc thời tiết')
    check(not any(f.startswith('09') for f in d['fips']), 'Connecticut còn trong mẫu')
    check(d['X'].shape == (len(d['fips']), len(d['year']), 48), 'Kích thước nhiệt')
    check(np.isfinite(d['X']).all() and np.isfinite(d['rain']).all(), 'Thiếu thời tiết')


def sample(y, cols, valid, groups):
    mask = np.isfinite(y) & valid[:, None] & cols[None, :]
    i, t = np.where(mask)
    g = groups[i] * 10000 + t
    while len(i):
        keep = (np.bincount(i)[i] > 1) & (np.bincount(g)[g] > 1)
        if keep.all():
            return i, t, g
        i, t, g = i[keep], t[keep], g[keep]
    raise ValueError('HỎNG · Không còn quan sát sau khi loại ô đơn')


def fe(i, g):
    """Hình chiếu loại riêng hiệu ứng hạt và nhóm × năm trên đúng các dòng đã chọn."""
    operators = []
    for labels in (i, g):
        ids = np.unique(labels, return_inverse=True)[1]
        mat = sparse.csr_matrix((np.ones(len(i)), (ids, np.arange(len(i)))))
        operators.append((ids, mat, np.bincount(ids)[:, None]))

    def residual(z):
        z = np.array(z, dtype=float, copy=True)
        limit = max(1., np.abs(z).max()) * 1e-11
        for _ in range(1000):
            for ids, mat, n in operators:
                avg = (mat @ z) / n
                z -= avg[ids]
            if np.max(np.abs(avg)) <= limit:
                return z
        raise ValueError('HỎNG · Hiệu ứng cố định chưa hội tụ')
    return residual


def khu(d, co, groups, base):
    """Dòng được dùng và phép trừ hạt, nhóm × năm, mưa, mưa bình phương. co là bảng hạt × năm có số."""
    i, t, g = sample(np.where(co, 1., np.nan), np.ones(co.shape[1], bool), np.ones(len(co), bool), groups)
    F = fe(i, g)
    p = (d['rain'][i, t] - base[i]) / 100
    controls = F(np.column_stack((p, p*p)))
    inv = np.linalg.pinv(controls)

    def project(z):
        z = F(z)
        return z - controls @ (inv @ z)
    return i, t, project


def residuals(d, key, cols, valid, group, x, base):
    y = d[key]
    i, t, project = khu(d, np.isfinite(y) & valid[:, None] & cols[None, :], d[group], base)
    a = project(np.column_stack((y[i, t], x[i, t])))
    check(np.sum(a[:, 0]**2) > 1e-14, 'Đích không còn biến thiên ' + key)
    return a[:, 1:], a[:, 0], t
