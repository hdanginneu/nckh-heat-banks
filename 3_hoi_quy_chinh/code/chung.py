"""chung.py — phần dùng chung của r16: dấu vân tay của lần chạy, ghi tệp, đọc bảng 30 năm của r18, mô hình, tráo khối, khoảng tin cậy, cách đọc.
Mô hình theo job() trong 3_song_sot.py (r9) và bản xu hướng bang của r9b; b1_cong.py so thẳng hệ số với job() trên cùng bảng. Khác r9 hai chỗ, theo QUY_TAC_CHIA_DU_LIEU.md bản 2:
nhiệt trừ trung bình 1981–1994 của hạt (trước mẫu), và biến kiểm soát chính chỉ là biến nền nhân năm cùng mưa; ba biến của năm t−1 chỉ dùng ở bản đối chứng.
Nhiệt chia cho số độ–ngày của +1°C (don_vi.json), nên mọi hệ số đọc thẳng là: cho +1°C, và cho mỗi 10 điểm % FarmShare."""
import os, sys
from pathlib import Path
if not os.environ.get("RQ3_R9_OUT"): sys.exit("DỪNG: hãy chạy bằng lệnh  bash chay.sh  (lệnh đó đặt thư mục kết quả).")
if not os.environ.get("R18_RA"): sys.exit("DỪNG: chưa đặt R18_RA (thư mục kết quả của r18). Chạy bằng  bash chay.sh  thì lệnh đó tự đặt. Ở đây không có đường dẫn mặc định, để không ai chạy tay một tệp code mà vô tình nạp số thật.")
import copy, hashlib, importlib, itertools, json, math, time
import numpy as np, pandas as pd
import fa_core as F
from fa_core import *                                   # OUT, Main, Absorb, summary, windows, IDENT, RAIN, CTRL, LIN, winsor, year_x, cp_interval, log…
import tham_so
S3 = importlib.import_module("3_song_sot")

NAM = list(range(tham_so.NAM_DAU, tham_so.NAM_CUOI + 1)); NUA = {"1995–2009": NAM[:15], "2010–2024": NAM[15:]}
NAM_HS = list(range(tham_so.HS_DAU, tham_so.HS_CUOI + 1))      # các năm tính trung bình của hạt: 1981–1994, trước mẫu
HAT = 20261115                                          # hạt giống tráo từng năm (như r9), đi cùng nhánh MOI và số năm của mẫu
MOI = 16
LECH_BANG = 1e-10                                       # sai lệch tương đối: hai thống kê bằng nhau thì tính là "vượt"
MUC_0, MUC_25, QUANH = 0.0, .25, .025                   # hai mức FarmShare để đếm và bề rộng quanh mỗi mức (± 2,5 điểm %)
R18 = Path(os.environ["R18_RA"])
TEP = {n: R18 / n for n in ("bang30.parquet", "nen_nua_sau.parquet", "nen_tu_2001.parquet", "W30.npz", "hat.csv", "G30.npz", "don_vi.json", "hang_so.json", "quan_tinh_nong.json", "NGUON.json")}
CO_PHU = R18 / "co_phu.parquet"                         # bảng phụ của r18, có thì dùng cho: tách dòng Connecticut; ba cách khác đo ngô–đậu tương; bộ cột nợ xấu vay nông nghiệp
MUC_NAM = R18 / "muc_nam.parquet"                       # số dư từng năm của r18, có thì dùng để lấy tỷ trọng năm t − 2 ở phép 2 và để cổng tính lại các cột nền. Chỉ đọc qua doc_muc_nam(), hàm này bỏ mọi dòng sau 2024
TU_HOC = Path(os.environ.get("R12_RA") or R18 / "khong_dat_R12_RA") / "thuoc_tu_hoc.parquet"      # thước nóng tự học của r12; chay.sh đặt R12_RA. Thiếu thì ghi "chưa chạy", không dừng
TUY_CHON = {"co_phu.parquet": CO_PHU, "muc_nam.parquet": MUC_NAM, "thuoc_tu_hoc.parquet": TU_HOC}
CAC_COT = (("A", "goc", False), ("C", "gon", True))     # A: mẫu rộng. C: mô hình chính, chỉ dòng có số ngô–đậu tương


def tren_may(p):
    """Dừng nếu tệp chỉ có trên mây. Phải hỏi trước khi mở, vì mở ra là máy tự tải về."""
    if getattr(os.stat(p), "st_flags", 0) & F.SF_DATALESS: sys.exit(f"DỪNG: {p} chưa tải về máy. Trong Finder chọn 'Always Keep on This Device' rồi chạy lại.")


def _dau_gia():
    """Dữ liệu giả có tệp dấu DU_LIEU_GIA.txt, hoặc NGUON.json ghi du_lieu_gia. Có dấu này thì báo cáo luôn ghi DỮ LIỆU GIẢ, dù quên đặt biến môi trường."""
    if (R18 / "DU_LIEU_GIA.txt").exists(): return True
    f = TEP["NGUON.json"]
    if not f.exists(): return False
    tren_may(f); return bool(json.load(open(f, encoding="utf-8")).get("du_lieu_gia"))


GIA = os.environ.get("RQ3_SELFTEST") == "1" or _dau_gia()


# ------------------------------------------------------------------ dấu vân tay của lần chạy
CHI_DE_THU = {"du_lieu_gia.py", "gia_bang30.py", "doc_lap.py", "tu_kiem.py", "gop_giao.py"}      # chỉ dùng khi thử trên dữ liệu giả, chay.sh không gọi, nên không nằm trong dấu vân tay


def bam_code():
    return {f.name: sha(f) for f in sorted(CODE.glob("*.py")) + [CODE.parent / "chay.sh"] if f.exists() and f.name not in CHI_DE_THU}


def co_tep(n):
    """Tệp tuỳ chọn n có dùng trong lần chạy này không. Danh sách khoá ở bước 0: tệp xuất hiện sau khi lần chạy đã bắt đầu thì bỏ qua, vì các bước trước đã chạy mà không có nó và nó không có trong dấu vân tay."""
    return TUY_CHON[n].exists() and (not FL.exists() or n in lan_chay()["dau_vao"])


def tep_vao():
    thieu = [n for n, p in TEP.items() if not p.exists()]
    if thieu: sys.exit(f"DỪNG: thiếu {thieu} trong {R18}. Đây là bảng 30 năm do gói r18 dựng: chạy  bash chay.sh  của r18 trước, hoặc đặt biến R18_RA trỏ tới thư mục kết quả của r18.")
    co = {n: p for n, p in TUY_CHON.items() if co_tep(n)}; [tren_may(p) for p in [*TEP.values(), *co.values()]]; return dict(TEP) | co


