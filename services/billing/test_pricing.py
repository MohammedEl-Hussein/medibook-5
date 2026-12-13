"""Run:  python test_pricing.py      (no database, no other service needed)
Checks the price rules with the team numbers from config.py (T = 5)."""
import unittest
from decimal import Decimal as D

from config import BOOKING_FEE, LOYALTY_THRESHOLD
from pricing import calculate_price


class PriceRules(unittest.TestCase):
    def test_team_parameters(self):
        self.assertEqual(BOOKING_FEE, 25)          # 20 + T
        self.assertEqual(LOYALTY_THRESHOLD, 5)     # 3 + (T mod 3)

    def test_gold_with_loyalty(self):              # Dr. Mona 600, GOLD, 5 visits
        p = calculate_price(600, 5, 80, 500)
        self.assertEqual(p["loyalty_discount"], D("60.00"))
        self.assertEqual(p["insurance_covered"], D("432.00"))   # 80% of 540, under cap
        self.assertEqual(p["total"], D("133.00"))                # 540 - 432 + 25

    def test_basic_no_loyalty(self):               # Dr. Hany 350, BASIC, 0 visits
        p = calculate_price(350, 0, 50, 200)
        self.assertEqual(p["loyalty_discount"], D("0.00"))
        self.assertEqual(p["insurance_covered"], D("175.00"))
        self.assertEqual(p["total"], D("200.00"))                # 350 - 175 + 25

    def test_no_insurance(self):                   # Dr. Laila 250, no plan
        p = calculate_price(250, 0)
        self.assertEqual(p["insurance_covered"], D("0.00"))
        self.assertEqual(p["total"], D("275.00"))                # 250 + 25

    def test_cap_applies(self):                    # STAFF = 100% but capped at 300
        p = calculate_price(600, 0, 100, 300)
        self.assertEqual(p["insurance_covered"], D("300.00"))
        self.assertEqual(p["total"], D("325.00"))                # 600 - 300 + 25

    def test_loyalty_boundary(self):
        self.assertEqual(calculate_price(400, LOYALTY_THRESHOLD - 1)["loyalty_discount"], D("0.00"))
        self.assertEqual(calculate_price(400, LOYALTY_THRESHOLD)["loyalty_discount"], D("40.00"))

    def test_booking_fee_never_covered(self):
        p = calculate_price(100, 0, 100, 1000)     # insurance covers all of the fee
        self.assertEqual(p["total"], D("25.00"))                 # patient still pays the fee


if __name__ == "__main__":
    unittest.main(verbosity=2)
