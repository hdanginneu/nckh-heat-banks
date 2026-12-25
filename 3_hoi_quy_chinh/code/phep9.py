"""Phép 9 — SAI SỐ CHUẨN THÔNG THƯỜNG BÁO NHẦM BAO NHIÊU LẦN (RQ2), và GIỚI HẠN TỔN THẤT cộng dồn 1 tới 6 năm. Cùng một bảng 30 năm với các phép khác.
(1) Giữ nguyên ngân hàng và kết quả, gán cho mỗi năm bản đồ nhiệt của năm khác. Nhiệt đó không thể gây ra kết quả, nên |t| vượt ngưỡng 5% là báo nhầm.
    Trong mỗi cách xếp, trung bình một trong sáu khối vẫn nằm đúng chỗ, nên nếu có tác động thật thì nó lẫn vào nhiệt giả. Vì vậy phần do nhiệt thật ước lượng được trừ khỏi kết quả trước khi đếm. Đếm trên các cách xếp khối khác cách thật (khối 5 năm: đủ 719 cách, không có sai số do bốc thăm); in cạnh các lượt tráo từng năm.
    Hai thiết kế: "phổ biến" (kết quả trên nhiệt của ngân hàng; hiệu ứng ngân hàng và năm; mưa và ba biến kiểm soát của năm t − 1, như các bài thường làm) và "chính" (mô hình C: nhiệt × FarmShare; vùng × năm).
    Ba kết quả: tỷ trọng vay nông nghiệp, nợ xấu toàn ngân hàng, nợ xấu vay nông nghiệp (kết quả phụ: bộ cột của FDIC đổi ở 2000/2001, nên in kèm số dòng theo bộ cột và bản chỉ gồm ngân hàng có vay sản xuất nông nghiệp đáng kể). Bốn kiểu sai số: cụm ngân hàng, cụm hạt trụ sở, cụm bang, hai chiều ngân hàng và năm.
(2) Tổn thất ròng cộng dồn từ 1 tới 6 năm (cộng tỷ lệ từng năm). Cả đường trên cùng một tập ngân hàng–năm: mùa hè 1995–2019, đủ số của cả sáu năm, 25 mùa hè, năm khối 5 năm, 120 cách xếp (p nhỏ nhất 1/120). Bước chọn khối ra độ dài khác 5 thì chạy trên 1996–2019, 24 mùa hè.
    Mốc 6 năm của mùa hè 2019 cộng 2019–2024. Không dùng số liệu ngân hàng năm 2025. Báo nhầm của phép kiểm trên mẫu ngắn này được đo riêng ở bước chọn khối; ra ngoài 2,5–7,5% thì không in p.
    Kèm: tổn thất cùng năm trên cả 1995–2024."""
from scipy.stats import t as tdist
import sys
from chung import *

KET = {"DSHR": "tỷ trọng vay nông nghiệp (điểm %)", "NPL_tong": "nợ xấu toàn ngân hàng (bp)", "NPL_nn": "nợ xấu vay nông nghiệp (bp)"}
KET5 = {"NPL_nn5": f"nợ xấu vay nông nghiệp, chỉ dòng có vay sản xuất nông nghiệp trên {tham_so.SXNN_MIN:.0%} dư nợ (bp)"}
THIET = {"phổ biến": dict(spec="goc", so_hang="don", kiem_soat="t1", cay=False), "chính": dict(spec="gon", cay=True)}
SE4 = ["cụm ngân hàng", "cụm hạt", "cụm bang", "hai chiều ngân hàng & năm"]


class SaiSo:
    """Bốn kiểu sai số chuẩn cho một hệ số. Đầu vào: điểm z·u của từng dòng (z: phần của biến nhiệt đã khử mọi biến khác, đã nhân hệ số; u: phần dư). Hệ số nhỏ mẫu G/(G−1) và bậc tự do G−1 như r9."""
    def __init__(self, s):
        f = lambda c: pd.factorize(s[c].astype(str))[0]; self.c = [f(k) for k in ("idrssd", "hq_county_fips_l1", "hq_state", "year")]; self.G = [int(c.max()) + 1 for c in self.c]; g = self.G; self.crit = np.array([tdist.ppf(.975, d - 1) for d in (g[0], g[1], g[2], min(g[0], g[3]))])

    def __call__(self, si):
        """si: n × số lượt. Trả về số lượt × 4."""
        n, D = si.shape; v = []
        for c, G in zip(self.c, self.G): S = sp.csr_matrix((np.ones(n), (c, np.arange(n))), shape=(G, n)) @ si; v.append((S ** 2).sum(0) * G / (G - 1))
        hc = (si ** 2).sum(0); return np.sqrt(np.column_stack([v[0], v[1], v[2], np.maximum(v[0] + v[3] - hc, np.maximum(v[0], v[3]))]))


