import json
import os
from datetime import datetime

# ==============================
# INVENTORY DATA
# ==============================

inventory = []

categories = [
    "Washing and Pre-Wash",
    "Wheel and Tire Care",
    "Interior and Glass",
    "Paint Correction and Protection",
    "Equipment and Maintenance"
]

next_id = 1

DATA_FILE = "inventory_data.json"
LOW_STOCK_LIMIT = 2

REPAIR_STATUSES = ["PENDING", "ON-GOING", "DONE"]


# ==============================
# LOAD AND SAVE DATA
# ==============================

def load_data():
    global inventory, categories, next_id

    if not os.path.exists(DATA_FILE):
        return

    try: 
        with open(DATA_FILE, "r") as file:
            data = json.load(file)

        inventory = data.get("inventory", [])

        # Preserve saved categories
        saved_categories = data.get("categories")

        if isinstance(saved_categories, list):
            categories = saved_categories

        next_id = data.get(
            "next_id",
            max(
                (item.get("id", 0) for item in inventory),
                default=0
            ) + 1
        )

        # Add missing fields for older inventory records
        for item in inventory:

            item.setdefault("repair_quantity", 0)
            item.setdefault("condition", "GOOD")

            item.setdefault(
                "repair_status",
                "PENDING" if item.get("repair_quantity", 0) > 0
                else "DONE"
            )

            item.setdefault("repair_updated_at", "")

            item.setdefault(
                "repair_date",
                item.get("repair_updated_at", "")
            )

    except (ValueError, KeyError, OSError, TypeError):
        print("Unable to load saved data.")


def save_data():

    data = {
        "inventory": inventory,
        "categories": categories,
        "next_id": next_id
    }

    with open(DATA_FILE, "w") as file:
        json.dump(data, file, indent=4)


def current_timestamp():
    return datetime.now().strftime("%m/%d/%Y, %I:%M %p")


def get_item_by_id(item_id):

    return next(
        (item for item in inventory if item["id"] == item_id),
        None
    )


# ==============================
# DISPLAY HELPERS
# ==============================

def print_inventory(items):

    if not items:
        print("No inventory items found.")
        return

    print("-" * 125)

    print(
        f"{'ID':<6}"
        f"{'CATEGORY':<34}"
        f"{'NAME':<27}"
        f"{'QTY':<8}"
        f"{'REPAIR QTY':<13}"
        f"{'REPAIR STATUS':<17}"
        f"{'CONDITION':<15}"
    )

    print("-" * 125)

    for item in items:

        print(
            f"{item['id']:<6}"
            f"{item['category'][:32]:<34}"
            f"{item['product'][:25]:<27}"
            f"{item['quantity']:<8}"
            f"{item.get('repair_quantity', 0):<13}"
            f"{item.get('repair_status', 'DONE'):<17}"
            f"{item.get('condition', 'GOOD'):<15}"
        )

    print("-" * 125)

    print("Total Items:", len(items))


def category_counts():

    print("\n========== CATEGORY TOTALS ==========")

    if not categories:
        print("No categories found.")
        return

    for index, category in enumerate(categories, start=1):

        count = sum(
            1 for item in inventory
            if item["category"] == category
        )

        print(f"[{index}] {category}: {count} item(s)")


# ==============================
# DASHBOARD
# ==============================

def show_dashboard():

    total_items = len(inventory)

    low_or_out = [
        item for item in inventory
        if 0 <= item.get("quantity", 0) < 3
    ]

    active_repairs = [
        item for item in inventory
        if item.get("repair_status", "DONE") in
        ("PENDING", "ON-GOING")
        and item.get("repair_quantity", 0) > 0
    ]

    print("\n========== DASHBOARD OVERVIEW ==========")

    print("Number of Items:", total_items)
    print("Categories:", len(categories))
    print("Items for Repair:", len(active_repairs))
    print("Low & Out of Stocks:", len(low_or_out))

    category_counts()

    # LOW AND OUT OF STOCKS

    print("\n========== LOW & OUT OF STOCKS (0 TO 2) ==========")

    if not low_or_out:

        print("No low or out-of-stock items.")

    else:

        for item in low_or_out:

            status = (
                "OUT OF STOCK"
                if item["quantity"] == 0
                else "LOW STOCK"
            )

            print(
                item["product"],
                "| Category:", item["category"],
                "| Quantity:", item["quantity"],
                "|", status
            )

    # ACTIVE REPAIRS

    print("\n========== ACTIVE REPAIRS ==========")

    if not active_repairs:

        print("No pending or on-going repairs.")

    else:

        for item in active_repairs:

            print(
                item["product"],
                "| Repair Qty:", item["repair_quantity"],
                "| Status:", item["repair_status"],
                "| Repair Date:", item.get("repair_date", ""),
                "| Updated:", item.get("repair_updated_at", "")
            )


