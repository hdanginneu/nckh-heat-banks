"""Nội dung sáu bảng. Mỗi hàm trả về một Bang; số lấy thẳng từ tệp, chỉ chọn, xếp và làm tròn."""
from dataclasses import dataclass, field

import dinh_dang as dd
from nguon import CAU_CANH_BAO, CHUA_CO, ThieuTep, dong

TEN_BANG = {
    "T1": "Bảng 1. Từ mọi tổ chức xuống mẫu cuối: số dòng ngân hàng–năm bị loại theo từng lý do",
    "T2": "Bảng 2. Nóng thêm 1°C và năng suất ngô, đậu tương, 1995–2024",
    "T3": "Bảng 3. Vay nông nghiệp và độ nóng theo FarmShare, 1995–2024",
    "T4": "Bảng 4. Tỷ trọng vay nông nghiệp và độ nóng: các phép thử lại",
    "T5": "Bảng 5. Giá trị p và tỷ lệ báo nhầm theo độ dài khối",
    "T6": "Bảng 6. Tổn thất cho vay cộng dồn 1 tới 6 năm và độ nóng",
}
NGUON_BANG = {"T1": ["r18"], "T2": ["r12"], "T3": ["r16"], "T4": ["r16"], "T5": ["r16"], "T6": ["r16"]}

DON_VI = ("Hệ số: khi mọi ngày tháng 4–9 nóng thêm 1°C, phần đổi thêm ứng với mỗi 10 điểm % FarmShare. "
          "Độ nóng đo bằng độ–ngày trên 29°C, tháng 4–9.")
FARMSHARE = ("FarmShare: tỷ trọng vay nông nghiệp trong tổng dư nợ ở ba năm nền của ngân hàng "
             "(1991–1993 với ngân hàng có từ đầu mẫu).")
HAI_COT = ("A: mẫu rộng. C: mô hình chính, chỉ gồm dòng có số ngô–đậu tương và có thêm ngô–đậu tương "
           "trong mô hình.")
DAU_TRONG = "Dấu “–”: tệp kết quả không có số này."


@dataclass
class Phan:
    cot: list                      # tên cột (hàng tiêu đề dưới cùng)
    dong: list                     # mỗi dòng: danh sách chữ; dòng một phần tử là dòng nhóm
    rong: list                     # bề rộng cột, cm
    nhom_cot: list = None          # [(chữ, số cột)], hàng tiêu đề trên
    tieu_de: str = None
    trai: tuple = (0,)             # các cột căn trái


@dataclass
class Bang:
    ma: str
    phan: list = field(default_factory=list)
    chu_thich: list = field(default_factory=list)
    csv: list = field(default_factory=list)
    ngang: bool = False
    co_p: bool = True

    @property
    def tieu_de(self):
        return TEN_BANG[self.ma]


def _lay(ham):
    try:
        return ham(), None
    except ThieuTep as e:
        return None, str(e)


def _cau_bao_nham(k):
    if k is None:
        return f"Tỷ lệ báo nhầm: {CHUA_CO} (thiếu chon_khoi.json)."
    return (f"Phép kiểm khối {k.dai} năm báo nhầm {dd.dai(*k.chinh())} ở mức 5%, đo trên số giả có hệ số thật "
            f"bằng 0; khoảng chấp nhận là 2,5–7,5%.")


def _cach_p(r, them=""):
    return (f"p: tráo các khối {dd.nguyen(r['dai_khoi'])} năm của nhiệt, {dd.nguyen(r['so_cach_xep'])} cách xếp{them}. "
            f"Khoảng 90%: dựng bằng cách đảo chính phép tráo khối đó.")


def _nguon(ng, ten, tep):
    ma = None
    if ten == "r16":
        try:
            ma = ng.json("r16", "lan_chay.json").get("ma")
        except ThieuTep:
            pass
    return f"Nguồn: tính toán của nhóm, {ten}: {', '.join(tep)}" + (f"; mã lần chạy {ma}." if ma else ".")


