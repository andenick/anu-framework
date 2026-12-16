---
name: anu-ledger
version: "3.0"
description: Auto-generated project manifest that inventories every artifact in an Anu Framework project. Agents read it on entry; the pipeline regenerates it after every stage. Use when orienting to a project, auditing documentation completeness, or before handoff.
when-to-use: User wants to check project health, generate artifact inventory, audit documentation completeness, or orient to an Anu project
search-hints: ledger manifest inventory artifacts health documentation audit orient project
argument-hint: "[action] [chapter]"
allowed-tools: Read, Write, Edit, Grep, Glob, Bash
requires: anu-ingestion
part-of: Anu Framework v12.3
---

### Execution and evidence requirements

This edition is Anu Framework 12.3. Resolve versions from docs/SKILL_VERSION_MATRIX.md and docs/ANU_FRAMEWORK_OVERVIEW.md, and implementation from the shipped schema and executables. Historical version entries describe their original releases.

Retain actual model identity, non-authorship, original-source reading, rendered-page review and exact-byte evidence. Missing independent evidence remains UNVERIFIED; repeated author checks do not establish independence. No score alone establishes certification. STEP_LOG changes use anu-build/lib/cascade.py::append_step_log; never bypass its lock or pre-hash check.

Inputs are read-only originals. Missing values, unavailable sources and unsupported layouts stay explicit. Never synthesize observations or substitute proxies silently. Units, source/version hashes, transformations and per-subseries labels must trace through the registry to every output. Preserve failed attempts and prior artifacts. Changes to validated bytes require renewed evidence.

Local preparation does not authorize email, upload, push, deploy or external deposit. Explicit owner instruction is required for each outbound scope. Record preparation separately from dispatch. Public exports require a reviewed inventory and applicable rights, exclude unpublished series and arms, and distinguish code licensing from data/source rights.

The current schema uses artifacts and generated_at, not series_inventory. Ingestion is Stage 3, replication Stage 5, output Stage 6. Resolve script paths from registry/layout. Health denominators exclude explicitly nonapplicable artifacts and retired entries; disclose numerator and denominator, never count missing required artifacts as N/A. EPR applicability follows canonical status including No-Extension records. Orientation actions are advisory until ownership/authorization is established.

# Anu Ledger v3.0

A living, auto-generated project manifest that tells agents exactly what exists, what is missing, and what needs attention. The Ledger is *not* prose documentation — it is a structured JSON file produced by a generator script that scans the project filesystem.

---

## Stage Position

**Infrastructure** — not a pipeline stage. The Ledger is regenerated after every stage advance and before every handoff, and is read by agents on entry to a project.

This follows the canonical stage sequence in `anu-build/SKILL.md`. The "Anu Framework Context" block further down this file describes the same role in the older wording ("Cross-cutting").

---

## Purpose

When an agent enters the workspace, it faces a key question: **what is the current state of this project?** The `.claude/instructions.md` explains *how* things work. The Ledger explains *where things stand right now*.

The Ledger answers:
- Which series have complete artifact sets (research, decomposition, DPR, scripts, outputs)?
- Which artifacts are missing or stale?
- What is the documentation coverage percentage per artifact type?
- What are the highest-priority gaps an agent should address?

---

## When to Use

| Situation | Action |
|-----------|--------|
| Entering a project | Read `ANU_LEDGER.json` after `.claude/instructions.md` |
| Completing a pipeline stage | Regenerate: `/anu-ledger generate` |
| Before `/handoff` | Regenerate to capture session work |
| Auditing a chapter | `/anu-ledger validate --chapter N` |
| Checking what's missing | `/anu-ledger gaps` |

---

## Inputs

The Ledger is derived entirely from state that already exists in the project — it asks for nothing new.

