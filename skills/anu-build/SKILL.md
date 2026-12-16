---
name: anu-build
version: "1.3"
description: Master orchestrator that drives every Anu Framework skill through a methodical 9-stage pipeline (Stage 0 Inventory through Stage 8 Distribution) with computed construction order, mandatory gates, and a 4-file documentation cascade. Replaces anu-rebuild and anu-pipeline. Canonical CLI implementation at `skills/anu-build/build.py` (project-agnostic, `--project <path>`, stdlib-only, helpers in `lib/`). The CLI plans, tracks and gates a build; the stage work itself is done by an agent invoking the individual skills.
when-to-use: Build, rebuild, or resume any Anu Framework data-construction project
search-hints: build pipeline orchestrate rebuild resume stage gate cascade
argument-hint: "[command] [options]"
allowed-tools: Read, Write, Edit, Grep, Glob, Bash
requires: anu-research, anu-adequacy, anu-ingestion, anu-extension, anu-replicator, anu-chopped, anu-extenbook, anu-visualize, anu-review, anu-docs, anu-variant, anu-ledger, anu-architecture, anu-publish, anu-drive, anu-archive, anu-doctor, anu-scaffold
part-of: Anu Framework v12.3
---

### Execution and evidence requirements

This edition is Anu Framework 12.3. Resolve versions from docs/SKILL_VERSION_MATRIX.md and docs/ANU_FRAMEWORK_OVERVIEW.md, and implementation from the shipped schema and executables. Historical version entries describe their original releases.

Retain actual model identity, non-authorship, original-source reading, rendered-page review and exact-byte evidence. Missing independent evidence remains UNVERIFIED; repeated author checks do not establish independence. No score alone establishes certification. STEP_LOG changes use anu-build/lib/cascade.py::append_step_log; never bypass its lock or pre-hash check.

Inputs are read-only originals. Missing values, unavailable sources and unsupported layouts stay explicit. Never synthesize observations or substitute proxies silently. Units, source/version hashes, transformations and per-subseries labels must trace through the registry to every output. Preserve failed attempts and prior artifacts. Changes to validated bytes require renewed evidence.

Local preparation does not authorize email, upload, push, deploy or external deposit. Explicit owner instruction is required for each outbound scope. Record preparation separately from dispatch. Public exports require a reviewed inventory and applicable rights, exclude unpublished series and arms, and distinguish code licensing from data/source rights.

Review scores 12 dimensions and applies the D13 and D14 gates. Keep the approved registry baseline and its evidence when comparing or adopting a new variant.

# Anu Build v1.3

Master orchestrator for the Anu Framework. Drives every skill through a methodical 9-stage pipeline with computed construction order, mandatory acceptance gates, and a 4-file documentation cascade that enables reliable multi-agent handoffs.

**Replaces**: `anu-rebuild` (mode=rebuild) and `anu-pipeline` (all modes).

---

## Stage Position

**Orchestrator** — calls all 18 other active skills in computed order.

---

## Execution Modes

| Mode | When | Stage 0 behavior |
|------|------|-------------------|
| `fresh` | No predecessor project | Generate manifest from user-provided scope |
| `rebuild` | Predecessor project provided | Absorb salvage, create crosswalk, generate registry skeleton |
| `resume` | Partially-complete project | Read existing state files, re-derive manifest, resume at highest incomplete stage |

---

## Canonical Stage Sequence

This is the single source of truth for stage numbering across the entire framework.

```
Stage 0:  INVENTORY       -> anu-build native (mode detection, salvage, registry, topo sort, manifest)
Stage 1:  RESEARCH         -> anu-research (mine KB for every series)
Stage 2:  ADEQUACY         -> anu-adequacy (post-research readiness gate) [GATE: score >= 80]
Stage 3:  INGESTION        -> anu-ingestion (registry finalized, DPRs, FPRs, decompositions)
Stage 4:  EXTENSION        -> anu-extension (EPRs, divergence register)
Stage 5:  REPLICATION      -> anu-scaffold + anu-replicator (L01/P02/V03 per series in topo order)
Stage 6:  OUTPUT           -> anu-chopped + anu-extenbook (machine-readable + human-readable)
Stage 7:  VISUALIZATION    -> anu-visualize (interactive app + figure export)
Stage 8:  DISTRIBUTION     -> three sibling channels:
  Stage 8a: PUBLISH        -> anu-publish (GitHub replication repo)
  Stage 8b: DRIVE          -> anu-drive (Google Drive consumer package)
  Stage 8c: ARCHIVE        -> anu-archive (audit-grade transparency package)

FLOATING (invoke at any stage):
  anu-review               -> Quality audit (12 weighted dimensions + D13/D14 gates)
  anu-docs                 -> Per-series documentation (T1/T2/T3 tiers)
  anu-variant              -> Methodology variant tracking

INFRASTRUCTURE (auto-invoked by anu-build after every stage advance):
  anu-ledger               -> Artifact inventory regeneration
  anu-doctor               -> Framework + project consistency audit
  anu-architecture         -> Format standard (invoked at Stage 0 only)
```

