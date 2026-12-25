"""buoc.py — dấu của từng bước trong chay.sh. Hai việc: đứt thì gõ lại lệnh là chạy tiếp; và báo cáo không bao giờ trộn số của lần chạy này với tệp kết quả cũ.

  python3 -B buoc.py xong BƯỚC          mã 0 nếu bước đã xong với đúng code, đúng bảng vào, và tệp ra còn nguyên; mã 1 nếu chưa
  python3 -B buoc.py ghi BƯỚC [giây]    kiểm tệp ra rồi ghi dấu vào <kết quả>/dau/BƯỚC.json
  python3 -B buoc.py bai                bài nào đã có đủ bảng trung gian: VW, JIO hoặc VW,JIO (cho gia_bang.py dich)
  python3 -B buoc.py ma                 mã băm của các tệp code mà phần mô phỏng dùng (để đặt tên thư mục nháp)
  python3 -B buoc.py bam_vao vw|jio|het lập <kết quả>/MA_BAM_TEP_VAO.csv: mã băm, dung lượng, ngày sửa của từng tệp đầu vào

Bước 0 đến 3 có dấu riêng ở tam/dau (chung.py, người A). Dấu ở đây của bước 4 đến 7 chứa mã băm của các bảng đó, nên bảng đổi thì dấu hết hiệu lực."""
import hashlib, json, os, sys, time
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
from duong_dan import duong_dan, tren_may

CODE = Path(__file__).resolve().parent; GOC = ("loi.py", "duong_dan.py", "fa_core.py"); DL = ("chung.py", "duong_dan.py", "0_kiem_tep.py", "1_ngan_hang.py", "2_nhiet.py", "3_trong_so.py", "gia_tep.py", "thu_du_lieu.py")
HC = ("loi.py", "duong_dan.py", "fa_core.py", "gia_bang.py", "4_dung_VW.py", "5_dung_JIO.py", "7_duong_di.py", "7a_hieu_chuan.py"); BANG_VW, BANG_JIO = ("vw_nam", "vi_mo", "cpi_nam", "nhiet_prism"), ("jio_nam", "nhiet_nam", "trong_so", "mot_hat")
BUOC = {                                                                       # code: tệp code quyết định kết quả; bang: bảng vào; bai: phần của dich_gia.json; can: kết quả của bước trước; moi: biến môi trường; ra: tệp ra của riêng bước; dong: tệp csv chung, chỉ lấy dòng của một bài
    "tu_kiem": dict(code=sorted({*DL, *HC, "6_trao_nam.py", "thu_uoc_luong.py"}), ra=("tu_kiem_du_lieu.csv", "tu_kiem_uoc_luong.csv")),
    "7a": dict(code=HC, moi=("R15_HC_CO", "R15_HC_BO"), ra=tuple(f"hieu_chuan/{t}" for t in ("D_hieu_chuan.json", "bao_nham.csv", "cong_suat.csv", "do_phu.csv", "nhay.csv"))),
    "4": dict(code=(*GOC, "4_dung_VW.py"), bang=BANG_VW, bai="VW", can=("hc",), ra=("bang_mau_VW.csv", "muc_VW.json"), dong=(("CACH_HIEU.csv", "VW"), ("he_so.csv", "VW"), ("muc_tai_lap.csv", "VW"))),
    "5": dict(code=(*GOC, "5_dung_JIO.py"), bang=BANG_JIO, bai="JIO", can=("hc",), ra=("bang_mau_JIO.csv", "muc_JIO.json"), dong=(("CACH_HIEU.csv", "JIO"), ("he_so.csv", "JIO"), ("muc_tai_lap.csv", "JIO"))),
    "6_vw": dict(code=(*GOC, "4_dung_VW.py", "5_dung_JIO.py", "6_trao_nam.py"), bang=BANG_VW, can=("hc", "VW"), moi=("R15_R",), ra=("trao_nam_VW.npz",), dong=(("trao_nam.csv", "VW"),)),
    "6_jio": dict(code=(*GOC, "4_dung_VW.py", "5_dung_JIO.py", "6_trao_nam.py"), bang=BANG_JIO, can=("hc", "JIO"), moi=("R15_R",), ra=("trao_nam_JIO.npz",), dong=(("trao_nam.csv", "JIO"),)),
    "7": dict(code=(*GOC, "4_dung_VW.py", "5_dung_JIO.py", "7_duong_di.py"), bang=(*BANG_VW, *BANG_JIO), can=("hc", "VW", "JIO"), moi=("R15_R",), ra=("duong_di.csv", "duong_di_phu_luc.csv", "duong_di.json", "ct_loai.csv")),
    "mo_phong": dict(code=(*HC, "thu_uoc_luong.py"), moi=("R15_MP_BO",), ra=("mo_phong_buoc6.csv",))}


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for k in iter(lambda: f.read(1 << 22), b""): h.update(k)
    return h.hexdigest()


