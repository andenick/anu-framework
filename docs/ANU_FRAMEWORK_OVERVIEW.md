# Anu Framework v12.3 — Complete Architecture Overview

**Version**: 12.3
**Date**: September 5, 2026
**Location**: `docs/ANU_FRAMEWORK_OVERVIEW.md`

> **Changelog 2026-09-05 (v12.3).** Framework v12.2 → v12.3 — **the enforcement release**. The framework described fifteen defect classes that no check actually enforced; this release closes them in code. (1) **anu-doctor v2.12**: project mode gains twelve checks — **P45** path literals resolve, **P46** no silently-swallowed exceptions, **P47** UTF-8-safe writers, **P49** no credential values (reported as `path:line` plus the first four characters, never the value), **P06b** status taxonomy on every registry dialect, **P29b** coverage claims backed by the shipped data, **P44** units vs source with magnitude guards, **P09b** data authenticity (a random-number producer under an external-agency source), **P48** index claims measured against the registry, **P50** rights carried into the export, **P51** export parity, and **P40b** anchor independence by expected-red (a validator that still passes on shuffled, negated or scaled input is vacuous). It also becomes **read-only by default** — `--write-matrix` and `--stamp` opt in — and gains a **registry-shape gate**: array-form registries are normalised, anything else exits 3 `UNSUPPORTED-LAYOUT` instead of a traceback. Framework mode gains **D20** (the replication-package contract) and **D22** (entry-point integrity). (2) **anu-publish v2.3**: gate extended to **P01–P17** with **P16_RIGHTS_CARRIED** and **P17_EXPORT_PARITY**, plus a new generic package generator, `generate_package_registry.py`. (3) **anu-ingestion v5.5**: the object-keyed `series` block is canonical for project registries, and the status-taxonomy table is the *enforced* vocabulary rather than advisory prose. (4) New specs: [`ANU_PACKAGE_SCHEMA.md`](ANU_PACKAGE_SCHEMA.md) (the schema-1.1 replication-package contract D20 enforces) and [`RECERTIFICATION.md`](RECERTIFICATION.md) (a "certified / 0 FAIL" claim is valid only for the doctor version and date that issued it — P48 enforces it). `SERIES_REGISTRY_SCHEMA.md` reconciled to 2.3.0 with `validation.expected_red`. (5) Thirteen skills brought to their current versions. (6) Self-tests ship in `tests/`: one expected-red case per new check.
>
> **Changelog 2026-08-15 (skill release).** anu-doctor v2.7 and anu-ingestion v5.4: `retired[:reason]` becomes a terminal series status, inheriting every `data_unavailable*` exemption. A series that has been withdrawn is now distinguishable from one whose data was never available. No framework version bump.
>
> **Changelog 2026-07-10 (skill release).** anu-doctor v2.5 → v2.6 and anu-publish v2.2, from a remediation pass on the checkers themselves. **P24** repaired and promoted WARN→FAIL (it had been reading a ledger key that no longer existed, so a stale ledger passed silently). New **P32b** (reference-value key-space shape), **P41** (a registry status must be *earned* by its validator's verdict), **P42** (predecessor ↔ crosswalk bijection, which catches a swapped predecessor link that the forward-only P14 missed), **P43** (validation-report freshness). **P40** redesigned from a metadata predicate into a round-trip census over every published series. **P28** widened to accept namespaced decision ids. anu-publish `audit.py` gained the full internal-reference pattern class and a `--layout`/`--dry-run` path for non-canonical project trees. No framework version bump.
>
> **Changelog 2026-06-10 (v12.2).** Framework v12.1 → v12.2 — the **web-readiness release** (triggered by a downstream website platform overhaul). (1) **Series ID Spec v2.2** (anu-ingestion v5.2): canonical prefixes now `{D: primary, XS: extra}`; legacy `AS`/`ES`/`AD` rejected by anu-doctor P12; XS entries carry `xs_class` (`appendix` | `external_study`) + `xs_attribution`, which drive website sectioning (XS sections render after all primary series, split appendix vs other-study). New mandatory registry fields: `display_name`, `publish`, `triage`; per-subseries `label`+`units`, `mixed_*` units banned. (2) **anu-publish v2.1**: P10/P11 scrub gates promoted WARN→FAIL (workspace paths had shipped to the public web); new `web` packaging profile — the formal Anu→website export contract (publish-filtered registry + chopped CSV + parquet + generated `data_dictionary.csv` + explainers + scrubbed DPRs + `WEB_MANIFEST.json`; downloads contract CSV+parquet only); new gates P13 (dictionary), P14 (units), P15 (no unpublished series). (3) **anu-docs v3.0**: the **Anu Explainer** — web-facing per-series artifact with fixed five-section template and hard Web-Format Rules (no file paths, no wide tables, KB-anchored quotes); DPR repositioned as downloadable full-provenance "agent context"; DOC11/DOC12 gates. (4) New canonical website/data standards (SITE_SPEC_PROTOCOL, SITE_BUILD_ORCHESTRATION, STUDY_PAGE_STANDARD, ANU_NAMING_STANDARD, EDUCATIONAL_DISCLAIMER_STANDARD, UNITS_VALIDATION_STANDARD, PANEL_CONSTRUCTION_RUBRIC) — these govern the downstream website build and are **not** shipped in this repository. (5) Canonical **"Two namespaces"** section added below — series-ID prefixes vs pipeline-stage prefixes are different vocabularies; site explainers must copy from it.
>
> **Changelog 2026-05-24 (v12.1).** Framework v12.0 → v12.1. Decision-doc folder reactivated for *new* canonical decisions (the 0001–0006 set remains archived/integrated into specs). Two new decisions added: **Decision 0007** — canonical verbatim-quote schema for research JSONs (records inside `entries[]` with `entry_type == "verbatim_quote"`; top-level `verbatim_quotes[]` and inline-legacy fields deprecated) — migrated across all 64 research JSONs of the reference replication in v1.1 Phase 1; and **Decision 0008** — `validation.reference_values` is year-keyed scalars only, non-year statistics split into a new companion field `validation.derived_statistics` (registry schema v2.3.0+). New framework-level capabilities promoted from the reference replication v1.1 + v1.2: `anu-doctor` standard scripts now ship at `tools/check_framework.py` and `check_project.py` as canonical wrappers (no longer per-project authoring); `extension_year_range` field convention codified (separate from `year_range` so book-period min/max stays stable when extension data is added); `artifacts.derived_no_l01` exemption flag for derived series that legitimately have no L01 loader; stock-form primary support for rate-of-profit series (`DIV-012` pattern — `construction: "stock_form"` allowed where the source measured a stock rather than a flow). check_framework continues to PASS on 21 active skill folders (19 current + 2 superseded; the v12.1 text called the pair "redirect stubs", which they never were in this repository — see "Superseded skills" below). No skill-version bumps required — v12.1 is a spec/decisions-layer release.
>
> **Changelog 2026-05-16 (v12.0).** Framework v11.0 → v12.0. Major consolidation: `anu-rebuild` + `anu-pipeline` merged into **anu-build** — a single master orchestrator with 9 stages (0 INVENTORY through 8 DISTRIBUTION), computed construction order via topological sort, mandatory acceptance gates, and a 4-file documentation cascade (STEP_LOG.jsonl, BUILD_NARRATIVE.md, ANU_BUILD_MANIFEST.json, SUBSERIES_PLAN.json). All 18 active SKILL.md files rewritten to a common 11-section template enforced by new anu-doctor D16 check. Two archived skill folders (`anu-shiny-archived-20260509`, `anu-standard-v2-removed-20260509`) deleted. anu-doctor extended with D16–D19 (framework) and P15–P20 (project) checks. New canonical docs were planned — `ANU_BUILD_PROTOCOL.md`, `SKILL_DEPENDENCY_GRAPH.md`, `ANU_AUDIT_REPORT_20260516.md`, plus 5 JSON schemas. **None of those were ever written, and this repository ships none of them.** What it does ship, added in July 2026, is `docs/schemas/skill_graph.json` (generated from the `requires:` frontmatter by `tools/generate_skill_graph.py`) and `docs/schemas/anu_build_manifest.schema.json` (describing the manifest `anu-build init` actually writes). LEDGER and PIPELINE_STATE schemas extended to v12.0. Skill count: 20 → 19 (net: −anu-rebuild −anu-pipeline +anu-build = −1). All 18 active stage/floating/infrastructure skills version-bumped. Deprecated skills retained as redirect stubs.
>
> **Changelog 2026-05-15 (v11.0).** Framework v10.0 → v11.0. Two new skills: anu-scaffold and anu-rebuild. Ten existing skills version-bumped. `anu-data` renamed to `anu-architecture`.
>
> **Changelog 2026-05-14 (v10.0).** Integration sweep: anu-pipeline v3.1, anu-review v4.1, new SKILL_VERSION_MATRIX.md.

---

## What is the Anu Framework?

The Anu Framework is a **21-skill framework — 19 current pipeline skills plus 2 superseded-but-still-shipped skills — for agent-driven data construction, empirical research, and reproducible publication** that produces outputs reproducible without agents. It covers the full lifecycle from research through distribution, orchestrated by `anu-build` — a master skill that drives every other skill through a methodical 9-stage pipeline with computed construction order, mandatory gates, and a documentation cascade that enables reliable multi-agent handoffs.

---

## The 19 current pipeline skills

| # | Skill | Version | Stage | Location | Purpose |
|---|-------|---------|-------|----------|---------|
| 1 | **Anu Research** | v3.0 | Stage 1 | `anu-research/SKILL.md` | Mine KB for quotes, references, methodology per series |
| 2 | **Anu Adequacy** | v2.0 | Stage 2 (gate) | `anu-adequacy/SKILL.md` | Post-research statistical readiness gate |
| 3 | **Anu Ingestion** | v5.5 | Stage 3 | `anu-ingestion/SKILL.md` | Registry, DPRs, FPRs, decompositions, status taxonomy, Series ID Spec v2.2 (D/XS) |
| 4 | **Anu Extension** | v4.2 | Stage 4 | `anu-extension/SKILL.md` | Extension methodology, EPRs, divergence register |
| 5 | **Anu Scaffold** | v2.1 | Stage 5 (sub) | `anu-scaffold/SKILL.md` | Generate L01/P02/V03 stubs from registry entries |
| 6 | **Anu Replicator** | v4.2 | Stage 5 | `anu-replicator/SKILL.md` | L01/P02/V03 reproduction package |
| 7 | **Anu Chopped** | v3.0 | Stage 6a | `anu-chopped/SKILL.md` | Machine-readable CSV format |
| 8 | **Anu Extenbook** | v4.0 | Stage 6b | `anu-extenbook/SKILL.md` | Human-readable 4-sheet Excel workbooks |
| 9 | **Anu Visualize** | v6.1 | Stage 7 | `anu-visualize/SKILL.md` | Interactive visualization (Plotly Dash / R Shiny) |
| 10 | **Anu Publish** | v2.3 | Stage 8a | `anu-publish/SKILL.md` | GitHub replication channel + `web` export contract (P01–P17 gate) |
| 11 | **Anu Drive** | v2.0 | Stage 8b | `anu-drive/SKILL.md` | Google Drive consumer channel |
| 12 | **Anu Archive** | v2.0 | Stage 8c | `anu-archive/SKILL.md` | Audit-grade transparency channel |
| 13 | **Anu Review** | v5.1 | Floating | `anu-review/SKILL.md` | Quality audit (14 dimensions + D13/D14 gates) |
| 14 | **Anu Docs** | v3.0 | Floating | `anu-docs/SKILL.md` | Per-series documentation (T1/T2/T3 tiers) + the Anu Explainer (web-facing) |
| 15 | **Anu Variant** | v2.0 | Floating | `anu-variant/SKILL.md` | Methodology variant tracking (VPRs) |
| 16 | **Anu Ledger** | v3.0 | Infrastructure | `anu-ledger/SKILL.md` | Artifact inventory + per-series stage tracking |
| 17 | **Anu Architecture** | v3.0 | Infrastructure | `anu-architecture/SKILL.md` | Format standard (BEA/BLS/FRED cache schemas) |
| 18 | **Anu Doctor** | v2.12 | Infrastructure | `anu-doctor/SKILL.md` | Framework (D01–D22) + project (P01–P51) self-audit; read-only by default |
| 19 | **Anu Build** | v1.3 | Orchestrator | `anu-build/SKILL.md` | **NEW** — Master orchestrator: 9-stage pipeline + cascade |

All skills are located under `skills/`. The authoritative per-skill version matrix is [`SKILL_VERSION_MATRIX.md`](SKILL_VERSION_MATRIX.md). `anu-doctor` enforces that the matrix, this table, and every skill's frontmatter stay in agreement.

**Code is source of truth.** When framework executable code (`check_project.py`, `check_framework.py`, SKILL.md frontmatter `version:` fields, the schema validator) diverges from human-readable documentation, the code wins — docs get updated to match. anu-doctor's D-checks are the mechanical enforcement layer. There is no separate decision-log channel: decisions land directly in the canonical spec (`SERIES_REGISTRY_SCHEMA.md`, the affected `SKILL.md`, the framework rules file) with rationale in commit messages.

### Superseded skills (2) — still shipped in full

`anu-pipeline` and `anu-rebuild` were merged into `anu-build` in v12.0. They are
**not** redirect stubs, and this repository does not describe them as such: both
still ship complete instructions (~300 and ~550 lines, seven templates between
them), and `anu-doctor` counts all 21 skills as active and holds all 21 to the
same 11-section template.

**Resolved (July 2026).** The pair is retained in full, because reducing it to
stubs would delete the framework's most detailed pipeline-stage tables and its
only end-to-end rebuild runbook, and `anu-build` does not restate either. What
changed instead is that they now tell the truth about their own status: each
opens with a superseded banner pointing at `anu-build`, each frontmatter
`description` leads with the supersession, and `anu-ledger` no longer declares
`requires: anu-pipeline` (it requires only `anu-ingestion`). The count everywhere
in this repository is **21 shipped = 19 current + 2 superseded**.

| # | Skill | Version | Status | Location | Notes |
|---|-------|---------|--------|----------|-------|
| 20 | **Anu Pipeline** | v3.2 | Superseded | `anu-pipeline/SKILL.md` | Superseded by `anu-build` |
| 21 | **Anu Rebuild** | v1.1 | Superseded | `anu-rebuild/SKILL.md` | Superseded by `anu-build` (mode=rebuild) |

### Retired skill folders (deleted in v12.0)

- `anu-shiny-archived-20260509` — superseded by anu-visualize v5.0
- `anu-standard-v2-removed-20260509` — superseded by anu-ingestion v4.0

---

## Architecture

### Data Flow

```
                    Anu Architecture (format standard)
                    ==================================

Knowledge Base Extractions
        |
        v
  Stage 0: [Anu Build]        -->  ANU_BUILD_MANIFEST.json, SUBSERIES_PLAN.json
        |
        v
  Stage 1: [Anu Research]     -->  S###_research.json
        |
        v
  Stage 2: [Anu Adequacy]     -->  ADEQUACY_REPORT.json [GATE: score >= 80]
        |
        v
  Stage 3: [Anu Ingestion]    -->  series_registry.json, DPRs, Decompositions
        |
        v
  Stage 4: [Anu Extension]    -->  Extension methodology, EPRs
        |
        v
  Stage 5: [Anu Scaffold]     -->  L01/P02/V03 stubs
           [Anu Replicator]   -->  L01/P02/V03 package, VALIDATION_REPORT.json
        |
        +---> Stage 6a: [Anu Chopped]    -->  Validated CSVs
        +---> Stage 6b: [Anu Extenbook]  -->  4-sheet Excel workbooks
        |
        v
  Stage 7: [Anu Visualize]    -->  Interactive app + figure exports
        |
        v
  Stage 8a: [Anu Publish]     -->  GitHub replication repo
  Stage 8b: [Anu Drive]       -->  Google Drive consumer package
  Stage 8c: [Anu Archive]     -->  Audit-grade transparency package

  FLOATING:  [Anu Review]     -->  Quality audit at ANY stage
  FLOATING:  [Anu Docs]       -->  Per-series documentation (T1/T2/T3 tiers)
  FLOATING:  [Anu Variant]    -->  Methodology variant tracking

  INFRASTRUCTURE:
  [Anu Ledger]    -->  Artifact inventory (auto-regenerated after every step)
  [Anu Doctor]    -->  Framework + project consistency audit
  [Anu Build]     -->  Orchestrates all of the above via 4-file cascade
```

### Documentation Cascade (NEW in v12.0)

Every anu-build step produces exactly three writes:
1. **STEP_LOG.jsonl** — append-only event stream (one JSON line per action)
2. **ANU_LEDGER.json** — per-series artifact state (regenerated)
3. **BUILD_NARRATIVE.md** — chronological human/LLM-readable narrative (appended)

Plus at stage boundaries:
4. **PIPELINE_STATE.json** — top-level orchestration state (updated)

The full multi-agent handoff specification lives in `anu-build/SKILL.md`; a separate `ANU_BUILD_PROTOCOL.md` is referenced by older revisions but is not part of this repository.

### Data Integrity Constraints (MANDATORY)

**No Synthetic Data**: No skill may generate synthetic, estimated, or placeholder data. Every value must trace to a published source or documented analytical method. If data is unavailable, status is `data_unavailable` and the output is empty.

**No Proxies**: Extensions must use the EXACT same data source the original author used. Substitutions require a Concept Match Justification and `"proxy": true` flag.

**No Lazy Splices on Formulas**: If the original computed a formula, the extension must compute the same formula with extended components. Growth-rate splice is only valid for directly-observed time series.

**Content Type Classification**: Every series must be classified as `time_series`, `cross_sectional`, `theoretical`, or `derived`. Extensions only apply to `time_series`.

### Single Source of Truth: series_registry.json

Every output format reads from `series_registry.json`. See [`SERIES_REGISTRY_SCHEMA.md`](SERIES_REGISTRY_SCHEMA.md) for the schema specification.

### Two Namespaces (CANONICAL — site explainers copy from here)

The framework uses two **unrelated** letter-prefix vocabularies. Conflating them produces wrong public copy (it happened on live sites — a series-ID first letter was presented as a pipeline stage).

**1. Series-ID prefixes** identify *what a data series is* (Series ID Spec v2.2, anu-ingestion):

| Prefix | Meaning |
|---|---|
| `D` (project alias: `S`) | Primary series — from the book or study being replicated |
| `XS` | Extra series — book-appendix series (`xs_class: appendix`) or series from another study (`xs_class: external_study`) |

**2. Pipeline-script phase prefixes** identify *what a script does* (anu-architecture):

| Prefix | Meaning |
|---|---|
| `S##` | Setup |
| `L##` | Loading — fetch/read raw source data |
| `P##` | **Processing — and processing only** (construction, transformation) |
| `V##` | Validation — check outputs against benchmarks |
| `M##` | Manual adjustment (documented) |
| `A##` | Analysis |
| `O##` | Output |
| `E##` | Exploration |

A series ID's first letter says **nothing** about pipeline stages, and a script prefix says nothing about series classification. Public-facing "how this was built" copy must describe the pipeline using the script-phase table (counts derived from the replicator script inventory), and describe the catalog using the series-ID table — never by counting series IDs' first letters.

---

## Data Repository Integration (across all stages)

A **canonical data repository** (a versioned, checkout-based store of economic
source data) can serve as the framework's primary external data source. Where one
is configured, integration touches every stage:

| Stage | How it touches the data repository |
|---|---|
| **Stage 1 — anu-research** | Research JSONs cite repository sources by `data_source_id` (matches `AUTHORITATIVE_COUNTS.json` keys). |
| **Stage 2 — anu-adequacy** | +1 score if a cited source is in the repository and live; -1 if cited but absent from the repository and the open-API set. |
| **Stage 2.5 — Data Acquisition** | Project creates `inputs/data-repository/[SOURCE]/` checkouts per the data-checkout contract. PROVENANCE.md records `data_source_id`, version, file hashes. |
| **Stage 3 — anu-ingestion** | L## loaders import `lib/data/data_loader.py`. Never read the repository's canonical store directly. |
| **Stage 4 — anu-extension** | EPRs record the repository source + snapshot timestamp. Extension refreshes the checkout when the canonical updates. |
| **Stage 5 — anu-replicator** | `lib/data/data_loader.py` is the canonical helper. Hash-stamps every load against the repository version. |
| **Stage 6 — anu-chopped / anu-extenbook** | Output formats record `data_source_id` in subsource metadata. |
| **Stage 7 — anu-review** | D13 Data Authenticity gate checks: every repository-sourced series has valid PROVENANCE + non-drifting hashes. |
| **Stage 8 — anu-publish / anu-archive** | Published manifests include the `data_repo_version` pinned at construction time. |

**Canonical references**:
- `<data-repository>/AUTHORITATIVE_COUNTS.json` — the only valid count source
- `<data-repository>/docs/DATA_CHECKOUT_CONTRACT.md` — checkout contract (PROVENANCE fields)
- Integration governance for the data repository lives in that repository, not in this one. This framework specifies only how a project *consumes* a checkout (the rows above); it ships no data-repository governance document.

**Anti-patterns** (anu-doctor flags):
- Project ingests data via custom API clients that duplicate repository collectors
- Hardcoded paths into the repository's canonical store
- Reading through another project's checkout instead of maintaining own
- Citing hand-curated record counts ("64.9M") instead of pointing at `AUTHORITATIVE_COUNTS.json`

---

## How to Build a New Project

```
/anu-build init --project <path> --mode fresh
/anu-build run-to-completion
```

Or step by step:
1. `/anu-build init --mode fresh` — Stage 0: generate manifest + construction plan
2. `/anu-build run-stage 1` — Research
3. `/anu-build run-stage 2` — Adequacy gate
4. `/anu-build run-stage 3` — Ingestion
5. `/anu-build run-stage 4` — Extension
6. `/anu-build run-stage 5` — Replication (L01/P02/V03 in topo order)
7. `/anu-build run-stage 6` — Output (chopped + extenbooks)
8. `/anu-build run-stage 7` — Visualization
9. `/anu-build run-stage 8` — Distribution (publish + drive + archive)

Run `/anu-build status` at any point to see progress. Run `/anu-build handoff` to close a session.

---

## Reference Implementations

- **The example replication** (`<workspace>/example-replication/`) — replication of Anwar Shaikh's *Capitalism: Competition, Conflict, Crises* (2016). Most complete project; exercises all skills. The v11.0 reference.
- **The reference replication** (`<workspace>/reference-replication/`) — replication of Shaikh & Tonak's *Measuring the Wealth of Nations* (1994). 64 series, first project built end-to-end on anu-build v12.0.

---

## Paper Target Ledger (Replication Contract Phase)

**Added 2026-05-27 (additive).**

Empirical-paper replication projects under the Anu Framework — where Python
output must agree with a published paper's tables/figures and/or a canonical
Stata log — should adopt the **Paper Target Ledger Protocol** (summarized below; the
standalone `PAPER_TARGET_LEDGER_PROTOCOL.md` document is not shipped in this
repository) during the contract-gate / W2.5-equivalent phase (roughly Stage 3 ingestion +
Stage 5 replicator, between data load and headline comparison).

The protocol codifies five documented "target is the bug" failure modes from
Study 12 (W4.6, W7.0, W7.1, W8A, W8B):

1. **Hand-typed transcription error** (W4.6 sign-flipped targets)
2. **Wrong Stata log block** (W7.0 rolling-window vs full-sample IRLS)
3. **Wrong paper table row** (W7.1 Baseline vs Richer Model)
4. **Misread-prior-conclusion** (W8A handoff inverted a FIX doc's verdict)
5. **Bar-chart visual-read** (W8B Figure IX bar-heights treated as precise)

Operational rule: **first 10 minutes on the target, not the code.** When Python
selectively disagrees with a target while other metrics match, the first
hypothesis is that the target is wrong. Reference implementation:
`projects/<project>/Technical/studies/<study>/code/lib/target_ledger.py`
(study-local; promotion to a shared framework module pending maintainer approval).

Adoption is opt-in until the next framework-level review. Projects in the
"protocol does not apply" category (no canonical Stata source; first-of-its-kind
extraction with no published table; pipeline contract-gates) remain valid.

---

## Canonical References

- [`SKILL_VERSION_MATRIX.md`](SKILL_VERSION_MATRIX.md) — per-skill version table
- [`ANU_FRAMEWORK_GLOSSARY.md`](ANU_FRAMEWORK_GLOSSARY.md) — shared vocabulary
- [`SERIES_REGISTRY_SCHEMA.md`](SERIES_REGISTRY_SCHEMA.md) — registry schema
- [`ANU_PACKAGE_SCHEMA.md`](ANU_PACKAGE_SCHEMA.md) — the replication-package contract (schema 1.1) that anu-doctor D20 enforces
- [`RECERTIFICATION.md`](RECERTIFICATION.md) — when a certification claim expires, and what has to be re-run
- [`DATA_PROVENANCE_STANDARDS.md`](DATA_PROVENANCE_STANDARDS.md) — provenance chain spec
- [`GETTING_STARTED.md`](GETTING_STARTED.md) — first-run guide

Not shipped in this repository, though older revisions referenced them:
`SKILL_DEPENDENCY_GRAPH.md`, `ANU_BUILD_PROTOCOL.md`,
`protocols/PAPER_TARGET_LEDGER_PROTOCOL.md`, `docs/schemas/`, `docs/standards/`.
The dependency graph is derivable from each skill's `requires:` frontmatter; the
build protocol and the target-ledger discipline are described in
`anu-build/SKILL.md` and in this document respectively.

---

*Anu Framework v12.3 — Data Construction, Empirical Research, and Reproducible Publication*
*Location: docs/ANU_FRAMEWORK_OVERVIEW.md*
