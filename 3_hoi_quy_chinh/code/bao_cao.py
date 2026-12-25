"""Sinh BAO_CAO.md (kết quả chính và cách đọc, khoảng hai trang) và BAO_CAO_PHU_LUC.md (sai số thường, tổn thất, phép kiểm trên số giả, mẫu, dấu vết) từ tệp kết quả của đúng lần chạy này. Không số nào gõ tay. Bước nào chưa xong, hoặc tệp của bước đó đã đổi, thì dừng."""
import re, sys
from chung import *

CAN = ["chon_khoi_chuan_bi", "chon_khoi_dinh", "chon_khoi", "ro_ri", "b1_cong", "phep1", "phep6", "phep7", "phep8", "phep9", "phep4", "phep3", "phep5", "phep2", "doi_chung", "viec_nho", "xuat_r14"]; AC = ("A", "C"); KH = khoi(); DAT = quyet()["dat"]        # KH: độ dài khối đã khoá ở bước chọn khối; DAT = False khi không độ dài nào đạt mốc báo nhầm
so = lambda v, k=3, dau=True: "–" if v is None or pd.isna(v) else (f"{v:{'+' if dau else ''}.{k}f}").replace("-", "−").replace(".", ",")
pt = lambda v, k=1: "–" if v is None or pd.isna(v) else f"{100 * v:.{k}f}%".replace(".", ",").replace("-", "−")
ng = lambda v: f"{int(v):,}".replace(",", ".").replace("-", "−")
csv = lambda f: pd.read_csv(OUT / f)
js = lambda f: json.load(open(OUT / f, encoding="utf-8"))


def oo(r, k=3): return f"{so(r.he_so, k)} [{so(r.ci90_lo, k)}; {so(r.ci90_hi, k)}]; p {so(r.p_khoi, 3, False)}"


def lay(d, **k):
    for c, v in k.items(): d = d[d[c] == v]
    assert len(d) == 1, f"báo cáo: cần đúng một dòng, thấy {len(d)}: {k}"; return d.iloc[0]


def ngan(d):
    """Bản ngắn của câu đọc, để vào bảng. Câu đầy đủ ở cột doc của tệp csv."""
    for dau, x in (("chưa đủ dữ liệu", "chưa đủ dữ liệu để nói"), ("MẤT", "**mất**"), ("CHỨA 0, không chứa số gốc", "khoảng chứa 0, không chứa số gốc, số đã sang phía bên kia 0"), ("CÒN CÙNG DẤU nhưng nhỏ", "còn cùng dấu, nhỏ hơn số gốc"), ("CÒN CÙNG DẤU nhưng lớn", "còn cùng dấu, lớn hơn số gốc"), ("CÒN:", "còn"), ("ĐỔI DẤU", "**đổi dấu**"), ("chưa xác định được dấu", "khoảng chứa 0, không chứa số gốc, số không gần 0 hơn"), ("KHÔNG KẾT LUẬN: ", "không kết luận: " + d.removeprefix("KHÔNG KẾT LUẬN: ")),
                   ("chênh lệch không chỉ", "không chỉ do phép chia"), ("chưa loại được", "chưa loại được phép chia"), ("log tỷ số ngược dấu", "log tỷ số ngược dấu"), ("khoảng không chứa 0 nhưng p", "chưa kết luận"), ("NẰM TRONG", "nằm trong dải"), ("VƯỢT", "vượt dải"), ("NGOÀI", "ngoài dải, phía trên")):
        if d.startswith(dau): return x + (", chưa chắc" if d.endswith("nên chưa chắc") else "")
    raise ValueError(d)


def dich(r, k=3): return f"{ngan(r.doc)}; dịch {so(r.dich, k)}"


def p_dai(r): return {l: r.p_nam if l == 1 else r.p_khoi if l == KH else r[f"p_khoi_{l}_nam"] for l in tham_so.DO_DAI_THU}


