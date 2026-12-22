"""Table 3 of Wiles and Horton, "More, but Worse": intent-to-treat OLS, unconditional on posting.

Equation 1 (paper, Section 6): Y_i = b0 + b1 TRTAI_i + e, one row per allocated employer, for the four
outcomes of Table 3 (job_posted, num_apps, makes_offer, hired). Prints coefficient, standard error,
constant, N and R2 in Table 3's layout, with stars at p <= 0.10, 0.05, 0.01, and the percent effect
b1 / b0 with a delta-method standard error and 95 percent interval (Figure 7).

Switch: --se classical (default; the paper does not state the type) or --se hc1.

Usage: python3 table3.py EMPLOYERS_CSV [--se classical|hc1] [--out OUT_CSV]
The employer file is the output of build_outcomes.py. A first line starting with "MADE UP" is skipped and
carried to the output file.
"""
import argparse
import sys

import numpy as np
import pandas as pd
from scipy import stats

OUTCOMES = [("job_posted", "Job Posted"), ("num_apps", "Num Apps"),
            ("makes_offer", "Employer Makes Offer"), ("hired", "Hired")]
MADE_UP = "MADE UP, FOR EXECUTION ONLY"


def ols_itt(y, d, se="classical"):
    """OLS of y on a constant and d. Returns a dict with b0, b1, their SEs, cov, N, R2, p-values,
    and the percent effect b1/b0 with its delta-method SE and 95 percent interval."""
    y = np.asarray(y, dtype=float)
    d = np.asarray(d, dtype=float)
    n = len(y)
    X = np.column_stack([np.ones(n), d])
    XtX_inv = np.linalg.inv(X.T @ X)
    beta = XtX_inv @ X.T @ y
    resid = y - X @ beta
    k = 2
    if se == "classical":
        s2 = resid @ resid / (n - k)
        V = s2 * XtX_inv
    elif se == "hc1":
        meat = (X * (resid ** 2)[:, None]).T @ X
        V = XtX_inv @ meat @ XtX_inv * n / (n - k)
    else:
        raise ValueError(se)
    tss = ((y - y.mean()) ** 2).sum()
    r2 = 1 - (resid @ resid) / tss if tss > 0 else float("nan")
    b0, b1 = beta
    se0, se1 = np.sqrt(np.diag(V))
    p0 = 2 * stats.t.sf(abs(b0 / se0), n - k)
    p1 = 2 * stats.t.sf(abs(b1 / se1), n - k)
    # percent effect g = b1 / b0; gradient (dg/db0, dg/db1) = (-b1/b0^2, 1/b0)
    g = b1 / b0
    grad = np.array([-b1 / b0 ** 2, 1 / b0])
    se_g = float(np.sqrt(grad @ V @ grad))
    return {"b0": b0, "se0": se0, "p0": p0, "b1": b1, "se1": se1, "p1": p1, "n": n, "r2": r2,
            "pct": 100 * g, "pct_se": 100 * se_g, "pct_lo": 100 * (g - 1.96 * se_g),
            "pct_hi": 100 * (g + 1.96 * se_g)}


def stars(p):
    return "***" if p <= 0.01 else "**" if p <= 0.05 else "*" if p <= 0.10 else ""


def read_employers(path):
    with open(path, encoding="utf-8") as f:
        first = f.readline()
    made_up = first.startswith("MADE UP")
    return pd.read_csv(path, skiprows=1 if made_up else 0), made_up


def run(df, se="classical"):
    rows = []
    for col, label in OUTCOMES:
        r = ols_itt(df[col], df["treatment"], se)
        r["outcome"] = col
        r["label"] = label
        rows.append(r)
    return pd.DataFrame(rows)


def show(tab, file=sys.stdout):
    w = 22
    print("Table 3: Effects of generative AI on hiring outcomes, unconditional on posting", file=file)
    print("".ljust(26) + "".join(lbl.ljust(w) for lbl in tab["label"]), file=file)
    print("GenAI Treatment Assigned".ljust(26) +
          "".join(f"{b:.3f}{stars(p)}".ljust(w) for b, p in zip(tab["b1"], tab["p1"])), file=file)
    print("".ljust(26) + "".join(f"({s:.3f})".ljust(w) for s in tab["se1"]), file=file)
    print("Constant".ljust(26) +
          "".join(f"{b:.3f}{stars(p)}".ljust(w) for b, p in zip(tab["b0"], tab["p0"])), file=file)
    print("".ljust(26) + "".join(f"({s:.3f})".ljust(w) for s in tab["se0"]), file=file)
    print("Observations".ljust(26) + "".join(f"{n:,}".ljust(w) for n in tab["n"]), file=file)
    print("R2".ljust(26) + "".join(f"{r:.4f}".ljust(w) for r in tab["r2"]), file=file)
    print("Percent effect (b1/b0)".ljust(26) + "".join(f"{p:.1f}%".ljust(w) for p in tab["pct"]), file=file)
    print("95% interval, delta".ljust(26) +
          "".join(f"[{lo:.1f}, {hi:.1f}]".ljust(w) for lo, hi in zip(tab["pct_lo"], tab["pct_hi"])), file=file)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("employers_csv")
    ap.add_argument("--se", choices=["classical", "hc1"], default="classical")
    ap.add_argument("--out", help="write the estimates to this CSV")
    ap.add_argument("--quiet", action="store_true", help="do not print the table")
    a = ap.parse_args(argv)
    df, made_up = read_employers(a.employers_csv)
    tab = run(df, a.se)
    if not a.quiet:
        if made_up:
            print(MADE_UP)
        show(tab)
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            if made_up:
                f.write(MADE_UP + "\n")
            tab.to_csv(f, index=False)


if __name__ == "__main__":
    main()
