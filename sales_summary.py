import argparse
from pathlib import Path
import pandas as pd
import sys
from typing import TypedDict
from typing import Any
import re
from dataclasses import dataclass, field

EXPECTED_COLUMNS = frozenset({"sale_id","product","category","quantity","unit_price"})
QUANTITY_PATTERN = re.compile(r"^[0-9]+$")
PRICE_PATTERN = re.compile(r"^(?:ugx\s*)?(?:\d+|\d{1,3}(?:,\d{3})+)$", re.IGNORECASE)
PRICE_PATTERN = re.compile(r"^(?:ugx\s*)?(\d+|\d{1,3}(?:,\d{3})+)$", re.IGNORECASE)



class FileReadingError(Exception):
    "Raised if an error occurs while the input file is being read."

class SkippedRow(TypedDict):
    """Represents a skipped row
    
    Attributes:
        row_number: the position of the row in the data
        reason: reason why the row was skipped
    """
    row_number: int
    reason: str

@dataclass
class ProcessedResult:
    """Represents records separated into valid and skipped rows

    Attributes:
        kept_rows: a list of valid rows
        skipped_rows: a list of invalid rows 
    """
    kept_rows: pd.DataFrame
    skipped_rows: list[SkippedRow] = field(default_factory=list)


def main() -> None:
    try:
        parsed_args = get_parsed_args()
        input_csv, output_csv = parsed_args.INPUT, parsed_args.output
        input_data = read_input_file(input_csv) 
        processed_result: ProcessedResult = process_input_dataframe(input_data)
        print(processed_result.kept_rows)
        summary = compute_summary(processed_result)

    except (FileReadingError) as error:
        print(str(error), file=sys.stderr)
        sys.exit(1)

def compute_summary(data: ProcessedResult) -> ...:
    #documentation
    ...
    #start from here ->> go to gemini and see where it explained the commads for calculating the summary check the structure for Processed Result before starting to understand what your dealing with, Remeber - you got this



def get_trimmed_string(value: str) -> None | str:
    trimmed = value.strip().title()
    if not trimmed:
        return None
    return trimmed

def process_input_dataframe(dataframe: pd.DataFrame) -> ...:# ProcessedResult:
    #documentation
    seen_ids = set()
    valid_rows = []
    skipped_rows = []
    for index, row in enumerate(dataframe.itertuples(), start=1):
        parsed_row = parse_row(row, seen_ids) 
        if parsed_row['isValid']:
            valid_rows.append(parsed_row['clean_row'])
            
        else:
            toSkip: SkippedRow = {
                'row_number': index,
                'reason': parsed_row['reason']
            }
            skipped_rows.append(toSkip)
    kept_rows = get_valid_dataframe(valid_rows) 
    return ProcessedResult(
        kept_rows,
        skipped_rows
    )


def get_valid_dataframe(rows: list[dict[str, int| str]]) -> pd.DataFrame:
    #documentation
    valid_rows = pd.DataFrame(rows)
    valid_rows = valid_rows.astype({'quantity': int, 'unit_price': int})
    return valid_rows
        

def parse_row(row: Any, seen_ids: set[str]) -> dict:
    #documentation
    sale_id = get_trimmed_string(row.sale_id)
    if sale_id is None:
        return {'isValid': False, 'reason': ''} 
    product = get_trimmed_string(row.product)
    if product is None:
        return {'isValid': False, 'reason': ''} 
    category  = get_trimmed_string(row.category)
    quantity = row.quantity
    if not (
        QUANTITY_PATTERN.fullmatch(quantity) and 
        1 <= int(quantity) <= 1000000
    ):
        return {'isValid': False, 'reason': ''} 
    unit_price = get_price(row.unit_price.lower())
    if unit_price is None:
        return {'isValid': False, 'reason': ''} 
    if sale_id in seen_ids:
        return {'isValid': False, 'reason': ''}
    else:
        seen_ids.add(sale_id) 
    return {'isValid': True, 'clean_row': {
        'sale_id': sale_id, 'product': product,
        'category': category or 'Uncategorised',
        'quantity': quantity, 'unit_price': unit_price
    }} 

def get_price(value: str) -> int | None:
    #doc

    if match := PRICE_PATTERN.fullmatch(value):
        amount = match.group(1).strip()
        price = amount.replace(',', '')
        return int(price)
    return None

        


# you have 2 questions, removing the extra non numerics in the quantity of unit price before int(), and also .strip and .lower() on the headers in input data because youll need to check for the values, and also mbu you need to catch empty file with 0 byte error and not .empty, does dataclass have a short hand property

# Column	Rule
# sale_id	must not be empty; s001 and S001 are the same
# product	must not be empty; collapse repeated spaces; use Python's title case
# category	same cleaning; if empty, use Uncategorised
# quantity	digits 0–9 only, from 1 to 1000000
# unit_price	whole shillings, from 1 to 100000000






def read_input_file(file_name: str) -> pd.DataFrame:
    #documentation

    try:
        input_data = pd.read_csv(Path(file_name), dtype=str, keep_default_na=False)
        actual_headers = input_data.columns.str.strip().str.lower().tolist()
        if set(actual_headers) == EXPECTED_COLUMNS:
            input_data.columns = input_data.columns.str.strip().str.lower() # you might want to apply .title to this in the future
            return input_data
        else: 
            missing = [header for header in EXPECTED_COLUMNS if header not in actual_headers]
            raise FileReadingError(f"Error: missing columns: {
                ', '.join(missing) if missing else None
                }")
    except (OSError):
        raise FileReadingError(f"Error: cannot read file: {file_name}")
    except pd.errors.EmptyDataError:
        raise FileReadingError(f"Error: file is empty: {file_name}")
        

        
# Dont forget to add ouput/ to gitignore, nd aso write to output

def get_parsed_args() -> argparse.Namespace:
    # documentation
    parser = argparse.ArgumentParser(
        description="""
This tool reads a messy sales csv file, parses its rows, groups
the data and the prints a report and outputs the summary in a 
csv file if provided.
    """
        )
    parser.add_argument(
        'INPUT', type=str, help="CSV file of sales"
    )
    parser.add_argument(
        "--out", type=str, help="also save the category summary as CSV",
        dest="output"
    )
    parsed_args = parser.parse_args()
    return parsed_args



# Argument	Needed?	Meaning
# input	yes	CSV file of sales
# --out FILE	no	also save the category summary as CSV
# python sales_summary.py sales.csv --out summary.csv


if __name__ == "__main__":
    main()