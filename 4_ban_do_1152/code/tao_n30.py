"""Tạo đầu vào bổ sung từ Tmax có sẵn. Không sửa tệp r18."""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd

def dem(t):
    if not np.isfinite(t).all() or np.max(t)>65 or np.min(t)<-85:
        raise ValueError('Nhiệt độ thiếu hoặc sai đơn vị °C.')
    return (t>30).sum(axis=0), ((t>29)&(t<=30)).sum(axis=0)

def tao(tmax,thu_tu,hat,ra):
    ids = pd.read_csv(thu_tu,dtype=str).iloc[:,0].str.strip().str.zfill(5)
    target = pd.read_csv(hat,dtype=str).fips
    order = pd.Index(ids).get_indexer(target)
    if (order<0).any() or not target.is_unique or not target.str.fullmatch('[0-9]{5}').all():
        raise ValueError('Thiếu hoặc trùng FIPS. Kiểm tra cùng phiên bản địa giới.')
    valid = ~target.str.startswith('09').to_numpy()
    days = pd.date_range('1981-01-01','2024-12-31')
    raw = np.load(tmax,allow_pickle=False,mmap_mode='r')
    if raw.shape not in [(len(days),len(ids)),(len(days)+365,len(ids))]:
        raise ValueError('Cần Tmax theo ngày × hạt từ 1/1/1981 đến hết 2024 hoặc 2025')
    years = np.arange(1981,2025)
    n30 = np.zeros((len(target),len(years)))
    dif = []
    for j,y in enumerate(years):
        a = raw[np.flatnonzero(days.year==y)][:,order]
        n30[:,j],delta = dem(a.astype(float))
        if y<=1994:
            dif.extend(delta[valid])
    scale = float(np.mean(dif))
    if not (scale>0):
        raise ValueError('Đơn vị +1°C không dương.')
    ra.mkdir(parents=True,exist_ok=True)
    with (ra/'N30.npz').open('xb') as f:
        np.savez(f,nam=years,fips=target.to_numpy(str),N30=n30)
    print('Giá trị ngay_gt30_1C cho don_vi.json của r18',scale)
    return scale

if __name__=='__main__':
    p = argparse.ArgumentParser()
    for arg in ['tmax','thu_tu','hat','ra']:
        p.add_argument(arg,type=Path)
    tao(**vars(p.parse_args()))