# ==============================
# ADD NEW ITEM
# ==============================

def add_item():

    global next_id

    print("\n========== ADD NEW ITEM ==========")

    if not categories:

        print("Please add a category first.")
        return

    for index, category in enumerate(categories, start=1):

        print(f"[{index}] {category}")

    try:

        category_choice = int(input("Select Category: "))

        if not 1 <= category_choice <= len(categories):

            print("Invalid category!")
            return

        quantity = int(input("Enter Quantity on Hand: "))

        if quantity < 0:

            print("Quantity cannot be negative!")
            return

    except ValueError:

        print("Invalid input!")
        return

    product = input("Enter Item Name: ").strip()

    if not product:

        print("Item name is required!")
        return

    item = {
        "id": next_id,
        "category": categories[category_choice - 1],
        "product": product,
        "quantity": quantity,
        "repair_quantity": 0,
        "condition": "GOOD",
        "repair_status": "DONE",
        "repair_date": "",
        "repair_updated_at": ""
    }

    inventory.append(item)

    next_id += 1

    save_data()

    print("\nItem successfully added!")


# ==============================
# VIEW ALL INVENTORY ITEMS
# ==============================

def view_inventory():

    print("\n========== INVENTORY ITEMS ==========")

    print_inventory(inventory)


# ==============================
# FILTER ITEMS BY CATEGORY
# ==============================

def filter_inventory():

    print("\n========== FILTER ITEMS BY CATEGORY ==========")

    if not categories:

        print("No categories available.")
        return

    for index, category in enumerate(categories, start=1):

        print(f"[{index}] {category}")

    print("[0] Clear filter / Show all items")

    try:

        choice = int(input("Select category: "))

    except ValueError:

        print("Invalid input!")
        return

    if choice == 0:

        print("\nCategory filter cleared.")

        print_inventory(inventory)

    elif 1 <= choice <= len(categories):

        selected = categories[choice - 1]

        print("\nFiltered category:", selected)

        filtered_items = [
            item for item in inventory
            if item["category"] == selected
        ]

        print_inventory(filtered_items)

    else:

        print("Invalid category!")


# ==============================
# SEARCH INVENTORY ITEM
# ==============================

def search_item():

    print("\n========== SEARCH INVENTORY ==========")

    keyword = input(
        "Search (ID, category, name, quantity, repair, "
        "status, date, condition): "
    ).strip().lower()

    if not keyword:

        print("Please enter a search keyword.")
        return

    matches = []

    for item in inventory:

        searchable_values = [
            item.get("id", ""),
            item.get("category", ""),
            item.get("product", ""),
            item.get("quantity", ""),
            item.get("repair_quantity", ""),
            item.get("repair_status", ""),
            item.get("repair_date", ""),
            item.get("repair_updated_at", ""),
            item.get("condition", "")
        ]

        if any(
            keyword in str(value).lower()
            for value in searchable_values
        ):

            matches.append(item)

    print_inventory(matches)


# ==============================
# UPDATE INVENTORY ITEM
# ==============================

def update_item():

    print("\n========== UPDATE INVENTORY ITEM ==========")

    if not inventory:

        print("No inventory items available.")
        return

    view_inventory()

    try:

        item_id = int(input("\nEnter Item ID to Update: "))

    except ValueError:

        print("Invalid ID!")
        return

    item = get_item_by_id(item_id)

    if not item:

        print("Item ID not found.")
        return

    print("\nItem:", item["product"])

    print("[1] Update Quantity")
    print("[2] Update Category")
    print("[3] Update Item Name")
    print("[4] Update Condition")
    print("[5] Cancel")

    choice = input("\nEnter your choice: ")

    if choice == "1":

        try:

            quantity = int(input("Enter New Quantity: "))

            if quantity < 0 or quantity < item.get("repair_quantity", 0):

                print("Invalid quantity!")
                return

            item["quantity"] = quantity

        except ValueError:

            print("Invalid quantity!")
            return

    elif choice == "2":

        for index, category in enumerate(categories, start=1):

            print(f"[{index}] {category}")

        try:

            selected = int(input("Select New Category: "))

            if not 1 <= selected <= len(categories):

                print("Invalid category!")
                return

            item["category"] = categories[selected - 1]

        except ValueError:

            print("Invalid input!")
            return

    elif choice == "3":

        new_name = input("Enter New Item Name: ").strip()

        if not new_name:

            print("Item name cannot be empty!")
            return

        item["product"] = new_name

    elif choice == "4":

        print("[1] GOOD")
        print("[2] NEEDS REPAIR")
        print("[3] DAMAGED")

        condition_choice = input("Select Condition: ")

        conditions = {
            "1": "GOOD",
            "2": "NEEDS REPAIR",
            "3": "DAMAGED"
        }

        if condition_choice not in conditions:

            print("Invalid condition!")
            return

        item["condition"] = conditions[condition_choice]

    elif choice == "5":

        print("Update cancelled.")
        return

    else:

        print("Invalid choice!")
        return

    save_data()

    print("\nItem successfully updated!")