# ------------------------------------------------------------------ độ dài khối của lần chạy, do bước chọn khối quyết định trước khi mở kết quả ngân hàng
_QUYET = {}
CHUA_TIN = "p này chưa đủ tin cậy, không gọi là có ý nghĩa thống kê"


def quyet():
    """Quyết định của bước chọn khối trong lần chạy này (ck_quyet.json). Chưa có (đang ở bước chọn khối) thì trả về độ dài đang đặt trong tham_so.py và dat = None."""
    f = OUT / "ck_quyet.json"
    if not f.exists(): return dict(do_dai_khoi=tham_so.KHOI, quy_tac_chon=None, dat=None, ty_le_bao_nham={})
    k = (str(f), f.stat().st_mtime_ns)
    if k not in _QUYET: _QUYET.clear(); _QUYET[k] = json.load(open(f, encoding="utf-8"))
    return _QUYET[k]


def khoi():
    """Độ dài khối dùng cho p chính và khoảng 90%."""
    return int(quyet()["do_dai_khoi"])


def nam_tt():
    """Các mùa hè của đường tổn thất cộng dồn: 1995–2019 khi khối 5 năm; độ dài khác thì 1996–2019 (24 mùa hè, chia hết cho 1, 2, 3, 6)."""
    return NAM[:25] if khoi() == 5 else NAM[1:25]


def ten_tt(): return f"{len(nam_tt())} mùa hè {nam_tt()[0]}–{nam_tt()[-1]}"


def tham_so_lan_chay():
    d = {k: getattr(tham_so, k) for k in ("KHOI", "R_NAM", "CK_NEN", "CK_NEN_TOI_DA", "CK_NEN_CO_THAT", "CK_NGAN_HANG", "P5_SO_BO", "P5_R_NAM", "SE_R_NAM")}
    if GIA: d.update({k: int(os.environ[f"R16_{k}"]) for k in d if k != "KHOI" and os.environ.get(f"R16_{k}")})      # chỉ trên dữ liệu giả mới bớt được số lần lặp
    return d


TS = tham_so_lan_chay(); FL = OUT / "lan_chay.json"


def lan_chay(): return json.load(open(FL, encoding="utf-8")) if FL.exists() else sys.exit("DỪNG: chưa có lan_chay.json. Chạy lại bằng  bash chay.sh")


def kiem_lan_chay():
    """Mọi bước đều gọi: code, tham số, tệp đầu vào phải còn đúng như lúc bắt đầu lần chạy, và các biến R18_RA, R12_RA phải còn trỏ tới đúng các tệp đó."""
    L = lan_chay(); B = bam_code(); moi = f"Đổi tên thư mục {OUT} rồi chạy lại từ đầu."
    sai = sorted(k for k in set(B) | set(L["code"]) if L["code"].get(k) != B.get(k))
    if sai: sys.exit(f"DỪNG: code đã đổi so với lúc bắt đầu lần chạy này: {sai}. {moi}")
    if L["tham_so"] != tham_so_lan_chay(): sys.exit(f"DỪNG: tham số đã đổi so với lúc bắt đầu ({L['tham_so']} → {tham_so_lan_chay()}). {moi}")
    if L["du_lieu_gia"] != GIA: sys.exit("DỪNG: thư mục kết quả này thuộc một lần chạy khác loại dữ liệu (thật/giả).")
    khac = sorted(n for n, d in L["dau_vao"].items() if os.path.realpath((TEP | TUY_CHON)[n]) != os.path.realpath(d["duong_dan"]))
    if khac: sys.exit(f"DỪNG: lần chạy này bắt đầu với tệp ở thư mục khác: {khac}. Lúc bắt đầu: {sorted({str(Path(L['dau_vao'][n]['duong_dan']).parent) for n in khac})}; bây giờ R18_RA={R18}, R12_RA={TU_HOC.parent}. Chạy tiếp thì sẽ trộn hai bảng. Đặt lại R18_RA, R12_RA như lúc bắt đầu, hoặc đặt R16_OUT sang thư mục mới để chạy từ đầu.")
    for n, d in L["dau_vao"].items():
        p = Path(d["duong_dan"])
        if not p.exists(): sys.exit(f"DỪNG: tệp đầu vào {n} không còn ở {p}.")
        tren_may(p)
        if p.stat().st_size != d["dung_luong"] or int(p.stat().st_mtime) != d["sua_luc"]: sys.exit(f"DỪNG: tệp đầu vào {n} đã đổi từ lúc bắt đầu lần chạy. {moi}")
    return L


# ------------------------------------------------------------------ ghi kết quả
def ghi_vao(f, obj):
    """Ghi ra tệp tạm rồi mới đổi tên, để không bao giờ có tệp dở dang."""
    t = f.with_name(f"{f.name}.tam{os.getpid()}")
    if isinstance(obj, pd.DataFrame): obj.to_csv(t, index=False)
    else: t.write_text(json.dumps(obj, indent=1, ensure_ascii=False, default=lambda x: x.item() if hasattr(x, "item") else str(x)), encoding="utf-8")
    os.replace(t, f)


def da_xong(ten):
    """Bước đã xong trong đúng lần chạy này, và mọi tệp của nó còn nguyên."""
    f = OUT / f"xong_{ten}.json"
    if not f.exists() or not FL.exists(): return False
    x = json.load(open(f, encoding="utf-8"))
    return x["lan_chay"] == lan_chay()["ma"] and all((OUT / t).exists() and sha(OUT / t) == h for t, h in x["tep"].items())


class Buoc:
    """Một bước của gói. Tệp kết quả chỉ được tính khi có xong_<bước>.json, ghi sau cùng, kèm mã băm từng tệp."""
    def __init__(self, ten): self.ten, self.tep, self.t0 = ten, [], time.time(); self.L = kiem_lan_chay()

    def ghi(self, ten, obj):
        ghi_vao(OUT / ten, pd.DataFrame(obj) if isinstance(obj, list) else obj)
        if ten not in self.tep: self.tep.append(ten)

    def xong(self):
        kiem_lan_chay()
        ghi_vao(OUT / f"xong_{self.ten}.json", dict(buoc=self.ten, lan_chay=self.L["ma"], luc=time.strftime("%d/%m/%Y %H:%M:%S"), giay=round(time.time() - self.t0, 1), tep={t: sha(OUT / t) for t in self.tep}))
        log(f"xong {self.ten} ({time.time() - self.t0:.0f} giây)")


# ------------------------------------------------------------------ đọc bảng 30 năm
def doc_muc_nam(cot, neu_co=()):
    """Số dư từng năm của r18, chỉ tới 2024: không phép nào của r16 dùng số liệu ngân hàng năm 2025. neu_co: cột chỉ lấy khi tệp có."""
    import pyarrow.parquet as pq
    ten = set(pq.ParquetFile(MUC_NAM).schema_arrow.names); m = pd.read_parquet(MUC_NAM, columns=["cert", "year", *cot, *(c for c in neu_co if c in ten)]); return m[m.year <= tham_so.NAM_CUOI].reset_index(drop=True)


