---
name: anu-visualize
version: "6.1"
description: "Interactive visualization standard supporting R Shiny + Plotly and Plotly Dash. Registry-driven multi-source charts with chopped data, methodology panels, author quotes, extension data, dual-axis support, L00/P00 data pipeline, a shared R/Python data-loader contract, and 8-check startup validation. Use when building, configuring, or reviewing data visualization apps."
when-to-use: "User needs to build interactive visualizations, create Plotly Dash charts, or configure R Shiny data apps"
search-hints: "visualize plotly visualization chart interactive dashboard app data plot shiny dash loader contract extension status"
argument-hint: "[action] [target]"
allowed-tools: Read, Write, Grep, Glob, Bash
requires: anu-chopped, anu-replicator
part-of: Anu Framework v12.3
---

### Execution and evidence requirements

This edition is Anu Framework 12.3. Resolve versions from docs/SKILL_VERSION_MATRIX.md and docs/ANU_FRAMEWORK_OVERVIEW.md, and implementation from the shipped schema and executables. Historical version entries describe their original releases.

Retain actual model identity, non-authorship, original-source reading, rendered-page review and exact-byte evidence. Missing independent evidence remains UNVERIFIED; repeated author checks do not establish independence. No score alone establishes certification. STEP_LOG changes use anu-build/lib/cascade.py::append_step_log; never bypass its lock or pre-hash check.

Inputs are read-only originals. Missing values, unavailable sources and unsupported layouts stay explicit. Never synthesize observations or substitute proxies silently. Units, source/version hashes, transformations and per-subseries labels must trace through the registry to every output. Preserve failed attempts and prior artifacts. Changes to validated bytes require renewed evidence.

Local preparation does not authorize email, upload, push, deploy or external deposit. Explicit owner instruction is required for each outbound scope. Record preparation separately from dispatch. Public exports require a reviewed inventory and applicable rights, exclude unpublished series and arms, and distinguish code licensing from data/source rights.

Choose loader by declared wide/long format; skip the metadata row only for wide data. Test partial extension status before its nonpartial parent; retain partial status. Exclude retired and publish:false series/arms from public views/downloads. Derived/source-study semantics come from fields. Quotes require verified source ledger. Empty filters show a message; the legacy <70% range rule has no verified general interpretation and must not silently remove series without a declared project decision.

# Anu Visualize v6.1

*Renamed from Anu Shiny v4.3. Supports both R Shiny + Plotly and Plotly Dash frameworks.*

Interactive visualization for data construction projects. The app is registry-driven: all trace labels, colors, metadata panels, and construction details come from canonical JSON files (series catalog, subsource metadata, series linkage, and optionally project-specific files like author quotes).

## Chopped format handling

The data loader reads `chopped_format` from `series_registry.json` (`"wide"` by default, `"long"` as the alternative — see `anu-chopped/SKILL.md` § Format Selection) and pivots long-form data to wide internally for plotting. Project authors pick the form once, at registry-construction time; the visualization layer accepts both. `anu-doctor` P04 is format-aware and validates the chopped CSVs against the declared form.

---

## Stage Position

**Stage 7 (VISUALIZATION)** — the interactive app and figure export, run after the Stage 6 output formats and before Stage 8 distribution. (Older framework revisions numbered this work "5b VIZ EXPORT + 6 VIZ".)

- **Upstream**: the output-format artifacts — chopped CSVs, catalogs, `SUBSOURCE_METADATA.json`
- **Downstream**: `anu-review` D10 Viz Integration & Quality
- **Adequacy Relevance**: L5 (Validation Data) — the app enables visual validation against the author's published figures

---

## Supported Frameworks

| Framework | Language | Use Case | Example |
|-----------|----------|----------|---------|
| **R Shiny + Plotly** | R | Full-featured data exploration with methodology panels | reference implementation, `ShinyApp` |
| **Plotly Dash** | Python | Lightweight visualization, Python-native projects | reference implementation, `ANU_VIZ` |

The standard is framework-agnostic — the same canonical JSON files, data pipeline, and quality checklist apply regardless of framework choice.

---

## Application Structure

