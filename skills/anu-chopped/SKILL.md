---
name: anu-chopped
version: "3.0"
description: "Machine-readable CSV output format with structured metadata. Validates and generates Anu Chopped CSVs with Row 1 metadata, Row 2 column IDs, and Row 3+ data. Supports both wide-form and long-form layouts, subsource metadata generation for visualization, and Concurrent Series (CS) column conventions. Stage 6a of the Anu Framework pipeline; writes STEP_LOG, NARRATIVE, and LEDGER patches on every action."
when-to-use: "User needs to generate, validate, or read machine-readable CSV output files from data construction, or generate the per-column subsource metadata file for visualization."
search-hints: "chopped csv output machine readable data format metadata validate subsource concurrent series wide long"
argument-hint: "[action] [target]"
allowed-tools: Read, Write, Bash, Glob, Grep, Edit
requires: anu-replicator
part-of: Anu Framework v12.3
---

### Execution and evidence requirements

This edition is Anu Framework 12.3. Resolve versions from docs/SKILL_VERSION_MATRIX.md and docs/ANU_FRAMEWORK_OVERVIEW.md, and implementation from the shipped schema and executables. Historical version entries describe their original releases.

Retain actual model identity, non-authorship, original-source reading, rendered-page review and exact-byte evidence. Missing independent evidence remains UNVERIFIED; repeated author checks do not establish independence. No score alone establishes certification. STEP_LOG changes use anu-build/lib/cascade.py::append_step_log; never bypass its lock or pre-hash check.

Inputs are read-only originals. Missing values, unavailable sources and unsupported layouts stay explicit. Never synthesize observations or substitute proxies silently. Units, source/version hashes, transformations and per-subseries labels must trace through the registry to every output. Preserve failed attempts and prior artifacts. Changes to validated bytes require renewed evidence.

Local preparation does not authorize email, upload, push, deploy or external deposit. Explicit owner instruction is required for each outbound scope. Record preparation separately from dispatch. Public exports require a reviewed inventory and applicable rights, exclude unpublished series and arms, and distinguish code licensing from data/source rights.

V4 uses ^(S|D|XS|CS)\d{3,4}(-[A-Za-z0-9][A-Za-z0-9_]*)*$ (with the documented S017 exception). validate_chopped.py implements V1–V7 and V14 only; V8–V13 require separate catalog/metadata assessment. Require V14 in acceptance. V11 raw/reindexed pairing applies only to direct level extensions: ratios/rates/derived formulas extend components and must not acquire a reindexed -F ratio. Role semantics come from registry fields. Robin provenance belongs in subsource metadata, never the wide ID row. Long form has its own header and must not skip it.

# Anu Chopped v3.0

The machine-readable CSV format for the Anu Framework. Formalizes the 3-row structure (metadata, headers, data) as a universal standard for data construction projects. **Two layouts are valid** — wide-form and long-form — and each project declares which one it uses.

---

## Stage Position

**Stage 6a — OUTPUT**, the machine-readable half of Stage 6; `anu-extenbook` is Stage 6b, the human-readable half. Upstream is Stage 5 (Replication), which writes the Chopped CSVs this skill validates; downstream are Stage 7 (Visualization) and the Stage 8 distribution channels.

---

## Format Selection

A project picks **one** layout for all of its Chopped CSVs and declares it once at the top of `series_registry.json`:

```json
{
  "chopped_format": "wide",
  "...": "..."
}
```

Valid values are `"wide"` and `"long"`. **Default if absent: `"wide"`.** The framework's project-mode checker is format-aware: it reads `chopped_format` and applies the matching validation logic, so a long-form project is not scored against wide-form rules.

### Wide-form (canonical default)

The original 3-row structure:

- **Row 1** — series-level metadata (source, units, period, methodology note per subseries column)
- **Row 2** — column IDs (`Year, S###-A, S###-B, S###-EXT, S###-COMBINED, ...`)
- **Row 3+** — data rows, one per year