def don_vi():
    """Số độ–ngày tăng thêm khi mọi ngày tháng 4–9 nóng thêm 1°C, do r18 tính."""
    d = json.load(open(TEP["don_vi.json"], encoding="utf-8")); v = d.get("do_ngay_1C")
    if v is None:
        so = {k: x for k, x in d.items() if isinstance(x, (int, float)) and not isinstance(x, bool)}
        if len(so) != 1: sys.exit(f"DỪNG: don_vi.json phải có khoá do_ngay_1C (số độ–ngày của +1°C). Thấy các khoá: {sorted(d)}.")
        v = next(iter(so.values()))
    if not 5 < float(v) < 1000: sys.exit(f"DỪNG: số độ–ngày của +1°C trong don_vi.json là {v}, không hợp lý.")
    return float(v)


DOI_TEN = dict(cert="idrssd", mua_z="ppt_season_z", mua_z2="ppt_z2", log_ts_l1="log_total_assets_l1", thanh_khoan_l1="liquidity_ratio_l1", du_no_ts_l1="loans_to_assets_l1", z_quy_mo="z_size", z_thanh_khoan="z_liq", z_vi_do="z_lat", FS="farmshare_pre", hq_fips="hq_county_fips_l1")
COT_KHUNG = ["cert", "year", "hq_state", "hq_fips", "division", "vao_mau", "FS", "z_quy_mo", "z_thanh_khoan", "z_vi_do", "nen_nam_dau", "nen_nam_cuoi", "mua_z", "mua_z2", "C0", "C0_chac"]      # khung của bảng: không cột nào là kết quả
COT_KET_QUA = ["SHR", "SHR_l1", "DSHR", "A", "A_l1", "O", "O_l1", "TL", "TL_l1", "DLA", "DLO", "DLR", "trang_thai_A", "NPL_tong", "NPL_nn", "NCO"]
COT_BANG = COT_KHUNG + ["cb_l1", "ly_do_loai", "FS_9294", "FS_t4_t2", "log_ts_l1", "thanh_khoan_l1", "du_no_ts_l1"] + COT_KET_QUA
COT_PHU = ["C0_gop", "C0_gop_chac", "C0_thap", "C0_cao", "C0_hai_dau_chac", "bo_cot_nn", "tp_sxnn_l1"]      # cột của co_phu.parquet, chỉ dùng ở bản đối chứng và phép 9; r18 bản cũ không có thì phần đó ghi "chưa chạy"
COT_NEN = ["cert", "FS", "z_quy_mo", "z_thanh_khoan", "z_vi_do", "nen_nam_dau", "nen_nam_cuoi"]


class Bang30(Main):
    """Bảng của r18 trong đúng khuôn mà code khoá của r9 cần (tên cột của r9; W: dòng × hạt; G: hạt × năm 1981–2025; sd: số chia của nhiệt).
    khung=True: chỉ đọc khung (khoá dòng, trọng số, biến nền, mưa), không đọc cột kết quả nào. Bước chọn khối và bảng kiểm rò rỉ dùng bản này."""
    def __init__(self, khung=False, tep=None):
        B = pd.read_parquet(tep or TEP["bang30.parquet"], columns=COT_KHUNG if khung else COT_BANG).reset_index(drop=True); B["hq_fips"] = B.hq_fips.astype(str).str.replace(r"\.0$", "", regex=True).str.zfill(5); B = B.rename(columns=DOI_TEN); B["idrssd"] = pd.to_numeric(B.idrssd).astype("int64").astype(str); B["year"] = B.year.astype(int)
        hat = pd.read_csv(TEP["hat.csv"], dtype={"fips": str}); self.hat = hat.assign(fips=hat.fips.str.zfill(5)); self.cty = self.hat.fips.to_numpy(); g = np.load(TEP["G30.npz"]); self.G, self.mua = np.asarray(g["G"], float), np.asarray(g["mua_z"], float); self.yrs = np.asarray(g["nam"]).astype(int); W = sp.load_npz(TEP["W30.npz"]).tocsr()
        if self.G.shape != (len(self.cty), 45) or list(self.yrs) != list(range(1981, 2026)) or W.shape != (len(B), len(self.cty)): sys.exit(f"DỪNG: kích thước không khớp: G {self.G.shape}, W {W.shape}, bảng {len(B)} dòng, {len(self.cty)} hạt.")
        self.G[:, 44] = self.mua[:, 44] = np.nan                                              # cột 2025 bị xoá ngay khi nạp: không phép nào dùng nhiệt hay mưa năm 2025
        self.tong_w = np.asarray(W.sum(1)).ravel(); self.W = sp.diags(np.divide(1, self.tong_w, out=np.zeros(len(B)), where=self.tong_w > 0)) @ W; self.W = self.W.tocsr(); self.sd = don_vi()
        y = B.year.to_numpy() - 1981; co = ~np.isnan(self.G); G0 = np.nan_to_num(self.G); self.thieu_nhiet = np.zeros(len(B)); h = np.full(len(B), np.nan); hs = (~co[:, np.array(NAM_HS) - 1981]).any(1).astype(float)
        for t in np.unique(y): i = np.where(y == t)[0]; h[i] = self.W[i] @ G0[:, t] / self.sd; self.thieu_nhiet[i] = self.W[i] @ ((~co[:, t]).astype(float) + hs)
        B["heat"] = np.where((self.tong_w > 0) & (self.thieu_nhiet == 0), h, np.nan); B["FS10"] = 10 * B.farmshare_pre; B["vao"] = B.vao_mau.fillna(0).astype(int) == 1
        B["C"] = B.C0.where(B.C0_chac >= tham_so.C_CHAC); B["div_year"] = B.division.astype(str) + "_" + B.year.astype(str); B["state_year"] = B.hq_state.astype(str) + "_" + B.year.astype(str)
        if not khung: k = pd.Series(B.TL_l1.to_numpy(float), index=pd.MultiIndex.from_arrays([B.idrssd, B.year])); k = k[~k.index.duplicated()]; tr = k.reindex(pd.MultiIndex.from_arrays([B.idrssd, B.year - 1])).to_numpy(); B["tang_truoc"] = 100 * (np.log(B.TL_l1.where(B.TL_l1 > 0)) - np.log(np.where(tr > 0, tr, np.nan)))
        if not khung and co_tep("co_phu.parquet"):
            p = pd.read_parquet(CO_PHU); p = p[["cert", "year"] + [c for c in COT_PHU if c in p]].assign(idrssd=pd.to_numeric(p.cert).astype("int64").astype(str), year=p.year.astype(int)).drop(columns="cert")
            if p.duplicated(["idrssd", "year"]).any(): sys.exit("DỪNG: co_phu.parquet của r18 trùng khoá ngân hàng–năm.")
            B = B.merge(p, on=["idrssd", "year"], how="left")
            if "tp_sxnn_l1" in B: B["NPL_nn5"] = B.NPL_nn.where(B.tp_sxnn_l1 > tham_so.SXNN_MIN)
        self.B, self.years, self.khung = B, NAM, khung


