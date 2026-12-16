---
name: anu-extension
version: "4.2"
description: "Framework for maximally faithful data series extension with live API data. Defines methodology, EPR documentation, divergence tracking, vintage pinning, and certification. Extension logic is implemented in Anu Replicator P## processing scripts. Integrates with DIVERGENCE_REGISTER.json — always instantiated once any series is extended, where an empty array is a valid state — so extension-time divergences are visible to anu-review D13. EPRs are authored per-series by the agent. Stage 4 of the Anu Framework pipeline; writes STEP_LOG, NARRATIVE, and LEDGER patches on every action."
when-to-use: "User needs to extend historical data series with modern API data from FRED, BEA, BLS, or other sources; author EPRs; or log an extension-phase divergence to the project register."
search-hints: "extension extend series api fred bea bls modern data update epr divergence splice faithfulness certification vintage pin"
argument-hint: "[action] [series_id]"
allowed-tools: Read, Write, Grep, Glob, WebSearch, Bash
requires: anu-ingestion, anu-research
part-of: Anu Framework v12.3
---

### Execution and evidence requirements

This edition is Anu Framework 12.3. Resolve versions from docs/SKILL_VERSION_MATRIX.md and docs/ANU_FRAMEWORK_OVERVIEW.md, and implementation from the shipped schema and executables. Historical version entries describe their original releases.

Retain actual model identity, non-authorship, original-source reading, rendered-page review and exact-byte evidence. Missing independent evidence remains UNVERIFIED; repeated author checks do not establish independence. No score alone establishes certification. STEP_LOG changes use anu-build/lib/cascade.py::append_step_log; never bypass its lock or pre-hash check.

Inputs are read-only originals. Missing values, unavailable sources and unsupported layouts stay explicit. Never synthesize observations or substitute proxies silently. Units, source/version hashes, transformations and per-subseries labels must trace through the registry to every output. Preserve failed attempts and prior artifacts. Changes to validated bytes require renewed evidence.

Local preparation does not authorize email, upload, push, deploy or external deposit. Explicit owner instruction is required for each outbound scope. Record preparation separately from dispatch. Public exports require a reviewed inventory and applicable rights, exclude unpublished series and arms, and distinguish code licensing from data/source rights.

Raw/reindexed dual columns apply only to direct levels; derived formulas recompute from extended components and never splice/reindex the ratio itself. Distinguish source_study extension from this_project work and retain the EPR exemption for source-study work. A registered divergence never waives a critical failed method or certifies it. Absent source-byte pin means nonreproducible, even if execution continues with a warning. P36 currently conflicts with extension_only_validated; retain that limitation, do not invent a passing status.

# Anu Extension v4.2: Maximum Faithfulness Data Extension Framework

A rigorous framework for extending economic data series with complete fidelity to original construction methodology. Every extension must be traceable, documented, and validated.

---

## Stage Position

**Stage 4 — EXTENSION.** Runs after ingestion (Stage 3) and before replication (Stage 5).

This follows the canonical stage sequence in `anu-build/SKILL.md`. The "Anu Framework Context" block further down this file restates the same position.

---

## Binary State (canonical)

A series is **either extended or not**, and the registry's `extension` object is the single authoritative descriptor of that state. When a series carries a this-project extension, the `extension` block MUST be the populated source of truth — there is no alternative channel: no `via_subseries: true` flag, no implicit extension by naming convention.

### Detecting the extended state — REGISTRY FIELDS, never subseries name suffixes

The extended state is detected from **registry fields**, not from subseries ID name suffixes. A series is treated as extended if **any** of these field signals is present:

1. `series.extension` is non-null (`!= null` and `!= {}`), **or**
2. `series.year_range_extension` is non-null / non-empty (a populated post-source-period range), **or**
3. **any** subseries carries a `role` beginning with `extension_` (canonical roles: `extension_raw`, `extension_reindexed`).

> **Do NOT key the invariant on subseries ID suffixes** (`-EXT`, `-COMBINED`, `-F`, `-ext`, `-A`…`-D`). Naming conventions vary across projects — some extend through lettered `-A`/`-B`/`-C`/`-D` columns plus a lowercase `-ext` column and a populated `year_range_extension` — and case-sensitive suffix matching silently misses them. A name-based check of exactly this kind let more than a dozen genuinely-extended live-API series pass while carrying `extension: null`: the invariant it was meant to guarantee was defeated in the one case it existed for. **Field-based detection is mandatory.** A vintage manifest flag such as `pinned_fetch_active: true` is a corroborating live-API signal, but it is not itself the invariant trigger.

**When extended** (any field signal present):

- the `extension` object MUST be populated with all required fields — `api`, `api_series_id`, `frequency`, `aggregation`, `splice_year`, `splice_method`, `output_subseries`, `combined_subseries`, `vintage_policy`, `provenance{...}`;
- `series.status` MUST be `validated_book_and_extension` (or its `_partial` form);
- the raw and re-indexed extension subseries MUST carry `role: extension_raw` / `role: extension_reindexed`;
- an EPR MUST exist at `Technical/docs/series/{sid}_EPR.md` with all six provenance fields populated.

A field signal present alongside `extension: null` — or alongside a mismatched non-extension status — is a **FAIL** under the framework's project-mode checker. The canonical block must be made truthful; suppressing the signal is not a fix.

**When not extended**: `extension: null`; `series.status` is one of `book_period_validated`, `study_complete`, `data_unavailable`, `pending:<dep>`, `book_period_partial:<reason>`; no populated `year_range_extension`; no subseries with an `extension_*` role; and no EPR file, except the No-Extension EPR that some statuses require.

### External-study exemption (`xs_class: external_study`)

An `xs_class: external_study` series — a replication of another study's own series — MAY carry a non-null `extension` block **describing the source study's own extension**, rather than a this-project temporal extension. To disambiguate, every such block MUST set `extension.performed_by`:

| Value | Meaning |
|-------|---------|
| `"source_study"` | The block documents the external study's own extension and provenance. The series carries **no this-project extension** and MAY keep `status: study_complete`. It is **exempt** from the this-project requirements above — no `validated_book_and_extension` status, no this-project EPR, no extension subseries roles. |
| `"this_project"` | This project performed the extension. The full this-project requirements apply exactly as for a primary series. |

`performed_by` is **required** whenever an `external_study` series carries a non-null `extension`; if absent, the checker WARNs and default-interprets it as `source_study` pending annotation. For all non-`external_study` series, `performed_by` is implicitly `this_project`.

This exemption resolves a real spec self-contradiction: `study_complete` *required* an EPR whose canonical input is the `provenance` block, while the binary invariant *forbade* a non-null `extension`. Under a permissive registry schema the block is a legitimate provenance carrier, and `performed_by` is what tells a reader which kind of extension it describes.

