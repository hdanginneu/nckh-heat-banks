"""Ghi một Bang ra .docx và .csv."""
import csv

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

import dinh_dang as dd
from nguon import CAU_CANH_BAO, CHUA_CO, NHAN_GIA

PHONG = "Times New Roman"


def _chu(doan, s, co=9, dam=False, mau=None, nghieng=False):
    r = doan.add_run(s)
    r.font.name = PHONG
    r._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), PHONG)
    r._element.rPr.rFonts.set(qn("w:cs"), PHONG)
    r.font.size, r.bold, r.italic = Pt(co), dam, nghieng
    if mau:
        r.font.color.rgb = RGBColor(*mau)
    return r


def _sat(doan, truoc=0, sau=0):
    f = doan.paragraph_format
    f.space_before, f.space_after, f.line_spacing = Pt(truoc), Pt(sau), 1.0


def _vien(o, **canh):
    pr = o._element.get_or_add_tcPr()
    b = pr.find(qn("w:tcBorders"))
    if b is None:
        b = OxmlElement("w:tcBorders")
        pr.append(b)
    for c in ("top", "bottom"):
        if c in canh:
            e = OxmlElement("w:" + c)
            for k, v in (("val", "single"), ("sz", str(canh[c])), ("space", "0"), ("color", "000000")):
                e.set(qn("w:" + k), v)
            b.append(e)


def _o(o, s, giua=True, dem=1, **kw):
    o.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    p = o.paragraphs[0]
    _sat(p, dem, dem)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if giua else WD_ALIGN_PARAGRAPH.LEFT
    _chu(p, s or "\u00a0", **kw)


def _thuoc_tinh_dong(dong, *ten):
    pr = dong._tr.get_or_add_trPr()
    for t in ten:
        pr.append(OxmlElement("w:" + t))


def _bang(doc, ph, co, dem=1):
    n = len(ph.cot)
    t = doc.add_table(rows=0, cols=n)
    t.alignment, t.autofit = WD_TABLE_ALIGNMENT.CENTER, False
    for i, w in enumerate(ph.rong):
        t.columns[i].width = Cm(w)
    dau = []
    if ph.nhom_cot:
        h, i = t.add_row(), 0
        for s, m in ph.nhom_cot:
            o = h.cells[i].merge(h.cells[i + m - 1]) if m > 1 else h.cells[i]
            o.width = Cm(sum(ph.rong[i:i + m]))
            _o(o, s, co=co, dam=True)
            if s:
                _vien(o, bottom=4)
            i += m
        dau.append(h)
    h = t.add_row()
    for i, s in enumerate(ph.cot):
        _o(h.cells[i], s, giua=i not in ph.trai, co=co, dam=True)
        h.cells[i].width = Cm(ph.rong[i])
    dau.append(h)
    for x in dau:
        _thuoc_tinh_dong(x, "cantSplit", "tblHeader")
    for d in ph.dong:
        r = t.add_row()
        _thuoc_tinh_dong(r, "cantSplit")
        if len(d) == 1:
            o = r.cells[0].merge(r.cells[-1])
            o.width = Cm(sum(ph.rong))
            _o(o, d[0], giua=False, dem=dem, co=co, dam=True, nghieng=True)
            _vien(o, top=4)
            o.paragraphs[0].paragraph_format.keep_with_next = True
            continue
        for i, s in enumerate(d):
            _o(r.cells[i], s, giua=i not in ph.trai, dem=dem, co=co)
            r.cells[i].width = Cm(ph.rong[i])
    for o in dau[0].cells:
        _vien(o, top=8)
    for o in dau[-1].cells:
        _vien(o, bottom=6)
    for o in t.rows[-1].cells:
        _vien(o, bottom=8)


def ghi_docx(duong, tieu_de, gia, bang=None, canh_bao=False, thieu=None):
    doc = Document()
    s = doc.sections[0]
    s.page_width, s.page_height = Cm(21), Cm(29.7)
    if bang is not None and bang.ngang:
        s.orientation, s.page_width, s.page_height = WD_ORIENT.LANDSCAPE, Cm(29.7), Cm(21)
    s.left_margin = s.right_margin = s.top_margin = s.bottom_margin = Cm(2)
    doc.core_properties.title, doc.core_properties.author = tieu_de, ""
    if gia:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _sat(p, 0, 4)
        _chu(p, f"{NHAN_GIA} – không số nào dưới đây là kết quả nghiên cứu", 13, True, (0xB0, 0, 0))
        q = s.header.paragraphs[0]
        q.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _chu(q, NHAN_GIA, 10, True, (0xB0, 0, 0))
    p = doc.add_paragraph()
    _sat(p, 0, 4)
    p.paragraph_format.keep_with_next = True
    _chu(p, tieu_de, 11, True)
    if thieu is not None:
        _chu(doc.add_paragraph(), CHUA_CO, 11, True)
        _chu(doc.add_paragraph(), "Thiếu: " + thieu, 9)
    else:
        for i, ph in enumerate(bang.phan):
            if ph.tieu_de:
                p = doc.add_paragraph()
                _sat(p, 8 if i else 0, 3)
                p.paragraph_format.keep_with_next = True
                if i:
                    p.paragraph_format.page_break_before = True
                _chu(p, ph.tieu_de, 10, True)
            _bang(doc, ph, 8 if len(ph.cot) > 12 or len(ph.dong) > 32 else 9, 0 if len(ph.dong) > 32 else 1)
        if canh_bao:
            p = doc.add_paragraph()
            _sat(p, 5, 2)
            _chu(p, CAU_CANH_BAO + ".", 10, True)
        for i, c in enumerate(bang.chu_thich):
            p = doc.add_paragraph()
            _sat(p, 4 if i == 0 and not canh_bao else 0, 1)
            _chu(p, c, 8.5)
    doc.save(str(duong))


def ghi_csv(duong, bang, gia, canh_bao, thieu=None):
    """CSV theo quy ước C5: chấm thập phân, số đủ chữ số như tệp gốc, ô thiếu để trống."""
    dong = [{"trang_thai": CHUA_CO, "thieu": thieu}] if thieu is not None else bang.csv
    cot = list(dict.fromkeys(c for d in dong for c in d))
    cuoi = (["nhan_du_lieu"] if gia else []) + (["canh_bao"] if canh_bao else [])

    def g(x):
        if x is None or (isinstance(x, float) and dd.thieu(x)):
            return ""
        return x.item() if hasattr(x, "item") else x
    with open(duong, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(cot + cuoi)
        for d in dong:
            w.writerow([g(d.get(c)) for c in cot] + ([NHAN_GIA] if gia else []) + ([CAU_CANH_BAO] if canh_bao else []))