```
Technical/ShinyApp/                    # (R Shiny variant)
+-- app.R                              # Main Shiny app (UI + server logic)
+-- global.R                           # Global setup, library loads
+-- [PROJECT].Rproj                    # RStudio project file
+-- L00.py                             # Master data loader orchestrator
+-- P00.py                             # Master data processor orchestrator
+-- R/
|   +-- data_loader.R                  # Load all JSON/CSV data at startup
|   +-- chart_builder.R               # Plotly chart construction
|   +-- helpers.R                      # safe_field(), safe_str(), UI helpers
|   +-- validate_data.R               # Startup data integrity checks
|   +-- config.R                       # Path resolution ([PROJECT]_PATHS)
|   +-- data_loader_standards.R        # Loading standards/conventions
|   +-- logger.R                       # Structured logging
+-- scripts/
|   +-- loading/                       # Per-chapter loader scripts (L01-L##)
|   +-- processing/                    # Per-chapter processor scripts (P01-P##)
+-- config/
|   +-- app_config.json                # Color palettes, figure registries
+-- data/
|   +-- [SOURCE]/                      # Project-specific absorbed data
|       +-- catalogs/                  # Canonical JSON metadata files
|       +-- chapter_XX_extended.csv    # Wide-format chapter data
|       +-- DATA_MANIFEST.json         # SHA-256 manifest
+-- tests/                             # Validation scripts
+-- logs/                              # Runtime log files
+-- docs/                              # Series mapping documentation
```

---

## Canonical Data Files (Single Sources of Truth)

| File | Purpose | Key Fields |
|------|---------|------------|
| `DEFINITIVE_SERIES_CATALOG.json` | Master series metadata | series_id, name, chapter, figure_ids, time_period, extension_status, subsource_ids |
| `SUBSOURCE_METADATA.json` | Per-subsource metadata | subsource_id, column_name, source_name, source_text, source_url, period, role, is_construction_member, is_extension, parent_series |
| `FIGURE_SERIES_LINKAGE.json` | Figure-to-series-to-data mapping | figure_id, chapter, page_number, full_caption, figure_variables, linked_series, data_columns, axis specs, year_range |
| `[PROJECT]_QUOTES_MASTER.json` | Author quotes organized by chapter/figure (optional) | quotes_by_chapter, page_number, text, topic_tags |
| `config/app_config.json` | App configuration | color_palettes, figure_column_map, figure_file_registry, figure_cross_chapter, figure_highlight_series |

`SUBSOURCE_METADATA.json` is the per-subseries metadata file. Projects that adopted the v6.1 subseries-wide renaming call the same artifact `SUBSERIES_METADATA.json`; the two names denote one file, and a project must use exactly one of them consistently across its catalogs, writers and validators.

### Data Loader Contract (R and Python)

Both the R and the Python data loaders MUST implement these rules identically — a chart that differs between the two front-ends is a loader-parity bug, not a rendering preference:

1. **Registry as primary source**: read `series_registry.json` directly. The registry is the single source of truth; catalogs are built from it, never the other way round.
2. **Derive `extension_status`** — never read it as a stored field. The canonical derivation (see `SERIES_REGISTRY_SCHEMA.md`):
   - `status` contains `validated_book_and_extension` AND `extension` != null → `"extended"`
   - `extension` != null AND `status` == `book_period_validated` → `"extended"`
   - `status` == `book_period_validated` AND `extension` == null → `"verified"`
   - `status` contains `partial` → `"partial"`
   - `status` == `benchmark_only_matrix_derived` → `"calculated"`
   - `status` == `data_unavailable` → `"not_applicable"`
   - `status` == `study_complete` → `"study_complete"`
   - otherwise → `"conceptual"`
3. **Map `year_range`**: registry `year_range` `[start, end]` → catalog `time_period_start` / `time_period_end`.
4. **Use canonical field names**: `figures` (not `figure_ids`), `subseries` (not `subsources`). Fall back with a deprecation warning: `meta.get("figures", meta.get("figure_ids", []))`.
5. **Chopped CSV loading**: use the `skip=1` convention — Row 1 is metadata, Row 2 is headers, Row 3 onward is data.
6. **Path resolution**: all paths resolve relative to the project's `Technical/` root, per the canonical directory layout in `anu-build/SKILL.md`.

Implement the derivation once per language — a shared registry-utility module on the Python side and its R equivalent — rather than inlining the branch table in each chart builder.

