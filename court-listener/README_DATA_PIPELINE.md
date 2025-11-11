# Court Listener Data Pipeline

Complete data collection and processing pipeline for legal case prediction.

## Overview

This pipeline separates data collection from feature/label extraction:

1. **Fetch ALL data** → `complete_cases.json` (raw, complete)
2. **Extract features (X)** → `features_X.json` (pre-decision info)
3. **Extract labels (y)** → `labels_y.json` + `labels_y.csv` (outcomes)

## Files

### Data Fetching
- **`fetch_complete_data.py`**: Fetches ALL available Court Listener data
  - Opinion text (HTML + plain text)
  - Cluster metadata (posture, procedural history, syllabus)
  - Docket information
  - Docket entries (filings, motions, complaints)
  - Document details (when available)

### Feature Extraction
- **`extract_features_X.py`**: Extracts PRE-DECISION features
  - Procedural information (posture, history)
  - Docket facts (complaints, answers, motions)
  - Court metadata (judges, jurisdiction)
  - Party information

### Label Extraction
- **`extract_labels_y.py`**: Extracts POST-DECISION labels
  - Damage awards (amounts)
  - Damage types (punitive, compensatory, statutory)
  - Decision outcomes (affirmed, reversed, dismissed)
  - Violation categories

## Usage

### Step 1: Fetch Complete Data

```bash
# Fetch all available data for cases (this takes a while!)
python fetch_complete_data.py

# Output: ./complete_data/complete_cases.json
```

**What it does:**
- Searches Court Listener for damages-related cases
- For each case, fetches:
  - Opinion details (full text)
  - Cluster metadata
  - Docket information
  - All docket entries
  - Sample of document details
- Saves everything to one JSON file

**Configuration:**
- Edit `MAX_NUM_PAGES` in the script (default: 10)
- Set `COURTLISTENER_API_TOKEN` env variable for higher rate limits

### Step 2: Extract Features (X)

```bash
# Extract pre-decision features
python extract_features_X.py ./complete_data/complete_cases.json

# Output: ./complete_data/complete_cases_features_X.json
```

**What it extracts:**
- **Procedural info**: Posture, procedural history, nature of suit
- **Docket facts**: Complaint descriptions, motion texts, brief references
- **Court metadata**: Court, judges, precedential status, date
- **Party info**: Case name, docket number, parties

**These are your inputs (X)** - information available BEFORE the decision.

### Step 3: Extract Labels (y)

```bash
# Extract post-decision labels
python extract_labels_y.py ./complete_data/complete_cases.json

# Outputs:
#   - ./complete_data/complete_cases_labels_y.json
#   - ./complete_data/complete_cases_labels_y.csv
```

**What it extracts:**
- **Damages**: Amounts, totals, min/max
- **Damage types**: Punitive, compensatory, statutory, etc.
- **Decision outcomes**: Affirmed, reversed, dismissed, etc.
- **Violation categories**: For multi-label classification

**These are your targets (y)** - what you're trying to predict.

## Data Structure

### complete_cases.json
```json
{
  "fetch_timestamp": "2025-01-11T...",
  "opinion_search_result": {...},
  "opinion_detail": {
    "id": 123,
    "plain_text": "Full opinion text...",
    "html": "<p>Full opinion HTML...</p>"
  },
  "cluster_detail": {
    "posture": "Appeal from district court...",
    "procedural_history": "Case began in...",
    "syllabus": "Keywords...",
    "judges": "Judge Smith"
  },
  "docket_detail": {
    "case_name": "Plaintiff v. Defendant",
    "docket_number": "21-cv-12345"
  },
  "docket_entries": [
    {
      "date_filed": "2021-01-15",
      "description": "Complaint filed",
      "recap_documents": [...]
    }
  ],
  "documents": [...]
}
```

### features_X.json
```json
{
  "case_id": 123,
  "case_name": "Plaintiff v. Defendant",
  "procedural_info": {
    "posture": "Appeal from...",
    "procedural_history": "...",
    "syllabus": "..."
  },
  "docket_facts": {
    "complaint_text": "[2021-01-15] Complaint filed\n",
    "entry_descriptions": [...]
  },
  "court_metadata": {
    "court": "U.S. Court of Appeals",
    "judges": "Judge Smith",
    "date_filed": "2023-05-20"
  }
}
```

### labels_y.json
```json
{
  "case_id": 123,
  "case_name": "Plaintiff v. Defendant",
  "damages": {
    "amounts": [5000000, 1000000],
    "max": 5000000,
    "total": 6000000,
    "count": 2
  },
  "damage_types": {
    "punitive": 1,
    "compensatory": 1
  },
  "decision_outcomes": {
    "affirmed": 1,
    "reversed": 0
  },
  "primary_decision": "affirmed",
  "violated_articles": [
    "liability_affirmed",
    "punitive_damages",
    "compensatory_damages"
  ]
}
```

### labels_y.csv
Simple CSV for quick analysis:
```csv
case_id,case_name,primary_decision,max_amount,has_punitive,has_compensatory,violations
123,Plaintiff v. Defendant,affirmed,5000000,1,1,"liability_affirmed,punitive_damages"
```

## What This Solves

### The Problem
Previously, we were using the **full opinion text** (which contains the answer) as input for prediction. This isn't true prediction—it's extraction.

### The Solution
Now we have:
- **X (Features)**: Pre-decision information from dockets, procedural history, etc.
- **y (Labels)**: Post-decision outcomes and damages

This enables **true prediction**: Use case facts/procedures → predict outcomes/damages

## Data Quality

### Coverage
Based on initial testing:
- **Posture**: ~0.5% of cases
- **Procedural History**: ~3% of cases
- **Docket Entries**: ~70% of cases (but mostly just descriptions, not full text)
- **Opinion Text**: ~100% of cases

### Reality Check
Court Listener has limited pre-decision information. You may need to:
1. **Accept partial information**: Use docket entry descriptions as proxies for facts
2. **Supplement with other sources**: PACER, legal briefs databases
3. **Reframe project**: Outcome extraction (using full text) vs. prediction (using pre-decision info)

## Next Steps

1. **Run the pipeline** on your 10 pages of data
2. **Inspect the extracted features** - see what pre-decision info is actually available
3. **Decide on approach**:
   - If good pre-decision coverage → True prediction
   - If limited coverage → Reframe as extraction + analysis

## API Rate Limits

Court Listener rate limits:
- **No auth**: 5 requests/second, 100 requests/hour
- **With API token**: 50 requests/second, no hourly limit

Get a token: https://www.courtlistener.com/help/api/

Set it:
```bash
export COURTLISTENER_API_TOKEN="your_token_here"
```