# ---------------------------------------------------------------- T1
def t1(ng, k):
    d = ng.csv("r18", "kiem/1_pheu.csv")
    ten = {"moi_to_chuc": "Mọi tổ chức có báo cáo cuối năm t",
           "khong_phai_nhtm": "không phải ngân hàng thương mại",
           "nhtm_ngoai_48_bang_va_DC": "trụ sở ngoài 48 bang và DC",
           "vao_mau": "Mẫu cuối (dòng ngân hàng–năm)",
           "ngan_hang_vao_mau": "Số ngân hàng trong mẫu cuối"}
    cot = [c for c in d.columns if c != "nam"]
    nam = d["nam"].astype(str)
    ca_ky = d[nam == "cả kỳ"]
    if len(ca_ky) != 1:
        raise ThieuTep("r18/kiem/1_pheu.csv: không có dòng 'cả kỳ'")
    ca_ky = ca_ky.iloc[0]
    tung = d[nam != "cả kỳ"]
    ma, i = {}, 0
    for c in cot:
        if c in ("moi_to_chuc", "vao_mau", "ngan_hang_vao_mau"):
            ma[c] = {"moi_to_chuc": "Mọi tổ chức", "vao_mau": "Mẫu cuối", "ngan_hang_vao_mau": "Ngân hàng"}[c]
        else:
            i += 1
            ma[c] = f"({i})"
    a = Phan(["Cột", "Bước", "Số dòng, cả kỳ"], [], [2.4, 11.0, 3.4], tieu_de="Phần A. Cộng cả kỳ", trai=(0, 1))
    for c in cot:
        loai = ma[c].startswith("(")
        a.dong.append([ma[c] if loai else "", ("Loại: " if loai else "") + ten.get(c, c), dd.nguyen(ca_ky[c])])
    b = Phan(["Năm"] + [ma[c] for c in cot], [],
             [1.3] + [1.5 if not ma[c].startswith("(") else 0.9 for c in cot],
             tieu_de="Phần B. Theo từng năm (số cột như ở phần A)")
    for _, r in tung.iterrows():
        b.dong.append([str(r["nam"])] + [dd.nguyen(r[c]) for c in cot])
    b.dong.append(["Cả kỳ"] + [dd.nguyen(ca_ky[c]) for c in cot])
    bg = Bang("T1", [a, b], co_p=False)
    y = [str(x) for x in tung["nam"]]
    bg.chu_thich = [
        f"Đơn vị: dòng ngân hàng–năm; hàng cuối phần A đếm số ngân hàng khác nhau. Năm: mùa hè {y[0]}–{y[-1]}.",
        "Mỗi dòng bị loại chỉ tính vào một lý do, là lý do gặp trước theo thứ tự trong bảng. "
        "t là năm của mùa hè; t−1 là năm liền trước.",
        "Bảng này chỉ đếm, không có giá trị p.",
        _nguon(ng, "r18", ["kiem/1_pheu.csv"])]
    bg.csv = [dict({"nam": r["nam"]}, **{c: r[c] for c in cot}) for _, r in d.iterrows()]
    loai = [c for c in cot if ma[c].startswith("(")]
    for _, r in d.iterrows():
        if r["moi_to_chuc"] - sum(r[c] for c in loai) != r["vao_mau"]:
            ng.ghi(f"T1: năm {r['nam']}: mọi tổ chức trừ các lý do loại không bằng mẫu cuối.")
    return bg


