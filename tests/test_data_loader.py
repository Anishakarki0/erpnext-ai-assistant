import unittest
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from data_loader import load_csv_orders, DataLoadError


class TestDataLoader(unittest.TestCase):

    def setUp(self):
        self.directory = TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / "orders.csv"
        self.header = "name,customer,grand_total,status"

    def load(self, content):
        self.path.write_text(content, encoding="utf-8")
        return load_csv_orders(self.path)

    def test_valid_csv(self):
        orders = self.load(
            self.header + "\nSO-001,Customer A,100.25,Completed\n"
        )

        self.assertEqual(len(orders), 1)
        self.assertEqual(
            orders[0]["grand_total"], Decimal("100.25")
        )

    def test_erpnext_column_aliases(self):
        orders = self.load(
            "Sales Order ID,Customer Name,Grand Total,Status\n"
            "SO-001,Customer A,100,Completed\n"
        )

        self.assertEqual(orders[0]["name"], "SO-001")
        self.assertEqual(orders[0]["customer"], "Customer A")

    def test_decimal_precision(self):
        orders = self.load(
            self.header + "\nSO-001,A,0.123456,Completed\n"
        )

        self.assertEqual(
            orders[0]["grand_total"], Decimal("0.123456")
        )

    def test_missing_file(self):
        with self.assertRaises(DataLoadError):
            load_csv_orders(self.path)

    def test_empty_file(self):
        with self.assertRaises(DataLoadError):
            self.load("")

    def test_header_only(self):
        self.assertEqual(
            self.load(self.header + "\n"), []
        )

    def test_missing_columns(self):
        with self.assertRaises(DataLoadError):
            self.load("name,customer\nSO-001,A\n")

    def test_duplicate_columns(self):
        with self.assertRaises(DataLoadError):
            self.load(self.header + ",name\n")

    def test_duplicate_alias_columns(self):
        with self.assertRaises(DataLoadError):
            self.load(self.header + ",Sales Order ID\n")

    def test_empty_column_name(self):
        with self.assertRaises(DataLoadError):
            self.load(self.header + ",\n")

    def test_malformed_short_row(self):
        with self.assertRaises(DataLoadError):
            self.load(self.header + "\nSO-001,A,100\n")

    def test_malformed_long_row(self):
        with self.assertRaises(DataLoadError):
            self.load(
                self.header + "\nSO-001,A,100,Completed,extra\n"
            )

    def test_invalid_amounts(self):
        for amount in [
            "-100", "NaN", "Infinity",
            "invalid", "", "0.1234567"
        ]:
            with self.subTest(amount=amount):
                with self.assertRaises(DataLoadError):
                    self.load(
                        self.header
                        + f"\nSO-001,A,{amount},Completed\n"
                    )

    def test_duplicate_orders(self):
        with self.assertRaises(DataLoadError):
            self.load(
                self.header
                + "\nSO-001,A,100,Completed"
                + "\nSO-001,B,200,Completed\n"
            )

    def test_missing_customer(self):
        with self.assertRaises(DataLoadError):
            self.load(
                self.header + "\nSO-001,,100,Completed\n"
            )

    def test_valid_company_currency(self):
        orders = self.load(
            self.header + ",company,currency"
            + "\nSO-001,A,100,Completed,Demo Company,NPR\n"
        )

        self.assertEqual(orders[0]["currency"], "NPR")

    def test_mixed_currencies(self):
        with self.assertRaises(DataLoadError):
            self.load(
                self.header + ",company,currency"
                + "\nSO-001,A,100,Completed,Demo,NPR"
                + "\nSO-002,B,200,Completed,Demo,USD\n"
            )

    def test_mixed_companies(self):
        with self.assertRaises(DataLoadError):
            self.load(
                self.header + ",company,currency"
                + "\nSO-001,A,100,Completed,Company A,NPR"
                + "\nSO-002,B,200,Completed,Company B,NPR\n"
            )

    def test_partial_scope_columns(self):
        with self.assertRaises(DataLoadError):
            self.load(self.header + ",company\n")

    def test_record_limit(self):
        with patch("data_loader.MAX_RECORDS", 1):
            with self.assertRaises(DataLoadError):
                self.load(
                    self.header
                    + "\nSO-001,A,100,Completed"
                    + "\nSO-002,B,200,Completed\n"
                )

    def test_utf8_bom(self):
        orders = self.load(
            "\ufeff" + self.header
            + "\nSO-001,A,100,Completed\n"
        )

        self.assertEqual(len(orders), 1)

    def test_quoted_customer_name(self):
        orders = self.load(
            self.header
            + '\nSO-001,"Customer, Ltd",100,Completed\n'
        )

        self.assertEqual(
            orders[0]["customer"], "Customer, Ltd"
        )

    def test_malformed_quoted_record(self):
        with self.assertRaises(DataLoadError):
            self.load(
                self.header + '\nSO-001,"Unclosed,100,Completed'
            )


if __name__ == "__main__":
    unittest.main()
