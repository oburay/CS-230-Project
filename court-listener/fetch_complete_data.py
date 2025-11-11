"""
Complete Court Listener Data Fetcher

Fetches ALL available data for each case:
- Opinion full text
- Cluster metadata (syllabus, posture, procedural history, etc.)
- Docket information
- Docket entries (filings, motions, briefs)
- Document text (when available)

Outputs raw JSON with complete case information.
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
RATE_LIMIT_DELAY = 1.0  # seconds between requests

# Search Configuration
SEARCH_QUERY = '("damages awarded" OR "money judgment" OR "judgment amount" OR "punitive damages" OR "compensatory damages" OR "award of damages" OR "$")'
MAX_NUM_PAGES = 10  # Set to 0 to fetch all pages


class CourtListenerFetcher:
    """Comprehensive data fetcher for Court Listener API"""

    def __init__(self, api_token: Optional[str] = None):
        self.api_token = api_token
        self.session = requests.Session()
        if api_token:
            self.session.headers.update({'Authorization': f'Token {api_token}'})

        os.makedirs(OUTPUT_DIR, exist_ok=True)

    def _request(self, url: str, params: Optional[Dict] = None) -> Optional[Dict]:
        """Make API request with rate limiting and error handling"""
        time.sleep(RATE_LIMIT_DELAY)

        try:
            response = self.session.get(url, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"  ⚠️  Request failed: {e}")
            return None

    def search_opinions(self, query: str, max_pages: int = 0) -> List[Dict]:
        """Search for opinions matching query"""
        print(f"Searching for opinions with query: {query}")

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

            print(f"Fetching page {page}...")
            data = self._request(url, params)

            if not data or not data.get('results'):
                break

            results = data['results']
            opinions.extend(results)
            print(f"  Found {len(results)} opinions (Total: {len(opinions)})")

            # Check for next page
            if data.get('next'):
                url = data['next']
                page += 1
            else:
                break

        print(f"\nTotal opinions found: {len(opinions)}")
        return opinions

    def fetch_opinion_detail(self, opinion_id: int) -> Optional[Dict]:
        """Fetch complete opinion details including full text"""
        url = f"{API_BASE_URL}/opinions/{opinion_id}/"
        return self._request(url)

    def fetch_cluster_detail(self, cluster_id: int) -> Optional[Dict]:
        """Fetch cluster (case) details with metadata"""
        url = f"{API_BASE_URL}/clusters/{cluster_id}/"
        return self._request(url)

    def fetch_docket_detail(self, docket_id: int) -> Optional[Dict]:
        """Fetch docket information"""
        url = f"{API_BASE_URL}/dockets/{docket_id}/"
        return self._request(url)

    def fetch_docket_entries(self, docket_id: int) -> List[Dict]:
        """Fetch all docket entries for a docket"""
        url = f"{API_BASE_URL}/docket-entries/"
        params = {'docket': docket_id}

        entries = []
        while url:
            data = self._request(url, params if url == f"{API_BASE_URL}/docket-entries/" else None)
            if not data:
                break

            entries.extend(data.get('results', []))
            url = data.get('next')
            params = None  # Only use params on first request

        return entries

    def fetch_recap_document(self, document_id: int) -> Optional[Dict]:
        """Fetch RECAP document details (for docket entries)"""
        url = f"{API_BASE_URL}/recap-documents/{document_id}/"
        return self._request(url)

    def fetch_complete_case(self, opinion_data: Dict) -> Dict:
        """Fetch ALL available data for a single case"""
        case_data = {
            'fetch_timestamp': datetime.now().isoformat(),
            'opinion_search_result': opinion_data,
            'opinion_detail': None,
            'cluster_detail': None,
            'docket_detail': None,
            'docket_entries': [],
            'documents': []
        }

        # Extract IDs
        opinion_id = opinion_data.get('id')
        cluster_id = opinion_data.get('cluster_id')

        print(f"\n{'='*70}")
        print(f"Fetching complete data for: {opinion_data.get('caseName', 'Unknown')}")
        print(f"{'='*70}")

        # Fetch opinion details
        if opinion_id:
            print(f"  → Fetching opinion detail (ID: {opinion_id})...")
            case_data['opinion_detail'] = self.fetch_opinion_detail(opinion_id)
            if case_data['opinion_detail']:
                print(f"    ✓ Opinion retrieved ({len(case_data['opinion_detail'].get('plain_text', ''))} chars)")

        # Fetch cluster details
        if cluster_id:
            print(f"  → Fetching cluster detail (ID: {cluster_id})...")
            case_data['cluster_detail'] = self.fetch_cluster_detail(cluster_id)

            if case_data['cluster_detail']:
                print(f"    ✓ Cluster retrieved")

                # Extract docket ID from cluster
                docket_id = case_data['cluster_detail'].get('docket_id')

                if docket_id:
                    # Fetch docket details
                    print(f"  → Fetching docket detail (ID: {docket_id})...")
                    case_data['docket_detail'] = self.fetch_docket_detail(docket_id)

                    if case_data['docket_detail']:
                        print(f"    ✓ Docket retrieved")

                        # Fetch docket entries
                        print(f"  → Fetching docket entries...")
                        case_data['docket_entries'] = self.fetch_docket_entries(docket_id)
                        print(f"    ✓ Retrieved {len(case_data['docket_entries'])} docket entries")

                        # Fetch documents from entries (sample first 10 to avoid too many requests)
                        if case_data['docket_entries']:
                            print(f"  → Fetching document details (sampling first 10)...")
                            for entry in case_data['docket_entries'][:10]:
                                recap_docs = entry.get('recap_documents', [])
                                for doc_id in recap_docs[:1]:  # Just first doc per entry
                                    doc_detail = self.fetch_recap_document(doc_id)
                                    if doc_detail:
                                        case_data['documents'].append(doc_detail)

                            if case_data['documents']:
                                print(f"    ✓ Retrieved {len(case_data['documents'])} document details")

        return case_data

    def fetch_all(self, max_pages: int = MAX_NUM_PAGES) -> List[Dict]:
        """Fetch complete data for all cases"""
        # Search for opinions
        opinions = self.search_opinions(SEARCH_QUERY, max_pages)

        print(f"\n{'='*70}")
        print(f"Fetching complete data for {len(opinions)} cases...")
        print(f"{'='*70}\n")

        complete_cases = []

        for i, opinion in enumerate(opinions, 1):
            print(f"\n[{i}/{len(opinions)}]")
            case_data = self.fetch_complete_case(opinion)
            complete_cases.append(case_data)

            # Save intermediate results every 10 cases
            if i % 10 == 0:
                self._save_intermediate(complete_cases, i)

        return complete_cases

    def _save_intermediate(self, cases: List[Dict], count: int):
        """Save intermediate results"""
        filename = f"{OUTPUT_DIR}/intermediate_{count}_cases.json"
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(cases, f, indent=2, ensure_ascii=False)
        print(f"\n  💾 Saved intermediate results: {filename}")

    def save_complete_data(self, cases: List[Dict], filename: str = "complete_cases.json"):
        """Save all fetched data to JSON"""
        filepath = os.path.join(OUTPUT_DIR, filename)

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(cases, f, indent=2, ensure_ascii=False)

        print(f"\n{'='*70}")
        print(f"✅ COMPLETE DATA SAVED")
        print(f"{'='*70}")
        print(f"File: {filepath}")
        print(f"Cases: {len(cases)}")
        print(f"Size: {os.path.getsize(filepath) / 1024 / 1024:.2f} MB")

        # Print summary statistics
        stats = self._generate_stats(cases)
        print(f"\n{'='*70}")
        print(f"DATA SUMMARY")
        print(f"{'='*70}")
        for key, value in stats.items():
            print(f"{key}: {value}")

    def _generate_stats(self, cases: List[Dict]) -> Dict:
        """Generate summary statistics"""
        stats = {
            'total_cases': len(cases),
            'with_opinion_detail': sum(1 for c in cases if c.get('opinion_detail')),
            'with_cluster_detail': sum(1 for c in cases if c.get('cluster_detail')),
            'with_docket_detail': sum(1 for c in cases if c.get('docket_detail')),
            'with_docket_entries': sum(1 for c in cases if c.get('docket_entries')),
            'total_docket_entries': sum(len(c.get('docket_entries', [])) for c in cases),
            'with_documents': sum(1 for c in cases if c.get('documents')),
            'total_documents': sum(len(c.get('documents', [])) for c in cases),
        }
        return stats


def main():
    """Main execution"""
    print("="*70)
    print("COURT LISTENER COMPLETE DATA FETCHER")
    print("="*70)
    print(f"Query: {SEARCH_QUERY}")
    print(f"Max pages: {MAX_NUM_PAGES if MAX_NUM_PAGES > 0 else 'ALL'}")
    print(f"Output directory: {OUTPUT_DIR}")
    print("="*70)

    # Initialize fetcher
    api_token = os.environ.get('COURTLISTENER_API_TOKEN')
    if api_token:
        print("✓ Using API token for authentication")
    else:
        print("⚠️  No API token found (rate limits may apply)")

    fetcher = CourtListenerFetcher(api_token)

    # Fetch all data
    cases = fetcher.fetch_all(MAX_NUM_PAGES)

    # Save complete data
    fetcher.save_complete_data(cases)

    print("\n✅ Done!")


if __name__ == '__main__':
    main()
