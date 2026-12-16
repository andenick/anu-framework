---
name: anu-archive
version: "2.0"
description: "Audit-grade transparency package. Bundles the complete provenance trail of an Anu Framework project — code, data, per-series and per-figure provenance records, knowledge-base extractions, validation logs, decision log, ledger, review history, methodology, and glossary — into a single versioned archive with a machine-readable manifest and SHA-256 checksums, suitable for attaching to a release, depositing with a DOI-minting repository, or distributing to peer reviewers and journal data editors."
when-to-use: "User wants to produce a comprehensive, audit-grade replication archive; generate the audit bundle that attaches to a release; give a peer reviewer or journal data editor everything needed to verify every value and every methodological decision; or create a future-proof snapshot of a completed data project"
search-hints: "archive deposit audit transparency provenance manifest checksum comprehensive replication package reviewer release"
argument-hint: "[generate|validate] [project_path]"
allowed-tools: Read, Write, Bash, Glob, Grep, Edit
requires: anu-replicator, anu-publish, anu-drive
part-of: Anu Framework v12.3
---

### Execution and evidence requirements

This edition is Anu Framework 12.3. Resolve versions from docs/SKILL_VERSION_MATRIX.md and docs/ANU_FRAMEWORK_OVERVIEW.md, and implementation from the shipped schema and executables. Historical version entries describe their original releases.

Retain actual model identity, non-authorship, original-source reading, rendered-page review and exact-byte evidence. Missing independent evidence remains UNVERIFIED; repeated author checks do not establish independence. No score alone establishes certification. STEP_LOG changes use anu-build/lib/cascade.py::append_step_log; never bypass its lock or pre-hash check.

Inputs are read-only originals. Missing values, unavailable sources and unsupported layouts stay explicit. Never synthesize observations or substitute proxies silently. Units, source/version hashes, transformations and per-subseries labels must trace through the registry to every output. Preserve failed attempts and prior artifacts. Changes to validated bytes require renewed evidence.

Local preparation does not authorize email, upload, push, deploy or external deposit. Explicit owner instruction is required for each outbound scope. Record preparation separately from dispatch. Public exports require a reviewed inventory and applicable rights, exclude unpublished series and arms, and distinguish code licensing from data/source rights.

For review, supply `--publish-manifest-sha256` using the independently reviewed digest of the rights-filtered Publish manifest. Only the listed files enter `code/`. The generator checks their paths, sizes and hashes against that manifest. It stops on a mismatch. Review the rights to the data and provenance separately.

Without a digest, the generator creates a private draft using `Technical/reference-replicator/`. The README and manifest label the draft. Keep it local.

Generated artifacts remain prepared until an explicitly authorized dispatch. Preserve the certified artifact replay identity checks; absent certification differs from mismatched bytes.

# Anu Archive v2.0

## Overview

| Property | Value |
|----------|-------|
| Skill Name | Anu Archive |
| Version | 2.0 |
| Part Of | Anu Framework v12.3 |
| Created | 2026-05-14 |
| Purpose | Bundle the complete, audit-grade provenance trail of a project into one versioned, checksummed archive |

---

## Stage Position

**Stage 8c — DISTRIBUTION.** The third of three sibling Stage-8 channels (8a `anu-publish` → GitHub, 8b `anu-drive` → Google Drive, 8c `anu-archive` → audit-grade archive). All three consume the same upstream outputs, serve different audiences, and are individually optional; a project may ship any subset. This channel is terminal — nothing downstream consumes its output.

---

## Purpose

Anu Archive is the **third external distribution channel** of the Anu Framework, and the one that carries the framework's mandate of *foolproof replication with unbelievable context and detail*.

### The three external channels