Statuses the derivation does not name (for example `theoretical_validated` and `extension_only_validated`, from the enforced status taxonomy in `anu-ingestion/SKILL.md`) fall through to `"conceptual"`; label them from `validation_class` where the registry supplies it, and never present them as book-period-verified.

### JSON Loading Rules

ALL `fromJSON()` calls MUST use `simplifyVector = FALSE` and `simplifyDataFrame = FALSE` to prevent jsonlite from converting nested lists to atomic vectors.

### figure_column_map.json Loading

Supports two JSON formats:
- **Wrapped format**: `{ "figure_column_map": { "Fig2.1": [...], ... } }`
- **Flat format**: `{ "Fig2.1": [...], ... }`

Uses dual-path resolution, checking `[PROJECT]_PATHS$anu_visualize` first (ANU_REPLICATOR output), then `[PROJECT]_PATHS$catalogs` (app catalogs).

---

## Chart Types

### 1. Chopped Chart (`build_chopped_chart`)
Multi-source chart for series with subsource breakdowns. Each subsource gets its own trace with descriptive labels.

### 2. Time Series Chart (`build_time_series_chart`)
Standard time series from extended chapter CSVs. Supports single and multi-column figures.

### 3. Sector Overlay Chart
For figures with >10 series: semi-transparent gold traces with a bold white highlight series.

### 4. Scatter Chart (`build_scatter_chart`)
Log-log scatter plots with 45-degree reference lines.

### 5. Dual-Axis Support
Subsources are grouped by units. When two distinct unit types are detected, a secondary Y-axis is added.

---

## UI Panels

### Methodology Panel
Book figure reference, construction formula (LaTeX), HP filter lambda, source documents, construction narrative.

### Author Quotes Panel
Quotes from the project's quotes master JSON with page references.

### Extension Panel
Extension status, pull date, and API sources.

### Data Table
Interactive table with CSV download functionality.

### Series Browser
Browse all series by chapter with summary cards.

---

## View Modes

| Mode | Filter Logic | Shows |
|------|-------------|-------|
| Full View | Show composite + all segments | Default: everything |
| All Sources | All segment columns | Every subsource trace + composite overlay |
| Final Series | Composite column only | Single final series line |
| Author Construction | `is_construction_member == true` | Only author's original subsources |
| Final Extension | `is_extension == true` | Only extension data |
| Individual | Match by subsource ID | User-selected subsources |
| Show Components | `is_component == true` | Concurrent Series (CS) level-data inputs on dual Y-axis |

### Anti-Patterns (DO NOT)

- DO NOT check `api` field to determine if something is an extension — use `is_extension` boolean
- DO NOT use `source_name` string matching to categorize subsources
- DO NOT default to showing all subsources when a filter returns empty — show informational message
- DO NOT mix CS component columns with regular subsource columns in standard view modes

---

## Safe Field Access Pattern

All field accesses in UI rendering MUST use defensive helpers:

```r
safe_field(obj, "field_name", default = NULL)
safe_str(obj, "field_name", default = "")
```

All `renderUI` blocks MUST be wrapped in `tryCatch`.

---

## Data Validation (Startup)

The app runs `validate_app_data()` at startup — the 8-check standard:

1. **Structural checks**: All canonical JSON files exist and loaded
2. **Cross-reference integrity**: subsource `parent_series` exist in the catalog
3. **Value sanity**: year ranges valid, chapters in range
4. **Chart readiness**: figures have data column mappings
5. **Manifest verification**: SHA-256 hash comparison
6. **Chopped CSV coverage**: every series ID in the registry has a chopped CSV, or a status that exempts it (`data_unavailable`, `pending:*`, `retired*`)
7. **Extension derivation sanity**: the `extension_status` derivation produces at least one `"extended"` series, if the project has any `extension` blocks at all
8. **Style config**: `viz_style.json` exists and carries the required keys (font family, colors, axis defaults)

---

## Quality Checklist (Pre-Launch)

