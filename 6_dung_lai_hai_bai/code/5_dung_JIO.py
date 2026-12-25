"""5_dung_JIO.py — dựng lại Jaromczyk, Ifft & Ortiz-Bobea (bản 24/7/2026): bản một hạt trước, rồi đủ tám hồi quy ở mục 3.3 của THIET_KE.md, thêm Bảng 2 cột 4 (SUA_DOI.md, V3).

Thứ tự bắt buộc:
  1. lọc như tr. 12–13 của bài, dựng thời tiết theo từng cách hiểu, in bảng mẫu;
  2. chọn bản chính chỉ bằng số quan sát, trung bình, độ lệch chuẩn (Bảng 1 của bài), ghi lựa chọn xuống CHON_JIO.json kèm giờ và mã băm. Trước lúc đó không hàm nào chịu tính hệ số nóng;
  3. chạy bản MỘT HẠT trước. Với ngân hàng một hạt mọi cách ghép trọng số cho cùng một số, nên sai ở đây là sai ở nợ xấu hoặc ở nhiệt, không phải ở trọng số;
  4. rồi các hồi quy còn lại trên năm gốc 1990–2019. Bảng 2 cột 2 (chỉ t−1) và cột 5 (t−1 và t−2) là hai đích ngang hàng. Không lấy 6,71 chia hai;
  5. sau cùng mới tính cột 2 và cột 5 trên 2002–2019, những năm dùng ở bước 7. Bài không in số nào cho đoạn này nên không có nhãn.
Nhãn A, B, C, D chỉ để đọc, không chặn hồi quy nào và không chặn bước 6, 7 (SUA_DOI.md, V4). Hồi quy có n lệch quá 2% hoặc độ lệch chuẩn lệch quá 5% so với cột của nó thì ghi "mẫu chưa khớp" và nhãn là D.
Bản chính = cách ĐẦU TIÊN qua mức A theo thứ tự ở mục 3.2. Không cách nào qua: lấy cách gần nhất theo trung bình của (độ lệch / dung sai), và không mở hệ số của cách nào khác. Nút của đường cong không phân xử được bằng số mô tả nên báo cả hai: phân vị đều (bản chính, mặc định của R) và chia đều theo năm.
Hai cách hiểu người A thấy khi đếm dòng (GIAO_DIEN.md, 01:00): vay nông nghiệp khác 0 ở cả bốn quý; trọng số chi nhánh của năm t−ℓ−1. Năm của trọng số phân xử bằng tỷ lệ dòng còn lại khi thêm từng năm trễ (bài: 167.141 → 164.632 → 162.154).
Khi chia giai đoạn cũng báo cả hai: đặt nút lại trong từng giai đoạn (bản chính) và giữ nút của 1990–2019.

EDD trong mức A: thiết kế đòi "nóng" lệch không quá 3%, mà nóng của JIO gồm GDD và EDD, nên CẢ HAI đều được tính. Mục 3.4 lại đoán trước rằng nhiệt nhanh (trung bình hạt) cho EDD thấp hơn thật.
Từ SUA_DOI.md V4, mức A chỉ là nhãn, nên EDD lệch không làm dừng bước nào: nó chỉ làm nhãn thành "mẫu chưa khớp" và bản chính được chọn bằng khoảng cách trung bình."""
import sys, time
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import loi as L

NAM_JIO = (1990, 2019); TOI_DA = 12; CHIA = 2004                               # giai đoạn 1: đến hết 2004
CACH0 = dict(mua="m12", gdd="", tron="wa", tre="nam_tre", nguong=0.2, nguon="ca_hai", nn="tb")
NGHIA = dict(mua=dict(m12="tháng 1–12", m311="tháng 3–11"), gdd={"": "đếm theo bậc như tr. 15, trên 30°C góp đủ 20", "b_": "đếm theo bậc, trên 30°C góp 0", "lt_": "cộng thẳng, không làm tròn bậc"},
             tron=dict(wa="p×g chia tổng", wb="p×g", wc="trung bình của p và g"), tre=dict(nam_tre="trọng số của chính năm trễ t−ℓ", nam_t="trọng số năm t", nam_truoc="trọng số năm t−ℓ−1, chi nhánh chỉ tính ở năm có vay nông nghiệp"), nguong={0.2: "vay nước ngoài < 20%", 0.1: "vay nước ngoài < 10%"},
             nguon=dict(ca_hai="cột thường và cột của ngân hàng nhỏ", thuong="chỉ cột thường"), nn=dict(tb="vay nông nghiệp trung bình năm > 0", bon="vay nông nghiệp > 0 ở cả bốn quý"))
