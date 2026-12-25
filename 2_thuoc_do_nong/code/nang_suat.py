"""Phép mở bài độc lập trên nhiệt 29°C, tráo chung nhiệt và mưa của cùng năm.

p chính là p tráo khối năm liền nhau, đếm đủ mọi cách xếp (khối 5 năm trong 1995–2024 có 720 cách).
p tráo từng năm in cạnh. Chỉ dùng p khối cho đủ 30 mùa 1995–2024.
"""
import itertools
import math
import os
from pathlib import Path
import numpy as np
import pandas as pd
from chung import A, CROPS, SEED, check, fe, get, put, sample, sha


KHOI = 5
DEM_DU = 5040          # tới 7 khối thì đếm đủ mọi cách xếp, nhiều hơn thì rút ngẫu nhiên
RUT = 1999


def doc_khoi(path=None):
    """Độ dài khối do r16 chọn (chon_khoi.json). Chưa có tệp thì dùng 5 và ghi rõ."""
    if path is None:
        r16 = Path(os.getenv('R16_RA', Path.home()/'Downloads/r16_ket_qua')).expanduser()
        path = Path(os.getenv('RQ3_PATH_CHON_KHOI', r16/'chon_khoi.json')).expanduser()
    if not Path(path).is_file():
        return dict(do_dai=KHOI, nguon='chưa có bước chọn khối, dùng 5 năm', sha256=None,
                    dat=None, ty_le_bao_nham={})
    x = get(Path(path))
    check(isinstance(x, dict), 'chon_khoi.json phải là một đối tượng')
    L = x.get('do_dai_khoi', 'thiếu')
    check(x.get('du_lieu_gia') is False, 'chon_khoi.json ghi là dữ liệu giả hoặc không ghi')
    check(x.get('dung_ket_qua_ngan_hang') is False, 'chon_khoi.json có dùng kết quả ngân hàng hoặc không ghi')
    check(type(x.get('nam_cuoi_nhiet')) is int and 1981 <= x['nam_cuoi_nhiet'] <= 2024,
          'chon_khoi.json dùng nhiệt sau 2024 hoặc không ghi')
    check(L is None or (type(L) is int and L > 0 and 30 % L == 0), 'Độ dài khối trong chon_khoi.json không hợp lệ')
    dat = x.get('dat')
    rates = x.get('ty_le_bao_nham', {})
    nguon = 'chon_khoi.json của r16'
    if 'dat' in x or 'ty_le_bao_nham' in x:
        check(type(dat) is bool, 'dat phải là true hoặc false')
        check(isinstance(rates, dict) and rates, 'Cần tỷ lệ báo nhầm theo từng độ dài')
        # r16 ghi mỗi độ dài một khoảng {nho_nhat, lon_nhat} qua các ô của lưới; một số đơn cũng nhận.
        rates = {n: [v['nho_nhat'], v['lon_nhat']] if isinstance(v, dict) and {'nho_nhat','lon_nhat'} <= set(v)
                 else [v, v] for n, v in rates.items()}
        for n, v in rates.items():
            check(n.isdigit() and int(n) > 0 and all(type(q) in (float, int) and 0 <= q <= 1 for q in v) and v[0] <= v[1],
                  'Tỷ lệ báo nhầm cần khóa số năm và giá trị từ 0 đến 1')
        check(not dat or L is not None, 'dat=true nhưng chưa chọn độ dài')
        check(L is None or str(L) in rates, 'Thiếu tỷ lệ báo nhầm của khối được chọn')
    else:
        nguon += ' bản cũ, chưa có kiểm tra tỷ lệ báo nhầm'
    if L is None:
        nguon += ', chưa chọn được độ dài, minh họa với 5 năm'
    return dict(do_dai=L or KHOI, nguon=nguon, sha256=sha(path), dat=dat, ty_le_bao_nham=rates)


def xep_khoi(n, L, R=RUT):
    """Các cách xếp lại n năm theo khối L năm liền. Trả (danh sách, đã đếm đủ hay chưa)."""
    check(n % L == 0, 'Số năm không chia hết cho độ dài khối')
    k = n // L
    nam = np.arange(n).reshape(k, L)
    if math.factorial(k) <= DEM_DU:
        return [nam[list(q)].ravel() for q in itertools.permutations(range(k))], True
    rng = np.random.default_rng([SEED, 6, L])
    return [nam[rng.permutation(k)].ravel() for _ in range(R)], False