def doc_json(p): return json.loads(Path(p).read_text(encoding="utf-8")) if Path(p).exists() else None


def ma_dong(p, bai):
    """Mã băm của các dòng thuộc một bài trong tệp csv dùng chung. Cột trống hết và thứ tự cột không tính, vì bài kia có thể thêm cột."""
    if not Path(p).exists(): return "thiếu"
    d = pd.read_csv(p, dtype=str, keep_default_na=False); d = d[d.bai == bai]; d = d[sorted(c for c in d if (d[c] != "").any())]; return hashlib.sha256(d.to_csv(index=False).encode()).hexdigest() if len(d) else "không có dòng nào"


def dau_vao(ten):
    """Mọi thứ quyết định kết quả của một bước, để so lại lần sau. Thiếu thứ gì thì ghi "thiếu", nên không bao giờ trùng với một lần đã xong."""
    b, d = BUOC[ten], duong_dan(); o = {f"code/{c}": sha(CODE / c) for c in b["code"]}; o["loai"] = "GIẢ" if d["GIA"] else "THẬT"
    for t in b.get("bang", ()): p = d["TAM"] / f"{t}.parquet"; o[f"bang/{t}"] = sha(p) if p.exists() else "thiếu"
    if d["GIA"] and b.get("bai"): o["dich"] = hashlib.sha256(json.dumps((doc_json(d["TAM"] / "dich_gia.json") or {}).get(b["bai"], "thiếu"), sort_keys=True).encode()).hexdigest()
    for k in b.get("can", ()):
        if k == "hc": p = d["RA"] / "hieu_chuan/D_hieu_chuan.json"; o["hieu_chuan"] = sha(p) if p.exists() else "chưa có"
        else: c = (doc_json(d["RA"] / f"CHON_{k}.json") or [{}])[-1]; o[f"chon/{k}"] = json.dumps([c.get(x) for x in ("stt", "cach", "van_tay", "ma_bang", "giay")], sort_keys=True); p = d["RA"] / f"muc_{k}.json"; o[f"muc/{k}"] = sha(p) if p.exists() else "chưa có"
    for m in b.get("moi", ()): o[f"moi/{m}"] = os.environ.get(m, "")
    return o


def dau_ra(ten): b, r = BUOC[ten], duong_dan()["RA"]; return {t: sha(r / t) if (r / t).exists() else "thiếu" for t in b["ra"]} | {f"{t}|{k}": ma_dong(r / t, k) for t, k in b.get("dong", ())}


def kiem(ten):
    """Dấu của bước nếu còn hiệu lực, không thì None. 8_bao_cao.py chỉ in kết quả của những bước mà hàm này nhận."""
    j = doc_json(duong_dan()["RA"] / "dau" / f"{ten}.json"); return j if j and j["vao"] == dau_vao(ten) and j["ra"] == dau_ra(ten) else None


def ghi(ten, giay=0.0):
    r = dau_ra(ten); xau = [t for t, h in r.items() if h in ("thiếu", "không có dòng nào")]
    if xau: sys.exit(f"DỪNG: bước {ten} chạy xong nhưng thiếu kết quả: {', '.join(xau)}.")
    if ten == "mo_phong":                                                      # bước này được phép có dòng KHÔNG ĐẠT; chỉ đòi chạy trọn
        d = pd.read_csv(duong_dan()["RA"] / "mo_phong_buoc6.csv"); x = d[d.phep_thu.str.startswith(("Nhóm phép thử", "Mô phỏng chạy hết"))]
        if len(x) or len(d) < 40: sys.exit(f"DỪNG: mô phỏng chưa chạy trọn ({len(d)} dòng). {'; '.join(x.da_ra.astype(str))}")
    p = duong_dan()["RA"] / "dau"; p.mkdir(parents=True, exist_ok=True); q = p / f"{ten}.json.tam"; q.write_text(json.dumps(dict(buoc=ten, luc=time.strftime("%d/%m/%Y %H:%M:%S"), giay=time.time(), chay_giay=float(giay), vao=dau_vao(ten), ra=r), ensure_ascii=False, indent=1), encoding="utf-8"); q.replace(p / f"{ten}.json")


