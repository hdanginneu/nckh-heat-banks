"""mo_2025.py — MỞ THAY ĐỔI TỶ TRỌNG CHO VAY NĂM 2025, MỘT LẦN. chay.sh không gọi tệp này; nhóm tự chạy  bash mo_2025.sh  sau khi mọi bảng đã có và khoảng dự kiến đã khoá.
Chỉ báo độ dốc năm 2025 rơi trong hay ngoài khoảng đã khoá. Một mùa hè nên không có p. Trong khoảng thì viết "không trái với 30 năm trước", không viết "xác nhận"."""
from chung import *
from du_kien_2025 import BUOC_TRUOC, do_doc, nam_2025, phan_nhiet


def main():
    L = kiem_lan_chay(); F_ = OUT / "MO_2025.json"
    if F_.exists(): sys.exit(f"DỪNG: năm 2025 đã mở lúc {json.load(open(F_, encoding='utf-8'))['mo_luc']}. Chỉ mở một lần. Xem MO_2025.md.")
    thieu = [t for t in [*BUOC_TRUOC, "du_kien_2025"] if not da_xong(t)] + ([] if (OUT / "BAO_CAO.md").exists() else ["BAO_CAO.md"])
    if thieu: sys.exit(f"DỪNG: chưa được mở 2025, còn thiếu hoặc đã đổi: {thieu}. Chạy trọn  bash chay.sh  trước.")
    K = json.load(open(OUT / "du_kien_2025.json", encoding="utf-8")); doi = [t for t, h in K["bam_moi_bang"].items() if sha(OUT / f"xong_{t}.json") != h]
    if doi: sys.exit(f"DỪNG: các bảng này đổi sau khi khoá khoảng dự kiến: {doi}.")
    f = R18 / "de_danh_2025.parquet"
    if not f.exists(): sys.exit(f"DỪNG: không thấy {f} (vay nông nghiệp cuối năm 2025, do r18 để riêng).")
    d = pd.read_parquet(f); d = d[d.year == 2025]; d.index = pd.to_numeric(d.cert).astype("int64").astype(str); M = nap(); s, h, r = nam_2025(M); a, o_ = d.A.reindex(s.idrssd).to_numpy(float), d.O.reindex(s.idrssd).to_numpy(float); y = 100 * a / np.where(a + o_ > 0, a + o_, np.nan) - 100 * (s.A / s.TL).to_numpy(float); ok = np.isfinite(y)
    b = np.array(K["he_so_nhiet"]); pn = phan_nhiet(s, h, b, K["thang"]); v = np.clip(y[ok], *K["cat"]); that, m = (float(x) for x in do_doc(s[ok], np.column_stack([v, pn[ok]]), K["thang"], r[ok])); trong = K["lo"] <= that <= K["hi"]
    cau = "Độ dốc năm 2025 nằm TRONG khoảng đã khoá: không trái với 30 năm trước." if trong else "Độ dốc năm 2025 nằm NGOÀI khoảng đã khoá: in nguyên con số và bàn, không sửa mô hình."
    luc = time.strftime("%d/%m/%Y %H:%M:%S"); so = lambda x: f"{x:+.3f}".replace("-", "−").replace(".", ","); ghi_vao(F_, dict(mo_luc=luc, do_doc_2025=that, lo=K["lo"], hi=K["hi"], trong=bool(trong), do_nhiet_tren_NH_con_lai=m, so_NH=int(ok.sum()), so_NH_khi_khoa=len(s), khoa_luc=K["khoa_luc"], lan_chay=L["ma"], bam_tep=sha(f), du_lieu_gia=GIA))
    (OUT / "MO_2025.md").write_text("\n".join(["# Mùa hè 2025, mở một lần", "", *(["**DỮ LIỆU GIẢ. Không phải kết quả nghiên cứu.**", ""] if GIA else []), f"Mở lúc {luc}. Khoảng dự kiến khoá lúc {K['khoa_luc']}, lần chạy `{L['ma']}`.", "", f"- Độ dốc của thay đổi tỷ trọng theo FarmShare (điểm %, cho mỗi 10 điểm % FarmShare), năm 2025: **{so(that)}**, {int(ok.sum())} ngân hàng ({len(s)} lúc khoá).", f"- Khoảng dự kiến đã khoá: từ {so(K['lo'])} tới {so(K['hi'])}; trong đó phần do nhiệt năm 2025 là {so(K['do_nhiet_2025'])}.", f"- {cau}", "", "Một mùa hè nên không có p. Không viết “xác nhận”."]) + "\n", encoding="utf-8"); print(cau, "\nXem", OUT / "MO_2025.md")


if __name__ == "__main__": main()
