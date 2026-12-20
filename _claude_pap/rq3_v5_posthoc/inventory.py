"""inventory.py — bước 0 (POST HOC, 17/12/2026): hash + cờ dataless của 4 đầu vào; danh sách cột panel_v3 và Call Report phase1.
Chỉ đọc; mở file chỉ khi KHÔNG dataless; đọc schema parquet (không đọc dữ liệu) cho danh sách cột. Ghi out/inventory_hashes.tsv,
out/columns_panel_v3.txt, out/columns_phase1.txt."""
import os, stat, json, hashlib, time
from pathlib import Path
import pyarrow.parquet as pq

HERE = Path(__file__).resolve().parent; OUT = HERE / "out"; REPO = HERE.parents[1]
MNT = Path.home() / "mnt/NCKH - NEU"
F = {"panel_v3": MNT / "_claude_pap/rq3_v3/out/panel_v3.parquet",
     "county_panel": MNT / "_claude_pap/out/county_panel.parquet",
     "footprint_weights_lag1": MNT / "_drive_latest/full_obs_2005_25_tmax30/PHASE2/phase2_footprint_weights_lag1.parquet",
     "heat_county_year": MNT / "_claude_eda/out/tab/heat_county_year.parquet"}
PHASE1 = MNT / "_drive_latest/full_obs/phase1/phase1_community_all_observations_2005_2025-2.parquet"
frozen = json.load(open(REPO / "_claude_pap/hashes_frozen_v3.json"))
MAN = {}
_MF = Path.home() / "Library/CloudStorage/OneDrive-NationalEconomicsUniversity/NCKH - NEU/_handoff_v3/data_inputs/MANIFEST.sha256"
assert not (os.stat(_MF).st_flags & stat.SF_DATALESS)
for line in open(_MF, encoding="utf-8"):
    h, p = line.split(maxsplit=1); MAN[os.path.basename(p.strip())] = h


def ref_hash(name, p):
    for k, v in (frozen["data"] | frozen["files"]).items():
        if os.path.basename(k) == p.name: return v, "hashes_frozen_v3.json"
    if p.name in MAN: return MAN[p.name], "_handoff_v3/data_inputs/MANIFEST.sha256"
    return None, None


rows = ["ten\tduong_dan_that\tdataless\tbytes\tmtime\tsha256\tsha256_tham_chieu\tnguon_tham_chieu\tkhop\tso_dong\tso_cot"]
for name, p in list(F.items()) + [("phase1_callreport", PHASE1)]:
    rp = Path(os.path.realpath(p)); st = os.stat(rp); dl = bool(st.st_flags & stat.SF_DATALESS)
    if dl:
        rows.append(f"{name}\t{rp}\tDATALESS\t{st.st_size}\t{time.strftime('%F %T', time.localtime(st.st_mtime))}\t(không mở)\t\t\t\t\t"); continue
    h = hashlib.sha256(); f = open(rp, "rb")
    for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    hx = h.hexdigest(); r, src = ref_hash(name, Path(p)); md = pq.read_metadata(rp)
    rows.append(f"{name}\t{rp}\tlocal\t{st.st_size}\t{time.strftime('%F %T', time.localtime(st.st_mtime))}\t{hx}\t{r or ''}\t{src or 'không có'}\t"
                f"{'' if r is None else ('KHỚP' if r == hx else 'LỆCH')}\t{md.num_rows}\t{md.num_columns}")
open(OUT / "inventory_hashes.tsv", "w").write("\n".join(rows) + "\n"); print("\n".join(rows))
for nm, p in (("panel_v3", F["panel_v3"]), ("phase1", PHASE1)):
    s = pq.read_schema(p)
    open(OUT / f"columns_{nm}.txt", "w").write("\n".join(f"{f.name}\t{f.type}" for f in s) + "\n")
    print(nm, len(s.names))
