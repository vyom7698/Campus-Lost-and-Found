import csv
from datetime import datetime, date

DATA_FILE = "lost_found.csv"

FIELDS = [
    "item_id",
    "report_type",
    "item_name",
    "category",
    "description",
    "location",
    "date_reported",
    "reporter_name",
    "status",
    "claimed_by",
]

CATEGORIES = [
    "ID Card",
    "Books/Notes",
    "Electronics",
    "Water Bottle",
    "Bag",
    "Keys",
    "Clothing",
    "Other",
]


def create_data_file():
    """Create the CSV file with a header if it does not already exist."""
    try:
        with open(DATA_FILE, "x", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDS)
            writer.writeheader()
    except FileExistsError:
        pass
    except OSError:
        print("Error: The data file could not be created.")


def load_records():
    """Read all item records from the CSV file."""
    records = []
    try:
        with open(DATA_FILE, "r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for row in reader:
                if row.get("item_id"):
                    records.append(row)
    except FileNotFoundError:
        create_data_file()
    except (OSError, csv.Error) as error:
        print("Error while reading records:", error)
    return records


def save_records(records):
    """Save all item records to the CSV file."""
    try:
        with open(DATA_FILE, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(records)
        return True
    except (OSError, csv.Error) as error:
        print("Error while saving records:", error)
        return False


def get_non_empty_input(prompt):
    """Keep asking until the user enters a non-empty value."""
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("This field cannot be empty. Please try again.")


def choose_category():
    """Display categories and return the selected category."""
    print("\nChoose a category:")
    for number, category in enumerate(CATEGORIES, start=1):
        print(f"{number}. {category}")

    while True:
        choice = input("Enter category number: ").strip()
        if choice.isdigit():
            choice = int(choice)
            if 1 <= choice <= len(CATEGORIES):
                return CATEGORIES[choice - 1]
        print("Invalid choice. Enter a number from the list.")


def get_report_date():
    """Accept a date in YYYY-MM-DD format; blank means today's date."""
    while True:
        value = input("Date (YYYY-MM-DD, press Enter for today): ").strip()
        if value == "":
            return date.today().isoformat()
        try:
            return datetime.strptime(value, "%Y-%m-%d").date().isoformat()
        except ValueError:
            print("Invalid date. Example format: 2026-12-07")


def generate_item_id(records):
    """Generate the next ID using the number portion of existing IDs."""
    largest_number = 0
    for record in records:
        item_id = record.get("item_id", "")
        if item_id.startswith("I") and item_id[1:].isdigit():
            number = int(item_id[1:])
            if number > largest_number:
                largest_number = number
    return "I" + str(largest_number + 1).zfill(4)


def report_item(report_type):
    """Collect details for a lost or found item and save the record."""
    records = load_records()

    print(f"\n--- Report a {report_type.title()} Item ---")
    item_name = get_non_empty_input("Item name: ")
    category = choose_category()
    description = get_non_empty_input("Description (colour/brand/identifying details): ")
    location = get_non_empty_input("Location on campus: ")
    date_reported = get_report_date()
    reporter_name = get_non_empty_input("Your name (or name of person reporting): ")

    new_record = {
        "item_id": generate_item_id(records),
        "report_type": report_type.upper(),
        "item_name": item_name,
        "category": category,
        "description": description,
        "location": location,
        "date_reported": date_reported,
        "reporter_name": reporter_name,
        "status": "OPEN",
        "claimed_by": "",
    }

    records.append(new_record)
    if save_records(records):
        print("\nReport saved successfully.")
        print("Your item reference ID is:", new_record["item_id"])
    else:
        print("\nThe report could not be saved.")


def display_records(records):
    """Display records in a readable format."""
    if not records:
        print("\nNo matching records found.")
        return

    print("\n" + "-" * 90)
    for record in records:
        print(
            f"{record['item_id']} | {record['report_type']} | "
            f"{record['item_name']} | {record['category']} | "
            f"{record['location']} | {record['date_reported']} | "
            f"{record['status']}"
        )
        print("Description:", record["description"])
        if record.get("claimed_by"):
            print("Claimed by:", record["claimed_by"])
        print("-" * 90)


def view_all_records():
    records = load_records()
    display_records(records)


def search_items():
    """Search item records by keyword in name, category, location or description."""
    records = load_records()
    keyword = get_non_empty_input("Enter a keyword to search: ").lower()

    matches = []
    for record in records:
        searchable_text = (
            record["item_name"] + " " +
            record["category"] + " " +
            record["location"] + " " +
            record["description"]
        ).lower()

        if keyword in searchable_text:
            matches.append(record)

    print(f"\nSearch results for '{keyword}':")
    display_records(matches)


def compare_item_names(first_name, second_name):
    """Return a simple similarity score for two item names."""
    first_words = set(first_name.lower().split())
    second_words = set(second_name.lower().split())

    if first_name.strip().lower() == second_name.strip().lower():
        return 30
    if first_words.intersection(second_words):
        return 15
    return 0


def calculate_match_score(lost_item, found_item):
    """
    Compare a lost report with a found report.
    Maximum score: 100.
    """
    score = 0

    if lost_item["category"].lower() == found_item["category"].lower():
        score += 30

    score += compare_item_names(lost_item["item_name"], found_item["item_name"])

    if lost_item["location"].strip().lower() == found_item["location"].strip().lower():
        score += 25

    try:
        lost_date = datetime.strptime(lost_item["date_reported"], "%Y-%m-%d").date()
        found_date = datetime.strptime(found_item["date_reported"], "%Y-%m-%d").date()
        difference = abs((lost_date - found_date).days)
        if difference <= 7:
            score += 15
    except ValueError:
        pass

    return score



def match_lost_items():
    """Find and rank possible found-item matches for open lost reports."""
    records = load_records()

    lost_items = [
        record for record in records
        if record["report_type"] == "LOST"
        and record["status"] == "OPEN"
    ]

    found_items = [
        record for record in records
        if record["report_type"] == "FOUND"
        and record["status"] == "OPEN"
    ]

    if not lost_items:
        print("\nThere are no open lost-item reports to match.")
        return

    if not found_items:
        print("\nThere are no open found-item reports to compare.")
        return

    print("\n--- Possible Matches (highest score first) ---")

    for lost_item in lost_items:
        possible_matches = []

        for found_item in found_items:
            score = calculate_match_score(lost_item, found_item)
            reasons = []

            if lost_item["category"].lower() == found_item["category"].lower():
                reasons.append("Same category")

            if lost_item["item_name"].lower() == found_item["item_name"].lower():
                reasons.append("Exact item name")
            elif compare_item_names(
                lost_item["item_name"], found_item["item_name"]
            ) > 0:
                reasons.append("Similar item name")

            if lost_item["location"].lower() == found_item["location"].lower():
                reasons.append("Same location")

            try:
                lost_date = datetime.strptime(
                    lost_item["date_reported"], "%Y-%m-%d"
                ).date()
                found_date = datetime.strptime(
                    found_item["date_reported"], "%Y-%m-%d"
                ).date()

                if abs((lost_date - found_date).days) <= 7:
                    reasons.append("Dates within 7 days")
            except ValueError:
                pass

            if score >= 30:
                possible_matches.append((score, found_item, reasons))

        possible_matches.sort(
            key=lambda match: match[0], reverse=True
        )

        print(
            f"\nLost report: {lost_item['item_id']} "
            f"- {lost_item['item_name']}"
        )

        if not possible_matches:
            print("No possible matches found.")
        else:
            for score, found_item, reasons in possible_matches:
                if score >= 75:
                    level = "High"
                elif score >= 50:
                    level = "Medium"
                else:
                    level = "Possible"

                print(
                    f"\nFound report: {found_item['item_id']} "
                    f"- {found_item['item_name']}"
                )
                print(f"Score: {score}/100")
                print(f"Match level: {level}")
                print("Matching reasons:")

                for reason in reasons:
                    print("-", reason)

        print("-" * 50)

    print(
        "\nNote: Match scores are suggestions only. "
        "Verify ownership before returning an item."
    )



def claim_found_item():
    """Record that a found item has been claimed."""
    records = load_records()
    item_id = get_non_empty_input("Enter the found item's ID: ").upper()

    for record in records:
        if record["item_id"].upper() == item_id:
            if record["report_type"] != "FOUND":
                print("That ID is not a found-item record.")
                return
            if record["status"] != "OPEN":
                print("This item is not available for claiming.")
                return

            claimant = get_non_empty_input("Enter claimant's name: ")
            record["status"] = "CLAIMED"
            record["claimed_by"] = claimant

            if save_records(records):
                print("Claim recorded. Please verify ownership with the campus authority.")
            return

    print("No item was found with that ID.")


def mark_item_returned():
    """Mark a claimed found item as returned."""
    records = load_records()
    item_id = get_non_empty_input("Enter the found item's ID: ").upper()

    for record in records:
        if record["item_id"].upper() == item_id:
            if record["report_type"] != "FOUND":
                print("That ID is not a found-item record.")
                return
            if record["status"] != "CLAIMED":
                print("Only claimed items can be marked as returned.")
                return

            record["status"] = "RETURNED"
            if save_records(records):
                print("Item status updated to RETURNED.")
            return

    print("No item was found with that ID.")


def show_menu():
    print("\n========== CAMPUS LOST AND FOUND ==========")
    print("1. Report a lost item")
    print("2. Report a found item")
    print("3. View all records")
    print("4. Search items")
    print("5. Find possible matches")
    print("6. Claim a found item")
    print("7. Mark item as returned")
    print("8. Exit")
    print("===========================================")


def main():
    create_data_file()

    while True:
        show_menu()
        choice = input("Enter your choice (1-8): ").strip()

        if choice == "1":
            report_item("lost")
        elif choice == "2":
            report_item("found")
        elif choice == "3":
            view_all_records()
        elif choice == "4":
            search_items()
        elif choice == "5":
            match_lost_items()
        elif choice == "6":
            claim_found_item()
        elif choice == "7":
            mark_item_returned()
        elif choice == "8":
            print("Thank you for using Campus Lost and Found.")
            break
        else:
            print("Invalid menu choice. Please enter a number from 1 to 8.")


if __name__ == "__main__":
    main()
