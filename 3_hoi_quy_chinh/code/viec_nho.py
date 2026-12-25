"""Các việc kiểm nhỏ: (1) nhóm dòng giữ so với nhóm dòng mất khi đòi số ngô–đậu tương (A → B); (2) nhiệt còn biến thiên bao nhiêu sau khi thêm xu hướng bang; (3) số dòng của mẫu theo năm."""
from chung import *


def giu_mat(M):
    s = M.B.loc[dong(M)].copy(); s["nhiet_lech"] = M.fp(s, center=NAM_HS)(IDENT); giu = s.C.notna(); R = []
    BIEN = dict(farmshare_pre="FarmShare", log_total_assets_l1="log tổng tài sản năm t−1", heat="nhiệt thô (đơn vị: +1°C)", nhiet_lech="nhiệt lệch khỏi mức thường của hạt", tang_truoc="tăng tổng dư nợ từ t−2 tới t−1 (%)", DSHR="ΔSHR (điểm %)", NPL_tong="nợ xấu toàn ngân hàng (bp)")
    for v, ten in BIEN.items():
        a, b = s[giu][v].dropna(), s[~giu][v].dropna()
        if v in ("tang_truoc", "NPL_tong"): lo, hi = s[v].quantile([.01, .99]); a, b = a.clip(lo, hi), b.clip(lo, hi)
        R.append(dict(bien=ten, n_giu=len(a), n_mat=len(b), TB_giu=a.mean(), TB_mat=b.mean(), sd_giu=a.std(), sd_mat=b.std(), chenh_chuan_hoa=(b.mean() - a.mean()) / np.sqrt((a.var() + b.var()) / 2) if len(a) > 1 and len(b) > 1 else np.nan))
    v = pd.crosstab(s.division, np.where(giu, "giữ", "mất")); return R, (v / v.sum()).reindex(columns=["giữ", "mất"]).fillna(0).reset_index()


def main():
    b = Buoc("viec_nho"); M = nap(); r, v = giu_mat(M); b.ghi("n_giu_mat.csv", r); b.ghi("n_giu_mat_theo_vung.csv", v); X = []
    for ten, spec, cay in CAC_COT: p, q = (TK(M, dong(M, cay=cay), spec, xu_huong=x).con_lai() for x in (False, True)); X.append(dict(cot=ten, con_lai_cua_he_so_chinh=q["cua_he_so_chinh"] / p["cua_he_so_chinh"], con_lai_cua_HxFS10=q["cua_HxFS10"] / p["cua_HxFS10"]))
    b.ghi("n_nhiet_con_lai_sau_xu_huong_bang.csv", X); n = pd.concat({ten: M.B.loc[dong(M, cay=cay)].groupby("year").agg(dong=("idrssd", "size"), FarmShare_TB=("farmshare_pre", "mean")) for ten, _, cay in CAC_COT}, axis=1); n.columns = [f"{b_}_{a}" for a, b_ in n.columns]; b.ghi("n_dong_theo_nam.csv", n.reset_index()); b.xong()


if __name__ == "__main__": main()
