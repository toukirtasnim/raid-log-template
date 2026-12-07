# Weekly Review — 15 Minutes

The routine that keeps the RAID log alive. RAID means Risks, Assumptions, Issues and Dependencies. **D means Dependencies.** Decisions live in the separate decision log, never in the RAID log.

Do this once a week, in the example week of 2026-12-07 on Friday 2026-12-11, and take no more than 15 minutes.

## The routine

1. **Close or re-date overdue rows.** Open `raid-log.xlsx` and sort by the Overdue column. For each overdue row, either close it if the work is done, or set a new due date and a new next action. Never leave an overdue row untouched.
2. **Re-score anything whose Impact or Probability changed.** If a risk grew or shrank this week, change its Impact or Probability. The Score and RAG update themselves.
3. **Review stale rows.** Sort by the Stale column. Any row not reviewed for more than 7 days gets a fresh look: is it still true, still owned, still needed? Update Last reviewed to today.
4. **Promote new issues from the week.** Anything that broke, blocked or surprised the team this week becomes a new row, with one owner, one next action and one due date.
5. **Update the status update.** Copy the Red and Amber rows, the open issues and the decisions needed into `status-update.md`. That is the week's status update, done.

## What the flags mean

- **Overdue:** the due date has passed and the Status is not Closed.
- **Stale:** the row has not been reviewed for more than 7 days and the Status is not Closed.
- **Red:** Score 15 or more. **Amber:** Score 8 to 14. **Green:** Score 7 or less.

## The weekly review in 3 lines

Close or re-date what is overdue, re-score what changed, and review what went stale. Add the week's new issues. Write the status update from the log.
