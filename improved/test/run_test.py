"""Execution test on MADE-UP files (header line "MADE UP, FOR EXECUTION ONLY").

Writes made-up input tables in the layout of out/layout.md to test/madeup/, with a planted effect of the
assignment on posting and hand-placed edge cases for the window, spam and first-post rules. Runs
build_outcomes.py and table3.py under every switch, deletes their outputs, and writes only "passed" or "failed" per check to
test/RESULT.txt. No estimate from these files is printed or saved outside test/madeup/.

Usage: python3 test/run_test.py   (from the working folder)
"""
import itertools
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
MU = ROOT / "test" / "madeup"
CODE = ROOT / "code"
MADE_UP = "MADE UP, FOR EXECUTION ONLY"
PLANTED = 0.15          # planted effect on the probability of posting
BASE = 0.30

sys.path.insert(0, str(CODE))
import build_outcomes  # noqa: E402
import table3  # noqa: E402


def write(df, name):
    with open(MU / name, "w", encoding="utf-8") as f:
        f.write(MADE_UP + "\n")
        df.to_csv(f, index=False)


def make(rng, n=4000):
    MU.mkdir(parents=True, exist_ok=True)
    start = pd.Timestamp("2023-06-07")
    alloc = pd.DataFrame({
        "employer_id": np.arange(1, n + 1),
        "allocated_at": start + pd.to_timedelta(rng.uniform(0, 43, n), unit="D"),
        "treatment": rng.integers(0, 2, n),
        "country": rng.choice(["AA", "BB", "CC"], n),
    })
    posts, apps, offers, hires = [], [], [], []
    pid = aid = oid = cid = 0
    for e, t0, trt in alloc[["employer_id", "allocated_at", "treatment"]].itertuples(index=False):
        if rng.uniform() < BASE + PLANTED * trt:
            for k in range(rng.choice([1, 1, 1, 2])):
                pid += 1
                sub = t0 + pd.Timedelta(hours=float(rng.uniform(0, 24 * 10)) + 24 * k)
                posts.append((pid, e, sub, 0))
                for _ in range(rng.poisson(8)):
                    aid += 1
                    apps.append((aid, pid, sub + pd.Timedelta(hours=float(rng.uniform(0, 24 * 20)))))
                if rng.uniform() < 0.3:
                    oid += 1
                    acc = int(rng.uniform() < 0.8)
                    t_off = sub + pd.Timedelta(hours=float(rng.uniform(0, 24 * 6)))
                    offers.append((oid, e, pid, t_off, acc))
                    if acc:
                        cid += 1
                        hires.append((cid, e, pid, t_off + pd.Timedelta(hours=12)))
    # edge cases, by hand, with ids above the generated ones
    edge = []
    # E1: allocated 2023-06-10, posts on day 15 only: not posted (employer window), posted (fixed cutoff)
    edge.append((n + 1, pd.Timestamp("2023-06-10 12:00"), 0, [(pd.Timestamp("2023-06-25 13:00"), 0)]))
    # E2: allocated 2023-07-25, posts on day 10 (2023-08-04 12:00): posted (employer), not posted (fixed)
    edge.append((n + 2, pd.Timestamp("2023-07-25 12:00"), 1, [(pd.Timestamp("2023-08-04 12:00"), 0)]))
    # E3: only post flagged spam: posted (spam keep), not posted (spam drop)
    edge.append((n + 3, pd.Timestamp("2023-06-20 09:00"), 1, [(pd.Timestamp("2023-06-21 09:00"), 1)]))
    # E4: two posts, 3 applications on the first, 5 on the second: num_apps 3 (first) or 8 (all)
    edge.append((n + 4, pd.Timestamp("2023-06-20 09:00"), 0,
                 [(pd.Timestamp("2023-06-21 09:00"), 0), (pd.Timestamp("2023-06-22 09:00"), 0)]))
    edge_rows = []
    for e, t0, trt, plist in edge:
        edge_rows.append((e, t0, trt, "AA"))
        for j, (sub, spam) in enumerate(plist):
            pid += 1
            posts.append((pid, e, sub, spam))
            if e == n + 4:
                for _ in range(3 if j == 0 else 5):
                    aid += 1
                    apps.append((aid, pid, sub + pd.Timedelta(hours=1)))
    alloc = pd.concat([alloc, pd.DataFrame(edge_rows, columns=alloc.columns)], ignore_index=True)
    write(alloc, "allocations.csv")
    write(pd.DataFrame(posts, columns=["post_id", "employer_id", "submitted_at", "spam"]), "job_posts.csv")
    write(pd.DataFrame(apps, columns=["application_id", "post_id", "applied_at"]), "applications.csv")
    write(pd.DataFrame(offers, columns=["offer_id", "employer_id", "post_id", "offered_at", "accepted"]), "offers.csv")
    write(pd.DataFrame(hires, columns=["contract_id", "employer_id", "post_id", "started_at"]), "hires.csv")
    return n


