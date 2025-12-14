# Tafsir Translation Tool

A high-performance Python tool for translating Arabic Tafsir (Quranic commentary) to Indonesian using OpenAI's GPT-4 API with batch processing and long text support.

## Features

✅ **Batch Translation** - Processes 10 texts per API call (5-10x faster)  
✅ **Long Text Support** - Automatically chunks and processes very long texts (>3000 chars)  
✅ **Smart Skip Logic** - Skips already-translated files for easy resume  
✅ **Progress Tracking** - Real-time progress bars with tqdm  
✅ **Dynamic Input** - Flexible source directory selection  
✅ **Natural Translation** - GPT-4 powered natural Indonesian output  
✅ **Preserves Terms** - Maintains Arabic religious terminology appropriately  

## Installation

1. **Install Dependencies**
```bash
pip3 install -r requirements.txt
```

2. **Set up API Key**

Copy the example environment file and add your API key:
```bash
cp .env.example .env
```

Then edit `.env` and add your OpenAI API key:
```bash
OPENAI_API_KEY=your-actual-api-key-here
```

Optionally, you can customize the input/output directories:
```bash
INPUT_DIR=data/ar-tafsir-ibn-kathir
OUTPUT_DIR=data/id-tafsir-ibn-kathir
```

Get your API key from: https://platform.openai.com/api-keys

## Usage

### Translate by Range

Translate specific surahs (folders) using the range script:

```bash
# Format
python3 translate_range.py <input_dir> <range>

# Examples
python3 translate_range.py ar-tafsir-ibn-kathir 1-114    # All surahs
python3 translate_range.py ar-tafsir-ibn-kathir 2-114    # Surahs 2-114
python3 translate_range.py ar-tafsir-ibn-kathir 1-5      # Surahs 1-5
python3 translate_range.py ar-tafsir-ibn-kathir 2        # Surah 2 only
python3 translate_range.py ar-tafsir-ibn-kathir 1,3,5    # Specific surahs
python3 translate_range.py ar-tafsir-ibn-kathir all      # All surahs
```

**Note:** Input directory is relative to `data/` folder. Output automatically goes to `data/id-<input_dir>/`

### Translate Single File

```bash
# Command line argument
python3 translate_single_file.py data/ar-tafsir-ibn-kathir/1/1.json

# Interactive mode (will prompt for file path)
python3 translate_single_file.py
```

### Translate Entire Directory

```bash
python3 translate_tafsir.py
```

## Project Structure

```
.
├── data/
│   ├── ar-tafsir-ibn-kathir/    # Arabic input files
│   │   ├── 1/                    # Surah folders
│   │   │   ├── 1.json           # Ayah files
│   │   │   ├── 2.json
│   │   │   └── ...
│   │   ├── 2/
│   │   └── ...
│   └── id-tafsir-ibn-kathir/    # Indonesian output files
│       ├── 1/
│       └── ...
├── translate_range.py           # Range-based translation (RECOMMENDED)
├── translate_single_file.py     # Single file translation
├── translate_tafsir.py          # Core translation engine
├── serve.py                     # Web server for HTML demos
├── utility.py                   # Progress check and cost estimation
├── .env                         # API key and config (DO NOT COMMIT)
├── .env.example                 # Example environment file
├── .gitignore                   # Git ignore file
├── requirements.txt             # Python dependencies
└── README.md                    # This file
```

## How It Works

### Batch Translation

The tool processes multiple texts in a single API call using special markers:

```
[TEXT_1]
First text...

[TEXT_2]
Second text...
```

This reduces API calls by 90% and speeds up translation 5-10x.

### Long Text Handling

For texts longer than 3000 characters:
1. **Split** - Intelligently splits at sentence boundaries
2. **Batch** - Groups chunks into batches of 10
3. **Translate** - Processes each batch
4. **Reassemble** - Combines translated chunks seamlessly

Example: A 34,911 character text is automatically split into 20 chunks, processed in 2 batches.

### Skip Logic

The script automatically skips files that already exist in the output directory, allowing you to:
- Resume interrupted translations
- Re-run without wasting API credits
- Update only specific files

## Configuration

Edit `translate_tafsir.py` to adjust parameters:

```python
class TafsirTranslator:
    def __init__(self):
        self.batch_size = 10         # Texts per batch
        self.max_text_length = 3000  # Chunking threshold
        self.chunk_size = 2000       # Size of each chunk
```

## Performance

- **Individual Translation**: ~10 seconds per text
- **Batch Translation**: ~20 seconds per 10 texts (5-10x faster)
- **API Calls Saved**: ~90% reduction
- **Long Text**: Automatic chunking maintains speed

Example results:
- 6 ayahs: 71 seconds (batch) vs ~6 minutes (individual)
- 34,911 chars: Split into 20 chunks, processed in 2 batches (~40 seconds)

## Translation Quality

The tool uses GPT-4 with carefully crafted prompts to ensure:
- Natural, fluent Indonesian
- Accurate meaning preservation
- Appropriate Arabic religious terminology
- No summarization or content omission
- Scholarly tone suitable for Islamic texts

## Examples

### Example 1: Translate Last 5 Surahs
```bash
python3 translate_range.py ar-tafsir-ibn-kathir 110-114
```

### Example 2: Translate Specific Surahs
```bash
python3 translate_range.py ar-tafsir-ibn-kathir 1,2,3,36,55,67,78
```

### Example 3: Resume Interrupted Translation
```bash
# If translation was interrupted, just re-run the same command
# It will skip already-translated files
python3 translate_range.py ar-tafsir-ibn-kathir 1-114
```

### Example 4: Different Source
```bash
# Works with any directory in data/
python3 translate_range.py ar-tafsir-jalalayn 1-114
python3 translate_range.py ar-quran-text 1-114
```

## Output Format

Input JSON:
```json
{
  "text": "بسم الله الرحمن الرحيم...",
  "ayah": 1
}
```

Output JSON:
```json
{
  "text": "Dengan nama Allah Yang Maha Pengasih, Maha Penyayang...",
  "ayah": 1
}
```

## Troubleshooting

### API Key Error
```
✗ Error: OPENAI_API_KEY not found in environment variables
```
**Solution:** Create `.env` file with your API key

### Insufficient Credits
```
Error: You exceeded your current quota
```
**Solution:** Add credits at https://platform.openai.com/billing

### Port Already in Use (for web server)
```
✗ Error: Port 8000 is already in use
```
**Solution:** Use a different port: `python3 serve.py 8080`

### Directory Not Found
```
✗ Error: Input directory not found: data/ar-tafsir-xyz
```
**Solution:** Check available directories, ensure input exists in `data/`

## Development

### Run Web Server (for HTML demos)
```bash
python3 serve.py          # Start on port 8000
python3 serve.py 8080     # Start on custom port
```

Then open: http://localhost:8000/puter.html

### Test Scripts
```bash
# Test batch translation
python3 test_batch.py data/ar-tafsir-ibn-kathir/114.json

# Test simple translation
python3 test_simple.py

# Test progress tracking
python3 test_progress.py
```

## Requirements

- Python 3.7+
- OpenAI API key with credits
- Dependencies: `openai`, `tqdm`, `python-dotenv`

## Security

⚠️ **Important:** Never commit your `.env` file or API key to version control!

The `.gitignore` file is already configured to exclude:
```
.env
*.pyc
__pycache__/
data/id-*/
```

Always use the `.env.example` file as a template for new setups.

## Dependencies

```txt
openai==1.54.0
tqdm==4.66.1
python-dotenv==1.0.0
```

## License

This tool is for translating Islamic scholarly texts. Please use responsibly and ensure translations maintain the integrity and accuracy of the original religious content.

## Support

For issues or questions:
1. Check the troubleshooting section
2. Verify your API key and credits
3. Ensure input files are in correct JSON format
4. Check that `data/` directory structure is correct

## Cost Estimation

The tool uses OpenAI's GPT-4 API which incurs costs:
- ~$0.01-0.03 per ayah (batch mode)
- Monitor usage at: https://platform.openai.com/usage
- Add credits at: https://platform.openai.com/billing

**Tip:** Use batch translation to save ~90% on API costs!

---

**Made with ❤️ for accurate Islamic text translation**
