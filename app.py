"""TicketPilot: guided demo + ROI calculator (Streamlit).

Run:  streamlit run app.py
All math lives in roi.py, all charts in charts.py, all copy in content.py.
"""
from dataclasses import replace

import streamlit as st

import charts
import content
from roi import SCENARIOS, Customer, Pricing, breakeven_resolution_rate, calculate

st.set_page_config(page_title="TicketPilot ROI", page_icon=None, layout="wide")

STEPS = ["The problem", "TicketPilot in action", "The impact", "The business case", "Next steps"]


def money(x: float) -> str:
    return f"-${abs(x):,.0f}" if x < 0 else f"${x:,.0f}"


# ----------------------------------------------------------------------------
# Sidebar: the customer's numbers (what an SE gathers in discovery)
# ----------------------------------------------------------------------------
with st.sidebar:
    st.header("Your helpdesk")
    employees = st.number_input("Employees supported", 50, 20000, 1000, step=50)
    per_emp = st.number_input("Tickets per employee per month", 0.2, 6.0, 2.2, step=0.1,
                              help="Total monthly tickets divided by employees. Ask for last quarter's average.")
    handle = st.number_input("Technician minutes per ticket", 2, 60, 10)
    wage = st.number_input("Technician hourly wage ($)", 12.0, 120.0, 29.01, step=0.5,
                           help="Default: BLS median for computer user support specialists.")
    tool_cost = st.number_input("Annual cost of a tool this would retire ($)", 0, 500000, 0, step=1000)

    st.header("Scenario")
    scenario = st.radio("Show results for", list(SCENARIOS), index=1, horizontal=False)
    include_soft = st.toggle("Include end-user time savings", value=True,
                             help="Turn off to see only technician-time and tool savings, the view a skeptical CFO prefers.")

    with st.expander("Adjust scenario assumptions"):
        base = SCENARIOS[scenario]
        k = scenario
        auto = st.slider("Repetitive share of all tickets", 0.05, 0.60, base.automatable_share, 0.01, key=f"{k}a")
        res_rate = st.slider("Resolved by TicketPilot", 0.05, 0.90, base.resolution_rate, 0.01, key=f"{k}r")
        recontact = st.slider("Come back as a human ticket", 0.0, 0.50, base.recontact_rate, 0.01, key=f"{k}c")
        hard_real = st.slider("Freed technician time that is real cash", 0.0, 1.0, base.hard_realization, 0.05, key=f"{k}h")
        soft_real = st.slider("End-user time a CFO would count", 0.0, 1.0, base.soft_realization, 0.05, key=f"{k}s")
        user_min = st.slider("End-user minutes saved per ticket", 0, 45, int(base.user_minutes_saved), key=f"{k}m")

    with st.expander("TicketPilot pricing (fictional)"):
        platform = st.number_input("Platform fee per year ($)", 0, 100000, 3000, step=500)
        per_user = st.number_input("Per employee per month ($)", 0.0, 10.0, 0.50, step=0.05)
        impl = st.number_input("Implementation, one time ($)", 0, 100000, 5000, step=500)

customer = Customer(employees=int(employees), tickets_per_employee_per_month=per_emp,
                    handle_minutes=handle, tech_hourly_wage=wage, current_tool_cost_annual=tool_cost)
pricing = Pricing(platform, per_user, impl)

assumptions = dict(SCENARIOS)
assumptions[scenario] = replace(base, automatable_share=auto, resolution_rate=res_rate, recontact_rate=recontact,
                                hard_realization=hard_real, soft_realization=soft_real, user_minutes_saved=float(user_min))
if not include_soft:
    assumptions = {n: replace(a, soft_realization=0.0) for n, a in assumptions.items()}

results = {n: calculate(customer, a, pricing, n) for n, a in assumptions.items()}
selected = results[scenario]
selected_assumptions = assumptions[scenario]
breakeven = breakeven_resolution_rate(customer, selected_assumptions, pricing)