| Input | Path / source | Required |
|-------|---------------|----------|
| Series registry | `Technical/series_registry.json` | Yes — supplies the series list, chapter, and `tier` |
| Pipeline state | `Technical/PIPELINE_STATE.json` | Yes — supplies stage progress |
| Project filesystem | Every path pattern in the Artifact Types Tracked tables below (research JSONs, decompositions, DPRs/EPRs, L/P/V/M/E scripts, reference values, chopped CSVs, extenbooks, figure CSVs, project-level records) | Yes — the generator scans these directly |
| Chapter scope | `--chapter N` argument | No — omit to scan the whole project |

---

## Outputs

| Output | Location | Format |
|--------|----------|--------|
| Artifact inventory | `Technical/ANU_LEDGER.json` — **canonical** | JSON, schema below |
| Mirror copy | `Technical/ANU_REPLICATOR/data/final-data/reports/ANU_LEDGER.json` — auto-generated during pipeline runs | JSON, identical schema |

The Ledger JSON is the skill's only artifact. `/anu-ledger status`, `gaps`, and `--report` print views of it; they do not write separate files. Within the JSON, the sections that downstream consumers depend on are `series_inventory`, `figures_inventory`, `coverage`, `stale_files`, `action_items`, and — after any Stage-8 channel ships — `distribution`.

---

## Schema

`ANU_LEDGER.json` declares `schema_version: "anu-ledger-v12.0"`. The v12 ledger is **per-series and artifact-major**: one entry per series ID, each carrying a boolean per artifact type, the stage reached, the registry status, and the resolved artifact paths.

```json
{
  "schema_version": "anu-ledger-v12.0",
  "generated_at": "YYYY-MM-DDTHH:MM:SSZ",
  "registry_version": "<registry schema version>",
  "series_count": 0,
  "coverage_counts": {
    "research": 0, "dpr": 0, "epr": 0, "loader": 0,
    "processor": 0, "validator": 0, "chopped": 0, "extenbook": 0
  },
  "coverage_pct": {
    "research": 0.0, "dpr": 0.0, "epr": 0.0, "loader": 0.0,
    "processor": 0.0, "validator": 0.0, "chopped": 0.0, "extenbook": 0.0
  },
  "artifacts": {
    "S###": {
      "research": true, "dpr": true, "epr": false,
      "loader": true, "processor": true, "validator": true,
      "chopped": true, "extenbook": true,
      "stage": 6,
      "status_enum": "book_period_validated",
      "last_action_at": "YYYY-MM-DDTHH:MM:SSZ",
      "last_action_step_id": "<step_id in STEP_LOG.jsonl>",
      "artifact_paths": {
        "research": "Technical/research/S###_research.json",
        "dpr": "Technical/docs/series/S###_DPR.md",
        "loader": "code/L01_loaders/L01_S###.py",
        "processor": "code/P02_processors/P02_S###.py",
        "validator": "code/V03_validators/V03_S###.py",
        "chopped": "chopped/S###.csv",
        "extenbook": "extenbooks/Anu_Extenbook_S###.xlsx"
      }
    }
  }
}
```

`schema_version`, `generated_at`, `series_count`, `coverage_counts`, `coverage_pct`, and `artifacts` are required. Each `artifacts.<SID>` entry requires the seven booleans `research` / `dpr` / `loader` / `processor` / `validator` / `chopped` / `extenbook` (`epr` is optional — only extended series need one). `anu-doctor` P17 checks `schema_version`; P25 checks the `artifacts` inventory size against the registry series count. `status_enum` must be a value from the enforced Status Taxonomy in `anu-ingestion/SKILL.md`.

### Reporting sections (project-level views)

Alongside the per-series `artifacts` block, a generated Ledger carries the project-level views downstream consumers read. All counts, series IDs, chapter numbers, and paths are project-specific — the shape below defines the *structure*, not the values.

