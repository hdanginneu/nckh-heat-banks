"""Phép 3 — ĐỐI CHỨNG DO PHÉP CHIA. Cho mọi ngân hàng cùng một mức giảm vay nông nghiệp theo nhiệt, dựng lại tỷ trọng trên cơ cấu đầu kỳ thật, rồi chạy đúng mô hình có H × FarmShare.
Mức giảm chung lấy từ hồi quy: Δlog dư nợ nông nghiệp trên một số hạng nhiệt H duy nhất, cùng hiệu ứng cố định và biến kiểm soát; dùng cả ước lượng lẫn hai đầu khoảng 90%.
s mới = s(1+g) / [s(1+g) + (1−s)(1+n)]. Bản 1: vay khác không đổi, n = 0, công thức rút về s(1+g)/(1+s·g). Bản 2: vay khác tăng theo năm, n = trung vị của tốc độ tăng vay khác qua mọi ngân hàng trong mẫu ở năm đó, như nhau cho mọi ngân hàng.
Kết quả dựng lại được cắt đuôi 1%/99% rồi hồi quy y như kết quả thật; bản không cắt đuôi in cạnh. Dải = từ nhỏ nhất tới lớn nhất của mọi bản (3 mức giảm × 2 cách cho vay khác × 2 cách cắt)."""
from chung import *


def dung_lai(s0, h, b, n=0.0):
    """Thay đổi tỷ trọng (điểm %) khi vay nông nghiệp của mọi ngân hàng đổi exp(b·h/100) − 1, vay khác đổi n."""
    a = s0 * np.exp(b * np.asarray(h) / 100); return 100 * (a / (a + (1 - s0) * (1 + n)) - s0)


def pct1C(b): return 100 * (np.exp(b / 100) - 1)                          # % vay nông nghiệp đổi khi nóng thêm 1°C


def dau_ky(s): return np.clip((s.A_l1 / s.TL_l1).to_numpy(float), 0, 1)


def tang_vay_khac(s):
    v = (s.O / s.O_l1.where(s.O_l1 > 0) - 1).where(s.O > 0); return s.year.map(v.groupby(s.year).median()).to_numpy(float)


def bo_cat(chuan): return {k: v for k, v in chuan.items() if k != "cat"}


def muc_can(M, idx, spec, chuan, dich, cat=True):
    """Mức giảm đều (% cho +1°C) mà tự nó tạo ra đúng hệ số tỷ trọng `dich`. Dò bằng cách cát tuyến; hệ số gần như tuyến tính theo mức giảm nên vài bước là đủ."""
    s = M.B.loc[idx]; s0 = dau_ky(s); h = TK(M, idx, spec, chuan=chuan).ham_nhiet()(IDENT)
    f = lambda b: float(TK(M, idx, spec, ys=("x",), chuan=bo_cat(chuan), y_moi={"x": dung_lai(s0, h, b)}, khong_cat=() if cat else ("x",)).chay([IDENT])[0][0, 0]) - dich
    b0, b1 = 0.0, -1.0; f0, f1 = -dich, f(-1.0)
    for _ in range(12):
        if abs(f1) < 1e-7 or f1 == f0: break
        b0, b1, f0 = b1, float(np.clip(b1 - f1 * (b1 - b0) / (f1 - f0), -300, 300)), f1; f1 = f(b1)
    return pct1C(b1) if abs(f1) < 1e-5 else np.nan


def doc3(b, ci_lo, ci_hi, lo, hi):
    """Cách đọc khoá trước (DAC_TA.md, phép 3). Dải có hai đầu nên hệ số thật có thể ra ngoài ở phía nào cũng được; hai phía nói hai điều khác nhau."""
    if lo <= b <= hi: return "NẰM TRONG dải: chỉ được nói về cơ cấu dư nợ"
    d = "VƯỢT dải ở phía dưới: vay nông nghiệp đổi không đều, ở ngân hàng nông nghiệp đổi theo tỷ lệ thấp hơn mức chung (giảm nhiều hơn, hoặc tăng ít hơn)" if b < lo else "NGOÀI dải ở phía trên: vay nông nghiệp đổi không đều, ở ngân hàng nông nghiệp đổi theo tỷ lệ cao hơn mức chung (giảm ít hơn, hoặc tăng nhiều hơn)"
    return can_than(d + ("; khoảng 90% của hệ số thật còn chạm dải, nên chưa chắc" if ci_lo <= hi and ci_hi >= lo else ""), f"hệ số ra ngoài dải ở phía {'dưới' if b < lo else 'trên'}")


def mot(M, ten, spec, cay):
    idx = dong(M, cay=cay); T = TK(M, idx, spec); that = T.du().dong("DSHR"); s = T.s; h = T.ham_nhiet()(IDENT); s0 = dau_ky(s); n = tang_vay_khac(s)
    iL = dong(M, "DLA", cay=cay); G = TK(M, iL, spec, ys=("DLA",), so_hang="chung", chuan=bo_cat(T.chuan)).du().dong("DLA")
    muc = {"ước lượng": G["he_so"], "đầu dưới 90%": G["ci90_lo"], "đầu trên 90%": G["ci90_hi"]}; Y, nhan = {}, []
    for tm, b in muc.items():
        for tv, nn in (("không đổi", 0.0), ("tăng theo năm", n)):
            for cat in (True, False): k = f"y{len(Y)}"; Y[k] = dung_lai(s0, h, b, nn); nhan.append(dict(muc_giam_chung=tm, vay_khac=tv, cat_duoi="có" if cat else "không", k=k))
    th = TK(M, idx, spec, ys=list(Y), y_moi=Y, chuan=bo_cat(T.chuan), khong_cat=[x["k"] for x in nhan if x["cat_duoi"] == "không"]).chay([IDENT])[0][0]
    ct = [dict(cot=ten, **{k: v for k, v in x.items() if k != "k"}, dap_ung_chung=muc[x["muc_giam_chung"]], pct_cho_1C=pct1C(muc[x["muc_giam_chung"]]), he_so_H_FarmShare=float(v)) for x, v in zip(nhan, th)]; lo, hi = float(th.min()), float(th.max()); b = that["he_so"]
    return ct, dict(cot=ten, he_so_that=b, ci90_lo=that["ci90_lo"], ci90_hi=that["ci90_hi"], dap_ung_chung_log=G["he_so"], dap_ung_lo=G["ci90_lo"], dap_ung_hi=G["ci90_hi"], dap_ung_p_khoi=G["p_khoi"], pct_1C=pct1C(G["he_so"]), pct_1C_lo=pct1C(G["ci90_lo"]), pct_1C_hi=pct1C(G["ci90_hi"]),
                    n_dap_ung=G["n"], dai_lo=lo, dai_hi=hi, giam_deu_can_co_pct_1C=muc_can(M, idx, spec, T.chuan, b), n=that["n"], doc=doc3(b, that["ci90_lo"], that["ci90_hi"], lo, hi))


def main():
    b = Buoc("phep3"); M = nap(); C_, D = [], []
    for ten, spec, cay in CAC_COT:
        c, d = mot(M, ten, spec, cay); C_ += c; D.append(d); b.ghi("p3_tung_ban.csv", C_); b.ghi("p3_dai.csv", D)
        log(f"phép 3 {ten}: hệ số thật {d['he_so_that']:+.3f}; mức giảm chung {d['pct_1C']:+.2f}% cho +1°C; dải do phép chia [{d['dai_lo']:+.3f}; {d['dai_hi']:+.3f}] → {d['doc']}")
    b.xong()


if __name__ == "__main__": main()