# ----------------------------------------------------------------------------
# Header
# ----------------------------------------------------------------------------
st.title(f"{content.PRODUCT}")
st.caption(f"{content.TAGLINE}  ·  Fictional product and illustrative model; sources in the Assumptions tab.")
demo_tab, roi_tab, assumptions_tab = st.tabs(["Guided demo", "ROI calculator", "Assumptions"])


# ----------------------------------------------------------------------------
# Shared ROI summary block
# ----------------------------------------------------------------------------
def headline_metrics(res):
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("3-year net value", money(res.net_value))
    c2.metric("3-year ROI", f"{res.roi_pct:,.0f}%" if res.roi_pct is not None else "n/a")
    c3.metric("Payback", f"Month {res.payback_months}" if res.payback_months else "Beyond 3 years")
    c4.metric("Steady-state benefit / yr", money(res.steady_state_annual_benefit))
    if res.net_value < 0:
        st.warning("At these inputs TicketPilot does not pay back within 3 years. "
                   "The fixed platform fee outweighs the savings at this ticket volume or resolution rate.")


# ----------------------------------------------------------------------------
# Guided demo
# ----------------------------------------------------------------------------
with demo_tab:
    step = st.session_state.get("step", 0)
    st.progress((step + 1) / len(STEPS), text=f"Step {step + 1} of {len(STEPS)}: {STEPS[step]}")
    mix = content.ticket_mix(customer.tickets_per_month, selected_assumptions.automatable_share)
    auto_cats = set(content.AUTOMATABLE_MIX)

    if step == 0:
        st.subheader("Maya's service desk is drowning in repetitive tickets")
        st.write(f"Maya runs IT for a company of **{customer.employees:,} people**. Her team handles about "
                 f"**{customer.tickets_per_month:,.0f} tickets a month**. "
                 f"**{selected_assumptions.automatable_share:.0%}** of them are password resets, MFA problems, "
                 "access requests and how-to questions: the same answers, over and over.")
        st.plotly_chart(charts.mix_chart(mix, auto_cats), width="stretch", key="demo_mix")
        cost_each = customer.handle_minutes / 60 * customer.tech_loaded_hourly
        st.info(f"Each ticket takes a technician about {customer.handle_minutes} minutes, roughly "
                f"**{money(cost_each)}** in loaded labor, and the employee waits the whole time.")
    elif step == 1:
        st.subheader("What employees and technicians see")
        st.write("TicketPilot lives in chat. It verifies the employee, fixes what it can, "
                 "routes approvals, and hands off everything else with the context filled in.")
        choice = st.radio("Pick a conversation", list(content.CONVERSATIONS), horizontal=True)
        for role, text in content.CONVERSATIONS[choice]:
            with st.chat_message(role):
                st.write(text)
        st.caption("Scripted example for demonstration. Not a live model.")
    elif step == 2:
        st.subheader("Same month, with TicketPilot")
        removed = selected.effective_deflection_rate
        after = {c: (v * (1 - selected_assumptions.resolution_rate * (1 - selected_assumptions.recontact_rate))
                     if c in auto_cats else v) for c, v in mix.items()}
        st.plotly_chart(charts.queue_chart(mix, after), width="stretch", key="demo_queue")
        a, b = st.columns(2)
        a.metric("Tickets no longer reaching a technician", f"{selected.deflected_per_month:,.0f} / month")
        b.metric("Share of all tickets", f"{removed:.1%}")
        st.caption(f"{scenario} scenario at steady state. Tickets that come back ({selected_assumptions.recontact_rate:.0%}) "
                   "are already removed from this number, so we do not count false resolutions.")
    elif step == 3:
        st.subheader("What it is worth")
        headline_metrics(selected)
        st.plotly_chart(charts.cumulative_chart(results), width="stretch", key="demo_cum")
        st.caption("Dots mark payback. Open the ROI calculator tab to change any number.")
    else:
        st.subheader("What would we need to confirm together?")
        st.write("These six discovery questions replace the defaults in this model with your real numbers:")
        st.table({"Question": [q for q, _ in content.DISCOVERY], "Model input it sets": [i for _, i in content.DISCOVERY]})
        st.write("**Suggested next step:** a 2-week pilot on password resets and MFA only, "
                 "measuring resolution and re-contact rates against this model.")

    left, _, right = st.columns([1, 6, 1])
    if left.button("Back", disabled=step == 0):
        st.session_state.step = step - 1
        st.rerun()
    if right.button("Next", disabled=step == len(STEPS) - 1, type="primary"):
        st.session_state.step = step + 1
        st.rerun()

