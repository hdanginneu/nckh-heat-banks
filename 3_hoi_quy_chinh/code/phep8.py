"""Phép 8 — ĐỘ BỀN THEO THỜI GIAN.
(1) Hai nửa mẫu 1995–2009 và 2010–2024, chia đúng giữa nên không phải chọn mốc. Bản chính: cùng nền chính, cùng những ngân hàng có mặt ở cả hai nửa, nên hai nửa chỉ còn khác thời kỳ. In hai hệ số và mức chênh.
    Mỗi nửa chỉ có ba khối 5 năm, tức 6 cách xếp, nên KHÔNG in p riêng cho từng nửa. p của mức chênh: trừ một tác động chung khỏi kết quả rồi xếp lại các khối trên cả 30 năm (lớp HaiNua).
    Bước chọn khối đã đo báo nhầm của phép này khi hai nửa cùng bằng 0 và cùng bằng nhau, khác 0; ra ngoài 2,5–7,5% thì chỉ in mức chênh.
(2) Nửa sau với nền đo lại ở 2006–2008, trên đúng các dòng có đủ cả hai nền: khoảng cách giữa hai bản cho biết phần do nền cũ.
(3) Bản từ 2001 (24 mùa hè, sau khi mức trợ giá bảo hiểm tăng), nền 1997–1999: 24 không chia hết cho 5 nên chỉ in hệ số (giữ như vậy cả khi độ dài khối đổi).
(4) Bỏ lần lượt từng năm: 30 hồi quy, in hệ số nhỏ nhất và lớn nhất, để biết có năm nào một mình tạo ra kết quả không. Mức cắt đuôi và thang giữ như mô hình chính, nên chỉ khác ở các dòng bị bỏ."""
from chung import *

KC = ("DLR",)


def he_so(M, idx, spec, y, **k): T = TK(M, idx, spec, ys=(y,), khong_cat=KC, **k); return float(T.chay([IDENT])[0][0, 0]), T


def main():
    b = Buoc("phep8"); M, S, Z = nap(), nap_nen("nen_nua_sau.parquet", NUA["2010–2024"]), nap_nen("nen_tu_2001.parquet", NAM[6:]); R, C, L, X = [], [], [], []; phu = json.load(open(OUT / "chon_khoi.json", encoding="utf-8"))["phep_phu_dat"]; duoc = all(v for k, v in phu.items() if k.startswith("hai nửa"))
    for ten, spec, cay in CAC_COT:
        T0 = TK(M, dong(M, cay=cay), spec); g = dict(DSHR=float(T0.chay([IDENT])[0][0, 0])); g["DLR"], TL = he_so(M, dong(M, "DLR", cay=cay), spec, "DLR", chuan=T0.chuan)
        for y in ("DSHR", "DLR"):
            H = HaiNua(M, dong(M, y, cay=cay), spec, ys=(y,), khong_cat=KC); a, s, d = (v[..., 0] for v in H.chenh()); p = float(p_du(d[:, None])[0]) if duoc else np.nan; n = [T.n for T in H.T]
            C.append(dict(cot=ten, y=y, he_so_nua_dau=float(a), he_so_nua_sau=float(s), chenh=float(d[0]), p_chenh=p, so_cach_xep=len(d), n_dau=n[0], n_sau=n[1], so_NH=int(M.B.idrssd.loc[H.idx].nunique()), doc="phép kiểm mức chênh báo nhầm ra ngoài 2,5–7,5% trên số giả: chỉ đọc mức chênh, không in p" if not duoc else can_than("hai nửa khác nhau (p ≤ 0,05)", "p của mức chênh từ 0,05 trở xuống") if p <= .05 else "chưa thấy hai nửa khác nhau")); b.ghi("p8_hai_nua.csv", C)
            log(f"phép 8 {ten}, {y}: nửa đầu {a:+.3f}, nửa sau {s:+.3f}, chênh {d[0]:+.3f}, {f'p {p:.3f}' if duoc else 'không in p'} → {C[-1]['doc']}")
            chung_ = dong(S, y, cay=cay, years=NUA["2010–2024"]).intersection(dong(M, y, cay=cay, years=NUA["2010–2024"])); v0, T = he_so(M, chung_, spec, y, years=NUA["2010–2024"]); v1, _ = he_so(S, chung_, spec, y, years=NUA["2010–2024"], chuan={"cat": T.chuan["cat"]})
            i1 = dong(Z, y, cay=cay, years=NAM[6:]).intersection(dong(M, y, cay=cay, years=NAM[6:])); u0, T = he_so(M, i1, spec, y, years=NAM[6:]); u1, _ = he_so(Z, i1, spec, y, years=NAM[6:], chuan={"cat": T.chuan["cat"]})
            for khoang_, nen, v, i in (("2010–2024", "nền chính", v0, chung_), ("2010–2024", "nền 2006–2008", v1, chung_), ("2001–2024", "nền chính", u0, i1), ("2001–2024", "nền 1997–1999", u1, i1)): R.append(dict(cot=ten, y=y, khoang_nam=khoang_, bien_nen=nen, he_so=v, he_so_30_nam=g[y], n=len(i), so_NH=int(M.B.idrssd.loc[i].nunique()), khoa_dong=bam_khoa(M, i)))
            b.ghi("p8_nen_do_lai.csv", R); log(f"phép 8 {ten}, {y}: 2010–2024 cùng dòng, nền chính {v0:+.3f}, nền 2006–2008 {v1:+.3f}; từ 2001 nền chính {u0:+.3f}, nền 1997–1999 {u1:+.3f}")
        for t in NAM: i = dong(M, cay=cay, years=[a for a in NAM if a != t]); v, T = he_so(M, i, spec, "DSHR", chuan=T0.chuan); L.append(dict(cot=ten, nam_bo=t, he_so=v, n=T.n))
        v = pd.DataFrame(L); v = v[v.cot == ten].set_index("nam_bo").he_so; X.append(dict(cot=ten, du_30_nam=g["DSHR"], nho_nhat=v.min(), khi_bo_nam_1=int(v.idxmin()), lon_nhat=v.max(), khi_bo_nam_2=int(v.idxmax()), so_lan_doi_dau=int((np.sign(v) != np.sign(g["DSHR"])).sum()))); b.ghi("p8_bo_tung_nam.csv", L); b.ghi("p8_bo_tung_nam_tom_tat.csv", X); log(f"phép 8 {ten}, bỏ từng năm: từ {v.min():+.3f} (bỏ {v.idxmin()}) tới {v.max():+.3f} (bỏ {v.idxmax()}); đủ 30 năm {g['DSHR']:+.3f}")
    b.xong()


if __name__ == "__main__": main()
