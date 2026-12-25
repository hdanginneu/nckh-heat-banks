"""Bộ thử hoàn toàn tổng hợp, bao gồm đọc từ đĩa và khôi phục."""
import json
import tempfile
from pathlib import Path
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import sparse as sp
from bd_core import CHE_DO, O, luoi, holm, khoi, anh_huong
from doc_r18 import doc, nam_nen, bam, kiem
from mo_phong import gia, hieu_chuan
from ban_do import chay, bao_cao

def tao(root):
    root.mkdir(exist_ok=True,parents=True)
    b,_ = gia(18)
    rng = np.random.default_rng(13579)
    n = b.cert.nunique()
    i = b.cert.to_numpy()-1000
    t = b.year.to_numpy()-1981
    ids = ['17'+f'{j:03}' for j in range(n)]+['09110']
    nh = len(ids)
    h = rng.normal(size=(nh,44))
    G = np.maximum(0,200+30*h)
    N30 = np.maximum(0,np.round(40+10*h+rng.normal(size=h.shape)))
    b['hq_fips'] = np.array(ids)[i]
    b['hq_state'] = b.hq_state.map(lambda v: 'S'+str(v))
    b['division'] = b.division.astype(str)
    w = np.eye(nh)[i]
    w[~b.mh] = .7*w[~b.mh]+.3*np.eye(nh)[(i[~b.mh]+4)%n]
    b.loc[0,'hq_fips']='09001'
    w[1] = 0
    w[1,-1] = 1
    b['SHR'] = 10+rng.normal(size=len(b))
    b['DSHR'] = b.groupby('cert').SHR.diff().fillna(b.SHR-10)
    b['NPL_tong'] = 100 + .35*(G[i,t]-200)+rng.normal(size=len(b))
    b['NPL_nn'] = 100+rng.normal(size=len(b))
    b.loc[19,'NPL_nn']=np.nan
    b.drop(columns='mh').to_parquet(root/'bang30.parquet',index=False)
    pd.DataFrame({'fips':ids}).to_csv(root/'hat.csv',index=False)
    sp.save_npz(root/'W30.npz',sp.csr_matrix(w))
    np.savez(root/'G30.npz',nam=np.arange(1981,2025),G=G)
    np.savez(root/'N30.npz',nam=np.arange(1981,2025),N30=N30,fips=np.array(ids))
    def write(name,value):
        (root/name).write_text(json.dumps(value),encoding='utf-8')
    hs = dict(nam_nen=[1991,1993],nam_thoi_tiet=[1981,1994],nguong_chinh=29,
              nam_don_vi=[1981,1994],ct_truoc_chuan_hoa=True,trong_so_tre=1,
              don_vi_mua='100mm',mua_tru_trung_binh=True)
    write('hang_so.json',hs)
    write('don_vi.json',dict(do_ngay_1C=30,ngay_gt30_1C=10))
    write('NGUON.json',dict(du_lieu_gia=True,tep_ra={p.name:bam(p) for p in root.iterdir()
                                                      if p.name!='NGUON.json'}))
    (root/'DU_LIEU_GIA.txt').write_text('DỮ LIỆU GIẢ',encoding='utf-8')
    return hs

def ols(b,maps,row,mode):
    # Tính riêng bằng biến giả đầy đủ, không dùng bộ khử, bảng tra hoặc fit.
    y = {'MUC':'SHR','DOI':'DSHR','NPL':'NPL_tong','NPLNN':'NPL_nn'}[row.D]
    s = b.dropna(subset=['SHR','DSHR'] if row.ket_qua=='SHR' else [y])
    if mode=='giao':
        s = s[s.mh]
    ycut = s[y].clip(*s[y].quantile([.01,.99]))
    if row.A=='MH':
        s = s[s.mh]
    def dummy(x):
        return pd.get_dummies(x,dtype=float).to_numpy()
    f = s.FS.to_numpy()[:,None]*10
    cols = [dummy(s.cert)]
    if row.F=='B3':
        t = (s.year.to_numpy()-2009)/10
        a = np.stack([t,t**2,t**3],axis=1)
        cols.append(a)
    else:
        a = dummy(s.year)
        key = s.year.astype(str)
        if row.F=='BANG':
            key = s.hq_state+key
        if row.F=='VUNG':
            key = s.division+key
        cols.append(dummy(key))
    if row.K=='1':
        cols.append(s[['log_ts_l1','thanh_khoan_l1','du_no_ts_l1','mua_z','mua_z2']].values)
    lags = dict(t=[0],t1=[1],tb=[1,2])[row.T]
    h = maps[row.H,'HQ' if row.A=='HQ' else 'CN']
    x = np.mean([h[s.index,s.year.to_numpy()-1993-l] for l in lags],axis=0)
    cols.append(x)
    if row.kieu=='SS':
        cols.extend([a*f,x*f[:,0]])
    model = sm.OLS(ycut.loc[s.index].to_numpy(),np.column_stack(cols)).fit()
    return model.params[-1]*(2.5 if row.kieu=='SS' else 1)