# ---------------------------------------------------------------- T2
def t2(ng, k):
    d = ng.csv("r12", "T7_nang_suat.csv")
    d = d[(d["tu"] == 1995) & (d["den"] == 2024) & (d["mua"] == 1)]
    bg = Bang("T2")
    ph = Phan(["Cây"] + ["Hệ số", "p", "Số dòng"] * 2, [], [3.0] + [2.5, 2.0, 2.3] * 2,
              nhom_cot=[("", 1), ("Vùng × năm", 3), ("Bang × năm", 3)])
    co = []
    for cay, ten in (("ngo", "Ngô"), ("dau", "Đậu tương")):
        chu, raw = [ten], {"cay": ten}
        for nh in ("region", "state"):
            r, loi = _lay(lambda: dong(d, cay=cay, nhom=nh))
            if r is None:
                ng.ghi(f"T2: {loi}")
                chu += [CHUA_CO, dd.TRONG, dd.TRONG]
                continue
            co.append(r)
            chu += [dd.so(r["beta_1C"]), dd.p(r["p_khoi"]), dd.nguyen(r["so_dong"])]
            t = {"region": "vung_nam", "state": "bang_nam"}[nh]
            raw.update({f"{t}_beta_1C": r["beta_1C"], f"{t}_p_khoi": r["p_khoi"], f"{t}_so_dong": r["so_dong"]})
        ph.dong.append(chu)
        bg.csv.append(raw)
    if not co:
        raise ThieuTep("r12/T7_nang_suat.csv: không có dòng 1995–2024 có kiểm soát mưa")
    khoi = sorted({(int(r["khoi"]), int(r["so_cach"])) for r in co if not dd.thieu(r["khoi"])})
    nam = sorted({int(r["so_nam"]) for r in co})
    bg.phan = [ph]
    bg.chu_thich = [
        "Hệ số: thay đổi của log năng suất khi mọi ngày tháng 4–9 nóng thêm 1°C (cột beta_1C). "
        "Độ nóng đo bằng độ–ngày trên 29°C, tháng 4–9.",
        f"Mẫu: hạt × năm, {' và '.join(map(str, nam))} mùa hè 1995–2024. Mọi ô đều có kiểm soát mưa. "
        "“Vùng × năm”, “Bang × năm”: hiệu ứng cố định đi kèm.",
        "p: " + "; ".join(f"tráo các khối {a} năm, {dd.nguyen(b)} cách xếp" for a, b in khoi)
        + ". Tệp nguồn không có khoảng tin cậy nên bảng không in khoảng.",
        "Tỷ lệ báo nhầm ở các bảng khác đo trên khung ngân hàng; tệp nguồn không có số tương ứng cho năng suất.",
        _nguon(ng, "r12", ["T7_nang_suat.csv"])]
    if k and any(a != k.dai for a, _ in khoi):
        ng.ghi(f"LỆCH: r12 dùng khối {khoi}, chon_khoi.json ghi {k.dai} năm.")
    return bg


# ---------------------------------------------------------------- T3
def _ghi_raw(raw, c, r, cot=("he_so", "ci90_lo", "ci90_hi", "p_khoi", "n", "so_NH")):
    for x in cot:
        raw[f"{c}_{x}"] = r[x]


def ba_uoc_luong(ng):
    """Bốn hàng của T3: (tên, hàm lấy dòng theo cột A/C)."""
    p1 = lambda c: dong(ng.csv("r16", "p1_cac_cot.csv"), cot=c, y="DSHR")
    p6 = lambda c: dong(ng.csv("r16", "p6_log_ty_so.csv"), cot=c, ban="chính", y="DLR")
    p7 = lambda t: lambda c: dong(ng.csv("r16", "p7_vung_nam_farmshare.csv"), cot=c, ten_y=t)
    return [("Tỷ trọng vay nông nghiệp (điểm %)", p1),
            ("Log tỷ số vay nông nghiệp / vay khác (100 × log)", p6),
            ("Vùng × năm × FarmShare: tỷ trọng (điểm %)", p7("tỷ trọng")),
            ("Vùng × năm × FarmShare: log tỷ số (100 × log)", p7("log tỷ số"))]


