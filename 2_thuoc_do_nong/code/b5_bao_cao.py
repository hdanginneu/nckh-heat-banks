"""Mọi bảng và mọi câu trong báo cáo sinh lại từ tệp kết quả đã lưu."""
import pandas as pd
from chung import get, sha

CAU_29 = ('**29°C là thước chính của bài trong mọi trường hợp.** Thước học từ năng suất chỉ để kiểm độ bền. '
          'Kết quả dưới đây không đổi được thước chính.')
CAU_PHAT = ('Lưới mức phạt gồm 0,000001 / 0,001 / 0,1 / 10. Mức 0,000001 được **thêm sau khi** phép tự kiểm T4 trên dữ liệu giả '
            'trượt ở lần đầu với lưới bắt đầu từ 0,001. Vì vậy lưới này không phải có sẵn từ đầu.')


def table(frame):
    def fmt(v):
        if v is None or pd.isna(v):
            return ''
        return f'{v:.7g}' if isinstance(v,float) else str(v)
    rows = [frame.columns, ['---']*len(frame.columns), *frame.itertuples(index=False,name=None)]
    return '\n'.join('| '+' | '.join(map(fmt,row))+' |' for row in rows)


def so(v):
    return f'{v:.6f}'.rstrip('0').rstrip('.').replace('.', ',')


CANH_BAO = 'p này chưa đủ tin cậy, không gọi là có ý nghĩa thống kê'


def ghi_khoi(khoi):
    lines = [f"Khối {khoi['do_dai']} năm · {khoi['nguon']}."]
    rates = khoi['ty_le_bao_nham']
    if rates:
        lines.append('Tỷ lệ báo nhầm của r16 theo độ dài khối · ' +
                     ' · '.join(f'{n} năm = ' + (f'{a:.6g} ({a:.3%})' if a == b else f'{a:.6g} tới {b:.6g} ({a:.3%} tới {b:.3%})')
                                for n, (a, b) in sorted(rates.items(), key=lambda q: int(q[0]))))
    if khoi['dat'] is not True:
        lines.append('**' + CANH_BAO + '.**')
    return lines


def mo_bai(frame, khoi):
    """Câu đọc bảng năng suất. 1995–2024 đọc theo p tráo khối; khoảng không xếp khối được thì chỉ mô tả."""
    ra = []
    for r in frame.query('mua==1').itertuples():
        dau = f'{r.cay} · {r.tu}–2024 · {r.nhom} · '
        chieu = 'âm' if r.beta<0 else ('dương' if r.beta>0 else 'bằng 0')
        if pd.isna(r.p_khoi):
            ra.append(dau+f'hệ số {chieu}, không có p tráo khối. p tráo từng năm {so(r.p_tung_nam)} chỉ để tham khảo.')
            continue
        ket = f'hệ số {chieu}'
        if khoi['dat'] is True:
            ket = f'liên hệ {chieu}' if r.p_khoi<=.05 and r.beta != 0 else 'chưa rõ'
        ra.append(dau+f'{ket}, p tráo khối {so(r.p_khoi)} ({r.so_cach} cách xếp'
                  +(', đếm đủ' if r.dem_du else ', rút ngẫu nhiên')+f'), p tráo từng năm {so(r.p_tung_nam)}.')
        if khoi['dat'] is True and (r.p_khoi<=.05) != (r.p_tung_nam<=.05):
            ra.append(f'**Hai cách tráo cho kết luận khác nhau ở mức 5%** ({r.cay}, {r.tu}–2024, {r.nhom}). Đọc theo p tráo khối.')
    return ra


