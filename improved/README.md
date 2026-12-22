# Code for Table 3 of "More, but Worse: The Marketplace Effects of AI-Generated Job Posts"

Emma Wiles and John J. Horton, working paper, draft of September 4, 2026 (earlier title "Generative AI and
Labor Market Matching Efficiency"). The authors published no code and no data. This folder holds code written
from the paper for its main output: Table 3, column 1, the intent-to-treat effect of being offered an
AI-written first draft on the probability that a new employer posts a job within 14 days (0.056 on a control
mean of 0.297, N 180,324; the abstract's 19 percent).

## The data, and who grants access

The experiment ran inside one online labor market, which the paper does not name. The records (employers
allocated, job posts, applications, offers, hires) belong to that platform and are not public. No public
dataset can stand in for them. The code is ready to run if the platform and the authors share the records in
the layout of out/layout.md. Nothing was fetched: inputs/ holds an empty SOURCES.tsv.

## Scripts

- code/build_outcomes.py: reads the five input tables and writes one row per allocated employer with the four
  outcomes of Table 3 (job_posted, num_apps, makes_offer, hired).
  `python3 code/build_outcomes.py INPUT_DIR employers.csv [--window employer|fixed] [--spam keep|drop] [--apps-post first|all]`
- code/table3.py: OLS of each outcome on assignment (Equation 1), printed in Table 3's layout with stars, plus
  the percent effect b1/b0 with a delta-method 95 percent interval (Figure 7).
  `python3 code/table3.py employers.csv [--se classical|hc1] [--out table3.csv]`
- code/check_from_counts.py: the estimator of table3.py run on 180,324 rows expanded from the counts the paper
  prints (26,781 of 90,276 control employers posted, 31,714 of 90,048 treated). Writes out/checks.txt.
  Column 1 has a binary outcome and a binary regressor, so these counts fix it. This checks the estimating
  step only; it is not a run on the authors' data.
  `python3 code/check_from_counts.py out/checks.txt`
- test/run_test.py: execution test on made-up files (first line "MADE UP, FOR EXECUTION ONLY") with a planted
  effect and hand-placed edge cases for every switch. Records only passed or failed in test/RESULT.txt.
  `python3 test/run_test.py`

## Switches (details and paper lines in out/choices.tsv)

- --window: employer (default), 14 days from each employer's allocation, as the Table 3 note says; fixed, up
  to the end of August 3, 2023, the data end of Section 3.2.
- --se: classical (default) or hc1. The paper does not state the type; both match the printed digits.
- --spam: keep (default) or drop posts flagged as spam. The paper states a spam rule for its pilot only.
- --apps-post: first (default), applications of the employer's first post; all, of every post in the window.

## Results

- out/checks.txt: every pair (ours, printed) for Table 3 column 1 matches at the printed digits under both
  standard-error types.
- test/RESULT.txt: the made-up test, passed or failed per check.

Requirements: Python 3 with pandas, numpy, scipy (statsmodels only for the test's cross-check).
