"""
Runyoro Dictionary Scraper
Scrapes the legacy AngularJS dictionary website by intercepting network requests.
Supports both English-to-Runyoro and Runyoro-to-English modes.
"""

import asyncio
import json
import string
import argparse
from pathlib import Path
from playwright.async_api import async_playwright


async def scrape_letter_english_to_runyoro(page, letter):
    """
    Click a letter button and intercept the network request to capture English-to-Runyoro data.
    
    Args:
        page: Playwright page instance
        letter: Letter to filter by (A-Z)
        
    Returns:
        list: Dictionary entries for that letter
    """
    print(f"\n[EN→RN {letter}] Setting up network interception...")
    
    captured_data = {}
    
    async def handle_response(response):
        """Capture JSON responses"""
        try:
            # Check if this is a JSON response
            if 'json' in response.headers.get('content-type', '').lower():
                url = response.url
                # Check if it's the English dictionary data
                if f'English{letter}' in url or f'english{letter}' in url.lower():
                    data = await response.json()
                    captured_data['words'] = data.get('words', {})
                    print(f"[EN→RN {letter}] ✓ Captured JSON response from: {url}")
        except Exception as e:
            pass  # Ignore errors from non-JSON responses
    
    # Set up response listener
    page.on('response', handle_response)
    
    try:
        # Click the letter button
        button_selector = f'.letters button.ng-binding:has-text("{letter}")'
        print(f"[EN→RN {letter}] Clicking letter button...")
        await page.click(button_selector, timeout=5000)
        
        # Wait for the network request to complete
        await asyncio.sleep(2.0)
        
        # Remove the listener
        page.remove_listener('response', handle_response)
        
        # Process captured data
        if 'words' in captured_data:
            words_dict = captured_data['words']
            entries = []
            
            for english_word, translations in words_dict.items():
                for translation in translations:
                    entry = {
                        'english_term': english_word,
                        'runyoro_term': translation.get('runyoro', ''),
                        'swahili_term': translation.get('swahili', ''),
                        'examples': translation.get('examples', ''),
                        'image': translation.get('image', ''),
                        'audio': translation.get('audio', '')
                    }
                    entries.append(entry)
            
            print(f"[EN→RN {letter}] ✓ Extracted {len(entries)} entries")
            return entries
        else:
            print(f"[EN→RN {letter}] ✗ No JSON data captured")
            return []
            
    except Exception as e:
        print(f"[EN→RN {letter}] ✗ Error: {e}")
        page.remove_listener('response', handle_response)
        return []


async def scrape_letter_runyoro_to_english(page, letter):
    """
    Click a letter button and intercept the network request to capture Runyoro-to-English data.
    
    Args:
        page: Playwright page instance
        letter: Letter to filter by (A-Z)
        
    Returns:
        list: Dictionary entries for that letter
    """
    print(f"\n[RN→EN {letter}] Setting up network interception...")
    
    captured_data = {}
    
    async def handle_response(response):
        """Capture JSON responses"""
        try:
            # Check if this is a JSON response
            if 'json' in response.headers.get('content-type', '').lower():
                url = response.url
                # Check if it's the Runyoro dictionary data
                if f'Runyoro{letter}' in url or f'runyoro{letter}' in url.lower():
                    data = await response.json()
                    captured_data['words'] = data.get('words', {})
                    print(f"[RN→EN {letter}] ✓ Captured JSON response from: {url}")
        except Exception as e:
            pass  # Ignore errors from non-JSON responses
    
    # Set up response listener
    page.on('response', handle_response)
    
    try:
        # Click the letter button
        button_selector = f'.letters button.ng-binding:has-text("{letter}")'
        print(f"[RN→EN {letter}] Clicking letter button...")
        await page.click(button_selector, timeout=5000)
        
        # Wait for the network request to complete
        await asyncio.sleep(2.0)
        
        # Remove the listener
        page.remove_listener('response', handle_response)
        
        # Process captured data - note the reversed structure
        if 'words' in captured_data:
            words_dict = captured_data['words']
            entries = []
            
            # In Runyoro-to-English, the key is Runyoro and value contains English
            for runyoro_word, translations in words_dict.items():
                for translation in translations:
                    entry = {
                        'english_term': translation.get('english', ''),
                        'runyoro_term': runyoro_word,
                        'swahili_term': translation.get('swahili', ''),
                        'examples': translation.get('examples', ''),
                        'image': translation.get('image', ''),
                        'audio': translation.get('audio', '')
                    }
                    entries.append(entry)
            
            print(f"[RN→EN {letter}] ✓ Extracted {len(entries)} entries")
            return entries
        else:
            print(f"[RN→EN {letter}] ✗ No JSON data captured")
            return []
            
    except Exception as e:
        print(f"[RN→EN {letter}] ✗ Error: {e}")
        page.remove_listener('response', handle_response)
        return []


