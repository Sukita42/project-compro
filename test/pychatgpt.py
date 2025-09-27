
"""
Car Rental Management - Prototype
- Data files: cars.dat, customers.dat, contracts.dat (JSON text)
- Index file: index.idx (JSON mapping for quick lookup)
- Report file: report.txt (UTF-8)
"""

import os
import shutil
import json
from datetime import datetime, date

DATA_FILES = {
    "cars": "cars.dat",
    "customers": "customers.dat",
    "contracts": "contracts.dat",
    "index": "index.idx"
}

BACKUP_EXT = ".bak"

# ----------------- Basic I/O -----------------
def load_json_file(filename):
    if not os.path.exists(filename):
        return []
    with open(filename, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            print(f"⚠️  Warning: {filename} is corrupted or not valid JSON.")
            return []

def save_json_file(filename, data):
    # สร้างไดเรกทอรีหากยังไม่มี
    dir_name = os.path.dirname(filename)
    if dir_name and not os.path.exists(dir_name):
        os.makedirs(dir_name, exist_ok=True)
    
    # สร้างไฟล์สำรองก่อน
    if os.path.exists(filename):
        shutil.copyfile(filename, filename + BACKUP_EXT)
    
    try:
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"Failed to save {filename}: {e}")

def load_index():
    if not os.path.exists(DATA_FILES["index"]):
        return {"cars": {}, "customers": {}, "contracts": {}}
    try:
        with open(DATA_FILES["index"], "r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError:
        print("⚠️  index.idx corrupted — recreating empty index.")
        return {"cars": {}, "customers": {}, "contracts": {}}

def save_index(index):
    if os.path.exists(DATA_FILES["index"]):
        shutil.copyfile(DATA_FILES["index"], DATA_FILES["index"] + BACKUP_EXT)
    with open(DATA_FILES["index"], "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, indent=2)

# ----------------- Utilities -----------------
def ensure_data_files():
    for key in ("cars", "customers", "contracts"):
        fname = DATA_FILES[key]
        if not os.path.exists(fname):
            save_json_file(fname, [])

def gen_now_str():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def input_nonempty(prompt):
    while True:
        v = input(prompt).strip()
        if v:
            return v

def parse_date(s):
    try:
        return datetime.fromisoformat(s).date()
    except Exception:
        return None

def backup_all():
    for key in ("cars", "customers", "contracts", "index"):
        fname = DATA_FILES.get(key)
        if fname and os.path.exists(fname):
            shutil.copyfile(fname, fname + BACKUP_EXT)
            print(f"Backup created: {fname + BACKUP_EXT}")

# ----------------- Index Management -----------------
def rebuild_index():
    index = {"cars": {}, "customers": {}, "contracts": {}}
    cars = load_json_file(DATA_FILES["cars"])
    customers = load_json_file(DATA_FILES["customers"])
    contracts = load_json_file(DATA_FILES["contracts"])
    for c in cars:
        index["cars"][c["car_id"]] = True
    for cu in customers:
        index["customers"][cu["cust_id"]] = True
    for ct in contracts:
        index["contracts"][ct["contract_id"]] = True
    save_index(index)
    return index

# ----------------- CRUD Cars -----------------
def add_car():
    cars = load_json_file(DATA_FILES["cars"])
    index = load_index()
    car_id = input_nonempty("Enter Car ID (unique): ")
    if car_id in index["cars"]:
        print("❌ Car ID already exists.")
        return
    plate_no = input_nonempty("Plate No: ")
    model = input_nonempty("Model: ")
    type_ = input_nonempty("Type: ")
    while True:
        try:
            price = float(input_nonempty("Price per day (number): "))
            break
        except ValueError:
            print("กรุณาใส่ตัวเลข")
    car = {
        "car_id": car_id,
        "plate_no": plate_no,
        "model": model,
        "type": type_,
        "price_per_day": price,
        "status": "available"
    }
    cars.append(car)
    save_json_file(DATA_FILES["cars"], cars)
    index["cars"][car_id] = True
    save_index(index)
    print("✅ Car added.")

def view_cars():
    cars = load_json_file(DATA_FILES["cars"])
    if not cars:
        print("No cars.")
        return
    print(f"\n{'CarID':10} {'Plate':12} {'Model':25} {'Type':12} {'Price/day':10} {'Status'}")
    print("-"*80)
    for c in cars:
        print(f"{c['car_id']:10} {c['plate_no']:12} {c['model'][:24]:25} {c['type'][:11]:12} {c['price_per_day']:10.2f} {c['status']}")
    print("-"*80)

def update_car():
    cars = load_json_file(DATA_FILES["cars"])
    cid = input_nonempty("Enter Car ID to update: ")
    for c in cars:
        if c["car_id"] == cid:
            print("Leave blank to keep current value.")
            plate = input("Plate No (current: {}): ".format(c["plate_no"])).strip()
            if plate: c["plate_no"] = plate
            model = input("Model (current: {}): ".format(c["model"])).strip()
            if model: c["model"] = model
            type_ = input("Type (current: {}): ".format(c["type"])).strip()
            if type_: c["type"] = type_
            price = input("Price per day (current: {}): ".format(c["price_per_day"])).strip()
            if price:
                try:
                    c["price_per_day"] = float(price)
                except ValueError:
                    print("Invalid price, ignored.")
            status = input("Status (available/rented) (current: {}): ".format(c["status"])).strip()
            if status in ("available", "rented"):
                c["status"] = status
            save_json_file(DATA_FILES["cars"], cars)
            print("✅ Car updated.")
            return
    print("❌ Car ID not found.")

def delete_car():
    cars = load_json_file(DATA_FILES["cars"])
    index = load_index()
    cid = input_nonempty("Enter Car ID to delete: ")
    # ensure not rented/in active contract
    contracts = load_json_file(DATA_FILES["contracts"])
    for ct in contracts:
        if ct["car_id"] == cid and ct.get("status") == "active":
            print("❌ Cannot delete: car is in active contract.")
            return
    new = [c for c in cars if c["car_id"] != cid]
    if len(new) == len(cars):
        print("❌ Car ID not found.")
    else:
        save_json_file(DATA_FILES["cars"], new)
        if cid in index["cars"]:
            del index["cars"][cid]
            save_index(index)
        print("✅ Car deleted.")

# ----------------- CRUD Customers -----------------
def add_customer():
    customers = load_json_file(DATA_FILES["customers"])
    index = load_index()
    cust_id = input_nonempty("Enter Customer ID (unique): ")
    if cust_id in index["customers"]:
        print("❌ Customer ID already exists.")
        return
    name = input_nonempty("Name: ")
    id_card = input_nonempty("ID Card (13 digits): ")
    phone = input_nonempty("Phone: ")
    email = input("Email (optional): ").strip()
    cust = {
        "cust_id": cust_id,
        "name": name,
        "id_card": id_card,
        "phone": phone,
        "email": email
    }
    customers.append(cust)
    save_json_file(DATA_FILES["customers"], customers)
    index["customers"][cust_id] = True
    save_index(index)
    print("✅ Customer added.")

def view_customers():
    customers = load_json_file(DATA_FILES["customers"])
    if not customers:
        print("No customers.")
        return
    print(f"\n{'CustID':10} {'Name':30} {'ID Card':15} {'Phone':12} {'Email'}")
    print("-"*90)
    for c in customers:
        print(f"{c['cust_id']:10} {c['name'][:29]:30} {c['id_card']:15} {c['phone']:12} {c['email']}")
    print("-"*90)

def update_customer():
    customers = load_json_file(DATA_FILES["customers"])
    cid = input_nonempty("Enter Customer ID to update: ")
    for c in customers:
        if c["cust_id"] == cid:
            print("Leave blank to keep current value.")
            name = input(f"Name (current: {c['name']}): ").strip()
            if name: c["name"] = name
            id_card = input(f"ID Card (current: {c['id_card']}): ").strip()
            if id_card: c["id_card"] = id_card
            phone = input(f"Phone (current: {c['phone']}): ").strip()
            if phone: c["phone"] = phone
            email = input(f"Email (current: {c['email']}): ").strip()
            if email: c["email"] = email
            save_json_file(DATA_FILES["customers"], customers)
            print("✅ Customer updated.")
            return
    print("❌ Customer ID not found.")

def delete_customer():
    customers = load_json_file(DATA_FILES["customers"])
    index = load_index()
    cid = input_nonempty("Enter Customer ID to delete: ")
    # ensure no active contracts
    contracts = load_json_file(DATA_FILES["contracts"])
    for ct in contracts:
        if ct["cust_id"] == cid and ct.get("status") == "active":
            print("❌ Cannot delete: customer has active contract.")
            return
    new = [c for c in customers if c["cust_id"] != cid]
    if len(new) == len(customers):
        print("❌ Customer ID not found.")
    else:
        save_json_file(DATA_FILES["customers"], new)
        if cid in index["customers"]:
            del index["customers"][cid]
            save_index(index)
        print("✅ Customer deleted.")

# ----------------- Contracts -----------------
def add_contract():
    cars = load_json_file(DATA_FILES["cars"])
    customers = load_json_file(DATA_FILES["customers"])
    contracts = load_json_file(DATA_FILES["contracts"])
    index = load_index()

    contract_id = input_nonempty("Contract ID (unique): ")
    if contract_id in index["contracts"]:
        print("❌ Contract ID already exists.")
        return

    car_id = input_nonempty("Car ID: ")
    car = next((c for c in cars if c["car_id"] == car_id), None)
    if not car:
        print("❌ Car not found.")
        return
    if car["status"] != "available":
        print("❌ Car is not available.")
        return

    cust_id = input_nonempty("Customer ID: ")
    cust = next((cu for cu in customers if cu["cust_id"] == cust_id), None)
    if not cust:
        print("❌ Customer not found.")
        return

    start_str = input_nonempty("Start Date (YYYY-MM-DD): ")
    end_str = input_nonempty("End Date (YYYY-MM-DD): ")
    start = parse_date(start_str)
    end = parse_date(end_str)
    if not start or not end:
        print("❌ Invalid date format.")
        return
    if end < start:
        print("❌ End date must be >= start date.")
        return
    days = (end - start).days + 1  # inclusive
    total_cost = days * float(car["price_per_day"])

    contract = {
        "contract_id": contract_id,
        "car_id": car_id,
        "cust_id": cust_id,
        "start_date": start_str,
        "end_date": end_str,
        "total_cost": total_cost,
        "status": "active",
        "created_at": gen_now_str()
    }
    contracts.append(contract)
    # update car status
    for c in cars:
        if c["car_id"] == car_id:
            c["status"] = "rented"

    save_json_file(DATA_FILES["contracts"], contracts)
    save_json_file(DATA_FILES["cars"], cars)
    index["contracts"][contract_id] = True
    save_index(index)
    print(f"✅ Contract {contract_id} created. Est. cost: {total_cost:.2f} THB ({days} days)")

def close_contract():
    contracts = load_json_file(DATA_FILES["contracts"])
    cars = load_json_file(DATA_FILES["cars"])
    cid = input_nonempty("Contract ID to close: ")
    ct = next((c for c in contracts if c["contract_id"] == cid), None)
    if not ct:
        print("❌ Contract not found.")
        return
    if ct.get("status") == "closed":
        print("❌ Contract already closed.")
        return
    # compute actual days from start to today or end date?
    actual_end_str = input("Actual return date (YYYY-MM-DD) [leave for ct.end_date]: ").strip()
    if actual_end_str:
        actual_end = parse_date(actual_end_str)
        if not actual_end:
            print("❌ Invalid date.")
            return
    else:
        actual_end = parse_date(ct["end_date"])

    start = parse_date(ct["start_date"])
    days = (actual_end - start).days + 1
    if days < 1:
        days = 1
    # find car price
    car = next((c for c in cars if c["car_id"] == ct["car_id"]), None)
    price = float(car["price_per_day"]) if car else 0.0
    total_cost = days * price

    ct["end_date"] = actual_end.isoformat()
    ct["total_cost"] = total_cost
    ct["status"] = "closed"
    ct["closed_at"] = gen_now_str()
    # update car status available
    for c in cars:
        if c["car_id"] == ct["car_id"]:
            c["status"] = "available"

    save_json_file(DATA_FILES["contracts"], contracts)
    save_json_file(DATA_FILES["cars"], cars)
    print(f"✅ Contract {cid} closed. Actual days: {days}, Total cost: {total_cost:.2f} THB")

def view_contracts():
    contracts = load_json_file(DATA_FILES["contracts"])
    if not contracts:
        print("No contracts.")
        return
    print(f"\n{'ContractID':10} {'CarID':6} {'CustID':7} {'Start':11} {'End':11} {'Total Cost':12} {'Status'}")
    print("-"*90)
    for ct in contracts:
        print(f"{ct['contract_id']:10} {ct['car_id']:6} {ct['cust_id']:7} {ct['start_date']:11} {ct['end_date']:11} {ct['total_cost']:12.2f} {ct['status']}")
    print("-"*90)

# ----------------- Search -----------------
def search_menu():
    print("\n--- Search ---")
    print("1. Search Car by ID or Plate")
    print("2. Search Customer by ID or Name")
    print("3. Search Contract by ID")
    print("4. Back")
    ch = input("Choose: ").strip()
    if ch == "1":
        q = input_nonempty("Enter Car ID or Plate: ").lower()
        cars = load_json_file(DATA_FILES["cars"])
        found = [c for c in cars if q in c["car_id"].lower() or q in c["plate_no"].lower()]
        if not found:
            print("No matching cars.")
        else:
            for c in found:
                print(c)
    elif ch == "2":
        q = input_nonempty("Enter Customer ID or Name: ").lower()
        customers = load_json_file(DATA_FILES["customers"])
        found = [c for c in customers if q in c["cust_id"].lower() or q in c["name"].lower()]
        if not found:
            print("No matching customers.")
        else:
            for c in found:
                print(c)
    elif ch == "3":
        q = input_nonempty("Enter Contract ID: ").lower()
        contracts = load_json_file(DATA_FILES["contracts"])
        found = [c for c in contracts if q in c["contract_id"].lower()]
        if not found:
            print("No matching contracts.")
        else:
            for c in found:
                print(c)
    else:
        return

# ----------------- Reporting -----------------
def generate_report_file():
    """
    Create report.txt. Ask optional date range to filter contracts.
    """
    contracts = load_json_file(DATA_FILES["contracts"])
    cars = load_json_file(DATA_FILES["cars"])
    customers = load_json_file(DATA_FILES["customers"])

    print("\nGenerate Report")
    print("Leave start/end blank to include all.")
    start_in = input("Start date (YYYY-MM-DD): ").strip()
    end_in = input("End date (YYYY-MM-DD): ").strip()
    start = parse_date(start_in) if start_in else None
    end = parse_date(end_in) if end_in else None
    if start and end and end < start:
        print("❌ End must be >= start.")
        return

    filtered = []
    for ct in contracts:
        ct_start = parse_date(ct["start_date"])
        ct_end = parse_date(ct["end_date"])
        if start and ct_end < start:
            continue
        if end and ct_start > end:
            continue
        filtered.append(ct)

    total_contracts = len(filtered)
    active_contracts = sum(1 for c in filtered if c["status"] == "active")
    total_revenue = sum(c.get("total_cost", 0.0) for c in filtered)

    # Statistics by car model
    usage_by_model = {}
    for ct in filtered:
        car = next((c for c in cars if c["car_id"] == ct["car_id"]), None)
        model = car["model"] if car else "Unknown"
        usage_by_model.setdefault(model, 0)
        usage_by_model[model] += 1

    # build report lines
    lines = []
    lines.append("Car Rental Management Report")
    lines.append(f"Generated: {gen_now_str()}")
    if start or end:
        lines.append(f"Period: {start.isoformat() if start else '...'} to {end.isoformat() if end else '...'}")
    lines.append("")
    lines.append(f"Total Contracts : {total_contracts}")
    lines.append(f"Active Contracts: {active_contracts}")
    lines.append(f"Total Revenue   : {total_revenue:.2f} THB")
    lines.append("")
    lines.append("Usage by Model:")
    for model, count in sorted(usage_by_model.items(), key=lambda x: -x[1]):
        lines.append(f"- {model}: {count} contracts")
    lines.append("")
    lines.append("="*80)
    lines.append("Active and Closed Contracts Detail:")
    lines.append("-"*80)
    lines.append(f"{'ContractID':10} {'CarID':6} {'CustID':7} {'Start':11} {'End':11} {'Total':10} {'Status'}")
    lines.append("-"*80)
    for ct in filtered:
        lines.append(f"{ct['contract_id']:10} {ct['car_id']:6} {ct['cust_id']:7} {ct['start_date']:11} {ct['end_date']:11} {ct.get('total_cost',0):10.2f} {ct['status']}")

    report_text = "\n".join(lines)
    with open("report.txt", "w", encoding="utf-8") as f:
        f.write(report_text)

    print("\n" + report_text)
    print("\n✅ Report saved to report.txt")

# ----------------- Backup / Restore -----------------
def restore_from_backup():
    print("\nRestore from backup (.bak) files if present.")
    for key in ("cars", "customers", "contracts", "index"):
        fname = DATA_FILES.get(key)
        bak = fname + BACKUP_EXT
        if os.path.exists(bak):
            ans = input(f"Restore {bak} -> {fname}? (y/n): ").strip().lower()
            if ans == "y":
                shutil.copyfile(bak, fname)
                print(f"Restored {fname} from {bak}")

# ----------------- Menu Wrappers -----------------
def manage_cars_menu():
    while True:
        print("\n--- Manage Cars ---")
        print("1. Add Car")
        print("2. View Cars")
        print("3. Update Car")
        print("4. Delete Car")
        print("5. Back")
        ch = input("Choose: ").strip()
        if ch == "1": add_car()
        elif ch == "2": view_cars()
        elif ch == "3": update_car()
        elif ch == "4": delete_car()
        elif ch == "5": break
        else: print("Invalid choice.")

def manage_customers_menu():
    while True:
        print("\n--- Manage Customers ---")
        print("1. Add Customer")
        print("2. View Customers")
        print("3. Update Customer")
        print("4. Delete Customer")
        print("5. Back")
        ch = input("Choose: ").strip()
        if ch == "1": add_customer()
        elif ch == "2": view_customers()
        elif ch == "3": update_customer()
        elif ch == "4": delete_customer()
        elif ch == "5": break
        else: print("Invalid choice.")

def manage_contracts_menu():
    while True:
        print("\n--- Manage Contracts ---")
        print("1. Add Contract")
        print("2. Close Contract")
        print("3. View Contracts")
        print("4. Back")
        ch = input("Choose: ").strip()
        if ch == "1": add_contract()
        elif ch == "2": close_contract()
        elif ch == "3": view_contracts()
        elif ch == "4": break
        else: print("Invalid choice.")

# ----------------- Auto Report -----------------
def generate_report_file_auto():
    """
    Generate report.txt automatically on program start (no date filter)
    """
    contracts = load_json_file(DATA_FILES["contracts"])
    cars = load_json_file(DATA_FILES["cars"])
    customers = load_json_file(DATA_FILES["customers"])

    total_contracts = len(contracts)
    active_contracts = sum(1 for c in contracts if c["status"] == "active")
    total_revenue = sum(c.get("total_cost", 0.0) for c in contracts)

    usage_by_model = {}
    for ct in contracts:
        car = next((c for c in cars if c["car_id"] == ct["car_id"]), None)
        model = car["model"] if car else "Unknown"
        usage_by_model.setdefault(model, 0)
        usage_by_model[model] += 1

    lines = []
    lines.append("Car Rental Management Report (Auto-generated)")
    lines.append(f"Generated: {gen_now_str()}")
    lines.append("")
    lines.append(f"Total Contracts : {total_contracts}")
    lines.append(f"Active Contracts: {active_contracts}")
    lines.append(f"Total Revenue   : {total_revenue:.2f} THB")
    lines.append("")
    lines.append("Usage by Model:")
    for model, count in sorted(usage_by_model.items(), key=lambda x: -x[1]):
        lines.append(f"- {model}: {count} contracts")
    lines.append("")
    lines.append("="*80)
    lines.append("Active and Closed Contracts Detail:")
    lines.append("-"*80)
    lines.append(f"{'ContractID':10} {'CarID':6} {'CustID':7} {'Start':11} {'End':11} {'Total':10} {'Status'}")
    lines.append("-"*80)
    for ct in contracts:
        lines.append(f"{ct['contract_id']:10} {ct['car_id']:6} {ct['cust_id']:7} {ct['start_date']:11} {ct['end_date']:11} {ct.get('total_cost',0):10.2f} {ct['status']}")

    report_text = "\n".join(lines)
    with open("report.txt", "w", encoding="utf-8") as f:
        f.write(report_text)
    
    print("✅ report.txt auto-generated at program start.")

# ----------------- Main -----------------
def main_menu():
    ensure_data_files()
    if not os.path.exists(DATA_FILES["index"]):
        rebuild_index()

    while True:
        print("\n==== Car Rental System ====")
        print("1. Manage Cars")
        print("2. Manage Customers")
        print("3. Manage Contracts")
        print("4. Search")
        print("5. Generate Report (report.txt)")
        print("6. Backup Files")
        print("7. Restore from Backup")
        print("8. Rebuild Index")
        print("9. Exit")
        ch = input("Choose: ").strip()
        if ch == "1": manage_cars_menu()
        elif ch == "2": manage_customers_menu()
        elif ch == "3": manage_contracts_menu()
        elif ch == "4": search_menu()
        elif ch == "5": generate_report_file()
        elif ch == "6": backup_all()
        elif ch == "7": restore_from_backup()
        elif ch == "8": 
            rebuild_index()
            print("✅ Index rebuilt.")
        elif ch == "9":
            print("Bye 👋")
            break
        else:
            print("Invalid choice.")

if __name__ == "__main__":
    ensure_data_files()
    if not os.path.exists(DATA_FILES["index"]):
        rebuild_index()
    
    # สร้าง report.txt ทุกหัวข้อทันที
    generate_report_file_auto()

    main_menu()