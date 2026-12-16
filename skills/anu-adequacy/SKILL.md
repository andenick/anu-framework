---
name: anu-adequacy
version: "2.0"
description: "Post-research readiness gate that validates whether data sources, series definitions, and construction logic are sufficient to proceed to ingestion. Produces an ADEQUACY_REPORT.json with six-layer scoring. Stage 2 of the Anu Framework pipeline; writes STEP_LOG, NARRATIVE, and LEDGER patches on every action."
when-to-use: "User wants to check if a chapter is ready for pipeline processing, or validate Knowledge Base sufficiency after research."
search-hints: "adequacy readiness gate validate knowledge base sufficient ready post-research layer score"
allowed-tools: Read, Write, Bash, Glob, Grep, Edit
argument-hint: "[action] [chapter]"
requires: anu-research
part-of: Anu Framework v12.3
---

### Execution and evidence requirements

This edition is Anu Framework 12.3. Resolve versions from docs/SKILL_VERSION_MATRIX.md and docs/ANU_FRAMEWORK_OVERVIEW.md, and implementation from the shipped schema and executables. Historical version entries describe their original releases.

Retain actual model identity, non-authorship, original-source reading, rendered-page review and exact-byte evidence. Missing independent evidence remains UNVERIFIED; repeated author checks do not establish independence. No score alone establishes certification. STEP_LOG changes use anu-build/lib/cascade.py::append_step_log; never bypass its lock or pre-hash check.

Inputs are read-only originals. Missing values, unavailable sources and unsupported layouts stay explicit. Never synthesize observations or substitute proxies silently. Units, source/version hashes, transformations and per-subseries labels must trace through the registry to every output. Preserve failed attempts and prior artifacts. Changes to validated bytes require renewed evidence.

Local preparation does not authorize email, upload, push, deploy or external deposit. Explicit owner instruction is required for each outbound scope. Record preparation separately from dispatch. Public exports require a reviewed inventory and applicable rights, exclude unpublished series and arms, and distinguish code licensing from data/source rights.

Gate precedence: L6 BLOCKED vetoes the weighted score; any scored layer below 60 blocks, any below 70 caps at INSUFFICIENT. Stage 3 requires overall >=80 and no blocking layer/veto. Page completeness 94.6% fails the >=95% check; footnotes 88.9% fail >=90%. L6 must be explicitly recorded, never silently inferred from five layer scores.

# Anu Adequacy v2.0

A post-research readiness check that validates whether the Knowledge Base, series definitions, data sources, construction logic, and validation data are sufficient to construct all series in a chapter with full traceability. Produces an `ADEQUACY_REPORT.json` artifact that gates entry to Stage 3 (Ingestion).

---

## Stage Position

**Stage 2 — ADEQUACY GATE** in the canonical stage sequence maintained by `anu-build`: it runs after Stage 1 (Research) and gates entry to Stage 3 (Ingestion).

> **Legacy state-key note.** Projects scaffolded before the framework-wide stage renumbering wrote the pipeline-state key `stage_0_adequacy` and described this skill as running *before* Research. The canonical key is `stage_2_adequacy` and the canonical position is post-research; tooling that walks an older project tree should accept either key rather than treating the older one as absent.

---

## Purpose

Before constructing any data series, an agent must verify that sufficient information exists to:
1. Understand what the original author did (source text)
2. Define every series and subseries (registry completeness)
3. Obtain all raw data inputs (data source availability)
4. Trace every transformation from input to output (construction logic)
5. Verify the result against published values (validation data)

Without this check, agents discover missing information mid-pipeline, producing artifacts with gaps that compound through downstream stages.

---

## When to Use

Run Anu Adequacy **after** Anu Research (Stage 1) and **before** Anu Ingestion (Stage 3):

- When a chapter's research JSONs are written and the chapter is a candidate for ingestion
- When starting a new chapter in an existing project
- When starting a new data construction project
- When significant new KB material has been added
- When reviewing whether a project is ready for the rest of the pipeline
- As a periodic health check during long-running construction projects

---

## Prerequisites

1. **Research complete**: Stage 1 research JSONs exist for the chapter's series — adequacy without research is an incomplete assessment
2. **Knowledge Base exists**: Some form of KB (Knowledge Base extractions, page-level text, appendix files) is available
3. **Chapter scope identified**: The chapter number, expected series list, and associated figures are known (from a Chapter Investigation or similar scoping document)
4. **Project structure initialized**: The framework-standard directory structure exists (Inputs/, Technical/)