---

## Documentation Cascade

The cascade is four append/regenerate files (STEP_LOG, BUILD_NARRATIVE, ANU_BUILD_MANIFEST, SUBSERIES_PLAN); the table below also lists the three related state files (registry, ledger, pipeline-state) for completeness:

| File | Owner | Mutability | Purpose |
|------|-------|------------|---------|
| `Technical/series_registry.json` | anu-ingestion | Read-only after Stage 3 | The contract: every series, subseries, construction step |
| `Technical/ANU_LEDGER.json` | anu-ledger | Regenerated after every step | Per-series artifact + stage state |
| `Technical/PIPELINE_STATE.json` | anu-build | Updated at stage boundaries | Top-level orchestration state |
| `Technical/Build/STEP_LOG.jsonl` | anu-build | Append-only | Event stream: one line per executed step |
| `Technical/Build/BUILD_NARRATIVE.md` | anu-build | Append-only | Human/LLM-readable chronological narrative |
| `Technical/Build/ANU_BUILD_MANIFEST.json` | anu-build | Written once at Stage 0 | Master execution plan with cohorts and gates |
| `Technical/Build/SUBSERIES_PLAN.json` | anu-build | Written at Stage 0, updated on registry changes | Topo-sorted construction graph |

### Reading Order for a Resuming Agent

1. `<project>/README.md` — orientation
2. `Technical/Build/BUILD_NARRATIVE.md` — last 5 entries (what happened recently)
3. `Technical/PIPELINE_STATE.json` — where are we
4. `Technical/Build/ANU_BUILD_MANIFEST.json` — what's the full plan
5. `Technical/ANU_LEDGER.json` — per-series state
6. `Technical/Build/SUBSERIES_PLAN.json` — what's the next concrete step
7. `Technical/series_registry.json` — only when needed for a specific series
8. `Technical/Build/STEP_LOG.jsonl` — only when debugging or reconstructing

---

## Canonical Project Directory Layout

All paths relative to the project's `Technical/` root. This layout is the standard for all Anu Framework projects.

```
Technical/
  series_registry.json              # THE contract (single source of truth)
  ANU_LEDGER.json                   # Per-series artifact inventory
  PIPELINE_STATE.json               # Stage-level orchestration state
  Build/
    BUILD_NARRATIVE.md              # Human/LLM-readable chronological narrative
    STEP_LOG.jsonl                  # Append-only event stream
    ANU_BUILD_MANIFEST.json         # Master execution plan (Stage 0)
    SUBSERIES_PLAN.json             # Topo-sorted construction graph
  research/                         # Stage 1 (anu-research)
    {sid}_research.json
  docs/
    series/
      {sid}_DPR.md                  # Stage 3 (anu-ingestion)
      {sid}_EPR.md                  # Stage 4 (anu-extension)
      {sid}_DECOMPOSITION.md        # Stage 3 (anu-ingestion)
      Fig{C}.{N}_FPR.md            # Stage 3 (anu-ingestion)
    chapters/
      CH{N}_ADEQUACY_REPORT.json   # Stage 2 (anu-adequacy)
  code/
    L01_loaders/
      L01_{sid}_*.py                # Stage 5 (anu-scaffold + agent)
      shared_*_loader.py            # Shared utilities (exempt from LPV triad)
    P02_processors/
      P02_{sid}_*.py                # Stage 5
    V03_validators/
      V03_{sid}_*.py                # Stage 5
  chopped/
    {sid}.csv                       # Stage 6 (anu-chopped)
  viz/
    config/
      app_config.json               # App configuration
      viz_style.json                # Theming/styling
    data/
      catalogs/
        DEFINITIVE_SERIES_CATALOG.json
        SUBSERIES_METADATA.json     # Canonical name (replaces SUBSOURCE_METADATA)
        FIGURE_SERIES_LINKAGE.json
        DATA_MANIFEST.json
    shiny/                          # Stage 7 (R variant)
      R/
        config.R, data_loader.R, chart_builder.R,
        helpers.R, validate_data.R, logger.R
      global.R, app.R
      tests/, logs/, docs/
    dash/                           # Stage 7 (Python variant)
      app.py, data_loader.py, chart_builder.py,
      validate_data.py, logger.py
      tests/, logs/, docs/
    check_quality.py                # Quality checklist runner (project-provided, e.g. one per project)
    cascade.py                      # Documentation cascade writer (ships with anu-build)
```

