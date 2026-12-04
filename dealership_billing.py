"""Car Dealership Billing App

Logic classes (DealershipSale, FleetSale) plus a Gradio front end.
The logic runs without Gradio, so it can be tested on its own first:

    python dealership_billing.py          -> launches the Gradio app (needs: pip install gradio)
    python run_test_log.py                -> runs the logic tests and prints a test log
"""
import json
import math
import os
from datetime import datetime

# Saved sales live in this JSON file (override with the DEALERSHIP_DATA_FILE environment variable).
DATA_FILE = os.environ.get(
    "DEALERSHIP_DATA_FILE",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "sales_data.json"),
)

VAT_RATE = 0.05
FLEET_RATE = 0.05
FLEET_THRESHOLD = 100_000

MSG_ID = "Please enter the customer ID."
MSG_ITEM = "Please enter the item name."
MSG_PRICE = "Please enter a valid price greater than zero."


def clean_text(value, message):
    """Trim spaces and make sure the text isn't blank."""
    text = str(value or "").strip()
    if not text:
        raise ValueError(message)
    return text


def parse_price(value):
    """Convert the price to a number using try/except."""
    try:
        price = float(str(value).strip())
    except (TypeError, ValueError):
        raise ValueError(MSG_PRICE)
    if not math.isfinite(price) or price <= 0:
        raise ValueError(MSG_PRICE)
    return price


class DealershipSale:
    def __init__(self, customer_id):
        """Save the customer ID and start with an empty list of items."""
        self.customer_id = clean_text(customer_id, MSG_ID)
        self.items = []  # list of (name, price)

    def add_item(self, name, price):
        """Check the item name and price, then add the purchase to the list.
        Everything is validated first, so a bad entry never changes the list."""
        name = clean_text(name, MSG_ITEM)
        price = parse_price(price)
        self.items.append((name, price))

    def subtotal(self):
        return sum(price for _, price in self.items)

    def discount(self):
        """Return zero, since a regular sale gets no discount."""
        return 0.0

    def calculate_bill(self):
        """Add up the prices, take off the discount, then add 5% VAT on the discounted amount."""
        subtotal = self.subtotal()
        discount = self.discount()
        vat = (subtotal - discount) * VAT_RATE
        total = subtotal - discount + vat
        return {"subtotal": subtotal, "discount": discount, "vat": vat, "total": total}

    def display_invoice(self):
        """Return the subtotal, discount, VAT and total in AED, to two decimal places."""
        bill = self.calculate_bill()
        return (
            f"### Invoice for customer {self.customer_id}\n\n"
            f"- Subtotal: AED {bill['subtotal']:,.2f}\n"
            f"- Discount: AED {bill['discount']:,.2f}\n"
            f"- VAT (5%): AED {bill['vat']:,.2f}\n"
            f"- **Total: AED {bill['total']:,.2f}**"
        )


class FleetSale(DealershipSale):
    def discount(self):
        """Fleet customers get 5% off at AED 100,000 or more."""
        subtotal = self.subtotal()
        return subtotal * FLEET_RATE if subtotal >= FLEET_THRESHOLD else 0.0


# ---------------------------------------------------------------- saving and loading
def _read_records(path):
    """Read every saved sale from the JSON file. A missing file just means nothing is saved yet."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}
    except (json.JSONDecodeError, OSError):
        raise ValueError("The saved-sales file could not be read.")


def save_sale(sale, path=None):
    """Save the sale under its customer ID. Saving the same ID again replaces the old record."""
    path = path or DATA_FILE
    if not sale.items:
        raise ValueError("Please add at least one item first.")
    records = _read_records(path)
    bill = sale.calculate_bill()
    records[sale.customer_id] = {
        "sale_type": type(sale).__name__,
        "items": [{"name": n, "price": p} for n, p in sale.items],
        "subtotal": round(bill["subtotal"], 2),
        "discount": round(bill["discount"], 2),
        "vat": round(bill["vat"], 2),
        "total": round(bill["total"], 2),
        "saved_at": datetime.now().isoformat(timespec="seconds"),
    }
    tmp = path + ".tmp"  # write to a temp file first so a crash can't corrupt the data file
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(records, f, indent=2)
        os.replace(tmp, path)
    except OSError:
        raise ValueError("The sale could not be saved.")


def load_sale(customer_id, path=None):
    """Rebuild a saved sale from the file, using the same class it was saved with."""
    customer_id = clean_text(customer_id, MSG_ID)
    records = _read_records(path or DATA_FILE)
    if customer_id not in records:
        raise ValueError(f"No saved sale found for customer {customer_id}.")
    record = records[customer_id]
    cls = FleetSale if record.get("sale_type") == "FleetSale" else DealershipSale
    sale = cls(customer_id)
    sale.items = [(i["name"], float(i["price"])) for i in record["items"]]
    return sale


# ---------------------------------------------------------------- Gradio handlers
def _rows(sale):
    return [[name, f"{price:,.2f}"] for name, price in sale.items] if sale else []


def start_sale(customer_id, sale):
    try:
        new_sale = FleetSale(customer_id)
    except ValueError as err:
        return sale, str(err), _rows(sale), ""  # keep the current sale as it is
    return new_sale, f"Sale opened for customer {new_sale.customer_id}.", [], ""


def add_purchase(name, price, sale):
    if sale is None:
        return sale, "Start a sale first.", [], ""
    try:
        sale.add_item(name, price)
    except ValueError as err:
        return sale, str(err), _rows(sale), ""  # list untouched
    return sale, f"Added {sale.items[-1][0]}.", _rows(sale), ""


def show_invoice(sale):
    if sale is None or not sale.items:
        return sale, "Please add at least one item first.", _rows(sale), ""
    return sale, "Invoice ready.", _rows(sale), sale.display_invoice()


def save_current(sale):
    if sale is None:
        return sale, "Start a sale first.", [], ""
    try:
        save_sale(sale)
    except ValueError as err:
        return sale, str(err), _rows(sale), ""
    return sale, f"Saved the sale for customer {sale.customer_id}.", _rows(sale), ""


def load_saved(customer_id, sale):
    try:
        loaded = load_sale(customer_id)
    except ValueError as err:
        return sale, str(err), _rows(sale), ""  # keep the current sale as it is
    return loaded, f"Loaded the saved sale for customer {loaded.customer_id}.", _rows(loaded), ""


def build_ui():
    import gradio as gr  # imported here so the logic works without Gradio installed

    with gr.Blocks(title="Car Dealership Billing App") as demo:
        gr.Markdown("# Car Dealership Billing App")
        sale = gr.State(None)
        customer = gr.Textbox(label="Customer ID")
        item = gr.Textbox(label="Item name")
        price = gr.Textbox(label="Price in AED")
        with gr.Row():
            start_btn = gr.Button("Start sale")
            add_btn = gr.Button("Add item")
            bill_btn = gr.Button("Show invoice")
        with gr.Row():
            save_btn = gr.Button("Save sale")
            load_btn = gr.Button("Load saved sale (uses Customer ID)")
        status = gr.Textbox(label="Status", interactive=False)
        table = gr.Dataframe(headers=["Item", "Price (AED)"], interactive=False)
        invoice = gr.Markdown()

        outs = [sale, status, table, invoice]
        start_btn.click(start_sale, [customer, sale], outs)
        add_btn.click(add_purchase, [item, price, sale], outs)
        bill_btn.click(show_invoice, [sale], outs)
        save_btn.click(save_current, [sale], outs)
        load_btn.click(load_saved, [customer, sale], outs)
    return demo


if __name__ == "__main__":
    build_ui().launch()
