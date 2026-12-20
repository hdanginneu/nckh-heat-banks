"""M07 (LÀM SAU, 20/12/2026): các outcome nợ xấu NN được mở khoá sau khi khôi phục 07_ffiec_ag_bank_year.parquet (bản 2.0 trên OneDrive,
936.780 byte, SHA-256 3c180ab2…6112d9bf7c). Thiết kế v4, LP h = 0..6 và lead h = −3..−1 (thay đổi một năm trong năm t−k), R = 1000.
Đơn vị: điểm % (100 × thay đổi số dư / mẫu số năm t−1). Dư nợ NN = đất NN + SX NN (phase1, nghìn USD).
  NPLAG  = Δ (≥ 90 ngày + ngừng dồn tích) NN (đất + SX) / dư nợ NN t−1
  NPLSX  = Δ (≥ 90 ngày + ngừng dồn tích) vay SX NN / dư nợ SX NN t−1                 (P2 của Bảng 6.1)
  PD30AG = Δ quá hạn 30–89 ngày NN (đất + SX) / dư nợ NN t−1                           (tách riêng khỏi PDNAag của panel_v3)
  NPLNON = Δ (NPL toàn NH − NPL NN) / (dư nợ toàn NH − dư nợ NN) t−1                   (nợ xấu phi NN)
TDR NN: VẪN CHẶN (tệp 07 không có cột TDR).
Lệnh: check | list | run <job>... | report
  check: so PDNAag dựng lại từ 07 với PDNAag_h0 của panel_v3 (phải khớp gần tuyệt đối thì mới tin tệp 07); ghi out/M07/M07_check.json."""
import sys, json
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / "rq3_v5_reframe3"))
import rf3; rf3.OUT = HERE / "out"; rf3.rf2.OUT = HERE / "out"
from rf3 import panel, run_job, summ, PHASE1, PANEL, MNT, assert_local
F07 = MNT / "_claude_feasibility/out/07_ffiec_ag_bank_year.parquet"
OUT = HERE / "out"; (OUT / "M07").mkdir(parents=True, exist_ok=True)
Y = ["NPLAG", "NPLSX", "PD30AG", "NPLNON"]
JOBS = [f"{y}_m{k}" for y in Y for k in (3, 2, 1)] + [f"{y}_h{h}" for y in Y for h in range(7)]


def levels():
    assert_local(PHASE1, F07)
    if open(F07, "rb").read(4) != b"PAR1": sys.exit("DỪNG: 07_ffiec_ag_bank_year.parquet không phải parquet (chưa khôi phục?)")
    a = pd.read_parquet(F07); a["idrssd"] = pd.to_numeric(a.idrssd).astype("int64").astype(str)
    a = a.drop_duplicates(["idrssd", "year"]).set_index(["idrssd", "year"])
    p = pd.read_parquet(PHASE1, columns=["idrssd", "year", "total_loans_kusd", "npl_amount_kusd", "farmland_loans_kusd", "ag_production_loans_kusd"])
    p["idrssd"] = p.idrssd.astype(str); p = p.drop_duplicates(["idrssd", "year"]).set_index(["idrssd", "year"])
    L = p.join(a, how="left").sort_index()
    L["AGL"] = L.farmland_loans_kusd.fillna(0) + L.ag_production_loans_kusd.fillna(0)
    L["AGL"] = L.AGL.where(L.farmland_loans_kusd.notna() | L.ag_production_loans_kusd.notna())
    L["NPLag"] = L.farm_pd90 + L.farm_nonaccrual + L.farmland_pd90 + L.farmland_nonaccrual
    L["NPLsx"] = L.farm_pd90 + L.farm_nonaccrual
    L["PD30ag"] = L.farm_pd30_89 + L.farmland_pd30_89
    L["PDNAag"] = L.PD30ag + L.farm_nonaccrual + L.farmland_nonaccrual
    L["NPLnon"] = L.npl_amount_kusd - L.NPLag; L["TLnon"] = L.total_loans_kusd - L.AGL
    return L


