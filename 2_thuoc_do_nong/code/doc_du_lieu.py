"""Đọc dữ liệu cây trồng, nhiệt và mưa. Không đọc dữ liệu ngân hàng."""
import os
import re
import gzip
import zipfile
from pathlib import Path
import numpy as np
import pandas as pd
from chung import check, sha, days, A, CROPS

HOME = Path.home()
ROOT = Path(os.getenv('RQ3_MNT', HOME/'mnt'))
O = ROOT / 'NCKH - NEU'
E = O/'_handoff_v3/data_inputs'
CACHE = O/'.phase3_heatdays_cache_1981_2025'
PAP = Path(os.getenv('RQ3_REPO', HOME/'Projects/NCKH NEU /nckh-heat-banks'))/'_claude_pap'
FALL = HOME/'Downloads/r15_dung_lai_sat/tho'
FILES = dict(hat=CACHE/'weight_counties.csv', tmax=CACHE/'county_daily_tmax_1981_2025.npy',
             heat=E/'_claude_eda/out/tab/heat_county_year.parquet',
             mua_thang=ROOT/'NCKH ĐHV/_claude_pap/rq3_explore/tab/ppt_county_month.parquet',
             mua_nam=PAP/'ppt_county_year.parquet',
             nass=FALL/'nass/qs.crops_20261222.txt.gz',
             ban_do=HOME/'Desktop/RQ3_RAW_BO_SUNG_20261222/08_TIGER_2024/tl_2024_us_county.zip', bea=E/'_claude_feasibility/external/bea/extracted')
REGIONS = ['09 23 25 33 44 50','34 36 42','17 18 26 39 55','19 20 27 29 31 38 46',
           '10 11 12 13 24 37 45 51 54','01 21 28 47','05 22 40 48',
           '04 08 16 30 32 35 49 56','02 06 15 41 53']
REGION = {s:i for i, row in enumerate(REGIONS) for s in row.split()}
# Hạt Ste. Genevieve (Missouri) chỉ đổi số mã. NASS dùng mã cũ tới 1986, bảng nhiệt dùng mã mới.
DOI_MA = {'29193': '29186'}
SKIP = set('0088 0048 0332 1191 0061 0063 0076 0116 9999'.split())


def inputs(short=False):
    files = {}
    for k, p in FILES.items():
        if k == 'bea' or (short and k == 'ban_do'):
            continue
        files[k] = Path(os.getenv('RQ3_PATH_'+k.upper(), p)).expanduser()
    if not short:
        folder = Path(os.getenv('RQ3_PATH_BEA', FILES['bea'])).expanduser()
        bea = sorted(folder.glob('CAINC45_[A-Z][A-Z]_1969_2022.csv'))
        check(bea, f'Cần CAINC45 theo bang bản 16/11/2023 của nhóm trong {folder}')
        files.update({p.name:p for p in bea})
        dirs = [PAP/'rq3_v5_reframe/rma_download', HOME/'Projects/NCKH NEU /nckh_data/external/rma',
                PAP/'rq3_v5_reframe2/rma_download']
        if os.getenv('RQ3_RMA_DIRS'):
            dirs = [Path(x).expanduser() for x in os.environ['RQ3_RMA_DIRS'].split(os.pathsep)]
        for y in range(1995,2023):
            opts = [p/f'sobcov_{y}.zip' for p in dirs]
            files[str(y)] = next((p for p in opts if p.is_file()), opts[0])
    return files


def metadata(files):
    missing = [str(p) for p in files.values() if not p.is_file()]
    check(not missing, 'Thiếu đầu vào. Xem README.md và kiểm các nguồn sau\n'+'\n'.join(missing))
    records = {}
    for key, p in files.items():
        check(not re.search('bank|ffiec|panel|fdic|deposit|loan|npl|sod_|rssd|call.report|bang30',
                            p.resolve().name, re.I), 'Cấm dữ liệu ngân hàng '+str(p))
        s = p.stat()
        check(not getattr(s,'st_flags',0) & 0x40000000, 'Tải tệp OneDrive trước '+str(p))
        records[key] = dict(ten=p.name, bytes=s.st_size, mtime_ns=s.st_mtime_ns,
                            sha256=sha(p) if s.st_size <= 200000000 else None)
    return records


def count_ct(log, key, df):
    ct = df[df.f.str.startswith('09')]
    log[key] = [int(ct.f.nunique()), len(ct)]


