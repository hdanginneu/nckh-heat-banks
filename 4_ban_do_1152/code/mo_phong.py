"""Hiệu chuẩn bằng bảng giả. Không sử dụng đường dẫn dữ liệu của nhóm."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import sparse as sp
from bd_core import (CHE_DO, Y, O, MUC_KT, Khu, khoi, gia_toc, co_so, fit, p_hai_phia)

def gia(seed,n=32):
    rng = np.random.default_rng(seed)
    i,t = np.repeat(np.arange(n),30), np.tile(np.arange(30),n)
    state = i%4
    b = pd.DataFrame(dict(cert=1000+i,year=1995+t,division=state//2,hq_state=state,
                     FS=rng.uniform(.01,.45,n)[i],mh=(i%3!=0),nen_nam_dau=1991,
                     nen_nam_cuoi=1993,vao_mau=1,cb_l1=1))
    for j in ['log_ts_l1','thanh_khoan_l1','du_no_ts_l1','mua_z']:
        b[j] = rng.normal(size=len(b))
    b['mua_z2'] = b.mua_z**2
    # Trường nhiệt tương quan giữa hai thước, trụ sở và mạng tiền gửi.
    base = rng.normal(size=(n,32)) + .5*rng.normal(size=(4,32))[np.arange(n)%4]
    maps = {}
    for h in MUC_KT['H']:
        x = base + .45*rng.normal(size=base.shape)
        cn = .7*x + .3*np.roll(x,4,axis=0)
        cn[np.arange(n)%3!=0] = x[np.arange(n)%3!=0]
        maps[h,'HQ'] = x[i]
        maps[h,'CN'] = cn[i]
    return b,maps

def cat(y):
    lo,hi = np.quantile(y,[.01,.99],axis=0)
    return np.clip(y,lo,hi)

def cap_d(b,maps,y1,y2,L,mu):
    """Hai phương trình TB. Ước lượng ràng buộc bằng trung bình hai độ dốc."""
    P = gia_toc(khoi(L))
    def dau(h,a,t,f,y):
        M = Khu(b,f,'1','TB')
        x = co_so(b,maps[h,a],t,L)
        goc = P[0].toarray().ravel() if sp.issparse(P) else P[0]
        h0 = (x@goc)[:,None]
        v = fit(M,x,None,'TB',np.column_stack([h0,y]),P)
        return v[:,1:]+mu*v[:,[0]],v[:,[0]]
    v,vx = dau('N30','HQ','t1','NAM',y1)
    j,jx = dau('GDD','CN','tb','B3',y2)
    common = (v[0]+j[0])/2
    # D của phần dư theo từng phép gán, kể cả gốc.
    diff = v-j-(vx-jx)*common
    return v[0], j[0], p_hai_phia(diff)

def mot_lo(seed,L=5,r=200):
    b,maps = gia(seed)
    rng = np.random.default_rng([seed,14])
    n = len(b)
    block = khoi(L)
    P = gia_toc(block)
    # 4 kết quả, mỗi cột là một lần sinh mới, nhiễu có phần chung vùng–năm.
    group = (b.hq_state*30+b.year-1995).to_numpy()
    y = rng.normal(size=(n,4*r)) + .25*rng.normal(size=(120,4*r))[group]
    y += .25*rng.normal(size=(n//30,4*r))[b.cert.to_numpy()-1000]
    y[:,r:2*r] = (y[:,r:2*r] - np.roll(y[:,:r],1,axis=0))
    raw = y
    y = cat(raw)
    rows = []
    for c in ['TB','SS']:
        scores = {mode:np.zeros((P.shape[0],4*r)) for mode in CHE_DO}
        for mh in [True,False]:
            mask = b.mh.to_numpy() if mh else np.ones(n,bool)
            d = b[mask]
            outcome = np.column_stack([cat(raw[mask]),y[mask]]) if mh else y
            fs = d.FS.to_numpy()*10
            # Trên cây giả một hạt, CN = HQ = MH. Cộng đúng bội số.
            for f in MUC_KT['F']:
                for k in MUC_KT['K']:
                    M = Khu(d,f,k,c)
                    for (h,a),weather in maps.items():
                        if mh and a=='CN':
                            continue
                        for t in MUC_KT['T']:
                            x = co_so(d,weather[mask],t,L)
                            v = fit(M,x,fs,c,outcome,P)
                            v /= v.std(0,ddof=1)
                            if mh:
                                v1,v = np.split(v,2,axis=1)
                                scores['giao'] += 3*v1
                                scores['mh_rieng'] += v
                            else:
                                scores['mh_rieng'] += v
        for mode,v in scores.items():
            a,d,nt,nn = np.split(v,4,axis=1)
            for name,u in [('SHR',a+d),('NPL',nt),('NPLNN',nn)]:
                rows.append((mode,name+'_'+c,int((p_hai_phia(u)<=.05).sum()),r))
    for mode in CHE_DO:
        mask = b.mh.to_numpy() if mode=='giao' else np.ones(n,bool)
        ym = cat(raw[mask])
        for mu in [0,.3]:
            _,_,p = cap_d(b[mask],{k:v[mask] for k,v in maps.items()},
                          ym[:,2*r:3*r],ym[:,3*r:],L,mu)
            rows.append((mode,'D_'+str(mu),int((p<=.05).sum()),r))
    return pd.DataFrame(rows,columns=['mau','o','bac_bo','n'])

def hieu_chuan(root,L=5):
    root = Path(root)
    root.mkdir(parents=True,exist_ok=True)
    parts = []
    for i in range(4):
        path = root/f'lo_{i}.csv'
        if not path.exists():
            d = mot_lo(20261223+i,L)
            d.to_csv(path.with_suffix('.tmp'),index=False)
            path.with_suffix('.tmp').replace(path)
        parts.append(pd.read_csv(path))
        print('Hiệu chuẩn giả',i+1,'/ 4',flush=True)
    t = pd.concat(parts).groupby(['mau','o'])[['bac_bo','n']].sum()
    t['ty_le'] = t.bac_bo/t.n
    return t
