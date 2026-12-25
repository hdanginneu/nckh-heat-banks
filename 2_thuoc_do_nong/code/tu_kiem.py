"""Chỉ dữ liệu giả, thư mục tạm tự hủy.

T1–T7 là các phép của bản gốc (T3 thay bằng cổng mới). T8–T14 thêm sau nghiệm thu, mỗi phép ghi điểm tương ứng của VIEC_SUA.md.
"""
import os
import re
import tempfile
import time
from functools import partial
from itertools import permutations
from unittest import mock
from pathlib import Path
import numpy as np
import pandas as pd
import b1_hoc, b2_cham, b3_doi_chieu, b4_xuat, b5_bao_cao, khung, mo_phong, nang_suat, noaa, tep_gia
from chung import A, CROPS, audit, check, days, fe, put, sha
from mo_phong import fake


def rejected(fn):
    try:
        fn()
    except ValueError as err:
        print('Bẫy mong đợi',err)
        return
    raise AssertionError('Hàng rào không bắt lỗi')


def trap(d):
    y = d['year']
    audit(d,y[y<1995],y[y>=1995])
    rejected(lambda: audit(d,y[y<=1995],y[y>=1995]))
    rejected(lambda: b1_hoc.fit_sets(d,y<=1995))
    rejected(lambda: b1_hoc.fit_sets(d,y<=1992,y>=1993))
    rejected(lambda: b1_hoc.fit_sets(d,y<=1993,y==1995))
    import main
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp)
        (out/'chuan').mkdir()
        with mock.patch.object(main, '_execute', side_effect=lambda *args: b1_hoc.fit_sets(d,y<=1995)):
            rejected(lambda: main.execute(out,False))
        report = pd.read_csv(out/'chuan/kiem_loi.csv')
        check(report.ket.tolist()==['HỎNG'] and '1994' in report.kiem.iloc[0], 'T2 · thiếu dòng dừng')


def no_leak(d):
    b = b1_hoc.train(d)
    changed = dict(d)
    for key in ['rain','ngo','dau','bea','rma','X']:
        changed[key] = d[key].copy()
        changed[key][:,d['year']>=1995] += 708
    changed['ngo'][::2,d['year']>=1995] = np.nan
    changed['bank_result'] = np.zeros_like(d['ngo'])
    check(b==b1_hoc.train(changed),'Tham số đổi khi sửa phần chấm')
    return b


def independent():
    rng = np.random.default_rng(112)
    i = np.repeat(np.arange(8),6)[1:]
    g = np.tile(np.arange(6),8)[1:]
    z = rng.normal(size=(len(i),4))
    dummy = np.c_[np.eye(8)[i],np.eye(6)[g]]
    truth = z-dummy@np.linalg.lstsq(dummy,z,rcond=None)[0]
    err = abs(truth-fe(i,g)(z)).max()
    check(err<1e-9,'Kiểm hiệu ứng cố định')
    x, y = np.array([1,2,4,8,16]), np.array([1,3,9,27,81])
    P = np.array(list(permutations(range(5))))
    t = abs(5*(y[P]@x)-x.sum()*y.sum())
    full = restricted = 0
    for q,s in zip(P,t):
        full += (t>=s).mean()<=.05
        v = t[(P!=q).all(1)]
        restricted += (1+(v>=s).sum())/(1+len(v))<=.05
    check((full,restricted)==(6,24),'Hoán vị')
    print('ĐẠT · Sai lệch so với biến giả',err,'· Đếm 5 năm',full,restricted)


def bang_day_du(k, rut, e, h, beta, nhieu):
    """Dựng hẳn bảng năng suất giả 44 năm để đưa vào b1_hoc.train và b2_cham.pair."""
    X = np.concatenate((k['X'], k['X'][:, rut]), 1)
    T = X.shape[1]
    d = dict(X=X, rain=np.concatenate((k['rain'], k['rain'][:, rut]), 1), year=np.arange(2025-T, 2025),
             fips=k['fips'], state=k['state'], region=k['region'])
    for c, b, g in zip(CROPS, beta, nhieu):
        y = 5+.02*np.arange(T)+(np.arange(len(X)) % 7)[:, None]-b*(X@mo_phong.DANG[h])+g*e[c]
        y[~np.concatenate((k['co'][c], k['co'][c][:, rut]), 1)] = np.nan
        d[c] = y
    return d


