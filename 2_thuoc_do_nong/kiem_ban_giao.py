"""Kiểm một thư mục bàn giao. Dùng: python3 kiem_ban_giao.py <thư mục> [--ghi]
--ghi : người làm chạy trước khi gửi, để tạo BAN_GIAO.json (mã băm mọi tệp).
Không có --ghi : kiểm tệp có đủ, mã băm có khớp, bảng có đúng cột. Hỏng một dòng thì trả mã lỗi 1."""
import sys, json, csv, hashlib, re
from pathlib import Path

CAN = {
 "P1": ["PLAN.md","README.md","TU_KIEM.md","PHUONG_PHAP.md","GHI_CHU.md","NHAT_KY_AI.csv","chay.sh"],
 "P5": ["PLAN.md","README.md","TU_KIEM.md","PHUONG_PHAP.md","GHI_CHU.md","NHAT_KY_AI.csv","chay.sh"],
 "P6": ["PLAN.md","README.md","TU_KIEM.md","PHUONG_PHAP.md","GHI_CHU.md","NHAT_KY_AI.csv","chay.sh"],
 "P2": ["doc_goc.csv","PDF_DA_DOC.csv","GHI_CHU.md","NHAT_KY_AI.csv"],
 "P3": ["README.md","TU_KIEM.md","GHI_CHU.md","NHAT_KY_AI.csv","chay.sh","ket_qua/THONG_TIN.json"],
 "P4": ["phieu_cham.csv","GHI_CHU.md"],
}
COT = {
 "doc_goc.csv": "ma,bai,phien_ban,sha256_pdf,trang_pdf,trang_in,vi_tri,cau_hoi,tra_loi,gia_tri,don_vi,sai_so_chuan,cau_goc,trang_thai,nguoi_nhin,ngay,ghi_chu".split(","),
 "PDF_DA_DOC.csv": "bai,phien_ban,ten_tep,sha256_pdf,so_trang,nguon_lay,ngay".split(","),
 "NHAT_KY_AI.csv": "ngay,cong_cu,mo_hinh,viec,nguoi_kiem".split(","),
}
TT = {"nguoi_da_nhin","may_doc_chua_nhin","khong_thay"}
bam = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
def tep(d):
    bo = {"BAN_GIAO.json",".DS_Store"}
    return sorted(p for p in d.rglob("*") if p.is_file() and p.name not in bo and "__pycache__" not in p.parts and "__MACOSX" not in p.parts)
def doc(p):
    raw = p.read_bytes().decode("utf-8-sig")
    r = csv.DictReader(raw.splitlines(keepends=True)); return r.fieldnames or [], list(r)

def main():
    d = Path(sys.argv[1]); loi = []; ok = lambda t, b, m="": (print(("ĐẠT  " if b else "HỎNG ") + t + (": " + m if m and not b else "")), None if b else loi.append(t))
    f = d / "BAN_GIAO.json"
    if "--ghi" in sys.argv:
        cu = json.loads(f.read_text("utf-8")) if f.exists() else {}
        for k, h in (("phieu","Mã phiếu (P1 đến P6): "),("nguoi_lam","Tên người làm: "),("ngay","Ngày (yyyy-mm-dd): "),("con_thieu","Phần còn thiếu, không có thì ghi 'không': ")):
            if not cu.get(k): cu[k] = input(h).strip()
        cu["tep"] = {p.relative_to(d).as_posix(): bam(p) for p in tep(d)}
        f.write_text(json.dumps(cu, ensure_ascii=False, indent=1), "utf-8"); print("Đã ghi", f)
    if not f.exists(): print("HỎNG chưa có BAN_GIAO.json, chạy với --ghi"); return 1
    j = json.loads(f.read_text("utf-8")); ph = j.get("phieu","")
    ok("mã phiếu", ph in CAN, repr(ph)); ok("có tên, ngày, phần còn thiếu", all(j.get(k) for k in ("nguoi_lam","ngay","con_thieu")))
    if ph not in CAN: return 1
    thieu = [t for t in CAN[ph] if not (d / t).is_file()]; ok("đủ tệp bắt buộc", not thieu, ", ".join(thieu))
    co = {p.relative_to(d).as_posix(): bam(p) for p in tep(d)}
    lech = sorted(k for k in set(co) | set(j.get("tep", {})) if co.get(k) != j.get("tep", {}).get(k)); ok("mã băm khớp", not lech, ", ".join(lech[:8]))
    for ten, cot in COT.items():
        p = d / ten
        if ten not in CAN[ph] or not p.is_file(): continue
        try: c, dong = doc(p)
        except UnicodeDecodeError: ok(ten + " là UTF-8", False); continue
        ok(ten + " đúng cột, đúng thứ tự", c == cot, "có " + ",".join(c)); ok(ten + " có dòng", bool(dong))
        if ten == "doc_goc.csv" and c == cot:
            bad = lambda h: [f"dòng {i+2}" for i, r in enumerate(dong) if h(r)]
            pdf = {r["sha256_pdf"] for r in doc(d / "PDF_DA_DOC.csv")[1]} if (d / "PDF_DA_DOC.csv").is_file() else set()
            so = lambda s: s == "" or re.fullmatch(r"-?\d+(\.\d+)?", s)
            thay = lambda r: r["trang_thai"] != "khong_thay"
            for t, h in (("trạng thái hợp lệ", lambda r: r["trang_thai"] not in TT),
                         ("mã câu hỏi dạng A01", lambda r: not re.fullmatch(r"[A-Z]\d\d[a-z]?", r["ma"])),
                         ("số dùng dấu chấm, không dấu phẩy", lambda r: not (so(r["gia_tri"]) and so(r["sai_so_chuan"]))),
                         ("có giá trị thì có đơn vị", lambda r: r["gia_tri"] != "" and not r["don_vi"]),
                         ("dòng tìm thấy có trang và câu gốc", lambda r: thay(r) and not (r["trang_pdf"] and r["cau_goc"])),
                         ("câu gốc không quá 25 từ", lambda r: len(r["cau_goc"].split()) > 25),
                         ("dòng người đã nhìn có tên người", lambda r: r["trang_thai"] == "nguoi_da_nhin" and not r["nguoi_nhin"]),
                         ("mã băm PDF có trong PDF_DA_DOC.csv", lambda r: thay(r) and r["sha256_pdf"] not in pdf)):
                b = bad(h); ok("doc_goc: " + t, not b, ", ".join(b[:6]))
            m = [r["ma"] for r in dong]; ok("doc_goc: không trùng mã", len(m) == len(set(m)))
            print("   đếm:", {t: sum(r["trang_thai"] == t for r in dong) for t in sorted(TT)})
    print("\nKẾT LUẬN:", "ĐẠT, gửi được" if not loi else f"HỎNG {len(loi)} dòng, sửa rồi chạy lại"); return int(bool(loi))
sys.exit(main())