# ==============================
# DELETE INVENTORY ITEM
# ==============================

def delete_item():

    print("\n========== DELETE INVENTORY ITEM ==========")

    if not inventory:

        print("No inventory items available.")
        return

    view_inventory()

    try:

        item_id = int(input("\nEnter Item ID to Delete: "))

    except ValueError:

        print("Invalid ID!")
        return

    item = get_item_by_id(item_id)

    if not item:

        print("Item ID not found.")
        return

    confirm = input(
        f"Are you sure you want to delete {item['product']}? (Y/N): "
    ).upper()

    if confirm == "Y":

        inventory.remove(item)

        save_data()

        print("\nItem successfully deleted!")

    else:

        print("\nDeletion cancelled.")


# ==============================
# CATEGORY MANAGEMENT
# ==============================

def manage_categories():

    while True:

        print("\n========== CATEGORIES ==========")

        print("[1] View Categories and Item Counts")
        print("[2] Add Category")
        print("[3] Edit Category")
        print("[4] Delete Category")
        print("[5] Back to Main Menu")

        choice = input("\nEnter your choice: ")

        if choice == "1":

            category_counts()

        elif choice == "2":

            new_category = input(
                "Enter New Category Name: "
            ).strip()

            if not new_category:

                print("Category name cannot be empty!")

            elif any(
                category.lower() == new_category.lower()
                for category in categories
            ):

                print("Category already exists!")

            else:

                categories.append(new_category)

                save_data()

                print("\nCategory successfully added!")

        elif choice == "3":

            category_counts()

            try:

                selected = int(
                    input("Enter category number to edit: ")
                )

                if not 1 <= selected <= len(categories):

                    print("Invalid category!")
                    continue

            except ValueError:

                print("Invalid input!")
                continue

            old_name = categories[selected - 1]

            new_name = input(
                "Enter New Category Name: "
            ).strip()

            if not new_name:

                print("Category name cannot be empty!")

            elif any(
                category.lower() == new_name.lower()
                for category in categories
            ):

                print("Category already exists!")

            else:

                categories[selected - 1] = new_name

                # Update category of existing inventory items
                for item in inventory:

                    if item["category"] == old_name:

                        item["category"] = new_name

                save_data()

                print("\nCategory successfully updated!")

        elif choice == "4":

            category_counts()

            try:

                selected = int(
                    input("Enter category number to delete: ")
                )

                if not 1 <= selected <= len(categories):

                    print("Invalid category!")
                    continue

            except ValueError:

                print("Invalid input!")
                continue

            name = categories[selected - 1]

            # Prevent deleting a category that contains items
            if any(
                item["category"] == name
                for item in inventory
            ):

                print(
                    "Cannot delete this category because it still "
                    "has inventory items. Reassign or delete those "
                    "items first."
                )

            else:

                confirm = input(
                    f"Delete category '{name}'? (Y/N): "
                ).upper()

                if confirm == "Y":

                    categories.pop(selected - 1)

                    save_data()

                    print("\nCategory successfully deleted!")

                else:

                    print("\nDeletion cancelled.")

        elif choice == "5":

            break

        else:

            print("Invalid choice!")


# ==============================
# REPAIR MANAGEMENT
# ==============================