```json
{
  "version": "1.0",
  "project": "[PROJECT_NAME]",
  "generated": "YYYY-MM-DDTHH:MM:SSZ",
  "generator": "ledger_generator.py v1.0",

  "project_summary": {
    "total_series": "<N>",
    "total_figures": "<N>",
    "chapters_active": ["<chapter_numbers>"],
    "documentation_health": "<0-100>",
    "last_pipeline_run": "YYYY-MM-DDTHH:MM:SSZ"
  },

  "chapters": {
    "<chapter_number>": {
      "series_count": "<N>",
      "pipeline_stage": "complete | in_progress | not_started",
      "review_score": "<0-100>",
      "artifact_coverage": {
        "research_json": {"have": "<N>", "need": "<N>", "pct": "<0-100>"},
        "decomposition": {"have": "<N>", "need": "<N>", "pct": "<0-100>"},
        "dpr": {"have": "<N>", "need": "<N>", "pct": "<0-100>"},
        "epr": {"have": "<N>", "need": "<N>", "pct": "<0-100>"},
        "loading_script": {"have": "<N>", "need": "<N>", "pct": "<0-100>"},
        "processing_script": {"have": "<N>", "need": "<N>", "pct": "<0-100>"},
        "reference_values": {"have": "<N>", "need": "<N>", "pct": "<0-100>"},
        "chopped_csv": {"have": "<N>", "need": "<N>", "pct": "<0-100>"},
        "extenbook": {"have": "<N>", "need": "<N>", "pct": "<0-100>"}
      }
    }
  },

  "series_inventory": {
    "S###": {
      "name": "<series_name>",
      "chapter": "<N>",
      "artifacts": {
        "research_json": {"exists": true, "path": "Technical/research/S###_research.json", "modified": "YYYY-MM-DD"},
        "decomposition": {"exists": true, "path": "Technical/docs/series/S###_DECOMPOSITION.md"},
        "dpr": {"exists": true, "path": "Technical/docs/series/S###_DPR.md"},
        "epr": {"exists": true, "path": "Technical/docs/series/S###_EPR.md"},
        "loading_script": {"exists": true, "path": "scripts/loading/L##_load_<name>.py"},
        "processing_script": {"exists": true, "path": "scripts/processing/P##_process_<name>.py"},
        "chopped_csv": {"exists": true, "path": "data/final-data/chopped/S###_chopped.csv"},
        "extenbook": {"exists": true, "path": "data/final-data/extenbooks/Anu_Extenbook_S###.xlsx"}
      },
      "has_extension": true,
      "complete": true
    }
  },

  "figures_inventory": {
    "Fig#.#": {
      "chapter": "<N>",
      "caption": "<figure caption>",
      "fpr_exists": false,
      "figure_csv_exists": true,
      "figure_csv_path": "data/final-data/figures/Fig#.#.csv",
      "columns": ["<col_names>"]
    }
  },

  "catalogs": [
    {"name": "series_registry.json", "path": "Technical/series_registry.json", "role": "canonical"}
  ],

  "stale_files": [
    {"path": "<file_path>", "reason": "<why stale>", "priority": "high | medium | low"}
  ],

  "coverage": {
    "research_json": {"have": "<N>", "need": "<N>", "pct": "<0-100>"},
    "...": "one entry per artifact type"
  },

  "action_items": [
    {"priority": "high | medium | low", "type": "missing_artifact | stale_file", "description": "<what to fix>"}
  ]
}
```

---

## Artifact Types Tracked

The Ledger checks for the following artifacts per series. **Tier-aware scoring** (v1.1+): Tier 2 series (raw input tables) are only checked for loading scripts and registry entries. They are not penalized for missing DPRs, decompositions, processing scripts, or extenbooks.

### Tier 1 Series (Composite Analytical)

| Artifact | Expected Path Pattern | Required? |
|----------|-----------------------|-----------|
| Research JSON | `Technical/research/S###_research.json` | Yes (Stage 1) |
| Decomposition | `Technical/docs/series/S###_DECOMPOSITION.md` | Yes (Stage 2) |
| DPR | `Technical/docs/series/S###_DPR.md` | Yes (Stage 2) |
| EPR | `Technical/docs/series/S###_EPR.md` | Only if extended |
| Loading script | `scripts/loading/L##_*.py` | Yes (Stage 4) |
| Processing script | `scripts/processing/P##_*.py` | Yes (Stage 4) |
| Reference values | `validation/reference_values/S###_reference.json` | Recommended |
| Validation scripts | `scripts/validation/V##_*.py` | Yes (Stage 4c) |
| Manual adjustment scripts | `scripts/manual/M##_*.py` | If adjustments needed |
| Exploration scripts | `scripts/exploration/E##_*.py` | Optional (never deleted) |
| Chopped CSV | `data/final-data/chopped/S###_*.csv` | Yes (Stage 5) |
| Extenbook | `data/final-data/extenbooks/*S###*.xlsx` | Yes (Stage 5) |

