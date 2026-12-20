"""The unit table (architecture §9.3). Conversion happens here, in code, with Decimal."""

from decimal import Decimal
from typing import Final

UNIT_FACTORS: Final[dict[str, Decimal]] = {
    "USD": Decimal(1),
    "USD_THOUSANDS": Decimal(1000),
}


class UnknownUnitError(ValueError):
    """A unit that is not in the unit table."""


def to_usd(amount: Decimal, unit: str) -> tuple[Decimal, str | None]:
    """Convert to USD; also return the conversion text when the unit is not plain USD."""
    factor = UNIT_FACTORS.get(unit)
    if factor is None:
        msg = f"unknown unit {unit!r}; known units are {sorted(UNIT_FACTORS)}"
        raise UnknownUnitError(msg)
    amount_usd = amount * factor
    if factor == 1:
        return amount_usd, None
    return amount_usd, f"{amount} {unit} x {factor} = {amount_usd} USD"
