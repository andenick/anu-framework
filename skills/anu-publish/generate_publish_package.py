#!/usr/bin/env python3
"""Anu Publish — GitHub-replication distribution package generator.

Transforms an internal Anu Framework project into a clean, publishable
GitHub export: scrubbed replication code, final data, README, CITATION.cff,
LICENSE, and a machine-readable MANIFEST.json. Runs the P01-P17
pre-publication validation gate (P16 rights carriage, P17 export-vs-registry
parity) and writes an optional PUBLISH_AUDIT.json.

This is the canonical implementation of the ``/anu-publish package`` and
``/anu-publish validate`` commands.

Usage:
    python generate_publish_package.py <project_root>
        [--profile data-only|data+pipeline|data+pipeline+viz|full|web]
        [--version X.Y.Z] [--json] [--layout layout.json] [--dry-run]

Profiles (each classic profile is a superset of the one before):
    data-only          final-data CSVs + codebook + README + CITATION.cff + LICENSE
    data+pipeline      + replicator code (loading/, processing/, lib/, config/,
                       replicate.py, requirements.txt)  [default]
    data+pipeline+viz  + visualization app
    full               + per-series docs (DPR/EPR/decomposition)
    web                NOT a superset — the formal Anu->website export contract:
                       publish-filtered registry + chopped CSV + parquet +
                       data_dictionary.csv + explainers + scrubbed DPRs +
                       WEB_MANIFEST.json (vizsite build_cache.py asserts on it)

Source of truth: {project}/Technical/series_registry.json
Output:          {project}/Outputs/{Project}_Publish_v{VERSION}/

Part of the Anu Framework v12.2 — see anu-publish/SKILL.md.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

# --------------------------------------------------------------------------
# Constants — patterns shared with the sibling anu-archive generator
# --------------------------------------------------------------------------

EXCLUDE_DIR_NAMES = {
    ".git", "__pycache__", ".pytest_cache", ".mypy_cache", "cache",
    ".ipynb_checkpoints", ".claude", ".codex", ".cursor", ".venv", "venv",
    "node_modules", "Handoffs",
}
EXCLUDE_FILE_NAMES = {"api_keys.env", ".env", "PROGRESS_LOG.md"}
# Compiled/run artifacts that must never ship (v2.2 gate fix — real .pyc/.out
# leaks reached published bundles while only __pycache__ *dirs* were checked).
EXCLUDE_FILE_SUFFIXES = {".pyc", ".pyo", ".pyd"}

SECRET_PATTERNS = [
    re.compile(r"(?i)(api[_-]?key|secret|token|password|passwd)\s*[:=]\s*['\"]?[A-Za-z0-9_\-]{16,}"),
    re.compile(r"(?i)bearer\s+[A-Za-z0-9_\-\.]{20,}"),
    re.compile(r"(?i)aws_secret_access_key\s*[:=]\s*['\"]?[A-Za-z0-9/+]{20,}"),
]
# Drive-letter paths must not be preceded by an alphanumeric — otherwise the
# `s:` inside `https://` (any URL scheme) false-positives as a drive letter.
# A LOWER-case drive letter additionally needs a second separator, because a
# single lower-case letter before a colon is far more often a Python name than
# a drive: `except Exception as e:\n` inside a quoted string literal read as
# `e:\` and failed the gate. An upper-case drive letter still matches on its
# own, so no real absolute path stops being caught.
ABS_PATH_PATTERN = re.compile(
    r"(?:(?<![A-Za-z0-9])(?:[A-Z]:[\\/]|[a-z]:[\\/][^\s\"'`]*[\\/])"
    r"|/home/|/Users/|\\\\[A-Za-z])")
# Organization-specific deny-list (P11). Deliberately EMPTY in the published
# framework: a hard-coded list of an organization's private directory names,
# tool names, project codenames and usernames is itself a disclosure of those
# names. Configure your own in a private overlay that you do not commit —
# `<project>/.anu_scrub_patterns.json` or $ANU_SCRUB_PATTERNS, same
# `{"fail": [{"pattern", "label"}, ...]}` shape as
# `skills/anu-publish/scrub_patterns.json`. Guidance for writing one:
#   - anchor with \b so a private tool name does not collide with a surname;
#   - carve out any string that is a deliberate PUBLIC brand.
# When this list is empty, P11 reports WARN ("not enforced") rather than PASS,
# so an unconfigured gate is visible instead of silently green.
ORG_SCRUB_OVERLAY_FILENAME = ".anu_scrub_patterns.json"
ORG_SCRUB_ENV_VAR = "ANU_SCRUB_PATTERNS"


def load_org_ref_patterns(project: Path) -> list[re.Pattern]:
    """Load the private organization deny-list, if one is configured."""
    candidates = []
    env_overlay = os.environ.get(ORG_SCRUB_ENV_VAR)
    if env_overlay:
        candidates.append(Path(env_overlay))
    candidates.append(project / ORG_SCRUB_OVERLAY_FILENAME)
    out: list[re.Pattern] = []
    for cand in candidates:
        if not cand.exists():
            continue
        try:
            data = json.loads(cand.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            print(f"  WARN: could not read scrub overlay {cand}: {exc}")
            continue
        for entry in data.get("fail", []) or []:
            pat = entry.get("pattern") if isinstance(entry, dict) else None
            if not pat:
                continue
            try:
                out.append(re.compile(pat))
            except re.error as exc:
                print(f"  WARN: bad regex in {cand}: {pat} — {exc}")
    return out


ORG_REF_PATTERNS: list[re.Pattern] = []

# Internal staging/salvage directories that must never ship in any export.
INTERNAL_DIR_NAMES = {"inputs_bundled", "SalvagedInputs"}

TEXT_SUFFIXES = {
    ".md", ".txt", ".json", ".py", ".csv", ".yml", ".yaml", ".cff",
    ".tex", ".r", ".cfg", ".ini", ".toml", ".rst", ".sh",
    # v2.2 gate fix: run/build outputs are text and DID carry real leaks
    ".out", ".log", ".html",
}

# `web` is not a superset profile: it is the formal Anu->website export
# contract consumed by vizsite-family build_cache.py (chopped CSV + parquet +
# data dictionary + explainers + scrubbed DPRs + WEB_MANIFEST.json).
PROFILES = ("data-only", "data+pipeline", "data+pipeline+viz", "full", "web")


# --------------------------------------------------------------------------
# Filesystem helpers
# --------------------------------------------------------------------------

def framework_version() -> str:
    """Framework version label, read from the repo-root VERSION file.

    VERSION is the single version constant for the framework; documentation
    footers and generated-package stamps must agree with it.
    """
    try:
        v = (Path(__file__).resolve().parents[2] / "VERSION").read_text(
            encoding="utf-8").strip()
    except OSError:
        v = "12.2"
    return f"Anu Framework v{v}"


def sha256_file(path: Path) -> str:
    """Return the hex SHA-256 digest of a file."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def copy_tree(src: Path, dst: Path) -> int:
    """Copy a directory tree, skipping noise dirs and excluded files.

    Returns the number of files copied.
    """
    count = 0
    if not src.exists():
        return 0
    for item in src.rglob("*"):
        if any(part in EXCLUDE_DIR_NAMES for part in item.parts):
            continue
        if (item.is_file() and item.name not in EXCLUDE_FILE_NAMES
                and item.suffix.lower() not in EXCLUDE_FILE_SUFFIXES):
            rel = item.relative_to(src)
            target = dst / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(item, target)
            count += 1
    return count


def copy_glob(src_dir: Path, patterns: list[str], dst: Path) -> int:
    """Copy files matching any glob pattern from a directory. Returns count."""
    count = 0
    if not src_dir.exists():
        return 0
    dst.mkdir(parents=True, exist_ok=True)
    for pattern in patterns:
        for item in sorted(src_dir.glob(pattern)):
            if item.is_file() and item.name not in EXCLUDE_FILE_NAMES:
                shutil.copy2(item, dst / item.name)
                count += 1
    return count


def copy_file(src: Path, dst: Path) -> bool:
    """Copy a single file if it exists. Returns True on success."""
    if src.exists() and src.is_file() and src.name not in EXCLUDE_FILE_NAMES:
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        return True
    return False


def first_existing(*candidates: Path) -> Path | None:
    """Return the first path that exists, or None."""
    for c in candidates:
        if c.exists():
            return c
    return None


