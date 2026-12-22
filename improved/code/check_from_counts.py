"""Check the estimator of table3.py against Table 3, column 1, using only counts the paper prints.

Outcome (Job Posted) and regressor (assignment) are both binary, so four counts fix the regression:
  control: 90,276 employers (Section 3), of whom 26,781 posted (Table 23, n of posted employers)
  treated: 90,048 employers (Section 3), of whom 31,714 posted (Table 23)
The script expands these counts into 180,324 rows, runs table3.ols_itt under both standard-error types,
and writes each pair (ours, printed) with a verdict at the printed digits to out/checks.txt.
This tests the estimating step only. It is not a run on the authors' data and adds no level.

Usage: python3 check_from_counts.py OUT_TXT
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from table3 import ols_itt, stars  # noqa: E402

N_CTL, POSTED_CTL = 90276, 26781
N_TRT, POSTED_TRT = 90048, 31714

PRINTED = [  # (name, key in ols_itt result, printed value, decimals printed, paper place)
    ("coefficient on assignment", "b1", 0.056, 3, "Table 3 col 1, PDF p. 26"),
    ("its standard error", "se1", 0.002, 3, "Table 3 col 1"),
    ("constant (control mean)", "b0", 0.297, 3, "Table 3 col 1"),
    ("its standard error", "se0", 0.002, 3, "Table 3 col 1"),
    ("R2", "r2", 0.004, 3, "Table 3 col 1"),
    ("observations", "n", 180324, 0, "Table 3 col 1"),
    ("percent effect b1/b0", "pct", 19, 0, "abstract, PDF p. 1; Section 6.1, PDF p. 26"),
]


def main(out_txt):
    d = np.r_[np.zeros(N_CTL), np.ones(N_TRT)]
    y = np.r_[np.ones(POSTED_CTL), np.zeros(N_CTL - POSTED_CTL),
              np.ones(POSTED_TRT), np.zeros(N_TRT - POSTED_TRT)]
    lines = ["Check of the estimator (code/table3.py) on Table 3, column 1, from printed counts",
             f"Counts: control {POSTED_CTL:,} posted of {N_CTL:,}; treated {POSTED_TRT:,} posted of {N_TRT:,}",
             "(pages of the PDF; arms at PDF p. 9, posted counts in Table 23, PDF p. 57)",
             "Verdict: ours rounded to the printed digits equals the printed value.", ""]
    all_ok = True
    for se in ["classical", "hc1"]:
        r = ols_itt(y, d, se)
        lines.append(f"Standard errors: {se}")
        for name, key, printed, dec, place in PRINTED:
            ours = r[key]
            ok = round(ours, dec) == round(printed, dec) if dec else round(ours) == printed
            all_ok &= ok
            fmt = f"{ours:,.0f}" if key == "n" else f"{ours:.6f}" if dec else f"{ours:.2f}"
            lines.append(f"  {name}: ours {fmt}, printed {printed}  [{place}]  {'MATCH' if ok else 'MISS'}")
        lines.append(f"  stars on the coefficient: ours {stars(r['p1'])}, printed ***  "
                     f"{'MATCH' if stars(r['p1']) == '***' else 'MISS'}")
        lines.append(f"  percent effect 95% interval (delta method): [{r['pct_lo']:.2f}, {r['pct_hi']:.2f}] "
                     "(Figure 7 panel a plots it; no interval is printed in numbers)")
        lines.append("")
    lines.append("Overall: " + ("all pairs match at the printed digits" if all_ok else "at least one pair misses"))
    Path(out_txt).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "out/checks.txt")
