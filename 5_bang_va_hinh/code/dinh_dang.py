"""Số kiểu Việt Nam: phẩy thập phân, chấm hàng nghìn, dấu trừ thật."""
from decimal import ROUND_HALF_UP, Decimal
import math

TRONG = "–"


def thieu(x):
    if x is None:
        return True
    try:
        return not math.isfinite(float(x))
    except (TypeError, ValueError):
        return True


def so(x, le=3, dau=False):
    if thieu(x):
        return TRONG
    d = Decimal(repr(float(x))).quantize(Decimal(1).scaleb(-le), rounding=ROUND_HALF_UP)
    s = f"{abs(d):,.{le}f}".replace(",", " ").replace(".", ",").replace(" ", ".")
    if float(x) < 0:
        return "−" + s
    return "+" + s if dau and float(x) > 0 else s


def nguyen(x):
    return so(x, 0)


def pt(x, le=1):
    """Tỷ lệ 0–1 thành %."""
    return TRONG if thieu(x) else so(Decimal(repr(float(x))) * 100, le) + "%"


def khoang(lo, hi, le=3):
    return TRONG if thieu(lo) or thieu(hi) else f"[{so(lo, le)}; {so(hi, le)}]"


def p(x):
    if thieu(x):
        return TRONG
    return "< 0,001" if 0 <= float(x) < 0.0005 else so(x, 3)


def dai(lo, hi):
    return TRONG if thieu(lo) or thieu(hi) else f"{pt(lo)}–{pt(hi)}"
