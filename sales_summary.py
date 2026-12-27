import argparse
from pathlib import Path
import csv

def main() -> None:
    parsed_args = get_parsed_args()
    input_csv, output_csv = parsed_args.input, parsed_args.output
    ...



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
        'input', type=str, help="CSV file of sales"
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