_M = {}


def nap(khung=False):
    if khung not in _M: _M[khung] = Bang30(khung)
    return _M[khung]


def voi_nhiet(M, G, sd=None):
    """Cùng bảng, thay bản đồ nhiệt (hạt × năm 1981–2025)."""
    N = copy.copy(M); N.G = G; N.sd = M.sd if sd is None else sd; return N


def mua_chia_do_lech_chuan(M, idx):
    """Mưa của từng hạt chia cho độ lệch chuẩn 1981–1994 của chính hạt đó, rồi gộp theo tiền gửi; và bình phương từng hạt. Chỉ dùng ở bản đối chứng."""
    Z = M.mua / M.mua[:, np.array(NAM_HS) - 1981].std(1, ddof=1, keepdims=True); return mua(M, idx, Z)


def mua(M, idx, Z=None):
    """Mưa bậc một và bậc hai của từng dòng, tính lại từ mưa của từng hạt."""
    W, y = M.W[idx.to_numpy()], M.B.year.loc[idx].to_numpy() - 1981; o = np.empty((len(idx), 2)); Z = np.nan_to_num(M.mua if Z is None else Z)
    for t in np.unique(y): i = np.where(y == t)[0]; o[i, 0], o[i, 1] = W[i] @ Z[:, t], W[i] @ Z[:, t] ** 2
    return o


def nap_nen(tep, years, khung=False):
    """Như nap(), nhưng biến nền lấy từ tệp khác của r18 (nen_nua_sau: ba báo cáo từ 2006; nen_tu_2001: ba báo cáo từ 1997). Một dòng vào mẫu khi đã vào mẫu chung và nền mới cũng nằm trước năm t − 1."""
    M = copy.copy(nap(khung)); B = M.B.copy(); N = pd.read_parquet(TEP[tep]); thieu = [c for c in COT_NEN if c not in N]
    if thieu: sys.exit(f"DỪNG: {tep} thiếu cột {thieu}.")
    N["idrssd"] = pd.to_numeric(N.cert).astype("int64").astype(str)
    if N.duplicated("idrssd").any(): sys.exit(f"DỪNG: {tep} trùng khoá ngân hàng.")
    N["C0_moi"], N["C0_chac_moi"] = N.get("C0"), N.get("C0_chac"); moi = B[["idrssd", "year"]].merge(N[["idrssd"] + COT_NEN[1:] + ["C0_moi", "C0_chac_moi"]], on="idrssd", how="left"); assert len(moi) == len(B)
    for a, b in (("FS", "farmshare_pre"), ("z_quy_mo", "z_size"), ("z_thanh_khoan", "z_liq"), ("z_vi_do", "z_lat"), ("nen_nam_dau", "nen_nam_dau"), ("nen_nam_cuoi", "nen_nam_cuoi")): B[b] = moi[a].to_numpy()
    if {"C0", "C0_chac"} <= set(N): B["C"] = moi.C0_moi.where(moi.C0_chac_moi >= tham_so.C_CHAC).to_numpy()          # tỷ trọng ngô–đậu tương theo địa bàn ở năm đầu của ngân hàng trong khoảng năm này
    xet = B.vao & B.year.isin(years); du = B.nen_nam_cuoi < B.year - 1; B["FS10"] = 10 * B.farmshare_pre; B["vao"] = xet & du; M.B = B; M.loc_nen = dict(xet=int(xet.sum()), khong_co_nen=int((xet & B.nen_nam_cuoi.isna()).sum()), nen_chua_xong=int((xet & B.nen_nam_cuoi.notna() & ~du).sum())); return M      # loc_nen: bộ lọc bỏ bao nhiêu dòng, in ở bảng kiểm rò rỉ


def dong(M, y="DSHR", cay=False, loc=None, years=None, them=()):
    """Tập dòng của một hồi quy (chỉ số hàng của M.B): dòng r18 cho vào mẫu, có đủ kết quả, nhiệt, mưa, biến nền. cay: cần thêm số ngô–đậu tương. loc: điều kiện thêm. them: cột khác phải có số.
    y=None: không đòi kết quả, dùng khi chỉ đọc khung."""
    B = M.B; s = B[B.vao & B.year.isin(years or NAM)].dropna(subset=([y] if y else []) + ["heat"] + RAIN + LIN + list(them))
    if cay: s = s[s.C.notna()]
    return s.index if loc is None else s.index[loc.reindex(s.index).to_numpy(bool)]


def khoa(M, idx): return list(zip(M.B.idrssd.loc[idx], M.B.year.loc[idx]))


def bam_khoa(M, idx):
    """Mã băm của tập khoá ngân hàng–năm: hai cột phải dùng đúng cùng các dòng thì mã này phải bằng nhau (so khoá, không so số dòng)."""
    k = khoa(M, idx); assert len(k) == len(set(k)), "trùng khoá ngân hàng–năm"; return hashlib.sha256("\n".join(f"{a}|{b}" for a, b in sorted(k)).encode()).hexdigest()[:16]


def dem_vung_nam(s, muc=(MUC_0, MUC_25), it_nhat=(1, 5)):
    """Đếm vùng–năm có đủ ngân hàng quanh cả hai mức FarmShare (± 2,5 điểm %), và số ngân hàng ở các vùng–năm đó."""
    f = s.farmshare_pre.to_numpy(float); g = s.div_year.to_numpy(); q = [(np.abs(f - m) <= QUANH + 1e-12) for m in muc]
    d = pd.DataFrame(dict(g=g, a=q[0], b=q[1])).groupby("g").sum(); r = dict(so_vung_nam=len(d))
    for k in it_nhat:
        ok = d.index[(d.a >= k) & (d.b >= k)]; r[f"vung_nam_du_{k}_NH_moi_muc"] = len(ok)
        r[f"so_NH_o_vung_nam_du_{k}"] = int(s.idrssd[np.isin(g, ok)].nunique()); r[f"so_NH_quanh_hai_muc_o_vung_nam_du_{k}"] = int(s.idrssd[np.isin(g, ok) & (q[0] | q[1])].nunique())
    return r


