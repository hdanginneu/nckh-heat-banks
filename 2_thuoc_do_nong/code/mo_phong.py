"""Cổng mô phỏng: với đúng số hạt, đúng thời tiết của các năm học, thước 33°C có lộ ra không.

Chỉ năng suất là giả. Khung hạt, ô có số, nhiệt và mưa đều tới 1994. Ba mươi mùa hè chấm được rút
có hoàn lại từ các mùa hè học, nên cổng không đọc gì từ 1995.
y = −(tác hại của nóng) + nhiễu. Phần hạt, phần vùng × năm và mưa bị trừ hết ở bước học và bước chấm
nên không cần cài vào.
"""
import hashlib
import time
import numpy as np
import pandas as pd
from scipy.optimize import nnls
from chung import SEED, A, CROPS, check, days, get, khu, put
from b1_hoc import DIFF, GRID, SHAPES
from b2_cham import khoang
from khung import can, km

_T = A.reshape(6, 8)
_33 = np.roll(_T, 2, axis=1)
_HE = np.array([0, 0, 0, 1, 1, 0])[:, None]
DANG = {'29': A, '33': _33.ravel(), 'thang': (_T*_HE).ravel()}
CASES = list(DANG)
LUOT = 100
# Lưới quét, đơn vị log năng suất. Tín hiệu là độ lệch chuẩn của phần tác hại CÒN LẠI sau khi trừ
# hạt, vùng × năm và mưa. Nhiễu là độ lệch chuẩn của mọi phần nhiễu trừ phần chung vùng × năm.
NHIEU = [.05, .10, .15, .25]
TIN_HIEU = [.01, .02, .04, .08]
# Dùng khi chỉ có khung giả. Khi chạy thật mọi số ở đây được thay bằng số đo từ năng suất tới 1994.
CAU_TRUC_NHIEU = dict(bang=.25, gan=.35, rieng=.40, tam=300, quan_tinh=.3, chung_cay=.4)
O_GAN = [0, 100, 250, 500, 1000]
LUOI_TAM = [100, 200, 400, 800]
LUOI_QT = [0., .2, .4, .6]


# ---------------------------------------------------------------- nhiễu giả
def nhan_qt(z, q):
    z = np.array(z)
    for j in range(1, z.shape[-1]):
        z[..., j] = q*z[..., j-1] + np.sqrt(1-q*q)*z[..., j]
    return z


def nhieu_gia(k, ct, L, m, rng, vung=.3):
    """Nhiễu độ lệch chuẩn 1 cho hai cây, hạt × m năm liền. ct[cây] là cấu trúc nhiễu của cây đó."""
    n = len(k['fips'])
    st = np.unique(k['state'], return_inverse=True)[1]
    rg = np.unique(k['region'], return_inverse=True)[1]
    ra = {}
    goc = None
    for c in [None, *CROPS]:
        z = [rng.normal(size=(st.max()+1, m)), rng.standard_normal((n, m)), rng.normal(size=(n, m)),
             rng.normal(size=(rg.max()+1, m))]
        if c is None:
            goc = z
            continue
        s = ct[c]
        a = s['chung_cay']
        b, g, r, v = [nhan_qt(np.sqrt(a)*x + np.sqrt(1-a)*y, s['quan_tinh']) for x, y in zip(goc, z)]
        ra[c] = (np.sqrt(s['bang'])*b[st] + np.sqrt(s['gan'])*(L @ g) + np.sqrt(s['rieng'])*r + vung*v[rg])
    return ra


# ---------------------------------------------------------------- đo nhiễu và tín hiệu, chỉ các năm học
def _o_cap(k):
    """Các nhóm cặp hạt: cùng bang và khác bang, theo khoảng cách."""
    D = km(k['lat'], k['lon'])
    np.fill_diagonal(D, np.inf)
    cung = k['state'][:, None] == k['state']
    return [((D >= a) & (D < b) & q).astype(np.float32)
            for q in (cung, ~cung) for a, b in zip(O_GAN[:-1], O_GAN[1:])]


