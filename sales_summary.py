import argparse
from pathlib import Path
import pandas as pd
import sys
from typing import TypedDict, NamedTuple
from typing import Any
import re
from dataclasses import dataclass, field

EXPECTED_COLUMNS = frozenset({"sale_id","product","category","quantity","unit_price"})
QUANTITY_PATTERN = re.compile(r"^[0-9]+$")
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

@dataclass
class Summary:
    """Represents the dta for the summary and the summary report

    Attributes:

    
    """
    kept_rows_number: int
    skipped_rows: list[SkippedRow]
    sales_by_category: pd.DataFrame
    top_product: pd.DataFrame
    total: int
    

def main() -> None:
    try:
        parsed_args = get_parsed_args()
        input_csv, output_csv = parsed_args.INPUT, parsed_args.output
        input_data = read_input_file(input_csv) 
        processed_result: ProcessedResult = process_input_dataframe(input_data)
        summary = compute_summary(processed_result)
        report = form_report(summary, output_csv)
        print('\n'.join(report))



    except (FileReadingError) as error:
        print(str(error), file=sys.stderr)
        sys.exit(1)

def form_report(data: Summary, output_file: str) -> list[str]:
    #doumentation
    report = []
    skipped_rows = data.skipped_rows
    category_summary = data.sales_by_category
    if skipped_rows:
        for row in skipped_rows:
            report.append(f"Skipped row {row['row_number']}: {row['reason']}")
    else:
        report.append('No rows were rejected.')
    report.append(f'Rows read: {len(skipped_rows) + data.kept_rows_number}')
    report.append(f'Rows kept: {data.kept_rows_number}')
    report.append(f'Rows skipped: {len(skipped_rows)}')
    report.append('')
    report.append('Sales by category')
    report.append('')
    if category_summary.empty:
        report.append('No rows was kept.')
    else:
        for row in category_summary.itertuples():
            report.append(f'{row.category}: {row.category} sold, UGX {row.total:,}')
    report.append('')
    if len(data.top_product) == 0:
        report.append('No top product available')
    else:
        product = data.top_product.iloc[0]
        report.append(f'Top product: {product['product']} (UGX {product['total']})')
    report.append(f'Grand total: UGX {data.total:,}')
    if output_file:
        report.append(f'Saved summary: {output_file}')
    return report
            


# Skipped row 4: duplicate sale_id
# Skipped row 6: bad quantity
# Skipped row 7: missing product
# Skipped row 8: bad unit_price
# Rows read: 8
# Rows kept: 4
# Rows skipped: 4

# Sales by category
# Dairy: 5 sold, UGX 17,500
# Uncategorised: 4 sold, UGX 6,000
# Bakery: 1 sold, UGX 5,000

# Top product: Milk (UGX 17,500)
# Grand total: UGX 28,500
# Saved summary: summary.csv


def compute_summary(data: ProcessedResult) -> Summary:
    #documentation
 
    kept_rows = data.kept_rows
    sales_by_category = kept_rows.groupby(
            ["category"], as_index=False
        )[[ 'quantity', 'total']].sum().sort_values('total', ascending=False)
    top_product = (kept_rows.groupby(
        'product', as_index=False)[['total']]
        .sum()
        .sort_values('total', ascending=False)
        .head(1)
        )
    print(top_product)
    total = int(sales_by_category['total'].sum())
    return Summary(
        kept_rows_number= len(kept_rows),
        skipped_rows= data.skipped_rows,
        sales_by_category= sales_by_category,
        top_product= top_product,
        total= total
        )
    # Debug whatever happens when there are no valid rows




def get_trimmed_string(value: str) -> None | str:
    trimmed = value.strip().title()
    if not trimmed:
        return None
    return trimmed

def process_input_dataframe(dataframe: pd.DataFrame) -> ProcessedResult:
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
    kept_rows = pd.DataFrame(valid_rows)
    return ProcessedResult(
        kept_rows,
        skipped_rows
    )




def parse_row(row: Any, seen_ids: set[str]) -> dict:
    #documentation
    sale_id = get_trimmed_string(row.sale_id)
    if sale_id is None:
        return {'isValid': False, 'reason': 'missing sale_id'}
    product = get_trimmed_string(row.product)
    if product is None:
        return {'isValid': False, 'reason': 'missing product'} 
    category  = get_trimmed_string(row.category)
    quantity = row.quantity
    if not (
        QUANTITY_PATTERN.fullmatch(quantity) and 
        1 <= (quantity := int(quantity)) <= 1000000
    ):
        return {'isValid': False, 'reason': 'bad quantity'} 
    unit_price = get_price(row.unit_price.lower())
    if unit_price is None:
        return {'isValid': False, 'reason': 'bad unit_price'} 
    if sale_id in seen_ids:
        return {'isValid': False, 'reason': 'duplicate sale_id'}
    else:
        seen_ids.add(sale_id) 
    return {'isValid': True, 'clean_row': {
        'sale_id': sale_id, 'product': product,
        'category': category or 'Uncategorised',
        'quantity': quantity, 'unit_price': unit_price,
        'total': (quantity * unit_price)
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