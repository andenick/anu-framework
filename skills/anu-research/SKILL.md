---
name: anu-research
version: "3.0"
description: "Systematically mine every quote, reference, footnote, methodology description, and piece of information relevant to constructing a particular data series. Includes an agent-executed port procedure for migrating a predecessor project's research JSONs under a new ID scheme, instead of re-mining the Knowledge Base. Stage 1 of the Anu Framework pipeline; writes STEP_LOG, NARRATIVE, and LEDGER patches on every action."
when-to-use: "Agent needs to mine a Knowledge Base for quotes, methodology, footnotes, or research context before constructing a data series; OR port research JSONs from a predecessor project under a new ID scheme."
search-hints: "research mine quotes methodology footnote knowledge base series dossier port predecessor migrate"
argument-hint: "[action] [series_id]"
allowed-tools: Read, Write, Bash, Glob, Grep, Edit
requires: none
part-of: Anu Framework v12.3
---

### Execution and evidence requirements

This edition is Anu Framework 12.3. Resolve versions from docs/SKILL_VERSION_MATRIX.md and docs/ANU_FRAMEWORK_OVERVIEW.md, and implementation from the shipped schema and executables. Historical version entries describe their original releases.

Retain actual model identity, non-authorship, original-source reading, rendered-page review and exact-byte evidence. Missing independent evidence remains UNVERIFIED; repeated author checks do not establish independence. No score alone establishes certification. STEP_LOG changes use anu-build/lib/cascade.py::append_step_log; never bypass its lock or pre-hash check.

Inputs are read-only originals. Missing values, unavailable sources and unsupported layouts stay explicit. Never synthesize observations or substitute proxies silently. Units, source/version hashes, transformations and per-subseries labels must trace through the registry to every output. Preserve failed attempts and prior artifacts. Changes to validated bytes require renewed evidence.

Local preparation does not authorize email, upload, push, deploy or external deposit. Explicit owner instruction is required for each outbound scope. Record preparation separately from dispatch. Public exports require a reviewed inventory and applicable rights, exclude unpublished series and arms, and distinguish code licensing from data/source rights.

Both compact and full verbatim_quote entries must satisfy the original-source and independent-verifier quote contract. Compact content is not a quotation merely because it exists. SID migration changes structured identifiers only; preserve quotation/source bytes and reverify any changed evidence. Pipeline-derived values cannot serve as independent anchors. Research-only work may precede adequacy; construction may not bypass its gate.

# Anu Research v3.0

Systematically find **every possible quote, reference, footnote, methodology description, and piece of information** relevant to constructing a particular data series. Store as structured JSON associated with each series ID. This research dossier is the foundation for all downstream outputs.

---

## Stage Position

**Stage 1 — RESEARCH.** The first working stage: it runs after the Stage 0 inventory and before adequacy (Stage 2) and ingestion (Stage 3).

This follows the canonical stage sequence in `anu-build/SKILL.md`. The "Anu Framework Context" block further down this file still carries the older stage numbering that predates that sequence; where the two disagree, the canonical sequence governs.

---

## Purpose

Before constructing or extending any data series, an agent must deeply understand what the original author did. The Anu Research skill produces a structured `S###_research.json` file that captures:

- Direct quotes from book text about the series
- Appendix methodology descriptions (construction instructions)
- Footnote and endnote source citations
- Figure context (how the series is discussed in the narrative)
- Data caveats, known issues, or author notes
- Reindexing notes (why a particular base year was chosen)
- Splicing notes (how series were combined)
- Cross-references to other series that share sources or interact

---

## When to Use

Use Anu Research **before** any of the following:

- Creating a series decomposition (`S###_DECOMPOSITION.md`)
- Building loading or processing scripts (L## / P##)
- Writing DPRs or EPRs
- Populating the `series_registry.json`

The research output is a **prerequisite** for Anu Ingestion and feeds programmatically into all downstream outputs.

---

## Prerequisites

1. **Knowledge Base exists**: Knowledge Base extractions of book text, appendices, footnotes available (typically in `knowledge_base/` or a KB directory)
2. **Series ID assigned**: The series has a canonical ID (`D001`, `S001`, `XS003`, …) per the Series ID Specification v2.2 in `anu-ingestion/SKILL.md`
3. **Chopped data available**: The Anu Chopped CSV for the series exists in the project's Chopped directory
4. **Adequacy Check passed** (recommended): `CH{N}_ADEQUACY_REPORT.json` exists for the chapter with `overall_adequacy` >= ADEQUATE. If absent, warn but proceed — adequacy can be assessed retroactively

---

## Inputs

| Artifact | Path / Pattern | Required |
|----------|---------------|----------|
| KB chapter files | `knowledge_base/ch##_topic.md` | Yes |
| KB appendix files | `knowledge_base/ch##_appendices.md` | Yes |
| KB methodology summary | `knowledge_base/appendix_methodology_summary.json` | Yes |
| Series ID assignment | `Technical/series_registry.json` or the Chopped CSV README | Yes |
| Chopped CSV for the series | Project Chopped directory | Yes |
| Adequacy report | `Technical/docs/chapters/CH{N}_ADEQUACY_REPORT.json` | Recommended |
| Crosswalk CSV (port only) | `MIGRATION/crosswalk.csv` | Port procedure only |
| Predecessor research JSONs (port only) | `Inputs/Salvaged/<predecessor>/research/*.json` | Port procedure only |

---

## Data Extraction Obligation

When mining the KB for a series, the agent MUST check whether the Knowledge Base extraction contains actual annual data tables — not just benchmark summaries or narrative descriptions. If annual data tables exist in any chunk:

1. **Flag them explicitly** in the research output
2. **Include table location** (chunk, page, table number)
3. **Extract the data** as part of the research process — do not defer to a later stage
4. **Never approximate** what can be extracted directly

Common failure mode: a Knowledge Base extraction contains a complete 28-year annual data table, but the agent reads only the narrative summary and generates synthetic data from the summary statistics. This is unacceptable — always extract the actual table data.

---

## Workflow

### Step 0: Verify Adequacy

Before beginning research, check if `Technical/docs/chapters/CH{N}_ADEQUACY_REPORT.json` exists for the chapter. If it exists and `overall_adequacy` is ADEQUATE or EXEMPLARY, proceed. If INSUFFICIENT or BLOCKED, run `/anu-adequacy check [chapter]` first to identify and remediate gaps. If no report exists, warn the user and proceed with research (adequacy can be assessed retroactively).

### Step 1: Identify the Series

Determine the series ID, chapter, and associated figures. Check the `series_registry.json` if it exists, or the Chopped CSV README.

### Step 2: Search Knowledge Base

For the given series, systematically search:

1. **Appendix methodology text** — The primary source. Search for the series name, figure number, and data source names. Extract every sentence that describes how the data was constructed.
2. **Chapter body text** — Search for figure references (e.g., "Figure 2.1"), data discussions, and interpretive context.
3. **Footnotes and endnotes** — Search for source citations, data access dates, and methodological notes.
4. **Other chapters** — Search for cross-references where this series or its sources appear in other chapters.
5. **Bibliography** — Identify full citations for all sources mentioned.

### Step 3: Classify Each Finding

Classify each finding by type. Two entry formats are supported (see Output Format below):

| Type | Description |
|------|-------------|
| `methodology_description` | How the series was constructed |
| `source_citation` | Citation of an original data source |
| `figure_context` | How the series appears in a figure or narrative |
| `data_caveat` | Known limitations, adjustments, or warnings |
| `reindexing_note` | Why/how a base year change was made |
| `splicing_note` | How two series were combined |
| `units_note` | Unit definitions, conversions, or clarifications |
| `cross_reference` | Reference to another series sharing sources |
| `errata` | Known errors or corrections |

### Step 4: Record Confidence Level

| Confidence | Meaning |
|------------|---------|
| `exact_quote` | Verbatim text from the source |
| `paraphrase` | Faithful restatement of the source |
| `inference` | Deduced from context, not explicitly stated |

### Step 5: Compile Citations

For each original data source referenced, create a citation entry with:
- `citation_id` (C001, C002, ...)
- `full_citation` (complete bibliographic reference)
- `short_cite` (abbreviated form for inline use)
- `subseries` (which subseries this source feeds)
- `type` (primary_source, secondary_source, methodology_reference)

### Step 6: Write Methodology Summary

Synthesize all findings into a concise `methodology_summary` paragraph that explains the complete construction in plain language.

### Step 7: Write S###_research.json

Save the compiled research to `Technical/research/S###_research.json` using the output format below.

---

## Outputs

| Output | Path | Format | When |
|--------|------|--------|------|
| Research dossier | `Technical/research/S###_research.json` | JSON — schema in Output Format below | Every mining run (Step 7) |
| Porting log | `MIGRATION/PORTING_LOG.md` | Markdown table, one row per predecessor series | Only when running the port procedure |

The research JSON is the deliverable — this skill writes no report, index, or state file of its own, and the Documentation Contract below records no follow-up updates. Any data tables found in the KB during mining are extracted into the dossier rather than deferred (see Data Extraction Obligation above). Ported dossiers additionally carry `ported_from`, `ported_at`, and `port_mode` in their top-level metadata.

---

## Output Format

File: `S###_research.json`

Two entry formats are supported within the `entries` array:

### Full Format (preferred for complex multi-subseries construction)

The v2.0 schema adds `entry_id`, `subseries_affected`, `confidence`, `source_refs`, and `kb_reference` fields to each entry. These fields enable cross-referencing with the SourceReference system in `series_registry.json` and the provenance index.

```json
{
  "series_id": "S001",
  "series_name": "US Industrial Production Index",
  "chapter": 2,
  "figures": ["Fig2.1"],
  "research_date": "2026-03-07",
  "researcher": "agent",
  "kb_sources_searched": [
    "ch02_turbulent_trends.md",
    "ch18_appendices.md",
    "appendix_methodology_summary.json"
  ],
  "entries": [
    {
      "entry_id": "R001",
      "type": "methodology_description",
      "source_location": "Appendix 2, p. 843",
      "quote": "The industrial production index is constructed from...",
      "relevance": "primary_construction",
      "subseries_affected": ["S001-A", "S001-B", "S001-C", "S001-D"],
      "confidence": "exact_quote",
      "source_refs": ["SRC-BEA-LTEG", "SRC-FRB-INDPRO"],
      "kb_reference": "ch02_turbulent_trends.md#section-industrial-production"
    }
  ],
  "citations": [
    {
      "citation_id": "C001",
      "full_citation": "Bureau of Economic Analysis, Long Term Economic Growth, 1860-1970, Table A-15, p.185",
      "short_cite": "BEA LTEG 1966, TA15",
      "subseries": ["S001-A"],
      "type": "primary_source"
    }
  ],
  "methodology_summary": "The author constructs the series by splicing two industrial production indices...",
  "known_issues": [],
  "cross_references": ["S007 (uses same BEA LTEG source for manufacturing)"],
  "adequacy_refs": {
    "L1_kb_pages": ["page_120_methodology.md", "page_310_table_E2.csv"],
    "L3_data_sources": ["BEA NIPA Table 6.2D", "BEA LTEG Table A-15"],
    "L5_validation": ["external_2013_exploitation_rates.csv"]
  }
}
```

### Compact Format (acceptable for batch creation)

When creating research files for many series in a chapter simultaneously, a streamlined entry format is acceptable. **Example (reference implementation, S034):**

```json
{
  "series_id": "S034",
  "series_name": "US Industry Average Rates of Profit",
  "chapter": 7,
  "figures": ["Fig7.15"],
  "research_date": "2026-03-06",
  "researcher": "agent",
  "kb_sources_searched": ["ch07_real_competition.md", "ch18_appendices.md"],
  "entries": [
    {
      "entry_type": "methodology_description",
      "content": "Average rate of profit for 30 competitive US industries...",
      "source_ref": "Appendix 7.1, section III (Author 2008)"
    },
    {
      "entry_type": "source_citation",
      "content": "BEA GDP-by-Industry tables (NAICS) 1987-2005...",
      "source_ref": "BEA NIPA, Wealth Tables"
    }
  ],
  "citations": [
    {
      "id": "Author_2008",
      "full": "Author, A. 2008. 'Competition and Industrial Rates of Return.'"
    }
  ],
  "methodology_summary": "S034 computes the cross-sectional average ROP...",
  "known_issues": ["Data only covers 1987-2005"],
  "cross_references": ["Appendix7_ropdataUSind.csv (S217)"],
  "adequacy_refs": {
    "L1_kb_pages": ["ch07_real_competition.md", "ch18_appendices.md"],
    "L3_data_sources": ["BEA GDP-by-Industry NAICS tables"],
    "L5_validation": []
  }
}
```

**Key differences**: Compact entries use `entry_type`/`content`/`source_ref` instead of `entry_id`/`type`/`source_location`/`quote`/`relevance`/`subseries_affected`/`confidence`. Compact citations use `id`/`full` instead of `citation_id`/`full_citation`/`short_cite`/`subseries`/`type`. Both formats are valid and consumed correctly by downstream outputs.

### v2.0 Entry Fields (Full Format)

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `entry_id` | string | Yes | Unique ID within the file (R001, R002, ...) |
| `type` | string | Yes | Entry classification (see Step 3 above) |
| `source_location` | string | Yes | Page/section reference in KB |
| `quote` | string | Yes | Verbatim or paraphrased text |
| `relevance` | string | Yes | How this relates to construction |
| `subseries_affected` | array | Yes (v2.0) | Which subseries IDs this finding impacts |
| `confidence` | string | Yes (v2.0) | `exact_quote`, `paraphrase`, or `inference` |
| `source_refs` | array | New (v2.0) | SourceReference IDs from `series_registry.json` sources block (e.g., `["SRC-BEA-LTEG"]`) |
| `kb_reference` | string | New (v2.0) | Path to the KB file and section where this finding originates |

### adequacy_refs Field (v1.3+)

The optional `adequacy_refs` object traces research findings back to adequacy-verified sources across three layers:
- **L1_kb_pages**: KB files that were the primary sources for this research (links to Adequacy Layer 1)
- **L3_data_sources**: Raw data sources identified for construction/extension (links to Adequacy Layer 3)
- **L5_validation**: External validation datasets identified for this series (links to Adequacy Layer 5)

This field is populated during research and later cross-checked by Anu Review to verify that all adequacy-identified sources were actually used.

---

## Programmatic Incorporation

The `S###_research.json` is consumed by every downstream output:

| Output | How Research is Used |
|--------|---------------------|
| **Anu Extenbook** | "Research" sheet: one row per entry with columns entry_id, type, source_location, quote, subseries_affected |
| **Anu Chopped CSV** | Row 1 metadata: methodology_summary appended to source description |
| **Anu Visualize (Dash)** | "Research Notes" panel: filterable table of all entries for selected series |
| **Anu Replicator** | Console output: prints methodology_summary in series header; P## scripts load research for context |
| **DPR** | Citations section populated from research.json citations array |
| **EPR** | Methodology comparison section references research entries |
| **series_registry.json** | Research file path recorded; entry count tracked |

---

## Commands

| Command | Description |
|---------|-------------|
| `/anu-research mine [series_id]` | Mine KB for all references to a series |
| `/anu-research mine-chapter [chapter]` | Mine KB for all series in a chapter |
| `/anu-research validate [series_id]` | Check research.json completeness |
| `/anu-research summary [series_id]` | Print methodology summary |
| `/anu-research citations [series_id]` | List all citations for a series |
| `/anu-research cross-refs [series_id]` | Find cross-references to other series |

---

## Acceptance Gates

### Per-Series Quality Gates

For each `S###_research.json`:

- [ ] At least one `methodology_description` entry exists
- [ ] All original data sources have corresponding `source_citation` entries
- [ ] All figures referencing this series have `figure_context` entries
- [ ] `methodology_summary` accurately describes the full construction
- [ ] `citations` array has full bibliographic info for every source
- [ ] `cross_references` lists all related series
- [ ] `kb_sources_searched` lists all KB files consulted

For full-format entries (preferred when time permits):
- [ ] All reindexing operations have `reindexing_note` entries
- [ ] All splicing operations have `splicing_note` entries
- [ ] `confidence` is set correctly for every entry (prefer `exact_quote`)
- [ ] `subseries_affected` is populated for each entry

Port runs carry an additional set of gates — see § Port procedure → Port Completion Gates.

---

## Documentation Cascade Writes

| Cascade File | Trigger | Content Written |
|-------------|---------|-----------------|
| `STEP_LOG.jsonl` | Every action (mine, mine-chapter, validate, port) | `{action, series_id, timestamp, status, entry_count}` |
| `NARRATIVE.md` | Every action | Human-readable summary of what was mined or ported, and the key findings behind it |
| `ANU_LEDGER.json` | Stage 1 completion for a series or cohort | Patch: `research_coverage` updated for the processed series |
| `MIGRATION/PORTING_LOG.md` | Every port decision, including drops and deferrals | One row per predecessor research file: `new_id, old_id, mode, reason` |

The research JSON itself remains the deliverable; the cascade files record that it was produced and why.

---

## Integration with Anu Framework

| Skill | Relationship | Artifact Flow |
|-------|-------------|---------------|
| **Anu Adequacy** (Stage 2) | Downstream — adequacy validates research sufficiency | `S###_research.json` → adequacy assessment |
| **Anu Ingestion** (Stage 3) | Downstream — research is a prerequisite for decomposition | `S###_research.json` → decomposition documents, DPRs |
| **Anu Extension** (Stage 4) | Downstream — EPRs reference research entries for methodology comparison | `S###_research.json` → EPR methodology comparison |
| **Anu Replicator** | Consumer — P## scripts load research.json for context | `S###_research.json` → console reporter prints methodology summary |
| **Anu Extenbook** | Consumer — Research sheet auto-generated | `S###_research.json` → Research sheet rows |
| **Anu Visualize** | Consumer — Research Notes panel reads entries | `S###_research.json` → filterable research table |
| **Anu Review** | Scorer — D3 Research Coverage dimension | `S###_research.json` → completeness score |
| **Anu Build** | Orchestrator — Research is Stage 1 | Stage gate checked before Stage 2 |

---

## Template

Template file: `templates/RESEARCH_TEMPLATE.json`

---

## Anu Framework Context

- **Pipeline Stage**: 1 (RESEARCH)
- **Upstream**: a Knowledge Base exists (PDF extractions, data imports). A prior chapter adequacy report is recommended, not required — adequacy is Stage 2 and can be assessed retroactively.
- **Downstream**: Stage 2 Adequacy, Stage 3 Ingestion, Stage 4 Extension, Anu Extenbook
- **Adequacy Relevance**: Research traces findings back to adequacy-verified KB sources via the `adequacy_refs` field
- **Key Handoff**: `S###_research.json` consumed by Adequacy (assessment), Ingestion (decompositions, DPRs), Extension (EPRs), Extenbook (Research sheet)

---

## Data Repository Integration

When a series' source is held in a shared data repository rather than in the Knowledge Base, cite it by the repository's **canonical source ID**, not by a local path or an ad-hoc name, so that `anu-adequacy` scoring and `anu-ingestion` loader generation stay deterministic. Record the citation on the research entry:

```json
{
  "source_type": "data_repository",
  "data_source_id": "<canonical source id>",
  "data_repo_version_at_research_time": "<version>"
}
```

The research stage only *cites* the repository — it never checks a source out and never copies data. Checkout, provenance verification and hash recording happen at Stage 3 (`anu-ingestion`), and the DPR carries the resulting `data_source_id`, `data_repo_version` and provenance hash.

---

## Port procedure (agent-executed, no script)

When the agent is rebuilding a predecessor project (`anu-build` with `mode=rebuild`, Wave W.1), the predecessor's per-series research JSONs are often worth salvaging. The framework provides no automated porter — the agent decides per-file what to do.

### Inputs

- `Inputs/Salvaged/<predecessor>/research/*.json` — read-only predecessor research files
- `MIGRATION/crosswalk.csv` — agent-decided mapping `old_id, new_id, name, status, notes`

### Procedure (one pass per cohort)

For each predecessor research JSON in the cohort's scope:

1. **Look up the new SID** in `MIGRATION/crosswalk.csv`. If `new_id` is blank (`deferred` status) or `dropped`, skip this file and note in `MIGRATION/PORTING_LOG.md`.

2. **Decide the port mode** by reading the predecessor's research content:
   - **`verbatim`** — content is accurate, just needs SID find-and-replace. Cheapest. Use when the predecessor's research is high-quality and the new project doesn't change construction substantively.
   - **`rewrite`** — content needs substantive editing (methodology changed, new sources added, errors corrected). Copy the predecessor's JSON as a starting point, then edit.
   - **`re-mine`** — predecessor's research is too sparse, wrong, or built against a different KB. Discard; follow the normal fresh-mine procedure (see Procedure section above).

3. **For verbatim or rewrite ports**:
   - Read the predecessor JSON
   - Find-and-replace `<old_id>` → `<new_id>` inside the JSON (both as keys and inside content strings)
   - Add to the top-level metadata:
     ```json
     "ported_from": "<old_id>",
     "ported_at": "2026-MM-DD",
     "port_mode": "verbatim" | "rewrite"
     ```
   - Write to `Technical/research/<new_id>_research.json`
   - If `rewrite`: edit the content as needed before saving

4. **For re-mine**: follow the normal mining procedure. Don't reference the predecessor file.

5. **Log every decision** in `MIGRATION/PORTING_LOG.md`. One row per series:
   ```
   | new_id | old_id | mode | reason |
   |--------|--------|------|--------|
   | S001   | T001   | verbatim | book content unchanged; only SID rewritten |
   | S007   | T007   | rewrite  | predecessor missed Appendix B-3 methodology |
   | S012   | T012   | re-mine  | predecessor research is 80% empty |
   | (drop) | T099   | dropped  | predecessor series not carried into rebuild |
   ```

### Port Completion Gates

- Every confirmed crosswalk row results in either a research JSON at the new SID, or a logged `dropped`/`deferred` decision
- Ported research JSONs have `ported_from`, `ported_at`, `port_mode` metadata
- `MIGRATION/PORTING_LOG.md` accounts for every predecessor research file
- `anu-doctor project` P03 (research-JSON ↔ registry alignment) PASSes after the port + registry update

---

## Anti-Patterns

| # | DO NOT | Consequence |
|---|--------|-------------|
| 1 | Read only the narrative summary when the KB chunk also contains an annual data table | The documented failure mode: a complete annual table is ignored and values are later manufactured from "mean = X, range Y–Z" |
| 2 | Defer extraction of a table you found to a later stage | Nobody comes back for it; the table is lost to the pipeline |
| 3 | Approximate a value that could be extracted directly | An avoidable error enters the construction chain with no flag on it |
| 4 | Mine a chapter whose adequacy report is INSUFFICIENT or BLOCKED without remediating first | Research is built on sources that were already known to be inadequate |
| 5 | Record an entry without `source_location` (and `kb_reference` in full format) | The quote cannot be traced back or verified by review |
| 6 | Label a paraphrase or an inference as `exact_quote` | Downstream EPRs and DPRs quote it as verbatim source text |
| 7 | Leave `kb_sources_searched` empty | No record of what was searched, so coverage gaps are invisible |
| 8 | Write a citation that was not found in the Knowledge Base | An invented bibliographic reference propagates into the DPR and the published methodology |
| 9 | Port a predecessor dossier verbatim when it is sparse, wrong, or built against a different KB | Re-mine instead; a verbatim port launders stale research into the new project |
| 10 | Port or drop a predecessor dossier without a row in `MIGRATION/PORTING_LOG.md` | The predecessor file is unaccounted for and the port cannot be audited |

---

## Documentation Contract

| Aspect | Detail |
|--------|--------|
| **Creates** | `S###_research.json` in `Technical/research/` |
| **Expects** | KB files in `knowledge_base/`, series ID assigned |
| **Must Update on Completion** | No additional updates required — the research.json itself is the deliverable |

---

## Version History

- **v1.0** (March 2026) - Initial release
- **v1.1** (March 2026) - Added compact entry format as valid alternative; updated quality checklist for both formats; updated template to use compact format
- **v1.2** (March 2026) - Generalized: replaced project-specific methodology text with generic terms; labeled the reference-implementation examples
- **v1.3** (March 2026) - Added adequacy_refs field for traceability to adequacy-verified sources
- **v2.0** (April 2026) - research.json v2.0 schema: added entry_id, subseries_affected, confidence as required fields in full format; added source_refs (links to SourceReference system in series_registry.json) and kb_reference fields; v2.0 entry fields table
- **v2.1** (May 2026) - Documented the **port procedure** (agent-executed, not a script): given a predecessor project's research JSONs and a crosswalk CSV, the agent copies each predecessor research JSON to its new SID, find-and-replaces old SID references inside, adds `ported_from` + `ported_at` metadata, and logs the decision in `MIGRATION/PORTING_LOG.md`. No script automates this — the agent decides per-file whether the port is verbatim, requires rewriting, or should be re-mined fresh. Used by the rebuild runbook's Wave W.1 to salvage prior research effort.
- **v3.0** (2026-09-05) - Aligned to the Anu Framework v12.3 common template. Added a machine-listed Inputs table (KB chapter/appendix/methodology files, registry, chopped CSV, adequacy report, and the port-only crosswalk + predecessor dossiers); promoted the quality checklist to **Acceptance Gates** with per-series and port-completion tiers; added **Documentation Cascade Writes** (STEP_LOG + NARRATIVE + LEDGER + PORTING_LOG) and a **Data Repository Integration** section (cite repository sources by canonical ID at research time; checkout and provenance hashing belong to Stage 3). Corrected the pipeline context — adequacy is Stage 2 and therefore *downstream* of research, not a Stage 0 gate — and the integration table alongside it. Rebuild references now point at `anu-build` with `mode=rebuild`; series IDs cite Series ID Spec v2.2.

---

## Canonical References

- [`ANU_FRAMEWORK_GLOSSARY.md`](../../docs/ANU_FRAMEWORK_GLOSSARY.md) — shared vocabulary for all framework terms.

---

*Part of the Anu Framework v12.3 — Comprehensive Data Construction Framework*

## Quote validation

Run `python skills/anu-research/scripts/validate_research_quotes.py <file-or-directory> [...]` from the framework checkout. Each requested directory must contain research files. Exit 0 means the structural contract passed, 1 means a failed input or entry, and 2 means missing arguments.

A `quote` contains verbatim source wording. Put paraphrase and inference in `paraphrase` or `content`. `confidence: exact_quote` requires nonempty quoted text. A `verbatim_check: true` claim requires `verifier`, a source `locator`, and `checked_utc` in ISO-8601 UTC. Agent digests, summaries and syntheses cannot supply quotations. These checks establish structure; source accuracy and verifier independence require separate evidence.
