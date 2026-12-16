---
name: anu-doctor
version: "2.12"
description: "Two-mode self-audit. **Framework mode** (`check_framework.py`): verifies the Anu Framework is internally consistent — skill versions match the matrix/overview, `requires:` resolves, `part-of:` matches current version, canonical docs exist, no archived skill references, generator scripts present, publish packages honour the package contract. **Project mode** (`check_project.py`): verifies an individual data project is internally consistent — DPR coverage, L01/P02/V03 triad, registry alignment, chopped match, synthetic-data detection, static hygiene, registry truth, export parity. Read-only by default."
when-to-use: "After editing any SKILL.md, the framework overview, or the version matrix; before a framework release; OR after editing series_registry.json, code/ scripts, or research JSONs in a project; or when an agent reports a cross-reference that does not resolve"
search-hints: "doctor audit framework consistency version matrix requires cross-reference integrity self-check lint project registry triad coverage secrets rights export parity"
argument-hint: "[framework|project] [--fix]"
allowed-tools: Read, Write, Edit, Grep, Glob, Bash
requires: none
part-of: Anu Framework v12.3
---

### Execution and evidence requirements

This edition is Anu Framework 12.3. Resolve versions from docs/SKILL_VERSION_MATRIX.md and docs/ANU_FRAMEWORK_OVERVIEW.md, and implementation from the shipped schema and executables. Historical version entries describe their original releases.

Retain actual model identity, non-authorship, original-source reading, rendered-page review and exact-byte evidence. Missing independent evidence remains UNVERIFIED; repeated author checks do not establish independence. No score alone establishes certification. STEP_LOG changes use anu-build/lib/cascade.py::append_step_log; never bypass its lock or pre-hash check.

Inputs are read-only originals. Missing values, unavailable sources and unsupported layouts stay explicit. Never synthesize observations or substitute proxies silently. Units, source/version hashes, transformations and per-subseries labels must trace through the registry to every output. Preserve failed attempts and prior artifacts. Changes to validated bytes require renewed evidence.

Local preparation does not authorize email, upload, push, deploy or external deposit. Explicit owner instruction is required for each outbound scope. Record preparation separately from dispatch. Public exports require a reviewed inventory and applicable rights, exclude unpublished series and arms, and distinguish code licensing from data/source rights.

P23 writes SERIES_CORRESPONDENCE_MATRIX.json only with --write-matrix. Project --json prints stdout and writes nothing; framework --json writes its requested report. P36 is field-based (extension block/year_range_extension/extension_* role), with source_study external-study exemption. Current P36 executable still restricts extended statuses to validated_book_and_extension and its partial form: extension_only_validated compatibility is unresolved; do not claim it passes. Count 19 active + two redirects, not 21 active. Certification is scoped to checker version/date.

# Anu Doctor v2.12

Two-mode self-audit for framework and project consistency. "Entirely integrated across all skills" is not a state you reach once — it is a property you have to *keep*. Anu Doctor turns integration from a recurring manual cleanup into an invariant the framework enforces on itself.

**v2.8–v2.12 (2026-09-05, Anu Framework v12.3)** — the checker release. It closes fifteen defect classes that the framework described but no check enforced. Project mode gains **P06b, P09b, P29b, P40b, P44–P51** (twelve checks, each with an expected-red test), a **registry-shape gate** (array-form registries are normalised; anything else prints `UNSUPPORTED-LAYOUT` and exits 3 instead of a traceback), and becomes **read-only by default** — `--write-matrix` and `--stamp` opt in. Framework mode gains **D20** (the replication-package contract in `docs/ANU_PACKAGE_SCHEMA.md`) and **D22** (entry-point integrity). Certification semantics changed with it: a "certified / 0 FAIL" claim is valid only for the doctor version and date that issued it — see `docs/RECERTIFICATION.md`, which **P48** enforces.

**v2.3 (2026-05-19, evening)** added seven project-mode checks (P30-P36) following a comprehensive framework rebuild review session: rollup freshness (P30), DPR↔registry status sync (P31), V03↔registry reference-value match (P32, enforces registry-side `validation.reference_values`), no nested .git in Inputs/ (P33), orphan figures (P34), PROJECT_INDEX.md presence (P35), and the extension binary invariant (P36: subseries with -EXT iff `extension` block populated and complete; see `SERIES_REGISTRY_SCHEMA.md` § Extension Binary Invariant and `anu-extension/SKILL.md` § Binary State). Also: P04 is now format-aware (reads `chopped_format` from registry; see `anu-chopped/SKILL.md` § Format Selection) and the P02 LPV triad regex requires compact `L01_<sid>.py` naming (see `anu-replicator/SKILL.md` § Canonical Script Naming; descriptive `_load`/`_construct`/`_validate` suffixes are non-canonical). Historical context: see the framework rebuild review.

**v2.2 (2026-05-19)** added six project-mode checks (P24-P29) targeting integrity-of-state failures observed in a parallel-build review: stale ledgers (P24), exemplar-only ledgers (P25), hand-populated PIPELINE_STATE (P26), `anu_doctor_status: not_run` while stages are complete (P27), retroactive decision approvals (P28), and registry/chopped year_range drift (P29). See the framework rebuild review.