# ----------------------------------------------------------------------------
# ROI calculator
# ----------------------------------------------------------------------------
with roi_tab:
    st.subheader(f"{scenario} scenario")
    headline_metrics(selected)
    c1, c2 = st.columns(2)
    c1.plotly_chart(charts.cumulative_chart(results), width="stretch", key="roi_cum")
    c2.plotly_chart(charts.benefit_cost_chart(selected), width="stretch", key="roi_bc")

    st.plotly_chart(charts.sensitivity_chart(customer, selected_assumptions, pricing), width="stretch", key="roi_sens")
    if breakeven is not None:
        st.write(f"**What must be true:** TicketPilot only needs to resolve **{breakeven:.0%}** of repetitive tickets "
                 f"to break even over 3 years. This scenario assumes **{selected_assumptions.resolution_rate:.0%}**.")
    else:
        st.write("**What must be true:** at these inputs even a perfect product cannot cover its cost over 3 years.")

    st.markdown("##### All scenarios")
    table = {
        "Scenario": list(results),
        "Tickets resolved / month": [f"{r.deflected_per_month:,.0f}" for r in results.values()],
        "Share of all tickets": [f"{r.effective_deflection_rate:.1%}" for r in results.values()],
        "3-yr benefit": [money(r.total_benefit) for r in results.values()],
        "3-yr cost": [money(r.total_cost) for r in results.values()],
        "3-yr net": [money(r.net_value) for r in results.values()],
        "ROI": [f"{r.roi_pct:,.0f}%" for r in results.values()],
        "Payback": [f"Month {r.payback_months}" if r.payback_months else "None" for r in results.values()],
    }
    st.dataframe(table, hide_index=True, width="stretch")

    st.download_button("Download one-page business case (HTML)",
                       content.one_pager_html(customer, selected, scenario, pricing, include_soft, breakeven),
                       file_name="ticketpilot_business_case.html", mime="text/html")

# ----------------------------------------------------------------------------
# Assumptions
# ----------------------------------------------------------------------------
with assumptions_tab:
    st.subheader("How the model works")
    st.markdown(f"""
1. **Funnel:** all tickets → repetitive tickets ({selected_assumptions.automatable_share:.0%}) →
   resolved by TicketPilot ({selected_assumptions.resolution_rate:.0%}) → minus those that come back ({selected_assumptions.recontact_rate:.0%}).
2. **Technician savings:** deflected tickets × minutes × loaded hourly cost ({money(customer.tech_loaded_hourly)}/hr) ×
   share that is real cash ({selected_assumptions.hard_realization:.0%}).
3. **End-user savings:** deflected tickets × minutes saved × employee loaded cost × share a CFO would count ({selected_assumptions.soft_realization:.0%}).
4. **Costs:** platform fee + per-employee fee + one-time implementation (fictional pricing).
5. **Adoption ramp:** year 1 earns {selected_assumptions.ramp[0]:.0%}, year 2 {selected_assumptions.ramp[1]:.0%}, year 3 {selected_assumptions.ramp[2]:.0%} of steady-state value.
6. **ROI** = (total benefit − total cost) ÷ total cost over 3 years. No discounting.
""")
    try:
        with open("ASSUMPTIONS.md", encoding="utf-8") as f:
            st.markdown(f.read())
    except OSError:
        st.info("ASSUMPTIONS.md not found next to app.py.")
