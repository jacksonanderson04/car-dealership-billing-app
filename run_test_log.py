"""Test log for the Car Dealership Billing App logic.
Run:  python run_test_log.py
"""
from datetime import datetime

from dealership_billing import DealershipSale, FleetSale

results = []


def check(label, actual, expected):
    ok = actual == expected
    results.append(ok)
    print(f"  [{'PASS' if ok else 'FAIL'}] {label}: got {actual!r}, expected {expected!r}")


def money(bill):
    return {k: round(v, 2) for k, v in bill.items()}


def try_add(sale, name, price):
    """Add an item; catch the validation error with try/except and report it."""
    print(f"  Input: item={name!r}, price={price!r}")
    try:
        sale.add_item(name, price)
        print(f"  -> Accepted. Items in cart: {len(sale.items)}")
        return True
    except ValueError as err:
        print(f"  -> Rejected (ValueError caught): {err}")
        print(f"  -> Items in cart: {len(sale.items)} (cart unchanged)")
        return False


print("CAR DEALERSHIP BILLING APP - TEST LOG")
print(f"Run at: {datetime.now():%Y-%m-%d %H:%M:%S}")
print("=" * 64)

# ------------------------------------------------------------ 1. Normal input
print("\nTEST 1 - Normal input (FleetSale, below discount threshold)")
sale = FleetSale("  C1001  ")
check("customer ID trimmed", sale.customer_id, "C1001")
try_add(sale, "Window tint", "1200")
bill = money(sale.calculate_bill())
check("subtotal", bill["subtotal"], 1200.00)
check("discount", bill["discount"], 0.00)
check("VAT", bill["vat"], 60.00)
check("total", bill["total"], 1260.00)
print(sale.display_invoice())

# ------------------------------------------------------------ 2. Boundary value
print("\nTEST 2 - Boundary value (discount starts at AED 100,000)")
below = FleetSale("C2001")
try_add(below, "Sedan", "99999")
b = money(below.calculate_bill())
check("99,999.00 -> discount", b["discount"], 0.00)
check("99,999.00 -> total", b["total"], 104998.95)

at = FleetSale("C2002")
try_add(at, "SUV", "100000")
b = money(at.calculate_bill())
check("100,000.00 -> discount", b["discount"], 5000.00)
check("100,000.00 -> VAT", b["vat"], 4750.00)
check("100,000.00 -> total", b["total"], 99750.00)

regular = DealershipSale("C2003")
try_add(regular, "SUV", "100000")
check("regular sale at 100,000.00 -> discount", regular.calculate_bill()["discount"], 0.00)

# ------------------------------------------------------------ 3. Invalid entry
print("\nTEST 3 - Invalid entry handled with try/except")
sale = FleetSale("C3001")
accepted = try_add(sale, "Luxury sedan", "ninety")
check("'ninety' rejected", accepted, False)
check("cart still empty", len(sale.items), 0)

print("\n  Other invalid prices and names (each must be rejected):")
for name, price in [("Luxury sedan", "0"), ("Luxury sedan", "-500"),
                    ("Luxury sedan", "nan"), ("Luxury sedan", "inf"),
                    ("Luxury sedan", ""), ("   ", "5000")]:
    check(f"rejected {name!r}/{price!r}", try_add(sale, name, price), False)
check("cart still empty after all rejections", len(sale.items), 0)

# ------------------------------------------------------------ 4. Correct and re-run
print("\nTEST 4 - Correct the entry and run again (same sale, nothing lost)")
accepted = try_add(sale, "Luxury sedan", "90000")
check("'90000' accepted", accepted, True)
check("exactly one item in cart", len(sale.items), 1)
try_add(sale, "Leather seats", "10000")
bill = money(sale.calculate_bill())
check("subtotal", bill["subtotal"], 100000.00)
check("discount", bill["discount"], 5000.00)
check("VAT", bill["vat"], 4750.00)
check("total", bill["total"], 99750.00)
print(sale.display_invoice())

# ------------------------------------------------------------ summary
print("\n" + "=" * 64)
print(f"SUMMARY: {sum(results)} of {len(results)} checks passed")
raise SystemExit(0 if all(results) else 1)