def nass(path, first, log, chi_khoa=False):
    fixed = dict(SOURCE_DESC='SURVEY', CLASS_DESC='ALL CLASSES', UNIT_DESC='BU / ACRE',
                 PRODN_PRACTICE_DESC='ALL PRODUCTION PRACTICES', DOMAIN_DESC='TOTAL',
                 REFERENCE_PERIOD_DESC='YEAR', STATISTICCAT_DESC='YIELD', AGG_LEVEL_DESC='COUNTY')
    use = {'CORN':('ngo','GRAIN'), 'SOYBEANS':('dau','ALL UTILIZATION PRACTICES')}
    rows = []
    with (gzip.open if path.suffix == '.gz' else open)(path, 'rt', encoding='latin1') as stream:
        header = stream.readline().strip().split('\t')
        names = [*fixed, 'COMMODITY_DESC','UTIL_PRACTICE_DESC','YEAR','STATE_ANSI','COUNTY_ANSI','VALUE']
        if chi_khoa:
            names.remove('VALUE')
        cols = {k:header.index(k) for k in names}
        for line in stream:
            if 'YIELD' not in line or 'COUNTY' not in line:
                continue
            values = line.rstrip('\r\n').split('\t')
            check(len(values)==len(header), 'NASS có dòng sai cấu trúc')
            crop = values[cols['COMMODITY_DESC']].strip()
            if crop not in use:
                continue
            key, util = use[crop]
            if values[cols['UTIL_PRACTICE_DESC']].strip()!=util:
                continue
            if any(values[cols[k]].strip()!=v for k,v in fixed.items()):
                continue
            y = int(values[cols['YEAR']])
            s = values[cols['STATE_ANSI']].strip()
            c = values[cols['COUNTY_ANSI']].strip()
            if not (first <= y <= 2024 and s.isdigit() and c.isdigit()):
                continue
            if chi_khoa:
                if y <= 1994:
                    f = s.zfill(2)+c.zfill(3)
                    rows.append((key,DOI_MA.get(f,f),y,None))
                continue
            try:
                val = float(values[cols['VALUE']].replace(',',''))
            except ValueError:
                continue
            if np.isfinite(val) and val > 0:
                f = s.zfill(2)+c.zfill(3)
                rows.append((key,DOI_MA.get(f,f),y,np.log(val)))
    df = pd.DataFrame(rows,columns=['crop','f','year','value'])
    for key in CROPS:
        count_ct(log, key, df[df.crop==key])
    df = df[~df.f.str.startswith('09')]
    check(not df.duplicated(['crop','f','year']).any(), 'NASS có khóa trùng')
    if chi_khoa:
        return df[['crop','f','year']]
    check(set(df.crop)==set(CROPS), 'Thiếu cây trong NASS')
    return df


def grid(df, fips, years, col):
    return df.pivot(index='f',columns='year',values=col).reindex(index=fips,columns=years).to_numpy(float)


def nhom(fips):
    return np.array([int(f[:2]) for f in fips]), np.array([REGION[f[:2]] for f in fips])


def bang_nang_suat(fips, years, x, rain, rise, yields):
    """Ghép thời tiết với năng suất thành một bảng hạt × năm."""
    state, region = nhom(fips)
    d = dict(fips=fips, year=years, base=(years>=1981)&(years<=1994), rain=rain, rise=rise, X=x,
             state=state, region=region)
    for key in CROPS:
        d[key] = grid(yields[yields.crop==key], fips, years, 'value')
    return d


