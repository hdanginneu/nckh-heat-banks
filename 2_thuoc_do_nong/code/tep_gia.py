"""Ghi bộ tệp GIẢ đúng định dạng từng nguồn, để chạy trọn đường đi của main.py trong thư mục tạm."""
import calendar
import gzip
import zipfile
import struct
import io
import numpy as np
import pandas as pd
from chung import CROPS, days, A
import khung
from mo_phong import DANG, nhieu_gia

COT = ['SOURCE_DESC','COMMODITY_DESC','CLASS_DESC','PRODN_PRACTICE_DESC','UTIL_PRACTICE_DESC','STATISTICCAT_DESC',
       'UNIT_DESC','DOMAIN_DESC','AGG_LEVEL_DESC','STATE_ANSI','COUNTY_ANSI','YEAR','REFERENCE_PERIOD_DESC','VALUE']


def ban_do(path, bang):
    F = [('GEOID', 5), ('INTPTLAT', 11), ('INTPTLON', 12)]
    b = io.BytesIO()
    dau, dai = 32+32*len(F)+1, 1+sum(w for _, w in F)
    b.write(struct.pack('<BBBBIHH20x', 3, 124, 1, 1, len(bang), dau, dai))
    for t, w in F:
        b.write(struct.pack('<11sc4xBB14x', t.encode(), b'C', w, 0))
    b.write(b'\r')
    for f, la, lo in bang:
        b.write(b' '+f'{f:<5}{la:+011.7f}{lo:+012.7f}'.encode())
    with zipfile.ZipFile(path, 'w') as z:
        z.writestr('tl_2024_us_county.dbf', b.getvalue())


