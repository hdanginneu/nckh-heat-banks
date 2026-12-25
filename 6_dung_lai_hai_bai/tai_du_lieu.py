"""tai_du_lieu.py NHÓM — tải dữ liệu công khai từ trang gốc của cơ quan vào thư mục tho/ cạnh tệp này. NHÓM: fdic | nho | nhiet | nass | sod | gop
Không ghi đè tệp có sẵn. Tải vào tệp .part rồi mới đổi tên, nên đứt giữa chừng thì chạy lại là tải tiếp. Không tài khoản, không khoá API.
Trang chặn máy (401, 403, 429 lặp lại) thì dừng nhóm đó và ghi vào CAN_TAI_TAY.md. Mỗi tệp ghi một dòng vào nhật ký."""
import sys, os, csv, json, time, hashlib, threading, urllib.request, urllib.parse, urllib.error, re, zipfile, ssl
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

CTX = ssl.create_default_context(cafile="/etc/ssl/cert.pem" if os.path.exists("/etc/ssl/cert.pem") else None)      # bộ chứng chỉ của macOS; bản Python này không tự tìm thấy
mo = lambda yc, giay: urllib.request.urlopen(yc, timeout=giay, context=CTX)
GOC = Path(__file__).resolve().parent; THO = GOC / "tho"; NK = THO / "_nhat_ky"; KHOA = threading.Lock(); CHAN = set(); UA = {"User-Agent": "python-urllib/3 (academic research data download)"}
COT = ("CERT REPDTE RSSDID NAME CITY STALP STCNTY CNTYNUM ZIP BKCLASS CB SPECGRP INSTAG SUBCHAPS MUTUAL INSTTYPE REGAGNT ACTIVE ESTYMD OFFDOM OFFFOR "
       "ASSET ASSET5 AVASSETJ LNLSGR LNLSNET LNLSGR5 LNATRES DEP EQ EQTOT SC CHBAL LNRE LNREAG LNAG LNAGFOR LNCI LNCON "
       "NETINC NETINCQ ROA ROAQ ELNATR INTINC NIM NTLNLS NTAG NTREAG DRAG CRAG "
       "P3ASSET P9ASSET NAASSET P3LNLS P9LNLS NALNLS NCLNLS NPERF NPERFV ORE OREOTH OREAG P3AG P9AG NAAG NCAG P3AGSM P9AGSM NAAGSM P3REAG P9REAG NAREAG NCREAG "
       "RBCT1 RBCT1J RBCT1C RWAJT RWAJ RBC1RWAJ RBC1AAJ RBCRWAJ IDT1RWAJR IDT1CER CBLRIND").split()


def ghi(nhom, tep, url, byte, sha, them=""):
    with KHOA:
        NK.mkdir(parents=True, exist_ok=True); f = NK / f"{nhom}.csv"; moi = not f.exists()
        with open(f, "a", newline="", encoding="utf-8") as h:
            w = csv.writer(h); moi and w.writerow(["tep", "dia_chi", "tai_luc", "byte", "sha256", "ghi_chu"]); w.writerow([str(tep.relative_to(THO)), url, time.strftime("%Y-%m-%dT%H:%M:%S%z"), byte, sha, them])


def tay(url, ly_do):
    with KHOA: open(THO / "CAN_TAI_TAY.md", "a", encoding="utf-8").write(f"- {url}\n  - lý do: {ly_do} ({time.strftime('%d/%m/%Y %H:%M')})\n")


def tai(nhom, url, tep, data=None, dau=None, dai=None, md5=None):
    """Tải một địa chỉ vào một tệp. Trả True nếu tệp đã đủ."""
    tep = THO / tep
    if tep.exists(): return True
    tep.parent.mkdir(parents=True, exist_ok=True); tam = tep.with_name(tep.name + ".part"); loi = ""
    for lan in range(6):
        if urllib.parse.urlparse(url).netloc in CHAN: return False                          # trang đã từ chối thì không hỏi lại
        try:
            r = mo(urllib.request.Request(url, data=data, headers={**UA, **(dau or {})}), 180); h, m, n = hashlib.sha256(), hashlib.md5(), 0
            with open(tam, "wb") as f:
                while True:
                    b = r.read(1 << 20)
                    if not b: break
                    f.write(b); h.update(b); m.update(b); n += len(b)
            can = r.headers.get("Content-Length")
            if (can and int(can) != n) or (dai and dai != n): raise IOError(f"thiếu byte: {n}, cần {can or dai}")
            if md5 and m.hexdigest() != md5: raise IOError("sai MD5 của trang gốc")
            os.replace(tam, tep); ghi(nhom, tep, url, n, h.hexdigest()); return True
        except urllib.error.HTTPError as e:
            loi = f"HTTP {e.code}"
            if e.code in (401, 403) or (e.code == 429 and lan >= 4): CHAN.add(urllib.parse.urlparse(url).netloc); tay(url, loi); print("CHẶN:", loi, url, flush=True); return False
            if e.code == 404: break
        except Exception as e: loi = f"{type(e).__name__}: {e}"
        time.sleep(min(60, 2 ** lan))
    tay(url, loi); print("HỎNG:", loi, url, flush=True); return False