### Tier 2 Series (Raw Input Tables)

| Artifact | Expected Path Pattern | Required? |
|----------|-----------------------|-----------|
| Loading script | `scripts/loading/L##_*.py` | Yes |
| Registry entry | `series_registry.json` with `"tier": 2` | Yes |

Per figure:

| Artifact | Expected Path Pattern | Required? |
|----------|-----------------------|-----------|
| FPR | `Technical/docs/figures/Fig#.#_FPR.md` | Recommended |
| Figure CSV | `data/final-data/figures/Fig#.#.csv` | Yes (Stage 5b) |

### Project-Level Artifacts (v2.2+)

| Artifact | Expected Path | Required? |
|----------|---------------|-----------|
| DECISION_LOG.md | `docs/DECISION_LOG.md` | Yes (if decisions made) |
| ASSUMPTIONS.md | `docs/ASSUMPTIONS.md` | Yes (if assumptions documented) |
| provenance_index.json | `provenance/provenance_index.json` | Recommended |
| VALIDATION_REPORT.json | `data/final-data/VALIDATION_REPORT.json` | Yes (Stage 4c) |
| ADJUSTMENT_MANIFEST.json | `config/ADJUSTMENT_MANIFEST.json` | If M## scripts exist |

---

## Documentation Health Score

Computed as a weighted average of artifact coverage:

```
Health = (research × 15% + decomposition × 10% + dpr × 15% + epr × 10%
          + scripts × 15% + reference_values × 10% + outputs × 15% + fpr × 10%)
```

Where each term is the coverage percentage for that artifact type (0-100). The weights reflect the relative importance of each artifact type to agent comprehension and pipeline correctness.

**Tier-aware adjustment**: Tier 2 series are excluded from the denominator for artifact types they are exempt from (decomposition, DPR, EPR, processing script, extenbook). This prevents Tier 2 tables from artificially deflating the health score. The `series_inventory` shows a `tier` field for each series so agents can distinguish Tier 1 from Tier 2.

| Score | Rating |
|-------|--------|
| >= 90 | GREEN — project well-documented |
| >= 70 | YELLOW — functional with gaps |
| < 70 | RED — significant documentation gaps |

---

## The Documentation Contract Pattern

Every Anu Framework skill defines a **Documentation Contract** specifying:

1. **Creates**: What artifacts this skill produces
2. **Expects**: What artifacts must exist before this skill runs
3. **Must Update on Completion**: What documentation/state files this skill must update when it finishes work

The Ledger validates these contracts by checking that each completed stage's expected artifacts actually exist.

---

## Commands

| Command | Description |
|---------|-------------|
| `/anu-ledger generate` | Regenerate `ANU_LEDGER.json` from current filesystem state |
| `/anu-ledger generate --chapter N` | Scope generation to a single chapter |
| `/anu-ledger status` | Print summary: health score, coverage, top action items |
| `/anu-ledger validate` | Check for gaps; exit with error if mandatory artifacts missing |
| `/anu-ledger gaps` | List all missing artifacts sorted by priority |

### Generator Script

The Ledger is produced by `Technical/ANU_REPLICATOR/scripts/utils/ledger_generator.py`:

```bash
cd Technical/ANU_REPLICATOR
python scripts/utils/ledger_generator.py                    # Generate ledger
python scripts/utils/ledger_generator.py --validate         # Validate only (exit code 1 if gaps)
python scripts/utils/ledger_generator.py --chapter 2        # Scope to one chapter
python scripts/utils/ledger_generator.py --report           # Print human-readable report
```

The generator can also be invoked via `replicate.py --ledger`.

