# TicketPilot: Guided Demo and ROI Calculator

An interactive sales-engineering demo and business-case calculator for **TicketPilot**, a fictional AI assistant that resolves repetitive IT helpdesk tickets (password resets, MFA, access requests, how-to questions) before they reach a technician.

> TicketPilot is fictional. Product behavior and pricing are illustrative. Benchmark inputs are sourced in [ASSUMPTIONS.md](ASSUMPTIONS.md).

**Live demo:** _add your Streamlit Community Cloud link here after deploying_

## What it does

- **Guided demo (5 steps):** the customer's problem, TicketPilot in action (scripted chats), the impact on a synthetic ticket queue, the business case, and discovery questions with a suggested pilot.
- **ROI calculator:** the customer enters their own numbers and gets 3-year net value, ROI, payback month, and steady-state annual benefit under Conservative, Expected, and Optimistic scenarios.
- **"What must be true" analysis:** the minimum resolution rate at which TicketPilot breaks even.
- **Skeptic-friendly toggles:** turn off end-user time savings to see only technician and tool savings. Every assumption is editable.
- **One-page business case** the buyer can download, forward, and print to PDF.

## How the model works

1. All tickets → repetitive tickets → resolved by TicketPilot → minus those that come back as a human ticket.
2. Technician savings = deflected tickets × handle time × loaded hourly cost × share that becomes real cash.
3. End-user savings = deflected tickets × minutes saved × employee loaded cost × share a CFO would count.
4. Costs = platform fee + per-employee fee + one-time implementation. Benefits ramp up over 3 years.
5. ROI = (total benefit − total cost) ÷ total cost. Payback = first month cumulative net value is non-negative.

At the defaults (1,000 employees, Expected scenario) the model shows about $24.7k per year of steady-state benefit, a 93% 3-year ROI, and payback in month 11. At 200 employees the Expected case does not pay back, because the fixed platform fee outweighs the savings. The app says so rather than hiding it.

## Run it

```bash
pip install -r requirements.txt
streamlit run app.py
```

Run the tests:

```bash
pip install -r requirements-dev.txt
pytest
```

## Project layout

| File | Role |
|---|---|
| `roi.py` | Pure calculation logic: dataclasses, scenarios, payback, break-even. No UI. |
| `test_roi.py` | 12 tests, including a hand-checked calculation. |
| `charts.py` | Plotly figure builders. |
| `content.py` | Demo scripts, synthetic ticket mix, discovery questions, one-pager template. |
| `app.py` | Streamlit interface. |
| `ASSUMPTIONS.md` | Every input with its source, or labeled as our own assumption. |

## Design decisions

- **Conservative by construction.** Savings count technician labor only, not facilities or management overhead. Tickets that return are removed. Only part of freed time is counted as cash.
- **Hard and soft savings are separate** so a finance reader can discard the soft number.
- **Calculation logic is separate from the UI** so it can be tested on its own.

## Limitations

- Product behavior is simulated. There is no live model.
- Benchmarks are public figures. Real deployments should replace them with the customer's own data.
- Several benchmarks come from secondary sources; see the quality column in ASSUMPTIONS.md.
- No discounting (NPV) and no seasonality.
