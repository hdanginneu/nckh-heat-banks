"""Đổi thang cho r16 bằng thay đổi nhiệt ngày ở mốc khí hậu cố định."""
from chung import A, check
import numpy as np
import pandas as pd


def units(d, model):
    M = np.column_stack((model['b'], A))
    check(np.array_equal(d['year'][d['base']], np.arange(1981, 1995)), 'Sai mốc chuẩn hóa')
    scale = d['rise'].mean((0, 1)) @ M
    check(np.isfinite(scale).all() and (scale > 0).all(), 'Không có đơn vị +1°C dương')
    return M, scale


def validate(table):
    check(list(table.columns) == ['county_fips', 'year', 'H_hoc', 'H_29'], 'Sai cột r16')
    check(len(table)>0 and not table.isna().any().any(), 'Bảng r16 trống hoặc có ô thiếu')
    check(pd.api.types.is_integer_dtype(table.year), 'Năm xuất phải là số nguyên')
    check(table.year.between(1981, 2024).all(), 'Năm xuất sai hoặc có năm 2025')
    check(table.county_fips.str.fullmatch('[0-9]{5}').all(), 'Sai FIPS')
    check(not table.county_fips.str.startswith('09').any(), 'Connecticut trong đầu ra')
    check(not table.duplicated(['county_fips','year']).any(), 'Trùng hạt–năm')
    check((table.groupby('county_fips').size() == 44).all(), 'Thiếu năm')
    check(np.isfinite(table[['H_hoc','H_29']]).all().all(), 'Thước bị thiếu')


def run(d, model, out):
    M, scale = units(d, model)
    h = (d['X'][:, d['year'] >= 1981] @ M / scale).reshape(-1, 2)
    table = pd.DataFrame(dict(county_fips=np.repeat(d['fips'], 44),
                              year=np.tile(np.arange(1981, 2025), len(d['fips'])),
                              H_hoc=h[:, 0], H_29=h[:, 1]))
    validate(table)
    tmp = out / 'r16.tmp'
    table.to_parquet(tmp, index=False)
    validate(pd.read_parquet(tmp))
    tmp.replace(out / 'thuoc_tu_hoc.parquet')
    return scale.tolist()
