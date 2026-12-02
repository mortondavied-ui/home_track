"""Command-line interface for HomeTrack household inventory and decluttering manager."""

from models import HomeInventory, HomeItem
from storage import load_items, save_items

DEFAULT_DATA_FILE = "data/home_inventory.json"


def print_menu() -> None:
    """Display CLI options."""
    print("\n=== HomeTrack: Household Inventory & Declutter Manager ===")
    print("1. List all items")
    print("2. Add a new item")
    print("3. Search by name / category / location")
    print("4. Record item usage")
    print("5. Restock an item")
    print("6. View restock alerts (low-stock essentials)")
    print("7. View declutter candidates (long-unused items)")
    print("8. Remove / declutter an item")
    print("9. View summary statistics")
    print("0. Save and exit")


def run_cli(data_file: str = DEFAULT_DATA_FILE) -> None:
    """Run the interactive command-line loop."""
    items, status = load_items(data_file)
    inventory = HomeInventory(items)
    print(status)

    while True:
        print_menu()
        choice = input("Choose an option (0-9): ").strip()

        if choice == "1":
            all_items = inventory.list_all()
            if not all_items:
                print("Inventory is empty.")
            else:
                for item in all_items:
                    print(item)

        elif choice == "2":
            item_id = input("Item ID: ").strip()
            name = input("Item Name: ").strip()
            category = input("Category (e.g., Kitchen, Cleaning, Study): ").strip()
            location = input("Storage Location (e.g., Pantry, Closet): ").strip()
            qty_str = input("Initial Quantity (default 1): ").strip() or "1"
            essential_str = input("Is this a daily essential? (y/n, default n): ").strip().lower()
            is_essential = essential_str == "y"
            threshold_str = input("Reorder threshold (default 1): ").strip() or "1"
            last_used = input("Last used date YYYY-MM-DD (blank for today): ").strip() or None

            try:
                item = HomeItem(
                    item_id=item_id,
                    name=name,
                    category=category,
                    location=location,
                    quantity=int(qty_str),
                    is_essential=is_essential,
                    reorder_threshold=int(threshold_str),
                    last_used=last_used,
                )
                _, msg = inventory.add_item(item)
                print(msg)
            except ValueError as exc:
                print(f"Invalid input: {exc}")

        elif choice == "3":
            keyword = input("Search keyword: ")
            results = inventory.search(keyword)
            if not results:
                print("No matching items found.")
            else:
                for item in results:
                    print(item)

        elif choice == "4":
            item_id = input("Item ID used: ").strip()
            item = inventory.get_item(item_id)
            if not item:
                print(f"Item ID '{item_id}' not found.")
            else:
                amt_str = input("Amount used (default 1): ").strip() or "1"
                try:
                    _, msg = item.record_usage(int(amt_str))
                    print(msg)
                except ValueError:
                    print("Please enter a valid integer amount.")

        elif choice == "5":
            item_id = input("Item ID to restock: ").strip()
            item = inventory.get_item(item_id)
            if not item:
                print(f"Item ID '{item_id}' not found.")
            else:
                amt_str = input("Restock quantity: ").strip()
                try:
                    _, msg = item.restock(int(amt_str))
                    print(msg)
                except ValueError:
                    print("Please enter a valid integer amount.")

        elif choice == "6":
            alerts = inventory.get_restock_alerts()
            if not alerts:
                print("All essential items are sufficiently stocked.")
            else:
                print("--- Restock Alerts ---")
                for item in alerts:
                    print(item)

        elif choice == "7":
            days_str = input("Unused days threshold (default 180): ").strip() or "180"
            try:
                days = int(days_str)
                candidates = inventory.get_declutter_candidates(threshold_days=days)
                if not candidates:
                    print(f"No items unused for >= {days} days.")
                else:
                    print(f"--- Declutter Candidates (>= {days} days unused) ---")
                    for item in candidates:
                        print(f"{item} | Unused: {item.days_unused()} days")
            except ValueError:
                print("Please enter a valid number of days.")

        elif choice == "8":
            item_id = input("Item ID to remove: ").strip()
            _, msg = inventory.remove_item(item_id)
            print(msg)

        elif choice == "9":
            total, restock_cnt, declutter_cnt = inventory.summary_stats()
            print(
                f"Total Items: {total} | Restock Alerts: {restock_cnt} | "
                f"Declutter Candidates (>=180d): {declutter_cnt}"
            )

        elif choice == "0":
            _, msg = save_items(data_file, inventory.list_all())
            print(msg)
            print("Goodbye!")
            break

        else:
            print("Invalid option. Please enter 0-9.")


if __name__ == "__main__":
    run_cli()
