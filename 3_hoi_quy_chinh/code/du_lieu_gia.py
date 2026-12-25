"""du_lieu_gia.py — dựng bảng 30 năm GIẢ, đúng tên tệp và tên cột của r18 (quy tắc bản 2). Phát triển từ bộ sinh trong tu_kiem.py của r9 (thời tiết gồm phần cả nước, phần của vùng, phần của hạt).
Có đủ: ngân hàng vào mẫu muộn (biến nền đo muộn); nền 1992–1994 chồng lên năm 1995; ngân hàng không có vay nông nghiệp, từ 0 lên dương, dương về 0; thiếu số, đứt năm; hạt thiếu số ngô–đậu tương;
Connecticut (trụ sở, và chỉ có chi nhánh); hạt nhiều chăn nuôi (Texas, Oklahoma, Nebraska: ít ngô–đậu tương); bang chỉ có vài ngân hàng; mạng chi nhánh đổi theo năm; cú sốc vùng–năm có quán tính.
Tác động gài vào dư nợ: vay nông nghiệp đổi (chung + rieng × FS10) % cho mỗi +1°C nhiệt lệch. Hai phần bật tắt riêng.
Quán tính của nhiệt và của cú sốc đặt được (qt, qt_soc). Khác gia_bang30.py của r18 ở ba chỗ cần cho r16: mạng chi nhánh đổi giữa kỳ, Connecticut chỉ có chi nhánh, nền 1992–1994 lệch nền chính ở nơi nóng của năm 1995.
Dùng: python3 du_lieu_gia.py <thư mục> [số ngân hàng] [chung] [rieng] [quán tính của nhiệt] [hạt giống]"""
import hashlib, json, sys
from pathlib import Path
import numpy as np, pandas as pd, scipy.sparse as sp

BANG = {"IA": ("19", "West North Central"), "NE": ("31", "West North Central"), "KS": ("20", "West North Central"), "MN": ("27", "West North Central"), "SD": ("46", "West North Central"), "MO": ("29", "West North Central"),
        "IL": ("17", "East North Central"), "IN": ("18", "East North Central"), "OH": ("39", "East North Central"), "TX": ("48", "West South Central"), "OK": ("40", "West South Central"), "AR": ("05", "West South Central"),
        "MS": ("28", "East South Central"), "TN": ("47", "East South Central"), "KY": ("21", "East South Central"), "GA": ("13", "South Atlantic"), "VA": ("51", "South Atlantic"), "MA": ("25", "New England"), "CT": ("09", "New England"), "RI": ("44", "New England")}
LY_DO = ["Connecticut: trụ sở", "Connecticut: chỉ có chi nhánh", "không có báo cáo năm t−1", "không phải ngân hàng cộng đồng ở năm t−1", "thiếu số vay nông nghiệp", "ba báo cáo nền chưa kết thúc trước năm t−1"]


def ar(rng, r, hinh):
    """Chuỗi tự hồi quy bậc một, độ lệch chuẩn 1, theo trục cuối."""
    e = rng.normal(size=hinh); x = e.copy()
    for t in range(1, hinh[-1]): x[..., t] = r * x[..., t - 1] + np.sqrt(1 - r * r) * e[..., t]
    return x


