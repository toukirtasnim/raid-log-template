# Cutover Checklist — Blank

The hour-by-hour go-live runbook. One row per step, in the order it runs on the night.

## Columns

- **Step** — the step number, in run order.
- **Time** — when the step runs, as YYYY-MM-DD HH:MM.
- **Task** — what happens, in plain words.
- **Owner** — the person who runs the step.
- **Backup owner** — the person who runs it if the owner is not available.
- **Dependency** — what must be true first: None, or a linked ID such as R-01 or TC-01.
- **Verification** — how you know the step worked.
- **Rollback** — what to do if the step fails.
- **Status** — Not started, In Progress, Done or Blocked.

## Runbook

| Step | Time | Task | Owner | Backup owner | Dependency | Verification | Rollback | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
