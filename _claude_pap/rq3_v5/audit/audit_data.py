"""audit_data.py — kiểm dữ liệu RQ3 trước đợt nâng cấp v5 (lập 17/12/2026; LÀM SAU, không thuộc kế hoạch đóng băng nào).

Hai pha, chạy riêng:
  meta     CHỈ metadata (os.lstat/os.stat). KHÔNG mở nội dung file nào. So với ảnh chụp docs/migration/ondrive_sizes.tsv (26/11).
  content  CHỈ mở file KHÔNG dataless (kiểm lại cờ ngay trước khi mở). sha256 so với MANIFEST.sha256 và các khoá hash đóng băng;
           kiểm magic bytes 'PAR1' ở đầu và cuối mọi file .parquet; đọc footer parquet (số dòng, số cột).
Không ghi, chép, xoá hay di chuyển file dữ liệu nào. Kết quả ghi vào rq3_v5/audit/out/.
Lý do cẩn thận: CODE_MAP 4.0 (F4-4) — mở file dataless từng làm OneDrive tải về bản sai (07_ffiec_ag_bank_year.parquet)."""
import os, sys, stat, csv, json, hashlib, datetime as dt
from pathlib import Path

DL = stat.SF_DATALESS
REPO = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent / "out"; OUT.mkdir(exist_ok=True)
O = Path.home() / "Library/CloudStorage/OneDrive-NationalEconomicsUniversity/NCKH - NEU"
DI = O / "_handoff_v3/data_inputs"
MNT = Path.home() / "mnt/NCKH - NEU"
SNAP_TSV = REPO / "docs/migration/ondrive_sizes.tsv"
SNAP_T = dt.datetime(2026, 11, 26, 11, 10, 46).timestamp()      # giờ ghi links_before.txt (B0)
TODAY = dt.date.today().strftime("%Y%m%d")

# File không có trong ảnh chụp nhưng cần theo dõi (CODE_MAP 4.0, FILE_STATUS 3b)
EXTRA = [
    ("hong_26_11", O / "_claude_pap/out/bank_panel.parquet", "bản không dùng; hỏng 26/11 (225 byte CSV)"),
    ("hong_26_11", O / "_claude_pap/out/county_panel.parquet", "bản không dùng; hỏng 26/11 (20 byte)"),
    ("hong_26_11", O / "heat_shocks_bank_stability/.git/HEAD", "repo cũ; hỏng 26/11 (chứa mã Python)"),
    ("symlink_cu", DI / "_claude_eda/out/tab/ppt_county_year.parquet", "symlink cũ bị OneDrive đổi thành file 129 byte"),
    ("can_cho_code", MNT / "_claude_pap/rq3_v3/out/panel_v3.parquet", "qua ~/mnt (đường dẫn guard_real dùng)"),
    ("can_cho_code", MNT / "data_external/usdm/county_year_drought.parquet", "qua ~/mnt (đường dẫn guard_real dùng)"),
    ("can_cho_code", MNT / "_claude_feasibility/out/07_ffiec_ag_bank_year.parquet", "qua ~/mnt: build_v3.lookup, run_p2"),
    ("can_cho_code", MNT / "_claude_feasibility/out/02_bank_exposure_group.parquet", "qua ~/mnt: farmshare_pre (run_rob, checks_d, 11_build)"),
    ("can_cho_code", MNT / "_claude_feasibility/out/12_ffiec_ri_rce_bank_year.parquet", "qua ~/mnt: khoá hash p2"),
    ("can_cho_code", MNT / "_claude_feasibility/12_ffiec_ri_rce_extract.py", "qua ~/mnt: khoá hash p2 (FILE_STATUS 3b: thiếu)"),
    ("can_cho_code", MNT / "_drive_latest/full_obs_2005_25_tmax30/PHASE2/phase2_sod_bank_year.parquet", "qua ~/mnt: hạt trụ sở (11_build, E41)"),
    ("can_cho_code", MNT / "_drive_latest/full_obs_2005_25_tmax30/PHASE2/phase2_footprint_weights_lag1.parquet", "qua ~/mnt: trọng số W (hoán vị)"),
    ("can_cho_code", MNT / "_claude_eda/out/tab/heat_county_year.parquet", "qua ~/mnt: G (hoán vị)"),
    ("can_cho_code", REPO / "_claude_pap/out/bank_panel.parquet", "repo symlink -> data_inputs"),
    ("can_cho_code", REPO / "_claude_pap/out/county_panel.parquet", "repo symlink -> data_inputs (RQ-0, rq3_ins)"),
    ("can_cho_code", REPO / "_claude_pap/rq3_explore/bank_coverage_pre.parquet", "repo symlink -> data_inputs (_v2_build)"),
]


