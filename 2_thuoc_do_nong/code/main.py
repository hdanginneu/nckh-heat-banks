import os
import sys
import time
import fcntl
import hashlib
from pathlib import Path
import numpy as np
import pandas as pd
import b1_hoc, b2_cham, b3_doi_chieu, b4_xuat, b5_bao_cao
import doc_du_lieu as data
import khung, nang_suat, mo_phong, noaa, tu_kiem
from chung import CROPS, put, get, sha, audit, check

ROOT = Path(__file__).resolve().parents[1]


def digest():
    paths = [ROOT/'PLAN.md',ROOT/'chay.sh',*sorted((ROOT/'code').glob('*.py')),
             ROOT/'code/cau_truc.csv']
    return hashlib.sha256(''.join(sha(p) for p in paths).encode()).hexdigest()


def stage(out, name, fn, files):
    marker = out/(name+'.json')
    if marker.exists():
        check(get(marker)=={f:sha(out/f) for f in files},'Bảng kết quả đã thay đổi '+name)
        print('Dùng lại',name)
        return
    fn()
    put(marker,{f:sha(out/f) for f in files})


def stages(d,out,stop_after=None):
    model = b1_hoc.lock(d,out)
    check(max(model['years'])<=1994,'Năm khóa')
    stage(out,'xong_cham',lambda:b2_cham.run(d,model).to_csv(out/'cham.csv',index=False),
          ['cham.csv'])
    if stop_after==2:
        raise InterruptedError
    stage(out,'xong_bea',lambda:b3_doi_chieu.run(d,model).to_csv(out/'doi_chieu.csv',index=False),
          ['doi_chieu.csv'])
    stage(out,'xong_r16',lambda:put(out/'don_vi.json',b4_xuat.run(d,model,out)),
          ['thuoc_tu_hoc.parquet','don_vi.json'])


KHONG_DU = 'không đủ dữ liệu để kiểm lại ngưỡng'


def vao_cong(d, td):
    """Mọi thứ cổng được nhìn: khung hạt, thời tiết và năng suất của các năm học."""
    k = khung.khung_that(d, td)
    hist = d['year'] <= 1994
    dong = np.isin(d['fips'], k['fips'])
    return k, {c: d[c][dong][:, hist] for c in CROPS}


def cong(out, d, td):
    """Đo mức nhiễu và tín hiệu trên các năm học, rồi xét cổng đúng ở ô đo được."""
    k, y = vao_cong(d, td)
    first = int(k['year'][0])
    muc = mo_phong.do_muc(k, y)
    path = out/f'muc_nhieu_{first}.json'
    check(not path.exists() or get(path) == muc, 'Mức nhiễu đo lại khác lần trước')
    put(path, muc)
    print(f'Đang kiểm cổng {first}–1994')
    bang = mo_phong.gate(k, out, muc)
    dat, _ = mo_phong.xet(bang)

    return dat, bang


def khong_ro_ri(d, model, td):
    """Xoá mọi số từ 1995 rồi học lại và đo lại: thước và mức nhiễu phải y hệt."""
    altered = dict(d)
    for k in ['X','ngo','dau','rain','bea','rma']:
        if k not in d:
            continue
        altered[k] = d[k].copy()
        altered[k][:,d['year']>=1995] = np.nan
    if model is not None:
        trial = b1_hoc.train(altered)
        check([list(r) for r in trial['grid']]==[list(r) for r in model['grid']], 'Lưới phạt đã thay đổi')
        for key in ('b','years','form','penalty','counties','folds'):
            check(trial[key]==model[key], 'Rò rỉ từ phần chấm · '+key)
    if td is not None:
        a, b = [{**{i: v for i, v in k.items() if i != 'co'}, **{'co_'+c: k['co'][c] for c in CROPS}, **y}
                for k, y in (vao_cong(d, td), vao_cong(altered, td))]
        for k in a:
            check(np.array_equal(a[k], b[k], equal_nan=a[k].dtype.kind == 'f'), 'Đầu vào của cổng đổi khi xoá số từ 1995 · '+k)


def nguon_noaa(path, goc, dau, cuoi):
    # Lưu cả danh sách tệp thiếu để không trộn kết quả giữa hai lần nhận dữ liệu.
    files = [noaa.bang_ma(goc), *noaa.tep(goc, range(dau,cuoi+1))]
    info = data.metadata({p.name:p for p in files if p.is_file()})
    target = path/f'nguon_noaa_{dau}.json'
    if target.exists():
        check(get(target)==info, 'Nguồn NOAA đã đổi. Dùng thư mục kết quả khác')
    else:
        put(target, info)


