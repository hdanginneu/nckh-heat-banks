"""Năm hình. Bề ngang 17 cm = bề ngang chữ trên trang A4, nên cỡ chữ ở đây là cỡ chữ khi in."""
import textwrap

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, MaxNLocator

import bang as B
import dinh_dang as dd
from nguon import CAU_CANH_BAO, CHUA_CO, NHAN_GIA, ThieuTep, dong

RONG = 17 / 2.54
CO = 8
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": CO, "axes.titlesize": 8.5, "axes.labelsize": CO,
                     "xtick.labelsize": CO, "ytick.labelsize": CO, "legend.fontsize": CO, "axes.unicode_minus": True,
                     "axes.spines.top": False, "axes.spines.right": False, "pdf.fonttype": 42, "axes.linewidth": 0.6,
                     "xtick.major.width": 0.6, "ytick.major.width": 0.6})
TEN_HINH = {
    "H1": "Hình 1. Tỷ lệ báo nhầm của bốn cách tính sai số thường, theo ba kết quả",
    "H2": "Hình 2. Tỷ lệ báo nhầm của phép tráo theo độ dài khối",
    "H3": "Hình 3. Hệ số khi bỏ lần lượt từng năm",
    "H4": "Hình 4. Kết quả của mọi hồi quy, xếp từ nhỏ tới lớn, theo sáu ô",
    "H5": "Hình 5. Vay nông nghiệp và độ nóng: kết quả chính và các phép thử lại",
}
NGUON_HINH = {"H1": ["r16"], "H2": ["r16"], "H3": ["r16"], "H4": ["r14"], "H5": ["r16"]}
DEN, XAM, NHAT = "#111111", "#6e6e6e", "#dcdcdc"


def truc_so(le):
    return FuncFormatter(lambda v, _: dd.so(0.0 if abs(v) < 1e-12 else v, le))


def khung(ma, cao, chu_thich, gia, canh_bao=False):
    """Hình có phần đầu (nhãn, tên) và phần chú thích; trả về hình và vùng vẽ (trái..., tính theo tỷ lệ)."""
    ten = textwrap.wrap(TEN_HINH[ma], 84)
    d = [x for c in chu_thich for x in textwrap.wrap(c, 107)]
    h_dau = 0.12 + 0.19 * len(ten) + (0.27 if gia else 0)
    h_cuoi = 0.12 + 0.148 * len(d) + (0.2 if canh_bao else 0)
    H = cao + h_dau + h_cuoi
    f = plt.figure(figsize=(RONG, H))
    y = H - 0.06
    if gia:
        f.text(0.5, y / H, f"{NHAN_GIA} – không phải kết quả nghiên cứu", ha="center", va="top", fontsize=11, weight="bold",
               color="#a00000")
        y -= 0.27
    f.text(0.01, y / H, "\n".join(ten), ha="left", va="top", fontsize=9.5, weight="bold", linespacing=1.25)
    y = h_cuoi - 0.06
    if canh_bao:
        f.text(0.01, y / H, CAU_CANH_BAO + ".", ha="left", va="top", fontsize=CO, weight="bold")
        y -= 0.2
    f.text(0.01, y / H, "\n".join(d), ha="left", va="top", fontsize=CO, linespacing=1.28)
    return f, (h_cuoi / H, 1 - h_dau / H, H)


def luoi_o(f, vung, *a, trai=0.09, phai=0.985, duoi_in=0.42, tren_in=0.25, **kw):
    d, t, H = vung
    return f.add_gridspec(*a, left=trai, right=phai, bottom=d + duoi_in / H, top=t - tren_in / H, **kw)


def trong(ma, thieu, gia):
    f, v = khung(ma, 1.6, ["Thiếu: " + thieu], gia)
    f.text(0.5, (v[0] + v[1]) / 2, CHUA_CO, ha="center", va="center", fontsize=14)
    return f


# ---------------------------------------------------------------- H1
KQ1 = [("DSHR", "Tỷ trọng vay nông nghiệp"), ("NPL_tong", "Nợ xấu toàn ngân hàng"), ("NPL_nn", "Nợ xấu vay nông nghiệp")]
CACH1 = [("cụm ngân hàng", "#1a1a1a", ""), ("cụm hạt", "#7d7d7d", ""), ("cụm bang", "#ffffff", "////"),
         ("hai chiều ngân hàng & năm", "#d5d5d5", "....")]
