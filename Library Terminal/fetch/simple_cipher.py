#!/usr/bin/env python3
"""
Simple Substitution Cipher Program
Enhanced version that works with text files and CSV substitution mappings.
Supports command-line arguments for processing txt files.
"""

import csv
import os
import sys
import argparse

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

def read_text_file(filename):
    """
    Read content from a text file.
    """
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            content = f.read()
        print(f"Read {len(content)} characters from {filename}")
        return content
    except FileNotFoundError:
        print(f"Error: File '{filename}' not found.")
        return None
    except Exception as e:
        print(f"Error reading file '{filename}': {e}")
        return None

def save_text_file(content, filename):
    """
    Save content to a text file.
    """
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"Saved {len(content)} characters to {filename}")
        return True
    except Exception as e:
        print(f"Error saving file '{filename}': {e}")
        return False

def process_txt_file(input_file, output_file, mapping, decrypt=False):
    """
    Process a txt file with substitution cipher.
    """
    # Read input file
    content = read_text_file(input_file)
    if content is None:
        return False
    
    # Apply cipher
    action = "Decrypting" if decrypt else "Encrypting"
    print(f"{action} content...")
    result = apply_substitution_cipher(content, mapping, reverse=decrypt)
    
    # Save output file
    return save_text_file(result, output_file)

def main():
    """
    Enhanced main function with command-line argument support.
    """
    parser = argparse.ArgumentParser(
        description="Apply substitution cipher to text files",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python simple_cipher.py                           # Interactive mode
  python simple_cipher.py input.txt                # Encrypt input.txt
  python simple_cipher.py input.txt -d             # Decrypt input.txt
  python simple_cipher.py input.txt -o output.txt  # Specify output file
  python simple_cipher.py input.txt -s custom.csv  # Use custom substitutions
        """
    )
    
    parser.add_argument('input_file', nargs='?',
                       help='Input text file to process')
    parser.add_argument('-o', '--output',
                       help='Output file (default: auto-generated)')
    parser.add_argument('-s', '--substitutions', 
                       default='substitutions.csv',
                       help='CSV file with substitution mappings (default: substitutions.csv)')
    parser.add_argument('-d', '--decrypt', 
                       action='store_true',
                       help='Decrypt instead of encrypt')
    
    args = parser.parse_args()
    
    # Load substitution mapping
    substitutions_file = args.substitutions
    if not os.path.exists(substitutions_file):
        print(f"Error: {substitutions_file} not found in current directory.")
        return
    
    print(f"Loading substitution mapping from {substitutions_file}...")
    mapping = load_substitution_mapping(substitutions_file)
    
    # If no input file specified, run interactive mode
    if not args.input_file:
        run_interactive_mode(mapping)
        return
    
    # Process the input file
    if not os.path.exists(args.input_file):
        print(f"Error: Input file '{args.input_file}' not found.")
        return
    
    # Generate output filename if not provided
    if not args.output:
        base_name = os.path.splitext(args.input_file)[0]
        suffix = "_decrypted" if args.decrypt else "_encrypted"
        args.output = f"{base_name}{suffix}.txt"
    
    # Process the file
    success = process_txt_file(args.input_file, args.output, mapping, args.decrypt)
    
    if success:
        action = "Decrypted" if args.decrypt else "Encrypted"
        print(f"\n✅ Successfully {action.lower()} {args.input_file}")
        print(f"📄 Output saved to: {args.output}")
    else:
        print(f"\n❌ Failed to process {args.input_file}")

def run_interactive_mode(mapping):
    """
    Interactive mode for testing the cipher.
    """
    print("\n" + "="*50)
    print("SUBSTITUTION CIPHER - Interactive Mode")
    print("="*50)
    
    # Show the mapping
    print("\nSubstitution Mapping:")
    print("Original -> Transformed")
    print("-" * 25)
    for orig, trans in sorted(mapping.items()):
        if orig.islower():  # Only show lowercase to avoid duplicates
            print(f"   {orig}     ->     {trans}")
    
    # Demo with some test text
    test_text = "hello world! this is a test message."
    print(f"\nDemo:")
    print(f"Original text: {test_text}")
    
    # Encrypt
    encrypted = apply_substitution_cipher(test_text, mapping)
    print(f"Encrypted:     {encrypted}")
    
    # Decrypt
    decrypted = apply_substitution_cipher(encrypted, mapping, reverse=True)
    print(f"Decrypted:     {decrypted}")
    
    # Interactive commands
    print("\n" + "="*50)
    print("Commands:")
    print("  encrypt <text>     - Encrypt text")
    print("  decrypt <text>     - Decrypt text")
    print("  file <filename>    - Process a text file")
    print("  quit               - Exit program")
    print("="*50)
    
    while True:
        try:
            user_input = input("\n> ").strip()
            
            if user_input.lower() == 'quit':
                break
            
            if user_input.startswith('encrypt '):
                text = user_input[8:]  # Remove 'encrypt ' prefix
                result = apply_substitution_cipher(text, mapping)
                print(f"Encrypted: {result}")
                
            elif user_input.startswith('decrypt '):
                text = user_input[8:]  # Remove 'decrypt ' prefix
                result = apply_substitution_cipher(text, mapping, reverse=True)
                print(f"Decrypted: {result}")
                
            elif user_input.startswith('file '):
                filename = user_input[5:]  # Remove 'file ' prefix
                if os.path.exists(filename):
                    content = read_text_file(filename)
                    if content:
                        print(f"File preview: {content[:100]}...")
                        
                        choice = input("Encrypt or decrypt? (e/d): ").lower()
                        if choice == 'e':
                            result = apply_substitution_cipher(content, mapping)
                            output_file = filename.replace('.txt', '_encrypted.txt')
                        elif choice == 'd':
                            result = apply_substitution_cipher(content, mapping, reverse=True)
                            output_file = filename.replace('.txt', '_decrypted.txt')
                        else:
                            print("Invalid choice.")
                            continue
                        
                        if save_text_file(result, output_file):
                            print(f"✅ Result saved to: {output_file}")
                else:
                    print(f"File '{filename}' not found.")
            
            else:
                print("Usage: 'encrypt <text>', 'decrypt <text>', 'file <filename>', or 'quit'")
                
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    main()