# ------------------------------------------------------------------ các cách gán thời tiết giả
def xep_khoi(T, dai):
    """Mọi cách xếp T/dai khối năm liền nhau, thứ tự trong khối giữ nguyên. Hàng 0 là cách thật. Mỗi hàng: năm thứ t của mẫu nhận thời tiết của năm thứ mấy."""
    assert T % dai == 0; return np.array([[b * dai + j for b in p for j in range(dai)] for p in itertools.permutations(range(T // dai))])


def trao_nam(T, R, nhanh=0):
    """R lượt lấy đều và độc lập từ MỌI hoán vị của T năm, kể cả hoán vị giữ nguyên mọi năm. Cả bản đồ thời tiết của một năm đi cùng nhau."""
    rng = np.random.default_rng([HAT, MOI, T, nhanh]); return np.array([rng.permutation(T) for _ in range(R)]).reshape(R, T)


def cach_xep(T, dai, R):
    """Các cách xếp dùng cho một độ dài khối. Còn từ 720 cách trở xuống thì đếm đủ, hàng 0 là cách thật; nhiều hơn thì R lượt lấy đều và độc lập từ mọi cách. Trả về (cách xếp, có đếm đủ không)."""
    if T // dai <= 6: return xep_khoi(T, dai), True
    if dai == 1: return trao_nam(T, R), False
    rng = np.random.default_rng([HAT, MOI, T, 0, dai]); k = T // dai; return np.array([(rng.permutation(k)[:, None] * dai + np.arange(dai)).ravel() for _ in range(R)]), False


def xep_chinh(T):
    """Các cách xếp dùng cho p chính và khoảng 90%, với độ dài khối của lần chạy. Hàng 0 luôn là cách thật.
    Đếm đủ khi còn từ 720 cách trở xuống. Nhiều hơn thì cách thật cộng R lượt lấy đều: p_du trên bảng này đúng bằng (1 + số vượt)/(1 + R)."""
    P, du = cach_xep(T, khoi(), TS["R_NAM"]); return P if du else np.vstack([np.arange(T), P])


def ta_xep(T=30):
    """Mô tả cách tính p chính, để in ra báo cáo."""
    d = khoi(); k = T // d; return f"đủ {so_cach(T, d)} cách xếp {k} khối {d} năm" if k <= 6 else f"{TS['R_NAM']} lượt lấy đều từ mọi cách xếp {k} khối {d} năm"


def so_cach(T, dai):
    """Số cách xếp khác nhau: (T/dai)!"""
    return math.factorial(T // dai)


def vuot(b0, b): return np.abs(b) >= np.abs(b0) * (1 - LECH_BANG)


def p_du(th):
    """p khi đếm đủ mọi cách xếp: số cách có |hệ số| ≥ |hệ số thật| / số cách. Hàng 0 là cách thật nên luôn được đếm; bằng nhau tính là vượt."""
    return vuot(th[0], th).mean(0)


def p_vuot(b0, b):
    """p khi lấy ngẫu nhiên một số lượt: (1 + số lượt có |hệ số| ≥ |hệ số thật|) / (1 + số lượt). b0, b có thể là nhiều cột."""
    b = np.asarray(b); return (1 + vuot(b0, b).sum(0)) / (1 + len(b))


def khoang(th, g, muc=.10):
    """Khoảng 90% khớp với p khối: mọi giá trị β mà phép kiểm chính không bác ở mức 10%.
    Trừ β × (nhiệt thật × FarmShare) khỏi kết quả rồi kiểm lại: hệ số của cách xếp r thành th_r − β·g_r, của cách thật thành th_0 − β. Cách r được đếm là "vượt" khi |th_r − β·g_r| ≥ |th_0 − β|,
    tức là β nằm giữa (th_0 − th_r)/(1 − g_r) và (th_0 + th_r)/(1 + g_r) khi |g_r| < 1. Mọi đoạn đó đều chứa th_0, nên p giảm dần khi β rời xa th_0 và hai đầu khoảng lấy thẳng được từ thứ hạng."""
    b0 = th[0]; g = np.asarray(g); gan = np.abs(g) >= 1 - LECH_BANG; m = np.where(gan, 0, g); r = np.sort(np.column_stack([(b0 - th) / (1 - m), (b0 + th) / (1 + m)]), axis=1); lo, hi = np.where(gan, -np.inf, r[:, 0]), np.where(gan, np.inf, r[:, 1])
    k = int(np.floor(muc * len(th) + 1e-9)); return float(np.sort(lo)[k]), float(np.sort(hi)[::-1][k])


# ------------------------------------------------------------------ mô hình
def cat_duoi(v): q = pd.Series(np.asarray(v, float)).quantile([.01, .99]); return float(q.iloc[0]), float(q.iloc[1])


class TK:
    """Mô hình: y trên nhiệt × {FS10, quy mô, thanh khoản, vĩ độ}, nhiệt, và (đặc tả 'gon') nhiệt × ngô–đậu tương × {FS10, 1}.
    Hiệu ứng cố định ngân hàng và vùng × năm; mưa, mưa²; năm × từng biến nền. Hệ số chính là β2 tại tỷ trọng ngô–đậu tương trung bình cân theo FarmShare.
    nhiet: 'tho' hay 'lech' (trừ trung bình của chính hạt trong nam_tb, mặc định 1981–1994, trước mẫu).
    fe: 'vung' (vùng × năm) hay 'bang' (bang × năm, phép 4). fs_nam: 'chung' (năm × FarmShare chung cả nước) hay 'vung' (vùng × năm × FarmShare, phép 7).
    xu_huong: thêm xu hướng thẳng của từng bang và xu hướng đó × FarmShare (đúng như r9b).
    so_hang='chung': chỉ một số hạng nhiệt, để lấy mức giảm chung ở phép 3. so_hang='don': chỉ nhiệt, hiệu ứng ngân hàng và năm, mưa: thiết kế phổ biến mà phép 9 kiểm.
    kiem_soat: 'nen' (chính: không có biến nào của năm t−1) hay 't1' (thêm log tài sản, thanh khoản, dư nợ/tài sản của năm t−1; chỉ để đối chứng). mua: cột mưa khác (n × 2) nếu không dùng cột của bảng. them_Z: cột kiểm soát thêm.
    years: các năm của dòng. nguon: các năm cho thời tiết (mặc định trùng years; hai nửa mẫu lấy cả 30 năm). LINs: bốn biến nhân với nhiệt, nếu không lấy từ bảng.
    chuan: mức cắt đuôi, thang của ngô–đậu tương, điểm đọc; truyền từ cột trước để hai cột chỉ khác nhau một điều."""
    def __init__(self, M, idx, spec, ys=("DSHR",), nhiet="lech", fe="vung", fs_nam="chung", xu_huong=False, so_hang="day_du", chuan=None, y_moi=None, khong_cat=(), LINs=None, years=None, nguon=None, nam_tb=None, kiem_soat="nen", mua=None, them_Z=None):
        s = M.B.loc[idx]; self.years = list(years or NAM); self.nguon = list(nguon or self.years); self.nam_tb = sorted(nam_tb or NAM_HS); yr = s.year.to_numpy(); one = np.ones(len(s))
        L4 = [s[m].to_numpy(float) for m in LIN] if LINs is None else LINs; FS = L4[0]
        chuan = dict(chuan or {}); chuan["cat"] = dict(chuan.get("cat", {})); bases = list(L4); cols = L4 + [one]; ten = [f"H×{m}" for m in LIN] + ["H"]; c = np.zeros(7 if spec == "gon" else 5); c[0] = 1
        if spec == "gon":
            if "C_tb" not in chuan: u = s.drop_duplicates("idrssd"); chuan.update(C_tb=float(u.C.mean()), C_sd=float(u.C.std()))
            C = ((s.C - chuan["C_tb"]) / chuan["C_sd"]).to_numpy(); chuan.setdefault("C_doc", float((C * FS).sum() / FS.sum()))
            bases += [C, C * FS]; cols = cols + [C * FS, C]; ten += ["H×C×FS10", "H×C"]; c[5] = chuan["C_doc"]
        if so_hang in ("chung", "don"): cols, c, ten = [one], np.ones(1), ["H"]
        Z = [s[RAIN].to_numpy(float) if mua is None else np.asarray(mua, float)] + ([s[CTRL].to_numpy(float)] if kiem_soat == "t1" else []) + ([] if them_Z is None else [np.asarray(them_Z, float)])
        if so_hang == "don": pass
        elif fs_nam == "chung": Z.append(year_x(yr, bases))
        else: Z += [year_x(yr, bases[1:]), pd.get_dummies(s.div_year).to_numpy(float) * FS[:, None]]
        if xu_huong: D = pd.get_dummies(s.hq_state.astype(str)).to_numpy(float) * (yr - np.mean(self.years))[:, None]; Z += [D, D * FS[:, None]]
        self.cols, self.ten, self.c, self.M, self.s, self.n, self.nhiet = cols, ten, c, M, s, len(s), nhiet; self.ab = Absorb(s.idrssd, s.year if so_hang == "don" else s.div_year if fe == "vung" else s.state_year, np.column_stack(Z)); self.chuan, self._K, self.kieu = chuan, None, np.float64; self.dat_y(ys, y_moi, khong_cat)

    def dat_y(self, ys, y_moi=None, khong_cat=()):
        """Kết quả: cắt đuôi 1%/99% (mức tính một lần trên mẫu của phép, giữ nguyên qua mọi lần tráo), rồi khử mọi biến khác."""
        Y = []; cat = self.chuan["cat"]
        for y in ys:
            v = self.s[y].to_numpy(float) if not y_moi or y not in y_moi else np.asarray(y_moi[y], float)
            if y in khong_cat: cat[y] = (-np.inf, np.inf)
            if y not in cat: cat[y] = cat_duoi(v)
            Y.append(np.clip(v, *cat[y]))
        self.ys = list(ys); self.Y = np.column_stack(Y) if Y else np.zeros((self.n, 0)); self.y = self.ab.resid(self.Y) if Y else self.Y

    # ---- tính thẳng: dựng nhiệt, khử mọi biến khác, hồi quy. Dùng cho thời tiết thật, đoạn năm liền, và để kiểm máy tính nhanh
    def ham_nhiet(self): return self.M.fp(self.s, center=self.nam_tb if self.nhiet == "lech" else None)

    def _tung_lan(self, pms, lo):
        """Với từng lần gán thời tiết: ma trận nhiệt đã khử mọi biến khác (n × k) và nghịch đảo X'X."""
        hf = self.ham_nhiet(); k = len(self.cols); buf = []
        def xa():
            Z = self.ab.resid(np.column_stack(buf)); buf.clear()
            for i in range(Z.shape[1] // k): x = Z[:, i * k:(i + 1) * k]; yield x, np.linalg.inv(x.T @ x)
        for pm in pms:
            v = hf(pm); buf.append(np.column_stack([v * q for q in self.cols]))
            if len(buf) == lo: yield from xa()
        if buf: yield from xa()

    def chay(self, pms, lo=8, day_du=False):
        """Hệ số chính và độ chính xác của từng lần gán thời tiết."""
        th, pr, tat = [], [], []
        for x, V in self._tung_lan(pms, lo): b = V @ (x.T @ self.y); th.append(self.c @ b); pr.append(1 / float(self.c @ V @ self.c)); tat.append(b)
        return (np.array(th), np.array(pr), np.array(tat)) if day_du else (np.array(th), np.array(pr))

    def pm(self, hang): return {t: self.nguon[j] for t, j in zip(self.years, hang)}

    # ---- tính nhanh: nhiệt của một dòng năm t chỉ phụ thuộc vào năm cho thời tiết. Nên X'MX và X'My của mọi cách xếp đều là tổng của các mảnh (năm t, năm cho s), tính một lần
    def _manh(self):
        """Dựng mọi mảnh. kieu: độ chính xác của số khi dựng; mặc định 64 bit. Bước chọn khối dùng 32 bit cho nhanh, vì ở đó chỉ cần p, sai số 1e-6 không đổi được p. K[(t, s), (t', s')] là khối k × k của X'MX khi dòng năm t nhận thời tiết năm s và dòng năm t' nhận thời tiết năm s'."""
        if self._K is not None: return
        s, ab, T, S, k = self.s, self.ab, len(self.years), len(self.nguon), len(self.cols); yr = s.year.to_numpy(); G = np.nan_to_num(self.M.G)
        if self.nhiet == "lech": G = G - G[:, np.array(self.nam_tb) - 1981].mean(1, keepdims=True)
        H = np.asarray(self.M.W[s.index.to_numpy()] @ G[:, np.array(self.nguon) - 1981]) / self.M.sd; Q = np.column_stack(self.cols); self.hang = [np.where(yr == t)[0] for t in self.years]; m = T * S * k; vt = lambda t: slice(t * S * k, (t + 1) * S * k)
        if not hasattr(ab, "_can"):                                                          # phần không phụ thuộc nhiệt: tính một lần cho mỗi tập dòng
            assert len(set(zip(ab.g, yr))) == self.n; lam, U = np.linalg.eigh(ab.A); ok = lam > lam.max() * 1e-14; ab._can = (U[:, ok] * np.sqrt(lam[ok])).T
            ab._BD = (sp.csr_matrix((np.ones(self.n), (ab.g, np.arange(self.n))), shape=(ab.ng, self.n)) @ ab.D).tocsr() if ab.K else None
        kieu = self.kieu; X = [(H[i][:, :, None] * Q[i][:, None, :]).reshape(len(i), S * k).astype(kieu, copy=False) for i in self.hang]; K = np.zeros((m, m), kieu); RX = np.zeros((ab.K + ab.Zw.shape[1], m))
        for t, i in enumerate(self.hang):
            K[vt(t), vt(t)] = X[t].T @ X[t]; RX[ab.K:, vt(t)] = ab.Zw[i].T @ X[t]
            if ab.K: RX[:ab.K, vt(t)] = ab.Dt[:, i] @ X[t]
        for u in range(0, ab.ng, 1500):                                                      # từng cụm 1.500 ngân hàng, để không giữ ma trận ngân hàng × mảnh quá lớn
            v = min(u + 1500, ab.ng); Fu = np.zeros((v - u, m), kieu)
            for t, i in enumerate(self.hang): j = (ab.g[i] >= u) & (ab.g[i] < v); Fu[ab.g[i][j] - u, vt(t)] = X[t][j]
            c = ab.cnt[u:v, None]
            if ab.K: RX[:ab.K] -= ab._BD[u:v].T @ (Fu / c)
            Fu /= np.sqrt(c).astype(kieu); K -= Fu.T @ Fu
        R = (ab._can @ RX).astype(kieu); K -= R.T @ R; self._K = K.reshape(T * S, k, T * S, k).transpose(0, 2, 1, 3).reshape(T * S, T * S, k * k); self._X = X

    def _Xy(self, y): T, S, k = len(self.years), len(self.nguon), len(self.cols); return np.stack([x.T @ y[i] for x, i in zip(self._X, self.hang)]).reshape(T, S, k, -1)

    def XX(self, P, dai=1):
        """X'MX của từng cách xếp: số cách × k × k. dai: độ dài khối; khối dài thì gộp mảnh trước cho nhanh, kết quả như nhau."""
        self._manh(); T, S, k = len(self.years), len(self.nguon), len(self.cols); a, b = T // dai, S // dai; K = self._K
        if dai > 1:
            i = (((np.arange(a)[:, None, None] * dai + np.arange(dai)) * S) + (np.arange(b)[None, :, None] * dai + np.arange(dai))).reshape(a * b, dai)       # mảnh (khối năm, khối cho) = các cặp năm cùng vị trí trong khối
            K = K[i.ravel()].reshape(a * b, dai, T * S, k * k).sum(1); K = K[:, i.ravel()].reshape(a * b, a * b, dai, k * k).sum(2)
        q = np.asarray(P)[:, ::dai] // dai; r = np.arange(a) * b + q; F_ = K.reshape(-1, k * k); o = np.empty((len(r), k * k)); N = a * b; i, j = np.triu_indices(a, 1)       # K đối xứng: chỉ cộng nửa trên rồi cộng chuyển vị
        for u in range(0, len(r), 100): v = r[u:u + 100]; o[u:u + 100] = F_.take(v * (N + 1), axis=0).sum(1, dtype=float) / 2 + F_.take(v[:, i] * N + v[:, j], axis=0).sum(1, dtype=float)
        o = o.reshape(len(r), k, k); return o + o.transpose(0, 2, 1)

    def do_xep(self, P, dai=1):
        """V·c, độ chính xác và V của từng cách xếp (P: số cách × số năm). Không phụ thuộc kết quả nên dùng lại được cho mọi bộ kết quả giả."""
        V = np.linalg.inv(self.XX(P, dai)); Vc = V @ self.c; return Vc, 1 / (Vc @ self.c), V

    def xep(self, P, y=None, do=None, dai=1):
        """Hệ số chính của mọi cách xếp, cho mọi cột kết quả. y: kết quả đã khử (mặc định là kết quả của mô hình)."""
        Vc, pr, _ = do or self.do_xep(P, dai); B = self._Xy(self.y if y is None else y); T = np.arange(len(self.years)); th = np.empty((len(P), B.shape[3]))
        for a in range(0, len(P), 200): q = P[a:a + 200]; th[a:a + 200] = np.einsum("rk,rkd->rd", Vc[a:a + 200], B[T, q].sum(1))
        return th, pr

    def bo_manh(self): self._K = self._X = None

    def con_lai(self):
        """Biến thiên còn lại của thời tiết thật, theo hệ số chính (1/c'Vc) và theo riêng cột H × FS10 (1/V00), sau khi trừ mọi biến khác trong mô hình."""
        x, V = next(self._tung_lan([IDENT], 1)); return dict(cua_he_so_chinh=1 / float(self.c @ V @ self.c), cua_HxFS10=1 / float(V[0, 0]))

    def du(self, doan=False, du_dai=False):
        """Bản đầy đủ: thời tiết thật; các cách xếp khối ở độ dài của lần chạy (dùng để đọc); tráo từng năm lấy đều từ mọi hoán vị (in cạnh).
        du_dai: thêm các độ dài khối còn lại. doan: thêm mọi đoạn năm liền trong 1981–2024 (chỉ mô tả; trung bình 1981–1994 của hạt giữ nguyên)."""
        T = len(self.years); d = khoi(); P = xep_chinh(T); x0 = self.ab.resid(self.ham_nhiet()(IDENT) * self.cols[0]); th, pr = self.xep(P, np.column_stack([self.y, x0]), dai=d); g, th = th[:, -1], th[:, :-1]; that = self.chay([IDENT])[0][0]
        if np.abs(that - th[0]).max() > 1e-7 * max(1, np.abs(that).max()): sys.exit(f"DỪNG: máy tính nhanh lệch bản tính thẳng: {th[0]} so với {that}.")
        p = {d: p_du(th)}
        for l in (tham_so.DO_DAI_THU if du_dai else [1]):
            if l not in p: Q, du = cach_xep(T, l, TS["R_NAM"]); t = self.xep(Q, dai=l)[0]; p[l] = p_du(t) if du else p_vuot(th[0], t)
        W = windows(self.years, last=tham_so.NAM_CUOI) if doan else []; w = np.array([self.chay([pm])[0][0] for *_, pm in W]) if doan else np.zeros((0, len(self.ys))); self.bo_manh()
        return KQ(self, th, pr, p, w, g, d)


class KQ:
    """Kết quả một mô hình. th: các cách xếp khối ở độ dài d của lần chạy, hàng 0 là thời tiết thật; p: p theo từng độ dài khối; w: các đoạn năm liền."""
    def __init__(self, T, th, pr, p, w, g, d): self.T, self.th, self.pr, self.p, self.w, self.g, self.d = T, th, pr, p, w, g, d

    def dong(self, y, **them):
        T = self.T; j = T.ys.index(y); b0 = float(self.th[0, j]); s = T.s; lo, hi = T.chuan["cat"][y]; k0, k1 = khoang(self.th[:, j], self.g)
        return dict(them, y=y, he_so=b0, ci90_lo=k0, ci90_hi=k1, p_khoi=float(self.p[self.d][j]), p_nam=float(self.p[1][j]), p_doan=float(p_vuot(b0, self.w[:, j])) if len(self.w) else np.nan, **{f"p_khoi_{l}_nam": float(self.p[l][j]) for l in self.p if l not in (1, self.d)}, so_cach_xep=len(self.th), dai_khoi=self.d, so_luot_nam=TS["R_NAM"], so_doan=len(self.w),
                    chenh_25pct_so_voi_0pct=2.5 * b0, n=T.n, so_NH=int(s.idrssd.nunique()), nam=f"{s.year.min()}–{s.year.max()}", cat_duoi=lo, cat_tren=hi, khoa_dong=bam_khoa(T.M, s.index))


class HaiNua:
    """Hai nửa 1995–2009 và 2010–2024, cùng biến nền, cùng những ngân hàng có mặt ở cả hai nửa. Hai hồi quy riêng, cùng mức cắt đuôi, cùng thang, cùng trung bình 1981–1994 của hạt.
    p của mức chênh: ước lượng một bộ hệ số chung cho hai nửa, trừ phần do nhiệt đó khỏi kết quả, rồi xếp lại các khối trên cả 30 năm (sáu khối 5 năm thì 720 cách). Không trừ trước thì phép tráo chỉ kiểm được "cả hai nửa đều bằng 0"."""
    def __init__(self, M, idx, spec, ys=(), chuan=None, y_moi=None, khong_cat=()):
        n = M.B.idrssd.loc[idx]; y = M.B.year.loc[idx]; du = set(n[y < NAM[15]]) & set(n[y >= NAM[15]]); self.idx = idx[n.isin(du).to_numpy()]; self.dau = (M.B.year.loc[self.idx] < NAM[15]).to_numpy()
        if chuan is None or "C_tb" not in chuan and spec == "gon": T = TK(M, self.idx, spec, ys=ys, chuan=chuan, y_moi={k: np.asarray(v)[n.isin(du).to_numpy()] for k, v in (y_moi or {}).items()}, khong_cat=khong_cat); chuan = T.chuan
        self.chuan = chuan; self.T = [TK(M, self.idx[k], spec, ys=ys, chuan=chuan, y_moi={a: np.asarray(b)[n.isin(du).to_numpy()][k] for a, b in (y_moi or {}).items()}, khong_cat=khong_cat, years=a_, nguon=NAM) for k, a_ in ((self.dau, NAM[:15]), (~self.dau, NAM[15:]))]

    def dat(self, G, Y):
        """Thay bản đồ nhiệt và kết quả (n × D, theo thứ tự self.idx, đã cắt đuôi)."""
        for T, k in zip(self.T, (self.dau, ~self.dau)): T.M = voi_nhiet(T.M, G); T.bo_manh(); T.y = T.ab.resid(Y[k])

    def chenh(self, P=None):
        """Trả về: hệ số nửa đầu, hệ số nửa sau, và mức chênh (sau − đầu) của mọi cách xếp sau khi trừ tác động chung. Hàng 0 là cách thật, bằng đúng hiệu hai hệ số."""
        P = xep_chinh(30) if P is None else P; Q = [P[:, :15], P[:, 15:]]; k = np.arange(15); d = khoi() if 15 % khoi() == 0 else 1; X1, Xy = [], []        # khối 2 và 6 năm vắt qua ranh giới hai nửa, nên không gộp mảnh theo khối; kết quả như nhau
        for T, q in zip(self.T, Q): X1.append(T.XX(q[:1])[0]); Xy.append(T._Xy(T.y)[k, q[0]].sum(0))
        b = np.linalg.solve(X1[0] + X1[1], Xy[0] + Xy[1]); th, g = [], []
        for T, q, x, v in zip(self.T, Q, X1, Xy): th.append(T.c @ np.linalg.solve(x, v)); h = T.ham_nhiet()(IDENT); r = T.y - T.ab.resid(np.column_stack([h * c for c in T.cols])) @ b; g.append(T.xep(q, y=r, dai=d)[0])
        return th[0], th[1], g[1] - g[0]


# ------------------------------------------------------------------ cách đọc phép 2, 4, 7, 8 (khoá trước, chép từ DAC_TA.md)
KHONG_IN_P = "không in p và khoảng vì phép kiểm này báo nhầm ra ngoài 2,5–7,5% trên số giả"


def can_than(d, ta):
    """Không độ dài khối nào đạt mốc báo nhầm thì phép kiểm chưa đủ tin cậy: câu đọc nào dựa vào p hay vào khoảng để khẳng định điều gì đều đổi thành không kết luận, chỉ mô tả."""
    return d if quyet()["dat"] is not False else f"KHÔNG KẾT LUẬN: {ta}"


def doc(r, c):
    """r: một dòng kết quả; c: ước lượng gốc của chính lần chạy này (cột tương ứng của mô hình chính).
    Khoảng là khoảng 90% dựng từ chính các cách xếp khối (hàm khoang): khoảng chứa 0 đúng khi p khối > 0,10."""
    lo, hi, b = r["ci90_lo"], r["ci90_hi"], r["he_so"]; k0, kc = lo <= 0 <= hi, lo <= c <= hi
    if k0 and kc: d = "chưa đủ dữ liệu để nói"
    elif k0 and b * c < 0 and abs(b) >= abs(c): d = "CHỨA 0, không chứa số gốc: con số đã sang phía bên kia số 0"
    elif k0: d = "MẤT: con số dịch hẳn về gần 0" if abs(b) < abs(b - c) else "chưa xác định được dấu, và khác số gốc"
    elif kc: d = "CÒN: khoảng không chứa 0 và còn chứa số gốc"
    elif b * c < 0: d = "ĐỔI DẤU"
    else: d = f"CÒN CÙNG DẤU nhưng {'nhỏ' if abs(b) < abs(c) else 'lớn'} hơn, khoảng không chứa số gốc"
    if not (k0 and kc): d = can_than(d, f"khoảng {'chứa' if k0 else 'không chứa'} 0, {'chứa' if kc else 'không chứa'} số gốc")
    return dict(so_goc=c, dich=b - c, ti_le_con_lai=b / c if c else np.nan, chua_0=bool(k0), chua_so_goc=bool(kc), doc=d)


def o(r):
    if pd.isna(r["p_khoi"]): return f"{r['he_so']:+.3f}, {KHONG_IN_P}, n {r['n']}"
    return f"{r['he_so']:+.3f} [{r['ci90_lo']:+.3f}; {r['ci90_hi']:+.3f}], p khối {r['p_khoi']:.3f}, tráo năm {r['p_nam']:.3f}, n {r['n']}"