def chon_nam_hoc(out, path, d, files):
    """Thử 1981–1994. Trượt thì thử 1951–1994 bằng NOAA. Vẫn trượt thì trả None và lý do."""
    td = khung.toa_do(files['ban_do'])
    khong_ro_ri(d, None, td)
    dat, bang = cong(out, d, td)
    cac = [bang]

    def ghi(first, dd, ly_do):
        pd.concat(cac).to_csv(path/'hieu_chuan.csv', index=False)
        return first, dd, ly_do
    if dat:
        return ghi(1981, d, 'Cổng 1981–1994 đạt')
    goc = noaa.thu_muc()
    nguon_noaa(path, goc, 1951, 1994)
    y = data.nass(files['nass'], 1951, {})
    nam, theo_bang, tom = noaa.dem(y, noaa.hat(goc))
    nam.to_csv(path/'hat_1951_1994.csv')
    theo_bang.to_csv(path/'hat_1951_1994_theo_bang.csv')
    put(path/'hat_1951_1994.json', tom)
    print('Đã lưu số hạt có năng suất 1951–1994')
    if not noaa.bang_ma(goc).is_file():
        return ghi(None, None, 'Cổng 1981–1994 trượt, thiếu bảng đổi mã bang NOAA')
    if min(tom['it_hat_nhat_mot_nam'].values()) == 0 or min(tom['du_nua_so_nam'].values()) == 0:
        return ghi(None, None, 'Cổng 1981–1994 trượt, thiếu hạt đủ năm học hoặc thiếu cả năm năng suất từ 1951')
    thieu = noaa.con_thieu(goc, range(1951, 1995))
    if thieu:
        return ghi(None, None, f'Cổng 1981–1994 trượt, nClimGrid 1951–1994 thiếu {len(thieu)} tệp')
    d51 = noaa.thoi_tiet(goc, 1951, 1994, y, {})
    khong_ro_ri(d51, None, td)
    dat, bang = cong(out, d51, td)
    cac.append(bang)
    if not dat:
        return ghi(None, None, 'Cổng trượt ở cả 1981–1994 và 1951–1994')
    nguon_noaa(path, goc, 1995, 2024)
    thieu = noaa.con_thieu(goc, range(1995, 2025))
    if thieu:
        nam = sorted({Path(p).parent.name for p in thieu})
        return ghi(None, None, 'Cổng 1981–1994 trượt, cổng 1951–1994 đạt, nhưng nClimGrid thiếu năm '
                   +', '.join(nam)+' nên chưa chấm được 1995–2024 bằng cùng một nguồn nhiệt')
    dd = noaa.thoi_tiet(goc, 1951, 2024, y, {})
    khong_ro_ri(dd, None, td)
    data.other(files, dd, {})
    audit(dd, dd['year'][dd['year']<1995], dd['year'][dd['year']>=1995])
    return ghi(1951, dd, 'Cổng 1981–1994 trượt, cổng 1951–1994 đạt')


def execute(out, short):
    try:
        _execute(out, short)
    except ValueError as err:
        folder = out/'chuan'
        if folder.is_dir():
            pd.DataFrame([dict(kiem=str(err), ket='HỎNG')]).to_csv(folder/'kiem_loi.csv', index=False)
        raise
    (out/'chuan/kiem_loi.csv').unlink(missing_ok=True)