TK1 = [("phổ biến", "Thiết kế: nhiệt; hiệu ứng cố định năm"),
       ("chính", "Thiết kế: nhiệt × FarmShare; hiệu ứng cố định vùng × năm")]


def h1(ng, k, gia):
    d = ng.csv("r16", "p9_bao_nham_sai_so_thuong.csv")
    f, v = khung("H1", 4.7, [
        "Cột: tỷ lệ ra p ≤ 0,05 khi nhiệt của các khối năm bị xếp lại nên không thể gây ra kết quả; đúng ra là 5% "
        "(vạch đứt). Số trên cột tính bằng %.",
        "Mẫu: ngân hàng cộng đồng, 1995–2024. Bốn cột trong mỗi nhóm là bốn cách tính sai số thường.",
        B._nguon(ng, "r16", ["p9_bao_nham_sai_so_thuong.csv"])], gia, False)
    g = luoi_o(f, v, 2, 1, hspace=0.42, tren_in=0.52, duoi_in=0.28, phai=0.95)
    moi = d[d["y"].isin([y for y, _ in KQ1])]["bao_nham_khoi"].max()
    for i, (tk, ten) in enumerate(TK1):
        a = f.add_subplot(g[i])
        for m, (c, mau, gach) in enumerate(CACH1):
            for j, (y, _) in enumerate(KQ1):
                try:
                    x = dong(d, thiet_ke=tk, y=y, sai_so_chuan=c)["bao_nham_khoi"]
                except ThieuTep as e:
                    ng.ghi(f"H1: {e}")
                    x = None
                vt = j + (m - 1.5) * 0.2
                if dd.thieu(x):
                    a.text(vt, 0, dd.TRONG, ha="center", va="bottom")
                    continue
                a.bar(vt, x * 100, 0.18, color=mau, hatch=gach, edgecolor=DEN, linewidth=0.7,
                      label=c if j == 0 else None)
                a.text(vt, x * 100 + moi * 1.5, dd.so(x * 100, 1), ha="center", va="bottom",
                       bbox=dict(fc="white", ec="none", pad=0.6), zorder=4)
        a.axhline(5, color=DEN, ls="--", lw=1, zorder=3)
        a.set_xlim(-0.5, 2.5)
        a.set_ylim(0, max(moi * 100 * 1.15, 8))
        a.text(2.5, 5, " 5%", va="center", ha="left", clip_on=False)
        a.set_xticks(range(3), [t for _, t in KQ1])
        a.set_ylabel("Tỷ lệ báo nhầm (%)")
        a.yaxis.set_major_formatter(truc_so(0))
        a.set_title(ten, loc="left", pad=8)
        if i == 0:
            a.legend(ncol=4, loc="lower left", bbox_to_anchor=(-0.02, 1.17), frameon=False, handlelength=2.2,
                     handleheight=1.1, columnspacing=1.6, borderaxespad=0)
    return f


