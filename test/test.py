"""
Car Rental Management - Full Version
- Data files: cars.dat, customers.dat, contracts.dat (JSON)
- Index file: index.idx (JSON)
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
    dir_name = os.path.dirname(filename)
    if dir_name and not os.path.exists(dir_name):
        os.makedirs(dir_name, exist_ok=True)
    if os.path.exists(filename):
        shutil.copyfile(filename, filename + BACKUP_EXT)
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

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

def rebuild_index():
    index = {"cars": {}, "customers": {}, "contracts": {}}
    for key in ("cars", "customers", "contracts"):
        items = load_json_file(DATA_FILES[key])
        for i in items:
            index[key][i.get(f"{key[:-1]}_id", "unknown")] = True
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
    car = {"car_id": car_id, "plate_no": plate_no, "model": model,
           "type": type_, "price_per_day": price, "status": "available"}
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
            plate = input(f"Plate No (current: {c['plate_no']}): ").strip()
            if plate: c["plate_no"] = plate
            model = input(f"Model (current: {c['model']}): ").strip()
            if model: c["model"] = model
            type_ = input(f"Type (current: {c['type']}): ").strip()
            if type_: c["type"] = type_
            price = input(f"Price per day (current: {c['price_per_day']}): ").strip()
            if price:
                try: c["price_per_day"] = float(price)
                except ValueError: print("Invalid price, ignored.")
            status = input(f"Status (available/rented) (current: {c['status']}): ").strip()
            if status in ("available", "rented"): c["status"] = status
            save_json_file(DATA_FILES["cars"], cars)
            print("✅ Car updated.")
            return
    print("❌ Car ID not found.")

def delete_car():
    cars = load_json_file(DATA_FILES["cars"])
    index = load_index()
    cid = input_nonempty("Enter Car ID to delete: ")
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
    cust = {"cust_id": cust_id, "name": name, "id_card": id_card,
            "phone": phone, "email": email}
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
        print("❌ Car not found."); return
    if car["status"] != "available":
        print("❌ Car is not available."); return
    cust_id = input_nonempty("Customer ID: ")
    cust = next((cu for cu in customers if cu["cust_id"] == cust_id), None)
    if not cust:
        print("❌ Customer not found."); return
    start_str = input_nonempty("Start Date (YYYY-MM-DD): ")
    end_str = input_nonempty("End Date (YYYY-MM-DD): ")
    start = parse_date(start_str)
    end = parse_date(end_str)
    if not start or not end or end < start:
        print("❌ Invalid dates."); return
    days = (end - start).days + 1
    total_cost = days * float(car["price_per_day"])
    contract = {"contract_id": contract_id, "car_id": car_id, "cust_id": cust_id,
                "start_date": start_str, "end_date": end_str,
                "total_cost": total_cost, "status": "active",
                "created_at": gen_now_str()}
    contracts.append(contract)
    for c in cars:
        if c["car_id"] == car_id: c["status"] = "rented"
    save_json_file(DATA_FILES["contracts"], contracts)
    save_json_file(DATA_FILES["cars"], cars)
    index["contracts"][contract_id] = True
    save_index(index)
    print(f"✅ Contract {contract_id} created. Cost: {total_cost:.2f} THB ({days} days)")

def close_contract():
    contracts = load_json_file(DATA_FILES["contracts"])
    cars = load_json_file(DATA_FILES["cars"])
    cid = input_nonempty("Contract ID to close: ")
    ct = next((c for c in contracts if c["contract_id"] == cid), None)
    if not ct or ct.get("status") == "closed":
        print("❌ Contract not found or already closed."); return
    actual_end_str = input("Actual return date (YYYY-MM-DD) [blank = planned end]: ").strip()
    actual_end = parse_date(actual_end_str) if actual_end_str else parse_date(ct["end_date"])
    start = parse_date(ct["start_date"])
    days = max((actual_end - start).days + 1, 1)
    car = next((c for c in cars if c["car_id"] == ct["car_id"]), None)
    total_cost = days * float(car["price_per_day"]) if car else 0.0
    ct["end_date"] = actual_end.isoformat()
    ct["total_cost"] = total_cost
    ct["status"] = "closed"
    ct["closed_at"] = gen_now_str()
    for c in cars:
        if c["car_id"] == ct["car_id"]: c["status"] = "available"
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
        print(f"{ct['contract_id']:10} {ct['car_id']:6} {ct['cust_id']:7} {ct['start_date']:11} {ct['end_date']:11} {ct.get('total_cost',0):12.2f} {ct['status']}")
    print("-"*90)

# ----------------- Auto Report -----------------
def generate_report_file_auto():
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
    lines.append("CAR RENTAL MANAGEMENT REPORT")
    lines.append(f"Generated: {gen_now_str()}")
    lines.append("\n--- Summary ---")
    lines.append(f"Total Contracts : {total_contracts}")
    lines.append(f"Active Contracts: {active_contracts}")
    lines.append(f"Total Revenue   : {total_revenue:.2f} THB")
    lines.append("\n--- Usage by Model ---")
    for model, count in sorted(usage_by_model.items(), key=lambda x: -x[1]):
        lines.append(f"{model}: {count} contracts")
    lines.append("\n--- Contracts Detail ---")
    lines.append(f"{'ContractID':10} {'CarID':6} {'CustID':7} {'Start':11} {'End':11} {'Total':10} {'Status'}")
    for ct in contracts:
        lines.append(f"{ct['contract_id']:10} {ct['car_id']:6} {ct['cust_id']:7} {ct['start_date']:11} {ct['end_date']:11} {ct.get('total_cost',0):10.2f} {ct['status']}")

    with open("report.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print("✅ report.txt auto-generated.")

# ----------------- Main Menu -----------------
def main_menu():
    ensure_data_files()
    if not os.path.exists(DATA_FILES["index"]):
        rebuild_index()
    generate_report_file_auto()  # Auto report on start

    while True:
        print("\n==== Car Rental System ====")
        print("1. Manage Cars")
        print("2. Manage Customers")
        print("3. Manage Contracts")
        print("4. Exit")
        ch = input("Choose: ").strip()
        if ch == "1": view_cars()
        elif ch == "2": view_customers()
        elif ch == "3": view_contracts()
        elif ch == "4": break
        else: print("Invalid choice.")

if __name__ == "__main__":
    main_menu()