def cau_do_dai(r):
    """Câu tự viết: kết luận ở mức 5% có đổi theo độ dài khối không."""
    p = p_dai(r); co, kh = [l for l, v in p.items() if v <= .05], [l for l, v in p.items() if v > .05]; ten = lambda L: ", ".join(map(str, L)) + " năm"
    chu = "Kết luận ở mức 5%" if DAT else "Phía của p so với mốc 0,05"
    if co and kh: return f"**{chu} đổi theo độ dài khối**: khối {ten(co)} cho p ≤ 0,05; khối {ten(kh)} cho p > 0,05. p chính dùng khối {KH} năm, chọn trước khi mở kết quả."
    return f"{chu} giống nhau ở cả năm độ dài khối: p {'≤' if co else '>'} 0,05."


def bn(l):
    """Tỷ lệ báo nhầm đo trên số giả của phép kiểm với khối l năm: nhỏ nhất và lớn nhất qua các ô của lưới."""
    r = quyet()["ty_le_bao_nham"][str(l)]; return f"{pt(r['nho_nhat'])}–{pt(r['lon_nhat'])}"


def soat_chu(*bai):
    """Không độ dài khối nào đạt thì báo cáo không được khẳng định: ngoài câu bắt buộc, không còn chữ “có ý nghĩa” hay “rõ”."""
    if DAT: return
    for b in bai:
        x = re.findall(r"[^.|]*(?:có ý nghĩa|\brõ\b)[^.|]*", b.replace(CHUA_TIN, ""), re.I)
        if x: sys.exit(f"DỪNG: không độ dài khối nào đạt mà báo cáo còn câu khẳng định: {x[:3]}")


def bang(dau, dongs): return ["| " + " | ".join(dau) + " |", "|" + "---|" * len(dau)] + ["| " + " | ".join(map(str, r)) + " |" for r in dongs]