### Relative Path Convention

All config files, data loaders, and framework utilities MUST resolve paths relative to the project root (`Technical/`), never using absolute paths. The standard pattern:

```python
PROJECT_ROOT = Path(__file__).resolve().parents[N]  # Navigate to Technical/
REGISTRY_PATH = PROJECT_ROOT / "series_registry.json"
CHOPPED_DIR = PROJECT_ROOT / "chopped"
DOCS_DIR = PROJECT_ROOT / "docs" / "series"
CODE_DIR = PROJECT_ROOT / "code"
```

```r
# R equivalent
project_root <- normalizePath(file.path(dirname(sys.frame(1)$ofile), ".."))
registry_path <- file.path(project_root, "series_registry.json")
```

---

## Sub-series Construction Protocol (Stage 5)

Construction order is computed, not authored. The algorithm:

1. Walk every `series.{id}.construction` step in `series_registry.json`
2. For each step with `inputs`, create edges from input subseries to output subseries
3. Build a DAG; detect cross-series edges
4. Run Kahn's topological sort to produce layers
5. Within each cohort, process layers 0 through N sequentially

For each series in each cohort, in topo order:
- For each sub-series in topo order (A, B, ..., COMBINED):
  - If `op: load`: invoke L01 via anu-replicator
  - If `op: derive`: invoke P02 with declared `inputs`
  - If `op: splice`: invoke P02 with declared `at_year`, `method`
  - V03 must PASS
  - Append STEP_LOG line, patch LEDGER, append NARRATIVE paragraph

---

## Acceptance Gates

Between every pair of adjacent stages:

1. All required artifacts present for every series in cohort
2. `anu-doctor` project mode (P01–P51) zero FAIL-severity failures
3. `anu-review` score for floating dimensions in scope >= 80
4. STEP_LOG closed, LEDGER regenerated, NARRATIVE appended, PIPELINE_STATE advanced
5. `Technical/Handoffs/HANDOFF_YYYYMMDD_HHMMSS.md` written (at session boundaries)

### Data Integrity Gate (between every stage)

- No synthetic, placeholder, approximated, or frozen data in any output
- No `np.random` or fabricated values
- Every value traces to a published source or documented analytical method
- All series with missing data marked `"status": "data_unavailable"` (not filled)

---

## Inputs

| Input | Source | Required |
|-------|--------|----------|
| `series_registry.json` | anu-ingestion output | Yes |
| `Inputs/` directory | User-provided source material | Yes |
| Predecessor project root | User-provided (mode=rebuild only) | Conditional |
| `ANU_LEDGER.json` | anu-ledger (mode=resume) | Conditional |
| `PIPELINE_STATE.json` | Prior anu-build run (mode=resume) | Conditional |

---

## Outputs

| Output | Location | Description |
|--------|----------|-------------|
| `Technical/Build/ANU_BUILD_MANIFEST.json` | Build dir | Master execution plan |
| `Technical/Build/SUBSERIES_PLAN.json` | Build dir | Topo-sorted construction graph |
| `Technical/Build/STEP_LOG.jsonl` | Build dir | Event stream |
| `Technical/Build/BUILD_NARRATIVE.md` | Build dir | Chronological narrative |
| `Technical/PIPELINE_STATE.json` | Technical root | Updated orchestration state |
| `Technical/ANU_LEDGER.json` | Technical root | Updated per-series state |
| All skill outputs from Stages 1–8 | Various | Research JSONs, DPRs, EPRs, L01/P02/V03, chopped, extenbooks, viz, distribution |

---

## Commands

The canonical CLI is `python skills/anu-build/build.py --project <path> <subcommand>`.
It is stdlib-only; its helper modules live in `skills/anu-build/lib/`
(`construction_graph.py`, `cascade.py`, `stage_runner.py`).

**Scope, stated plainly.** `anu-build` is an orchestration *state machine*, not
a task runner. It computes the construction order, maintains the four-file
documentation cascade, evaluates each stage's acceptance gate, and names the
next concrete action. It does not read a source, write a loader, or extend a
series — an agent does that by invoking the individual skills. No subcommand
executes another skill.