def fdic():
    """Báo cáo tài chính từng ngân hàng, mọi tổ chức có bảo hiểm FDIC (gồm ngân hàng tiết kiệm), từng quý 1990–2021. Mỗi trang trả lời của API giữ nguyên thành một tệp CSV."""
    tai("fdic", "https://api.fdic.gov/banks/docs/risview_properties.yaml", "fdic/tu_dien_risview_properties.yaml")
    def quy(d):
        q = {"filters": f"REPDTE:{d}", "fields": ",".join(COT), "sort_by": "CERT", "sort_order": "ASC", "limit": 10000}
        f = THO / f"fdic/tai_chinh/tong_{d}.json"
        if not tai("fdic", "https://api.fdic.gov/banks/financials?" + urllib.parse.urlencode({**q, "fields": "CERT", "limit": 1, "format": "json"}), f"fdic/tai_chinh/tong_{d}.json"): return
        tong = json.load(open(f))["meta"]["total"]; ok = all(tai("fdic", "https://api.fdic.gov/banks/financials?" + urllib.parse.urlencode({**q, "offset": o, "format": "csv"}), f"fdic/tai_chinh/fin_{d}_{o:05d}.csv") for o in range(0, tong, 10000)); print(d, tong, "đủ" if ok else "THIẾU", flush=True)
    with ThreadPoolExecutor(3) as ex: list(ex.map(quy, [f"{y}{q}" for y in range(1990, 2022) for q in ("0331", "0630", "0930", "1231")]))


def nho():
    """Các tệp nhỏ: chi nhánh 1987–1993, GDP theo ngành và hạt, CPI."""
    # sod/historic-sod-1987-to-1993.zip: tải bằng curl lúc 19:25 ngày 22/12/2026 từ www.fdic.gov; trang này trả 403 cho script Python nên không gọi ở đây
    tai("nho", "https://apps.bea.gov/regional/histdata/releases/1124gdplocal/CAGDP2.zip", "bea/CAGDP2.zip")
    for ma, ten in (("CUUR0000SA0", "chung"), ("CUUR0000SA0L1E", "loi")):
        for a in range(1984, 2024, 10): z = min(a + 9, 2023); tai("nho", "https://api.bls.gov/publicAPI/v1/timeseries/data/", f"bls/cpi_{ten}_{ma}_{a}_{z}.json", data=json.dumps(dict(seriesid=[ma], startyear=str(a), endyear=str(z))).encode(), dau={"Content-Type": "application/json"}); time.sleep(1)
    print("xong nhóm nhỏ", flush=True)


def liet_ke(tien_to):
    ra, tiep = [], None
    while True:
        u = "https://noaa-nclimgrid-daily-pds.s3.amazonaws.com/?" + urllib.parse.urlencode({"list-type": 2, "prefix": tien_to, **({"continuation-token": tiep} if tiep else {})}); t = mo(urllib.request.Request(u, headers=UA), 120).read().decode()
        ra += [(re.search("<Key>(.*?)</Key>", x)[1], int(re.search("<Size>(.*?)</Size>", x)[1]), re.search("<ETag>(.*?)</ETag>", x)[1].replace("&quot;", "").strip('"')) for x in re.findall("<Contents>.*?</Contents>", t, re.S)]; m = re.search("<NextContinuationToken>(.*?)</NextContinuationToken>", t)
        if not m: return ra
        tiep = m[1]