def meta(p):
    """Chỉ stat. Trả dict (không mở file)."""
    p = Path(p); r = dict(path=str(p), exists=os.path.lexists(p), is_link=False, target_exists=False)
    if not r["exists"]: return r
    l = os.lstat(p); r["is_link"] = stat.S_ISLNK(l.st_mode)
    try:
        s = os.stat(p)                      # theo symlink; vẫn chỉ là metadata
    except FileNotFoundError:
        return r                             # symlink gãy
    r.update(target_exists=True, real=os.path.realpath(p), bytes=s.st_size, dataless=int(bool(s.st_flags & DL)),
             mtime=dt.datetime.fromtimestamp(s.st_mtime).isoformat(timespec="seconds"),
             ctime=dt.datetime.fromtimestamp(s.st_ctime).isoformat(timespec="seconds"),
             ctime_after_snap=int(s.st_ctime > SNAP_T), is_dir=int(stat.S_ISDIR(s.st_mode)))
    return r


def cmd_meta():
    rows = []
    with open(SNAP_TSV, encoding="utf-8") as f:
        for x in csv.DictReader(f, delimiter="\t"):
            r = meta(x["nguon"]); r.update(nhom=x["buoc"], snap_bytes=int(x["bytes"]), snap_dataless=int(x["dataless"]), ghi_chu=x["ghi_chu"])
            rows.append(r)
    for nhom, p, note in EXTRA:
        r = meta(p); r.update(nhom=nhom, snap_bytes="", snap_dataless="", ghi_chu=note); rows.append(r)
    for r in rows:
        ch = []
        if not r["exists"]: ch.append("MAT")
        elif not r["target_exists"]: ch.append("SYMLINK_GAY")
        else:
            if r["snap_bytes"] != "" and r["bytes"] != r["snap_bytes"]: ch.append(f"DOI_CO:{r['snap_bytes']}->{r['bytes']}")
            if r["snap_dataless"] != "" and r["dataless"] != r["snap_dataless"]: ch.append(f"DOI_DATALESS:{r['snap_dataless']}->{r['dataless']}")
            if r["ctime_after_snap"]: ch.append("CTIME_SAU_26_11")
        r["thay_doi"] = ";".join(ch)
    cols = ["nhom", "path", "exists", "is_link", "target_exists", "real", "is_dir", "snap_bytes", "bytes", "snap_dataless", "dataless",
            "mtime", "ctime", "ctime_after_snap", "thay_doi", "ghi_chu"]
    fn = OUT / f"meta_{TODAY}.tsv"
    with open(fn, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, cols, delimiter="\t", extrasaction="ignore"); w.writeheader(); [w.writerow(r) for r in rows]
    # đếm dataless theo thư mục (như CODE_MAP 4.0): chỉ lstat
    dirs = {}
    for d in ("_claude_feasibility/out", "_drive_latest", "_claude_pap/out", "_claude_feasibility"):
        n = nd = 0
        for root, _, files in os.walk(O / d):
            for fn_ in files:
                s = os.lstat(os.path.join(root, fn_))
                if stat.S_ISREG(s.st_mode): n += 1; nd += bool(s.st_flags & DL)
        dirs[d] = dict(files=n, dataless=nd)
    summ = {}
    for r in rows:
        g = summ.setdefault(r["nhom"], dict(n=0, mat=0, symlink_gay=0, dataless_now=0, doi_co=0, doi_dataless=0, ctime_sau=0))
        g["n"] += 1; g["mat"] += not r["exists"]; g["symlink_gay"] += r["exists"] and not r["target_exists"]
        g["dataless_now"] += r.get("dataless", 0) or 0; g["doi_co"] += "DOI_CO" in r["thay_doi"]
        g["doi_dataless"] += "DOI_DATALESS" in r["thay_doi"]; g["ctime_sau"] += "CTIME_SAU" in r["thay_doi"]
    json.dump(dict(chay_luc=dt.datetime.now().isoformat(timespec="seconds"), theo_nhom=summ, dataless_theo_thu_muc=dirs),
              open(OUT / f"meta_{TODAY}_summary.json", "w"), indent=1, ensure_ascii=False)
    print(json.dumps(summ, indent=1, ensure_ascii=False)); print(json.dumps(dirs, ensure_ascii=False))
    print("ghi:", fn)