| Command | CLI | Description |
|---------|-----|-------------|
| `/anu-build init` | `build.py --project <path> init --mode {fresh,rebuild,resume}` | Create the cascade, compute the construction graph, write `ANU_BUILD_MANIFEST.json` + `SUBSERIES_PLAN.json`. Idempotent — `--mode resume` never erases existing state. |
| `/anu-build plan` | `build.py --project <path> plan` | Print the topological layers from `SUBSERIES_PLAN.json` |
| `/anu-build status` | `build.py --project <path> status` | Print stage progress and per-artifact ledger coverage |
| `/anu-build advance` | `build.py --project <path> advance` | Name the next concrete action (which series, which skill). No execution. |
| `/anu-build check-stage N` | `build.py --project <path> check-stage <N>` | Evaluate one stage's acceptance gate; exit 1 on failure |
| `/anu-build audit` | `build.py --project <path> audit` | Evaluate every gate up to the current stage |
| `/anu-build handoff` | `build.py --project <path> handoff` | Write a session handoff document and log it to the cascade |

**What the gates actually check.** Every gate is an artifact-**presence** check,
plus a numeric read where the project genuinely records a number (the Stage 2
adequacy score). A passing gate means the required files exist — not that their
contents are correct. Content correctness is `anu-doctor` project mode (P01–P51)
and `anu-review`. The ledger records this in its own `note` field.

The modules are importable if a project wants to build on them:
`from construction_graph import generate_plan`,
`from cascade import regenerate_ledger, append_step_log`,
`from stage_runner import STAGE_MAP, check_gate, next_action`
(with `skills/anu-build/lib/` on `sys.path`, as `build.py` does). A project may
also ship a thin local shim that hard-codes its own `--project` value.

---

## Stage-Transition Gates

| Gate | Condition |
|------|-----------|
| Stage 0 → 1 | Registry exists, manifest generated, SUBSERIES_PLAN computed, anu-doctor project CLEAN |
| Stage 1 → 2 | Research coverage 100% (all series have research JSONs) |
| Stage 2 → 3 | All adequacy reports score >= 80 |
| Stage 3 → 4 | All DPRs exist, registry finalized, decompositions complete |
| Stage 4 → 5 | EPRs exist for all extending series, divergence register present |
| Stage 5 → 6 | All L01/P02/V03 triads complete, VALIDATION_REPORT.json all PASS, zero scaffold_only |
| Stage 6 → 7 | All chopped CSVs + extenbooks present and validated |
| Stage 7 → 8 | Viz app launches, all series visible, D10 >= 80 |
| Stage 8 done | Publish/Drive/Archive bundles present, anu-review >= 85, D13/D14 >= 90 |

---

## Documentation Cascade Writes

| File | When written |
|------|-------------|
| STEP_LOG.jsonl | After every atomic action (series processed, artifact created, gate checked) |
| BUILD_NARRATIVE.md | After every STEP_LOG append (1-3 paragraph summary) |
| ANU_LEDGER.json | After every action that changes per-series state |
| PIPELINE_STATE.json | At stage boundaries and session boundaries |

---

## Integration with Anu Framework

| Upstream Skill | Input Artifact | This Skill Uses It For |
|----------------|----------------|------------------------|
| anu-research | `research/*.json` | Stage 1 gate check |
| anu-adequacy | `ADEQUACY_REPORT.json` | Stage 2 gate check |
| anu-ingestion | `series_registry.json`, DPRs | Stage 3 gate, construction graph |
| anu-extension | EPRs, `EXTENSION_LOG.json` | Stage 4 gate |
| anu-scaffold | L01/P02/V03 stubs | Stage 5 code generation |
| anu-replicator | Validation artifacts | Stage 5 gate |
| anu-chopped | Chopped CSVs | Stage 6 gate |
| anu-extenbook | Extenbook xlsx | Stage 6 gate |
| anu-visualize | Dash/Shiny app | Stage 7 gate |
| anu-publish | `Outputs/Publish/` | Stage 8a gate |
| anu-drive | `Outputs/Drive/` | Stage 8b gate |
| anu-archive | `Outputs/Archive/` | Stage 8c gate |
| anu-review | Review reports | Floating gate checks |
| anu-docs | Per-series docs + Anu Explainers (`docs/explainers/{SID}_EXPLAINER.md`, anu-docs v3.0) | Floating quality enrichment; explainers REQUIRED before Stage 8a `web`-profile publish (DOC11) |
| anu-variant | Variant registry | Floating methodology tracking |
| anu-ledger | `ANU_LEDGER.json` | Per-series state after every action |
| anu-doctor | P01–P51 results | Gate enforcement |
| anu-architecture | Format standard | Stage 0 validation |

