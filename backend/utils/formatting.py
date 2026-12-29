"""
utils/formatting.py — Indian-currency and number formatting helpers.

The dataset target is expressed in Lakhs (1 Lakh = 1e5 INR, 1 Crore = 100 Lakh).
These helpers render prices the way Indian real-estate listings do.
"""
from __future__ import annotations


def format_lakhs(value_in_lakhs: float, decimals: int = 2) -> str:
    """Render a value given in *lakhs* as '₹XX.XX Lakh' or '₹X.XX Crore'.

    >>> format_lakhs(82.4)   -> '₹82.40 Lakh'
    >>> format_lakhs(254.59) -> '₹2.55 Crore'
    """
    if value_in_lakhs is None:
        return "—"
    try:
        v = float(value_in_lakhs)
    except (TypeError, ValueError):
        return "—"
    if abs(v) >= 100:  # 100 lakh = 1 crore
        return f"₹{v / 100:,.{decimals}f} Crore"
    return f"₹{v:,.{decimals}f} Lakh"


def format_inr(rupees: float) -> str:
    """Format a plain rupee amount with Indian digit grouping (##,##,###)."""
    try:
        n = int(round(float(rupees)))
    except (TypeError, ValueError):
        return "—"
    sign = "-" if n < 0 else ""
    s = str(abs(n))
    if len(s) <= 3:
        return f"{sign}₹{s}"
    last3 = s[-3:]
    rest = s[:-3]
    # group the remaining digits in pairs
    parts = []
    while len(rest) > 2:
        parts.insert(0, rest[-2:])
        rest = rest[:-2]
    if rest:
        parts.insert(0, rest)
    return f"{sign}₹{','.join(parts)},{last3}"


def lakhs_to_rupees(value_in_lakhs: float) -> float:
    return float(value_in_lakhs) * 100_000.0


def format_pct(value: float, decimals: int = 1, signed: bool = True) -> str:
    try:
        v = float(value)
    except (TypeError, ValueError):
        return "—"
    sign = "+" if (signed and v > 0) else ""
    return f"{sign}{v:.{decimals}f}%"


def format_int(value) -> str:
    try:
        return f"{int(value):,}"
    except (TypeError, ValueError):
        return "—"