# ---------------------------------------------------------------- H2
def h2(ng, k, gia):
    if k is None:
        raise ThieuTep("r16/chon_khoi.json")
    try:
        d = B.luoi(ng)
    except ThieuTep as e:
        ng.ghi(f"H2: {e}; chỉ vẽ khoảng nhỏ nhất–lớn nhất.")
        d = None
    khong = "" if k.dat else " Độ dài đang dùng không nằm trong dải này ở mọi ô thử."
    f, v = khung("H2", 3.5, [
        "Gạch đứng: từ nhỏ nhất tới lớn nhất qua các ô thử (số in bên trên). "
        + ("Dấu nhỏ: từng ô thử, mỗi ô một mức quán tính của sai số và một cỡ cú sốc." if d is not None
           else f"Từng ô thử: {CHUA_CO}."),
        "Dải xám: 2,5–7,5%. Vạch đứt: 5%, tỷ lệ đúng ra phải có. Đo trên số giả có hệ số thật bằng 0, khung ngân hàng–năm "
        "1995–2024." + khong,
        B._nguon(ng, "r16", ["chon_khoi.json", "ck_bang.csv"])], gia)
    a = f.add_subplot(luoi_o(f, v, 1, 1, tren_in=0.38, duoi_in=0.62)[0])
    a.axhspan(2.5, 7.5, color=NHAT, zorder=0, lw=0)
    a.axhline(5, color=DEN, ls="--", lw=0.9, zorder=1)
    tren = [x["lon_nhat"] for x in k.tung.values() if not dd.thieu(x.get("lon_nhat"))]
    dau = [("o", "white"), ("^", "#8a8a8a"), ("s", "white"), ("D", "#8a8a8a")]
    for i, (L, x) in enumerate(k.tung.items()):
        lo, hi = x.get("nho_nhat"), x.get("lon_nhat")
        if dd.thieu(lo) or dd.thieu(hi):
            a.text(i, 1, CHUA_CO, ha="center")
            continue
        a.plot([i - 0.25] * 2, [lo * 100, hi * 100], color=DEN, lw=2.6 if L == k.dai else 1.5, marker="_", ms=11, mew=1.8,
               zorder=3)
        a.text(i, hi * 100 + max(tren) * 5, dd.dai(lo, hi), ha="center", va="bottom", weight="bold" if L == k.dai else None)
        if d is not None:
            e = d[d["do_dai"] == L].sort_values(["soc", "quan_tinh_sai_so"])
            for s, (soc, h) in enumerate(e.groupby("soc")):
                a.plot([i - 0.13 + 0.06 * j + 0.27 * s for j in range(len(h))], h["bao_nham"] * 100, ls="none",
                       marker=dau[s % 4][0], mfc=dau[s % 4][1], mec=DEN, mew=0.7, ms=4.5, zorder=4,
                       label=f"ô thử, cỡ cú sốc {dd.so(soc, 2)}" if i == 0 else None)
            if len(e) and (abs(e["bao_nham"].min() - lo) > 1e-9 or abs(e["bao_nham"].max() - hi) > 1e-9):
                ng.ghi(f"H2: khối {L} năm: nhỏ nhất–lớn nhất trong chon_khoi.json khác với các ô thử trong ck_bang.csv.")
    a.set_xticks(range(len(k.tung)), [f"{L} năm" + ("\n(đang dùng)" if L == k.dai else "") for L in k.tung])
    a.set_xlim(-0.55, len(k.tung) - 0.45)
    a.set_ylim(0, max(max(tren, default=0) * 125, 9))
    a.set_xlabel("Độ dài khối")
    a.set_ylabel("Tỷ lệ báo nhầm (%)")
    a.yaxis.set_major_locator(MaxNLocator(6, integer=True))
    a.yaxis.set_major_formatter(truc_so(0))
    if d is not None:
        a.legend(ncol=2, loc="lower left", bbox_to_anchor=(0, 1.02), frameon=False, borderaxespad=0)
    return f


