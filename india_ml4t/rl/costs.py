"""Configurable transaction-cost estimates for NSE cash-equity research.

Rates are supplied by the experiment configuration. No broker, exchange, tax,
or regulatory rate is silently assumed by this module.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from enum import StrEnum


class OrderSide(StrEnum):
    """Side of a cash-equity order."""

    BUY = "buy"
    SELL = "sell"


@dataclass(frozen=True, slots=True)
class EquityCostSchedule:
    """Explicit cost schedule for one broker and NSE cash-equity product.

    All rates are decimal fractions (for example, 0.001 means 0.1%).
    `brokerage_cap` and `dp_charge_per_sell` are currency amounts.
    Rates must be supplied from a dated, authoritative schedule before an
    experiment is run. This first version deliberately models cash equity only.
    """

    brokerage_rate: Decimal
    brokerage_cap: Decimal
    exchange_transaction_rate: Decimal
    sebi_turnover_rate: Decimal
    gst_rate: Decimal
    stt_buy_rate: Decimal
    stt_sell_rate: Decimal
    stamp_duty_buy_rate: Decimal
    dp_charge_per_sell: Decimal = Decimal("0")

    def __post_init__(self) -> None:
        for name in (
            "brokerage_rate",
            "brokerage_cap",
            "exchange_transaction_rate",
            "sebi_turnover_rate",
            "gst_rate",
            "stt_buy_rate",
            "stt_sell_rate",
            "stamp_duty_buy_rate",
            "dp_charge_per_sell",
        ):
            value = getattr(self, name)
            if not isinstance(value, Decimal):
                raise TypeError(f"{name} must be Decimal; use Decimal('...') for exact rates")
            if not value.is_finite() or value < 0:
                raise ValueError(f"{name} must be finite and non-negative")


@dataclass(frozen=True, slots=True)
class OrderCost:
    """Transparent cost breakdown for one order."""

    side: OrderSide
    gross_value: Decimal
    brokerage: Decimal
    exchange_transaction_charge: Decimal
    sebi_charge: Decimal
    gst: Decimal
    stt: Decimal
    stamp_duty: Decimal
    dp_charge: Decimal

    @property
    def total(self) -> Decimal:
        """Total estimated charges for the order."""
        return (
            self.brokerage
            + self.exchange_transaction_charge
            + self.sebi_charge
            + self.gst
            + self.stt
            + self.stamp_duty
            + self.dp_charge
        )

    @property
    def net_cash_flow(self) -> Decimal:
        """Signed cash flow: negative for a buy, positive for a sell."""
        if self.side is OrderSide.BUY:
            return -(self.gross_value + self.total)
        return self.gross_value - self.total


def estimate_order_cost(
    gross_value: Decimal,
    side: OrderSide,
    schedule: EquityCostSchedule,
) -> OrderCost:
    """Estimate one NSE cash-equity order's charges.

    The function does not round to broker bill precision. The caller should
    apply the broker's documented rounding rules when those are known.
    """
    if not isinstance(gross_value, Decimal):
        raise TypeError("gross_value must be Decimal")
    if not gross_value.is_finite() or gross_value <= 0:
        raise ValueError("gross_value must be finite and greater than zero")
    if not isinstance(side, OrderSide):
        raise TypeError("side must be an OrderSide")

    brokerage = min(
        gross_value * schedule.brokerage_rate,
        schedule.brokerage_cap,
    )
    exchange_charge = gross_value * schedule.exchange_transaction_rate
    sebi_charge = gross_value * schedule.sebi_turnover_rate
    gst = (brokerage + exchange_charge + sebi_charge) * schedule.gst_rate

    is_buy = side is OrderSide.BUY
    stt = gross_value * (schedule.stt_buy_rate if is_buy else schedule.stt_sell_rate)
    stamp_duty = gross_value * schedule.stamp_duty_buy_rate if is_buy else Decimal("0")
    dp_charge = Decimal("0") if is_buy else schedule.dp_charge_per_sell

    return OrderCost(
        side=side,
        gross_value=gross_value,
        brokerage=brokerage,
        exchange_transaction_charge=exchange_charge,
        sebi_charge=sebi_charge,
        gst=gst,
        stt=stt,
        stamp_duty=stamp_duty,
        dp_charge=dp_charge,
    )
