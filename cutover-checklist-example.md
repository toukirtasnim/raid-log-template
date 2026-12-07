# Cutover Checklist — Example: Project Starfruit

All names, companies, dates and figures in this example are fictional, created only to show how the template works.

Example week: the week of 2026-12-07. Go-live night for Project Starfruit, the launch of a loyalty app for Starfruit Grocers, Friday 2026-12-11 from 22:00 to Saturday 2026-12-12 at 00:30. The same project, people and IDs run through every example in this pack.

| Step | Time | Task | Owner | Backup owner | Dependency | Verification | Rollback | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-11 22:00 | Freeze new loyalty-app sign-ups | Maya Chen | Omar Haddad | None | The sign-up button shows the freeze message | Reopen sign-ups | Done |
| 2 | 2026-12-11 22:30 | Back up the customer database | Omar Haddad | Lena Fischer | None | The backup file exists and restores in the test shop | Restore from the previous backup | Done |
| 3 | 2026-12-11 23:00 | Deploy the Project Starfruit loyalty-app release for Starfruit Grocers | Lena Fischer | Tom Okafor | R-01 | The app version number matches the release note | Roll back to the previous release | In Progress |
| 4 | 2026-12-11 23:30 | Run the smoke tests | Tom Okafor | Maya Chen | TC-01 | All smoke tests pass | Stop the launch and keep the old till flow | Not started |
| 5 | 2026-12-12 00:00 | Switch on loyalty points at the tills | Maya Chen | Omar Haddad | R-04 | A test purchase awards points within five minutes | Switch points off and use printed vouchers | Not started |
| 6 | 2026-12-12 00:30 | Confirm the launch with the pilot shop | Tom Okafor | Lena Fischer | TC-06 | The pilot shop confirms points, vouchers and sign-ups work | Keep the old till flow until the morning check | Not started |

Notes on the example: step 3 depends on risk R-01, step 4 on test case TC-01, step 5 on dependency R-04 and step 6 on test case TC-06. Steps 1 and 2 are done; step 3 is in progress; steps 4 to 6 have not started.
