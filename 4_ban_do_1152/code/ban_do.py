from pathlib import Path
import json
import time
import numpy as np
import pandas as pd
from bd_core import (Y, O, MUC_KT, Khu, luoi, khoi, gia_toc, co_so, fit,
                     p_hai_phia, holm, anh_huong)
from mo_phong import cap_d,cat

def to_csv(df,path):
    tmp = path.with_suffix('.tmp')
    df.to_csv(tmp,index=False)
    tmp.replace(path)

def nap_mau(b,y,mode):
    valid = np.isfinite(b[Y[y]]).all(axis=1).to_numpy()
    if mode=='giao':
        valid &= b.mh.to_numpy()
    data = b.loc[valid,Y[y]].to_numpy(float)
    if len(data)==0:
        raise ValueError('Không có mẫu chung '+y)
    return valid,cat(data)

def chay(b,maps,unit,audit,mode,root,L,cal,gate,ngat=False):
    root.mkdir(parents=True,exist_ok=True)
    cache = root/'tiep_tuc'
    cache.mkdir(exist_ok=True)
    grid = luoi()
    pm = khoi(L)
    P = gia_toc(pm)
    coeff = np.full((P.shape[0],len(grid)),np.nan)
    detail = []
    start = time.monotonic()
    done = 0
    for y in Y:
        valid,data = nap_mau(b,y,mode)
        for var in Y[y]:
            bad = ~np.isfinite(b[var])
            detail.append([y+'_'+var+'_thieu_tren_mau_dau',sum(bad),b.loc[bad,'cert'].nunique()])
        loses = ~b.mh & np.isfinite(b[Y[y]]).all(axis=1)
        detail.append([y+'_MH_mat_so_voi_mau_rong',sum(loses),b.loc[loses,'cert'].nunique()])
        keep = b[valid]
        cut = np.quantile(keep[Y[y]], [.01,.99],axis=0)
        to_csv(pd.DataFrame(dict(bien=Y[y],duoi=cut[0],tren=cut[1])),root/('cat_'+y+'.csv'))
        for c in ['TB','SS']:
            cell = y+'_'+c
            for f in MUC_KT['F']:
                for k in MUC_KT['K']:
                    ix = grid.index[(grid.o==cell)&(grid.F==f)&(grid.K==k)]
                    path = cache/f'{cell}_{f}_{k}.npz'
                    if path.exists():
                        with np.load(path) as z:
                            coeff[:,ix] = z['he_so']
                            grid.loc[ix,['so_dong','so_ngan_hang']] = z['dem']
                        continue
                    # Với giao, cả ba cách gán đều dùng cùng một bộ khử.
                    groups = [['HQ','CN','MH']] if mode=='giao' else [['HQ','CN'],['MH']]
                    for sites in groups:
                        sel = keep.mh.to_numpy() if sites==['MH'] else np.ones(len(keep),bool)
                        d = keep[sel]
                        if d.year.nunique()!=30:
                            raise ValueError('Thiếu năm trong '+cell+' '+str(sites))
                        M = Khu(d,f,k,c)
                        fs = d.FS.to_numpy()*10
                        idx = d.index.to_numpy()
                        for a in sites:
                            sub = ix[grid.loc[ix,'A']==a]
                            grid.loc[sub,['so_dong','so_ngan_hang']] = [len(d),d.cert.nunique()]
                            for h in MUC_KT['H']:
                                weather = maps[h,'CN' if a=='MH' else a][idx]
                                for t in MUC_KT['T']:
                                    cols = sub[(grid.loc[sub,'H']==h)&(grid.loc[sub,'T']==t)]
                                    x = co_so(d,weather,t,L)
                                    coeff[:,cols] = fit(M,x,fs,c,data[sel],P)
                    with path.with_suffix('.tmp').open('wb') as stream:
                        np.savez(stream,he_so=coeff[:,ix],
                                 dem=grid.loc[ix,['so_dong','so_ngan_hang']].to_numpy())
                    path.with_suffix('.tmp').replace(path)
                    done += 1
                    if done==1:
                        secs = time.monotonic()-start
                        msg = f'Ước tính thô từ một nhóm trong 48 nhóm cho {mode}: {secs*48:.1f} giây'
                        print(msg,flush=True)
                        (root/'thoi_gian.txt').write_text(msg+'\n',encoding='utf-8')
                        if ngat:
                            raise KeyboardInterrupt('ngắt thử sau một điểm lưu')
    if not np.isfinite(coeff).all():
        raise ValueError('Hệ số trống')
    grid['he_so'] = coeff[0]
    v = coeff*grid.H.map(unit).to_numpy()
    grid['he_so_1C'] = v[0]
    for j in ['so_dong','so_ngan_hang']:
        grid[j] = grid[j].astype(int)
    grid = grid[['ma_hq','o','ket_qua','kieu',*MUC_KT,'he_so','he_so_1C','so_dong','so_ngan_hang']]
    stats,changes = [],[]
    for name in O:
        g = grid[grid.o==name]
        if mode=='giao' and g.so_dong.nunique()!=1:
            raise ValueError('Sai mẫu giao')
        z = v[:,g.index]
        sd = z.std(axis=0,ddof=1)
        if np.any(sd<1e-14):
            raise ValueError('Không thể tính thống kê z cho '+name)
        mean_z = (z/sd).mean(axis=1)
        med = np.median(z[0])
        same = (np.sign(z[0])==np.sign(med)).mean()
        rate = float(cal.loc[name,'ty_le'])
        stats.append(dict(o=name,trung_vi_1C=med,ty_le_cung_dau=same,
                          p_trao=p_hai_phia(mean_z),p_holm=np.nan,
                          bao_nham_so_gia=rate,duoc_in_p=bool(gate and .025<=rate<=.075),
                          z_tb=mean_z[0],so_hq=len(g)))
        changes.extend(anh_huong(g))
    cells = pd.DataFrame(stats)
    # Không giảm kích thước họ kiểm khi một ô trượt.
    cells['p_holm'] = holm(cells.p_trao.where(cells.duoc_in_p,1))
    cells.loc[~cells.duoc_in_p,['p_trao','p_holm']] = np.nan
    common = np.isfinite(b[['NPL_tong','NPL_nn']]).all(axis=1).to_numpy()
    if mode=='giao':
        common &= b.mh.to_numpy()
    one = b[common]
    if one.year.nunique()!=30:
        raise ValueError('Đường V–J không đủ mẫu chung 30 năm')
    wt = {key:x[common]/unit[key[0]] for key,x in maps.items()}
    y = cat(one[['NPL_tong','NPL_nn']].to_numpy())
    a,j,p = cap_d(one,wt,y[:,[0]],y[:,[1]],L,0)
    valid_d = gate and cal.loc[['D_0','D_0.3'],'ty_le'].between(.025,.075).all()
    res = dict(V=a[0],J=j[0],D=a[0]-j[0],n=len(one),p=p[0] if valid_d else np.nan,
               ghi_chu='kiểm mô phỏng đạt' if valid_d else 'chưa kiểm được')
    to_csv(pd.DataFrame([res]),root/'duong_V_J.csv')
    to_csv(grid,root/'hoi_quy.csv')
    to_csv(cells,root/'o.csv')
    to_csv(pd.DataFrame(changes),root/'lua_chon.csv')
    to_csv(pd.DataFrame(audit+detail,columns=['buoc','dong_mat','ngan_hang_lien_quan']),
           root/'mau_dong_mat.csv')
    return grid,cells,res