def bam_vao(phan):
    """Mã băm của mọi tệp đầu vào phần này dùng tới. Tệp không đổi dung lượng và giờ sửa thì dùng lại mã đã tính. Có nhật ký lúc tải thì so luôn."""
    d = duong_dan(); f = d["RA"] / "MA_BAM_TEP_VAO.csv"; cu = {(r.tep, r.byte, r.sua): r.sha256 for r in pd.read_csv(f, dtype=str, keep_default_na=False).itertuples()} if f.exists() else {}; bo = ("nass/", "_nhat_ky/") + (("nclimgrid/", "sod/") if phan == "vw" else ()) + (("bls/",) if phan == "jio" else ())
    T = [(str(p.relative_to(d["THO"])), p) for p in sorted(d["THO"].rglob("*")) if p.is_file() and not p.name.startswith(".") and not str(p.relative_to(d["THO"])).startswith(bo)]; T += [(f"[nhóm] {p.name}", p) for p in (d["NHIET_NHOM"], d["TMAX_NGAY"] / "county_daily_tmax_1981_2025.npy", d["TMAX_NGAY"] / "weight_counties.csv")]
    if (d["TAM"] / "trong_so.parquet").exists() and phan != "vw":
        t = pd.read_parquet(d["TAM"] / "trong_so.parquet", columns=["nam", "loc_loai"]); T += [(f"[dự phòng] sod_{y}.parquet", p) for y in sorted(t[t.loc_loai == 0].nam.unique()) for p in [d["SOD_DU_PHONG"] / f"sod_{y}.parquet"] if p.exists()]
    nk = {}
    for x in [d["THO"] / "NHAT_KY_TAI.csv", *sorted((d["THO"] / "_nhat_ky").glob("*.csv"))]:
        if x.exists(): z = pd.read_csv(x, dtype=str, keep_default_na=False); nk |= dict(zip(z.tep, z.sha256)) if {"tep", "sha256"} <= set(z) else {}
    o = []
    for ten, p in T:
        if not p.exists() or tren_may(p): sys.exit(f"DỪNG: không đọc được {p}.")
        s = p.stat(); k = (ten, str(s.st_size), time.strftime("%d/%m/%Y %H:%M:%S", time.localtime(s.st_mtime))); h = cu.get(k) or sha(p); o.append(dict(tep=ten, byte=k[1], sua=k[2], sha256=h, so_voi_nhat_ky_tai="không có trong nhật ký" if not nk.get(ten) else "khớp" if nk[ten] == h else "KHÁC"))
    D = pd.DataFrame(o); q = f.with_suffix(".tam"); D.to_csv(q, index=False); q.replace(f); print(f"Mã băm tệp đầu vào: {len(D):,} tệp, {D.byte.astype(float).sum() / 1e9:.2f} GB", flush=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["xong"]: sys.exit(0 if kiem(a[1]) else 1)
    elif a[:1] == ["ghi"]: ghi(a[1], a[2] if len(a) > 2 else 0)
    elif a[:1] == ["bai"]: t = duong_dan()["TAM"]; print(",".join(b for b, x in (("VW", BANG_VW), ("JIO", BANG_JIO)) if all((t / f"{y}.parquet").exists() for y in x)))
    elif a[:1] == ["ma"]: print(hashlib.sha256("".join(sha(CODE / c) for c in BUOC["mo_phong"]["code"]).encode()).hexdigest()[:12])
    elif a[:1] == ["bam_vao"]: bam_vao(a[1])
    else: sys.exit("DỪNG: dùng buoc.py xong|ghi|bai|ma|bam_vao …")