def _dac_trung(U, co, cap):
    """U: hạt × năm × cột, 0 ở ô không có số. Trung bình tích của các cặp, chia theo loại cặp."""
    n, T, m = U.shape
    V, C = U.astype(np.float32).reshape(n, -1), co.astype(np.float32)
    s = [(U**2).sum((0, 1))/co.sum()]
    for tre in (1, 2):
        s.append((U[:, tre:]*U[:, :-tre]).sum((0, 1))/max(1, (co[:, tre:] & co[:, :-tre]).sum()))
    for B in cap:
        so = float(((B @ C)*C).sum())
        s.append(((B @ V)*V).reshape(n, T, m).sum((0, 1))/so if so > 2000 else np.zeros(m))
    return np.array(s)


def do_muc(k, y, luot=6):
    """Mức nhiễu, cấu trúc nhiễu và độ mạnh tín hiệu từ năng suất các năm học.

    Phần dư lấy sau khi trừ hạt, vùng × năm, mưa và cả 48 cột nhiệt. Phép trừ này làm méo phương sai
    và tương quan, nên từng loại nhiễu giả cũng được đưa qua đúng phép trừ đó rồi mới so.
    """
    check(k['year'].max() <= 1994, 'Đo mức nhiễu sau 1994')
    T = len(k['year'])
    base = k['rain'].mean(1)
    cap = _o_cap(k)
    D = km(k['lat'], k['lon'])
    st = np.unique(k['state'], return_inverse=True)[1]
    rng = np.random.default_rng([SEED, 5])
    zs, zg, zr = rng.normal(size=(st.max()+1, luot, T)), rng.standard_normal((len(D), luot*T)), rng.normal(size=(len(D), luot, T))
    F = {L: (can(D, L) @ zg).reshape(len(D), luot, T) for L in LUOI_TAM}
    ket, du, mat = {}, {}, {}
    for c in CROPS:
        co = k['co'][c] & (k['co'][c].sum(1) >= T/2)[:, None]
        check(np.array_equal(np.isfinite(y[c]), k['co'][c]), 'Khung không khớp năng suất '+c)
        i, t, project = khu(k, co, k['region'], base)
        co = np.zeros_like(co)
        co[i, t] = True
        a = project(np.column_stack((y[c][i, t], k['X'][i, t])))
        v, x = a[:, 0], a[:, 1:]
        q = np.linalg.svd(x, full_matrices=False)
        q = q[0][:, q[1] > q[1][0]*1e-9]

        def bang(w):
            U = np.zeros((*co.shape, w.shape[1]))
            U[i, t] = w - q @ (q.T @ w)
            return U
        tin = {}
        for ten, h in DANG.items():
            u = x @ h
            b = float(u @ v/(u @ u))
            tin[ten] = dict(do_doc=b, tin_hieu=max(0., -b)*float(np.sqrt(np.mean(u*u))))
        du[c] = bang(v[:, None])
        goc = _dac_trung(du[c], co, cap)[:, 0]
        for qt in LUOI_QT:
            def mot(z):
                return _dac_trung(bang(project(nhan_qt(z, qt)[i, :, t])), co, cap).mean(1)
            s, r = mot(zs[st]), mot(zr)
            for L in LUOI_TAM:
                M = np.column_stack((s, mot(F[L]), r))
                th, lech = nnls(M/goc[0], goc/goc[0])
                mat[c, L, qt] = (lech**2, th)
        ket[c] = dict(so_dong=len(i), so_hat=len(np.unique(i)), tin=tin)
    L, qt = min(((L, q) for L in LUOI_TAM for q in LUOI_QT), key=lambda o: sum(mat[(c, *o)][0] for c in CROPS))
    hai = (du['ngo'][..., 0] != 0) & (du['dau'][..., 0] != 0)
    chung = float(np.clip(np.corrcoef(du['ngo'][hai][:, 0], du['dau'][hai][:, 0])[0, 1], 0, .99))
    for c in CROPS:
        th = mat[c, L, qt][1]
        check(th.sum() > 0, 'Không đo được nhiễu '+c)
        p = (th/th.sum()).tolist()
        ket[c].update(nhieu=float(np.sqrt(th.sum())), lech_khop=float(mat[c, L, qt][0]),
                      cau_truc=dict(bang=p[0], gan=p[1], rieng=p[2], tam=L, quan_tinh=qt, chung_cay=chung))
    return ket