def build():
    B = panel(); L = levels(); ids, yr = B.idrssd.astype(str).to_numpy(), B.year.to_numpy()
    at = lambda k: L.reindex(pd.MultiIndex.from_arrays([ids, yr + k])).reset_index(drop=True)
    pos = lambda x: x.where(x > 0)
    a = {k: at(k) for k in range(-4, 7)}; Bx = B.copy()
    def put(tag, x, b0):
        AG0, SX0, NON0 = pos(b0.AGL), pos(b0.ag_production_loans_kusd), pos(b0.TLnon)
        Bx[f"NPLAG_{tag}"] = (100 * (x.NPLag - b0.NPLag) / AG0).to_numpy()
        Bx[f"NPLSX_{tag}"] = (100 * (x.NPLsx - b0.NPLsx) / SX0).to_numpy()
        Bx[f"PD30AG_{tag}"] = (100 * (x.PD30ag - b0.PD30ag) / AG0).to_numpy()
        Bx[f"NPLNON_{tag}"] = (100 * (x.NPLnon - b0.NPLnon) / NON0).to_numpy()
    for h in range(7): put(f"h{h}", a[h], a[-1])
    for k in (1, 2, 3): put(f"m{k}", a[-k], a[-k - 1])
    return Bx


def check():
    B = panel(); L = levels(); ids, yr = B.idrssd.astype(str).to_numpy(), B.year.to_numpy()
    x = L.reindex(pd.MultiIndex.from_arrays([ids, yr])).reset_index(drop=True); b0 = L.reindex(pd.MultiIndex.from_arrays([ids, yr - 1])).reset_index(drop=True)
    mine = (100 * (x.PDNAag - b0.PDNAag) / b0.AGL.where(b0.AGL > 0)).to_numpy()
    ref = pd.read_parquet(PANEL, columns=["year", "PDNAag_h0"]).PDNAag_h0.to_numpy()
    ok = ~np.isnan(mine) & ~np.isnan(ref)
    r = dict(n_ca_hai=int(ok.sum()), n_panel=int((~np.isnan(ref)).sum()), n_moi=int((~np.isnan(mine)).sum()),
             tuong_quan=float(np.corrcoef(mine[ok], ref[ok])[0, 1]), max_chenh=float(np.nanmax(np.abs(mine[ok] - ref[ok]))),
             ty_le_khop_1e6=float(np.mean(np.abs(mine[ok] - ref[ok]) < 1e-6)), tep07_sha256_dau="3c180ab2", nam=f"{int(B.year.min())}–{int(B.year.max())}")
    json.dump(r, open(OUT / "M07/M07_check.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(r, ensure_ascii=False, indent=1))
    if r["ty_le_khop_1e6"] < 0.99: print("CẢNH BÁO: PDNAag dựng từ 07 KHÔNG khớp panel_v3 — xem lại định nghĩa / tệp 07 trước khi đọc kết quả M07.")


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "check": check()
    elif c == "list": print("\n".join(JOBS))
    elif c == "run":
        Bx = build()
        for n in sys.argv[2:]:
            y, s = n.rsplit("_", 1); h = int(s[1:]) if s.startswith("h") else 0
            try: run_job("M07", n, Bx, [n], h=h); print("xong", n, flush=True)
            except Exception:
                import traceback; open(OUT / "M07" / f"{n}.ERROR.txt", "w").write(traceback.format_exc()); print("LỖI", n, flush=True)
    elif c == "report":
        T = summ("M07", JOBS); T.to_csv(OUT / "M07/M07_results.csv", index=False); pd.set_option("display.width", 300)
        print(T[["job", "n", "beta2", "ci90_lo", "ci90_hi", "p_RI", "FS25_tuyet_doi_sigma_tho", "FS25_p", "sres", "FS25_tuyet_doi_sigma_phan_du", "FS25_ci90_phan_du", "tb_y", "sd_y"]].round(4).to_string())
