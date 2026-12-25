"""Bước 3 — CÁI GÌ SỐNG SÓT. Tỷ trọng cho vay nông nghiệp có thật sự giảm sau năm nóng, khi cho vùng ngô–đậu tương phản ứng riêng với nhiệt?
Hai mẫu: 2007–2024 (kết quả −0,118) và 1995–2006 (kết quả −0,102). Kèm luôn kiểm toán chính thiết kế của nhóm (E): SE thông thường của ta báo động giả bao nhiêu?"""
import zipfile
import numpy as np, pandas as pd
from fa_core import *

R1 = dict(theta=-0.11778470, n=97525); J07 = dict(theta=-0.10243164, n=90887)                       # repo: R1_results.csv; J07_result.json
SOB = ["year", "st", "stab", "cty", "ctyname", "cmd", "cmdname", "plan", "planab", "covcat", "delivery", "covlevel", "pol_sold", "pol_prem", "pol_ind", "units_prem", "units_ind", "qtype", "netq"]


def corn_soy():
    """Tỷ trọng ngô (0041) + đậu tương (0081) trong diện tích bảo hiểm 1995–1998 của hạt: đo TRƯỚC cả hai mẫu trừ bốn năm đầu 1995–98. Gồm mọi loại bảo hiểm (cả mã L mà r7 bỏ sót)."""
    A = []
    for y in range(1995, 1999):
        p = sobcov_path(y)
        if p is None: sys.exit(f"DỪNG: thiếu sobcov_{y}.zip. Đã tìm ở:\n  " + "\n  ".join(map(str, RMA_DIRS)))
        z = zipfile.ZipFile(p); d = pd.read_csv(z.open([n for n in z.namelist() if not n.endswith("/")][0]), sep="|", header=None, dtype=str, encoding="latin1", usecols=range(len(SOB)))
        d.columns = SOB; d = d.apply(lambda c: c.str.strip()); d = d[(d.cty != "999") & d.qtype.str.lower().str.startswith("acre", na=False)]
        A.append(pd.DataFrame(dict(fips=d.st.str.zfill(2) + d.cty.str.zfill(3), a=pd.to_numeric(d.netq, errors="coerce").fillna(0), cs=d.cmd.str.zfill(4).isin(["0041", "0081"]))))
    d = pd.concat(A); g = d.groupby("fips").a.sum(); c = d[d.cs].groupby("fips").a.sum().reindex(g.index).fillna(0)
    return (c / g)[g >= 4000]                                                                        # ≥ 1.000 acre/năm


def bank_share(B, W, cty, cs):
    """Gộp về ngân hàng theo trọng số tiền gửi ở năm đầu của ngân hàng trong mẫu; cần ≥ 50% trọng số nằm ở hạt có số."""
    v = cs.reindex(cty).to_numpy(float); has = ~np.isnan(v); f = B.reset_index().sort_values(["idrssd", "year"]).drop_duplicates("idrssd"); Wf = W[f["index"].to_numpy()]
    tot = np.asarray(Wf.sum(1)).ravel(); den = Wf @ has.astype(float); x = np.where(den >= .5 * np.where(tot > 0, tot, 1), (Wf @ np.where(has, v, 0)) / np.where(den > 0, den, 1), np.nan)
    return B.idrssd.map(pd.Series(x, index=f.idrssd)).to_numpy()


def levels():
    c = ["farmland_loans_kusd", "ag_production_loans_kusd", "total_loans_kusd"]
    a = pd.read_parquet(P("cr"), columns=["idrssd", "year"] + c); b = pd.read_parquet(P("phase1"), columns=["idrssd", "year"] + c)
    L = pd.concat([a[a.year <= 2004], b[b.year >= 2005]]); L["idrssd"] = pd.to_numeric(L.idrssd).astype("int64").astype(str); L = L.drop_duplicates(["idrssd", "year"], keep="last").set_index(["idrssd", "year"])
    return pd.DataFrame(dict(AG=L[c[:2]].sum(axis=1, min_count=2), TL=L.total_loans_kusd))