def t3(ng, k):
    if k is None:
        raise ThieuTep("r16/chon_khoi.json")
    bg = Bang("T3")
    ph = Phan(["Ước lượng", "A: mẫu rộng", "C: mô hình chính"], [], [6.2, 5.2, 5.2])
    co, dem = [], []
    for ten, ham in ba_uoc_luong(ng):
        chu, raw, n = [ten], {"hang": ten}, []
        for c in "AC":
            r, loi = _lay(lambda: ham(c))
            if r is None:
                ng.ghi(f"T3, {ten}, {c}: {loi}")
                chu.append(CHUA_CO)
                n.append(CHUA_CO)
                continue
            co.append(r)
            chu.append(f"{dd.so(r['he_so'])}\n{dd.khoang(r['ci90_lo'], r['ci90_hi'])}\np = {dd.p(r['p_khoi'])}"
                       .replace("p = <", "p <"))
            n.append(f"{dd.nguyen(r['n'])}; {dd.nguyen(r['so_NH'])}")
            _ghi_raw(raw, c, r)
        ph.dong.append(chu)
        dem.append((ten, n))
        bg.csv.append(raw)
    if not co:
        raise ThieuTep("r16: không có tệp nào của T3")
    ph.dong.append(["Số dòng; số ngân hàng"])
    for ten, n in dem:
        ph.dong.append([ten.rsplit(" (", 1)[0]] + n)
    bn = dd.dai(*k.chinh())
    ph.dong.append([f"Tỷ lệ báo nhầm ở mức 5%, khối {k.dai} năm", bn, bn])
    bg.csv.append({"hang": f"ty_le_bao_nham_khoi_{k.dai}_nam", "bao_nham_nho_nhat": k.chinh()[0],
                   "bao_nham_lon_nhat": k.chinh()[1]})
    bg.phan = [ph]
    nam = sorted({r["nam"] for r in co})
    bg.chu_thich = [
        "Mỗi ô: hệ số; khoảng 90% trong ngoặc vuông; p. " + DON_VI + " " + _do_ngay(ng),
        "Kết quả là thay đổi từ năm t−1 tới năm t. " + FARMSHARE,
        "Hai hàng đầu dùng một độ dốc chung cho nhiệt × FarmShare; hai hàng “Vùng × năm × FarmShare” cho độ dốc "
        "theo FarmShare khác nhau ở từng vùng–năm. Log tỷ số chỉ tính được ở dòng có vay nông nghiệp dương ở cả hai năm.",
        f"Mẫu: ngân hàng cộng đồng, mùa hè {', '.join(nam)}. " + HAI_COT,
        _cach_p(co[0]) + " " + _cau_bao_nham(k),
        _nguon(ng, "r16", ["p1_cac_cot.csv", "p6_log_ty_so.csv", "p7_vung_nam_farmshare.csv", "chon_khoi.json"])]
    return bg


def _do_ngay(ng):
    """Số độ–ngày ứng với +1°C, chỉ in khi chắc r16 dùng đúng tệp don_vi.json này của r18."""
    try:
        can = ng.json("r16", "lan_chay.json")["dau_vao"]["don_vi.json"]["sha256"]
        if can == ng.bam("r18", "don_vi.json"):
            return f"+1°C ứng với {dd.so(ng.json('r18', 'don_vi.json')['do_ngay_1C'], 1)} độ–ngày."
        ng.ghi("Đơn vị +1°C: don_vi.json mà r16 đã dùng khác tệp trong r18, nên T3 không in số độ–ngày.")
    except (ThieuTep, KeyError, TypeError):
        ng.ghi("Đơn vị +1°C: không đối chiếu được don_vi.json giữa r16 và r18, nên T3 không in số độ–ngày.")
    return ""


# ---------------------------------------------------------------- T4 (và H5)
def _hoa(s):
    return s[:1].upper() + s[1:]


