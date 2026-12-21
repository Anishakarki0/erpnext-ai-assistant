import unittest
from decimal import Decimal

from financial_values import (
    parse_order_amount,
    FinancialValueError,
    MAX_ORDER_AMOUNT,
)


class TestFinancialValues(unittest.TestCase):

    def test_integer_amount(self):
        self.assertEqual(
            parse_order_amount(12000),
            Decimal("12000"),
        )

    def test_float_amount(self):
        self.assertEqual(
            parse_order_amount(100.25),
            Decimal("100.25"),
        )

    def test_string_amount(self):
        self.assertEqual(
            parse_order_amount("25000.75"),
            Decimal("25000.75"),
        )

    def test_decimal_amount(self):
        self.assertEqual(
            parse_order_amount(Decimal("1500.125")),
            Decimal("1500.125"),
        )

    def test_zero_amount(self):
        self.assertEqual(
            parse_order_amount(0),
            Decimal("0"),
        )

    def test_invalid_types(self):
        for value in [None, True, False, [], {}]:
            with self.subTest(value=value):
                with self.assertRaises(FinancialValueError):
                    parse_order_amount(value)

    def test_invalid_strings(self):
        for value in ["", "invalid", "1,000", "USD 100"]:
            with self.subTest(value=value):
                with self.assertRaises(FinancialValueError):
                    parse_order_amount(value)

    def test_non_finite_amounts(self):
        values = [
            "NaN",
            "Infinity",
            "-Infinity",
            float("nan"),
            float("inf"),
            Decimal("NaN"),
        ]

        for value in values:
            with self.subTest(value=value):
                with self.assertRaises(FinancialValueError):
                    parse_order_amount(value)

    def test_negative_amounts(self):
        for value in [-100, "-0.01", Decimal("-1")]:
            with self.subTest(value=value):
                with self.assertRaises(FinancialValueError):
                    parse_order_amount(value)

    def test_maximum_supported_amount(self):
        self.assertEqual(
            parse_order_amount("999999999999.999999"),
            MAX_ORDER_AMOUNT,
        )

    def test_amount_above_supported_limit(self):
        for value in ["1000000000000", "1E+1000"]:
            with self.subTest(value=value):
                with self.assertRaises(FinancialValueError):
                    parse_order_amount(value)

    def test_maximum_decimal_precision(self):
        self.assertEqual(
            parse_order_amount("0.000001"),
            Decimal("0.000001"),
        )

    def test_excessive_decimal_precision(self):
        for value in ["0.0000001", "100.1234567"]:
            with self.subTest(value=value):
                with self.assertRaises(FinancialValueError):
                    parse_order_amount(value)

    def test_decimal_addition_accuracy(self):
        self.assertEqual(
            parse_order_amount(0.1) +
            parse_order_amount(0.2),
            Decimal("0.3"),
        )

    def test_financial_addition_accuracy(self):
        self.assertEqual(
            parse_order_amount("100.10") +
            parse_order_amount("200.20"),
            Decimal("300.30"),
        )


    def test_trailing_zeros_are_accepted(self):
        result = parse_order_amount("100.2500000")

        self.assertEqual(result, Decimal("100.25"))
        self.assertEqual(result.as_tuple().exponent, -2)

    def test_zero_with_extra_precision(self):
        for value in ["0.00000000", "-0.00000000", "0E-1000"]:
            with self.subTest(value=value):
                result = parse_order_amount(value)
                self.assertEqual(result.as_tuple(), Decimal("0").as_tuple())

    def test_trailing_zeros_at_precision_boundary(self):
        result = parse_order_amount("0.000001000")
        self.assertEqual(result, Decimal("0.000001"))
        self.assertEqual(result.as_tuple().exponent, -6)

    def test_trailing_zeros_do_not_hide_excess_precision(self):
        with self.assertRaises(FinancialValueError):
            parse_order_amount("0.0000001000")

    def test_maximum_amount_with_trailing_zeros(self):
        self.assertEqual(
            parse_order_amount("999999999999.999999000"),
            MAX_ORDER_AMOUNT,
        )


if __name__ == "__main__":
    unittest.main()