---

## Stage Position

**Infrastructure** — does not touch project data; audits the framework itself and individual project consistency. Auto-invoked by anu-build after every stage advance.

---

## Inputs

| Input | Source | Required |
|-------|--------|----------|
| `skills/anu-*/SKILL.md` | All skill files | Yes (framework mode) |
| `docs/ANU_FRAMEWORK_OVERVIEW.md` | Framework docs | Yes (framework mode) |
| `docs/SKILL_VERSION_MATRIX.md` | Framework docs | Yes (framework mode) |
| `docs/ANU_PACKAGE_SCHEMA.md` | Framework docs | Yes (framework mode, D20) |
| `<packages-root>/*/anu/series_registry.json` | Publish packages, via `--packages-root` | No (D20 is vacuous without it) |
| `series_registry.json` | Project root | Yes (project mode) |
| Project code and doc directories | Project filesystem | Yes (project mode) |

---

## Outputs

| Output | Location | Description |
|--------|----------|-------------|
| Console report | stdout | Per-check summary with PASS/FAIL/WARN |
| `FRAMEWORK_AUDIT.json` | Working directory (optional) | Machine-readable report (`--json` flag) |
| `D20_ESTATE_REPORT.csv` | Beside `check_framework.py` | Full schema-1.1 verdicts for every discovered package, in both severity modes |
| Auto-fixes | In-place edits | Only for D03 (part-of drift) and D12 (stale version strings) when `--fix` passed |
| `SERIES_CORRESPONDENCE_MATRIX.json` | Audited project | Project mode, **only** with `--write-matrix` |
| Certification block | Audited project | Project mode, **only** with `--stamp` |

---

## Commands

| Command | Description |
|---------|-------------|
| `/anu-doctor` | Run framework checker, summarize results |
| `/anu-doctor --fix` | Run checker; auto-fix D03 and D12; re-run |
| `/anu-doctor --json` | Machine-readable JSON report |
| `/anu-doctor project --project <root>` | Run project checker on a data project |
| `/anu-doctor project --project <root> --json` | Project checker with JSON output |

### CLI

```bash
python check_framework.py                       # run all D##-checks, report, exit non-zero on FAIL
python check_framework.py --json                # machine-readable report
python check_framework.py --fix                 # auto-fix mechanically-fixable checks, re-run
python check_framework.py --packages-root DIR   # point D20 at an estate of publish packages (repeatable)
python check_framework.py --d20-strict          # evaluate legacy (schema 1.0) packages with full 1.1 severities

python check_project.py --project <root>                 # run all P##-checks (read-only since v2.8)
python check_project.py --project <root> --check P01,P49 # run a subset
python check_project.py --project <root> --strict        # WARN-severity hits fail too
python check_project.py --project <root> --write-matrix  # opt in to writing SERIES_CORRESPONDENCE_MATRIX.json
python check_project.py --project <root> --stamp         # write the anu_doctor_certification block (see P48)
python check_project.py --project <root> --archived-roots OLD1,OLD2   # P45 dead-predecessor roots
# exit codes: 0 clean · 1 FAIL present (or WARN with --strict) · 2 no registry · 3 UNSUPPORTED-LAYOUT
```

Both checkers are stdlib-only, and both are read-only unless a write flag is passed.

---

## Framework Mode Checks (D##)

The skill ships an executable checker at `check_framework.py` (alongside this SKILL.md). It runs the following checks against `skills/` and `docs/`:

| # | Check | Severity |
|---|---|---|
| D01 | Every `anu-*/SKILL.md` has a parseable YAML frontmatter with `name`, `version`, `part-of` | FAIL |
| D02 | The `name:` field matches the skill's directory name | FAIL |
| D03 | Every `part-of:` equals the current framework version (read from `ANU_FRAMEWORK_OVERVIEW.md`) | FAIL |
| D04 | Every skill's frontmatter `version:` matches its row in `SKILL_VERSION_MATRIX.md` | FAIL |
| D05 | Every skill's frontmatter `version:` matches its row in `ANU_FRAMEWORK_OVERVIEW.md`'s skill table | FAIL |
| D06 | `SKILL_VERSION_MATRIX.md` and `ANU_FRAMEWORK_OVERVIEW.md` agree on skill count and per-skill version | FAIL |
| D07 | Every `requires:` entry names a skill directory that exists and is not archived/removed | FAIL |
| D08 | No active skill body references an archived/removed skill by name without an "archived"/"superseded" qualifier | WARN |
| D09 | Every canonical doc cross-referenced from a SKILL.md exists on disk | FAIL |
| D10 | Generator-script claims resolve *anywhere under the skill directory* (root or `scripts/`): hard-claims FAIL if missing; command-style WARN if absent; project-provided mentions not flagged | FAIL / WARN |
| D11 | The `anu-pipeline` stage map names only skills that exist | FAIL |
| D12 | No stale framework-version string (`Anu Framework v1.x` … `v12.2`) appears outside a Version History / changelog block | WARN |
| D13 | The body headline `# Anu <Name> ... vN.N` matches the frontmatter `version:` | FAIL |
| D14 | Every `SKILL.md` ships an evolution-log section (`## Version History`, `## Changelog`, or `## Skill Evolution Log`) | WARN |
| D15 | The `requires:`-graph across all skills is acyclic | FAIL |
| D16 | Every active `SKILL.md` has all 11 v12.0-template sections (Stage Position, Inputs, Outputs, Commands, Acceptance Gates, Documentation Cascade Writes, Integration with Anu Framework, Anti-Patterns, Data Repository Integration, Version History, Canonical References) | FAIL |
| D17 | `docs/schemas/skill_graph.json` exists, parses as JSON, and covers every active skill | FAIL |
| D18 | `docs/schemas/anu_build_manifest.schema.json` exists and parses as JSON | FAIL |
| D19 | Each active skill's `Stage Position` tag agrees with anu-build's canonical stage table | WARN |
| D20 | **Replication-package contract & parity** (`docs/ANU_PACKAGE_SCHEMA.md` §7, v2.8): for every `<child>/anu/series_registry.json` under a `--packages-root`: (a) parses, `schema_version` ∈ {1.0, 1.1}, array `series` with unique ids; (b) `series_count` and the README count sentence == `len(series)`; (c) package ids ⊆ source `publish:true ∪ data_unavailable` **and** source `publish:true` ⊆ package ids; (d) the named generator exists and `--check` re-runs identical (in a scratch copy; the framework label `anu-publish/generate_package_registry.py` is re-run read-only against `source_registry`); (e) per-series `units`, `coverage`, `quality.status`, `construction.scripts` valid; (f) `rights` present, `redistribution != "no"`, `source.license` non-null. Schema-1.1 packages FAIL as specified; legacy 1.0 packages are still fully evaluated into `D20_ESTATE_REPORT.csv` but contribute one aggregated WARN (plus a FAIL only on a D20.a hard failure); `--d20-strict` applies full severities; `d20_acknowledgements.json` (dated, gate-named) downgrades a gated package to a **named** WARN, never a PASS. **With no packages root configured D20 reports "no packages discovered" and passes vacuously, saying so** — an unmeasured estate is never a clean estate. | FAIL / WARN |
| D22 | **Entry-point integrity** (v2.8): each wrapper in `tools/` contains a `SKILL_IMPL` assignment resolving to an existing file under `skills/`, and defines no `check_` function of its own — the skill folder is the canonical implementation, `tools/` holds CLI entry points. A wrapper that grows its own check logic is a second implementation that will silently drift. | FAIL |

(D21 is the project-mode robustness gate — registry-shape validation, `UNSUPPORTED-LAYOUT` exit 3, read-only default — implemented in `check_project.py`; it is listed under project mode below.)

Each run prints a per-check summary and exits non-zero if any FAIL-severity check fails. (Deprecated redirect stubs are skipped by D04/D05/D12/D13/D16/D19.)

---

## Project Mode Checks (P##)

P##-checks verify that an individual data project is internally consistent:

| # | Check | Severity |
|---|---|---|
| P01 | Every `series_registry.json` entry has a corresponding `S###_DPR.md` | FAIL |
| P02 | Every series has an L01 loader, P02 processor, AND V03 validator (the LPV triad). `shared_*_loader.py` files are exempt; `data_unavailable*` and `retired*` series are exempt. | FAIL |
| P03 | Research JSON subseries declarations match the registry's subseries list | FAIL |
| P04 | Chopped CSV Row 2 column IDs match the registry's subseries declarations. **Pipeline-stage-aware**: `-EXT`/`-COMBINED` subseries are exempt (WARN not FAIL) when extension stage (Stage 4) is incomplete per `PIPELINE_STATE.json`. Cross-sectional and panel series match by category prefix. | FAIL |
| P05 | No stale references to renamed/removed series in *live code* (comments and docstrings are lineage, not references) | WARN |
| P06 | `status:` field values come from the standardized enum (includes `study_complete`, `extension_methodology_documented`, `retired[:reason]`) | FAIL |
| P07 | Every series has either a validation artifact or a `data_unavailable` status | FAIL |
| P08 | Provenance chain is intact (DPR cites a source that L01 actually reads) | WARN |
| P09 | No synthetic-data heuristics in code (`np.random`, "estimated trend", "linear interpolation placeholder"); seeded RNG in a declared `theoretical` series is exempt | FAIL |
| P10 | Documented divergences are also logged in `DIVERGENCE_REGISTER.json` | WARN |
| P12 | Every series ID matches the registry's declared `prefix_scheme`; legacy `AS`/`ES`/`AD` prefixes are rejected | FAIL |
| P13 | Declared `status` is consistent with artifacts that should exist (e.g. `status: loaded` => L01 exists; `study_complete` => EPR exists) | FAIL |
| P14 | In rebuild projects (`MIGRATION/crosswalk.csv` present): every crosswalk row with `status: confirmed` has been acted on | WARN |
| P15 | `Build/ANU_BUILD_MANIFEST.json` exists and has valid schema | WARN/FAIL |
| P16 | `SUBSERIES_PLAN.json` topo-sort is acyclic and covers every subseries | FAIL |
| P17 | `ANU_LEDGER.json` and `PIPELINE_STATE.json` schema versions match framework | WARN |
| P18 | Every entry in `STEP_LOG.jsonl` parses as valid JSON | FAIL |
| P19 | Every non-stub L01 has `loader=true` in the ledger | WARN |
| P20 | `BUILD_NARRATIVE.md` last timestamp approximates `STEP_LOG.jsonl` last timestamp | WARN |
| P21 | Every series entry has minimum required fields: `name`, `chapter` (>= 0), `status`, `units`, `content_type`, `subseries` | FAIL |
| P22 | Subseries IDs follow naming conventions: start with parent ID, `-EXT`/`-COMBINED` match extension block, no `-B`/`-EXT` conflict, CRITICAL fields present | WARN |
| P23 | Series-to-downstream artifact correspondence matrix: DPR, EPR (if applicable), L01, P02, V03, chopped CSV. Writes `SERIES_CORRESPONDENCE_MATRIX.json` **only** under `--write-matrix` | WARN |
| P24 | `ANU_LEDGER.generated_at` is fresh relative to the newest `STEP_LOG.jsonl` timestamp, `registry.last_updated`, `PIPELINE_STATE.last_updated`, **and the newest chopped-CSV mtime**. Reads the real `generated_at` key (legacy `generated`/`last_updated` fallbacks); an unparseable/absent timestamp is itself a FAIL | **FAIL** |
| P25 | `ANU_LEDGER` series-inventory size matches the registry series count (no exemplar-only ledgers) | FAIL |
| P26 | Every `PIPELINE_STATE` stage marked complete is backed by `STEP_LOG` entries for that stage (honours per-stage `verification_method: filesystem_inventory`) | FAIL |
| P27 | `framework_audit.anu_doctor_status` is not `not_run` when any stage beyond Stage 0 is complete | FAIL |
| P28 | Decision documents follow `[PREFIX-]NNNN_*.md` numbering (namespaced ids and bare integers both accepted; `DECISION_NAMESPACE.md` skipped) and carry an approval timestamp; no retroactive approvals | WARN |
| P29 | Registry `year_range` matches the chopped CSV min/max year per series | WARN |
| P30 | Registry top-level `by_status` / `by_content_type` rollups match per-series data | WARN |
| P31 | Each DPR markdown `Status:` line matches the registry `series[sid].status` | WARN |
| P32 | V03 hardcoded reference values match registry `validation.reference_values` | FAIL |
| P32b | `reference_values` key-space matches the series axis: `time_series`/`derived` MUST be 4-digit-year keyed (else FAIL); `theoretical`/`cross_sectional` point-index keys WARN unless acknowledged (`year_column_is_index` / `validation.derived_statistics` / `reference_key_type:index`) | FAIL/WARN |
| P33 | `Inputs/` contains no nested `.git` directories | WARN |
| P34 | Every top-level figure is referenced by at least one series | WARN |
| P35 | `PROJECT_INDEX.md` exists at the project root | WARN |
| P36 | Extension binary invariant: extension state is detected from registry fields, requiring a complete extension block; source-study external-study exemption applies | FAIL |
| P37 | Every `Inputs/<data-repository>/[SOURCE]/` checkout has a valid `PROVENANCE.md` (schema + files present) | FAIL |
| P38 | Every `Inputs/<data-repository>/` checkout's file SHA-256s match `PROVENANCE.md` (strict re-hash) | FAIL |
| P39 | No code hardcodes an absolute canonical-store path (reads go through `Inputs/<data-repository>/`) | WARN |
| P40 | **Round-trip census** over ALL `publish: true` series: flags any series whose `V03_<sid>` benchmarks a data file its `L01_<sid>` also reads (a loader-shared / self-referential validator), **exempting** series that carry an independent anchor — registry `validation.independent_anchors`/`plausibility_rules`/`anchors`, or an inline `ANCHORS=`/`TRUTH=` block in the V03 file — or an honest no-printed-anchor census (`validation.independent_anchor_census.status == "no_printed_anchor_available"`: a printed figure with no per-year value structurally cannot have an independent printed anchor). Residual WARN = series lacking BOTH an anchor and a census entry. See `docs/ANU_VALIDATION_ANCHORS_PATTERN.md`. | WARN |
| P40b | **Anchor independence by expected-red** (v2.12): every `publish:true` series with a V03 needs a declared expected-red case — registry `validation.expected_red {perturbation: shuffle\|negate\|scale, factor?, target?, input_arg?, input_env?}`, a `tests/expected_red_<sid>.py`, or a `mutation_check.py` matrix covering the sid; absent ⇒ WARN (migration tier; NOTE-level under an honest `independent_anchor_census`). A registry-declared case is executed against a perturbed scratch copy of the validator's input (fixed seed, ≤60 s, network-free, bounded per run); a validator that still PASSES on perturbed input is **vacuous** ⇒ FAIL. Module-wide `V##_*validate*.py` scripts are censused when no per-series V03 exists. | FAIL / WARN |
| P41 | Registry status is **earned**: cross-checks each series' registry `status` against its `VALIDATION_REPORT.json` verdict — a `book_period_validated` status while the verdict is `PASS_DATA_UNAVAILABLE`/book-period-empty (or the reverse) is a FAIL. Honours the interim `validation_class` field. | FAIL |
| P42 | `predecessor_ids` ↔ `MIGRATION/*_crosswalk.csv` **bijection**: every `predecessor_ids` value must positively map (legacy-prefix migration resolved) to its own series in a crosswalk; every crosswalk target id must exist in the registry. Catches a swapped predecessor link that forward-only P14 misses. The target column is configurable (`target_id` / `new_series_id` / `successor_id` by default). | FAIL |
| P43 | `VALIDATION_REPORT.json` is not older than any chopped CSV it grades (WARN); older than 30 days while newer chopped output exists ⇒ FAIL. | WARN/FAIL |
| D21 | **Doctor robustness** (v2.8): registry shape is validated before any check — object `series` (canonical) or an array keyed `series_id`/`id`/`sid`/`name` (normalised to a dict view, reported as `_series_layout: list`); anything else prints `UNSUPPORTED-LAYOUT: <reason>` and exits **3**, never a traceback. `SERIES_CORRESPONDENCE_MATRIX.json` is written only with `--write-matrix`; the certification block `{doctor_version, checks, failures, warnings, at}` is written only with `--stamp` (into `PIPELINE_STATE.json["anu_doctor_certification"]`, else `ANU_DOCTOR_CERTIFICATION.json`). The doctor is read-only by default. | exit 3 |
| P06b | **Status taxonomy, every dialect** (v2.10): `status` must be a row of the anu-ingestion status-taxonomy table (`CANONICAL_STATUS_V54`, transcribed from `anu-ingestion/SKILL.md`); absent on a `publish:true`/publish-absent series ⇒ FAIL (WARN on `publish:false`); a form P06's regex still accepts but the table does not list (the `validated:<scope>` colon forms) ⇒ WARN naming the canonical replacement; prohibited synthetic/estimated forms ⇒ FAIL. P06 unchanged. | FAIL / WARN |
| P09b | **Data authenticity** (v2.10): (a) a producer that imports `random`/`numpy.random` or calls `default_rng` while the series' `source` names an external agency ⇒ FAIL unless `synthetic_illustration: true` AND `publish: false`; (b) ≥10 shipped observations all identical or all zero ⇒ WARN; (c) shipped max > 100× `validation.reference_values` max ⇒ FAIL (skipped for multi-scale series). P09 unchanged. | FAIL / WARN |
| P29b | **Coverage on every dialect** (v2.10): every declared window (`year_range`, `coverage{start,end}` / `{first_observation,last_real_observation}`, `observation_start/end`, `start_year/end_year`, `book_period`, `extension_period`, per-subseries `period`) vs the shipped file's actual min/max (chopped, declared `file_path`/`output_file`, or a web export); bounds outside the data by more than one declared period ⇒ FAIL; data not locatable ⇒ WARN `coverage unverifiable` (never a silent PASS). Exempt: `data_unavailable*`, `retired*`, theoretical; `book_period` on `extension_only_validated`. P29 unchanged. | FAIL / WARN |
| P44 | **Units vs source and magnitude** (v2.10): `units` non-empty and not `mixed_*` (FAIL); registry `units` vs the recorded source unit (`source_units`, `units_by_measure`, uniform subseries units, DPR `Units:` line) on normalised token sets ⇒ disagreement FAIL; magnitude guards on shipped values by unit class — `per_1000` [0,1000], `percent` [−100,1000], `ratio\|share\|fraction\|decimal` [−10,10], `index` ≤1e5, `billions_` ≤1e6, `millions_` ≤1e9, `basis_points` [−10000,10000] ⇒ FAIL; prose unit strings (>6 tokens) ⇒ WARN only. | FAIL / WARN |
| P45 | **Path literals resolve** (v2.9): string constants in `.py` matching `^[A-Za-z]:[\\/]` or containing a workspace-root segment; a segment naming an archived/renamed root ⇒ FAIL anywhere, docstrings included. **The archived-root list is empty by default** — supply it with `--archived-roots OLD1,OLD2` (or `$ANU_ARCHIVED_ROOTS`); the framework ships nobody's retired project names. On data/validator paths (`code, L_load, P_process, V_validate, lib, pipeline, scripts, src`, or `^(L\|P\|V\|M)\d{2}` files) an absolute or workspace-rooted literal that does not exist ⇒ WARN (exempt: `os.environ`/`getenv` in the statement, `*_URL`/`*_DOC*` targets, docstrings, URLs). | FAIL / WARN |
| P46 | **No silent exceptions** (v2.9): an `except` handler whose body is only `pass` / `continue` / bare-or-`None` `return` / `print` / `logging\|logger\|warnings` calls ⇒ FAIL on data/validator paths or for any bare `except:`, WARN elsewhere. | FAIL / WARN |
| P47 | **UTF-8 writers** (v2.9): `json.dump(s)` without `ensure_ascii=False`; `open(…, "w"/"a")` without `encoding=`; `write_text` without `encoding=` ⇒ FAIL when the target names `series_registry` / `MANIFEST` / `data_dictionary` / `LEDGER` / `PIPELINE_STATE` / `DIVERGENCE_REGISTER` / `SUBSERIES_METADATA`, else WARN. | FAIL / WARN |
| P48 | **Index claims** (v2.11): `README.md`, `PROJECT_INDEX.md`, `Technical/PROJECT_INDEX.md` and `Handoffs/CURRENT_STATUS.md` and `Technical/Handoffs/CURRENT_STATUS.md` are parsed for `N series`, `N/N certified\|validated\|passing`, `0 FAIL` / `N FAIL`, `N published` and compared **exactly** to the registry (total or `publish:true`) and to the `--stamp` certification block; a mismatch ⇒ FAIL; a `REVIEW-CORRECTION`-annotated line ⇒ WARN "annotated, pending rewrite"; a certification claim without a doctor version and ISO date ⇒ WARN; history/changelog sections and fenced code are skipped; a project-level doc measured against a nested module registry ⇒ WARN. See `docs/RECERTIFICATION.md`. | FAIL / WARN |
| P49 | **No secrets** (v2.9): every text file under the project (excluding `Inputs`, `_snapshots`, `.git`, `data`, virtualenvs, >2 MB) is scanned for provider key patterns (32-hex agency keys anchored on their provider word, a BEA-style UUID, an anchored 40-hex census key, JWTs, `sk-`, `ghp_`, and generic `key\|secret\|token\|password = <16+ chars>` minus placeholders and identifiers); any hit ⇒ FAIL reporting `path:line` and the value's **first 4 characters only**. The value is never printed. | FAIL |
| P50 | **Rights carried** (v2.11, export-aware): for the newest web export, every exported series whose source/citation carries rights text (`licen[cs]e\|rights\|redistribut\|personal communication\|not cleared\|USER GATE\|licensing_gate\|crown\|non-commercial\|CC-BY\|restricted`) must have a non-empty per-series `rights` value in BOTH the export manifest and `data_dictionary.csv` ⇒ else FAIL; `redistribution: no` / `not cleared` / `USER GATE` shipped anyway ⇒ FAIL "withhold"; rights text + `publish:true` + no registry-level rights field ⇒ WARN. No export ⇒ WARN `no web export found`. Mirrors anu-publish P16. | FAIL / WARN |
| P51 | **Export parity** (v2.11, export-aware): (a) exported series id set == registry `publish:true` set, reported in both directions; (b) every `counts.*` integer in `WEB_MANIFEST.json` / `MANIFEST.json` / the shipped registry copy recomputed from the shipped files (unverifiable keys skipped, never guessed); (c) the shipped registry copy carries no `publish:false` entry that is not a `data_unavailable` tombstone. Newest export by version; a module-named sub-export wins; a project-level export over a nested module registry is scored in module-subset scope. Mirrors anu-publish P17. | FAIL / WARN |

