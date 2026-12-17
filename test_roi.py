from dataclasses import replace

import pytest

from roi import (
    SCENARIOS, Assumptions, Customer, Pricing,
    breakeven_resolution_rate, calculate, run_all_scenarios,
)

CUSTOMER = Customer()
PRICING = Pricing()
EXPECTED = SCENARIOS["Expected"]


def test_expected_steady_state_matches_hand_calculation():
    # 1000 employees x 2.2 tickets = 2,200 tickets/month
    # 2,200 x 0.35 x 0.45 x (1 - 0.20) = 277.2 tickets truly deflected
    # Hard: 277.2 / 6 h x $41.4843 x 0.65 = $1,245.77 per month
    # Soft: 277.2 x 15 / 60 h x $46.89 x 0.25 = $812.37 per month
    # Total: $2,058.14 per month = $24,697.71 per year
    result = calculate(CUSTOMER, EXPECTED, PRICING)
    assert result.deflected_per_month == pytest.approx(277.2)
    assert result.steady_state_annual_benefit == pytest.approx(24697.71, rel=1e-4)


def test_year_one_applies_adoption_ramp():
    result = calculate(CUSTOMER, EXPECTED, PRICING)
    assert result.years[0].benefit == pytest.approx(result.years[2].benefit * 0.6)


def test_costs_include_implementation_only_in_year_one():
    result = calculate(CUSTOMER, EXPECTED, PRICING)
    # subscription = 3,000 + 0.50 x 1,000 x 12 = 9,000 per year
    assert result.years[0].cost == pytest.approx(9000 + 5000)
    assert result.years[1].cost == pytest.approx(9000)
    assert result.total_cost == pytest.approx(9000 * 3 + 5000)


def test_scenarios_are_ordered():
    results = run_all_scenarios(CUSTOMER, PRICING)
    net = [results[n].net_value for n in ("Conservative", "Expected", "Optimistic")]
    assert net[0] < net[1] < net[2]


def test_zero_resolution_means_pure_cost_and_no_payback():
    result = calculate(CUSTOMER, replace(EXPECTED, resolution_rate=0.0), PRICING)
    assert result.total_benefit == 0
    assert result.net_value == pytest.approx(-result.total_cost)
    assert result.payback_months is None


def test_payback_is_first_month_cumulative_turns_non_negative():
    result = calculate(CUSTOMER, EXPECTED, PRICING)
    month = result.payback_months
    assert month is not None
    assert result.cumulative_net[month] >= 0
    assert result.cumulative_net[month - 1] < 0


def test_retired_tool_adds_savings_scaled_by_ramp():
    base = calculate(CUSTOMER, EXPECTED, PRICING)
    with_tool = calculate(replace(CUSTOMER, current_tool_cost_annual=12000), EXPECTED, PRICING)
    assert with_tool.years[0].tool_savings == pytest.approx(12000 * 0.6)
    assert with_tool.years[2].tool_savings == pytest.approx(12000)
    assert with_tool.net_value > base.net_value


def test_breakeven_rate_gives_zero_net_value():
    rate = breakeven_resolution_rate(CUSTOMER, EXPECTED, PRICING)
    assert rate is not None and 0 < rate < 1
    at_breakeven = calculate(CUSTOMER, replace(EXPECTED, resolution_rate=rate), PRICING)
    assert abs(at_breakeven.net_value) < 50


def test_breakeven_is_none_when_product_can_never_pay_back():
    tiny = Customer(employees=10)
    assert breakeven_resolution_rate(tiny, EXPECTED, PRICING) is None


@pytest.mark.parametrize("bad_customer", [
    Customer(employees=0),
    Customer(handle_minutes=-1),
])
def test_bad_customer_inputs_raise(bad_customer):
    with pytest.raises(ValueError):
        calculate(bad_customer, EXPECTED, PRICING)


def test_bad_assumption_values_raise():
    with pytest.raises(ValueError):
        calculate(CUSTOMER, replace(EXPECTED, resolution_rate=1.5), PRICING)
    with pytest.raises(ValueError):
        calculate(CUSTOMER, replace(EXPECTED, ramp=(0.5, 1.0)), PRICING)