def thu_lai(ng):
    """Danh sách nhóm: (tên nhóm, [(nhãn, {A: ô, C: ô})]). Ô = dict số gốc, None (không áp dụng) hoặc CHUA_CO."""
    def o(r, he_so="he_so", n="n", co_khoang=True, p="p_khoi"):
        return {"he_so": r[he_so], "ci90_lo": r["ci90_lo"] if co_khoang else None,
                "ci90_hi": r["ci90_hi"] if co_khoang else None, "p": r[p] if p else None, "n": r[n] if n else None}

    def hai(ham):
        kq = {}
        for c in "AC":
            r, loi = _lay(lambda: ham(c))
            if loi:
                ng.ghi(f"T4/H5: {loi}")
            kq[c] = r if r is not None else CHUA_CO
        return kq

    def tep(ten_tep, ham):
        """Chạy ham(bảng); thiếu tệp thì một hàng 'chưa có kết quả'."""
        try:
            return ham(ng.csv("r16", ten_tep))
        except ThieuTep as e:
            ng.ghi(f"T4/H5: {e}")
            return [(ten_tep, {"A": CHUA_CO, "C": CHUA_CO})]

    nhom = []
    p1 = lambda c: o(dong(ng.csv("r16", "p1_cac_cot.csv"), cot=c, y="DSHR"))
    nhom.append(("Ước lượng gốc", [("Mẫu 30 năm, nền chính", hai(p1))]))

    dat2 = None
    try:
        from nguon import Khoi
        dat2 = Khoi(ng).hai_nua_dat()
    except (ThieuTep, KeyError, TypeError, ValueError):
        pass

    def nua(d):
        g = lambda **t: hai(lambda c: o(dong(d, cot=c, y="DSHR"), co_khoang=False, **t))
        chenh = g(he_so="chenh", n=None, p="p_chenh")
        if dat2 is False:
            for v in chenh.values():
                if isinstance(v, dict):
                    v["p"] = None
        return [("Nửa đầu 1995–2009", g(he_so="he_so_nua_dau", n="n_dau", p=None)),
                ("Nửa sau 2010–2024", g(he_so="he_so_nua_sau", n="n_sau", p=None)),
                ("Mức chênh, nửa sau trừ nửa đầu", chenh)]
    nhom.append(("Hai nửa mẫu, chỉ ngân hàng có ở cả hai nửa", tep("p8_hai_nua.csv", nua)))

    nhom.append(("Đổi hiệu ứng cố định và xu hướng", [
        ("Bang × năm thay cho vùng × năm", hai(lambda c: o(dong(ng.csv("r16", "p4_bang_nam.csv"), cot=c, y="DSHR")))),
        ("Thêm xu hướng thẳng từng bang", hai(lambda c: p1(c + "_xh")))]))

    def nen(d):
        d = d[d["y"] == "DSHR"]
        kq = []
        for (nh, nd, bn) in dict.fromkeys(zip(d["nhom"], d["nam_dung"], d["bien_nen"])):
            nhan = (f"{_hoa(bn)}, cùng dòng ({nh})" if bn == "nền chính" else _hoa(bn)
                    if bn.startswith("nền") else f"Nền {bn}") + ("" if nd == "mọi năm" else f"; {nd}")
            kq.append((nhan, hai(lambda c: o(dong(d, cot=c, nhom=nh, nam_dung=nd, bien_nen=bn)))))
        return kq

    def nen_lai(d):
        d = d[d["y"] == "DSHR"]
        return [(f"{kn}: {bn}", hai(lambda c: o(dong(d, cot=c, khoang_nam=kn, bien_nen=bn), co_khoang=False, p=None)))
                for (kn, bn) in dict.fromkeys(zip(d["khoang_nam"], d["bien_nen"]))]
    nhom.append(("Nền đo lúc khác", tep("p2_nen_khac.csv", nen) + tep("p8_nen_do_lai.csv", nen_lai)))

    TU_HOC = "thước nóng tự học"

    def hoc(d):
        d = d[(d["y"] == "DSHR") & d["ban"].str.startswith(TU_HOC)]
        if d.empty:
            tt = ""
            try:
                tt = ng.json("r16", "dc_thuoc_tu_hoc.json").get("trang_thai", "")
            except ThieuTep:
                pass
            ng.ghi(f"T4/H5: thước tự học {CHUA_CO}. {tt}")
            return [("Thước tự học", {"A": CHUA_CO, "C": CHUA_CO})]
        g = lambda **t: hai(lambda c: o(dong(d, cot=c), **t))
        return [("Thước tự học, theo đơn vị của r12", g()),
                ("Thước 29°C, cùng dòng, cùng đơn vị đó", g(he_so="so_goc", co_khoang=False, p=None))]
    nhom.append(("Thước nóng tự học", tep("dc_doi_chung.csv", hoc)))

    def doi(d):
        d = d[(d["y"] == "DSHR") & ~d["ban"].str.startswith(TU_HOC)]
        return [(_hoa(b), hai(lambda c: o(dong(d, cot=c, ban=b)))) for b in dict.fromkeys(d["ban"])]

    def ngo(d):
        d = d[d["y"] == "DSHR"]
        kq = []
        for (b, m) in dict.fromkeys(zip(d["ban"], d["mau"])):
            x = hai(lambda c: None if d[d["cot"] == c].empty else o(dong(d, cot=c, ban=b, mau=m)))
            x = {c: None if d[d["cot"] == c].empty else x[c] for c in "AC"}
            kq.append((f"{_hoa(b)}; {m}", x))
        return kq
    nhom.append(("Các bản đối chứng", tep("dc_doi_chung.csv", doi) + tep("dc_ngo_dau_khac.csv", ngo)))
    return nhom