def add_y(B, L):
    at = lambda k: L.reindex(pd.MultiIndex.from_arrays([B.idrssd, B.year + k])).reset_index(drop=True); a, b = at(0), at(-1); pos = lambda x: x.where(x > 0)
    B["SHR"] = 100 * (a.AG / pos(a.TL) - b.AG / pos(b.TL)); B["LAG"] = 100 * (np.log(pos(a.AG)) - np.log(pos(b.AG)))


def job(B, heatf, y, years, seed, spec, sample=None, R=None, ses=False):
    """spec: 'goc' (như bài), 'gon' (+ H×C̃, H×C̃×FS10, năm×{C̃, C̃×FS10}), 'nang' (+ H×C̃ × cả năm cột). Hệ số chính = β2 tại C̃ trung bình CÂN THEO FarmShare."""
    s = B[B.year.isin(years)].dropna(subset=[y, "heat", "ppt_season_z"] + CTRL + LIN)
    if sample is not None: s = s[s.index.isin(sample)]
    if spec != "goc": s = s[s.C.notna()]
    s = s.copy(); s["y"] = winsor(s[y]); yr = s.year.to_numpy(); L4 = [s[m].to_numpy(float) for m in LIN]; FS = L4[0]; bases = list(L4); mods = [("H", np.ones(len(s)), L4 + [np.ones(len(s))])]
    cbar = np.nan
    if spec != "goc":
        u = s.drop_duplicates("idrssd"); C = ((s.C - u.C.mean()) / u.C.std()).to_numpy(); bases += [C, C * FS]; cbar = float((C * FS).sum() / FS.sum())
        mods.append(("HC", C, [FS, np.ones(len(s))] if spec == "gon" else L4 + [np.ones(len(s))]))
    Z = np.column_stack([s[RAIN + CTRL].to_numpy(float), year_x(yr, bases)]); hf = heatf(s)
    X = lambda pm: (lambda h: np.column_stack([h * m * q for _, m, qs in mods for q in qs]))(hf(pm)); k = sum(len(q) for *_, q in mods)
    c = np.zeros(k); c[0] = 1; c0 = c.copy()
    if spec != "goc": c[5] = cbar
    fit = Fit(Absorb(s.idrssd, s.div_year, Z), s.y.to_numpy(), c, SEs(s) if ses else None); PI = pis(seed, R or R_PERM, years)
    def gen():
        yield X(IDENT)
        for pm in PI: yield X(pm)
    b, rss, se = fit.many(gen(), batch=6); th = b @ c; r = summary(th[0], rss[0], th[1:], rss[1:]); a0 = b @ c0
    r.update(y=y, dac_ta=spec, n=len(s), so_NH=s.idrssd.nunique(), nam=f"{yr.min()}–{yr.max()}", C_can_FS=cbar, beta2_tai_C_TB_khong_can=float(a0[0]), p_tai_C_TB_khong_can=float((1 + (np.abs(a0[1:]) >= abs(a0[0])).sum()) / len(a0)),
             he_so_H_FS10_C=float(b[0, 5]) if spec != "goc" else np.nan, p_H_FS10_C=float((1 + (np.abs(b[1:, 5]) >= abs(b[0, 5])).sum()) / len(b)) if spec != "goc" else np.nan)
    return r, th, se, fit, s


