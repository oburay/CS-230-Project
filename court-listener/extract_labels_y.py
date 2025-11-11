"""
Label Extractor (y) - Post-Decision Outcomes

Extracts labels that represent the court's actual decision:
- Damage awards (amounts)
- Damage types (punitive, compensatory, statutory)
- Decision outcomes (affirmed, reversed, dismissed, etc.)
- Violation categories

These are the targets (y) for prediction.
"""

import json
import re
import csv
from typing import Dict, List, Optional, Tuple


class LabelExtractor:
    """Extract post-decision labels from complete case data"""

    def __init__(self):
        self.labels = []

    def extract_damages_from_text(self, text: str) -> Dict:
        """Extract monetary amounts and damage types from text"""
        if not text:
            return {'amounts': [], 'total': 0.0, 'currency': 'USD'}

        # Pattern for monetary amounts
        # Matches: $1,000 | $1.5 million | $5M | etc.
        amount_pattern = r'\$\s*(\d+(?:,\d{3})*(?:\.\d+)?)\s*(?:(million|billion|thousand|[MBK]))?'

        amounts = []
        for match in re.finditer(amount_pattern, text, re.IGNORECASE):
            value_str = match.group(1).replace(',', '')
            value = float(value_str)

            # Handle multipliers
            multiplier_str = match.group(2)
            if multiplier_str:
                multiplier = multiplier_str.lower()
                if multiplier in ['billion', 'b']:
                    value *= 1_000_000_000
                elif multiplier in ['million', 'm']:
                    value *= 1_000_000
                elif multiplier in ['thousand', 'k']:
                    value *= 1_000

            amounts.append(value)

        return {
            'amounts': sorted(set(amounts), reverse=True),  # Unique, largest first
            'total': sum(amounts) if amounts else 0.0,
            'max': max(amounts) if amounts else 0.0,
            'min': min(amounts) if amounts else 0.0,
            'count': len(amounts),
        }

    def classify_damage_types(self, text: str) -> Dict[str, int]:
        """Classify types of damages mentioned"""
        if not text:
            return {}

        text_lower = text.lower()

        damage_types = {}

        # Punitive damages
        if re.search(r'punitive\s+damages?', text_lower):
            damage_types['punitive'] = 1

        # Compensatory damages
        if re.search(r'compensatory\s+damages?', text_lower):
            damage_types['compensatory'] = 1

        # Statutory damages
        if re.search(r'statutory\s+damages?', text_lower):
            damage_types['statutory'] = 1

        # Nominal damages
        if re.search(r'nominal\s+damages?', text_lower):
            damage_types['nominal'] = 1

        # Treble/triple damages
        if re.search(r'(treble|triple)\s+damages?', text_lower):
            damage_types['treble'] = 1

        # Liquidated damages
        if re.search(r'liquidated\s+damages?', text_lower):
            damage_types['liquidated'] = 1

        # Economic damages
        if re.search(r'economic\s+(loss|damages?)', text_lower):
            damage_types['economic'] = 1

        # Non-economic damages
        if re.search(r'non-economic\s+damages?', text_lower):
            damage_types['non_economic'] = 1

        return damage_types

    def extract_decision_outcomes(self, text: str) -> Dict[str, int]:
        """Extract decision outcomes from opinion text"""
        if not text:
            return {}

        text_lower = text.lower()

        outcomes = {}

        # Common outcomes
        outcome_patterns = {
            'affirmed': r'\baffirm(ed|s)?\b',
            'reversed': r'\brevers(ed|es|e)?\b',
            'remanded': r'\bremand(ed|s)?\b',
            'dismissed': r'\bdismiss(ed|es)?\b',
            'granted': r'\bgranted\b',
            'denied': r'\bdenied\b',
            'vacated': r'\bvacat(ed|es|e)?\b',
            'modified': r'\bmodif(ied|y|ies)\b',
        }

        for outcome, pattern in outcome_patterns.items():
            if re.search(pattern, text_lower):
                outcomes[outcome] = 1

        return outcomes

    def extract_violation_categories(self, decision_outcomes: Dict, damage_types: Dict) -> List[str]:
        """Map outcomes and damages to violation categories"""
        violations = []

        # Based on decision outcomes
        if decision_outcomes.get('reversed') or decision_outcomes.get('vacated') or decision_outcomes.get('remanded'):
            violations.append('procedural_error')

        if decision_outcomes.get('affirmed') or decision_outcomes.get('granted'):
            violations.append('liability_affirmed')

        if decision_outcomes.get('dismissed') or decision_outcomes.get('denied'):
            violations.append('no_liability')

        # Based on damage types
        if damage_types.get('punitive'):
            violations.append('punitive_damages')

        if damage_types.get('compensatory'):
            violations.append('compensatory_damages')

        if damage_types.get('statutory'):
            violations.append('statutory_violation')

        # Default if no violations found
        if not violations:
            violations.append('unspecified')

        return list(set(violations))  # Unique

    def extract_labels(self, case_data: Dict) -> Dict:
        """Extract all labels for one case"""
        # Get opinion text
        opinion_detail = case_data.get('opinion_detail', {})
        opinion_text = opinion_detail.get('plain_text', '') or opinion_detail.get('html', '')

        # Get cluster for additional metadata
        cluster = case_data.get('cluster_detail', {})

        # Extract damages
        damages = self.extract_damages_from_text(opinion_text)
        damage_types = self.classify_damage_types(opinion_text)
        decision_outcomes = self.extract_decision_outcomes(opinion_text)

        # Derive violation categories
        violations = self.extract_violation_categories(decision_outcomes, damage_types)

        # Determine primary decision
        primary_decision = 'unknown'
        for outcome in ['affirmed', 'reversed', 'remanded', 'dismissed', 'granted', 'denied']:
            if decision_outcomes.get(outcome):
                primary_decision = outcome
                break

        labels = {
            'case_id': case_data.get('opinion_search_result', {}).get('id'),
            'cluster_id': case_data.get('opinion_search_result', {}).get('cluster_id'),
            'case_name': case_data.get('opinion_search_result', {}).get('caseName', ''),

            # Damage labels
            'damages': damages,
            'damage_types': damage_types,

            # Outcome labels
            'decision_outcomes': decision_outcomes,
            'primary_decision': primary_decision,

            # Violation categories (for multi-label classification)
            'violated_articles': violations,

            # Metadata
            'has_text': len(opinion_text) > 0,
            'text_length': len(opinion_text),
        }

        return labels

    def extract_all(self, complete_cases: List[Dict]) -> List[Dict]:
        """Extract labels from all cases"""
        print(f"Extracting labels from {len(complete_cases)} cases...")

        labels = []
        for i, case in enumerate(complete_cases, 1):
            case_labels = self.extract_labels(case)
            labels.append(case_labels)

            if i % 10 == 0:
                print(f"  Processed {i}/{len(complete_cases)} cases")

        return labels

    def save_labels(self, labels: List[Dict], json_file: str = 'labels_y.json', csv_file: str = 'labels_y.csv'):
        """Save extracted labels to JSON and CSV"""
        # Save JSON
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(labels, f, indent=2, ensure_ascii=False)

        print(f"\n✅ Labels saved to {json_file}")

        # Save CSV (flattened for easy analysis)
        csv_data = []
        for label in labels:
            damages = label.get('damages', {})
            row = {
                'case_id': label.get('case_id'),
                'case_name': label.get('case_name', ''),
                'primary_decision': label.get('primary_decision', 'unknown'),
                'max_amount': damages.get('max', 0.0),
                'total_amount': damages.get('total', 0.0),
                'num_amounts': damages.get('count', 0),
                'has_punitive': 1 if label.get('damage_types', {}).get('punitive') else 0,
                'has_compensatory': 1 if label.get('damage_types', {}).get('compensatory') else 0,
                'has_statutory': 1 if label.get('damage_types', {}).get('statutory') else 0,
                'violations': ','.join(label.get('violated_articles', [])),
                'text_length': label.get('text_length', 0),
            }
            csv_data.append(row)

        with open(csv_file, 'w', newline='', encoding='utf-8') as f:
            if csv_data:
                writer = csv.DictWriter(f, fieldnames=csv_data[0].keys())
                writer.writeheader()
                writer.writerows(csv_data)

        print(f"✅ Labels saved to {csv_file}")

        # Print summary stats
        with_damages = sum(1 for l in labels if l.get('damages', {}).get('count', 0) > 0)
        with_punitive = sum(1 for l in labels if l.get('damage_types', {}).get('punitive'))
        with_compensatory = sum(1 for l in labels if l.get('damage_types', {}).get('compensatory'))

        print(f"\n   Total cases: {len(labels)}")
        print(f"   Cases with damages: {with_damages} ({with_damages/len(labels)*100:.1f}%)")
        print(f"   Cases with punitive: {with_punitive} ({with_punitive/len(labels)*100:.1f}%)")
        print(f"   Cases with compensatory: {with_compensatory} ({with_compensatory/len(labels)*100:.1f}%)")


def main():
    """Main execution"""
    import sys

    if len(sys.argv) < 2:
        print("Usage: python extract_labels_y.py <complete_cases.json>")
        print("\nThis extracts POST-DECISION labels (y) from the complete case data.")
        sys.exit(1)

    input_file = sys.argv[1]

    print("="*70)
    print("LABEL EXTRACTION (y) - Post-Decision Outcomes")
    print("="*70)
    print(f"Input: {input_file}")
    print("="*70)

    # Load complete data
    with open(input_file, 'r', encoding='utf-8') as f:
        complete_cases = json.load(f)

    print(f"Loaded {len(complete_cases)} complete cases")

    # Extract labels
    extractor = LabelExtractor()
    labels = extractor.extract_all(complete_cases)

    # Save
    json_output = input_file.replace('.json', '_labels_y.json')
    csv_output = input_file.replace('.json', '_labels_y.csv')
    extractor.save_labels(labels, json_output, csv_output)


if __name__ == '__main__':
    main()