def t4(ng, k):
    bg = Bang("T4", ngang=True)
    ph = Phan(["Phép thử lại"] + ["Hệ số", "Khoảng 90%", "p", "Số dòng"] * 2, [],
              [8.0] + [1.8, 3.6, 1.5, 1.8] * 2,
              nhom_cot=[("", 1), ("A: mẫu rộng", 4), ("C: mô hình chính", 4)])
    co = False
    for ten, hang in thu_lai(ng):
        ph.dong.append([ten])
        for nhan, o in hang:
            chu, raw = [nhan], {"nhom": ten, "hang": nhan}
            for c in "AC":
                v = o[c]
                if isinstance(v, dict):
                    co = True
                    chu += [dd.so(v["he_so"]), dd.khoang(v["ci90_lo"], v["ci90_hi"]), dd.p(v["p"]), dd.nguyen(v["n"])]
                    raw.update({f"{c}_{x}": y for x, y in v.items()})
                else:
                    chu += [dd.TRONG if v is None else CHUA_CO] + [dd.TRONG] * 3
            ph.dong.append(chu)
            bg.csv.append(raw)
    if not co:
        raise ThieuTep("r16: không có tệp nào của T4")
    r, _ = _lay(lambda: dong(ng.csv("r16", "p1_cac_cot.csv"), cot="C", y="DSHR"))
    r2, _ = _lay(lambda: dong(ng.csv("r16", "p8_hai_nua.csv"), cot="C", y="DSHR"))
    bg.phan = [ph]
    phu = ""
    if k and k.phu:
        ds = [f"{t}: {dd.dai(v.get('nho_nhat'), v.get('lon_nhat'))}" for t, v in k.phu.items() if "hai nửa" in t]
        phu = " Tỷ lệ báo nhầm của phép so hai nửa: " + "; ".join(ds) + "." if ds else ""
    bg.chu_thich = [
        "Kết quả: thay đổi tỷ trọng vay nông nghiệp trong tổng dư nợ từ năm t−1 tới năm t, điểm %. " + DON_VI,
        FARMSHARE + " “Nền chính” là nền này; “cùng dòng (…)”: chạy lại nền chính trên đúng các dòng của nền ghi trong ngoặc.",
        "Mẫu: ngân hàng cộng đồng" + (f", mùa hè {r['nam']}" if r is not None else "")
        + ", trừ các hàng ghi khoảng năm khác. " + HAI_COT + " Ba cách đo khác của ngô–đậu tương chỉ có ở cột C.",
        (_cach_p(r) + " " if r is not None else "") + _cau_bao_nham(k),
        "Hai nửa mẫu: không in khoảng và p cho từng nửa vì mỗi nửa có quá ít khối"
        + (f"; p của mức chênh tính trên {dd.nguyen(r2['so_cach_xep'])} cách xếp" if r2 is not None else "") + "." + phu
        + (" Phép so này không đạt mốc báo nhầm nên không in p." if k and not k.hai_nua_dat() else ""),
        "Các hàng 2010–2024 và 2001–2024 chỉ có hệ số. Thước tự học đọc ở đơn vị riêng, nên so với hàng 29°C ngay "
        "dưới nó, không so với ước lượng gốc.",
        DAU_TRONG,
        _nguon(ng, "r16", ["p1_cac_cot.csv", "p2_nen_khac.csv", "p4_bang_nam.csv", "p8_hai_nua.csv",
                           "p8_nen_do_lai.csv", "dc_doi_chung.csv", "dc_ngo_dau_khac.csv", "chon_khoi.json"])]
    return bg


# ---------------------------------------------------------------- T5
def cot_p(dai, dang_dung):
    if dai == dang_dung:
        return "p_khoi"
    return "p_nam" if dai == 1 else f"p_khoi_{dai}_nam"


