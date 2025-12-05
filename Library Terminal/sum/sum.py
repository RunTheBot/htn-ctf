#!/usr/bin/env python3
import os
import re
import argparse
from PyPDF2 import PdfReader

def extract_text_from_pdf(path):
    reader = PdfReader(path)
    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""
    return text

def sum_numbers_in_text(text):
    # find all sequences of digits (\d+)
    nums = re.findall(r"\d+", text)
    return sum(int(n) for n in nums)

def main():
    parser = argparse.ArgumentParser(
        description="Sum all numbers in text of PDFs in a directory"
    )
    parser.add_argument(
        "directory",
        help="Path to directory containing PDF files"
    )
    args = parser.parse_args()

    total_sum = 0
    for entry in os.scandir(args.directory):
        if entry.is_file() and entry.name.lower().endswith(".pdf"):
            txt = extract_text_from_pdf(entry.path)
            total_sum += sum_numbers_in_text(txt)

    print(f"Total sum: {total_sum}")

if __name__ == "__main__":
    main()