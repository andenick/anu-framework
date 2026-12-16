---
name: anu-review
version: "5.2"
description: Systematic audit tool for reviewing data chapter/module quality across the Anu Framework. 12 weighted dimensions (D1–D12, sum 100%) plus 2 gates (D13 Data Authenticity, D14 Outward-Facing Intelligibility, both carrying the mandatory partition-by-validation-class certification rule). Scores chapters, identifies gaps, generates action items.
when-to-use: User wants to audit data quality, review a chapter for completeness, or run the 14-dimension quality assessment
search-hints: review audit quality dimensions score completeness assessment data chapter D14 intelligibility validation class certification
argument-hint: "[chapter] or [action] [target]"
allowed-tools: Read, Write, Edit, Grep, Glob, Bash
requires: none
part-of: Anu Framework v12.3
---

### Execution and evidence requirements

This edition is Anu Framework 12.3. Resolve versions from docs/SKILL_VERSION_MATRIX.md and docs/ANU_FRAMEWORK_OVERVIEW.md, and implementation from the shipped schema and executables. Historical version entries describe their original releases.

Retain actual model identity, non-authorship, original-source reading, rendered-page review and exact-byte evidence. Missing independent evidence remains UNVERIFIED; repeated author checks do not establish independence. No score alone establishes certification. STEP_LOG changes use anu-build/lib/cascade.py::append_step_log; never bypass its lock or pre-hash check.

Inputs are read-only originals. Missing values, unavailable sources and unsupported layouts stay explicit. Never synthesize observations or substitute proxies silently. Units, source/version hashes, transformations and per-subseries labels must trace through the registry to every output. Preserve failed attempts and prior artifacts. Changes to validated bytes require renewed evidence.

Local preparation does not authorize email, upload, push, deploy or external deposit. Explicit owner instruction is required for each outbound scope. Record preparation separately from dispatch. Public exports require a reviewed inventory and applicable rights, exclude unpublished series and arms, and distinguish code licensing from data/source rights.

All certification surfaces, including EXEMPLARY, require source-reading receipt, evidenced D1–D12 and D13 PASS. Missing evidence yields UNVERIFIED; author self-check never substitutes for independent cold reading. D10 = 0.35a + 0.55b + 0.10c (100,100,0 gives 90). D14 terminology rules apply to the declared publication channel. Resolve D7/D8 paths through declared layouts. Legacy ungated examples are historical and cannot establish current certification.

# Anu Review v5.2: Integration Quality Audit Framework

A systematic audit tool for reviewing how well data chapters/modules are integrated into a data construction project. Part of the Anu Framework of tools.

---

## Stage Position

**Floating** — `anu-review` is not a numbered pipeline stage. It is invoked at any point in a build, and is meant to be run early and often. (Earlier framework revisions listed it as "Stage 6 (AUDIT)".)

- **Upstream**: All prior stages must be complete for a whole-project review; a single-chapter review audits whatever exists at the time.
- **Downstream**: None (terminal stage) — outputs inform the remediation cycle.
- **Adequacy Relevance**: The D0 gate validates that the setup-stage artifacts were produced; D1–D12 audit what was actually built.
- **Key Handoff**: Review reports, certification levels, and the gap analysis that drives remediation.

---

## Quick Reference

### Purpose

The Anu Review validates compliance with the current Anu Framework v12.3 skills, including:
- **Anu Ingestion** — data provenance, absorption, series decomposition, and the enforced status taxonomy
- **Anu Extension** — maximum-faithfulness data extension
- **Anu Visualize** — visualization application integration (R Shiny + Plotly / Plotly Dash)
- **Anu Publish / Anu Drive / Anu Archive** — the three external distribution channels audited by D14

Per-skill version numbers are deliberately not restated here; they drift between releases, and the version matrix is their single source of truth.

### When to Use This Skill

Apply the Anu Review when:
- Completing a chapter integration
- Auditing existing data construction work
- Comparing implementation quality across chapters
- Identifying gaps in documentation or code
- Preparing for project milestones or handoffs

---

## Inputs

Everything the review reads. Nothing here is written by this skill.

| Input | Source | Required |
|-------|--------|----------|
| `series_registry.json` | anu-ingestion | Yes — identifies the series, tiers and figures in scope |
| Knowledge Base extractions (`knowledge_base/`) | Project inputs | Yes — mandatory source-material reading before any dimension is scored |
| Artifacts of the stages under review | Stages 1–8 | Yes — research JSONs, decompositions, DPRs/EPRs/FPRs, L##/P##/V## scripts, chopped CSVs, extenbooks, viz catalogs, distribution bundles |
| `ANU_LEDGER.json` | anu-ledger | Optional — supplies the `coverage` percentages used for D12 |
| `PIPELINE_STATE.json` | anu-build | Optional — prior review score, for the score-delta comparison in Step 4 |
| The author's published figures and tables | Original source material | Yes — cross-checked by hand against the constructed data |

---

## Outputs

| Output | Rendered from | Description |
|--------|---------------|-------------|
| Review report | `templates/REVIEW_REPORT_TEMPLATE.md` | Dimension scores D1–D12, D13/D14 gate scores, Integration Score, certification level |
| Gap analysis | `templates/GAP_ANALYSIS_TEMPLATE.md` | Gaps sorted by priority, with HIGH / MEDIUM / LOW action items |
| Checklist | `templates/CHECKLIST_TEMPLATE.md` | Per-item pass/fail for every dimension checklist |
| `PIPELINE_STATE.json` → `anu_review` section | Project `Technical/` | Review score and certification level recorded on completion |

