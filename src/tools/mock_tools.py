"""Deterministic mock tools for offline benchmark runs."""

from datetime import date

from langchain_core.tools import tool

ORDERS = {
    "ORD-101": "shipped",
    "ORD-102": "delivered",
    "ORD-103": "processing",
    "ORD-104": "cancelled",
}

TRACKING = {
    "ORD-101": "ORD-101: picked up 2026-11-01; in transit 2026-11-02; out for delivery 2026-11-03",
    "ORD-102": "ORD-102: picked up 2026-10-20; delivered 2026-10-22",
    "ORD-103": "ORD-103: order placed 2026-11-04; awaiting packing 2026-11-05",
    "ORD-104": "ORD-104: picked up 2026-10-28; returned 2026-10-30",
}

REFUNDS = {"RF-201": "approved", "RF-202": "pending", "RF-203": "rejected"}
PAYMENTS = {"CUST-1": "card ending 4242", "CUST-2": "upi", "CUST-3": "netbanking"}
INVOICES = {
    "INV-301": "1250.00 INR",
    "INV-302": "499.00 INR",
    "INV-303": "9999.00 INR",
}

CUSTOMERS = {
    "CUST-1": "Asha Rao, Bengaluru",
    "CUST-2": "Ravi Menon, Kochi",
    "CUST-3": "Neha Shah, Pune",
}
CUSTOMER_TIERS = {"CUST-1": "gold", "CUST-2": "silver", "CUST-3": "bronze"}
CUSTOMER_BALANCES = {
    "CUST-1": "1200.00 INR",
    "CUST-2": "0.00 INR",
    "CUST-3": "540.50 INR",
}
CUSTOMER_NOTES = {
    "CUST-1": "prefers email",
    "CUST-2": "call after 6 pm",
    "CUST-3": "no notes",
}

PRODUCT_PRICES = {"SKU-A": "799.00 INR", "SKU-B": "1499.00 INR", "SKU-C": "249.99 INR"}
STOCK_LEVELS = {"SKU-A": "42", "SKU-B": "0", "SKU-C": "7"}
PRODUCT_DESCRIPTIONS = {
    "SKU-A": "SKU-A is a compact wireless mouse with a one-year warranty.",
    "SKU-B": "SKU-B is a 4K monitor with a two-year warranty.",
    "SKU-C": "SKU-C is a USB-C hub with a six-month warranty.",
}
WARRANTY_MONTHS = {"SKU-A": "12", "SKU-B": "24", "SKU-C": "6"}

TICKET_STATUSES = {"TKT-1": "open", "TKT-2": "in progress", "TKT-3": "closed"}
TICKET_OWNERS = {"TKT-1": "Priya", "TKT-2": "Arun", "TKT-3": "Priya"}
SLA_HOURS = {"high": "4", "medium": "24", "low": "72"}
ESCALATION_PATHS = {
    "high": "Level 1 support -> on-call engineer -> incident manager",
    "medium": "Level 1 support -> team lead",
    "low": "Level 1 support -> queue review",
}

SHIPPING_DAYS = {"Bengaluru": "2 days", "Kochi": "4 days", "Pune": "3 days", "Delhi": "5 days"}
RETURN_WINDOWS = {"SKU-A": "7", "SKU-B": "30", "SKU-C": "0"}
MEETING_ROOMS = {
    "Bengaluru": "Garuda",
    "Kochi": "Backwaters",
    "Pune": "Ashoka",
    "Delhi": "Vajra",
}
OFFICE_HOURS = {
    "Bengaluru": "09:00-18:00 IST",
    "Kochi": "09:30-18:30 IST",
    "Pune": "10:00-19:00 IST",
    "Delhi": "09:00-18:00 IST",
}

UNIT_CONVERSIONS = {
    ("km", "mi"): lambda value: value * 0.621371,
    ("mi", "km"): lambda value: value * 1.609344,
    ("kg", "lb"): lambda value: value * 2.20462,
    ("lb", "kg"): lambda value: value * 0.45359237,
    ("c", "f"): lambda value: value * 9.0 / 5.0 + 32.0,
    ("f", "c"): lambda value: (value - 32.0) * 5.0 / 9.0,
}

INR_TO_USD_RATE = 0.012
USD_TO_INR_RATE = 83.33333333333333
EUR_TO_INR_RATE = 90.0
INR_TO_EUR_RATE = 0.011111111111111112
CURRENCY_RATES = {
    ("INR", "USD"): INR_TO_USD_RATE,
    ("USD", "INR"): USD_TO_INR_RATE,
    ("EUR", "INR"): EUR_TO_INR_RATE,
    ("INR", "EUR"): INR_TO_EUR_RATE,
}


def _lookup(mapping, prefix, key):
    value = mapping.get(key)
    if value is None:
        return f"not found: {prefix} {key}"
    return value


@tool
def mock_order_status(order_id):
    """Return the shipping status for an order id such as ORD-101."""
    return _lookup(ORDERS, "order", order_id)


@tool
def mock_refund_status(refund_id):
    """Return the refund state for a refund id such as RF-201."""
    return _lookup(REFUNDS, "refund", refund_id)


@tool
def mock_tracking_history(order_id):
    """Return the fixed tracking events for an order id such as ORD-101."""
    return _lookup(TRACKING, "order", order_id)


@tool
def mock_payment_method(customer_id):
    """Return the saved payment method for a customer id such as CUST-1."""
    return _lookup(PAYMENTS, "customer", customer_id)


@tool
def mock_invoice_amount(invoice_id):
    """Return the fixed amount for an invoice id such as INV-301."""
    return _lookup(INVOICES, "invoice", invoice_id)