def bao_cao(root,name,source,meta,check):
    s = pd.read_csv(root/'o.csv')
    g = pd.read_csv(root/'hoi_quy.csv')
    r = pd.read_csv(root/'duong_V_J.csv').iloc[0]
    z = pd.read_csv(root/'lua_chon.csv')
    stamp = time.strftime('%Y-%m-%d %H:%M:%S %z')
    lines = [f'# r14 · {name} · {source}', '',stamp,'',
             'R1, R2, R6 và thử gài lỗi R7 đã qua. '+check,
             'Cùng hàng một hạt. CN và MH trùng theo thiết kế.' if name=='giao'
             else 'HQ và CN dùng mẫu rộng. MH dùng tập con. Thay đổi ở A chứa cả đổi mẫu.',
             '',f'{len(g)} mô hình. Dùng z trung bình để kiểm, trung vị để mô tả. '
             'Đơn vị là điểm % cho SHR và bp cho nợ xấu. SS là chênh 25 so với 0 điểm % nông nghiệp.',
             '', '|Ô|Trung vị +1°C|Cùng dấu|p khối|Holm|Báo nhầm giả|Cặp đổi mạnh nhất theo trung bình trị tuyệt đối|',
             '|---|---:|---:|---:|---:|---:|---|']
    def num(x):
        return 'chưa kiểm được' if pd.isna(x) else f'{x:.5g}'
    for x in s.itertuples():
        q = z[z.o==x.o]
        u = q.loc[q.doi_tuyet_doi_tb.idxmax()]
        lines.append(f'|{x.o}|{num(x.trung_vi_1C)}|{x.ty_le_cung_dau:.1%}|{num(x.p_trao)}|'
                     f'{num(x.p_holm)}|{x.bao_nham_so_gia:.2%}|{u.lua_chon} {u.tu} → {u.den} ({num(u.doi_tuyet_doi_tb)})|')
    lines += ['', 'Phép so kiểu Vollmar–Wening với Jaromczyk ở thiết kế cũ chưa kiểm được. '
              'Xem lịch sử số giả trong TU_KIEM.md. Hai định nghĩa nợ khác nhau nên chỉ diễn giải chênh lệch đặc tả.',
              '',f'Trên giao hai khoản nợ, V − J = {num(r.D)} bp, p {num(r.p)}.',
              '', 'Khối 5 năm, chọn trên số giả. Không in p nếu hiệu chuẩn của chính r14 ở độ dài đó vượt dung sai. '
              'Holm theo từng họ sáu ô, không dùng hai bản để chọn kết quả. Tỷ lệ báo nhầm lấy từ mô phỏng của lần chạy.',
              '', '## Tệp và cấu hình', '', '```json',json.dumps(meta,ensure_ascii=False,indent=2),'```']
    (root/'BAO_CAO_r14.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
