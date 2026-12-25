"""4_dung_VW.py — dựng lại Vollmar & Wening (2024), Bảng 4 cột 1 và cột 2.

Thứ tự bắt buộc:
  1. dựng mẫu theo từng cách hiểu, in bảng mẫu (số quan sát, trung bình, độ lệch chuẩn);
  2. chọn bản chính chỉ bằng các số đó, ghi lựa chọn xuống CHON_VW.json kèm giờ và mã băm. Trước lúc đó không hàm nào chịu tính hệ số nóng;
  3. rồi mới hồi quy, xếp nhãn B, C hoặc D so với số in trong bài. Nhãn chỉ để đọc, không chặn bước 6 và 7 (SUA_DOI.md, V4).
Bản chính = cách ĐẦU TIÊN qua mức A theo thứ tự ở mục 2.2 của THIET_KE.md; các cách khác cũng qua mức A được chạy để báo hết.
Không cách nào qua mức A: lấy cách gần nhất, đo bằng trung bình của (độ lệch / dung sai), nhãn "mẫu chưa khớp", và KHÔNG mở hệ số của cách nào khác. Không bao giờ chọn bằng hệ số.

Các cách hiểu được thử (nhiều nhất 12, mọi cách đều ghi vào CACH_HIEU.csv, kể cả cách bị loại):
  dòng 1 (định nghĩa nợ xấu, cuối năm): a, b, c của thiết kế; thêm d, f do người A thấy khi mở tệp thật
  dòng 2 (quý nào): trung bình bốn quý, với định nghĩa gần nhất ở dòng 1
  các dòng sau đổi từng cái một trên định nghĩa đã chọn: trụ sở năm t−1; cắt đuôi trước khi lọc; vốn theo tỷ lệ FDIC; vốn theo tỷ lệ FDIC kể cả số 0; bỏ Connecticut
  cuối cùng: ghép cách gần nhất của từng dòng
"Gần nhất" luôn đo bằng số quan sát và thống kê mô tả mà cột "Phân xử bằng" của thiết kế chỉ định.
Mẫu ban đầu (143.126 dòng ở Bảng 1 của bài): trụ sở ở 48 bang hoặc DC, bỏ lớp NC (không có bảo hiểm), tức mau_vw = 1. Người A đếm ra đúng 143.125 dòng, 10.326 ngân hàng (GIAO_DIEN.md).
Bỏ Connecticut: bản đồ hạt từ 2022 dùng 9 vùng quy hoạch mới, không khớp mã cũ của FDIC, nên bài có thể đã mất các dòng này (cột ghep = 1 trong nhiet_prism).
Lạm phát lõi hay chung: chọn theo độ lệch chuẩn (bài: 0,48), không tính là một bản riêng vì không đụng tới mẫu và cột 2."""
import sys, time
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import loi as L

NAM_VW = (2002, 2021); TOI_DA = 12
CACH0 = dict(nx="a", quy="q4", tru_so="t", cat="sau", von="thieu", ct="ghep")
NGHIA = dict(nx=dict(a="quá hạn ≥ 90 ngày + ngừng tính lãi", b="(a) + bất động sản siết nợ", c="(b) + quá hạn 30–89 ngày", d="(a) + quá hạn 30–89 ngày", f="tổng tài sản không sinh lời do FDIC cộng"), quy=dict(q4="cuối năm", tb4="trung bình bốn quý"),
             tru_so={"t": "trụ sở năm t", "t-1": "trụ sở năm t−1"}, cat=dict(sau="cắt đuôi sau khi lọc", truoc="cắt đuôi trước khi lọc"), von=dict(thieu="thiếu tài sản có rủi ro thì bỏ dòng", fdic="tỷ lệ vốn FDIC tính sẵn", id="tỷ lệ vốn FDIC tính sẵn, kể cả số 0"),
             ct=dict(ghep="Connecticut: ghép nhiệt từ vùng quy hoạch mới", bo="bỏ Connecticut"))
