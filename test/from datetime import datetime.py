from datetime import datetime

def generate_report():
    # ===== Sample Data =====
    cars = [
        {"car_id":"C001","plate_no":"1กก1111","model":"Toyota Vios","type":"Sedan",
         "price_per_day":1200.0,"status":"available"},
        {"car_id":"C002","plate_no":"2ขข2222","model":"Honda Civic","type":"Sedan",
         "price_per_day":1500.0,"status":"rented"},
        {"car_id":"C003","plate_no":"3คค3333","model":"Isuzu MU-X","type":"SUV",
         "price_per_day":2000.0,"status":"available"},
        {"car_id":"C004","plate_no":"4งง4444","model":"Toyota Fortuner","type":"SUV",
         "price_per_day":2500.0,"status":"rented"},
    ]

    customers = [
        {"cust_id":"CU001","name":"Alice","id_card":"1234567890123","phone":"0811111111","email":"alice@mail.com"},
        {"cust_id":"CU002","name":"Bob","id_card":"2345678901234","phone":"0822222222","email":"bob@mail.com"},
    ]

    contracts = [
        {"contract_id":"CT001","car_id":"C002","cust_id":"CU001","start_date":"2025-09-20",
         "end_date":"2025-09-25","total_cost":1500.0*5,"status":"active"},
        {"contract_id":"CT002","car_id":"C004","cust_id":"CU002","start_date":"2025-09-22",
         "end_date":"2025-09-26","total_cost":2500.0*4,"status":"active"},
    ]

    app_version = "1.0"
    now = datetime.now().strftime("%Y-%m-%d %H:%M (+07:00)")

    # ===== Summary Calculation =====
    total_cars   = len(cars)
    active_cars  = sum(1 for c in cars if c["status"] == "available")
    rented_cars  = sum(1 for c in cars if c["status"] == "rented")
    total_customers = len(customers)
    active_contracts = sum(1 for c in contracts if c["status"] == "active")
    total_income = sum(c["total_cost"] for c in contracts)

    # ===== Print Report =====
    print("Car Rental System - Summary Report")
    print(f"Generated At : {now}")
    print(f"App Version  : {app_version}")
    print("Encoding     : UTF-8 (fixed-length)")
    print("-"*90)
    print("CarID | Plate No  | Model               | Type     | Price/Day | Status")
    print("-"*90)
    for c in cars:
        print(f"{c['car_id']:4} | {c['plate_no']:<9} | {c['model']:<19} | {c['type']:<8} | "
              f"{c['price_per_day']:>9.2f} | {c['status']}")
    print()
    print("Summary")
    print(f"- Total Cars       : {total_cars}")
    print(f"- Available Cars   : {active_cars}")
    print(f"- Rented Cars      : {rented_cars}")
    print(f"- Total Customers  : {total_customers}")
    print(f"- Active Contracts : {active_contracts}")
    print(f"- Total Income     : {total_income:.2f} THB")
    print()
    print("Active Contracts Detail")
    print("-"*90)
    print("ContractID | CarID | CustID | Start Date | End Date  | Total Cost | Status")
    print("-"*90)
    for ct in contracts:
        print(f"{ct['contract_id']:<9} | {ct['car_id']:<5} | {ct['cust_id']:<6} | "
              f"{ct['start_date']} | {ct['end_date']} | {ct['total_cost']:>10.2f} | {ct['status']}")

if __name__ == "__main__":
    generate_report()