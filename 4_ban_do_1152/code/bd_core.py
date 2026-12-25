"""Lưới P6. Chuyển bảng tra năm của r14 sang cơ sở khối thưa."""
from itertools import combinations, permutations, product
import numpy as np
import pandas as pd
from scipy import sparse as sp

MUC_KT = dict(H=['GDD','N30'], T=['t','t1','tb'], A=['HQ','CN','MH'],
              F=['B3','NAM','VUNG','BANG'], K=['0','1'], D=['MUC','DOI'])
Y = {'SHR':['SHR','DSHR'], 'NPL':['NPL_tong'], 'NPLNN':['NPL_nn']}
CHE_DO = ['giao','mh_rieng']
SO_LUOT = 1999
O = [y+'_'+c for y in Y for c in ['TB','SS']]

def luoi():
    rows = []
    for o in O:
        y,c = o.split('_')
        levels = dict(MUC_KT)
        if y != 'SHR':
            levels['D'] = [y]
        for keys in product(*levels.values()):
            rows.append(['_'.join((o,*keys)),o,y,c,*keys])
    df = pd.DataFrame(rows,columns=['ma_hq','o','ket_qua','kieu',*MUC_KT])
    counts = [sum(df.o == o) for o in O]
    if counts != [288,288,144,144,144,144] or df.ma_hq.nunique()!=1152:
        raise ValueError('HỎNG T1. Dừng và hỏi trưởng nhóm về lưới.')
    return df

def khoi(L=5):
    # Tối đa 7 khối thì liệt kê đủ. Nhiều hơn thì cách gốc + SO_LUOT lượt lấy đều, hạt giống cố định, như r16.
    if L<=0 or 30%L or 30//L<2:
        raise ValueError('Độ dài khối phải chia hết 30 và có ít nhất 2 khối.')
    m = 30//L
    if m<=7:
        return np.array(list(permutations(range(m))))
    rng = np.random.default_rng([20261224,m])
    return np.vstack([np.arange(m),np.array([rng.permutation(m) for _ in range(SO_LUOT)])])

def gia_toc(p):
    # Mỗi dòng chọn m phần tử trong m*m cặp (khối gốc, khối thay thế).
    m = p.shape[1]
    if m<=7:
        return np.eye(m)[p].reshape(len(p),m*m)
    cot = (np.arange(m)*m+p).ravel()
    return sp.csr_matrix((np.ones(p.size),(np.repeat(np.arange(len(p)),m),cot)),shape=(len(p),m*m))

def cot_gia(s):
    codes = pd.factorize(s)[0]
    return sp.csr_matrix((np.ones(len(s)),(np.arange(len(s)),codes)))

def dieu_khien(b,f,k,c):
    t = (b.year.to_numpy()-2009.5)/15
    fs = b.FS.to_numpy() * 10
    z = []
    if f=='B3':
        poly = np.column_stack([t,t*t,t**3])
        z.append(poly)
        if c=='SS':
            z.append(poly*fs[:,None])
    else:
        key = b.year.astype(str)
        if f in ['BANG','VUNG']:
            key = b['hq_state' if f=='BANG' else 'division'].astype(str)+'_'+key
        z.append(cot_gia(key))
        if c=='SS':
            z.append(cot_gia(b.year).multiply(fs[:,None]))
    if k=='1':
        z.append(b[['mua_z','mua_z2','log_ts_l1','thanh_khoan_l1','du_no_ts_l1']].to_numpy())
    return sp.hstack([sp.csr_matrix(q) for q in z],format='csr')

class Khu:
    """Chiếu khỏi hiệu ứng ngân hàng, rồi loại các cột kiểm soát còn lại."""
    def __init__(self,b,f,k,c):
        bank = cot_gia(b.cert).T.tocsr()
        self.u = sp.diags(1/np.sqrt(bank.sum(axis=1).A1)) @ bank
        z = dieu_khien(b,f,k,c)
        self.z = z
        self.uz = self.u @ z
        zz = (z.T@z - self.uz.T@self.uz).toarray()
        self.inv = np.linalg.pinv(zz,hermitian=True,rcond=1e-11)

    def cheo(self,x,y):
        ux = self.u @ x
        if sp.issparse(ux) and x.shape[1]>200:
            ux = ux.toarray()
        zx = self.z.T@x - self.uz.T@ux
        uy = ux if y is x else self.u @ y
        zy = self.z.T@y - self.uz.T@uy
        day = lambda a: a.toarray() if sp.issparse(a) else np.asarray(a)
        q = day(x.T@y) - day(ux.T@uy)
        return q - day(zx).T @ (self.inv @ day(zy))

def co_so(b, maps, t, L):
    """Cột (a,b) chỉ chứa quan sát thuộc khối a, ứng với bản đồ khối b."""
    m = 30//L
    year = b.year.to_numpy(int)-1995
    idx = year[:,None]%L + np.arange(m)*L + 2
    r = np.arange(len(b))[:,None]
    if t=='t':
        v = maps[r,idx]
    elif t=='t1':
        v = maps[r,idx-1]
    else:
        v = (maps[r,idx-1]+maps[r,idx-2])/2
    j = (year[:,None]//L)*m + np.arange(m)
    return sp.csr_matrix((v.ravel(),(np.repeat(np.arange(len(b)),m),j.ravel())),
                         shape=(len(b),m*m))

def fit(M,x,fs,c,y,P):
    # Trả hệ số của tất cả các hoán vị và các cột kết quả trong y.
    q = x.shape[1]
    if c=='SS':
        x = sp.hstack([x,x.multiply(fs[:,None])], format='csr')
    B = M.cheo(x,x)
    A = M.cheo(x,y)
    def quad(i,j):
        v = P @ B[i:i+q,j:j+q]
        if sp.issparse(P):
            return np.asarray(P.multiply(v).sum(axis=1))
        return (v*P).sum(axis=1)[:,None]
    xx = quad(0,0)
    if (xx<=1e-11).any():
        raise ValueError('Nhiệt bị hiệu ứng cố định hấp thụ. Không bỏ cấu hình.')
    xy = P@A[:q]
    if c=='TB':
        return xy/xx
    ratio = quad(0,q)/xx
    denom = quad(q,q) - ratio**2*xx
    if (denom<=1e-11).any():
        raise ValueError('Không nhận dạng được H × FS10.')
    return 2.5*(P@A[q:] - ratio*xy)/denom

def p_hai_phia(v):
    # Đã bao gồm hoán vị gốc đúng một lần.
    return (np.abs(v)>=np.abs(v[0])*(1-1e-10)).mean(axis=0)

def holm(p):
    order = np.argsort(p)
    a = np.array(p)[order]*np.arange(len(p),0,-1)
    result = np.empty(len(p))
    result[order] = np.minimum(1,np.maximum.accumulate(a))
    return result

def anh_huong(g):
    out = []
    for col in MUC_KT:
        if g[col].nunique()==1:
            continue
        rest = [j for j in MUC_KT if j!=col]
        m = g.pivot(index=rest,columns=col,values='he_so_1C')
        v = m.to_numpy()
        var = v.var()
        for a,b in combinations(m.columns,2):
            change = m[b]-m[a]
            out.append(dict(o=g.o.iloc[0],lua_chon=col,tu=a,den=b,so_cap=len(m),
                            doi_tb=change.mean(),doi_tuyet_doi_tb=change.abs().mean(),
                            ty_le_doi_dau=(m[b]*m[a]<0).mean(),
                            phan_rieng=v.mean(0).var()/var if var else np.nan,
                            phan_tong=v.var(1).mean()/var if var else np.nan))
    return out
