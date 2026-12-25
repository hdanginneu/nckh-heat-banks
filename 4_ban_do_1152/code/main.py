"""Mặc định chỉ tự kiểm. Trưởng nhóm dùng --that sau khi đã khóa."""
import argparse
import hashlib
import json
import os
import sys
import tempfile
from pathlib import Path
import numpy as np
import pandas as pd
import scipy
from ban_do import chay, bao_cao, to_csv
from bd_core import CHE_DO, khoi, luoi
from doc_r18 import bam, doc_json, doc, kiem, TEP
from mo_phong import hieu_chuan
from tu_kiem import test, test_khoi

GOI = Path(__file__).resolve().parents[1]
CHUA_TIN = 'p này chưa đủ tin cậy, không gọi là có ý nghĩa thống kê'

def ma(data):
    return hashlib.sha256(json.dumps(data,sort_keys=True).encode()).hexdigest()[:16]

def cong_r16(path,L):
    if not path.is_file():
        return False,'Chưa có chọn khối từ r16.'
    x = doc_json(path)
    kiem(x.get('nam_cuoi_nhiet',9999)<=2024
         and x.get('dung_ket_qua_ngan_hang') is False and x.get('du_lieu_gia') is False,
         'hồ sơ chọn khối r16, không dùng kết quả ngân hàng')
    # Quy tắc 24/12, 02:42: r16 không đạt mốc báo nhầm thì vẫn in p, kèm cảnh báo, không khẳng định gì.
    kiem(type(x.get('dat')) is bool,'chon_khoi.json có khóa dat')
    # r14 dùng khối 5 năm: độ dài ngắn nhất đạt hiệu chuẩn của chính r14 trên số giả (PLAN, mục 24/12 16:25).
    if x['dat']:
        kiem(x.get('ty_le_bao_nham',{}).get(str(L),{}).get('dat') is True,f'khối {L} năm nằm trong các độ dài r16 đo là đạt')
        return True,f'r14 dùng khối {L} năm, r16 đo độ dài này là đạt mốc báo nhầm (hồi quy chính của r16 dùng khối '+str(x.get('do_dai_khoi'))+' năm).'
    return True,'r14 dùng L='+str(L)+' nhưng KHÔNG đạt mốc báo nhầm. **'+CHUA_TIN+'.**'

def so_r16(path,grid):
    if not path.is_file():
        return 'r16 chưa đối chiếu.'
    x = pd.read_csv(path)
    k = x.merge(grid,on='ma_hq',suffixes=('_r16',''),validate='one_to_one')
    if not len(k):
        return 'r16 chưa có cấu hình trùng.'
    kiem(np.allclose(k.he_so_1C_r16,k.he_so_1C,atol=1e-8,rtol=0) and
         (k.so_dong==k.so_dong_r16).all(),'đối chiếu r16')
    return f'Khớp {len(k)} dòng r16 khai báo cùng cấu hình.'

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--that',action='store_true')
    parser.add_argument('--khoi',type=int,default=5)
    a = parser.parse_args()
    L = a.khoi
    luoi()
    khoi(L)
    if not a.that:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            test(root,hieu_chuan(root/'gia',5))
            test_khoi(None,1); test_khoi(None,5)
        return
    plan = GOI/'PLAN.sha256'
    kiem(plan.exists() and plan.read_text().strip().split(' ')[0]==bam(GOI/'PLAN.md'),
         'cần PLAN.sha256 khớp sau khi trưởng nhóm duyệt')
    files = list((GOI/'code').glob('*.py'))+[GOI/'chay.sh',GOI/'PLAN.md']
    if (GOI/'BAN_GIAO.json').is_file():
        manifest = doc_json(GOI/'BAN_GIAO.json')['tep']
        kiem(all(manifest.get(str(p.relative_to(GOI)))==bam(p) for p in files),'mã gói bàn giao')
    else:
        raise ValueError('Cần BAN_GIAO.json của gói đã kiểm.')
    meta = dict(code={p.name:bam(p) for p in files},L=L,python=sys.version,
                numpy=np.__version__,scipy=scipy.__version__,pandas=pd.__version__)
    src = Path(os.getenv('R18_RA','~/Downloads/r18_ket_qua')).expanduser()
    r16 = Path(os.getenv('R16_RA','~/Downloads/r16_ket_qua')).expanduser()
    base = Path(os.getenv('R14_RA','~/Downloads/r14_ket_qua')).expanduser().resolve()
    if base==GOI or GOI in base.parents:
        raise ValueError('Đặt R14_RA ngoài gói đã băm.')
    choice = r16/'chon_khoi.json'
    gate,msg = cong_r16(choice,L)
    print(msg)
    # Các bước giả chạy trước khi đọc bất cứ biến kết quả thật nào.
    check = base/'kiem'/ma(meta)
    check.mkdir(parents=True,exist_ok=True)
    cal = hieu_chuan(check/'gia',L)
    with tempfile.TemporaryDirectory() as d:
        test(Path(d),cal if L==5 else hieu_chuan(check/'gia_5',5))
        test_khoi(None,L)
    inputs = [n for n in TEP+['N30.npz'] if (src/n).is_file()]
    initial = {n:bam(src/n) for n in inputs}
    b,maps,unit,audit = doc(src)
    meta['dau_vao'] = {n:bam(src/n) for n in TEP+['N30.npz'] if (src/n).exists()}
    kiem(initial==meta['dau_vao'],'đầu vào không đổi trong lúc đọc')
    meta['r16'] = {p.name:bam(p) for p in [choice]+[r16/(n+'.csv') for n in CHE_DO] if p.is_file()}
    meta['hieu_chuan'] = {p.name:bam(p) for p in (check/'gia').glob('lo_*.csv')}
    out = base/ma(meta)
    out.mkdir(parents=True,exist_ok=True)
    to_csv(cal.reset_index(),out/'hieu_chuan.csv')
    for mode in CHE_DO:
        target = out/mode
        grid,_,_ = chay(b,maps,unit,audit,mode,target,L,cal.loc[mode],gate)
        note = so_r16(r16/(mode+'.csv'),grid)
        kiem(all(bam(src/n)==v for n,v in initial.items()),'đầu vào ổn định cuối lần chạy')
        bao_cao(target,mode,'DỮ LIỆU THẬT',meta,msg+' '+note)
    print('Xong hai gói kết quả',out)

if __name__=='__main__':
    try:
        main()
    except (OSError,KeyError,ValueError,ImportError) as e:
        sys.exit('DỪNG r14 · '+str(e))