# ------------------------------ pha content: chỉ file không dataless ------------------------------
class Dataless(Exception): pass


def safe_read_head_tail(p, k=4):
    if os.stat(p).st_flags & DL: raise Dataless(p)
    with open(p, "rb") as f:
        head = f.read(k); f.seek(0, 2); n = f.tell(); f.seek(max(0, n - k)); tail = f.read(k)
    return head, tail, n


def safe_sha256(p):
    if os.stat(p).st_flags & DL: raise Dataless(p)
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()


def expected_hashes():
    """(đường dẫn tuyệt đối, hash kỳ vọng, nguồn khoá)."""
    E = []
    for line in open(DI / "MANIFEST.sha256", encoding="utf-8"):
        h, p = line.split(maxsplit=1); E.append((MNT / p.strip().lstrip("./"), h, "MANIFEST.sha256"))
    v3 = json.load(open(REPO / "_claude_pap/hashes_frozen_v3.json"))
    for k, h in v3["data"].items(): E.append((MNT / k, h, "hashes_frozen_v3.json:data"))
    for f, base in (("rq3_p2/hashes_frozen_p2.json", MNT), ("rq3_p3/hashes_frozen_p3.json", MNT)):
        d = json.load(open(REPO / "_claude_pap" / f)); d = d.get("files", d)
        for k, h in d.items():
            if k.startswith("ROOT:"):
                rel = k[len("ROOT:/"):]
                E.append((base / rel, h, f))
                if rel.startswith("_claude_feasibility/"): E.append((O / rel, h, f + " (bản OneDrive chính)"))
    return E


def cmd_content():
    rows = []
    for p, h, src in expected_hashes():
        r = dict(kiem="sha256", path=str(p), khoa=src, ky_vong=h[:12])
        if not os.path.lexists(p) or not os.path.exists(p): r["ket_qua"] = "THIEU"
        else:
            try: got = safe_sha256(p); r.update(thuc_te=got[:12], ket_qua="KHOP" if got == h else "SAI_HASH")
            except Dataless: r["ket_qua"] = "DATALESS_KHONG_MO"
        rows.append(r)
    # magic bytes + footer cho mọi .parquet đã liệt kê ở pha meta
    mt = OUT / f"meta_{TODAY}.tsv"
    seen = set()
    for x in csv.DictReader(open(mt, encoding="utf-8"), delimiter="\t"):
        p = x["path"]
        if not p.endswith(".parquet") or x["target_exists"] != "True" or x["real"] in seen: continue
        seen.add(x["real"])
        r = dict(kiem="parquet", path=p, khoa=x["nhom"])
        try:
            head, tail, n = safe_read_head_tail(p); ok = head == b"PAR1" and tail == b"PAR1"
            r.update(bytes=n, ket_qua="PARQUET_OK" if ok else "KHONG_PHAI_PARQUET", dau=head.hex())
            if ok:
                import pyarrow.parquet as pq
                md = pq.ParquetFile(p).metadata; r.update(so_dong=md.num_rows, so_cot=md.num_columns)
            else:
                with open(p, "rb") as f: r["noi_dung_dau"] = f.read(80).decode("utf-8", "replace").replace("\n", "\\n").replace("\t", " ")
        except Dataless: r["ket_qua"] = "DATALESS_KHONG_MO"
        rows.append(r)
    cols = ["kiem", "ket_qua", "path", "khoa", "ky_vong", "thuc_te", "bytes", "so_dong", "so_cot", "dau", "noi_dung_dau"]
    fn = OUT / f"content_{TODAY}.tsv"
    with open(fn, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, cols, delimiter="\t", extrasaction="ignore"); w.writeheader(); [w.writerow(r) for r in rows]
    from collections import Counter
    print(Counter((r["kiem"], r["ket_qua"]) for r in rows))
    for r in rows:
        if r["ket_qua"] not in ("KHOP", "PARQUET_OK"): print(r["kiem"], r["ket_qua"], r["path"].replace(str(Path.home()), "~"), r.get("noi_dung_dau", "")[:60])
    print("ghi:", fn)


if __name__ == "__main__":
    {"meta": cmd_meta, "content": cmd_content}[sys.argv[1]]()