HOI_QUY = dict(mot_hat=(1, 2), nam_t=(0,), tre1=(1,), tre2=(2,), tre01=(0, 1), tre12=(1, 2), tre012=(0, 1, 2), gd1=(1, 2), gd2=(1, 2))      # bản một hạt đứng đầu
NAM_D = (2002, 2019); THEM = dict(tre1_0219="tre1", tre12_0219="tre12")                                                                   # cùng đặc tả, chỉ trên những năm của bước 7
TEN_HQ = dict(mot_hat="Bảng 5 cột 5, ngân hàng một hạt, t−1 và t−2", nam_t="Bảng 2 cột 1, năm t", tre1="Bảng 2 cột 2, t−1", tre2="Bảng 2 cột 3, t−2", tre01="Bảng 2 cột 4, t và t−1", tre12="Bảng 2 cột 5, t−1 và t−2", tre012="Bảng 2 cột 6, t, t−1, t−2", gd1="Bảng 8 cột 2, 1990–2004", gd2="Bảng 8 cột 3, 2005–2019",
              tre1_0219="đặc tả của Bảng 2 cột 2, chỉ 2002–2019", tre12_0219="đặc tả của Bảng 2 cột 5, chỉ 2002–2019")
BIEN = ("edd", "gdd", "mua", "mua2")


def doc_bang(): return {k: L.doc(k) for k in ("jio_nam", "nhiet_nam", "trong_so", "mot_hat")}


def loc_ngan_hang(j, nguong=0.2, nguon="ca_hai", nn="tb", nam=NAM_JIO):
    """Các bước lọc tr. 12–13 của bài, đếm sau từng bước, rồi cắt đuôi 0,5% và 99,5% trên tỷ lệ năm (tr. 13: cắt khi dựng dữ liệu, trước khi ghép thời tiết)."""
    d = j[j.nam.between(*nam)]; dem = [("ngân hàng thương mại, 48 bang", len(d), d.cert.nunique())]
    def giu(ten, m):
        nonlocal d; d = d[m(d)]; dem.append((ten, len(d), d.cert.nunique()))
    giu("từng có vay nông nghiệp trong 1990–2019", lambda x: x.tung_co_nn == 1 if "tung_co_nn" in x else x.cert.isin(x.loc[x.du_no_nn_tb4 > 0, "cert"])); giu("đủ bốn quý", lambda x: x.so_quy == 4); giu("có báo quá hạn và ngừng tính lãi", lambda x: x.co_bao == 1)
    if nguon == "thuong": giu("chỉ cột thường", lambda x: x.nguon_qh == "thuong")          # bỏ cả năm có quý dùng cột của ngân hàng nhỏ ("lan")
    giu(f"vay nông nghiệp nước ngoài dưới {nguong:g}", lambda x: x.vay_nn_ngoai.fillna(0) < nguong); giu("dư nợ nông nghiệp khác 0 (tỷ lệ tính được)", lambda x: x.ty_le_bp.notna() & (x.du_no_nn_tb4 > 0))
    if nn == "bon": giu("dư nợ nông nghiệp khác 0 ở cả bốn quý", lambda x: x.so_quy_nn == 4)
    d = d.sort_values(["cert", "nam"], ignore_index=True); d["y"] = L.cat_duoi(d.ty_le_bp, 0.005); return d, dem


def ban_do(nhiet, cach, nam=(1951, 2023)):
    """Bản đồ thời tiết theo cách hiểu về tháng và về GDD. Mưa bình phương tính ở cấp hạt rồi mới gộp lên ngân hàng (cách bài làm với Tmax bình phương, ghi chú Bảng 4)."""
    m, g = cach["mua"], cach["gdd"]; e = "lt_" if g == "lt_" else ""; t = {f"gdd_{g}{m}": "gdd", f"edd_{e}{m}": "edd", f"mua_{m}": "mua", f"gdd_{g}{m}_p1": "gdd_p1", f"edd_{e}{m}_p1": "edd_p1"}
    return L.BanDo(nhiet.loc[nhiet.nam.between(*nam), ["fips", "nam", *t]].rename(columns=t), list(t.values())).them("mua2", lambda b: b["mua"] ** 2)