def tao(goc, NB=420, NC=24, seed=5, chung=-1.0, rieng=-.6, qt=.2, D1C=88.0, qt_soc=.7):
    R = Path(goc); R.mkdir(parents=True, exist_ok=True); rng = np.random.default_rng(seed); (R / "DU_LIEU_GIA.txt").write_text("DỮ LIỆU GIẢ, do du_lieu_gia.py của r16 sinh ra.\n", encoding="utf-8")
    ten = sorted((f"{BANG[m][0]}{2 * c + 1:03d}", m) for m in BANG for c in range(6 if m in ("RI", "CT") else NC)); fips, bang = map(np.array, zip(*ten)); nC = len(fips); vung = np.array([BANG[b][1] for b in bang]); V = sorted(set(vung))
    fac = dict(zip(V, ar(rng, qt, (len(V), 45)))); nat = ar(rng, qt, (1, 45))[0]; sst = {m: rng.uniform(0, 1, 2) for m in BANG}; lat = np.array([31 + 12 * sst[b][0] for b in bang]) + rng.uniform(0, 3, nC); lon = np.array([-100 + 28 * sst[b][1] for b in bang]) + rng.uniform(0, 4, nC)
    an = np.array([.5 * nat + .7 * fac[v] for v in vung]) + .5 * ar(rng, qt, (nC, 45)); G = (300 + 90 * an - 8 * (lat[:, None] - 36)).clip(0); mua = -.3 * an + rng.normal(size=(nC, 45)); mua -= mua[:, :14].mean(1, keepdims=True); Gd = (G - G[:, :14].mean(1, keepdims=True)) / D1C; N30 = np.clip(np.round(30 + 12 * an), 0, 180)
    pd.DataFrame(dict(fips=fips, bang=bang, division=vung, vi_do=lat, kinh_do=lon)).to_csv(R / "hat.csv", index=False); np.savez(R / "G30.npz", G=G, nam=np.arange(1981, 2026), mua_z=mua, N30=N30)
    viet = lambda f, o: json.dump(o, open(R / f, "w", encoding="utf-8"), ensure_ascii=False); viet("don_vi.json", dict(do_ngay_1C=D1C, ngay_gt30_1C=9.0, nam_dau=1981, nam_cuoi=1994, cach_tinh="dữ liệu giả", du_lieu_gia=True)); viet("quan_tinh_nong.json", dict(nam_cuoi=2025, ghi_chu="dữ liệu giả, không đo"))
    viet("hang_so.json", dict(nam_nen=[1991, 1993], nam_thoi_tiet=[1981, 1994], nam_don_vi=[1981, 1994], nguong_chinh=29, don_vi_mua="100mm", mua_tru_trung_binh=True, trong_so_tre=1, ct_truoc_chuan_hoa=True, du_lieu_gia=True))
    nuoi = np.isin(bang, ["TX", "OK", "NE"]); cs = np.where(nuoi, rng.uniform(0, .2, nC), rng.uniform(.1, .9, nC)); cs[rng.random(nC) < .2] = np.nan
    theo = {b: np.where(bang == b)[0] for b in BANG}; cb = [b for b in BANG if b not in ("CT", "RI")]; soc = dict(zip(V, ar(rng, qt_soc, (len(V), 40)))); HANG, Wd, Wr, Wc, NUA, MOT, MUC, DE, PHU = ([] for _ in range(9))
    for i in range(NB):
        b = "CT" if i % 40 == 7 else "RI" if i % 200 == 9 else cb[i % len(cb)]; c = rng.choice(theo[b], size=rng.choice([1, 2, 3], p=[.5, .3, .2]), replace=False); w1, w2 = (np.sort(rng.dirichlet(np.ones(len(c))))[::-1] for _ in range(2)); doi = int(rng.integers(1997, 2020))
        vao = 1990 if rng.random() < .65 else int(rng.integers(1991, 2016)); ra = 2024 if rng.random() < .7 else int(rng.integers(vao + 6, 2026)); khong = rng.random() < .22; f = 0.0 if khong else float(rng.beta(.9, 3)); O = float(np.exp(rng.normal(11, .8))); A = O * f / (1 - f); tn = rng.normal(); nh_ct = b == "MA" and rng.random() < .35; X = {}
        for t in range(vao, min(ra, 2025) + 1):
            m = list(zip(c, w1 if t < doi else w2))
            if nh_ct and t > 2000: m = [(k, .9 * v) for k, v in m] + [(theo["CT"][1], .1)]
            k = np.array([a for a, _ in m]); v = np.array([a for _, a in m]); v = v / v.sum(); h = float(v @ Gd[k, t - 1981])
            if t > vao:
                A *= np.exp(((chung + rieng * 10 * f) * h + rng.normal(1, 8)) / 100); O *= np.exp(rng.normal(4, 5) / 100)
                if A == 0 and rng.random() < .01: A = .004 * O
                elif 0 < A < .01 * O and rng.random() < .04: A = 0.0
            if t > vao and rng.random() < .004: continue                                       # đứt năm: không có báo cáo
            ta = (A + O) / .6 * np.exp(rng.normal(0, .02)); s = soc[BANG[b][1]][t - 1990]
            X[t] = dict(k=k, v=v, A=np.nan if rng.random() < .004 else A, TL=A + O, ta=ta, liq=.3 + .02 * tn + rng.normal(0, .02), cb=0 if rng.random() < .02 else 1, mua=float(v @ mua[k, t - 1981]), mua2=float(v @ mua[k, t - 1981] ** 2), hq=c[0], npl=max(0, 120 + 40 * s + rng.normal(0, 60)), nn=max(0, 150 + 60 * s + rng.normal(0, 120)), nco=25 + 12 * s + rng.normal(0, 20))
        co = [t for t in sorted(X) if X[t]["A"] == X[t]["A"]]; ty = lambda t: X[t]["A"] / X[t]["TL"]
        def nen(tu): d = next(([t, t + 1, t + 2] for t in co if t >= tu and t + 1 in co and t + 2 in co), []); return (d[0], d[-1], float(np.mean([ty(t) for t in d])), float(np.mean([np.log(X[t]["ta"]) for t in d])), float(np.mean([X[t]["liq"] for t in d]))) if len(d) == 3 else (np.nan,) * 5
        n1, n2, n3, n4 = nen(1991), nen(1992), nen(2006), nen(1997); C0 = None; hq = c[0]; [u.append(dict(cert=7000 + i, FS=n[2], z_quy_mo=n[3] - 11.6, z_thanh_khoan=(n[4] - .3) / .03, z_vi_do=(lat[hq] - 37) / 4, nen_nam_dau=n[0], nen_nam_cuoi=n[1])) for u, n in ((NUA, n3), (MOT, n4))]
        for t in sorted(X):
            x, y = X[t], X.get(t - 1); MUC.append(dict(cert=7000 + i, year=t, cb=x["cb"], thuong_mai=1, TL=x["TL"], A=np.nan if t == 2025 else x["A"], O=np.nan if t == 2025 else x["TL"] - x["A"], xoa_no_rong=x["nco"] * y["TL"] / 1e4 if y else np.nan))
            if t == 2025: DE.append(dict(cert=7000 + i, year=t, A=x["A"], O=x["TL"] - x["A"]))
            if not 1995 <= t <= 2024: continue
            tr = y or dict(A=np.nan, TL=np.nan, ta=np.nan, liq=np.nan, cb=np.nan); r = {}; ld = ""
            for dk, l in ((b == "CT", 0), (nh_ct and t > 2000, 1), (y is None, 2), (y is not None and tr["cb"] == 0, 3), (np.isnan(x["A"]) or np.isnan(tr["A"]), 4), (not n1[1] < t - 1, 5)):
                if dk: ld = LY_DO[l]; break
            if C0 is None and not ld: q = ~np.isnan(cs[x["k"]]); C0 = (float(x["v"][q] @ cs[x["k"]][q] / x["v"][q].sum()) if q.any() else np.nan, float(x["v"][q].sum()))
            A1, A0, O1, O0 = x["A"], tr["A"], x["TL"] - x["A"], tr["TL"] - tr["A"]; lg = lambda p, q: 100 * np.log(p / q) if p > 0 and q > 0 else np.nan; tt = "thieu" if np.isnan(A1) or np.isnan(A0) else f"{'duong' if A0 > 0 else '0'}-{'duong' if A1 > 0 else '0'}"; j = len(HANG); Wr += [j] * len(x["k"]); Wc += list(x["k"]); Wd += list(x["v"])
            HANG.append(dict(cert=7000 + i, rssdid=90000 + i, year=t, hq_state=b, hq_fips=fips[hq], division=BANG[b][1], cb_l1=tr["cb"], vao_mau=int(not ld), ly_do_loai=ld, SHR=100 * A1 / x["TL"], SHR_l1=100 * A0 / tr["TL"], DSHR=100 * (A1 / x["TL"] - A0 / tr["TL"]), A=A1, A_l1=A0, O=O1, O_l1=O0, TL=x["TL"], TL_l1=tr["TL"],
                             DLA=lg(A1, A0), DLO=lg(O1, O0), DLR=lg(A1, A0) - lg(O1, O0), trang_thai_A=tt, NPL_tong=x["npl"] if y else np.nan, NPL_nn=x["nn"] if A0 > 0 else np.nan, NCO=x["nco"] if y else np.nan, FS=n1[2], quy_mo_nen=n1[3] - 11.6, thanh_khoan_nen=n1[4], vi_do=lat[hq], z_quy_mo=n1[3] - 11.6, z_thanh_khoan=(n1[4] - .3) / .03, z_vi_do=(lat[hq] - 37) / 4,
                             nen_nam_dau=n1[0], nen_nam_cuoi=n1[1], FS_9294=n2[2], log_ts_l1=np.log(tr["ta"]), thanh_khoan_l1=tr["liq"], du_no_ts_l1=tr["TL"] / tr["ta"], mua_z=x["mua"], mua_z2=x["mua2"], C0=(C0 or (np.nan, np.nan))[0], C0_chac=(C0 or (np.nan, np.nan))[1], FS_t4_t2=float(np.mean([ty(q) for q in (t - 4, t - 3, t - 2)])) if all(q in co for q in (t - 4, t - 3, t - 2)) else np.nan)); c0, ch = C0 or (np.nan, np.nan); gop = min(max((c0 if ch > 0 else .35) + .06 * np.sin(i), 0), 1); PHU.append(dict(cert=7000 + i, year=t, ct_tru_so=int(b == "CT"), ct_tien_gui=int(b == "CT" or nh_ct and t > 2000), C0_gop=gop, C0_gop_chac=1.0, C0_thap=c0 * (1 - .05 * (i % 3)), C0_cao=min(c0 * (1 + .04 * (i % 4)), 1) if ch > 0 else np.nan, C0_hai_dau_chac=min(ch + .1, 1) if ch > 0 else 0.0, bo_cot_nn="thường" if t <= 2000 and i % 3 == 0 else "nhỏ", tp_sxnn_l1=.45 * A0 / tr["TL"]))
    pd.DataFrame(HANG).to_parquet(R / "bang30.parquet"); [pd.DataFrame(v).to_parquet(R / f) for v, f in ((NUA, "nen_nua_sau.parquet"), (MOT, "nen_tu_2001.parquet"), (MUC, "muc_nam.parquet"), (DE, "de_danh_2025.parquet"), (PHU, "co_phu.parquet"))]; sp.save_npz(R / "W30.npz", sp.csr_matrix((Wd, (Wr, Wc)), shape=(len(HANG), nC))); bam = {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(R.iterdir()) if f.name not in ("NGUON.json", "DU_LIEU_GIA.txt")}; viet("NGUON.json", dict(ma_lan_chay="gia_" + hashlib.sha256(repr(bam).encode()).hexdigest()[:12], du_lieu_gia=True, tep_ra=bam)); return dict(R18_RA=str(R), RQ3_SELFTEST="1")


if __name__ == "__main__":
    a = sys.argv; print("\n".join(f"export {k}='{v}'" for k, v in tao(a[1], NB=int(a[2]) if len(a) > 2 else 420, chung=float(a[3]) if len(a) > 3 else -1.0, rieng=float(a[4]) if len(a) > 4 else -.6, qt=float(a[5]) if len(a) > 5 else .2, seed=int(a[6]) if len(a) > 6 else 5).items()))
