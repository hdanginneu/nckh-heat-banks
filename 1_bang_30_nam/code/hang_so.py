"""hang_so.py — hai loại hằng số của r18, viết thành hàm riêng để bước 6 dùng và bước 7 kiểm lại bằng cách đổi số của các năm sau.

A. Hằng số thời tiết: chỉ dùng năm 1981–1994 (NAM_HS). Hàm tự chọn năm theo nhãn năm đưa vào, nên thay mọi số từ 1995 trở đi bằng số bất kỳ thì kết quả không đổi.
B. "Nhóm gốc" của một bản nền (mốc M, năm nóng đầu tiên M + 4): các ngân hàng đủ mọi điều kiện vào mẫu ở năm M + 4, xét bằng thông tin có tới năm M + 3, và có nền đúng ba năm M…M + 2.
   Với bản chính M = 1991: thông tin tới 31/12/1994, nền 1991–1993. Trung bình và độ lệch chuẩn của biến nền, và số độ–ngày của +1°C, tính trên nhóm này rồi áp nguyên cho mọi ngân hàng vào sau."""
import scipy.sparse as sp
from chung import *

COT_Z = (("z_quy_mo", "quy_mo_nen"), ("z_thanh_khoan", "thanh_khoan_nen"), ("z_vi_do", "vi_do"), ("z_von", "von_nen"))


def hat(G, N30, P, nam):
    """Mức thường và độ lệch chuẩn của từng hạt trong 1981–1994. G: độ–ngày; N30: số ngày; P: mưa tháng 4–9, mm; mảng hạt × năm."""
    s = np.isin(nam, list(NAM_HS)); tb, sd = (lambda x: x[:, s].mean(1)), (lambda x: x[:, s].std(1, ddof=1)); return pd.DataFrame(dict(G_tb=tb(G), G_sd=sd(G), N30_tb=tb(N30), mua_tb_mm=tb(P), mua_sd_mm=sd(P)))


def phan_vi(x, w, q):
    """Phân vị có trọng số: giá trị nhỏ nhất mà tổng trọng số từ dưới lên đạt q."""
    o = np.argsort(x, kind="stable"); c = np.cumsum(w[o]); return float(x[o][np.searchsorted(c, q * c[-1] * (1 - 1e-12))])


def don_vi(K, W, A):
    """Ý nghĩa của +1°C. K: khi_hau.npz (G, N30, dG, dN30, nam); W: trọng số tiền gửi 30/6/1994 của nhóm gốc; A: vay nông nghiệp nền của họ.
    Trung bình trên ngân hàng × năm 1981–1994, nặng theo A: hạt nào, năm nào cũng chỉ lấy tới 1994."""
    s = np.isin(K["nam"], list(NAM_HS)); nam = [int(y) for y in K["nam"][s]]; a = A / A.sum(); R = {}
    for ten, d, x in (("do_ngay", "dG", "G"), ("ngay_gt30", "dN30", "N30")):
        U = W @ K[d][:, s]; tn = a @ U; X = K[x][:, s]; L = W @ (X - X.mean(1, keepdims=True)); u = float(tn.mean())
        R[ten] = dict(u=u, moi_ngan_hang_nhu_nhau=float(U.mean()), moi_hat_nhu_nhau=float(K[d][:, s].mean()), nam_thap_nhat=float(tn.min()), nam_cao_nhat=float(tn.max()), p90=phan_vi(L.ravel(), np.repeat(a, len(nam)), .9))
    return R, nam


def chuan(X, u):
    """{biến: (trung bình, độ lệch chuẩn)} trên các dòng u của bảng X, mỗi ngân hàng một dòng."""
    return {v: (float(X.loc[u, v].mean()), float(X.loc[u, v].std(ddof=1))) for _, v in COT_Z}


def ap(X, hs):
    for z, v in COT_Z: X[z] = (X[v] - hs[v][0]) / hs[v][1]


def xet_t1(d, nen, W0, co_hat, nam):
    """Ngân hàng nào đủ điều kiện vào mẫu ở năm t, CHỈ xét bằng thông tin tới 31/12 năm t−1. Viết riêng, không dùng lại code của bước 6, để hai bản soát nhau.
    d: nh.parquet; nen: các dòng của một mốc trong nen.parquet, có cột vi_do; W0: dia_ban.parquet; co_hat: tập mã hạt có nhiệt và mưa. Trả bảng cert, year."""
    b = d[d.nam.isin([y - 1 for y in nam])]; b = b[(b.tm == 1) & (b.cb == 1) & b.bang.isin(CHU48) & (b.bang != "CT") & (b.fips_goc.str[:2] != "09") & b.A.notna() & (b.TL > 0)][["cert", "nam"]]
    b = b.merge(nen.loc[nen.vi_do.notna(), ["cert", "nen_nam_cuoi"]], on="cert"); b = b[b.nen_nam_cuoi < b.nam]                       # nam ở đây là t−1
    g = W0[W0.tien > 0].assign(ct=lambda x: x.fips_goc.str[:2] == "09", co=lambda x: x.fips.isin(co_hat)).groupby(["cert", "nam_sod"]).agg(ct=("ct", "any"), co=("co", "any")).reset_index(); g = g[g.co & ~g.ct]
    b = b.merge(g[["cert", "nam_sod"]], left_on=["cert", "nam"], right_on=["cert", "nam_sod"]); return b.assign(year=b.nam + 1)[["cert", "year"]].sort_values(["cert", "year"], ignore_index=True)


def nhom_goc(d, nen, W0, co_hat, moc):
    """Danh sách cert của nhóm gốc."""
    x = xet_t1(d, nen, W0, co_hat, [moc + SO_BC_NEN + 1]); return np.array(sorted(set(x.cert) & set(nen.cert[nen.nen_nam_dau == moc])), dtype="int64")


def trong_so(W0, cert, nam_sod, ds_hat):
    """Ma trận ngân hàng × hạt từ tiền gửi 30/6 của một năm, tổng mỗi dòng bằng 1."""
    m = W0[(W0.nam_sod == nam_sod) & W0.cert.isin(cert) & W0.fips.isin(ds_hat)]; i = pd.Series(np.arange(len(cert)), index=cert).reindex(m.cert).to_numpy(); j = pd.Series(np.arange(len(ds_hat)), index=ds_hat).reindex(m.fips).to_numpy()
    W = sp.csr_matrix((m.tien.to_numpy(float), (i, j)), shape=(len(cert), len(ds_hat))); t = np.asarray(W.sum(1)).ravel(); return sp.diags(1 / np.where(t > 0, t, np.nan)) @ W