# ---------------------------------------------------------------- H3
def h3(ng, k, gia):
    d = ng.csv("r16", "p8_bo_tung_nam.csv")
    f, v = khung("H3", 4.5, [
        "Mỗi điểm: hệ số khi bỏ một mùa hè. Vạch liền: hệ số của đủ 30 năm. Vạch đứt: 0. " + B.DON_VI,
        "Kết quả: thay đổi tỷ trọng vay nông nghiệp, điểm %. Mẫu: ngân hàng cộng đồng, 1995–2024. " + B.HAI_COT,
        "Tệp nguồn không có khoảng hay p cho từng lần bỏ năm.",
        B._nguon(ng, "r16", ["p8_bo_tung_nam.csv", "p1_cac_cot.csv"])], gia)
    g = luoi_o(f, v, 2, 1, hspace=0.2, trai=0.115, duoi_in=0.72)
    truoc = None
    for i, (c, ten) in enumerate((("A", "A: mẫu rộng"), ("C", "C: mô hình chính"))):
        a = f.add_subplot(g[i], sharey=truoc)
        truoc = truoc or a
        e = d[d["cot"] == c].sort_values("nam_bo")
        try:
            goc = dong(ng.csv("r16", "p1_cac_cot.csv"), cot=c, y="DSHR")["he_so"]
            a.axhline(goc, color=DEN, lw=1, zorder=1)
            a.set_title(f"{ten}; đủ 30 năm: {dd.so(goc)}", loc="left")
        except ThieuTep as loi:
            ng.ghi(f"H3: {loi}")
            a.set_title(f"{ten}; đủ 30 năm: {CHUA_CO}", loc="left")
        if e.empty:
            a.text(0.5, 0.5, CHUA_CO, transform=a.transAxes, ha="center")
            continue
        a.axhline(0, color=DEN, ls="--", lw=0.9, zorder=1)
        a.vlines(e["nam_bo"], 0, e["he_so"], color=NHAT, lw=0.8, zorder=0)
        a.plot(e["nam_bo"], e["he_so"], ls="none", marker="o", mfc="white", mec=DEN, mew=0.9, ms=5, zorder=3)
        nam = [int(x) for x in e["nam_bo"]]
        a.set_xticks(nam, [str(x) for x in nam] if i else [], rotation=90)
        a.set_xlim(min(nam) - 0.8, max(nam) + 0.8)
        a.margins(y=0.12)
        a.yaxis.set_major_locator(MaxNLocator(5))
        a.yaxis.set_major_formatter(truc_so(2))
        a.set_ylabel("Hệ số (điểm %)")
        if i:
            a.set_xlabel("Mùa hè bị bỏ")
    return f


# ---------------------------------------------------------------- H4
O4 = [("SHR_TB", "SHR", "TB"), ("NPL_TB", "NPL", "TB"), ("NPLNN_TB", "NPLNN", "TB"),
      ("SHR_SS", "SHR", "SS"), ("NPL_SS", "NPL", "SS"), ("NPLNN_SS", "NPLNN", "SS")]
TEN_KQ = {"SHR": "Tỷ trọng vay NN", "NPL": "Nợ xấu toàn NH", "NPLNN": "Nợ xấu vay NN"}
TEN_KIEU = {"TB": "trung bình", "SS": "chênh lệch"}
CHON4 = [("H", ["GDD", "N30"]), ("T", ["t", "t1", "tb"]), ("A", ["HQ", "CN", "MH"]),
         ("F", ["B3", "NAM", "VUNG", "BANG"]), ("K", ["0", "1"]), ("D", ["MUC", "DOI"])]
# Tên đầy đủ của mã r14 (trưởng nhóm bổ sung khi ghép, theo PHUONG_PHAP.md của r14).
TEN_MA4 = {("H", "GDD"): "Độ–ngày trên 29°C", ("H", "N30"): "Số ngày trên 30°C", ("T", "t"): "Nóng năm nay", ("T", "t1"): "Nóng năm trước", ("T", "tb"): "Hai năm trước, bình quân",
           ("A", "HQ"): "Thời tiết ở trụ sở", ("A", "CN"): "Theo chi nhánh", ("A", "MH"): "Ngân hàng ở một hạt", ("F", "B3"): "Xu hướng chung", ("F", "NAM"): "Theo năm", ("F", "VUNG"): "Vùng × năm", ("F", "BANG"): "Bang × năm",
           ("K", "0"): "Không biến kiểm soát", ("K", "1"): "Có biến kiểm soát", ("D", "MUC"): "Mức tỷ trọng", ("D", "DOI"): "Thay đổi tỷ trọng"}


