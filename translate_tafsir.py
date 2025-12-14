#!/usr/bin/env python3
"""
Translate Arabic Tafsir Ibn Kathir to English using OpenAI API
"""

import json
import os
from pathlib import Path
from openai import OpenAI
from tqdm import tqdm
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class TafsirTranslator:
    def __init__(self, api_key=None):
        """
        Initialize the translator with OpenAI API key
        
        Args:
            api_key (str): OpenAI API key (or set OPENAI_API_KEY environment variable)
        """
        if api_key:
            self.client = OpenAI(api_key=api_key)
        else:
            # Will use OPENAI_API_KEY from environment
            self.client = OpenAI()
        
        self.source_language = 'Arabic'
        self.target_language = 'Indonesian'
        self.model = 'gpt-5.2'  # Using gpt-5.2 for better literal translation quality
        self.batch_size = 10  # Number of ayahs to translate in one API call
        self.max_text_length = 3000  # Maximum characters per text before splitting
        self.chunk_size = 2000  # Size of each chunk when splitting long texts
    
    def split_long_text(self, text, chunk_size=None):
        """
        Split a long text into smaller chunks at sentence boundaries
        
        Args:
            text (str): Text to split
            chunk_size (int): Maximum characters per chunk
            
        Returns:
            list: List of text chunks
        """
        if chunk_size is None:
            chunk_size = self.chunk_size
        
        if len(text) <= chunk_size:
            return [text]
        
        # Split on sentence boundaries (. or newline)
        chunks = []
        current_chunk = ""
        
        # Try to split on periods first
        sentences = text.split('. ')
        
        for sentence in sentences:
            # If adding this sentence would exceed chunk size
            if len(current_chunk) + len(sentence) + 2 > chunk_size and current_chunk:
                chunks.append(current_chunk.strip())
                current_chunk = sentence + '. '
            else:
                current_chunk += sentence + '. '
        
        # Add remaining text
        if current_chunk:
            chunks.append(current_chunk.strip())
        
        return chunks
    
    def translate_long_text(self, text, progress_bar=None):
        """
        Translate a very long text by splitting it into chunks and batch translating
        
        Args:
            text (str): Long Arabic text to translate
            progress_bar: Optional tqdm progress bar to update
            
        Returns:
            str: Translated Indonesian text
        """
        if len(text) <= self.max_text_length:
            # Text is not too long, translate normally
            return self.translate_text(text, progress_bar)
        
        if progress_bar:
            progress_bar.set_description(f"📝 Splitting long text ({len(text)} chars)")
        else:
            print(f"  📝 Text is long ({len(text)} chars), splitting into chunks...")
        
        # Split text into chunks
        chunks = self.split_long_text(text)
        
        if progress_bar:
            progress_bar.set_description(f"🔄 Translating {len(chunks)} chunks")
        else:
            print(f"  🔄 Translating {len(chunks)} chunks...")
        
        # Translate chunks in batches
        translated_chunks = []
        
        for i in range(0, len(chunks), self.batch_size):
            batch = chunks[i:i + self.batch_size]
            
            if progress_bar:
                progress_bar.set_description(f"🔄 Chunk batch {i//self.batch_size + 1}/{(len(chunks) + self.batch_size - 1)//self.batch_size}")
            else:
                print(f"  🔄 Processing chunk batch {i//self.batch_size + 1}/{(len(chunks) + self.batch_size - 1)//self.batch_size}...")
            
            # Translate this batch of chunks
            translated_batch = self.translate_batch(batch, progress_bar)
            translated_chunks.extend(translated_batch)
        
        # Join translated chunks back together
        result = ' '.join(translated_chunks)
        
        if progress_bar:
            progress_bar.set_description("✓ Long text translated")
        else:
            print(f"  ✓ Long text translation complete ({len(result)} chars)")
        
        return result
    
    def translate_batch(self, texts, progress_bar=None):
        """
        Translate multiple texts in a single API call for better performance
        
        Args:
            texts (list): List of Arabic texts to translate
            progress_bar: Optional tqdm progress bar to update
            
        Returns:
            list: List of translated Indonesian texts
        """
        if not texts:
            return []
        
        # Filter out empty texts
        non_empty_indices = [i for i, text in enumerate(texts) if text and text.strip()]
        non_empty_texts = [texts[i] for i in non_empty_indices]
        
        if not non_empty_texts:
            return texts
        
        try:
            # Create batch translation prompt
            batch_text = ""
            for idx, text in enumerate(non_empty_texts, 1):
                batch_text += f"[TEXT_{idx}]\n{text}\n\n"
            
            system_prompt = (
                "You are a professional translator specializing in Arabic to Indonesian translation, "
                "particularly for Islamic texts and Tafsir. You will receive multiple texts to translate. "
                "Each text is marked with [TEXT_N]. Translate each one and return them with the same markers."
            )
            
            user_prompt = (
                "Translate these Arabic texts into Indonesian. The translation must be natural and accurate. "
                "Do not summarize, change the meaning, distort, or anything similar. "
                "Sometimes, certain Arabic words need to be preserved to give proper understanding to Indonesian-speaking readers.\n\n"
                "Return the translations in the same format with markers:\n"
                "[TEXT_1]\n<translation>\n\n[TEXT_2]\n<translation>\n\nAnd so on.\n\n"
                f"Texts to translate:\n{batch_text}"
            )
            
            # Show progress
            if progress_bar:
                progress_bar.set_description(f"🔄 Translating batch of {len(non_empty_texts)}")
            else:
                print(f"  ⏳ Translating batch of {len(non_empty_texts)} texts (total {sum(len(t) for t in non_empty_texts)} chars)...")
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.1,
                max_completion_tokens=16000,
                stream=False,
                timeout=180  # 3 minute timeout for batch
            )
            
            result_text = response.choices[0].message.content.strip()
            
            # Parse the batch results
            translations = []
            current_text = ""
            for line in result_text.split('\n'):
                if line.startswith('[TEXT_'):
                    if current_text:
                        translations.append(current_text.strip())
                    current_text = ""
                else:
                    current_text += line + "\n"
            
            # Add the last translation
            if current_text:
                translations.append(current_text.strip())
            
            # Map back to original indices
            result = texts.copy()
            for i, idx in enumerate(non_empty_indices):
                if i < len(translations):
                    result[idx] = translations[i]
            
            if progress_bar:
                progress_bar.set_description("✓ Batch translated")
            else:
                print(f"  ✓ Batch translation complete")
            
            return result
            
        except Exception as e:
            if progress_bar:
                progress_bar.set_description(f"✗ Batch error: {str(e)[:30]}")
            else:
                print(f"  ✗ Batch translation error: {e}")
            # Fallback to individual translation
            print(f"  ⚠️  Falling back to individual translation...")
            return [self.translate_text(text, progress_bar) for text in texts]
    
    def translate_text(self, text, progress_bar=None):
        """
        Translate a single text from Arabic to Indonesian using OpenAI
        
        Args:
            text (str): Arabic text to translate
            progress_bar: Optional tqdm progress bar to update
            
        Returns:
            str: Translated Indonesian text
        """
        if not text or not text.strip():
            return text
        
        try:
            # Create a translation prompt for natural and accurate translation
            system_prompt = (
                "You are a professional translator specializing in Arabic to Indonesian translation, "
                "particularly for Islamic texts and Tafsir."
            )
            
            user_prompt = (
                "Translate this Arabic text into Indonesian. The translation must be natural and accurate. "
                "Do not summarize, change the meaning, distort, or anything similar. "
                "Sometimes, certain Arabic words need to be preserved to give proper understanding to Indonesian-speaking readers.\n\n"
                f"Text to translate:\n{text}"
            )
            
            # Show a spinner or message while waiting for API response
            if progress_bar:
                progress_bar.set_description("🔄 Translating...")
            else:
                print(f"  ⏳ Sending to OpenAI (text length: {len(text)} chars)...")
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.1,  # Very low temperature for literal translation
                max_completion_tokens=16000,  # Increased to handle long literal translations
                stream=False,
                timeout=120  # 2 minute timeout for long texts
            )
            
            if progress_bar:
                progress_bar.set_description("✓ Translated")
            else:
                print(f"  ✓ Translation received ({len(response.choices[0].message.content)} chars)")
            
            return response.choices[0].message.content.strip()
        except Exception as e:
            if progress_bar:
                progress_bar.set_description(f"✗ Error: {str(e)[:30]}")
            else:
                print(f"  ✗ Translation error: {e}")
            raise  # Re-raise the exception so we know what went wrong
            return text
    
    def translate_ayah_data(self, ayah_data, progress_bar=None):
        """
        Translate ayah data structure with support for long texts
        
        Args:
            ayah_data (dict): Dictionary containing ayah information
            progress_bar: Optional tqdm progress bar to update
            
        Returns:
            dict: Translated ayah data
        """
        translated_data = ayah_data.copy()
        
        # Translate the text field
        if 'text' in ayah_data:
            surah = ayah_data.get('surah', '?')
            ayah = ayah_data.get('ayah', '?')
            text = ayah_data['text']
            
            if progress_bar:
                progress_bar.set_description(f"📖 Surah {surah}, Ayah {ayah}")
            else:
                print(f"Translating Surah {surah}, Ayah {ayah} ({len(text)} chars)...")
            
            # Use long text translation if text is very long
            if len(text) > self.max_text_length:
                translated_data['text'] = self.translate_long_text(text, progress_bar)
            else:
                translated_data['text'] = self.translate_text(text, progress_bar)
            
            translated_data['original_text'] = text  # Keep original
        
        return translated_data
    
    def translate_file(self, input_path, output_path, show_progress=True, use_batch=True):
        """
        Translate a single JSON file with batch processing
        
        Args:
            input_path (str): Path to input JSON file
            output_path (str): Path to output translated JSON file
            show_progress (bool): Whether to show progress bar
            use_batch (bool): Whether to use batch translation (faster)
        """
        print(f"\n📄 Processing file: {input_path}")
        
        try:
            # Read the input file
            with open(input_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Handle different data structures
            if isinstance(data, dict):
                # Single ayah file (like 1/1.json)
                if 'text' in data:
                    text = data['text']
                    if show_progress:
                        print(f"  Translating Surah {data.get('surah', '?')}, Ayah {data.get('ayah', '?')} ({len(text)} chars)...")
                    
                    # Use long text translation for very long texts
                    if len(text) > self.max_text_length:
                        translated_text = self.translate_long_text(text)
                    else:
                        translated_text = self.translate_text(text)
                    
                    translated_data = data.copy()
                    translated_data['text'] = translated_text
                    translated_data['original_text'] = text
                    
                # Surah file with multiple ayahs (like 1.json) - USE BATCH
                elif 'ayahs' in data:
                    ayahs = data['ayahs']
                    total = len(ayahs)
                    
                    print(f"  Found {total} ayahs to translate")
                    
                    if use_batch and total > 1:
                        # Batch translation
                        translated_data = {'ayahs': []}
                        
                        # Process in batches
                        for i in range(0, total, self.batch_size):
                            batch = ayahs[i:i + self.batch_size]
                            batch_texts = [ayah.get('text', '') for ayah in batch]
                            
                            if show_progress:
                                print(f"  🔄 Batch {i//self.batch_size + 1}/{(total + self.batch_size - 1)//self.batch_size} (ayahs {i+1}-{min(i+self.batch_size, total)})")
                            
                            # Translate batch
                            translated_texts = self.translate_batch(batch_texts)
                            
                            # Create translated ayah data
                            for j, ayah in enumerate(batch):
                                translated_ayah = ayah.copy()
                                translated_ayah['text'] = translated_texts[j]
                                translated_ayah['original_text'] = ayah.get('text', '')
                                translated_data['ayahs'].append(translated_ayah)
                            
                            if show_progress:
                                print(f"  ✓ Batch {i//self.batch_size + 1} complete")
                    else:
                        # Individual translation (fallback)
                        translated_data = {'ayahs': []}
                        progress_bar = None
                        if show_progress:
                            progress_bar = tqdm(total=total, desc="Translating", 
                                              bar_format='{l_bar}{bar}| {n_fmt}/{total_fmt} [{elapsed}<{remaining}]')
                        
                        for ayah in ayahs:
                            translated_ayah = self.translate_ayah_data(ayah, progress_bar)
                            translated_data['ayahs'].append(translated_ayah)
                            if progress_bar:
                                progress_bar.update(1)
                        
                        if progress_bar:
                            progress_bar.close()
                else:
                    translated_data = data
                    
            elif isinstance(data, list):
                # List of ayahs - USE BATCH
                total = len(data)
                print(f"  Found {total} items to translate")
                
                if use_batch and total > 1:
                    translated_data = []
                    
                    # Process in batches
                    for i in range(0, total, self.batch_size):
                        batch = data[i:i + self.batch_size]
                        batch_texts = [item.get('text', '') for item in batch]
                        
                        if show_progress:
                            print(f"  🔄 Batch {i//self.batch_size + 1}/{(total + self.batch_size - 1)//self.batch_size} (items {i+1}-{min(i+self.batch_size, total)})")
                        
                        # Translate batch
                        translated_texts = self.translate_batch(batch_texts)
                        
                        # Create translated item data
                        for j, item in enumerate(batch):
                            translated_item = item.copy()
                            translated_item['text'] = translated_texts[j]
                            translated_item['original_text'] = item.get('text', '')
                            translated_data.append(translated_item)
                        
                        if show_progress:
                            print(f"  ✓ Batch {i//self.batch_size + 1} complete")
                else:
                    # Individual translation (fallback)
                    translated_data = []
                    progress_bar = None
                    if show_progress:
                        progress_bar = tqdm(total=total, desc="Translating", 
                                          bar_format='{l_bar}{bar}| {n_fmt}/{total_fmt} [{elapsed}<{remaining}]')
                    
                    for item in data:
                        translated_item = self.translate_ayah_data(item, progress_bar)
                        translated_data.append(translated_item)
                        if progress_bar:
                            progress_bar.update(1)
                    
                    if progress_bar:
                        progress_bar.close()
            else:
                translated_data = data
            
            # Create output directory if it doesn't exist
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            # Write the translated file
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(translated_data, f, ensure_ascii=False, indent=2)
            
            print(f"✓ Saved translated file to: {output_path}")
            
        except Exception as e:
            if progress_bar:
                progress_bar.close()
            print(f"✗ Error processing file {input_path}: {e}")
    
    def translate_directory(self, input_dir, output_dir, file_pattern='*.json'):
        """
        Translate all JSON files in a directory and subdirectories
        
        Args:
            input_dir (str): Input directory path
            output_dir (str): Output directory path
            file_pattern (str): File pattern to match (default: '*.json')
        """
        input_path = Path(input_dir)
        output_path = Path(output_dir)
        
        # Find all JSON files recursively
        json_files = list(input_path.rglob(file_pattern))
        
        print(f"\nFound {len(json_files)} JSON files to translate")
        
        for i, json_file in enumerate(json_files, 1):
            # Calculate relative path and output path
            relative_path = json_file.relative_to(input_path)
            output_file = output_path / relative_path
            
            print(f"\n[{i}/{len(json_files)}]")
            self.translate_file(str(json_file), str(output_file))
        
        print(f"\n{'='*60}")
        print(f"Translation complete! Processed {len(json_files)} files")
        print(f"Output directory: {output_dir}")


def main():
    """Main function"""
    # Configuration - read from environment variables
    INPUT_DIR = os.environ.get('INPUT_DIR', 'data/ar-tafsir-ibn-kathir')
    OUTPUT_DIR = os.environ.get('OUTPUT_DIR', 'data/id-tafsir-ibn-kathir')
    OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY')
    
    print("="*60)
    print("Tafsir Ibn Kathir Translation Tool")
    print("Arabic to Indonesian using OpenAI API")
    print("="*60)
    
    # Check if API key is set
    if not OPENAI_API_KEY:
        print("\n✗ Error: OpenAI API key not configured!")
        print("Please create a .env file with:")
        print("  OPENAI_API_KEY=your-api-key-here")
        print("\nOptionally, you can also set:")
        print("  INPUT_DIR=data/your-input-dir")
        print("  OUTPUT_DIR=data/your-output-dir")
        return
    
    # Initialize translator
    translator = TafsirTranslator(api_key=OPENAI_API_KEY)
    
    # Translate all files
    translator.translate_directory(INPUT_DIR, OUTPUT_DIR)


if __name__ == '__main__':
    main()
