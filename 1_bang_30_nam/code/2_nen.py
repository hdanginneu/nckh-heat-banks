"""2_nen.py — biến nền của từng ngân hàng, đo ở BA báo cáo cuối năm LIỀN NHAU đầu tiên dùng được kể từ một năm mốc -> nen.parquet; và tỷ trọng trung bình ba năm gần -> tre3.parquet.

Bốn bản nền, cùng một hàm: mốc 1991 (chính), mốc 1992 (chỉ để so, cho cột FS_9294), mốc 1997 (mẫu từ 2001), mốc 2006 (nửa sau 2010–2024).
Báo cáo dùng được = năm đó là ngân hàng thương mại, có đủ vay nông nghiệp, tổng dư nợ > 0, tổng tài sản > 0, tiền mặt và chứng khoán.
Ba báo cáo phải liền nhau: nền của ngân hàng có từ đầu là đúng 1991–1993. Có ô trống hay đứt năm ở giữa thì lùi tới ba năm liền nhau kế tiếp; có đếm. Không ghép 1991, 1993, 1994 thành một nền, vì khi đó nền của ngân hàng này dài hơn của ngân hàng khác.
  FS               trung bình của A / TL ở ba báo cáo (0–1)
  quy_mo_nen       trung bình của [log tài sản − trung vị log tài sản của ngân hàng cộng đồng 48 bang + DC cùng năm]
  thanh_khoan_nen  trung bình của (tiền mặt + tiền gửi tại tổ chức khác + chứng khoán) / tài sản
  von_nen          trung bình của vốn chủ sở hữu / tài sản
  A_nen            trung bình của A, nghìn USD (trọng số khi tính số độ–ngày của +1°C)
  hq_nen           hạt trụ sở ở báo cáo thứ ba (để lấy vĩ độ)
Quy tắc vào mẫu nằm ở 6_bang.py: cả ba báo cáo phải TRƯỚC năm t−1, tức nen_nam_cuoi < t−1, sớm nhất là t = nen_nam_cuoi + 2.

tre3.parquet: FS_t4_t2 của năm t = trung bình A / TL ở ba báo cáo 31/12 các năm t−4, t−3, t−2; trống khi thiếu một trong ba. Chỉ để chạy đối chứng: biến này có thể đã bị nóng của các năm trước làm đổi."""
from chung import *


def dung_duoc(d): return d[(d.tm == 1) & d.A.notna() & (d.TL > 0) & (d.ts > 0) & d.tien_ck.notna()].sort_values(["cert", "nam"])


def ba_lien(q):
    """Dòng nào của q (đã xếp theo cert, nam) là năm đầu của ba năm liền nhau."""
    g = q.groupby("cert").nam; return (g.shift(-1) == q.nam + 1) & (g.shift(-2) == q.nam + 2)


def trung_vi(d):
    """Trung vị log tài sản của ngân hàng cộng đồng 48 bang + DC, từng năm."""
    c = d[(d.tm == 1) & (d.cb == 1) & d.bang.isin(CHU48) & (d.ts > 0)]; return np.log(c.ts).groupby(c.nam).median()


def nen(d, moc, tv=None):
    """d: nh.parquet. Một dòng mỗi ngân hàng có đủ ba báo cáo liền nhau kể từ năm mốc."""
    tv = trung_vi(d) if tv is None else tv
    q = dung_duoc(d[d.nam >= moc]); dau = q[ba_lien(q)].drop_duplicates("cert").set_index("cert").nam; q = q[q.cert.isin(dau.index)]; k = q.nam - q.cert.map(dau); q = q[(k >= 0) & (k < SO_BC_NEN)]
    q = q.assign(FS=q.A / q.TL, qm=np.log(q.ts) - q.nam.map(tv), tk=q.tien_ck / q.ts, vn=q.von / q.ts); g = q.groupby("cert")
    r = pd.DataFrame(dict(FS=g.FS.mean(), quy_mo_nen=g.qm.mean(), thanh_khoan_nen=g.tk.mean(), von_nen=g.vn.agg(lambda v: v.mean(skipna=False)), A_nen=g.A.mean(), nen_nam_dau=g.nam.min(), nen_nam_cuoi=g.nam.max(), hq_nen=g.fips.last())).reset_index()
    tm_dau = d[(d.nam >= moc) & (d.tm == 1)].groupby("cert").nam.min(); return r.assign(moc=moc, phai_lui=(r.nen_nam_dau > r.cert.map(tm_dau)).astype(int))


def tre3(d):
    """cert, nam = t, FS_t4_t2."""
    q = dung_duoc(d); q = q.assign(s=q.A / q.TL); g = q.groupby("cert").s; x = q[ba_lien(q)]; tb = (q.s + g.shift(-1) + g.shift(-2)) / 3; return pd.DataFrame(dict(cert=x.cert, nam=x.nam + 4, FS_t4_t2=tb[x.index])).reset_index(drop=True)


def lam():
    d = pd.read_parquet(tam() / "nh.parquet"); M = (NEN_CHINH, NEN_SO, NEN_2001, NEN_NUA_SAU); T = pd.concat([nen(d, m) for m in M], ignore_index=True); ghi_pq(T, tam() / "nen.parquet"); ghi_pq(tre3(d), tam() / "tre3.parquet")
    D = [(m, len(x), int((x.nen_nam_dau == m).sum()), int(x.phai_lui.sum())) for m, x in T.groupby("moc")]
    ghi_csv(pd.DataFrame(D, columns=["nam_moc", "ngan_hang_co_nen", "nen_dung_ba_nam_dau", "phai_lui_vi_o_trong_hay_dut_nam"]), kiem("nen.csv"))
    for m, n, a, k in D: noi(f"  nền từ {m}: {n:,} ngân hàng; đúng {m}–{m + 2}: {a:,}; phải lùi vì ô trống hay đứt năm: {k:,}")


if __name__ == "__main__": buoc("2_nen", ["nen.parquet", "tre3.parquet", "kiem/nen.csv"], lam)
