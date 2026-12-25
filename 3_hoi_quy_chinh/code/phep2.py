"""Phép 2 — ĐO TỶ TRỌNG NÔNG NGHIỆP NỀN Ở LÚC KHÁC. Nền chính: ba báo cáo cuối năm đầu tiên kể từ 1991, kết thúc trước năm t − 1, nên không số nào nằm ở cả hai vế.
(1) Nền cũ tới đâu: tương quan thứ hạng giữa tỷ trọng nền và tỷ trọng ở năm t − 2, từng năm t.
(2) Nền đo lại sát hơn: trung bình ba năm t − 4 đến t − 2, đưa thêm chính biến đó vào hồi quy; ở cột C thêm cả tích của nó với ngô–đậu tương (hai biến này đổi theo năm nên hiệu ứng ngân hàng không khử được). Cột A không có ngô–đậu tương nên không thêm tích đó: nhiều dòng của A không biết tỷ trọng này, và không biết thì không được coi là 0. Biến này có thể đã bị nóng các năm trước làm đổi, nên chỉ là đối chứng.
(3) Nền 1992–1994: số của cuối năm 1994 khi đó nằm cả trong FarmShare lẫn trong ΔSHR của năm 1995 (1995 trừ 1994). Phần do chồng = (1992–1994 trừ nền chính, mọi năm) − (cùng hiệu đó khi bỏ 1995).
Mọi ô trong một nhóm dùng đúng cùng tập ngân hàng–năm; mức cắt đuôi, thang và điểm đọc lấy từ ô nền chính, mọi năm."""
from scipy.stats import spearmanr
from chung import *


def ty_trong_t2(M):
    """Tỷ trọng vay nông nghiệp cuối năm t − 2 của từng dòng, từ bảng số dư từng năm của r18; không có bảng đó thì lấy SHR_l1 của dòng năm trước."""
    B = M.B
    if co_tep("muc_nam.parquet"): m = doc_muc_nam(["A", "TL"]); v = pd.Series((m.A / m.TL.where(m.TL > 0)).to_numpy(float), index=pd.MultiIndex.from_arrays([pd.to_numeric(m.cert).astype("int64").astype(str), m.year])); q = pd.MultiIndex.from_arrays([B.idrssd, B.year - 2])
    else: v = pd.Series(B.SHR_l1.to_numpy(float) / 100, index=pd.MultiIndex.from_arrays([B.idrssd, B.year])); q = pd.MultiIndex.from_arrays([B.idrssd, B.year - 1])
    return pd.Series(v[~v.index.duplicated()].reindex(q).to_numpy(), index=B.index)


def nen_cu(M):
    t2 = ty_trong_t2(M); s = M.B.loc[dong(M)]; R = []
    for t, g in s.groupby("year"):
        x = t2.loc[g.index]; ok = x.notna()
        if ok.sum() > 20: R.append(dict(nam=int(t), so_ngan_hang=int(ok.sum()), tuong_quan_thu_hang=float(spearmanr(g.farmshare_pre[ok], x[ok]).statistic), tuoi_nen_TB=float((t - g.nen_nam_cuoi).mean())))
    return R


def main():
    b = Buoc("phep2"); M = nap(); B = M.B; R, D = [], []; b.ghi("p2_nen_cu_toi_dau.csv", nen_cu(M))
    for ten, spec, cay in CAC_COT:
        for y in ("DSHR", "DLR"):
            i = dong(M, y, cay=cay, loc=B.FS_t4_t2.notna()); kc = ("DLR",); T = TK(M, i, spec, ys=(y,), khong_cat=kc); a = T.du().dong(y, cot=ten, nhom="t − 4 đến t − 2", nam_dung="mọi năm", bien_nen="nền chính"); f = 10 * B.loc[i, "FS_t4_t2"].to_numpy(float); L = [B.loc[i, m].to_numpy(float) for m in LIN]
            r = TK(M, i, spec, ys=(y,), khong_cat=kc, chuan=T.chuan, LINs=[f] + L[1:], them_Z=np.column_stack([f] + ([f * B.loc[i, "C"].to_numpy(float)] if spec == "gon" else []))).du().dong(y, cot=ten, nhom="t − 4 đến t − 2", nam_dung="mọi năm", bien_nen="trung bình t − 4 đến t − 2"); a["doc"] = "số gốc"; r.update(doc(r, a["he_so"])); R += [a, r]; log(f"phép 2 {ten}, {y}: nền chính {a['he_so']:+.3f}; nền t − 4 đến t − 2 {o(r)} → {r['doc']}")
        co = B.FS_9294.notna(); h, chuan = {}, None
        for nam, loc in {"mọi năm": co, "bỏ năm 1995": co & (B.year != 1995)}.items():
            i = dong(M, cay=cay, loc=loc); L = [B.loc[i, m].to_numpy(float) for m in LIN]
            for nen, F0 in (("nền chính", L[0]), ("nền 1992–1994", 10 * B.loc[i, "FS_9294"].to_numpy(float))):
                T = TK(M, i, spec, chuan=chuan, LINs=[F0] + L[1:]); chuan = chuan or T.chuan; r = T.du().dong("DSHR", cot=ten, nhom="1992–1994", nam_dung=nam, bien_nen=nen); h[nam, nen] = r["he_so"]; r.update(doc(r, h[nam, "nền chính"]) if nen != "nền chính" else dict(doc="số gốc")); R.append(r); log(f"phép 2 {ten}, {nam}, {nen}: {o(r)} → {r['doc']}")
        d1, d0 = (h[n, "nền 1992–1994"] - h[n, "nền chính"] for n in ("mọi năm", "bỏ năm 1995")); u = B.loc[dong(M, cay=cay, loc=co)].drop_duplicates("idrssd"); D.append(dict(cot=ten, dich_moi_nam=d1, dich_khi_bo_1995=d0, phan_do_chong=d1 - d0, ngan_hang_doi_FarmShare=int(((u.FS_9294 - u.farmshare_pre).abs() > 1e-9).sum())))
        b.ghi("p2_nen_khac.csv", R); b.ghi("p2_phan_do_chong.csv", D)
    b.xong()


if __name__ == "__main__": main()
