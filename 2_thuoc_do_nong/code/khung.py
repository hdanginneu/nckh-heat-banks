"""Khung hạt × năm của phần học, dùng cho cổng mô phỏng. Không có dòng nào từ 1995."""
import struct
import zipfile
from pathlib import Path
import numpy as np
import pandas as pd
from chung import CROPS, check, days
from doc_du_lieu import nhom

CAU_TRUC = Path(__file__).with_name('cau_truc.csv')


def km(lat, lon):
    a, b = np.radians(lat), np.radians(lon)
    h = (np.sin((a[:, None]-a)/2)**2
         + np.cos(a)[:, None]*np.cos(a)*np.sin((b[:, None]-b)/2)**2)
    return 12742*np.arcsin(np.sqrt(np.clip(h, 0, 1)))


def can(D, tam):
    """Căn của ma trận tương quan exp(−khoảng cách/tầm)."""
    return np.linalg.cholesky(np.exp(-D/tam) + 1e-6*np.eye(len(D))).astype(np.float32)


def toa_do(path):
    """Đọc GEOID, INTPTLAT, INTPTLON trong bảng dbf của bản đồ hạt (Cục Điều tra Dân số)."""
    with zipfile.ZipFile(path) as z:
        b = z.read(next(n for n in z.namelist() if n.endswith('.dbf')))
    n, dau, dai = struct.unpack('<IHH', b[4:12])
    cot, k, o = {}, 32, 1
    while b[k] != 13:
        cot[b[k:k+11].split(b'\0')[0].decode()] = (o, b[k+16])
        o += b[k+16]
        k += 32

    def lay(r, c):
        a, w = cot[c]
        return b[dau+r*dai+a:dau+r*dai+a+w].decode('latin1').strip()
    return pd.DataFrame([(lay(r, 'GEOID'), float(lay(r, 'INTPTLAT')), float(lay(r, 'INTPTLON')))
                         for r in range(n)], columns=['fips', 'lat', 'lon']).set_index('fips')


def khung_that(d, td):
    """Lấy nhiệt, mưa và ô có năng suất, chỉ các năm học. Giá trị năng suất không nằm trong khung."""
    hist = d['year'] <= 1994
    co = {c: np.isfinite(d[c][:, hist]) for c in CROPS}
    use = co['ngo'].any(1) | co['dau'].any(1)
    f = d['fips'][use]
    thieu = sorted(set(f) - set(td.index))
    check(not thieu, 'Hạt có năng suất nhưng không có tọa độ '+', '.join(thieu[:20]))
    return dict(fips=f, year=d['year'][hist], base=d['base'][hist], state=d['state'][use],
                region=d['region'][use], X=d['X'][use][:, hist], rain=d['rain'][use][:, hist],
                co={c: co[c][use] for c in CROPS}, lat=td.lat[f].to_numpy(), lon=td.lon[f].to_numpy())


def thoi_tiet_gia(lat, lon, m, rng):
    """Tmax ngày và mưa GIẢ. Hạt gần nhau chịu gần như cùng một mùa hè. Mọi hằng số là giả định."""
    n, D = len(lat), km(lat, lon)
    ngay = np.arange(183)
    mua = np.where(ngay < 110, 30-13*((ngay-110)/110)**2, 30-7*((ngay-110)/72)**2)
    e = (can(D, 600) @ rng.standard_normal((n, m*183), dtype=np.float32)).reshape(n, m, 183)
    for j in range(1, 183):
        e[..., j] = .7*e[..., j-1] + np.sqrt(1-.49)*e[..., j]
    nam = 1.2*can(D, 800) @ rng.standard_normal((n, m), dtype=np.float32) + .5*rng.normal(size=(1, m))
    temp = (mua - .65*(lat[:, None, None]-40) + nam[..., None] + 4*e
            + rng.standard_normal((n, m, 183), dtype=np.float32))
    rain = np.maximum(50, 600 - 35*nam + 90*can(D, 250) @ rng.normal(size=(n, m)) + rng.normal(0, 40, (n, m)))
    return temp, rain


def khung_gia(first, so=0, cach=1):
    """Khung hạt GIỐNG THẬT về số hạt, bang, tọa độ và năm có số (cau_truc.csv), thời tiết GIẢ.

    cach=k giữ một phần k số hạt để kiểm nhanh. Nhánh 1951 lặp lại mẫu có số của 1981–1994.
    """
    s = pd.read_csv(CAU_TRUC, dtype=dict(fips=str, ngo=str, dau=str)).iloc[::cach]
    nam = np.arange(first, 1995)
    co = {c: np.array([[x == '1' for x in v] for v in s[c]])[:, (nam-1981) % 14] for c in CROPS}
    lat, lon = s.lat.to_numpy(), s.lon.to_numpy()
    rng = np.random.default_rng([20261223, 77, first, so])
    temp, rain = thoi_tiet_gia(lat, lon, len(nam), rng)
    st, rg = nhom(s.fips)
    X = np.stack([days(temp[:, j]) for j in range(len(nam))], 1)
    return dict(fips=s.fips.to_numpy(str), year=nam, base=nam >= 1981, state=st, region=rg, X=X,
                rain=rain.astype(float), co=co, lat=lat, lon=lon)
