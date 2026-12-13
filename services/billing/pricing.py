from decimal import Decimal, ROUND_HALF_UP

from config import BOOKING_FEE, LOYALTY_THRESHOLD, LOYALTY_DISCOUNT_PERCENT

TWO_PLACES = Decimal("0.01")


def money(value):
    """Decimal rounded to 2 places (EGP)."""
    return Decimal(str(value)).quantize(TWO_PLACES, rounding=ROUND_HALF_UP)


def calculate_price(fee, completed_visits, coverage_percent=None, max_coverage=None):
    """Return the price breakdown as Decimals.

    coverage_percent / max_coverage are None when the patient has no insurance.
    """
    fee = money(fee)

    # 2. loyalty discount: only from LOYALTY_THRESHOLD completed visits
    if completed_visits >= LOYALTY_THRESHOLD:
        loyalty_discount = money(fee * Decimal(LOYALTY_DISCOUNT_PERCENT) / 100)
    else:
        loyalty_discount = money(0)

    # 3. price after the discount
    after_discount = fee - loyalty_discount

    # 4. insurance covers a % of that price, but never more than max_coverage
    if coverage_percent is None:
        insurance_covered = money(0)
    else:
        covered = money(after_discount * Decimal(str(coverage_percent)) / 100)
        insurance_covered = min(covered, money(max_coverage))

    # 5. booking fee is never covered by insurance
    booking_fee = money(BOOKING_FEE)

    # 6. what the patient pays
    total = after_discount - insurance_covered + booking_fee

    return {
        "consultation_fee": fee,
        "loyalty_discount": loyalty_discount,
        "insurance_covered": insurance_covered,
        "booking_fee": booking_fee,
        "total": total,
    }