(There is no P11 — the number was skipped when project mode was first numbered. P32b is a shape-guard companion to P32; P06b / P09b / P29b / P40b are every-dialect or expected-red companions to P06 / P09 / P29 / P40. D21 is a project-mode gate numbered in the D series because it governs the doctor itself.)

Project mode replaces ad-hoc per-project verification scripts.

---

## When to Run

- After editing any `SKILL.md` frontmatter (version bump, requires change)
- After editing `ANU_FRAMEWORK_OVERVIEW.md` or `SKILL_VERSION_MATRIX.md`
- After adding, renaming, archiving, or removing a skill
- Before any framework release or handoff
- As the gate at the end of a framework-integration session
- After editing `series_registry.json`, code/ scripts, or research JSONs in a project
- Before republishing a package or a web export (P50/P51, D20)

---

## Examples

### Framework mode — clean run

```
$ python check_framework.py
============================================================
  Anu Doctor - Framework Self-Audit
============================================================
  framework version: v12.3
  active skills:     21

  D01  21/21  [PASS]
  D02  21/21  [PASS]
  ...
  D22  2/2    [PASS]

  Summary: 0 failures, 0 warnings
============================================================
```

### Framework mode — drift detected

```
  D13  20/21  [FAIL]
        - anu-chopped: headline v1.4 != frontmatter v2.0
  D04   1/21  [FAIL]
        - anu-chopped: matrix v2.0 disagrees with frontmatter v1.4

  Summary: 2 failures, 0 warnings
```