NGAN_HANG = ["npl", "npl_tre", "roa", "von", "cho_vay", "tang_no", "du_phong"]                    # các biến bị cắt đuôi 1% và 99%
KIEM_SOAT = ["roa", "von", "npl_tre", "cho_vay", "tang_no", "du_phong", "gdp", "that_nghiep"]     # tám biến của cột 2; cột 1 thêm lạm phát


def doc_bang(): return {k: L.doc(k) for k in ("vw_nam", "vi_mo", "cpi_nam", "nhiet_prism")}


def tra_nam(d, cot):
    """Hàm lấy giá trị của cùng ngân hàng ở năm nam − k (thiếu thì trống)."""
    khoa = d.cert.to_numpy("int64") * 10000 + d.nam.to_numpy("int64"); x = np.argsort(khoa); kx = khoa[x]
    if (np.diff(kx) == 0).any(): raise ValueError("bảng ngân hàng có dòng trùng cert và năm")
    def lay(c, k, tai=None):
        q = (khoa if tai is None else tai) - k; i = np.searchsorted(kx, q).clip(0, len(kx) - 1); ok = kx[i] == q; v = d[c].to_numpy()[x[i]]
        return np.where(ok, v, np.nan) if v.dtype.kind in "fib" else np.where(ok, v, None)
    return lay


def ty_le_no_xau(v, nx, quy, lay=None):
    """Nợ xấu toàn ngân hàng theo VW: 100 × tài sản không sinh lời năm t / dư nợ năm t−1 (%), và cùng số đó của năm trước."""
    lay = lay or tra_nam(v, None); c = f"nx_{nx}_{quy}"; return 100 * v[c].to_numpy(float) / lay("du_no", 1), 100 * lay(c, 1) / lay("du_no", 2)


def bien_ngan_hang(v, cach):
    """Mọi biến ngân hàng của VW, chưa lọc, chưa cắt đuôi. Đơn vị %."""
    lay = tra_nam(v, None); d = pd.DataFrame(dict(cert=v.cert, nam=v.nam, cb=v.cb, fips=v.fips.to_numpy(object) if cach["tru_so"] == "t" else lay("fips", 1)))
    d["fips_bea"] = (v.fips_bea.to_numpy(object) if cach["tru_so"] == "t" else lay("fips_bea", 1)) if "fips_bea" in v else d.fips
    d["npl"], d["npl_tre"] = ty_le_no_xau(v, cach["nx"], cach["quy"], lay); d["roa"] = 100 * v.lai.to_numpy() / v.ts_bq.to_numpy()
    d["von"] = 100 * v.von1.to_numpy() / v.rwa.to_numpy() if cach["von"] == "thieu" else v["von1_rwa_fdic" if cach["von"] == "fdic" else "von1_rwa_id"].to_numpy(float)
    d["cho_vay"] = 100 * lay("du_no", 1) / lay("ts", 2); d["tang_no"] = 100 * (v.du_no.to_numpy() / lay("du_no", 1) - 1); d["du_phong"] = 100 * lay("du_phong", 1) / lay("du_no", 2); return d


def ghep_vi_mo(d, vm):
    """GDP và thất nghiệp của hạt trụ sở, năm t. Bảng vi_mo đã có dòng cho từng hạt thật; hạt không thấy thì thử mã gộp của BEA."""
    s = vm.drop_duplicates(["fips", "nam"]).set_index(["fips", "nam"])
    for c in ("gdp_tt", "that_nghiep"):
        x = s[c].reindex(pd.MultiIndex.from_arrays([d.fips, d.nam])).to_numpy(float); y = s[c].reindex(pd.MultiIndex.from_arrays([d.fips_bea, d.nam])).to_numpy(float); d[{"gdp_tt": "gdp"}.get(c, c)] = np.where(np.isnan(x), y, x)
    return d


