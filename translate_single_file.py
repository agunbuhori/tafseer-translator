#!/usr/bin/env python3
"""
Translate a single specific file - with dynamic input
"""

import sys
import os
from translate_tafsir import TafsirTranslator
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def main():
    # Check if file path is provided as argument
    if len(sys.argv) > 1:
        # Get file path from command line argument
        input_file = sys.argv[1]
    else:
        # Prompt user for input
        print("Enter the file path to translate (e.g., data/ar-tafsir-ibn-kathir/1/1.json):")
        input_file = input().strip()
    
    # Validate input file exists
    if not os.path.exists(input_file):
        print(f"\n✗ Error: File not found: {input_file}")
        print("\nPlease provide a valid file path.")
        print("Example: data/ar-tafsir-ibn-kathir/1/1.json")
        sys.exit(1)
    
    # Determine output file path
    # Replace 'ar-tafsir-ibn-kathir' with 'id-tafsir-ibn-kathir'
    if 'ar-tafsir-ibn-kathir' in input_file:
        output_file = input_file.replace('ar-tafsir-ibn-kathir', 'id-tafsir-ibn-kathir')
    else:
        # If pattern not found, add '-translated' to filename
        base, ext = os.path.splitext(input_file)
        output_file = f"{base}-translated{ext}"
    
    print("="*60)
    print("Single File Translation - Arabic to Indonesian")
    print("="*60)
    print(f"\nInput:  {input_file}")
    print(f"Output: {output_file}")
    print()
    
    try:
        # Get API key from environment
        OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY')
        if not OPENAI_API_KEY:
            print("\n✗ Error: OPENAI_API_KEY not found in environment variables")
            print("Please create a .env file with your API key:")
            print("  OPENAI_API_KEY=your-api-key-here")
            sys.exit(1)
        
        # Initialize translator
        translator = TafsirTranslator(api_key=OPENAI_API_KEY)
        
        # Translate the file with batch translation enabled for better performance
        translator.translate_file(input_file, output_file, show_progress=True, use_batch=True)
        
        print("\n" + "="*60)
        print("✓ Translation complete!")
        print("="*60)
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