def bang_trong_so(ts, tre):
    """Cách "nam_truoc": chỉ dùng chi nhánh ở các cặp ngân hàng–năm có vay nông nghiệp (trong_bang = 1), theo lời văn tr. 13 của bài."""
    return ts[ts.trong_bang == 1] if tre == "nam_truoc" else ts


def nam_trong_so(nam, l, tre):
    """Trọng số chi nhánh của năm nào, cho thời tiết trễ l năm của năm kết quả."""
    return nam - dict(nam_tre=l, nam_t=0, nam_truoc=l + 1)[tre]


def dung_mau(B, cach, nho=None):
    """Bảng ngân hàng–năm có đủ thời tiết ở t, t−1, t−2. nho: chỗ nhớ tạm để các cách hiểu dùng chung phần đã tính."""
    nho = {} if nho is None else nho; k1, k2, k3 = ("loc", cach["nguong"], cach["nguon"], cach["nn"]), ("bd", cach["mua"], cach["gdd"]), ("gan", cach["nguong"], cach["nguon"], cach["nn"], cach["tron"], cach["tre"])
    if k1 not in nho: nho[k1] = loc_ngan_hang(B["jio_nam"], cach["nguong"], cach["nguon"], cach["nn"])
    if k2 not in nho: nho[k2] = ban_do(B["nhiet_nam"], cach)
    d, dem = nho[k1]; bd = nho[k2]
    if k3 not in nho: nho[k3] = {l: L.gan_mang(d.cert, d.nam, nam_trong_so(d.nam, l, cach["tre"]), bang_trong_so(B["trong_so"], cach["tre"]), cach["tron"], bd) for l in (0, 1, 2)}
    gan = nho[k3]; cot = list(BIEN) + ["gdd_p1", "edd_p1"]; m = d[["cert", "nam", "y", "du_no_nn_tb4"]].copy(); m["mot_hat"] = m.cert.map(B["mot_hat"].drop_duplicates("cert").set_index("cert").mot_hat).fillna(0).astype(int)
    for l in (0, 1, 2): m[[f"{c}{l}" for c in cot]] = gan[l].cot(bd, cot, lambda t: t - l)
    m["du"] = np.where(m.gdd0.isna(), -1, np.where(m.gdd1.isna(), 0, np.where(m.gdd2.isna(), 1, 2)))          # số năm trễ có đủ thời tiết: các mẫu lồng nhau như ba số n của Bảng 2
    return dict(m=m, gan=gan, bd=bd, dem=dem)


def chon_dong(M, ten):
    """Mặt nạ dòng của một hồi quy: đủ thời tiết tới năm trễ xa nhất, đúng nhóm hoặc giai đoạn, bỏ ngân hàng chỉ còn một dòng."""
    m = M["m"]; goc = THEM.get(ten, ten); g = (m.du >= max(HOI_QUY[goc])).to_numpy()
    if ten in THEM: g &= m.nam.between(*NAM_D).to_numpy()
    if ten == "mot_hat": g &= (m.mot_hat == 1).to_numpy()
    if ten == "gd1": g &= (m.nam <= CHIA).to_numpy()
    if ten == "gd2": g &= (m.nam > CHIA).to_numpy()
    i = np.flatnonzero(g); return i[L.bo_dong_le(m.cert.to_numpy()[i])] if len(i) else i


def ten_bien(ten): return [f"{c}{l}" for l in HOI_QUY[THEM.get(ten, ten)] for c in BIEN]