### Framework mode — D20 with no estate to measure

```
  D20  1/1  [PASS]
        no packages discovered — nothing to evaluate (searched: );
        pass --packages-root DIR to point D20 at an estate.
        This is a vacuous pass, not a clean estate.
```

### Project mode — DPR coverage gap

```
$ python check_project.py --project /path/to/project
  P01  62/64  [FAIL]
        - S063 has no DPR file
        - S064 has no DPR file
```

### Project mode — an unsupported registry shape

```
$ python check_project.py --project /path/to/project
UNSUPPORTED-LAYOUT: registry 'series' is int, expected an object or an array
$ echo $?
3
```

### JSON output for CI

```
$ python check_framework.py --json
{
  "framework_version": "v12.3",
  "active_skills": 21,
  "results": [
    {"check": "D01", "skill": "anu-research", "severity": "FAIL", "ok": true, "detail": "..."},
    ...
  ],
  "summary": {"fails": 0, "warns": 0}
}
```

---

## Acceptance Gates

| Gate | Condition |
|------|-----------|
| Framework clean | Zero FAIL-severity checks in D01–D22 (D20 legacy packages aggregate to one WARN; acknowledged packages are named WARNs) |
| Project clean | Zero FAIL-severity checks in P01–P51 (incl. P06b, P09b, P29b, P32b, P40b) and exit code 0 (not 3) |
| Certification | A `--stamp` block naming `doctor_version` and `at`; any public "certified / 0 FAIL" claim carries both (P48, `docs/RECERTIFICATION.md`) |
| Auto-fix safe | Only D03 (part-of drift) and D12 (stale version strings) are auto-fixable |
| Release gate | Framework mode CLEAN required before any framework version bump |
| Self-tests | `python -m pytest -q tests` green — every new check ships an expected-red case |