See [`SERIES_REGISTRY_SCHEMA.md`](../../docs/SERIES_REGISTRY_SCHEMA.md) § Extension Binary Invariant.

---

## Core Philosophy

The Anu Extension Standard ensures that extended data is **EXACTLY** what would have been produced if the original methodology were applied to new data. This requires:

1. **Complete Understanding** - Know exactly what data was used originally
2. **Methodology Fidelity** - Apply identical transformations
3. **Source Verification** - Confirm data sources match
4. **Transition Validation** - Verify seamless connection at splice points
5. **External Replicability** - All data MUST come from public APIs (FRED, BEA, etc.) that any researcher can access. NEVER reference internal databases, proprietary tools, or non-public data sources. Every data point must be traceable to a public URL.

---

## Inputs

Everything an extension session reads. These restate the Prerequisites and API sections below in one table; the prose there is authoritative on detail.

| Input | Path / source | Required |
|-------|---------------|----------|
| DPR | `{Project}/Technical/docs/series/S###_DPR.md` | Yes — `EXT_NO_DPR` if absent |
| Series registry entry | `{Project}/Technical/series_registry.json` (canonical) + `{Project}/Technical/ANU_REPLICATOR/config/series_registry.json` (mirror) | Yes |
| Research JSON | `{Project}/Technical/research/S###_research.json` | Yes — supplies methodology context and quotes |
| Knowledge Base extractions | `knowledge_base/` — book chapters, appendices, original-vintage and current methodology documents | Yes — all quotes come from the KB; **no direct PDF reading** (`EXT_NO_KB` if absent) |
| Adequacy report | `ADEQUACY_REPORT.json`, Layer 3 (Data Availability) | Recommended — if L3 flagged missing API sources, extension may be blocked for those series |
| API keys | `{Project}/Technical/ANU_REPLICATOR/config/api_keys.env`, loaded via `api_config.py` | Yes for API-extended series (never hardcoded) |
| Cached API responses | `{Project}/Inputs/API/FRED/`, `{Project}/Inputs/API/BEA/` | Yes — public APIs only; never an internal or proprietary intermediary |
| Transition analysis capability | `transition_analysis.py` or equivalent, plus historical baseline data | Yes — Step 8 cannot run without it |
| Divergence register | `{Project}/Technical/docs/DIVERGENCE_REGISTER.json` | Read/append whenever Step 5.5 finds a divergence |
| Web methodology research | Public agency methodology pages (Step 5) | Yes when the source agency has revised its methodology |

---

## Outputs

This skill produces five concrete artifacts. Every extension session yields these — vague "extended data file" is not a valid artifact label.

| # | Artifact | Path | Format | Mandatory fields / contents | Downstream consumer |
|---|---|---|---|---|---|
| 1 | **EPR — Extension Provenance Record** | `{Project}/Technical/docs/series/S###_EPR.md` | Markdown | Series ID, Original Range, Extension Range, API/Source, Concept Match Justification, Splice Method, Splice Year, Faithfulness Assessment, Known Divergences, Reference Values. Full spec in `docs/DATA_PROVENANCE_STANDARDS.md`. A **No-Extension EPR** documents a deliberate non-extension decision. | `anu-review` (D6 scoring), methodology PDF generator |
| 2 | **EXTENSION_LOG.json** | `{Project}/Technical/ANU_REPLICATOR/data/final-data/logs/EXTENSION_LOG.json` | JSON | Per-series object keyed by `S###`: `{api, api_series_id, splice_year, splice_method, faithfulness, run_timestamp, source_url, divergence_ids}`. | `anu-ledger` (artifact coverage), `anu-publish` (scrub check) |
| 3 | **Updated `series_registry.json` extension block** | `{Project}/Technical/series_registry.json` (canonical) and `{Project}/Technical/ANU_REPLICATOR/config/series_registry.json` (mirror) | JSON | Per-series `extension` object: `{api, api_series_id, splice_year, splice_method, units_match, reference_values}`. Must be `null` for non-extendable series (cross-sectional, theoretical, derived). | Replicator P## scripts, validation suite |
| 4 | **Extended subseries data** | `{Project}/Technical/ANU_REPLICATOR/data/raw-data/api/` and `data/final-data/chopped/` | JSON cache + CSV columns | Cached API response (one file per fetch); the extended subseries appear as `S###-EXT`, `S###-COMBINED`, and where applicable `S###-F` columns in the chopped CSV. | `anu-chopped`, `anu-extenbook`, `anu-visualize` |
| 5 | **Divergence Register** | `{Project}/Technical/docs/DIVERGENCE_REGISTER.json` | JSON | Per-divergence: `{adr_id, series_id, category, description, impact, resolution_status, resolution_date}`. **Always present once any series in the project is extended** — see below. | `anu-review` (D6 + D13), human decision log |

**The Divergence Register is unconditional, not conditional.** `DIVERGENCE_REGISTER.json` is required as soon as *any* series in the project is extended, regardless of whether a divergence crosses the >5% significance threshold. It is Output #5 and the machine-readable input to `anu-review` D13 — not an artifact that appears only when something goes wrong.

**An empty register is a valid, expected state.** When no significant divergence exists, the file MUST still be instantiated:

```json
{"schema_version": "1.0", "project": "<name>", "divergences": []}
```

Significant divergences (>5% impact, or a methodological break) populate the `divergences[]` array with ADR entries. A project-provided generator script — typically a `generate_divergence_register.py` in the project's own tooling — can seed the file from the registry's extension blocks and any machine-readable EPR divergence statistics, emitting a skeleton for the agent to complete where those statistics are not machine-readable; a `--dry-run` mode lets it preview a register for a read-only project.

This removes an ambiguity that previously let D13's own input silently not exist: the file was listed as an unconditional output, yet gated as if it were conditional, so a project with no divergences shipped no register at all and D13 had nothing to read.

**Sync requirement.** When `series_registry.json` is updated, the canonical copy at `{Project}/Technical/series_registry.json` and the replicator mirror at `{Project}/Technical/ANU_REPLICATOR/config/series_registry.json` must remain identical. The `anu-extension` skill is responsible for keeping both in sync at the end of every session.

**Pre-publication.** Before `anu-publish` ships, every series with `extension` ≠ `null` MUST have a corresponding EPR file. `anu-ledger` enforces this with a `missing_epr` action item.

See `docs/DATA_PROVENANCE_STANDARDS.md` for full EPR field definitions, Concept Match Justification guidance (with positive and negative examples), and the No-Extension EPR pattern.

---

## Ten Principles of Extension Faithfulness