def t5(ng, k):
    if k is None:
        raise ThieuTep("r16/chon_khoi.json")
    d = ng.csv("r16", "p1_cac_cot.csv")
    bg = Bang("T5")
    cot = [("A", "A"), ("C", "C"), ("A_xh", "A, thêm xu hướng bang"), ("C_xh", "C, thêm xu hướng bang")]
    ph = Phan(["Độ dài khối", "Báo nhầm, nhỏ nhất–lớn nhất", "Trong 2,5–7,5%"] + [f"p, {t}" for _, t in cot], [],
              [3.0, 3.2, 2.2, 1.7, 1.7, 2.4, 2.4])
    for L, v in k.tung.items():
        chu = [f"{L} năm" + (" (đang dùng)" if L == k.dai else ""), dd.dai(v.get("nho_nhat"), v.get("lon_nhat")),
               {True: "có", False: "không"}.get(v.get("dat"), dd.TRONG)]
        raw = {"do_dai_khoi": L, "dang_dung": L == k.dai, "bao_nham_nho_nhat": v.get("nho_nhat"),
               "bao_nham_lon_nhat": v.get("lon_nhat"), "dat": v.get("dat")}
        for c, _ in cot:
            r, loi = _lay(lambda: dong(d, cot=c, y="DSHR"))
            x = cot_p(L, k.dai)
            if r is None or x not in d.columns:
                ng.ghi(f"T5, khối {L} năm, {c}: {loi or 'không có cột ' + x}")
                chu.append(CHUA_CO)
            else:
                chu.append(dd.p(r[x]))
                raw["p_" + c] = r[x]
        ph.dong.append(chu)
        bg.csv.append(raw)
    r, _ = _lay(lambda: dong(d, cot="C", y="DSHR"))
    bg.phan = [ph]
    bg.chu_thich = [
        "Kết quả: thay đổi tỷ trọng vay nông nghiệp, điểm %. Mỗi cột p là cùng một hệ số, chỉ đổi độ dài khối khi tráo.",
        "Mẫu: ngân hàng cộng đồng" + (f", mùa hè {r['nam']}" if r is not None else "") + ". " + HAI_COT,
        "Báo nhầm: tỷ lệ ra p ≤ 0,05 khi số giả có hệ số thật bằng 0, nhỏ nhất và lớn nhất qua các ô thử; đúng ra là 5%. "
        "Đo cho phép kiểm, dùng chung cho mọi cột p.",
        (f"p: tráo các khối năm của nhiệt. Khối {k.dai} năm có {dd.nguyen(r['so_cach_xep'])} cách xếp; "
         f"khối 1 năm dùng {dd.nguyen(r['so_luot_nam'])} lượt tráo lấy ngẫu nhiên. " if r is not None else "")
        + _p_nho_nhat(ng, k),
        _nguon(ng, "r16", ["p1_cac_cot.csv", "chon_khoi.json", "ck_bang.csv"])]
    return bg


def _p_nho_nhat(ng, k):
    try:
        d = luoi(ng)
        ds = [(L, d.loc[d["do_dai"] == L, "p_nho_nhat"].unique()) for L in k.tung]
        return ("p nhỏ nhất có thể ra: " + "; ".join(f"khối {L} năm {dd.so(x[0], 4)}" for L, x in ds if len(x) == 1) + ".")
    except (ThieuTep, KeyError):
        ng.ghi(f"T5: p nhỏ nhất có thể ra: {CHUA_CO} (ck_bang.csv)")
        return f"p nhỏ nhất có thể ra: {CHUA_CO}."


def luoi(ng):
    """Các ô thử mà chon_khoi.json dùng: mọi bảng trừ "đủ cỡ" (như hàm luoi của r16), phép chính, quán tính nhiệt ở mức đo được."""
    d = ng.csv("r16", "ck_bang.csv")
    d = d[(d["bang"] != "đủ cỡ") & (d["phep"] == "chính") & (d["quan_tinh_nhiet"] == "mức đo được")]
    if d.empty:
        raise ThieuTep("r16/ck_bang.csv: không có dòng của phép chính")
    return d


