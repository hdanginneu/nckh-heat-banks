"""verify_v5.py — kiểm tra code và dữ liệu đầu vào có đúng bản đã chốt không, TRƯỚC khi chạy RUN_V5_FULL.sh.
  python3 verify_v5.py make     # (chỉ làm một lần, khi đã chốt) ghi MANIFEST_V5.sha256 = vân tay SHA-256 của mọi tệp
  python3 verify_v5.py          # so từng tệp hiện có với MANIFEST_V5.sha256 → in OK / KHÁC / THIẾU / THỪA; mã thoát 0 nếu khớp hết
Phạm vi: (1) code v5 (.py .sh .md .sha256 trong rq3_v5*/, không gồm out/, REPORT.md ghi tay); (2) script chạy (RUN_V5_*.sh, compare_runs.py, verify_v5.py);
(3) code v3 đóng băng theo hashes_frozen_v3.json; (4) dữ liệu đầu vào chính. Tệp dataless trên OneDrive: báo DATALESS, không mở.
Chính MANIFEST_V5.sha256 cũng có một mã kiểm (dòng cuối) — sửa tay bản kê sẽ bị phát hiện."""
import sys, os, stat, hashlib, json
from pathlib import Path
HERE = Path(__file__).resolve().parent; MAN = HERE / "MANIFEST_V5.sha256"
M = Path.home() / "mnt/NCKH - NEU"
DATA = {
    "panel_v3": M / "_claude_pap/rq3_v3/out/panel_v3.parquet",
    "county_panel": M / "_claude_pap/out/county_panel.parquet",
    "bank_scales": M / "_claude_pap/out/bank_scales.json",
    "drought": M / "data_external/usdm/county_year_drought.parquet",
    "heat_county_year": M / "_claude_eda/out/tab/heat_county_year.parquet",
    "footprint_w": M / "_drive_latest/full_obs_2005_25_tmax30/PHASE2/phase2_footprint_weights_lag1.parquet",
    "phase1": M / "_drive_latest/full_obs/phase1/phase1_community_all_observations_2005_2025-2.parquet",
    "ffiec_07_ag": M / "_claude_feasibility/out/07_ffiec_ag_bank_year.parquet",
    "ffiec_12_ri": M / "_claude_feasibility/out/12_ffiec_ri_rce_bank_year.parquet",
    "bea_us": M / "_claude_feasibility/external/bea/extracted/CAINC45_US_1969_2022.csv",
    "e41_cr": HERE / "rq3_e41/out/cr_1994_2004.parquet",
    "e41_panel": HERE / "rq3_e41/out/panel_e41.parquet",
}
CODE_DIRS = ["rq3_v5/repro_v4", "rq3_v5/audit", "rq3_v5_posthoc", "rq3_v5_reframe", "rq3_v5_reframe2", "rq3_v5_reframe3", "rq3_v5_round4"]


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()


def dataless(p): return bool(os.stat(p).st_flags & getattr(stat, "SF_DATALESS", 0))


def targets():
    t = {}
    for d in CODE_DIRS:
        for p in sorted((HERE / d).glob("*")):
            if p.is_file() and p.suffix in (".py", ".sh", ".sha256", ".md") and p.name != "REPORT.md": t[f"code/{d}/{p.name}"] = p
    for n in ("RUN_V5_FULL.sh", "RUN_V5_ALL.sh", "compare_runs.py", "verify_v5.py"): t[f"run/{n}"] = HERE / n
    fz = json.load(open(HERE / "hashes_frozen_v3.json"))
    for k in sorted(fz["files"]):                                                # đường dẫn tính từ _claude_pap/
        t[f"frozen/{k}"] = HERE / k
    t["frozen/hashes_frozen_v3.json"] = HERE / "hashes_frozen_v3.json"
    for k, p in DATA.items(): t[f"data/{k}"] = p
    for d in ("rq3_v5_reframe/rma_download", "rq3_v5_reframe2/rma_download"):
        for p in sorted((HERE / d).glob("*.zip")): t[f"rma/{d.split('/')[0]}/{p.name}"] = p
    return t


def body(lines): return hashlib.sha256("".join(lines).encode()).hexdigest()


if __name__ == "__main__":
    T = targets()
    if len(sys.argv) > 1 and sys.argv[1] == "make":
        if MAN.exists(): sys.exit(f"Đã có {MAN.name} — không ghi đè. Muốn chốt lại: tự đổi tên tệp cũ trước.")
        lines = []
        for k, p in T.items():
            if not p.exists(): print("BỎ (không có):", k); continue
            if dataless(p): sys.exit(f"DỪNG: {k} đang dataless — bật 'Always Keep on This Device' rồi làm lại.")
            lines.append(f"{sha(p)}  {k}\n"); print("ghi", k, flush=True)
        open(MAN, "w").write("".join(lines) + f"{body(lines)}  #MANIFEST_SELF\n"); print(f"\nĐã ghi {MAN} ({len(lines)} tệp).")
        sys.exit(0)
    if not MAN.exists(): sys.exit("Chưa có MANIFEST_V5.sha256 (chạy: python3 verify_v5.py make).")
    raw = open(MAN).read().splitlines(keepends=True); lines = [l for l in raw if not l.rstrip().endswith("#MANIFEST_SELF")]
    selfok = any(l.split()[0] == body(lines) for l in raw if l.rstrip().endswith("#MANIFEST_SELF"))
    want = {l.split("  ", 1)[1].strip(): l.split("  ", 1)[0] for l in lines if l.strip()}
    bad = 0
    fz = json.load(open(HERE / "hashes_frozen_v3.json"))["files"]                # đối chiếu độc lập với khoá đóng băng của nhóm
    lech = [k for k, h in fz.items() if not (HERE / k).exists() or dataless(HERE / k) or sha(HERE / k) != h]
    print(f"Code v3 đóng băng so với hashes_frozen_v3.json: {'OK (' + str(len(fz)) + ' tệp)' if not lech else 'LỆCH: ' + ', '.join(lech)}"); bad += len(lech)
    print(f"Bản kê: {MAN.name} — mã tự kiểm: {'OK' if selfok else 'SAI (bản kê đã bị sửa!)'}"); bad += not selfok
    for k, h in want.items():
        p = T.get(k)
        if p is None or not p.exists(): print(f"THIẾU    {k}"); bad += 1; continue
        if dataless(p): print(f"DATALESS {k}  (bật Always Keep on This Device)"); bad += 1; continue
        ok = sha(p) == h; print(f"{'OK      ' if ok else 'KHÁC    '} {k}", flush=True); bad += not ok
    for k in T:
        if k not in want and T[k].exists(): print(f"THỪA     {k}  (tệp mới, chưa có trong bản kê)"); bad += 1
    print(f"\n{'ĐÚNG BẢN ĐÃ CHỐT — có thể chạy.' if bad == 0 else f'CÓ {bad} MỤC KHÔNG KHỚP — KHÔNG chạy, xem các dòng KHÁC/THIẾU/THỪA ở trên.'}")
    sys.exit(0 if bad == 0 else 1)
