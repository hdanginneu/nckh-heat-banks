"""xuat_r14.py — tính lại, bằng máy của r16, những hồi quy của bản đồ lựa chọn r14 mà hai gói định nghĩa giống nhau, để hai bên đối chiếu (r14 dừng nếu lệch quá 1e-8 hoặc khác số dòng).
Trùng định nghĩa: thước độ–ngày trên 29°C trừ trung bình 1981–1994; nóng cùng năm; gán theo trụ sở (HQ), chi nhánh (CN), chỉ ngân hàng một hạt (MH); hiệu ứng ngân hàng cùng năm (NAM), vùng × năm (VUNG), bang × năm (BANG);
không hoặc có năm biến kiểm soát (mưa, mưa², ba biến năm t − 1). Không tính lại: thước N30, nóng năm trước, trung bình hai năm, xu hướng bậc ba (B3), vì r16 không dùng.
TB: hệ số của nhiệt. SS: kết quả trên nhiệt, nhiệt × FS10 và năm × FS10; con số là 2,5 × hệ số nhiệt × FS10, tức chênh giữa ngân hàng FarmShare 25% và 0%. Đơn vị: cho +1°C.
Cách lấy dòng theo README và doc_r18.py của gói P6. giao: mọi cách gán trên đúng các dòng một hạt. mh_rieng: HQ và CN trên mẫu rộng, MH trên tập con. Mức cắt đuôi 1%/99% tính một lần trên mẫu của từng nhóm kết quả."""
from chung import *

Y14 = {"SHR": ["SHR", "DSHR"], "NPL": ["NPL_tong"], "NPLNN": ["NPL_nn"]}; K1 = RAIN + CTRL


def mau_goc(M):
    """Các dòng r14 nhận, và nhiệt (đơn vị +1°C) theo trụ sở và theo chi nhánh."""
    B, W0 = M.B, sp.load_npz(TEP["W30.npz"]).tocsr(); g = np.load(TEP["G30.npz"]); j = np.arange(44); G = M.G[:, j] - M.G[:, :14].mean(1, keepdims=True); co = np.isfinite(G[:, 14:]).all(1)
    if "N30" in g: N = np.asarray(g["N30"], float)[:, j]; co = co & np.isfinite(N[:, 14:]).all(1) & np.isfinite(N[:, :14]).all(1)
    hq = pd.Series(np.arange(len(M.cty)), index=M.cty).reindex(B.hq_county_fips_l1).fillna(-1).to_numpy(int); ct = np.char.startswith(M.cty.astype(str), "09")
    ok = (B.vao & (B.cb_l1 == 1) & ~B.hq_state.astype(str).isin(["CT", "09"]) & ~B.hq_county_fips_l1.str.startswith("09") & B.hq_state.notna() & B.division.notna() & B.farmshare_pre.between(0, 1) & np.isfinite(B[K1].astype(float)).all(axis=1)).to_numpy() & (hq >= 0) & (np.asarray(W0[:, ct].sum(1)).ravel() == 0) & np.isclose(M.tong_w, 1, rtol=0, atol=1e-7) & co[hq] & ((W0 @ (~co).astype(float)) == 0)
    i = np.where(ok)[0]; t = B.year.to_numpy()[i] - 1981; hCN = np.empty(len(i))
    for q in np.unique(t): k = t == q; hCN[k] = W0[i[k]] @ G[:, q]
    return i, dict(HQ=G[hq[i], t] / M.sd, CN=hCN / M.sd), np.asarray(W0.max(axis=1).todense()).ravel()[i] >= .999


def tinh(M, che_do):
    i, H, mh = mau_goc(M); B = M.B.iloc[i]; R = []
    for y, ys in Y14.items():
        co = np.isfinite(B[ys].astype(float)).all(axis=1).to_numpy() & (mh if che_do == "giao" else True); d0 = B[co]; Y = np.column_stack([np.clip(v, *np.quantile(v, [.01, .99])) for v in d0[ys].to_numpy(float).T]); nhom = [(("HQ", "CN", "MH"), np.ones(len(d0), bool))] if che_do == "giao" else [(("HQ", "CN"), np.ones(len(d0), bool)), (("MH",), mh[co])]
        for gan, k in nhom:
            d = d0[k]; f = d.FS10.to_numpy(float); yr = d.year.to_numpy()
            for F_, g in (("NAM", d.year), ("VUNG", d.div_year), ("BANG", d.state_year)):
                for K in ("0", "1"):
                    for c in ("TB", "SS"):
                        Z = ([d[K1].to_numpy(float)] if K == "1" else []) + ([year_x(yr, [f])] if c == "SS" else []); ab = Absorb(d.idrssd, g, np.column_stack(Z) if Z else None); Yr = ab.resid(Y[k])
                        for a in gan:
                            h = H["CN" if a == "MH" else a][co][k]; X = ab.resid(np.column_stack([h, h * f] if c == "SS" else [h])); b = np.linalg.solve(X.T @ X, X.T @ Yr); v = 2.5 * b[1] if c == "SS" else b[0]
                            for D, x in zip(("MUC", "DOI") if y == "SHR" else (y,), v): R.append(dict(ma_hq=f"{y}_{c}_GDD_t_{a}_{F_}_{K}_{D}", he_so_1C=float(x), so_dong=len(d)))
    return R


def main():
    b = Buoc("xuat_r14"); M = nap()
    for che_do in ("giao", "mh_rieng"): R = tinh(M, che_do); b.ghi(f"{che_do}.csv", R); log(f"đối chiếu với r14, bản {che_do}: {len(R)} hồi quy trùng định nghĩa")
    b.xong()


if __name__ == "__main__": main()
