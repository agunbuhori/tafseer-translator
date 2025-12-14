#!/usr/bin/env python3
"""
Translate Tafsir by Surah Range
Usage:
    python3 translate_range.py <input_dir> <range>
    
Examples:
    python3 translate_range.py ar-tafsir-ibn-kathir 2-114       # Translate folders 2 to 114
    python3 translate_range.py ar-tafsir-ibn-kathir 1-5         # Translate folders 1 to 5
    python3 translate_range.py ar-tafsir-ibn-kathir 2           # Translate folder 2
    python3 translate_range.py ar-tafsir-ibn-kathir 1,3,5       # Translate folders 1, 3, and 5
    python3 translate_range.py ar-tafsir-ibn-kathir all         # Translate all folders (1-114)
    
Note: Input directory is relative to data/ folder
      Output will be in data/id-<input_dir>/
"""

import sys
import os
from pathlib import Path
from translate_tafsir import TafsirTranslator
import time
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def parse_range(range_str):
    """
    Parse range string into list of surah numbers
    
    Args:
        range_str: String like "2-114", "1-5", "2", "1,3,5", or "all"
        
    Returns:
        list: List of surah numbers to translate
    """
    if range_str.lower() == 'all':
        return list(range(1, 115))  # 1 to 114
    
    surahs = []
    
    # Handle comma-separated values: "1,3,5"
    if ',' in range_str:
        parts = range_str.split(',')
        for part in parts:
            part = part.strip()
            if '-' in part:
                # Handle range within comma: "1-3,5"
                start, end = part.split('-')
                surahs.extend(range(int(start), int(end) + 1))
            else:
                surahs.append(int(part))
        return sorted(set(surahs))  # Remove duplicates and sort
    
    # Handle range: "2-114"
    if '-' in range_str:
        start, end = range_str.split('-')
        return list(range(int(start.strip()), int(end.strip()) + 1))
    
    # Handle single number: "2"
    return [int(range_str.strip())]

def find_surah_files(surah_number, input_dir):
    """
    Find all files for a specific surah folder
    
    Args:
        surah_number: Surah number (1-114)
        input_dir: Input directory path
        
    Returns:
        list: List of file paths for this surah
    """
    input_path = Path(input_dir)
    files = []
    
    # Only check for surah directory (e.g., 1/, 2/, 3/ folders)
    # Each folder contains ayah files: 1.json, 2.json, 3.json, etc.
    surah_dir = input_path / str(surah_number)
    if surah_dir.exists() and surah_dir.is_dir():
        ayah_files = sorted(surah_dir.glob('*.json'), key=lambda x: int(x.stem))
        files.extend([str(f) for f in ayah_files])
    
    return files

