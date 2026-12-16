---
name: anu-extenbook
version: "4.0"
description: "Human-readable Excel workbook format with 4 sheets (Data, Provenance, Research, Construction). Registry-driven with correct year formatting, reindex markers, and color coding. Each workbook is a complete, self-contained visualization of a single series' data construction. Stage 6b of the Anu Framework pipeline; writes STEP_LOG, NARRATIVE, and LEDGER patches on every action."
when-to-use: "User needs to create or audit 4-sheet Excel workbooks with Data, Provenance, Research, and Construction sheets for a data series."
search-hints: "extenbook excel workbook sheets data provenance research construction series visualization"
argument-hint: "[action] [series_id]"
allowed-tools: Read, Write, Grep, Glob, Bash
requires: anu-ingestion, anu-research
part-of: Anu Framework v12.3
---

### Execution and evidence requirements

This edition is Anu Framework 12.3. Resolve versions from docs/SKILL_VERSION_MATRIX.md and docs/ANU_FRAMEWORK_OVERVIEW.md, and implementation from the shipped schema and executables. Historical version entries describe their original releases.

Retain actual model identity, non-authorship, original-source reading, rendered-page review and exact-byte evidence. Missing independent evidence remains UNVERIFIED; repeated author checks do not establish independence. No score alone establishes certification. STEP_LOG changes use anu-build/lib/cascade.py::append_step_log; never bypass its lock or pre-hash check.

Inputs are read-only originals. Missing values, unavailable sources and unsupported layouts stay explicit. Never synthesize observations or substitute proxies silently. Units, source/version hashes, transformations and per-subseries labels must trace through the registry to every output. Preserve failed attempts and prior artifacts. Changes to validated bytes require renewed evidence.

Local preparation does not authorize email, upload, push, deploy or external deposit. Explicit owner instruction is required for each outbound scope. Record preparation separately from dispatch. Public exports require a reviewed inventory and applicable rights, exclude unpublished series and arms, and distinguish code licensing from data/source rights.

An Extenbook keeps four required sheets in the same file and may add a fifth sheet for Validation. In writer examples, row 0 means the first row in Excel. Check the project’s actual workbook writer before changing filenames.

# Anu Extenbook v4.0

## Overview

| Property | Value |
|----------|-------|
| Skill Name | Anu Extenbook |
| Version | 4.0 |
| Part Of | Anu Framework v12.3 |
| Created | 2026-01-30 |
| Updated | 2026-03-07 |
| Purpose | Generate series-level Excel workbooks showing complete data construction |

---

## Stage Position

**Stage 6b — OUTPUT** (human-readable workbook format; `anu-chopped` is Stage 6a, the machine-readable format).

Upstream is Stage 5 (Replication), which writes the workbook, together with Stage 1 (Research) and Stage 3 (Ingestion), which supply its content. Run Anu Review when the workbook is ready. Dimension D9 scores its structure and formatting.

---

## Purpose

Generate **series-level Excel workbooks** that expose every subcomponent, transformation, and provenance detail of a data series. Each workbook is a complete, self-contained visualization of data construction.

### Key Differentiators

| Aspect | Previous Extenbooks | Anu Extenbooks |
|--------|---------------------|----------------|
| Unit | Chapter or Figure | **Series** |
| Data Content | Limited or none | **All subcomponents visible** |
| Transformations | Described in text | **Visible as columns** |
| Splice Points | Documented | **Visible in data rows** |
| Provenance | Separate files | **Integrated Sheet 2** |

---

## When to Use

Use the Anu Extenbook skill when:

- After completing DPR/EPR for a series
- During chapter review to visualize all subcomponents
- For quality assurance and validation of extended data
- To provide reviewers with transparent data construction
- Complementing Anu Visualize Standard with spreadsheet visualization

---

## Prerequisites

Before generating an Anu Extenbook:

1. **DPR Exists**: Data Provenance Record for the series (`S###_DPR.md`)
2. **EPR Exists** (if extended): Extension Provenance Record (`S###_EPR.md`)
3. **Subsource Data**: Absorbed data available
4. **Series Registry**: Entry in `series_registry.json`

---

## Inputs

Everything the Extenbook writer reads. All paths are relative to the project's `Technical/` root unless stated otherwise.