---

## Six Adequacy Layers

### Layer 1: Source Text Completeness

**Question**: Do we have all book pages, appendix pages, and methodology text needed to understand every series?

| Check | Method | Pass Criteria |
|-------|--------|---------------|
| Chapter narrative pages | Glob KB for page files covering the chapter's page range | >=95% of chapter page range has KB entries |
| Appendix/methodology pages | Glob KB for appendix pages referenced by the chapter | All referenced appendix pages present |
| Tables extracted | Cross-check expected data tables against KB tables/ directory | All referenced tables have CSV or structured extraction |
| Equations extracted | Cross-check key formulas against KB equations/ directory | All key equations have TEX/TXT extraction |
| Footnotes/endnotes | Verify methodology footnotes are findable in KB text | >=90% of cited footnotes locatable |

**How to assess**: Determine the chapter's page range from the book's table of contents or chapter investigation document. Glob `Technical/Knowledge_Base/text/` for `page_NNN_*.md` files. Count coverage. Check `Technical/Knowledge_Base/tables/` and `Technical/Knowledge_Base/equations/` for referenced items.

**Layer score**: Weighted average of check pass rates (pages 40%, tables 25%, equations 15%, appendix 10%, footnotes 10%).

### Layer 2: Series Definition Completeness

**Question**: Is every series fully defined with subseries, construction steps, and dependencies?

| Check | Method | Pass Criteria |
|-------|--------|---------------|
| Series inventory complete | Count registry entries vs. expected from chapter investigation | 100% of expected series registered |
| Subseries defined | Each registry entry has non-empty `subseries` array | No empty subseries |
| Construction documented | Each series has construction steps or decomposition reference | All have construction logic |
| Dependencies explicit | Cross-references and upstream dependencies listed | No orphan references |
| ID convention consistent | All IDs follow S### or T### pattern | No conflicts or gaps |

**How to assess**: Read `series_registry.json` (if it exists) or the chapter investigation document. Count expected vs. registered series. Verify each has subseries definitions and construction metadata.

**Note**: If the project has not yet created `series_registry.json`, score based on whether the chapter investigation or scoping document defines all expected series. The registry is created downstream, during Ingestion (Stage 3).

**Layer score**: Binary checks — each either passes (100%) or fails (0%). Average across all checks.

### Layer 3: Data Source Availability

**Question**: Can we actually obtain the raw data needed to construct each series?

| Check | Method | Pass Criteria |
|-------|--------|---------------|
| Book-period data present | Check absorbed CSV or Inputs/ for original digitized data | All book-period values accessible |
| API endpoints identified | For each extendable series, BEA/FRED/BLS table IDs documented | All extension sources identified |
| API data fetchable | Test API calls or verify cached data in Inputs/ | >=90% of API sources return data |
| External benchmarks located | Check Inputs/ExternalSources/ for validation datasets | Benchmarks for >=80% of key series |
| Structural breaks cataloged | Known methodology changes documented with bridge strategy | All breaks identified |

**How to assess**: Check `Inputs/` for source data files. If a `data_coverage_matrix.csv` exists, read it. For API sources, check if table IDs are documented in research JSONs or registry entries. Check `Inputs/ExternalSources/` for benchmark datasets.

**Layer score**: Weighted (book-period 30%, API identified 25%, API fetchable 20%, benchmarks 15%, breaks 10%).

### Layer 4: Construction Logic Verifiability

**Question**: Can we trace every output value back to its inputs through documented transformations?

| Check | Method | Pass Criteria |
|-------|--------|---------------|
| Decompositions exist | Glob for S###_DECOMPOSITION.md or T###_DECOMPOSITION.md | 100% of series have decompositions |
| Flow diagrams present | Check each decomposition has a Mermaid diagram | All have flow diagrams |
| Input chain complete | Verify terminal nodes in diagrams map to Layer 3 sources | No dangling inputs |
| Formulas documented | Key calculations (e.g., NSW = B_w + G_w - T_w) present | All derived series have explicit formulas |

**How to assess**: Glob `Technical/docs/series/` for decomposition files. Read each and verify Mermaid blocks exist. Cross-check terminal nodes against data sources identified in Layer 3.

**Note**: If decompositions don't exist yet (pre-Ingestion), assess from the chapter investigation and KB methodology descriptions. The question is: "Could an agent write the decomposition from available information?"