def weather(files, yields, log, first=1981):
    f = pd.read_csv(files['hat'],dtype=str).iloc[:,0].str.strip().str.zfill(5)
    check(f.str.fullmatch('[0-9]{5}').all() and f.is_unique, 'Mã hạt sai hoặc trùng')
    ct = f.str.startswith('09')
    use = ~ct
    fips = f[use].to_numpy(str)
    years = np.arange(first,2025)
    base = (years>=1981)&(years<=1994)
    log['thoi_tiet'] = [int(ct.sum()), int(ct.sum()*len(years))]
    dates = pd.date_range(f'{first}-01-01', '2024-12-31')
    raw = np.load(files['tmax'], mmap_mode='r', allow_pickle=False)
    check(raw.shape in [(len(dates),len(f)), (len(dates)+365,len(f))], 'Sai trục Tmax, cần đủ đến 2024')
    x = np.empty((len(fips),len(years),48))
    rise = []
    for j,y in enumerate(years):
        ids = np.flatnonzero((dates.year==y)&(dates.month>=4)&(dates.month<=9))
        t = np.asarray(raw[ids][:,use.to_numpy()].T, dtype=float)
        check(((t > -60)&(t < 60)).all(), 'Thiếu hoặc sai đơn vị Tmax')
        x[:,j] = days(t)
        if base[j]:
            rise.append(days(t+1)-x[:,j])

    def source(k, cols):
        df = pd.read_parquet(files[k], columns=['county_fips','year']+cols,
                             filters=[('year','>=',int(first)),('year','<=',2024)])
        df['f'] = df.county_fips.astype(str).str.strip().str.zfill(5)
        return df

    monthly = source('mua_thang',['month','ppt_mm'])
    rain = np.zeros(x.shape[:2])
    for m in range(4,10):
        p = grid(monthly[monthly.month==m], fips, years, 'ppt_mm')
        check(np.isfinite(p).all() and (p>=0).all(), 'Mưa tháng không hợp lệ')
        rain += p
    total = grid(source('mua_nam',['ppt_season']), fips, years, 'ppt_season')
    ref = grid(source('heat',['gdd_ex29']), fips, years, 'gdd_ex29')
    check(np.max(abs(total-rain)) < .01, 'Mưa tháng không khớp tổng mùa vụ')
    check(np.max(abs(ref-x@A)) < .01, 'Tmax không khớp gdd_ex29')
    return bang_nang_suat(fips, years, x, rain, np.stack(rise,1), yields)


def other(files,d,log):
    rows = []
    for y in range(1995,2023):
        with zipfile.ZipFile(files[str(y)]) as z:
            members = [n for n in z.namelist() if n.lower().endswith(('.txt','.csv','.dat'))]
            check(len(members)==1, f'RMA {y} cần đúng một bảng dữ liệu')
            v = pd.read_csv(z.open(members[0]), sep='|', header=None, encoding='latin1',
                            dtype=str, usecols=[1,3,5,13,20,26])
        v = v[~v[5].str.strip().str.zfill(4).isin(SKIP)].copy()
        v['f'] = v[1].str.strip().str.zfill(2)+v[3].str.strip().str.zfill(3)
        v = v[v.f.isin(d['fips']) | v.f.str.fullmatch(r'09[0-9]{3}',na=False)].copy()
        # Ô trách nhiệm trống chỉ được coi là 0 khi dòng không có hợp đồng tính phí và không có bồi thường.
        trong = v[20].isna() & (pd.to_numeric(v[13],errors='coerce')==0) & (pd.to_numeric(v[26],errors='coerce')==0)
        v.loc[trong,20] = '0'
        log.setdefault('rma_o_trong',{})[y] = int(trong.sum())
        for j in [20,26]:
            v[j] = pd.to_numeric(v[j],errors='raise')
            check(v[j].notna().all(), f'RMA thiếu số {y}')
        s = v.groupby('f')[[20,26]].sum().reset_index()
        s['value'] = s[26]/s[20].where(s[20]>0)
        s['year'] = y
        rows.append(s)
    rma = pd.concat(rows)
    count_ct(log,'rma',rma)
    d['rma'] = grid(rma,d['fips'],d['year'],'value')

    years = [str(y) for y in range(1981,2023)]
    blocks = []
    for key,path in files.items():
        if not key.startswith('CAINC45'):
            continue
        check('Last updated: November 16, 2023' in path.read_text(encoding='latin1')[-2000:], 'Sai bản BEA')
        a = pd.read_csv(path, dtype=str, encoding='latin1', skipinitialspace=True)
        a = a[a.LineCode.str.strip()=='60'].copy()
        a['f'] = a.GeoFIPS.str.strip().str.strip('"').str.zfill(5)
        blocks.append(a.loc[~a.f.str.endswith('000'), ['f']+years])
    bea = pd.concat(blocks).set_index('f').apply(pd.to_numeric, errors='coerce')
    check(bea.index.is_unique, 'Trùng FIPS ở BEA')
    check(set(d['fips'][i][:2] for i in range(len(d['fips']))) <= set(bea.index.str[:2]), 'Thiếu bang ở BEA')
    ct = bea[bea.index.str.startswith('09')]
    log['bea'] = [len(ct), int(ct.notna().sum().sum())]
    bea.columns = bea.columns.astype(int)
    d['bea'] = np.log(bea.where(bea>0)).reindex(index=d['fips'],columns=d['year']).to_numpy(float)