Best when subseries cardinality is fixed across years (many years × few subseries). Efficient storage, and directly plottable as a time series.

### Long-form (alternative)

A normalized "tall" layout:

- **Row 1** — column headers `year, value, subseries_id, source_id, units`
- **Row 2+** — one row per (year, subseries) pair

Best when subseries cardinality varies across years — cross-sectional or variable-cardinality data. More flexible; downstream visualization loaders pivot it to wide for plotting as needed.

**Neither form is strictly better.** Pick the one that fits the data's shape, declare it, and stay consistent within a project.

---

## Format Specification

### Row Structure

| Row | Content | Description |
|-----|---------|-------------|
| **Row 1** | Metadata | Source descriptions, units, and methodology notes per column |
| **Row 2** | Column IDs | Series and subseries identifiers (e.g., `S001-A`, `S001-B`) |
| **Row 3+** | Data | Numeric values with Year in the first column |

### Column Layout (left to right)

```
Year | S###-A (raw subsource 1) | S###-B (transform/reindex) | ... | S### (final series) | S###-EXT (raw API extension) | S###-F (re-indexed extension) | S###-COMBINED (spliced)
```

### Column ID Notation (v2.0)

- Subseries use dash notation: `S001-A`, `S001-B`, `S001-C`
- Extension (raw): `S001-EXT` — raw API data in native units from the splice year onward
- Extension (re-indexed): `S001-F` — API data re-indexed to overlap with the previous subsource at the splice point. Formula: `S###-F[t] = prev_subsource[splice_year] * (API[t] / API[splice_year])`
- Combined: `S001-COMBINED`
- Base series (author's final composite): `S001`
- Concurrent (component) numerator: `CS001-N` — level-data numerator input of a ratio/rate series
- Concurrent (component) denominator: `CS001-D` — level-data denominator input of a ratio/rate series
- Additional component suffixes: `CS001-N2`, `CS001-D2`, `CS001-N3`, `CS001-D3` for multi-ratio series

### Concurrent Series (CS) Columns

When a series is a ratio or rate (e.g., profit rate = NOS / Capital), the chopped CSV may include **Concurrent Series (CS)** columns that expose the level-data components (numerator and denominator). These columns:

- Use the `CS{NNN}-{suffix}` naming convention (e.g., `CS026-N`, `CS026-D`)
- Are defined in the `concurrent_series` block of `series_registry.json`
- Have corresponding `SUBSOURCE_METADATA` entries with `is_component: true` and `component_type: "numerator"|"denominator"`
- Live in the **same chopped CSV** as the rate series (not separate files)
- Have units (e.g., `$billions`) that differ from the rate series (e.g., `Rate (decimal)`)

| Validation Rule | ID | Description |
|-----------------|-----|-------------|
| CS column naming | V12 | CS columns must match `CS\d{3}-(N\d?|D\d?)` pattern |
| CS metadata | V13 | Each CS column must have a SUBSOURCE_METADATA entry with `is_component: true` |

### Row 1 Metadata Generation

Row 1 is **auto-generated from `series_registry.json`** by the Chopped writer. For each column:

- Non-derived subseries: `"{source}, {units}. {methodology_summary_excerpt}"`
- Derived/reindexed subseries: `"Derived from {derived_from}, {transform.type} to {units}. Formula: {transform.formula}"`
- Extension: `"{api} {api_series_id}, {units}. Source: {api_url}. Pulled via {script}. {aggregation_note}"`
- Combined: `"Spliced {base_series} ({base_period}) + {extension_source} (post-{splice_year}), re-indexed to {target_base} at splice year."`

---

## Validation Rules

| Rule | ID | Description |
|------|----|-------------|
| Row 1 exists | V1 | First row contains metadata strings |
| Row 2 exists | V2 | Second row contains column IDs |
| Year column | V3 | First column is "Year" (Row 2) or empty (Row 1) |
| ID format | V4 | All column IDs match the registry's declared `prefix_scheme` pattern `^(<prefixes>)\d{3,4}(-[A-Z]\|-EXT\|-F\|-COMBINED)?$` — prefix-agnostic, so a project using a prefix other than `S` is validated against its own scheme rather than a hardcoded one |
| Numeric data | V5 | All data cells (Row 3+) are numeric or empty |
| No duplicate IDs | V6 | No duplicate column IDs in Row 2 |
| Metadata count | V7 | Row 1 has same number of columns as Row 2 |
| Filename | V8 | Filename follows convention (warning only, not blocking) |
| Final series | V9 | At least one column has base series ID (S###) without suffix (warning for wide_table format) |
| Subsource metadata | V10 | Every column ID in this Chopped CSV has a matching entry in the project's `SUBSOURCE_METADATA.json` |
| Extension columns | V11 | Every directly observed level extension must have both `-EXT` (raw) and `-F` (re-indexed) columns in the chopped CSV |
| CS column naming | V12 | CS columns must match the `CS\d{3}-(N\d?\|D\d?)` pattern |
| CS metadata | V13 | Each CS column must have a subsource metadata entry with `is_component: true` |

### Long-form validation

Rules V1–V13 above describe the **wide-form** 3-row layout. A project that declares `chopped_format: "long"` is validated differently:

- Row 1 is the header `year,value,subseries_id,source_id,units`
- The distinct `subseries_id` values must match the registry's declared subseries for that series
- The wide-form-only rules **V2, V3, V4, V6 and V7 do not apply** — they describe a header geometry long-form does not have

The project-mode checker applies the long-form check automatically when `chopped_format: "long"` is declared, or when Row 1 column 0 is `year`.

---

## Subsource Metadata Generation

Every project that produces Chopped CSVs **MUST** also generate a `SUBSOURCE_METADATA.json` file that provides per-column metadata for downstream visualization. This file is **programmatically generated from `series_registry.json`** — never hand-written.

> **Name note.** Parts of the framework refer to this artifact as `SUBSERIES_METADATA.json`. The two names denote the same file with the same schema; `SUBSOURCE_METADATA.json` is the name used throughout this standard. A project should pick one name and use it consistently, because the V10/V13 cross-checks resolve it by name.

### Purpose

The visualization layer needs richer metadata than Row 1 descriptions alone. Without structured, registry-derived metadata, view mode filtering breaks (wrong subsources shown), trace labels degrade (unlabeled or mislabeled), and users cannot understand how series were constructed.

### Generator Script Pattern

A script (e.g., `generate_subsource_metadata.py`) reads `series_registry.json` and produces `SUBSOURCE_METADATA.json`:

```python
# Reads: config/series_registry.json
# Writes: data/final-data/shiny/SUBSOURCE_METADATA.json
# Also copies to: visualization app data directory
```

### Required Output Fields Per Column

| Field | Type | Description |
|-------|------|-------------|
| `subsource_id` | string | Compact ID without dash (e.g., `S001A`) |
| `column_name` | string | Chopped CSV column ID with dash (e.g., `S001-A`) |
| `source_name` | string | Human-readable source name |
| `source_text` | string | Full source citation text |
| `period_start` | int/null | First year of data coverage |
| `period_end` | int/null | Last year of data coverage |
| `units` | string/null | Unit description (e.g., "Index 1958=100") |
| `role` | string | One of: `original`, `reindex`, `reindex_to_match`, `splice`, `calculate`, `ratio`, `rescale`, `derived` |
| `is_derived` | bool | Whether this column is derived from another subseries |
| `derived_from` | string/null | Parent subseries ID if derived |
| `transform_type` | string/null | Transform type (reindex, splice, etc.) |
| `transform_detail` | string | Key-value pairs describing transform parameters |
| `is_construction_member` | bool | Whether this subsource participates in the author's construction steps |
| `is_extension` | bool | Whether this subsource is extension data (post-splice-year API data) |
| `parent_series` | string | Parent series ID (e.g., `S001`) |

### Required Output Fields Per Series (Construction Metadata)

| Field | Type | Description |
|-------|------|-------------|
| `series_id` | string | Series ID |
| `name` | string | Human-readable series name |
| `chapter` | int | Chapter number |
| `splice_year` | int/null | Year where extension data is spliced |
| `extension_api` | string/null | API used for extension (e.g., `FRED`) |
| `extension_series` | string/null | API series ID (e.g., `INDPRO`) |
| `extension_method` | string/null | Splice method used |
| `construction_text` | string | Human-readable narrative of how the series was constructed |

### Output JSON Structure

```json
{
  "generated_by": "generate_subsource_metadata.py",
  "source": "series_registry.json",
  "version": "1.0.0",
  "subsources": {
    "S001A": { "subsource_id": "S001A", "column_name": "S001-A", "..." : "..." },
    "S001B": { "..." : "..." }
  },
  "series_construction": {
    "S001": { "series_id": "S001", "construction_text": "...", "..." : "..." }
  }
}
```

### Deriving `is_construction_member`

A subseries has `is_construction_member = true` if it appears in any `construction` step for its parent series (as `input`, `output`, `match_to`, or in `inputs`/`subseries` arrays). This is determined by scanning the registry's `construction` array.

### Deriving `is_extension`

A subseries has `is_extension = true` if it corresponds to the post-splice-year segment of the final series. Two extension columns exist per extended series:

- **`S###-EXT`** (role: `extension_raw`) — Raw API data in native units from the splice year onward
- **`S###-F`** (role: `extension_reindexed`) — API data re-indexed to match the previous subsource at the splice point, using the formula: `S###-F[t] = prev_subsource[splice_year] * (API[t] / API[splice_year])`

Both columns allow visual verification that the extension faithfully continues the original series. The `-F` column should overlap visually with adjacent subsources at the splice point.

Extension subsource metadata is generated by a project-specific script that reads `series_registry.json` extension blocks (e.g., a `generate_shiny_subsources.py` in the reference implementation, producing `SHINY_SUBSOURCES.json`). The general standard name for this output is `SUBSOURCE_METADATA.json`.

### Deriving `construction_text`

The generator builds a human-readable narrative by walking the `construction` steps and the `extension` config:

- `load` steps: "{id}: {source_name} ({period})"
- `reindex` steps: "{input} reindexed to {base_year}=100 -> {output}"
- `reindex_to_match` steps: "{input} reindexed to match {match_to} at {at_year} -> {output}"
- `splice` steps: "{input1} + {input2} spliced at {at_year} -> {output}"
- Extension: "Extended via {api} {series_id} ({method} at {splice_year})"

### Validation Against Chopped CSVs

The generator MUST validate that every column in every Chopped CSV has a corresponding entry in the output JSON. Missing entries indicate registry gaps that will cause unlabeled traces in the visualization.

---

## Catalog Format

`ANU_CHOPPED_CATALOG.json` — machine-readable catalog of all Chopped files:

```json
{
  "version": "2.0",
  "generated": "2026-03-07",
  "files": [
    {
      "filename": "Appendix2_IndustrialProduction.csv",
      "chapter": 2,
      "series_id": "S001",
      "subseries_ids": ["S001-A", "S001-B", "S001-C", "S001-D", "S001", "S001-EXT", "S001-COMBINED"],
      "year_range": [1860, 2025],
      "figures": ["Fig2.1"],
      "format": "time_series",
      "research_entry_count": 4,
      "extension_source": "FRED:INDPRO"
    }
  ]
}
```

---

## Commands

| Command | Description |
|---------|-------------|
| `/anu-chopped validate [file]` | Validate a single Chopped CSV |
| `/anu-chopped validate-all [directory]` | Validate all Chopped CSVs in a directory |
| `/anu-chopped generate [series_id]` | Generate Chopped CSV from registry + data |
| `/anu-chopped catalog [directory]` | Generate/update ANU_CHOPPED_CATALOG.json |
| `/anu-chopped migrate-ids [file]` | Migrate column IDs from v1.0 to v2.0 notation |

---

## Validation Script

`scripts/validate_chopped.py` — runs all validation rules, prints pass/fail per rule, returns exit code 0 if all pass.

```bash
python validate_chopped.py path/to/file.csv
python validate_chopped.py --dir path/to/chopped/ch02/
python validate_chopped.py --catalog path/to/ANU_CHOPPED_CATALOG.json
```

---

## Writer Library

`lib/formats/chopped_writer.py` in the Anu Replicator generates Chopped CSVs:

1. Reads `series_registry.json` for metadata and column IDs
2. Generates Row 1 from registry fields (auto-generated, not hand-written)
3. Generates Row 2 from subseries keys
4. Writes data rows from the processed series data

---

## Integration with Anu Framework

| Skill | Relationship | Artifact flow |
|-------|-------------|---------------|
| **Anu Ingestion** (Stage 3) | Upstream — Chopped CSVs are validated during import; IDs use v2.0 notation | `series_registry.json` → the Chopped writer reads metadata and column IDs |
| **Anu Replicator** (Stage 5) | Upstream — P## scripts write Chopped CSVs to `data/final-data/chopped/` | processed data → `chopped_writer.py` → Chopped CSV |
| **Anu Extenbook** (Stage 6b) | Peer — the Extenbook Data sheet mirrors Chopped structure with Excel formatting | Chopped column layout → Extenbook Data sheet |
| **Anu Visualize** (Stage 7) | Downstream — the visualization app loads Chopped CSVs; `SUBSOURCE_METADATA.json` provides per-column metadata | Chopped CSV + subsource metadata → visualization data pipeline |
| **Anu Review** | Scorer — the D7 Chopped Validation dimension scores format compliance | validation results → review score |
| **Anu Build** | Orchestrator — Chopped is Stage 6a | stage gate checked; `PIPELINE_STATE.json` updated |

---

## Documentation Cascade Writes

| Cascade file | Trigger | Content written |
|-------------|---------|-----------------|
| `STEP_LOG.jsonl` | Every validate or generate action | `{action, target, timestamp, status, rules_passed, rules_failed}` |
| `NARRATIVE.md` | Every validate-all or catalog action | Human-readable summary of validation results and any failing rules |
| `ANU_LEDGER.json` | Catalog regeneration or batch validation | Patch: `chopped_coverage` updated with per-series validation status |

---

## Templates

- `templates/ANU_CHOPPED_CATALOG_TEMPLATE.json`

---

## Inputs

| Input | Source | Used for |
|-------|--------|----------|
| `series_registry.json` | anu-ingestion | The only source of Row 1 metadata, Row 2 column IDs, the `concurrent_series` block, construction steps, and extension config. Everything generated here is derived from it |
| Chopped CSVs | P## scripts (anu-replicator), written to `data/final-data/chopped/` | The files being validated, cataloged, and read |
| Processed series data | anu-replicator | The data rows the writer library emits |
| `SUBSOURCE_METADATA.json` | Generated from the registry by a project-provided generator script | V10 cross-check that every column has per-column metadata |
| `ANU_CHOPPED_CATALOG.json` | A previous `/anu-chopped catalog` run | Input to `validate_chopped.py --catalog` |
| `templates/ANU_CHOPPED_CATALOG_TEMPLATE.json` | Ships with this skill | Starting shape for a new catalog |

---

## Outputs

| Output | Location | Description |
|--------|----------|-------------|
| Chopped CSVs | `data/final-data/chopped/` | The 3-row format: Row 1 registry-derived metadata, Row 2 column IDs, Row 3+ data with Year first. Written by the writer library on behalf of P## scripts |
| `ANU_CHOPPED_CATALOG.json` | Alongside the chopped files | Machine-readable catalog of every Chopped file: filename, chapter, series and subseries IDs, year range, figures, format, research entry count, extension source |
| `SUBSOURCE_METADATA.json` | The project's visualization data directory | Per-column metadata (the 15 required column fields) plus per-series construction metadata (the 8 required series fields) and the derived `construction_text` narrative |
| Validation result | Console | Pass/fail per rule V1–V13 from `scripts/validate_chopped.py`, exit code 0 when all pass |

`SUBSOURCE_METADATA.json` is programmatically generated from `series_registry.json` — never hand-written. Some projects name their generator and its output differently (a Shiny-specific variant is described above); `SUBSOURCE_METADATA.json` is the standard name.

---

## Acceptance Gates

A Chopped CSV is acceptable when `scripts/validate_chopped.py` exits 0 — that is, when every blocking rule passes:

| Severity | Rules | What they establish |
|----------|-------|---------------------|
| Blocking | V1, V2, V3, V7 | The 3-row structure is intact: metadata row, column-ID row, Year in the first column, Row 1 and Row 2 the same width |
| Blocking | V4, V6, V12 | Column IDs are well-formed and unique, and CS columns match `CS\d{3}-(N\d?\|D\d?)` |
| Blocking | V5 | Every data cell in Row 3+ is numeric or empty |
| Blocking | V10, V13 | Every column ID — including every CS column, with `is_component: true` — has a `SUBSOURCE_METADATA.json` entry |
| Blocking | V11 | Every extended series carries **both** `-EXT` (raw) and `-F` (re-indexed) columns |
| Warning only | V8, V9 | Filename convention; presence of a bare `S###` final-series column (warning for `wide_table` format) |

Three further conditions sit outside the rule list: the Year column must contain integers, not floats (`2013`, never `2013.0`); the catalog is regenerated after new Chopped CSVs are written; and `SUBSOURCE_METADATA.json` is regenerated after any registry or chopped change — a stale metadata file is what produces unlabeled traces downstream. The last two are also stated in the Documentation Contract.

A long-form project is judged against the long-form rule set instead: the header row is `year,value,subseries_id,source_id,units`, the distinct `subseries_id` values match the registry, and V2/V3/V4/V6/V7 are not applicable.

---

## Anti-Patterns

| Anti-pattern | Why it's wrong | Do this instead |
|---|---|---|
| Hand-writing Row 1 metadata | Row 1 is a projection of the registry; typing it by hand makes the CSV and the registry disagree | Let the writer generate Row 1 from registry fields |
| Hand-writing `SUBSOURCE_METADATA.json` | Same failure, one layer out: it drifts from the registry and the visualization mislabels traces | Generate it from `series_registry.json` |
| Shipping an extended series with `-EXT` but no `-F` | V11 fails, and the re-indexed overlap that lets a reader verify the splice is missing | Emit both columns; `-F` must overlap the previous subsource at the splice year |
| Putting Concurrent Series columns in a separate file | CS columns are the level-data components of the rate series and belong beside it | Keep them in the same chopped CSV, with their own units |
| Adding a column without a metadata entry | V10 catches it, but the underlying cause is a registry gap | Fix the registry, then regenerate |
| Duplicate column IDs in Row 2 | Ambiguous joins downstream; V6 fails | One ID per column |
| Writing Chopped CSVs that bypass the registry | The registry is the single source of truth for every output format | Add the series to the registry first |
| Leaving the catalog stale after adding files | Consumers discover files through the catalog | Run `/anu-chopped catalog`, then regenerate the Ledger |
| Writing float years (`2013.0`) or comma-formatted years (`2,013`) | Spreadsheets and visualization apps stop reading them as years, and comparison against the source CSV breaks | Write integers |
| Using v1.0 column-ID notation (no dashes) in new files | Breaks downstream parsing, which expects v2.0 dash notation | Use `S###-A` form; run `/anu-chopped migrate-ids` on legacy files |
| Mixing wide-form and long-form files in one project | Consumers resolve the layout once, from `chopped_format`; a mixed project silently mis-parses half its files | Declare one `chopped_format` and hold to it |
| Hardcoding an `S` prefix into a validator | V4 is prefix-agnostic and reads the registry's declared scheme | Validate against `prefix_scheme`, not a literal |

---

## Data Repository Integration

When a Chopped column sources from a shared data-repository checkout rather than a project-local file, record the repository's source identifier in that column's subsource metadata entry (alongside `source_name` and `source_text`). Downstream visualization renders it as the source attribution and can link back to the repository's authoritative inventory for that source.

This is metadata only — the Chopped CSV itself stays a plain data file with no repository coupling, so a consumer who has no access to the repository can still read every value. A project with no shared repository simply leaves the identifier absent; the field is additive, never required.

---

## Anu Framework Context

- **Pipeline Stage**: 6a (OUTPUT — validation)
- **Upstream**: Stage 5 Replication (produces Chopped CSVs)
- **Downstream**: Stage 7 Visualization, Review
- **Adequacy Relevance**: L2 (Series Definition) — validates that chopped column IDs match registry subseries
- **Key Handoff**: Validated Chopped CSVs feed the visualization data pipeline and Extenbook generation

## Version History

- **v1.0** (March 2026) — Initial release
- **v1.1** (March 2026) — Version bump for Anu Framework v6.0
- **v1.2** (March 2026) — Added Subsource Metadata Generation standard (V10), the subsource-metadata specification, construction_text derivation
- **v1.3** (March 2026) — Added S###-F re-indexed extension column convention, V11 extension column validation rule, dual extension column requirement (-EXT + -F), re-indexing formula documentation
- **v1.4** (March 2026) — Generalized: replaced project-specific subsource metadata naming with a generic pattern; clarified the standard name and its project-specific variants
- **v1.5** (March 2026) — Added Concurrent Series (CS) column convention for ratio/rate series component data (CS{NNN}-N, CS{NNN}-D), V12/V13 validation rules
- **v2.0** (April 2026) — Version bump for Anu Framework v6.0 compatibility (format unchanged)
- **v3.0** (2026-09-05) — Rewritten to the framework common template. **Two layouts are now valid**: a project declares `chopped_format` (`"wide"` default, or `"long"`) at the top of `series_registry.json`, and the project-mode checker applies the matching rule set — the new Long-form validation subsection states which wide-form rules (V2/V3/V4/V6/V7) do not apply. V4 is now **prefix-agnostic**, validating against the registry's declared `prefix_scheme` rather than a hardcoded `S`. V12/V13 folded into the main rule table. Added Documentation Cascade Writes (STEP_LOG + NARRATIVE + LEDGER), a Data Repository Integration section, stage labels and artifact flows in the integration table, four further anti-patterns, and a note that `SUBSERIES_METADATA.json` is an alternative name for the same artifact. Stage references renumbered to 6a. All substantive content preserved.

---

## Documentation Contract

| Aspect | Detail |
|--------|--------|
| **Creates** | `ANU_CHOPPED_CATALOG.json` (via `/anu-chopped catalog`), `SUBSOURCE_METADATA.json` (via generator script) |
| **Expects** | `series_registry.json` (for writer and metadata generator), Chopped CSVs to validate |
| **Must Update on Completion** | Regenerate catalog (`/anu-chopped catalog`) after new Chopped CSVs are written. Regenerate `SUBSOURCE_METADATA.json` after registry or chopped changes. Regenerate Ledger (`/anu-ledger generate`) |

---

## Canonical References

- [`ANU_FRAMEWORK_GLOSSARY.md`](../../docs/ANU_FRAMEWORK_GLOSSARY.md) — shared vocabulary for all framework terms.
- [`SERIES_REGISTRY_SCHEMA.md`](../../docs/SERIES_REGISTRY_SCHEMA.md) — the formal `series_registry.json` schema.

---

*Part of the Anu Framework v12.3 — Machine-Readable Data Format*
