"""1_ngan_hang.py — đọc 36 báo cáo cuối năm của FDIC -> nh.parquet, một dòng một tổ chức × năm, 1990–2025, MỌI lớp tổ chức.

Quy tắc:
- Kiểm tên chính thức của từng mã trường trong từ điển của FDIC. Tên khác mong đợi thì dừng: mã có thể đã đổi nghĩa.
- Dòng trùng y hệt thì giữ một. Cùng CERT, cùng năm mà số khác nhau thì dừng, không tự chọn. Số dòng phải đúng bằng số FDIC báo.
- Số tiền âm ở ngân hàng thương mại thì dừng; ở tổ chức khác (không vào mẫu) thì coi là thiếu và đếm.
- Ô trống là THIẾU, không bao giờ đổi thành 0. A = LNAG + LNREAG chỉ có khi cả hai ô có số.
- Quá hạn vay nông nghiệp: dùng bộ cột thường (P9AG, NAAG) khi có đủ cả hai; không thì bộ cột ngân hàng nhỏ (P9AGSM, NAAGSM); không bộ nào đủ thì trống. Không ghép một ô của bộ này với một ô của bộ kia.
- Hạt trụ sở = mã bang (từ STALP) + CNTYNUM. Giữ mã gốc (fips_goc) để nhận Connecticut, và mã đã đổi (fips) để ghép."""
from chung import *

MA = {"CERT": ("Certificate", "khoá ngân hàng"), "RSSDID": ("FEDERAL RESERVE ID", "mã của Cục Dự trữ Liên bang, để so với bảng cũ"), "STALP": ("STATE ALPHA", "bang trụ sở"), "CNTYNUM": ("County Number", "số hạt trụ sở trong bang"), "BKCLASS": ("INSTITUTION CLASS", "lớp tổ chức"),
      "CB": ("Community Bank", "cờ ngân hàng cộng đồng"), "ASSET": ("Total assets", "tổng tài sản"), "LNLSGR": ("LOANS AND LEASES-TOTAL", "tổng dư nợ, TL"), "LNAG": ("AGRICULTURAL LOANS", "vay sản xuất nông nghiệp"), "LNREAG": ("RE AGRICULTURAL", "vay bảo đảm bằng đất nông nghiệp"),
      "NCLNLS": ("TOTAL N/C-LOANS", "quá hạn từ 90 ngày + ngừng tính lãi, toàn bộ dư nợ"), "NTLNLS": ("NET CHARGE-OFFS", "xoá nợ ròng cả năm (cộng dồn đến 31/12)"), "EQ": ("Equity capital", "vốn chủ sở hữu"), "CHBAL": ("CASH & DUE", "tiền mặt và tiền gửi tại tổ chức khác"), "SC": ("SECURITIES", "chứng khoán"),
      "P9AG": ("90+ DAYS P/D-AGRICULTURAL", "vay SXNN quá hạn từ 90 ngày, bộ cột thường"), "NAAG": ("NONACCRUAL-AGRICULTURAL", "vay SXNN ngừng tính lãi, bộ cột thường"),
      "P9AGSM": ("90+ DAYS P/D-AG LNS*SMALL", "như P9AG, bộ cột ngân hàng nhỏ"), "NAAGSM": ("NONACCRUAL-AG LNS*SMALL", "như NAAG, bộ cột ngân hàng nhỏ")}
CHU = {"STALP", "BKCLASS", "REPDTE"}; TIEN = ["ASSET", "LNLSGR", "LNAG", "LNREAG", "NCLNLS", "CHBAL", "SC", "P9AG", "NAAG", "P9AGSM", "NAAGSM"]       # các số không thể âm; NTLNLS có thể âm khi thu hồi nhiều hơn xoá; EQ có thể âm khi lỗ quá vốn


def tu_dien():
    y = tep_vao("từ điển FDIC")[0].read_text(encoding="utf-8"); T = []
    for c, (cum, dung_lam) in MA.items():
        m = re.search(rf"(?ms)^ {{6}}{c}:\s*$(.*?)(?=^ {{6}}\S|\Z)", y); t = re.search(r"(?m)^ {8}title:\s*(.*?)\s*$", m[1]) if m else None
        if not t: dung(f"từ điển FDIC không có mã {c}")
        ten = t[1].strip("'\"")
        if cum.lower() not in ten.lower(): dung(f"mã {c} có tên chính thức '{ten}', không có cụm '{cum}' như mong đợi: mã có thể đã đổi nghĩa")
        T.append((c, ten, dung_lam))
    ghi_csv(pd.DataFrame(T, columns=["ma", "ten_chinh_thuc", "dung_lam_gi"]), kiem("ma_fdic.csv"))


