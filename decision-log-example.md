# Decision Log — Example: Project Starfruit

All names, companies, dates and figures in this example are fictional, created only to show how the template works.

Example week: the week of 2026-12-07. Decisions for Project Starfruit, the launch of a loyalty app for Starfruit Grocers. Recorded by Maya Chen, Omar Haddad, Lena Fischer and Tom Okafor. The same project, people and IDs run through every example in this pack.

| ID | Decision | Options considered | Rationale | Decided by | Date | Review date | Linked RAID IDs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| D-01 | Launch the Project Starfruit loyalty app for Starfruit Grocers on Saturday 2026-12-12 | Launch on 2026-12-12; Delay one week to 2026-12-19; Soft launch to staff only | The peak-load risk (R-01) is covered by the load test on 2026-12-09; delaying loses the pre-holiday weekend, and a staff-only launch would not test real checkout load. | Maya Chen | 2026-12-07 | 2026-12-14 | R-01 |
| D-02 | Use the backup payment feed if confirmation is late | Wait for the payment provider; Switch to the backup feed on 2026-12-11; Launch without points | The loyalty feed depends on the provider (R-04); the backup feed is tested and keeps points working if confirmation slips. | Tom Okafor | 2026-12-08 | 2026-12-11 | R-04 |
| D-03 | Offer a printed fallback at the till | App only at the till; Printed fallback card at every till; Delay the launch until app use is proven | The plan assumes shoppers open the app at the till (R-03); a printed card keeps the launch working even if few shoppers open the app. | Lena Fischer | 2026-12-08 | 2026-12-14 | R-03 |