def _execute(out,short):
    runfile = out/'lan_chay.json'
    if not runfile.exists():
        check(not any(p.name!='.lock' for p in out.iterdir()),'Thư mục kết quả không trống')
        put(runfile,dict(time=time.strftime('%Y-%m-%dT%H:%M:%S%z'),code=digest(),files={}))
    meta = get(runfile)
    check(meta['code']==digest(),'Mã nguồn hoặc kế hoạch đã đổi. Dùng thư mục kết quả khác')
    path = out/'chuan'
    path.mkdir(exist_ok=True)
    files = data.inputs(short)
    records = data.metadata(files)
    khoi = nang_suat.doc_khoi()
    if (path/'lan_chay.json').exists():
        prior = get(path/'lan_chay.json')
        keys = set(prior['files'])
        if short:
            check(set(records) <= keys, 'Thiếu dấu vết đầu vào')
        else:
            check(keys <= set(records) and ('ban_do' not in keys or keys==set(records)), 'Danh sách đầu vào đã đổi')
        check(all(records[k]==v for k,v in prior['files'].items() if k in records),
              'Tệp đầu vào đã đổi. Dùng thư mục khác')
        check(prior['khoi']==khoi, 'Độ dài khối của r16 đã đổi. Dùng thư mục khác')
        if short and 'ban_do' in keys:
            check((path/'xong_ngan.json').exists(), 'Đang chạy bản đủ. Tiếp tục với lệnh cũ')
            check(get(path/'xong_ngan.json') == {'BAO_CAO_NANG_SUAT_r12.md':sha(path/'BAO_CAO_NANG_SUAT_r12.md')},
                  'Báo cáo ngắn đã đổi')
            print('Đã có báo cáo ngắn',path)
            return
    meta.update(files=records, khoi=khoi)
    put(path/'lan_chay.json',meta)
    print('Độ dài khối khi tráo:',khoi['do_dai'],'·',khoi['nguon'])
    ct = {}
    y = data.nass(files['nass'],1981,ct)
    d = data.weather(files,y,ct)
    if not short:
        data.other(files,d,ct)
    put(path/'ct.json',ct)
    audit(d,d['year'][d['year']<1995],d['year'][d['year']>=1995])
    kiem = ['Mẫu 1981–2024, không có năm 2025, không có Connecticut',
            'Mốc mưa và đơn vị +1°C dùng 1981–1994, thước chính là 29°C',
            'Không mở tệp kết quả ngân hàng']
    hoc = path
    if not short:
        first, dd, ly_do = chon_nam_hoc(out, path, d, files)
        kiem += ['Khung hạt, mức nhiễu và tín hiệu của cổng không đổi khi xoá mọi số từ 1995']
        put(path/'ket_cuc.json', dict(hoc_tu=first, ly_do=ly_do, nguon_nhiet={1981:'PRISM',1951:'NOAA nClimGrid',None:None}[first],
                                      thuoc_chinh='29°C'))
        if first is None:
            print(KHONG_DU, '·', ly_do)
        else:
            hoc = out/('noaa' if first==1951 else 'chuan')
            hoc.mkdir(exist_ok=True)
            model = b1_hoc.lock(dd,hoc)
            khong_ro_ri(dd, model, None)
            kiem += ['Năm lớn nhất dùng để học và chọn thước là 1994, mỗi khối thử cách phần khớp một năm',
                     'Phần học và phần chấm không chung năm',
                     'Xoá mọi số từ 1995 thì trọng số không đổi']
    pd.DataFrame(dict(kiem=kiem[:3], ket='ĐẠT')).to_csv(path/'kiem_ro_ri_ngan.csv', index=False)
    if not short:
        pd.DataFrame(dict(kiem=kiem, ket='ĐẠT')).to_csv(path/'kiem_ro_ri.csv', index=False)
    print('\n'.join('ĐẠT · '+k for k in kiem))
    if not short and first is not None:
        stages(dd,hoc)
    stage(path,'xong_mo_bai',lambda:nang_suat.run(d,path,L=khoi['do_dai']).to_csv(path/'T7_nang_suat.csv',index=False),
          ['T7_nang_suat.csv'])
    for dau, cuoi in [(1951,1994), (1995,2024)]:
        if (path/f'nguon_noaa_{dau}.json').exists():
            nguon_noaa(path, noaa.thu_muc(), dau, cuoi)
    check(records==data.metadata(files) and digest()==meta['code'] and khoi==nang_suat.doc_khoi(),
          'Đầu vào đổi giữa lúc chạy')
    def write(short):
        name = 'BAO_CAO_NANG_SUAT_r12.md' if short else 'BAO_CAO_r12.md'
        (path/name).write_text(b5_bao_cao.report(path,short,hoc),encoding='utf8')
    stage(path,'xong_ngan',lambda:write(True),['BAO_CAO_NANG_SUAT_r12.md'])
    if not short:
        stage(path,'xong_day_du',lambda:write(False),['BAO_CAO_r12.md'])
        if first is None:
            print('Không có thuoc_tu_hoc.parquet. Bài vẫn dùng 29°C.')
    print('XONG',path)


def run():
    args = sys.argv[1:]
    if args in ([], ['tu-kiem']):
        tu_kiem.run()
        return
    if args == ['dem-1951']:
        # Chỉ đếm tệp, hạt, năm. Không học, không hồi quy, không in giá trị nào.
        noaa.kiem_cau_truc()
        files = data.inputs(True)
        data.metadata({'nass': files['nass']})
        nam, theo_bang, tom = noaa.dem(data.nass(files['nass'], 1951, {}, chi_khoa=True), noaa.hat(noaa.thu_muc()))
        print('Chỉ đếm khóa NASS, có thể gồm giá trị ẩn hoặc không dương.')
        print(nam.T.to_string(), theo_bang.T.to_string(), tom, sep='\n')
        return
    check(args in (['da-duyet'], ['da-duyet','nang-suat']), 'Đọc README.md để chọn lệnh')
    plan = ROOT/'PLAN.sha256'
    check(plan.exists() and plan.read_text().split()[0]==sha(ROOT/'PLAN.md'),
          'Trưởng nhóm cần duyệt và băm PLAN.md theo README')
    out = Path(os.getenv('RQ3_R12_OUT',Path.home()/'Downloads/r12_ket_qua')).expanduser()
    out.mkdir(exist_ok=True,parents=True)
    with (out/'.lock').open('a') as f:
        fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
        execute(out,len(args)==2)


if __name__=='__main__':
    try:
        run()
    except KeyboardInterrupt:
        sys.exit('Đã ngắt. Chạy lại cùng lệnh để tiếp tục.')
    except (ValueError, OSError, KeyError) as err:
        sys.exit('DỪNG · '+str(err))
