"""J06b (LÀM SAU, 18/12/2026): kiểm soát 'xu hướng nóng lên footprint × FE năm' (biến làm mất xu hướng trước của tổng dư nợ ở J06) có làm đổi
kết quả NN chính của R1 không. Job: SHR_h0, LAG_h0, LTL_h0, mỗi job có bản base (cùng mẫu có xu hướng) và bản warm. R = 1000, seed v3."""
import sys
import numpy as np
from rf2 import run_lp, summarize, OUT, panel
sys.path.insert(0, str(OUT.parents[1] / "rq3_v5_reframe"))
from credit2 import levels as lv2, add_outcomes                                   # noqa: E402  (cùng định nghĩa outcome của R1)
from J04_J06_jobs import build6                                                     # noqa: E402
JOBS = [f"{y}_{s}" for y in ("SHR_h0", "LAG_h0", "LTL_h0") for s in ("same", "warm")]
if __name__ == "__main__":
    if sys.argv[1] == "run":
        B = panel(); Bx = add_outcomes(B, lv2()); w = build6()
        for c in ["warm"] + [f"warm_y{t}" for t in range(2007, 2025)]: Bx[c] = w[c].to_numpy()
        for n in sys.argv[2:]:
            y, s = n.rsplit("_", 1); rows = Bx.index[Bx.warm.notna()]
            run_lp("J06b", n, Bx, [y], rows=rows, extra_fixed=([f"warm_y{t}" for t in range(2008, 2025)] if s == "warm" else ())); print("xong", n, flush=True)
    else:
        a = summarize("J06b", JOBS); a.to_csv(OUT / "J06/J06b_results.csv", index=False); print(a.round(4).to_string())
