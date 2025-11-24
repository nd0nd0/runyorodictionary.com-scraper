# Runyoro Dictionary Scraper

A Python-based data pipeline that scrapes dictionary data from [runyorodictionary.com](http://runyorodictionary.com), normalizes it using AI, and downloads associated audio files.

> [!IMPORTANT] > **Educational Purpose**: This scraper is created strictly for educational and learning purposes to demonstrate web scraping, data processing, and AI integration techniques.
>
> **Data Ownership**: All dictionary data (translations and audio pronunciations) scraped by this tool belongs to [runyorodictionary.com](http://runyorodictionary.com). I do not own or claim ownership of this data. All content rights belong to their respective owners.
>
> **Commercial Use**: If you intend to use this scraper or the scraped data for commercial purposes, you **MUST** contact the owners of [runyorodictionary.com](http://runyorodictionary.com) for permission. This tool is provided for educational purposes only.

## 🎯 Purpose

This scraper demonstrates modern Python web scraping techniques for legacy AngularJS applications, including:

- Network request interception using Playwright
- AI-powered data normalization with LLMs (Groq, DeepSeek, or Local LLMs)
- Concurrent file downloading with aiohttp
- Checkpoint-based resumption for handling rate limits

## 🏗️ Project Structure

```
scrapper/
├── src/
│   ├── scraper.py           # Web scraper (Playwright)
│   ├── polisher.py          # AI data normalizer
│   └── audio_downloader.py  # Audio file downloader
├── data/
│   ├── raw/                 # Raw scraped data
│   ├── processed/           # AI-polished data
│   └── audio/               # Downloaded audio files
├── .env                     # Environment variables (API keys)
├── .env.example             # Example environment file
├── requirements.txt         # Python dependencies
└── README.md               # This file
```

## ⚙️ Functionality

### 1. **Web Scraper** (`src/scraper.py`)

**Purpose**: Extracts dictionary data from the AngularJS-based runyorodictionary.com website in both directions.

**How it works**:

- Uses Playwright to launch a headless browser
- Supports two scraping modes:
  - **English-to-Runyoro**: Scrapes the root page, intercepts `EnglishA-Z.json` files
  - **Runyoro-to-English**: Scrapes the runyoro.html page, intercepts `RunyoroA-Z.json` files
- Intercepts AJAX network requests when letter buttons (A-Z) are clicked
- Captures JSON responses containing dictionary entries
- Extracts: English terms, Runyoro terms, Swahili terms, examples, audio paths, image paths
- Saves raw data to:
  - `data/raw/english_to_runyoro.json` (English→Runyoro)
  - `data/raw/runyoro_to_english.json` (Runyoro→English)

**Key Features**:

- **Bidirectional scraping**: Supports both English-to-Runyoro and Runyoro-to-English
- **Mode selection**: Command-line arguments to choose which mode(s) to run
- Network request interception for dynamic content
- Handles AngularJS rendering delays
- Processes all 26 letters (A-Z) automatically
- UTF-8 encoding for special characters
- Unified data structure for both modes

**Output**: ~2,000+ dictionary entries per mode in JSON format

### 2. **Data Polisher** (`src/polisher.py`)

**Purpose**: Normalizes and cleans scraped data using AI language models.

**How it works**:

- Loads raw scraped data
- Processes entries in batches of 5
- Sends batches to AI provider (Groq, DeepSeek, or Local LLM)
- AI performs:
  - Capitalization of terms
  - Conversion of comma-separated Runyoro terms to arrays
  - Generation of missing Swahili translations
  - Removal of null/empty fields
  - Preservation of audio/image paths
- Saves polished data to `data/processed/polished_dictionary.json`

**Key Features**:

- **Checkpoint System**: Saves progress every 10 batches
- **Resume Capability**: Can resume from last checkpoint after rate limits
- **Multiple AI Providers**: Supports Groq, DeepSeek, and Local LLMs
- **Rate Limiting**: 1-second delay between batches
- **Error Handling**: Gracefully handles API errors and JSON parsing issues

**Supported AI Providers**:

- **Groq**: `llama-3.3-70b-versatile` (fast, free tier available)
- **DeepSeek**: `deepseek-chat` (cost-effective)
- **Local LLM**: LM Studio or Ollama (offline, private)

### 3. **Audio Downloader** (`src/audio_downloader.py`)

**Purpose**: Downloads audio pronunciation files from runyorodictionary.com.

**How it works**:

- Loads scraped data with audio paths
- Downloads audio files concurrently using aiohttp
- Saves files to `data/audio/` directory
- Updates JSON with local file paths
- Saves updated data to `data/raw/dictionary_with_audio.json`

**Key Features**:

- **High Concurrency**: 20 parallel downloads by default
- **Skip Existing**: Doesn't re-download existing files
- **Progress Tracking**: Shows success/failure counts
- **Timeout Handling**: 30-second timeout per file

## 🚀 Getting Started

### Prerequisites

- Python 3.8+
- pip (Python package manager)
- Internet connection

### Installation

1. **Clone or navigate to the scrapper directory**:

   ```bash
   cd scrapper
   ```

2. **Install dependencies**:

   ```bash
   pip install -r requirements.txt
   ```

3. **Install Playwright browsers** (for scraper):

   ```bash
   playwright install chromium
   ```

4. **Configure environment variables**:

   ```bash
   cp .env.example .env
   ```

   Edit `.env` and add your AI provider credentials:

   **Option 1: Groq (Recommended)**

   ```env
   AI_PROVIDER=groq
   GROQ_API_KEY=your_groq_api_key_here
   ```

   Get a free API key: [Groq Console](https://console.groq.com/)

   **Option 2: DeepSeek**

   ```env
   AI_PROVIDER=deepseek
   DEEPSEEK_API_KEY=your_deepseek_api_key_here
   ```

   Get an API key: [DeepSeek Platform](https://platform.deepseek.com/)

   **Option 3: Local LLM** (see `LOCAL_LLM_SETUP.md` or `OLLAMA_SETUP.md`)

   ```env
   AI_PROVIDER=local
   LOCAL_LLM_BASE_URL=http://localhost:1234/v1
   LOCAL_LLM_MODEL=your-model-name
   ```

## 📖 Usage

### Step 1: Scrape the Dictionary

The scraper now supports both English-to-Runyoro and Runyoro-to-English modes.

**Scrape both dictionaries (default)**:

```bash
python src/scraper.py
# or explicitly
python src/scraper.py --mode both
```

**Scrape only English-to-Runyoro**:

```bash
python src/scraper.py --mode english
```

**Scrape only Runyoro-to-English**:

```bash
python src/scraper.py --mode runyoro
```

**What it does**:

- Navigates to runyorodictionary.com (and/or runyorodictionary.com/runyoro.html)
- Clicks each letter button (A-Z)
- Intercepts and captures JSON responses
- Saves raw data to:
  - `data/raw/english_to_runyoro.json` (English→Runyoro mode)
  - `data/raw/runyoro_to_english.json` (Runyoro→English mode)

**Expected output**: ~2,000+ entries per mode

### Step 2: Polish the Data (Optional but Recommended)

```bash
python src/polisher.py
```

**What it does**:

- Normalizes capitalization
- Converts Runyoro terms to arrays
- Generates missing Swahili translations
- Saves polished data to `data/processed/polished_dictionary.json`

**Note**: This step uses AI and may take time due to rate limits. The script supports resumption via checkpoints.

### Step 3: Download Audio Files (Optional)

```bash
python src/audio_downloader.py
```

**What it does**:

- Downloads all audio files referenced in the scraped data
- Saves files to `data/audio/`
- Updates JSON with local file paths

**Note**: Downloads ~2,000+ audio files (may take several minutes)

## 📊 Data Flow

```
runyorodictionary.com/              runyorodictionary.com/runyoro.html
  (English→Runyoro)                    (Runyoro→English)
         ↓                                      ↓
    [scraper.py --mode english]        [scraper.py --mode runyoro]
         ↓                                      ↓
data/raw/english_to_runyoro.json    data/raw/runyoro_to_english.json
         ↓                                      ↓
         └──────────────────┬───────────────────┘
                            ↓
                   [polisher.py + AI]
                            ↓
            data/processed/polished_dictionary.json
                            ↓
                   [audio_downloader.py]
                            ↓
    data/raw/dictionary_with_audio.json + data/audio/*.mp3
```

## 🔧 Dependencies

```
playwright          # Browser automation for scraping
aiohttp            # Async HTTP client for downloads
groq               # Groq AI API client
openai             # OpenAI-compatible API client (for DeepSeek/Local LLMs)
python-dotenv      # Environment variable management
```

## 📝 Example Data

### Raw Scraped Data

```json
{
  "english_term": "hello",
  "runyoro_term": "oli otya, wasuze",
  "swahili_term": "",
  "audio": "audio/hello.mp3",
  "image": "images/hello.png",
  "examples": "Hello, how are you?"
}
```

### Polished Data

```json
{
  "english_term": "Hello",
  "runyoro_term": ["Oli otya", "Wasuze"],
  "swahili_term": "Habari",
  "audio": "audio/hello.mp3",
  "image": "images/hello.png",
  "examples": "Hello, how are you?"
}
```

## ⚠️ Important Notes

### Rate Limiting

- The polisher implements 1-second delays between batches
- Checkpoint system allows resumption after rate limit errors
- If you hit rate limits, simply run the polisher again to resume

### Data Integrity

- All data is saved with UTF-8 encoding to preserve special characters
- Audio and image paths are preserved exactly as they appear
- Original data is never modified (polished data is saved separately)

### Legal & Ethical Use

> [!WARNING] > **Respect Data Ownership**: The scraped data belongs to runyorodictionary.com. This tool is for educational purposes only.
>
> **Commercial Use Prohibited**: Do not use this scraper or the scraped data for commercial purposes without explicit permission from the data owners.
>
> **Rate Limiting**: Be respectful of the source website's resources. The scraper includes delays to avoid overwhelming the server.

## 📄 License

This scraper code is licensed under the MIT License - see the [LICENSE](../dictionary/LICENSE) file for details.

**However**: The scraped data itself is NOT covered by this license. All dictionary data belongs to [runyorodictionary.com](http://runyorodictionary.com).

## 🙏 Acknowledgments

- [runyorodictionary.com](http://runyorodictionary.com) for providing the original dictionary data
- Groq and DeepSeek for AI API services
- Playwright and aiohttp communities for excellent tools

## 📞 Contact

For questions about this scraper (not the data):

**Email**: michealndo@gmail.com  
**WhatsApp**: +256 76 996 613

For questions about the dictionary data or commercial use, please contact the owners of [runyorodictionary.com](http://runyorodictionary.com).

---

**Remember**: This is an educational project. Always respect data ownership and obtain proper permissions for commercial use.