def tinh_nhanh(k):
    """T8 · Cách tính nhanh của cổng phải ra đúng như bước học và bước chấm thật."""
    may = mo_phong.Cong(k)
    o = mo_phong.o_quet(may.cuoi)
    ct = {c: mo_phong.CAU_TRUC_NHIEU for c in CROPS}
    L = khung.can(khung.km(k['lat'], k['lon']), 300)
    T = len(k['year'])
    lech, doi = 0, 0
    for j, n in enumerate(['33|0.05|0.08', '29|0.15|0.02', 'thang|0.1|0.04', '33|0.25|0.01']):
        rng = np.random.default_rng([8, j])
        e = mo_phong.nhieu_gia(k, ct, L, T+30, rng)
        rut = rng.integers(0, T, 30)
        sau = {c: v[:, T:] for c, v in e.items()}
        b, gj = may.hoc_nhanh(may.nhin(e), *o[n])
        S = may.cham(rut, sau)
        hit, chenh = may.trung(S, b, *o[n])
        d = bang_day_du(k, rut, e, *o[n])
        w = b1_hoc.train(d)
        r = b2_cham.pair(d, w, 'region')
        check((w['form'], w['penalty']) == b1_hoc.GRID[gj], 'T8 · chọn mức phạt khác nhau '+n)
        check(hit == (r[-1]['duoi_90'] > 0 and all(q['beta_hoc'] < 0 for q in r[:2])), 'T8 · kết luận khác nhau '+n)
        lech = max(lech, abs(np.array(w['b'])-b).max()/max(w['b']), abs(chenh-r[-1]['chenh']))
        # Cú sốc vùng × năm lớn gấp mười không đổi được kết quả, vì bước học và bước chấm đã trừ vùng × năm.
        st = np.unique(k['region'], return_inverse=True)[1]
        soc = 10*rng.normal(size=(st.max()+1, T+30))[st]
        e2 = {c: v+soc for c, v in e.items()}
        b2 = may.hoc_nhanh(may.nhin(e2), *o[n])[0]
        doi = max(doi, abs(b2-b).max()/b.max(), abs(may.trung(may.cham(rut, {c: v[:, T:] for c, v in e2.items()}), b2, *o[n])[1]-chenh))
    check(lech < 1e-9, 'T8 · cách nhanh lệch '+str(lech))
    check(doi < 1e-7, 'T8 · cú sốc vùng × năm lọt vào kết quả '+str(doi))
    print('T8 ĐẠT · lệch so với bước học, bước chấm thật', lech, '· đổi khi thêm cú sốc vùng × năm', doi)


def nang_suat_gia(k, h, tin, nhieu, hat_giong):
    """Năng suất giả của các năm học, tín hiệu và nhiễu biết trước."""
    may = mo_phong.Cong(k)
    ct = {c: mo_phong.CAU_TRUC_NHIEU for c in CROPS}
    T = len(k['year'])
    e = mo_phong.nhieu_gia(k, ct, khung.can(khung.km(k['lat'], k['lon']), 300), T, np.random.default_rng([9, hat_giong]))
    y = {}
    for c in CROPS:
        y[c] = 5+.02*np.arange(T)-tin/may.cuoi['sd'][c][h]*(k['X']@mo_phong.DANG[h])+nhieu*e[c]
        y[c][~k['co'][c]] = np.nan
    return y