1. **UNDERSTAND BEFORE EXTENDING** - Read all source documentation (Knowledge Base extracts)
2. **DOCUMENT AGENT REASONING** - Write detailed explanation of understanding
3. **SOURCE MATCH VERIFICATION** - Confirm original and extension sources are identical
4. **METHODOLOGY COMPARISON** - Quote old vs new methodology documentation
5. **BOOK CONTEXT INTEGRATION** - Include source quotes from chapters and appendices
6. **TRANSFORMATION REPLICATION** - Apply exact same transformations
7. **TRANSITION ANALYSIS** - Validate splice points with statistical tests
8. **VINTAGE TRACKING** - Record all data vintage dates
9. **QUOTE EVERYTHING** - Include actual quotes from all documentation
10. **FAIL ON UNCERTAINTY** - Stop if methodology unclear, do not guess. Stop if data is unavailable, do not fabricate.
11. **NO SYNTHETIC PLACEHOLDERS** - Never generate fake annual data from summary statistics. If a paper reports "mean = X, range Y-Z" but doesn't publish annual values, the series status is `data_unavailable` until real data is obtained. Acceptable alternatives: digitize from published figures, fetch from statistical agency APIs, or request from authors. `np.random` in a data construction script is always wrong.

---

## Prerequisites

Before using this skill, ensure:

1. **Anu Ingestion Documentation Exists**
   - DPR file for the series (`S###_DPR.md`)
   - Series registered in `series_registry.json`

2. **Knowledge Base Extractions Available**
   - Book chapters and appendices (full text)
   - Original methodology PDFs (BEA, BLS, etc.)
   - Current methodology PDFs
   - All source quotes must come from Knowledge Base extractions
   - **NO DIRECT PDF READING** - All content via the Knowledge Base

3. **Transition Analysis Capability**
   - Access to `transition_analysis.py` or equivalent
   - Historical baseline data for comparison

4. **Adequacy L3 Check**: Extension sources should match those identified in `ADEQUACY_REPORT.json` Layer 3 (Data Availability). If the adequacy report flagged missing API sources, extension may be blocked for those series.

---

## Commands

### Planning Commands

```
/anu-extension plan [series_id]
```
Create comprehensive extension plan for a series. Outputs:
- Prerequisite checklist
- Source identification
- Methodology comparison plan
- Transformation replication plan
- Validation test plan

```
/anu-extension understand [series_id]
```
Document agent's understanding of the series. Outputs:
- What the data represents
- Original source documentation
- How it was constructed
- What figures use this data
- Relevant book quotes

### Research Commands

```
/anu-extension compare-methodology [series_id]
```
Compare original vs current methodology. Outputs:
- Old methodology quotes (from Knowledge Base extractions)
- Current methodology quotes (from Knowledge Base extractions)
- Web research findings on methodology changes
- Impact assessment

```
/anu-extension book-context [series_id]
```
Extract all relevant book context. Outputs:
- Chapter references with quotes
- Appendix references with quotes
- Variable definitions
- Formulas
- Figure usage

### Execution Commands

```
/anu-extension extend [series_id]
```
Execute the extension with full documentation. Outputs:
- Extended data file
- TRANSFORMATION_LOG entries
- Intermediate validation results

```
/anu-extension transition-analysis [series_id]
```
Run transition analysis at splice points. Outputs:
- Overlap period metrics
- Connection ratio
- Growth rate continuity
- Trend alignment
- Transition visualization reference

### Validation Commands

```
/anu-extension validate [series_id]
```
Run full validation suite. Outputs:
- Range validation results
- Cross-reference validation
- Automated test results
- Issue identification

```
/anu-extension certify [series_id]
```
Generate final certification. Outputs:
- Faithfulness score calculation
- EPR file generation
- EXTENSION_LOG.json entry
- DPR update with extension info

### Divergence Tracking Commands

```
/anu-extension log-divergence [series_id]
```
Document a methodology divergence discovered during extension. Outputs:
- New entry in DIVERGENCE_REGISTER.json
- ADR-### identifier assigned
- Linked to affected EPR files

```
/anu-extension list-divergences
```
Show all divergences in the project. Outputs:
- Summary of pending decisions
- Resolved divergences
- Statistics by category

```
/anu-extension resolve-divergence [ADR-###]
```
Record resolution decision for a divergence. Outputs:
- Updated DIVERGENCE_REGISTER.json
- Updated EPR files with resolution
- Decision documentation

---

## 10-Step Extension Workflow (with Divergence Tracking)

### Step 1: Prerequisite Check

Before any extension work:

- [ ] Verify DPR exists for series
- [ ] Verify Knowledge Base extractions exist for book content
- [ ] Verify Knowledge Base extractions exist for methodology PDFs
- [ ] If missing, document what is needed and STOP

**Output**: Prerequisite status report

### Step 2: Agent Understanding Document

Agent writes comprehensive explanation answering:

1. **What do I think this data is?**
   - Economic meaning and significance
   - How it fits in broader analysis

2. **What was the original data source?**
   - Exact source name, table, and line items
   - Time period covered
   - Units and frequency

3. **How was it constructed?**
   - Step-by-step transformation chain
   - Any splicing or adjustments

4. **What figures use this data?**
   - List all figures referencing this series
   - How series appears in each figure

5. **What does the source say about it?**
   - Relevant quotes from chapters
   - Relevant quotes from appendices

**Output**: Understanding statement in EPR file

### Step 3: Book Context Extraction

From Knowledge Base book extractions, gather:

| Content | Source | Purpose |
|---------|--------|---------|
| Chapter quotes | `knowledge_base/ch##_topic.md` | Context and interpretation |
| Appendix quotes | `knowledge_base/ch18_appendices.md` | Methodology details |
| Variable definitions | `knowledge_base/appendix_methodology_summary.json` | Exact formulas |
| Formulas | `series_registry.json` construction steps | Transformation specifications |
| Figure usage | `series_registry.json` figures field | Visual representation |

**Output**: Book Context section in EPR file

### Step 4: Original Methodology Documentation

From Knowledge Base methodology extractions:

1. **Identify Original Vintage**
   - Find methodology documentation from original data period
   - Example: BEA 2011 vintage for the author's original data

2. **Extract Key Quotes**
   - Definition of series/table
   - Calculation methodology
   - Any special procedures

3. **Document Original Formulas**
   - Mathematical expressions
   - Variable definitions
   - Units and base years

**Source Location**: `knowledge_base/` (project Knowledge Base files)

**Output**: Original Methodology section in EPR file

### Step 5: Current Methodology Research

1. **Read Current Knowledge Base Methodology Extractions**
   - Find latest methodology documentation
   - Example: BEA 2024 methodology

2. **Web Search for Changes**
   - Search for comprehensive revisions
   - Search for methodology updates
   - Document findings with URLs and dates

3. **Compare Old vs New**
   - Create side-by-side comparison
   - Quote both old and new methodology
   - Assess impact: HIGH / MEDIUM / LOW / NONE

**Output**: Current Methodology and Methodology Comparison sections in EPR file

### Step 5.5: Divergence Check (NEW)

After completing methodology research, assess whether any divergences require logging:

1. **Identify Divergences**
   - Did the source agency change their methodology?
   - Are there coverage, classification, or definition changes?
   - Is there a discontinuity that cannot be explained?

2. **Assess Significance**
   - Quantify the impact if possible (level discontinuity, %)
   - Determine if it affects the theoretical analysis
   - Consider if the original author was aware of this

3. **Log if Necessary**
   - If divergence is significant (>5% impact or methodological break):
     - Create entry in `DIVERGENCE_REGISTER.json`
     - Assign ADR-### identifier
     - Document options for resolution
   - If minor (<5% impact, same core methodology):
     - Note in EPR but do not log as formal divergence
   - **The register file itself is always present** once the project has any extension. An ADR entry is added only for significant divergences, but the file exists — as `{"divergences": []}` if there are none — so D13 always has its input. Seed or refresh it with the project's register generator.

4. **Continue Extension**
   - Divergences do NOT block extension
   - Extensions proceed with "CERTIFIED WITH NOTES" status
   - Decisions are made at end of chapter/project

**Divergence Categories**:
- `source_methodology_change` - Agency changed calculation/collection
- `coverage_change` - What's included/excluded changed
- `classification_change` - Industry/sector classification updated
- `base_year_change` - Reference period shifted
- `discontinuity` - Data break with no documented cause
- `definition_change` - Conceptual change in what's measured

**Output**: Entry in DIVERGENCE_REGISTER.json (if applicable), note in EPR file

### Step 6: Transformation Replication Plan

1. **List All Original Transformations**
   - From DPR transformation chain
   - From appendix methodology
   - From TRANSFORMATION_LOG.json

2. **Identify Equivalent Current Operations**
   - Map each original transform to current equivalent
   - Note any that differ

3. **Flag Non-Replicable Items**
   - Document any transformations that cannot be exactly replicated
   - Explain why and propose alternatives

4. **Document Rationale**
   - Justify each transformation choice
   - Reference methodology documentation

**Output**: Transformation Replication Plan in EPR file

### Step 7: Extension Execution

1. **Fetch New Data**
   - Use documented API endpoints
   - Record download timestamp and vintage date
   - Save raw data file

2. **Apply Transformations**
   - Execute each transformation from plan
   - Log in TRANSFORMATION_LOG.json
   - Use Transform IDs: T101, T102, ... for extensions

3. **Intermediate Validation**
   - Check value ranges at each step
   - Verify units and base years
   - Document any issues

**Output**: Extended data file, TRANSFORMATION_LOG entries

### Step 8: Transition Analysis

Run comprehensive transition analysis:

1. **Calculate Overlap Period Metrics**
   ```
   Connection Ratio = Extension_Value(overlap_start) / Original_Value(overlap_start)
   Target: 0.95 - 1.05
   ```

2. **Growth Rate Continuity**
   ```
   Growth_Difference = |Extension_Growth - Original_Growth| at transition
   Target: < 5%
   ```

3. **Trend Alignment**
   ```
   Correlation of original and extension in overlap period
   Target: > 0.95
   ```

4. **Level Difference**
   ```
   Percent difference at transition point
   Target: < 3%
   ```

5. **Generate Transition Plot**
   - Original series
   - Extended series
   - Overlap period highlighted

**Classification**:
- SEAMLESS: All metrics pass
- ACCEPTABLE: Minor deviations, documented
- PROBLEMATIC: Significant deviations, requires review
- FAILED: Cannot proceed, methodology mismatch

**Output**: Transition Analysis section in EPR file

### Step 9: Validation Suite

1. **Range Validation**
   - Check min/max against expected bounds
   - Flag outliers

2. **Cross-Reference Validation**
   - Compare to related series
   - Check correlations match historical patterns

3. **Automated Tests**
   - Run test suite for series
   - Document all results

4. **Documentation Completeness**
   - All EPR sections filled
   - All quotes documented
   - All transformations logged

**Output**: Validation Results section in EPR file

### Step 10: Certification

1. **Calculate Faithfulness Score**
   ```
   Faithfulness Score = 
     (Methodology_Match × 30%) +
     (Source_Match × 20%) +
     (Transformation_Replication × 20%) +
     (Transition_Quality × 20%) +
     (Documentation_Completeness × 10%)
   ```

2. **Determine Certification Status**
   - CERTIFIED: Score >= 90%, all criteria met
   - CERTIFIED WITH NOTES: Score >= 75%, documented deviations
   - NOT CERTIFIED: Score < 75% or critical failures

3. **Generate EPR File**
   - Complete all sections
   - Include all quotes and references
   - Sign with agent info

4. **Update Extension Log**
   - Add entry to EXTENSION_LOG.json
   - Link to EPR file

5. **Update DPR**
   - Add extension information to original DPR
   - Cross-reference EPR file

**Output**: Complete EPR file, EXTENSION_LOG entry, updated DPR

---

## Output Files

### Extension Provenance Record (EPR)

File naming: `[SERIES_ID]_EPR.md`
Location: Same as DPR files (e.g., `docs/series/S001_EPR.md`)

Template: `templates/EPR_TEMPLATE.md`

### Extension Log

File: `EXTENSION_LOG.json`
Location: With TRANSFORMATION_LOG.json

Schema:
```json
{
  "anu_extension_version": "1.0",
  "project": "[Project Name]",
  "extensions": [
    {
      "extension_id": "EXT001",
      "series_id": "S001",
      "timestamp": "YYYY-MM-DDTHH:MM:SSZ",
      "agent": "[model-name]",
      "session": "[session-id]",
      "original_period": "YYYY-YYYY",
      "extension_period": "YYYY-YYYY",
      "methodology_match": true,
      "transition_status": "SEAMLESS",
      "faithfulness_score": 98,
      "certification": "CERTIFIED",
      "epr_file": "path/to/EPR.md",
      "transform_ids": ["T101", "T102"],
      "validation_result": "PASS",
      "notes": ""
    }
  ]
}
```

---

## Integration with Other Standards

### With Anu Ingestion

