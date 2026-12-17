"""Plotly figure builders. Pure functions: results in, figure out. No Streamlit here."""
from dataclasses import replace

import plotly.graph_objects as go

from roi import MONTHS, breakeven_resolution_rate, calculate

# Colors follow the entity, never the rank: a scenario keeps its color everywhere.
SCENARIO_COLORS = {"Conservative": "#257de0", "Expected": "#f47230", "Optimistic": "#00b894"}
BENEFIT_COLORS = {"hard": "#257de0", "soft": "#8dbdf0", "tool": "#c6def7"}
COST_COLOR = "#8a8a8a"
BEFORE_COLOR, AFTER_COLOR = "#b4b8bd", "#257de0"
INK, INK_MUTED, GRID = "#191919", "#666666", "#e6e6e6"


def _style(fig: go.Figure, height: int = 380) -> go.Figure:
    fig.update_layout(
        template=None,
        height=height,
        paper_bgcolor="white",
        plot_bgcolor="white",
        font=dict(family="Inter, system-ui, sans-serif", size=13, color=INK),
        margin=dict(l=10, r=10, t=90, b=10),
        legend=dict(orientation="h", y=1.02, yanchor="bottom", x=0, font=dict(color=INK)),
        hoverlabel=dict(bgcolor="white", font_color=INK),
    )
    fig.update_xaxes(showgrid=False, linecolor=GRID, tickfont=dict(color=INK_MUTED))
    fig.update_yaxes(gridcolor=GRID, zeroline=False, tickfont=dict(color=INK_MUTED))
    return fig


def cumulative_chart(results: dict) -> go.Figure:
    """Cumulative net value by month, one line per scenario. Crossing zero = payback."""
    fig = go.Figure()
    months = list(range(MONTHS + 1))
    for name, res in results.items():
        color = SCENARIO_COLORS[name]
        fig.add_trace(go.Scatter(
            x=months, y=res.cumulative_net, name=name, mode="lines",
            line=dict(color=color, width=2),
            hovertemplate="%{y:$,.0f}<extra>" + name + "</extra>",
        ))
        if res.payback_months is not None:
            fig.add_trace(go.Scatter(
                x=[res.payback_months], y=[res.cumulative_net[res.payback_months]],
                mode="markers", showlegend=False, hoverinfo="skip",
                marker=dict(color=color, size=10, line=dict(color="white", width=2)),
            ))
    fig.add_hline(y=0, line=dict(color=INK_MUTED, width=1, dash="dot"),
                  annotation_text="Break-even", annotation_position="bottom right",
                  annotation_font=dict(color=INK_MUTED, size=12))
    fig.update_layout(hovermode="x unified", title=dict(text="Cumulative net value", x=0, y=0.97, yanchor="top", font=dict(size=14)))
    fig.update_xaxes(title="Months after go-live", dtick=6)
    fig.update_yaxes(tickprefix="$", tickformat=",.0f")
    return _style(fig)


def benefit_cost_chart(result) -> go.Figure:
    """Per year: benefits (stacked by type) next to costs."""
    labels = [f"Year {y.year}" for y in result.years]
    fig = go.Figure()
    for key, name in (("hard", "Technician time saved"), ("soft", "End-user time saved"), ("tool", "Retired tool")):
        values = [getattr(y, f"{key}_savings" if key != "tool" else "tool_savings") for y in result.years]
        fig.add_trace(go.Bar(x=labels, y=values, name=name, offsetgroup="benefit",
                             marker=dict(color=BENEFIT_COLORS[key], line=dict(color="white", width=2)),
                             hovertemplate="%{y:$,.0f}<extra>" + name + "</extra>"))
    fig.add_trace(go.Bar(x=labels, y=[y.cost for y in result.years], name="TicketPilot cost",
                         offsetgroup="cost", marker=dict(color=COST_COLOR),
                         hovertemplate="%{y:$,.0f}<extra>TicketPilot cost</extra>"))
    fig.update_layout(barmode="stack", bargap=0.35,
                      title=dict(text=f"Benefit vs. cost by year ({result.scenario})", x=0, y=0.97, yanchor="top", font=dict(size=14)))
    fig.update_yaxes(tickprefix="$", tickformat=",.0f")
    return _style(fig)


