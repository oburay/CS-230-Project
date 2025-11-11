"""
Feature Extractor (X) - Pre-Decision Information

Extracts features that would be available BEFORE the court's decision:
- Case facts (from docket entries, complaints, briefs)
- Procedural history
- Lower court decision (for appeals)
- Posture/background
- Party information
- Court/judge metadata

These are the inputs (X) for prediction.
"""

import json
import re
from typing import Dict, List, Optional
from datetime import datetime


class FeatureExtractor:
    """Extract pre-decision features from complete case data"""

    def __init__(self):
        self.features = []

    def extract_procedural_info(self, cluster: Optional[Dict]) -> Dict:
        """Extract procedural background information"""
        if not cluster:
            return {}

        return {
            'posture': cluster.get('posture', ''),
            'procedural_history': cluster.get('procedural_history', ''),
            'nature_of_suit': cluster.get('nature_of_suit', ''),
            'syllabus': cluster.get('syllabus', ''),
        }

    def extract_docket_facts(self, docket_entries: List[Dict]) -> Dict:
        """Extract facts from docket entries (complaints, answers, motions)"""
        facts = {
            'complaint_text': '',
            'answer_text': '',
            'motion_texts': [],
            'brief_texts': [],
            'entry_descriptions': []
        }

        # Sort entries chronologically
        sorted_entries = sorted(docket_entries, key=lambda x: x.get('date_filed', ''))

        for entry in sorted_entries:
            description = entry.get('description', '').lower()
            entry_date = entry.get('date_filed', '')

            # Store all descriptions for context
            facts['entry_descriptions'].append({
                'date': entry_date,
                'description': entry.get('description', '')
            })

            # Categorize by entry type
            if 'complaint' in description:
                # Could fetch actual document text here if available
                facts['complaint_text'] += f"[{entry_date}] {entry.get('description', '')}\n"

            elif 'answer' in description:
                facts['answer_text'] += f"[{entry_date}] {entry.get('description', '')}\n"

            elif 'motion' in description:
                facts['motion_texts'].append({
                    'date': entry_date,
                    'description': entry.get('description', '')
                })

            elif 'brief' in description or 'memorandum' in description:
                facts['brief_texts'].append({
                    'date': entry_date,
                    'description': entry.get('description', '')
                })

        return facts

    def extract_court_metadata(self, case_data: Dict) -> Dict:
        """Extract court and jurisdiction metadata"""
        cluster = case_data.get('cluster_detail', {})
        docket = case_data.get('docket_detail', {})

        return {
            'court': docket.get('court', ''),
            'court_id': cluster.get('docket', {}).get('court', '') if isinstance(cluster.get('docket'), dict) else '',
            'judges': cluster.get('judges', ''),
            'panel': cluster.get('panel', []),
            'precedential_status': cluster.get('precedential_status', ''),
            'date_filed': cluster.get('date_filed', ''),
        }

    def extract_party_info(self, docket: Optional[Dict]) -> Dict:
        """Extract information about parties"""
        if not docket:
            return {}

        return {
            'case_name': docket.get('case_name', ''),
            'docket_number': docket.get('docket_number', ''),
            'parties': docket.get('parties', []),
        }

    def extract_features(self, case_data: Dict) -> Dict:
        """Extract all pre-decision features for one case"""
        # Extract opinion search metadata
        search_result = case_data.get('opinion_search_result', {})

        features = {
            'case_id': search_result.get('id'),
            'cluster_id': search_result.get('cluster_id'),
            'case_name': search_result.get('caseName', ''),

            # Pre-decision information
            'procedural_info': self.extract_procedural_info(case_data.get('cluster_detail')),
            'docket_facts': self.extract_docket_facts(case_data.get('docket_entries', [])),
            'court_metadata': self.extract_court_metadata(case_data),
            'party_info': self.extract_party_info(case_data.get('docket_detail')),

            # Metadata
            'fetch_timestamp': case_data.get('fetch_timestamp'),
            'has_docket_entries': len(case_data.get('docket_entries', [])) > 0,
            'num_docket_entries': len(case_data.get('docket_entries', [])),
            'has_documents': len(case_data.get('documents', [])) > 0,
            'num_documents': len(case_data.get('documents', [])),
        }

        return features

    def extract_all(self, complete_cases: List[Dict]) -> List[Dict]:
        """Extract features from all cases"""
        print(f"Extracting features from {len(complete_cases)} cases...")

        features = []
        for i, case in enumerate(complete_cases, 1):
            case_features = self.extract_features(case)
            features.append(case_features)

            if i % 10 == 0:
                print(f"  Processed {i}/{len(complete_cases)} cases")

        return features

    def save_features(self, features: List[Dict], filename: str = 'features_X.json'):
        """Save extracted features to JSON"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(features, f, indent=2, ensure_ascii=False)

        print(f"\n✅ Features saved to {filename}")
        print(f"   Total cases: {len(features)}")

        # Print summary stats
        with_procedural = sum(1 for f in features if f['procedural_info'].get('procedural_history'))
        with_docket = sum(1 for f in features if f['has_docket_entries'])

        print(f"\n   Cases with procedural history: {with_procedural}")
        print(f"   Cases with docket entries: {with_docket}")
        print(f"   Avg docket entries per case: {sum(f['num_docket_entries'] for f in features) / len(features):.1f}")


def main():
    """Main execution"""
    import sys

    if len(sys.argv) < 2:
        print("Usage: python extract_features_X.py <complete_cases.json>")
        print("\nThis extracts PRE-DECISION features (X) from the complete case data.")
        sys.exit(1)

    input_file = sys.argv[1]

    print("="*70)
    print("FEATURE EXTRACTION (X) - Pre-Decision Information")
    print("="*70)
    print(f"Input: {input_file}")
    print("="*70)

    # Load complete data
    with open(input_file, 'r', encoding='utf-8') as f:
        complete_cases = json.load(f)

    print(f"Loaded {len(complete_cases)} complete cases")

    # Extract features
    extractor = FeatureExtractor()
    features = extractor.extract_all(complete_cases)

    # Save
    output_file = input_file.replace('.json', '_features_X.json')
    extractor.save_features(features, output_file)


if __name__ == '__main__':
    main()
