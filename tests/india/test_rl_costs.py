from decimal import Decimal

import pytest

from india_ml4t.rl.costs import (
    EquityCostSchedule,
    OrderSide,
    estimate_order_cost,
)


@pytest.fixture
def schedule() -> EquityCostSchedule:
    return EquityCostSchedule(
        brokerage_rate=Decimal("0.0003"),
        brokerage_cap=Decimal("20"),
        exchange_transaction_rate=Decimal("0.0000345"),
        sebi_turnover_rate=Decimal("0.000001"),
        gst_rate=Decimal("0.18"),
        stt_buy_rate=Decimal("0.001"),
        stt_sell_rate=Decimal("0.001"),
        stamp_duty_buy_rate=Decimal("0.00015"),
        dp_charge_per_sell=Decimal("15"),
    )


def test_buy_cost_applies_buy_side_levies(schedule: EquityCostSchedule) -> None:
    result = estimate_order_cost(Decimal("100000"), OrderSide.BUY, schedule)

    assert result.brokerage == Decimal("20")
    assert result.stamp_duty == Decimal("15")
    assert result.dp_charge == Decimal("0")
    assert result.stt == Decimal("100")
    assert result.total > Decimal("135")
    assert result.net_cash_flow == -(Decimal("100000") + result.total)


def test_sell_cost_applies_sell_side_levies(schedule: EquityCostSchedule) -> None:
    result = estimate_order_cost(Decimal("100000"), OrderSide.SELL, schedule)

    assert result.stamp_duty == Decimal("0")
    assert result.dp_charge == Decimal("15")
    assert result.stt == Decimal("100")
    assert result.net_cash_flow == Decimal("100000") - result.total


def test_brokerage_is_capped(schedule: EquityCostSchedule) -> None:
    result = estimate_order_cost(Decimal("1000000"), OrderSide.BUY, schedule)

    assert result.brokerage == Decimal("20")


@pytest.mark.parametrize("gross_value", [Decimal("0"), Decimal("-1"), Decimal("NaN")])
def test_rejects_invalid_order_value(
    gross_value: Decimal,
    schedule: EquityCostSchedule,
) -> None:
    with pytest.raises(ValueError):
        estimate_order_cost(gross_value, OrderSide.BUY, schedule)


def test_rejects_float_order_value(schedule: EquityCostSchedule) -> None:
    with pytest.raises(TypeError):
        estimate_order_cost(1000.0, OrderSide.BUY, schedule)  # type: ignore[arg-type]


def test_rejects_negative_cost_rate() -> None:
    with pytest.raises(ValueError, match="brokerage_rate"):
        EquityCostSchedule(
            brokerage_rate=Decimal("-0.01"),
            brokerage_cap=Decimal("20"),
            exchange_transaction_rate=Decimal("0"),
            sebi_turnover_rate=Decimal("0"),
            gst_rate=Decimal("0"),
            stt_buy_rate=Decimal("0"),
            stt_sell_rate=Decimal("0"),
            stamp_duty_buy_rate=Decimal("0"),
        )
