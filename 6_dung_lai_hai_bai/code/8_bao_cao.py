"""8_bao_cao.py vw|jio|het — viết báo cáo từ tệp kết quả của lần chạy này. Không tính hệ số nào, không có số nào gõ tay.

  BAO_CAO.md            nhiều nhất hai trang: kiểm rò rỉ, tóm tắt, mức tái lập, tráo năm, so hai cách làm, cách kiểm, giới hạn, mã băm
  BAO_CAO_PHU_LUC.md    mọi bảng chi tiết
Các tệp số đi kèm do bước trước ghi: CACH_HIEU.csv, he_so.csv, duong_di.csv, RUN_LOG.txt.

Luật của báo cáo:
- Chỉ đọc kết quả của bước có dấu còn hiệu lực (buoc.py: đúng code, đúng bảng vào, tệp ra còn nguyên). Bước không có dấu thì ghi "chưa chạy", không lấy số cũ.
- Bước thuộc phần được hỏi mà thiếu dấu thì dừng, không viết báo cáo.
- Câu kết luận chép nguyên từ cột `doc` của các bảng. Tệp này không tự viết câu khẳng định nào.
- Số in trong hai bài luôn đi kèm chữ "máy chép, chưa kiểm" lấy từ cột `nguon_so_goc`.
- Dài quá hai trang thì chuyển bớt khối phụ sang phụ lục, và nói rõ đã chuyển khối nào."""
import hashlib, json, re, sys, time
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import loi as L, buoc as BU

PHAN = {"vw": ("7a", "4", "6_vw", "mo_phong"), "jio": ("7a", "5", "6_jio", "mo_phong"), "het": ("7a", "4", "5", "6_vw", "6_jio", "7", "mo_phong")}
TEN_BUOC = {"tu_kiem": "tự kiểm code trên dữ liệu giả", "7a": "hiệu chuẩn cách kiểm trên dữ liệu giả", "4": "dựng lại bài VW", "5": "dựng lại bài JIO", "6_vw": "tráo năm, VW", "6_jio": "tráo năm, JIO", "7": "so hai cách làm", "mo_phong": "mô phỏng bước 6 trên dữ liệu giả"}
CAM = ("định trước", "pre-specified", "chủ yếu vì", "chủ yếu do", "bài gốc sai", "bác bỏ bài")          # chữ không được có trong báo cáo
DONG_TRANG, COT_CHU, COT_BANG = 56, 100, 125                                    # một trang A4: số dòng, số ký tự một dòng chữ thường, một dòng bảng (chữ nhỏ hơn)
HQ6 = {"cot1": "VW, Bảng 4 cột 1", "cot2": "VW, Bảng 4 cột 2", "mot_hat": "JIO, ngân hàng một hạt", "tre1": "JIO, Bảng 2 cột 2 (t−1)", "tre12": "JIO, Bảng 2 cột 5 (t−1 và t−2)", "gd1": "JIO, 1990–2004", "gd2": "JIO, 2005–2019", "gd1 − gd2": "JIO, hiệu hai giai đoạn"}


# ------------------------------------------------------------------ viết số và bảng
def trong(x): return x is None or (isinstance(x, float) and not np.isfinite(x)) or x is pd.NA
def so(x, k=2):
    if trong(x): return "không có giới hạn" if isinstance(x, float) and np.isinf(x) else "—"
    v = round(float(x), k) + 0.0; return f"{v:,.{k}f}".replace(",", " ").replace(".", ",").replace("-", "−")          # + 0.0: số làm tròn về 0 thì không in dấu trừ
def nguyen(x): return "—" if trong(x) else f"{int(round(float(x))):,}".replace(",", ".")
def pt(x, k=1): return "—" if trong(x) else so(100 * float(x), k) + "%"
def p_(x): return "—" if trong(x) else ("< 0,001" if float(x) < .001 else so(x, 3))
def o_(x): return re.sub(r"\s*\n\s*", " ", str(x)).replace("|", "\\|")
def bang(cot, dong): return "\n".join(["| " + " | ".join(cot) + " |", "|" + "---|" * len(cot)] + ["| " + " | ".join(o_(v) for v in d) + " |" for d in dong])


def gon(v):
    """Một ô của bảng phụ lục: số thì viết kiểu Việt với năm chữ số có nghĩa, chữ thì giữ nguyên."""
    if isinstance(v, str) and re.fullmatch(r"[+-]?\d+\.\d+(e[+-]?\d+)?", v): v = float(v)          # cột lẫn số với chữ thì pandas đọc số thành chữ
    if isinstance(v, (bool, np.bool_)): return "có" if v else "không"
    if isinstance(v, (int, np.integer)): return str(v)
    if isinstance(v, (float, np.floating)): return "" if not np.isfinite(v) else str(int(v)) if v == int(v) and abs(v) < 1e15 else f"{v:.5g}".replace(".", ",").replace("-", "−")
    return "" if v is None else str(v)


