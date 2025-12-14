#!/usr/bin/env python3
"""
Demonstration of batch translation benefits with different file sizes
"""

from translate_tafsir import TafsirTranslator
import os
import time
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def demo_batch_vs_individual():
    """
    This demo shows the performance difference between batch and individual translation
    """
    
    OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY')
    if not OPENAI_API_KEY:
        print("\n✗ Error: OPENAI_API_KEY not found in environment variables")
        print("Please create a .env file with your API key:")
        print("  OPENAI_API_KEY=your-api-key-here")
        return
    
    print("="*70)
    print("BATCH TRANSLATION DEMO")
    print("="*70)
    print()
    print("This script demonstrates the performance improvement of batch translation")
    print("compared to individual ayah translation.")
    print()
    
    # Test file with multiple ayahs
    test_file = 'data/ar-tafsir-ibn-kathir/114.json'
    
    if not os.path.exists(test_file):
        print(f"❌ Test file not found: {test_file}")
        print("Please make sure the data directory exists.")
        return
    
    translator = TafsirTranslator(api_key=OPENAI_API_KEY)
    
    # Read the file to see how many ayahs it has
    import json
    with open(test_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    num_ayahs = len(data.get('ayahs', []))
    batch_size = translator.batch_size
    num_batches = (num_ayahs + batch_size - 1) // batch_size
    
    print(f"📊 Test file: {test_file}")
    print(f"   Ayahs: {num_ayahs}")
    print(f"   Batch size: {batch_size}")
    print(f"   Expected batches: {num_batches}")
    print()
    
    # Performance estimation
    avg_time_per_call = 15  # seconds (conservative estimate)
    
    print("⏱️  PERFORMANCE COMPARISON")
    print("-" * 70)
    print()
    
    # Individual translation estimate
    individual_time = num_ayahs * avg_time_per_call
    print(f"❌ Individual Translation (OLD METHOD):")
    print(f"   API Calls: {num_ayahs}")
    print(f"   Estimated Time: {individual_time} seconds ({individual_time/60:.1f} minutes)")
    print(f"   Cost: {num_ayahs} × API call cost")
    print()
    
    # Batch translation estimate
    batch_time = num_batches * avg_time_per_call * 2  # Batches take longer but fewer calls
    print(f"✅ Batch Translation (NEW METHOD):")
    print(f"   API Calls: {num_batches}")
    print(f"   Estimated Time: {batch_time} seconds ({batch_time/60:.1f} minutes)")
    print(f"   Cost: {num_batches} × API call cost")
    print()
    
    speedup = individual_time / batch_time
    cost_saving = ((individual_time - batch_time) / individual_time) * 100
    
    print(f"🚀 IMPROVEMENT:")
    print(f"   Speed: {speedup:.1f}x faster")
    print(f"   Time saved: {individual_time - batch_time} seconds")
    print(f"   Cost reduction: {cost_saving:.0f}%")
    print()
    
    print("-" * 70)
    print()
    
    # Ask if user wants to run actual test
    response = input("Would you like to run an actual batch translation test? (y/n): ").strip().lower()
    
    if response == 'y':
        print()
        print("🔄 Running batch translation test...")
        print()
        
        output_file = 'data/id-tafsir-ibn-kathir-demo/114.json'
        
        start = time.time()
        translator.translate_file(test_file, output_file, show_progress=True, use_batch=True)
        elapsed = time.time() - start
        
        print()
        print(f"✅ Actual batch translation time: {elapsed:.1f} seconds ({elapsed/60:.1f} minutes)")
        print(f"   Output saved to: {output_file}")
        print()
        
        if elapsed < batch_time:
            print(f"🎉 Even better than estimated! ({batch_time - elapsed:.1f} seconds faster)")
        else:
            print(f"⏱️  Close to estimate (within {elapsed - batch_time:.1f} seconds)")
    else:
        print()
        print("Test skipped. To enable batch translation in your scripts:")
        print()
        print("```python")
        print("translator.translate_file(input_file, output_file, use_batch=True)")
        print("```")
        print()
        print("Batch translation is now enabled by default! 🎉")
    
    print()
    print("="*70)

if __name__ == '__main__':
    demo_batch_vs_individual()
