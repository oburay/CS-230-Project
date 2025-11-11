# Legal Terminology Reference Guide

Comprehensive guide to legal and technical terms used in the CourtListener API scraper.

---

## Table of Contents
1. [Core Legal Concepts](#core-legal-concepts)
2. [Damages Terminology](#damages-terminology)
3. [Decision Outcomes](#decision-outcomes)
4. [API Search Methods](#api-search-methods)
5. [Data Enrichment Options](#data-enrichment-options)

---

## Core Legal Concepts

### Opinion
A written document by a judge explaining their legal reasoning and decision in a case.

**Types of Opinions:**
- **Majority Opinion**: The court's official decision that becomes binding precedent. Written by one judge on behalf of the majority.
- **Concurring Opinion**: Agrees with the majority's outcome but offers different legal reasoning or additional points.
- **Dissenting Opinion**: Disagrees with the majority's decision and explains why.
- **Per Curiam**: An unsigned opinion representing the view of the entire court rather than one judge.

**Opinion Data Fields:**
- `plain_text`: Full opinion text in plain format
- `html_with_citations`: HTML version with embedded legal citation links
- `type`: majority/concurring/dissenting/per-curiam
- `author`: Judge who wrote the opinion
- `date_created`: When the opinion was filed

**Example**: In *Brown v. Board of Education*, Chief Justice Warren wrote the unanimous majority opinion declaring school segregation unconstitutional.

---

### Opinion Cluster
A collection of **ALL opinions** for a single case - the complete case decision package.

**Key Concept**: One cluster = one case, which may contain multiple opinions (majority + concurrences + dissents).

**What an Opinion Cluster Contains:**
- All opinions (majority, concurring, dissenting)
- Case metadata (case name, docket number, date filed)
- Syllabus (official case summary)
- Citations (how to cite this case)
- Judges panel (all judges who heard the case)
- Precedential status (Published/Unpublished)

**Example**: The *Roe v. Wade* cluster contains:
- Majority opinion by Justice Blackmun
- Concurring opinions by Burger, Douglas, Stewart
- Dissenting opinions by White and Rehnquist
- Official syllabus summarizing the holdings
- Citation: 410 U.S. 113 (1973)

---

### Syllabus
Official summary of a court decision written by the court or court reporter.

**Contents:**
- Overview of case facts
- Legal issues presented
- Court's holdings and reasoning
- Often contains damage amounts in concise form

**Why It Matters**: Syllabus frequently states key outcomes like damage awards clearly (e.g., "Jury awarded plaintiff $2 million in punitive damages"), making it valuable for extraction.

---

### Docket
The official court record tracking all events and filings in a case from start to finish.

**Contains:**
- All case filings and motions
- Court orders and decisions
- Hearing and trial dates
- Parties and attorneys involved
- Case status and procedural history

**Example**: "Case No. 1:20-cv-12345" refers to a specific docket in federal court.

---

### Citation
A standardized legal reference used to locate and cite a court case.

**Standard Format**: [Case Name], [Volume] [Reporter] [Page] ([Court] [Year])

**Examples:**
- `Brown v. Board of Education, 347 U.S. 483 (1954)`
- `Roe v. Wade, 410 U.S. 113 (1973)`
- `Smith v. Jones, 123 F.3d 456 (9th Cir. 2020)`

**Reporter Abbreviations:**
- `U.S.` = United States Reports (Supreme Court)
- `F.3d` = Federal Reporter, 3rd Series (Circuit Courts)
- `F. Supp.` = Federal Supplement (District Courts)

---

## Damages Terminology

### Compensatory Damages
Money awarded to compensate the plaintiff for actual losses or harm suffered.

**Covers:**
- Medical expenses
- Lost wages and earning capacity
- Property damage
- Pain and suffering
- Emotional distress

**Purpose**: Make the plaintiff "whole" by restoring them to their position before the harm.

**Example**: $50,000 for medical bills + $100,000 for lost wages = $150,000 compensatory damages.

---

### Punitive Damages
Money awarded to punish the defendant for egregious, malicious, or reckless conduct and deter similar future behavior.

**Key Characteristics:**
- Awarded **in addition to** compensatory damages
- Requires showing of malice, fraud, or willful misconduct
- Not available in all types of cases
- Often subject to constitutional limits

**Example**: Company knowingly sold defective products; jury awards $1M compensatory + $5M punitive damages.

---

### Nominal Damages
A small symbolic monetary amount (often $1) awarded when a legal right was violated but no actual harm was proven.

**Purpose**: Vindicate the plaintiff's rights even without measurable harm.

**Example**: Trespass case where plaintiff proves defendant entered their property illegally but caused no damage - court awards $1 nominal damages.

---

### Statutory Damages
Damages amounts set by statute (law) rather than calculated from actual harm suffered.

**Common In:**
- Copyright infringement ($750-$30,000 per work, up to $150,000 for willful)
- Trademark violations
- Privacy law violations
- Consumer protection statutes

**Example**: Copyright holder proves infringement but can't show actual financial harm. Court awards $10,000 per statutory provision.

---

### Treble Damages
Triple the amount of actual damages, awarded in specific types of cases authorized by statute.

**Formula**: Actual Damages × 3 = Treble Damages

**Common In:**
- Antitrust violations (Sherman Act, Clayton Act)
- RICO (Racketeer Influenced and Corrupt Organizations) cases
- Patent infringement (willful)
- Some state consumer protection laws

**Example**: Plaintiff proves $100,000 in actual damages from antitrust violation. Court awards $300,000 (treble damages).

---

### Liquidated Damages
A damages amount agreed upon in advance by parties in a contract, to be paid if a breach occurs.

**Characteristics:**
- Pre-determined in contract
- Must be reasonable estimate of potential harm
- Cannot be a "penalty"
- Eliminates need to prove actual damages

**Example**: Construction contract states "If contractor fails to complete by deadline, contractor pays $1,000 per day as liquidated damages."

---

## Decision Outcomes

### Affirmed
The appellate court agrees with the lower court's decision - no change to the outcome.

**Effect**: Lower court's judgment stands as final.

**Example**: "The Court of Appeals affirmed the district court's award of $2M in damages."

---

### Reversed
The appellate court disagrees with the lower court and overturns its decision.

**Effect**: Lower court's judgment is nullified; often new outcome ordered.

**Example**: "The Supreme Court reversed the $5M punitive damages award as excessive."

---

### Remanded
The case is sent back to the lower court for further proceedings or a new trial.

**Common Reasons:**
- Apply correct legal standard
- Recalculate damages
- Hold new hearing on specific issue
- Conduct additional fact-finding

**Often Combined**: "Reversed and remanded" or "Affirmed in part, reversed in part, and remanded."

**Example**: "Case remanded for district court to recalculate compensatory damages under proper standard."

---

### Vacated
The court sets aside or voids a previous decision or judgment.

**Effect**: Previous ruling is nullified as if it never existed.

**Example**: "The court vacated the arbitration award due to procedural irregularities."

---

### Dismissed
The case is thrown out and terminated without reaching the merits.

**Common Grounds:**
- Lack of jurisdiction
- Failure to state a claim
- Statute of limitations expired
- Procedural defects
- Settlement reached

**Example**: "Motion to dismiss granted; case dismissed for lack of subject matter jurisdiction."

---

### Granted / Denied
The court approves (grants) or rejects (denies) a motion or petition.

**Examples:**
- "Motion for summary judgment granted"
- "Petition for writ of certiorari denied"
- "Request for injunction granted"
- "Motion to dismiss denied"

---

## API Search Methods

### Method 1: "search" (Recommended - Most Powerful)

**Endpoint**: `/api/rest/v4/search/`

**What It Does**: Full-text search across all opinion content using CourtListener's search engine.

**Searches Across:**
- Opinion text (majority, concurring, dissenting)
- Syllabus and headnotes
- Case names
- Judge names
- Citations
- Docket numbers

**Best For:**
- Finding specific terms or phrases
- Searching for damage amounts (e.g., "$500,000")
- Complex boolean queries
- Topic-based research

**Query Example**:
```
("damages awarded" OR "punitive damages" OR "$")
```

**Advantages:**
- Most comprehensive search
- Boolean operators supported
- Searches actual case content
- Returns relevant snippets

---

### Method 2: "opinions"

**Endpoint**: `/api/rest/v4/opinions/`

**What It Does**: Direct API query to the opinions database with text filtering.

**Searches:**
- Opinion text field filtering
- Simple contains/exact match queries

**Best For:**
- Direct opinion database queries
- Broad topic searches
- When you need specific opinion metadata

**Query Method**: Uses `plain_text__icontains` filter parameter.

**Advantages:**
- Direct database access
- Simpler filtering syntax
- Good for broad topics

---

### Method 3: "clusters"

**Endpoint**: `/api/rest/v4/clusters/`

**What It Does**: Search opinion clusters (complete cases) by metadata.

**Searches:**
- Case names
- Court
- Date ranges
- Citations
- Precedential status

**Best For:**
- Case-level searches (by name, court, date)
- Finding complete case packages
- Metadata-driven queries

**Advantages:**
- Returns complete cases
- Rich metadata included
- Good for case-name searches

---

## Data Enrichment Options

### ENRICH_WITH_FULL_TEXT

**Default**: `True` (Recommended)

**What It Does**: Makes additional API call to fetch complete opinion text.

**Why Enable:**
- ✅ **Required for accurate damage extraction** - regex patterns need full text
- ✅ Complete judicial reasoning and context
- ✅ Captures all damage mentions throughout opinion
- ✅ Better pattern matching for amounts, types, and context

**Trade-offs:**
- ⚠️ Slower API calls (2-5 seconds per opinion)
- ⚠️ Larger file sizes (50KB-500KB per opinion)
- ⚠️ More API rate limit usage

**When to Disable**: Only if you need speed over accuracy and don't need damage extraction.

---

### ENRICH_WITH_CLUSTER

**Default**: `True` (Recommended)

**What It Does**: Makes additional API call to fetch opinion cluster details and syllabus.

**Why Enable:**
- ✅ **Syllabus often states damage amounts concisely** - easy to extract
- ✅ Complete case metadata (full case name, all judges)
- ✅ Official case summaries with key holdings
- ✅ Better context for understanding the decision
- ✅ Precedential status information

**Trade-offs:**
- ⚠️ Additional API call per opinion
- ⚠️ Slower overall processing
- ⚠️ More API rate limit usage

**When to Disable**: If you only need opinion text and don't care about case-level metadata.

---

## Recommendation: Enable Both

**For maximum extraction accuracy, enable both enrichment options:**

```python
ENRICH_WITH_FULL_TEXT = True   # Get complete text for detailed extraction
ENRICH_WITH_CLUSTER = True     # Get syllabus for high-level summaries
```

**Why Both Work Together:**
- **Syllabus**: Provides concise damage summaries (e.g., "Court awarded $2M")
- **Full Text**: Provides detailed breakdowns, context, and multiple mentions
- **Combined**: Highest accuracy - catches both high-level and detailed damage information

**Example Output Difference:**
- **Without enrichment**: Only search snippets (incomplete data)
- **With full text only**: Complete opinion text but missing syllabus summaries
- **With both**: Complete opinion text + official syllabus = maximum data coverage

---

## Quick Reference

| Term | Definition | Example |
|------|------------|---------|
| Opinion | Judge's written decision | Majority opinion in *Brown v. Board* |
| Cluster | Complete case (all opinions) | *Roe v. Wade* cluster with majority + dissents |
| Syllabus | Official case summary | "Jury awarded $2M in punitive damages" |
| Compensatory | Actual harm compensation | $50K medical + $100K lost wages |
| Punitive | Punishment damages | $5M to punish willful misconduct |
| Treble | Triple damages | $100K actual → $300K treble |
| Affirmed | Upheld lower court | "Court of Appeals affirmed" |
| Reversed | Overturned lower court | "Supreme Court reversed the award" |
| Remanded | Sent back for new proceedings | "Remanded for recalculation" |

---

## Additional Resources

- **CourtListener API Docs**: https://www.courtlistener.com/api/rest-info/
- **Legal Citation Guide**: https://www.law.cornell.edu/citation/
- **Federal Rules of Civil Procedure**: https://www.uscourts.gov/rules-policies/current-rules-practice-procedure