# ---------------------------------------------------------------- học và chấm nhanh, cùng phép tính với b1_hoc và b2_cham
class Cong:
    """Phần chỉ phụ thuộc thời tiết được tính một lần. tu_kiem.py so từng số với b1_hoc.train và b2_cham.pair."""

    def __init__(self, k):
        check(k['year'].max() <= 1994, 'Cổng có năm sau 1994')
        self.k, T = k, len(k['year'])
        self.nam = k['year']
        khoi = [(np.isin(self.nam, [s, s+1]), (self.nam < s-1) | (self.nam > s+2)) for s in self.nam[::2]]
        self.hoc = [self._hoc(tr, va) for va, tr in khoi]
        self.cuoi = self._hoc(np.ones(T, bool), None)
        self.base = k['rain'][:, k['base']].mean(1)

    def _khu(self, c, cols, ok, base):
        return khu(self.k, self.k['co'][c] & ok[:, None] & cols[None, :], self.k['region'], base)

    def _hoc(self, tr, va):
        base = self.k['rain'][:, tr].mean(1)
        x, r = [], dict(cham=[], ok={}, rows=[], sd={})
        for c in CROPS:
            ok = self.k['co'][c][:, tr].sum(1) >= tr.sum()/2
            r['ok'][c] = ok
            i, t, f = self._khu(c, tr, ok, base)
            u = f(self.k['X'][i, t])
            r['sd'][c] = {h: float(np.sqrt(np.mean((u @ a)**2))) for h, a in DANG.items()}
            x.append(u/np.sqrt(len(i)))
            r['rows'].append((i, t, f))
            if va is not None:
                i, t, f = self._khu(c, va, ok, base)
                u = f(self.k['X'][i, t])
                r['cham'].append((i, t, f, u, u.T @ u))
        Q, R = np.linalg.qr(np.vstack(x))
        cat = np.cumsum([0]+[len(v) for v in x])
        r['Q'] = [Q[a:b] for a, b in zip(cat[:-1], cat[1:])]
        r['B'] = [q.T @ v for q, v in zip(r['Q'], x)]
        thang = np.sum(R*R)/48
        r['giai'] = []
        for form, p in GRID:
            M = SHAPES[form]
            q, z = np.linalg.qr(np.vstack((R, np.sqrt(p*thang)*DIFF)) @ M)
            r['giai'].append((M, q[:48].T, z))
        return r

    @staticmethod
    def _b(r, j, dich):
        M, q, z = r['giai'][j]
        return M @ nnls(z, q @ dich, maxiter=2000)[0]

    def nhin(self, e):
        """Tích của nhiễu e (một cột cho mỗi cây) với mọi khối. Tính một lần, dùng cho mọi ô."""
        ra = []
        for r in [*self.hoc, self.cuoi]:
            q = [Q.T @ f(e[c][i, t][:, None])[:, 0]/np.sqrt(len(i)) for c, Q, (i, t, f) in zip(CROPS, r['Q'], r['rows'])]
            v = []
            for c, (i, t, f, u, _) in zip(CROPS, r['cham']):
                w = f(e[c][i, t][:, None])[:, 0]
                v.append((u.T @ w, w @ w))
            ra.append((q, v))
        return ra

    def hoc_nhanh(self, tich, h, beta, nhieu):
        """Trả hệ số học được khi y = −beta·H_h + nhieu·e. beta, nhieu riêng cho từng cây."""
        a = DANG[h] if isinstance(h, str) else h
        mat = []
        for r, (q, v) in zip(self.hoc, tich):
            dich = sum(b*(B @ a) - s*w for b, s, B, w in zip(beta, nhieu, r['B'], q))
            loi = []
            for j in range(len(GRID)):
                w = self._b(r, j, dich)
                loi.append(np.mean([((w-b*a) @ G @ (w-b*a) + 2*s*(w-b*a) @ ue + s*s*ee)/len(i)
                                    for b, s, (i, _, _, _, G), (ue, ee) in zip(beta, nhieu, r['cham'], v)]))
            mat.append(loi)
        j = int(np.argmin(np.mean(mat, axis=0)))
        r, (q, _) = self.cuoi, tich[-1]
        dich = sum(b*(B @ a) - s*w for b, s, B, w in zip(beta, nhieu, r['B'], q))
        return self._b(r, j, dich), j

    def cham(self, rut, e):
        """Ma trận tích theo từng năm chấm của (nhiễu, 48 cột nhiệt), sau khi trừ như b2_cham."""
        ra = []
        k = self.k
        for c in CROPS:
            co = k['co'][c][:, rut] & self.cuoi['ok'][c][:, None]
            i, t, f = khu(dict(rain=k['rain'][:, rut]), co, k['region'], self.base)
            z = f(np.column_stack((e[c][i, t], k['X'][i, rut[t]])))
            check(len(np.unique(t)) == 30, 'Cổng thiếu mùa hè chấm')
            ra.append(np.stack([z[t == s].T @ z[t == s] for s in range(30)]))
        return ra

    def trung(self, S, b, h, beta, nhieu):
        """Đúng tiêu chí của PLAN.md: cận dưới khoảng 90% lớn hơn 0 và hệ số thước học âm ở cả hai cây."""
        if not np.sum(b) > 0:          # b1_hoc.train dừng ở đây: không học được thước nào
            return False, float('nan')
        a = DANG[h] if isinstance(h, str) else h
        r2, am = [], True
        for s, bt, ng in zip(S, beta, nhieu):
            y = np.r_[ng, -bt*a]
            H = np.vstack((np.r_[0, A], np.r_[0, b])).T
            Sy = s @ y
            xy, xx, yy = Sy @ H, np.einsum('ja,tjk,ka->ta', H, s, H), Sy @ y
            r, bh = khoang(xy, xx, yy)
            r2.append(r)
            am &= bh[1] < 0
        r = (r2[0]+r2[1])/2
        d = r[1]-r[0]
        return bool(am and np.quantile(d[1:], .05) > 0), float(d[0])