def sensitivity_chart(customer, assumptions, pricing) -> go.Figure:
    """3-year net value as the product's resolution rate changes. Answers: what must be true?"""
    rates = [i / 20 for i in range(21)]
    nets = [calculate(customer, replace(assumptions, resolution_rate=r), pricing).net_value for r in rates]
    fig = go.Figure(go.Scatter(x=rates, y=nets, mode="lines", line=dict(color=SCENARIO_COLORS["Expected"], width=2),
                               hovertemplate="Resolution %{x:.0%}: %{y:$,.0f}<extra></extra>", showlegend=False))
    fig.add_hline(y=0, line=dict(color=INK_MUTED, width=1, dash="dot"))
    fig.add_trace(go.Scatter(
        x=[assumptions.resolution_rate],
        y=[calculate(customer, assumptions, pricing).net_value],
        mode="markers", showlegend=False, hoverinfo="skip",
        marker=dict(color=SCENARIO_COLORS["Expected"], size=11, line=dict(color="white", width=2))))
    be = breakeven_resolution_rate(customer, assumptions, pricing)
    if be is not None:
        fig.add_vline(x=be, line=dict(color=INK_MUTED, width=1, dash="dot"),
                      annotation_text=f"Break-even at {be:.0%}", annotation_position="top left",
                      annotation_font=dict(color=INK_MUTED, size=12))
    fig.update_layout(title=dict(text="3-year net value vs. how well TicketPilot resolves tickets", x=0, y=0.97, yanchor="top", font=dict(size=14)))
    fig.update_xaxes(title="Share of automatable tickets resolved", tickformat=".0%")
    fig.update_yaxes(tickprefix="$", tickformat=",.0f")
    _style(fig, 340)
    fig.update_layout(margin=dict(l=10, r=10, t=50, b=10))
    return fig


def queue_chart(before: dict, after: dict) -> go.Figure:
    """Monthly tickets by category, before vs. after (demo step 3)."""
    cats = list(before)[::-1]
    fig = go.Figure()
    fig.add_trace(go.Bar(y=cats, x=[before[c] for c in cats], name="Before", orientation="h",
                         marker=dict(color=BEFORE_COLOR), hovertemplate="%{x:,.0f} tickets<extra>Before</extra>"))
    fig.add_trace(go.Bar(y=cats, x=[after[c] for c in cats], name="With TicketPilot", orientation="h",
                         marker=dict(color=AFTER_COLOR), hovertemplate="%{x:,.0f} tickets<extra>With TicketPilot</extra>"))
    fig.update_layout(barmode="group", bargap=0.3, title=dict(text="Tickets per month by category (synthetic data)", x=0, y=0.97, yanchor="top", font=dict(size=14)))
    fig.update_xaxes(showgrid=True, gridcolor=GRID)
    fig.update_yaxes(showgrid=False)
    return _style(fig, 420)


def mix_chart(mix: dict, automatable: set) -> go.Figure:
    """Ticket mix, with the automatable categories highlighted (demo step 1)."""
    cats = list(mix)[::-1]
    colors = [AFTER_COLOR if c in automatable else BEFORE_COLOR for c in cats]
    fig = go.Figure(go.Bar(y=cats, x=[mix[c] for c in cats], orientation="h", marker=dict(color=colors),
                           text=[f"{mix[c]:,.0f}" for c in cats], textposition="outside", cliponaxis=False,
                           textfont=dict(color=INK), hovertemplate="%{x:,.0f} tickets/month<extra></extra>"))
    fig.update_layout(bargap=0.3, title=dict(text="Where Maya's tickets come from (synthetic data, blue = repetitive)", x=0, y=0.97, yanchor="top", font=dict(size=14)))
    fig.update_xaxes(showgrid=False, showticklabels=False)
    fig.update_yaxes(showgrid=False)
    return _style(fig, 380)