def bang_mau(M, g):
    """Bảng 1 của bài, trên mẫu của Bảng 2 cột 1 (n = 167.141; độ lệch chuẩn 2,51 trùng số ghi ở cột đó).
    Mức A còn đòi n và độ lệch chuẩn của năm hồi quy quyết định cũng khớp."""
    m = M["m"].iloc[chon_dong(M, "nam_t")]; f = L.dong_A
    return [f("số quan sát", g["n"], len(m), L.NGUONG_N), f("nợ xấu, trung bình", g["y"][0], m.y.mean(), L.NGUONG_TB), f("nợ xấu, độ lệch chuẩn", g["y"][1], m.y.std(), L.NGUONG_DLC), f("GDD, trung bình", g["gdd"][0], m.gdd0.mean(), L.NGUONG_TB), f("GDD, độ lệch chuẩn", g["gdd"][1], m.gdd0.std(), L.NGUONG_DLC),
            f("EDD, trung bình", g["edd"][0], m.edd0.mean(), L.NGUONG_TB), f("EDD, độ lệch chuẩn", g["edd"][1], m.edd0.std(), L.NGUONG_DLC), f("mưa, trung bình", g["mua"][0], m.mua0.mean(), L.NGUONG_TB, False), f("mưa, độ lệch chuẩn", g["mua"][1], m.mua0.std(), L.NGUONG_DLC, False),
            f("GDD, lớn nhất", g["gdd_max"], m.gdd0.max(), L.NGUONG_TB, False), f("EDD, lớn nhất", g["edd_max"], m.edd0.max(), L.NGUONG_TB, False), f("nợ xấu, lớn nhất (ngưỡng cắt đuôi)", g["y_max"], m.y.max(), L.NGUONG_TB, False), f("nợ xấu, phân vị 75", g["y_p75"], m.y.quantile(.75), L.NGUONG_TB, False),
            f("dư nợ, trung bình (nghìn USD)", g["du_no"][0], m.du_no_nn_tb4.mean(), None, False), f("dư nợ, trung vị (nghìn USD)", g["du_no_trung_vi"], m.du_no_nn_tb4.median(), None, False)] + \
           [f(f"n, {TEN_HQ[t]}", g["hoi_quy"][t][2], len(chon_dong(M, t)), L.NGUONG_N, t in L.CHINH_JIO) for t in HOI_QUY if t != "nam_t"] + \
           [f(f"nợ xấu, độ lệch chuẩn, {TEN_HQ[t]}", g["hoi_quy"][t][3], M["m"].y.iloc[chon_dong(M, t)].std(), L.NGUONG_DLC) for t in L.CHINH_JIO] + \
           [f(f"tỷ lệ dòng còn lại, {TEN_HQ[t]}", g["hoi_quy"][t][2] / g["n"], len(chon_dong(M, t)) / len(m), L.NGUONG_N, False) for t in ("tre1", "tre12")]


def diem(b, chi_tieu):
    d = b.set_index("chi_tieu"); return max(abs(d.loc[c, "lech_pt"]) / d.loc[c, "nguong_pt"] for c in chi_tieu)


def thu_cac_cach(B, g, noi=print):
    """Chọn cách hiểu về vay nông nghiệp trước (bằng n), rồi đổi từng dòng một của mục 3.2 trên nền đó, rồi ghép cách gần nhất của từng dòng. Chỉ có thống kê mô tả, không có hồi quy."""
    da, nho = [], {}; G3 = ["GDD, trung bình", "GDD, độ lệch chuẩn", "GDD, lớn nhất"]
    def thu(cach, vi):
        cu = next((x for x in da if x["cach"] == cach), None)
        if cu: return cu
        if len(da) >= TOI_DA: raise RuntimeError("vượt quá 12 cách hiểu")
        M = dung_mau(B, cach, nho); b, qua, lech = L.xet_muc_A(bang_mau(M, g)); x = dict(stt=len(da) + 1, cach=cach, vi=vi, M=M, dong=M["m"][["cert", "nam"]], bang=b, qua=qua, ve=None, lech=lech); da.append(x); d = b.set_index("chi_tieu").dung
        noi(f"  cách {x['stt']:2d} [{vi}] n = {d['số quan sát']:,.0f}; nợ xấu {d['nợ xấu, trung bình']:.2f} ({d['nợ xấu, độ lệch chuẩn']:.1f}) bp; GDD {d['GDD, trung bình']:.1f} ({d['GDD, độ lệch chuẩn']:.1f}); EDD {d['EDD, trung bình']:.1f} ({d['EDD, độ lệch chuẩn']:.1f}) → " + ("QUA mức A" if qua else f"KHÔNG qua mức A, lệch đầu tiên: {lech}")); return x
    nen = thu(dict(CACH0), "cách đầu tiên ở mọi dòng"); co = set(B["nhiet_nam"].columns)
    if "so_quy_nn" in B["jio_nam"]: nen = min([nen, thu({**CACH0, "nn": "bon"}, NGHIA["nn"]["bon"])], key=lambda x: diem(x["bang"], ["số quan sát"]))          # lựa chọn này đổi n nhiều nhất nên xét trước, các dòng sau đổi trên nền đã chọn
    nen0 = dict(nen["cach"]); cuoi = dict(nen0)
    for dong, lua, ct in (("mua", ["m311"], G3 + ["mưa, trung bình", "mưa, độ lệch chuẩn"]), ("gdd", [x for x in ("b_", "lt_") if f"gdd_{x}m12" in co], G3), ("tron", ["wb", "wc"], G3[:2]),
                          ("tre", ["nam_t"] + (["nam_truoc"] if "trong_bang" in B["trong_so"] else []), [f"tỷ lệ dòng còn lại, {TEN_HQ[t]}" for t in ("tre1", "tre12")]), ("nguong", [0.1], ["số quan sát"]), ("nguon", ["thuong"], ["số quan sát", "nợ xấu, trung bình"])):
        ds = [nen] + [thu({**nen0, dong: v}, NGHIA[dong][v]) for v in lua]; cuoi[dong] = min(ds, key=lambda x: diem(x["bang"], ct))["cach"][dong]
    thu(cuoi, "ghép cách gần nhất của từng dòng"); return da