def cong_moi(k, out):
    """T3 và T9 · Đo lại được nhiễu, tín hiệu đã cài; cổng đạt khi tín hiệu rõ, trượt khi yếu; lưới quét đổi theo đúng chiều."""
    muc = mo_phong.do_muc(k, nang_suat_gia(k, '33', .04, .10, 1))
    for c in CROPS:
        check(.08 < muc[c]['nhieu'] < .12, 'T9 · đo sai mức nhiễu')
        check(.03 < muc[c]['tin']['33']['tin_hieu'] < .05, 'T9 · đo sai tín hiệu')
    print('T9 ĐẠT · cài nhiễu 0.10, tín hiệu 0.04; đo được',
          {c: (round(muc[c]['nhieu'], 3), round(muc[c]['tin']['33']['tin_hieu'], 3)) for c in CROPS})
    # Tự kiểm ngắn. Giữ nguyên hàm cổng thật và các mốc xét.
    k = khung.khung_gia(1981, cach=6)
    muc = mo_phong.do_muc(k, nang_suat_gia(k, '33', .04, .10, 1))
    gate = partial(mo_phong.gate, luot=6)
    (out/'ro').mkdir()
    bang = gate(k, out/'ro', muc)
    dat, ty = mo_phong.xet(bang)
    check(dat, 'T3 · tín hiệu rõ mà cổng trượt '+str(ty))
    q = bang[bang.o == 'quét'].copy()
    q['tin'] = q.tin_hieu_ngo.round(6)
    f = q.pivot_table(index=['su_that', 'nhieu_ngo'], columns='tin', values='ty_le')
    print('T3 · lưới quét, tỷ lệ báo thước học hơn 29°C · DỮ LIỆU GIẢ\n'+f.to_string())
    check(f.loc['29'].to_numpy().max() <= .10, 'T3 · báo nhầm nhiều khi sự thật là 29°C')
    for h in ['33', 'thang']:
        g = f.loc[h].to_numpy()
        check((np.diff(g, axis=1) >= -.05).all() and (np.diff(g, axis=0) <= .05).all(), 'T3 · lưới không tăng theo tín hiệu, giảm theo nhiễu')
        check(g[0, -1] == 1 and g[-1, 0] < .5, 'T3 · lưới không phân biệt được dễ và khó')
    yeu = mo_phong.do_muc(k, nang_suat_gia(k, '33', .005, .25, 2))
    (out/'yeu').mkdir()
    dat2, ty2 = mo_phong.xet(gate(k, out/'yeu', yeu, quet=False))
    check(not dat2, 'T3 · tín hiệu yếu mà cổng vẫn đạt '+str(ty2))
    # Tiêu chuẩn đúng như PLAN: 5% và 80%, tính cả biên.
    def xet(a, b, c):
        return mo_phong.xet(None, pd.DataFrame(dict(su_that=mo_phong.CASES, ty_le=[a, b, c])))[0]
    check(xet(.05, .8, .8) and not xet(.06, 1, 1) and not xet(0, .79, 1) and not xet(0, 1, .79), 'T3 · tiêu chuẩn đã bị đổi')
    print('T3 ĐẠT · tín hiệu rõ', ty, '· tín hiệu yếu', ty2)
    # Chạy tiếp sau khi ngắt ra cùng bảng.
    nho = gate(k, out/'yeu', yeu, quet=False)
    (out/'ngat').mkdir()
    x = mo_phong.get(out/'yeu/mo_phong_1981.json')
    put(out/'ngat/mo_phong_1981.json', {**x, 'trung': x['trung'][:3]})
    check(nho.equals(gate(k, out/'ngat', yeu, quet=False)), 'T3 · chạy tiếp ra số khác')
    rejected(lambda: gate(k, out/'yeu', yeu, quet=False, dau=101))
    sau = dict(k, year=k['year']+1)
    rejected(lambda: mo_phong.Cong(sau))
    rejected(lambda: mo_phong.do_muc(sau, {}))