def main():
    rng = np.random.default_rng(20261218)
    n = make(rng)
    results = []

    def check(name, ok):
        results.append(f"{name}: {'passed' if ok else 'failed'}")

    n_alloc = n + 4
    for window, spam, apps_post in itertools.product(["employer", "fixed"], ["keep", "drop"], ["first", "all"]):
        tag = f"window={window} spam={spam} apps-post={apps_post}"
        out_csv = MU / f"employers_{window}_{spam}_{apps_post}.csv"
        r = subprocess.run([sys.executable, str(CODE / "build_outcomes.py"), str(MU), str(out_csv),
                            "--window", window, "--spam", spam, "--apps-post", apps_post],
                           capture_output=True, text=True)
        check(f"[{tag}] build_outcomes.py finishes", r.returncode == 0)
        if r.returncode != 0:
            continue
        check(f"[{tag}] output carries the made-up header line",
              out_csv.read_text(encoding="utf-8").splitlines()[0] == MADE_UP)
        df, _ = table3.read_employers(out_csv)
        check(f"[{tag}] one row per allocated employer", len(df) == n_alloc and df["employer_id"].is_unique)
        check(f"[{tag}] outcomes are 0/1 where binary and num_apps is 0 without a post",
              set(df["job_posted"]) <= {0, 1} and set(df["hired"]) <= {0, 1}
              and (df.loc[df["job_posted"] == 0, "num_apps"] == 0).all())
        e = df.set_index("employer_id")
        check(f"[{tag}] edge E1 (post on day 15) follows the window rule",
              e.loc[n + 1, "job_posted"] == (1 if window == "fixed" else 0))
        check(f"[{tag}] edge E2 (post after August 3, day 10) follows the window rule",
              e.loc[n + 2, "job_posted"] == (1 if window == "employer" else 0))
        check(f"[{tag}] edge E3 (spam-only poster) follows the spam rule",
              e.loc[n + 3, "job_posted"] == (1 if spam == "keep" else 0))
        check(f"[{tag}] edge E4 (two posts) follows the first-post rule",
              e.loc[n + 4, "num_apps"] == (3 if apps_post == "first" else 8))
        for se in ["classical", "hc1"]:
            t_csv = MU / f"table3_{window}_{spam}_{apps_post}_{se}.csv"
            r = subprocess.run([sys.executable, str(CODE / "table3.py"), str(out_csv), "--se", se,
                                "--out", str(t_csv), "--quiet"], capture_output=True, text=True)
            check(f"[{tag} se={se}] table3.py finishes", r.returncode == 0)
            if r.returncode != 0:
                continue
            tab, mu = table3.read_employers(t_csv)
            row = tab.set_index("outcome").loc["job_posted"]
            lo, hi = row["b1"] - 1.96 * row["se1"], row["b1"] + 1.96 * row["se1"]
            check(f"[{tag} se={se}] estimate file carries the made-up header line", mu)
            check(f"[{tag} se={se}] planted effect on posting inside the 95 percent interval", lo <= PLANTED <= hi)
            check(f"[{tag} se={se}] percent effect equals b1/b0",
                  abs(row["pct"] - 100 * row["b1"] / row["b0"]) < 1e-9)
    # a check of the estimator against statsmodels on the same made-up employer file
    import statsmodels.api as sm
    df, _ = table3.read_employers(MU / "employers_employer_keep_first.csv")
    X = sm.add_constant(df["treatment"].astype(float))
    for se, cov in [("classical", "nonrobust"), ("hc1", "HC1")]:
        m = sm.OLS(df["job_posted"].astype(float), X).fit(cov_type=cov)
        ours = table3.ols_itt(df["job_posted"], df["treatment"], se)
        check(f"estimator equals statsmodels OLS ({se}): coefficients, standard errors, R2",
              np.allclose([ours["b0"], ours["b1"], ours["se0"], ours["se1"], ours["r2"]],
                          [m.params.iloc[0], m.params.iloc[1], m.bse.iloc[0], m.bse.iloc[1], m.rsquared],
                          rtol=1e-8, atol=1e-12))
    # the printed Table 3 layout (default path, no --quiet): output captured, never saved or shown
    r = subprocess.run([sys.executable, str(CODE / "table3.py"), str(MU / "employers_employer_keep_first.csv")],
                       capture_output=True, text=True)
    lines = r.stdout.splitlines()
    check("table3.py prints the Table 3 layout and its first line marks made-up data",
          r.returncode == 0 and lines[:1] == [MADE_UP] and any(l.startswith("GenAI Treatment Assigned") for l in lines)
          and any(l.startswith("Observations") for l in lines))
    # remove every derived file: no estimate from made-up data is kept anywhere
    for p in list(MU.glob("employers_*.csv")) + list(MU.glob("table3_*.csv")):
        p.unlink()
    n_fail = sum(r.endswith("failed") for r in results)
    text = [MADE_UP, "Execution test on made-up files: only passed or failed is recorded.", ""] + results + \
           ["", f"Overall: {'passed' if n_fail == 0 else 'failed'} ({len(results) - n_fail} of {len(results)} checks passed)"]
    (ROOT / "test" / "RESULT.txt").write_text("\n".join(text) + "\n", encoding="utf-8")
    print(text[-1])


if __name__ == "__main__":
    main()