def main():
    L = kiem_lan_chay(); thieu = [t for t in CAN if not da_xong(t)]
    if thieu: sys.exit(f"DỪNG: chưa viết báo cáo, các bước này chưa xong hoặc tệp đã đổi: {thieu}")
    p1, p2, p3, p4, p5, p6, p7, d7, k6, n8, h8, x8, p9, g9, dc, bk, rr = map(csv, ("p1_cac_cot.csv", "p2_nen_khac.csv", "p3_dai.csv", "p4_bang_nam.csv", "p5_bao_nham.csv", "p6_log_ty_so.csv", "p7_vung_nam_farmshare.csv", "p7_vung_nam_du_hai_muc.csv", "p6_kem_theo.csv", "p8_nen_do_lai.csv", "p8_hai_nua.csv", "p8_bo_tung_nam_tom_tat.csv", "p9_bao_nham_sai_so_thuong.csv", "p9_gioi_han_ton_that.csv", "dc_doi_chung.csv", "ck_bang.csv", "ro_ri.csv")); ck, qt, nn, th = js("chon_khoi.json"), csv("ck_quan_tinh_nhiet.csv"), js("p1_kich_ban_nam_nong.json"), js("dc_thuoc_tu_hoc.json"); nd = csv("dc_ngo_dau_khac.csv") if js("dc_ngo_dau.json")["da_chay"] else None
    t = ["# Báo cáo r16: vay nông nghiệp sau năm nóng, bảng 30 năm", ""]
    if GIA: t += ["**DỮ LIỆU GIẢ. Không số nào dưới đây là kết quả nghiên cứu.**", ""]
    c, lr = lay(p1, cot="C"), lay(p6, cot="C", ban="chính", y="DLR"); P6 = lambda cc, y, b="chính": lay(p6, cot=cc, ban=b, y=y); P7 = lambda cc, y: lay(p7, cot=cc, ten_y=y); P2 = lambda cc, nen, **k: lay(p2, cot=cc, bien_nen=nen, **k); DC = lambda cc, b: lay(dc, cot=cc, ban=b, y="DSHR"); H8 = lambda cc, y="DSHR": lay(h8, cot=cc, y=y); hang = lambda ten, f: [ten] + [f(cc) for cc in AC]; N8 = lambda cc, k, n: lay(n8, cot=cc, y="DSHR", khoang_nam=k, bien_nen=n).he_so
    ph = ck["phep_phu_bao_nham"]; pbn = lambda k: f"{pt(ph[k]['nho_nhat'])}–{pt(ph[k]['lon_nhat'])}"; hn = lambda: "; ".join(f"{k} {pbn(k)}" for k in ph if k.startswith("hai nửa")); tin = f"**{CHUA_TIN}.** Không độ dài khối nào báo nhầm trong 2,5–7,5% ở mọi ô thử."
    t += [f"Lần chạy `{L['ma']}`, bắt đầu {L['bat_dau']}, báo cáo sinh lúc {time.strftime('%d/%m/%Y %H:%M:%S')}. Dữ liệu: **{'GIẢ' if GIA else 'THẬT'}**. Mùa hè {c.nam}. Bảng kiểm rò rỉ: {int((rr.ket_qua == 'ĐẠT').sum())}/{int(rr.ket_qua.isin(['ĐẠT', 'HỎNG']).sum())} dòng áp dụng đều đạt.",
          "Thiết kế đặt sau khi nhóm đã thấy kết quả của hai mẫu cũ (1995–2006 và 2007–2024), nên 30 năm này không phải số liệu chưa ai nhìn. Chỉ cách đọc được ghi trước lần chạy này.", "", "**Tóm tắt.**", "",
          f"- Phép kiểm chính (khối {KH} năm) báo nhầm {bn(KH)} ở mức 5%, đo trên số giả; mốc cho phép 2,5–7,5%: {'đạt' if DAT else 'KHÔNG đạt'}." + ("" if ck["quy_tac_chon"] == KH and KH == tham_so.KHOI or not DAT else f" **Quy tắc chọn khối {KH} năm, khác {tham_so.KHOI} năm đặt lúc đầu.**"), *([] if DAT else [f"- {tin}"]),
          f"- Nóng thêm 1°C, FarmShare cao hơn 10 điểm %: tỷ trọng vay nông nghiệp đổi thêm {oo(c)} (điểm %, mô hình chính C); mẫu rộng A: {oo(lay(p1, cot='A'))}.", f"- {cau_do_dai(c)}", f"- Log tỷ số (không bị phép chia làm lệch): {oo(lr)} (%). Đọc: {lr.doc}.", f"- Hai nửa mẫu: {so(H8('C').he_so_nua_dau)} và {so(H8('C').he_so_nua_sau)}; {H8('C').doc}.", ""]
    t += [y for x in ck["canh_bao"] if not x.startswith(("Quy tắc chọn", "Không độ dài")) for y in (f"**CẢNH BÁO:** {x}", "")]        # hai câu kia đã nằm trong tóm tắt
    t += ["## 1. Kết quả chính và các phép đổi mô hình", "", f"Hệ số cho +1°C mọi ngày tháng 4–9 ({so(don_vi(), 1, False)} độ–ngày trên 29°C), theo mỗi 10 điểm % FarmShare. Ngoặc vuông: khoảng 90%, dựng bằng cách đảo chính phép tráo khối. p: {ta_xep()}. **Phép kiểm này báo nhầm {bn(KH)} trên số giả, đúng ra là 5%.** A: mẫu rộng. **C: mô hình chính**, chỉ dòng có số ngô–đậu tương, có thêm ngô–đậu tương.", ""]
    t += bang(["Phép", "A", "C"], [["1. Nhiệt thô, chưa trừ trung bình hạt", oo(lay(p1, cot="tho")), "–"], ["1. Cùng dòng với C, chưa thêm ngô–đậu tương", "–", oo(lay(p1, cot="B"))], hang("**1. Ước lượng gốc**", lambda x: f"**{oo(lay(p1, cot=x))}**"), hang("1. Thêm xu hướng thẳng từng bang", lambda x: oo(lay(p1, cot=x + "_xh"))), hang("6. Log tỷ số", lambda x: oo(P6(x, "DLR"))), hang("6. Tỷ trọng, cùng dòng với log tỷ số", lambda x: oo(P6(x, "DSHR"))), hang("7. Vùng × năm × FarmShare", lambda x: oo(P7(x, "tỷ trọng"))), hang("7. Như trên, log tỷ số", lambda x: oo(P7(x, "log tỷ số"))),
         hang(f"8. Hai nửa 1995–2009; 2010–2024; chênh, p của mức chênh (phép này báo nhầm khi {hn()})", lambda x: f"{so(H8(x).he_so_nua_dau)}; {so(H8(x).he_so_nua_sau)}; {so(H8(x).chenh)}, p {so(H8(x).p_chenh, 3, False)}"), hang("8. Bỏ từng năm: nhỏ nhất; lớn nhất", lambda x: (lambda r: f"{so(r.nho_nhat)} (bỏ {r.khi_bo_nam_1}); {so(r.lon_nhat)} (bỏ {r.khi_bo_nam_2})")(lay(x8, cot=x))), hang("4. Bang × năm", lambda x: oo(lay(p4, cot=x))), *([hang(f"Thước nóng tự học của r12{ten}, cùng dòng (29°C ở cùng đơn vị)", lambda x, y=y: (lambda r: f"{oo(r)} ({so(r.so_goc)})")(lay(dc, cot=x, ban="thước nóng tự học của r12", y=y))) for y, ten in (("DSHR", ""), ("DLR", ", log tỷ số"))] if th["da_chay"] else [["Thước nóng tự học của r12", "chưa chạy", "chưa chạy"]]), hang("Số dòng; ngân hàng của ước lượng gốc", lambda x: f"{ng(lay(p1, cot=x).n)}; {ng(lay(p1, cot=x).so_NH)}")])
    cach = {l: (1 / so_cach(30, l) if 30 // l <= 6 else 1 / (1 + TS["R_NAM"])) for l in tham_so.DO_DAI_THU}; hp = lambda ten, r: [ten] + [so(p_dai(r)[l], 3, False) for l in tham_so.DO_DAI_THU]
    t += ["", "p theo từng độ dài khối. Hàng đầu: phép kiểm với độ dài đó báo nhầm bao nhiêu ở mức 5% trên số giả, thấp nhất và cao nhất qua các ô thử (đúng ra 5%). Hàng cuối: p nhỏ nhất có thể.", ""] + bang(["", *(f"khối {l} năm" + (" (chính)" if l == KH else "") for l in tham_so.DO_DAI_THU)], [["Báo nhầm trên số giả"] + [bn(l) for l in tham_so.DO_DAI_THU], hp("Tỷ trọng, C", c), hp("Tỷ trọng, A", lay(p1, cot="A")), hp("Log tỷ số, C", lr), hp("Log tỷ số, A", P6("A", "DLR")), hp("Tỷ trọng, C, thêm xu hướng bang", lay(p1, cot="C_xh")), hp("Tỷ trọng, A, thêm xu hướng bang", lay(p1, cot="A_xh"))] + [["p nhỏ nhất"] + [so(cach[l], 4, False) for l in tham_so.DO_DAI_THU]])
    t += ["", *([] if DAT else [tin, ""]), f"{cau_do_dai(c)} Log tỷ số: {cau_do_dai(lr)[0].lower() + cau_do_dai(lr)[1:] if not cau_do_dai(lr).startswith('**') else cau_do_dai(lr)} Đoạn 30 năm liền khác trong 1981–2024, chỉ mô tả: p {so(c.p_doan, 3, False)}. Mùa hè nóng ở phân vị 90 của 1981–1994 bằng {so(nn['phan_vi_90'], 2, False)} lần mức +1°C.", "", "## 2. Đọc theo quy tắc đã ghi trước", "",
          "Số gốc là mô hình chính cùng cột. “Mất”: con số dịch hẳn về gần 0. “Còn”: khoảng không chứa 0 và còn chứa số gốc. Khoảng chứa cả hai: “chưa đủ dữ liệu để nói”, không có nghĩa là không có tác động. “Dịch”: số mới trừ số gốc." + ("" if DAT else " Lần này phép kiểm không đạt mốc báo nhầm, nên mọi câu dựa vào p hay vào khoảng để khẳng định đều ghi “không kết luận” và chỉ tả vị trí của khoảng."), ""]
    v3 = lambda x: lay(p3, cot=x); g7 = lambda x: lay(d7, cot=x, dong="tỷ trọng"); h = [hang("6. Log tỷ số", lambda x: ngan(P6(x, "DLR").doc)), hang("6. Mức giảm đều tự nó tạo ra đúng hệ số tỷ trọng, +1°C", lambda x: so(lay(k6, cot=x).giam_deu_can_co_pct_1C, 2) + "%"), hang("7. Tỷ trọng", lambda x: dich(P7(x, "tỷ trọng"))), hang("7. Log tỷ số", lambda x: dich(P7(x, "log tỷ số"))), hang("7. Biến thiên còn lại; vùng–năm có từ 5 ngân hàng quanh cả 0% và 25%", lambda x: f"{pt(P7(x, 'tỷ trọng').con_lai_cua_he_so, 0)}; {g7(x).vung_nam_du_5_NH_moi_muc}/{g7(x).so_vung_nam}"),
         hang("8. Nửa sau, cùng dòng: nền 1991–1993; nền 2006–2008", lambda x: f"{so(N8(x, '2010–2024', 'nền chính'))}; {so(N8(x, '2010–2024', 'nền 2006–2008'))}"), hang("8. Từ 2001, cùng dòng: nền chính; nền 1997–1999", lambda x: f"{so(N8(x, '2001–2024', 'nền chính'))}; {so(N8(x, '2001–2024', 'nền 1997–1999'))}"), hang("4. Bang × năm", lambda x: dich(lay(p4, cot=x))), hang("3. Mức giảm chung, +1°C", lambda x: f"{so(v3(x).pct_1C, 2)}% [{so(v3(x).pct_1C_lo, 2)}; {so(v3(x).pct_1C_hi, 2)}]"), hang("3. Dải do phép chia; hệ số thật", lambda x: f"[{so(v3(x).dai_lo)}; {so(v3(x).dai_hi)}]; {ngan(v3(x).doc)}"),
         hang("2. Nền là trung bình t − 4 đến t − 2", lambda x: dich(P2(x, "trung bình t − 4 đến t − 2", y="DSHR"))), hang("2. Nền 1992–1994", lambda x: dich(P2(x, "nền 1992–1994", nam_dung="mọi năm")))]
    t += bang(["Phép", "A", "C"], h); nc = csv("p2_nen_cu_toi_dau.csv").sort_values("nam"); DV = [*dc[(dc.cot == "C") & (dc.y == "DSHR") & ~dc.ban.str.startswith("thước")].he_so, *(nd[(nd.y == "DSHR") & (nd.mau == "cùng dòng")].he_so if nd is not None else [])]
    t += ["", f"Thước nóng tự học của r12: {th['trang_thai']}." + (f" Hệ số C {so(DC('C', 'thước nóng tự học của r12').he_so)} so với {so(DC('C', 'thước nóng tự học của r12').so_goc)} của 29°C ở cùng đơn vị: {ngan(DC('C', 'thước nóng tự học của r12').doc)}. 29°C vẫn là thước chính." if th["da_chay"] else " 29°C là thước chính trong mọi trường hợp."), f"Các bản đối chứng, mỗi bản đổi một điều trên cùng các dòng: hệ số C từ {so(min(DV))} tới {so(max(DV))}, ước lượng gốc {so(c.he_so)}. Từng bản ở phụ lục.", f"Nền cũ dần: tương quan thứ hạng giữa tỷ trọng nền và tỷ trọng năm t − 2 là {so(nc.tuong_quan_thu_hang.iloc[0], 2, False)} ở {nc.nam.iloc[0]} và {so(nc.tuong_quan_thu_hang.iloc[-1], 2, False)} ở {nc.nam.iloc[-1]}.",
          "Nằm trong dải thì chỉ được nói về cơ cấu dư nợ. Không phép nào ở đây phân biệt được nông dân bớt vay với ngân hàng bớt cho vay.", ""]
    chinh, t = t, [""]
    dc_bang = [hang(f"{b[0].upper() + b[1:]}", lambda x, b=b: f"{so(DC(x, b).he_so)}; {dich(DC(x, b))}") for b in dc.ban.unique()] + (([[f"{b[0].upper() + b[1:]}; mẫu riêng", "–", (lambda r, q: f"{so(r.he_so)}; {dich(r)}; mẫu riêng {so(q.he_so)} ({ng(q.n)} dòng)")(*(lay(nd, ban=b, mau=m, y="DSHR") for m in ("cùng dòng", "mẫu riêng")))] for b in nd.ban.unique()]) if nd is not None else [["Ba cách khác đo ngô–đậu tương", "–", "chưa chạy"]])
    t += ["## 3. Sai số chuẩn thông thường báo nhầm bao nhiêu lần, và tổn thất (phép 9)", "", "Nhiệt của các khối năm bị xếp lại nên không thể gây ra kết quả. Đúng ra mỗi ô phải quanh 5%.", ""]
    KQ9 = [("DSHR", "tỷ trọng vay nông nghiệp"), ("NPL_tong", "nợ xấu toàn ngân hàng"), ("NPL_nn", "nợ xấu vay nông nghiệp"), ("NPL_nn5", "như trên, chỉ dòng có vay sản xuất nông nghiệp trên 5% dư nợ")]; KQ9 = [x for x in KQ9 if x[0] in set(p9.y)]; bc = csv("p9_bo_cot_nn.csv") if (OUT / "p9_bo_cot_nn.csv").exists() else None; tb = lambda y: (lambda d: pt(d[d.bo_cot == "thường"].so_dong.sum() / max(d.so_dong.sum(), 1), 0))(bc[bc.year == y]); SE4 = list(p9.sai_so_chuan.unique()); td = {"phổ biến": "nhiệt; năm", "chính": "nhiệt × FarmShare; vùng × năm"}
    t += bang(["Thiết kế, kết quả", *SE4], [[f"{td[a]}: {ten}"] + [pt(lay(p9, thiet_ke=a, y=y, sai_so_chuan=s).bao_nham_khoi, 0) for s in SE4] for a in td for y, ten in KQ9]); g = g9[(g9.cot == "C") & (g9.nhom.str.startswith("cộng dồn"))].sort_values("so_nam_cong_don"); g1 = lay(g9, cot="C", nhom="cùng năm, 1995–2024")
    t += ["", "Nợ xấu vay nông nghiệp là kết quả phụ" + ("." if bc is None else f": r18 lấy từ hai bộ cột của FDIC, bộ thường chiếm {tb(2000)} số dòng năm 2000 và {tb(2001)} năm 2001. Bảng theo năm: `p9_bo_cot_nn.csv`."), "", ("Tổn thất thêm đã loại trừ được" if DAT else "Đầu trên của khoảng 90% của tổn thất thêm (phép kiểm chưa đủ tin cậy nên chưa loại trừ được gì)") + f" ở ngân hàng FarmShare 25% khi nóng thêm 1°C, % của tổn thất ròng một năm (cột C, {ten_tt()}; {ta_xep(len(nam_tt()))}; phép này báo nhầm {pbn(ten_tt())} trên số giả): " + ("; ".join(f"{r.so_nam_cong_don} năm trên {so(r.da_loai_tru_tren_pct, 0, False)}%" for r in g.itertuples()) if ck["phep_phu_dat"][ten_tt()] else "không in p và khoảng, vì tỷ lệ báo nhầm ra ngoài 2,5–7,5%") + f". Riêng tổn thất cùng năm trên 1995–2024: trên {so(g1.da_loai_tru_tren_pct, 0, False)}% (phép kiểm báo nhầm {bn(KH)}), p {so(g1.p_khoi, 3, False)}.", "", "## 4. Phép kiểm chính có đáng tin không", "",
          f"Khung thật của lần chạy, nhiệt và kết quả giả, không có tác động nào. Quán tính của nhiệt đo được (riêng của hạt): {so(qt.quan_tinh[0], 2, False)} [{so(qt.lo[0], 2, False)}; {so(qt.hi[0], 2, False)}]. Quy tắc: khối ngắn nhất báo nhầm 2,5–7,5% ở mọi ô; kết quả: {'khối ' + str(KH) + ' năm' if DAT else 'không độ dài nào đạt'}. Tỷ lệ báo nhầm ở mức 5%, nhỏ nhất và lớn nhất qua các ô (quán tính của sai số 0 tới 0,7, hai cỡ cú sốc):", ""]
    mm = lambda d: f"{pt(d.bao_nham.min())}–{pt(d.bao_nham.max())}"; q = lambda l, **k: (lambda d: "–" if not len(d) else mm(d))(bk[(bk.do_dai == l) & np.logical_and.reduce([bk[a] == v for a, v in k.items()])]); NH = ("mức đo được", "đầu trên của khoảng 95%"); BT = next(x for x in bk.bang if x != "đủ cỡ"); nho = BT == "thu nhỏ"
    t += bang(["Độ dài khối", "số cách xếp", "p nhỏ nhất", "báo nhầm", "sai số mô phỏng lớn nhất", "khi quán tính nhiệt ở đầu trên", *(["bảng đủ cỡ"] if nho else [])], [[f"{l} năm" + (" (dùng)" if l == KH else ""), f"{so_cach(30, l):.2g}".replace(".", ",") if so_cach(30, l) > 1e6 else ng(so_cach(30, l)), so(cach[l], 4, False), q(l, phep="chính", bang=BT, quan_tinh_nhiet=NH[0]), pt(bk[(bk.do_dai == l) & (bk.phep == "chính") & (bk.quan_tinh_nhiet == NH[0]) & (bk.bang == BT)].sai_so_mo_phong.max(), 2), q(l, phep="chính", bang=BT, quan_tinh_nhiet=NH[1])] + ([q(l, phep="chính", bang="đủ cỡ")] if nho else []) for l in tham_so.DO_DAI_THU])
    f5 = lambda y, a, th_, m: "; ".join(pt(v) for v in (lambda d: (d.ty_le_khoi_05.min(), d.ty_le_khoi_05.max()))(p5[(p5.cot == "C") & (p5.ket_qua == y) & (p5.quan_tinh == a) & (p5.thang == th_) & (p5.muc == m)])); Q5 = sorted(p5.quan_tinh.unique())
    t += ["", f"Khi nhiệt có tác động chung như nhau ở mọi ngân hàng nhưng không chênh theo FarmShare, khối {KH} năm báo nhầm {q(KH, phep='chính, có tác động chung', bang=BT, quan_tinh_nhiet=NH[0])}.", "", "Phép kèm theo, cùng số giả: " + "; ".join(f"{k} {mm(d)}{'' if ck['phep_phu_dat'][k] else ' (ra ngoài 2,5–7,5%, không in p)'}" for k, d in bk[~bk.phep.str.startswith("chính")].groupby("phep")) + ".", "", f"Phép 5: nhiệt thật, kết quả giả, không có chênh lệch theo FarmShare, {ng(L['tham_so']['P5_SO_BO'])} bộ mỗi ô. Tỷ lệ p ≤ 0,05 ở cột C, với sai số nhỏ và lớn (thấp nhất; cao nhất):", ""]
    t += bang(["Tác động chung, +1°C", *(f"quán tính sai số {so(a, 1, False)}, cú sốc {'nhỏ' if a == Q5[0] else 'lớn'}" for a in Q5)], [[f"tỷ trọng, {so(m, 2, False)} điểm %", *(f5("DSHR", a, "ty_trong", m) for a in Q5)] for m in (0, -.12, -.24)] + [[f"giảm đều {so(m, 2, False)}%, đo bằng tỷ trọng: ra p ≤ 0,05 chỉ vì phép chia", *(f5("DSHR", a, "ty_le", m) for a in Q5)] for m in (.66, 1.32)] + [[f"giảm đều {so(m, 2, False)}%, đo bằng log tỷ số", *(f5("DLR", a, "ty_le", m) for a in Q5)] for m in (.66, 1.32)])
    d = csv("dong_vao_mau.csv"); dm = csv("p1_dong_mat.csv"); g_ = csv("n_giu_mat.csv").set_index("bien")
    t += ["", "## 5. Các bản đối chứng", "", "Tỷ trọng vay nông nghiệp. Mỗi bản đổi một điều của mô hình chính, cùng dòng, cùng cách tráo. Con số; câu đọc; số mới trừ số gốc. Ba cách khác đo ngô–đậu tương: in thêm hệ số trên mẫu riêng của cách đo đó. Log tỷ số: `dc_doi_chung.csv`, `dc_ngo_dau_khac.csv`.", ""] + bang(["Bản", "A", "C"], dc_bang)
    t += ["", "## 6. Mẫu", "",
          "- Số dòng: " + "; ".join(f"{r.buoc} {ng(r.dong)}" for r in d.itertuples() if r.dong and 'trong đó' not in r.buoc) + ".", "- Dòng thiếu số ngô–đậu tương: " + "; ".join(f"{r.ly_do} {ng(r.so_dong)}" for r in dm.itertuples()) + f". FarmShare của nhóm này {pt(g_.TB_mat['FarmShare'])}, của nhóm giữ {pt(g_.TB_giu['FarmShare'])}.",
          "", "## 7. Dấu vết", ""]
    cong = pd.concat([csv(k) for k in ("cong_luat_bang.csv", "cong_so_voi_job_r9.csv", "cong_may_tinh_nhanh.csv", "cong_mang_co_dinh.csv")]); b = lambda d: hashlib.sha256(json.dumps(d, sort_keys=True).encode()).hexdigest()[:16]; pl = CODE.parent / "PLAN.md"; nguon = json.load(open(TEP["NGUON.json"], encoding="utf-8"))
    t += [f"Cổng: {int(cong.dat.sum())}/{len(cong)} đạt. Mã băm chung của code `{b(L['code'])}` ({len(L['code'])} tệp, từng tệp ở `lan_chay.json`); PLAN.md `{sha(pl)[:16] if pl.exists() else 'không có'}`{'' if (CODE.parent / 'PLAN.sha256').exists() else ' (nhóm chưa khoá bằng PLAN.sha256)'}. Mã lần chạy của r18: `{nguon.get('ma_lan_chay', 'không ghi')}`. Hạt giống: chọn khối 20261225; tráo từng năm [{HAT}, {MOI}]; phép 5 20261223.",
          "Tệp đầu vào (12 ký tự đầu của SHA-256): " + "; ".join(f"{n} `{d['sha256'][:12]}`" for n, d in L["dau_vao"].items()) + "."]
    dau = chinh[:chinh.index("**Tóm tắt.**")]; ok = bk[(bk.do_dai == KH) & (bk.phep == "chính") & (bk.quan_tinh_nhiet == NH[0]) & (bk.bang == BT)]
    chinh += ["", f"**Phép kiểm chính trên số giả** (khung thật, nhiệt và kết quả giả, quán tính của nhiệt đo được {so(qt.quan_tinh[0], 2, False)}): khối {KH} năm báo nhầm {mm(ok)}; quy tắc {'chọn khối ' + str(ck['quy_tac_chon']) + ' năm' if DAT else 'không chọn được độ dài nào'}, trước khi mở kết quả ngân hàng. Bảng đủ, sai số thường, tổn thất và mẫu: `BAO_CAO_PHU_LUC.md`.", "", t[-2] + " Mã băm từng tệp đầu vào ở phụ lục."]
    soat_chu("\n".join(chinh), "\n".join(t))
    for ten, x in (("BAO_CAO.md", chinh), ("BAO_CAO_PHU_LUC.md", ["# Phụ lục báo cáo r16", *dau[1:], *t])): (OUT / ten).write_text("\n".join(x) + "\n", encoding="utf-8"); print("Đã ghi", OUT / ten)


if __name__ == "__main__": main()