def resolve_layout(project: Path, registry: dict,
                   layout_arg: str | None) -> dict:
    """Resolve source directories, honouring an optional --layout JSON override.

    Returns {replicator_dir, chopped_dir, extenbooks_dir, docs_dir} as absolute
    Paths (or None where nothing was found). The JSON override keys are relative
    to the project root; unspecified keys auto-detect across the known layouts:

      * canonical  the replicator's own ``data/final-data`` tree
      * flat       sibling ``chopped``, ``extenbooks`` and ``replicator`` dirs

    This lets a project whose tree does not match the canonical replicator
    layout publish without a manual re-mirror.
    """
    override = {}
    if layout_arg:
        override = json.loads(Path(layout_arg).read_text(encoding="utf-8"))

    def pick(key: str, *candidates: Path) -> Path | None:
        if override.get(key):
            return project / override[key]
        return first_existing(*candidates)

    pname = str(registry.get("project", "Project")).lower()
    replicator = pick(
        "replicator_dir",
        project / "Technical" / f"{pname}-replicator",
        project / "Technical" / "replicator",
        project / "Technical" / "ANU_REPLICATOR",
    )
    repl_final = (replicator / "data" / "final-data") if replicator else None
    chopped = pick(
        "chopped_dir",
        project / "Technical" / "chopped",
        project / "Technical" / "ANU_REPLICATOR" / "data" / "final-data" / "chopped",
        *([repl_final / "chopped"] if repl_final else []),
    )
    extenbooks = pick(
        "extenbooks_dir",
        project / "Technical" / "extenbooks",
        project / "Technical" / "ANU_REPLICATOR" / "data" / "final-data" / "extenbooks",
        *([repl_final / "extenbooks"] if repl_final else []),
    )
    docs = pick("docs_dir", project / "Technical" / "docs")
    return {
        "replicator_dir": replicator,
        "chopped_dir": chopped,
        "extenbooks_dir": extenbooks,
        "docs_dir": docs,
    }


def dry_run_report(project: Path, registry: dict, profile: str,
                   layout: dict) -> int:
    """Print the resolved layout + would-copy counts WITHOUT writing anything."""
    print(f"Anu Publish — DRY RUN [profile: {profile}]  project: {project}")
    print("  resolved layout:")
    for key in ("replicator_dir", "chopped_dir", "extenbooks_dir", "docs_dir"):
        p = layout[key]
        status = "OK " if (p and p.exists()) else "MISSING"
        print(f"    {key:15s} [{status}] {p}")
    published = _published_series(registry)
    chopped = layout["chopped_dir"]
    if chopped and chopped.exists():
        n = sum(1 for sid in published if (chopped / f"{sid}.csv").exists()
                or (chopped / f"{sid}_chopped.csv").exists())
        print(f"  chopped CSVs present for {n}/{len(published)} published series")
    docs = layout["docs_dir"]
    if docs and docs.exists():
        n_dpr = sum(1 for sid in published
                    if (docs / "series" / f"{sid}_DPR.md").exists())
        n_exp = sum(1 for sid in published
                    if (docs / "explainers" / f"{sid}_EXPLAINER.md").exists())
        print(f"  DPRs present: {n_dpr}   explainers present: {n_exp}")
    print("  DRY RUN — no files written.")
    return 0


# --------------------------------------------------------------------------
# Report
# --------------------------------------------------------------------------

class Report:
    """Accumulates PASS/WARN/FAIL check results for the pre-publication gate."""

    def __init__(self) -> None:
        self.checks: list[dict] = []

    def add(self, check_id: str, severity: str, passed: bool, detail: str) -> None:
        """Record a check result. severity is FAIL or WARN."""
        self.checks.append({
            "id": check_id,
            "severity": severity,
            "status": "PASS" if passed else severity,
            "passed": passed,
            "detail": detail,
        })

    @property
    def failures(self) -> list[dict]:
        return [c for c in self.checks if not c["passed"] and c["severity"] == "FAIL"]

    @property
    def warnings(self) -> list[dict]:
        return [c for c in self.checks if not c["passed"] and c["severity"] == "WARN"]

    def print_summary(self) -> None:
        """Print every check result to stdout."""
        for c in self.checks:
            marker = {"PASS": "PASS", "WARN": "WARN", "FAIL": "FAIL"}[c["status"]]
            print(f"  {marker}  {c['id']}: {c['detail']}")
        print(f"  Summary: {len(self.failures)} failures, "
              f"{len(self.warnings)} warnings, "
              f"{len(self.checks)} checks total")


# --------------------------------------------------------------------------
# Scrubbing
# --------------------------------------------------------------------------

def scan_text_file(path: Path) -> dict:
    """Scan a single text file for secrets, absolute paths, internal refs.

    Returns a dict with boolean flags and the first offending snippet for
    each category.
    """
    result = {
        "secret": False, "secret_snippet": "",
        "abs_path": False, "abs_path_snippet": "",
        "org_ref": False, "org_ref_snippet": "",
    }
    try:
        text = path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return result
    for pat in SECRET_PATTERNS:
        m = pat.search(text)
        if m:
            result["secret"] = True
            result["secret_snippet"] = m.group(0)[:80]
            break
    m = ABS_PATH_PATTERN.search(text)
    if m:
        result["abs_path"] = True
        # Capture a little context around the match for the report.
        start = max(0, m.start() - 10)
        result["abs_path_snippet"] = text[start:m.start() + 40].replace("\n", " ")
    for pat in ORG_REF_PATTERNS:
        m = pat.search(text)
        if m:
            result["org_ref"] = True
            result["org_ref_snippet"] = m.group(0)
            break
    return result


def scrub_export(export_dir: Path) -> dict:
    """Scan every text file in the export directory tree.

    Returns a dict of category -> list of {path, snippet} hits.
    """
    hits: dict[str, list[dict]] = {"secrets": [], "abs_paths": [], "org_refs": []}
    for item in sorted(export_dir.rglob("*")):
        if not item.is_file():
            continue
        if item.name == "PUBLISH_AUDIT.json":
            continue  # audit artifact is self-referential (its own schema field names)
        if item.suffix.lower() not in TEXT_SUFFIXES:
            continue
        rel = str(item.relative_to(export_dir)).replace("\\", "/")
        scan = scan_text_file(item)
        if scan["secret"]:
            hits["secrets"].append({"path": rel, "snippet": scan["secret_snippet"]})
        if scan["abs_path"]:
            hits["abs_paths"].append({"path": rel, "snippet": scan["abs_path_snippet"]})
        if scan["org_ref"]:
            hits["org_refs"].append({"path": rel, "snippet": scan["org_ref_snippet"]})
    return hits


# --------------------------------------------------------------------------
# Publication artifact generation
# --------------------------------------------------------------------------

def citation_key(cfg: dict, project_name: str) -> str:
    """Build a BibTeX-style citation key: {author_last}{year}_{project_slug}."""
    last = cfg.get("author", {}).get("last_name", "author").lower()
    last = re.sub(r"[^a-z]", "", last) or "author"
    slug = re.sub(r"[^a-z0-9]", "", project_name.lower()) or "project"
    return f"{last}{datetime.now().year}_{slug}"


def write_citation_cff(export_dir: Path, registry: dict, version: str) -> None:
    """Render CITATION.cff from drive_config metadata."""
    cfg = registry.get("drive_config", {})
    author = cfg.get("author", {})
    ow = cfg.get("original_work", {})
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    lines = [
        "cff-version: 1.2.0",
        'message: "If you use this data, please cite it as below."',
        f'title: "{cfg.get("project_title", registry.get("project", "Project"))}"',
        f'version: "{version}"',
        f'date-released: "{today}"',
        "authors:",
        f'  - family-names: "{author.get("last_name", "")}"',
        f'    given-names: "{author.get("first_name", "")}"',
    ]
    if author.get("orcid"):
        lines.append(f'    orcid: "{author["orcid"]}"')
    if cfg.get("institution"):
        lines.append(f'    affiliation: "{cfg["institution"]}"')
    lines += [
        f'repository-code: "{cfg.get("repo_url", "")}"',
        f'license: {_spdx_license(cfg.get("license", "MIT"))}',
        "keywords:",
        "  - economics",
        "  - data-replication",
        "  - reproducible-research",
    ]
    if ow:
        lines += [
            "references:",
            "  - type: book",
            "    authors:",
            f'      - name: "{ow.get("author", "")}"',
            f'    title: "{ow.get("title", "")}"',
            f'    year: {ow.get("year", "")}',
        ]
        if ow.get("publisher"):
            lines += [
                "    publisher:",
                f'      name: "{ow["publisher"]}"',
            ]
    (export_dir / "CITATION.cff").write_text("\n".join(lines) + "\n", encoding="utf-8")


def _spdx_license(license_str: str) -> str:
    """Best-effort map of a free-text license field to an SPDX identifier."""
    s = (license_str or "").upper()
    if "MIT" in s:
        return "MIT"
    if "CC-BY-4" in s or "CC BY 4" in s:
        return "CC-BY-4.0"
    if "APACHE" in s:
        return "Apache-2.0"
    if "GPL" in s:
        return "GPL-3.0-or-later"
    if "BSD" in s:
        return "BSD-3-Clause"
    return "MIT"


