"""Bước 0 — kiểm thư viện, tệp đầu vào, tên cột; ghi dấu vân tay của lần chạy (mã băm của code và của từng tệp đầu vào). Không ước lượng gì.
Gọi lại khi lần chạy đang dở thì chỉ kiểm code, tham số, tệp đầu vào còn đúng như lúc bắt đầu, rồi cho chạy tiếp."""
import sys, importlib
for m in ("numpy", "pandas", "scipy", "pyarrow"):
    try: importlib.import_module(m)
    except ImportError: sys.exit(f"DỪNG: thiếu thư viện {m}. Cài bằng: python3 -m pip install {m}")
from chung import *
import pyarrow.parquet as pq


def main():
    if FL.exists(): L = kiem_lan_chay(); print(f"Lần chạy {L['ma']} (bắt đầu {L['bat_dau']}): code, tham số, tệp đầu vào còn nguyên, R18_RA và R12_RA vẫn trỏ tới đúng các tệp đó. Chạy tiếp."); [print(f"  [bỏ qua] {n} xuất hiện sau khi lần chạy đã bắt đầu: lần chạy này không dùng. Muốn dùng thì đổi tên {OUT} rồi chạy lại từ đầu.") for n, p in TUY_CHON.items() if p.exists() and n not in L["dau_vao"]]; return
    con = [f.name for f in OUT.iterdir() if f.name not in ("khoa.lock", "chay_log.txt", "RUN_LOG.txt") and not f.name.startswith(".")]
    if con: sys.exit(f"DỪNG: thư mục kết quả {OUT} có tệp lạ mà không có lan_chay.json: {con[:5]}. Đổi tên thư mục đó rồi chạy lại, để không trộn với kết quả cũ.")
    T = tep_vao(); print("Dữ liệu:", "GIẢ" if GIA else "THẬT", "| Đầu vào:", R18, "| Đầu ra:", OUT)
    for n, c in (("bang30.parquet", COT_BANG), ("nen_nua_sau.parquet", COT_NEN), ("nen_tu_2001.parquet", COT_NEN)):
        thieu = [x for x in c if x not in pq.ParquetFile(T[n]).schema_arrow.names]
        if thieu: sys.exit(f"DỪNG: {n} của r18 thiếu cột {thieu}.")
    if not TU_HOC.exists(): print(f"  [chưa có] {TU_HOC}: thước nóng tự học của r12. Phần so với thước đó sẽ ghi “chưa chạy”. Muốn có thì chạy trọn r12 rồi chạy lại r16 từ đầu.")
    x12 = TU_HOC.parent / "xong_r16.json"                                                    # r12 ghi tệp này sau cùng, kèm mã băm của thước tự học
    if TU_HOC.exists() and not x12.exists(): print(f"  [chưa rõ] không thấy {x12}: r12 có thể chưa ghi xong thước tự học. Nếu r12 đang chạy thì dừng ở đây, chờ r12 xong.")
    if TU_HOC.exists() and x12.exists():
        tren_may(x12)
        if json.load(open(x12, encoding="utf-8")).get(TU_HOC.name) != sha(TU_HOC): sys.exit(f"DỪNG: {TU_HOC} không khớp mã băm r12 ghi trong xong_r16.json. r12 đang ghi dở, hoặc tệp đã bị sửa. Chờ r12 xong, hoặc chạy lại r12.")
    don_vi(); D = {n: dict(duong_dan=str(p), dung_luong=p.stat().st_size, sua_luc=int(p.stat().st_mtime), sha256=sha(p)) for n, p in T.items()}; B = bam_code()
    ng = json.load(open(T["NGUON.json"], encoding="utf-8")).get("tep_ra") or {}; lech = [n for n, d in D.items() if n in ng and T[n].parent == R18 and ng[n] != d["sha256"]]
    if lech: sys.exit(f"DỪNG: {lech} không khớp mã băm r18 ghi trong NGUON.json. Kết quả r18 chưa trọn, hoặc đã bị sửa sau khi chạy. Chạy lại  bash chay.sh  của r18.")
    for n, d in D.items(): print(f"  [ok] {n} ({d['dung_luong'] / 1e6:.1f} MB)")
    ma = hashlib.sha256(json.dumps([B, {k: v["sha256"] for k, v in D.items()}, TS, time.time()], sort_keys=True).encode()).hexdigest()[:12]
    ghi_vao(FL, dict(ma=ma, bat_dau=time.strftime("%d/%m/%Y %H:%M:%S"), du_lieu_gia=GIA, tham_so=TS, code=B, dau_vao=D, tuy_chon_khong_co=[n for n in TUY_CHON if n not in D], python=sys.version.split()[0], thu_vien={m: importlib.import_module(m).__version__ for m in ("numpy", "pandas", "scipy", "pyarrow")}))
    log(f"bắt đầu lần chạy {ma}, dữ liệu {'GIẢ' if GIA else 'THẬT'}")


if __name__ == "__main__": main()
