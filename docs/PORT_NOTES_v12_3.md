# Port notes — Anu Framework v12.3

**Date**: 2026-09-05

This repository is a **public edition** of the Anu Framework, not a mirror of the tree the framework is developed in. Paths are generalised, organisation-internal names are absent, and several components — `anu-build`'s CLI, the `tools/` entry points, `schemas/`, `_shared/` — are this edition's own implementations rather than copies.

Bringing v12.3 across therefore meant editing, not overwriting. This file records where the public edition **deliberately differs** from the version the release was cut from, so the next person to port a release does not "fix" a difference that is intentional.

---

## Deliberate divergences carried forward

### `anu-doctor`

| Area | Upstream | Here | Why |
|---|---|---|---|
| P23 matrix flag | `--write-matrix` | `--write-matrix`, with `--emit-matrix` retained as an alias | This edition shipped the flag under the older name; removing it would break anyone's existing invocation for no gain. Behaviour is identical, and read-only remains the default. |
| P37 / P38 / P39 | Bound to one organisation's data-repository loader and its exception classes | Generalised: the checkout directory is `$ANU_DATA_REPOSITORY_DIR` (default `data-repository`), the loader is `$ANU_DATA_REPOSITORY_LOADER` or `<Inputs/data-repository>/PACKAGES/python/loader.py`, and exception classes are matched by the *shape* of their names (`…CheckoutError`, `…SchemaError`, `…DriftError`) | The public edition generalised these before v12.3 and the generalisation is better. With no loader available the checks **WARN-skip** — they never silently pass. |
| P45 archived roots | A hard-coded list of one organisation's retired project names | `ARCHIVED_ROOTS`, **empty by default**, settable per run with `--archived-roots a,b,c` or `$ANU_ARCHIVED_ROOTS` | Whose projects were retired is not framework knowledge, and shipping the list would publish it. P45's second half (unresolvable absolute/workspace-rooted literals on data paths) runs regardless. |
| P45 workspace segments | two authoring-workspace directory names hard-coded | `WORKSPACE_ROOT_SEGMENTS` (default `projects,workspace`), and the root a workspace-relative literal resolves against is the nearest `.git` boundary above the audited project | Same reason. Nothing outside the audited tree is assumed to exist. |
| P42 crosswalk column | Target column hard-coded to one project's column name | `CROSSWALK_TARGET_COLUMNS` — `target_id`, `new_series_id`, `successor_id` by default, overridable with `$ANU_CROSSWALK_TARGET_COLUMNS` | A column name from one project's migration CSV is not a framework contract. |
| P48/P50/P51 project roots | Directory named `Projects` hard-coded | `PROJECT_CONTAINER_DIRS` (default `projects`), overridable | Same. |
| D20 discovery | Two fixed estate roots on one machine | No default root at all: `--packages-root DIR` (repeatable) or `$ANU_PACKAGES_ROOT`. With none configured D20 reports `no packages discovered` and passes **vacuously, saying so** | A checker that was never pointed at an estate has not cleared it, and the console must not read as though it had. |
| D20 source-registry map | A populated map from package name to the project registry that produced it | `PACKAGE_SOURCE_MAP` ships **empty**; conventions are tried relative to each packages root | The mapping is installation knowledge; publishing it would publish the estate's shape. |
| D20 estate report | Written beside the checker *and* into a dated campaign directory | Written beside the checker only, and `.gitignore`d | The audit must not write into a tree it did not create, and an estate report naming real packages must not become a committed artifact of this repository. |
| D20 generator scratch copy | A fixed scratch directory under the development tree | `tempfile.mkdtemp()`, removed afterwards | Portability; no assumption about a writable path outside the repo. |
| D22 | Audits two wrapper scripts in the development tree's `anu/` directory | Audits `tools/check_framework.py` and `tools/audit_publish.py` | Those are this edition's entry points. Both were given a `SKILL_IMPL` assignment so the same invariant (delegates, resolves, defines no `check_` of its own) applies unchanged. |
| `d20_acknowledgements.json` | Carries live, dated acknowledgements | Ships **empty**, with the entry shape documented in its `_doc` key | An acknowledgement records a local gate. It is an operational record, not framework content. |

### Documentation

