# Anu Replication Package Contract (`anu/` packages) — Schema 1.1

**Part of**: Anu Framework v12.3 · **Created**: 2026-09-05 · **Enforced by**: `anu-doctor` framework check **D20** (`skills/anu-doctor/check_framework.py`) and, per package, `anu/scripts/build_registry.py --check`.
**Companion specs**: [`SERIES_REGISTRY_SCHEMA.md`](SERIES_REGISTRY_SCHEMA.md) (the project's canonical registry — the *source*), [`anu-publish/SKILL.md`](../skills/anu-publish/SKILL.md) (the web export profile — a *different* artifact). This document governs the third surface: the public **replication package** that ships in a repository as an `anu/` directory.

---

## 1. What a package is, and is not

A replication package is a **derived, public, self-contained** rendering of a project's published series: one `anu/series_registry.json` plus the scripts, provenance records and README a stranger needs to rebuild the data from public sources. It is derived **from** the project's canonical `series_registry.json` — specifically its `publish:true` set — and must never be edited by hand.

It is **not** the web export (`<project>/Outputs/<project>_Web_vX.Y.Z/`, governed by the anu-publish P01–P17 gate), and it is **not** the canonical registry. Three surfaces, three specs; §9 lays out how they relate.

The contract exists because packages drift. A package is written once, the project registry keeps moving, and nothing notices — until a package ships ids its project does not have, or a generator that no longer reproduces the file it claims to have produced. D20 is the check that notices.

## 2. Layout (required unless marked optional)

```
anu/
  series_registry.json      # THE contract — schema 1.1 below
  README.md                 # human entry; carries exactly one series-count sentence (§5)
  scripts/                  # L## loaders, P## processors, V## validators (+ M## merges where study-based)
    build_registry.py       # the generator (§6); legacy name _build_registry.py accepted
    README.md               # run order, key requirements (optional if README.md covers it)
  dpr/                      # one Data Provenance Record per source family
  requirements.txt
  Makefile                  # optional; if present MUST expose `validate` (runs every V##) and `registry-check`
  data/                     # produced by the scripts; gitignored (raw/, processed/, final/)
```

## 3. `series_registry.json` — top level

| Field | Type | Required | Rule |
|---|---|---|---|
| `schema_version` | string | yes | `"1.1"` for new or regenerated packages; `"1.0"` accepted as legacy until the package is next regenerated |
| `project` | string | yes | Project short code (the lower-case slug the repo uses) |
| `generated_at` | string | yes | ISO-8601 UTC (`2026-09-05T14:03:00Z`); date-only accepted for 1.0 |
| `generator` | string | yes (1.1) | Repo-relative path of the script that wrote this file (`anu/scripts/build_registry.py`) |
| `source_registry` | string | yes (1.1) | Repo- or workspace-relative path of the canonical project registry the package derives from. The literal `"none: package is authoritative"` is allowed only for a package whose project has no Anu registry at all, and it makes D20's parity test **inapplicable, not passed** |
| `series_count` | integer | yes (1.1) | MUST equal `len(series)` |
| `series` | array | yes | List of series objects (§4). **Array form is canonical for packages** — unlike the project registry, where the object form is canonical (`SERIES_REGISTRY_SCHEMA.md` §Top-Level). `series_id` values MUST be unique |
| `site` | string | optional | Serving hostname, if any |
| `derived_from`, `convention`, `note`, and any other informational blocks | any | optional | Never used as the count of record |

## 4. `series[]` — per series

| Field | Type | Required | Rule |
|---|---|---|---|
| `series_id` | string | yes | Equals the id in the source registry; unique in the array |
| `title` | string | yes | Public display name (`display_name` in the source registry) |
| `description` | string | recommended | |
| `publish` | boolean | yes (1.1) | Every entry in a package is public, so this is `true` unless the entry is a documented `data_unavailable` tombstone kept for id stability (then `false`). A package MUST NOT contain a series the source registry marks `publish:false` **and** not `data_unavailable` |
| `units` | string | yes | Non-empty; no `mixed_*` strings — use `units_by_measure` (object) when sub-measures differ, with `units` set to the dominant unit |
| `frequency` | string | yes | `annual` / `quarterly` / `monthly` / `daily` / `irregular` / `cross_sectional` |
| `source` | object | yes | `{name, url, retrieved, license}`; `license` non-null (`"unknown"` is allowed, but it forces `rights.redistribution` to `"unknown"`) |
| `rights` | object | yes (1.1) | `{license, redistribution: "yes"\|"no"\|"unknown", attribution_required: bool, notes}`. **Recommended additions**: `rule_applied`, `redistribution_basis` and `licence_text_as_recorded` — together they let a package show *why* redistribution is `yes` when the recorded licence text is not itself an open licence. A series with `redistribution:"no"` MUST NOT be in a package; `"unknown"` is a WARN and must be listed in the README |
| `construction` | object | yes | `{method: "direct"\|"formula"\|"composite"\|"derived", scripts: [repo-relative paths], transformations: [strings]}`; every listed script MUST exist in the repo |
| `coverage` | object | yes | Either `{start, end}` (integer years or ISO dates) or `{first_observation, last_real_observation, cadence}`; both bounds MUST parse; D20 compares them to the shipped data file when `output_file` is present |
| `quality` | object | yes | `{status: "verified"\|"provisional"\|"known_issue"\|"data_unavailable", notes}`; `known_issue` and `data_unavailable` MUST carry non-empty `notes`. Note the singular — `known_issues` is not a vocabulary value |
| `output_file` (or `construction.output_file`) | string | recommended | Repo-relative; if present it MUST exist, or be gitignored and documented as such |
| `dpr` | string | recommended | Path under `anu/dpr/` |

## 5. README rule

`anu/README.md` — or, where that is absent, `anu/scripts/README.md` — states the series count **once**, in the form `N registered series` or `N series`. That N MUST equal `series_count` and `len(series)`.

A per-status breakdown is allowed and MUST sum to N. `80 (65 shipped + 15 known gaps)` is the shape to copy: it tells a reader what the number is made of without introducing a second, competing count.

## 6. Generator convention

- Path `anu/scripts/build_registry.py` (legacy `_build_registry.py` accepted), named in `generator`.
- Reads the canonical project registry named in `source_registry`, plus provenance and subsource metadata, and writes `anu/series_registry.json` for the `publish:true` set only. It never edits canonical files.
- **Deterministic**: two runs on the same inputs differ only in `generated_at`. Key order and indentation are fixed (`json.dumps(..., indent=1, ensure_ascii=False, sort_keys=False)`, written with `encoding="utf-8"`).
- **`--check`**: regenerate in memory, compare with the committed file ignoring `generated_at`, exit 0 if identical and 1 with a field-level diff otherwise. It writes nothing. `make registry-check` calls it.
- A **framework-provided generic generator** ships at `skills/anu-publish/generate_package_registry.py`:
  ```bash
  python skills/anu-publish/generate_package_registry.py \
      --project <project_root> --out <repo>/anu/series_registry.json [--check]
  ```
  It handles both the object-keyed and array-form project registries and emits schema 1.1. A project with its own generator keeps it, but must satisfy the same `--check` contract.

## 7. What D20 asserts (framework mode, across an estate)

For every `<child>/anu/series_registry.json` under a configured packages root (`--packages-root DIR`, repeatable, or `$ANU_PACKAGES_ROOT`):

| # | Predicate | Severity |
|---|---|---|
| D20.a | file parses; `schema_version` ∈ {1.0, 1.1}; `series` is an array with unique `series_id` | FAIL |
| D20.b | `series_count` (when present) == `len(series)`; the README count sentence == `len(series)` | FAIL |
| D20.c | `source_registry` resolves (or is the literal `none:` sentinel); when it resolves, package ids ⊆ source `publish:true ∪ data_unavailable` ids, **and** the source `publish:true` set ⊆ package ids | FAIL (each direction reported) |
| D20.d | `generator` is named, exists, and `--check` exits 0 (run from a scratch copy; network-free) | FAIL if named-and-fails; WARN if absent (legacy 1.0) |
| D20.e | every series: `units` non-empty, `coverage` parses, `quality.status` in vocabulary, `construction.scripts` exist | FAIL |
| D20.f | every series: `rights` present (1.1) with `redistribution != "no"`; `source.license` non-null | FAIL (1.1) / WARN (1.0) |

**Console severity.** Schema-1.1 packages carry the severities above. Legacy 1.0 (or unstamped) packages are still evaluated in full into `D20_ESTATE_REPORT.csv`, but contribute one aggregated WARN — `N legacy (1.0) packages not yet on schema 1.1` — plus a FAIL only when D20.a hard-fails (unparseable, or duplicate/missing ids). `--d20-strict` applies full severities to everything, which is the report you want when planning remediation.

**Dated acknowledgements.** A 1.1-stamped package whose fix is gated outside the framework may be listed in `skills/anu-doctor/d20_acknowledgements.json` (`package`, `reason`, `gate`, `acknowledged_at`, `expires`). It is then reported as a **named** WARN carrying the gate and the date — never as a PASS — and `--d20-strict` ignores the file entirely. The shipped file is empty: acknowledgements are local operational records, not framework content.

**The framework generator label.** A package whose `generator` names `anu-publish/generate_package_registry.py` (a script that deliberately does not ship inside package repos) has D20.d evaluated by re-running that generator's read-only `--check` against the resolved `source_registry`.

**No packages root, no verdict.** With nothing configured to measure, D20 reports `no packages discovered` and passes **vacuously**, saying so in as many words. An estate the checker was never pointed at is not an estate it has cleared, and the console must not read as though it were.

## 8. Migration 1.0 → 1.1

Add `generator`, `source_registry`, `series_count`, and per-series `publish` and `rights`; keep everything else. Run the generator with `--check` before committing.

Regenerating a package and *publishing* it are separate decisions. The regenerated file may sit in the repo working tree, uncommitted, until whoever owns that repository decides to ship it.

## 9. Relationship to the other two surfaces

| Surface | Spec | Shape of `series` | Who writes it |
|---|---|---|---|
| Canonical project registry `<project>/Technical/series_registry.json` | `SERIES_REGISTRY_SCHEMA.md` v2.3.0 | object keyed by id | anu-ingestion / hand-curated |
| Web export `<project>/Outputs/<project>_Web_vX.Y.Z/` (manifest + dictionary + chopped) | anu-publish P01–P17 | n/a (manifest) | `generate_publish_package.py --profile web` |
| Replication package `anu/series_registry.json` | **this document** | array | `anu/scripts/build_registry.py` |

Parity chain: **package ids == export ids == canonical `publish:true` ids.** anu-doctor P51 checks export ↔ canonical; D20 checks package ↔ canonical. A package/export mismatch therefore always surfaces in one of the two — there is no gap between them for a drift to hide in.
