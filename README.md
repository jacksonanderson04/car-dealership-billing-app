# Car Dealership Billing App

Introduction to Python Programming. A small Gradio app for a car dealership. A sales executive records a customer's vehicle and accessory purchases, the app works out the bill (fleet discount and 5% VAT) and shows an invoice. Sales can be saved to a file and loaded again after the app restarts.

Student name(s) and PNR(s): ______________________________

## Files

| File | What it is |
|---|---|
| `dealership_billing.py` | The app: `DealershipSale` and `FleetSale` classes, save/load functions, Gradio screen |
| `run_test_log.py` | Runs the logic tests (normal, boundary, invalid, corrected) and prints a test log |
| `restart_demo.py` | Saves a record, restarts in a new Python process, retrieves the record |
| `data/sample_sales_data.json` | Sample saved sales (customers C1001 and C3001) |
| `logs/test_log.txt` | Output of `run_test_log.py` (26 of 26 checks passed) |
| `logs/restart_log.txt` | Output of `restart_demo.py` |
| `PROGRESS.md` | Progress record |
| `requirements.txt` | Python packages needed (`gradio`) |

## How to run

1. Install Python 3.10 or newer.
2. Install Gradio: `pip install -r requirements.txt`
3. Optional: start with the sample records: copy `data/sample_sales_data.json` to `sales_data.json` in the project folder.
4. Launch the app: `python dealership_billing.py`
5. Open the local address shown in the terminal (usually http://127.0.0.1:7860).

### Using the app

1. Type a **Customer ID** and click **Start sale**.
2. Type an **Item name** and a **Price in AED**, then click **Add item**. Repeat for each item.
3. Click **Show invoice** to see the subtotal, discount, VAT and total.
4. Click **Save sale** to store the sale in `sales_data.json`.
5. After restarting the app, type the same Customer ID and click **Load saved sale**.

### Rules

- Customer ID and item name cannot be blank (extra spaces are trimmed).
- Price must be a number greater than zero. Text, zero, negative, `nan` and `inf` are rejected. A rejected entry never changes the items already added.
- Fleet sales get 5% off when the subtotal is AED 100,000 or more. VAT is 5% of the discounted amount.
- Saving the same Customer ID again replaces the earlier record.

## Tests

The logic works without Gradio, so the tests need no extra packages:

```
python run_test_log.py     # prints the test log
python restart_demo.py     # saves, restarts in a new process, retrieves
```

Expected check: a subtotal of AED 100,000.00 gives an AED 5,000.00 discount, AED 4,750.00 VAT and an AED 99,750.00 total.

## Screenshots

The `Screenshot` folder has three screenshots of the app: after saving a sale, after restarting the app, and after loading the saved sale.
