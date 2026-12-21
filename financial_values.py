from decimal import Decimal, InvalidOperation

MAX_ORDER_AMOUNT = Decimal("999999999999.999999")
MAX_DECIMAL_PLACES = 6


class FinancialValueError(ValueError):
    pass


def parse_order_amount(value):
    """Convert a valid Sales Order amount to Decimal."""

    if isinstance(value, bool):
        raise FinancialValueError("Invalid Sales Order amount.")

    if not isinstance(value, (int, float, str, Decimal)):
        raise FinancialValueError("Invalid Sales Order amount.")

    try:
        amount = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        raise FinancialValueError(
            "Invalid Sales Order amount."
        ) from None

    if not amount.is_finite():
        raise FinancialValueError(
            "Sales Order amount must be finite."
        )

    if amount < 0:
        raise FinancialValueError(
            "Sales Order amount cannot be negative."
        )

    if amount > MAX_ORDER_AMOUNT:
        raise FinancialValueError(
            "Sales Order amount exceeds the supported limit."
        )

    if amount.is_zero():
        return Decimal("0")

    _, digits, exponent = amount.as_tuple()

    significant_digits = list(digits)

    while significant_digits and significant_digits[-1] == 0:
        significant_digits.pop()
        exponent += 1

    if exponent < -MAX_DECIMAL_PLACES:
        raise FinancialValueError(
            "Sales Order amount exceeds supported decimal precision."
        )

    return Decimal((0, tuple(significant_digits), exponent))
