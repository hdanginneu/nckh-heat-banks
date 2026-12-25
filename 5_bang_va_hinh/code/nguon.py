"""Tìm và đọc tệp kết quả. Không tính lại gì, chỉ đọc."""
import hashlib
import json
import os
from pathlib import Path

import pandas as pd

TEN_NGUON = ("r18", "r12", "r16", "r14")
CHUA_CO = "chưa có kết quả"
CAU_CANH_BAO = "p này chưa đủ tin cậy, không gọi là có ý nghĩa thống kê"
NHAN_GIA = "DỮ LIỆU GIẢ"


class ThieuTep(Exception):
    """Thiếu tệp hoặc thiếu dòng cần tới: phần đó ghi 'chưa có kết quả'."""


class Nguon:
    def __init__(self, goc):
        goc = Path(goc)
        self.thu_muc = {t: Path(os.environ.get("P9_" + t.upper()) or goc / t) for t in TEN_NGUON}
        self.nhat_ky = []
        self._kho = {}
        self.gia = {t: self._la_gia(t, goc) for t in TEN_NGUON}

    def ghi(self, dong):
        if dong not in self.nhat_ky:
            self.nhat_ky.append(dong)

    def _la_gia(self, ten, goc):
        d = self.thu_muc[ten]
        if (d / "DU_LIEU_GIA.txt").is_file() or (d.parent / "DU_LIEU_GIA.txt").is_file():
            return True
        if "ket_qua_gia" in d.resolve().parts:
            return True
        for p in sorted(d.glob("*.json")) if d.is_dir() else []:
            try:
                j = json.loads(p.read_text("utf-8"))
            except (OSError, ValueError):
                continue
            if isinstance(j, dict) and j.get("du_lieu_gia") is True:
                return True
        return False

    def csv(self, ten, tep):
        k = (ten, tep)
        if k not in self._kho:
            p = self.thu_muc[ten] / tep
            if not p.is_file():
                raise ThieuTep(f"{ten}/{tep}")
            try:
                self._kho[k] = pd.read_csv(p, encoding="utf-8-sig", float_precision="round_trip")
            except pd.errors.EmptyDataError:
                raise ThieuTep(f"{ten}/{tep} (tệp rỗng)")
        return self._kho[k]

    def json(self, ten, tep):
        p = self.thu_muc[ten] / tep
        if not p.is_file():
            raise ThieuTep(f"{ten}/{tep}")
        try:
            return json.loads(p.read_text("utf-8-sig"))
        except ValueError:
            raise ThieuTep(f"{ten}/{tep} (không đọc được)")

    def bam(self, ten, tep):
        p = self.thu_muc[ten] / tep
        return hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else None


def dong(bang, **dk):
    """Đúng một dòng thoả mọi điều kiện; không có hoặc thừa thì coi là chưa có."""
    b = bang
    for c, v in dk.items():
        if c not in b.columns:
            raise ThieuTep(f"không có cột {c}")
        b = b[b[c] == v]
    if len(b) != 1:
        raise ThieuTep(f"cần 1 dòng {dk}, thấy {len(b)}")
    return b.iloc[0]


class Khoi:
    """Nội dung chon_khoi.json."""

    def __init__(self, ng):
        j = ng.json("r16", "chon_khoi.json")
        self.dai = int(j["do_dai_khoi"])
        self.dat = j.get("dat") is True
        self.tung = {int(k): v for k, v in sorted(j["ty_le_bao_nham"].items(), key=lambda x: int(x[0]))}
        self.phu = j.get("phep_phu_bao_nham") or {}
        self.phu_dat = j.get("phep_phu_dat") or {}

    def chinh(self):
        v = self.tung.get(self.dai, {})
        return v.get("nho_nhat"), v.get("lon_nhat")

    def mau_ngan(self):
        """Phép kèm theo của tổn thất cộng dồn (mẫu ngắn hơn 30 mùa hè)."""
        for k, v in self.phu.items():
            if "mùa hè" in k:
                return k, v.get("nho_nhat"), v.get("lon_nhat"), self.phu_dat.get(k) is True
        return None

    def hai_nua_dat(self):
        t = [v for k, v in self.phu_dat.items() if "hai nửa" in k]
        return bool(t) and all(x is True for x in t)


def doc_khoi(ng):
    """(Khoi hoặc None). Thiếu tệp thì các bảng khác vẫn in, kèm câu cảnh báo."""
    try:
        return Khoi(ng)
    except (ThieuTep, KeyError, TypeError, ValueError) as e:
        ng.ghi(f"chon_khoi.json: {CHUA_CO} ({e}); mọi p in kèm câu cảnh báo.")
        return None