def main():
    """Main function"""
    # Get API key from environment variable
    OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY')
    if not OPENAI_API_KEY:
        print("\n✗ Error: OPENAI_API_KEY not found in environment variables")
        print("Please create a .env file with your API key:")
        print("  OPENAI_API_KEY=your-api-key-here")
        sys.exit(1)
    
    # Check arguments
    if len(sys.argv) < 3:
        print("="*70)
        print("Tafsir Translation by Surah Range")
        print("="*70)
        print("\nUsage:")
        print("  python3 translate_range.py <input_dir> <range>")
        print("\nExamples:")
        print("  python3 translate_range.py ar-tafsir-ibn-kathir 2-114")
        print("  python3 translate_range.py ar-tafsir-ibn-kathir 1-5")
        print("  python3 translate_range.py ar-tafsir-ibn-kathir 2")
        print("  python3 translate_range.py ar-tafsir-ibn-kathir 1,3,5")
        print("  python3 translate_range.py ar-tafsir-ibn-kathir all")
        print("\nNote:")
        print("  - Input directory is relative to data/ folder")
        print("  - Output will be in data/id-<input_dir>/")
        print("\nExamples with different sources:")
        print("  python3 translate_range.py ar-tafsir-ibn-kathir 1-114")
        print("  python3 translate_range.py ar-tafsir-jalalayn 1-114")
        print("  python3 translate_range.py ar-quran-text 1-114")
        print("="*70)
        sys.exit(1)
    
    # Get input directory and range from arguments
    input_dir_name = sys.argv[1]
    range_str = sys.argv[2]
    
    # Configuration - use data/ as base path
    BASE_DIR = 'data'
    INPUT_DIR = os.path.join(BASE_DIR, input_dir_name)
    
    # Generate output directory by replacing 'ar-' with 'id-'
    if input_dir_name.startswith('ar-'):
        output_dir_name = input_dir_name.replace('ar-', 'id-', 1)
    else:
        output_dir_name = f'id-{input_dir_name}'
    OUTPUT_DIR = os.path.join(BASE_DIR, output_dir_name)
    
    # Validate input directory exists
    if not os.path.exists(INPUT_DIR):
        print(f"\n✗ Error: Input directory not found: {INPUT_DIR}")
        print(f"\nAvailable directories in {BASE_DIR}/:")
        try:
            dirs = [d for d in os.listdir(BASE_DIR) if os.path.isdir(os.path.join(BASE_DIR, d))]
            for d in sorted(dirs):
                print(f"  - {d}")
        except:
            pass
        sys.exit(1)
    
    # Parse range
    try:
        surahs = parse_range(range_str)
    except Exception as e:
        print(f"\n✗ Error parsing range '{range_str}': {e}")
        print("\nPlease use format like: 2-114, 1-5, 2, 1,3,5, or 'all'")
        sys.exit(1)
    
    # Validate surahs
    invalid = [s for s in surahs if s < 1 or s > 114]
    if invalid:
        print(f"\n✗ Error: Invalid surah numbers: {invalid}")
        print("Surah numbers must be between 1 and 114")
        sys.exit(1)
    
    # Display info
    print("="*70)
    print("Tafsir Translation by Surah Range")
    print("="*70)
    print(f"\n📂 Input:  {INPUT_DIR}")
    print(f"📂 Output: {OUTPUT_DIR}")
    print(f"\nRange: {range_str}")
    print(f"Surahs to translate: {len(surahs)}")
    if len(surahs) <= 10:
        print(f"Surah numbers: {surahs}")
    else:
        print(f"Surah numbers: {surahs[0]}-{surahs[-1]} ({len(surahs)} surahs)")
    print()
    
    # Collect all files
    all_files = []
    for surah_num in surahs:
        files = find_surah_files(surah_num, INPUT_DIR)
        if files:
            all_files.extend(files)
        else:
            print(f"⚠️  Warning: No files found in folder {surah_num}")
    
    if not all_files:
        print("\n✗ Error: No files found to translate")
        sys.exit(1)
    
    print(f"📁 Found {len(all_files)} files to translate")
    print()
    
    # Confirm
    response = input("Start translation? (y/n): ").strip().lower()
    if response != 'y':
        print("Translation cancelled.")
        sys.exit(0)
    
    print()
    print("="*70)
    print("Starting Translation...")
    print("="*70)
    
    # Initialize translator
    translator = TafsirTranslator(api_key=OPENAI_API_KEY)
    
    # Track progress
    start_time = time.time()
    success_count = 0
    error_count = 0
    current_surah = None
    
    # Translate files
    skipped_count = 0
    for i, input_file in enumerate(all_files, 1):
        # Get surah number from path (file is always inside a folder like 1/1.json, 2/5.json)
        parts = Path(input_file).parts
        surah = int(parts[-2])  # Folder name is the surah number
        
        # Show surah change
        if current_surah != surah:
            if current_surah is not None:
                print()
            print(f"\n📖 Surah {surah}")
            print("-" * 70)
            current_surah = surah
        
        # Calculate output path
        relative_path = Path(input_file).relative_to(INPUT_DIR)
        output_file = Path(OUTPUT_DIR) / relative_path
        
        # Check if output file already exists
        if output_file.exists():
            print(f"[{i}/{len(all_files)}] {relative_path}... ⏭️  (already exists)")
            skipped_count += 1
            continue
        
        print(f"[{i}/{len(all_files)}] {relative_path}...", end=' ', flush=True)
        
        try:
            # Translate file
            translator.translate_file(str(input_file), str(output_file), 
                                     show_progress=False, use_batch=True)
            success_count += 1
            print("✓")
        except Exception as e:
            error_count += 1
            print(f"✗ Error: {e}")
    
    # Summary
    elapsed = time.time() - start_time
    print()
    print("="*70)
    print("Translation Complete!")
    print("="*70)
    print(f"\n✓ Successfully translated: {success_count} files")
    if skipped_count > 0:
        print(f"⏭️  Skipped (already exist): {skipped_count} files")
    if error_count > 0:
        print(f"✗ Errors: {error_count} files")
    print(f"⏱️  Total time: {elapsed/60:.1f} minutes ({elapsed:.0f} seconds)")
    print(f"📁 Output directory: {OUTPUT_DIR}")
    print()
    
    if error_count > 0:
        print("⚠️  Some files had errors. Please check the output above.")
    
    print("="*70)

if __name__ == '__main__':
    main()
