"""Đối chiếu bằng log doanh thu BEA trên cùng thước đã khóa."""
import pandas as pd
from b2_cham import score, summarize


def run(d, model):
    rows = []
    for group in ['region', 'state']:
        info, r, _ = score(d, model, 'bea', group)
        rows.append(summarize(info, r))
    return pd.DataFrame(rows)