# ---------------------------------------------------------------- T6
def t6(ng, k):
    d = ng.csv("r16", "p9_gioi_han_ton_that.csv")
    dai = d["nhom"].astype(str).str.startswith("cộng dồn")
    bg = Bang("T6", ngang=True)
    ph = Phan(["Tổn thất tính tới"] + ["Hệ số (bp)", "Khoảng 90%", "p", "Đầu trên, bp", "Đầu trên, %"] * 2, [],
              [3.6] + [1.8, 3.7, 1.4, 1.9, 1.9] * 2,
              nhom_cot=[("", 1), ("A: mẫu rộng", 5), ("C: mô hình chính", 5)])
    COT = ("he_so", "ci90_lo", "ci90_hi", "p_khoi", "da_loai_tru_tren_bp", "da_loai_tru_tren_pct",
           "TB_ton_that_mot_nam_bp", "n", "so_NH")
    co = {}
    khoa = [(x, h) for x in dict.fromkeys(d["nhom"]) for h in sorted(d.loc[d["nhom"] == x, "so_nam_cong_don"].unique())]
    khoa.sort(key=lambda t: not str(t[0]).startswith("cộng dồn"))
    truoc = None
    for nh, h in khoa:
        if nh != truoc:
            ph.dong.append([_hoa(nh)])
            truoc = nh
        chu, raw = [f"{int(h)} năm"], {"nhom": nh, "so_nam_cong_don": h}
        for c in "AC":
            r, loi = _lay(lambda: dong(d, cot=c, nhom=nh, so_nam_cong_don=h))
            if r is None:
                ng.ghi(f"T6: {loi}")
                chu += [CHUA_CO] + [dd.TRONG] * 4
                continue
            co.setdefault(nh, {})[c] = r
            chu += [dd.so(r["he_so"]), dd.khoang(r["ci90_lo"], r["ci90_hi"]), dd.p(r["p_khoi"]),
                    dd.so(r["da_loai_tru_tren_bp"]),
                    dd.TRONG if dd.thieu(r["da_loai_tru_tren_pct"]) else dd.so(r["da_loai_tru_tren_pct"], 1) + "%"]
            _ghi_raw(raw, c, r, COT)
        ph.dong.append(chu)
        bg.csv.append(raw)
    if not dai.any() or not co:
        raise ThieuTep("r16/p9_gioi_han_ton_that.csv: không có dòng cộng dồn")
    bg.phan = [ph]
    mau, cach, tb = [], [], []
    for nh, v in co.items():
        x = v.get("C", v.get("A"))
        mau.append(f"{nh}: " + ", ".join(f"{c} {dd.nguyen(r['n'])} dòng, {dd.nguyen(r['so_NH'])} ngân hàng"
                                         for c, r in v.items()))
        cach.append(f"{nh}: khối {dd.nguyen(x['dai_khoi'])} năm, {dd.nguyen(x['so_cach_xep'])} cách xếp")
        tb.append(f"{nh}: " + ", ".join(f"{c} {dd.so(r['TB_ton_that_mot_nam_bp'], 1)}" for c, r in v.items()))
    m = k.mau_ngan() if k else None
    bn = _cau_bao_nham(k)
    if m:
        bn += f" Riêng mẫu {m[0]} của phần cộng dồn: {dd.dai(m[1], m[2])}."
        if not m[3]:
            bn += " Phép kiểm của mẫu này không đạt mốc báo nhầm; " + CAU_CANH_BAO + "."
    bg.chu_thich = [
        "Kết quả: tổn thất ròng cộng dồn từ năm của mùa hè, điểm cơ bản (bp) của dư nợ. " + DON_VI,
        "“Đầu trên”: đầu trên của khoảng 90% khi đổi sang ngân hàng có FarmShare 25% so với 0%, tính bằng bp và bằng % của "
        "tổn thất ròng trung bình một năm; ghi 0 khi cả khoảng nằm dưới 0. Tổn thất trung bình một năm (bp): "
        + "; ".join(tb) + ".",
        "Mẫu: " + "; ".join(mau) + ". " + HAI_COT,
        "p: tráo các khối năm của nhiệt; " + "; ".join(cach) + ". Khoảng 90%: dựng bằng cách đảo chính phép tráo đó.",
        FARMSHARE, bn,
        _nguon(ng, "r16", ["p9_gioi_han_ton_that.csv", "chon_khoi.json"])]
    return bg


HAM = {"T1": t1, "T2": t2, "T3": t3, "T4": t4, "T5": t5, "T6": t6}