def ca_bang(d, cot=None):
    d = d[[c for c in (cot or d.columns) if c in d]]; return bang(list(d.columns), [[gon(v) for v in r] for r in d.itertuples(index=False)]) if len(d) else "(không có dòng nào)"


def so_dong(md):
    """Ước số dòng in ra giấy của một đoạn markdown: chữ dài thì tự xuống dòng, dòng trống tính nửa dòng. Đây là ước lượng, không phải bản in thật."""
    n = 0.0
    for x in md.splitlines():
        if re.fullmatch(r"\|(-+\|)+", x): continue
        n += 0.5 if not x.strip() else -(-len(x) // (COT_BANG if x.startswith("|") else COT_CHU)) + (x.startswith("#"))
    return n


# ------------------------------------------------------------------ đọc kết quả, chỉ của bước còn dấu
class KetQua:
    def __init__(self):
        self.ra = L.duong_dan()["RA"]; self.tam = L.duong_dan()["TAM"]; self.dau = {b: BU.kiem(b) for b in BU.BUOC}
    def co(self, *b): return all(self.dau[x] for x in b)
    def csv(self, t, bai=None):
        d = pd.read_csv(self.ra / t); return d[d.bai == bai].copy() if bai else d
    def json(self, t): return json.loads((self.ra / t).read_text(encoding="utf-8"))
    def tam_csv(self, t): p = self.tam / t; return pd.read_csv(p) if p.exists() else pd.DataFrame()


def ma_chung(ds): return hashlib.sha256("\n".join(sorted(ds)).encode()).hexdigest()


# ------------------------------------------------------------------ các mục của báo cáo chính
def muc_dau(K, phan):
    c = sorted(p for p in [*L.CODE.glob("*.py"), L.GOI / "chay.sh"]); mc = ma_chung([f"{L.sha(p)}  {p.name}" for p in c]); t = K.csv("MA_BAM_TEP_VAO.csv"); mt = ma_chung([f"{r.sha256}  {r.tep}" for r in t.itertuples()]); khac = t[t.so_voi_nhat_ky_tai == "KHÁC"]; pl = L.GOI / "PLAN.sha256"
    g = "**DỮ LIỆU GIẢ. Mọi số dưới đây là số thử, không được trích.**" if L.la_gia() else "**Dữ liệu thật.**"
    s = f"# r15: dựng lại hai bài về nóng và nợ xấu ngân hàng\n\n{g} Tạo lúc {time.strftime('%d/%m/%Y %H:%M:%S')} bằng `bash chay.sh {phan}`. Mọi số do code chép từ tệp kết quả của lần chạy này. Gói lập sau khi nhóm đã thấy kết quả r9, r10, r11. "
    s += f"Code `{mc[:16]}` ({len(c)} tệp). Dữ liệu vào `{mt[:16]}` ({nguyen(len(t))} tệp" + (f", **{len(khac)} tệp khác lúc tải**" if len(khac) else "") + "). " + (f"PLAN.sha256 `{L.sha(pl)[:16]}`. " if pl.exists() and not L.la_gia() else "") + "Mã từng tệp: `BAO_CAO_PHU_LUC.md` và `MA_BAM_TEP_VAO.csv`."
    return s


def muc_ro_ri(K):
    d = K.csv("kiem_ro_ri.csv"); d = d[d.buoc.isin([b for b, dd in (("bước 4", "4"), ("bước 5", "5"), ("bước 7", "7")) if K.co(dd)])]; hong = d[d.dat == "HỎNG"]
    if len(hong): L.dung(f"bảng kiểm rò rỉ có dòng HỎNG ({', '.join(hong.buoc + ' dòng ' + hong.ma.astype(str))}), không viết báo cáo.")
    x = d[d.dat == "ĐẠT"]; dong = [[v, ", ".join(b.replace("bước ", "") for b in g.buoc), "ĐẠT"] for v, g in x.groupby("viec", sort=False)]; n = int((d.dat != "ĐẠT").sum())          # gộp theo việc kiểm, không theo số dòng: cùng một số nhưng bước 4, 5 và bước 7 kiểm hai việc khác nhau
    return "## 1. Kiểm rò rỉ, xét trước mọi kết quả\n\n" + bang(["Việc kiểm", "Bước", "Kết quả"], dong) + f"\n\nKhông dòng nào HỎNG; {n} dòng không áp dụng. Đã thấy gì ở từng dòng, và những chỗ làm theo bài gốc nên khác quy tắc chung: phụ lục."


def cau_nhan(K, bai):
    m, c = K.json(f"muc_{bai}.json"), K.json(f"CHON_{bai}.json")[-1]; s = f"**Bài {bai}: nhãn {m['muc']} ({dict(B='dựng lại được', C='dựng lại gần đúng', D='chưa dựng lại được')[m['muc']]}), {m['nhan_mau']}.** Dùng cách hiểu số {c['stt']} ({c['vi']}), chốt lúc {c['gio']} chỉ bằng số dòng và thống kê mô tả: {c['quy_tac']}."
    return s + (f" Chỗ lệch đầu tiên: {m['cho_lech_dau_tien']}." if m["cho_lech_dau_tien"] else "") + (" Có hệ số trái dấu với số gốc." if m["trai_dau"] else "")


def tach_doan(x):
    """Cắt câu ở dấu "; " nằm ngoài mọi ngoặc."""
    o, s, a = [], 0, 0
    for i, c in enumerate(x):
        s += (c in "([") - (c in ")]")
        if s == 0 and x[i:i + 2] == "; ": o.append(x[a:i]); a = i + 2
    return o + [x[a:]]


def rut(doc):
    """Câu trong cột doc cho phần tóm tắt. Giữ nguyên lời kết luận và mọi cảnh báo. Chỉ bỏ các đoạn đã có ở bảng mục 5 hoặc ở phụ lục: tỷ lệ báo nhầm, lý do không in khoảng, p theo độ dài khối khi kết luận không đổi. Mã loại nợ đổi thành tên."""
    x = [z for z in tach_doan(re.sub(r" \(cách \(i+\d?\), n[nh], .*?%\)", "", str(doc))) if not z.startswith(("trên dữ liệu giả cách này báo nhầm", "không in khoảng", "p theo độ dài khối", "đổi độ dài khối thì kết luận ở mức 5% không đổi"))]
    return re.sub(r"\bnh\b", "nợ xấu toàn ngân hàng", re.sub(r"\bnn\b", "nợ xấu nông nghiệp", "; ".join(x)))


def muc_tom_tat(K):
    s = ["## 2. Tóm tắt", ""] + [f"- {cau_nhan(K, b)}" for b, dd in (("VW", "4"), ("JIO", "5")) if K.co(dd)]
    if K.co("7"):
        d = K.csv("duong_di.csv"); d = d[(d.ban == "bản chính") & (d.muc == "hiệu")]
        s += [f"- **{r.ten_loai[0].upper() + r.ten_loai[1:]} ({'phép chính' if r.vai == 'CHÍNH' else 'phép lặp lại'}), hai cách làm trên cùng ngân hàng, cùng năm:** {rut(r.doc)} (đủ câu: phụ lục)." for r in d[d.ten == "D1"].itertuples()]
        y = d[(d.du_tin_cay.astype(str) == "False") & d.ten.isin(["D0", "D0 − D1"])]          # D1 đã có câu này trong cột doc ở trên
        if len(y): s.append("- " + "; ".join(f"{', '.join(g.ten)} ({n})" for n, g in y.groupby("ten_loai", sort=False)) + ": p này chưa đủ tin cậy, không gọi là có ý nghĩa thống kê.")
    else: s += ["- Phần so hai cách làm: chưa chạy. Lệnh: `bash chay.sh het`."]
    return "\n".join(s)


def muc_tai_lap(K):
    o, nguon = [], set()
    for bai, dd in (("VW", "4"), ("JIO", "5")):
        if not K.co(dd): continue
        d = K.csv("muc_tai_lap.csv", bai); d = d if bai == "VW" else d[d.quyet_nhan.astype(str) == "True"]; hs = K.csv("he_so.csv", bai); nguon |= set(d.nguon_so_goc); k = 4 if bai == "VW" else 2
        for r in d.itertuples():
            tach = ""
            if bai == "JIO": z = hs[(hs.hoi_quy == r.ma) & (hs.ban_chinh.astype(str) == "True")].set_index("bien").he_so.astype(float); tach = f"{so(z['+1°C, phần GDD'])}; {so(z['+1°C, phần EDD'])}"
            o.append([HQ6[r.ma] if bai == "JIO" else f"VW, {r.hoi_quy}", f"{so(r.goc, k)} ({so(r.se_goc, k)})", f"{so(r.dung, k)} ({so(r.se_dung, k)})", tach or "—", f"{so(r.lech_pt, 0)}% ({r.bac_lech})", f"{nguyen(r.n_goc)} → {nguyen(r.n_dung)}", r.nhan, r.doc])
    return f"## 3. Mức tái lập\n\nSố gốc: **{'; '.join(sorted(nguon))}**. VW: điểm % mỗi ngày nóng. JIO: bp cho mỗi +1°C. Trong ngoặc là sai số chuẩn.\n\n" + bang(["Hồi quy", "Số gốc", "Dựng lại", "Phần GDD; EDD", "Lệch", "n gốc → n dựng", "Nhãn", "Đọc cạnh số gốc"], o)


def mo_phong(K):
    """Tỷ lệ báo nhầm của bước 6 đo bằng mô phỏng, đọc thẳng từ bảng của thu_uoc_luong.py."""
    d = K.csv("mo_phong_buoc6.csv"); o = {}
    for r in d.itertuples():
        m = re.match(r"(Không tác động|Xu hướng chung), cách (VW|JIO), .*: tỷ lệ p ≤ 0,05 theo (.+)$", r.phep_thu); q = re.match(r"([\d.]+)% \(khoảng 95% của tỷ lệ: ([\d.]+)–([\d.]+)%\), (\d+) bộ", str(r.da_ra))
        if m and q: o[m[1], m[2], m[3]] = tuple(float(x) for x in q.groups())
    return o


def muc_trao(K):
    o, bot = [], []
    for bai, dd in (("VW", "6_vw"), ("JIO", "6_jio")):
        if not K.co(dd): continue
        d = K.csv("trao_nam.csv", bai); d = d[d.dai_luong.isin(["hệ số ngày nóng", "+1°C", "+1°C, hiệu hai giai đoạn"]) & (d.nut.isna() | (d.nut == "phân vị đều"))].set_index("hoi_quy"); t = K.csv("muc_tai_lap.csv", bai); t = t if bai == "VW" else t[t.quyet_nhan.astype(str) == "True"]; n3 = dict(zip("VW, " + t.hoi_quy if bai == "VW" else t.ma.map(HQ6), t.n_dung))
        for h, ten in HQ6.items():
            if h in d.index and ten in n3 and n3[ten] != d.n[h]: bot.append(int(n3[ten] - d.n[h]))
            if h in d.index: r = d.loc[h]; o.append([ten, so(r.tac_dong, 4 if bai == "VW" else 2), p_(r.p_goc), p_(r.p_trao), f"{p_(r.p_doan)} ({nguyen(r.so_doan)} đoạn)", f"{pt(r.ty_le_goi_co_y_nghia)} ({pt(r.ty_le_lo)}–{pt(r.ty_le_hi)})"]); R, hg = int(r.so_lan), int(r.hat_giong)
    return f"## 4. Tráo năm thời tiết\n\nGiữ nguyên ngân hàng, đổi cả bản đồ thời tiết của một năm. {nguyen(R)} lượt, hạt giống {hg}. Cột cuối: tỷ lệ lượt tráo mà sai số của bài vẫn gọi là “có ý nghĩa 5%”; đúng ra khoảng 5%. Các đoạn năm liền chồng nhau nên p của phép đó chỉ để tham khảo. p lớn không có nghĩa là không có tác động.\n\n" + bang(["Hồi quy", "Tác động", "p theo sai số của bài", "p tráo năm", "p đoạn năm liền", "Tỷ lệ trên dữ liệu đã tráo"], o) + (f"\n\nTác động ở {len(bot)} hồi quy khác mục 3 vì bước này bỏ thêm dòng có hạt thiếu nhiệt ở một năm nào đó (nhiều nhất {nguyen(max(bot))} dòng)." if bot else "")


def muc_mo_phong(K):
    m = mo_phong(K); f = lambda t, b, c: (lambda z: f"{so(z[0], 1)}% ({so(z[1], 1)}–{so(z[2], 1)})" if z else "—")(m.get((t, b, c))); tn, dl = "tráo năm, đều từ mọi hoán vị", "đoạn năm liền 1951–2023"; nb = next((int(z[3]) for z in m.values()), 0)
    return f"Trên dữ liệu giả không có tác động nào ({nguyen(nb)} bộ), phép tráo năm báo nhầm {f('Không tác động', 'VW', tn)} ở cách VW và {f('Không tác động', 'JIO', tn)} ở cách JIO. Khi nhiệt và nợ xấu cùng có xu hướng: {f('Xu hướng chung', 'VW', tn)} và {f('Xu hướng chung', 'JIO', tn)}; phép đoạn năm liền: {f('Xu hướng chung', 'VW', dl)} và {f('Xu hướng chung', 'JIO', dl)}."


def kq_ngan(r):
    """Phần đầu của câu trong cột doc, tới dấu hai chấm hoặc chỗ mở ngoặc đầu tiên."""
    return re.split(r" \(|: ", str(r.doc), maxsplit=1)[0] + (" (p chưa đủ tin cậy)" if "chưa đủ tin cậy" in str(r.doc) else "")


def muc_so(K):
    d, j = K.csv("duong_di.csv"), K.json("duong_di.json"); hc = K.json("hieu_chuan/D_hieu_chuan.json"); b = d[d.ban == "bản chính"]; o = []
    for loai in ("nn", "nh"):
        x = b[b.loai_no == loai]; td = x[x.muc == "tác động"].set_index("ten"); hi = x[x.muc == "hiệu"].set_index("ten"); ten = "nông nghiệp" if loai == "nn" else "toàn ngân hàng"
        for h, m in (("D0", "mẫu riêng"), ("D1", "phần chung I"), ("D0 − D1", None)):
            r = hi.loc[h]; v, w = (td.loc[f"cách VW, {m}"], td.loc[f"cách JIO, {m}"]) if m else (None, None); bn = hc["kiem"][h][loai].get(r.cach, {}).get("bao_nham_moi") if r.cach in ("i", "ii2", "ii3") else None
            o.append([f"{ten}, {h}", so(v.bp) if m else "—", f"{so(w.bp)} ({so(w.phan_gdd)}; {so(w.phan_edd)})" if m else "—", so(r.bp), f"[{so(r.lo)}; {so(r.hi)}]" if not trong(r.lo) else "không in", p_(r.p), r.cach, f"{pt(bn['0'])}; {pt(bn['5'])}" if bn else "—", kq_ngan(r)])
    ct = next(z for z in j["connecticut"] if z["ly_do"] == "cả hai"); s = f"## 5. So trên cùng một thước: {j['ten_so_sanh']}\n\nCùng thước: tác động của +1°C ở năm t−1, bp, năm kết quả 2002–2019. D = cách VW trừ cách JIO. D0: mỗi bên trên mẫu của mình. D1: cùng ngân hàng, cùng năm. Mức tăng +1°C tính từ nhiệt {j['nam_nen'][0]}–{j['nam_nen'][1]}. Đã bỏ {nguyen(ct['dong'])} dòng, {nguyen(ct['ngan_hang'])} ngân hàng dính Connecticut. {j['ghi_chu']}\n\n"
    s += bang(["Nợ xấu, hiệu", "Cách VW", "Cách JIO (GDD; EDD)", "D", "Khoảng 95%", "p", "Cách kiểm", "Báo nhầm đo được (0; 5 bp)", "Đọc"], o) + "\n"
    gop = {}
    for loai, ten in (("nn", "nợ xấu nông nghiệp"), ("nh", "nợ xấu toàn ngân hàng")):
        x = b[(b.loai_no == loai) & (b.muc == "phần của V − J")]; ph = x[~x.ten.str.startswith("Tổng")]; r0 = x.iloc[0]
        if (x.bang == "chính").all(): gop[f"Chia hiệu theo bốn lựa chọn ({r0.ly_do_bang}): " + "; ".join(f"{r.ten} {so(r.bp)} bp " + (f"[{so(r.lo)}; {so(r.hi)}]" if not trong(r.lo) else "(không in khoảng)") + (f", {so(r.phan_tram, 0)}%" if not trong(r.phan_tram) else "") for r in ph.itertuples())] = [ten]
        else: gop.setdefault(f"Phần đóng góp của bốn lựa chọn để ở phụ lục, vì {r0.ly_do_bang if isinstance(r0.ly_do_bang, str) else r0.doc}", []).append(ten)
        for z in j["ket_qua"][f"bản chính|{loai}"]["qt"].values():
            if z.get("canh_bao"): v = gop.setdefault(f"**Cảnh báo:** {z['canh_bao']}", []); v += [ten] * (ten not in v)
    s += "".join(f"\n{k} ({', '.join(v)}).\n" for k, v in gop.items())
    return s.rstrip()


def muc_in_canh(K):
    d = K.csv("duong_di.csv"); d = d[(d.muc == "hiệu") & (d.ten == "D1")]; t = {"nn": "nông nghiệp", "nh": "toàn ngân hàng"}
    return "**D1 ở các bản chạy thêm, chỉ in cạnh:** " + "; ".join(f"{b}: " + ", ".join(f"{t[r.loai_no]} {so(r.bp)} bp (p {p_(r.p)})" for r in g.itertuples()) for b, g in d[d.ban != "bản chính"].groupby("ban", sort=False)) + "."


def muc_hc(K):
    h = K.json("hieu_chuan/D_hieu_chuan.json"); s = f"## 6. Cách kiểm được chọn thế nào\n\nChọn trên {nguyen(h['so_bo'])} bộ dữ liệu giả ({nguyen(h['co']['hat'])} hạt, {nguyen(h['co']['ngan_hang'])} ngân hàng), xong lúc {h['gio']}, trước khi mở số liệu ngân hàng" + ("" if h["du_so_bo"] else "; **chưa đủ cỡ, chỉ là bản thử**") + ". Mốc báo nhầm: 2,5–7,5%.\n\n"
    return s + "\n".join(f"- {t}: cách ({z['cach']}), {'đạt mốc' if z['dat'] else '**p chưa đủ tin cậy**'}; {rut(z['ly_do'])}." for t, z in h["kiem"].items())


def gioi_han(K):
    """Mục 8 của THIET_KE.md, viết gọn. Ba câu đầu vào báo cáo chính, cả danh sách vào phụ lục."""
    g = ["Nhiệt của JIO dựng từ trung bình hạt của NOAA, không có ô lưới 4 km và mặt nạ đất trồng.", "Nhãn dưới B không nói bài gốc đúng hay sai: có thể nhóm chưa biết một chi tiết của bài.", "Phần so chỉ nói về hai cách làm này trên 2002–2019.", "Bài JIO không nêu tháng của mùa vụ ở đặc tả chính.", "JIO là bài hội thảo, bản 24/7/2026, chưa qua phản biện tạp chí; số có thể đổi ở bản sau.", "FDIC và BEA sửa số cũ theo thời gian, nên số dòng lệch chút là bình thường.", "VW đưa ROA cùng năm và nợ xấu năm trước vào vế phải; hai biến này có thể đã chịu tác động của nóng.", "Mọi phép ở đây lập sau khi nhóm đã thấy kết quả r9, r10, r11."]
    e = K.json("muc_JIO.json").get("lech_edd_pt") if K.co("5") else None
    if not trong(e): g[0] += f" EDD trung bình lệch {so(e, 1)}% so với bài."
    return g


def muc_gioi_han(K): return "## 7. Giới hạn\n\n" + " ".join(gioi_han(K)[:3]) + " Đủ danh sách: phụ lục."


# ------------------------------------------------------------------ phụ lục
def phu_luc(K, phan, chuyen):
    s = [f"# r15: phụ lục của báo cáo\n\n{'**DỮ LIỆU GIẢ. Không được trích số nào.** ' if L.la_gia() else ''}Tạo lúc {time.strftime('%d/%m/%Y %H:%M:%S')} bằng `bash chay.sh {phan}`. Bảng nào cũng chép từ tệp csv cùng tên trong thư mục kết quả; csv có đủ số lẻ."]; them = lambda t, *x: s.append(f"## {t}\n\n" + "\n\n".join(x))
    if chuyen: them("Chuyển từ báo cáo chính vì hết chỗ", *chuyen)
    them("Giới hạn", "\n".join(f"{i}. {x}" for i, x in enumerate(gioi_han(K), 1))); them("Từng bước chạy lúc nào", bang(["Bước", "Xong lúc", "Mất bao lâu (phút)"], [[TEN_BUOC[b], z["luc"], so(z["chay_giay"] / 60, 1)] if z else [TEN_BUOC[b], "chưa chạy, hoặc dấu cũ không còn hiệu lực", ""] for b, z in K.dau.items()]))
    d = K.csv("kiem_ro_ri.csv"); them("Kiểm rò rỉ, đủ dòng", ca_bang(d[d.buoc.isin([b for b, x in (("bước 4", "4"), ("bước 5", "5"), ("bước 7", "7")) if K.co(x)])])); them("Chỗ làm theo bài gốc nên khác quy tắc chia dữ liệu", ca_bang(K.csv("khac_quy_tac.csv")))
    for bai, dd in (("VW", "4"), ("JIO", "5")):
        if not K.co(dd): continue
        c = K.csv("CACH_HIEU.csv", bai).dropna(axis=1, how="all"); c["lech_dau_tien"] = [re.sub(r"(?<=\d)\.(?=\d)", ",", x).replace("(-", "(−") if isinstance(x, str) else x for x in c.lech_dau_tien]; them(f"{bai}: mọi cách hiểu đã thử (CACH_HIEU.csv)", "Cách ghi “chưa mở” là cách mà code không cho xem hệ số của nóng.", ca_bang(c))
        m = K.csv(f"bang_mau_{bai}.csv"); them(f"{bai}: bảng mẫu của cách đã chốt", ca_bang(m[m.ban_chinh.astype(str) == "True"], ["chi_tieu", "bai", "dung", "lech_pt", "nguong_pt", "dat", "chan", "nguon_so_goc"])); them(f"{bai}: mức tái lập, mọi hồi quy", ca_bang(K.csv("muc_tai_lap.csv", bai).dropna(axis=1, how="all").drop(columns="bai")))
        h = K.csv("he_so.csv", bai); them(f"{bai}: hệ số của cách đã chốt (he_so.csv)", ca_bang(h[h.ban_chinh.astype(str) == "True"], ["hoi_quy", "bien", "nut", "he_so", "se", "se_tung_chieu", "goc", "se_goc", "lech_theo_se_goc", "muc_tang", "n", "r2_trong"]))
    for bai, dd in (("VW", "6_vw"), ("JIO", "6_jio")):
        if K.co(dd): them(f"{bai}: tráo năm (trao_nam.csv)", "`p_trao`: đều từ mọi hoán vị, dùng số này. `p_trao_cu`: bắt mọi năm đổi chỗ, chỉ để đối chiếu. `p_doan`: đoạn năm liền, chồng nhau.", ca_bang(K.csv("trao_nam.csv", bai), ["hoi_quy", "dai_luong", "nut", "n", "tac_dong", "se_goc", "p_goc", "p_trao", "p_trao_cu", "p_doan", "so_doan", "ty_le_goi_co_y_nghia", "ty_le_lo", "ty_le_hi", "ty_le_doan"]))
    if K.co("7"):
        d, j = K.csv("duong_di.csv"), K.json("duong_di.json"); them(f"So hai cách làm: {j['ten_so_sanh']}", j["ghi_chu"], j["cau_M"], "Connecticut: " + "; ".join(f"{z['ly_do']}: {nguyen(z['dong'])} dòng, {nguyen(z['ngan_hang'])} ngân hàng, trong đó {nguyen(z['ngan_hang_mat_han'])} mất hẳn" for z in j["connecticut"]) + ". Danh sách: `ct_loai.csv`.")
        for ban, g in d.groupby("ban", sort=False):
            for loai, x in g.groupby("ten_loai", sort=False): c = x[~x.muc.isin(["16 hồi quy", "hồi quy có M"])]; them(f"{ban[0].upper() + ban[1:]}, {loai}", ca_bang(c, ["bang", "muc", "ten", "bp", "lo", "hi", "p", "cach", "du_tin_cay", "phan_gdd", "phan_edd", "phan_tram", "n_vw", "n_jio", "doc"]))
        x = d[(d.ban == "bản chính") & d.muc.isin(["16 hồi quy", "hồi quy có M"])]; them("Bản chính: 16 hồi quy, và 8 hồi quy có M nếu mùa của JIO không phải cả năm", ca_bang(x, ["ten_loai", "muc", "bang", "ten", "bp", "se", "phan_ngay", "phan_gdd", "phan_edd", "n_vw", "nh_vw"])); them("Mọi cách kiểm cạnh nhau (duong_di_phu_luc.csv)", ca_bang(K.csv("duong_di_phu_luc.csv").query("ban == 'bản chính'") if len(K.csv("duong_di_phu_luc.csv")) else pd.DataFrame(), ["loai_no", "ten", "ten_cach", "dung_de", "duoc_chon", "du_tin_cay", "bp", "p", "p_nho_nhat", "lo", "hi", "bao_nham_2_tac_dong_0", "bao_nham_2_tac_dong_5", "bao_nham_moi_0", "bao_nham_moi_5"]))
        them("Quán tính của phần dư theo bang", "\n".join(f"- {dict(nn='nợ xấu nông nghiệp', nh='nợ xấu toàn ngân hàng')[k.split('|')[1]]}, {z['ten']}: {so(z['do_duoc'])}" + (f", gần thiết lập giả {so(z['gan_thiet_lap'])} nhất" if z.get("gan_thiet_lap") else "") + (f". {z['canh_bao']}" if z.get("canh_bao") else "") for k, v in j["ket_qua"].items() if k.startswith("bản chính|") for z in v["qt"].values()))
    h = K.json("hieu_chuan/D_hieu_chuan.json"); them("Hiệu chuẩn trên dữ liệu giả", "\n".join(f"- {t}: cách ({z['cach']}); {z['ly_do']}." for t, z in h["kiem"].items()), "Báo nhầm (hieu_chuan/bao_nham.csv):", ca_bang(K.csv("hieu_chuan/bao_nham.csv")), "Độ phủ của khoảng 95% (hieu_chuan/do_phu.csv):", ca_bang(K.csv("hieu_chuan/do_phu.csv")), "Quán tính và tác động khác, chỉ để báo (hieu_chuan/nhay.csv):", ca_bang(K.csv("hieu_chuan/nhay.csv")))
    them("Mô phỏng phép tráo của bước 6 trên dữ liệu giả (mo_phong_buoc6.csv)", "Dòng KHÔNG ĐẠT là số đo, không phải lỗi chạy.", ca_bang(K.csv("mo_phong_buoc6.csv").assign(dat=lambda d: d.dat.astype(str).map({"True": "ĐẠT", "False": "KHÔNG ĐẠT"}).fillna("chỉ báo")), ["phep_thu", "phai_ra", "da_ra", "dat"]))
    them("Dữ liệu: đủ tệp", ca_bang(K.tam_csv("kiem_tep.csv"))); them("Dữ liệu: số dòng qua từng bước lọc", ca_bang(K.tam_csv("dem_hang.csv"))); them("Dữ liệu: ghi chú", ca_bang(K.tam_csv("ghi_chu_du_lieu.csv"))); them("Mã trường FDIC đã dùng", ca_bang(K.tam_csv("ma_fdic.csv")))
    t = K.csv("MA_BAM_TEP_VAO.csv"); them("Mã băm", bang(["Tệp code, tài liệu", "SHA-256"], [[str(p.relative_to(L.GOI)), L.sha(p)] for p in [*(L.GOI / x for x in L.TEP_PHAI_BAM), *sorted(L.CODE.glob("*.py"))]]), "Tệp đầu vào: đủ danh sách ở `MA_BAM_TEP_VAO.csv`. So với nhật ký lúc tải: " + "; ".join(f"{k}: {nguyen(v)} tệp" for k, v in t.so_voi_nhat_ky_tai.value_counts().items()) + ".", "Đường dẫn: " + "; ".join(f"{k} = `{v}`" for k, v in K.json("DAU_VAO.json").items()))
    return "\n\n".join(s) + "\n"


# ------------------------------------------------------------------ ghép
def viet(phan):
    K = KetQua(); thieu = [b for b in PHAN[phan] if not K.dau[b]]
    if thieu: L.dung("chưa đủ kết quả của lần chạy này để viết báo cáo: " + "; ".join(f"{TEN_BUOC[b]} (bước {b})" for b in thieu) + f". Gõ lại: bash chay.sh {phan}")
    for t in ("muc_VW.json", "muc_JIO.json", "duong_di.json"):
        if (K.ra / t).exists() and K.co({"muc_VW.json": "4", "muc_JIO.json": "5"}.get(t, "7")) and K.json(t)["gia"] != L.la_gia(): L.dung(f"{t} thuộc loại dữ liệu khác với lần chạy này.")
    M = [("dau", muc_dau(K, phan)), ("ro_ri", muc_ro_ri(K)), ("tom_tat", muc_tom_tat(K)), ("tai_lap", muc_tai_lap(K)), ("trao", muc_trao(K)), ("mo_phong", muc_mo_phong(K))] + ([("so", muc_so(K)), ("in_canh", muc_in_canh(K)), ("hc", muc_hc(K))] if K.co("7") else []) + [("gioi_han", muc_gioi_han(K))]
    chuyen = []
    for bo, ten in (("in_canh", "D1 ở các bản chạy thêm"), ("hc", "cách kiểm được chọn thế nào"), ("mo_phong", "tỷ lệ báo nhầm của phép tráo năm trên dữ liệu giả")):          # chỉ ba khối này được phép chuyển xuống phụ lục
        if so_dong("\n\n".join(x for _, x in M)) <= 2 * DONG_TRANG - 2: break
        i = next((i for i, (k, _) in enumerate(M) if k == bo), None)
        if i is not None: chuyen.append((ten, re.sub(r"^## [\d.]+ (.*)", r"**\1.**", M.pop(i)[1])))
    M = [(k, re.sub(r"^## \d+\.", f"## {i}.", x)) for i, (k, x) in zip(np.cumsum([x.startswith("## ") for _, x in M]), M)]          # đánh số lại sau khi chuyển khối; khối đầu là tên báo cáo, không có số
    if chuyen: M.append(("chuyen", "Đã chuyển xuống phụ lục vì hết chỗ: " + "; ".join(t for t, _ in chuyen) + "."))
    s = "\n\n".join(x for _, x in M) + "\n"; n = so_dong(s); pl = phu_luc(K, phan, [x for _, x in chuyen])
    canh = [f"báo cáo có chữ không nên dùng: “{t}”" for t in CAM if t in s.lower() or t in pl.lower()] + ([f"báo cáo dài khoảng {n / DONG_TRANG:.1f} trang, quá hai trang"] if n > 2 * DONG_TRANG else [])          # chỉ cảnh báo: không để người dùng mất báo cáo sau nhiều giờ chạy
    for t, x in (("BAO_CAO_PHU_LUC.md", pl), ("BAO_CAO.md", s)): p = K.ra / t; q = p.with_suffix(".tam"); q.write_text(x, encoding="utf-8"); q.replace(p)
    return s, n, canh


if __name__ == "__main__":
    a = sys.argv[1] if len(sys.argv) > 1 else "het"
    if a not in PHAN: L.dung("dùng: 8_bao_cao.py vw | jio | het")
    L.kiem_bam(); L.kiem_loai_du_lieu(); nk = L.NhatKy("8_bao_cao"); s, n, canh = viet(a); print("\n" + s); [nk(f"CẢNH BÁO: {x}") for x in canh]; nk(f"BAO_CAO.md: ước {n:.0f} dòng in, khoảng {n / DONG_TRANG:.1f} trang; BAO_CAO_PHU_LUC.md đi kèm"); nk.xong()
