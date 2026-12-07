# RAID Log — Blank

RAID means Risks, Assumptions, Issues and Dependencies. **D means Dependencies.** Decisions live in the separate decision log (`decision-log.md`), never in the RAID log.

One named owner, one next action and one due date per row. No ownerless rows, no actionless rows.

## Columns

- **ID** — a short code such as R-01. Risks, assumptions, issues and dependencies share one sequence.
- **Type** — Risk, Assumption, Issue or Dependency.
- **Title** — one line, plain words, so the row reads on its own.
- **Description** — what it is and why it matters, in one or two sentences.
- **Owner** — one named person who owns the next action.
- **Impact (1-5)** — 1 is small, 5 is severe if it happens.
- **Probability (1-5)** — 1 is unlikely, 5 is almost certain.
- **Score** — Impact times Probability. In the Excel file this is a formula.
- **RAG** — Red at 15 or more, Amber at 8 to 14, Green at 7 or less. In the Excel file this is a formula.
- **Status** — Open, In Progress or Closed.
- **Next action** — the single next step, with a named owner.
- **Due date** — when the next action is due, as YYYY-MM-DD.
- **Last reviewed** — when this row was last checked, as YYYY-MM-DD.
- **Linked IDs** — IDs this row links to, such as D-01 or TC-02. Leave blank if there is no link.

In the Excel file, Overdue and Stale are extra columns after Linked IDs. Overdue means the due date has passed and the row is not Closed. Stale means the row has not been reviewed for more than 7 days and is not Closed.

## Log

| ID | Type | Title | Description | Owner | Impact (1-5) | Probability (1-5) | Score | RAG | Status | Next action | Due date | Last reviewed | Linked IDs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