**Layer score**: Weighted (decompositions 40%, diagrams 20%, chain complete 25%, formulas 15%).

### Layer 5: Validation Data Sufficiency

**Question**: How will we know if our replication is correct?

| Check | Method | Pass Criteria |
|-------|--------|---------------|
| Figures mapped to series | Each figure in scope has associated series IDs | All figures mapped |
| Published values accessible | Author's original data in KB or absorbed CSV | Book-period benchmarks available |
| External validation sources | Independent estimates identified | >=1 external source per key series |
| Tolerance thresholds defined | Acceptable deviation documented | Thresholds set for key series |
| Cross-chapter constraints | Inter-series rules documented | Consistency rules defined |

**How to assess**: Check `FIGURE_SERIES_CATALOG.json` for figure-to-series mappings. Check absorbed CSVs for benchmark data. Check `Inputs/ExternalSources/` for independent validation datasets. Review chapter investigation for tolerance discussions.

**Layer score**: Weighted (figures 20%, published values 30%, external sources 25%, tolerances 15%, constraints 10%).

### Layer 6: Data Authenticity Readiness

**Question**: Will the planned data construction use only real data, or are synthetic placeholders planned?

| Check | Method | Pass Criteria |
|-------|--------|---------------|
| No synthetic series planned | Review series_registry.json status fields | No series has `"status": "synthetic"` |
| KB tables extracted | Verify all annual data tables in KB are parsed to CSV | 100% of available annual tables extracted |
| Data gaps documented | Review GAP_REGISTER for data availability | Each gap has an acquisition plan (API, digitize, request) |

**If any series would require synthetic data**: BLOCKED. The agent must acquire real data before proceeding.

**How to assess**: Grep series_registry.json for `synthetic` or `estimated_from_benchmarks`. Grep P## scripts for `np.random`. Check that every gap in the GAP_REGISTER has a resolution plan that doesn't involve fabrication.

**Layer score**: Binary — PASS (no synthetic planned) or BLOCKED (synthetic required).

---

## Output Format

**File**: `Technical/docs/chapters/CH{N}_ADEQUACY_REPORT.json`

```json
{
  "project": "[PROJECT_ID]",
  "chapter": 5,
  "assessment_date": "2026-03-22",
  "assessor": "agent",
  "version": "1.0",
  "overall_adequacy": "BLOCKED",
  "overall_score": 92.45,
  "layers": {
    "L1_source_text": {
      "score": 95,
      "status": "PASS",
      "checks": {
        "chapter_pages": {
          "expected": 56,
          "found": 53,
          "pct": 94.6,
          "status": "FAIL",
          "detail": "Pages 95-150; missing page_097, page_098, page_142"
        },
        "appendix_pages": {
          "expected": 12,
          "found": 12,
          "pct": 100.0,
          "status": "PASS"
        },
        "tables_extracted": {
          "expected": 5,
          "found": 5,
          "pct": 100.0,
          "status": "PASS",
          "detail": "page_310_table_E2.csv is primary"
        },
        "equations_extracted": {
          "expected": 4,
          "found": 4,
          "pct": 100.0,
          "status": "PASS"
        },
        "footnotes_captured": {
          "expected": 18,
          "found": 16,
          "pct": 88.9,
          "status": "FAIL"
        }
      },
      "gaps": ["Missing pages 097, 098 and 142. Two footnotes remain unverified."]
    },
    "L2_series_definition": {
      "score": 100,
      "status": "PASS",
      "checks": {},
      "gaps": []
    },
    "L3_data_availability": {
      "score": 85,
      "status": "PASS",
      "checks": {},
      "gaps": ["BEA SIC-era tables pre-1997 not available via API"]
    },
    "L4_construction_logic": {
      "score": 95,
      "status": "PASS",
      "checks": {},
      "gaps": []
    },
    "L5_validation_data": {
      "score": 88,
      "status": "FAIL",
      "checks": {},
      "gaps": ["No external validation for key intermediate accounts T507-T510"]
    },
    "L6_data_authenticity": {
      "status": "BLOCKED",
      "checks": {},
      "gaps": ["Authenticity readiness has not been assessed"]
    }
  },
  "blocking_gaps": ["L6 authenticity readiness not yet assessed"],
  "non_blocking_gaps": [
    "BEA SIC-era API gap affects extension only",
    "T507-T510 lack external validation (book-period intermediates)"
  ],
  "recommendation": "CANNOT PROCEED - assess L6 and remediate failed completeness checks",
  "remediation_checklist": []
}
```