def o_quet(cuoi, muc=None):
    """Danh sách ô: lưới quét, cộng ô đo được. Ô đo được dùng đúng độ dốc và nhiễu của từng cây."""
    o = {f'{h}|{s}|{t}': (h, [t/cuoi['sd'][c][h] for c in CROPS], [s, s]) for h in CASES for s in NHIEU for t in TIN_HIEU}
    if muc is not None:
        for h in CASES:
            o[f'{h}|do_duoc'] = (h, [max(0., -muc[c]['tin'][h]['do_doc']) for c in CROPS], [muc[c]['nhieu'] for c in CROPS])
    return o


def gate(k, out, muc=None, luot=LUOT, quet=True, dau=100):
    """Chạy mọi ô trên cùng một chuỗi nhiễu mỗi lượt. Lưu từng lượt để chạy tiếp được."""
    first = int(k['year'][0])
    ct = {c: (muc[c]['cau_truc'] if muc else CAU_TRUC_NHIEU) for c in CROPS}
    L = can(km(k['lat'], k['lon']), ct['ngo']['tam'])
    may = Cong(k)
    o = {n: v for n, v in o_quet(may.cuoi, muc).items() if quet or n.endswith('do_duoc')}
    path = out/f'mo_phong_{first}.json'
    h = hashlib.sha256()
    for x in [k[t] for t in ('fips','year','state','region','lat','lon','base','rain','X')] + [k['co'][c] for c in CROPS]:
        h.update(np.ascontiguousarray(x).tobytes())
    dau_vet = dict(muc=muc, so_hat=len(k['fips']), o=sorted(o), luot=luot, dau=dau, khung=h.hexdigest())
    ghi = get(path) if path.exists() else dict(dau_vet=dau_vet, trung=[])
    check(ghi['dau_vet'] == dau_vet, 'Cổng đang dở dùng cấu hình khác. Dùng thư mục kết quả khác')
    check(len(ghi['trung']) <= luot and all(set(r)==set(o) and all(v in (0,1) for v in r.values())
          for r in ghi['trung']), 'Thiếu ô hoặc sai giá trị ở lượt đã lưu')
    then = time.monotonic()
    for j in range(len(ghi['trung']), luot):
        rng = np.random.default_rng([SEED, first, dau+j])
        T = len(k['year'])
        e = nhieu_gia(k, ct, L, T+30, rng)
        tich = may.nhin(e)
        S = may.cham(rng.integers(0, T, 30), {c: v[:, T:] for c, v in e.items()})
        ghi['trung'].append({n: int(may.trung(S, may.hoc_nhanh(tich, *v)[0], *v)[0]) for n, v in o.items()})
        put(path, ghi)
        if j % 20 == 19:
            print(f'DỮ LIỆU GIẢ · cổng {first} · lượt {j+1}/{luot} · {time.monotonic()-then:.0f} giây', flush=True)
    f = pd.DataFrame(ghi['trung'])
    rows = []
    for n, (h, beta, ng) in o.items():
        p = float(f[n].mean())
        rows.append(dict(tu=first, o='đo được' if n.endswith('do_duoc') else 'quét', su_that=h,
                         nhieu_ngo=ng[0], nhieu_dau=ng[1],
                         tin_hieu_ngo=beta[0]*may.cuoi['sd']['ngo'][h], tin_hieu_dau=beta[1]*may.cuoi['sd']['dau'][h],
                         so_luot=luot, so_lan=int(f[n].sum()), ty_le=p, mcse=np.sqrt(p*(1-p)/luot)))
    return pd.DataFrame(rows)