def t_moi_cach(T, P, y, do, lo=16):
    """Hệ số chính và sai số chuẩn bốn kiểu của từng cách xếp, với kết quả y (n × 1, đã khử)."""
    Vc, pr, V = do; th, _ = T.xep(P, y, do); B = T._Xy(y)[..., 0]; Tn = np.arange(len(T.years)); G = np.nan_to_num(T.M.G); G = G - G[:, np.array(T.nam_tb) - 1981].mean(1, keepdims=True); H = np.asarray(T.M.W[T.s.index.to_numpy()] @ G[:, np.array(T.years) - 1981]) / T.M.sd
    ti = T.s.year.to_numpy() - T.years[0]; Q = np.column_stack(T.cols); S = SaiSo(T.s); se = np.empty((len(P), 4)); hang = np.arange(T.n)
    for a in range(0, len(P), lo):
        p = P[a:a + lo]; h = H[hang[:, None], p[:, ti].T]; bh = np.stack([V[a + r] @ B[Tn, q].sum(0) for r, q in enumerate(p)]); k = len(p); E = T.ab.resid(np.column_stack([h * (Q @ Vc[a:a + k].T), h * (Q @ bh.T)])); se[a:a + k] = S(E[:, :k] * (y - E[:, k:]))
    return th[:, 0], se, S.crit


def bao_nham():
    M = nap(); R = []; P0, d = xep_chinh(30), khoi(); nk = len(P0); P = np.vstack([P0, trao_nam(30, TS["SE_R_NAM"], 9)])
    for td, k in THIET.items():
        k = dict(k); cay, spec = k.pop("cay"), k.pop("spec")
        for y, ten in (KET | (KET5 if "NPL_nn5" in M.B else {})).items():
            T = TK(M, dong(M, y, cay=cay, them=CTRL if td == "phổ biến" else ()), spec, ys=(y,), **k); do = tuple(np.concatenate(q) for q in zip(T.do_xep(P[:nk], d), T.do_xep(P[nk:]))); x, V = next(T._tung_lan([IDENT], 1)); tho, se0, crit = t_moi_cach(T, P[:1], T.y, tuple(a[:1] for a in do)); p = float(p_du(T.xep(P[:nk], do=tuple(a[:nk] for a in do))[0])[0])
            th, se, _ = t_moi_cach(T, P, T.y - x @ (V @ (x.T @ T.y)), do); t = np.abs(th[:, None] / se); vk, vn = (t[1:nk] > crit).mean(0), (t[nk:] > crit).sum(0); Rn = len(P) - nk
            for j, nm in enumerate(SE4):
                lo, hi = cp_interval(int(vn[j]), Rn); R.append(dict(thiet_ke=td, y=y, ket_qua=ten, sai_so_chuan=nm, bao_nham_khoi=float(vk[j]), bao_nham_trao_nam=vn[j] / Rn, trao_nam_lo=lo, trao_nam_hi=hi, nguong_t_dang_dung=crit[j], nguong_t_dung_5pct=float(np.quantile(t[1:nk, j], .95)), he_so=tho[0], SE=se0[0, j], t_that=tho[0] / se0[0, j], p_khoi=p, SE_hep_bao_nhieu_lan=float(th[1:nk].std(ddof=1) / np.median(se[1:nk, j])), so_cum=T_cum(T.s, j), n=T.n, so_NH=int(T.s.idrssd.nunique()), khoa_dong=bam_khoa(M, T.s.index)))
            log(f"phép 9, {td}, {ten}: báo nhầm " + "; ".join(f"{nm} {v:.0%}" for nm, v in zip(SE4, vk)) + f"; hệ số {tho[0]:+.3f}, p khối {p:.3f}, n {T.n}"); yield R


def bo_cot(M):
    """r18 lấy nợ xấu vay nông nghiệp từ hai bộ cột của FDIC; phần lớn ngân hàng chuyển bộ ở 2000/2001. In số dòng theo năm và bộ cột, và tỷ lệ số 0, để người đọc thấy chỗ gãy."""
    s = M.B.loc[dong(M, "NPL_nn")]; return s.assign(bo_cot=s.bo_cot_nn.fillna("").replace("", "không ghi"), so_0=(s.NPL_nn == 0).astype(float)).groupby(["year", "bo_cot"]).agg(so_dong=("NPL_nn", "size"), ty_le_so_0=("so_0", "mean")).reset_index()