- EPR files complement DPR files (both in `Technical/docs/series/`)
- Share series identity conventions (S### with dash notation)
- Extension config lives in `series_registry.json` under each series
- Reference same `series_registry.json` for all metadata

### With Knowledge Base

- All quotes sourced from KB files (`knowledge_base/`)
- KB files are PDF extractions synthesized into structured markdown
- Reference KB file paths in EPR methodology comparison sections

### With Transition Analysis

- Splice validation metrics computed in P## processing scripts
- Transition analysis documented in EPR file
- Overlap correlations recorded in registry `validation` block

---

## API Data Integration (v1.1)

The Anu Extension Standard supports live API data pulls for extending series with current data. This ensures reproducibility and automated updates.

### API Infrastructure

**Example project utilities**. Supply your own fetchers and document the versions and paths you used. These filenames illustrate their roles.
- `fred_fetcher.py` - FRED API integration with caching
- `bea_fetcher.py` - BEA API integration with caching
- `unified_fetcher.py` - Routes requests to appropriate source

**API Key Management**:
- All keys stored in project-local config: `Technical/ANU_REPLICATOR/config/api_keys.env`
- Load via `api_config.py` - NEVER hardcode API keys
- Available keys: FRED_API_KEY, BEA_API_KEY
- NEVER use internal database tools (e.g., a private data repository) as intermediaries for API data

### Extension Implementation

Extension logic is implemented inside **Anu Replicator P## processing scripts**, not in standalone extension scripts (the design adopted in v11.0 and unchanged since). The `series_registry.json` `extension` field defines the API source, splice method, and target end year. The P## script reads this config and executes the extension as part of the processing phase.

### Year-Source Attribution

Every data point must be attributed to its source. The Year-Source Matrix is documented in each series' DPR:

| Year Range | Subsource | Source Name | API Endpoint | Notes |
|------------|-----------|-------------|--------------|-------|
| `start`-`splice_year` | S{NNN}-A..D | Original subsources | None | From chopped table or author's data |
| `splice_year`-`end` | S{NNN}-EXT | API source (raw) | `API:SERIES_ID` | Raw API data in native units |
| `splice_year`-`end` | S{NNN}-F | API source (re-indexed) | `API:SERIES_ID` | Re-indexed to overlap previous subsource at splice year |

**Example (reference implementation, S001 — US Industrial Production Index):**

| Year Range | Subsource | Source Name | API Endpoint | Notes |
|------------|-----------|-------------|--------------|-------|
| 1860-1918 | S001-A | Historical Statistics | None | From chopped table |
| 1919-2010 | S001-D | Original (reindexed) | None | Baseline data |
| 2011-2025 | S001-EXT | FRED (raw) | FRED:INDPRO | Raw API data in native units |
| 2011-2025 | S001-F | FRED (re-indexed) | FRED:INDPRO | Re-indexed to overlap S001-D at splice year |

### API Data Cache Location

All API-fetched data MUST be cached in the project's `Inputs/API/` directory:
- `Inputs/API/FRED/` - FRED API data (one CSV per series, e.g., `INDPRO.csv`)
- `Inputs/API/BEA/` - BEA API data
- NEVER use `<private data source>` or any internal database path for API data
- Cache files use format: `year,SERIES_ID` (CSV with annual averages)

### API Provenance Requirements

Every extension using API data must document:

1. **API Endpoint** - Full specification (e.g., "FRED:GDPC1", "BEA:FixedAssets:FAAt301ESI")
2. **Source URL** - Public webpage for the data (e.g., `https://fred.stlouisfed.org/series/GDPC1`)
3. **Fetch Timestamp** - When data was retrieved (ISO 8601)
4. **Data Vintage** - Publication date of the data
5. **Parameters** - Any transform parameters (e.g., frequency conversion)
6. **Response Hash** - SHA256 of raw response for verification

### Vintage Pinning

A live-API extension (FRED, BEA, BLS) is **not reproducible unless the vintage it was fetched at is pinned.** Latest-vintage fetches drift on every agency revision, so a byte-stable re-run becomes impossible and any reproduction hash becomes meaningless.

Record, per `series × api_id`, the shipped retrieval date and the realtime (vintage) date to pin, in a project vintage manifest — `config/VINTAGE_MANIFEST.json` — and route every loader through a single pin-resolution helper (`realtime_window(series_id, api_id)`) that fetches with `realtime_start == realtime_end == <pin>`. A loader that has no registered pin must **warn loudly and fall back to latest**, explicitly marking that fetch non-reproducible; it must never ship unpinned silently. Gate coverage with a check asserting that every live-API loader has a manifest entry.

**Hard-won semantics — read before setting a pin:**

- A pin is a **per-`(series, id)` shipped retrieval date, not a blanket campaign date.** Each id carries its own retrieval date, and those dates commonly differ across ids within one series.
- The realtime end date **also gates which observation months exist**, not merely which revision you receive. Pinning to a date *later* than the shipped fetch pulls extra partial-year months, which changes partial-year averages and breaks byte-reproduction. Pin = shipped retrieval date is what reproduces the shipped Chopped CSV exactly.
- A deliberate vintage refresh is a **separate, logged decision**, with a numeric-change record and recoverable pre-refresh pins — never an accident of picking the wrong pin date.

A reference implementation is a `config/VINTAGE_MANIFEST.json` plus a `code/utils/vintage_manifest.py` helper inside the project's own tooling; neither ships with this skill.

### Splice-Continuity Validation

Step 8's transition analysis is the author-time splice check. Its machine-enforced companion is the **splice-continuity guard**: for any source-period→extension series, flag a level break at the splice year when

```
|Δ across splice| > max( 3 × σ(trailing 5 within-source-period YoY % changes), 5% )
```

The `extension` block *is* the trigger — the splice year comes from `extension.splice_year` — so no additional registry block is needed. This is the check that catches a silent source→extension discontinuity that a round-trip validator cannot see: a real campaign shipped a series with a −22% level break at its splice year, and every round-trip check passed, because the break was faithfully reproduced on both sides.

### Live Pull Workflow

1. **Load API Configuration**
   ```python
   from api_config import get_api_key
   from tools.unified_fetcher import UnifiedDataFetcher
   fetcher = UnifiedDataFetcher()
   ```

2. **Fetch Extension Data**
   ```python
   df = fetcher.get_series("FRED:INDPRO", start_year=2011, end_year=2025)
   ```

3. **Record Provenance**
   - Log fetch timestamp
   - Record data vintage
   - Store raw response in cache

4. **Apply Transformations**
   - Use same methodology as original
   - Document any deviations

5. **Splice with Baseline**
   - Apply documented splice method
   - Run transition analysis

### API Commands

```
/anu-extension generate-script [series_id]
```
Generate an extension script for a series. Outputs:
- `extend_S###.py` with complete configuration
- All subsources identified
- API endpoints configured
- Transformation chain defined

```
/anu-extension fetch-live [series_id]
```
Execute live API pull for a series. Outputs:
- Fresh data from configured APIs
- Updated cache files
- Fetch provenance log

```
/anu-extension validate-api [series_id]
```
Validate API configuration for a series. Checks:
- API keys available in project config (`api_keys.env`)
- Endpoints accessible
- Data format matches expected
- Year coverage is complete

```
/anu-extension run-script [series_id]
```
Execute the extension script for a series. Outputs:
- Reconstructed series from subsources
- Extended data with live API data
- Updated EPR file
- Transition analysis results

### Subsource Types

| Type | API | Source Location |
|------|-----|-----------------|
| `historical` | None | `Inputs/[ChoppedSource]/ch##/*.csv` |
| `original` | None | `data/raw-data/parsed/S###_parsed.csv` |
| `fred` | FRED:SERIES_ID | FRED API |
| `bea_nipa` | BEA:NIPA:TABLE | BEA API |
| `bea_fixed_assets` | BEA:FixedAssets:TABLE | BEA API |
| `bea_gdp_industry` | BEA:GDPbyIndustry:TABLE | BEA API |
| `calculated` | None | Derived from other series |
| `component` | None | Level-data input of a ratio/rate (CS columns) |

### Concurrent Series (CS) and Extensions

CS component columns (e.g., `CS026-N`, `CS026-D`) represent the level-data inputs of ratio/rate series. Important extension rules:

- **CS columns are NOT independently extended.** When extending a ratio series, extend the **ratio itself** (producing `S###-EXT` and `S###-F` columns), not the individual CS numerator/denominator components.
- CS components inherit their time range from the Tier 2 source tables. If a Tier 2 table is extended, the CS column will naturally pick up the extended data on the next P## processing run.
- CS columns have `is_component: true` in `SUBSOURCE_METADATA.json` and are excluded from standard extension views. They appear only in the "Show Components" view mode.
- When documenting extension methodology in EPRs, note that the extended ratio may diverge from the ratio of independently extended components due to vintage differences or methodology changes in the numerator/denominator.

### Integration with Series Registry

The `series_registry.json` maps project series IDs to API sources:

```json
{
  "S001": {
    "name": "Industrial Production Index",
    "source": "FRED",
    "series_id": "INDPRO",
    "transform": "annual_average"
  }
}
```

---

## Error Codes

| Code | Description | Resolution |
|------|-------------|------------|
| `EXT_NO_DPR` | No DPR exists for series | Create DPR first using anu-ingestion |
| `EXT_NO_KB` | Knowledge Base extractions missing | Run PDF extraction on required documents |
| `EXT_METHODOLOGY_MISMATCH` | Cannot match methodology | Document difference, seek review |
| `EXT_TRANSITION_FAILED` | Transition analysis failed | Investigate data quality, methodology |
| `EXT_VALIDATION_FAILED` | Validation tests failed | Review extension, fix issues |
| `EXT_UNCERTAINTY` | Methodology unclear | Stop, do not guess, seek clarification |

---

## Templates

Available in `templates/`:

| Template | Purpose |
|----------|---------|
| `EPR_TEMPLATE.md` | Extension Provenance Record |
| `ADR_TEMPLATE.md` | Divergence ADR (Analytical Divergence Record) |
| `TRANSITION_ANALYSIS_TEMPLATE.md` | Transition analysis report |
| `METHODOLOGY_COMPARISON_TEMPLATE.md` | Old vs new methodology |
| `EXTENSION_CERTIFICATION_TEMPLATE.md` | Final certification |
| `EXTENSION_SCRIPT_TEMPLATE.py.tmpl` | Per-series extension script template (`.tmpl` because the `${VAR}` placeholders are not valid Python until substituted) |

---

## Reference Implementation

Use the project's own reference chapter (typically the first fully completed chapter) for reference. Key artifacts:
- `Technical/docs/series/S###_EPR.md` - EPR files
- `Technical/ANU_REPLICATOR/scripts/processing/P##_*.py` - Extension logic in processing scripts
- `series_registry.json` extension config per series

---

## v2.0 Changes: Replicator Integration

Extension logic is **implemented inside Anu Replicator P## processing scripts** (the design adopted in v11.0 and unchanged since). This skill defines the *methodology* for faithful extension; the Replicator implements it in code.

Key changes:
- Extension config now lives in `series_registry.json` under each series' `extension` field
- Per-series extension scripts replaced by P## processing scripts
- Prerequisites updated: requires Anu Ingestion v3.0 and Anu Research v1.0
- EPRs reference research.json entries for methodology comparison
- Uses dash notation for series IDs (S001-EXT, not S001_EXT)
- **Dual extension columns**: Every extended series produces two columns in chopped CSVs. The **`role` field — not the ID suffix — is the machine-readable extension signal**, so a project may use any ID convention as long as the roles are set:
  - `S###-EXT` (role: `extension_raw`) — raw API data in native units from the splice year onward
  - `S###-F` (role: `extension_reindexed`) — API data re-indexed to match the previous subsource at the splice point
  - Re-indexing formula: `S###-F[t] = prev_subsource[splice_year] * (API[t] / API[splice_year])`
  - Projects using lettered or lowercase extension columns (`-A`…`-D`, `-ext`) MUST still stamp `role: extension_raw` / `role: extension_reindexed` on the extension subseries, so the binary invariant stays detectable without relying on the suffix
- **Automatic subsource registration**: A project-specific generator script reads `series_registry.json` extension blocks and auto-generates `SUBSOURCE_METADATA.json` entries with `is_extension: true` for both `-EXT` and `-F` columns

## Visualization Requirements

Extension data MUST be visible in the Shiny/Plotly visualization app:

1. **Separate Trace**: Every extension subsource (where `is_extension == true`) must appear as its own chart trace, not silently merged into the final composite series.
2. **Distinct Labeling**: Extension traces must have descriptive labels showing the API source and time range (e.g., "FRED INDPRO Extension [2011–2025]").
3. **Extension View Mode**: The app's "Final Extension" view mode must filter to only extension subsources. If no extension subsources have `is_extension == true`, the view should display an informational message rather than silently showing all data.
4. **All Sources View**: The "All Sources" view must include extension traces alongside original subsources so users can see the complete construction.
5. **Splice Point Visibility**: Where an extension splices with original data, the overlap or transition should be visually apparent (both traces visible in the overlap period).

6. **Chart-Readiness**: Extension subsources must have entries in the project's `SUBSOURCE_METADATA.json` and corresponding columns in chopped CSVs so the visualization app's data resolution path can find and display them.
7. **Column Map Coverage**: When extension data is part of an extended chapter CSV, the corresponding `figure_column_map.json` entry must include the extension column names.
8. **Source URL Links**: Every extension subsource entry in `SUBSOURCE_METADATA.json` MUST include a `source_url` field linking to the public data source page (e.g., `https://fred.stlouisfed.org/series/INDPRO`). The visualization app renders these as clickable links so users can verify data at the source.

These requirements are validated by the Anu Review D10b quality checklist item Q5 (Extension data visible), D10c chart-readiness checks, and Q7 (Trace labels descriptive).

---

## Integration with Anu Framework

| Skill | Relationship | Artifact flow |
|-------|-------------|---------------|
| **Anu Ingestion** (Stage 3) | Upstream — the registry and DPRs must exist | `series_registry.json`, `S###_DPR.md` → extension prerequisites |
| **Anu Research** (Stage 1) | Upstream — the research JSON provides methodology context | `S###_research.json` → EPR methodology comparison |
| **Anu Replicator** (Stage 5) | Implementer — P## scripts implement the extension logic defined here | registry `extension` config → P## execution |
| **Anu Chopped** (Stage 6a) | Consumer — extended series are written to Chopped format | `S###-EXT`, `S###-F` columns in chopped CSVs |
| **Anu Extenbook** (Stage 6b) | Consumer — extension columns are visible in the workbook | extension data → Extenbook sheets |
| **Anu Visualize** (Stage 7) | Consumer — extension traces appear as separate chart traces | Visualization Requirements enforced (D10b Q5, D10c, Q7) |
| **Anu Review** | Scorer — D6 EPR Completeness; D10b Q5 extension visibility; D13 divergence tracking | `S###_EPR.md`, `DIVERGENCE_REGISTER.json` → review scores |
| **Anu Build** | Orchestrator — Extension is Stage 4 | stage gate checked before Stage 5 |

---

## Documentation Cascade Writes

| Cascade file | Trigger | Content written |
|-------------|---------|-----------------|
| `STEP_LOG.jsonl` | Every action (plan, extend, certify, log-divergence, …) | `{action, series_id, timestamp, status, faithfulness_score, certification}` |
| `NARRATIVE.md` | Every action | Human-readable summary of extension decisions, splice rationale, and methodology comparison |
| `ANU_LEDGER.json` | Stage 4 completion for a series or cohort | Patch: `extension_coverage` updated; EPR counts refreshed; divergence tally updated |

Must also update on completion: the `series_registry.json` extension config, if the methodology changed; then regenerate the Ledger (`/anu-ledger generate`).

---

## Acceptance Gates

An extension is accepted when all of the following hold. Every threshold below is restated from the workflow sections above — this table is the checklist, not a new standard.

| Gate | Criterion | Source |
|------|-----------|--------|
| Prerequisites | DPR exists, KB extractions exist, registry entry exists | Step 1 |
| Source match | Extension source is the same series from the same agency as the original, or a documented proxy with a Concept Match Justification in the EPR | Core Philosophy 3; EPR spec |
| Connection ratio | `Extension(overlap_start) / Original(overlap_start)` in 0.95–1.05 | Step 8 |
| Growth-rate continuity | Growth difference at the transition < 5% | Step 8 |
| Trend alignment | Overlap-period correlation > 0.95 | Step 8 |
| Level difference | Percent difference at the transition point < 3% | Step 8 |
| Transition classification | SEAMLESS or ACCEPTABLE (documented). PROBLEMATIC requires review; FAILED blocks the extension | Step 8 |
| Faithfulness score | >= 90 for CERTIFIED, >= 75 for CERTIFIED WITH NOTES; < 75 is NOT CERTIFIED | Step 10 |
| Documentation completeness | All EPR sections filled, all quotes present, all transformations logged | Step 9 |
| EPR present | Every series with `extension` != `null` has an EPR before `anu-publish` ships; `anu-ledger` raises `missing_epr` otherwise | Outputs section |
| Registry sync | Canonical registry and the Replicator mirror are identical at end of session | Outputs section |
| Extension visibility | `-EXT` and `-F` columns exist in the chopped CSV and appear as separate, labelled traces with `source_url` | Visualization Requirements; `anu-review` D10b Q5 / D10c |
| Binary state truthful | The registry's `extension` block agrees with the field signals — `extension` non-null, `year_range_extension` populated, or any `extension_*` subseries role. A signal with `extension: null` is a FAIL | Binary State |
| External-study disambiguation | Any `external_study` series with a non-null `extension` sets `extension.performed_by` to `source_study` or `this_project` | Binary State |
| Divergence register present | `DIVERGENCE_REGISTER.json` exists once any series is extended — an empty `{"divergences": []}` is valid — and every significant (>5% impact) divergence is entered as an ADR | Outputs; Step 5.5 |
| Vintage pinned | Every live-API loader has a `config/VINTAGE_MANIFEST.json` entry; an unpinned fetch warns loudly and is marked non-reproducible | Vintage Pinning |
| Splice continuity | No unexplained level break at the splice year: `\|Δ across splice\| <= max(3σ of trailing 5 within-source-period YoY changes, 5%)`, or the break is documented as a divergence | Splice-Continuity Validation |

Divergences do **not** block acceptance: a logged divergence proceeds as CERTIFIED WITH NOTES (Step 5.5).

---

## Anti-Patterns

| # | DO NOT | Consequence |
|---|--------|-------------|
| 1 | Guess when the original methodology is unclear | Violates Principle 10 (FAIL ON UNCERTAINTY); produces an unverifiable series. Stop and seek clarification (`EXT_UNCERTAINTY`) |
| 2 | Manufacture annual values from a paper's summary statistics, or use `np.random` | Violates Principle 11; fabricated data. Mark the series `data_unavailable` instead |
| 3 | Substitute a different concept as a proxy without a Concept Match Justification | The extension silently measures something other than the original series |
| 4 | Read source PDFs directly instead of the Knowledge Base extractions | Breaks the KB-as-ground-truth rule; quotes become unverifiable |
| 5 | Route API data through an internal database, proprietary tool, or non-public path | Breaks external replicability (Core Philosophy 5); no other researcher can reproduce the fetch |
| 6 | Hardcode an API key anywhere | Secret leak; keys belong in `api_keys.env`, loaded via `api_config.py` |
| 7 | Extend the numerator and denominator CS columns of a ratio independently | The extended ratio no longer equals the ratio the original methodology defines |
| 8 | Update the canonical registry without syncing the Replicator mirror | The two copies diverge and the Replicator silently processes stale extension config |
| 9 | Merge extension values into the composite series without emitting separate `-EXT` and `-F` columns | The extension becomes invisible in the app and in the Extenbook; D10b Q5 fails |
| 10 | Treat a discovered divergence as a blocker and abandon the extension | Divergences are logged (ADR-###), not fatal — the extension proceeds with notes |
| 11 | Ship an extended series without its EPR | `anu-ledger` raises `missing_epr` and `anu-publish` is gated |
| 12 | Detect the extended state from subseries ID suffixes rather than registry fields | Case-sensitive suffix matching silently misses projects that use other naming conventions; the invariant is defeated exactly where it was needed |
| 13 | Leave `DIVERGENCE_REGISTER.json` absent because no divergence crossed the threshold | `anu-review` D13 has no input and reports nothing rather than reporting "clean"; instantiate the file with an empty array |
| 14 | Ship a live-API extension without a vintage pin | The fetch drifts on the next agency revision and the extension stops being reproducible; register the pin or mark the fetch non-reproducible in the open |
| 15 | Hardcode a shared data repository's internal path instead of consuming a checkout | Bypasses the checkout's provenance manifest and drift detection; consume through the checkout contract |

---

## Data Repository Integration

Extension pulls live data from a canonical source. Where that source is held by a shared, versioned data repository rather than fetched project-locally, two cases apply:

**Case A — the repository has a live collector for the source.** Re-run the collector to refresh the canonical copy, refresh the project's `Inputs/<Repository>/[SOURCE]/` checkout, then run the extension. The EPR records the repository source identifier and the new inventory-snapshot timestamp alongside the usual API provenance fields.

**Case B — the repository's copy of that source is static, with no live collector.** The series cannot be extended through the repository until a collector is added or restored. Either propose the collector, or document the extension limitation in the EPR and leave the series unextended — an unextendable series is `book_period_validated`, never a silently stale one.

If a repository later exposes a direct API, Case A becomes a direct call and the EPR field structure is unchanged. Projects with no shared repository fetch from the public agency API directly, under the Core Philosophy 5 replicability rule; either way, **never route API data through an internal, proprietary, or non-public intermediary.**

---

## Anu Framework Context

- **Pipeline Stage**: 4 (EXTENSION)
- **Upstream**: Stage 3 Ingestion
- **Downstream**: Stage 5 Replication
- **Adequacy Relevance**: L3 (Data Availability) — extension requires the API/data sources that Layer 3 verified
- **Key Handoff**: Creates EPRs consumed by Extenbook and Review; updates the `series_registry.json` extension config; creates the `DIVERGENCE_REGISTER.json` entries consumed by Review D13

## Documentation Contract

| Aspect | Detail |
|--------|--------|
| **Creates** | `S###_EPR.md`, `EXTENSION_LOG.json`, `DIVERGENCE_REGISTER.json` (always, once anything is extended) |
| **Expects** | `S###_DPR.md` (from anu-ingestion), `series_registry.json` with extension config, `S###_research.json` |
| **Must Update on Completion** | Update `series_registry.json` extension config if methodology changed. Regenerate Ledger (`/anu-ledger generate`) |

**Note**: The canonical source for all series metadata is `series_registry.json`. Extension config, subsource mapping, and splice methodology all live in the registry.

---

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-01-28 | Initial Anu Extension Standard |
| 1.1 | 2026-02-03 | API Data Integration: live pulls, per-series scripts, year-source attribution |
| 2.0 | 2026-03-07 | Replicator integration, registry-driven config, Research prerequisite, dash notation |
| 2.1 | 2026-03-08 | Removed legacy paths (old Knowledge Base layout, DEFINITIVE_SERIES_CATALOG.json, per-series extension scripts); updated KB paths to `knowledge_base/`; fixed "Anu Standard" references to "Anu Ingestion" |
| 2.2 | 2026-03-12 | Added Visualization Requirements section: extension subsources must appear as separate chart traces; cross-referenced with Anu Review D10b Q5 and Anu Visualize quality checklist |
| 2.3 | 2026-03-12 | Added chart-readiness and column map coverage to visualization requirements; cross-referenced with Anu Review D10c |
| 2.4 | 2026-03-15 | Added dual extension column convention (S###-EXT raw + S###-F re-indexed), re-indexing formula, automatic subsource registration via generate_shiny_subsources.py, updated Year-Source Attribution table |
| 3.0 | 2026-03-15 | Generalized: replaced project-specific hardcoding with placeholders; added generic Year-Source template; renamed shaikh_original to original; labeled the reference-implementation examples |
| 3.1 | 2026-03-15 | Added Concurrent Series (CS) extension rules: CS columns are NOT independently extended; component subsource type; CS/extension interaction documented |
| 3.2 | 2026-03-16 | External replicability: removed data-repository references; API data cached in Inputs/API/FRED/; added source_url requirement for subsource metadata; added API Data Cache Location section |
| 3.3 | 2026-04-07 | Version bump for Anu Framework v11.0 alignment (format unchanged) |
| 3.4 | 2026-05-13 | Outputs section tightened to enumerate five concrete artifacts (EPR, EXTENSION_LOG.json, registry block, extended subseries, Divergence Register) |
| 3.5 | 2026-05-15 | Integrated with the central `DIVERGENCE_REGISTER.json` (via `_shared/divergences.py`) so extension-time divergences are visible to `anu-review` D13 alongside ingestion and manual-adjustment divergences. The `batch-create-epr` idea was considered and rejected: EPRs are content-heavy documents (each documents a methodology choice, splice rationale, and concept-match justification) that benefit from per-series authoring; batch templating would produce uniform-looking shells that hide the methodology decisions. |
| 4.0 | 2026-05-16 | Rewritten to the framework common template: machine-listed input and output, Acceptance Gates, Documentation Cascade Writes, Anti-Patterns table; pipeline stage renumbered to Stage 4. All substantive content preserved, including the 10-step workflow, API integration, visualization requirements, divergence tracking and the certification system. |
| 4.1 | 2026-07-02 | Added **Vintage Pinning**, with the hard-won realtime-date semantics — a pin is a per-`(series, id)` shipped retrieval date, not a campaign date, and the realtime end date also gates which observation months exist — and **Splice-Continuity Validation**, the machine-enforced companion to Step 8's transition analysis. Both additive. |
| 4.2 | 2026-09-05 | **Binary-state remediation.** (1) The extended state is now detected from **registry fields** — `extension` non-null, `year_range_extension` populated, or any subseries `role` beginning `extension_` — and **never** from subseries ID name suffixes, closing the case-sensitive `-EXT`/`-COMBINED` escape that let a dozen-plus genuinely-extended live-API series pass while carrying `extension: null`. (2) Added the **external-study exemption**: an `xs_class: external_study` series may carry a non-null `extension` describing the *source study's* own extension, marked `extension.performed_by: "source_study"` versus `"this_project"`, resolving the `study_complete`-requires-EPR versus binary-invariant self-contradiction. (3) `DIVERGENCE_REGISTER.json` is now **unconditionally required once any series is extended**, with an empty `{"divergences": []}` as a valid state, reconciling the unconditional-output-versus-conditional-gate ambiguity that let D13's input silently not exist. Also added: `role` (not ID suffix) named as the machine-readable extension signal, `ADR_TEMPLATE.md` in the template table, a Documentation Cascade Writes table, a Data Repository Integration section, five acceptance gates and four anti-patterns covering binary state, the register, vintage pins and splice continuity. |

---

## Canonical References

- [`ANU_FRAMEWORK_GLOSSARY.md`](../../docs/ANU_FRAMEWORK_GLOSSARY.md) — shared vocabulary for all framework terms.
- [`SERIES_REGISTRY_SCHEMA.md`](../../docs/SERIES_REGISTRY_SCHEMA.md) — the formal `series_registry.json` schema, including the Extension Binary Invariant.
- [`DATA_PROVENANCE_STANDARDS.md`](../../docs/DATA_PROVENANCE_STANDARDS.md) — DPR / EPR / FPR / VPR record specs.

---

*Part of the Anu Framework v12.3 — Maximum Faithfulness Data Extension*
