"""3_dia_ban.py — tiền gửi chi nhánh ngày 30/6 các năm 1994–2023 (FDIC, Summary of Deposits) -> dia_ban.parquet, một dòng một ngân hàng × năm × hạt.

- Hạt là mã khai báo trong tệp (STCNTYBR). fips_goc = mã gốc; fips = mã sau bảng DOI_MA. Mọi lần đổi mã được đếm và ghi ra kiem/doi_ma_hat.csv.
- Dòng trùng y hệt thì giữ một. Cùng ngân hàng, cùng số chi nhánh mà nội dung khác nhau thì dừng. Số dòng phải đúng bằng số FDIC báo.
- Chi nhánh có tiền gửi 0 không góp trọng số. Tiền gửi trống hoặc âm thì dừng.
- Mẫu số của trọng số là MỌI tiền gửi, kể cả ở nơi không có nhiệt (Alaska, Hawaii, lãnh thổ, mã không ghép được). Phần không ghép được ghi lại ở 6_bang.py, TRƯỚC khi chuẩn hoá.
- Connecticut nhận bằng hai chữ số đầu "09" của mã GỐC, nên đúng cả với tám hạt cũ (09001–09015) lẫn chín vùng mới (09110–09190)."""
from chung import *

COT = ["YEAR", "CERT", "BRNUM", "STCNTYBR", "STALPBR", "DEPSUMBR"]


def doc_nam(y, tep):
    F = [f for f in tep if f.name.startswith(f"sod_{y}_")]; T = []
    for f in F:
        co = pd.read_csv(f, nrows=0).columns; thieu = [c for c in COT if c not in co]
        if thieu: dung(f"{f.name}: thiếu cột {thieu}")
        T.append(pd.read_csv(f, dtype=str, keep_default_na=False))
    x = pd.concat(T, ignore_index=True); n = len(x); x = x.drop_duplicates(ignore_index=True); bo = n - len(x); tong = doc_json(next(f for f in tep if f.name == f"tong_{y}.json"))["meta"]["total"]
    if len(x) != tong: dung(f"chi nhánh {y}: có {len(x):,} dòng, FDIC báo {tong:,}. Tệp tải chưa đủ: tải lại năm này bằng lệnh ở mục 'Tệp vào' của README.md")
    if not (x.YEAR == str(y)).all(): dung(f"chi nhánh {y}: có dòng thuộc năm khác")
    if x.duplicated(["CERT", "BRNUM"]).any(): dung(f"chi nhánh {y}: cùng ngân hàng, cùng số chi nhánh nhưng nội dung khác nhau, ví dụ {x[x.duplicated(['CERT', 'BRNUM'])][['CERT', 'BRNUM']].head(3).values.tolist()}")
    so = lambda c: pd.to_numeric(x[c].str.replace(",", ""), errors="coerce"); tien, cert = so("DEPSUMBR"), so("CERT")
    if tien.isna().any() or (tien < 0).any() or cert.isna().any(): dung(f"chi nhánh {y}: tiền gửi trống hoặc âm, hoặc trống CERT")
    goc = chuan_ma(so("STCNTYBR")); return pd.DataFrame(dict(cert=cert.astype("int64"), nam_sod=y, fips_goc=goc, fips=doi_ma(goc), bang=x.STALPBR, tien=tien)), bo


def lam():
    tep = tep_vao("chi nhánh"); T, D, M = [], [], []
    for y in NAM_SOD:
        x, bo = doc_nam(y, tep); D.append((y, len(x), bo, int((x.tien == 0).sum()), int((x.fips_goc == "").sum()), int((~x.fips_goc.str[:2].isin(FIPS48)).sum()), float(x.tien.sum()))); d = x[x.fips != x.fips_goc]; M += [(k, y, len(v), float(v.tien.sum())) for k, v in d.groupby("fips_goc")]
        M += [(k, y, int((x.fips_goc == k).sum()), float(x.tien[x.fips_goc == k].sum())) for k in HAT_MOI if (x.fips_goc == k).any()]; T.append(x[x.tien > 0].groupby(["cert", "nam_sod", "fips_goc", "fips"], as_index=False).agg(tien=("tien", "sum"), so_chi_nhanh=("tien", "size")))
    ghi_pq(pd.concat(T, ignore_index=True), tam() / "dia_ban.parquet"); ghi_csv(pd.DataFrame(D, columns=["nam", "chi_nhanh", "dong_trung_y_het_da_bo", "chi_nhanh_tien_gui_0", "khong_doc_duoc_ma_hat", "ngoai_48_bang_va_DC", "tong_tien_gui_nghin_USD"]), kiem("doc_sod.csv"))
    m = pd.DataFrame(M, columns=["ma_cu", "nam", "so_dong", "tien"]); g = m.groupby("ma_cu"); R = []
    for k, (moi, vi) in DOI_MA.items(): v = m[m.ma_cu == k]; R.append(("tiền gửi chi nhánh", k, moi, vi, len(v), int(v.nam.min()) if len(v) else None, int(v.nam.max()) if len(v) else None, int(v.so_dong.sum()), float(v.tien.sum())))
    for k, vi in HAT_MOI.items(): v = m[m.ma_cu == k]; R.append(("tiền gửi chi nhánh", k, "(không đổi)", vi, len(v), int(v.nam.min()) if len(v) else None, int(v.nam.max()) if len(v) else None, int(v.so_dong.sum()), float(v.tien.sum())))
    h = pd.read_parquet(tam() / "nh.parquet", columns=["nam", "fips_goc", "fips"]); h = h[h.fips != h.fips_goc]
    for k, (moi, vi) in DOI_MA.items(): v = h[h.fips_goc == k]; R.append(("hạt trụ sở", k, moi, vi, v.nam.nunique(), int(v.nam.min()) if len(v) else None, int(v.nam.max()) if len(v) else None, len(v), None))
    ghi_csv(pd.DataFrame(R, columns=["o_dau", "ma_cu", "ma_moi", "chuyen_gi", "so_nam", "nam_dau", "nam_cuoi", "so_dong", "tien_gui_nghin_USD"]).astype({c: "Int64" for c in ("nam_dau", "nam_cuoi")}), kiem("doi_ma_hat.csv")); noi(f"  chi nhánh: {sum(d[1] for d in D):,} dòng, 30 năm; dòng phải đổi mã hạt: {int(m[m.ma_cu.isin(DOI_MA)].so_dong.sum()):,}")


if __name__ == "__main__": buoc("3_dia_ban", ["dia_ban.parquet", "kiem/doc_sod.csv", "kiem/doi_ma_hat.csv"], lam)