---

## Anti-Patterns

- **DO NOT** skip gates — every stage boundary requires explicit gate passage
- **DO NOT** process series out of topo order — downstream series may depend on upstream outputs
- **DO NOT** fabricate data — any missing value must be `data_unavailable`, never synthetic
- **DO NOT** write STEP_LOG or NARRATIVE without the other — they are always written together
- **DO NOT** advance PIPELINE_STATE without regenerating the LEDGER first
- **DO NOT** modify `series_registry.json` after Stage 3 — it is frozen
- **DO NOT** copy from predecessor projects directly — use Inputs/Salvaged/ as the staging area
- **DO NOT** run stages out of order — the stage sequence is invariant

---

## Data Repository Integration

Stage 0 (Inventory) walks `Inputs/data-repository/` and records every checkout. Stage 8 (Distribution) runs `/data-validate --strict` — pipeline fails if any data-repository checkout drift detected. Other stages do not modify data-repository checkouts.

## Version History

- **v1.0** (May 2026) — Initial release. Consolidates anu-rebuild v1.1 and anu-pipeline v3.2 into a single orchestrator. 9-stage pipeline with computed construction order. 4-file documentation cascade. LLM read-order protocol. Part of Anu Framework v12.0.
- **v1.1** (May 2026) — Added canonical project directory layout with all standard paths relative to `Technical/`. Added relative path convention requirement (no absolute paths). Documented `SUBSERIES_METADATA.json` as canonical name (replaces `SUBSOURCE_METADATA`). Added shared loader convention (`shared_*_loader.py` exempt from LPV triad).
- **v1.3** (June 2026) — Anu Framework v12.2 web-readiness release: registered the Anu Explainer (anu-docs v3.0) in the cascade — explainers are REQUIRED before a Stage 8a `web`-profile publish (DOC11 gate). Headline/matrix/overview version stamps re-synced.
- **v1.2** (May 2026) — Promoted a reference project's per-project `build.py` into a project-agnostic orchestrator at `skills/anu-build/build.py` taking `--project <path>`. Resolves all per-project paths from `<project>/Technical/`. Importable surface (`status`, `advance`, `validate`, `chopped`, `extenbooks`, `ledger`, `viz`, `review`, `main`, `BuildContext`, `resolve_context`). The reference project's local wrapper is now a thin shim that injects `default_project` so per-project UX is unchanged. Other Anu v12.0+ projects can adopt the same shim pattern (5 lines) or invoke `anu_build.py` directly.

---

## Canonical References

- [`ANU_FRAMEWORK_OVERVIEW.md`](../../docs/ANU_FRAMEWORK_OVERVIEW.md) — framework architecture
- [`ANU_FRAMEWORK_GLOSSARY.md`](../../docs/ANU_FRAMEWORK_GLOSSARY.md) — shared vocabulary
- [`SERIES_REGISTRY_SCHEMA.md`](../../docs/SERIES_REGISTRY_SCHEMA.md) — registry schema
- [`SKILL_VERSION_MATRIX.md`](../../docs/SKILL_VERSION_MATRIX.md) — per-skill versions

- [`GATE_DESIGN.md`](../../docs/GATE_DESIGN.md) — what a gate is, and the rules an exemption must satisfy
- [`schemas/anu_build_manifest.schema.json`](../../docs/schemas/anu_build_manifest.schema.json) — schema for the manifest `init` writes
- [`schemas/skill_graph.json`](../../docs/schemas/skill_graph.json) — the `requires:` dependency graph, generated by `tools/generate_skill_graph.py`

`SUBSERIES_PLAN.json`, `PIPELINE_STATE.json` and `ANU_LEDGER.json` have **no
published JSON Schema**. Their shapes are specified in prose above and are
produced by `lib/cascade.py` and `lib/construction_graph.py`, which are the
operative definition. Earlier revisions of this file promised schemas for them
and a `SKILL_DEPENDENCY_GRAPH.md` / `ANU_BUILD_PROTOCOL.md` pair; those were
never written, and the promises have been removed rather than left dangling.

---

*Part of the Anu Framework v12.3 — Master Orchestrator*
*Lineage: anu-rebuild v1.1 + anu-pipeline v3.2 → anu-build v1.0*