def trao_khoi(out):
    """T10 · p tráo khối: đủ 720 cách, trùng cách tính viết riêng bằng biến giả; đọc chon_khoi.json."""
    xep, du = nang_suat.xep_khoi(30, 5)
    dem = {tuple(q) for q in xep}
    check(du and len(dem) == 720 and tuple(range(30)) in dem, 'T10 · không đủ 720 cách')
    check(all((np.diff(np.array(q).reshape(6, 5), axis=1) == 1).all() and all(v % 5 == 0 for v in q[::5]) for q in dem), 'T10 · khối bị cắt')
    check([len(nang_suat.xep_khoi(30, L)[0]) for L in (6, 10, 1, 2, 3)] == [120, 6, 1999, 1999, 1999], 'T10 · số cách các độ dài khác')
    rng = np.random.default_rng(10)
    n, T = 9, 44
    i, t = [v.ravel() for v in np.indices((n, T))]
    giu = rng.random(n*T) > .1
    i, t = i[giu], t[giu]
    nh = i//3
    g = nh*10000+t
    w = rng.normal(size=(n, T, 3))+rng.normal(size=(1, T, 1))
    y = .15*w[i, t, 0]+rng.normal(size=len(i))
    dai = t >= 14
    i, t, g, nh, y = i[dai], t[dai], g[dai], nh[dai], y[dai]
    b, _, _, _, (pk, so, du) = nang_suat.estimate(y, w, i, t, g, nh, 9, 5)
    D = np.c_[np.eye(n)[i], np.eye(len(np.unique(g)))[np.unique(g, return_inverse=True)[1]]]
    dem = np.zeros(2)
    goc = None
    for q in permutations(range(6)):
        nam = np.array([14+5*q[(s-14)//5]+(s-14) % 5 for s in t])
        s = np.array([np.linalg.lstsq(np.c_[w[i, nam][:, :k], D], y, rcond=None)[0][0] for k in (1, 3)])
        goc = s if goc is None else goc
        dem += abs(s) >= abs(goc)*(1-1e-9)
    check(so == 720 and du and np.allclose(b, goc, atol=1e-9) and np.allclose(pk, dem/720, atol=1e-12), 'T10 · p tráo khối khác bản viết riêng')
    print('T10 · p tráo khối', pk, 'bản viết riêng', dem/720)
    p = out/'chon_khoi.json'
    with mock.patch.dict(os.environ, RQ3_PATH_CHON_KHOI=str(p)):
        check(nang_suat.doc_khoi()['do_dai'] == 5 and 'chưa có' in nang_suat.doc_khoi()['nguon'], 'T10 · thiếu tệp phải dùng 5 và nói rõ')
        tot = dict(do_dai_khoi=5, nam_cuoi_nhiet=2024, dung_ket_qua_ngan_hang=False, du_lieu_gia=False,
                   dat=False, ty_le_bao_nham={'3':.08,'5':.09,'6':.12})
        for L in (5, 6, 3, None):
            put(p, dict(tot, do_dai_khoi=L))
            check(nang_suat.doc_khoi()['do_dai'] == (L or 5), 'T10 · không đọc đúng độ dài')
        for sai in (dict(du_lieu_gia=True), dict(dung_ket_qua_ngan_hang=True), dict(nam_cuoi_nhiet=2025), dict(do_dai_khoi=7), dict(do_dai_khoi='5'),
                    dict(dat='false'), dict(dat=True, do_dai_khoi=None), dict(ty_le_bao_nham={'5':1.2}),
                    dict(ty_le_bao_nham={'5':True}), dict(ty_le_bao_nham={'3':.1})):
            put(p, dict(tot, **sai))
            rejected(nang_suat.doc_khoi)
        for thieu in tot:
            put(p, {a: v for a, v in tot.items() if a != thieu})
            rejected(nang_suat.doc_khoi)
        r16 = {n: dict(nho_nhat=.03, lon_nhat=.081, dat=False) for n in '12356'}
        put(p, dict(tot, ty_le_bao_nham=r16))
        check(nang_suat.doc_khoi()['ty_le_bao_nham']['5'] == [.03,.081], 'T10 · không đọc được kiểu tệp thật của r16')
        check('0.03 tới 0.081' in ' '.join(b5_bao_cao.ghi_khoi(nang_suat.doc_khoi())), 'T10 · báo cáo thiếu khoảng báo nhầm')
        put(p, dict(tot, ty_le_bao_nham={'5': dict(nho_nhat=.09, lon_nhat=.02)}))
        rejected(nang_suat.doc_khoi)
        put(p, {a:v for a,v in tot.items() if a not in ('dat','ty_le_bao_nham')})
        check(nang_suat.doc_khoi()['dat'] is None, 'T10 · nhận nhầm tệp cũ là đạt')
    print('T10 ĐẠT')


def noaa_gia(out):
    """T11 · Đọc nClimGrid thô: đổi mã bang, đúng số, bắt được tệp thiếu và sai đơn vị; đếm hạt từ 1951."""
    g = out/'nclimgrid'
    rng = np.random.default_rng(11)
    fips = ['01001', '45001', '51001', '09001']
    temp, rain = np.round(rng.normal(28, 5, (4, 3, 183)), 2), rng.uniform(300, 700, (4, 3))
    tep_gia.ghi_noaa(g, fips, [1980, 1981, 1982], temp, rain)
    y = pd.DataFrame([(c, f, 1981, 4.5) for c in CROPS for f in fips[:3]], columns=['crop', 'f', 'year', 'value'])
    d = noaa.thoi_tiet(g, 1980, 1982, y, {})
    check(d['fips'].tolist() == fips[:3], 'T11 · đổi mã bang sai')
    check(np.allclose(d['X'], np.stack([days(temp[:3, j]) for j in range(3)], 1), atol=1e-6) and np.allclose(d['rain'], rain[:3], atol=2e-3), 'T11 · đọc sai số')
    check(np.isfinite(d['ngo'][:, 1]).all() and d['rise'].shape[1] == 2, 'T11 · ghép năng suất sai')
    check(len(noaa.con_thieu(g, [1982, 1983])) == 12, 'T11 · đếm tệp thiếu')
    rejected(lambda: noaa.thoi_tiet(g, 1980, 1983, y, {}))
    p = g/'1982/tmax-198207-cty-scaled.csv'
    cu = p.read_text()
    p.write_text(re.sub(r'(,TMAX,)[^,]+,', r'\g<1> 99.99000,', cu, count=1))
    rejected(lambda: noaa.thoi_tiet(g, 1980, 1982, y, {}))
    p.write_text(cu.replace('44001', '99001'))
    rejected(lambda: noaa.thoi_tiet(g, 1980, 1982, y, {}))
    k = pd.DataFrame([('ngo', '01001', t, 1.) for t in range(1951, 1995)]+[('dau', '01001', t, 1.) for t in range(1951, 1972)]
                     +[('dau', '01003', t, 1.) for t in range(1973, 2020)], columns=['crop', 'f', 'year', 'value'])
    nam, bang, tom = noaa.dem(k)
    check(tom['du_nua_so_nam'] == {'ngo': 1, 'dau': 1} and tom['ca_hai_cay'] == 0 and tom['it_nhat_mot_cay'] == 2
          and tom['it_hat_nhat_mot_nam'] == {'ngo': 1, 'dau': 0} and len(nam) == 44, 'T11 · đếm hạt sai')
    print('T11 ĐẠT')


def tron_duong(out):
    """T12–T14 · Chạy trọn main.execute trên tệp giả, bốn kết cục, rồi soi báo cáo và tệp giao r16."""
    import main
    out = out/'tron_duong'
    out.mkdir()
    kho = dict(ro=dict(cach=12, nhieu=.08, tin=.05), noaa=dict(cach=30, nhieu=.05, tin=.05, noaa_toi=2024))
    vao, ket = out/'dau_vao', out/'ket_qua'
    vao.mkdir()
    ket.mkdir()
    env = {k: tep_gia.tao(vao/k, **v) for k, v in kho.items()}
    env['thieu'] = dict(env['noaa'])
    env['khong'] = dict(env['ro'], RQ3_NOAA=str(out/'khong_co'))
    nhanh = dict(ro=None, noaa=[False, True], thieu=[False, True], khong=[False])
    ghi = {}
    chay = partial(nang_suat.run, R=19)
    gate = partial(mo_phong.gate, luot=20, quet=False)
    for ten, ep in nhanh.items():
        ra = ket/ten
        ra.mkdir()
        r16 = Path(env[ten]['RQ3_PATH_CHON_KHOI'])
        if ten in ('noaa', 'thieu'):
            put(r16, dict(do_dai_khoi=5, nam_cuoi_nhiet=2024, dung_ket_qua_ngan_hang=False, du_lieu_gia=False,
                          dat=ten=='noaa', ty_le_bao_nham={'3':.081,'5':.043 if ten=='noaa' else .092}))
        if ten == 'thieu':
            for p in (vao/'noaa/nclimgrid/2024').iterdir():
                p.unlink()
        cac = [mock.patch.dict(os.environ, env[ten]), mock.patch.object(nang_suat, 'run', chay), mock.patch.object(mo_phong, 'gate', gate)]
        if ep:      # ép kết quả của cổng để đi hết các nhánh
            that = mo_phong.xet
            cac.append(mock.patch.object(mo_phong, 'xet', side_effect=[(v, {}) for v in ep]))
        with cac[0], cac[1], cac[2]:
            if ep:
                with cac[3]:
                    main.execute(ra, False)
            else:
                main.execute(ra, True)          # phần ngắn trước, rồi phần đủ trong cùng thư mục
                check((ra/'chuan/BAO_CAO_NANG_SUAT_r12.md').exists() and not (ra/'chuan/trong_so.json').exists(), 'T12 · phần ngắn')
                main.execute(ra, False)
                truoc = {p.name: p.stat().st_mtime_ns for p in (ra/'chuan').glob('*.md')}
                main.execute(ra, False)
                check(truoc == {p.name: p.stat().st_mtime_ns for p in (ra/'chuan').glob('*.md')}, 'T12 · chạy lại ghi đè báo cáo')
                put(Path(env[ten]['RQ3_PATH_CHON_KHOI']), dict(do_dai_khoi=6, nam_cuoi_nhiet=2024, dung_ket_qua_ngan_hang=False, du_lieu_gia=False))
                rejected(lambda: main.execute(ra, False))
                Path(env[ten]['RQ3_PATH_CHON_KHOI']).unlink()
        reports = list((ra/'chuan').glob('BAO_CAO*.md'))
        check(len(reports)==2, 'T13 · thiếu báo cáo')
        for rapport in reports:
            txt = rapport.read_text()
            check('chỉ có tới 2022' in txt and 'thêm sau khi' in txt and 'T4' in txt, 'T13 · phạm vi và lịch sử')
            check(('chưa có bước chọn khối' in txt) == (ten in ('ro','khong')), 'T13 · thiếu tệp')
            check((b5_bao_cao.CANH_BAO in txt) == (ten != 'noaa'), 'T13 · cảnh báo r16')
            if ten == 'thieu':
                check('0.092' in txt and '0.081' in txt and re.search(r'p tráo khối [01],',txt), 'T13 · thiếu tỷ lệ hoặc p')
                check('liên hệ ' not in txt and 'kết luận khác nhau' not in txt, 'T13 · kết luận khi dat=false')
        ghi[ten] = (mo_phong.get(ra/'chuan/ket_cuc.json'), (ra/'chuan/BAO_CAO_r12.md').read_text(), sorted(ra.rglob('thuoc_tu_hoc.parquet')))
    check([ghi[k][0]['hoc_tu'] for k in nhanh] == [1981, 1951, None, None], 'T12 · sai kết cục')
    check('2024' in ghi['thieu'][0]['ly_do'] and 'thiếu năm' in ghi['thieu'][0]['ly_do'], 'T12 · phải nói NOAA thiếu 2024')
    print('T12 ĐẠT ·', {k: v[0]['ly_do'] for k, v in ghi.items()})
    for ten, (_, bc, tep) in ghi.items():
        co = ten in ('ro', 'noaa')
        check('29°C là thước chính của bài trong mọi trường hợp' in bc, 'T13 · thiếu câu thước chính')
        check(('không đủ dữ liệu để kiểm lại ngưỡng' in bc) != co, 'T13 · câu không đủ dữ liệu')
        check(('chỉ có tới 2022' in bc and 'thêm sau khi' in bc and 'T4' in bc), 'T13 · thiếu câu về 2022 hoặc mức phạt')
        check('p tráo khối' in bc and '720 cách xếp, đếm đủ' in bc and 'không có p tráo khối' in bc, 'T13 · thiếu p tráo khối')
        check(len(tep) == co, 'T14 · tệp giao r16')
        for p in tep:
            f = pd.read_parquet(p)
            check(list(f.columns) == ['county_fips', 'year', 'H_hoc', 'H_29'], 'T14 · tên cột đổi')
            b4_xuat.validate(f)
    f = pd.DataFrame([dict(cay='ngo', tu=1995, nhom='region', mua=1, beta=-1., p_khoi=.2, p_tung_nam=.01, so_cach=720, dem_du=True)])
    check(any('kết luận khác nhau' in c for c in b5_bao_cao.mo_bai(f, {'dat':True})), 'T13 · không báo hai cách tráo khác nhau')
    f['p_khoi'], f['p_tung_nam'] = .01, .2
    txt = ' '.join(b5_bao_cao.mo_bai(f, {'dat':False}))
    check('0,01' in txt and 'liên hệ' not in txt and 'kết luận' not in txt, 'T13 · p nhỏ chưa được xác nhận')
    print('T13 ĐẠT')
    # H_29 trong tệp giao phải đúng là thước 29°C của bảng nhiệt nhóm, chỉ đổi đơn vị, dù thước học ra sao.
    h = pd.read_parquet(Path(env['ro']['RQ3_PATH_HEAT']))
    f = pd.read_parquet(ghi['ro'][2][0]).merge(h, on=['county_fips', 'year'], validate='one_to_one')
    ty = f.gdd_ex29/f.H_29.where(f.H_29 > 0)
    check(ty.max()/ty.min()-1 < 1e-3, 'T14 · H_29 không còn là thước 29°C')
    # Gài lỗi: cổng nhìn cả năm sau 1994 thì phải bị bắt.
    k = khung.khung_gia(1981, cach=40)
    rut = np.arange(30) % 14
    e = {c: np.random.default_rng(1).normal(size=(len(k['fips']), 44)) for c in CROPS}
    d = bang_day_du(k, rut, e, '33', [0, 0], [.1, .1])
    d.update(base=(d['year'] >= 1981) & (d['year'] <= 1994), bea=d['ngo'].copy(), rma=d['dau'].copy())
    td = pd.DataFrame(dict(lat=k['lat'], lon=k['lon']), index=k['fips'])
    main.khong_ro_ri(d, None, td)
    goc = khung.khung_that

    def hong(d, td):
        x = goc(d, td)
        x['co'] = {c: v & np.isfinite(d[c][:, -1])[np.isin(d['fips'], x['fips'])][:, None] for c, v in x['co'].items()}
        return x
    with mock.patch.object(khung, 'khung_that', hong):
        rejected(lambda: main.khong_ro_ri(d, None, td))
    print('T14 ĐẠT')


def run():
    then = time.monotonic()
    print('DỮ LIỆU GIẢ')
    d = fake(1981,100,'joint',.00001)
    model = no_leak(d)
    print('T1 ĐẠT')
    trap(d)
    print('T2 ĐẠT')
    with tempfile.TemporaryDirectory() as folder:
        out = Path(folder).resolve()
        k = khung.khung_gia(1981)
        print('Khung giống thật', len(k['fips']), 'hạt,', len(set(k['state'])), 'bang · thời tiết và năng suất giả')
        cong_moi(k, out)
        tinh_nhanh(khung.khung_gia(1981, cach=6))
        tinh_nhanh(khung.khung_gia(1951, cach=24))
        b = np.array(model['b']).reshape(6,8)
        mass = b[3:5,5].sum()/b.sum()
        check(mass>.5,'T4 · khối lượng sai vùng')
        print('T4 ĐẠT',mass)
        M, scale = b4_xuat.units(d,model)
        increments = ((d['rise']@M)/scale).mean((0,1))
        check(np.allclose(increments,1,rtol=0,atol=1e-10),'T5')
        print('T5 ĐẠT',increments)
        b4_xuat.run(d,model,out)
        path = out/'thuoc_tu_hoc.parquet'
        bad = pd.read_parquet(path)
        bad.loc[0,'year'] = 2025
        bad.to_parquet(out/'bad.parquet')
        rejected(lambda:b4_xuat.validate(pd.read_parquet(out/'bad.parquet')))
        print('T6 ĐẠT')
        from main import stages
        baseline = out/'standard'
        restart = out/'resume'
        baseline.mkdir()
        restart.mkdir()
        stages(d,baseline)
        try:
            stages(d,restart,stop_after=2)
        except InterruptedError:
            pass
        else:
            raise AssertionError('Không ngắt')
        old_time = (restart/'cham.csv').stat().st_mtime_ns
        stages(d,restart)
        check(old_time==(restart/'cham.csv').stat().st_mtime_ns,'Chấm lại')
        for p in baseline.iterdir():
            check(sha(p)==sha(restart/p.name),'T7 · '+p.name)
        print('T7 ĐẠT')
        check(len(nang_suat.run(d,out,9))==16,'Mở bài')
        independent()
        trao_khoi(out)
        noaa_gia(out)
        tron_duong(out)
        print('TẤT CẢ ĐẠT')
        print('Tổng thời gian',round(time.monotonic()-then,2),'giây')
