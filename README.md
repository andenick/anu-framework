# Anu Framework

**Version 12.4** (suite release 2026.12.0, installed as the `anu-framework` Claude Code plugin
from `plugins/anu-framework/`) · A **19-skill** framework for **agent-driven data construction,
empirical research, and reproducible publication**, designed so the outputs
reproduce without agents.

**What's new in 12.4 — the rebuild-programme release.** A large series-rebuild
programme ran the framework end to end and recorded every place it had to work
around it; 12.4 turns those workarounds into code. `anu-doctor` 2.13 grows to
fifty-nine project checks (P52–P59 are new: purge-ledger id reuse, a validation
PASS without its arm or anchor, conflicting duplicate keys, bundled-copy drift,
unregistered deviations, loose tolerances, stale gate reports and the research
quote contract) and reports as one JSON document with `--json`. Series registries
gain a multi-arm schema (2.4.0), `anu-build` gains a rebuild-family mode with a
single-writer step log, and `anu-replicator` gains a clean-room replay whose
receipt travels into the publish and archive packages, which now gate on P01–P20.
`anu-docs` and `anu-review` add a quote gate, a report gate and an independent
cold-read stage. No check was softened to keep a previously-green project green:
a "certified" claim issued under 2.12 is not a 2.13 claim, so re-run `--stamp`.

**What's new in 12.3 — the enforcement release.** The framework described fifteen
defect classes that no check actually enforced, and a review reading the specs
against real projects found every one of them live somewhere: dead paths to
archived projects, exceptions swallowed on data paths, credentials sitting in
trees, coverage windows the data did not support, units that disagreed with their
own source, exports carrying ids their registry did not hold, and validators that
passed on any input at all. `anu-doctor` 2.12 closes them in code — twelve new
project checks (P44–P51 plus P06b/P09b/P29b/P40b), two new framework checks
(D20 package contract, D22 entry-point integrity), a registry-shape gate that
turns a crash into an honest `UNSUPPORTED-LAYOUT` exit, and a **read-only
default**. `anu-publish` 2.3 adds the rights and parity gates and a package
generator; a new [package contract](plugins/anu-framework/docs/ANU_PACKAGE_SCHEMA.md) and
[re-certification rule](plugins/anu-framework/docs/RECERTIFICATION.md) say what a published package and
a certification claim actually have to be. No check was softened to keep a
previously-green project green.

The framework covers the full lifecycle, orchestrated by `anu-build`:

- **Researching** source materials (mining quotes, methodology, footnotes)
- **Ingesting** data into a registry-driven structure with full provenance
- **Extending** historical series with modern API data under strict
  faithfulness rules
- **Producing** machine-readable CSVs and human-readable Excel workbooks
- **Building** self-contained replication packages
- **Visualizing** results interactively
- **Auditing** quality across 14 dimensions with two hard gates
- **Distributing** through three sibling channels: GitHub repo (`anu-publish`),
  Google Drive package (`anu-drive`), audit-grade archive (`anu-archive`)
- **Orchestrating** the whole pipeline with `anu-build` (9 stages, computed
  construction order, mandatory gates, multi-agent handoff cascade)

