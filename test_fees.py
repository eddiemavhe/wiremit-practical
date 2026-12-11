import unittest
from decimal import Decimal
from fees import calculate_fee

class FeeTests(unittest.TestCase):
    def test_minimum_fee(self):
        fee, total = calculate_fee("50.00")
        self.assertEqual(fee, Decimal("2.00"))
        self.assertEqual(total,Decimal("52.00"))

    def test_percentage_fee_and_rounding(self):
        fee, total = calculate_fee("67.50")
        self.assertEqual(fee, Decimal("2.03"))
        self.assertEqual(total,Decimal("69.53"))


    def test_limits(self):
        self.assertEqual(calculate_fee("10.00")[1], Decimal("12.00"))
        self.assertEqual(calculate_fee("1000.00")[1],Decimal("1030.00")) 

    def test_rejects_amounts_outside_the_limits(self):
        with self.assertRaises(ValueError):
            calculate_fee("9.99")
        with self.assertRaises(ValueError):
            calculate_fee("1000.01")