"""
Court Listener Data Fetcher (No Auth Required)

Fetches what's available WITHOUT an API token:
- Search results (includes basic case info)
- Public opinion URLs for scraping

For full data access, you need an API token from:
https://www.courtlistener.com/help/api/
"""

import requests
import time
import json
import os
from typing import Dict, List, Optional
from datetime import datetime

# Configuration
API_BASE_URL = "https://www.courtlistener.com/api/rest/v4"
OUTPUT_DIR = "./complete_data"
RATE_LIMIT_DELAY = 0.5  # Conservative rate limiting

# Search Configuration
SEARCH_QUERY = '("damages awarded" OR "money judgment" OR "judgment amount" OR "punitive damages" OR "compensatory damages")'
MAX_NUM_PAGES = 10


class SimpleCourtListenerFetcher:
    """Fetch public Court Listener data without authentication"""

    def __init__(self):
        self.session = requests.Session()
        os.makedirs(OUTPUT_DIR, exist_ok=True)

    def _request(self, url: str, params: Optional[Dict] = None) -> Optional[Dict]:
        """Make API request with rate limiting"""
        time.sleep(RATE_LIMIT_DELAY)

        try:
            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"  ⚠️  Request failed: {e}")
            return None

    def search_opinions(self, query: str, max_pages: int = 0) -> List[Dict]:
        """Search for opinions (no auth required)"""
        print(f"Searching for opinions...")
        print(f"Query: {query}\n")

        url = f"{API_BASE_URL}/search/"
        params = {
            'q': query,
            'type': 'o',  # opinions
            'order_by': 'score desc'
        }

        opinions = []
        page = 1

        while True:
            if max_pages > 0 and page > max_pages:
                print(f"Reached max pages limit ({max_pages})")
                break

            print(f"Fetching page {page}...", end=' ')
            data = self._request(url, params)

            if not data or not data.get('results'):
                print("No results")
                break

            results = data['results']
            opinions.extend(results)
            print(f"✓ {len(results)} opinions (Total: {len(opinions)})")

            # Check for next page
            if data.get('next'):
                url = data['next']
                page += 1
                params = None  # URL already contains params
            else:
                break

        print(f"\n✓ Total opinions found: {len(opinions)}")
        return opinions

    def enrich_with_web_scrape(self, opinion: Dict) -> Dict:
        """Add web-scrapable URL info"""
        # Court Listener provides public URLs we can scrape
        absolute_url = opinion.get('absolute_url', '')

        enriched = opinion.copy()
        enriched['web_urls'] = {
            'opinion_page': f"https://www.courtlistener.com{absolute_url}",
            'api_opinion': f"{API_BASE_URL}/opinions/{opinion.get('id')}/",
            'api_cluster': f"{API_BASE_URL}/clusters/{opinion.get('cluster_id')}/" if opinion.get('cluster_id') else None,
        }

        # Note: These URLs require auth for API access, but the web pages are public
        enriched['data_note'] = 'Full API data requires authentication. Web scraping possible from opinion_page URL.'

        return enriched

    def save(self, opinions: List[Dict], filename: str = "search_results.json"):
        """Save search results"""
        filepath = os.path.join(OUTPUT_DIR, filename)

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(opinions, f, indent=2, ensure_ascii=False)

        print(f"\n{'='*70}")
        print(f"✅ DATA SAVED")
        print(f"{'='*70}")
        print(f"File: {filepath}")
        print(f"Cases: {len(opinions)}")
        print(f"Size: {os.path.getsize(filepath) / 1024:.2f} KB")

        # Print what we have
        print(f"\n{'='*70}")
        print(f"WHAT'S AVAILABLE (without API token):")
        print(f"{'='*70}")
        print(f"From search results:")
        print(f"  ✓ Case names")
        print(f"  ✓ Court information")
        print(f"  ✓ Dates")
        print(f"  ✓ Citations")
        print(f"  ✓ Opinion URLs (for web scraping)")
        print(f"\nTo get more (needs API token):")
        print(f"  ✗ Full opinion text")
        print(f"  ✗ Cluster metadata (posture, procedural history)")
        print(f"  ✗ Docket entries")
        print(f"  ✗ Document details")
        print(f"\nGet token: https://www.courtlistener.com/help/api/")


def main():
    """Main execution"""
    print("="*70)
    print("COURT LISTENER SEARCH (No Auth)")
    print("="*70)
    print(f"Output: {OUTPUT_DIR}")
    print("="*70)
    print("\n⚠️  NOTE: Full data access requires an API token")
    print("This script only fetches search results (basic info)")
    print(f"{'='*70}\n")

    fetcher = SimpleCourtListenerFetcher()

    # Fetch search results
    opinions = fetcher.search_opinions(SEARCH_QUERY, MAX_NUM_PAGES)

    # Enrich with URLs
    print("\nEnriching with web URLs...")
    enriched_opinions = [fetcher.enrich_with_web_scrape(op) for op in opinions]

    # Save
    fetcher.save(enriched_opinions)

    print("\n" + "="*70)
    print("NEXT STEPS:")
    print("="*70)
    print("1. Get API token: https://www.courtlistener.com/sign-in/")
    print("2. Set token: export COURTLISTENER_API_TOKEN='your_token'")
    print("3. Run: python fetch_complete_data.py")
    print("\nOR use the old scraper (api_scrape.py) which fetches full text")


if __name__ == '__main__':
    main()