def cac_nut(ten, m, nut_chung):
    """Các bản nút phải báo. Bản chính đứng đầu."""
    r = [("phân vị đều", L.nut_ns(m.nam, "phan_vi")), ("chia đều theo năm", L.nut_ns(m.nam, "deu"))]
    return r + [("giữ nút phân vị 1990–2019", nut_chung["phan_vi"]), ("giữ nút chia đều 1990–2019", nut_chung["deu"])] if ten in ("gd1", "gd2") else r


def muc_tang(m, ten):
    """Mức tăng trung bình của GDD và EDD khi +1°C, trên đúng các dòng của hồi quy, riêng cho từng năm trễ."""
    return {f"{c}{l}": float((m[f"{c}_p1{l}"] - m[f"{c}{l}"]).mean()) for l in HOI_QUY[THEM.get(ten, ten)] for c in ("gdd", "edd")}


def chay_mot(ve, M, ten, nut):
    """Một hồi quy. ve: vé của cả cách hiểu. Trả ước lượng và tác động +1°C với sai số cụm hai chiều."""
    L.can_ve(ve, M["m"]); m = M["m"].iloc[chon_dong(M, ten)]; b = ten_bien(ten); r = L.hoi_quy(ve.mau_con(m), m, m.y.to_numpy(), m[b].to_numpy(float), b, Z=L.ns(m.nam, nut)); V = r.V("hai"); return r, V, L.mot_do(r, muc_tang(m, ten), V, r.df["hai"]), m


def lech_mau(m, goc):
    """Một hồi quy có khớp n và độ lệch chuẩn in ở đúng cột của nó không. Trả chỗ lệch đầu tiên, trống nếu khớp."""
    return L.xet_muc_A([L.dong_A("số quan sát", goc[2], len(m), L.NGUONG_N), L.dong_A("nợ xấu, độ lệch chuẩn", goc[3], m.y.std(), L.NGUONG_DLC)])[2]