### Overall Score Calculation

```
overall_score = (L1 * 0.25) + (L2 * 0.20) + (L3 * 0.25) + (L4 * 0.15) + (L5 * 0.15)
```

Weights reflect pipeline impact: source text and data availability are most critical.

### Adequacy Thresholds

| Rating | Score | Pipeline Gate |
|--------|-------|---------------|
| EXEMPLARY | >=95 | PROCEED |
| ADEQUATE | 80-94 | PROCEED (gaps documented) |
| INSUFFICIENT | 60-79 | REMEDIATE FIRST |
| BLOCKED | <60 | CANNOT PROCEED |

**Gate rule**: Any layer scoring below 60 makes the overall rating BLOCKED regardless of the weighted average. Any layer scoring below 70 caps the overall rating at INSUFFICIENT.

---

## Remediation Guidance

When gaps are found, the adequacy report includes a `remediation_checklist`:

| Gap Type | Remediation |
|----------|-------------|
| Missing KB pages | Run a PDF extraction or manual transcription for missing page range |
| Missing tables | Extract tables from book PDF using table extraction |
| Missing equations | Manually transcribe equations from book into TEX format |
| Undefined series | Create chapter investigation document defining all series |
| Missing API source IDs | Research BEA/FRED/BLS table catalogs for equivalent modern tables |
| No benchmark data | Search literature for independent estimates; check ExternalSources/ |
| Structural break undocumented | Research methodology changes; document bridge strategy |
| Missing decomposition source info | Mine KB more thoroughly; may need additional page extractions |

---

## Integration with Anu Framework

| Skill | Relationship | Artifact flow |
|-------|-------------|---------------|
| **Anu Research** (Stage 1) | Upstream — research must exist before the adequacy check | `S###_research.json` → adequacy assessment inputs |
| **Anu Ingestion** (Stage 3) | Downstream — gated by the adequacy rating | `ADEQUACY_REPORT.json` → ingestion prerequisite check |
| **Anu Review** | Scorer — D0 unweighted gate check | `ADEQUACY_REPORT.json` → D0 reports the score; it does not affect the 12-dimension weighted score |
| **Anu Build** | Orchestrator — Adequacy is Stage 2 | Stage gate checked; `PIPELINE_STATE.json` updated |
| **Anu Research** (`adequacy_refs`) | Cross-check — review verifies that research used the sources adequacy identified | `ADEQUACY_REPORT.json` layers → research `adequacy_refs` field |

### Pipeline Context

- **Pipeline Stage**: 2 (ADEQUACY GATE)
- **Upstream**: Stage 1 Research
- **Downstream**: Stage 3 Ingestion (gated), all subsequent stages
- **Adequacy Relevance**: IS the adequacy check — produces the `ADEQUACY_REPORT.json` that flows through all later stages
- **Key Handoff**: `ADEQUACY_REPORT.json` consumed by Ingestion (prerequisite gate), Review (D0), and the pipeline state (`stage_2_adequacy`)

### As a pipeline-state block

```json
{
  "stage_2_adequacy": {
    "status": "complete",
    "completed_date": "2026-03-22",
    "adequacy_score": 92,
    "adequacy_rating": "ADEQUATE",
    "artifact": "Technical/docs/chapters/CH5_ADEQUACY_REPORT.json"
  }
}
```

### As the Ingestion prerequisite

Anu Ingestion checks for the adequacy report before starting:
- If ADEQUATE or better: proceed with ingestion
- If INSUFFICIENT, resolve the gaps before starting ingestion.
- If BLOCKED: refuse to start ingestion

---

## Commands

| Command | Description |
|---------|-------------|
| `/anu-adequacy check [chapter]` | Run the full six-layer adequacy assessment for a chapter |
| `/anu-adequacy layer [N] [chapter]` | Run a single layer check (1-6) |
| `/anu-adequacy remediate [chapter]` | Generate remediation checklist from existing report |
| `/anu-adequacy status [chapter]` | Show current adequacy status and score |

---

## Documentation Cascade Writes

| Cascade file | Trigger | Content written |
|-------------|---------|-----------------|
| `STEP_LOG.jsonl` | Every action (check, layer, remediate) | `{action, chapter, timestamp, overall_score, rating, layer_scores}` |
| `NARRATIVE.md` | Every action | Human-readable summary of assessment results, gaps found, and remediation needed |
| `ANU_LEDGER.json` | Stage 2 completion for a chapter | Patch: `adequacy_coverage` updated; the chapter is marked as assessed |
| `PIPELINE_STATE.json` | Assessment completion | `stage_2_adequacy` block updated with score, rating, and artifact path |

