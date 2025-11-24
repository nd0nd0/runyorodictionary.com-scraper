# Quick Reference: Bidirectional Scraper

## Installation

```bash
# Install Python dependencies
pip install -r requirements.txt

# Install Playwright browser
playwright install chromium
```

## Usage

```bash
# Scrape both dictionaries (recommended)
python src/scraper.py

# Scrape only English→Runyoro
python src/scraper.py --mode english

# Scrape only Runyoro→English
python src/scraper.py --mode runyoro

# Show help
python src/scraper.py --help
```

## Output Files

- `data/raw/english_to_runyoro.json` - English→Runyoro dictionary
- `data/raw/runyoro_to_english.json` - Runyoro→English dictionary

## Frontend Integration

```javascript
// Load appropriate dictionary based on language switch
const dataFile = isRunyoroToEnglish
  ? "data/raw/runyoro_to_english.json"
  : "data/raw/english_to_runyoro.json";
```

## Data Structure

Both files use the same JSON structure:

```json
[
  {
    "english_term": "hello",
    "runyoro_term": "oli otya, wasuze",
    "swahili_term": "habari",
    "examples": "Hello, how are you?",
    "image": "images/hello.png",
    "audio": "audio/hello.mp3"
  }
]
```