- [ ] **Q1: All charts render** — No "Error building chart" messages
- [ ] **Q2: No console errors** — No `$operator is invalid` or runtime errors
- [ ] **Q3: Methodology panels populate** — Figure number, page, construction info visible
- [ ] **Q4: Author quotes display** — With page numbers, no rendering errors (if applicable)
- [ ] **Q5: Extension data visible** — Extension subsources appear as separate traces
- [ ] **Q6: Year ranges correct** — Chart X-axis matches data extent
- [ ] **Q7: Trace labels descriptive** — Labels show data description, not code names
- [ ] **Q8: Data tables complete** — Download CSV produces full data
- [ ] **Q9: Validation passes** — `validate_metadata_completeness.py` exits with code 0
- [ ] **Q10: Startup validation** — `validate_app_data()` reports 0 errors
- [ ] **Q11: Source URLs present** — Every extension subsource has a `source_url`
- [ ] **Q12: Source links clickable** — Subsource details panel renders clickable links
- [ ] **Q13: Catalog completeness** — Every series in the registry has a corresponding entry in the viz catalog (i.e. the data loader actually built it)
- [ ] **Q14: Figure renderability** — Every figure referenced in a `figures` array anywhere in the registry can be rendered by the app

---

## Year Range Filtering Safety

1. Only apply when the metadata range overlaps with the actual data range
2. Only apply when the filter would keep <70% of rows
3. Never narrow data to a range that doesn't match available data

---

## Color Palettes

Colors are loaded from `config/app_config.json`:
- **Accent color**: GBA Purple `#543c8a`
- `sources`: BEA=#1f77b4, FRED=#2ca02c, MeasuringWorth=#ff7f0e, etc.
- `multi_series`: Gold, cyan, orange, green, red, purple cycle
- `subsource`: Extended 16-color palette for chopped charts
- `status`: verified=#28a745, partial=#ffc107, needs_review=#dc3545

---

## Data Pipeline (L00/P00)

- **`python L00.py`** — Runs all `scripts/loading/L##_ch*.py` loaders
- **`python P00.py`** — Runs all `scripts/processing/P##_ch*.py` processors
- Both support chapter filtering: `python P00.py ch05 ch07`
- Results logged to `data/logs/LOAD_LOG.json` and `data/logs/PROCESS_LOG.json`

---

## Inputs

| Input | Source | Required |
|-------|--------|----------|
| `DEFINITIVE_SERIES_CATALOG.json` | Project catalogs | Yes — master series metadata |
| `SUBSOURCE_METADATA.json` | Project catalogs | Yes — per-subsource metadata; drives trace labels, view-mode filters and the components view |
| `FIGURE_SERIES_LINKAGE.json` | Project catalogs | Yes — figure-to-series-to-data mapping |
| `config/app_config.json` | Project config | Yes — color palettes, `figure_column_map`, figure registries |
| Chopped CSVs | anu-chopped | Yes — multi-source subseries data behind the chopped charts |
| Chapter extended CSVs (`chapter_XX_extended.csv`) | anu-replicator (`data/final-data/`) | Yes — wide-format time-series data |
| `DATA_MANIFEST.json` | anu-replicator | Yes — SHA-256 manifest verified at startup |
| `[PROJECT]_QUOTES_MASTER.json` | Project inputs | Optional — populates the Author Quotes panel |
| `figure_column_map.json` | Project catalogs or replicator output | Optional — dual-path resolution; wrapped or flat format |

---

## Outputs

| Output | Location | Description |
|--------|----------|-------------|
| The visualization app | `Technical/ShinyApp/` (R Shiny variant) or the project's Dash equivalent | `app.R` / `global.R` + `R/` modules, or `app.py` + Python modules; scaffolded by `/anu-visualize init` |
| Loaded / processed app data | `data/` under the app tree | Produced by `python L00.py` and `python P00.py` from the per-chapter `L##`/`P##` scripts |
| Run logs | `data/logs/LOAD_LOG.json`, `data/logs/PROCESS_LOG.json` | Per-script results of the L00/P00 runs |
| Startup validation result | App logs | Output of `validate_app_data()` — structural, cross-reference, sanity, chart-readiness and manifest checks |
| User CSV downloads | Browser download | The Data Table tab exports the full dataset for the selected figure/series |

This SKILL.md specifies the app and its data pipeline. It does not define a figure-export script; where a project exports per-figure CSVs for `anu-review` D10a, those are produced by the project's own `P##` scripts.

---

## Acceptance Gates