async def scrape_english_to_runyoro():
    """
    Scrape the English-to-Runyoro dictionary (root page).
    """
    
    # Ensure output directory exists
    output_dir = Path(__file__).parent.parent / "data" / "raw"
    output_dir.mkdir(parents=True, exist_ok=True)
    output_file = output_dir / "english_to_runyoro.json"
    
    print("="*60)
    print("ENGLISH-TO-RUNYORO DICTIONARY SCRAPER")
    print("="*60)
    print(f"Target: https://runyorodictionary.com/")
    print(f"Strategy: Intercept AJAX requests when clicking letters")
    print("="*60)
    
    all_entries = []
    
    async with async_playwright() as p:
        # Launch browser
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        
        # Navigate to the dictionary
        print("\nNavigating to English-to-Runyoro dictionary...")
        await page.goto("https://runyorodictionary.com/", wait_until="networkidle")
        
        # Wait for the page to be ready
        await page.wait_for_selector('.letters button.ng-binding', timeout=10000)
        print("✓ Page loaded successfully\n")
        
        # Iterate through A-Z
        for letter in string.ascii_uppercase:
            entries = await scrape_letter_english_to_runyoro(page, letter)
            all_entries.extend(entries)
            
            # Small delay between letters
            await asyncio.sleep(0.5)
        
        await browser.close()
    
    # Save to file
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(all_entries, f, indent=2, ensure_ascii=False)
    
    print("\n" + "="*60)
    print("ENGLISH-TO-RUNYORO SCRAPING COMPLETE")
    print("="*60)
    print(f"✓ Total entries scraped: {len(all_entries)}")
    print(f"✓ Data saved to: {output_file}")
    
    # Show sample
    if all_entries:
        print("\nSample entries:")
        for i, entry in enumerate(all_entries[:3], 1):
            print(f"\n{i}. English: {entry['english_term']}")
            print(f"   Runyoro: {entry['runyoro_term']}")
            print(f"   Swahili: {entry['swahili_term']}")
    else:
        print("\n⚠ Warning: No entries were scraped!")
    
    return all_entries


async def scrape_runyoro_to_english():
    """
    Scrape the Runyoro-to-English dictionary (runyoro.html page).
    """
    
    # Ensure output directory exists
    output_dir = Path(__file__).parent.parent / "data" / "raw"
    output_dir.mkdir(parents=True, exist_ok=True)
    output_file = output_dir / "runyoro_to_english.json"
    
    print("="*60)
    print("RUNYORO-TO-ENGLISH DICTIONARY SCRAPER")
    print("="*60)
    print(f"Target: https://runyorodictionary.com/runyoro.html")
    print(f"Strategy: Intercept AJAX requests when clicking letters")
    print("="*60)
    
    all_entries = []
    
    async with async_playwright() as p:
        # Launch browser
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        
        # Navigate to the Runyoro dictionary
        print("\nNavigating to Runyoro-to-English dictionary...")
        await page.goto("https://runyorodictionary.com/runyoro.html", wait_until="networkidle")
        
        # Wait for the page to be ready
        await page.wait_for_selector('.letters button.ng-binding', timeout=10000)
        print("✓ Page loaded successfully\n")
        
        # Iterate through A-Z
        for letter in string.ascii_uppercase:
            entries = await scrape_letter_runyoro_to_english(page, letter)
            all_entries.extend(entries)
            
            # Small delay between letters
            await asyncio.sleep(0.5)
        
        await browser.close()
    
    # Save to file
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(all_entries, f, indent=2, ensure_ascii=False)
    
    print("\n" + "="*60)
    print("RUNYORO-TO-ENGLISH SCRAPING COMPLETE")
    print("="*60)
    print(f"✓ Total entries scraped: {len(all_entries)}")
    print(f"✓ Data saved to: {output_file}")
    
    # Show sample
    if all_entries:
        print("\nSample entries:")
        for i, entry in enumerate(all_entries[:3], 1):
            print(f"\n{i}. Runyoro: {entry['runyoro_term']}")
            print(f"   English: {entry['english_term']}")
            print(f"   Swahili: {entry['swahili_term']}")
    else:
        print("\n⚠ Warning: No entries were scraped!")
    
    return all_entries


def main():
    """Main entry point for the scraper."""
    parser = argparse.ArgumentParser(
        description='Scrape Runyoro dictionary in English-to-Runyoro or Runyoro-to-English mode'
    )
    parser.add_argument(
        '--mode',
        choices=['english', 'runyoro', 'both'],
        default='both',
        help='Scraping mode: english (EN→RN), runyoro (RN→EN), or both (default: both)'
    )
    
    args = parser.parse_args()
    
    try:
        results = {}
        
        if args.mode in ['english', 'both']:
            print("\n" + "🔄 Starting English-to-Runyoro scraping...\n")
            results['english_to_runyoro'] = asyncio.run(scrape_english_to_runyoro())
        
        if args.mode in ['runyoro', 'both']:
            print("\n" + "🔄 Starting Runyoro-to-English scraping...\n")
            results['runyoro_to_english'] = asyncio.run(scrape_runyoro_to_english())
        
        # Final summary
        print("\n" + "="*60)
        print("FINAL SUMMARY")
        print("="*60)
        
        total_success = True
        for mode, entries in results.items():
            if entries and len(entries) > 0:
                print(f"✓ {mode.replace('_', '-').title()}: {len(entries)} entries")
            else:
                print(f"✗ {mode.replace('_', '-').title()}: FAILED")
                total_success = False
        
        if total_success:
            print("\n" + "="*50)
            print("SUCCESS - All scraping completed!")
            print("="*50)
        else:
            print("\n" + "="*50)
            print("PARTIAL SUCCESS - Some scraping failed")
            print("="*50)
            
    except Exception as e:
        print(f"\n✗ Error: {e}")
        raise


if __name__ == "__main__":
    main()
