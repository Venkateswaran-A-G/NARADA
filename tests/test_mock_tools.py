import unittest

from src.tools import mock_tools as mt

REQUIRED_NAMES = [
    "mock_order_status",
    "mock_refund_status",
    "mock_tracking_history",
    "mock_payment_method",
    "mock_invoice_amount",
    "mock_customer_lookup",
    "mock_customer_tier",
    "mock_customer_balance",
    "mock_customer_notes",
    "mock_product_price",
    "mock_stock_level",
    "mock_product_description",
    "mock_warranty_months",
    "mock_ticket_status",
    "mock_ticket_owner",
    "mock_sla_hours",
    "mock_escalation_path",
    "mock_shipping_estimate",
    "mock_return_window",
    "mock_meeting_room",
    "mock_office_hours",
    "mock_unit_conversion",
    "mock_currency_conversion",
    "mock_days_between",
    "mock_percentage",
]

TOOL_CASES = [
    (mt.mock_order_status, "ORD-101", "shipped"),
    (mt.mock_order_status, "ORD-999", "not found: order ORD-999"),
    (mt.mock_refund_status, "RF-201", "approved"),
    (mt.mock_refund_status, "RF-999", "not found: refund RF-999"),
    (
        mt.mock_tracking_history,
        "ORD-101",
        "ORD-101: picked up 2026-11-01; in transit 2026-11-02; out for delivery 2026-11-03",
    ),
    (mt.mock_tracking_history, "ORD-999", "not found: order ORD-999"),
    (mt.mock_payment_method, "CUST-1", "card ending 4242"),
    (mt.mock_payment_method, "CUST-999", "not found: customer CUST-999"),
    (mt.mock_invoice_amount, "INV-301", "1250.00 INR"),
    (mt.mock_invoice_amount, "INV-999", "not found: invoice INV-999"),
    (mt.mock_customer_lookup, "CUST-1", "Asha Rao, Bengaluru"),
    (mt.mock_customer_lookup, "CUST-999", "not found: customer CUST-999"),
    (mt.mock_customer_tier, "CUST-1", "gold"),
    (mt.mock_customer_tier, "CUST-999", "not found: customer CUST-999"),
    (mt.mock_customer_balance, "CUST-1", "1200.00 INR"),
    (mt.mock_customer_balance, "CUST-999", "not found: customer CUST-999"),
    (mt.mock_customer_notes, "CUST-1", "prefers email"),
    (mt.mock_customer_notes, "CUST-999", "not found: customer CUST-999"),
    (mt.mock_product_price, "SKU-A", "799.00 INR"),
    (mt.mock_product_price, "SKU-999", "not found: sku SKU-999"),
    (mt.mock_stock_level, "SKU-A", "42"),
    (mt.mock_stock_level, "SKU-999", "not found: sku SKU-999"),
    (
        mt.mock_product_description,
        "SKU-A",
        "SKU-A is a compact wireless mouse with a one-year warranty.",
    ),
    (mt.mock_product_description, "SKU-999", "not found: sku SKU-999"),
    (mt.mock_warranty_months, "SKU-A", "12"),
    (mt.mock_warranty_months, "SKU-999", "not found: sku SKU-999"),
    (mt.mock_ticket_status, "TKT-1", "open"),
    (mt.mock_ticket_status, "TKT-999", "not found: ticket TKT-999"),
    (mt.mock_ticket_owner, "TKT-1", "Priya"),
    (mt.mock_ticket_owner, "TKT-999", "not found: ticket TKT-999"),
    (mt.mock_sla_hours, "high", "4"),
    (mt.mock_sla_hours, "urgent", "not found: priority urgent"),
    (mt.mock_escalation_path, "high", "Level 1 support -> on-call engineer -> incident manager"),
    (mt.mock_escalation_path, "urgent", "not found: priority urgent"),
    (mt.mock_shipping_estimate, "Bengaluru", "2 days"),
    (mt.mock_shipping_estimate, "Chennai", "not found: city Chennai"),
    (mt.mock_return_window, "SKU-A", "7"),
    (mt.mock_return_window, "SKU-C", "not returnable"),
    (mt.mock_return_window, "SKU-999", "not found: sku SKU-999"),
    (mt.mock_meeting_room, "Bengaluru", "Garuda"),
    (mt.mock_meeting_room, "Chennai", "not found: city Chennai"),
    (mt.mock_office_hours, "Bengaluru", "09:00-18:00 IST"),
    (mt.mock_office_hours, "Chennai", "not found: city Chennai"),
    (
        mt.mock_unit_conversion,
        {"value": 10, "from_unit": "km", "to_unit": "mi"},
        "6.2137",
    ),
    (
        mt.mock_unit_conversion,
        {"value": 10, "from_unit": "km", "to_unit": "km"},
        "not found: conversion km to km",
    ),
    (
        mt.mock_currency_conversion,
        {"amount": 1000, "from_currency": "INR", "to_currency": "USD"},
        "1000.00 INR = 12.00 USD (simulated rate 0.0120)",
    ),
    (
        mt.mock_currency_conversion,
        {"amount": 1000, "from_currency": "INR", "to_currency": "GBP"},
        "not found: conversion INR to GBP",
    ),
    (
        mt.mock_days_between,
        {"date_a": "2026-11-01", "date_b": "2026-11-06"},
        "5",
    ),
    (
        mt.mock_days_between,
        {"date_a": "2026-13-01", "date_b": "2026-11-06"},
        "not found: date 2026-13-01",
    ),
    (mt.mock_percentage, {"amount": 200, "percent": 15}, "30.00"),
    (
        mt.mock_percentage,
        {"amount": 200, "percent": "abc"},
        "not found: percentage 200 abc",
    ),
]


class TestMockTools(unittest.TestCase):
    def test_all_tools_known_and_unknown_cases(self) -> None:
        for tool, payload, expected in TOOL_CASES:
            with self.subTest(tool=tool.name, payload=payload):
                result = tool.invoke(payload)
                self.assertIsInstance(result, str)
                self.assertEqual(result, expected)

    def test_every_tool_is_deterministic(self) -> None:
        for tool, payload, _expected in TOOL_CASES:
            with self.subTest(tool=tool.name, payload=payload):
                first = tool.invoke(payload)
                second = tool.invoke(payload)
                self.assertEqual(first, second)

    def test_registry_names_exact_unique_and_snake_case(self) -> None:
        names = [tool.name for tool in mt.MOCK_TOOLS]
        self.assertEqual(len(mt.MOCK_TOOLS), 25)
        self.assertEqual(len(set(names)), 25)
        for name in names:
            with self.subTest(name=name):
                self.assertRegex(name, r"^[a-z][a-z0-9_]*$")
        self.assertEqual(names, REQUIRED_NAMES)

    def test_arithmetic_tools(self) -> None:
        self.assertEqual(
            mt.mock_percentage.invoke({"amount": 200, "percent": 15}),
            "30.00",
        )
        self.assertEqual(
            mt.mock_currency_conversion.invoke(
                {"amount": 100, "from_currency": "USD", "to_currency": "INR"}
            ),
            "100.00 USD = 8333.33 INR (simulated rate 83.3333)",
        )
        self.assertEqual(
            mt.mock_currency_conversion.invoke(
                {"amount": 1000, "from_currency": "INR", "to_currency": "USD"}
            ),
            "1000.00 INR = 12.00 USD (simulated rate 0.0120)",
        )


if __name__ == "__main__":
    unittest.main()