def report(out, short, hoc=None):
    """out: thư mục chuan. hoc: thư mục có thước đã khoá (chuan hoặc noaa)."""
    hoc = hoc or out
    meta = get(out/'lan_chay.json')
    khoi = meta['khoi']
    lines = ['# R12 · '+('Nóng và năng suất' if short else 'Đối chiếu thước đo nhiệt'),
             'Dữ liệu do người chạy cung cấp · '+meta['time'],
             'SHA-256 mã và kế hoạch '+meta['code'], CAU_29, CAU_PHAT,
             'Theo phạm vi nguồn của nhóm, bảo hiểm và tiền bán chỉ có tới 2022. Không điền năm thiếu.',
             '## Kiểm rò rỉ dữ liệu',
             table(pd.read_csv(out/('kiem_ro_ri_ngan.csv' if short else 'kiem_ro_ri.csv'))),
             '## Mở bài · Hệ số log năng suất theo nhiệt 29°C',
             'Mưa 1 có kiểm soát mưa. Vùng là region, bang là state.',
             *ghi_khoi(khoi),
             'Trong 1995–2024, p_khoi tráo các khối năm liền nhau. Chỉ dùng để kết luận khi r16 xác nhận đạt. '
             'Đếm đủ tới 5.040 cách. Nhiệt và mưa đi cùng nhau khi tráo. '
             'p_tung_nam tráo từng năm để so sánh. p_cu cấm năm đứng yên, chỉ để đối chiếu. '
             'Giai đoạn 1981–2024 chỉ mô tả. Các phép tráo giả định những khối hoặc năm có thể đổi chỗ cho nhau.']
    frame = pd.read_csv(out/'T7_nang_suat.csv')
    lines.append(table(frame))
    lines += mo_bai(frame, khoi)
    if not short:
        kc = get(out/'ket_cuc.json')
        co = kc['hoc_tu'] is not None
        lines += ['## Cổng hiệu chuẩn · năng suất là DỮ LIỆU GIẢ của lần chạy này',
                  'Số hạt, bang, ô có số, nhiệt và mưa lấy từ các năm học. Dòng "đo được" dùng mức nhiễu và độ mạnh tín hiệu '
                  'đo từ năng suất các năm học, và là dòng duy nhất quyết định. Các dòng "quét" cho thấy kết quả đổi ra sao khi nhiễu và tín hiệu khác đi. '
                  'Tiêu chuẩn: báo nhầm không quá 5% khi sự thật là 29°C, tìm ra ít nhất 80% ở mỗi trường hợp 33°C và 29°C tháng 7–8.',
                  table(pd.read_csv(out/'hieu_chuan.csv')), 'Kết cục: '+kc['ly_do']+'.']
        if not co:
            lines += ['Kết luận của cổng · **không đủ dữ liệu để kiểm lại ngưỡng.** Không khoá thước nào, không chấm, không xuất thuoc_tu_hoc.parquet. '
                      'Bài vẫn dùng 29°C.']
        else:
            df = pd.concat([pd.read_csv(hoc/p) for p in ['cham.csv','doi_chieu.csv']])
            cuoi = df[df.dich.isin(['rma','bea'])].groupby('dich').den.max()
            lines += ['## Đối chiếu với thước đã khóa',
                      'Chênh lệch bằng R² riêng phần của thước học trừ R² của 29°C. '
                      'Hai cột beta tính trên thang nhiệt gốc riêng của mỗi thước. So sánh độ lớn dùng R².',
                      f"Bồi thường bảo hiểm (rma) chỉ có tới {cuoi['rma']}, tiền bán nông sản (bea) chỉ có tới {cuoi['bea']}. "
                      'Hai đích này được chấm trên ít năm hơn năng suất (1995–2024), nên không so thẳng độ lớn với năng suất. Năm thiếu để trống, không điền.',
                      'BEA phân bổ số cấp bang xuống hạt. Bồi thường là tỷ lệ trên giá trị bảo hiểm.', table(df)]
            for r in df.itertuples():
                sign = 'dương' if r.duoi_90>0 else ('âm' if r.tren_90<0 else 'có khoảng 90% chứa 0')
                lines.append(f'{r.dich} · {r.nhom} · chênh lệch {sign}.')
            for key in ['region','state']:
                part = df[df.nhom==key].set_index('dich')
                if part.loc['ngo','chenh']*part.loc['dau','chenh']<0:
                    lines.append('Chiều chênh giữa hai cây khác nhau khi so theo '+key+'.')
                if part.loc['hai_cay','chenh']*part.loc['bea','chenh']<0:
                    lines.append('Chiều chênh của năng suất và tiền bán khác nhau khi so theo '+key+'.')
            model = get(hoc/'trong_so.json')
            lines += [f"Năm học {model['years'][0]}–1994, nguồn nhiệt {kc['nguon_nhiet']}. Dạng {model['form']}, phạt {model['penalty']}.",
                      'Mã trọng số '+sha(hoc/'trong_so.json'),
                      'Mức tăng trung bình khi thêm 1°C theo thứ tự học và chuẩn '+str(get(hoc/'don_vi.json'))]
    if not short and (out/'hat_1951_1994.json').exists():
        lines += ['## Nguồn dự phòng NOAA',
                  'Đếm NASS cho 1951–1994. Chỉ giới hạn theo danh sách hạt NOAA khi có bảng mã và tệp tháng 4/1951.',
                  str(get(out/'hat_1951_1994.json')),
                  'Xem hat_1951_1994.csv và hat_1951_1994_theo_bang.csv. Dấu vết nguồn lưu trong nguon_noaa_*.json.']
    lines += ['## Connecticut bị loại · số hạt và số dòng',str(get(out/'ct.json')),
              '## Dấu vết tệp đầu vào', 'Chi tiết từng nguồn trong lan_chay.json.',
              '\n'.join('- '+v['ten']+' · '+(v['sha256'] or str(v['bytes'])+' bytes, mtime_ns '+str(v['mtime_ns']))
                        for v in meta['files'].values())]
    return '\n\n'.join(lines)+'\n'