def T_cum(s, j): return int(min(s.idrssd.nunique(), s.year.nunique()) if j == 3 else s[("idrssd", "hq_county_fips_l1", "hq_state")[j]].nunique())


MOC = 6                                                           # số năm cộng dồn: mùa hè cuối cùng của đường này là 2019, và 2019 + 5 = 2024 là năm cuối có dùng


def them_ton_that(M):
    """Tổn thất ròng cộng dồn của 1 tới 6 năm kể từ năm nóng, bp: cộng tỷ lệ của từng năm (mỗi năm chia cho dư nợ đầu năm đó). Không cộng số tiền rồi chia cho dư nợ năm t − 1 như r9:
    cách đó tự nhỏ đi khi ngân hàng cho vay ít đi sau năm nóng, dù khoản vay không xấu hơn hay tốt hơn, nên cận trên của nó thấp giả.
    Số của năm sau lấy từ mọi dòng của bảng 30 năm, kể cả dòng ngoài mẫu; ngân hàng biến mất hoặc đứt năm thì để trống."""
    B = M.B; ty = pd.Series(B.NCO.to_numpy(float), index=pd.MultiIndex.from_arrays([B.idrssd, B.year])); ty = ty[~ty.index.duplicated()]; a = np.zeros(len(B))
    if B.year.max() > tham_so.NAM_CUOI: sys.exit("DỪNG: bảng có dòng sau 2024.")
    for j in range(MOC): a = a + ty.reindex(pd.MultiIndex.from_arrays([B.idrssd, B.year + j])).to_numpy(); B[f"NCO_{j + 1}n"] = a


def gioi_han():
    M = copy.copy(nap()); M.B = M.B.copy(); them_ton_that(M); B = M.B; ys = [f"NCO_{j + 1}n" for j in range(MOC)]; du = B[ys].notna().all(axis=1); R = []; duoc = json.load(open(OUT / "chon_khoi.json", encoding="utf-8"))["phep_phu_dat"][ten_tt()]; NTT = nam_tt()
    for ten, spec, cay in CAC_COT:
        for nhom, yy, idx, nam in ((f"cộng dồn, {NTT[0]}–{NTT[-1]}", ys, dong(M, ys[0], cay=cay, years=NTT, loc=du), NTT), ("cùng năm, 1995–2024", ["NCO"], dong(M, "NCO", cay=cay), NAM)):
            s = B.loc[idx]; trong = sorted(set(nam) - set(s.year))
            if trong: sys.exit(f"DỪNG: đường tổn thất “{nhom}” không có dòng nào ở các mùa hè {trong}. Cột NCO của r18 thiếu năm, nên nhãn và số cách xếp sẽ sai.")
            g = s[(s.farmshare_pre > .15) & (s.farmshare_pre <= .35)]; ybar = float(winsor(g.NCO).mean()); q = TK(M, idx, spec, ys=yy, years=nam).du()
            for j, y in enumerate(yy):
                r = q.dong(y, cot=ten, nhom=nhom, so_nam_cong_don=j + 1); r.update(TB_ton_that_mot_nam_bp=ybar, da_loai_tru_tren_bp=2.5 * max(r["ci90_hi"], 0), da_loai_tru_tren_pct=100 * 2.5 * max(r["ci90_hi"], 0) / ybar)
                if len(nam) < 30 and not duoc: r.update({k: np.nan for k in r if k.startswith("p_")} | dict(ci90_lo=np.nan, ci90_hi=np.nan, da_loai_tru_tren_bp=np.nan, da_loai_tru_tren_pct=np.nan))
                R.append(r); log(f"phép 9, tổn thất {nhom}, {j + 1} năm, {ten}: {o(r)}")
    for c in "AC": assert len({x["khoa_dong"] for x in R if x["cot"] == c and x["nhom"].startswith("cộng")}) == 1
    return R


def main():
    b = Buoc("phep9")
    for R in bao_nham(): b.ghi("p9_bao_nham_sai_so_thuong.csv", R)
    b.ghi("p9_gioi_han_ton_that.csv", gioi_han())
    if "bo_cot_nn" in nap().B: b.ghi("p9_bo_cot_nn.csv", bo_cot(nap()))
    b.xong()


if __name__ == "__main__": main()