| Gate | Condition | Effect |
|------|-----------|--------|
| LAUNCH-READY | All 14 items (Q1–Q14) in the Pre-Launch checklist pass and `validate_app_data()` reports 0 errors across all 8 startup checks | App is ready for external use |
| DRAFT | Q1 + Q2 + Q10 pass (charts render, no console errors, startup validation clean) | App is usable for internal review only |
| NOT READY | Any of Q1, Q2 or Q10 fails | App must not be shared; fix the blocking issues first |
| Metadata completeness | `validate_metadata_completeness.py` exits with code 0 | Required for LAUNCH-READY |
| Manifest integrity | The SHA-256 comparison against `DATA_MANIFEST.json` succeeds | Required for LAUNCH-READY |
| Cross-reference integrity | Every subsource `parent_series` resolves in the series catalog | Required for LAUNCH-READY |
| Extension traceability | Every extension subsource has a `source_url`, and the subsource details panel renders it as a clickable link | Required for LAUNCH-READY |

Downstream, `anu-build` gates the Stage 7 → 8 transition on the app launching with all series visible and `anu-review` D10 ≥ 80.

---

## Documentation Cascade Writes

| Cascade File | Trigger | Content Written |
|-------------|---------|-----------------|
| `STEP_LOG.jsonl` | Every action (init, validate, check-quality) | `{action, project, timestamp, quality_score, checklist_results}` |
| `NARRATIVE.md` | Every action | Human-readable summary of the quality checklist status and data-validation results |
| `ANU_LEDGER.json` | Stage 7 completion | Patch: `visualization_coverage` updated; the app marked LAUNCH-READY or DRAFT |
| `PIPELINE_STATE.json` | Validation completion | `stage_7_visualization` block updated with the quality score and checklist status |
| `data/logs/LOAD_LOG.json`, `data/logs/PROCESS_LOG.json` | Every `L00.py` / `P00.py` run | Per-script results of the data-pipeline run |

---

## Commands

| Command | Description |
|---------|-------------|
| `/anu-visualize init [project]` | Scaffold visualization app structure |
| `/anu-visualize validate` | Run metadata completeness validation |
| `/anu-visualize check-quality` | Run quality checklist interactively |

---

## Integration with Anu Framework

| Skill | Relationship | Artifact Flow |
|-------|-------------|---------------|
| **Anu Chopped** (Stage 6a) | Upstream — the app loads chopped CSVs for detailed subseries data | Chopped CSVs → chart data source |
| **Anu Extenbook** (Stage 6b) | Upstream — Extenbook metadata informs series documentation | Extenbook catalogs → methodology panels |
| **Anu Replicator** (Stage 5) | Upstream — reads chapter CSVs and catalog from `data/final-data/shiny/` | Replicator output → viz data pipeline |
| **Anu Extension** (Stage 4) | Upstream — extension subsources must appear as visible chart traces | Extension data → separate extension traces |
| **Anu Ingestion** (Stage 3) | Upstream — the registry is the loader's primary source; `chopped_format` and `status` drive loading and derivation | `series_registry.json` → catalogs, `extension_status` |
| **Anu Review** | Scorer — D10 Viz Integration & Quality scores app completeness | Quality checklist → D10 score |
| **Anu Build** | Orchestrator — Visualization is Stage 7 | Stage gate checked; `PIPELINE_STATE.json` updated |

---

## Anti-Patterns

| # | DO NOT | Consequence |
|---|--------|-------------|
| 1 | Check the `api` field to decide whether something is an extension | Use the `is_extension` boolean; `api` may be absent on non-extension subsources |
| 2 | Use `source_name` string matching to categorize subsources | Brittle; use `role`, `is_extension`, `is_construction_member` instead |
| 3 | Default to showing all subsources when a filter returns empty | Show an informational message; showing everything defeats the filter's purpose |
| 4 | Mix CS component columns with regular subsource columns in standard view modes | CS columns carry different units; combine them only in Show Components mode, on a dual Y-axis |
| 5 | Hardcode project-specific series IDs or figure mappings in app code | Use registry-driven JSON lookups; hardcoding breaks the app for every other project |
| 6 | Skip `validate_app_data()` at startup | Silent data-integrity failures render as confidently wrong charts |
| 7 | Use `simplifyVector = TRUE` in `fromJSON()` calls | Converts nested lists to atomic vectors and breaks every metadata access pattern |
| 8 | Read `extension_status` as a stored registry field | It is **derived** — a stored copy drifts from `status` and `extension` and mislabels traces |
| 9 | Let the R and Python loaders diverge on any rule of the Data Loader Contract | The same project renders differently in the two front-ends, and neither can be trusted |