def dung_mau(B, cach, nam=NAM_VW):
    """Mẫu hồi quy của VW theo một cách hiểu. Trả (mẫu, số đếm từng bước lọc như Bảng 1 của bài)."""
    v = B["vw_nam"]; h = B["nhiet_prism"]; h = h[h.ghep == 0] if cach["ct"] == "bo" else h; d = ghep_vi_mo(bien_ngan_hang(v, cach), B["vi_mo"])      # biến năm trước lấy từ MỌI ngân hàng, rồi mới lọc mẫu
    d = d[d.nam.between(*nam) & ((v.mau_vw == 1).to_numpy() if "mau_vw" in v else True)].copy(); d["nong"] = h.set_index(["fips", "nam"]).ngay30.reindex(pd.MultiIndex.from_arrays([d.fips, d.nam - 1])).to_numpy(float); c = B["cpi_nam"].set_index("nam"); d["lp_loi"], d["lp_chung"] = c.lp_loi.reindex(d.nam).to_numpy(float), c.lp_chung.reindex(d.nam).to_numpy(float)
    d = d.replace([np.inf, -np.inf], np.nan); dem = [("đầu", len(d), d.cert.nunique())]
    if cach["cat"] == "truoc":
        for x in NGAN_HANG: d[x] = L.cat_duoi(d[x])
    d = d[d.cb == 1]; dem.append(("cộng đồng", len(d), d.cert.nunique())); can = NGAN_HANG + ["gdp", "that_nghiep", "nong", "lp_loi", "lp_chung"]; trong = {x: int(d[x].isna().sum()) for x in can}; d = d.dropna(subset=can); dem.append(("đủ dữ liệu", len(d), d.cert.nunique()))
    if cach["cat"] == "sau":
        for x in NGAN_HANG: d[x] = L.cat_duoi(d[x])
    return d.drop(columns=["cb", "fips_bea"]).sort_values(["cert", "nam"], ignore_index=True), dict(buoc=dem, trong=trong)


def bang_mau(m, dem, g):
    """Bảng mẫu so với bài. Chỉ n, nợ xấu và ngày nóng quyết mức A; các biến khác in để đọc."""
    f = L.dong_A; lp = "lp_loi" if abs(m.lp_loi.std() / g["khac"]["lam_phat"][1] - 1) <= abs(m.lp_chung.std() / g["khac"]["lam_phat"][1] - 1) else "lp_chung"
    r = [f("số quan sát", g["n"], len(m), L.NGUONG_N), f("nợ xấu, trung bình", g["npl"][0], m.npl.mean(), L.NGUONG_TB), f("nợ xấu, độ lệch chuẩn", g["npl"][1], m.npl.std(), L.NGUONG_DLC), f("ngày nóng, trung bình", g["nong"][0], m.nong.mean(), L.NGUONG_TB), f("ngày nóng, độ lệch chuẩn", g["nong"][1], m.nong.std(), L.NGUONG_DLC),
         f("nợ xấu, trung vị", g["npl"][2], m.npl.median(), L.NGUONG_TB, False), f("số ngân hàng", g["so_nh"], m.cert.nunique(), L.NGUONG_N, False)]
    for x, (a, b) in g["khac"].items(): c = m[lp if x == "lam_phat" else x]; r += [f(f"{x}, trung bình", a, c.mean(), L.NGUONG_TB, False), f(f"{x}, độ lệch chuẩn", b, c.std(), L.NGUONG_DLC, False)]
    if "loai_khong_cong_dong" in g:
        b = dem["buoc"]; r += [f("dòng ban đầu", g["n_dau"], b[0][1], L.NGUONG_N, False), f("dòng loại vì không phải cộng đồng", g["loai_khong_cong_dong"][0], b[0][1] - b[1][1], None, False), f("dòng loại vì thiếu dữ liệu", g["loai_thieu"][0], b[1][1] - b[2][1], None, False)]
    return r, lp


def diem(b, chi_tieu):
    """Độ lệch lớn nhất, tính theo số lần ngưỡng của mức A. Càng nhỏ càng gần bài. Chỉ dùng số mô tả."""
    d = b.set_index("chi_tieu"); return max(abs(d.loc[c, "lech_pt"]) / d.loc[c, "nguong_pt"] for c in chi_tieu)