| Channel | Skill | Audience | Carries |
|---|---|---|---|
| GitHub replication repo | `anu-publish` | Researchers who `git clone` and run the pipeline | Lean: code + data + minimal docs + CI |
| Google Drive package | `anu-drive` | Scholars who open files, never run code | Friendly: master workbook + codebook + methodology PDF + per-series workbooks |
| **Comprehensive archive** | **`anu-archive`** | **Peer reviewers, journal data editors, replication auditors, future-proof archival** | **Everything: code + data + full provenance trail + validation + decisions + reviews + ledger + glossary** |

`anu-publish` keeps the public repo lean — loading every provenance record into it would bloat a `git clone && run` use case that does not need them. `anu-drive` keeps the consumer package friendly — a scholar should not have to wade through hundreds of markdown files. `anu-archive` is the deliberate home for the full trail: a single artifact from which an outside auditor can verify *every* claim and re-derive *every* value without ever reaching into the project's live internal workspace.

### Design principles

1. **Self-contained.** The archive resolves every reference internally. No path leads back to the internal workspace.
2. **Checksummed.** Every file has a SHA-256 entry in `CHECKSUMS.txt`; the `MANIFEST.json` is the machine-readable inventory.
3. **Categorized.** Every artifact is tagged by category (code, data, provenance, validation, decisions, reviews, methodology, reference) so an auditor can navigate by concern.
4. **Reproducible.** The archive contains the `anu-publish` code subset and the `anu-drive` data subset, so the pipeline can be re-run from inside the archive.
5. **Citable.** The archive's `README.md` and `MANIFEST.json` carry full citation metadata — authors, version, license, original-work citation and the source repository URL — so the archive can be cited against the release it is attached to, or deposited with a DOI-minting repository without re-authoring any metadata. Which distribution route a project takes is a project decision; the archive is equally citable either way.
6. **Unvarnished.** Unlike the public-facing channels, internal vocabulary is *preserved* inside provenance records. An auditor needs the real trail — including which knowledge-base extraction supported which decomposition decision. Scrubbing is limited to secrets and absolute machine paths only.

---

## Folder structure

```
{ProjectName}_Archive_v{VERSION}/
│
├── README.md                      # Archive entry point — what this is, how to navigate, how to cite
├── MANIFEST.json                  # Machine-readable inventory: every file with size, sha256, category, source
├── CHECKSUMS.txt                  # SHA-256 of every file (sha256sum -c compatible)
│
├── code/                          # Mirror of the anu-publish GitHub repo
│   └── ...                        #   replicate.py, lib/, loading/, processing/, validation/, config/, etc.
│
├── data/                          # Mirror of the anu-drive consumer package
│   ├── master/                    #   master XLSX + CSV + codebook
│   ├── series/                    #   per-series Excel workbooks
│   └── methodology.pdf            #   compiled methodology document
│
├── provenance/
│   ├── series/                    # Per-series DPR + EPR + decomposition (one set per series)
│   ├── figures/                   # Per-figure FPR
│   ├── knowledge_base/            # KB extractions — the source-text trail
│   └── registry.json              # The canonical series registry (single source of truth)
│
├── validation/                    # Full validation logs + per-run validation reports
│
├── decisions/                     # DECISION_LOG + ASSUMPTIONS — every methodological choice with rationale
│
├── reviews/                       # anu-review history — every quality audit conducted on the project
│
├── reference/
│   ├── ledger.json                # Anu Ledger snapshot — artifact-level coverage inventory
│   ├── glossary.md                # Project + framework glossary
│   └── pipeline_state.json        # Per-chapter pipeline stage status
│
└── (the archive is also distributed as {ProjectName}_Archive_v{VERSION}.zip)
```

---

## Inputs

The generator walks a project's `Technical/` tree and pulls:

| Archive location | Source in the project |
|---|---|
| `code/` | `Outputs/{Project}_Publish_v{version}/` using the reviewed inventory for a pipeline profile |
| `data/master/`, `data/series/` | The most recent `Outputs/{Project}_Drive_v*/` package |
| `data/methodology.pdf` | The methodology PDF from the latest Drive package or `Technical/` |
| `provenance/series/` | `Technical/docs/series/*_DPR.md`, `*_EPR.md`, `*_DECOMPOSITION.md` |
| `provenance/figures/` | `Technical/docs/figures/*_FPR.md` |
| `provenance/knowledge_base/` | `knowledge_base/*` (or the project's KB directory) |
| `provenance/registry.json` | `Technical/series_registry.json` |
| `validation/` | `Technical/ANU_REPLICATOR/data/final-data/logs/VALIDATION_LOG.json` + any validation reports |
| `decisions/` | `Technical/ANU_REPLICATOR/docs/DECISION_LOG.md`, `docs/ASSUMPTIONS.md` |
| `reviews/` | `Technical/Reviews/**` |
| `reference/ledger.json` | `Technical/ANU_LEDGER.json` |
| `reference/glossary.md` | `{Project}/GLOSSARY.md` (project-scoped) |
| `reference/pipeline_state.json` | `Technical/PIPELINE_STATE.json` |

---

## MANIFEST.json schema

```json
{
  "project": "my-replication",
  "archive_version": "1.0",
  "generated": "2026-05-14T00:00:00Z",
  "framework_version": "Anu Framework v12.3",
  "citation": {
    "title": "...",
    "authors": [{"family-names": "...", "given-names": "..."}],
    "original_work": {"author": "...", "title": "...", "year": 2016, "publisher": "..."},
    "license": "MIT (Code) + CC-BY-4.0 (Data)",
    "repository_code": "https://github.com/..."
  },
  "category_counts": {
    "code": 0, "data": 0, "provenance": 0, "validation": 0,
    "decisions": 0, "reviews": 0, "reference": 0
  },
  "file_count": 0,
  "total_bytes": 0,
  "files": [
    {
      "path": "provenance/series/S001_DPR.md",
      "size": 0,
      "sha256": "...",
      "category": "provenance",
      "source": "Technical/docs/series/S001_DPR.md"
    }
  ]
}
```

Every file in the archive (except `MANIFEST.json` and `CHECKSUMS.txt` themselves) has exactly one `files[]` entry. The `category` field is one of: `code`, `data`, `provenance`, `validation`, `decisions`, `reviews`, `reference`.

---

## Validation rules

`/anu-archive validate {archive_path}` checks:

| ID | Rule | Severity |
|---|---|---|
| A01 | `MANIFEST.json`, `CHECKSUMS.txt`, `README.md` present at root | FAIL |
| A02 | Every file on disk (except manifest/checksums) has a `MANIFEST.json` entry | FAIL |
| A03 | Every `MANIFEST.json` entry resolves to a file that exists on disk | FAIL |
| A04 | Every file's recomputed SHA-256 matches its `CHECKSUMS.txt` entry | FAIL |
| A05 | Every series in `provenance/registry.json` has a DPR in `provenance/series/` | FAIL |
| A06 | Every series with an `extension` block has an EPR in `provenance/series/` | FAIL |
| A07 | Every series in the registry has a decomposition in `provenance/series/` | WARN |
| A08 | Every figure referenced by any series has an FPR in `provenance/figures/` | WARN |
| A09 | No secrets — no API keys, tokens, or passwords in any text file | FAIL |
| A10 | No absolute machine paths (drive letters, home directories, UNC shares) in any text file | WARN |
| A11 | `code/` contains a runnable entry point (`replicate.py` or equivalent) | FAIL |
| A12 | `data/` contains the master workbook and at least one per-series workbook | FAIL |
| A13 | `reference/glossary.md` is present and non-empty | WARN |

A09 and A10 are the only scrubbing rules. Unlike `anu-publish`, internal vocabulary inside provenance records is **preserved** — an auditor needs the real trail.

---

## Generator script

This skill ships an executable generator at `generate_archive_package.py` (alongside this SKILL.md). It is the canonical implementation of `/anu-archive generate`.

```bash
python generate_archive_package.py <project_root> [--version X.Y] [--no-zip] [--publish-manifest-sha256 SHA256]
```

It walks the project tree per the Inputs table, copies each artifact into the right archive location, computes SHA-256 for every file, writes `MANIFEST.json` and `CHECKSUMS.txt`, renders `README.md` from the registry's `drive_config`, runs the A01–A13 validation rules, and (unless `--no-zip`) packages the result as `{ProjectName}_Archive_v{VERSION}.zip`. Output goes to `{project}/Outputs/{ProjectName}_Archive_v{VERSION}/`.

---

## Commands

| Command | Purpose |
|---|---|
| `/anu-archive generate [project_path]` | Build a complete archive package from project artifacts |
| `/anu-archive validate [archive_path]` | Run the A01–A13 validation rules against an existing archive |

---

## Documentation Cascade Writes

| Cascade file | Trigger | Content written |
|-------------|---------|-----------------|
| `STEP_LOG.jsonl` | Every action (generate, validate) | `{action, project, version, timestamp, gate_result, validation_results, file_count, total_bytes}` |
| `NARRATIVE.md` | Every action | Human-readable summary of archive contents, missing provenance records, and validation status |
| `ANU_LEDGER.json` | Stage 8c completion | Patch: `archive_coverage` updated; record the prepared version and category counts. Record delivery separately when confirmed |
| `PIPELINE_STATE.json` | Generate/validate completion | `stage_8c_archive` block updated with gate result, version, and artifact path |

---

## Integration with the Anu Framework

| Skill | Relationship | Artifact flow |
|---|---|---|
| **anu-publish** (Stage 8a) | Upstream sibling — the archive's `code/` directory is a mirror of the Publish repo | Publish export → `code/` |
| **anu-drive** (Stage 8b) | Upstream sibling — the archive's `data/` directory is a mirror of the Drive consumer package | Drive package → `data/` |
| **anu-ingestion** (Stage 3) | Content source — DPRs and decompositions bundled under `provenance/series/` | `Technical/docs/series/` → `provenance/series/` |
| **anu-extension** (Stage 4) | Content source — EPRs bundled under `provenance/series/` | `Technical/docs/series/` → `provenance/series/` |
| **anu-review** | Content source — the audit history bundled under `reviews/` | `Technical/Reviews/` → `reviews/` |
| **anu-ledger** | Content source — the ledger snapshot bundled under `reference/` | `ANU_LEDGER.json` → `reference/ledger.json` |
| **anu-build** | Orchestrator — Archive is Stage 8c | Stage gate checked; `PIPELINE_STATE.json` updated |

### Pipeline Context

- **Pipeline Stage**: 8c (DISTRIBUTION — Archive)
- **Upstream**: Stage 8a Publish, Stage 8b Drive, plus every earlier stage that produces provenance
- **Downstream**: none — the archive is the terminal artifact
- **Prerequisite**: the `anu-publish` and `anu-drive` packages should exist before the archive is generated, because the archive mirrors both

### Pipeline position

```
  Stage 8a: [Anu Publish]   -->  GitHub replication repo        [OPTIONAL]
  Stage 8b: [Anu Drive]     -->  Google Drive consumer package  [OPTIONAL]
  Stage 8c: [Anu Archive]   -->  Comprehensive audit archive    [OPTIONAL]  <- NEW
```

All three Stage-8 channels are siblings — they consume the same upstream outputs and serve different audiences. A project may ship any subset.

---

## Anti-patterns

| Anti-pattern | Why it's wrong | Do this instead |
|---|---|---|
| Scrubbing internal vocabulary from provenance records | Auditors need the unvarnished trail | Preserve it; scrub only secrets and absolute paths |
| Omitting the validation logs | The archive must prove the data was checked | Always bundle `validation/` |
| Shipping without `CHECKSUMS.txt` | Future-proof archival requires integrity verification | Always compute and bundle checksums |
| Re-deriving artifacts instead of copying | The archive must reflect the project as-built | Copy from the canonical workspace verbatim |
| Including `.git/` or `__pycache__/` in `code/` | Bloat and irrelevant history | Exclude them in the generator |
| Generating the archive before the Publish and Drive packages exist | The archive mirrors both; without them `code/` and `data/` are empty shells that still pass a shape check | Generate it last among the three Stage-8 channels |

---

## Documentation Contract

| Aspect | Detail |
|---|---|
| **Creates** | `{ProjectName}_Archive_v{VERSION}/` folder + `.zip` in `Outputs/` |
| **Expects** | A completed project: `series_registry.json`, an `anu-publish` repo, an `anu-drive` package, per-series provenance docs, validation logs, decision log, review history, ledger, glossary |
| **Must update on completion** | Regenerate the Anu Ledger to record the archive as a shipped artifact |

---

## Outputs

Everything is written under `{project}/Outputs/{ProjectName}_Archive_v{VERSION}/`, and (unless `--no-zip`) also packaged as `{ProjectName}_Archive_v{VERSION}.zip` alongside it.

| Output | Description |
|--------|-------------|
| `README.md` | Archive entry point — what this is, how to navigate it, how to cite it; rendered from the registry's `drive_config` |
| `MANIFEST.json` | Machine-readable inventory: one entry per file with `path`, `size`, `sha256`, `category`, and the `source` path it was copied from, plus citation metadata, category counts, file count and total bytes |
| `CHECKSUMS.txt` | SHA-256 of every file, `sha256sum -c` compatible |
| `code/` | Mirror of the `anu-publish` repo, excluding `.git/`, `__pycache__/`, `data/cache/` |
| `data/` | Mirror of the `anu-drive` consumer package: `master/`, `series/`, `methodology.pdf` |
| `provenance/` | `series/` (DPR + EPR + decomposition per series), `figures/` (FPR), `knowledge_base/` (the source-text trail), `registry.json` |
| `validation/` | Full validation logs and per-run validation reports |
| `decisions/` | `DECISION_LOG` and `ASSUMPTIONS` |
| `reviews/` | The project's `anu-review` audit history |
| `reference/` | `ledger.json`, `glossary.md`, `pipeline_state.json` |

The generator also prints the A01–A13 validation result for the archive it just built. Regenerating the Anu Ledger to record the archive as a shipped artifact is the caller's follow-up, per the Documentation Contract.

---

## Acceptance Gates

Three overall verdicts, computed from the rule results:

| Gate | Criteria | Effect |
|------|----------|--------|
| DISTRIBUTION-READY | Every FAIL-severity rule (A01–A06, A09, A11, A12) passes and checksums verify | The archive may be attached to a release, shared, or deposited |
| PARTIAL | A01–A04 pass (structure + checksums) but some provenance records are missing | Structurally sound but incomplete; acceptable as an internal snapshot, not as a distribution |
| NOT READY | Any of A01–A04 fails (missing manifest, manifest/disk disagreement, checksum mismatch) | Archive integrity is compromised; it must not be distributed |

An archive is acceptable when `/anu-archive validate {archive_path}` reports no FAIL-severity rule. The rules are specified in full under Validation rules; by severity:

| Severity | Rules | What they establish |
|----------|-------|---------------------|
| FAIL | A01, A02, A03, A04 | The archive is complete and self-describing: root files present, manifest and disk agree in both directions, and every checksum recomputes |
| FAIL | A05, A06 | Provenance coverage: every registry series has a DPR, and every series with an `extension` block has an EPR |
| FAIL | A09 | No secrets — no API keys, tokens, or passwords in any text file |
| FAIL | A11, A12 | The archive is runnable and usable: `code/` has an entry point, `data/` has the master workbook and at least one per-series workbook |
| WARN | A07, A08, A10, A13 | Decomposition and FPR coverage, absolute machine paths, and a non-empty glossary |

Two gates that are *deliberately absent*: internal vocabulary inside provenance records is **not** scrubbed (A09 and A10 are the only scrubbing rules — an auditor needs the unvarnished trail), and no artifact is re-derived to satisfy a rule (the archive must reflect the project as-built).

Upstream, the skill expects a completed project: `series_registry.json`, an `anu-publish` repo, an `anu-drive` package, per-series provenance docs, validation logs, decision log, review history, ledger, and glossary.

---

## Data Repository Integration

This skill never reads a shared data repository directly — it packages artifacts that upstream skills already produced. What it *does* do is preserve the repository trail so an auditor can re-verify it years later:

- Every source checkout's provenance manifest (`Inputs/<Repository>/[SOURCE]/PROVENANCE.md` or equivalent) that a project carries is copied verbatim into `provenance/`, with its own SHA-256 entry in `CHECKSUMS.txt` like any other file.
- Repository source IDs and version stamps recorded by upstream skills ride along unchanged inside the DPRs, EPRs, and `provenance/registry.json`.
- Because the manifests are hashed, a future auditor can re-check them against the repository's canonical copy — if that copy still exists — and detect drift without re-running the pipeline.

This is the Unvarnished design principle applied to sourcing: the archive does not scrub repository identifiers out of provenance records.

---

## Version History

- **v1.0** (May 2026) — Initial release. Defines the audit-grade transparency channel: bundles code, data, per-series and per-figure provenance records, knowledge-base extractions, validation logs, decision log, ledger, review history, methodology, and glossary into one versioned archive with a machine-readable `MANIFEST.json` and SHA-256 checksums. Ships `generate_archive_package.py`. Sibling to `anu-publish` and `anu-drive`.
- **v2.0** (2026-09-05) — Rewritten to the framework common template. Added a three-verdict Acceptance Gate table (DISTRIBUTION-READY / PARTIAL / NOT READY) above the per-rule severity table, a Documentation Cascade Writes table (STEP_LOG + NARRATIVE + LEDGER + PIPELINE_STATE), stage labels and artifact flows in the integration table, an explicit Pipeline Context block, and a further anti-pattern (never generate the archive before the Publish and Drive packages exist). The Citable design principle now states the full citation-metadata contract and is explicit that the distribution route — release attachment or DOI deposit — is a project decision. Data Repository Integration rewritten: source provenance manifests are copied verbatim and checksummed rather than ignored. All substantive content preserved, including the folder structure, `MANIFEST.json` schema, and the A01–A13 validation rules.

---

## Canonical References

- [`ANU_FRAMEWORK_GLOSSARY.md`](../../docs/ANU_FRAMEWORK_GLOSSARY.md) — shared vocabulary for all framework terms.
- [`SERIES_REGISTRY_SCHEMA.md`](../../docs/SERIES_REGISTRY_SCHEMA.md) — the formal `series_registry.json` schema.
- [`DATA_PROVENANCE_STANDARDS.md`](../../docs/DATA_PROVENANCE_STANDARDS.md) — DPR / EPR / FPR / VPR record specs.

---

*Part of the Anu Framework v12.3 — Comprehensive Audit Archive.*

### Before creating an archive

Choose a new numeric version for each run. The generator refuses to replace an
existing archive directory or ZIP. It checks the selected inputs for links and
keeps the output inside the project. It compares Drive versions numerically,
so 1.10 follows 1.9. It copies the matching master workbooks, CSV files,
methodology PDF and standard README files from the selected Drive root, along
with the Series subtree. Review the inventory and distribution rights before
sharing any files.

Only the root manifest and checksum list are exempt from the inventory. Nested
files with those names get their own hashes. If validation fails, the directory
remains available for inspection and the generator skips the ZIP. It verifies
the compressed contents before creating the final ZIP name. That step requires
a filesystem that supports hard links. Use the directory alone with
`--no-zip` on other filesystems.
