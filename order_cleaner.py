import argparse
import csv
import logging
import re
import time
from pathlib import Path

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)


def clean_order_id(raw_id: str) -> str:
    """Strip common prefixes, symbols, and whitespace to standardize an Order ID."""
    text = raw_id.strip().upper()
    text = re.sub(r"^(ORDER|ORD|ID)[\s:\-#]*", "", text)
    return text.strip()


def process_orders(input_path: Path, clean_path: Path, dup_path: Path) -> dict[str, int]:
    """Process an orders CSV, separating unique rows from duplicate Order IDs."""
    if not input_path.exists():
        logger.error("Input file not found: %s", input_path)
        raise FileNotFoundError(f"Input file not found: {input_path}")

    start_time = time.perf_counter()
    seen_ids: set[str] = set()
    clean_rows: list[dict[str, str]] = []
    duplicate_rows: list[dict[str, str]] = []
    skipped_rows = 0

    with input_path.open(mode="r", newline="", encoding="utf-8") as infile:
        reader = csv.DictReader(infile)
        if not reader.fieldnames or "OrderID" not in reader.fieldnames:
            raise ValueError("Input CSV must contain an 'OrderID' column.")
        fieldnames = reader.fieldnames

        for row_num, row in enumerate(reader, start=2):
            raw_id = row.get("OrderID") or ""
            cleaned_id = clean_order_id(raw_id)

            if not cleaned_id:
                logger.warning("Skipping row %d with empty OrderID", row_num)
                skipped_rows += 1
                continue

            row["OrderID"] = cleaned_id
            if cleaned_id in seen_ids:
                duplicate_rows.append(row)
            else:
                seen_ids.add(cleaned_id)
                clean_rows.append(row)

    with clean_path.open(mode="w", newline="", encoding="utf-8") as outfile:
        writer = csv.DictWriter(outfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(clean_rows)

    with dup_path.open(mode="w", newline="", encoding="utf-8") as dupfile:
        writer = csv.DictWriter(dupfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(duplicate_rows)

    elapsed_ms = (time.perf_counter() - start_time) * 1000
    logger.info(
        "Processed %d unique, %d duplicate, %d skipped in %.2f ms",
        len(clean_rows),
        len(duplicate_rows),
        skipped_rows,
        elapsed_ms,
    )

    return {
        "unique": len(clean_rows),
        "duplicates": len(duplicate_rows),
        "skipped": skipped_rows,
    }


def parse_args() -> argparse.Namespace:
    base_dir = Path(__file__).parent
    parser = argparse.ArgumentParser(
        description="Clean messy Order IDs and separate duplicate rows in a CSV file."
    )
    parser.add_argument(
        "-i", "--input", type=Path, default=base_dir / "sample_orders.csv",
        help="Path to the input CSV file (default: sample_orders.csv)",
    )
    parser.add_argument(
        "-o", "--output", type=Path, default=base_dir / "cleaned_orders.csv",
        help="Path for unique cleaned orders CSV (default: cleaned_orders.csv)",
    )
    parser.add_argument(
        "-d", "--duplicates", type=Path, default=base_dir / "duplicates.csv",
        help="Path for flagged duplicate orders CSV (default: duplicates.csv)",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    process_orders(
        input_path=args.input,
        clean_path=args.output,
        dup_path=args.duplicates,
    )
