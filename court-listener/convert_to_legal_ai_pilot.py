"""
Convert Court Listener Data to Legal-AI-PILOT Format

Transforms the damages_data.json from Court Listener scraper
into the ECHR2023 format required by Legal-AI-PILOT.
"""

import json
import os
from datetime import datetime
from typing import List, Dict


def extract_case_id(case_name: str, date_filed: str) -> str:
    """Generate a unique case ID from case name and date"""
    # Clean case name and use first 20 chars
    clean_name = ''.join(c for c in case_name if c.isalnum() or c.isspace())[:20]
    clean_name = clean_name.replace(' ', '-')
    # Add date suffix
    if date_filed:
        try:
            date_part = date_filed.split('T')[0].replace('-', '')[:8]
        except:
            date_part = 'unknown'
    else:
        date_part = 'unknown'
    return f"CL-{clean_name}-{date_part}"


def map_decision_to_violation(primary_decision: str, damage_types: Dict) -> List[str]:
    """
    Map decision outcomes and damage types to pseudo-violation categories
    Since Court Listener doesn't have ECHR-style violations, we create categories
    based on the case characteristics
    """
    violations = []

    # Map based on decision outcome
    if primary_decision in ['reversed', 'vacated', 'remanded']:
        violations.append('procedural_error')
    elif primary_decision in ['affirmed', 'granted']:
        violations.append('liability_affirmed')
    elif primary_decision in ['dismissed', 'denied']:
        violations.append('no_liability')

    # Map based on damage types
    if damage_types.get('punitive', 0) > 0:
        violations.append('punitive_damages')
    if damage_types.get('compensatory', 0) > 0:
        violations.append('compensatory_damages')
    if damage_types.get('statutory', 0) > 0:
        violations.append('statutory_violation')

    # Default if no violations found
    if not violations:
        violations.append('unspecified')

    return violations


def convert_case(case_data: Dict, time_id: int) -> Dict:
    """Convert a single Court Listener case to Legal-AI-PILOT format"""

    # Extract basic metadata
    case_name = case_data.get('case_name', 'Unknown Case')
    date_filed = case_data.get('date_filed', '')

    # Generate case ID
    case_id = extract_case_id(case_name, date_filed)

    # Extract facts from full opinion text (prefer plain text, fall back to HTML)
    facts = case_data.get('full_opinion_text_plain', '')
    if not facts or len(facts) < 100:
        facts = case_data.get('full_opinion_text_html', '')
    if not facts or len(facts) < 100:
        facts = case_data.get('syllabus', '')

    # Truncate facts to reasonable length (Legal-AI-PILOT uses summaries)
    # Take first 5000 characters as a summary
    if len(facts) > 5000:
        facts = facts[:5000] + "..."

    # Map decisions and damage types to violation categories
    violated_articles = map_decision_to_violation(
        case_data.get('primary_decision', 'unknown'),
        case_data.get('damage_types', {})
    )

    # Format judgement date
    judgement_date = date_filed if date_filed else "Unknown"
    if 'T' in judgement_date:
        judgement_date = judgement_date.split('T')[0]

    # Create Legal-AI-PILOT format with dummy relevant case
    # (needed for compatibility with the dataloader which expects at least one)
    legal_ai_case = {
        "case_id": case_id,
        "title": case_name,
        "judgement_date": judgement_date,
        "violated_articles": violated_articles,
        "facts": facts,
        "time_id": time_id,
        "relevant_cases": {
            "case_ids": ["dummy_case"],
            "facts": ["No precedent cases available for this dataset."],
            "violated_articles": [["unspecified"]],
            "scores": [0.0]
        }
    }

    return legal_ai_case


def split_data(cases: List[Dict], train_ratio=0.7, dev_ratio=0.15, test_ratio=0.15):
    """Split cases into train/dev/test sets"""
    total = len(cases)
    train_size = int(total * train_ratio)
    dev_size = int(total * dev_ratio)

    train_data = cases[:train_size]
    dev_data = cases[train_size:train_size + dev_size]
    test_data = cases[train_size + dev_size:]

    return train_data, dev_data, test_data


def save_jsonl(data: List[Dict], output_path: str):
    """Save data in JSONL format"""
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        for item in data:
            f.write(json.dumps(item, ensure_ascii=False) + '\n')
    print(f"Saved {len(data)} cases to {output_path}")


def main():
    # Load Court Listener data
    input_file = './api_opinions/damages_data.json'
    output_dir = '../Legal-AI-PILOT/data/CourtListener'

    print(f"Loading Court Listener data from {input_file}...")
    with open(input_file, 'r', encoding='utf-8') as f:
        court_listener_data = json.load(f)

    print(f"Found {len(court_listener_data)} cases")

    # Convert all cases
    print("Converting cases to Legal-AI-PILOT format...")
    converted_cases = []
    for i, case_data in enumerate(court_listener_data):
        try:
            converted = convert_case(case_data, time_id=i)
            # Only include cases with meaningful facts
            if len(converted['facts']) > 100:
                converted_cases.append(converted)
        except Exception as e:
            print(f"Error converting case {i}: {e}")
            continue

    print(f"Successfully converted {len(converted_cases)} cases")

    # Split into train/dev/test
    print("Splitting data into train/dev/test sets...")
    train_data, dev_data, test_data = split_data(converted_cases)

    print(f"Train: {len(train_data)} cases")
    print(f"Dev: {len(dev_data)} cases")
    print(f"Test: {len(test_data)} cases")

    # Save to JSONL files
    save_jsonl(train_data, os.path.join(output_dir, 'train.jsonl'))
    save_jsonl(dev_data, os.path.join(output_dir, 'dev.jsonl'))
    save_jsonl(test_data, os.path.join(output_dir, 'test.jsonl'))

    # Print sample for verification
    print("\n" + "="*80)
    print("SAMPLE CONVERTED CASE:")
    print("="*80)
    if train_data:
        sample = train_data[0]
        print(f"Case ID: {sample['case_id']}")
        print(f"Title: {sample['title']}")
        print(f"Date: {sample['judgement_date']}")
        print(f"Violated Articles: {sample['violated_articles']}")
        print(f"Facts (first 200 chars): {sample['facts'][:200]}...")
        print(f"Time ID: {sample['time_id']}")

    print("\n" + "="*80)
    print("VIOLATION CATEGORIES DISTRIBUTION:")
    print("="*80)
    violation_counts = {}
    for case in converted_cases:
        for violation in case['violated_articles']:
            violation_counts[violation] = violation_counts.get(violation, 0) + 1

    for violation, count in sorted(violation_counts.items(), key=lambda x: x[1], reverse=True):
        print(f"  {violation}: {count} cases")

    print("\n✅ Conversion complete!")


if __name__ == '__main__':
    main()