def tao(goc, cach, nhieu, tin, su_that='33', noaa_toi=None, hat_giong=0):
    """Trả các biến môi trường trỏ tới bộ tệp. noaa_toi: năm cuối của nClimGrid giả, None là không có."""
    goc.mkdir()
    s = pd.read_csv(khung.CAU_TRUC, dtype=dict(fips=str, ngo=str, dau=str)).iloc[::cach]
    nam = np.arange(1951 if noaa_toi else 1981, 2025)
    rng = np.random.default_rng([31, hat_giong])
    fips = s.fips.tolist()+['09110']
    lat, lon = np.r_[s.lat, 41.8], np.r_[s.lon, -72.7]
    n, m = len(fips), len(nam)
    temp, rain = khung.thoi_tiet_gia(lat, lon, m, rng)
    temp = np.round(temp, 2).astype(np.float32)
    X = np.stack([days(temp[:, j].astype(float)) for j in range(m)], 1)
    st = np.array([int(f[:2]) for f in fips])
    rg = khung.nhom(fips)[1]
    k = dict(fips=np.array(fips), state=st, region=rg)
    ct = dict(bang=.2, gan=.3, rieng=.5, tam=300, quan_tinh=.2, chung_cay=.4)
    e = nhieu_gia(k, {c: ct for c in CROPS}, khung.can(khung.km(lat, lon), 300), m, rng)
    H = X @ DANG[su_that]
    trong = H - H.mean(1, keepdims=True)
    trong = trong - np.stack([trong[rg == r].mean(0) for r in rg])
    y = {c: 4+.01*(nam-nam[0])+rng.normal(0, .2, (n, 1))-tin/trong.std()*H+nhieu*e[c] for c in CROPS}

    ngay = pd.date_range('1981-01-01', '2024-12-31')
    j0 = int(1981-nam[0])
    npy = np.full((len(ngay), n), 10, np.float32)
    for j in range(j0, m):
        npy[np.flatnonzero((ngay.year == nam[j]) & (ngay.month >= 4) & (ngay.month <= 9))] = temp[:, j].T
    np.save(goc/'county_daily_tmax_1981_2025.npy', npy)
    pd.DataFrame(dict(county_fips=fips)).to_csv(goc/'weight_counties.csv', index=False)
    khoa = dict(county_fips=np.repeat(fips, m-j0), year=np.tile(nam[j0:], n))
    pd.DataFrame(dict(**khoa, gdd_ex29=(X[:, j0:] @ A).ravel())).to_parquet(goc/'heat_county_year.parquet')
    pd.DataFrame(dict(**khoa, ppt_season=rain[:, j0:].ravel())).to_parquet(goc/'ppt_county_year.parquet')
    pd.concat([pd.DataFrame(dict(**khoa, month=t, ppt_mm=rain[:, j0:].ravel()/6)) for t in range(4, 10)]).to_parquet(goc/'ppt_county_month.parquet')
    ban_do(goc/'tl_2024_us_county.zip', list(zip(fips, lat, lon)))

    loc = dict(ngo=('CORN', 'GRAIN'), dau=('SOYBEANS', 'ALL UTILIZATION PRACTICES'))
    with gzip.open(goc/'qs.crops_20990101.txt.gz', 'wt', encoding='latin1', compresslevel=1) as f:
        f.write('\t'.join(COT)+'\n')
        for c, (ten, dung) in loc.items():
            for i, mau in enumerate(s[c]):
                for j, t in enumerate(nam):
                    if mau[(t-1981) % 14] == '1' or (t >= 1995 and '1' in mau):
                        f.write('\t'.join(['SURVEY', ten, 'ALL CLASSES', 'ALL PRODUCTION PRACTICES', dung, 'YIELD', 'BU / ACRE',
                                           'TOTAL', 'COUNTY', fips[i][:2], fips[i][2:], str(t), 'YEAR', repr(float(np.exp(y[c][i, j])))])+'\n')
    (goc/'bea').mkdir()
    (goc/'rma').mkdir()
    tien = np.exp((y['ngo']+y['dau'])/2+5)[:, j0:j0+42]
    for b in sorted(set(f[:2] for f in fips)):
        ii = [i for i, f in enumerate(fips) if f[:2] == b]
        r = pd.DataFrame(tien[ii], columns=[str(t) for t in range(1981, 2023)])
        r.insert(0, 'LineCode', 60)
        r.insert(0, 'GeoFIPS', [f' "{fips[i]}"' for i in ii])
        p = goc/'bea'/f'CAINC45_{chr(65+int(b)//26)}{chr(65+int(b) % 26)}_1969_2022.csv'
        r.to_csv(p, index=False)
        with p.open('a') as f:
            f.write('"Last updated: November 16, 2023"\n')
    for t in range(1995, 2023):
        mat = np.exp(-(y['ngo'][:, t-nam[0]]-4))
        dong = ['|'.join([str(t), f[:2], 'X', f[2:], 'X', '0041', *['']*14, '1000', *['']*5, f'{1000*v:.4f}']) for f, v in zip(fips, mat)]
        if t == 2012:      # như tệp thật: hợp đồng không tính phí, ô trách nhiệm trống, bồi thường 0
            dong.append('|'.join([str(t), fips[0][:2], 'X', fips[0][2:], 'X', '0073', *['']*7, '0', *['']*6, '', *['']*5, '0']))
        with zipfile.ZipFile(goc/'rma'/f'sobcov_{t}.zip', 'w') as z:
            z.writestr('a.txt', '\n'.join(dong))
    if noaa_toi:
        ghi_noaa(goc/'nclimgrid', fips, nam[nam <= noaa_toi], temp, rain)
    env = dict(RQ3_PATH_HAT='weight_counties.csv', RQ3_PATH_TMAX='county_daily_tmax_1981_2025.npy', RQ3_PATH_HEAT='heat_county_year.parquet',
               RQ3_PATH_MUA_THANG='ppt_county_month.parquet', RQ3_PATH_MUA_NAM='ppt_county_year.parquet', RQ3_PATH_NASS='qs.crops_20990101.txt.gz',
               RQ3_PATH_BAN_DO='tl_2024_us_county.zip', RQ3_PATH_BEA='bea', RQ3_RMA_DIRS='rma', RQ3_NOAA='nclimgrid',
               RQ3_PATH_CHON_KHOI='chon_khoi.json')
    return {a: str(goc/b) for a, b in env.items()}


NOAA_BANG = {f: f'{i+1:02}' for i, f in enumerate(
    '01 04 05 06 08 09 10 12 13 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31 32 33 34 35 36 37 38 39 40 41 42 44 45 46 47 48 49 50 51 53 54 55 56'.split())}


def ghi_noaa(goc, fips, nam, temp, rain):
    """temp: hạt × năm × 183 ngày; rain: hạt × năm, chia đều cho 183 ngày."""
    (goc/'doc').mkdir(parents=True)
    pd.DataFrame(dict(state_name='x', postal_code='x', NCEI_code=list(NOAA_BANG.values()),
                      FIPS_code=list(NOAA_BANG))).to_csv(goc/'doc/us-state-codes_ncei-to-fips.csv', index=False)
    ma = [NOAA_BANG[f[:2]]+f[2:] for f in fips]
    for j, y in enumerate(nam):
        (goc/str(y)).mkdir()
        a = 0
        for t in range(4, 10):
            n = calendar.monthrange(y, t)[1]
            for bien, v in (('tmax', temp[:, j, a:a+n]), ('prcp', np.repeat(rain[:, j, None]/183, n, 1))):
                duoi = ',  -999.99'*(31-n)
                (goc/str(y)/f'{bien}-{y}{t:02}-cty-scaled.csv').write_text('\n'.join(
                    f'cty,{c},XX: Hat,{y},{t:02},{bien.upper()},'+','.join(f'{x:9.5f}' for x in r)+duoi for c, r in zip(ma, v))+'\n')
            a += n