def chay(B=None, g=None, noi=print, ghi=True):
    B, g = B or doc_bang(), g or L.dich("JIO"); noi(f"JIO: bảng mẫu của từng cách hiểu (chưa có hồi quy nào). Số in trong bài: {L.nguon_so_goc()}"); da = thu_cac_cach(B, g, noi)
    chinh, mo = L.chot_cach("JIO", da, ("jio_nam", "nhiet_nam", "trong_so", "mot_hat")); khop = chinh["qua"]; nhan = "mẫu khớp" if khop else "mẫu chưa khớp"          # từ đây mới có vé
    noi(f"\nĐÃ CHỐT cách {chinh['stt']} [{chinh['vi']}] và ghi vào CHON_JIO.json lúc {time.strftime('%H:%M:%S')}: {nhan}" + ("" if khop else f", chỗ lệch đầu tiên: {chinh['lech']}; đây là cách gần bài nhất theo số dòng và thống kê mô tả"))
    noi("BẢNG MẪU của cách đã chốt\n" + chinh["bang"].to_string(index=False, float_format=lambda v: f"{v:,.4g}")); noi("Các bước lọc: " + "; ".join(f"{a}: {b:,} dòng, {c:,} ngân hàng" for a, b, c in chinh["M"]["dem"])); L.ro_ri_dung_lai("bước 5", "JIO", chinh["dong"], NAM_JIO, 2, noi); H, HS, TL = [], [], []
    for x in da:
        d = x["bang"].set_index("chi_tieu").dung; la = x is chinh; z = dict(stt=x["stt"], doi=x["vi"], **{k: NGHIA[k][v] for k, v in x["cach"].items()}, n=int(d["số quan sát"]), so_nh=x["M"]["m"].cert.nunique(), tb_no_xau=d["nợ xấu, trung bình"], dlc_no_xau=d["nợ xấu, độ lệch chuẩn"], tb_nong=d["GDD, trung bình"], dlc_nong=d["GDD, độ lệch chuẩn"],
                 tb_edd=d["EDD, trung bình"], dlc_edd=d["EDD, độ lệch chuẩn"], qua_muc_A=x["qua"], do_gan=x["do_gan"], lech_dau_tien=x["lech"], ban_chinh=la); x["kq"] = {}
        if x["ve"]:                                                            # chỉ những cách đã được chốt và mở mới tới đây
            t12 = x["M"]["m"].iloc[chon_dong(x["M"], "tre12")].nam; chung = {k: L.nut_ns(t12, k) for k in ("phan_vi", "deu")}
            if la: noi("\nTÁC ĐỘNG +1°C DỰNG LẠI (bp), cách đã chốt. Sai số cụm hai chiều ngân hàng và năm, bậc tự do = số cụm nhỏ nhất − 1.")
            for ten in [*HOI_QUY, *(THEM if la else ())]:
                goc = g["hoi_quy"].get(ten); m = x["M"]["m"].iloc[chon_dong(x["M"], ten)]; lech = lech_mau(m, goc) if goc else ""
                for i, (nut, k) in enumerate(cac_nut(ten, m, chung)):
                    r, V, a, _ = chay_mot(x["ve"], x["M"], ten, k); h, vi = L.xep_hang(a["tac_dong"], a["se"], goc[:2], g["khoang_B"].get(ten), mau=lech) if goc else ("", "bài không in số nào cho đoạn này"); a2 = L.mot_do(r, muc_tang(m, ten), r.V("hai", "tung_chieu"), r.df["hai"]); q = dict(cach=x["stt"], ban_chinh=la and i == 0, nut=nut, hoi_quy=ten, n=len(m), r2_trong=r.r2_trong)
                    HS += [dict(**q, bien="+1°C", muc=h, he_so=a["tac_dong"], se=a["se"], se_tung_chieu=a2["se"], goc=goc[0] if goc else np.nan, se_goc=goc[1] if goc else np.nan, lech_theo_se_goc=(a["tac_dong"] - goc[0]) / goc[1] if goc else np.nan), dict(**q, bien="+1°C, phần GDD", he_so=a["phan_gdd"], se=a["se_gdd"], se_tung_chieu=a2["se_gdd"]), dict(**q, bien="+1°C, phần EDD", he_so=a["phan_edd"], se=a["se_edd"], se_tung_chieu=a2["se_edd"])]
                    for c, bb, s in zip(r.ten, r.b, np.sqrt(np.diag(V))): w = g["he_so"].get(ten, {}).get(c, (np.nan, np.nan)); HS.append(dict(**q, bien=c, he_so=float(bb), se=float(s), goc=w[0], se_goc=w[1], muc_tang=muc_tang(m, ten).get(c, np.nan)))
                    if i == 0: x["kq"][ten] = dict(hang=h, vi=vi, a=a)
                    if la:
                        c95 = L.tdist.ppf(.975, a["df"]); l, bac = L.muc_lech(goc[0], a["tac_dong"]) if goc else (np.nan, "")
                        if goc: TL.append(dict(hoi_quy=TEN_HQ[ten], ma=ten, nut=nut, dai_luong="+1°C, bp", goc=goc[0], se_goc=goc[1], dung=a["tac_dong"], se_dung=a["se"], lech_pt=l, bac_lech=bac, nhan=h, ly_do=vi, trai_dau=bool(goc[0] * a["tac_dong"] < 0), quyet_nhan=ten in L.CHINH_JIO and i == 0, n_goc=goc[2], n_dung=len(m), nhan_mau="mẫu chưa khớp" if lech else "mẫu khớp", doc=L.doc_so_goc(a["tac_dong"], a["tac_dong"] - c95 * a["se"], a["tac_dong"] + c95 * a["se"], goc[0]), nguon_so_goc=L.nguon_so_goc()))
                        noi(f"  {TEN_HQ[ten]:48s} [{nut:26s}] {a['tac_dong']:+7.2f} ({a['se']:.2f}) = GDD {a['phan_gdd']:+.2f} + EDD {a['phan_edd']:+.2f} | " + (f"bài {goc[0]:+.2f} ({goc[1]:.2f}), lệch {l:+.0f}% ({bac}) | n {len(m):,} | nhãn {h} ({vi})" if goc else f"n {len(m):,} | {vi}"))
                if ten == "mot_hat" and la and x["kq"][ten]["hang"] == "D": noi("  → Bản một hạt chưa khớp: chỗ lệch nằm ở nợ xấu hoặc ở nhiệt, không phải ở trọng số.")
            x["muc"] = L.hang_ca_bai([x["kq"][t]["hang"] for t in L.CHINH_JIO]) if x["qua"] else "D"; z |= {f"tac_dong_{t}": x["kq"][t]["a"]["tac_dong"] for t in HOI_QUY} | {f"muc_{t}": x["kq"][t]["hang"] for t in HOI_QUY} | dict(muc=x["muc"])
        else: z |= {f"tac_dong_{t}": "chưa mở" for t in HOI_QUY} | dict(muc="không qua A, không mở")
        H.append(z)
    k = chinh["kq"]; hai = [k[t]["a"]["tac_dong"] for t in ("gd1", "gd2")]; kq = dict(bai="JIO", so_cach_da_thu=len(da), mau_khop=khop, nhan_mau=nhan, cac_cach_qua_A=[x["stt"] for x in da if x["qua"]], ban_chinh=chinh["stt"], cach=chinh["cach"], muc=chinh["muc"], muc_tung_hoi_quy={t: k[t]["hang"] for t in HOI_QUY}, ly_do={t: k[t]["vi"] for t in HOI_QUY}, trai_dau=any(z["trai_dau"] for z in TL if z["quyet_nhan"]),
              hai_giai_doan_trai_dau=hai[0] * hai[1] < 0, cho_lech_dau_tien="" if chinh["muc"] == "B" else chinh["lech"] or next((f"{TEN_HQ[t]}: {k[t]['vi']}" for t in HOI_QUY if t in L.CHINH_JIO and k[t]["hang"] != "B"), ""), n=int(chinh["bang"].dung.iloc[0]), gia=L.la_gia(), lech_edd_pt=float(chinh["bang"].set_index("chi_tieu").lech_pt["EDD, trung bình"]))
    noi(f"JIO: nhãn {kq['muc']}, {nhan} (lấy nhãn thấp nhất của năm hồi quy: một hạt; t−1; t−1 và t−2; 1990–2004; 2005–2019). " + {"B": "Dựng lại được", "C": "Dựng lại gần đúng", "D": "Chưa dựng lại được; chỗ lệch đầu tiên: " + kq["cho_lech_dau_tien"] + ". Nhãn này không nói gì về bài gốc đúng hay sai"}[kq["muc"]] + ". Nhãn không chặn bước 6 và 7.")
    if len(mo) > 1: noi("Các cách khác cũng qua mức A: " + "; ".join(f"cách {x['stt']} nhãn {x['muc']}" for x in mo if x is not chinh))
    if ghi:
        L.luu_theo_bai("CACH_HIEU.csv", pd.DataFrame(H), "JIO"); L.luu("bang_mau_JIO.csv", pd.concat([x["bang"].assign(cach=x["stt"], ban_chinh=x is chinh, nguon_so_goc=L.nguon_so_goc()) for x in da])); L.luu("muc_JIO.json", kq); L.luu_theo_bai("he_so.csv", pd.DataFrame(HS), "JIO"); L.luu_theo_bai("muc_tai_lap.csv", pd.DataFrame(TL), "JIO")
    return kq, da


if __name__ == "__main__":
    L.kiem_bam(); L.kiem_loai_du_lieu(); L.can_hieu_chuan(); nk = L.NhatKy("5_dung_JIO"); chay(noi=nk); nk.xong()
