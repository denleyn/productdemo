"""TicketPilot ROI model.

Pure calculation logic: no UI, no file or network access. The Streamlit app
imports everything from here, so the math can be tested on its own.

TicketPilot is a fictional product. Pricing and the realization / ramp
assumptions are editable inputs, not market facts. Benchmark-backed inputs
are documented in ASSUMPTIONS.md.
"""
from dataclasses import dataclass, replace
from typing import Optional

HORIZON_YEARS = 3
MONTHS = HORIZON_YEARS * 12


# ---------------------------------------------------------------------------
# Inputs
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Customer:
    """Facts about the buyer's helpdesk. In the app, the customer enters these."""

    employees: int = 1000
    tickets_per_employee_per_month: float = 2.2
    handle_minutes: float = 10.0            # technician time per ticket
    tech_hourly_wage: float = 29.01         # BLS median, computer user support specialists
    benefits_multiplier: float = 1.43       # wages are ~70% of total comp (BLS ECEC)
    employee_loaded_hourly: float = 46.89   # BLS ECEC, private industry total comp per hour
    current_tool_cost_annual: float = 0.0   # existing tool TicketPilot would retire

    @property
    def tech_loaded_hourly(self) -> float:
        return self.tech_hourly_wage * self.benefits_multiplier

    @property
    def tickets_per_month(self) -> float:
        return self.employees * self.tickets_per_employee_per_month


@dataclass(frozen=True)
class Assumptions:
    """How well the product performs and how much of the value is real. Varies by scenario."""

    automatable_share: float     # share of all tickets that are repetitive (password, access, how-to)
    resolution_rate: float       # share of automatable tickets TicketPilot fully resolves
    recontact_rate: float        # "deflected" tickets that come back as a human ticket anyway
    hard_realization: float      # share of freed technician time that becomes real cash savings
    soft_realization: float      # share of end-user time saved that a CFO would count
    user_minutes_saved: float    # end-user wait/downtime avoided per deflected ticket
    ramp: tuple = (0.6, 0.9, 1.0)  # adoption ramp: share of steady-state value in years 1, 2, 3


@dataclass(frozen=True)
class Pricing:
    """Fictional TicketPilot pricing."""

    platform_fee_annual: float = 3000.0
    per_employee_per_month: float = 0.50
    implementation_one_time: float = 5000.0


SCENARIOS = {
    "Conservative": Assumptions(0.25, 0.30, 0.25, 0.50, 0.15, 10.0, (0.5, 0.8, 1.0)),
    "Expected": Assumptions(0.35, 0.45, 0.20, 0.65, 0.25, 15.0, (0.6, 0.9, 1.0)),
    "Optimistic": Assumptions(0.45, 0.60, 0.15, 0.80, 0.35, 20.0, (0.75, 1.0, 1.0)),
}


# ---------------------------------------------------------------------------
# Outputs
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class YearResult:
    year: int                     # 1, 2, 3
    hard_savings: float
    soft_savings: float
    tool_savings: float
    subscription_cost: float
    implementation_cost: float    # one-time cost, charged in year 1 only

    @property
    def benefit(self) -> float:
        return self.hard_savings + self.soft_savings + self.tool_savings

    @property
    def cost(self) -> float:
        return self.subscription_cost + self.implementation_cost

    @property
    def net(self) -> float:
        return self.benefit - self.cost


@dataclass(frozen=True)
class Result:
    scenario: str
    deflected_per_month: float        # tickets that really stay deflected, steady state
    effective_deflection_rate: float  # deflected_per_month / all tickets
    years: tuple                      # tuple of YearResult
    cumulative_net: tuple             # month 0..36; month 0 = -implementation cost
    payback_months: Optional[int]     # first month cumulative net >= 0, else None

    @property
    def total_benefit(self) -> float:
        return sum(y.benefit for y in self.years)

    @property
    def total_cost(self) -> float:
        return sum(y.cost for y in self.years)

    @property
    def net_value(self) -> float:
        return self.total_benefit - self.total_cost

    @property
    def roi_pct(self) -> Optional[float]:
        """3-year ROI = (total benefit - total cost) / total cost, as a percentage."""
        if self.total_cost == 0:
            return None
        return self.net_value / self.total_cost * 100

    @property
    def steady_state_annual_benefit(self) -> float:
        """Annual benefit once adoption is complete (ramp = 100%)."""
        year3 = self.years[-1]
        return year3.benefit


