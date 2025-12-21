from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP
from typing import Any, Iterable


def _d(x: Any) -> Decimal:
    try:
        return Decimal(str(x))
    except Exception:
        return Decimal("0")


def money_round(x: Decimal) -> Decimal:
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


@dataclass(frozen=True)
class Totals:
    net: Decimal
    vat: Decimal
    gross: Decimal


def compute_totals(lines: Iterable[dict[str, Any]], *, vat_rate: float, discount_rate: float) -> Totals:
    net = Decimal("0")
    for ln in lines:
        qty = _d(ln.get("quantity"))
        unit_price = _d(ln.get("unit_price"))
        net += qty * unit_price

    discount = money_round(net * (_d(discount_rate) / Decimal("100")))
    net_after = net - discount
    vat = money_round(net_after * (_d(vat_rate) / Decimal("100")))
    gross = net_after + vat
    return Totals(net=money_round(net_after), vat=vat, gross=money_round(gross))