def h4(ng, k, gia):
    d = ng.csv("r14", "hoi_quy.csv")
    chon = []
    for c, thu_tu in CHON4:
        co = [str(x) for x in d[c].unique()]
        chon += [(c, m) for m in thu_tu if m in co] + [(c, m) for m in sorted(co) if m not in thu_tu and not (c == "D" and m in ("NPL", "NPLNN"))]
    f, v = khung("H4", 7.9, [
        f"Tổng cộng {dd.nguyen(len(d))} hồi quy. Phần trên mỗi ô: hệ số cho +1°C (cột he_so_1C), xếp từ nhỏ tới lớn; vạch ngang: 0. "
        "Phần dưới: vạch đứng cho biết hồi quy ngay phía trên dùng lựa chọn nào. NN: nông nghiệp. NH: ngân hàng.",
        "Trung bình: tác động lên mọi ngân hàng. Chênh lệch: ngân hàng có 25% cho vay là nông nghiệp so với ngân hàng có 0%. "
        "Xu hướng chung: đường cong bậc ba theo thời gian, không có hiệu ứng năm. Mức hay thay đổi chỉ áp dụng cho tỷ trọng.",
        "Mỗi ô có trục dọc riêng. Đơn vị theo kết quả: tỷ trọng là điểm %, nợ xấu là điểm cơ bản (bp). "
        "Hình chỉ xếp hệ số, không có p.",
        B._nguon(ng, "r14", ["hoi_quy.csv"])], gia)
    g = luoi_o(f, v, 2, 3, trai=0.235, hspace=0.17, wspace=0.27, duoi_in=0.1, tren_in=0.28)
    for i, (o, kq, kieu) in enumerate(O4):
        h = g[i].subgridspec(2, 1, height_ratios=[1, 2.25], hspace=0.05)
        a, b = f.add_subplot(h[0]), f.add_subplot(h[1])
        e = d[d["o"] == o].sort_values("he_so_1C", kind="stable").reset_index(drop=True)
        a.set_title(f"{TEN_KQ[kq]}, {TEN_KIEU[kieu]}\n({dd.nguyen(len(e))} hồi quy)", loc="left", fontsize=CO)
        a.axhline(0, color=DEN, lw=0.9)
        a.plot(range(len(e)), e["he_so_1C"], ls="none", marker="o", ms=1.7, color=DEN, mew=0)
        a.set_xlim(-3, max(len(e), 1) + 2)
        a.set_xticks([])
        a.yaxis.set_major_locator(MaxNLocator(4))
        a.yaxis.set_major_formatter(truc_so(1))
        a.tick_params(axis="y", pad=1.5)
        truoc, y, moc = None, 0, []
        for c, m in chon:
            y += 0.6 if truoc not in (None, c) else 0
            if truoc != c:
                nen = sum(1 for q in chon if q[0] == c)
                b.axhspan(y - 0.5, y + nen - 0.5, color="#f0f0f0", lw=0, zorder=0)
            x = e.index[e[c].astype(str) == m]
            b.vlines(x, y - 0.36, y + 0.36, color=DEN, lw=0.45)
            moc.append((y, TEN_MA4.get((c, m), f"{c}: {m}")))
            y, truoc = y + 1, c
        b.set_ylim(y - 0.4, -0.6)
        b.set_xlim(a.get_xlim())
        b.set_xticks([])
        b.set_yticks([m[0] for m in moc], [m[1] for m in moc] if i % 3 == 0 else [])
        b.tick_params(axis="y", length=0, pad=2)
        for s in b.spines.values():
            s.set_visible(False)
        a.spines["bottom"].set_visible(False)
    if len(d) != 1152:
        ng.ghi(f"H4: hoi_quy.csv có {len(d)} dòng, phiếu nói 1.152.")
    if set(d["o"]) - {o for o, _, _ in O4}:
        ng.ghi("H4: có ô ngoài sáu ô đã biết: " + ", ".join(sorted(set(d["o"]) - {o for o, _, _ in O4})))
    return f