def bay_loi(b,hs):
    for line in ('R1','R2','R6'):
        x = b.copy()
        config = dict(hs)
        if line=='R1':
            x.loc[x.cert==x.cert.min(),'nen_nam_cuoi']=1994
        if line=='R2':
            config['nam_thoi_tiet']=[1981,1995]
        if line=='R6':
            x.loc[x.index[0],'year']=2025
        try:
            nam_nen(x,config,False)
        except ValueError as e:
            if 'HỎNG '+line in str(e):
                continue
            raise
        raise ValueError('Không phát hiện '+line)
    print('ĐẠT T6/R7 · đã chặn R1, R2, R6')

def test(root,cal):
    print('DỮ LIỆU GIẢ')
    grid = luoi()
    kiem(len(grid)==1152 and len(khoi())==720 and len(khoi(6))==120,
         'T1 · 6 ô, 1152 mã, 720 cách. Khối 6 có 120 cách.')
    from tao_n30 import dem
    counts,change = dem(np.array([[29.,29.1,30.,30.1]]))
    kiem(counts.tolist()==[0,0,0,1] and change.tolist()==[0,1,1,0],
         'N30 · ngưỡng mở 29, đóng 30 cho mức tăng')
    hs = tao(root/'r18_gia')
    b,maps,unit,audit = doc(root/'r18_gia',True)
    kiem([a[1] for a in audit[:2]]==[1,1],'loại CT theo trụ sở và chi nhánh')
    bay_loi(b,hs)
    from main import cong_r16
    path = root/'chon_khoi.json'
    kiem(not cong_r16(path,5)[0],'vắng r16 khóa p')
    path.write_text(json.dumps(dict(do_dai_khoi=5,nam_cuoi_nhiet=2025,
                    dung_ket_qua_ngan_hang=False,du_lieu_gia=True)))
    try:
        cong_r16(path,5)
    except ValueError as e:
        if 'HỎNG' not in str(e):
            raise
    else:
        raise ValueError('R16 sai vẫn qua')
    from main import CHUA_TIN
    tot = dict(do_dai_khoi=1,ty_le_bao_nham={'1':{'dat':True},'5':{'dat':True}},nam_cuoi_nhiet=2024,dung_ket_qua_ngan_hang=False,du_lieu_gia=False)
    for dat in (True,False):
        path.write_text(json.dumps(dict(tot,dat=dat)))
        duoc,cau = cong_r16(path,5)
        kiem(duoc and (CHUA_TIN in cau)==(not dat),f'r16 dat={dat} · in p và cảnh báo đúng')
    path.write_text(json.dumps(dict(tot,dat=True,ty_le_bao_nham={'1':{'dat':True},'5':{'dat':False}})))
    try:
        cong_r16(path,5)
    except ValueError:
        pass
    else:
        raise ValueError('khối r16 đo không đạt vẫn qua')
    path.write_text(json.dumps(tot))
    try:
        cong_r16(path,5)
    except ValueError:
        pass
    else:
        raise ValueError('thiếu khóa dat vẫn qua')
    print(cal.to_string())
    for mode in CHE_DO:
        rate = cal.loc[mode]
        folder = root/mode
        args = (b,maps,unit,audit,mode,folder,5,rate,True)
        try:
            chay(*args,ngat=True)
        except KeyboardInterrupt as e:
            if 'ngắt thử' not in str(e):
                raise
        else:
            raise ValueError('Chưa thử ngắt')
        df,s,d = chay(*args)
        fresh = root/(mode+'_sach')
        chay(b,maps,unit,audit,mode,fresh,5,rate,True)
        kiem(all(bam(f)==bam(fresh/f.name) for f in folder.glob('*.csv')),
             'T7 '+mode+' · ngắt và chạy tiếp khớp từng byte CSV')
        _,hidden,restrict = chay(b,maps,unit,audit,mode,fresh,5,rate,False)
        kiem(hidden[['p_trao','p_holm']].isna().all().all() and np.isnan(restrict['p']),
             'không in p khi thiếu xác nhận')
        bao_cao(folder,mode,'DỮ LIỆU GIẢ',{'kiem':True},'Thử khối 5.')
        err = []
        for row in df.sample(5,random_state=1423).itertuples():
            err.append(abs(row.he_so-ols(b,maps,row,mode)))
        kiem(max(err)<=1e-8,f'T2 {mode} · sai lệch statsmodels lớn nhất {max(err):.3g}')
        kiem(rate.loc[O,'ty_le'].between(.025,.075).all(),'T3 '+mode+' · báo nhầm từng ô')
        nt = s.set_index('o').loc['NPL_TB']
        print(f'Độ nhạy {mode} · tín hiệu riêng t, trung vị {nt.trung_vi_1C:.5f}, Holm {nt.p_holm:.5f}')
        # Một đáp ứng kéo dài. Giữ phép thử chỉ ở t làm đối chiếu, báo cả hai.
        long = b.copy()
        u = maps['GDD','HQ']
        i = np.arange(len(b))
        t = b.year.to_numpy()-1993
        eps = b.NPL_tong-.35*u[i,t]
        long['NPL_tong'] = eps + .35*(u[i,t]+u[i,t-1]+u[i,t-2])/3
        _,s2,_ = chay(long,maps,unit,audit,mode,root/(mode+'_keo_dai'),5,rate,True)
        nt2 = s2.set_index('o').loc['NPL_TB']
        kiem(nt2.trung_vi_1C>0 and nt2.p_holm<=.05,
             f'T4 {mode} · tín hiệu kéo dài, NPL_TB {nt2.trung_vi_1C:.5f}, Holm {nt2.p_holm:.5f}')
        g = df[df.o=='SHR_TB'].copy()
        g['he_so_1C'] = g.F.map(dict(B3=-2,NAM=1,VUNG=3,BANG=4))
        table = pd.DataFrame(anh_huong(g))
        kiem(set(table.loc[table.doi_tuyet_doi_tb>0,'lua_chon'])=={'F'},
             'T5 '+mode+' · chỉ F đổi')
        kiem(df.groupby('o').so_dong.nunique().eq(1 if mode=='giao' else 2).all(),
             mode+' · kích thước mẫu đúng')
        kiem(np.allclose(holm([.03,.01,.8]),[.06,.03,.8]),'Holm')
    print('ĐẠT T1–T7 cả hai bản với T4 kéo dài. Xem cả kiểm tra độ nhạy riêng năm t. DỮ LIỆU GIẢ.')