---

## Documentation Contract

| Aspect | Detail |
|--------|--------|
| **Creates** | `Technical/docs/chapters/CH{N}_ADEQUACY_REPORT.json` |
| **Expects** | Research JSONs for the chapter's series, KB directory, chapter investigation or series list |
| **Must Update** | `PIPELINE_STATE.json` `stage_2_adequacy` on completion |
| **Gates** | Stage 3 (Ingestion) requires ADEQUATE or higher |

---

## Inputs

Every input below is one this SKILL.md's layer checks already read. Nothing is required to exist at a fixed path — a layer scores what it can find and records the rest as a gap.

| Input | Where it is read from | Used by |
|-------|----------------------|---------|
| Research JSONs for the chapter's series | `Technical/research/S###_research.json` (Stage 1 output) | All layers — adequacy is a post-research gate |
| Knowledge Base page extractions | `Technical/Knowledge_Base/text/page_NNN_*.md` | Layer 1 |
| Knowledge Base tables + equations | `Technical/Knowledge_Base/tables/`, `Technical/Knowledge_Base/equations/` | Layer 1, Layer 6 |
| Chapter scope (page range, expected series, figures) | Chapter investigation or equivalent scoping document | Layers 1, 2, 5 |
| `series_registry.json` | `Technical/series_registry.json` (may not exist yet — see the Layer 2 note) | Layers 2, 6 |
| Source data and cached API pulls | `Inputs/` | Layer 3 |
| `data_coverage_matrix.csv` | `Inputs/` (when the project maintains one) | Layer 3 |
| External benchmark datasets | `Inputs/ExternalSources/` | Layers 3, 5 |
| Decomposition documents | `Technical/docs/series/*_DECOMPOSITION.md` | Layer 4 |
| Figure-to-series mapping | `FIGURE_SERIES_CATALOG.json` | Layer 5 |
| GAP_REGISTER | The project's gap register | Layer 6 |
| P## processing scripts | The project's replicator code tree (grepped for `np.random`) | Layer 6 |

---

## Outputs

| Output | Location | Description |
|--------|----------|-------------|
| `CH{N}_ADEQUACY_REPORT.json` | `Technical/docs/chapters/` | The layer-by-layer assessment: per-layer scores, per-check counts, gaps, `overall_score`, `overall_adequacy`, `blocking_gaps`, `non_blocking_gaps`, `recommendation` |
| `remediation_checklist` | Inside the same report | Populated from the Remediation Guidance table when gaps are found; also what `/anu-adequacy remediate` re-derives |
| `stage_2_adequacy` block | `PIPELINE_STATE.json` | Status, completion date, score, rating, and the path to the report — written on completion per the Documentation Contract |
| Cascade entries | `STEP_LOG.jsonl`, `NARRATIVE.md`, `ANU_LEDGER.json` | Per-action log line, human-readable summary, and the `adequacy_coverage` ledger patch — see Documentation Cascade Writes |

This skill writes no data files, no code, and no series artifacts. Its only product is the assessment and the pipeline-state update it triggers.

---

## Acceptance Gates

The report itself is the gate. Its verdict is computed, not asserted:

| Rating | Score | Pipeline gate |
|--------|-------|---------------|
| EXEMPLARY | >=95 | PROCEED |
| ADEQUATE | 80–94 | PROCEED (gaps documented) |
| INSUFFICIENT | 60–79 | REMEDIATE FIRST |
| BLOCKED | <60 | CANNOT PROCEED |

Three overrides sit on top of the weighted average:

1. **Any layer below 60 → BLOCKED**, regardless of the weighted average.
2. **Any layer below 70 → capped at INSUFFICIENT**, regardless of the weighted average.
3. **Layer 6 is binary.** If any series would require synthetic data, the outcome is BLOCKED and real data must be acquired before proceeding — there is no partial credit.

Downstream consumers enforce the verdict: Anu Ingestion proceeds on ADEQUATE or better, requires remediation before starting on INSUFFICIENT, and refuses to start on BLOCKED. Anu Review reads the report as its unweighted D0 gate check.

---

## Anti-Patterns

