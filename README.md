# Improvement of "More, but Worse: The Marketplace Effects of AI-Generated Job Posts" (Wiles and Horton)

Draft of September 4, 2026 (earlier title "Generative AI and Labor Market Matching Efficiency").

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds the code of one improvement made by the census of quantitative analyses of AI and the US economy.
It holds code, notes and a test only, and no data.

| Folder | What it holds | Who wrote it |
|---|---|---|
| `original/` | A README: the authors published no code or data, and where we looked | (nothing of the authors' to copy) |
| `improved/` | Python code from the raw records to Table 3, every unstated choice a switch, a check from the counts the paper prints, and a test on made-up files | the census project |

## How to get the data

The experiment ran inside an online labor market that the paper does not name. Its records are not public, and no public data can replace them.
Access needs the agreement of the platform and the authors. `improved/out/layout.md` states the five tables the code expects.

## Running

Python 3 with pandas, numpy and scipy (statsmodels for the test only). From `improved/`:

    python3 code/check_from_counts.py out/checks.txt   # Table 3, column 1, from the printed counts
    python3 test/run_test.py                           # made-up files, execution test only

With the platform's records: `code/build_outcomes.py`, then `code/table3.py` (see `improved/README.md`).
