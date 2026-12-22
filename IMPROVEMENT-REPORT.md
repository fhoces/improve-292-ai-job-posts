# Improvement report: More, but Worse: The Marketplace Effects of AI-Generated Job Posts

| | |
|---|---|
| Study | More, but Worse: The Marketplace Effects of AI-Generated Job Posts (earlier title: Generative AI and Labor Market Matching Efficiency) |
| Authors | Emma Wiles and John J. Horton, 2026 (earlier edition 2025) |
| Version used | Working paper, draft of September 4, 2026, https://www.emmawiles.com/storage/jobot.pdf |
| Census score before | 3 of 7: method described in detail; no code or data published |
| Census score after | 4 of 7: code written by the census project, not run on the authors' data; mark "our code" |
| Date | 18 December 2026 (searches, code, checks); 21 December 2026 (checks run a second time, this report) |
| Done by | Claude Opus 5.5 (searches, plan, code and checks) and Claude Opus 5.6 (second run of the checks, report), under the census project's improvement protocol |
| Cost | 7.29 dollars at API list prices: 6.48 for the plan, code and checks of 18 December and 0.81 for the second check. The estimate before the work was 3 to 8 dollars |

## 1. Summary
The paper is a field experiment in one online labor market. New employers were offered an AI-written first draft of
their job post, and they were 19 percent more likely to post a job (Table 3, column 1: 0.056 on a control mean of
0.297). The authors published no code and no data. This work adds Python code from the raw records to Table 3, which
would move the study from 3 to 4 of 7: code now exists, though it cannot be run without the platform's records.

## 2. What the authors published
The paper only. It has no data or code availability statement. Places searched on 18 December 2026:

- GitHub: searches on five title phrases, and the lists of both authors' repositories. Nothing for this paper. One
  repository of an author is close in subject (github.com/johnjosephhorton/jobpost, March 2023). It is a small demo that
  drafts and edits a job post. It holds no data and no analysis code, and its edit options are not the experiment's.
- OSF, Harvard Dataverse and Zenodo: no deposit of the authors for this paper.
- AEA RCT Registry: two trials by one of the authors, neither of them this experiment.
- The authors' web pages: the PDF only. The PDF there was identical to the version scored.
- An earlier brief of 2024 (Economic Innovation Group): no data or code statement.
- openICPSR: not searched. The site refused the script.
- SSRN: an edition is registered there. It was not opened, under the project's rules.

## 3. What was improved
- `code/build_outcomes.py` turns five tables of platform records (allocations, posts, applications, offers, hires) into
  one row per employer with the four outcomes of Table 3: posted a job, number of applications, made an offer, hired.
- `code/table3.py` estimates Equation 1 for each outcome and prints the result in the layout of Table 3. It adds the
  percent effect with its delta-method interval, as in Figure 7.
- `code/check_from_counts.py` tests the estimating step against numbers the paper prints (section 4).
- `out/layout.md` states the input tables the code expects.

## 4. How it was checked
All checks were run by the census project's agents on 18 December and again on 21 December 2026, with identical output.

- **Estimating step, from printed counts: passed.** Column 1 has a yes/no outcome and a yes/no treatment, so four
  printed counts fix it: 26,781 of 90,276 control employers posted, and 31,714 of 90,048 treated employers (Section 3
  and Table 23). Expanding them into 180,324 rows gives the values below. This is not a run on the authors' data. It
  shows that the paper's printed numbers agree with each other and that the estimator is right. It does not test how
  the outcomes are built from raw records.

| Table 3, column 1 | Ours | Printed |
|---|---|---|
| Effect of the offer | 0.055533 | 0.056 |
| Its standard error | 0.002201 | 0.002 |
| Control mean | 0.296657 | 0.297 |
| Its standard error, classical | 0.001555 | 0.002 |
| Its standard error, robust (HC1) | 0.001520 | 0.002 |
| R2 | 0.003518 | 0.004 |
| Observations | 180,324 | 180,324 |
| Percent effect | 18.72 | 19 |

- **Applications, by arithmetic on printed means: agrees.** Table 23's applications per post (15.638 and 16.468) times
  the posting rates give a control mean of 4.639 and an effect of 1.161. Table 3, column 2 prints the same two numbers.
- **Execution test on made-up files: passed, 131 of 131 checks.** The scripts finish under every switch. The number of
  employers equals the number allocated. Hand-placed cases follow the window, spam and first-post rules. The planted
  effect falls inside its 95 percent interval. The estimator equals a standard statistics library. No estimate from
  the made-up files is kept.

## 5. What it does not do
- It does not reproduce Table 3 from the records. The step from raw records to outcomes was run on made-up files only.
- It does not cover the results among employers who posted (Tables 1 and 4), the later platform roll-out, or the
  finding that jobseekers' time costs are about six times employers' savings.
- The estimate is for the whole platform. US employers are about 31 percent of the sample (Table 20), and the paper
  prints no US estimate.

## 6. Choices the paper does not state
All 11 are in `out/choices.tsv`, with the line of the paper and the reason. The ones that matter most:

- Window for posts, offers and hires: 14 days from each employer's allocation, as the note to Table 3 says. Section 3.2
  gives a data end of August 3, 2023. The switch `--window fixed` uses that date.
- Standard errors: classical. The paper does not state the type, and the printed digits fit both. Switch: `--se hc1`.
- Spam posts: kept. The paper states a spam rule only for its earlier experiment (Table 36). Switch: `--spam drop`.
- Applications: those to the employer's first post, within 14 days of posting. The arithmetic on Table 23 in section 4
  supports the first post. Switch: `--apps-post all`.

## 7. How to get the data
The records belong to the online labor market where the experiment ran. The paper does not name it. The records are not
public, and no public data can replace them. Access would need the agreement of the platform and the authors. Nothing
was obtained. No real records are included here.

Whoever runs the code on the records can compare with these printed values: 90,048 treated and 90,276 control employers;
26,781 and 31,714 posts; Table 3 in full. The main output matches if the effect and the control mean round to 0.056 and
0.297.

## 8. How to run it
Python 3 with pandas, numpy and scipy (statsmodels for the test only). Run with Python 3.11.11, pandas 2.2.3, numpy
1.26.4, scipy 1.13.1 and statsmodels 0.14.6.

```
python3 code/build_outcomes.py INPUT_DIR employers.csv
python3 code/table3.py employers.csv
python3 code/check_from_counts.py out/checks.txt
python3 test/run_test.py
```

The first two need the platform's records. The last two run without them.

## 9. Files
- original/: none. The authors published no code or data.
- improved/ (the files of this work): `README.md`; `code/`, the three scripts; `out/`, the input layout, the choices and
  the check from printed counts; `test/`, the execution test and its result; `inputs/`, empty, since nothing was fetched.