# ---------------------------------------------------------------- H5
def h5(ng, k, gia):
    def tu_t3(i):
        ten, ham = B.ba_uoc_luong(ng)[i]
        kq = {}
        for c in "AC":
            try:
                r = ham(c)
                kq[c] = {x: r[x] for x in ("he_so", "ci90_lo", "ci90_hi")}
            except ThieuTep as e:
                ng.ghi(f"H5: {e}")
                kq[c] = B.CHUA_CO
        return ten, kq
    nhom = B.thu_lai(ng)
    nhom.insert(1, ("Độ dốc FarmShare riêng từng vùng–năm", [("Vùng × năm × FarmShare", tu_t3(2)[1])]))
    hang = []
    for ten, ds in nhom:
        hang += [(ten, None)] + ds
    log = [("Log tỷ số", tu_t3(1)[1]), ("Log tỷ số, vùng × năm × FarmShare", tu_t3(3)[1])]
    if not any(isinstance(o[c], dict) for _, o in hang + log if o for c in "AC"):
        raise ThieuTep("r16: không có tệp nào của T3, T4")
    r, _ = B._lay(lambda: dong(ng.csv("r16", "p1_cac_cot.csv"), cot="C", y="DSHR"))
    cb = k is None or not k.dat
    f, v = khung("H5", 0.158 * len(hang) + 1.7, [
        "Dấu đặc và gạch ngang: hệ số và khoảng 90%. Dấu rỗng: tệp chỉ có hệ số. Dấu “–”: phép không có ở cột đó. "
        "Vạch đứt: 0. Vạch chấm: ước lượng gốc của cột.",
        B.DON_VI + " Phần trên: thay đổi tỷ trọng vay nông nghiệp, điểm %. Phần dưới: thay đổi log tỷ số vay nông nghiệp / vay "
        "khác, 100 × log; hai đơn vị khác nhau nên có trục riêng.",
        "Mẫu: ngân hàng cộng đồng, 1995–2024 trừ hàng ghi khoảng năm khác. " + B.HAI_COT,
        "Hai hàng thước tự học ở đơn vị riêng, chỉ so với nhau. "
        + (B._cach_p(r).split(". ", 1)[1] + " " if r is not None else "") + B._cau_bao_nham(k),
        B._nguon(ng, "r16", ["tệp của Bảng 3 và Bảng 4"])], gia, cb)
    g = luoi_o(f, v, 3, 2, trai=0.44, height_ratios=[len(hang) + 0.6, 3, 2.6], hspace=0, wspace=0.1,
               duoi_in=0.42)
    for tang, ds in enumerate((hang, log)):
        truoc = None
        for j, (c, ten) in enumerate((("A", "A: mẫu rộng"), ("C", "C: mô hình chính"))):
            a = f.add_subplot(g[2 * tang, j], sharex=truoc)
            truoc = truoc or a
            a.axvline(0, color=DEN, ls="--", lw=0.9, zorder=1)
            if tang == 0 and isinstance(ds[1][1][c], dict):
                a.axvline(ds[1][1][c]["he_so"], color=XAM, ls=":", lw=1.1, zorder=1)
            for y, (nhan, o) in enumerate(ds):
                if o is None:
                    continue
                u = o[c]
                if not isinstance(u, dict):
                    a.text(0.5, y, dd.TRONG if u is None else u, transform=a.get_yaxis_transform(), ha="center", va="center",
                           color=DEN, bbox=dict(fc="white", ec="none", pad=0.8), zorder=5)
                elif dd.thieu(u["ci90_lo"]) or dd.thieu(u["ci90_hi"]):
                    if not dd.thieu(u["he_so"]):
                        a.plot(u["he_so"], y, marker="o", mfc="white", mec=DEN, mew=1, ms=5, zorder=4)
                else:
                    a.plot([u["ci90_lo"], u["ci90_hi"]], [y, y], color=DEN, lw=1.3, zorder=3, marker="|", ms=5, mew=1)
                    a.plot(u["he_so"], y, marker="s" if y == 1 and tang == 0 else "o", color=DEN, ms=5, zorder=4)
            a.set_ylim(len(ds) - 0.4, -0.6)
            a.spines["left"].set_visible(False)
            a.tick_params(axis="y", length=0)
            a.set_yticks(range(len(ds)), [n for n, _ in ds] if j == 0 else [""] * len(ds))
            if j == 0:
                for t, (_, o) in zip(a.get_yticklabels(), ds):
                    if o is None:
                        t.set_weight("bold")
            a.xaxis.set_major_locator(MaxNLocator(3))
            a.xaxis.set_major_formatter(truc_so(1 if tang else 2))
            a.set_xlabel("100 × log" if tang else "Điểm %", labelpad=1)
            if tang == 0:
                a.set_title(ten, loc="center")
    return f


HAM = {"H1": h1, "H2": h2, "H3": h3, "H4": h4, "H5": h5}
