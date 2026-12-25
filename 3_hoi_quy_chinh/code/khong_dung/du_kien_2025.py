"""Khoảng dự kiến cho mùa hè 2025, KHOÁ TRƯỚC khi mở thay đổi tỷ trọng cho vay năm 2025. Bước này không đọc số dư nợ nào của cuối năm 2025.
Với từng mùa hè t của mẫu C: hồi quy cắt ngang trong năm đó, kết quả trên FarmShare, ba biến nền còn lại, ngô–đậu tương (và nhân FarmShare), mưa, hiệu ứng vùng. Độ dốc theo FS10 đọc ở cùng điểm ngô–đậu tương như mô hình chính.
  m_t = độ dốc của phần do nhiệt (hệ số 30 năm × nhiệt năm t); d_t = độ dốc của phần còn lại (ΔSHR đã cắt đuôi − phần do nhiệt). m_t + d_t = độ dốc thật của năm t.
Khoảng dự kiến của độ dốc năm 2025 = m_2025 + [d nhỏ nhất; d lớn nhất] của 30 mùa hè. Nếu các năm thay thế được cho nhau thì một năm mới rơi vào khoảng này với xác suất 29/31, khoảng 94%.
m_2025 dùng nhiệt và mưa năm 2025, các ngân hàng có dòng năm 2024 trong mẫu, trọng số chi nhánh 30/6/2023 (bảng chi nhánh 30/6/2024 chưa có khi viết gói này)."""
from chung import *

BUOC_TRUOC = ["chon_khoi_chuan_bi", "chon_khoi", "rung_gia", "ro_ri", "b1_cong", "phep1", "phep6", "phep7", "phep8", "phep9", "phep4", "phep3", "phep5", "phep2", "doi_chung", "rung_that", "viec_nho", "xuat_r14"]


def do_doc(s, V, chuan, R=None):
    """Độ dốc theo FS10 của các cột V trong một năm. s: các dòng; R: mưa (n × 2)."""
    C = ((s.C - chuan["C_tb"]) / chuan["C_sd"]).to_numpy(); f = s.FS10.to_numpy(float); X = np.column_stack([f, C * f, C, s[LIN[1:]].to_numpy(float), s[RAIN].to_numpy(float) if R is None else R, pd.get_dummies(s.division).to_numpy(float)]); b = np.linalg.lstsq(X, V, rcond=None)[0]; return b[0] + chuan["C_doc"] * b[1]


def phan_nhiet(s, h, b, chuan):
    """Phần kết quả do nhiệt theo mô hình chính: h × (các biến nhân) × hệ số."""
    C = ((s.C - chuan["C_tb"]) / chuan["C_sd"]).to_numpy(); L = [s[m].to_numpy(float) for m in LIN]; return (h[:, None] * np.column_stack([*L, np.ones(len(s)), C * L[0], C])) @ b


def nam_2025(M):
    """Các dòng dùng cho 2025: ngân hàng có dòng 2024 trong mẫu C, còn là ngân hàng thương mại cộng đồng cuối 2024. Trả về dòng, nhiệt và mưa năm 2025."""
    i = dong(M, cay=True, years=[2024]); s = M.B.loc[i]
    if MUC_NAM.exists(): m = pd.read_parquet(MUC_NAM, columns=["cert", "year", "cb", "thuong_mai"]); m = m[(m.year == 2024) & (m.cb == 1) & (m.thuong_mai.astype(float) == 1)]; s = s[s.idrssd.isin(pd.to_numeric(m.cert).astype("int64").astype(str))]
    W = M.W[s.index.to_numpy()]; G = np.nan_to_num(M.G); h = np.asarray(W @ (G[:, 44] - G[:, np.array(NAM_HS) - 1981].mean(1))) / M.sd; z = np.nan_to_num(M.mua)[:, 44]; return s, h, np.column_stack([W @ z, W @ z ** 2])


def main():
    b_ = Buoc("du_kien_2025"); thieu = [t for t in BUOC_TRUOC if not da_xong(t)]
    if thieu: sys.exit(f"DỪNG: chỉ khoá khoảng dự kiến khi mọi bảng đã có. Còn thiếu: {thieu}")
    M = nap(); T = TK(M, dong(M, cay=True), "gon"); b = T.chay([IDENT], day_du=True)[2][0][:, 0]; h = T.ham_nhiet()(IDENT); s = T.s; pn = phan_nhiet(s, h, b, T.chuan); y = T.Y[:, 0]; R = []
    for t in NAM: k = (s.year == t).to_numpy(); d, m = do_doc(s[k], np.column_stack([y[k] - pn[k], pn[k]]), T.chuan); R.append(dict(nam=t, do_doc_that=d + m, do_nhiet=m, phan_con_lai=d, so_NH=int(k.sum())))
    d = pd.DataFrame(R).phan_con_lai; s25, h25, r25 = nam_2025(M); m25 = float(do_doc(s25, phan_nhiet(s25, h25, b, T.chuan)[:, None], T.chuan, r25)[0]); b_.ghi("du_kien_tung_nam.csv", R)
    b_.ghi("du_kien_2025.json", dict(khoa_luc=time.strftime("%d/%m/%Y %H:%M:%S"), lo=m25 + d.min(), hi=m25 + d.max(), do_nhiet_2025=m25, nhiet_2025_TB=float(h25.mean()), phan_con_lai_nho_nhat=d.min(), phan_con_lai_lon_nhat=d.max(), xac_suat_neu_cac_nam_thay_the_duoc="29/31", so_NH=len(s25), he_so_nhiet=[float(v) for v in b], thang={k: T.chuan[k] for k in ("C_tb", "C_sd", "C_doc")}, cat=list(T.chuan["cat"]["DSHR"]), bam_moi_bang={t: sha(OUT / f"xong_{t}.json") for t in BUOC_TRUOC}))
    log(f"khoá khoảng dự kiến 2025: độ dốc của ΔSHR theo FS10 từ {m25 + d.min():+.3f} tới {m25 + d.max():+.3f} (phần do nhiệt {m25:+.3f})"); b_.xong()


if __name__ == "__main__": main()
