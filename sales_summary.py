import argparse
from pathlib import Path
import pandas as pd
import sys
from typing import TypedDict


EXPECTED_COLUMNS = frozenset({"sale_id","product","category","quantity","unit_price"})

class FileReadingError(Exception):
    "Raised if an error occurs while the input file is being read."

class SkippedRow(TypedDict):
    """Represents a skipped row
    
    Attributes:
        row_number: the position of the row in the data
        reason: reason why the row was skipped
    """

def main() -> None:
    try:
        parsed_args = get_parsed_args()
        input_csv, output_csv = parsed_args.INPUT, parsed_args.output
        input_data = read_input_file(input_csv) 
        processed_result = process_input_dataframe(input_data)
    except (FileReadingError) as error:
        print(str(error), file=sys.stderr)
        sys.exit(1)

def process_input_dataframe(dataframe: pd.DataFrame) -> ...:# ProcessedResult:
    #documentation
    seen_ids = set()
    valid_rows = []
    skipped_rows = []
    for index, row in enumerate(dataframe.to_dict(orient="records"), start=1):
        parsed_row = parse_row(row) 

def parse_row(row) -> ...:
    ...






def read_input_file(file_name: str) -> pd.DataFrame:
    #documentation

    try:
        input_data = pd.read_csv(Path(file_name), dtype=str, keep_default_na=False)
        if input_data.empty:
            raise FileReadingError(f"Error: file is empty: {file_name}")
        actual_headers = input_data.columns.str.strip().str.lower().tolist()
        hasExpectedHeaders = (
            len(EXPECTED_COLUMNS) == len(actual_headers)
            and set(actual_headers) == EXPECTED_COLUMNS
        )
        if hasExpectedHeaders:
            return input_data
        else: 
            missing = []
            for header in EXPECTED_COLUMNS:
                if header not in actual_headers:
                    missing.append(header)
            raise FileReadingError(f"Error: missing columns: {
                ', '.join(missing) if missing else None
            }");
    except OSError:
        raise FileReadingError(f"Error: cannot read file: {file_name}")

        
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