def doc_nam(y, tep):
    F = [f for f in tep if f.name.startswith(f"fin_{y}1231_")]; T = []
    for f in F:
        co = pd.read_csv(f, nrows=0).columns; thieu = [c for c in [*MA, "REPDTE"] if c not in co]
        if thieu: dung(f"{f.name}: thiếu cột {thieu}")
        T.append(pd.read_csv(f, dtype={c: str for c in CHU}, keep_default_na=False, na_values=[""]))
    x = pd.concat(T, ignore_index=True)
    if not (x.REPDTE == f"{y}1231").all(): dung(f"fin_{y}1231: có dòng thuộc kỳ khác")
    n = len(x); x = x.drop_duplicates(ignore_index=True); bo = n - len(x)                                    # so MỌI cột, kể cả cột không dùng
    if x.CERT.isna().any(): dung(f"fin_{y}1231: có dòng trống CERT")
    if x.CERT.duplicated().any(): dung(f"fin_{y}1231: cùng CERT nhưng số khác nhau, ví dụ {x.CERT[x.CERT.duplicated()].head(3).tolist()}. Không tự chọn dòng nào; tải lại năm này hoặc hỏi FDIC.")
    tong = doc_json(next(f for f in tep if f.name == f"tong_{y}1231.json"))["meta"]["total"]
    if len(x) != tong: dung(f"fin_{y}1231: có {len(x):,} tổ chức, FDIC báo {tong:,}. Tệp tải chưa đủ: tải lại năm này bằng lệnh ở mục 'Tệp vào' của README.md")
    for c in [c for c in MA if c not in CHU]: x[c] = pd.to_numeric(x[c], errors="raise")
    tm = x.BKCLASS.isin(THUONG_MAI); am = {c: int(((x[c] < 0) & tm).sum()) for c in TIEN if ((x[c] < 0) & tm).any()}; so_am = int((x[TIEN] < 0).sum().sum())
    if am: dung(f"fin_{y}1231: ngân hàng thương mại có số tiền âm ở {am}")
    x[TIEN] = x[TIEN].where(~(x[TIEN] < 0)); return x[list(MA)].assign(nam=y), bo, so_am             # số âm ở tổ chức khác: không thể có, coi là thiếu và đếm


def qua_han_nn(x):
    """(quá hạn ≥ 90 ngày + ngừng tính lãi) của vay sản xuất nông nghiệp, và bộ cột đã dùng."""
    a, b = x.P9AG.notna() & x.NAAG.notna(), x.P9AGSM.notna() & x.NAAGSM.notna()
    return np.where(a, x.P9AG + x.NAAG, np.where(b, x.P9AGSM + x.NAAGSM, np.nan)), np.where(a, "thường", np.where(b, "nhỏ", ""))


def lam():
    tu_dien(); tep = tep_vao("FDIC"); T, bo = [], []
    for y in NAM_BC: x, b, am = doc_nam(y, tep); T.append(x); bo.append((y, len(x), b, am))
    x = pd.concat(T, ignore_index=True); ma = x.STALP.map(BANG); so = pd.to_numeric(x.CNTYNUM)
    goc = chuan_ma(np.where(ma.notna() & (so > 0), pd.to_numeric(ma) * 1000 + so, np.nan)); nn, bocot = qua_han_nn(x)
    d = pd.DataFrame(dict(cert=x.CERT.astype("int64"), nam=x.nam, rssdid=x.RSSDID, bang=x.STALP.fillna(""), fips_goc=goc.to_numpy(), fips=doi_ma(goc).to_numpy(), lop=x.BKCLASS.fillna(""), tm=x.BKCLASS.isin(THUONG_MAI).astype(int), cb=x.CB, ts=x.ASSET, TL=x.LNLSGR, LNAG=x.LNAG, LNREAG=x.LNREAG,
                          A=x.LNAG + x.LNREAG, nx=x.NCLNLS, nco=x.NTLNLS, tien_ck=x.CHBAL + x.SC, von=x.EQ, nx_nn=nn, bo_cot_nn=bocot)).sort_values(["cert", "nam"], ignore_index=True)
    d["O"] = d.TL - d.A; am = int((d.O < 0).sum())
    if am: dung(f"có {am} dòng vay nông nghiệp lớn hơn tổng dư nợ: phải xem lại trước khi dùng")
    ghi_pq(d, tam() / "nh.parquet"); ghi_csv(pd.DataFrame(bo, columns=["nam", "so_to_chuc", "dong_trung_y_het_da_bo", "o_tien_am_khong_phai_nhtm"]), kiem("doc_fdic.csv"))
    noi(f"  FDIC: {len(d):,} dòng tổ chức–năm, {d.cert.nunique():,} tổ chức, bỏ {sum(b[2] for b in bo)} dòng trùng y hệt")


if __name__ == "__main__": buoc("1_ngan_hang", ["nh.parquet", "kiem/ma_fdic.csv", "kiem/doc_fdic.csv"], lam)