# ---------------------------------------------------------------------------
# Calculation
# ---------------------------------------------------------------------------
def _validate(customer: Customer, a: Assumptions) -> None:
    if customer.employees <= 0:
        raise ValueError("employees must be greater than 0")
    if customer.tickets_per_employee_per_month < 0 or customer.handle_minutes < 0:
        raise ValueError("ticket volume and handle time cannot be negative")
    for name in ("automatable_share", "resolution_rate", "recontact_rate",
                 "hard_realization", "soft_realization"):
        value = getattr(a, name)
        if not 0 <= value <= 1:
            raise ValueError(f"{name} must be between 0 and 1, got {value}")
    if len(a.ramp) != HORIZON_YEARS or any(not 0 <= r <= 1 for r in a.ramp):
        raise ValueError("ramp needs three values between 0 and 1")


def calculate(customer: Customer, assumptions: Assumptions,
              pricing: Pricing = Pricing(), scenario: str = "Custom") -> Result:
    """Run the 3-year model for one customer under one set of assumptions."""
    _validate(customer, assumptions)
    a = assumptions

    # Funnel: all tickets -> automatable -> resolved by the product -> still resolved
    # after removing the ones that come back (recontact).
    gross_deflected = customer.tickets_per_month * a.automatable_share * a.resolution_rate
    net_deflected = gross_deflected * (1 - a.recontact_rate)

    # Steady-state monthly value (before the adoption ramp).
    hard_m = (net_deflected * customer.handle_minutes / 60
              * customer.tech_loaded_hourly * a.hard_realization)
    soft_m = (net_deflected * a.user_minutes_saved / 60
              * customer.employee_loaded_hourly * a.soft_realization)
    tool_m = customer.current_tool_cost_annual / 12
    subscription_m = (pricing.platform_fee_annual
                      + pricing.per_employee_per_month * customer.employees * 12) / 12

    # Month by month: needed for the payback month and the break-even chart.
    cumulative = [-pricing.implementation_one_time]
    for month in range(1, MONTHS + 1):
        ramp = a.ramp[(month - 1) // 12]
        cumulative.append(cumulative[-1] + (hard_m + soft_m + tool_m) * ramp - subscription_m)
    payback = next((m for m, value in enumerate(cumulative) if m > 0 and value >= 0), None)

    years = tuple(
        YearResult(
            year=y + 1,
            hard_savings=hard_m * 12 * a.ramp[y],
            soft_savings=soft_m * 12 * a.ramp[y],
            tool_savings=tool_m * 12 * a.ramp[y],
            subscription_cost=subscription_m * 12,
            implementation_cost=pricing.implementation_one_time if y == 0 else 0.0,
        )
        for y in range(HORIZON_YEARS)
    )

    return Result(
        scenario=scenario,
        deflected_per_month=net_deflected,
        effective_deflection_rate=net_deflected / customer.tickets_per_month
        if customer.tickets_per_month else 0.0,
        years=years,
        cumulative_net=tuple(cumulative),
        payback_months=payback,
    )


def run_all_scenarios(customer: Customer, pricing: Pricing = Pricing()) -> dict:
    """Conservative / Expected / Optimistic results for the same customer."""
    return {name: calculate(customer, a, pricing, name) for name, a in SCENARIOS.items()}


def breakeven_resolution_rate(customer: Customer, assumptions: Assumptions,
                              pricing: Pricing = Pricing(), tol: float = 1e-4) -> Optional[float]:
    """Lowest resolution rate (0-1) at which 3-year net value is >= 0.

    Returns None if even a 100% resolution rate cannot cover the cost.
    Net value only increases with the resolution rate, so bisection is safe.
    """
    def net_at(rate: float) -> float:
        return calculate(customer, replace(assumptions, resolution_rate=rate), pricing).net_value

    if net_at(1.0) < 0:
        return None
    if net_at(0.0) >= 0:
        return 0.0
    low, high = 0.0, 1.0
    while high - low > tol:
        mid = (low + high) / 2
        if net_at(mid) >= 0:
            high = mid
        else:
            low = mid
    return high