The report/gap/checklist artifacts are markdown; this skill does not write to `series_registry.json`, the Ledger, or any data file.

---

## Commands

```
/anu-review [chapter]           # Review single chapter (e.g., /anu-review 2)
/anu-review full [project]      # Review entire project
/anu-review compare [ch1] [ch2] # Compare two chapters
/anu-review gaps [chapter]      # Show only gaps
/anu-review score [chapter]     # Show only score
/anu-review checklist [chapter] # Show checklist with pass/fail
```

---

## Review Dimensions

The Anu Review evaluates **12 weighted dimensions** (D1–D12, summing to 100%) plus **2 gates** (D13, D14) that are scored 0–100 and reported alongside the weighted score but not folded into it.

### Weighted dimensions (D1–D12, sum = 100%)

| Dim | Weight | Description |
|-----|--------|-------------|
| D1 KB Completeness | 6% | Knowledge Base extraction quality and coverage |
| D2 Absorption Quality | 5% | Absorbed database coverage and accuracy |
| D3 Research Coverage | 8% | S###_research.json exists and is comprehensive for all series |
| D4 Decomposition Coverage | 9% | S###_DECOMPOSITION.md exists for all series |
| D5 DPR Completeness | 10% | Data Provenance Records quality |
| D6 EPR Completeness | 8% | Extension Provenance Records quality |
| D7 Chopped Validation | 9% | Anu Chopped CSV format compliance (dash notation, Row 1 metadata) |
| D8 Replicator Scripts | 12% | L## and P## scripts exist, run, produce correct output |
| D9 Extenbook Quality | 6% | 4-sheet structure, year formatting, registry-driven colors |
| D10 Viz Integration & Quality | 8% | Data artifacts + 10-point app quality checklist (charts render, no errors, metadata exposition, extension traces, validation passes) |
| D11 Test Coverage | 7% | Automated validation tests passing |
| D12 Documentation | 12% | DPRs, EPRs, decompositions, guides, README completeness |

### Gates (D13, D14 — scored 0–100, reported separately)

| Gate | Description |
|------|-------------|
| D13 Data Authenticity | No synthetic / placeholder / approximated / frozen data in any series |
| D14 Outward-Facing Intelligibility | Externally-distributed artifacts use public names, not internal jargon |

**D13 Data Authenticity Checklist**:
- [ ] No `np.random` calls in any L## or P## script
- [ ] No `"data_quality": "estimated_from_benchmarks"` in series_registry.json
- [ ] No `"status": "synthetic"` in series_registry.json
- [ ] Every CSV value traces to an identifiable source (KB extraction, API, published table)
- [ ] EPRs with faithfulness < 50% are flagged for data acquisition (v5.2: a flagged EPR fails this item whatever its document completeness; the EPR **Certification** field is one exact value of `CERTIFIED` / `CERTIFIED WITH NOTES` / `NOT CERTIFIED`, a missing or conflicting field is rejected, and `NOT CERTIFIED` is never read as a positive status)
- [ ] **Validation-class honesty (v5.1)**: no theoretical or extension-only series is parked under `book_period_validated`. Theoretical curves carry `status: theoretical_validated` (`validation_class: theoretical`); post-book-only series carry `status: extension_only_validated` (`validation_class: extension_only`). A mislabel here is a labeling-honesty defect, not a data-fabrication defect, but it still fails D13's honesty bar.

Any synthetic series = automatic INCOMPLETE certification for the project.

**Certification-language rule (v5.1, MANDATORY).** Any project-level assurance headline this review emits — in the review report, in `PIPELINE_STATE.certification`, or in a published certification — MUST **partition series by `validation_class`** (`book_verified` / `pipeline_consistent` / `theoretical` / `extension_only` / `study_replication`, per `anu-ingestion` § Validation Class) and MUST NOT report a blanket *"N PASS"* / *"N validated"* that conflates classes. A theoretical curve passing `PASS_THEORETICAL` is not evidence about book-period fidelity; an extension-only series validated against a post-book source is not book-verified. Blending them overstates the book-verified corpus — a framework review of an audited project measured roughly 7% inflation from exactly this conflation. Report, for example, *"91 book_verified / 8 theoretical / 2 extension_only / 8 study_replication / 9 data_unavailable"*, never a single "108 validated".

**D14 Outward-Facing Intelligibility Checklist**:

D14 audits every artifact an external party actually receives — the GitHub repo (`anu-publish`), the Drive package (`anu-drive`), the comprehensive archive (`anu-archive`), the methodology PDF, the codebook, and any project README/CITATION. The rule: external surfaces refer to content by its **public name**.