def test_khoi(root,L):
    """T8 · độ dài khối r16 chọn: hệ số từng cách xếp phải bằng hồi quy thẳng trên nhiệt đã xếp lại."""
    from bd_core import MUC_KT,khoi,gia_toc,co_so,fit,Khu,SO_LUOT
    from mo_phong import gia,cat
    m = 30//L
    pm = khoi(L)
    kiem((pm[0]==np.arange(m)).all() and (np.sort(pm,axis=1)==np.arange(m)).all()
         and (m<=7 or len(pm)==SO_LUOT+1) and np.array_equal(pm,khoi(L)),f'T8 · khối {L}, {len(pm)} cách xếp')
    b,maps = gia(7)
    y = cat(np.random.default_rng(8).normal(size=(len(b),2)))
    P = gia_toc(pm)
    year = b.year.to_numpy(int)-1995
    lech = 0
    for c in ['TB','SS']:
        for f in MUC_KT['F']:
            M = Khu(b,f,'1',c)
            for t in MUC_KT['T']:
                w = maps['GDD','CN']
                v = fit(M,co_so(b,w,t,L),b.FS.to_numpy()*10,c,y,P)
                for k in [0,1,len(pm)//2,len(pm)-1]:
                    s = pm[k][year//L]*L+year%L+2
                    r = np.arange(len(b))
                    x = w[r,s] if t=='t' else w[r,s-1] if t=='t1' else (w[r,s-1]+w[r,s-2])/2
                    cot = [x[:,None]]+([(x*b.FS.to_numpy()*10)[:,None]] if c=='SS' else [])
                    X = np.hstack(cot+[pd.get_dummies(b.cert).to_numpy(float),M.z.toarray()])
                    h = np.linalg.lstsq(X,y,rcond=None)[0][len(cot)-1]*(2.5 if c=='SS' else 1)
                    lech = max(lech,np.abs(h-v[k]).max())
    kiem(lech<=1e-7,f'T8 · khối {L} khớp hồi quy thẳng, lệch lớn nhất {lech:.2g}')
    # Chạy trọn trên bảng giả: hệ số gốc không được phụ thuộc độ dài khối; in p và khoá p đúng.
    if root is None or not (Path(root)/'r18_gia').is_dir():
        return
    b,maps,unit,audit = doc(Path(root)/'r18_gia',True)
    ten = O+['D_0','D_0.3']
    for mode in CHE_DO:
        cu = pd.read_csv(Path(root)/mode/'hoi_quy.csv')
        for ty_le,duoc in [(.05,True),(.2,False)]:
            cal = pd.DataFrame(dict(ty_le=ty_le),index=ten)
            thu = Path(root)/f'{mode}_khoi_{L}_{duoc}'
            g,s,d = chay(b,maps,unit,audit,mode,thu,L,cal,True)
            bao_cao(thu,mode,'DỮ LIỆU GIẢ',{'kiem':True},f'Thử khối {L}.')
            kiem(np.allclose(g.he_so_1C,cu.he_so_1C,atol=1e-9,rtol=0) and (g.so_dong==cu.so_dong).all()
                 and s.duoc_in_p.eq(duoc).all() and s.p_trao.notna().eq(duoc).all() and np.isfinite(d['p'])==duoc,
                 f'T8 {mode} · khối {L} chạy trọn, hệ số gốc không đổi, {"in" if duoc else "khoá"} p đúng')