def thu_cac_cach(B, g, noi=print):
    """Thử lần lượt các cách hiểu. Chỉ dựng mẫu và tính thống kê mô tả, không có hồi quy nào ở đây."""
    da = []; KQ = ["nợ xấu, trung bình", "nợ xấu, độ lệch chuẩn", "nợ xấu, trung vị"]; SO = [f"{x}, độ lệch chuẩn" for x in ("roa", "von", "cho_vay", "tang_no", "du_phong")] + ["nợ xấu, độ lệch chuẩn"]; VON = ["số quan sát", "von, trung bình", "von, độ lệch chuẩn"]; HAT = ["số quan sát", "số ngân hàng"]
    def thu(cach, vi):
        cu = next((x for x in da if x["cach"] == cach), None)
        if cu: return cu
        if len(da) >= TOI_DA: raise RuntimeError("vượt quá 12 cách hiểu")
        m, dem = dung_mau(B, cach); r, lp = bang_mau(m, dem, g); b, qua, lech = L.xet_muc_A(r); x = dict(stt=len(da) + 1, cach=cach, vi=vi, mau=m, dong=m[["cert", "nam"]], bang=b, qua=qua, ve=None, lech=lech, lp=lp, dem=dem); da.append(x)
        noi(f"  cách {x['stt']:2d} [{vi}] n = {len(m):,}; nợ xấu {m.npl.mean():.4f} ({m.npl.std():.4f}); ngày nóng {m.nong.mean():.2f} ({m.nong.std():.2f}) → " + ("QUA mức A" if qua else f"KHÔNG qua mức A, lệch đầu tiên: {lech}")); return x
    co_the = lambda dong, v: {"id": "von1_rwa_id" in B["vw_nam"], "bo": bool((B["nhiet_prism"].get("ghep", pd.Series([0])) == 1).any())}.get(v, True)
    co = [t for t in "abcdf" if f"nx_{t}_q4" in B["vw_nam"]]; r1 = [thu({**CACH0, "nx": t}, f"nợ xấu ({t})") for t in co]; c = dict(min(r1, key=lambda x: diem(x["bang"], KQ))["cach"])
    c = dict(min([next(x for x in da if x["cach"] == c), thu({**c, "quy": "tb4"}, "trung bình bốn quý")], key=lambda x: diem(x["bang"], KQ))["cach"]); nen = next(x for x in da if x["cach"] == c); cuoi = dict(c)
    for dong, lua, ct in (("tru_so", ["t-1"], ["số quan sát"]), ("cat", ["truoc"], SO), ("von", ["fdic", "id"], VON), ("ct", ["bo"], HAT)):
        ds = [nen] + [thu({**c, dong: v}, NGHIA[dong][v]) for v in lua if co_the(dong, v)]; cuoi[dong] = min(ds, key=lambda x: diem(x["bang"], ct))["cach"][dong]
    thu(cuoi, "ghép cách gần nhất của từng dòng"); return da


def hoi_quy_bang4(x, cot, lp=None):
    """Bảng 4: cột 1 chỉ hiệu ứng ngân hàng, có lạm phát; cột 2 thêm hiệu ứng năm, bỏ lạm phát. Cụm theo ngân hàng. Đòi vé của đúng mẫu này."""
    m = x["mau"]; bien = ["nong"] + KIEM_SOAT + ([lp or x["lp"]] if cot == 1 else []); r = L.hoi_quy(x["ve"], m, m.npl.to_numpy(), m[bien].to_numpy(float), ["lam_phat" if b.startswith("lp_") else b for b in bien], nam_fe=cot == 2); return r, r.se("nh")


def so_voi_bai(r, se, g, cot, mau=""):
    """So từng hệ số với bài, rồi xếp hạng hệ số nóng. Điều kiện kèm của mức B: NPL năm trước trong ±0,02 và ROA trong ±0,03."""
    goc = g[f"cot{cot}"]; t = [dict(hoi_quy=f"cot{cot}", bien=c, he_so=float(b), se=float(s), goc=goc[c][0], se_goc=goc[c][1], lech_theo_se_goc=float((b - goc[c][0]) / goc[c][1])) for c, b, s in zip(r.ten, r.b, se)]; d = {z["bien"]: z for z in t}
    them = abs(d["npl_tre"]["he_so"] - goc["npl_tre"][0]) <= g["le_npl_tre"] and abs(d["roa"]["he_so"] - goc["roa"][0]) <= g["le_roa"]
    h, vi = L.xep_hang(d["nong"]["he_so"], d["nong"]["se"], goc["nong"], g["khoang_B"][f"cot{cot}"], them, mau); return t, h, vi


