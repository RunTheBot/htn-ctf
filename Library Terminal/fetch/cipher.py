#!/usr/bin/env python3
"""
Substitution Cipher Program
Reads a PDF file, applies substitution cipher based on CSV mapping, and outputs to TXT format.
"""

import csv
import argparse
import os
import sys
from pathlib import Path

# Try to import PyPDF2 for PDF reading
try:
    import PyPDF2
    PDF_SUPPORT = True
except ImportError:
    PDF_SUPPORT = False
    print("Warning: PyPDF2 not installed. PDF support disabled.")
    print("Install with: pip install PyPDF2")

def load_substitution_mapping(csv_file):
    """
    Load substitution mapping from CSV file.
    Returns a dictionary mapping original characters to transformed characters.
    """
    mapping = {}
    try:
        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                original = row['Original'].strip()
                transformed = row['Transformed'].strip()
                mapping[original] = transformed
                # Also add uppercase mappings
                mapping[original.upper()] = transformed.upper()
        
        print(f"Loaded {len(mapping)//2} character mappings from {csv_file}")
        return mapping
    
    except FileNotFoundError:
        print(f"Error: Substitution file '{csv_file}' not found.")
        sys.exit(1)
    except Exception as e:
        print(f"Error reading substitution file: {e}")
        sys.exit(1)

def extract_text_from_pdf(pdf_file):
    """
    Extract text from a PDF file using PyPDF2.
    Returns the extracted text as a string.
    """
    if not PDF_SUPPORT:
        print("Error: PDF support not available. Please install PyPDF2.")
        sys.exit(1)
    
    try:
        text = ""
        with open(pdf_file, 'rb') as f:
            pdf_reader = PyPDF2.PdfReader(f)
            num_pages = len(pdf_reader.pages)
            
            print(f"Processing PDF with {num_pages} pages...")
            
            for page_num in range(num_pages):
                page = pdf_reader.pages[page_num]
                page_text = page.extract_text()
                text += page_text + "\n"
                print(f"Processed page {page_num + 1}/{num_pages}")
        
        return text
    
    except FileNotFoundError:
        print(f"Error: PDF file '{pdf_file}' not found.")
        sys.exit(1)
    except Exception as e:
        print(f"Error reading PDF file: {e}")
        sys.exit(1)

def read_text_file(txt_file):
    """
    Read text from a plain text file.
    Returns the text as a string.
    """
    try:
        with open(txt_file, 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        print(f"Error: Text file '{txt_file}' not found.")
        sys.exit(1)
    except Exception as e:
        print(f"Error reading text file: {e}")
        sys.exit(1)

def apply_substitution_cipher(text, mapping, reverse=False):
    """
    Apply substitution cipher to the text.
    
    Args:
        text: Input text to transform
        mapping: Dictionary of character mappings
        reverse: If True, reverse the mapping (decrypt instead of encrypt)
    
    Returns:
        Transformed text
    """
    if reverse:
        # Create reverse mapping for decryption
        reverse_mapping = {v: k for k, v in mapping.items()}
        mapping = reverse_mapping
    
    result = ""
    transformed_chars = 0
    
    for char in text:
        if char in mapping:
            result += mapping[char]
            transformed_chars += 1
        else:
            result += char  # Keep unchanged if not in mapping
    
    print(f"Transformed {transformed_chars} characters")
    return result

def save_to_file(text, output_file):
    """
    Save the transformed text to a file.
    """
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(text)
        print(f"Output saved to: {output_file}")
    except Exception as e:
        print(f"Error saving output file: {e}")
        sys.exit(1)

def main():
    """
    Main function to handle command line arguments and process files.
    """
    parser = argparse.ArgumentParser(
        description="Apply substitution cipher to PDF or text files",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python cipher.py input.pdf -s substitutions.csv -o output.txt
  python cipher.py input.txt -s substitutions.csv -o output.txt --decrypt
  python cipher.py input.pdf -s substitutions.csv  # Auto-generate output filename
        """
    )
    
    parser.add_argument('input_file', 
                       help='Input file (PDF or TXT)')
    parser.add_argument('-s', '--substitutions', 
                       default='substitutions.csv',
                       help='CSV file with substitution mappings (default: substitutions.csv)')
    parser.add_argument('-o', '--output',
                       help='Output text file (default: auto-generated)')
    parser.add_argument('-d', '--decrypt', 
                       action='store_true',
                       help='Decrypt instead of encrypt (reverse the substitution)')
    parser.add_argument('--preview', 
                       action='store_true',
                       help='Show first 500 characters of result without saving')
    
    args = parser.parse_args()
    
    # Check if input file exists
    if not os.path.exists(args.input_file):
        print(f"Error: Input file '{args.input_file}' not found.")
        sys.exit(1)
    
    # Load substitution mapping
    print(f"Loading substitution mapping from {args.substitutions}...")
    mapping = load_substitution_mapping(args.substitutions)
    
    # Determine file type and extract text
    input_path = Path(args.input_file)
    file_extension = input_path.suffix.lower()
    
    print(f"Reading input from {args.input_file}...")
    
    if file_extension == '.pdf':
        text = extract_text_from_pdf(args.input_file)
    elif file_extension in ['.txt', '.text']:
        text = read_text_file(args.input_file)
    else:
        print(f"Warning: Unknown file extension '{file_extension}'. Treating as text file.")
        text = read_text_file(args.input_file)
    
    print(f"Extracted {len(text)} characters from input file")
    
    # Apply substitution cipher
    action = "Decrypting" if args.decrypt else "Encrypting"
    print(f"{action} text using substitution cipher...")
    
    transformed_text = apply_substitution_cipher(text, mapping, reverse=args.decrypt)
    
    # Preview mode
    if args.preview:
        print("\n" + "="*50)
        print("PREVIEW (first 500 characters):")
        print("="*50)
        print(transformed_text[:500])
        if len(transformed_text) > 500:
            print("\n... (truncated)")
        print("="*50)
        return
    
    # Generate output filename if not provided
    if not args.output:
        base_name = input_path.stem
        suffix = "_decrypted" if args.decrypt else "_encrypted"
        args.output = f"{base_name}{suffix}.txt"
    
    # Save to output file
    print(f"Saving output to {args.output}...")
    save_to_file(transformed_text, args.output)
    
    print(f"\n✅ Successfully processed {args.input_file}")
    print(f"📄 Output: {args.output}")
    print(f"📊 Original text length: {len(text)} characters")
    print(f"📊 Transformed text length: {len(transformed_text)} characters")

if __name__ == "__main__":
    main()
