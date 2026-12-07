# UAT Tracker — Example: Project Starfruit

All names, companies, dates and figures in this example are fictional, created only to show how the template works.

Example week: the week of 2026-12-07. User acceptance testing for Project Starfruit, the launch of a loyalty app for Starfruit Grocers. The same project, people and IDs run through every example in this pack. Tested by Maya Chen, Omar Haddad, Lena Fischer and Tom Okafor.

## Test cases

| ID | Scenario | Steps | Expected | Actual | Result | Defect ID | Retest | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-01 | Sign up in the loyalty app for Starfruit Grocers (Project Starfruit) | Open the app; enter a name and phone number; confirm the welcome screen. | A new loyalty account is created and the welcome screen shows 0 points. | Account created; welcome screen shows 0 points. | Pass |  | Not needed | Run by Maya Chen. |
| TC-02 | Earn points after payment | Buy groceries at the pilot till; pay; open the app. | Points for the purchase appear in the app within five minutes. | Points did not appear until the next day. | Fail | DEF-01 | Pass | Fixed by Omar Haddad; retested by Lena Fischer. |
| TC-03 | Redeem a voucher at the till | Open a voucher in the app; show it at the till; pay. | The voucher value comes off the bill and the voucher shows as used. | Voucher came off the bill and shows as used. | Pass |  | Not needed | Run by Tom Okafor. |
| TC-04 | Check a printed voucher expiry date | Print a voucher at the pilot till; read the expiry date. | The expiry date is one month after the print date. | The expiry date is one month after the print date. | Pass |  | Not needed | Expiry correct on the reprint; the pilot batch reprint is still open, see R-06. Run by Lena Fischer. |
| TC-05 | Use the app without a phone signal | Switch the phone to flight mode; open the app; show the loyalty card. | The loyalty card shows without a signal. | Loyalty card shows without a signal. | Pass |  | Not needed | Run by Maya Chen. |
| TC-06 | Check the launch-day sign-up flow | Sign up a new shopper at the pilot till; confirm the welcome points. | Sign-up completes at the till and welcome points appear. | Sign-up completes and welcome points appear. | Pass |  | Not needed | Run by Tom Okafor. |

## Defect log

| Defect ID | Test case | Summary | Severity | Status | Owner |
| --- | --- | --- | --- | --- | --- |
| DEF-01 | TC-02 | Points do not appear within five minutes of payment | High | Closed | Omar Haddad |

## Sign-off

- Pass rate needed to sign off: at least 95% Pass, counting retests.
- Total test cases: 6
- Passed on the first run: 5
- Pass rate on the first run: 83%
- Passed after retest: 6
- Final pass rate: 100%
- Open defects: 0
- Signed off by: Maya Chen
- Sign-off date: 2026-12-11

TC-02 failed on the first run, raised defect DEF-01, was fixed by Omar Haddad and passed on retest. That is the one failed and retested case in this example.