def lech_dau_tien(t, g):
    """Khi không đạt mức B: hệ số đầu tiên lệch quá một sai số chuẩn của bài, theo thứ tự biến kiểm soát trước, nóng sau."""
    for z in sorted(t, key=lambda z: z["bien"] == "nong"):
        if abs(z["lech_theo_se_goc"]) > 1: return f"{z['hoi_quy']}, {z['bien']}: bài {z['goc']:g}, dựng {z['he_so']:.4g}"
    return ""


def chay(B=None, g=None, noi=print, ghi=True):
    B, g = B or doc_bang(), g or L.dich("VW"); noi(f"VW: bảng mẫu của từng cách hiểu (chưa có hồi quy nào). Số in trong bài: {L.nguon_so_goc()}"); da = thu_cac_cach(B, g, noi)
    chinh, mo = L.chot_cach("VW", da, ("vw_nam", "vi_mo", "cpi_nam", "nhiet_prism")); khop = chinh["qua"]; nhan = "mẫu khớp" if khop else "mẫu chưa khớp"          # từ đây mới có vé
    noi(f"\nĐÃ CHỐT cách {chinh['stt']} [{chinh['vi']}] và ghi vào CHON_VW.json lúc {time.strftime('%H:%M:%S')}: {nhan}" + ("" if khop else f", chỗ lệch đầu tiên: {chinh['lech']}; đây là cách gần bài nhất theo số dòng và thống kê mô tả"))
    noi("BẢNG MẪU của cách đã chốt\n" + chinh["bang"].to_string(index=False, float_format=lambda v: f"{v:,.4g}")); noi("Các bước lọc: " + "; ".join(f"{a}: {b:,} dòng, {c:,} ngân hàng" for a, b, c in chinh["dem"]["buoc"]) + ". Ô trống theo biến: " + str({k: v for k, v in chinh["dem"]["trong"].items() if v}))
    L.ro_ri_dung_lai("bước 4", "VW", chinh["dong"], NAM_VW, 1, noi); H, HS, TL = [], [], []
    for x in da:
        z = dict(stt=x["stt"], doi=x["vi"], **{k: NGHIA[k][v] for k, v in x["cach"].items()}, lam_phat="CPI lõi" if x["lp"] == "lp_loi" else "CPI chung", n=len(x["mau"]), so_nh=x["mau"].cert.nunique(), **{a: b for a, b in zip(("tb_no_xau", "dlc_no_xau", "tb_nong", "dlc_nong"), (x["mau"].npl.mean(), x["mau"].npl.std(), x["mau"].nong.mean(), x["mau"].nong.std()))}, qua_muc_A=x["qua"], do_gan=x["do_gan"], lech_dau_tien=x["lech"], ban_chinh=x is chinh)
        if x["ve"]:                                                            # chỉ những cách đã được chốt và mở mới tới đây
            x["kq"] = {}
            for cot in (1, 2):
                r, se = hoi_quy_bang4(x, cot); t, h, vi = so_voi_bai(r, se, g, cot, "" if x["qua"] else x["lech"]); x["kq"][cot] = dict(t=t, hang=h, vi=vi, r2=r.r2_trong); z |= {f"nong_cot{cot}": t[0]["he_so"], f"se_cot{cot}": t[0]["se"], f"muc_cot{cot}": h}; HS += [dict(cach=x["stt"], ban_chinh=x is chinh, muc=h if q["bien"] == "nong" else "", n=len(x["mau"]), r2_trong=r.r2_trong, **q) for q in t]
            z["muc"] = x["muc"] = L.hang_ca_bai([x["kq"][c]["hang"] for c in (1, 2)])
        else: z |= dict(nong_cot1="chưa mở", se_cot1="", muc_cot1="", nong_cot2="chưa mở", se_cot2="", muc_cot2="", muc="không qua A, không mở")
        H.append(z)
    t = chinh["kq"][1]["t"] + chinh["kq"][2]["t"]
    for c in (1, 2):
        q = chinh["kq"][c]["t"][0]; l, bac = L.muc_lech(q["goc"], q["he_so"]); TL.append(dict(hoi_quy=f"Bảng 4 cột {c}", dai_luong="ngày nóng (t−1), điểm % mỗi ngày", goc=q["goc"], se_goc=q["se_goc"], dung=q["he_so"], se_dung=q["se"], lech_pt=l, bac_lech=bac, nhan=chinh["kq"][c]["hang"], ly_do=chinh["kq"][c]["vi"], trai_dau=bool(q["goc"] * q["he_so"] < 0), n_goc=g["n"], n_dung=len(chinh["mau"]), nhan_mau=nhan, doc=L.doc_so_goc(q["he_so"], q["he_so"] - 1.96 * q["se"], q["he_so"] + 1.96 * q["se"], q["goc"]), nguon_so_goc=L.nguon_so_goc()))
    kq = dict(bai="VW", so_cach_da_thu=len(da), mau_khop=khop, nhan_mau=nhan, cac_cach_qua_A=[x["stt"] for x in da if x["qua"]], ban_chinh=chinh["stt"], cach=chinh["cach"], lp=chinh["lp"], muc=chinh["muc"], muc_tung_cot={f"cot{c}": chinh["kq"][c]["hang"] for c in (1, 2)}, ly_do={f"cot{c}": chinh["kq"][c]["vi"] for c in (1, 2)}, trai_dau=any(z["trai_dau"] for z in TL),
              cho_lech_dau_tien="" if chinh["muc"] == "B" else chinh["lech"] or lech_dau_tien(t, g), n=len(chinh["mau"]), gia=L.la_gia())
    khac = "lp_chung" if chinh["lp"] == "lp_loi" else "lp_loi"; r, se = hoi_quy_bang4(chinh, 1, khac); HS += [dict(cach=chinh["stt"], ban_chinh=False, muc="", n=len(chinh["mau"]), r2_trong=r.r2_trong, **{**q, "hoi_quy": f"cot1, {khac}"}) for q in so_voi_bai(r, se, g, 1)[0]]
    noi("\nBẢNG 4 DỰNG LẠI, cách đã chốt\n" + pd.DataFrame(t).to_string(index=False, float_format=lambda v: f"{v:.4f}"))
    for c, z in zip((1, 2), TL): noi(f"  cột {c}: nhãn {z['nhan']} ({z['ly_do']}); lệch số gốc {z['lech_pt']:+.1f}% ({z['bac_lech']}); {z['doc']}; R² trong nhóm {chinh['kq'][c]['r2']:.4f}")
    noi(f"VW: nhãn {kq['muc']}, {nhan}. " + {"B": "Dựng lại được", "C": "Dựng lại gần đúng", "D": "Chưa dựng lại được; chỗ lệch đầu tiên: " + kq["cho_lech_dau_tien"] + ". Nhãn này không nói gì về bài gốc đúng hay sai"}[kq["muc"]] + ". Nhãn không chặn bước 6 và 7.")
    if len(mo) > 1: noi("Các cách khác cũng qua mức A: " + "; ".join(f"cách {x['stt']} nhãn {x['muc']}" for x in mo if x is not chinh))
    if ghi:
        L.luu_theo_bai("CACH_HIEU.csv", pd.DataFrame(H), "VW"); L.luu("bang_mau_VW.csv", pd.concat([x["bang"].assign(cach=x["stt"], ban_chinh=x is chinh, nguon_so_goc=L.nguon_so_goc()) for x in da])); L.luu("muc_VW.json", kq); L.luu_theo_bai("he_so.csv", pd.DataFrame(HS), "VW"); L.luu_theo_bai("muc_tai_lap.csv", pd.DataFrame(TL), "VW")
    return kq, da


if __name__ == "__main__":
    L.kiem_bam(); L.kiem_loai_du_lieu(); L.can_hieu_chuan(); nk = L.NhatKy("4_dung_VW"); chay(noi=nk); nk.xong()