- [ ] The project's short identifier (e.g. a codename) is expanded at first use or absent
- [ ] No internal infrastructure names leak (your organization's internal tool, directory and project names)
- [ ] Public data sources are cited by their public name and URL (FRED, BEA, BLS, OECD — not internal import folders)
- [ ] Internal acronyms (DPR, EPR, FPR, KB, L##/P##/V##, tier labels, wave labels) are either defined inline or absent from external surfaces
- [ ] The Knowledge Base / PDF extraction method, where mentioned, is honestly disclosed as the extraction method with the caveat that extraction errors are possible
- [ ] Methodological abbreviations (IROP, HP-filter, NIPA, etc.) are defined in a Notation or Glossary section
- [ ] Series-ID notation (`S###`, `-A`, `-EXT`, `-COMBINED`) is explained at first use
- [ ] **Validation-class honesty on external surfaces (v5.1)**: any "N series validated / N PASS" claim on a public README, methodology PDF, or data-package certification is **partitioned by `validation_class`** (book_verified vs theoretical vs extension_only vs study_replication), never a single conflated count. A blanket "108 validated" that hides 8 theoretical and 2 extension-only series is an outward-facing intelligibility defect: readers over-estimate the book-verified corpus. See the D13 certification-language rule.

Score D14: 100 minus deductions per unexplained internal term weighted by surface visibility (a README first-paragraph leak costs more than a deep-metadata leak). A score < 90 should block external distribution until remediated. See `docs/DATA_PROVENANCE_STANDARDS.md` (External Disclosure Policy) and `ANU_FRAMEWORK_GLOSSARY.md`.

---

## Mandatory Source Material Reading (CRITICAL)

**Before scoring ANY dimension**, the reviewer MUST:

1. **Read the original source material** via the Knowledge Base (`knowledge_base/`). Every chapter has KB-extracted text from the author's book. Read the methodology sections, appendix descriptions, and figure captions.

2. **Cross-check data values** against the author's published figures and tables. Do not rely solely on automated validation — V01 reference value checks cover a sample of points, not every value.

3. **Verify unit conventions**. The author may use decimal (0.09 = 9%) while extensions use percent (9.0). Index bases may differ (2005=100 vs 2017=100). Growth rates vs levels. Always compare a few hand-computed values.

4. **Verify extension methodology matches the author's construction**. Read how the author built each series (what agency, what table, what formula), then confirm the extension uses the same agency, table, and formula. If the extension uses a different source, it must be documented as a proxy with justification.

5. **Check for scale mismatches at splice points**. Compare the last original-source value with the first extension value. A relative difference >50% for non-volatile series, or a sign change, requires investigation.

**Why this matters**: In the reference implementation, automated validation (V01: 383/383 PASS) missed an 88x unit mismatch (S069) and a 5340x scale mismatch (S087) that were only caught by reading the actual data against the book. Source material reading is not optional.

---

## Scoring Methodology

### Integration Score Calculation (v2.0)

```
Integration Score = Sum of (Dimension_Score × Weight) for D1–D12   (weights sum to 100%)
```

D13 (Data Authenticity) and D14 (Outward-Facing Intelligibility) are **gates**, not weighted dimensions: each is scored 0–100 and reported alongside the Integration Score. D13 failing (any synthetic series) forces INCOMPLETE certification regardless of the weighted score. D14 below 90 blocks external distribution but does not change the chapter's Integration Score — it is reported as a separate project-level number so reviews remain comparable across framework versions.

Uses the weights defined in the dimensions table above. When `ANU_LEDGER.json` exists, the D12 Documentation dimension can reference the Ledger's `coverage` percentages directly.

### Certification Levels

| Level | Score | Description |
|-------|-------|-------------|
| **EXEMPLARY** | ≥95% | Reference implementation, exceeds all standards |
| **COMPLETE** | ≥85% | Fully integrated, meets all core requirements |
| **ADEQUATE** | ≥70% | Functional with documented gaps |
| **INCOMPLETE** | <70% | Requires attention before production use |
| **UNVERIFIED** (v5.2) | n/a | Not a quality band: required evidence is missing (source-reading receipt, a D13 verdict, or a D1–D12 dimension). No certification is implied and the score is provisional |

A score band is only reachable when the gates allow it: any D13 FAIL (or unresolved blocker such as a malformed data file) forces INCOMPLETE; a missing/UNVERIFIED D13, a missing source-reading receipt, or an unverified D1–D12 dimension yields UNVERIFIED, never COMPLETE or EXEMPLARY; EXEMPLARY additionally needs D14 ≥ 90 (otherwise the cap is COMPLETE); D14 < 90 blocks external distribution and a missing D14 leaves it not approved.

### Runner contract (v5.2)

`scripts/run_review.py` implements the contract above. It computes mechanically what files can show (D3, D4, D5, D6, D7, D9, D12, D10a, D13 items 1–3/5/6, D0 presence) and takes the rest from an **evidence receipt** (`--evidence receipt.json`): D1, D2, D8 execution, D10b, D10c, D11, D13 item 4, D14 and the source-reading receipt. A receipt value can only lower a mechanical score. Missing evidence is UNVERIFIED, not PASS. The earlier presence checks (data-file existence, R-token scans) remain only as weight-0 diagnostics. `scripts/validate_epr.py` reads the EPR status as one exact enum (see D13) and reports faithfulness separately from document completeness. The runner reads and never writes; it cannot tell whether a receipt is honest, so the mandatory source-material reading remains the reviewer's job. The contract tests are in `tests/test_anu_review_contract.py` (run `python -m pytest -q tests`).

---

## Dimension Checklists

All checklists reference the Anu Framework v12.3 artifact structure. Tier 2 series (raw input tables) are exempt from D4, D5, D6, and are scored only on loading script existence.

### D0. v6.0 Artifacts (unweighted gate check)

The following v6.0 artifacts are checked as a gate condition. Absence does not reduce the weighted score but is reported prominently:

- [ ] **Validation phase completeness**: `VALIDATION_REPORT.json` exists with V01-V08 results; no FAIL status on critical checks (V01 reference values, V04 completeness, V08 hash integrity)
- [ ] **Decision log presence**: `DECISION_LOG.md` exists with `<DECISION-ID>` entries (any stable scheme, e.g. `ADR-0007`) for any non-trivial methodological decisions
- [ ] **Assumptions documentation**: `ASSUMPTIONS.md` exists with ASM-D (data), ASM-M (methodological), ASM-R (replication) categories documented
- [ ] **Provenance index quality**: `provenance_index.json` exists with `by_source`, `by_api`, and `by_series` sections; all series in scope have lineage chains
- [ ] **Manual adjustment manifest**: If M## scripts exist, `ADJUSTMENT_MANIFEST.json` documents all adjustments with justifications and decision references

### D1. KB Completeness (6%)

- [ ] KB synthesis file exists for the chapter (`knowledge_base/ch##_topic.md`)
- [ ] Theoretical framework section present with key equations
- [ ] Data sources and methods documented with appendix references
- [ ] Key quotes from the book extracted and cited
- [ ] Adjustments and methodology notes captured
- [ ] `appendix_methodology_summary.json` updated with chapter entry

**Scoring**: `(Checklist items passed / 6) × 100`

### D2. Absorption Quality (5%)

- [ ] Absorbed database exists (`Technical/absorbed/chapter_##_absorbed.csv`)
- [ ] Long-format with columns: `series_id`, `subseries_id`, `year`, `value`, `source_file`
- [ ] All Tier 1 series in the chapter are represented
- [ ] Row count is reasonable (no empty series, no duplicate rows)
- [ ] Absorption report exists (`Technical/absorbed/chapter_##_absorbed_REPORT.md`)

**Scoring**: `(Checklist items passed / 5) × 100`

### D3. Research Coverage (8%)

For each Tier 1 series in the chapter:

- [ ] `Technical/research/S###_research.json` exists
- [ ] At least one `methodology_description` entry present
- [ ] All original data sources have `source_citation` entries
- [ ] All figures referencing this series have `figure_context` entries
- [ ] `methodology_summary` accurately describes the construction
- [ ] `citations` array has full bibliographic info for every source
- [ ] `cross_references` lists related series

**Scoring**: `(Series with complete research / Total Tier 1 series) × 100`

### D4. Decomposition Coverage (9%)

For each Tier 1 series in the chapter:

- [ ] `Technical/docs/series/S###_DECOMPOSITION.md` exists
- [ ] Quick Reference table complete (series ID, chapter, figures, sources, year range)
- [ ] Sub-component table lists all subseries with source, period, units
- [ ] Construction steps are specific and ordered
- [ ] Construction diagram (Mermaid flowchart) present
- [ ] Source methodology section documents formulas and adjustments

**Scoring**: `(Series with complete decomposition / Total Tier 1 series) × 100`

### D5. DPR Completeness (10%)

For each Tier 1 series in the chapter:

- [ ] `Technical/docs/series/S###_DPR.md` exists
- [ ] Quick Reference table complete
- [ ] Subsources table with source, period, units
- [ ] Year-Source Matrix present
- [ ] Core formula documented
- [ ] Data sources listed (primary and adjustments)
- [ ] Validation notes from pipeline run
- [ ] Related series cross-referenced

**Scoring**: `(Series with complete DPR / Total Tier 1 series) × 100`

### D6. EPR Completeness (8%)

For each Tier 1 series with extension potential:

- [ ] `Technical/docs/series/S###_EPR.md` exists
- [ ] Extension methodology documented (API sources, splice approach)
- [ ] Data sources for extension identified with URLs/endpoints
- [ ] Validation notes (splice quality, correlation checks)
- [ ] If no extension possible, documented as `"extension": null` in registry with reason

**Scoring**: `(Series with EPR / Series needing EPR) × 100`. Series with no extension get full marks.

### D7. Chopped Validation (9%)

For each Tier 1 series in the chapter:

- [ ] `data/final-data/chopped/S###_chopped.csv` exists
- [ ] Row 1 contains metadata strings (auto-generated from registry)
- [ ] Row 2 contains column IDs using dash notation (`S###-A`, not `S###A`)
- [ ] Year column is first column
- [ ] All data cells are numeric or empty
- [ ] No duplicate column IDs
- [ ] `SUBSOURCE_METADATA.json` exists and every column ID in this Chopped CSV has a matching entry (V10)

**Scoring**: `(Series with valid Chopped CSV / Total Tier 1 series) × 100`

### D8. Replicator Scripts (12%)

For each series in the chapter (both Tier 1 and Tier 2):

- [ ] Loading script exists (`scripts/loading/L##_load_*.py`)
- [ ] Loading script runs without error and produces `S###_parsed.csv`

For each Tier 1 series:

- [ ] Processing script exists (`scripts/processing/P##_process_*.py`)
- [ ] Processing script runs without error
- [ ] Processing script produces `S###_final.csv`, `S###_chopped.csv`, `S###_extenbook.xlsx`
- [ ] Processing script returns `data_dict` with subseries mapped to pandas Series
- [ ] Cross-chapter dependencies documented in docstring (if any)

**Scoring**: `(Scripts passing / Scripts required) × 100`

### D9. Extenbook Quality (6%)

For each Tier 1 series in the chapter:

- [ ] `data/final-data/extenbooks/S###_extenbook.xlsx` exists
- [ ] Contains 4 sheets: Data, Provenance, Research, Construction
- [ ] Year column formatted as integers (not decimals)
- [ ] Column headers use reindex notation where applicable (`S###-B [R:1958]`)
- [ ] All subseries present as columns in Data sheet

**Scoring**: `(Series with valid Extenbook / Total Tier 1 series) × 100`

### D10. Viz Integration & Quality (8%)

**D10a. Data Artifacts (35% of D10)**

- [ ] Figure CSVs exist in `data/final-data/figures/` for all chapter figures
- [ ] Chapter CSV exists in `data/final-data/shiny/chapter_NN.csv` (if viz export run)
- [ ] `series_catalog.json` includes entries for all chapter series
- [ ] Column names use `viz_column` aliases from registry
- [ ] Per-figure CSVs contain correct columns and year ranges
- [ ] `SUBSOURCE_METADATA.json` exists in `data/final-data/shiny/` with entries for all chopped columns
- [ ] `construction_text` is non-empty for all Tier 1 series in `SUBSOURCE_METADATA.json`
- [ ] All subsource entries have non-null `period_start`, `period_end`, `source_name`, and `role`

**D10b. Application Quality Checklist (55% of D10)**

- [ ] **Q1: All charts render** — No "Error building chart" messages for any series in the chapter
- [ ] **Q2: No R console errors** — No `$operator is invalid for atomic vectors` or `missing value where TRUE/FALSE needed` in server logs
- [ ] **Q3: Methodology panels populate** — Figure number, page reference, and construction narrative display correctly
- [ ] **Q4: Author quotes display** — With page numbers, no rendering errors, topic tags visible (if project uses quotes)
- [ ] **Q5: Extension data visible** — Extension subsources appear as separate chart traces (not collapsed into the final series). Every extended series must have subsources with `is_extension: true` in the project's `SUBSOURCE_METADATA.json`. Chopped CSVs must contain both `-EXT` (raw) and `-F` (re-indexed) columns for extended series.
- [ ] **Q5b: Component data visible** — For ratio/rate series with `concurrent_series` in the registry, verify: (a) CS columns exist in the chopped CSV, (b) CS entries exist in `SUBSOURCE_METADATA.json` with `is_component: true` and valid `component_type` ("numerator" or "denominator"), (c) "Show Components" mode renders in the viz app with dual Y-axis (rate on left, level-data on right). Series that are not ratios/rates (indices, levels, averages, deviations) are exempt.
- [ ] **Q6: Year ranges correct** — Chart X-axis matches actual data extent; no aggressive truncation from metadata year ranges
- [ ] **Q7: Trace labels descriptive** — Legend labels describe what the data is (e.g., "Unemployment Rate (FRED UNRATE)"), not just the source identifier
- [ ] **Q8: Data tables complete** — Data tab shows full dataset; CSV download produces all columns and rows
- [ ] **Q9: Metadata validation passes** — `validate_metadata_completeness.py` reports 0 errors for this chapter's series
- [ ] **Q10: Startup validation** — `validate_app_data()` reports 0 errors related to this chapter's data

**D10c. Chart-Readiness Validation (10% of D10; not a bonus)**

- [ ] Every empirical figure has a data resolution path (column map, chopped CSV, or figure_variables match)
- [ ] `figure_variables` in FIGURE_SERIES_LINKAGE.json match actual `series_name` values in chapter CSVs
- [ ] `figure_column_map.json` entries exist for all figures using extended chapter data (supports flat JSON format)
- [ ] `figure_column_map.json` entries include extension column names (`S###-EXT`, `S###-F`) for extended series figures
- [ ] Year-range filtering does not clip data when metadata range predates available data
- [ ] `isTRUE()`/`!is.na()` guards present on all `if()` conditions using values from JSON metadata

**Scoring (one formula, v5.2)**: `D10 = 0.35 × D10a + 0.55 × D10b + 0.10 × D10c`, where each sub-score = `(applicable items passed / applicable items) × 100`. There is **no bonus term**: D10c is a weighted component, so D10 is at most 100 and an all-pass D10a/D10b with a failing D10c scores 90, not 100. Record which items were not applicable and why. D10 then enters the Integration Score at its 8% weight like any other dimension. Every certificate states the three sub-scores it used.

### D11. Test Coverage (7%)

- [ ] Processing scripts include validation checks against `validation.expected_range`
- [ ] Reference values exist in registry for key series (where available)
- [ ] Pipeline run log shows 0 failures for chapter series
- [ ] Overlap correlations documented for extended series (where applicable)
- [ ] Edge cases handled (missing years, NaN values)

**Scoring**: `(Validation checks passing / Total checks) × 100`

### D12. Documentation (12%)

When `ANU_LEDGER.json` exists, use its `coverage` percentages directly. Otherwise:

- [ ] All Tier 1 series have research JSON, decomposition, DPR
- [ ] All extended series have EPR
- [ ] All figures have FPR (`Technical/docs/figures/Fig#.#_FPR.md`)
- [ ] `series_registry.json` entries complete for all series
- [ ] `PIPELINE_STATE.json` updated with current stage status
- [ ] `PROGRESS_LOG.md` has session entries for the chapter work
- [ ] `.claude/instructions.md` Current Status section reflects chapter completion

**Scoring**: Average of Ledger coverage percentages, or `(Docs present / Docs required) × 100`

---

## Review Process

### Step 1: Gather Information

1. Read `series_registry.json` to identify all series and figures for the chapter
2. Classify series into Tier 1 (composite) and Tier 2 (input tables) based on `tier` field or presence of processing scripts
3. Read `ANU_LEDGER.json` for artifact coverage data
4. Read `PIPELINE_STATE.json` for stage completion status
5. Identify which series have extensions vs no extension

### Step 2: Run Dimension Checks

For each of the 12 dimensions:
1. Execute checklist items against the filesystem
2. Record pass/fail for each item
3. Calculate dimension score as a percentage
4. Note specific gaps with file paths

### Step 3: Calculate Overall Score

1. Apply v2.0 dimension weights (D1: 6%, D2: 5%, ... D12: 12%)
2. Sum weighted scores
3. Determine certification level (EXEMPLARY/COMPLETE/ADEQUATE/INCOMPLETE)

### Step 4: Generate Report

1. Populate REVIEW_REPORT template with dimension scores
2. List all gaps in GAP_ANALYSIS sorted by priority
3. Generate action items: HIGH (missing scripts/data), MEDIUM (missing docs), LOW (polish)
4. Compare to previous review score if available in PIPELINE_STATE

---

## Output Templates

### Review Report

See `templates/REVIEW_REPORT_TEMPLATE.md`

### Checklist

See `templates/CHECKLIST_TEMPLATE.md`

### Gap Analysis

See `templates/GAP_ANALYSIS_TEMPLATE.md`

---

## Integration with Other Anu Tools

The Anu Review complements:

- **`/anu-ingestion`** - Creates DPR/FPR documentation, series decompositions
- **`/anu-extension`** - Creates EPR documentation, defines extension methodology
- **`/anu-visualize`** - Defines visualization requirements (R Shiny + Plotly)
- **`/anu-ledger`** - Provides artifact coverage data for D12 Documentation scoring

### Recommended Workflow

1. Complete chapter integration work
2. Run `/anu-review [chapter]` to assess
3. Address gaps identified in report
4. Re-run review until COMPLETE or EXEMPLARY

---

## Example Review Output

```
=============================================================
                 ANU REVIEW REPORT: Chapter 7
=============================================================

Quick Reference:
  Chapter:           7
  Title:             The Theory of Real Competition
  Tier 1 Series:     S034-S038 (5 composites)
  Tier 2 Series:     S215-S217 (3 input tables)
  Figures:           8 (3 Salter + 5 time-series)
  Integration Score: 92%
  Status:            COMPLETE

Dimension Scores:
  D1  KB Completeness:       100%  ch07_real_competition.md
  D2  Absorption Quality:    100%  chapter_07_absorbed.csv (180 rows)
  D3  Research Coverage:     100%  5/5 research JSONs
  D4  Decomposition Coverage:100%  5/5 decompositions
  D5  DPR Completeness:      100%  5/5 DPRs
  D6  EPR Completeness:      N/A   No extensions (NAICS revisions)
  D7  Chopped Validation:    100%  5/5 valid Chopped CSVs
  D8  Replicator Scripts:    100%  L19-L21, P13-P17
  D9  Extenbook Quality:     100%  5/5 Extenbooks
  D10 Viz Integration:        60%  Figure CSVs present, Dash not integrated
  D11 Test Coverage:          80%  Validation ranges checked, no reference values
  D12 Documentation:          93%  Per ANU_LEDGER.json coverage

Gaps Identified:
  1. Viz app not yet rendering Ch7 figures (D10)
  2. No reference values for validation (D11)
  3. FPR for Fig7.10-7.12 could include Salter methodology detail

Action Items:
  [MED]  Integrate Ch7 data into ANU_VIZ Dash app
  [LOW]  Add reference values if the author published specific figures
  [LOW]  Enhance Salter FPRs with cross-sectional methodology

=============================================================
```

---

## File Locations (Example: the reference implementation)

> **Note**: The paths below are from the reference implementation. Other projects will have the same structure under their own `Technical/` directory.

| Content | Location |
|---------|----------|
| DPR/EPR files | `Technical/docs/series/S###_DPR.md`, `S###_EPR.md` |
| Research JSONs | `Technical/research/S###_research.json` |
| Decompositions | `Technical/docs/series/S###_DECOMPOSITION.md` |
| Series registry | `Technical/series_registry.json` |
| Anu Ledger | `Technical/ANU_LEDGER.json` |
| Pipeline state | `Technical/PIPELINE_STATE.json` |
| Replicator scripts | `Technical/ANU_REPLICATOR/scripts/loading/`, `scripts/processing/` |
| Chapter CSVs | `Technical/ANU_REPLICATOR/data/final-data/shiny/chapter_NN.csv` |
| Figure CSVs | `Technical/ANU_REPLICATOR/data/final-data/figures/FigN.M.csv` |
| Extenbooks | `Technical/ANU_REPLICATOR/data/final-data/extenbooks/` |

---

## Integration with Anu Framework

| Skill | Reviewed Dimension |
|-------|-------------------|
| **Anu Research** | D3 Research Coverage |
| **Anu Ingestion** | D1, D2, D4, D5 |
| **Anu Extension** | D6 |
| **Anu Chopped** | D7 |
| **Anu Replicator** | D8 |
| **Anu Extenbook** | D9 |
| **Anu Visualize** | D10 |
| **Anu Build** | Tracks build progress and checks review results before Stage 8 distribution |
| **Anu Ledger** | Supplies the `coverage` percentages D12 scores from |
| **Anu Docs** | Per-series documentation quality (a D12 sub-component) |

## Documentation Cascade Writes

| Cascade File | Trigger | Content Written |
|-------------|---------|-----------------|
| Review report (`REVIEW_REPORT_ch##.md`) | After every review run | D1–D12 dimension scores, D13/D14 gate scores, Integration Score, certification level — with the assurance headline **partitioned by `validation_class`** |
| Gap analysis (`GAP_ANALYSIS_ch##.md`) | After every review run | Gaps sorted by priority, with HIGH / MEDIUM / LOW action items |
| Checklist (`CHECKLIST_ch##.md`) | After every review run | Per-item pass/fail for every dimension checklist |
| `PIPELINE_STATE.json` | Review completion | `anu_review` block: score, certification level, D13/D14 gate results |
| `ANU_LEDGER.json` | When a review discovers missing artifacts | Regenerated so coverage reflects what the review actually found |

## Documentation Contract

| Aspect | Detail |
|--------|--------|
| **Creates** | Review reports (REVIEW_REPORT, GAP_ANALYSIS, CHECKLIST), `PIPELINE_STATE.json` anu_review section |
| **Expects** | `ANU_LEDGER.json` (for D12 coverage data), all artifacts from completed stages |
| **Must Update on Completion** | Update `PIPELINE_STATE.json` with review score and certification level |

The D12 Documentation dimension should reference the Ledger's `coverage` percentages when available, rather than manually counting artifacts.

---

## Acceptance Gates

A review pass is complete, and its verdict binding, when all of the following hold:

| Gate | Condition |
|------|-----------|
| Source material read | The chapter's KB extractions have been read, and data values hand-checked against the author's published figures, **before** any dimension is scored |
| All dimensions scored | D1–D12 each carry a score and a recorded gap list; any dimension reported N/A is justified (e.g. a series with no extension scores full marks on D6) |
| Certification assigned | Integration Score mapped to EXEMPLARY (≥95) / COMPLETE (≥85) / ADEQUATE (≥70) / INCOMPLETE (<70). COMPLETE and EXEMPLARY additionally require D13 PASS, a source-reading receipt and every D1–D12 dimension evidenced; otherwise the level is UNVERIFIED (v5.2) |
| D13 Data Authenticity | No synthetic, placeholder, approximated or frozen data. Any synthetic series forces INCOMPLETE certification regardless of the weighted score |
| D14 Outward-Facing Intelligibility | Score ≥ 90. Below 90 blocks external distribution until remediated; it does not change the Integration Score |
| Certification language | Every project-level assurance headline is partitioned by `validation_class`; no blanket "N validated" / "N PASS" count appears in the report, in `PIPELINE_STATE.certification`, or on any external surface |
| State recorded | `PIPELINE_STATE.json` updated with the score and certification level |

Downstream consumers set their own thresholds on this score: `anu-build` gates Stage 8 distribution on `anu-review` ≥ 85 with D13/D14 ≥ 90.

---

## Anti-Patterns

- **DO NOT** score any dimension before reading the original source material. In the reference implementation automated validation reported 383/383 PASS while an 88x unit mismatch (S069) and a 5340x scale mismatch (S087) went undetected — both were found only by reading the data against the book.
- **DO NOT** treat a green V01 run as proof of correctness — reference-value checks cover a sample of points, not every value.
- **DO NOT** score a dimension from file existence alone. The checklists ask whether the content is complete and accurate ("comprehensive", "all sections complete"), not merely whether a path resolves.
- **DO NOT** fold D13 or D14 into the weighted Integration Score — they are gates scored separately so that scores stay comparable across framework versions.
- **DO NOT** hand-count artifacts when `ANU_LEDGER.json` exists; use its `coverage` percentages for D12.
- **DO NOT** certify a project COMPLETE while any series is synthetic — D13 forces INCOMPLETE.
- **DO NOT** accept an extension that swaps in a different source without a documented proxy justification; D6 scores the EPR, and a silent source substitution is a D6 gap, not a pass.
- **DO NOT** report a blanket "N series validated" or "N PASS" at project level — partition by `validation_class`. Conflating a theoretical curve or a post-book-only extension with a book-verified series inflates the book-verified corpus and fails both D13 and D14.
- **DO NOT** leave a theoretical or extension-only series parked under `book_period_validated` because it "passes" — the contract of that status is that V03 passed *for the book period*, and there is no book period to have passed.

---

## Data Repository Integration

Not applicable. `anu-review` reads a project's own artifacts and writes markdown report files; it does not check out, refresh, modify, or validate content in a shared data repository. Where a project's underlying data came from is audited only indirectly, through the provenance records that D5 (DPR) and D6 (EPR) score.

---

## Version History

- **v1.0** (January 2026) - Initial release (9 dimensions)
- **v1.1** (February 2026) - Added API Configuration dimension
- **v2.0** (March 2026) - 12 dimensions; added Research Coverage, Decomposition Coverage, Replicator Scripts; reweighted all dimensions
- **v3.0** (March 2026) - Full checklist rewrite: replaced 9 legacy R Shiny dimensions with 12 Anu Framework v6.0 dimensions; tier-aware scoring; updated review process to registry-driven workflow
- **v3.1** (March 2026) - Added D7-V10 (SUBSOURCE_METADATA.json column coverage); added D10 checks for SUBSOURCE_METADATA.json existence, construction_text completeness, and subsource field quality
- **v3.2** (March 2026) - Expanded D10 into D10a (Data Artifacts) and D10b (Application Quality Checklist) with 10-point viz quality assessment covering chart rendering, error-free operation, metadata exposition, extension visibility, and programmatic validation
- **v3.3** (March 2026) - Added D10c (Chart-Readiness Validation) with checks for data resolution paths, figure_variables matching, figure_column_map coverage, year-range safety, and NA guard requirements
- **v3.4** (March 2026) - Updated Q5 with extension column verification (both -EXT and -F columns in chopped CSVs); added D10c check for extension columns in figure_column_map.json; documented flat JSON support for figure_column_map
- **v3.5** (March 2026) - Generalized: labeled the reference-implementation file locations as example; fixed Plotly Dash references to R Shiny + Plotly
- **v3.6** (March 2026) - Added Q5b (Component data visible) for ratio/rate series with Concurrent Series (CS) architecture: checks CS columns in chopped CSV, `is_component` entries in SUBSOURCE_METADATA, and "Show Components" dual-axis rendering
- **v3.7** (March 2026) - Minor refinements
- **v4.0** (April 2026) - Added D0 v6.0 gate check: validation phase completeness (V01-V08), decision log presence (`<DECISION-ID>`), assumptions documentation (ASM-D/M/R), provenance index quality (by_source/by_api/by_series), manual adjustment manifest verification
- **v4.1** (May 2026) - Formalized **D14 Outward-Facing Intelligibility** as a gate (introduced ad-hoc in the reference implementation's Session 28-30 reviews): audits externally-distributed artifacts for undefined internal jargon across the three distribution channels (anu-publish, anu-drive, anu-archive). Clarified that D1–D12 are the weighted dimensions (sum 100%) and D13/D14 are gates scored separately. Refreshed skill cross-references to Anu Framework v10.0.
- **v5.0** (May 2026) - Aligned to the v12.0 common template: explicit Stage Position (Floating), machine-listed input and output, Acceptance Gates and Anti-Patterns sections.
- **v5.1** (2026-09-05) - **Certification-language rule**: D13 and D14 now require every project-level assurance headline to **partition series by `validation_class`** (book_verified / pipeline_consistent / theoretical / extension_only / study_replication) rather than emit a blanket "N PASS / N validated". Added the D13 validation-class-honesty checklist item (no theoretical or extension-only series parked under `book_period_validated`), the matching D14 external-surface item, a certification-language acceptance gate, and two anti-patterns. Added an explicit Documentation Cascade Writes section and extended the integration table with Anu Build, Anu Ledger and Anu Docs. Pairs with the `anu-ingestion` statuses `theoretical_validated` / `extension_only_validated` and the optional `validation_class` field. Per-skill version numbers removed from the Purpose block — the version matrix is their source of truth. `part-of` raised to Anu Framework v12.3.
- **v5.2** (2026-10-09) — Certifier repair. **(1) D10 has ONE formula**: `D10 = 0.35·D10a + 0.55·D10b + 0.10·D10c`, no bonus (formula A). *Superseded wording, retained for the record:* earlier text headed the sub-scores "D10a (40% of D10)", "D10b (60% of D10)" and "D10c (bonus, adds up to 10% to D10)" while the displayed formula said 35/55/10; the headings were wrong and are withdrawn (that formula B can change a band: with D10a = D10b = 100 and D10c = 0 it gave 100 against formula A's 90). **(2) Runner brought to the contract**: `run_review.py` scores D1–D12 with the weights above, applies D13/D14 as gates, reports D0, requires a source-reading receipt for any COMPLETE/EXEMPLARY, and returns the non-band level UNVERIFIED when evidence is missing; the earlier presence checks are demoted to weight-0 diagnostics (before the repair they scored 100% / EXEMPLARY on invalid inputs with no gate). `generate_report.py` no longer describes an ungated result as a reference implementation. **(3) EPR parsing**: `validate_epr.py` reads one exact status enum from a labelled field (`NOT CERTIFIED` can no longer parse as `CERTIFIED`), rejects a missing or conflicting status, and flags faithfulness < 50% separately from completeness. Contract tests added under `tests/`. Not changed: `validate_dpr.py` remains a section-token validator. `part-of` unchanged (Anu Framework v12.3).

---

## Canonical References

- [`ANU_FRAMEWORK_GLOSSARY.md`](../../docs/ANU_FRAMEWORK_GLOSSARY.md) — shared vocabulary for all framework terms.
- [`SERIES_REGISTRY_SCHEMA.md`](../../docs/SERIES_REGISTRY_SCHEMA.md) — the formal `series_registry.json` schema.
- [`DATA_PROVENANCE_STANDARDS.md`](../../docs/DATA_PROVENANCE_STANDARDS.md) — DPR / EPR / FPR / VPR record specs.

---

*Part of the Anu Framework v12.3 — Integration Quality Audit Framework*