| Input | Path / pattern | Required |
|-------|----------------|----------|
| Series registry | `series_registry.json` (subseries, `color`, construction array, units/period/name) | Yes — canonical source for the Provenance and Construction sheets |
| Research JSON | `research/S###_research.json` | Yes — populates the Research sheet |
| DPR | `docs/series/S###_DPR.md` | Yes (prerequisite 1) |
| EPR | `docs/series/S###_EPR.md` | Only for extended series (prerequisite 2) |
| Subsource data | Absorbed / parsed subsource values for the series | Yes (prerequisite 3) |
| Chopped source CSV | `Inputs/[ChoppedSource]/ch##/` | Yes — the Data sheet mirrors it, and Workflow Step 4 validates against it |

---

## Outputs

| Output | Location | Format |
|--------|----------|--------|
| Extenbook workbook | `Technical/ANU_REPLICATOR/data/final-data/extenbooks/` | Data, Provenance, Research and Construction, with optional Validation |

Write one workbook per series. The examples use S###_extenbook.xlsx. If a project already uses a different filename, check the writer and update its downstream links together before renaming it.

---

## Commands

This skill ships **no executable**. It is a format standard: the workbook itself is written by the Replicator's `extenbook_writer.py` during P## processing. The commands below are agent-invoked — the agent performs them by reading this SKILL.md and driving the project's own Replicator.

| Command | Description |
|---------|-------------|
| `/anu-extenbook generate [series_id]` | Generate the Extenbook for a single series |
| `/anu-extenbook generate-all [chapter]` | Generate Extenbooks for every series in a chapter |
| `/anu-extenbook validate [series_id]` | Validate an existing Extenbook against the registry and the DPR |
| `/anu-extenbook regenerate [series_id]` | Regenerate from the project's Replicator: `python replicate.py --series S###` |

Each maps onto the four Workflow steps below:

| Action | What it does |
|--------|--------------|
| Verify prerequisites | Workflow Step 1 — confirm DPR/EPR, the research JSON, and the registry entry exist |
| Generate | Workflow Step 2 — regenerate via the project's Replicator: change into `Technical/ANU_REPLICATOR/` and run `python replicate.py --series S###` |
| Review output | Workflow Step 3 — open the workbook and check subsource columns, splice highlighting, and the Provenance sheet |
| Validate against original | Workflow Step 4 — compare against the Chopped source CSV |

The only other command this skill names is the absorption re-run in Troubleshooting (`python scripts/utils/absorb.py --chapter ##`), which also belongs to the project's Replicator package, not to this skill.

---

## Workflow

### Step 1: Verify Prerequisites

- Check `Technical/docs/series/S###_DPR.md` exists
- Check `Technical/docs/series/S###_EPR.md` exists (for extendable series)
- Verify series entry in `series_registry.json`

### Step 2: Generate Extenbook

Extenbooks are auto-generated by P## processing scripts via `extenbook_writer.py`. They can also be regenerated via:

```bash
cd Technical/ANU_REPLICATOR
python replicate.py --series S###
```

### Step 3: Review Output

Open generated file: `data/final-data/extenbooks/S###_extenbook.xlsx`

Verify:
- All subsources appear as separate columns
- Splice points highlighted
- Final series matches known values
- Provenance sheet is complete

### Step 4: Validate Against Original

Compare with Chopped CSV source in `Inputs/[ChoppedSource]/ch##/`

---

## Workbook Structure

### Sheet 1: Data

**Purpose**: Show all subcomponents and transformations laid out plain.

**Structure**:

| Row | Content |
|-----|---------|
| 0 | Metadata (column-specific source citations) |
| 1 | Headers (subsource IDs and descriptions) |
| 2+ | Data (year-indexed values) |

**Columns**:

| Column | Content | Color |
|--------|---------|-------|
| A | Year | White |
| B-N | Subsources (S###A, S###B, etc.) | Light Yellow (original) / Light Blue (extension) |
| O+ | Transformations (Rebased, Spliced) | Light Orange |
| Last | FINAL (extended series) | Light Green |

**Visual Indicators**:
- Splice years: Yellow row background
- Empty cells (NaN): Light gray
- Active ranges: Column-specific coloring

### Sheet 2: Provenance

**Purpose**: Complete DPR/EPR documentation in structured format.

**Sections**:

| Rows | Section | Content |
|------|---------|---------|
| 1-3 | Series Overview | ID, Title, Chapter, Figures, Period, Status |
| 5-12 | Theoretical Context | Author quotes, relevance |
| 14-25 | Subsources | Table with ID, Source, Period, API, Quality |
| 27-40 | Transformation Chain | Step, Operation, Formula, Input, Output |
| 42-55 | Extension Details | Sources, Splice Method, Transition Metrics |
| 57-65 | Validation | Range checks, correlations, test results |
| 67-75 | Certification | Faithfulness score, status, notes |
| 77-85 | Divergences | ADR entries affecting this series |
| 87-95 | References | DPR, EPR, data file locations |

### Sheet 3: Research

**Purpose**: One row per research entry from `S###_research.json`.

Columns: `entry_id`, `type`, `source_location`, `quote`, `subseries_affected`.

### Sheet 4: Construction

**Purpose**: Step-by-step construction, derived from the registry.

Columns: step number, operation, inputs, outputs — read from the `construction` array in `series_registry.json`.

---

## File Naming Convention

```
S###_extenbook.xlsx
```

Examples:
- `S001_extenbook.xlsx` - US Industrial Production Index
- `S013_extenbook.xlsx` - US Corporate Rate of Profit
- `S047_extenbook.xlsx` - Market Prices vs Direct Prices

---

## Output Location

Extenbooks are written to a flat directory inside the Replicator's final data output:

```
Technical/ANU_REPLICATOR/data/final-data/extenbooks/
├── S001_extenbook.xlsx
├── S002_extenbook.xlsx
├── S034_extenbook.xlsx
└── ...
```

---

## Color Coding Standard

| Element | Hex Color | Usage |
|---------|-----------|-------|
| Header Row | #4472C4 | Column headers (Row 1) |
| Metadata Row | #D9E2F3 | Row 0 metadata |
| Subsource Original | #FFF2CC | Author's original subsources |
| Subsource Extension | #E6F2FF | API extension data |
| Transformation | #FCE4D6 | Intermediate calculations |
| Final Series | #E6FFE6 | Final spliced series |
| Splice Row | #FFFF00 | Splice point highlight |
| NaN/Empty | #F2F2F2 | Inactive ranges |

---

## Integration with Anu Framework

| Component | Relationship |
|-----------|-------------|
| Anu Standard | Extenbook visualizes DPR documentation |
| Anu Extension Standard | Extenbook visualizes EPR methodology |
| Anu Review | Extenbook aids quality review |
| Anu Visualize Standard | Complements interactive visualization |

---

## Validation Checklist

For each generated Anu Extenbook:

- [ ] All subsources visible as separate columns
- [ ] Splice points clearly marked with yellow highlighting
- [ ] Final series matches known values from DPR/EPR
- [ ] Provenance sheet contains complete DPR/EPR information
- [ ] Color coding applied correctly per standard
- [ ] Links to source files accurate in references section
- [ ] Comparison with Chopped original validates accuracy

---

## Troubleshooting

### Missing Subsource Data

```
Error: Subsource S###A not found in absorbed database
```

**Solution**: Run absorption script for the chapter:
```bash
cd Technical/ANU_REPLICATOR
python scripts/utils/absorb.py --chapter ##
```

### DPR/EPR Not Found

```
Error: DPR file not found for S###
```

**Solution**: Create DPR first using Anu Ingestion skill.

### Splice Point Mismatch

If splice point values don't match between subsources:

1. Check transition analysis in EPR
2. Verify splice year is correct
3. Review rebasing methodology

---

## v2.0 Changes: 4-Sheet Structure

### Sheet Structure (v2.0)

| Sheet | Content | Source |
|-------|---------|--------|
| **Data** | Year column + all subseries columns with values | Chopped CSV data + registry metadata |
| **Provenance** | Source, period, units, transforms per subseries | `series_registry.json` fields |
| **Research** | One row per research entry: entry_id, type, location, quote, subseries | `S###_research.json` |
| **Construction** | Step-by-step construction from registry: step number, operation, inputs, outputs | `series_registry.json` construction array |

### Year Formatting Fix

Years MUST be formatted as integers (2013), not as decimals (2,013.00). The Extenbook writer enforces integer formatting on the Year column.

### Column Header Notation

For reindexed subseries, headers display: `S001-B [R:1958]` meaning "reindexed to 1958=100". Non-reindexed headers are plain: `S001-A`.

### Color Coding

Cell background colors match the `color` field from `series_registry.json` for each subseries. This ensures visual consistency between Extenbook and the Dash app.

### Registry-Driven Generation

The Extenbook writer (`lib/formats/extenbook_writer.py` in the Replicator) reads `series_registry.json` and `S###_research.json` to auto-generate all four sheets. No manual formatting required.

---

## Templates

Templates location: `skills/anu-extenbook/templates/`

- `EXTENBOOK_DATA_TEMPLATE.md` - Sheet 1 structure guide
- `EXTENBOOK_PROVENANCE_TEMPLATE.md` - Sheet 2 structure guide

---

## Integration with Anu Framework

| Skill | Relationship | Artifact flow |
|-------|-------------|---------------|
| **Anu Research** (Stage 1) | Upstream — the research JSON populates the Research sheet | `S###_research.json` → Sheet 3 rows |
| **Anu Ingestion** (Stage 3) | Upstream — the registry provides all metadata for the Provenance and Construction sheets | `series_registry.json` → Sheets 2 and 4 |
| **Anu Replicator** (Stage 5) | Upstream — P## scripts generate Extenbooks via `extenbook_writer.py` | processed data + registry → Excel workbook |
| **Anu Chopped** (Stage 6a) | Peer — the Data sheet mirrors Chopped structure with Excel formatting | Chopped column layout → Sheet 1 |
| **Anu Review** (floating audit) | Downstream — the D9 Extenbook Quality dimension scores sheet structure and formatting | Extenbook → review score |
| **Anu Visualize** | Peer — complements interactive visualization with a spreadsheet presentation of the same data | same data, different presentation |
| **Anu Build** | Orchestrator — Extenbook is Stage 6b | stage gate checked; `PIPELINE_STATE.json` updated |

---

## Documentation Cascade Writes

| Cascade file | Trigger | Content written |
|-------------|---------|-----------------|
| `STEP_LOG.jsonl` | Every generate or validate action | `{action, series_id, timestamp, status, sheets_written}` |
| `NARRATIVE.md` | Every generate action | Human-readable summary of which Extenbooks were generated and their validation status |
| `ANU_LEDGER.json` | Batch generation completion | Patch: `extenbook_coverage` updated for the processed series |

---

## Acceptance Gates

A generated Extenbook is accepted when:

- [ ] All four prerequisites hold (DPR, EPR-if-extended, subsource data, registry entry)
- [ ] The workbook contains Data, Provenance, Research and Construction. Validation is the only optional sheet.
- [ ] The Research sheet has one row per entry in `S###_research.json`
- [ ] The Construction sheet accurately reflects the registry's `construction` array
- [ ] Every item in the Validation Checklist above passes
- [ ] The Year column is formatted as integers (`2013`, not `2,013.00`)
- [ ] Reindexed subseries headers carry the `[R:YYYY]` marker; non-reindexed headers are plain
- [ ] Cell background colors match the `color` field in `series_registry.json` and the Color Coding Standard above
- [ ] Workflow Step 4 comparison against the Chopped source CSV shows no value mismatch

There is no gate script; these are checked by the agent on generation and re-scored by `anu-review` dimension D9 (Extenbook Quality).

---

## Anti-Patterns

| # | DO NOT | Consequence |
|---|--------|-------------|
| 1 | Hand-edit a generated workbook to fix values or formatting | Generation is registry-driven; the next run silently overwrites the edit, and the workbook stops matching the registry |
| 2 | Fix a wrong value in the workbook instead of in `series_registry.json` | The registry is the canonical source; the Chopped CSV and the visualization app keep the wrong value |
| 3 | Generate an Extenbook before the DPR exists | The Provenance sheet has nothing to document; produces a shell that looks complete |
| 4 | Leave the Year column as decimals (`2,013.00`) | Years stop reading as years and break comparison against the Chopped source |
| 5 | Drop the `[R:YYYY]` marker from a reindexed subseries header | A reindexed column is indistinguishable from a raw one; readers mis-compare levels |
| 6 | Invent colors instead of using the registry `color` field and the Color Coding Standard | Breaks visual consistency between the Extenbook and the visualization app |
| 7 | Merge subsources into one column instead of showing each separately | Defeats the skill's whole purpose: every subcomponent must be visible |
| 8 | Build chapter-level Extenbooks instead of series-level ones | Violates the one-series-per-workbook design and destroys subsource visibility — the very thing the format exists to provide |
| 9 | Omit a required sheet or add an undeclared sheet | Keep the four required sheets in order. Only Validation may follow them. |
| 10 | Skip splice-point highlighting | The key QA signal for an extension transition is lost; a reviewer cannot see where two sources join |

---

## Data Repository Integration

When a subsource comes from a shared, versioned data repository rather than a project-local file, the Provenance sheet records two extra fields for that subsource: the repository's **source identifier** and the repository **version stamp at extraction time**.

Together they make a cell traceable: a reader can take the identifier and the version, go to the repository, and check the value against the hash-stamped canonical copy — years later, without re-running the pipeline. Recording the identifier without the version is not enough, because the canonical copy moves.

Subsources with no repository origin leave both fields blank; nothing else about the sheet changes.

---

## Anu Framework Context

- **Pipeline Stage**: 6b (OUTPUT — generation)
- **Upstream**: Stage 5 Replication, Stage 1 Research (research JSONs), Stage 3 Ingestion (DPRs)
- **Downstream**: Floating Review (D9 Extenbook Quality)
- **Adequacy Relevance**: L1 (Source Text) — Extenbook Research sheet draws from KB sources validated by L1
- **Key Handoff**: Standalone deliverable; reviewed by Anu Review D9

## Documentation Contract

| Aspect | Detail |
|--------|--------|
| **Creates** | `S###_extenbook.xlsx` (four required sheets and optional Validation) |
| **Expects** | `S###_DPR.md`, `S###_research.json`, `series_registry.json` |
| **Must Update on Completion** | No additional updates — Extenbooks are auto-generated outputs |

**Note**: The canonical source for all series metadata is `series_registry.json`. Extenbook generation reads from the registry.

---

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-01-30 | Initial release (2-sheet structure) |
| 2.0 | 2026-03-07 | 4-sheet structure (Research, Construction), year formatting fix, [R:YYYY] headers, registry-driven generation |
| 2.1 | 2026-03-08 | Removed legacy paths (DEFINITIVE_SERIES_CATALOG.json, create_anu_extenbooks.py, former workbook output directory); updated to Replicator output paths; fixed troubleshooting references |
| 3.0 | 2026-03-15 | Generalized: removed project-specific hardcoding (named absorbed/chopped source directories and named author quotes); replaced with generic terms |
| 3.2 | 2026-04-07 | Version bump for Anu Framework v6.0 compatibility (format unchanged) |
| 4.0 | 2026-09-05 | Rewritten to the framework common template. Sheets 3 (Research) and 4 (Construction) now have their own column specifications in Workbook Structure rather than only a mention in the v2.0 changes table. Added an agent-invoked command table (generate / generate-all / validate / regenerate) mapped onto the four workflow steps, a Documentation Cascade Writes table (STEP_LOG + NARRATIVE + LEDGER), a Data Repository Integration section (source identifier plus version stamp in the Provenance sheet), stage labels and artifact flows in the integration table, three further anti-patterns, and two further acceptance-gate items. Stage references renumbered to the 6b scheme, so the legacy-numbering caveat is gone. All substantive content preserved, including the color-coding standard, the `[R:YYYY]` header notation and the troubleshooting entries. |

---

## Canonical References

- [`ANU_FRAMEWORK_GLOSSARY.md`](../../docs/ANU_FRAMEWORK_GLOSSARY.md) — shared vocabulary for all framework terms.
- [`SERIES_REGISTRY_SCHEMA.md`](../../docs/SERIES_REGISTRY_SCHEMA.md) — the formal `series_registry.json` schema.

---

*Part of the Anu Framework v12.3 — Human-Readable Data Workbook*