---

## Documentation Cascade Writes

| File | When written |
|------|-------------|
| `FRAMEWORK_AUDIT.json` | After `--json` runs (optional) |
| `D20_ESTATE_REPORT.csv` | Every framework run, beside the checker (never inside an audited package) |
| Auto-fixed SKILL.md files | After `--fix` for D03/D12 only |
| `SERIES_CORRESPONDENCE_MATRIX.json` | Project mode, only with `--write-matrix` |
| `PIPELINE_STATE.json["anu_doctor_certification"]` / `ANU_DOCTOR_CERTIFICATION.json` | Project mode, only with `--stamp` |
| Console report | Every run (always) |

---

## Integration with Anu Framework

| Upstream Skill | Input Artifact | This Skill Uses It For |
|----------------|----------------|------------------------|
| **All 21 skill folders** | `SKILL.md` files | D01–D19 audit every skill's frontmatter and body |
| **Anu Ingestion** | the status-taxonomy table | P06b's enforced vocabulary is transcribed from it |
| **Replication packages** | `anu/series_registry.json` under a `--packages-root` | D20 contract & parity against `docs/ANU_PACKAGE_SCHEMA.md` |
| **Anu Publish** | `generate_package_registry.py`; web exports | D20.d re-runs the framework generator; P50/P51 mirror publish gates P16/P17 |
| **Anu Build** | Stage advance events | Auto-invoked after every stage for P##-checks |
| **Anu Ledger** | Sibling | Ledger inventories *project* artifacts; Doctor inventories *framework* consistency |

---

## Anti-Patterns

- **DO NOT** edit a `SKILL.md` without running anu-doctor before committing — drift accumulates silently
- **DO NOT** use `--fix` to clear all warnings without investigation — it only auto-fixes D03 and D12; other failures need human judgment
- **DO NOT** bump a skill's `version:` field without adding a Version History entry — D14 catches missing sections but not missing entries
- **DO NOT** rename a skill folder without updating `ANU_FRAMEWORK_OVERVIEW.md` and `SKILL_VERSION_MATRIX.md` — D02 and D06 catch it post-hoc
- **DO NOT** add a `requires:` entry without confirming the dependency isn't cyclic — D15 catches cycles but they're harder to back out
- **DO NOT** read a D20 pass as a clean estate when no packages root was configured — the check says "vacuous pass" for a reason
- **DO NOT** carry a certification claim forward across a doctor version bump — re-run with `--stamp` (P48)
- **DO NOT** skip anu-doctor in CI on the assumption that local checks are enough

---

## Version History

