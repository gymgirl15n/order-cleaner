from pathlib import Path
from order_cleaner import clean_order_id, process_orders


def test_clean_order_id_strips_prefixes_and_spaces():
    assert clean_order_id("order-1001") == "1001"
    assert clean_order_id("  ORD# 1002 ") == "1002"
    assert clean_order_id("ID:1003") == "1003"
    assert clean_order_id("1004") == "1004"


def test_clean_order_id_handles_lowercase_and_extra_symbols():
    assert clean_order_id("ord: 5567") == "5567"
    assert clean_order_id("Order - 8890  ") == "8890"


def test_process_orders_separates_duplicates(tmp_path: Path):
    # Create temporary CSV files so we don't touch your real sample data
    input_file = tmp_path / "orders.csv"
    clean_file = tmp_path / "cleaned.csv"
    dup_file = tmp_path / "dups.csv"

    input_file.write_text(
        "OrderID,Item,Amount\n"
        "order-101,Widget,10.00\n"
        "ORD# 101,Widget,10.00\n"
        "102,Gadget,20.00\n",
        encoding="utf-8",
    )

    process_orders(input_file, clean_file, dup_file)

    cleaned_lines = clean_file.read_text(encoding="utf-8").strip().splitlines()
    dup_lines = dup_file.read_text(encoding="utf-8").strip().splitlines()

    # Header + 2 unique rows
    assert len(cleaned_lines) == 3
    # Header + 1 duplicate row
    assert len(dup_lines) == 2
    assert "101,Widget,10.00" in dup_lines[1]
