"""Nhánh dự phòng 1951–1994: đếm hạt có năng suất từ 1951, đọc nClimGrid thô của NOAA.

Tệp: <thư mục>/<năm>/<tmax|prcp>-<năm><tháng>-cty-scaled.csv, không có dòng tiêu đề, 37 cột:
loại vùng, mã hạt, tên, năm, tháng, biến, 31 ngày. Ngày không có trong tháng ghi −999.99. Đơn vị °C và mm.
Hai số đầu của mã hạt là mã bang của NOAA, KHÔNG phải FIPS (ở NOAA số 44 là Virginia).
"""
import calendar
import os
from pathlib import Path
import numpy as np
import pandas as pd
from chung import CROPS, check, days, sha
from doc_du_lieu import FALL, bang_nang_suat, nhom

THANG = range(4, 10)
MA_BANG = 'us-state-codes_ncei-to-fips.csv'


def thu_muc():
    return Path(os.getenv('RQ3_NOAA', FALL/'nclimgrid')).expanduser()


def tep(goc, nam):
    return [goc/str(y)/f'{b}-{y}{m:02}-cty-scaled.csv' for y in nam for b in ('tmax', 'prcp') for m in THANG]


def con_thieu(goc, nam):
    return [str(p) for p in tep(goc, nam) if not p.is_file()]


def bang_ma(goc):
    opts = [goc/'doc'/MA_BANG, goc/MA_BANG]
    return next((p for p in opts if p.is_file()), opts[0])


def ma_bang(goc):
    p = bang_ma(goc)
    check(p.is_file(), 'Thiếu bảng đổi mã bang NOAA '+str(p))
    s = pd.read_csv(p, dtype=str)
    m = dict(zip(s.NCEI_code.str.zfill(2), s.FIPS_code.str.zfill(2)))
    check(m.get('44') == '51' and len(set(m.values())) == len(m), 'Bảng đổi mã bang sai')
    return m


def ma_hat(cot, ma):
    c = cot.str.strip().str.zfill(5)
    f = (c.str[:2].map(ma) + c.str[2:]).replace('24511', '11001')
    check(f.notna().all() and f.is_unique and f.str.fullmatch('[0-9]{5}').all(), 'nClimGrid có mã hạt lạ hoặc trùng')
    return f


def doc_thang(p, bien, y, m, ma):
    a = pd.read_csv(p, header=None, dtype={1: str, 5: str}, skipinitialspace=True)
    check(a.shape[1] == 37, 'nClimGrid sai số cột '+p.name)
    check((a[3] == y).all() and (a[4] == m).all() and (a[5].str.strip() == bien.upper()).all(), 'nClimGrid sai năm, tháng hoặc biến '+p.name)
    f = ma_hat(a[1], ma)
    n = calendar.monthrange(y, m)[1]
    v = a.iloc[:, 6:].to_numpy(float)
    check((v[:, n:] < -900).all(), 'nClimGrid có số ở ngày không tồn tại '+p.name)
    v = v[:, :n]
    ok = (v > -60) & (v < 60) if bien == 'tmax' else (v >= 0) & (v < 2000)
    check(ok.all(), 'nClimGrid thiếu số hoặc sai đơn vị '+p.name)
    return f.to_numpy(str), v


def hat(goc):
    """Danh sách hạt của nClimGrid, trừ Connecticut. Không có tệp thì None."""
    p = tep(goc, [1951])[0]
    if not p.is_file() or not bang_ma(goc).is_file():
        return None
    cot = pd.read_csv(p, header=None, dtype=str, usecols=[1])[1]
    return [f for f in ma_hat(cot, ma_bang(goc)) if not f.startswith('09')]


def thoi_tiet(goc, dau, cuoi, yields, log):
    """Bảng hạt × năm cùng dạng với doc_du_lieu.weather. Chỉ đọc các năm được yêu cầu."""
    nam = np.arange(dau, cuoi+1)
    thieu = con_thieu(goc, nam)
    check(not thieu, f'nClimGrid thiếu {len(thieu)} tệp, ví dụ '+', '.join(thieu[:3]))
    ma = ma_bang(goc)
    f0 = None
    X, R, rise = [], [], []
    for y in nam:
        phan = {}
        for bien in ('tmax', 'prcp'):
            v = []
            for m in THANG:
                f, a = doc_thang(goc/str(y)/f'{bien}-{y}{m:02}-cty-scaled.csv', bien, y, m, ma)
                f0 = f if f0 is None else f0
                check(np.array_equal(f, f0), 'Danh sách hạt nClimGrid đổi giữa các tệp')
                v.append(a)
            phan[bien] = np.concatenate(v, 1)
        X.append(days(phan['tmax']))
        R.append(phan['prcp'].sum(1))
        if 1981 <= y <= 1994:
            rise.append(days(phan['tmax']+1)-X[-1])
    ct = np.array([f.startswith('09') for f in f0])
    log['thoi_tiet'] = [int(ct.sum()), int(ct.sum()*len(nam))]
    return bang_nang_suat(f0[~ct], nam, np.stack(X, 1)[~ct], np.stack(R, 1)[~ct],
                          np.stack(rise, 1)[~ct], yields)


def dem(yields, co_nhiet=None):
    """Đếm hạt có năng suất 1951–1994. Chỉ đếm khoá, không dùng giá trị."""
    y = yields[yields.year.between(1951, 1994)]
    if co_nhiet is not None:
        y = y[y.f.isin(co_nhiet)]
    nam = y.groupby(['year', 'crop']).f.nunique().unstack().reindex(index=range(1951, 1995), columns=CROPS).fillna(0).astype(int)
    so = y.groupby(['f', 'crop']).year.nunique().unstack().reindex(columns=CROPS).fillna(0)
    du = so >= 22
    tom = dict(co_so={c: int((so[c] > 0).sum()) for c in CROPS}, du_nua_so_nam={c: int(du[c].sum()) for c in CROPS},
               it_nhat_mot_cay=int(du.any(axis=1).sum()), ca_hai_cay=int(du.all(axis=1).sum()),
               it_hat_nhat_mot_nam={c: int(nam[c].min()) for c in CROPS})
    bang = du.groupby(du.index.str[:2]).sum().astype(int)
    return nam, bang, tom


def kiem_cau_truc(goc=None):
    """Lệnh riêng: python3 code/noaa.py. Chỉ in số tệp, số hạt, năm. Không in giá trị nào."""
    goc = goc or thu_muc()
    nam = [int(p.name) for p in goc.iterdir() if p.name.isdigit() and 1951 <= int(p.name) <= 2024]
    f = hat(goc)
    check(nam and f, 'Thiếu bảng mã hoặc tệp tháng 4/1951')
    print('nClimGrid', min(nam), '–', max(nam), '· thiếu tệp trong khoảng này', len(con_thieu(goc, range(min(nam), max(nam)+1))),
          '· số hạt', len(f), '· thiếu tệp của 2024', len(con_thieu(goc, [2024])), '· mã đổi bang', sha(bang_ma(goc))[:12])


if __name__ == '__main__':
    kiem_cau_truc()
