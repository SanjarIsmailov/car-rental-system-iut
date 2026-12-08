
import socket
import json

HOST = "127.0.0.1"
PORT = 5000


class CancelOperation(Exception):
    pass


def get_text(message):
    value = input(message).strip()

    if not value:
        raise CancelOperation

    return value


def get_number(message):
    try:
        return int(get_text(message))
    except ValueError:
        raise ValueError("Please enter a valid number.")


def get_price(message):
    try:
        price = float(get_text(message))

        if price <= 0:
            raise ValueError

        return price
    except ValueError:
        raise ValueError("Please enter a valid positive price.")


def send_request(request):
    try:
        with socket.create_connection((HOST, PORT), timeout=10) as client:
            message = json.dumps(request) + "\n"
            client.sendall(message.encode("utf-8"))

            response = client.makefile("r", encoding="utf-8").readline()

            if not response:
                return {
                    "success": False,
                    "error": "No response from server."
                }

            return json.loads(response)

    except ConnectionRefusedError:
        return {
            "success": False,
            "error": "Cannot connect to server."
        }

    except socket.timeout:
        return {
            "success": False,
            "error": "Connection timed out."
        }

    except (OSError, json.JSONDecodeError):
        return {
            "success": False,
            "error": "Connection error."
        }


def show_table(data):
    if not data:
        print("\nNo records found.")
        return

    if isinstance(data, dict):
        data = [data]

    keys = list(data[0].keys())
    rows = []

    for item in data:
        row = []

        for key in keys:
            value = item.get(key, "")

            if key in ("daily_price", "total_price"):
                value = f"{float(value):,.0f} UZS"

            elif key == "available":
                value = "Available" if value else "Rented"

            row.append(str(value))

        rows.append(row)

    widths = []

    for i, key in enumerate(keys):
        width = len(key)

        for row in rows:
            width = max(width, len(row[i]))

        widths.append(width)

    print()

    for i, key in enumerate(keys):
        print(key.upper().ljust(widths[i]), end=" | ")

    print()
    print("-" * (sum(widths) + len(keys) * 3))

    for row in rows:
        for i, value in enumerate(row):
            print(value.ljust(widths[i]), end=" | ")

        print()


def handle_response(response):
    if response.get("success"):
        print("\nSuccess!")

        if response.get("data") is not None:
            show_table(response["data"])
    else:
        print("\nError:", response.get("error", "Unknown error."))


def execute(request):
    response = send_request(request)
    handle_response(response)


def view_cars():
    execute({"action": "list_cars"})


def add_car():
    print("\nADD A CAR")

    request = {
        "action": "add_car",
        "brand": get_text("Brand: "),
        "model": get_text("Model: "),
        "year": get_number("Year: "),
        "daily_price": get_price("Daily price (UZS): ")
    }

    execute(request)


def update_car():
    print("\nUPDATE A CAR")

    request = {
        "action": "update_car",
        "id": get_number("Car ID: "),
        "brand": get_text("New brand: "),
        "model": get_text("New model: "),
        "year": get_number("New year: "),
        "daily_price": get_price("New daily price (UZS): ")
    }

    execute(request)


def delete_car():
    print("\nDELETE A CAR")

    request = {
        "action": "delete_car",
        "id": get_number("Car ID: ")
    }

    execute(request)


def view_customers():
    execute({"action": "list_customers"})


def add_customer():
    print("\nADD A CUSTOMER")

    request = {
        "action": "add_customer",
        "name": get_text("Customer name: "),
        "phone": get_text("Phone number: ")
    }

    execute(request)


def update_customer():
    print("\nUPDATE A CUSTOMER")

    request = {
        "action": "update_customer",
        "id": get_number("Customer ID: "),
        "name": get_text("New name: "),
        "phone": get_text("New phone number: ")
    }

    execute(request)


def delete_customer():
    print("\nDELETE A CUSTOMER")

    request = {
        "action": "delete_customer",
        "id": get_number("Customer ID: ")
    }

    execute(request)


def view_rentals():
    execute({"action": "list_rentals"})