MIT_LICENSE_TEMPLATE = """MIT License

Copyright (c) {year} {author}

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""


def ensure_license(export_dir: Path, registry: dict, existing: Path | None) -> None:
    """Copy an existing LICENSE, or synthesize an MIT LICENSE if absent."""
    if existing is not None and copy_file(existing, export_dir / "LICENSE"):
        return
    cfg = registry.get("drive_config", {})
    author = cfg.get("author", {})
    name = f"{author.get('first_name', '')} {author.get('last_name', '')}".strip() or "the authors"
    (export_dir / "LICENSE").write_text(
        MIT_LICENSE_TEMPLATE.format(year=datetime.now().year, author=name),
        encoding="utf-8",
    )


def write_readme(export_dir: Path, registry: dict, version: str, profile: str,
                 series_count: int) -> None:
    """Render README.md from drive_config metadata and the chosen profile."""
    cfg = registry.get("drive_config", {})
    ow = cfg.get("original_work", {})
    author = cfg.get("author", {})
    project_name = registry.get("project", "Project")
    title = cfg.get("project_title", f"{project_name}: Data Replication Package")
    repo = cfg.get("repo_url", "")
    has_pipeline = profile != "data-only"
    has_viz = profile in ("data+pipeline+viz", "full")

    lines = [
        f"# {title}",
        "",
        f"A reproducible replication and extension of the empirical data in "
        f"*{ow.get('title', 'the source work')}* "
        f"({ow.get('author', '')}, {ow.get('year', '')}, {ow.get('publisher', '')}). "
        f"This package ships {series_count} constructed economic data series "
        "with full provenance.",
        "",
        f"**Package version:** {version}  ",
        f"**Profile:** `{profile}`  ",
        f"**Framework:** {framework_version()}",
        "",
    ]

    if has_pipeline:
        lines += [
            "## Quick Start",
            "",
            f"1. Clone: `git clone {repo}`" if repo else "1. Clone this repository",
            "2. Install: `pip install -r requirements.txt`",
            "3. API keys: `cp config/api_keys.env.example config/api_keys.env` "
            "and fill in your own (free) keys",
            "4. Run: `python replicate.py`",
            "",
            "Re-running the pipeline regenerates every series from its public "
            "source. No internal tools or private databases are required.",
            "",
        ]
    else:
        lines += [
            "## Quick Start",
            "",
            "This is a **data-only** release. The constructed series live under "
            "`data/` as CSV files, with a codebook describing every variable. "
            "Import `data/` directly into R, Python, Stata, or Excel.",
            "",
        ]

    lines += [
        "## Contents",
        "",
        "| Path | Description |",
        "|---|---|",
        "| `data/` | Final constructed data series (CSV) and codebook. |",
        "| `README.md` | This file. |",
        "| `CITATION.cff` | Machine-readable citation metadata. |",
        "| `LICENSE` | License terms. |",
        "| `MANIFEST.json` | Inventory of every file with size and SHA-256. |",
    ]
    if has_pipeline:
        lines += [
            "| `replicate.py` | Pipeline entry point — regenerates all series. |",
            "| `requirements.txt` | Python dependencies. |",
            "| `loading/` | L## loader scripts (fetch raw source data). |",
            "| `processing/` | P## processor scripts (transform, splice, extend). |",
            "| `lib/` | Shared replication library. |",
            "| `config/` | Registry, chapter map, API-key template. |",
            "| `validation/` | V## validation checks. |",
        ]
    if has_viz:
        lines.append("| `visualization/` | Interactive visualization app. |")
    if profile == "full":
        lines.append("| `docs/series/` | Per-series provenance records (DPR/EPR/decomposition). |")
    lines += [
        "",
        "## Data Sources",
        "",
        "Every series is reconstructed from its original public source and, "
        "where the underlying source remains available, extended to the present "
        "using public statistical APIs. See the per-series codebook "
        "(`data/`) for the source of each variable.",
        "",
        "## Citation",
        "",
        f"> {author.get('last_name', '')}, {author.get('first_name', '')}. "
        f"({datetime.now().year}). *{title}* "
        f"[Data set, v{version}]. {cfg.get('institution', '')}.",
        "",
        "See `CITATION.cff` for machine-readable citation metadata. Please also "
        f"cite the original work: {ow.get('author', '')}. ({ow.get('year', '')}). "
        f"*{ow.get('title', '')}*. {ow.get('publisher', '')}.",
        "",
        "## License",
        "",
        cfg.get("license", "MIT") + ". See `LICENSE` for full terms.",
        "",
    ]
    (export_dir / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_gitignore(export_dir: Path) -> None:
    """Write a standard .gitignore for a published replication package."""
    lines = [
        "# Python",
        "__pycache__/",
        "*.py[cod]",
        ".venv/",
        "venv/",
        ".pytest_cache/",
        ".mypy_cache/",
        "",
        "# Secrets — never commit real API keys",
        "config/api_keys.env",
        ".env",
        "",
        "# Cached / regenerated data",
        "data/cache/",
        "data/raw-data/api/",
        "*.log",
        "",
        "# OS noise",
        ".DS_Store",
        "Thumbs.db",
    ]
    (export_dir / ".gitignore").write_text("\n".join(lines) + "\n", encoding="utf-8")


# --------------------------------------------------------------------------
# Package assembly
# --------------------------------------------------------------------------

def assemble_export(project: Path, registry: dict, version: str,
                    profile: str, layout: dict | None = None) -> tuple[Path, dict]:
    """Build the export directory for the given profile.

    Returns (export_dir, stats) where stats records per-section file counts.
    """
    project_name = registry.get("project", "Project")
    export_dir = project / "Outputs" / f"{project_name}_Publish_v{version}"
    if export_dir.exists():
        shutil.rmtree(export_dir)
    export_dir.mkdir(parents=True)

    stats: dict[str, int] = {}

    print(f"Anu Publish — generating {project_name} Publish v{version} "
          f"[profile: {profile}]")
    print(f"  output: {export_dir}")

    layout = layout or resolve_layout(project, registry, None)
    replicator = layout["replicator_dir"] or first_existing(
        project / "Technical" / f"{project_name.lower()}-replicator",
        project / "Technical" / "ANU_REPLICATOR",
    )
    final_data = project / "Technical" / "ANU_REPLICATOR" / "data" / "final-data"

    # ----- data/ — final-data CSVs + codebook (all profiles) -----
    data_dst = export_dir / "data"
    n_data = 0
    final_series = final_data / "series"
    if final_series.exists():
        n_data += copy_glob(final_series, ["*_final.csv"], data_dst / "series")
    chopped = layout["chopped_dir"] or (final_data / "chopped")
    if chopped and chopped.exists():
        n_data += copy_glob(chopped, ["*_chopped.csv"], data_dst / "chopped")
    # Codebook — look in a prior Drive package or the final-data reports dir.
    codebook = first_existing(
        *sorted((project / "Outputs").glob(f"{project_name}_Drive_v*/{project_name}_Codebook_v*.csv"),
                key=lambda p: p.stat().st_mtime, reverse=True),
        *sorted((final_data / "reports").glob("*odebook*.csv")) if (final_data / "reports").exists() else [],
    )
    if codebook is not None and copy_file(codebook, data_dst / "codebook.csv"):
        n_data += 1
    stats["data"] = n_data
    print(f"  data/            {n_data} files")

    # ----- pipeline (data+pipeline and up) -----
    if profile != "data-only" and replicator is not None:
        n_pipe = 0
        for sub in ("loading", "processing", "lib", "config", "validation", "tests"):
            n_pipe += copy_tree(replicator / sub, export_dir / sub)
        for fname in ("replicate.py", "requirements.txt", "INSTALL.md", "CHANGELOG.md"):
            if copy_file(replicator / fname, export_dir / fname):
                n_pipe += 1
        # Replicator docs (decision log, assumptions) land under docs/.
        n_pipe += copy_glob(replicator / "docs",
                            ["DECISION_LOG.md", "ASSUMPTIONS.md", "*.md"],
                            export_dir / "docs")
        stats["pipeline"] = n_pipe
        print(f"  pipeline         {n_pipe} files")
    elif profile != "data-only":
        print("  pipeline         SKIPPED — no replicator directory found")
        stats["pipeline"] = 0

    # ----- visualization (data+pipeline+viz and up) -----
    if profile in ("data+pipeline+viz", "full"):
        viz_src = first_existing(
            project / "Technical" / "ANU_VIZ",
            project / "Technical" / "ShinyApp",
        )
        n_viz = copy_tree(viz_src, export_dir / "visualization") if viz_src else 0
        stats["visualization"] = n_viz
        print(f"  visualization/   {n_viz} files"
              + ("" if viz_src else " — no viz app found"))

    # ----- per-series docs (full only) -----
    if profile == "full":
        docs_series = (layout["docs_dir"] or (project / "Technical" / "docs")) / "series"
        n_docs = copy_glob(docs_series,
                           ["*_DPR.md", "*_EPR.md", "*_DECOMPOSITION.md"],
                           export_dir / "docs" / "series")
        stats["docs"] = n_docs
        print(f"  docs/series/     {n_docs} files")

    # ----- publication artifacts (all profiles) -----
    registry_dst = export_dir / "config" / "series_registry.json"
    registry_dst.parent.mkdir(parents=True, exist_ok=True)
    copy_file(project / "Technical" / "series_registry.json", registry_dst)

    series_count = len(registry.get("series", {}))

    # README/LICENSE/CITATION — prefer existing replicator copies, else synth.
    existing_readme = replicator / "README.md" if replicator else None
    # We always regenerate the README to guarantee profile-accurate content,
    # but a project-supplied LICENSE/CITATION is preferred over a synthesized one.
    write_readme(export_dir, registry, version, profile, series_count)
    existing_license = (replicator / "LICENSE") if replicator and (replicator / "LICENSE").exists() else None
    ensure_license(export_dir, registry, existing_license)
    existing_cff = (replicator / "CITATION.cff") if replicator else None
    if existing_cff and existing_cff.exists():
        copy_file(existing_cff, export_dir / "CITATION.cff")
    else:
        write_citation_cff(export_dir, registry, version)
    write_gitignore(export_dir)
    print("  artifacts        README.md, LICENSE, CITATION.cff, .gitignore")

    return export_dir, stats


# --------------------------------------------------------------------------
# Web-profile assembly (the formal Anu -> website export contract)
# --------------------------------------------------------------------------

def _published_series(registry: dict) -> dict:
    """Registry series filtered to publish != False."""
    return {sid: e for sid, e in registry.get("series", {}).items()
            if e.get("publish") is not False}


def write_data_dictionary(export_dir: Path, registry: dict) -> int:
    """Generate data_dictionary.csv from the registry (ANU_NAMING_STANDARD).

    One row per series and per subseries; the dictionary is generated, never
    hand-written, so naming is identical across site, downloads, and API.
    Returns the number of rows written.
    """
    import csv
    cols = ["series_id", "subseries_id", "display_name", "label", "units",
            "period_start", "period_end", "source", "construction_type",
            "license", "notes"]
    rows = []
    license_str = registry.get("drive_config", {}).get("license", "")
    for sid, e in sorted(_published_series(registry).items()):
        period = e.get("year_range") or e.get("period") or ["", ""]
        if isinstance(period, str):
            period = (period.split("-", 1) + [""])[:2]
        base = {
            "series_id": sid,
            "display_name": e.get("display_name") or e.get("name", ""),
            "units": e.get("units", ""),
            "period_start": period[0], "period_end": period[1],
            "source": e.get("source_file") or e.get("source", ""),
            "construction_type": e.get("construction")
                                  or e.get("content_type", ""),
            "license": license_str,
            "notes": e.get("notes", ""),
        }
        rows.append({**base, "subseries_id": "", "label": ""})
        for sub_id, s in (e.get("subseries") or {}).items():
            if not isinstance(s, dict):
                continue
            rows.append({**base,
                         "subseries_id": sub_id,
                         "label": s.get("label") or s.get("name", ""),
                         "units": s.get("units") or base["units"]})
    path = export_dir / "data_dictionary.csv"
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    return len(rows)


def assemble_web_export(project: Path, registry: dict, version: str,
                        layout: dict | None = None) -> tuple[Path, dict]:
    """Build the `web` export consumed by vizsite-family build_cache.py.

    Contents: publish-filtered registry, chopped CSVs, per-series parquet,
    data_dictionary.csv, explainers, scrubbed DPRs, WEB_MANIFEST.json,
    README/LICENSE/CITATION, and the MIGRATION crosswalk if present.
    Requires pandas + pyarrow for the parquet conversion.
    """
    try:
        import pandas as pd  # noqa: F401
    except ImportError:
        print("ERROR: the web profile requires pandas + pyarrow "
              "(pip install pandas pyarrow)", file=sys.stderr)
        sys.exit(2)

    project_name = registry.get("project", "Project")
    export_dir = project / "Outputs" / f"{project_name}_Web_v{version}"
    if export_dir.exists():
        shutil.rmtree(export_dir)
    export_dir.mkdir(parents=True)
    stats: dict[str, int] = {}
    published = _published_series(registry)

    print(f"Anu Publish — generating {project_name} Web export v{version}")
    print(f"  output: {export_dir}")
    print(f"  series: {len(published)} published "
          f"({len(registry.get('series', {})) - len(published)} excluded by triage)")

    # ----- publish-filtered registry -----
    pub_registry = dict(registry)
    pub_registry["series"] = published
    (export_dir / "series_registry.json").write_text(
        json.dumps(pub_registry, indent=2), encoding="utf-8")

    # ----- chopped CSVs + parquet (published series only) -----
    layout = layout or resolve_layout(project, registry, None)
    chopped_src = layout["chopped_dir"] or first_existing(
        project / "Technical" / "chopped",
        project / "Technical" / "ANU_REPLICATOR" / "data" / "final-data" / "chopped",
    )
    n_chopped = n_parquet = 0
    if chopped_src is not None:
        (export_dir / "chopped").mkdir()
        (export_dir / "parquet").mkdir()
        for sid in sorted(published):
            src = chopped_src / f"{sid}.csv"
            if not src.exists():
                continue
            shutil.copy2(src, export_dir / "chopped" / src.name)
            n_chopped += 1
            try:
                # Chopped format: Row 1 metadata, Row 2 column IDs, Row 3+ data.
                df = pd.read_csv(src, skiprows=1)
            except Exception:
                df = pd.read_csv(src)
            df.to_parquet(export_dir / "parquet" / f"{sid}.parquet",
                          index=False)
            n_parquet += 1
    stats["chopped"], stats["parquet"] = n_chopped, n_parquet
    print(f"  chopped/         {n_chopped} files")
    print(f"  parquet/         {n_parquet} files")

    # ----- data dictionary (generated from the registry) -----
    stats["dictionary_rows"] = write_data_dictionary(export_dir, registry)
    print(f"  data_dictionary  {stats['dictionary_rows']} rows")

    # ----- explainers + scrubbed DPRs (published series only) -----
    docs_src = layout["docs_dir"] or (project / "Technical" / "docs")
    n_exp = n_dpr = 0
    for sid in sorted(published):
        exp = docs_src / "explainers" / f"{sid}_EXPLAINER.md"
        if exp.exists() and copy_file(exp, export_dir / "docs" / "explainers" / exp.name):
            n_exp += 1
        dpr = docs_src / "series" / f"{sid}_DPR.md"
        if dpr.exists() and copy_file(dpr, export_dir / "docs" / "series" / dpr.name):
            n_dpr += 1
    stats["explainers"], stats["dprs"] = n_exp, n_dpr
    print(f"  docs/explainers/ {n_exp} files")
    print(f"  docs/series/     {n_dpr} DPRs")

    # ----- crosswalk (public correspondence table for legacy IDs) -----
    if copy_file(project / "MIGRATION" / "crosswalk.csv",
                 export_dir / "MIGRATION" / "crosswalk.csv"):
        print("  MIGRATION/       crosswalk.csv")

    # ----- publication artifacts -----
    write_readme(export_dir, registry, version, "web", len(published))
    ensure_license(export_dir, registry, None)
    write_citation_cff(export_dir, registry, version)
    print("  artifacts        README.md, LICENSE, CITATION.cff")

    # ----- WEB_MANIFEST.json — build_cache.py asserts against this -----
    by_prefix: dict[str, int] = {}
    for sid in published:
        prefix = re.match(r"^[A-Z]+", sid)
        key = prefix.group(0) if prefix else "?"
        by_prefix[key] = by_prefix.get(key, 0) + 1
    web_manifest = {
        "project": project_name,
        "web_export_version": version,
        "generated": datetime.now(timezone.utc).isoformat(),
        "series_published": len(published),
        "series_excluded": len(registry.get("series", {})) - len(published),
        "series_by_prefix": by_prefix,
        "files": stats,
        "downloads_contract": ["csv", "parquet"],
    }
    (export_dir / "WEB_MANIFEST.json").write_text(
        json.dumps(web_manifest, indent=2), encoding="utf-8")
    print(f"  WEB_MANIFEST     {len(published)} series, prefixes {by_prefix}")

    return export_dir, stats


# --------------------------------------------------------------------------
# MANIFEST
# --------------------------------------------------------------------------

def write_manifest(export_dir: Path, registry: dict, version: str,
                   profile: str) -> dict:
    """Write MANIFEST.json listing every file with size + sha256."""
    cfg = registry.get("drive_config", {})
    files = []
    total_bytes = 0
    for item in sorted(export_dir.rglob("*")):
        if not item.is_file() or item.name in ("MANIFEST.json", "PUBLISH_AUDIT.json"):
            continue
        rel = str(item.relative_to(export_dir)).replace("\\", "/")
        size = item.stat().st_size
        total_bytes += size
        files.append({
            "path": rel,
            "size": size,
            "sha256": sha256_file(item),
        })
    author = cfg.get("author", {})
    manifest = {
        "project": registry.get("project", "Project"),
        "publish_version": version,
        "profile": profile,
        "generated": datetime.now(timezone.utc).isoformat(),
        "framework_version": framework_version(),
        "citation": {
            "title": cfg.get("project_title", ""),
            "authors": [{
                "family-names": author.get("last_name", ""),
                "given-names": author.get("first_name", ""),
            }],
            "original_work": cfg.get("original_work", {}),
            "license": cfg.get("license", ""),
            "repository_code": cfg.get("repo_url", ""),
        },
        "file_count": len(files),
        "total_bytes": total_bytes,
        "files": files,
    }
    (export_dir / "MANIFEST.json").write_text(
        json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest


# --------------------------------------------------------------------------
# Gate helpers — rights carriage (P16) and export parity (P17)
#
# NOTE ON NAMESPACES: these P## ids belong to THIS script's publish gate
# (P01-P17) and are unrelated to the anu-doctor project checks of the same
# number. The doctor's P50/P51 run the same two predicates against an export
# already on disk; these run them against the export being written.
# --------------------------------------------------------------------------

GATE_RIGHTS_RE = re.compile(
    r"(?i)licen[cs]e|rights|redistribut|personal communication|not cleared|"
    r"USER.?GATE|licensing_gate|crown|non-?commercial|CC[- ]BY|restricted")
# A strict subset: the three forms that mean "this must not ship".
GATE_WITHHOLD_RE = re.compile(
    r"(?i)redistribution[\"']?\s*[:=]\s*[\"']?\s*(?:no|false)\b|"
    r"not cleared|USER.?GATE")
GATE_RIGHTS_FIELD_KEYS = ("rights", "license", "licence", "licensing_gate",
                          "license_note", "licence_note", "rights_statement",
                          "usage_rights", "redistribution", "license_url")
GATE_DATA_SUFFIXES = {".csv", ".parquet", ".xlsx", ".xls"}
GATE_DATA_DIRS = ("data", "chopped", "parquet", "chopped_csv", "chopped_parquet",
                  "chopped_xlsx", "data_parquet", "data_csv", "xlsx", "excel",
                  "data/chopped", "data/parquet", "data/final-data")
GATE_CSV_DIRS = ("chopped", "chopped_csv", "data", "data_csv", "data/chopped",
                 "data/final-data")
GATE_PARQUET_DIRS = ("parquet", "chopped_parquet", "data_parquet", "data/parquet")
GATE_XLSX_DIRS = ("xlsx", "excel", "chopped_xlsx")
GATE_ARTIFACT_KEY_RE = re.compile(
    r"(?i)^(?:n_|num_|count_|total_)?(?:chopped_|data_|series_)?"
    r"(csv|parquet|xlsx|excel|chopped)(?:_files?|_count)?$")
GATE_PUBLISH_FLAG_KEY_RE = re.compile(
    r"(?i)^(?:series_|registry_|datasets?_|n_|total_|count_)?publish_?(true|false)$")
GATE_EXCLUDED_KEY_RE = re.compile(
    r"(?i)^(?:series_|registry_|datasets?_|n_|total_)?excluded$")
GATE_REGISTERED_KEY_RE = re.compile(
    r"(?i)^(?:series_|registry_|datasets?_|n_|total_)?"
    r"(?:registered|registry_entries|entries|in_registry)$")
GATE_SERIES_COUNT_KEYS = {
    "series", "series_total", "series_count", "total_series", "n_series",
    "total", "count", "series_published", "series_exported", "series_shipped",
    "series_in_export", "exported", "published", "datasets", "datasets_published",
    "datasets_total", "n_datasets",
}
GATE_NON_SERIES_STEMS = {"data_dictionary", "codebook", "provenance", "manifest",
                         "crosswalk", "readme", "index", "metadata", "llms",
                         "series_registry", "web_manifest", "publish_audit",
                         "divergence_register", "subseries_metadata",
                         "bundle_manifest", "changelog", "license"}
GATE_MANIFEST_NAMES = ("WEB_MANIFEST.json", "MANIFEST.json")
GATE_REGISTRY_COPY_RELS = ("series_registry.json", "config/series_registry.json",
                           "anu/series_registry.json")
GATE_DICTIONARY_RELS = ("data_dictionary.csv", "data/data_dictionary.csv",
                        "data/codebook.csv", "codebook.csv")
GATE_SID_COL_RE = re.compile(r"(?i)^\s*(series_id|series|sid|id|dataset|dataset_id)\s*$")
GATE_RIGHTS_COL_RE = re.compile(r"(?i)^\s*(rights|licen[cs]e|licen[cs]e_note|"
                                r"licensing_gate|rights_statement|usage_rights)\s*$")
GATE_NON_SERIES_DIRS = {"chopped", "parquet", "xlsx", "excel", "csv",
                        "chopped_csv", "chopped_parquet", "chopped_xlsx",
                        "final-data", "docs", "bundles", "code", "figures",
                        "metadata", "config", "anu", "raw", "intermediate",
                        "__pycache__"}
GATE_MAX_ITEMS = 10


def _gate_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8", errors="replace"))
    except Exception:                    # noqa: BLE001 — unreadable = unverifiable
        return None


def _gate_entry_id(obj: dict) -> str | None:
    for k in ("series_id", "id", "sid", "dataset", "dataset_id", "name"):
        v = obj.get(k)
        if isinstance(v, str) and v.strip():
            return v.strip()
    return None


def _gate_export_files(export_dir: Path) -> dict:
    """{data dir -> one entry per shipped series} (file-per-series OR dir-per-series)."""
    out: dict = {}
    for rel in GATE_DATA_DIRS:
        d = export_dir / rel
        if not d.is_dir():
            continue
        items: list[Path] = []
        try:
            entries = list(d.iterdir())
        except OSError:
            continue
        for p in entries:
            if p.is_file():
                if p.suffix.lower() in GATE_DATA_SUFFIXES:
                    items.append(p)
                continue
            if not p.is_dir() or p.name.lower() in GATE_NON_SERIES_DIRS:
                continue
            try:
                if any(c.is_file() and c.suffix.lower() in GATE_DATA_SUFFIXES
                       for c in p.iterdir()):
                    items.append(p)
            except OSError:
                continue
        if items:
            out[rel] = items
    return out


def _gate_manifest_records(export_dir: Path) -> tuple[dict, dict]:
    """({manifest name -> object}, {series id -> per-series record})."""
    manifests: dict = {}
    records: dict = {}
    for name in GATE_MANIFEST_NAMES:
        p = export_dir / name
        if not p.is_file():
            continue
        obj = _gate_json(p)
        if not isinstance(obj, dict):
            continue
        manifests[name] = obj
        for key in ("series", "series_list", "datasets", "tables", "series_index"):
            blk = obj.get(key)
            if isinstance(blk, list):
                for it in blk:
                    if isinstance(it, str) and it.strip():
                        records.setdefault(it.strip(), {})
                    elif isinstance(it, dict):
                        sid = _gate_entry_id(it)
                        if sid:
                            records.setdefault(sid, it)
            elif isinstance(blk, dict):
                for sid, it in blk.items():
                    records.setdefault(str(sid), it if isinstance(it, dict) else {})
    return manifests, records


def _gate_registry_copy(export_dir: Path) -> tuple[Path | None, dict]:
    for rel in GATE_REGISTRY_COPY_RELS:
        p = export_dir / rel
        if not p.is_file():
            continue
        obj = _gate_json(p)
        if not isinstance(obj, dict):
            continue
        series = obj.get("series")
        if isinstance(series, dict):
            return p, {str(k): (v if isinstance(v, dict) else {})
                       for k, v in series.items()}
        if isinstance(series, list):
            out = {}
            for it in series:
                if isinstance(it, dict):
                    sid = _gate_entry_id(it)
                    if sid:
                        out.setdefault(sid, it)
            return p, out
    return None, {}


def _gate_export_ids(export_dir: Path) -> set:
    ids: set = set()
    for _rel, files in _gate_export_files(export_dir).items():
        for p in files:
            stem = p.stem
            low = stem.lower()
            if low in GATE_NON_SERIES_STEMS or low.startswith("bundle"):
                continue
            ids.add(stem)
    _manifests, records = _gate_manifest_records(export_dir)
    ids |= set(records)
    return ids


def _gate_match_id(stem: str, known: set) -> str | None:
    if stem in known:
        return stem
    for base in (stem.split("-")[0], re.split(r"[._]", stem)[0]):
        if base and base in known:
            return base
    return None


def _gate_dictionary(export_dir: Path) -> tuple[Path | None, dict, int, int | None]:
    """(path, {sid -> has rights value}, data-row count, distinct categories)."""
    for rel in GATE_DICTIONARY_RELS:
        p = export_dir / rel
        if not p.is_file():
            continue
        try:
            with p.open(encoding="utf-8", errors="replace", newline="") as fh:
                rows = list(csv.DictReader(fh))
        except Exception:                # noqa: BLE001
            return p, {}, 0, None
        cols = [c for c in (rows[0].keys() if rows else []) if c]
        sid_col = next((c for c in cols if GATE_SID_COL_RE.match(c)), None)
        rights_cols = [c for c in cols if GATE_RIGHTS_COL_RE.match(c)]
        cat_col = next((c for c in cols
                        if re.match(r"(?i)^\s*(category|categories|group|topic|"
                                    r"section)\s*$", c)), None)
        rights: dict = {}
        for r in rows:
            sid = (r.get(sid_col) or "").strip() if sid_col else ""
            if not sid:
                continue
            ok = any((r.get(c) or "").strip() for c in rights_cols)
            rights[sid] = rights.get(sid, False) or ok
        cats = (len({(r.get(cat_col) or "").strip() for r in rows
                     if (r.get(cat_col) or "").strip()}) if cat_col else None)
        return p, rights, len(rows), cats
    return None, {}, 0, None


def _gate_linked_blocks(registry: dict, entry: dict) -> list:
    refs: set = set()
    for k in ("study", "study_id", "source_id", "source_ids", "sources",
              "citation", "citations", "dataset", "group", "source_key"):
        v = entry.get(k)
        if isinstance(v, str) and v.strip():
            refs.add(v.strip())
        elif isinstance(v, list):
            refs |= {x.strip() for x in v if isinstance(x, str) and x.strip()}
    if not refs:
        return []
    out = []
    for topk in ("_studies", "studies", "sources", "sources_detail", "citations",
                 "_sources", "licenses", "licences"):
        blk = registry.get(topk)
        if isinstance(blk, dict):
            for kk, vv in blk.items():
                if str(kk) in refs:
                    out.append(vv)
        elif isinstance(blk, list):
            for it in blk:
                if isinstance(it, dict) and (_gate_entry_id(it) in refs
                                             or str(it.get("study_id")) in refs):
                    out.append(it)
    return out


def _gate_rights_text(registry: dict, entry: dict) -> str:
    try:
        return json.dumps([entry] + _gate_linked_blocks(registry, entry),
                          default=str, ensure_ascii=False)
    except Exception:                    # noqa: BLE001
        return str(entry)


def _gate_has_rights_field(obj) -> bool:
    if not isinstance(obj, dict):
        return False
    for k in GATE_RIGHTS_FIELD_KEYS:
        v = obj.get(k)
        if isinstance(v, str) and v.strip():
            return True
        if isinstance(v, (dict, list)) and v:
            return True
    return False


def _gate_rights_findings(export_dir: Path, registry: dict) -> list[str]:
    """P16 predicate — rights/licence terms that the export drops."""
    out: list[str] = []
    exported_raw = _gate_export_ids(export_dir)
    known = set(registry.get("series", {}))
    exported = {hit for hit in (_gate_match_id(s, known) for s in exported_raw)
                if hit is not None}
    _manifests, records = _gate_manifest_records(export_dir)
    dict_path, dict_rights, _rows, _cats = _gate_dictionary(export_dir)
    for sid in sorted(exported):
        entry = registry.get("series", {}).get(sid)
        if not isinstance(entry, dict):
            continue
        text = _gate_rights_text(registry, entry)
        m = GATE_RIGHTS_RE.search(text)
        if not m:
            continue
        w = GATE_WITHHOLD_RE.search(text)
        if w:
            out.append(f"withhold: {sid} source says '{w.group(0)}' but the "
                       f"export ships it")
        if _gate_has_rights_field(records.get(sid)) and dict_rights.get(sid):
            continue
        missing = []
        if not _gate_has_rights_field(records.get(sid)):
            missing.append("manifest" if records
                           else "manifest (no per-series records)")
        if not dict_rights.get(sid):
            missing.append(dict_path.name if dict_path is not None
                           else "data_dictionary.csv (absent)")
        out.append(f"{sid}: source carries rights/licence terms ('{m.group(0)}') "
                   f"but no rights value in {', '.join(missing)}")
    # publish:true series carrying withhold text but absent from the export are
    # correctly withheld — nothing to report.
    return out


def _gate_recompute_count(key: str, ctx: dict):
    k = key.lower()
    if "dictionary" in k or k in ("dict_rows", "rows_dictionary"):
        return [ctx["dict_rows"]]
    # Counts of things the shipped FILES cannot be counted into (subseries,
    # columns, observations, rows, bytes) are unverifiable here — never guessed.
    if any(t in k for t in ("subseries", "sub_series", "column", "observation",
                            "obs_", "datapoint", "row", "cell", "byte",
                            "figure", "table")):
        return None
    m = GATE_ARTIFACT_KEY_RE.match(key)
    if m:
        art = m.group(1).lower()
        if art == "parquet":
            return [ctx["parquet"]]
        if art in ("xlsx", "excel"):
            return [ctx["xlsx"]]
        return [ctx["csv"]]
    if k == "categories":
        return None if ctx["categories"] is None else [ctx["categories"]]
    pf = GATE_PUBLISH_FLAG_KEY_RE.match(key)
    if pf:
        return [ctx["excluded"] if pf.group(1).lower() == "false"
                else ctx["published"]]
    if GATE_EXCLUDED_KEY_RE.match(key):
        return [ctx["excluded"]]
    if GATE_REGISTERED_KEY_RE.match(key):
        return [ctx["registered"]]
    if k in GATE_SERIES_COUNT_KEYS:
        return [ctx["exported_raw"], ctx["exported"], ctx["data_ids"],
                ctx["published"], ctx["registered"]]
    m = re.match(r"^(?:primary_|total_|n_|count_|num_)?([A-Z]{1,3})$", key)
    if m:
        pre = m.group(1)
        return [sum(1 for sid in ctx["ref_ids"]
                    if re.match(rf"^{pre}\d", str(sid)))]
    return None


def _gate_count_findings(export_dir: Path, ctx: dict) -> list[str]:
    out: list[str] = []
    sources: list[tuple[str, dict]] = []
    manifests, _records = _gate_manifest_records(export_dir)
    sources += list(manifests.items())
    copy_path, _copy_ids = _gate_registry_copy(export_dir)
    if copy_path is not None:
        obj = _gate_json(copy_path)
        if isinstance(obj, dict):
            sources.append((copy_path.name, obj))
    for name, obj in sources:
        blocks: list[tuple[str, dict]] = []
        for blk_key in ("counts", "files", "count", "series_by_prefix"):
            blk = obj.get(blk_key)
            if isinstance(blk, dict):
                blocks.append((blk_key, blk))
        top = {k: v for k, v in obj.items()
               if k in ("series_published", "series_excluded", "file_count",
                        "series_total", "series_count")}
        if top:
            blocks.append(("", top))
        for blk_key, blk in blocks:
            for key, val in blk.items():
                if isinstance(val, bool) or not isinstance(val, int):
                    continue
                want = _gate_recompute_count(key, ctx)
                if want is None or val in want:
                    continue
                label = f"{blk_key}.{key}" if blk_key else key
                out.append(f"{name}: {label} declared {val}, recomputed {want[0]} "
                           f"from the shipped files")
    return out


def _gate_parity_findings(export_dir: Path, registry: dict) -> list[str]:
    """P17 predicate — the three export-vs-registry parity tests."""
    out: list[str] = []
    all_ids = set(registry.get("series", {}))
    published = set(_published_series(registry))
    raw_ids = _gate_export_ids(export_dir)

    mapped: set = set()
    foreign: list[str] = []
    for stem in sorted(raw_ids):
        hit = _gate_match_id(stem, all_ids)
        if hit is None:
            foreign.append(stem)
        else:
            mapped.add(hit)
    if not raw_ids:
        out.append("no series data files and no manifest series records — "
                   "export parity unverifiable")
    else:
        extra = sorted((mapped - published) | set(foreign))
        missing = sorted(published - mapped)
        if extra:
            out.append(f"{len(extra)} exported id(s) not publish:true in the "
                       f"registry [{', '.join(extra[:8])}]")
        if missing:
            out.append(f"{len(missing)} publish:true series not in the export "
                       f"[{', '.join(missing[:8])}]")

    files = _gate_export_files(export_dir)

    def n(rels):
        return sum(len(files.get(r, [])) for r in rels)

    data_ids = set()
    for _rel, fl in files.items():
        for p in fl:
            low = p.stem.lower()
            if low in GATE_NON_SERIES_STEMS or low.startswith("bundle"):
                continue
            data_ids.add(p.stem)
    _dp, _dr, dict_rows, cats = _gate_dictionary(export_dir)
    copy_path, copy_ids = _gate_registry_copy(export_dir)
    ctx = {
        "parquet": n(GATE_PARQUET_DIRS),
        "csv": n(GATE_CSV_DIRS),
        "xlsx": n(GATE_XLSX_DIRS),
        "dict_rows": dict_rows,
        "categories": cats,
        "excluded": len(all_ids) - len(published),
        "published": len(published),
        "registered": len(all_ids),
        "exported": len(mapped),
        "exported_raw": len(raw_ids),
        "data_ids": len(data_ids),
        "ref_ids": set(copy_ids) or mapped,
    }
    out += _gate_count_findings(export_dir, ctx)

    if copy_ids:
        leaked = []
        for sid, e in sorted(copy_ids.items()):
            if e.get("publish") is not False:
                continue
            if str(e.get("status") or "").strip().startswith("data_unavailable"):
                continue
            leaked.append(sid)
        if leaked:
            out.append(f"shipped {copy_path.name} carries {len(leaked)} "
                       f"publish:false entr(ies) that are not data_unavailable "
                       f"tombstones [{', '.join(leaked[:8])}]")
    return out


def _gate_detail(items: list[str], clean: str) -> str:
    if not items:
        return clean
    head = "; ".join(items[:GATE_MAX_ITEMS])
    more = (f" ...({len(items) - GATE_MAX_ITEMS} more)"
            if len(items) > GATE_MAX_ITEMS else "")
    return f"{len(items)} finding(s): {head}{more}"


# --------------------------------------------------------------------------
# Pre-publication validation gate (P01-P17)
# --------------------------------------------------------------------------

def validate_export(export_dir: Path, profile: str, scrub_hits: dict,
                    registry: dict | None = None) -> Report:
    """Run the P01-P17 pre-publication gate. Returns a populated Report."""
    report = Report()
    has_pipeline = profile not in ("data-only", "web")

    # P01 — README present
    readme = export_dir / "README.md"
    report.add("P01_README_EXISTS", "FAIL", readme.exists(),
               "README.md present" if readme.exists() else "README.md missing")

    # P02 — LICENSE present
    lic = export_dir / "LICENSE"
    report.add("P02_LICENSE_EXISTS", "FAIL", lic.exists(),
               "LICENSE present" if lic.exists() else "LICENSE missing")

    # P03 — CITATION.cff present and parseable as YAML-ish (cff-version line)
    cff = export_dir / "CITATION.cff"
    cff_ok = False
    cff_detail = "CITATION.cff missing"
    if cff.exists():
        text = cff.read_text(encoding="utf-8", errors="ignore")
        cff_ok = "cff-version:" in text and "title:" in text and "authors:" in text
        cff_detail = ("CITATION.cff parseable" if cff_ok
                      else "CITATION.cff missing required keys (cff-version/title/authors)")
    report.add("P03_CITATION_PARSEABLE", "FAIL", cff_ok, cff_detail)

    # P04 — MANIFEST.json present and valid JSON
    manifest_path = export_dir / "MANIFEST.json"
    manifest_ok = False
    manifest_detail = "MANIFEST.json missing"
    if manifest_path.exists():
        try:
            json.loads(manifest_path.read_text(encoding="utf-8"))
            manifest_ok = True
            manifest_detail = "MANIFEST.json valid"
        except json.JSONDecodeError as exc:
            manifest_detail = f"MANIFEST.json invalid JSON: {exc}"
    report.add("P04_MANIFEST_VALID", "FAIL", manifest_ok, manifest_detail)

    # P05 — data present (data/ for classic profiles; chopped/ + parquet/ for web)
    if profile == "web":
        has_data = ((export_dir / "chopped").exists()
                    and any((export_dir / "chopped").glob("*.csv"))
                    and (export_dir / "parquet").exists()
                    and any((export_dir / "parquet").glob("*.parquet")))
        report.add("P05_DATA_PRESENT", "FAIL", has_data,
                   "chopped/ CSVs + parquet/ files present" if has_data
                   else "web export missing chopped/ CSVs or parquet/ files")
        data_dir = export_dir / "data"
    else:
        data_dir = export_dir / "data"
        has_data = data_dir.exists() and any(data_dir.rglob("*.csv"))
        report.add("P05_DATA_PRESENT", "FAIL", has_data,
                   "data/ contains CSV files" if has_data else "data/ has no CSV files")

    # P06 — codebook present (web profile uses data_dictionary.csv, gated at P13)
    if profile != "web":
        codebook = data_dir / "codebook.csv"
        report.add("P06_CODEBOOK_PRESENT", "WARN", codebook.exists(),
                   "data/codebook.csv present" if codebook.exists()
                   else "data/codebook.csv missing — recommended for data releases")

    # P07 — runnable entry point (pipeline profiles only)
    if has_pipeline:
        entry = export_dir / "replicate.py"
        report.add("P07_ENTRY_POINT", "FAIL", entry.exists(),
                   "replicate.py present" if entry.exists()
                   else "replicate.py missing — no runnable entry point")
    else:
        report.add("P07_ENTRY_POINT", "WARN", True,
                   f"{profile} profile — no entry point required")

    # P08 — requirements.txt (pipeline profiles only)
    if has_pipeline:
        reqs = export_dir / "requirements.txt"
        report.add("P08_REQUIREMENTS", "FAIL", reqs.exists(),
                   "requirements.txt present" if reqs.exists()
                   else "requirements.txt missing")
    else:
        report.add("P08_REQUIREMENTS", "WARN", True,
                   f"{profile} profile — no requirements.txt required")

    # P09 — NO_SECRETS
    n_secrets = len(scrub_hits["secrets"])
    report.add("P09_NO_SECRETS", "FAIL", n_secrets == 0,
               "no secrets detected" if n_secrets == 0
               else f"{n_secrets} possible secret(s): "
                    + ", ".join(h["path"] for h in scrub_hits["secrets"][:5]))

    # P10 — NO_ABSOLUTE_PATHS (FAIL since v2.1 — leaked workspace paths
    # shipped to the public web while this was WARN-severity)
    n_paths = len(scrub_hits["abs_paths"])
    report.add("P10_NO_ABSOLUTE_PATHS", "FAIL", n_paths == 0,
               "no absolute machine paths" if n_paths == 0
               else f"{n_paths} file(s) with absolute paths: "
                    + ", ".join(h["path"] for h in scrub_hits["abs_paths"][:5]))

    # P11 — NO_INTERNAL_REFS (FAIL since v2.1). Reports WARN "not enforced"
    # when no organization deny-list is configured, so an unarmed gate is
    # visible rather than silently green (docs/GATE_DESIGN.md §6(c)).
    n_org = len(scrub_hits["org_refs"])
    if not ORG_REF_PATTERNS:
        report.add("P11_NO_INTERNAL_REFS", "WARN", False,
                   "NOT ENFORCED — no organization deny-list configured; set "
                   f"${ORG_SCRUB_ENV_VAR} or add {ORG_SCRUB_OVERLAY_FILENAME} "
                   "to the project root")
    else:
        report.add("P11_NO_INTERNAL_REFS", "FAIL", n_org == 0,
                   "no organization-internal references" if n_org == 0
                   else f"{n_org} file(s) with internal references: "
                        + ", ".join(h["path"] for h in scrub_hits["org_refs"][:5]))

    # P12 — NO_PYCACHE / no excluded or internal artifacts leaked into export.
    # v2.2: also flag stray compiled files (*.pyc outside __pycache__) and
    # internal Handoffs/ session docs — both leaked into real bundles.
    pycache = [str(p.relative_to(export_dir)).replace("\\", "/")
               for p in export_dir.rglob("*")
               if p.is_dir() and p.name in ("__pycache__", "Handoffs")]
    compiled = [str(p.relative_to(export_dir)).replace("\\", "/")
                for p in export_dir.rglob("*")
                if p.is_file() and p.suffix.lower() in EXCLUDE_FILE_SUFFIXES]
    internal_dirs = [str(p.relative_to(export_dir)).replace("\\", "/")
                     for p in export_dir.rglob("*")
                     if p.is_dir() and p.name in INTERNAL_DIR_NAMES]
    leaked = [str(p.relative_to(export_dir)).replace("\\", "/")
              for p in export_dir.rglob("*")
              if p.is_file() and p.name in EXCLUDE_FILE_NAMES]
    clean = not pycache and not compiled and not internal_dirs and not leaked
    report.add("P12_NO_BUILD_ARTIFACTS", "FAIL", clean,
               "no __pycache__/Handoffs/compiled/internal-staging artifacts in export"
               if clean
               else f"leaked artifacts: {(pycache + compiled + internal_dirs + leaked)[:5]}")

    # P13 — DICTIONARY_PRESENT (FAIL for web profile; the data dictionary is
    # mandatory for every public dataset per ANU_NAMING_STANDARD)
    if profile == "web":
        dictionary = export_dir / "data_dictionary.csv"
        report.add("P13_DICTIONARY_PRESENT", "FAIL", dictionary.exists(),
                   "data_dictionary.csv present" if dictionary.exists()
                   else "data_dictionary.csv missing from web export")

    # P14 — UNITS_DECLARED: every published series (and every subseries)
    # declares units; `mixed_*` unit strings are banned (per-subseries units
    # are required instead — UNITS_VALIDATION_STANDARD).
    if registry is not None:
        bad_units = []
        for sid, entry in registry.get("series", {}).items():
            if entry.get("publish") is False:
                continue
            units = entry.get("units")
            subs = entry.get("subseries") or {}
            sub_units = [s.get("units") for s in subs.values()
                         if isinstance(s, dict)]
            if not units and not (subs and all(sub_units)):
                bad_units.append(f"{sid}: no units declared")
            if isinstance(units, str) and units.lower().startswith("mixed"):
                bad_units.append(f"{sid}: banned mixed_* units "
                                 f"(declare per-subseries units)")
            for sub_id, s in subs.items():
                su = s.get("units") if isinstance(s, dict) else None
                if isinstance(su, str) and su.lower().startswith("mixed"):
                    bad_units.append(f"{sub_id}: banned mixed_* units")
        report.add("P14_UNITS_DECLARED", "FAIL", not bad_units,
                   "all published series declare clean units" if not bad_units
                   else f"{len(bad_units)} units violations: "
                        + "; ".join(bad_units[:5]))

    # P15 — NO_UNPUBLISHED_SERIES: the web export must not contain data files
    # for series triaged publish:false.
    if profile == "web" and registry is not None:
        unpublished = {sid for sid, e in registry.get("series", {}).items()
                       if e.get("publish") is False}
        leaked_series = []
        for sub in ("chopped", "parquet"):
            d = export_dir / sub
            if not d.exists():
                continue
            for f in d.iterdir():
                if f.stem.split("-")[0] in unpublished:
                    leaked_series.append(f"{sub}/{f.name}")
        report.add("P15_NO_UNPUBLISHED_SERIES", "FAIL", not leaked_series,
                   "no publish:false series in web export" if not leaked_series
                   else f"{len(leaked_series)} unpublished series files leaked: "
                        + ", ".join(leaked_series[:5]))

    # P16 — RIGHTS_CARRIED: licence/rights terms recorded anywhere on a series
    # (its entry, or a source/citation/study block it references) must survive
    # into the export, per series, in BOTH the manifest and the data dictionary.
    # A source that says `redistribution: no` / `not cleared` / `USER GATE` and
    # ships anyway is a `withhold` finding. FAIL on the public web profile,
    # WARN on the classic (internal-replication) profiles.
    if registry is not None:
        rights_items = _gate_rights_findings(export_dir, registry)
        report.add("P16_RIGHTS_CARRIED",
                   "FAIL" if profile == "web" else "WARN",
                   not rights_items,
                   _gate_detail(rights_items,
                                "every rights-bearing exported series carries "
                                "its terms into the manifest and dictionary"))

    # P17 — EXPORT_PARITY: (a) exported id set == registry publish:true set,
    # both directions; (b) every counts.* integer in the manifests / shipped
    # registry copy recomputed from the shipped files; (c) the shipped registry
    # copy carries no publish:false entry that is not a data_unavailable
    # tombstone.
    if registry is not None:
        parity_items = _gate_parity_findings(export_dir, registry)
        report.add("P17_EXPORT_PARITY", "FAIL", not parity_items,
                   _gate_detail(parity_items,
                                "export series set, declared counts and shipped "
                                "registry copy all match the source registry"))

    return report


def write_audit(export_dir: Path, registry: dict, version: str, profile: str,
                stats: dict, scrub_hits: dict, report: Report) -> Path:
    """Write PUBLISH_AUDIT.json with the full machine-readable audit."""
    audit = {
        "project": registry.get("project", "Project"),
        "publish_version": version,
        "profile": profile,
        "generated": datetime.now(timezone.utc).isoformat(),
        "section_file_counts": stats,
        "scrub": {
            "secrets": scrub_hits["secrets"],
            "absolute_paths": scrub_hits["abs_paths"],
            "internal_references": scrub_hits["org_refs"],
        },
        "validation": {
            "checks": report.checks,
            "failure_count": len(report.failures),
            "warning_count": len(report.warnings),
            "passed": len(report.failures) == 0,
        },
    }
    path = export_dir / "PUBLISH_AUDIT.json"
    path.write_text(json.dumps(audit, indent=2), encoding="utf-8")
    return path


# --------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------

def main() -> int:
    """CLI entry point. Returns a process exit code (0 = clean, 1 = failures)."""
    parser = argparse.ArgumentParser(
        description="Generate an Anu Publish GitHub-replication package")
    parser.add_argument("project_root", help="Path to the project root")
    parser.add_argument("--profile", choices=PROFILES, default="data+pipeline",
                        help="Packaging profile (default: data+pipeline)")
    parser.add_argument("--version", help="Publish package version (e.g. 1.0.0)")
    parser.add_argument("--json", action="store_true",
                        help="Write PUBLISH_AUDIT.json with the full audit")
    parser.add_argument("--layout", default=None,
                        help="JSON layout override {chopped_dir, extenbooks_dir, "
                             "replicator_dir, docs_dir} (paths relative to the "
                             "project root) for trees that do not match the "
                             "canonical replicator layout")
    parser.add_argument("--dry-run", action="store_true",
                        help="Resolve the layout and report would-copy counts "
                             "without writing anything (read-only)")
    args = parser.parse_args()

    project = Path(args.project_root).resolve()

    # Arm the P11 organization deny-list from the private overlay, if any.
    global ORG_REF_PATTERNS
    ORG_REF_PATTERNS = load_org_ref_patterns(project)
    if not ORG_REF_PATTERNS:
        print(f"  NOTE: no organization deny-list found "
              f"(${ORG_SCRUB_ENV_VAR} or {ORG_SCRUB_OVERLAY_FILENAME}); "
              f"P11_NO_INTERNAL_REFS will report WARN, not PASS.")

    registry_path = project / "Technical" / "series_registry.json"
    if not registry_path.exists():
        print(f"ERROR: registry not found at {registry_path}", file=sys.stderr)
        return 2

    try:
        with open(registry_path, encoding="utf-8") as f:
            registry = json.load(f)
    except json.JSONDecodeError as exc:
        print(f"ERROR: registry is not valid JSON: {exc}", file=sys.stderr)
        return 2

    cfg = registry.get("drive_config", {})
    version = args.version or cfg.get("publish_version") or cfg.get("drive_version", "1.0.0")

    layout = resolve_layout(project, registry, args.layout)

    if args.dry_run:
        return dry_run_report(project, registry, args.profile, layout)

    if args.profile == "web":
        export_dir, stats = assemble_web_export(project, registry, version, layout)
    else:
        export_dir, stats = assemble_export(project, registry, version,
                                            args.profile, layout)

    # Scrub the assembled tree before manifesting.
    print()
    print("-- Scrubbing --")
    scrub_hits = scrub_export(export_dir)
    print(f"  secrets: {len(scrub_hits['secrets'])}  "
          f"absolute paths: {len(scrub_hits['abs_paths'])}  "
          f"internal refs: {len(scrub_hits['org_refs'])}")

    manifest = write_manifest(export_dir, registry, version, args.profile)
    print(f"  MANIFEST: {manifest['file_count']} files, "
          f"{manifest['total_bytes'] / 1024 / 1024:.1f} MB")

    print()
    print("-- Pre-publication gate (P01-P17) --")
    report = validate_export(export_dir, args.profile, scrub_hits, registry)
    report.print_summary()

    if args.json:
        audit_path = write_audit(export_dir, registry, version, args.profile,
                                 stats, scrub_hits, report)
        print(f"  audit: {audit_path.name}")

    print(f"Done. Package at {export_dir}")
    return 0 if not report.failures else 1


if __name__ == "__main__":
    sys.exit(main())
