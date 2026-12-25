"""Kiểm CẤU TRÚC kho Call Reports 1959-2025 của Fed New York. Không in và không lưu bất kỳ mức dư nợ nào.
Dùng: python3 kiem_kho_nyfed.py <tệp call-reports-balance-sheets-....dta> [thư mục ra, mặc định ./KET_QUA]
Cần: pandas, numpy."""
import sys, json, hashlib
from pathlib import Path
import numpy as np, pandas as pd
DAY = Path(__file__).resolve().parent
CAN = ["id_rssd", "id_fdic_cert", "date", "ln_agr", "ln_tot", "ln_tot_gross", "assets", "state_cd", "county_cd", "ent_type_cd", "chtr_type_cd"]

def ngay(s):
    if pd.api.types.is_datetime64_any_dtype(s): return s.dt.year.astype("Int64"), s.dt.month.astype("Int64")
    x = pd.to_numeric(s, errors="coerce"); return (x // 10000).astype("Int64"), (x // 100 % 100).astype("Int64")

def doc(tep):
    with pd.read_stata(tep, iterator=True) as r: cot = list(r.variable_labels())
    co = [c for c in CAN if c in cot]; thieu = [c for c in CAN if c not in cot]
    if not {"id_rssd", "date", "ln_agr"} <= set(co): sys.exit(f"DỪNG: thiếu cột bắt buộc. Có {len(cot)} cột, thiếu {thieu}. Gửi lại dòng này, đừng tự đổi tên cột.")
    L = []
    with pd.read_stata(tep, columns=co, chunksize=200_000, convert_categoricals=False) as r:
        for i, k in enumerate(r): L.append(k); print(f"  đã đọc {(i+1)*200_000:,} dòng tối đa", flush=True)
    d = pd.concat(L, ignore_index=True); d["nam"], d["thang"] = ngay(d["date"]); return d, cot, thieu

def pt(x): return round(100 * float(np.mean(x)), 2) if len(x) else np.nan
def tong_no(d):
    a = d["ln_tot"] if "ln_tot" in d else pd.Series(np.nan, d.index); b = d["ln_tot_gross"] if "ln_tot_gross" in d else pd.Series(np.nan, d.index)
    return a.fillna(b)
def hat(d):
    if not {"state_cd", "county_cd"} <= set(d.columns): return pd.Series(np.nan, d.index)
    s, c = pd.to_numeric(d.state_cd, errors="coerce"), pd.to_numeric(d.county_cd, errors="coerce"); return (s * 1000 + c).where((s > 0) & (c > 0))

def chay(tep, ra):
    ra = Path(ra); ra.mkdir(parents=True, exist_ok=True); d, cot, thieu = doc(tep); d["tong"] = tong_no(d); d["hat"] = hat(d)
    trung = int(d.duplicated(["id_rssd", "nam", "thang"]).sum()); R = []
    for n, g in d.groupby("nam"):
        q = g[g.thang == 12]; R.append(dict(nam=int(n), cac_thang=" ".join(map(str, sorted(g.thang.dropna().unique()))), ngan_hang_cuoi_nam=q.id_rssd.nunique(), ln_agr_trong_pt=pt(q.ln_agr.isna()), ln_agr_bang_0_pt=pt(q.ln_agr.eq(0)), ln_agr_am_pt=pt(q.ln_agr.lt(0)), tong_no_trong_pt=pt(q.tong.isna()), ln_agr_lon_hon_tong_no_pt=pt(q.ln_agr.gt(q.tong)), co_ma_hat_pt=pt(q.hat.notna()), co_ma_fdic_pt=pt(pd.to_numeric(q.id_fdic_cert, errors="coerce").gt(0)) if "id_fdic_cert" in q else np.nan))
    pd.DataFrame(R).to_csv(ra / "1_do_phu_theo_nam.csv", index=False)
    h = d.dropna(subset=["hat"]).groupby("id_rssd").hat.nunique(); D = dict(ngan_hang_co_ma_hat=int(len(h)), ngan_hang_doi_hat_it_nhat_mot_lan=int((h > 1).sum()), doc="0 hoặc rất ít nghĩa là mã hạt có thể chỉ là địa chỉ cuối cùng, không theo từng năm" if (h > 1).mean() < .01 else "mã hạt có đổi theo thời gian")
    # đối chiếu với số FDIC của nhóm, chỉ các năm nhóm đã xem rồi
    f = pd.read_csv(DAY / "doi_chieu_fdic.csv"); q = d[(d.thang == 12) & d.nam.isin(f.nam.unique())].drop_duplicates(["id_rssd", "nam"]); m = f.merge(q, on=["nam", "id_rssd"], how="left", indicator=True); S = []
    for n, g in m.groupby("nam"):
        b = g[g._merge == "both"]; t = (b.tong / b.tong_fdic)[b.tong_fdic > 0].median(); hs = 10.0 ** round(np.log10(t)) if t and t > 0 else np.nan
        gan = lambda x, y: (lambda k: pt((x[k] / hs - y[k]).abs() <= np.maximum(1, .01 * y[k].abs())))(x.notna() & y.notna())
        S.append(dict(nam=int(n), ngan_hang_fdic=len(g), ghep_duoc_pt=pt(g._merge.eq("both")), he_so_don_vi=hs, tong_no_lech_duoi_1pt_pt=gan(b.tong, b.tong_fdic), vay_sx_nong_nghiep_lech_duoi_1pt_pt=gan(b.ln_agr, b.vay_sx_nn_fdic), trung_hat_pt=pt(b.hat.eq(b.hat_fdic))))
    pd.DataFrame(S).to_csv(ra / "2_doi_chieu_fdic.csv", index=False)
    J = dict(tep=Path(tep).name, sha256=hashlib.sha256(Path(tep).read_bytes()).hexdigest(), so_dong=len(d), so_cot=len(cot), cot_thieu=thieu, dong_trung_ngan_hang_quy=trung, ma_hat=D, cot=cot)
    (ra / "0_tom_tat.json").write_text(json.dumps(J, ensure_ascii=False, indent=1), encoding="utf-8"); print("== XONG. Gửi cả thư mục", ra); return R, S, J
if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    chay(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "KET_QUA")
