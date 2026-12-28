# Order Cleaner & Duplicate Checker

A Python utility that parses messy order CSV files, standardizes Order ID formats using regular expressions, and separates unique records from duplicate submissions.

## Features
- **ID Standardization:** Strips inconsistent prefixes (e.g., `order-`, `ORD#`, `ID:`) and extra whitespace.
- **Fast Deduplication:** Uses Python `set` lookups to flag duplicate Order IDs in $O(n)$ overall time.
- **Automated Testing:** Includes a `pytest` unit test suite using temporary file fixtures (`tmp_path`) to validate parsing and deduplication logic.

## Usage
```bash
python order_cleaner.py
