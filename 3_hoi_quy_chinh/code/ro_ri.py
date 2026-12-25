"""ro_ri.py — BẢNG KIỂM RÒ RỈ, in trước mọi kết quả. Hỏng một dòng là dừng. Chưa hồi quy kết quả ngân hàng nào ở bước này.
1. Biến nền của từng ngân hàng kết thúc trước năm gốc đầu tiên của chính nó. Hai nền đo lại được xét cả trên tệp gốc, trước khi lọc: đúng ba năm liền nhau, không sớm hơn mốc; rồi in bộ lọc bỏ bao nhiêu dòng.         2. Hằng số thời tiết chỉ lấy từ năm ≤ 1994; thước chính là 29°C.
3 và 4. Tách phần học với phần chấm: không áp dụng, r16 không có bước học máy nào (rừng ngẫu nhiên đã bỏ khỏi bài). Hai dòng vẫn in để bảng giống các gói khác.
5. Xoá hẳn các cột kết quả khỏi bảng thì bước chọn khối ra y hệt.
6. Không dòng 2025 nào trong bảng RQ3; bước chọn khối không đọc nhiệt 2025.  6b. Mọi cột kết quả đọc từ r18 có năm lớn nhất là 2024; cột nhiệt và mưa 2025 đã bị xoá khi nạp.
7. Gài từng loại rò rỉ (1, 2, 5, 6, 6b) vào bản sao trong bộ nhớ thì đúng dòng đó phải báo HỎNG."""
import copy, tempfile
from chung import *
import so_gia, chon_khoi


def k1(ds, goc=None):
    """ds: {tên nền: (bảng dòng, năm bắt đầu sớm nhất được phép)}. Năm gốc đầu tiên của một ngân hàng = năm đầu trong mẫu − 1.
    goc: {tên nền đo lại: (tệp nền của r18 chưa lọc, năm sớm nhất, số dòng bộ lọc bỏ)}. nap_nen() đã bỏ dòng có nền chạm năm gốc, nên với hai nền này phép so ở trên luôn đạt; phải xét cả tệp gốc."""
    loi, loc = [], []
    for ten, (n, som, l) in (goc or {}).items():
        x = int((~((n.nen_nam_cuoi - n.nen_nam_dau == 2) & (n.nen_nam_dau >= som))).sum()); loc.append(f"{ten}: bộ lọc bỏ {l['khong_co_nen']} dòng không có nền, {l['nen_chua_xong']} dòng có nền chưa kết thúc trước năm t − 1, trong {l['xet']} dòng")
        if x: loi.append(f"{ten}: {x} ngân hàng có nền không phải ba năm liền nhau từ {som}")
    for ten, (d, som) in ds.items():
        g = d.groupby("idrssd").agg(dau=("year", "min"), nen=("nen_nam_cuoi", "max"), bd=("nen_nam_dau", "min")); n = int((~(g.nen < g.dau - 1)).sum()); m = int((~(g.bd >= som)).sum())
        if n or m: loi.append(f"{ten}: {n} ngân hàng có nền chạm năm gốc, {m} ngân hàng có nền trước {som}")
    return not loi, "; ".join(loi) or "; ".join([f"{k} {d.idrssd.nunique()} ngân hàng" for k, (d, _) in ds.items()] + loc)


def k2(hs, dv, mua_hat, nam_tb):
    """hs: hang_so.json; dv: don_vi.json; mua_hat: mưa hạt × năm 1981–2025 (phải có trung bình 1981–1994 bằng 0); nam_tb: các năm r16 dùng để trừ trung bình nhiệt."""
    loi = [f"{k} = {hs.get(k)}" for k in ("nam_thoi_tiet", "nam_don_vi") if hs.get(k) != [1981, 1994]] + ([] if hs.get("nguong_chinh") == 29 else [f"thước chính {hs.get('nguong_chinh')}"]) + ([] if dv.get("nam_cuoi", 1994) <= 1994 else ["đơn vị +1°C dùng năm sau 1994"]) + ([] if max(nam_tb) <= 1994 else [f"trừ trung bình nhiệt tới {max(nam_tb)}"])
    x = float(np.nanmax(np.abs(mua_hat[:, :14].mean(1)))) if len(mua_hat) else 0.0; loi += [f"mưa không phải độ lệch so với 1981–1994 (lệch {x:.2g})"] if x > 1e-6 else []; return not loi, "; ".join(loi) or "nhiệt, mưa, đơn vị +1°C: 1981–1994; thước 29°C"