def nhiet():
    """nClimGrid-Daily của NOAA, trung bình hạt theo ngày: Tmax, Tmin, mưa, đủ 12 tháng, 1951–2023. So dung lượng và MD5 với danh mục của kho."""
    for k, n, e in liet_ke("doc/"):
        if n and n < 5e7: tai("nhiet", "https://noaa-nclimgrid-daily-pds.s3.amazonaws.com/" + urllib.parse.quote(k), "nclimgrid/" + k, dai=n)
    with ThreadPoolExecutor(8) as ex:
        ds = [x for L in ex.map(lambda y: liet_ke(f"access/averages/{y}/"), range(1951, 2024)) for x in L if re.search(r"/(tmax|tmin|prcp)-\d{6}-cty-scaled\.csv$", x[0])]; print("danh mục:", len(ds), "tệp,", round(sum(x[1] for x in ds) / 1e9, 2), "GB; đáng ra", 73 * 12 * 3, flush=True)
        json.dump(ds, open(THO / "nclimgrid/danh_muc.json", "w")); dem = [0]
        def mot(x):
            ok = tai("nhiet", "https://noaa-nclimgrid-daily-pds.s3.amazonaws.com/" + x[0], "nclimgrid/" + x[0].replace("access/averages/", ""), dai=x[1], md5=x[2] if "-" not in x[2] else None); dem[0] += ok
            if dem[0] % 200 == 0: print(dem[0], "tệp", flush=True)
        list(ex.map(mot, ds)); print("xong nhiệt:", dem[0], "/", len(ds), flush=True)


def nass():
    """Tệp cả khối về cây trồng của USDA NASS (Quick Stats), giữ nguyên bản nén."""
    t = mo(urllib.request.Request("https://www.nass.usda.gov/datasets", headers=UA), 120).read().decode(errors="ignore"); m = sorted(set(re.findall(r'/sites/default/files/datasets/qs\.crops_\d+\.txt\.gz', t)))
    if not m: tay("https://www.nass.usda.gov/datasets", "không thấy tệp qs.crops trên trang"); return
    print("tệp:", m[-1], flush=True); print("xong NASS:", tai("nass", "https://www.nass.usda.gov" + m[-1], "nass/" + m[-1].split("/")[-1]), flush=True)


def sod():
    """Người dùng đồng ý 23/12/2026, 00:45. Chi nhánh ngân hàng 1994–2019 có cột loại chi nhánh, từ API chính thức của FDIC (khoảng 100 MB). Cùng tên cột với tệp gốc của FDIC."""
    c = "YEAR,CERT,BRNUM,UNINUMBR,BRSERTYP,STCNTYBR,STALPBR,DEPSUMBR,BKCLASS,RSSDID"
    def nam(y):
        f = f"sod/tong_{y}.json"; q = {"filters": f"YEAR:{y}", "fields": c, "sort_by": "UNINUMBR", "sort_order": "ASC", "limit": 10000}; u = "https://api.fdic.gov/banks/sod?"
        if tai("sod", u + urllib.parse.urlencode({**q, "fields": "CERT", "limit": 1, "format": "json"}), f): print(y, all(tai("sod", u + urllib.parse.urlencode({**q, "offset": o, "format": "csv"}), f"sod/api/sod_{y}_{o:06d}.csv") for o in range(0, json.load(open(THO / f))["meta"]["total"], 10000)), flush=True)
    with ThreadPoolExecutor(3) as ex: list(ex.map(nam, range(1994, 2020)))


def gop():
    """Đếm dòng, năm phủ của từng tệp rồi gộp thành NHAT_KY_TAI.csv. Chỉ kiểm cấu trúc, không tính gì về quan hệ giữa các biến."""
    ra = []
    for f in sorted(NK.glob("*.csv")):
        for r in csv.DictReader(open(f, encoding="utf-8")):
            p = THO / r["tep"]; r["so_dong"], r["nam_phu"] = "", ""
            if not p.exists(): r["ghi_chu"] = "tệp không còn"; ra.append(r); continue
            m = re.search(r"(19|20)\d\d", p.name)
            if p.suffix == ".csv": r["so_dong"] = sum(b.count(b"\n") for b in iter(lambda h=open(p, "rb"): h.read(1 << 22), b"")); r["nam_phu"] = m[0] if m else ""
            elif p.suffix == ".zip": r["ghi_chu"] = f"{len(zipfile.ZipFile(p).namelist())} tệp bên trong"
            ra.append(r)
    with open(THO / "NHAT_KY_TAI.csv", "w", newline="", encoding="utf-8") as h: w = csv.DictWriter(h, ["tep", "dia_chi", "tai_luc", "byte", "sha256", "so_dong", "nam_phu", "ghi_chu"]); w.writeheader(); w.writerows(ra)
    print("đã gộp", len(ra), "dòng;", round(sum(int(r["byte"]) for r in ra) / 1e9, 2), "GB")


if __name__ == "__main__": THO.mkdir(parents=True, exist_ok=True); {"fdic": fdic, "nho": nho, "nhiet": nhiet, "nass": nass, "sod": sod, "gop": gop}[sys.argv[1]]()
