"""Hợp đồng r18. Đọc năm và nền trước các cột kết quả."""
import hashlib
import json
import numpy as np
import pandas as pd
from scipy import sparse as sp
import pyarrow.parquet as pq

TEP = ['bang30.parquet','hat.csv','W30.npz','G30.npz','hang_so.json','don_vi.json','NGUON.json']
COT = 'cert year hq_state hq_fips division vao_mau cb_l1 FS nen_nam_dau nen_nam_cuoi log_ts_l1 thanh_khoan_l1 du_no_ts_l1 mua_z mua_z2 SHR DSHR NPL_tong NPL_nn'.split()
def bam(f):
    with open(f,'rb') as h:
        return hashlib.file_digest(h,'sha256').hexdigest()

def doc_json(p):
    return json.loads(p.read_text(encoding='utf-8'))

def kiem(ok,msg,show=True):
    if not ok:
        raise ValueError('HỎNG '+msg)
    if show:
        print('ĐẠT',msg,flush=True)

def nam_nen(b,hs,show=True):
    kiem(set(b.year)==set(range(1995,2025)), 'R6 · chỉ 1995–2024, đủ 30 năm',show)
    kiem(not b.duplicated(['cert','year']).any() and b.cert.notna().all()
         and pd.api.types.is_integer_dtype(b.cert),'khóa cert nguyên × year',show)
    u = b[b.vao_mau==1]
    g = u.groupby('cert')
    ok = ((u.nen_nam_dau>=1991) & (u.nen_nam_cuoi>=u.nen_nam_dau+2) &
          (u.nen_nam_cuoi<u.year-1)).all()
    ok &= (g[['nen_nam_dau','nen_nam_cuoi','FS']].nunique(dropna=False)==1).all().all()
    ok &= (u.nen_nam_dau.ne(1991)|u.nen_nam_cuoi.eq(1993)).all()
    kiem(ok and len(u)>0,'R1 · ba báo cáo nền cố định trước t−1',show)
    kiem(hs.get('nam_thoi_tiet')==[1981,1994] and hs.get('nam_nen')==[1991,1993]
         and hs.get('nguong_chinh')==29 and hs.get('don_vi_mua')=='100mm'
         and hs.get('nam_don_vi')==[1981,1994],'R2 · xem hợp đồng hang_so.json trong README',show)

