# TicketPilot ROI: Assumptions and Sources

TicketPilot is a fictional product. Every number below is either a sourced benchmark or labeled as our own assumption. Edit any of them in the app.

## Customer inputs (defaults come from public benchmarks)

| Input | Default | Source | Quality |
|---|---|---|---|
| Technician wage | $29.01/hr (= $60,340 / 2,080 h) | [BLS Occupational Outlook Handbook](https://www.bls.gov/ooh/computer-and-information-technology/computer-support-specialists.htm): median pay, computer user support specialists, May 2024 | Primary |
| Benefits multiplier | 1.43 (wages are ~70% of total compensation) | [BLS Employer Costs for Employee Compensation, June 2026](https://www.bls.gov/news.release/PDF/ecec.pdf) | Primary |
| Employee loaded hourly cost | $46.89/hr | Same BLS release: private industry total compensation per hour worked | Primary |
| Tickets per employee per month | 2.2 | [HDI/MetricNet](https://www.thinkhdi.com/library/supportworld/2019/metric-of-month-roi-support-part-2): one desk moved from 2.6 to 2.2 | Single example, not an industry average. Replace with the customer's real number. |
| Handle time per ticket | 10 min | MetricNet average service desk handle time of 8.6 min, via [eesel](https://www.eesel.ai/blog/cost-per-ticket-benchmarks); median 11 min for account tickets in a ControlUp study, via [Redmond Mag](https://redmondmag.com/articles/2026/11/04/sign-in-problems-account-for-issues.aspx) | Secondary. We use a figure between the two. |

## Scenario assumptions

| Assumption | Conservative | Expected | Optimistic | Basis |
|---|---|---|---|---|
| Automatable share of all tickets | 25% | 35% | 45% | Gartner (via [N-able](https://www.n-able.com/blog/self-service-password-reset)): password resets are 20-50% of tickets. A [Gartner Peer Community poll](https://gartner.com/peer-community/poll/percentage-help-desk-calls-password-mfa-related) (n=249) found most desks report under 20% for password/MFA alone. ControlUp reports sign-in issues up to 53% ([VMblog](https://vmblog.com/news/controlup-research-sign-in-issues-account-for-up-to-53-of-help-desk-tickets/)). We add access requests and how-to questions on top. |
| Resolution rate on automatable tickets | 30% | 45% | 60% | Oracle IT went from 10% to 25% of tickets deflected with a generative AI bot ([Oracle](https://www.oracle.com/customers/oracle-it/)). Freshworks reports 65.7% for its AI agent, which is a vendor claim ([Freshworks](https://www.freshworks.com/theworks/employee-experience/freshservice-benchmark-2025-takeaways/)). A median of about 41% tier-1 deflection is reported by a secondary source ([eesel citing ClarityArc](https://www.eesel.ai/blog/en/ai-ticket-reduction.md)). Our overall deflection (6% / 13% / 23% of all tickets) stays below these on purpose. |
| Recontact rate (false deflection) | 25% | 20% | 15% | Real deflection is reported to run 15-25% below dashboard deflection ([eesel citing Corebee](https://www.eesel.ai/blog/en/deflection-rate-what-is-it-and-how-to-improve-it.md)). Secondary, directional. |

## Our own assumptions (no benchmark; defend the reasoning, not a source)

| Assumption | Conservative / Expected / Optimistic | Why |
|---|---|---|
| Hard realization | 50% / 65% / 80% | Freed technician time is only cash savings if it avoids overtime, a hire, or contractor spend. The rest is redeployed to project work. |
| Soft realization | 15% / 25% / 35% | A CFO discounts "employees wasted less time." We count only a fraction. |
| End-user minutes saved per deflected ticket | 10 / 15 / 20 | Estimate of wait and downtime avoided versus an instant answer. No benchmark found. Confirm in discovery. |
| Adoption ramp, years 1 / 2 / 3 | 50-80-100% / 60-90-100% / 75-100-100% | Users do not switch to a new support channel on day one. |
| TicketPilot price | $3,000/yr platform + $0.50 per employee per month | Fictional. Not market pricing. |
| Implementation | $5,000 one time | Fictional. Not market pricing. |

## Method notes

- **Labor-only savings.** Value per deflected ticket is technician time x loaded wage: $6.91 at the defaults. Published fully loaded cost per Level 1 ticket is higher (about $15.56, MetricNet via HDI, 2016) because it includes management, facilities, and tools. Those costs do not shrink when 13% of tickets deflect, so we do not claim them.
- **Hard and soft savings are shown separately** so a finance reader can discard the soft number and still see the case.
- **Payback** is the first month in which cumulative net value, starting at minus implementation cost, turns non-negative.
- **3-year ROI** is (total benefit - total cost) / total cost. There is no discounting.
- Sources marked Secondary are blog or vendor summaries. Verify them against the original report before quoting them in an interview.
