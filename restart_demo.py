"""Save a record, restart the application, retrieve the record.

Run:  python restart_demo.py
Each step runs in its own Python process, so the second step really is a fresh start
that only knows what was written to the data file.
"""
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))


def step_enter_and_save():
    from dealership_billing import FleetSale, save_sale
    print(f"  [process {os.getpid()}] Application started")
    sale = FleetSale("C4001")
    sale.add_item("Family SUV", "85000")
    sale.add_item("Floor mats", "450")
    print("  Entered: customer C4001 - Family SUV 85,000.00 + Floor mats 450.00")
    save_sale(sale)
    print("  Saved the sale for customer C4001. Application closed.")


def step_retrieve():
    from dealership_billing import load_sale, DATA_FILE
    print(f"  [process {os.getpid()}] Application restarted (fresh process, empty memory)")
    print(f"  Reading saved sales from: {os.path.basename(DATA_FILE)}")
    sale = load_sale("C4001")
    print(f"  Retrieved customer {sale.customer_id} ({type(sale).__name__}):")
    for name, price in sale.items:
        print(f"    - {name}: AED {price:,.2f}")
    print()
    print(sale.display_invoice())
    try:
        load_sale("C9999")
    except ValueError as err:
        print(f"\n  Unknown ID handled with try/except: {err}")


def run_step(name, data_file):
    env = dict(os.environ, DEALERSHIP_DATA_FILE=data_file)
    subprocess.run([sys.executable, __file__, name], check=True, cwd=HERE, env=env)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        {"enter": step_enter_and_save, "retrieve": step_retrieve}[sys.argv[1]]()
        sys.exit(0)

    workdir = tempfile.mkdtemp()
    data_file = os.path.join(workdir, "sales_data.json")
    shutil.copy(os.path.join(HERE, "data", "sample_sales_data.json"), data_file)
    print("RESTART DEMO - save, restart, retrieve")
    print("=" * 64)
    print("Starting data file = data/sample_sales_data.json (2 records: C1001, C3001)")
    print("\nSTEP 1 - Enter a record and save it")
    run_step("enter", data_file)
    print("\nSTEP 2 - Restart the application and retrieve the saved record")
    run_step("retrieve", data_file)
    shutil.rmtree(workdir)