def k5(tinh, goc):
    """tinh(): p của vài nền đầu, tính lại trên bảng đã xoá hẳn các cột kết quả. goc: p đã ghi khi chọn khối."""
    v = tinh(); return list(v) == list(goc), f"{len(goc)} giá trị p " + ("trùng từng số" if list(v) == list(goc) else "KHÔNG trùng")


def k6(nam_bang, ck, do):
    """nam_bang: các năm có trong bảng; ck: chon_khoi.json; do(G25): kết quả đo nhiệt khi cột 2025 bị thay bằng số khác."""
    loi = ([f"bảng có năm {max(nam_bang)}"] if max(nam_bang) > 2024 else []) + ([] if ck["nam_cuoi_nhiet"] <= 2024 and ck["dung_ket_qua_ngan_hang"] is False else ["chọn khối đọc quá phạm vi"]) + ([] if do(None) == do(1e6) else ["phép đo nhiệt đổi khi đổi số năm 2025"]); return not loi, "; ".join(loi) or "bảng tới 2024; chọn khối đọc nhiệt tới 2024"


def nam_ket_qua():
    """Năm lớn nhất có số của từng cột kết quả mà r16 đọc từ r18. Chỉ xem năm, không tính gì trên con số."""
    d = pd.read_parquet(TEP["bang30.parquet"], columns=["year"] + COT_KET_QUA); r = {c: int(d.year[d[c].notna()].max()) if d[c].notna().any() else 0 for c in COT_KET_QUA}
    if co_tep("muc_nam.parquet"): m = doc_muc_nam(["A", "TL"]); r |= {f"muc_nam {c}": int(m.year[m[c].notna()].max()) for c in ("A", "TL")}
    return r


def k6b(nam, M):
    """nam: năm cuối có số của từng cột kết quả. Phải đúng 2024: sau 2024 là rò rỉ; trước 2024 là cột thiếu năm, các đường tổn thất sẽ ghi sai khoảng năm."""
    loi = [f"{c} có số tới {t}" for c, t in nam.items() if t > 2024] + [f"{c} dừng ở {t or 'không năm nào'}" for c, t in nam.items() if t < 2024] + ([] if np.isnan(M.G[:, 44]).all() and np.isnan(M.mua[:, 44]).all() else ["nhiệt hoặc mưa 2025 còn trong bộ nhớ"]); return not loi, "; ".join(loi[:4]) or "năm cuối từng cột: " + ", ".join(f"{c} {t}" for c, t in nam.items()) + "; nhiệt và mưa 2025 không nạp"


def xoa_ket_qua(thu_muc):
    """Bản sao của bang30 không còn cột kết quả nào."""
    import pyarrow.parquet as pq
    c = [x for x in pq.ParquetFile(TEP["bang30.parquet"]).schema_arrow.names if x not in COT_KET_QUA]; f = Path(thu_muc) / "bang30_khong_ket_qua.parquet"; pd.read_parquet(TEP["bang30.parquet"], columns=c).to_parquet(f); return f


