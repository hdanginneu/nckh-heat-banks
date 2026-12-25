"""Kiểm chéo độc lập bằng dữ liệu giả. Chạy thêm từ thư mục gói, không cần nguồn ngoài."""
print("DỮ LIỆU GIẢ")
import sys, tempfile, itertools
from pathlib import Path

import numpy as np,pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'code'))
import main,b1_hoc as h,b2_cham as sc,mo_phong as m,nang_suat as ns,b5_bao_cao as bc,noaa,tep_gia
rng=np.random.default_rng(110)
for year in (1981,1951):
 d=m.fake(year,8,'33')
 hist=d['year']<1995
 d['ngo'][0:3,:hist.sum()//2+1]=np.nan
 d['dau'][5,:hist.sum()]=np.nan
 model=h.train(d)
 a=dict(d)
 for k in ['X','rain','ngo','dau','rma','bea']:
    a[k]=d[k].copy()
    a[k][:,~hist]=rng.normal(size=a[k][:,~hist].shape)
 a['ngo'][4,~hist]=np.nan
 assert model==h.train(a)
 print('unchanged all parameters',year)
 try: h.fit_sets(d,d['year']<=1995)
 except ValueError as e: print('detected',e)
 else: raise AssertionError()
 for field in ['penalty','counties','folds','form']:
    wrong=dict(model)
    wrong[field]={'penalty':77,'counties':{},'folds':[],'form':'bad'}[field]
    try: main.khong_ro_ri(d,wrong,None)
    except ValueError as e: print('rejected changed',field)
    else: raise AssertionError(field)
 for k in ('ngo','dau'):
    group='region'
    d[k][1:12,-17:-9]=np.nan
    row,r,years=sc.score(d,model,k,group)
    i,t=np.where(np.isin(d['fips'],model['counties'][k])[:,None]&~hist&np.isfinite(d[k]))
    P=(d['rain'][i,t]-d['rain'][:,d['base']].mean(1)[i])/100
    C=np.c_[np.eye(40)[i],np.eye(60)[d['region'][i]*30+t-t.min()],P,P**2]
    def rss(Z):
        y=d[k][i,t]
        return np.sum((y-Z@np.linalg.lstsq(Z,y,rcond=None)[0])**2)
    X=d['X'][i,t]
    want=[1-rss(np.c_[C,U])/rss(C) for U in [X[:,3::8].sum(1),X@model['b']]]
    print('partial R2 err',np.max(abs(want-r[:,0])))
    np.testing.assert_allclose(want,r[:,0],atol=1e-10)
i,t=np.indices((8,30)).reshape(2,-1)
g=i//4*30+t
W=rng.normal(size=(8,30,3))
y=rng.normal(size=len(i))
_,_,_,_,(pk,n,exact)=ns.estimate(y,W,i,t,g,i//2,5,5)
F=np.c_[np.eye(8)[i],np.eye(60)[g]]
D=np.eye(len(i))-F@np.linalg.pinv(F)
scores=[]
for q in itertools.permutations(range(6)):
 X=D@W[i,5*np.array(q)[t//5]+t%5]
 scores.append([abs(np.linalg.lstsq(X[:,:k],D@y,rcond=None)[0][0]) for k in (1,3)])
assert n==720 and exact and np.allclose(pk,(np.array(scores)>=scores[0]).mean(0))
print('blocks ok')
for p in itertools.product([.05,.051],[.799,.8],[.79,.8]):
 df=pd.DataFrame({'o':'đo được','su_that':['29','33','thang'],'ty_le':p})
 assert m.xet(df)[0]==(p[0]<=.05 and min(p[1:])>=.8)
print('gate boundaries ok')
f=pd.DataFrame([dict(cay='ngo',tu=1995,nhom='region',mua=1,beta=-.1,p_khoi=1/2000,p_tung_nam=.1,so_cach=1999,dem_du=False)])
for dat in (False,True,None):
    message=' '.join(bc.mo_bai(f,dict(dat=dat)))
    assert ('liên hệ' in message) == (dat is True)
    assert '0,0005' in message
with tempfile.TemporaryDirectory(dir='/tmp') as td:
 g=Path(td)
 tep_gia.ghi_noaa(g,['01001','01003'],[1951],rng.normal(25,1,(2,1,183)),rng.normal(600,1,(2,1)))
 (g/'doc'/noaa.MA_BANG).rename(g/noaa.MA_BANG)
 print('root map',noaa.hat(g))
 noaa.kiem_cau_truc(g)
 p=g/'1951/tmax-195104-cty-scaled.csv'
 main.nguon_noaa(g,g,1951,1994)
 main.nguon_noaa(g,g,1951,1994)
 p.write_text(p.read_text().replace('XX: Hat','YY: Hat'))
 try: main.nguon_noaa(g,g,1951,1994)
 except ValueError as e: print('NOAA source edit detected',e)
 else: raise AssertionError('changed source not detected')
 main.nguon_noaa(g,g,1995,2024)
 (g/'2024').mkdir()
 (g/'2024/tmax-202404-cty-scaled.csv').write_text('new')
 try: main.nguon_noaa(g,g,1995,2024)
 except ValueError as e: print('NOAA new holdout file detected',e)
 else: raise AssertionError('new source not detected')

print("ĐẠT · kiểm chéo độc lập")