def manage_repairs():

    while True:

        print("\n========== REPAIR MANAGEMENT ==========")

        active_repairs = [
            item for item in inventory
            if item.get("repair_status", "DONE") in
            ("PENDING", "ON-GOING")
            and item.get("repair_quantity", 0) > 0
        ]

        if active_repairs:

            print("-" * 105)

            print(
                f"{'ID':<6}"
                f"{'ITEM':<25}"
                f"{'QTY':<8}"
                f"{'STATUS':<15}"
                f"{'REPAIR DATE':<22}"
                f"{'UPDATED':<22}"
            )

            print("-" * 105)

            for item in active_repairs:

                print(
                    f"{item['id']:<6}"
                    f"{item['product'][:23]:<25}"
                    f"{item['repair_quantity']:<8}"
                    f"{item['repair_status']:<15}"
                    f"{item.get('repair_date', ''):<22}"
                    f"{item.get('repair_updated_at', ''):<22}"
                )

        else:

            print("No pending or on-going repairs.")

        print("\n[1] Add / Update Repair")
        print("[2] Update Repair Status")
        print("[3] Back to Main Menu")

        choice = input("\nEnter your choice: ")

        # ADD OR UPDATE REPAIR

        if choice == "1":

            if not inventory:

                print("No inventory items available.")
                continue

            view_inventory()

            try:

                item_id = int(input("\nEnter Item ID: "))

                repair_qty = int(
                    input("Enter Quantity for Repair: ")
                )

            except ValueError:

                print("Invalid input!")
                continue

            item = get_item_by_id(item_id)

            if not item:

                print("Item ID not found.")
                continue

            if repair_qty <= 0 or repair_qty > item["quantity"]:

                print("Invalid repair quantity!")
                continue

            date_value = input(
                "Enter Repair Date (MM/DD/YYYY) "
                "or press Enter for today: "
            ).strip()

            if not date_value:

                date_value = datetime.now().strftime("%m/%d/%Y")

            print("\n[1] PENDING")
            print("[2] ON-GOING")
            print("[3] DONE")

            status_options = {
                "1": "PENDING",
                "2": "ON-GOING",
                "3": "DONE"
            }

            status_choice = input(
                "Select Repair Status: "
            ).strip()

            if status_choice not in status_options:

                print("Invalid repair status!")
                continue

            item["repair_quantity"] = repair_qty

            item["repair_status"] = status_options[status_choice]

            item["repair_date"] = date_value

            item["repair_updated_at"] = current_timestamp()

            if item["repair_status"] != "DONE":

                item["condition"] = "NEEDS REPAIR"

            else:

                item["condition"] = "GOOD"

            save_data()

            print("\nRepair information successfully saved!")

        # UPDATE REPAIR STATUS

        elif choice == "2":

            try:

                item_id = int(input("Enter Item ID: "))

            except ValueError:

                print("Invalid ID!")
                continue

            item = get_item_by_id(item_id)

            if not item or item.get("repair_quantity", 0) <= 0:

                print("Repair record not found.")
                continue

            print("\n[1] PENDING")
            print("[2] ON-GOING")
            print("[3] DONE")

            status_options = {
                "1": "PENDING",
                "2": "ON-GOING",
                "3": "DONE"
            }

            status_choice = input(
                "Select New Status: "
            ).strip()

            if status_choice not in status_options:

                print("Invalid repair status!")
                continue

            item["repair_status"] = status_options[status_choice]

            custom_date = input(
                "Enter Repair Date "
                "(press Enter to keep current date): "
            ).strip()

            if custom_date:

                item["repair_date"] = custom_date

            item["repair_updated_at"] = current_timestamp()

            if item["repair_status"] == "DONE":

                item["condition"] = "GOOD"

            else:

                item["condition"] = "NEEDS REPAIR"

            save_data()

            print("\nRepair status successfully updated!")

        elif choice == "3":

            break

        else:

            print("Invalid choice!")


# ==============================
# MAIN MENU
# ==============================

def main():

    load_data()

    while True:
        
        print("\n======================================")
        print("          Wash Me Maybe")
        print("       INVENTORY MANAGEMENT")
        print("======================================")

        print("[1] Dashboard")
        print("[2] Items")
        print("[3] Categories")
        print("[4] For Repairs")
        print("[5] Exit")

        print("======================================")

        choice = input("Enter your choice: ")

        if choice == "1":

            show_dashboard()

        elif choice == "2":

            while True:

                print("\n========== ITEMS ==========")

                print("[1] View All Items")
                print("[2] Add Item")
                print("[3] Search Item")
                print("[4] Update Item")
                print("[5] Delete Item")
                print("[6] Filter by Category")
                print("[7] Back to Main Menu")

                item_choice = input(
                    "\nEnter your choice: "
                )

                if item_choice == "1":

                    view_inventory()

                elif item_choice == "2":

                    add_item()

                elif item_choice == "3":

                    search_item()

                elif item_choice == "4":

                    update_item()

                elif item_choice == "5":

                    delete_item()

                elif item_choice == "6":

                    filter_inventory()

                elif item_choice == "7":

                    break

                else:

                    print("Invalid choice!")

        elif choice == "3":

            manage_categories()

        elif choice == "4":

            manage_repairs()

        elif choice == "5":

            save_data()

            print("\nThank you for using Wash Me Maybe!")

            break

        else:

            print("\nInvalid choice! Please select from 1 to 5.")


# ==============================
# RUN PROGRAM
# ==============================

if __name__ == "__main__":

    main()