---

## Agent Orientation Protocol

When entering a project that uses the Anu Framework:

1. Read `.claude/instructions.md` — understand workflow and rules
2. Read `Technical/ANU_LEDGER.json` — understand current state
3. Read `Technical/PIPELINE_STATE.json` — understand stage progress
4. Read the latest `Technical/Handoffs/HANDOFF_*.md` — understand last session's work
5. Begin work on highest-priority action items from the Ledger

---

## Integration with Anu Framework

| Skill | Relationship |
|-------|-------------|
| **Anu Build** | The orchestrator regenerates the Ledger after every stage advance (`anu-build ledger`); `PIPELINE_STATE.json` feeds into the Ledger |
| **Anu Ingestion** | Registry feeds Ledger's series list; Ledger validates ingestion artifacts |
| **Anu Review** | D12 Documentation dimension uses Ledger coverage percentages |
| **Anu Research** | Ledger tracks research.json existence per series |
| **Anu Extension** | Ledger tracks EPR existence for extended series |
| **Anu Replicator** | `replicate.py --ledger` regenerates after pipeline runs |
| **Anu Chopped** | Chopped catalog freshness tracked in Ledger catalogs section |
| **Anu Publish / Anu Drive / Anu Archive** | Cutting a distribution package is a shipped-artifact event — regenerate the Ledger afterward so its `distribution` section records the package name, version, channel (publish / drive / archive), and timestamp |

### Distribution events

When any Stage-8 channel ships a package, regenerate the Ledger so it records the event under a `distribution` block:

```json
"distribution": {
  "publish":  {"version": "1.0.0", "shipped": "2026-05-14", "target": "github.com/..."},
  "drive":    {"version": "1.3",   "shipped": "2026-05-14", "package": "my-replication_Drive_v1.3"},
  "archive":  {"version": "1.0",   "shipped": "2026-05-14", "package": "my-replication_Archive_v1.0"}
}
```

This gives any agent entering the project an immediate view of what has been shipped, in which version, to which channel — without scanning `Outputs/`.

---

## Acceptance Gates

A regenerated Ledger is accepted when:

- [ ] It was regenerated from the current filesystem — not carried over from a prior session
- [ ] `/anu-ledger validate` exits 0 (it exits 1 when a mandatory artifact is missing)
- [ ] Every series in `series_registry.json` appears in `series_inventory`, with its `tier` recorded
- [ ] Tier 2 series are scored only on loading script + registry entry, and are excluded from the denominator for the artifact types they are exempt from
- [ ] `coverage` percentages and `documentation_health` are recomputed, not stale
- [ ] `action_items` is populated for every gap the scan found
- [ ] After any Stage-8 channel ships, the `distribution` block records the package name, version, channel, and timestamp

The Ledger is a reporting artifact: apart from `validate`'s exit code, it does not itself block the pipeline. The gate that *uses* it is `anu-review` D12, which reads its coverage percentages.

---

## Documentation Cascade Writes

| Cascade File | Trigger | Content Written |
|-------------|---------|-----------------|
| `Technical/ANU_LEDGER.json` | After every pipeline stage advance, before every handoff | Full regeneration from the filesystem scan: `artifacts`, `coverage_counts`, `coverage_pct`, `series_inventory`, `figures_inventory`, `stale_files`, `action_items`, and — after any Stage-8 channel ships — `distribution` |
| Mirror in `reports/` | Simultaneously with the canonical copy, during pipeline runs | Identical schema; never the source of truth |
| Console report | On `/anu-ledger status`, `/anu-ledger gaps`, or `--report` | Health score, coverage table, top action items — a view of the JSON, not a separate artifact |

The Ledger writes no `STEP_LOG.jsonl` or `NARRATIVE.md` entries of its own: it is the artifact the other skills' cascades point at.

---

## Anti-Patterns