def rent_car():
    print("\nAVAILABLE CARS")

    response = send_request({"action": "list_cars"})

    if not response.get("success"):
        handle_response(response)
        return

    cars = response.get("data", [])

    available_cars = [
        car for car in cars
        if car["available"]
    ]

    if not available_cars:
        print("No available cars.")
        return

    show_table(available_cars)

    print("\nREGISTERED CUSTOMERS")

    response = send_request({"action": "list_customers"})

    if not response.get("success"):
        handle_response(response)
        return

    customers = response.get("data", [])

    if not customers:
        print("No customers found.")
        return

    show_table(customers)

    print("\nRENT A CAR")

    request = {
        "action": "rent_car",
        "car_id": get_number("Car ID: "),
        "customer_id": get_number("Customer ID: "),
        "days": get_number("Number of days: ")
    }

    execute(request)


def return_car():
    print("\nRETURN A CAR")

    view_rentals()

    request = {
        "action": "return_car",
        "rental_id": get_number("Rental ID: ")
    }

    execute(request)


def update_rental():
    print("\nUPDATE A RENTAL")

    view_rentals()

    print("\nAVAILABLE CARS")
    response = send_request({"action": "list_cars"})

    if not response.get("success"):
        handle_response(response)
        return

    cars = response.get("data", [])
    show_table(cars)

    print("\nCUSTOMERS")
    response = send_request({"action": "list_customers"})

    if not response.get("success"):
        handle_response(response)
        return

    customers = response.get("data", [])
    show_table(customers)

    request = {
        "action": "update_rental",
        "id": get_number("Rental ID: "),
        "car_id": get_number("New car ID: "),
        "customer_id": get_number("New customer ID: "),
        "days": get_number("New number of days: ")
    }

    execute(request)


def delete_rental():
    print("\nDELETE A RENTAL")

    view_rentals()

    request = {
        "action": "delete_rental",
        "id": get_number("Rental ID: ")
    }

    execute(request)


def run_operation(operation):
    try:
        operation()

    except CancelOperation:
        print("Operation cancelled.")

    except ValueError as error:
        print("Invalid input:", error)


def cars_menu():
    while True:
        print("\n========== CARS ==========")
        print("1. View all cars")
        print("2. Add a car")
        print("3. Update a car")
        print("4. Delete a car")
        print("0. Back")

        choice = input("Select option: ")

        if choice == "1":
            run_operation(view_cars)

        elif choice == "2":
            run_operation(add_car)

        elif choice == "3":
            run_operation(update_car)

        elif choice == "4":
            run_operation(delete_car)

        elif choice == "0":
            break

        else:
            print("Invalid option.")


def customers_menu():
    while True:
        print("\n========== CUSTOMERS ==========")
        print("1. View customers")
        print("2. Add a customer")
        print("3. Update a customer")
        print("4. Delete a customer")
        print("0. Back")

        choice = input("Select option: ")

        if choice == "1":
            run_operation(view_customers)

        elif choice == "2":
            run_operation(add_customer)

        elif choice == "3":
            run_operation(update_customer)

        elif choice == "4":
            run_operation(delete_customer)

        elif choice == "0":
            break

        else:
            print("Invalid option.")


def rentals_menu():
    while True:
        print("\n========== RENTALS ==========")
        print("1. View rentals")
        print("2. Rent a car")
        print("3. Return a car")
        print("4. Update a rental")
        print("5. Delete a rental")
        print("0. Back")

        choice = input("Select option: ")

        if choice == "1":
            run_operation(view_rentals)

        elif choice == "2":
            run_operation(rent_car)

        elif choice == "3":
            run_operation(return_car)

        elif choice == "4":
            run_operation(update_rental)

        elif choice == "5":
            run_operation(delete_rental)

        elif choice == "0":
            break

        else:
            print("Invalid option.")


def main():
    while True:
        print("\n========== CAR RENTAL SYSTEM ==========")
        print("1. Cars")
        print("2. Customers")
        print("3. Rentals")
        print("0. Exit")

        choice = input("Select option: ")

        if choice == "1":
            cars_menu()

        elif choice == "2":
            customers_menu()

        elif choice == "3":
            rentals_menu()

        elif choice == "0":
            print("Goodbye!")
            break

        else:
            print("Invalid option.")


if __name__ == "__main__":
    main()
