# Input layout expected by code/build_outcomes.py

Page numbers are those of the PDF of the draft of September 4, 2026. The records are
the platform's (an online labor market the paper does not name, PDF p. 7). Five CSV files in one folder.
Times are timestamps readable by pandas (for example 2023-06-07 14:03:00), all in one time zone.

## allocations.csv: one row per employer allocated to the experiment
- employer_id (integer or text, unique): the employer account. Allocation is once per account, at the first
  click on "Post a job"; later attempts keep the assignment (PDF p. 9).
- allocated_at (timestamp): the moment of allocation, June 7 to July 20, 2023 (PDF p. 9).
- treatment (0 or 1): 1 if assigned the AI draft offer (PDF p. 9; 90,048 treated, 90,276 control).
- country (text, not used by Table 3): the country given at registration (PDF pp. 7 and 9).

## job_posts.csv: one row per job post submitted
- post_id (unique), employer_id.
- submitted_at (timestamp): when the employer presses "submit" (PDF p. 13).
- spam (0 or 1, may be empty): the platform's spam flag, used only with --spam drop (PDF p. 72 gives
  the rule for the pilot only).

## applications.csv: one row per application
- application_id, post_id, applied_at (timestamp). Counted within 14 days of the posting date (PDF p. 12).

## offers.csv: one row per offer made by an employer
- offer_id, employer_id, post_id, offered_at (timestamp), accepted (0 or 1, used by Table 4 only).

## hires.csv: one row per hire (contract started)
- contract_id, employer_id, post_id, started_at (timestamp).

## Output of build_outcomes.py (one row per allocated employer)
employer_id, treatment, job_posted, num_apps, makes_offer, hired (Table 3 note, PDF p. 26).

A file whose first line starts with "MADE UP" is read past that line, and every output made from it carries the
line "MADE UP, FOR EXECUTION ONLY".
