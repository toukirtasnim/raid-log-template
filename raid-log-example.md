# RAID Log — Example: Project Starfruit

All names, companies, dates and figures in this example are fictional, created only to show how the template works.

Example week: the week of 2026-12-07. Project Starfruit is the launch of a loyalty app for Starfruit Grocers. The same project, people and IDs run through every example in this pack.

RAID means Risks, Assumptions, Issues and Dependencies. **D means Dependencies.** Decisions live in the separate decision log, never in the RAID log.

| ID | Type | Title | Description | Owner | Impact (1-5) | Probability (1-5) | Score | RAG | Status | Next action | Due date | Last reviewed | Linked IDs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R-01 | Risk | Loyalty app crashes at peak checkout load | Project Starfruit: the loyalty app for Starfruit Grocers slows and times out when Saturday checkout peaks; the load test has not yet run at twice the expected peak. | Maya Chen | 4 | 4 | 16 | Red | Open | Run the load test at twice the expected peak and record the result | 2026-12-09 | 2026-12-07 | D-01 |
| R-02 | Issue | Loyalty points do not appear after payment | In the test shop, points earned at the till do not appear in the app until the next day; shoppers see a zero balance at the till. | Omar Haddad | 3 | 5 | 15 | Red | Closed | Verify the fix at go-live and confirm points appear within five minutes of payment | 2026-12-08 | 2026-12-06 | TC-02 |
| R-03 | Assumption | Shoppers will use the app at the till | Project Starfruit assumes most shoppers will open the loyalty app at the till; if few do, till staff will need a printed fallback. | Lena Fischer | 2 | 3 | 6 | Green | Open | Check app opens at the till in the pilot shop and record the share of shoppers who open it | 2026-12-11 | 2026-12-07 | D-03 |
| R-04 | Dependency | Payment provider must confirm the new loyalty feed | The loyalty feed depends on the payment provider confirming the new format before go-live; the app cannot award points without it. | Tom Okafor | 4 | 3 | 12 | Amber | In Progress | Chase the payment provider confirmation in writing and record the date | 2026-12-10 | 2026-12-05 | D-02 |
| R-05 | Risk | Pilot shop staff are not trained on the app | Staff in the pilot shop have not yet had the short training session on the loyalty app; untrained staff slow the queue. | Maya Chen | 2 | 2 | 4 | Green | Closed | Run the training session and confirm every till shift has one trained member | 2026-12-04 | 2026-12-07 |  |
| R-06 | Issue | Loyalty vouchers print with the wrong expiry date | Printed vouchers from the pilot till show an expiry date one month too early; shoppers may lose vouchers they should still hold. | Omar Haddad | 5 | 2 | 10 | Amber | Open | Correct the voucher expiry date and reprint the pilot batch | 2026-12-09 | 2026-12-07 | TC-04 |

Notes on the example: R-01 is the top risk and is decided in D-01. R-02 is the issue found by test case TC-02. R-04 is the dependency decided in D-02. R-05 is already closed. R-06 is the voucher issue tested again in TC-04.