def xet(bang, chon=None):
    """Tiêu chuẩn của PLAN.md, không nới: báo nhầm ≤ 5%, tìm ra ≥ 80% ở cả hai trường hợp."""
    b = bang[bang.o == 'đo được'] if chon is None else chon
    p = b.set_index('su_that').ty_le
    check(sorted(p.index) == sorted(CASES), 'Ô xét cổng phải có đúng ba trường hợp')
    check(p.between(0,1).all(), 'Tỷ lệ cổng ngoài miền hợp lệ')
    return bool(p['29'] <= .05 and p['33'] >= .8 and p['thang'] >= .8), p.to_dict()


# ---------------------------------------------------------------- bộ giả nhỏ đủ mọi cột, cho T1–T7
def fake(first, j, case, noise=.05):
    rng = np.random.default_rng([SEED, first, j])
    years = np.arange(first, 2025)
    n, m = 40, len(years)
    i = np.arange(n)
    base = (years >= 1981) & (years <= 1994)
    summer = np.sin(np.linspace(-.65, 3.55, 183))
    temp = (26 + i[:, None, None]/7 + 4*summer + rng.normal(size=(1, m, 1))
            + rng.normal(0, 2.2, (n, m, 6)).repeat([30,61-30,30,31,31,30], axis=2)
            + rng.normal(0, 3, (n,m,183)))
    rain = 600 - 24*(temp.mean(2)-30) + rng.normal(0, 100, (n,m))
    x = days(temp)
    truth = {**DANG, 'joint': (_33*_HE).ravel()}[case]
    signal = x @ truth
    signal *= .1 / signal[:, years < 1995].std()
    d = dict(year=years, fips=np.array([f'{a//10+1:02}{a+1:03}' for a in i]),
             X=x, base=base, rain=rain, rise=days(temp[:,base]+1)-x[:,base],
             state=i//10, region=i//20)
    trend = .01*(years-first)
    for k in ['ngo','dau','bea','rma']:
        y = (4 + trend + rng.normal(0, .2, (n,1)) + .0001*rain
             - signal + rng.normal(0, noise, (n,m)))
        d[k] = y if k != 'rma' else 6-y
    return d