- **v1.0** (May 2026) — Initial release. 12 checks (D01–D12) covering frontmatter validity, version consistency, `requires:` integrity, archived-skill references, canonical-doc existence, generator-script existence, stage-map coherence, stale-version-string detection.
- **v1.1** (May 2026) — Added project mode via `check_project.py`. Ten P##-checks (P01–P10) audit individual data projects for DPR coverage, L01/P02/V03 triad completeness, research-registry alignment, chopped subseries match, status-taxonomy enum compliance, synthetic-data detection, and divergence logging.
- **v1.2** (May 2026) — Added D13 (headline vs frontmatter version match), D14 (evolution-log section required), D15 (requires-graph acyclic). Added P12 (prefix-scheme conformance), P13 (status-vs-artifacts consistency), P14 (crosswalk completeness for rebuild projects).
- **v2.0** (May 2026) — Rewritten to v12.0 common template. Added stage position, cascade writes, acceptance gates, anti-patterns sections. `requires:` remains `none`.
- **v2.1** (May 2026) — P04 now pipeline-stage-aware (extension subseries exempt when Stage 4 incomplete). P02 excludes `shared_*_loader.py` from triad matching. P06/P13 support `study_complete` and `extension_methodology_documented` statuses. New P21 (minimum required fields), P22 (subseries suffix convention), P23 (series-to-downstream correspondence matrix).
- **v2.2** (May 2026) — Six project-mode checks P24–P29 (ledger freshness, ledger inventory completeness, STEP_LOG/PIPELINE_STATE consistency, anu-doctor-mandatory-before-advance, decision-log numbering, year-range integrity) from a parallel-build review.
- **v2.3** (May 2026) — Seven project-mode checks P30–P36 (rollup freshness, DPR↔registry status sync, V03↔registry reference values, no nested .git, orphan figures, PROJECT_INDEX presence, extension binary invariant) + three data-repository checks P37–P39, plus framework checks D16–D19 (v12.0 11-section template, skill-graph JSON, build-manifest schema, stage-tag agreement). P04 made format-aware; P02 triad requires compact naming.
- **v2.4** (July 2026) — D10 now resolves a claimed script anywhere under the skill directory, not only at its root. Skills legitimately ship executables under `scripts/` (`anu-review`, `anu-variant`); the root-only lookup reported those as missing, which is a false negative that trained readers to ignore a WARN. No other check changed.
- **v2.5** (2026-07-10) — Remediation of the P1 checker defects. **P24 repaired and promoted WARN→FAIL**: reads the real `generated_at` ledger key, scans null-timestamp STEP_LOG entries for the newest parseable timestamp, and adds `registry.last_updated` plus newest-chopped-mtime comparisons — a stale ledger now FAILs instead of silently passing. **New P32b**: `reference_values` key-space shape guard. **P40 redesigned** from a metadata predicate into a round-trip census over all `publish:true` series, with an inline-`ANCHORS=` exemption. **New P41** (status ↔ validator-verdict consistency), **P42** (predecessor ↔ crosswalk bijection), **P43** (VALIDATION_REPORT freshness).
- **v2.6** (2026-07-10) — WARN closeout. **P28**'s decision-log filename pattern widened to accept namespaced ids (`<PREFIX>-NNNN_slug.md`) plus the `DECISION_NAMESPACE.md` convention file; the 4-digit integer stays canonical for the gap check. **P40** gains two exemptions: an honest no-printed-anchor census and a `validation.anchors` re-measured block. No new checks.
- **v2.7** (2026-08-15) — `retired[:reason]` accepted as a terminal status, inheriting every `data_unavailable*` exemption (anu-ingestion 5.3→5.4).
- **v2.8–v2.12** (2026-09-05, Anu Framework v12.3) — the checker release, closing fifteen defect classes the framework described but no check enforced. **v2.8** D21 registry-shape gate (array-form registries normalised; `UNSUPPORTED-LAYOUT` exit 3, so previously-crashing modules now get verdicts), `--write-matrix` (P23 write becomes opt-in), `--stamp` certification block, D22 entry-point integrity. **v2.9** P45 path literals, P46 silent exceptions, P47 UTF-8 writers, P49 no-secrets (first-4-characters-only reporting). **v2.10** P06b status taxonomy on every dialect, P29b coverage on every dialect, P44 units vs source with magnitude guards, P09b data authenticity (random producers under an agency source). **v2.11** P48 index claims and re-certification semantics (`docs/RECERTIFICATION.md`), P50 rights carried, P51 export parity — the last two mirrored in anu-publish as P16/P17. **v2.12** P40b anchor independence by expected-red, after a census found validators declaring no expected-red case at all. Framework mode: **D20** replication-package contract and parity (`docs/ANU_PACKAGE_SCHEMA.md`, `D20_ESTATE_REPORT.csv`, `--d20-strict`, `d20_acknowledgements.json`), vacuous-but-honest when no packages root is configured. Self-tests live in `tests/`: one expected-red case per new check.

---

## Data Repository Integration

`check_project.py` adds a data-repository compliance check:

1. **Enumerate** every `Inputs/<data-repository>/[SOURCE]/` checkout in the project. The directory name defaults to `data-repository` and is overridable with `$ANU_DATA_REPOSITORY_DIR`.
2. **For each checkout, verify** (through the repository's own loader module — point `$ANU_DATA_REPOSITORY_LOADER` at it, or place it at `Inputs/data-repository/PACKAGES/python/loader.py`):
   - PROVENANCE.md exists
   - PROVENANCE.md has the required YAML frontmatter fields
   - `canonical_path` resolves to an existing folder
   - Each file's recorded sha256 matches its current sha256
   - `expiry` is not in the past
3. **Cross-check the project**:
   - Scan project scripts for hardcoded absolute canonical-store paths (an anti-pattern — reads should go through `Inputs/<data-repository>/`)
   - Detect projects bypassing the data repository via custom API clients

With no loader module available, P37/P38 **WARN-skip** rather than silently passing. Outputs a data-repository compliance subscore in the project health report; failures block `anu-build` Stage 8 (distribution).

The rules checked here are stated in full above. Governance of the data repository itself belongs to that repository; this framework ships no data-repository governance document.

---

## Canonical References

- [`ANU_FRAMEWORK_GLOSSARY.md`](../../docs/ANU_FRAMEWORK_GLOSSARY.md) — shared vocabulary for all framework terms.
- [`ANU_PACKAGE_SCHEMA.md`](../../docs/ANU_PACKAGE_SCHEMA.md) — the replication-package contract D20 enforces.
- [`RECERTIFICATION.md`](../../docs/RECERTIFICATION.md) — the certification validity rule (doctor version + date) that P48 enforces.
- [`ANU_VALIDATION_ANCHORS_PATTERN.md`](../../docs/ANU_VALIDATION_ANCHORS_PATTERN.md) — the independent-anchor pattern P40/P40b nudge toward.

---

*Part of the Anu Framework v12.3 — Framework + Project Self-Audit*