@tool
def mock_customer_lookup(customer_id):
    """Return the name and city for a customer id such as CUST-1."""
    return _lookup(CUSTOMERS, "customer", customer_id)


@tool
def mock_customer_tier(customer_id):
    """Return the loyalty tier for a customer id such as CUST-1."""
    return _lookup(CUSTOMER_TIERS, "customer", customer_id)


@tool
def mock_customer_balance(customer_id):
    """Return the fixed account balance for a customer id such as CUST-1."""
    return _lookup(CUSTOMER_BALANCES, "customer", customer_id)


@tool
def mock_customer_notes(customer_id):
    """Return the fixed support notes for a customer id such as CUST-1."""
    return _lookup(CUSTOMER_NOTES, "customer", customer_id)


@tool
def mock_product_price(sku):
    """Return the fixed price for a product SKU such as SKU-A."""
    return _lookup(PRODUCT_PRICES, "sku", sku)


@tool
def mock_stock_level(sku):
    """Return the fixed stock count for a product SKU such as SKU-A."""
    return _lookup(STOCK_LEVELS, "sku", sku)


@tool
def mock_product_description(sku):
    """Return the fixed one-sentence description for a product SKU such as SKU-A."""
    return _lookup(PRODUCT_DESCRIPTIONS, "sku", sku)


@tool
def mock_warranty_months(sku):
    """Return the fixed warranty months for a product SKU such as SKU-A."""
    return _lookup(WARRANTY_MONTHS, "sku", sku)


@tool
def mock_ticket_status(ticket_id):
    """Return the support status for a ticket id such as TKT-1."""
    return _lookup(TICKET_STATUSES, "ticket", ticket_id)


@tool
def mock_ticket_owner(ticket_id):
    """Return the fixed owner name for a ticket id such as TKT-1."""
    return _lookup(TICKET_OWNERS, "ticket", ticket_id)


@tool
def mock_sla_hours(priority):
    """Return the fixed SLA hours for a priority of high, medium or low."""
    return _lookup(SLA_HOURS, "priority", priority)


@tool
def mock_escalation_path(priority):
    """Return the fixed escalation line for a priority of high, medium or low."""
    return _lookup(ESCALATION_PATHS, "priority", priority)


@tool
def mock_shipping_estimate(city):
    """Return the fixed shipping days for a supported city such as Bengaluru."""
    return _lookup(SHIPPING_DAYS, "city", city)


@tool
def mock_return_window(sku):
    """Return the fixed return days for a SKU, or not returnable when the window is zero."""
    window = _lookup(RETURN_WINDOWS, "sku", sku)
    if window == "0":
        return "not returnable"
    return window


@tool
def mock_meeting_room(city):
    """Return the fixed meeting room name for a supported city such as Bengaluru."""
    return _lookup(MEETING_ROOMS, "city", city)


@tool
def mock_office_hours(city):
    """Return the fixed office hours for a supported city such as Bengaluru."""
    return _lookup(OFFICE_HOURS, "city", city)


@tool
def mock_unit_conversion(value, from_unit, to_unit):
    """Convert a numeric value between supported km/mi, kg/lb and c/f unit pairs."""
    key = (str(from_unit).lower(), str(to_unit).lower())
    converter = UNIT_CONVERSIONS.get(key)
    try:
        number = float(value)
    except (TypeError, ValueError):
        return f"not found: conversion {value} {from_unit} to {to_unit}"
    if converter is None:
        return f"not found: conversion {from_unit} to {to_unit}"
    return f"{converter(number):.4f}"


@tool
def mock_currency_conversion(amount, from_currency, to_currency):
    """Convert a numeric amount using fixed simulated rates for supported currency pairs."""
    key = (str(from_currency).upper(), str(to_currency).upper())
    rate = CURRENCY_RATES.get(key)
    try:
        number = float(amount)
    except (TypeError, ValueError):
        return f"not found: conversion {amount} {from_currency} to {to_currency}"
    if rate is None:
        return f"not found: conversion {from_currency} to {to_currency}"
    return (
        f"{number:.2f} {from_currency} = {number * rate:.2f} {to_currency} "
        f"(simulated rate {rate:.4f})"
    )


@tool
def mock_days_between(date_a, date_b):
    """Return the integer days between two ISO date strings such as 2026-11-01."""
    try:
        start = date.fromisoformat(str(date_a))
    except ValueError:
        return f"not found: date {date_a}"
    try:
        end = date.fromisoformat(str(date_b))
    except ValueError:
        return f"not found: date {date_b}"
    return str((end - start).days)


@tool
def mock_percentage(amount, percent):
    """Return percent of a numeric amount as a string with two decimal places."""
    try:
        result = float(amount) * float(percent) / 100.0
    except (TypeError, ValueError):
        return f"not found: percentage {amount} {percent}"
    return f"{result:.2f}"


MOCK_TOOLS = [
    mock_order_status,
    mock_refund_status,
    mock_tracking_history,
    mock_payment_method,
    mock_invoice_amount,
    mock_customer_lookup,
    mock_customer_tier,
    mock_customer_balance,
    mock_customer_notes,
    mock_product_price,
    mock_stock_level,
    mock_product_description,
    mock_warranty_months,
    mock_ticket_status,
    mock_ticket_owner,
    mock_sla_hours,
    mock_escalation_path,
    mock_shipping_estimate,
    mock_return_window,
    mock_meeting_room,
    mock_office_hours,
    mock_unit_conversion,
    mock_currency_conversion,
    mock_days_between,
    mock_percentage,
]