| # | DO NOT | Consequence |
|---|--------|-------------|
| 1 | Hand-edit `ANU_LEDGER.json` | It is generated from a filesystem scan; the next run overwrites the edit, and until then the file misreports what exists |
| 2 | Treat the Ledger as prose documentation | It is a structured inventory, not an explanation — the "how" lives in each skill's SKILL.md |
| 3 | Advance a pipeline stage without regenerating it | The next agent orients on stale state and re-does or skips work |
| 4 | Hand off without regenerating it | Session work becomes invisible to the next session |
| 5 | Penalize a Tier 2 series for a missing DPR, decomposition, processing script, or extenbook | Tier-aware scoring exempts them; counting them deflates the health score and manufactures false gaps |
| 6 | Read the Replicator mirror as the source of truth | `Technical/ANU_LEDGER.json` is canonical; the mirror is a copy written during pipeline runs |
| 7 | Ship a distribution package without regenerating afterwards | The `distribution` block misses the event, and agents must scan `Outputs/` to find out what shipped |
| 8 | Reconstruct project state by listing directories instead of reading the Ledger | Defeats the purpose of the manifest and misses the `stale_files` / `action_items` analysis |

---

## Data Repository Integration

**Not applicable.** The Ledger inventories artifacts the project itself produces — research JSONs, decompositions, DPRs/EPRs, L/P/V/M/E scripts, reference values, chopped CSVs, extenbooks, figure CSVs, and the project-level records listed above. It does not read, validate, or record `Inputs/data-repository/` checkouts. Data-repository provenance is recorded by `anu-ingestion` at load time (in the DPR) and audited by `anu-doctor`'s project-mode compliance check.

---

## Anu Framework Context

- **Pipeline Stage**: Cross-cutting (regenerated after every stage advance)
- **Upstream**: All stages (reads PIPELINE_STATE.json, series_registry.json)
- **Downstream**: Anu Review (D12 uses Ledger for coverage data)
- **Adequacy Relevance**: Should track ADEQUACY_REPORT.json as a project artifact in the artifact inventory
- **Key Handoff**: ANU_LEDGER.json is the master artifact inventory consumed by Review

## Documentation Contract

| Aspect | Detail |
|--------|--------|
| **Creates** | `ANU_LEDGER.json` |
| **Expects** | `series_registry.json`, `PIPELINE_STATE.json` |
| **Must Update** | Regenerate Ledger after any pipeline stage completion, before `/handoff` |

---

## Version History

- **v1.0** (March 2026) - Initial release
- **v1.1** (March 2026) - Documented tier-aware scoring for Tier 2 series; split artifact types table into Tier 1 and Tier 2; added tier-aware health score adjustment
- **v2.0** (March 2026) - Generalized: replaced the project-specific schema example with generic placeholders; removed stale project-specific notes
- **v2.1** (March 2026) - Minor refinements
- **v2.2** (April 2026) - Added tracking for v6.0 artifacts: V## validation scripts, M## manual adjustment scripts, E## exploration scripts, DECISION_LOG.md, ASSUMPTIONS.md, provenance_index.json, VALIDATION_REPORT.json, ADJUSTMENT_MANIFEST.json
- **v3.0** (2026-09-05) - Aligned to the Anu Framework v12.3 common template. Documented the canonical `anu-ledger-v12.0` schema: per-series, artifact-major `artifacts.<SID>` entries with seven required booleans plus `stage`, `status_enum`, `last_action_at`/`last_action_step_id` and resolved `artifact_paths`, alongside `coverage_counts` / `coverage_pct` (`anu-doctor` P17 checks `schema_version`; P25 checks inventory size against the registry series count; `status_enum` must come from the enforced Status Taxonomy). Added an explicit Documentation Cascade Writes section. Refreshed `allowed-tools` and `part-of`.

---

## Canonical References

- [`ANU_FRAMEWORK_GLOSSARY.md`](../../docs/ANU_FRAMEWORK_GLOSSARY.md) — shared vocabulary for all framework terms.
- [`SERIES_REGISTRY_SCHEMA.md`](../../docs/SERIES_REGISTRY_SCHEMA.md) — the formal `series_registry.json` schema.

---

*Part of the Anu Framework v12.3 — Project Documentation Manifest*
