"""Build the employer-level outcomes of the AI job-post experiment (Wiles and Horton, "More, but Worse").

One row per employer allocated at the first click on "Post a job" (paper, Section 3), with the four
outcomes of Table 3:
  job_posted   1 if the employer submits a job post inside the window (Table 3 note)
  num_apps     applications received by the job post, 0 if no post (Table 3 note; Table 4 note: the
               employer's first job post), counting applications within 14 days of the posting date
               (Section 3.2)
  makes_offer  1 if the employer makes any offer inside the window
  hired        1 if the employer makes any hire inside the window

Switches (each recorded in out/choices.tsv):
  --window employer   window = 14 days from each employer's allocation (Table 3 note)   [default]
  --window fixed      window = allocation up to the end of August 3, 2023 (Section 3.2)
  --spam keep|drop    keep posts flagged as spam [default keep], or drop them (pilot rule only)
  --apps-post first|all   applications of the first post in the window [default] or of every post in it

Input layout: see out/layout.md. Files whose first line starts with "MADE UP" are read past that line,
and the output then carries the same first line.

Usage: python3 build_outcomes.py INPUT_DIR OUTPUT_CSV [switches]
"""
import argparse
import sys
from pathlib import Path

import pandas as pd

MADE_UP = "MADE UP, FOR EXECUTION ONLY"
FIXED_CUTOFF = pd.Timestamp("2023-08-04 00:00:00")  # end of August 3, 2023 (Section 3.2)
DAYS = pd.Timedelta(days=14)


def read(path):
    """Read a CSV; skip a first line that marks made-up data. Return (frame, made_up flag)."""
    with open(path, encoding="utf-8") as f:
        first = f.readline()
    made_up = first.startswith("MADE UP")
    df = pd.read_csv(path, skiprows=1 if made_up else 0)
    return df, made_up


def build(indir, window="employer", spam="keep", apps_post="first"):
    indir = Path(indir)
    alloc, m1 = read(indir / "allocations.csv")
    posts, m2 = read(indir / "job_posts.csv")
    apps, m3 = read(indir / "applications.csv")
    offers, m4 = read(indir / "offers.csv")
    hires, m5 = read(indir / "hires.csv")
    made_up = any([m1, m2, m3, m4, m5])

    for df, cols in [(alloc, ["allocated_at"]), (posts, ["submitted_at"]), (apps, ["applied_at"]),
                     (offers, ["offered_at"]), (hires, ["started_at"])]:
        for c in cols:
            df[c] = pd.to_datetime(df[c])

    if alloc["employer_id"].duplicated().any():
        raise ValueError("allocations.csv: an employer appears twice; allocation is once per employer (Section 3)")

    alloc = alloc[["employer_id", "allocated_at", "treatment"]].copy()
    if window == "employer":
        alloc["window_end"] = alloc["allocated_at"] + DAYS
    elif window == "fixed":
        alloc["window_end"] = FIXED_CUTOFF
    else:
        raise ValueError(window)

    if spam == "drop":
        posts = posts[posts["spam"].fillna(0).astype(int) == 0]
    elif spam != "keep":
        raise ValueError(spam)

    def in_window(df, tcol):
        d = df.merge(alloc[["employer_id", "allocated_at", "window_end"]], on="employer_id", how="inner")
        return d[(d[tcol] >= d["allocated_at"]) & (d[tcol] < d["window_end"])]

    p = in_window(posts, "submitted_at")
    posted = p.groupby("employer_id").size().rename("n_posts")

    if apps_post == "first":
        keep = p.sort_values(["employer_id", "submitted_at", "post_id"]).drop_duplicates("employer_id")
    elif apps_post == "all":
        keep = p
    else:
        raise ValueError(apps_post)
    a = apps.merge(keep[["post_id", "employer_id", "submitted_at"]], on="post_id", how="inner")
    a = a[(a["applied_at"] >= a["submitted_at"]) & (a["applied_at"] < a["submitted_at"] + DAYS)]
    n_apps = a.groupby("employer_id").size().rename("num_apps")

    o = in_window(offers, "offered_at")
    offered = o.groupby("employer_id").size().rename("n_offers")
    h = in_window(hires, "started_at")
    hired = h.groupby("employer_id").size().rename("n_hires")

    out = alloc[["employer_id", "treatment"]].set_index("employer_id")
    out = out.join(posted).join(n_apps).join(offered).join(hired).fillna(0)
    res = pd.DataFrame({
        "employer_id": out.index,
        "treatment": out["treatment"].astype(int).values,
        "job_posted": (out["n_posts"] > 0).astype(int).values,
        "num_apps": out["num_apps"].astype(int).values,
        "makes_offer": (out["n_offers"] > 0).astype(int).values,
        "hired": (out["n_hires"] > 0).astype(int).values,
    })
    return res, made_up


def write(res, made_up, path):
    with open(path, "w", encoding="utf-8") as f:
        if made_up:
            f.write(MADE_UP + "\n")
        res.to_csv(f, index=False)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("indir")
    ap.add_argument("out_csv")
    ap.add_argument("--window", choices=["employer", "fixed"], default="employer")
    ap.add_argument("--spam", choices=["keep", "drop"], default="keep")
    ap.add_argument("--apps-post", choices=["first", "all"], default="first")
    a = ap.parse_args(argv)
    res, made_up = build(a.indir, a.window, a.spam, a.apps_post)
    write(res, made_up, a.out_csv)
    print(f"employers written: {len(res)}" + (" (made-up input)" if made_up else ""), file=sys.stderr)


if __name__ == "__main__":
    main()
