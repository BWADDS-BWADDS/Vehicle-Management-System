import csv
import json

try:
    with open("pcps_services.json", "r") as file:
        services = json.load(file)
        for job in services.values():
            job[0] = job[0].strip().upper()
except FileNotFoundError:
    services = {}

try:
    with open("pcps_due.json", "r") as file:
        next_service = json.load(file)
except FileNotFoundError:
    next_service = {}

def save():
    with open("pcps_services.json", "w") as file:
        json.dump(services, file, indent=4)
    with open("pcps_due.json", "w") as file:
        json.dump(next_service, file, indent=4)

def complete(job):
    job[3] = int(input("Cost in rupees: "))
    job[4] = "Completed"
    vehicle = job[0]
    next_service[vehicle] = int(input("Next service date (YYYYMMDD): "))

vehicles = {}
try:
    with open("pcps_vehicles.csv", "r", newline="") as file:
        for row in csv.reader(file):
            if row:
                vehicles[row[0].strip().upper()] = row[1:]
except FileNotFoundError:
    vehicles = {}

def save_vehicles():
    with open("pcps_vehicles.csv", "w", newline="") as file:
        writer = csv.writer(file)
        for vid, car in vehicles.items():
            writer.writerow([vid] + car)


# A. Vehicle management
def vehicle_menu():
    while True:
        print("1. Register   2. Show all   3. Search   4. Update")
        print("5. Delete     6. By owner   0. Back")
        choice = input("Choice: ")

        if choice == "1" or choice == "4":
            vid = input("Vehicle ID: ").strip().upper()
            if choice == "1" and vid in vehicles:
                print("ID already exists")
                continue
            if choice == "4" and vid not in vehicles:
                print("Vehicle not found")
                continue

            reg = input("Registration number: ").strip().upper()
            duplicate = False
            for key, car in vehicles.items():
                if key != vid and car[0] == reg:
                    duplicate = True
            if duplicate:
                print("Registration already exists")
                continue

            brand = input("Brand: ").strip()
            model = input("Model: ").strip()
            owner = input("Owner: ").strip()
            if not vid or not reg or not brand or not model or not owner:
                print("Enter all details")
                continue
            vehicles[vid] = [reg, brand, model, owner]
            save_vehicles()
            print("Vehicle saved")

        elif choice == "2":
            print("ID | Registration, Brand, Model, Owner")
            for vid, car in vehicles.items():
                print(vid, car)

        elif choice == "3":
            key = input("ID or registration number: ").strip().upper()
            found = False
            for vid, car in vehicles.items():
                if key == vid or key == car[0]:
                    print(vid, car)
                    found = True
            if not found:
                print("Vehicle not found")

        elif choice == "5":
            vid = input("Vehicle ID: ").strip().upper()
            if vid in vehicles:
                linked = False
                for job in services.values():
                    if job[0] == vid:
                        linked = True
                if linked:
                    print("Vehicle has service records. Keeping its history.")
                    continue
                vehicles.pop(vid)
                save_vehicles()
                print("Vehicle deleted")
            else:
                print("Vehicle not found")

        elif choice == "6":
            name = input("Owner name: ").strip().lower()
            found = False
            for vid, car in vehicles.items():
                if car[3].lower() == name:
                    print(vid, car)
                    found = True
            if not found:
                print("No vehicles for this owner")

        elif choice == "0":
            break

# B. Service management
def service_menu():
    while True:
        print("1. Add completed service   2. Book appointment   3. Complete booking")
        print("4. Service history         5. Total cost         6. Vehicles due   0. Back")
        choice = input("Choice: ")

        if choice == "1" or choice == "2":
            vehicle = input("Vehicle ID: ").strip().upper()
            if vehicle not in vehicles:
                print("Register this vehicle in A first")
                continue
            kind = input("Service type: ").strip()
            day = int(input("Service date (YYYYMMDD): "))
            sid = str(len(services) + 1)
            services[sid] = [vehicle, kind, day, 0, "Booked", 0]
            if choice == "1":
                complete(services[sid])
            save()
            print("Service ID:", sid)

        elif choice == "3":
            sid = input("Service ID: ")
            if sid in services and services[sid][4] == "Booked":
                services[sid][2] = int(input("Completion date (YYYYMMDD): "))
                complete(services[sid])
                save()
                print("Service completed")
            else:
                print("No open booking with this ID")

        elif choice == "4":
            vehicle = input("Vehicle ID: ").strip().upper()
            print("ID | Vehicle, Type, Date, Cost, Status, Payment date")
            for sid, job in services.items():
                if job[0] == vehicle:
                    print(sid, job)

        elif choice == "5":
            vehicle = input("Vehicle ID: ").strip().upper()
            total = 0
            for job in services.values():
                if job[0] == vehicle and job[4] == "Completed":
                    total += job[3]
            print("Total cost in rupees:", total)

        elif choice == "6":
            today = int(input("Today's date (YYYYMMDD): "))
            due = []
            for vehicle in next_service:
                if next_service[vehicle] <= today:
                    due.append(vehicle)
            for job in services.values():
                if job[4] == "Booked" and job[2] <= today:
                    if job[0] not in due:
                        due.append(job[0])
            print("Vehicles due:", due)

        elif choice == "0":
            break