The framework is self-auditing: `anu-doctor` checks framework invariants across
all skills, and CI runs those checks on every push and pull request.
**They pass, with no exemptions** — see [Current self-audit state](#current-self-audit-state).

---

## The 19 current pipeline skills

See [`docs/SKILL_VERSION_MATRIX.md`](plugins/anu-framework/docs/SKILL_VERSION_MATRIX.md) for the
authoritative table, or [`docs/ANU_FRAMEWORK_OVERVIEW.md`](plugins/anu-framework/docs/ANU_FRAMEWORK_OVERVIEW.md)
for the full architecture write-up.

| Stage | Skill | What it does |
|---|---|---|
| 1 | [`anu-research`](plugins/anu-framework/skills/anu-research/) | Mine the Knowledge Base for every quote, footnote, methodology note |
| 2 | [`anu-adequacy`](plugins/anu-framework/skills/anu-adequacy/) | Post-research readiness gate |
| 3 | [`anu-ingestion`](plugins/anu-framework/skills/anu-ingestion/) | Build `series_registry.json`, decompose series, write DPRs |
| 4 | [`anu-extension`](plugins/anu-framework/skills/anu-extension/) | Faithful data extension methodology (EPRs) |
| 5 | [`anu-scaffold`](plugins/anu-framework/skills/anu-scaffold/) | Generate L01/P02/V03 stubs from registry |
| 5 | [`anu-replicator`](plugins/anu-framework/skills/anu-replicator/) | Self-contained L##/P##/V##/M## reproduction package |
| 6a | [`anu-chopped`](plugins/anu-framework/skills/anu-chopped/) | Machine-readable CSV format |
| 6b | [`anu-extenbook`](plugins/anu-framework/skills/anu-extenbook/) | Human-readable Excel workbook (4 sheets) |
| 7 | [`anu-visualize`](plugins/anu-framework/skills/anu-visualize/) | Interactive Plotly Dash / R Shiny app |
| 8a | [`anu-publish`](plugins/anu-framework/skills/anu-publish/) | GitHub replication channel + `web` export contract |
| 8b | [`anu-drive`](plugins/anu-framework/skills/anu-drive/) | Google Drive consumer package |
| 8c | [`anu-archive`](plugins/anu-framework/skills/anu-archive/) | Audit-grade transparency archive |
| Float | [`anu-review`](plugins/anu-framework/skills/anu-review/) | 14-dimension quality audit (D1–D12 weighted + D13/D14 gates) |
| Float | [`anu-docs`](plugins/anu-framework/skills/anu-docs/) | Per-series documentation (T1/T2/T3 tiers) + the Anu Explainer |
| Float | [`anu-variant`](plugins/anu-framework/skills/anu-variant/) | Methodology variant tracking |
| Infra | [`anu-ledger`](plugins/anu-framework/skills/anu-ledger/) | Artifact inventory |
| Infra | [`anu-architecture`](plugins/anu-framework/skills/anu-architecture/) | 8-phase econometric research scaffold (also available [standalone on GitHub](https://github.com/andenick/anu-architecture)) |
| Infra | [`anu-doctor`](plugins/anu-framework/skills/anu-doctor/) | Framework + project self-audit |
| Orch | [`anu-build`](plugins/anu-framework/skills/anu-build/) | **Orchestrator** — plans, tracks and gates a 9-stage build + documentation cascade (it does not execute stage work; agents do) |

**Superseded:** `anu-pipeline` and `anu-rebuild` were merged into `anu-build` in v12.0. From 12.4 they
are no longer shipped; use `anu-build`.
Recorded in [`docs/SKILL_VERSION_MATRIX.md`](plugins/anu-framework/docs/SKILL_VERSION_MATRIX.md).

---

## Core principles

1. **No synthetic data.** Every value traces to a real source. If unavailable,
   the series is `data_unavailable` — never filled. `np.random` in a data
   construction script is always wrong.
2. **No proxies without justification.** CPI is not PPI. Earnings is not
   compensation. Concept substitutions are documented in the registry with
   `"proxy": true` and a written justification.
3. **No lazy splices on derived quantities.** If the original used a formula,
   the extension must compute the same formula with new component data — not
   growth-rate splice the result.
4. **Reproducibility without agents.** A researcher clones the package, sets
   API keys, runs `python replicate.py`, gets validated output with full
   SHA-256 audit trail.
5. **Audit trail everywhere.** Every transformation, parameter choice, and
   model run is logged in structured JSON. Manual adjustments require a
   five-field audit manifest.

Full statement: [`docs/ANU_FRAMEWORK_OVERVIEW.md`](plugins/anu-framework/docs/ANU_FRAMEWORK_OVERVIEW.md).

---

## Reference implementation

The Shaikh & Tonak (1994) replication built the framework: 64 series, 100%
PASS, three distribution channels, 21 commits. The 12 friction points
surfaced during that build drove the v11.0 absorption.

A minimal worked example ships at
[`examples/mini-replication/`](examples/mini-replication/).

---

## Installing

The two self-audit checkers are stdlib-only and need nothing. The packaging and
variant generators need six third-party packages:

```bash
python -m pip install -r requirements.txt
```

Lower bounds only — nothing is pinned. See `requirements.txt` for which script
needs which package.

Then check the setup: `python scripts/check_setup.py` prints `OK <name>` or
`MISSING <name>: <how to fix>` for each variable in `.env.example` and exits 1 if a
required one is missing (none is required; the checkers run without any setting).
Paths are resolved in one module, `paths.py`: command-line option, environment
variable, `.env`, `portable_paths.toml`, then a default inside the repository.

---

## API keys — bring your own

The framework ships **no** keys and reads none from any tracked file. Provide
your own via the environment; copy [`.env.example`](.env.example) to `.env`
(git-ignored) or export them in your shell.

| Variable | What for | Where to get it |
|---|---|---|
| `FRED_API_KEY` | ALFRED/FRED vintage downloads in `anu-variant` (`vintage_downloader.py`, which also accepts `--api-key` and warns-and-continues if unset) | Free, instant: <https://fred.stlouisfed.org/docs/api/api_key.html> |
| `ANU_SCRUB_PATTERNS` | *Optional.* Path to your private scrub deny-list overlay for `anu-publish/audit.py` | You write it — see [`skills/anu-publish/scrub_patterns.json`](plugins/anu-framework/skills/anu-publish/scrub_patterns.json) |

No other key is read by any shipped script. If a project's `L##` loader needs a
BEA or BLS key, that key belongs to the project, not to the framework.

---

## Using the framework

The skills are designed to be invoked by an AI agent (Claude Code, Cursor,
GLM, etc.) via slash commands or direct skill invocation. Each `SKILL.md`
declares its frontmatter (`name`, `version`, `requires`, `argument-hint`)
and prescribes its sub-commands.

For human use:

1. Read [`docs/GETTING_STARTED.md`](plugins/anu-framework/docs/GETTING_STARTED.md).
2. Set up a project with [`anu-architecture`](plugins/anu-framework/skills/anu-architecture/) (or,
   for the standalone version, clone
   [github.com/andenick/anu-architecture](https://github.com/andenick/anu-architecture)
   and `pip install -e .` — it is not on PyPI).
3. Use [`anu-research`](plugins/anu-framework/skills/anu-research/) → [`anu-adequacy`](plugins/anu-framework/skills/anu-adequacy/) →
   [`anu-ingestion`](plugins/anu-framework/skills/anu-ingestion/) → [`anu-extension`](plugins/anu-framework/skills/anu-extension/) →
   [`anu-replicator`](plugins/anu-framework/skills/anu-replicator/) to construct data.
4. Use [`anu-review`](plugins/anu-framework/skills/anu-review/) to audit quality.
5. Use [`anu-publish`](plugins/anu-framework/skills/anu-publish/) / [`anu-drive`](plugins/anu-framework/skills/anu-drive/) /
   [`anu-archive`](plugins/anu-framework/skills/anu-archive/) to distribute.

---

## Self-audit

```bash
python plugins/anu-framework/tools/check_framework.py      # framework invariants (D01-D22)
python tools/audit_publish.py --strict   # pre-publication scrub audit
python skills/anu-publish/audit.py --self-test   # prove the scrub gate is armed
python tools/generate_skill_graph.py --check     # prove the skill graph matches frontmatter
python -m pytest -q tests            # the checkers' own expected-red self-tests
```

The D##-checks verify version consistency across the matrix/overview/frontmatter
triangle, requires-graph acyclicity, headline-version match, evolution-log
presence, canonical-doc existence, stage-map coherence, and stale-version-string
detection. CI runs the first two on every push and pull request.

### Current self-audit state

`plugins/anu-framework/tools/check_framework.py` **exits 0 on `main`: 0 failures, 0 warnings, across
all 21 checks and all 21 skills.** There are **no exemptions** — nothing is
skipped, ignored or excluded to reach that result.

One result on that line needs reading carefully. **D20 passes vacuously here**,
and says so: it audits publish packages under a `--packages-root` you supply, and
this repository ships none, so it reports `no packages discovered — this is a
vacuous pass, not a clean estate`. A check that has measured nothing must never
read like a check that measured everything and found nothing.

What closed the last of the rest, in July 2026:

| Check | Was | Now |
|---|---|---|
| D16 | 15 skills missing v12.0 template sections | Sections written for all 15 — real documentation work, summarizing what each `SKILL.md` already specified. Where a section genuinely did not apply, it says so and why, rather than being padded. |
| D17 | `docs/schemas/skill_graph.json` not in this repository | Shipped, and **generated** from the `requires:` frontmatter by `tools/generate_skill_graph.py` (`--check` fails if it drifts). Nothing in it is authored by hand. |
| D18 | `docs/schemas/anu_build_manifest.schema.json` not in this repository | Shipped. It describes the manifest `anu-build init` actually writes, and a generated manifest validates against it. |
| D19 | Same missing `Stage Position` sections as D16 | Every skill carries a stage tag agreeing with `anu-build`'s canonical stage table. |
| D10 | (false negative) | The check resolved script claims against the skill root only, so scripts shipped under `scripts/` read as missing. Fixed in `anu-doctor` v2.4. |

`tools/audit_publish.py --strict` reports **clean**, and it is clean because
there is nothing left to find, not because anything is exempted:

- This repository ships **no `.publish_ignore`**. It previously shipped one that
  exempted eleven files — including every file that carried a leak. It was
  deleted, not shortened.
- The only exemption in force is the structural one `audit.py` hard-codes for
  itself and its own deny-list, which necessarily contain matching patterns
  (see [`docs/GATE_DESIGN.md`](plugins/anu-framework/docs/GATE_DESIGN.md) §6(b)).
- `python skills/anu-publish/audit.py --self-test` proves the deny-list is still
  armed: 14 detectors, 9 positive and 6 negative fixtures. A gate that cannot
  fail is not a gate (§6(c)).

If a future change makes a check fail and the finding will not be fixed, the
rule is an exemption recorded per [`docs/GATE_DESIGN.md`](plugins/anu-framework/docs/GATE_DESIGN.md)
§6(a) — a committed line carrying a reason, an owner and a review-by date,
arguable in the diff. Never a silent skip. A gate carrying standing failures
teaches people to ignore it; so does a green one that was bought by exclusion.

## Standalone components

- **`anu-architecture`** is also available as a standalone repo:
  [github.com/andenick/anu-architecture](https://github.com/andenick/anu-architecture).
  `git clone` it and `pip install -e .` to get the `anu-architecture` CLI
  without adopting the full framework. (Not currently on PyPI.)

---

## License

MIT. See [`LICENSE`](LICENSE).

---

## Citing

If you use the framework in academic work:

```bibtex
@software{anu_framework_2026,
  title  = {Anu Framework: agent-driven data construction and reproducible
            publication},
  author = {Anu Framework contributors},
  year   = {2026},
  url    = {https://github.com/andenick/anu-framework},
  version = {12.4.0}
}
```

<!-- suite:begin -->
## Suite release 2026.12.0

This repository is generated. The `plugins/` folder is written by a release script and is never edited by hand; change the private source and regenerate.

Add the marketplace, then install a package:

```
/plugin marketplace add andenick/anu-framework
```

| Package | Edition | Repositories | Install |
|---|---|---|---|
| anu-framework | 12.4 | [anu-framework](https://github.com/andenick/anu-framework), [arcanum-workspace](https://github.com/andenick/arcanum-workspace) | `/plugin install anu-framework@anu-framework` |

Umbrella repository with every package: [arcanum-workspace](https://github.com/andenick/arcanum-workspace).

Sibling repositories:
- [hdarp](https://github.com/andenick/hdarp)
- [hopper-line](https://github.com/andenick/hopper-line)
- [robert-db](https://github.com/andenick/robert-db)
- [human-code](https://github.com/andenick/human-code)
- [plain-language-control](https://github.com/andenick/plain-language-control)
- [minimal-data-apps](https://github.com/andenick/minimal-data-apps)
- [pdf-naming-protocol](https://github.com/andenick/pdf-naming-protocol)
- [genericize](https://github.com/andenick/genericize)

<!-- suite:end -->
