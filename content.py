"""Words and synthetic data for the demo. All of it is fictional or illustrative."""
from html import escape

PRODUCT = "TicketPilot"
TAGLINE = "An AI assistant that resolves the repetitive IT tickets before they reach your team."

# Illustrative ticket mix. Shares of ALL tickets; the repetitive ones sum to the model's
# "automatable share" for the Expected scenario (35%).
AUTOMATABLE_MIX = {"Password reset / lockout": 0.175, "MFA enrollment & reset": 0.070,
                   "Access requests": 0.070, "How-to questions": 0.035}
OTHER_MIX = {"Network / VPN": 0.20, "Software installs": 0.17, "Hardware": 0.15, "Everything else": 0.125}


def ticket_mix(tickets_per_month: float, automatable_share: float) -> dict:
    """Split monthly tickets into categories. Repetitive categories sum to automatable_share."""
    auto_total = sum(AUTOMATABLE_MIX.values())
    other_total = sum(OTHER_MIX.values())
    mix = {k: tickets_per_month * automatable_share * v / auto_total for k, v in AUTOMATABLE_MIX.items()}
    mix.update({k: tickets_per_month * (1 - automatable_share) * v / other_total for k, v in OTHER_MIX.items()})
    return mix


CONVERSATIONS = {
    "Password reset (resolved)": [
        ("user", "I'm locked out of my laptop after the weekend."),
        ("assistant", "Sorry about that, Jordan. I can unlock your account. To verify it's you, I've sent a push to your registered phone. Can you approve it?"),
        ("user", "Approved."),
        ("assistant", "Verified. Your account is unlocked and I've sent a temporary password to your phone. You'll be asked to set a new one at sign-in. Anything else?"),
        ("user", "No, thanks."),
        ("assistant", "Done. Ticket closed automatically. Resolution time: 1 min 40 s, no technician involved."),
    ],
    "Access request (routed)": [
        ("user", "I need access to the Finance shared drive."),
        ("assistant", "I can request that. Access to Finance needs your manager's approval, so I've sent Priya a one-click approval. I'll apply the access the moment she approves."),
        ("assistant", "Update: Priya approved. You now have read access to Finance. It may take up to 5 minutes to appear."),
    ],
    "Laptop won't boot (escalated)": [
        ("user", "My laptop shows a black screen and won't turn on."),
        ("assistant", "That sounds like a hardware issue, which I can't fix remotely. I'll hand this to a technician now with what we've tried so you don't repeat yourself."),
        ("assistant", "Ticket #4821 created for the Desktop team: black screen on startup, no power LED, charger confirmed working. Marcus will contact you within 2 business hours."),
    ],
}

DISCOVERY = [
    ("How many employees do you support, and how many tickets a month?", "Employees, tickets per employee"),
    ("What do the top 10 ticket categories look like?", "Automatable share"),
    ("How long does a technician spend on a typical password or access ticket?", "Handle time"),
    ("When time frees up, does it avoid a hire, overtime, or contractor spend, or does the team absorb other work?", "Hard realization"),
    ("What do you use today for chat or self-service, and when does it renew?", "Retired tool cost"),
    ("Who signs off on a purchase like this, and what payback period do they expect?", "Economic buyer, payback target"),
]


def one_pager_html(customer, result, scenario: str, pricing, include_soft: bool, breakeven) -> str:
    """A printable summary the champion can forward. Open in a browser, then print to PDF."""
    def money(x):
        return f"-${abs(x):,.0f}" if x < 0 else f"${x:,.0f}"

    payback = f"Month {result.payback_months}" if result.payback_months else "Not within 3 years"
    rows = "".join(
        f"<tr><td>Year {y.year}</td><td>{money(y.hard_savings)}</td><td>{money(y.soft_savings)}</td>"
        f"<td>{money(y.tool_savings)}</td><td>{money(y.cost)}</td><td>{money(y.net)}</td></tr>"
        for y in result.years)
    roi = f"{result.roi_pct:,.0f}%" if result.roi_pct is not None else "n/a"
    be = f"{breakeven:.0%}" if breakeven is not None else "not reachable"
    soft_note = "" if include_soft else "<p><em>Soft savings (end-user time) are excluded from this view.</em></p>"
    return f"""<!doctype html><html><head><meta charset="utf-8"><title>{PRODUCT} business case</title>
<style>body{{font-family:system-ui,sans-serif;max-width:760px;margin:32px auto;color:#191919;line-height:1.5}}
h1{{margin-bottom:0}}.sub{{color:#666;margin-top:4px}}.kpis{{display:flex;gap:12px;margin:20px 0}}
.kpi{{flex:1;border:1px solid #e6e6e6;border-radius:8px;padding:12px}}.kpi b{{display:block;font-size:22px}}
table{{border-collapse:collapse;width:100%}}td,th{{border-bottom:1px solid #e6e6e6;padding:6px 8px;text-align:right}}
td:first-child,th:first-child{{text-align:left}}small{{color:#666}}</style></head><body>
<h1>{PRODUCT} business case</h1><p class="sub">{escape(scenario)} scenario for {customer.employees:,} employees. Illustrative model; {PRODUCT} is a fictional product.</p>
<div class="kpis"><div class="kpi"><small>3-year net value</small><b>{money(result.net_value)}</b></div>
<div class="kpi"><small>3-year ROI</small><b>{roi}</b></div>
<div class="kpi"><small>Payback</small><b>{payback}</b></div>
<div class="kpi"><small>Break-even resolution rate</small><b>{be}</b></div></div>
<p>With {customer.tickets_per_month:,.0f} tickets a month, about {result.deflected_per_month:,.0f} per month
({result.effective_deflection_rate:.1%} of all tickets) are resolved without a technician at steady state.</p>
<table><tr><th></th><th>Technician time</th><th>End-user time</th><th>Retired tool</th><th>Cost</th><th>Net</th></tr>{rows}</table>
{soft_note}<h3>Key assumptions</h3><ul>
<li>Technician time is valued at ${customer.tech_loaded_hourly:,.2f}/hr fully loaded (BLS wage x benefits multiplier).</li>
<li>Only part of freed technician time is counted as cash savings; the rest is redeployed.</li>
<li>Tickets that come back as a human ticket are removed from the savings.</li>
<li>Adoption ramps over three years; year 1 earns only part of steady-state value.</li>
<li>Price: ${pricing.platform_fee_annual:,.0f}/yr platform + ${pricing.per_employee_per_month:.2f} per employee per month + ${pricing.implementation_one_time:,.0f} implementation (fictional).</li></ul>
<p><small>Sources and full assumptions: see ASSUMPTIONS.md in the project repository.</small></p></body></html>"""