def main():
    b = Buoc("ro_ri"); M = nap(khung=True); doc_ = lambda f: json.load(open(f, encoding="utf-8")); hs, dv, ck, cb = doc_(TEP["hang_so.json"]), doc_(TEP["don_vi.json"]), doc_(OUT / "chon_khoi.json"), doc_(OUT / "ck_chuan_bi.json"); T = TK(M, dong(M, None, cay=True), "gon", ys=())
    ds, goc = {"nền chính": (M.B[M.B.vao], 1991)}, {}
    for ten, tep, nam, som in (("nền nửa sau", "nen_nua_sau.parquet", NUA["2010–2024"], 2006), ("nền bản từ 2001", "nen_tu_2001.parquet", NAM[6:], 1997)): N = nap_nen(tep, nam, True); ds[ten] = (N.B[N.B.vao], som); goc[ten] = (pd.read_parquet(TEP[tep], columns=["nen_nam_dau", "nen_nam_cuoi"]).dropna(), som, N.loc_nen)
    nam_bang = sorted(set(M.B.year)); nkq = nam_ket_qua(); M25 = copy.copy(M); M25.G = M.G.copy(); M25.G[:, 44] = 1.0
    def do(x): G = M.G.copy(); G[:, 44] = G[:, 44] if x is None else x; return json.dumps(so_gia.do_nhiet(voi_nhiet(M, G), so_lan=5))
    def tinh(): 
        with tempfile.TemporaryDirectory() as t: return chon_khoi.van_tay(Bang30(khung=True, tep=xoa_ket_qua(t)), cb)
    R = [("1", "biến nền kết thúc trước năm gốc đầu tiên của từng ngân hàng", k1(ds, goc)), ("2", "hằng số thời tiết chỉ dùng năm ≤ 1994, thước chính 29°C", k2(hs, dv, M.mua, T.nam_tb)), ("3", "phần học và phần chấm không chung năm, không chung ngân hàng", (None, "r16 không có bước học máy")), ("4", "đổi số ở phần chấm thì tham số học không đổi", (None, "r16 không có bước học máy; việc học thước đo nằm ở r12")),
         ("5", "xoá hẳn cột kết quả thì bước chọn khối ra y hệt", k5(tinh, ck["van_tay"])), ("6", "không dòng 2025 trong bảng RQ3, chọn khối không đọc nhiệt 2025", k6(nam_bang, ck, do)), ("6b", "mọi cột kết quả đọc từ r18 có năm lớn nhất là 2024, không nạp nhiệt và mưa 2025", k6b(nkq, M))]
    # ---- dòng 7: gài từng loại rò rỉ, đúng dòng đó phải báo HỎNG
    d = ds["nền chính"][0].copy(); i = d.index[0]; d.loc[d.idrssd == d.idrssd[i], "nen_nam_cuoi"] = d[d.idrssd == d.idrssd[i]].year.min() - 1
    g = goc["nền nửa sau"]; GAI = {"1": k1({"nền chính": (d, 1991)}), "1, nền nửa sau": k1(ds, goc | {"nền nửa sau": (g[0].assign(nen_nam_cuoi=2012), *g[1:])}), "2": k2(hs | dict(nam_thoi_tiet=[1981, 2005]), dv, M.mua, T.nam_tb), "2b": k2(hs, dv, M.mua, NAM), "5": k5(lambda: [v + 1e-9 for v in ck["van_tay"]], ck["van_tay"]), "6": k6(nam_bang + [2025], ck, do), "6b": k6b(nkq | dict(NCO=2025), M), "6b, cột thiếu năm": k6b(nkq | dict(NCO=2021), M), "6b, nhiệt": k6b(nkq, M25)}
    lot = [k for k, v in GAI.items() if v[0]]; R.append(("7", "gài từng loại rò rỉ thì đúng dòng đó báo hỏng", (not lot, f"{len(GAI)} kiểu gài" + (f", KHÔNG bắt được kiểu {lot}" if lot else ", bắt đủ"))))
    R = [dict(dong=a, kiem=x, ket_qua="KHÔNG ÁP DỤNG" if v[0] is None else "ĐẠT" if v[0] else "HỎNG", chi_tiet=v[1]) for a, x, v in R]; b.ghi("ro_ri.csv", R); log("BẢNG KIỂM RÒ RỈ\n" + "\n".join(f"  {r['dong']}. {r['ket_qua']}  {r['kiem']}: {r['chi_tiet']}" for r in R)); hong = [r["dong"] for r in R if r["ket_qua"] == "HỎNG"]
    if hong: sys.exit(f"DỪNG: bảng kiểm rò rỉ HỎNG ở dòng {', '.join(hong)}. Chưa hồi quy kết quả ngân hàng nào. Xem ro_ri.csv.")
    b.xong()


if __name__ == "__main__": main()
