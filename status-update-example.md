# Status Update — Example: Project Starfruit

All names, companies, dates and figures in this example are fictional, created only to show how the template works.

Example week: the week of 2026-12-07, week ending Friday 2026-12-11. Project Starfruit is the launch of a loyalty app for Starfruit Grocers.

## RAG

Amber. The launch is on track for Saturday 2026-12-12, held back by one open dependency and one open issue.

## Milestones

- Load test for the peak-load risk R-01 runs on 2026-12-09, owned by Maya Chen.
- UAT finished on 2026-12-11: 5 of 6 test cases passed on the first run, 6 of 6 after retest.
- Go-live night runs Friday 2026-12-11 from 22:00, led by Maya Chen with Omar Haddad, Lena Fischer and Tom Okafor.

## Risks

- R-01 (Red): the loyalty app may crash at peak checkout load. Next action: load test on 2026-12-09.
- R-04 (Amber): the payment provider has not yet confirmed the new loyalty feed. Next action: chase the confirmation in writing, owned by Tom Okafor.

## Issues

- R-02 (Red): loyalty points do not appear after payment. Found by test case TC-02; fix done, retested and passed (TC-02 / DEF-01).
- R-06 (Amber): loyalty vouchers print with the wrong expiry date. Reprint of the pilot batch is still open.

## Decisions needed

- D-01 decided: launch on Saturday 2026-12-12.
- D-02 decided: use the backup payment feed if the provider confirmation is late.
- No new decision is needed this week.

## Next week

- Go-live night on 2026-12-11 from 22:00, then the morning check on 2026-12-12.
- Review decisions D-01 and D-03 on 2026-12-14.
- Next weekly review on 2026-12-14, led by Maya Chen.