| Anti-pattern | Why it's wrong | Do this instead |
|---|---|---|
| Averaging past a failing layer | A weighted mean can hide a layer at 40 | Apply the layer floors: <60 is BLOCKED, <70 caps at INSUFFICIENT |
| Proceeding to Ingestion on a BLOCKED report | The gate exists precisely to stop this | Remediate first; Anu Ingestion refuses to start on BLOCKED |
| Skipping individual layers to lift the overall score | The gate rule catches it: any layer below 60 forces BLOCKED regardless of the average | Score every layer, including the ones you expect to fail |
| Assessing adequacy with no research JSONs | Stage 2 consumes Stage 1 output; adequacy without research is an incomplete assessment | Run Anu Research first, then gate the chapter |
| Running adequacy on a chapter with no KB material at all | There is nothing to assess; the answer is trivially BLOCKED | Acquire or extract source material first |
| Treating INSUFFICIENT as ADEQUATE because the score is "close" | The threshold is 80; below it, remediation is required regardless of proximity | Remediate, then re-score |
| Leaving `remediation_checklist` empty on an INSUFFICIENT report | The next agent has no actionable step to take | Populate it from the Remediation Guidance table |
| Planning to fill a gap with synthetic or estimated values | Layer 6 exists to catch this before it enters the pipeline | Give every gap an acquisition plan (API, digitize, request) |
| Scoring a layer from impression rather than evidence | Every layer specifies a concrete "How to assess" procedure | Glob the KB, read the registry, check `Inputs/` — then score |
| Treating a missing `series_registry.json` as an automatic Layer 2 zero | The registry is created at Ingestion, downstream of this gate | Score Layer 2 from the chapter investigation or scoping document, per the Layer 2 note |
| Treating missing decompositions as an automatic Layer 4 zero | Decompositions are also written downstream | Ask the Layer 4 question: could an agent write the decomposition from what exists today? |
| Writing the report and stopping | The gate is only observable to the pipeline through state | Update `PIPELINE_STATE.json` `stage_2_adequacy` on completion |
| Ignoring Layer 6 because the other five pass | Layer 6 is binary; a single BLOCKED layer overrides the whole assessment | Score Layer 6 first and treat a synthetic-data plan as fatal |

---

## Data Repository Integration

Adequacy scoring treats **availability in a managed data repository** as a positive signal for Layer 3 (Data Source Availability). Where a project consumes sources through a shared, versioned data repository rather than scraping APIs project-locally, score each cited source as follows:

| Signal | Score contribution |
|--------|--------------------|
| The source resolves in the repository's authoritative inventory and has ingested data | **+1** |
| The repository knows the source but it is configured-only / has no ingested data yet | **0** |
| The source is cited but exists nowhere in the repository and has no acquisition plan | **−1** |

The point of the signal is to reward projects that either consume from a shared repository or propose a new repository source, rather than building a one-off private fetch path per project. A project with no data repository scores Layer 3 from `Inputs/` and the documented API sources alone — the absence of a repository is not itself a deduction.

---

## Version History

- **v1.0** (March 2026) — Initial release. Five-layer assessment framework. Learned from predecessor-project and reference-implementation gap analysis.
- **v1.1** (March 2026) — Added Anu Framework Context section; integrated with full suite awareness.
- **v1.2** (April 2026) — Version bump for Anu Framework v11.0 alignment; noted validation phase integration.
- **v2.0** (2026-09-05) — Rewritten to the framework common template. Confirmed as **Stage 2 — ADEQUACY GATE**: a post-research gate that runs after Stage 1 (Research) and gates Stage 3 (Ingestion), replacing the old pre-Research framing throughout (When to Use, Prerequisites, Integration, Pipeline Context). Pipeline-state key renumbered `stage_0_adequacy` → `stage_2_adequacy`, with a legacy-key note for older projects. Section heading corrected to **Six** Adequacy Layers (Layer 6 Data Authenticity was already specified). Added Documentation Cascade Writes (STEP_LOG + NARRATIVE + LEDGER + PIPELINE_STATE), a Data Repository Integration section, research JSONs as a first-class input, and six further anti-patterns. All substantive content preserved, including the six layers, scoring weights, thresholds and remediation guidance.

---

## Canonical References

- [`ANU_FRAMEWORK_GLOSSARY.md`](../../docs/ANU_FRAMEWORK_GLOSSARY.md) — shared vocabulary for all framework terms.

---

*Part of the Anu Framework v12.3 — Post-Research Readiness Gate*