# C. Service analytics
def draw_chart(ax, data, title, color="#305F92"):
    bars = ax.bar(data.keys(), data.values(), color=color, width=0.52)
    ax.set_title(title, fontweight="bold")
    ax.bar_label(bars, padding=4, fmt="%.0f")
    ax.set_xlim(-1, len(data))
    ax.margins(y=0.25)
    ax.set_yticks([])
    ax.set_frame_on(False)


def analytics(vehicles, services):
    import matplotlib.pyplot as plt

    models = {}
    types = {}
    brands = {}
    owners = {}
    count = 0
    total = 0
    revenue = 0

    # Start each brand and customer at zero visits.
    for car in vehicles.values():
        brands[car[1].upper()] = 0
        owners[car[3].title()] = 0

    # Count completed jobs. Only paid jobs add to revenue.
    for job in services.values():
        if job[4] != "Completed":
            continue
        vehicle = job[0].strip().upper()
        if vehicle not in vehicles:
            print("Register missing vehicle in A before analysing:", job[0])
            return

        car = vehicles[vehicle]
        brand = car[1].upper()
        model = brand + " " + car[2].upper()
        owner = car[3].title()
        kind = job[1].title()

        models[model] = models.get(model, 0) + 1
        types[kind] = types.get(kind, 0) + 1
        brands[brand] += 1
        owners[owner] += 1
        count += 1
        total += job[3]
        if job[5] != 0:
            revenue += job[3]

    if count == 0:
        print("No completed services")
        return

    ranking = []
    for model, visits in models.items():
        ranking.append([visits, model])
    ranking.sort(reverse=True)

    print("Top 3 models")
    top_models = {}
    for visits, model in ranking[:3]:
        print(model, "-", visits)
        top_models[model.replace(" ", "\n", 1)] = visits

    average = round(total / count, 2)
    print("Revenue collected in rupees:", revenue)
    print("Average service cost in rupees:", average)
    highest = max(types.values())
    for kind in types:
        if types[kind] == highest:
            print("Most popular service:", kind, "-", types[kind])
    for brand in brands:
        print("Services for", brand, "-", brands[brand])
    highest = max(owners.values())
    for owner in owners:
        if owners[owner] == highest:
            print("Most frequent customer:", owner, "-", owners[owner])

    status = {"Completed": count, "Booked": len(services) - count}
    payments = {"Collected": revenue, "Unpaid": total - revenue}

    # Three rows and two columns in one window.
    fig, axes = plt.subplots(3, 2, figsize=(11, 7))
    title = f"AutoCare     |     Collected Rs {revenue:,}     |     Average cost Rs {average:,.2f}"
    fig.suptitle(title, fontsize=15)
    colors = ["#08796F", "#E2A044"]
    draw_chart(axes[0, 0], status, "Service status", colors)
    draw_chart(axes[0, 1], payments, "Payments in rupees", colors)
    draw_chart(axes[1, 0], top_models, "Top 3 models by visits")
    draw_chart(axes[1, 1], types, "Completed services by type")
    draw_chart(axes[2, 0], brands, "Completed services by brand")
    draw_chart(axes[2, 1], owners, "Completed services by customer")
    plt.tight_layout()
    plt.show()

# D. Reports and data management
def report_menu():
    while True:
        print("1. Save vehicles to CSV   2. Save services to JSON   3. Bills and payments")
        print("4. Show saved services   5. Monthly report   0. Back")
        choice = input("Choice: ")

        if choice == "1":
            save_vehicles()
            print("Vehicle list saved to CSV")

        elif choice == "2":
            save()
            print("Service records saved to JSON")

        elif choice == "3":
            for sid, job in services.items():
                if job[4] == "Completed":
                    if job[5] == 0:
                        print(sid, job[0], "Rs", job[3], "Unpaid")
                    else:
                        print(sid, job[0], "Rs", job[3], "Paid on", job[5])
            sid = input("Service ID to pay or Enter to go back: ")
            if sid == "":
                continue
            if sid not in services:
                print("Service not found")
                continue
            job = services[sid]
            if job[4] == "Completed" and job[5] == 0:
                job[5] = int(input("Payment date (YYYYMMDD): "))
                save()
                print("Payment saved")
            else:
                print("No unpaid bill for this ID")

        elif choice == "4":
            print("ID | Vehicle, Type, Date, Cost, Status, Payment date (0 = unpaid)")
            for sid, job in services.items():
                print(sid, job)

        elif choice == "5":
            month = int(input("Month (YYYYMM): "))
            count = 0
            revenue = 0
            for job in services.values():
                if job[4] == "Completed" and job[2] // 100 == month:
                    count += 1
                if job[5] // 100 == month:
                    revenue += job[3]
            print("Completed services:", count)
            print("Revenue collected in rupees:", revenue)

        elif choice == "0":
            break

while True:
    print("A. Vehicle management    B. Service management")
    print("C. Service analytics     D. Reports and data management    0. Exit")
    section = input("Section: ").strip().upper()
    if section == "A":
        vehicle_menu()
    elif section == "B":
        service_menu()
    elif section == "C":
        analytics(vehicles, services)
    elif section == "D":
        report_menu()
    elif section == "0":
        break
