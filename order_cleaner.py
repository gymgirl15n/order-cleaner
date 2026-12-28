import csv
import re
from pathlib import Path


def clean_order_id(raw_id: str) -> str:
    """Strip common prefixes, symbols, and whitespace to standardize an Order ID."""
    text = raw_id.strip().upper()
    # Remove leading labels like "ORDER-", "ORD#", "ID:"
    text = re.sub(r"^(ORDER|ORD|ID)[\s:\-#]*", "", text)
    # Remove any remaining spaces
    return text.strip()


def process_orders(input_path: Path, clean_path: Path, dup_path: Path) -> None:
    seen_ids = set()
    clean_rows = []
    duplicate_rows = []

    with input_path.open(mode="r", newline="", encoding="utf-8") as infile:
        reader = csv.DictReader(infile)
        fieldnames = reader.fieldnames

        for row in reader:
            cleaned_id = clean_order_id(row["OrderID"])
            row["OrderID"] = cleaned_id

            if cleaned_id in seen_ids:
                duplicate_rows.append(row)
            else:
                seen_ids.add(cleaned_id)
                clean_rows.append(row)

    # Write unique cleaned orders
    with clean_path.open(mode="w", newline="", encoding="utf-8") as outfile:
        writer = csv.DictWriter(outfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(clean_rows)

    # Write flagged duplicates for review
    with dup_path.open(mode="w", newline="", encoding="utf-8") as dupfile:
        writer = csv.DictWriter(dupfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(duplicate_rows)

    print(f"Done! {len(clean_rows)} unique orders saved to {clean_path.name}")
    print(f"Flagged {len(duplicate_rows)} duplicate(s) saved to {dup_path.name}")


if __name__ == "__main__":
    base_dir = Path(__file__).parent
    process_orders(
        input_path=base_dir / "sample_orders.csv",
        clean_path=base_dir / "cleaned_orders.csv",
        dup_path=base_dir / "duplicates.csv",
    )
