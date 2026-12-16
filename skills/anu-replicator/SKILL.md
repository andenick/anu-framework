---
name: anu-replicator
version: "4.2"
description: "Self-contained, versioned replication package with four-phase architecture (Loading L## + Processing P## + Validation V## + Manual Adjustment M##). Prescribes a `lib/` shared-helpers layout (`lib/data/`, `lib/transforms/`, `lib/validation/`, `lib/io/`) so cross-series patterns (book-column loaders, benchmark validators, cached-API readers, IO matrix utilities) live in one canonical place rather than being re-implemented per series, the compact canonical script naming, the independent-validation-anchor design, and the mutation-testing harness that proves validators still bite. A single orchestrator script reproduces all data series without agent intervention; includes hash audit trail and exploration scripts. Stage 5 of the Anu Framework pipeline; writes STEP_LOG, NARRATIVE, and LEDGER patches on every action."
when-to-use: "User needs to build or run a self-contained replication package, create reproducible data pipelines, bundle data construction code, or organize shared helpers across L##/P##/V## scripts."
search-hints: "replicator reproduce package loading processing script bundle reproducible lib helpers shared utilities loader validator cache anchors mutation"
argument-hint: "[action] [target]"
allowed-tools: Read, Write, Grep, Glob, Bash
requires: anu-ingestion, anu-research, anu-extension
part-of: Anu Framework v12.3
---

### Execution and evidence requirements

This edition is Anu Framework 12.3. Resolve versions from docs/SKILL_VERSION_MATRIX.md and docs/ANU_FRAMEWORK_OVERVIEW.md, and implementation from the shipped schema and executables. Historical version entries describe their original releases.

Retain actual model identity, non-authorship, original-source reading, rendered-page review and exact-byte evidence. Missing independent evidence remains UNVERIFIED; repeated author checks do not establish independence. No score alone establishes certification. STEP_LOG changes use anu-build/lib/cascade.py::append_step_log; never bypass its lock or pre-hash check.

Inputs are read-only originals. Missing values, unavailable sources and unsupported layouts stay explicit. Never synthesize observations or substitute proxies silently. Units, source/version hashes, transformations and per-subseries labels must trace through the registry to every output. Preserve failed attempts and prior artifacts. Changes to validated bytes require renewed evidence.

Local preparation does not authorize email, upload, push, deploy or external deposit. Explicit owner instruction is required for each outbound scope. Record preparation separately from dispatch. Public exports require a reviewed inventory and applicable rights, exclude unpublished series and arms, and distinguish code licensing from data/source rights.

Apply direct-level-only -F guard everywhere. Formula components must come from their declared component arms, never a combined-ratio fallback. Any M adjustment to validated data requires affected V/anchor checks rerun on the final exported bytes. Failed validation cannot be summarized as completed/certified. Require bundled mirror parity before replay; retain failed replay attempts and all six real controls. Replay closure does not demonstrate OS isolation.

# Anu Replicator v4.2

A **versioned, self-contained replication package** with a four-phase architecture (Loading, Processing, Validation, Manual Adjustment). No agent is needed to run the replicator — a researcher clones the package, sets API keys, runs `python replicate.py`, and gets complete, validated output with a full SHA-256 hash audit trail.

---

## Canonical Script Naming

Loader / processor / validator filenames use the **compact form**:

- **L01 loaders**: `L01_<sid>.py` (e.g. `L01_S001.py`)
- **P02 processors**: `P02_<sid>.py` (e.g. `P02_S001.py`)
- **V03 validators**: `V03_<sid>.py` (e.g. `V03_S001.py`)

The phase prefix carries the role; the filename stays compact. **No `_load`, `_construct`, `_validate` suffixes** — those forms are non-canonical and `anu-doctor` P02 enforces the compact regex.

If you encounter legacy code with suffixed filenames (`L01_S001_load.py`, `P02_S001_construct.py`, `V03_S001_validate.py`), rename them and update every import and cross-reference. A project carrying suffixed names has a per-project migration backlog, not a licence to keep writing them.

---

## Stage Position

**Stage 5 — REPLICATION.** Runs after extension (Stage 4) and before the output formats (Stage 6). `anu-scaffold` is the Stage 5 sub-skill that renders the L01/P02/V03 stubs this skill's scripts grow from.

This follows the canonical stage sequence in `anu-build/SKILL.md`. The "Anu Framework Context" block further down this file still carries the older stage numbering that predates that sequence; where the two disagree, the canonical sequence governs.

---

## Design Philosophy