- **`ANU_PACKAGE_SCHEMA.md`** — §1–§9 of the contract are ported in full. Two passages were dropped: a measured inventory naming fifteen real packages and their individual defects, and an "expected red today" paragraph naming the same packages. Both are findings about one estate on one date, not part of the contract. The `rights` row gained the three recommended fields (`rule_applied`, `redistribution_basis`, `licence_text_as_recorded`) that a follow-up identified as missing.
- **`RECERTIFICATION.md`** — the rule, the stamp shape, the trigger table and the doctor version history are ported. The paragraphs naming which specific projects lost their certification are not; the point survives without them, and it is stated as the general case.
- **`SERIES_REGISTRY_SCHEMA.md`** — reconciled from 2.0.0 to **2.3.0**. This is more than the four named v12.3 edits (`D`/`XS` canonical, the version row, the list-form statement, `validation.expected_red`): the public copy was also missing the minimum-required-fields table (P21), the subseries suffix convention (P22), the extension binary invariant (P36) and the "reference values are required in the registry" rule (P32) — all of which the checkers now enforce. Claiming 2.3.0 without them would have been a false version stamp.

### `anu-publish/audit.py` — the one file allowed to name what it looks for

The scrub gate's built-in detectors necessarily contain the strings they detect. `DEFAULT_JARGON_TOKENS` names two internal process acronyms, the relative-path detector names the root directory names that leak, and the self-test fixtures contain positive examples of both. That is unavoidable — a deny-list that cannot spell what it denies cannot deny anything — and it is why `audit.py` hard-codes a structural self-exemption for itself and its own pattern file (see [`GATE_DESIGN.md`](GATE_DESIGN.md) §6(b)).

The line the repository holds is narrower than "no such strings anywhere": the **shipped `scrub_patterns.json` stays organisation-neutral** (classes of leak, never one organisation's private names), and the built-in token lists are **retunable per installation** with `--detector-config`, so nobody has to edit code to add their own. Everything outside those detector definitions and their fixtures — docstrings, comments, examples, defaults elsewhere — is clean.

Two specific names were **not** added to the shipped deny-list, deliberately. One is this repository's own published identity — it appears in the repo URL, the citation file and a schema `$id`, so a FAIL pattern on it would fail the repository against itself. The other is an organisation name that belongs in a private overlay by the same policy that keeps the rest of them out. Both are covered by the designed route: an untracked `.anu_scrub_patterns.json`, already in `.gitignore`, merged additively over the neutral defaults.

`PATH_ROOTS_WARN` also deserves a word. `Technical/`, `Inputs/` and `Outputs/` are the framework's **own** documented project-layout names, spelled legitimately in hundreds of places across these docs. They are surfaced as WARN — 259 findings, all pre-existing, none FAIL-severity — rather than failed outright, and `--path-severity fail` promotes them for an installation that wants them gone.

### Skills

- **`SUBSOURCE_METADATA.json` vs `SUBSERIES_METADATA.json`.** Upstream renamed this artifact; the public edition uses the `SUBSOURCE` spelling in roughly fifty places across ten files. Renaming a subset would split the repository against itself, so both names are documented as one artifact and the rename is **deferred to a single repo-wide pass**. This is the one canonical change v12.3 did not carry through.
- **`Technical/` as a project-relative path** is retained throughout. It is the framework's own layout convention, not a workspace path (a workspace path would carry a drive letter). `audit.py` reports these as WARN-level "relative workspace path" findings — 260 of them, all pre-existing and none FAIL-severity. Driving them to zero is a repo-wide editorial decision, not part of this release.
- **`anu-replicator`'s `mutation_check.py`** is described as project-provided rather than shipped: this edition's `anu-replicator/` ships templates only, and claiming an executable that is not there is exactly the defect D10 exists to catch.
- **`anu-ledger`'s Data Repository Integration section** says "not applicable" here, contradicting the upstream claim that the ledger inventories checkouts. That is a considered public-edition adaptation and was left intact.
- **`anu-archive`** keeps DOI-minting repositories as an option. Upstream excludes them, but that is one organisation's distribution policy, not a framework rule. The substance ported was the citation-metadata contract that makes an archive citable at all.
- **`anu-extension`'s `generate_divergence_register.py`** is likewise described as project-provided, for the same D10 reason.

---

## What is *not* a divergence

Everything else was ported: `check_project.py` and `check_framework.py` are the v12.12 implementations, adapted only where the table above says so; the twelve new project checks and two new framework checks behave identically; the self-tests in [`tests/`](../tests) are the upstream suite with fixtures rebuilt on `tmp_path` and workspace-specific names replaced with neutral ones. Every expected-red case survived the port — none was deleted to make a suite green.