def permutations(n, old, R):
    rng = np.random.default_rng([SEED, 3 if old else 4])
    result = []
    ids = np.arange(n)
    while len(result)<R:
        order = rng.permutation(n)
        if old and np.any(order == ids):
            continue
        result.append(order)
    return result


def estimate(y, weather, i, t, g, states, R, L=KHOI):
    project = fe(i, g)
    z = project(y[:,None]).ravel()
    years, j = np.unique(t,return_inverse=True)
    check(len(years)>1,'Cần ít nhất hai năm để tráo')

    def slopes(q):
        X = project(weather[i,years[q[j]]])
        return [np.linalg.lstsq(X[:,:k], z, rcond=None)[0][0] for k in [1,3]]

    true = np.array(slopes(np.arange(len(years))))
    p = []
    khoi = [None, None], 0, False
    if L and len(years) % L == 0:
        check(np.array_equal(years, np.arange(years[0], years[0]+len(years))), 'Thiếu năm, không xếp khối được')
        xep, du = xep_khoi(len(years), L)
        sim = np.array([slopes(q) for q in xep])
        dem = (abs(sim) >= abs(true)*(1-1e-10)).sum(axis=0)
        # Đếm đủ thì cách xếp gốc đã nằm trong danh sách. Rút ngẫu nhiên thì cộng 1 cho cách xếp gốc.
        khoi = (dem/len(xep) if du else (1+dem)/(len(xep)+1)), len(xep), du
    for old in [False, True]:
        sim = np.array([slopes(q) for q in permutations(len(years),old,R)])
        p.append((1+(abs(sim)>=abs(true)*(1-1e-10)).sum(axis=0))/(R+1))

    def variance(labels, influence):
        _, ids = np.unique(labels,return_inverse=True)
        sums = np.bincount(ids,influence)
        check(len(sums)>1,'Thiếu cụm')
        return np.sum(sums**2)*len(sums)/(len(sums)-1)

    se = []
    for k in [1,3]:
        X = project(weather[i,t,:k])
        check(np.linalg.matrix_rank(X) == k,'Hồi quy năng suất suy biến')
        W = np.linalg.inv(X.T@X)
        u = (X@W[:,0])*(z-X@(W@(X.T@z)))
        v1, v2 = variance(states,u), variance(t,u)
        se.append(np.sqrt(max(v1,v2,v1+v2-variance(states*10000+t,u))))
    return true, se, p[0], p[1], khoi


def run(d, out, R=1000, L=KHOI):
    base = d['base']
    rain = (d['rain']-d['rain'][:,base].mean(1,keepdims=True))/100
    h = d['X']@A
    unit = d['rise'].mean((0,1))@A
    weather = np.stack([h,rain,rain**2],axis=2)
    records = []
    for key in CROPS:
        y = d[key]
        keep = np.isfinite(y[:,base]).sum(1)>=7
        for start in [1981,1995]:
            for group in ['region','state']:
                path = out/f'mo_bai_{key}_{start}_{group}.json'
                if not path.exists():
                    i,t,g = sample(y,d['year']>=start,keep,d[group])
                    block = L if start == 1995 else None
                    if block:
                        check(np.array_equal(np.unique(d['year'][t]), np.arange(1995,2025)),
                              'Cần đủ 30 mùa hè để tráo khối')
                    b,se,p,old,(pk,so,du) = estimate(y[i,t],weather,i,t,g,d['state'][i],R,block)
                    rows = []
                    for a in range(2):
                        rows.append(dict(cay=key,tu=start,den=2024,nhom=group,mua=a,so_dong=len(i),
                                         so_nam=len(np.unique(t)),beta=b[a],se=se[a],
                                         beta_1C=b[a]*unit,khoi=block,so_cach=so,dem_du=du,
                                         p_khoi=pk[a],p_tung_nam=p[a],p_cu=old[a]))
                    put(path,rows)
                records.extend(get(path))
    return pd.DataFrame(records)