def main():
    guard_plan(); cs = corn_soy(); L = levels(); M = Main(); rows, draws = [], {}
    B, Y1 = M.B, list(range(2007, 2025)); add_y(B, L); B["C"] = bank_share(B, M.W, M.cty, cs); ME = Early(); E, Y2 = ME.B, list(range(1995, 2007)); add_y(E, L); E["C"] = bank_share(E, ME.W, ME.cty, cs)
    raw1, dev1 = (lambda s: M.fp(s)), (lambda s: M.fp(s, center=Y1)); gates = {}
    for lab, BB, hf, years, ref, seed in (("2007–2024", B, raw1, Y1, R1, SEED_MAIN), ("1995–2006", E, (lambda s: ME.fp(s)), Y2, J07, SEED_E41)):
        r, *_ = job(BB, hf, "SHR", years, seed, "goc", R=20); gates[lab] = dict(theta=r["theta"], n=r["n"], ref=ref, dat=bool(abs(r["theta"] - ref["theta"]) <= .003)); log(f"cổng {lab}: {r['theta']:.5f} (cũ {ref['theta']:.5f}), n {r['n']} (cũ {ref['n']})")
    save("S3_cong.json", gates)
    if not all(g["dat"] for g in gates.values()) and os.environ.get("RQ3_SELFTEST") != "1": sys.exit("DỪNG: không tái tạo được −0,118 hoặc −0,102. Gửi S3_cong.json và RUN_LOG.txt.")
    for lab, BB, hf, years, seed in (("2007–2024", B, dev1, Y1, SEED_MAIN), ("1995–2006", E, (lambda s: ME.fp(s, center=Y2)), Y2, SEED_E41)):
        inC = BB.index[BB.C.notna()]
        for y in ("SHR", "LAG"):
            for spec, smp, ten in (("goc", None, "như bài"), ("goc", inC, "như bài, mẫu có số liệu cây trồng"), ("gon", None, "+ ngô–đậu tương (gọn, CHÍNH)"), ("nang", None, "+ ngô–đậu tương (nặng)")):
                audit = lab == "2007–2024" and y == "SHR" and spec == "goc" and smp is None
                r, th, se, fit, s = job(BB, hf, y, years, seed, spec, smp, ses=audit); r.update(mau=lab, ten=ten); rows.append(r); draws[(lab, y, ten)] = (th, r["sd_adj"]); save("S3_song_sot.csv", pd.DataFrame(rows))
                log(f"{lab} {y} {ten}: β2 {r['theta']:+.3f}, p tráo {r['p_RI']:.3f}, n {r['n']}")
                if audit:
                    T = np.abs(th[:, None] / se); save("S3_kiem_toan_nhom.csv", pd.DataFrame([dict(thiet_ke="E", kieu_SE=nm, ty_le_bao_dong_gia=float((T[1:, j] > fit.ses.crit[j]).mean()), t_that=float(th[0] / se[0, j]), nguong_t_dung=float(np.quantile(T[1:, j], .95))) for j, nm in enumerate(fit.ses.names)]))
    pool = []
    for y in ("SHR", "LAG"):
        for ten in ("như bài", "+ ngô–đậu tương (gọn, CHÍNH)", "+ ngô–đậu tương (nặng)"):
            (a, sa), (b, sb) = draws[("2007–2024", y, ten)], draws[("1995–2006", y, ten)]; w = np.array([1 / sa ** 2, 1 / sb ** 2]); w /= w.sum(); t = w[0] * a + w[1] * b
            pool.append(dict(y=y, ten=ten, beta2_gop=t[0], sd=float(t[1:].std(ddof=1)), p_trao=float((1 + (np.abs(t[1:]) >= abs(t[0])).sum()) / len(t)), trong_so_mau_chinh=w[0]))
    save("S3_gop.csv", pd.DataFrame(pool)); g = pd.DataFrame(rows); K = lambda lab: g[(g.mau == lab) & (g.y == "SHR") & (g.dac_ta == "gon")].iloc[0]; m, e = K("2007–2024"), K("1995–2006"); pg = pool[1]
    kq = "SỐNG SÓT" if m.theta < 0 and m.p_RI <= .05 and e.theta < 0 and pg["p_trao"] <= .05 else "MỘT PHẦN" if pg["beta2_gop"] < 0 and pg["p_trao"] <= .10 else "KHÔNG SỐNG SÓT"
    save("S3_quyet_dinh.json", dict(quyet_dinh=kq, chinh=dict(beta2=m.theta, p=m.p_RI), mau_1995_2006=dict(beta2=e.theta, p=e.p_RI), gop=pg)); log(f"== cho vay nông nghiệp giảm: {kq}")


if __name__ == "__main__": main()