def doc(root,gia=False):
    miss = [x for x in TEP if not (root/x).is_file()]
    if miss:
        raise ValueError('Thiếu đầu ra r18: '+', '.join(miss)+'. Xem README và R18_RA.')
    info = doc_json(root/'NGUON.json')
    kiem(info.get('du_lieu_gia') is gia and (gia or not (root/'DU_LIEU_GIA.txt').exists()),
         'nhãn nguồn thật/giả khớp chế độ')
    hs = doc_json(root/'hang_so.json')
    dv = doc_json(root/'don_vi.json')
    panel = root/'bang30.parquet'
    missing = set(COT)-set(pq.ParquetFile(panel).schema.names)
    if missing:
        raise ValueError('Cột r18 còn thiếu '+str(sorted(missing)))
    meta = pd.read_parquet(panel,columns=COT[:10])
    nam_nen(meta,hs)
    kiem(hs.get('ct_truoc_chuan_hoa') is True,'r18 đã kiểm CT trên tiền gửi gốc')
    kiem(hs.get('trong_so_tre')==1 and hs.get('mua_tru_trung_binh') is True,
         'tiền gửi t−1 và mưa lệch trung bình hạt')
    ids = pd.read_csv(root/'hat.csv',dtype={'fips':str}).fips
    kiem(ids.is_unique and ids.str.fullmatch('[0-9]{5}').all(),'FIPS hạt 5 chữ số')
    W = sp.load_npz(root/'W30.npz').tocsr()
    kiem(W.shape==(len(meta),len(ids)) and np.isfinite(W.data).all() and
         (W.data>=0).all(),'hình dạng và dấu W30')
    W.sum_duplicates()
    W.eliminate_zeros()
    for name in ['bang30.parquet','hat.csv','W30.npz','G30.npz']:
        kiem(info.get('tep_ra',{}).get(name)==bam(root/name),'mã băm r18 '+name)
    with np.load(root/'G30.npz',allow_pickle=False) as z:
        years = z['nam']
        G = z['G']
        alt = z['N30'] if 'N30' in z else None
    if alt is None:
        p = root/'N30.npz'
        kiem(p.is_file(),'cần N30 trong G30 hoặc N30.npz từ nhiệt ngày, xem README')
        with np.load(p,allow_pickle=False) as u:
            kiem(np.array_equal(u['fips'].astype(str),ids),'N30.npz trùng thứ tự hạt')
            alt,ny = u['N30'],u['nam']
    else:
        ny = years
    unit = {'GDD':dv.get('do_ngay_1C'),'N30':dv.get('ngay_gt30_1C')}
    kiem(all(isinstance(v,(int,float)) and np.isfinite(v) and v>0 for v in unit.values()),
         'don_vi.json cần do_ngay_1C và ngay_gt30_1C dương')
    def center(x,yrs,days):
        kiem(x.shape==(len(ids),len(yrs)) and len(set(yrs))==len(yrs)
             and set(range(1981,2025))<=set(yrs),'đủ năm của thước nhiệt')
        x = x[:,[list(yrs).index(y) for y in range(1981,2025)]].astype(float)
        good = x[np.isfinite(x)]
        kiem(len(good)>0 and np.min(good)>=0 and (not days or
             ((good<=366)&(good==np.floor(good))).all()),'miền giá trị nhiệt')
        return x[:,12:] - x[:,:14].mean(axis=1,keepdims=True)
    fields = {'GDD':center(G,years,False),'N30':center(alt,ny,True)}
    b = pd.read_parquet(panel,columns=COT)
    for col in COT[7:]:
        b[col] = b[col].astype(float)
    b['idx'] = np.arange(len(b))
    b['hq_fips'] = b.hq_fips.astype('string').str.zfill(5)
    hq = ids.index.to_series().set_axis(ids).reindex(b.hq_fips).fillna(-1).to_numpy(int)
    ct = (b.hq_state.isin(['CT','09','Connecticut'])|b.hq_fips.str.startswith('09',na=False))
    cn = np.asarray(W[:,ids.str.startswith('09').to_numpy()].sum(axis=1)).ravel()>0
    if 'ly_do_loai' in pq.ParquetFile(panel).schema.names:
        why = pd.read_parquet(panel,columns=['ly_do_loai']).ly_do_loai.fillna('')
        cn |= why.str.contains('Connecticut',case=False).to_numpy()
    b['mh'] = W.max(axis=1).toarray().ravel()>=.999
    mask = np.ones(len(b),bool)
    audit = []
    def drop(reason,exclude):
        lose = np.asarray(exclude,dtype=bool)&mask
        audit.append([reason,int(lose.sum()),b.loc[lose,'cert'].nunique()])
        mask[lose]=False
    drop('CT_tru_so',ct)
    drop('CT_chi_nhanh_hoac_co_r18',cn)
    if 'ly_do_loai' in pq.ParquetFile(panel).schema.names:
        drop('r18_thieu_t_hoac_tre',(~b.vao_mau.eq(1)) & why.str.contains('ở t hay|cuối năm t$|thieu_bao_cao_t$',case=False))
    drop('r18_va_cb_l1',~((b.vao_mau==1)&(b.cb_l1==1)))
    drop('HQ',(hq<0)|b.hq_state.isna()|b.division.isna())
    drop('CN',~np.isclose(W.sum(axis=1).A1,1,rtol=0,atol=1e-7))
    drop('FS',~b.FS.between(0,1))
    for col in COT[10:15]:
        drop('K1_'+col,~np.isfinite(b[col]))
    for h,v in fields.items():
        bad = ~np.isfinite(v).all(axis=1)
        drop(h+'_HQ',bad[hq])
        drop(h+'_CN',(W@bad.astype(float))>0)
    maps = {}
    for h,v in fields.items():
        maps[h,'HQ'] = v[hq[mask]]
        maps[h,'CN'] = W[mask]@v
    kiem(mask.any(),'có quan sát sau ghép')
    return b[mask].reset_index(drop=True),maps,unit,audit