1. **Self-contained**: All inputs, code, and configuration in one package
2. **Four-phase**: Loading (L##), Processing (P##), Validation (V##), and Manual Adjustment (M##) are cleanly separated
3. **Numbered scripts**: Execution order is explicit via L##, P##, V##, and M## numbering
4. **Registry-driven**: `series_registry.json` is the single source of truth
5. **Dynamic paths**: All paths resolved via `pathlib`, no hardcoded paths
6. **Detailed reporting**: Every series prints construction tree, validation status, and coverage
7. **Graceful degradation**: Missing API keys skip affected series, never crash the whole run
8. **No synthetic data**: Every value must come from a real source. If data is unavailable, the series is marked `data_unavailable` — never filled with estimated trends, random noise, or interpolated placeholders. Missing data is missing, not fabricated.

---

## Public Distribution Requirements

When a replicator package is intended for public release (GitHub, journal submission):

### Data Acquisition Priority

L## scripts acquire data in this priority order:
1. **PUBLIC API** (FRED, BEA, BLS, World Bank) — always try first
2. **DOWNLOADED FILE** — if API unavailable (document exact URL)
3. **PDF EXTRACTION** — last resort (methodology text from book PDF)

### L## Script Docstring Standard

Every loading script must include:
```python
"""
L##: [Series Name]
Phase: Loading
Source: [Institution]
Series/Table: [Identifier]
Public URL: [Direct link]
API: [Name] (free key: [registration URL])
Fallback: [Manual download instructions]
Original Data: [Original author's public data page URL]
"""
```

### README Requirements

Project README must include:
1. **Prerequisites**: Python version, `pip install -r requirements.txt`
2. **API Keys**: List all required keys with FREE registration links
3. **Quick Start**: `cp config/api_keys.env.example config/api_keys.env` → edit → `python replicate.py`
4. **Data Sources Table**: Institution, API, URL, series used
5. **License**: Data usage terms

### .gitignore (MANDATORY)

Must exclude: `api_keys.env`, `data/raw-data/api/`, `__pycache__/`

The exclusion list above is the standard in full. (Earlier revisions pointed at a `docs/GIT_PROTOCOL.md`; that document was never written, and the pointer has been removed rather than left dangling.)

---

## Four-Phase Architecture

### Phase 1: Loading (L## scripts)

**Purpose**: Acquire all data — parse user-provided files and fetch API data.

**Input**: `data/user-inputs/` (read-only, human-provided)
**Output**: `data/raw-data/` (machine-fetched, never hand-edited)

Scripts in `scripts/loading/`:

| Script | Description |
|--------|-------------|
| `L00_load_all_data.py` | Orchestrator: discovers and runs all L## scripts in order |
| `L01_<sid>.py` | Loads a specific series — compact canonical form (e.g. `L01_S001.py`) |
| `L02_<sid>.py` | Next series... |
| ... | One L## per series |

Each L## script:
1. Reads `series_registry.json` for its series config
2. Parses user-provided Chopped CSV from `data/user-inputs/chopped/`, validates, writes to `data/raw-data/parsed/S###_parsed.csv`
3. If API extension configured: fetches raw data, saves to `data/raw-data/api/{API}_{SERIES_ID}_{YYYYMMDD}.json`
4. If manual download required: checks `data/user-inputs/chopped/` for file, warns if missing
5. Returns `LoadResult(series_id, status, obs_count, vintage_date, output_files)`

`L00` writes `data/raw-data/LOAD_LOG.json`:

```json
{
  "run_date": "2026-03-07T14:30:00Z",
  "results": [
    {
      "series_id": "S001",
      "status": "SUCCESS",
      "chopped_parsed": "parsed/S001_parsed.csv",
      "api_file": "api/FRED_INDPRO_20260307.json",
      "vintage_date": "2026-03-07",
      "obs_count": 1272
    }
  ]
}
```

### Phase 2: Processing (P## scripts)

**Purpose**: Construct, extend, validate, and format all data series.

**Input**: `data/user-inputs/` + `data/raw-data/`
**Output**: `data/final-data/`

Scripts in `scripts/processing/`:

| Script | Description |
|--------|-------------|
| `P00_process_all_data.py` | Orchestrator: discovers and runs all P## scripts in order |
| `P02_<sid>.py` | Processes a specific series — compact canonical form (e.g. `P02_S001.py`) |
| ... | One P## per series |

Each P## script:
1. Reads `series_registry.json` for construction steps and transforms
2. Loads parsed data from `data/raw-data/parsed/`
3. Loads API data from `data/raw-data/api/`
4. Loads research notes from `data/user-inputs/research/S###_research.json`
5. Executes construction steps in order, verifying each transform against the registry formula
6. Extends with API data using configured splice method
7. **Adds extension columns to `data_dict`**: For every extended series, the P## script must add both `S###-EXT` (raw API data from splice year onward) and `S###-F` (re-indexed API data overlapping with the previous subsource at the splice point) to the `data_dict` before writing chopped CSVs. Formula: `S###-F[t] = prev_subsource[splice_year] * (API[t] / API[splice_year])`
8. Validates against reference values
9. Writes to `data/final-data/series/S###_final.csv`
10. Writes Anu Chopped CSV to `data/final-data/chopped/`
11. Writes Anu Extenbook Excel to `data/final-data/extenbooks/`
12. **Returns result dict including `data_dict`** — a mapping of subseries IDs to pandas Series. This is consumed by the Visualization Export phase.

`P00` writes `data/final-data/PROCESS_LOG.json` (with SHA-256 hashes and timing per series) and `REPLICATION_REPORT.md`.

#### `data_dict` Return Contract

Every P## script **must** include `result["data_dict"] = data_dict` before returning. The `data_dict` maps subseries IDs (e.g., `"S026-A"`) to their pandas Series objects. The Visualization Export phase depends on this to produce chapter-level CSVs with aliased column names.

**Extension column requirement**: For extended series, `data_dict` must include both `S###-EXT` (raw API data) and `S###-F` (re-indexed extension data) in addition to the original subsources. These columns are written into the chopped CSV and consumed by the Shiny app for extension trace visibility.

**Registry completeness requirement**: The `SUBSOURCE_METADATA.json` generated during viz export depends on every subseries in `series_registry.json` having non-null `period`, `units`, and `name` fields. Missing fields cause degraded visualization labels (e.g., "?-?" instead of "1860-2010"). Agents must validate registry completeness before running the viz export.

### Phase 3: Validation (V## scripts)

**Purpose**: Verify all processed data against reference values, range checks, continuity constraints, and hash integrity before producing final outputs.

**Input**: `data/final-data/` (P## outputs)
**Output**: `data/final-data/VALIDATION_REPORT.json`

Scripts in `scripts/validation/`:

| Script | Description |
|--------|-------------|
| `V00_validate_all.py` | Orchestrator: discovers and runs all V## scripts in order |
| `V01_reference_values.py` | Compare outputs against published reference values |
| `V02_range_checks.py` | Verify all values fall within expected bounds |
| `V03_continuity.py` | Check year-over-year continuity (no unexplained jumps) |
| `V04_completeness.py` | Verify no missing years or unexpected NaN gaps |
| `V05_cross_series.py` | Validate cross-series consistency constraints |
| `V06_splice_quality.py` | Assess splice point transition quality for extended series |
| `V07_extension_overlap.py` | Verify extension overlap period correlation |
| `V08_hash_integrity.py` | SHA-256 hash verification of all input and output files |

Each V## script returns a `ValidationResult(script_id, status, checks_passed, checks_failed, details)`. `V00` aggregates results into `VALIDATION_REPORT.json`.

#### Independent Validation Anchors (recommended V04-generation design)

A V## that re-reads the same source the L## loader read and asserts `MAE ≈ 0` is a **round trip** — it proves the reshape plumbing, and is structurally blind to wrong-source and corrupt-source defects. For any project shipping published series, add an **independent-anchor** layer alongside the round-trip checks: assert **published** values (printed table or figure cells, reported statistics) the round trip cannot reach, plus a splice-continuity guard and grounded level-plausibility rules.

Implement it **once** in `lib/validation/` — an underscore-prefixed anchor lib the orchestrator does not auto-discover — driven by `validation.independent_anchors[]` and `validation.plausibility_rules[]` registry blocks, with a standalone suite runner that writes `ANCHOR_SUITE_REPORT.json`.

The three check types:

| Check | Asserts | Blind spot it closes |
|---|---|---|
| Independent anchor | A shipped value equals a **published** value the loader never read | Wrong source, corrupt source, silently substituted series |
| Splice continuity | The transition at a splice point stays within `max(3σ, 5%)` | Scale and unit breaks introduced by the extension |
| Level plausibility | Values sit inside a grounded, documented range for the concept | Magnitude errors (thousands vs millions, decimal vs percent) |

**Prove the checks by expected-red**: confirm each fires on a known defect *before* the defect is fixed. A check that has never gone red is an untested check.

#### Mutation harness (v4.2)

A validator that no longer bites is worse than none, and anchors decay silently as extension data shifts values on and off a tolerance boundary. The standard therefore prescribes a **project-root-parameterized, registry-driven mutation-testing harness** (`mutation_check.py`) so each project does not invent its own.

It injects three orthogonal corruptions into each series' *processed* output and asserts the **union** of Layer A (round-trip `V03_<sid>.run()`) and Layer B (the independent-anchor suite) catches each one:

| Mutation | Corruption | Probes |
|---|---|---|
| `scale_+1pct` | every `value` × 1.01 | uniform level bias (tolerance-boundary decay) |
| `shift_year_+1` | every `year` + 1 | temporal misalignment |
| `swap_2_mid` | swap two mid-region rows differing by >1% | internal value corruption |

A mutation is **CAUGHT** if either layer fires, **BLIND** if both stay green (nonzero exit), and **EXEMPT** only when the blindness is a documented structural exemption recorded in `mutation_exemptions.json` and cited per finding — for example a functional-curve series whose `year` is a point index, or a cross-sectional series whose `year` is a constant stamp. The harness first confirms the **unmutated baseline PASSES**; if it does not, the series is `NOT-RUNNABLE` and must never be certified, because its validators already fire on pristine data.

**Canonical safety**: build a throwaway project mirror under `tempfile` and redirect data reads/writes into it via the project-root environment variable, while validator *code* is imported from the canonical tree — the harness must never mutate real data. Projects with no anchor lib degrade gracefully to Layer-A-only.

```bash
python mutation_check.py --project-root <ROOT> --anchored           # all anchored series (release gate)
python mutation_check.py --project-root <ROOT> --series S214 S801    # scoped to touched series
python mutation_check.py --project-root <ROOT> --sample 20 --seed 7  # stratified sample
```

**Run it after any change to a loader, processor, validator or anchor lib, and in every release gate** — `--anchored` must be green (all CAUGHT or documented EXEMPT). The harness itself is project-provided, like the L##/P##/V## scripts; this SKILL.md specifies the contract it must satisfy.

### Phase 4: Manual Adjustment (M## scripts)

**Purpose**: Apply documented, justified manual adjustments to processed data when automated processing cannot fully replicate the original construction.

**Input**: `data/final-data/` (P## outputs, validated by V##)
**Output**: `data/final-data/` (adjusted files), `ADJUSTMENT_MANIFEST.json`

Scripts in `scripts/manual/`:

| Script | Description |
|--------|-------------|
| `M00_apply_all_adjustments.py` | Orchestrator: discovers and runs all M## scripts in order |
| `M01_adjust_[name].py` | Apply specific documented adjustment |
| ... | One M## per adjustment |

Every manual adjustment MUST be documented in `config/ADJUSTMENT_MANIFEST.json`:

```json
{
  "adjustments": [
    {
      "id": "M01",
      "series_affected": ["S001"],
      "description": "Correct splice discontinuity at 1947",
      "justification": "Original author applied manual correction per appendix note",
      "decision_ref": "<DECISION-ID>"
    }
  ]
}
```

### Phase 5: Exploration (E## scripts)

**Purpose**: Standalone exploration and analysis scripts that are never deleted. Used for ad-hoc investigation, sensitivity analysis, or alternative methodology exploration.

Scripts in `scripts/exploration/`:

| Script | Description |
|--------|-------------|
| `E01_explore_[topic].py` | Standalone exploration script |
| ... | Any number of E## scripts |

E## scripts are **not run by the orchestrator** (`replicate.py` does not call them). They are standalone, self-documenting scripts that agents or researchers run manually. They are preserved indefinitely as part of the research record.

### Phase 6: Visualization Export

**Purpose**: Produce downstream-ready output files (chapter CSVs, series catalog, per-figure CSVs) that visualization apps consume directly.

**Input**: Processing results (`data_dict` from each P## script) + `series_registry.json`
**Output**: `data/final-data/shiny/` and `data/final-data/figures/`

This phase runs automatically after Processing in `replicate.py`. It uses the `viz_column` alias from the registry to rename subseries IDs to semantic column names that visualization apps expect.

| Writer | Output | Description |
|--------|--------|-------------|
| `shiny_writer.py` | `shiny/chapter_NN.csv` | Wide CSV per chapter: Year + aliased columns |
| `shiny_writer.py` | `shiny/series_catalog.json` | Machine-readable series catalog for the viz app |
| `subsource_metadata_writer.py` | `shiny/SUBSOURCE_METADATA.json` | Per-column metadata + construction text for viz (see Anu Chopped v1.3) |
| `generate_shiny_subsources.py` | `shiny/SUBSOURCE_METADATA.json` | Per-subsource metadata with `is_extension: true` for extension columns; auto-copied to the project's visualization app catalogs directory |
| `figure_writer.py` | `figures/FigN.M.csv` | Per-figure CSV with transforms applied (HP filter, normal-capacity, etc.) |

#### Column Aliasing via `viz_column`

The registry supports a `viz_column` field (also called `shiny_column` in existing implementations) at two levels:

- **Series level** (for single-column composites): `series.S001.viz_column = "IndProd"`
- **Subseries level** (for multi-column figure series): `series.S026.subseries.S026-A.viz_column = "rcorp"`

The visualization export writer reads `data_dict`, looks up each subseries's `viz_column` alias, and writes the chapter CSV with those aliases as column headers. Only aliased columns are included — raw subseries IDs are omitted from the chapter CSV.

---

## Inputs

Everything a replication run reads. Paths are relative to the replicator package root (see Folder Structure below).

| Input | Path | Required |
|-------|------|----------|
| Series registry | `Technical/series_registry.json` (canonical) with `config/series_registry.json` as the package mirror | Yes — the single source of truth |
| Chopped input CSVs | `data/user-inputs/chopped/` | Yes — read-only during replication |
| Research JSONs | `data/user-inputs/research/S###_research.json` | Yes — P## scripts load them for context |
| Provenance material | `data/user-inputs/provenance/` (DPRs, citations, methodology) | Yes |
| API configuration | `config/api_config.json` (endpoints, rate limits) | Yes for API-extended series |
| API keys | `config/api_keys.env`, copied from `config/api_keys.env.example` | Conditional — a missing key skips the affected series (PARTIAL), it never crashes the run |
| Validation tolerances | `config/validation_config.json`, `validation/tolerance_config.json` | Yes |
| Reference values | `validation/reference_values/S###_reference.json` | Yes for any series with published benchmarks |
| Expected checksums | `validation/expected_checksums.json` | Yes — consumed by `V08_hash_integrity.py` |
| Pinned dependencies | `requirements.txt` | Yes |

---

## Outputs

| Output | Path | Written by |
|--------|------|-----------|
| Parsed input CSVs | `data/raw-data/parsed/S###_parsed.csv` | L## |
| Raw API responses (vintage-dated) | `data/raw-data/api/{API}_{SERIES_ID}_{YYYYMMDD}.json` | L## |
| Load log | `data/raw-data/LOAD_LOG.json` | L00 |
| Final per-series CSVs | `data/final-data/series/S###_final.csv` | P## |
| Anu Chopped CSVs | `data/final-data/chopped/` | P## via `chopped_writer.py` |
| Anu Extenbook workbooks | `data/final-data/extenbooks/` | P## via `extenbook_writer.py` |
| Chapter-level databases | `data/final-data/combined/` | P## |
| Visualization export | `data/final-data/shiny/` — `chapter_NN.csv`, `series_catalog.json`, `SUBSOURCE_METADATA.json` | Phase 6 writers |
| Per-figure CSVs | `data/final-data/figures/FigN.M.csv` | `figure_writer.py` |
| Process log (SHA-256 hashes + timing) | `data/final-data/PROCESS_LOG.json` | P00 |
| Replication report | `data/final-data/reports/REPLICATION_REPORT.md` | P00 |
| Validation report | `data/final-data/VALIDATION_REPORT.json` | V00 |
| Adjustment manifest | `config/ADJUSTMENT_MANIFEST.json` | Authored alongside each M## script |
| Provenance index | `provenance/provenance_index.json` | `replicate.py --provenance` |
| Decision and assumption records | `docs/DECISION_LOG.md`, `docs/ASSUMPTIONS.md` | Agent, during construction |
| The scripts themselves | `scripts/loading/`, `scripts/processing/`, `scripts/validation/`, `scripts/manual/`, `scripts/exploration/` | Agent (from `anu-scaffold` stubs) |

---

## Folder Structure

```
ANU_REPLICATOR_v2.0.0/
+-- README.md                           # Complete instructions
+-- VERSION                             # "2.0.0"
+-- requirements.txt                    # Pinned Python dependencies
+-- replicate.py                        # Master orchestrator (runs L00 then P00)
+--
+-- config/
|   +-- series_registry.json            # THE single source of truth
|   +-- api_config.json                 # API endpoints, rate limits
|   +-- api_keys.env.example            # Template for API keys
|   +-- validation_config.json          # Tolerance thresholds
+--
+-- data/
|   +-- user-inputs/                    # Human-provided, READ-ONLY during replication
|   |   +-- README.md
|   |   +-- chopped/                    # Original Chopped CSVs
|   |   +-- provenance/                 # DPRs, citations, methodology
|   |   +-- research/                   # S###_research.json files
|   |   +-- INPUT_MANIFEST.md
|   +-- raw-data/                       # L## output, never hand-edit
|   |   +-- README.md
|   |   +-- api/                        # Raw API responses (vintage-dated)
|   |   +-- parsed/                     # Parsed Chopped CSVs
|   |   +-- LOAD_LOG.json
|   +-- final-data/                     # P## output, the deliverables
|       +-- README.md
|       +-- series/                     # Individual series CSVs
|       +-- chopped/                    # Regenerated Chopped CSVs
|       +-- extenbooks/                 # Generated Extenbook Excel files
|       +-- combined/                   # Chapter-level databases
|       +-- shiny/                      # Visualization export (chapter CSVs + catalog + SUBSOURCE_METADATA.json)
|       +-- figures/                    # Per-figure CSVs with transforms applied
|       +-- reports/                    # REPLICATION_REPORT.md
|       +-- logs/                       # Timestamped logs
|       +-- PROCESS_LOG.json
+--
+-- scripts/
|   +-- loading/                        # L00..L##
|   +-- processing/                     # P00..P##
|   +-- validation/                     # V00..V08
|   +-- manual/                         # M00..M##
|   +-- exploration/                    # E## (standalone, never deleted)
+--
+-- lib/                                # Shared library
|   +-- paths.py                        # Dynamic path resolution (pathlib)
|   +-- config_loader.py               # Load and validate series_registry.json
|   +-- registry_reader.py             # Query helper functions
|   +-- data/                           # cached-API readers, data-repository checkout loader, fetchers
|   +-- transforms/                     # reindex, splice, aggregate, filters
|   +-- validation/                     # benchmark validators, independent-anchor lib, dimensional checks
|   +-- io/                             # chopped_writer, extenbook_writer, shiny/figure writers, reporting
+--
+-- validation/
|   +-- reference_values/               # S###_reference.json per series
|   +-- expected_checksums.json
|   +-- tolerance_config.json
+--
+-- provenance/
|   +-- provenance_index.json           # Provenance index (by_source, by_api, by_series with lineage chains)
+--
+-- docs/
    +-- DECISION_LOG.md                 # <DECISION-ID> decision records (e.g. ADR-0007)
    +-- ASSUMPTIONS.md                  # ASM-D/M/R category assumption records
```

---

## Master Orchestrator (replicate.py)

```
python replicate.py                      # Full run: L00 → P00 → V00 → M00
python replicate.py --load-only          # Just loading phase
python replicate.py --process-only       # Just processing (assumes raw-data exists)
python replicate.py --validate-only      # Just validation (assumes final-data exists)
python replicate.py --skip-validation    # Run L00 → P00 → M00, skip V00
python replicate.py --skip-manual        # Run L00 → P00 → V00, skip M00
python replicate.py --manual-only        # Just manual adjustments (assumes validated data)
python replicate.py --full               # Full run including viz export and ledger
python replicate.py --provenance         # Generate/update provenance_index.json
python replicate.py --series S001 S002   # Specific series only
python replicate.py --chapter 2          # All series in chapter
python replicate.py --dry-run            # Verify inputs, don't fetch APIs
python replicate.py --report             # Generate report from existing outputs
```

### Console Output Format

The orchestrator prints a detailed banner, per-series construction trees, and a summary table. See the Anu Framework plan document for the full console output specification.

Key elements:
- API key status check at startup
- Input file verification
- Per-series: subsource tree, construction verification, extension fetch, validation, status
- Summary: SUCCESS / PARTIAL / NO EXTENSION / FAILED counts
- Output file listing

---

## Dynamic Filepath Handling (lib/paths.py)

All paths use `pathlib.Path` relative to the package root:

```python
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
USER_INPUTS = ROOT / "data" / "user-inputs"
RAW_DATA    = ROOT / "data" / "raw-data"
FINAL_DATA  = ROOT / "data" / "final-data"
CONFIG      = ROOT / "config"
REGISTRY    = CONFIG / "series_registry.json"

def ensure_dirs():
    for d in [RAW_DATA / "api", RAW_DATA / "parsed",
              FINAL_DATA / "series", FINAL_DATA / "chopped",
              FINAL_DATA / "extenbooks", FINAL_DATA / "combined",
              FINAL_DATA / "shiny", FINAL_DATA / "figures",
              FINAL_DATA / "reports", FINAL_DATA / "logs"]:
        d.mkdir(parents=True, exist_ok=True)
```

---

## Error Handling

| Situation | Behavior |
|-----------|----------|
| API timeout | Retry 3x with exponential backoff, then mark PARTIAL |
| API key missing | Skip API-dependent series, mark PARTIAL with reason |
| Input file missing | Mark series FAILED with exact expected path |
| Validation failure | Series completes but flagged with specific failing checks |
| Manual download needed | Check if file exists, warn if not |
| Extension doesn't reach present | Print WARNING with reason and how many years short |
| Unicode encoding error (Windows) | See Platform Encoding Safety below |

### Platform Encoding Safety

On Windows, the default console encoding is cp1252, which cannot display many Unicode characters. Agents must:

- Avoid Unicode symbols in `notes`, `steps`, and strings printed via `pprint()` — use `'-'` instead of `'\u2212'` (Unicode minus), `'lambda'` instead of `'\u03bb'`
- Use `encoding='utf-8'` when writing text files (CSVs, reports, logs)
- If a `UnicodeEncodeError` occurs during console output, the data files are usually fine — fix the offending string and re-run

---

## Cross-Chapter Dependencies

When a P## script needs data from another chapter (e.g., Ch10's P18 loads Ch7's S215 parsed data, Ch10's P25 loads Ch6's S105 final data), follow these rules:

1. **Use `load_parsed()`** with the dependency series ID — the function resolves the path regardless of which chapter the series belongs to
2. **Document dependencies** in the processing script's docstring: `"Depends on: S215 (Ch7), S105 (Ch6)"`
3. **Record in the registry** using the `source_series` field: `"source_series": ["S215", "S105"]`
4. **Pipeline ordering**: The loading phase for the dependency chapter must have run before the dependent chapter's processing phase. The pipeline should validate this.
5. **Cross-chapter dependencies do not require re-running the dependency chapter** — only the parsed CSVs need to exist in `data/raw-data/parsed/`

---

## Concurrent Series (CS) in Processing Scripts

When a series is a **ratio or rate**, its P## script must also extract the **level-data components** (numerator and denominator) as Concurrent Series (CS) columns. This is defined by the `concurrent_series` block in `series_registry.json`.

**Pattern for P## scripts:**

1. Define a `CS_COLUMN_MAP` dict alongside the standard `COLUMN_MAP`, mapping CS IDs (e.g., `CS026-N`) to their source table columns
2. After the standard extraction loop, iterate over `CS_COLUMN_MAP` and extract each component using the same combined/raw fallback logic
3. Add CS columns to `data_dict` — they will be included in the chopped CSV automatically by `chopped_writer`

**Example (P09 for S026):**
```python
CS_COLUMN_MAP = {
    "CS026-N":  {"table": "S208", "raw": "S208AE", "combined": "S208AE_COMBINED", "label": "Pcorp"},
    "CS026-D":  {"table": "S208", "raw": "S208AT", "combined": "S208AT_COMBINED", "label": "KNCcorp"},
}
```

CS columns are transparent to existing subsource views (filtered out by `is_component: true` flag) and only shown in the "Show Components" view mode.

---

## Registry Sync Protocol

The series registry exists in two locations:

| Location | Role | Read By |
|----------|------|---------|
| `Technical/series_registry.json` | **Canonical** — the single source of truth | Ledger generator, agents, documentation |
| `config/series_registry.json` | **Mirror** — copy inside the Replicator package | `config_loader.py` (with fallback to canonical) |

**Best practice**: Always modify `Technical/series_registry.json`. The Replicator's `lib/paths.py` resolves the canonical path, so `replicate.py` reads from it directly. The `config/` mirror exists for self-contained package distribution. After modifying the canonical registry, copy to `config/` to keep them in sync, or rely on the fallback path resolution.

---

## Agent Orientation

Every folder has a `README.md` explaining:
1. What this folder contains
2. What puts files here (which script, which phase)
3. What reads from here
4. Whether contents are human-provided or machine-generated
5. Whether contents should be edited by hand

---

## Naming Convention for Scripts

| Pattern | Phase | Example |
|---------|-------|---------|
| `L00_load_all_data.py` | Loading orchestrator | Always L00 |
| `L01_<sid>.py` | Loading script (compact form) | `L01_S001.py` |
| `P00_process_all_data.py` | Processing orchestrator | Always P00 |
| `P02_<sid>.py` | Processing script (compact form) | `P02_S001.py` |
| `V00_validate_all.py` | Validation orchestrator | Always V00 |
| `V{NN}_{check_name}.py` | Validation script | `V01_reference_values.py` |
| `M00_apply_all_adjustments.py` | Manual adjustment orchestrator | Always M00 |
| `M{NN}_adjust_{name}.py` | Manual adjustment script | `M01_adjust_splice_correction.py` |
| `E{NN}_explore_{topic}.py` | Exploration script (standalone) | `E01_explore_alternative_splice.py` |

The phase prefix carries the role and the number determines execution order; L01/P02/V03 per-series scripts use the compact `<prefix>_<sid>.py` form (see Canonical Script Naming above). Orchestrators, validation checks, manual adjustments and exploration scripts keep descriptive names, since they are not per-series.

---

## Commands

| Command | Description |
|---------|-------------|
| `/anu-replicator init [project]` | Scaffold replicator package structure |
| `/anu-replicator bundle [chapter]` | Bundle user-inputs for a chapter |
| `/anu-replicator create-loader [series_id]` | Generate L## script for a series |
| `/anu-replicator create-processor [series_id]` | Generate P## script for a series |
| `/anu-replicator run` | Execute replicate.py |
| `/anu-replicator run --load-only` | Execute loading phase only |
| `/anu-replicator run --process-only` | Execute processing phase only |
| `/anu-replicator validate` | Verify package completeness |

---

## Templates

Two templates ship with this skill:

- `templates/L_SCRIPT_TEMPLATE.py` — Loading script template
- `templates/P_SCRIPT_TEMPLATE.py` — Processing script template

The orchestrator (`replicate.py`) and the package README have **no shipped
template**; write them per the "Orchestrator" and "Public Distribution
Requirements" sections above, which specify what each must contain.
`anu-scaffold` ships the Jinja2 stub generators for L01/P02/V03 —
see `skills/anu-scaffold/templates/`.

---

## Integration with Anu Framework

| Skill | Relationship |
|-------|-------------|
| **Anu Research** | research.json files bundled in `data/user-inputs/research/` |
| **Anu Ingestion** | series_registry.json and DPRs bundled in `data/user-inputs/` |
| **Anu Extension** | Extension methodology defined by Extension skill, implemented in P## scripts |
| **Anu Chopped** | P## scripts write Chopped CSVs using `chopped_writer.py` |
| **Anu Extenbook** | P## scripts write Extenbook Excels using `extenbook_writer.py` |
| **Anu Visualize** | Viz export writes chapter CSVs, catalog, and `SUBSOURCE_METADATA.json` to `data/final-data/shiny/`; auto-copies to the project's visualization app catalogs directory; downstream R Shiny app reads from there |
| **Anu Figure** | Figure export writes per-figure CSVs with transforms to `data/final-data/figures/` |
| **Anu Scaffold** | Stage 5 sub-skill — renders the L01/P02/V03 stubs these scripts grow from |
| **Anu Review** | D8 Replicator Scripts dimension scores script existence and correctness |
| **Anu Build** | Orchestrator — Replicator is Stage 5; the stage gate is checked before Stage 6 |

---

## Acceptance Gates

A replicator package is accepted when:

- [ ] `python replicate.py` completes end to end (L00 → P00 → V00 → M00) on a clean checkout
- [ ] Every L## returns SUCCESS, or a PARTIAL with the reason recorded in `LOAD_LOG.json`
- [ ] Every P## sets `result["data_dict"]` before returning
- [ ] For every extended series, `data_dict` and the chopped CSV contain both `S###-EXT` and `S###-F`
- [ ] Every subseries in the registry has non-null `period`, `units`, and `name` before the viz export runs
- [ ] `VALIDATION_REPORT.json` exists and records the V01–V08 results
- [ ] `V08_hash_integrity.py` passes against `validation/expected_checksums.json`, and `PROCESS_LOG.json` carries a SHA-256 per output
- [ ] Every manual adjustment has an entry in `config/ADJUSTMENT_MANIFEST.json` with a justification and a `decision_ref`
- [ ] No synthetic, estimated, interpolated, or placeholder values anywhere — unavailable series are marked `data_unavailable`
- [ ] All paths resolve through `lib/paths.py` (`pathlib`); no absolute paths
- [ ] Canonical registry and the `config/` mirror agree
- [ ] For public release: README covers prerequisites, API keys with free registration links, quick start, data-sources table and license; `.gitignore` excludes `api_keys.env`, `data/raw-data/api/`, `__pycache__/`
- [ ] Per-series L01/P02/V03 filenames use the compact canonical form (`anu-doctor` P02 passes)
- [ ] Where the project ships published series: an independent-anchor layer exists in `lib/validation/`, its checks have each been proved by expected-red, and `ANCHOR_SUITE_REPORT.json` is green
- [ ] The mutation harness is green under `--anchored` — every mutation CAUGHT or documented EXEMPT, no series left BLIND or NOT-RUNNABLE

`anu-review` dimension D8 (Replicator Scripts) scores script existence and correctness against these.

---

## Documentation Cascade Writes

| Cascade File | Trigger | Content Written |
|-------------|---------|-----------------|
| `STEP_LOG.jsonl` | Every phase completion (L00, P00, V00, M00) | `{phase, timestamp, status, series_count, success_count, partial_count, failed_count}` |
| `NARRATIVE.md` | Every full or partial run | Human-readable summary of run results, per-series status, and issues encountered |
| `ANU_LEDGER.json` | Full run completion | Patch: `replication_coverage` updated with per-series status and hash integrity |

Regenerate the Ledger after any full run (`python replicate.py --ledger` or `/anu-ledger generate`); `LOAD_LOG.json` and `PROCESS_LOG.json` are written by the orchestrators themselves.

---

## Anti-Patterns

| # | DO NOT | Consequence |
|---|--------|-------------|
| 1 | Hand-edit anything under `data/raw-data/` | It is L## output; the edit is destroyed on the next run and the hash audit trail becomes a lie |
| 2 | Write into `data/user-inputs/` during a run | Those are the human-provided originals; replication must be read-only against them |
| 3 | Hardcode an absolute path | The package stops being self-contained; resolve through `lib/paths.py` |
| 4 | Fill a data gap with an estimated trend, an interpolation, or random noise | Fabricated data. Mark the series `data_unavailable` and leave the CSV empty |
| 5 | Apply a manual adjustment without an `ADJUSTMENT_MANIFEST.json` entry | An undocumented, unreproducible change to published numbers |
| 6 | Delete E## exploration scripts during cleanup | They are preserved indefinitely as part of the research record |
| 7 | Return from a P## script without `data_dict` | The visualization export has nothing to write for that series |
| 8 | Emit only the composite column for an extended series | The extension is invisible downstream; the app cannot draw a separate trace |
| 9 | Print Unicode symbols (minus sign, Greek letters) to the console | `UnicodeEncodeError` on Windows cp1252; use `'-'` and `'lambda'` |
| 10 | Commit `api_keys.env` or the raw API cache | Secret leak and repository bloat; ship `api_keys.env.example` only |
| 11 | Edit `config/series_registry.json` instead of the canonical registry | The two copies drift and the run silently uses stale config |
| 12 | Abort the whole run because one API key is missing | Graceful degradation is the contract: skip the affected series, mark PARTIAL, continue |
| 13 | Name a per-series script `L01_S001_load.py` / `P02_S001_construct.py` / `V03_S001_validate.py` | Non-canonical; `anu-doctor` P02 fails on the suffixed form |
| 14 | Ship a V## that only round-trips the source the loader read | It proves the plumbing and is blind to wrong-source and corrupt-source defects; add an independent-anchor layer |
| 15 | Certify a series whose validators have never been proved by expected-red or run under the mutation harness | A validator that no longer bites reads exactly like a validator that passes |

---

## Data Repository Integration

The Replicator does not check out shared data-repository sources itself — `anu-ingestion` owns that step. What it owns is the **loader contract** on top of a checkout: an L## script that consumes a data-repository source reads it through the canonical checkout loader in `lib/data/`, never from the repository's own tree, so every construction is hash-stamped against the version recorded in the DPR.

- L## loaders import that helper; P## processors never bypass it.
- Failure modes are explicit: a missing provenance file is an error, a hash mismatch is a drift error, an expired checkout is a logged warning.
- A project-local API client that duplicates a data-repository collector is an anti-pattern — add the source to the repository instead.

---

## Anu Framework Context

- **Pipeline Stage**: 5 (REPLICATION)
- **Upstream**: Stage 1 Research, Stage 2 Adequacy, Stage 3 Ingestion, Stage 4 Extension
- **Downstream**: Stage 6a Output (Chopped), Stage 6b Output (Extenbook), Stage 7 Review
- **Adequacy Relevance**: L4 (Construction Logic) — replicator implements the logic L4 validated
- **Key Handoff**: Produces all data outputs consumed by Chopped (validation), Extenbook (generation), Shiny (visualization)

## Documentation Contract

| Aspect | Detail |
|--------|--------|
| **Creates** | L##, P##, V##, M## scripts, E## exploration scripts, all data outputs (Chopped CSVs, Extenbooks, final CSVs, chapter CSVs, figure CSVs, series catalog, SUBSOURCE_METADATA.json), VALIDATION_REPORT.json, ADJUSTMENT_MANIFEST.json, provenance_index.json, DECISION_LOG.md, ASSUMPTIONS.md |
| **Expects** | `series_registry.json`, `S###_research.json`, Chopped input CSVs in `data/user-inputs/chopped/` |
| **Must Update on Completion** | `LOAD_LOG.json` and `PROCESS_LOG.json` are auto-generated. Regenerate Ledger via `python replicate.py --ledger` or `/anu-ledger generate` |

---

## Version History

- **v1.0** (January 2026) - Initial release
- **v2.0** (March 2026) - Two-phase architecture, visualization export phase, data_dict contract
- **v2.1** (March 2026) - Added cross-chapter dependencies, platform encoding safety, registry sync protocol; rewrote L/P script templates to match actual implementation patterns
- **v2.2** (March 2026) - Added SUBSOURCE_METADATA.json to Visualization Export phase; added registry completeness requirement for viz export
- **v2.3** (March 2026) - Added extension column requirement (S###-EXT + S###-F) in data_dict and chopped CSVs; added generate_shiny_subsources.py to Visualization Export; documented automatic copy to ShinyApp catalogs
- **v2.4** (March 2026) - Generalized: replaced project-specific catalog paths with configurable directory references
- **v2.5** (March 2026) - Added Concurrent Series (CS) processing pattern: CS_COLUMN_MAP convention, level-data extraction from Tier 2 tables, integration with chopped_writer
- **v2.6** (March 2026) - Minor refinements
- **v3.0** (April 2026) - Four-phase architecture (L→P→V→M): added V## validation scripts (V01-V08), M## manual adjustment scripts with ADJUSTMENT_MANIFEST.json, E## exploration scripts, SHA-256 hash audit trail in PROCESS_LOG, new CLI flags (--validate-only, --skip-validation, --full, --manual-only, --skip-manual, --provenance), provenance_index.json, DECISION_LOG.md, ASSUMPTIONS.md
- **v3.1** (May 2026) - Prescribes a `lib/` shared-helpers layout: `lib/data/` (cached-API readers for national-accounts, labour-statistics and central-bank schemas), `lib/transforms/` (book-column loaders, splicing, reindexing helpers), `lib/validation/` (benchmark validators and dimensional-consistency checks), `lib/io/` (Parquet/CSV writers, hash audit). Cross-series patterns now live in one canonical place instead of being re-implemented per series. Aligns with `anu-architecture` v2.1 cache-schema documentation.
- **v4.0** (May 2026) - Rewritten to the Anu Framework v12.0 common template. Added Stage Position (Stage 5 — REPLICATION), machine-listed input and output tables, Acceptance Gates, Documentation Cascade Writes (STEP_LOG + NARRATIVE + LEDGER), Anti-Patterns table. Renumbered pipeline stage references to the v12.0 scheme. All substantive content preserved.
- **v4.1** (July 2026) - Added the Independent Validation Anchors design to Phase 3: the `lib/validation/` anchor-lib pattern (independent published-value anchors + splice continuity + level plausibility, each proved by expected-red) that breaks the tautological round-trip validator. Additive.
- **v4.2** (2026-09-05) - Documented the **Canonical Script Naming** rule (compact `L01_<sid>.py` / `P02_<sid>.py` / `V03_<sid>.py`; suffixed forms are non-canonical and fail `anu-doctor` P02) and the **mutation-testing harness** contract (`mutation_check.py`): three orthogonal corruptions — `scale_+1pct`, `shift_year_+1`, `swap_2_mid` — asserted against the union of round-trip and anchor-suite validation, with CAUGHT / BLIND / EXEMPT / NOT-RUNNABLE verdicts, documented structural exemptions, and tempfile-mirrored canonical safety. Corrected the architecture heading to Four-Phase, updated the `lib/` tree to the v3.1 layout, corrected the Pipeline Context stage numbering to Stage 5, and added Documentation Cascade Writes plus a Data Repository Integration section. `part-of` raised to Anu Framework v12.3.

---

## Canonical References

- [`ANU_FRAMEWORK_GLOSSARY.md`](../../docs/ANU_FRAMEWORK_GLOSSARY.md) — shared vocabulary for all framework terms.
- [`SERIES_REGISTRY_SCHEMA.md`](../../docs/SERIES_REGISTRY_SCHEMA.md) — the formal `series_registry.json` schema.

---

*Part of the Anu Framework v12.3 — Self-Contained Replication Package*
