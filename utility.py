#!/usr/bin/env python3
"""
Utility script to check translation progress and manage files
"""

import json
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


def count_files(directory, pattern='*.json'):
    """Count JSON files in directory"""
    path = Path(directory)
    if not path.exists():
        return 0
    return len(list(path.rglob(pattern)))


def check_progress():
    """Check translation progress"""
    # Read from environment variables with defaults
    input_dir = os.environ.get('INPUT_DIR', 'data/ar-tafsir-ibn-kathir')
    output_dir = os.environ.get('OUTPUT_DIR', 'data/id-tafsir-ibn-kathir')
    
    print("="*60)
    print("Translation Progress Report")
    print("="*60)
    
    # Count files
    total_files = count_files(input_dir)
    translated_files = count_files(output_dir)
    
    print(f"\nSource files (Arabic): {total_files}")
    print(f"Translated files (English): {translated_files}")
    
    if total_files > 0:
        percentage = (translated_files / total_files) * 100
        print(f"Progress: {percentage:.1f}%")
        print(f"Remaining: {total_files - translated_files} files")
    
    print()


def list_untranslated_files(limit=10):
    """List files that haven't been translated yet"""
    # Read from environment variables with defaults
    input_dir = Path(os.environ.get('INPUT_DIR', 'data/ar-tafsir-ibn-kathir'))
    output_dir = Path(os.environ.get('OUTPUT_DIR', 'data/id-tafsir-ibn-kathir'))
    
    if not input_dir.exists():
        print(f"Input directory not found: {input_dir}")
        return
    
    input_files = set(f.relative_to(input_dir) for f in input_dir.rglob('*.json'))
    
    if output_dir.exists():
        output_files = set(f.relative_to(output_dir) for f in output_dir.rglob('*.json'))
    else:
        output_files = set()
    
    untranslated = sorted(input_files - output_files)
    
    print("="*60)
    print(f"Untranslated Files (showing first {limit})")
    print("="*60)
    
    if not untranslated:
        print("All files have been translated!")
    else:
        for i, file in enumerate(untranslated[:limit], 1):
            print(f"{i}. {file}")
        
        if len(untranslated) > limit:
            print(f"\n... and {len(untranslated) - limit} more")
    
    print()


def verify_translated_files(sample_size=5):
    """Verify that translated files contain both original and translated text"""
    # Read from environment variables with defaults
    output_dir = Path(os.environ.get('OUTPUT_DIR', 'data/id-tafsir-ibn-kathir'))
    
    if not output_dir.exists():
        print("No translated files found")
        return
    
    print("="*60)
    print(f"Verifying Translated Files (sample size: {sample_size})")
    print("="*60)
    
    files = list(output_dir.rglob('*.json'))[:sample_size]
    
    for file_path in files:
        print(f"\n✓ Checking: {file_path.name}")
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Check structure
            if isinstance(data, dict):
                if 'ayahs' in data:
                    # Multi-ayah format
                    for ayah in data['ayahs']:
                        if 'text' in ayah and 'original_text' in ayah:
                            print(f"  - Ayah {ayah.get('ayah', '?')}: OK")
                        else:
                            print(f"  - Ayah {ayah.get('ayah', '?')}: Missing fields")
                elif 'text' in data:
                    # Single ayah format
                    if 'original_text' in data:
                        print(f"  - Single ayah: OK")
                    else:
                        print(f"  - Single ayah: Missing original_text")
        
        except Exception as e:
            print(f"  ✗ Error reading file: {e}")
    
    print()


def estimate_cost():
    """Estimate OpenAI API cost"""
    # Read from environment variables with defaults
    input_dir = Path(os.environ.get('INPUT_DIR', 'data/ar-tafsir-ibn-kathir'))
    
    if not input_dir.exists():
        print("Input directory not found")
        return
    
    total_chars = 0
    file_count = 0
    
    print("="*60)
    print("Cost Estimation")
    print("="*60)
    print("\nAnalyzing files...")
    
    for json_file in input_dir.rglob('*.json'):
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Count characters
            if isinstance(data, dict):
                if 'ayahs' in data:
                    for ayah in data['ayahs']:
                        if 'text' in ayah:
                            total_chars += len(ayah['text'])
                elif 'text' in data:
                    total_chars += len(data['text'])
            
            file_count += 1
            
        except Exception:
            continue
    
    # Calculate cost for OpenAI
    # Rough estimate: 1 character ≈ 0.4 tokens (for Arabic/English mix)
    # gpt-4o-mini: $0.150 per 1M input tokens, $0.600 per 1M output tokens
    estimated_input_tokens = int(total_chars * 0.4)
    estimated_output_tokens = int(total_chars * 0.6)  # Assuming similar length output
    
    input_cost_per_million = 0.150
    output_cost_per_million = 0.600
    
    input_cost = (estimated_input_tokens / 1000000) * input_cost_per_million
    output_cost = (estimated_output_tokens / 1000000) * output_cost_per_million
    total_cost = input_cost + output_cost
    
    print(f"\nTotal files: {file_count}")
    print(f"Total characters: {total_chars:,}")
    print(f"Estimated input tokens: {estimated_input_tokens:,}")
    print(f"Estimated output tokens: {estimated_output_tokens:,}")
    print(f"\nPricing (gpt-4o-mini):")
    print(f"  - Input: $0.150 per 1M tokens")
    print(f"  - Output: $0.600 per 1M tokens")
    print(f"\n  Input cost: ${input_cost:.2f}")
    print(f"  Output cost: ${output_cost:.2f}")
    print(f"  Total estimated cost: ${total_cost:.2f}")
    print(f"\nNote: For better quality, use gpt-4o (~20x more expensive)")
    
    print()


def main():
    """Main menu"""
    while True:
        print("\n" + "="*60)
        print("Tafsir Translation Utility")
        print("="*60)
        print("\n1. Check progress")
        print("2. List untranslated files")
        print("3. Verify translated files")
        print("4. Estimate API cost")
        print("5. Exit")
        
        choice = input("\nSelect option (1-5): ").strip()
        
        if choice == '1':
            check_progress()
        elif choice == '2':
            list_untranslated_files()
        elif choice == '3':
            verify_translated_files()
        elif choice == '4':
            estimate_cost()
        elif choice == '5':
            print("\nGoodbye!")
            break
        else:
            print("\nInvalid option. Please try again.")


if __name__ == '__main__':
    main()