---

## Data Repository Integration

The visualization layer reads project outputs, not shared data-repository checkouts: it never fetches, refreshes or validates repository content, and it must not reach past the project's own `data/` tree to do so.

What it owes the repository is **attribution**. Where a chart's underlying series came from a repository source, the app should surface that source's public name, licence and canonical URL — in the methodology panel and, for multi-source charts, in an attribution footer — using the per-source metadata the project recorded at ingestion time. Provenance itself is established upstream, by `anu-ingestion` at load time and by the DPR; the app displays it, and must never invent it.

---

## Anu Framework Context

- **Pipeline Stage**: Stage 7 VISUALIZATION (see Stage Position above)
- **Upstream**: Output formats (Chopped CSVs, catalogs, SUBSOURCE_METADATA.json)
- **Downstream**: Review (D10 Viz Integration)
- **Adequacy Relevance**: L5 (Validation Data) — viz enables visual validation against published figures

---

## Documentation Contract

| Aspect | Detail |
|--------|--------|
| **Creates** | Visualization app, validated data views |
| **Expects** | Canonical JSON files, KB chapter files, chopped CSVs, chapter extended CSVs |
| **Must Validate** | All 12 quality checklist items before marking app as ready |

---

## Example: filling the placeholders

| Placeholder | Example value |
|-------------|-----------|
| `[PROJECT]` | `my-replication` |
| `[SOURCE]` | `<absorbed-source>` |
| `SUBSOURCE_METADATA.json` | `SHINY_SUBSOURCES.json` (116 subsources) |
| `[PROJECT]_QUOTES_MASTER.json` | `AUTHOR_QUOTES_MASTER.json` |

---

## Version History

- **v1.0** (January 2026) — Initial R Shiny implementation (as "Anu Shiny")
- **v2.0** (March 2026) — Registry-driven design, multi-source charts
- **v3.0** (March 2026) — Quality checklist, safe field access, chart-readiness validation
- **v4.0** (March 2026) — Generalized: removed project-specific hardcoding, added Components view mode
- **v4.3** (April 2026) — Anu Framework v6.0 compatibility
- **v5.0** (May 2026) — Renamed from Anu Shiny to Anu Visualize. Added Plotly Dash as supported framework. Anu Framework v7.0 integration.
- **v6.0** (May 2026) — Aligned to the Anu Framework v12.0 common template: explicit Stage Position (Stage 7 — VISUALIZATION), machine-listed input and output, Acceptance Gates, Documentation Cascade Writes, Anti-Patterns table. All substantive content preserved — chart types, view modes, quality checklist, data pipeline.
- **v6.1** (2026-09-05) — Added the **Data Loader Contract**: six rules the R and Python loaders must implement identically (registry as primary source, canonical `extension_status` derivation, `year_range` mapping, canonical field names `figures`/`subseries`, `skip=1` chopped loading, project-root path resolution), with the derivation table spelled out and a rule that unnamed statuses fall through to `"conceptual"` rather than being presented as book-verified. Added **chopped-format handling** (the loader reads `chopped_format` and pivots long-form to wide). Expanded startup validation from 5 to **8 checks** (chopped-CSV coverage, extension-derivation sanity, style config) and the pre-launch checklist from 12 to **14 items** (Q13 catalog completeness, Q14 figure renderability). Restated Acceptance Gates as LAUNCH-READY / DRAFT / NOT READY. Added a full Anti-Patterns table and a Data Repository Integration section. `part-of` raised to Anu Framework v12.3.

---

## Canonical References

- [`ANU_FRAMEWORK_GLOSSARY.md`](../../docs/ANU_FRAMEWORK_GLOSSARY.md) — shared vocabulary for all framework terms.
- [`SERIES_REGISTRY_SCHEMA.md`](../../docs/SERIES_REGISTRY_SCHEMA.md) — the formal `series_registry.json` schema.

---

*Part of the Anu Framework v12.3 — Interactive Visualization*
*Lineage: Anu Shiny v1.0-v4.3 -> Anu Visualize v6.1*
