#!/usr/bin/env python3
"""anu-publish scrub_dprs — produce publication-safe copies of per-series DPRs.

A DPR (Data Provenance Record) is the Anu Framework's *internal / agent-context*
artifact. Raw DPRs carry exactly the classes of internal reference that must
never reach a public surface: relative workspace paths, internal process
jargon, authoring agent ids, pipeline-stage markers and HTML comments.

The canonical remediation is to ship the **Anu Explainer** as the only
web-facing per-series artifact and exclude raw DPRs. Where a scrubbed DPR *is*
wanted (transparency bundles, the `full` profile, the `web` profile's
`docs/series/`), this script emits a scrubbed copy that:

  * strips HTML comments,
  * replaces relative workspace paths with plain-English source names, via a
    substitution map (`--subs-map`) over a generic fallback,
  * replaces authoring agent ids with a neutral label,
  * neutralises internal process jargon and pipeline-stage markers,

while keeping the methodology substance verbatim. It is **idempotent**: running
it on an already-scrubbed file is a no-op (the trigger tokens are gone, so a
second pass changes nothing).

Single source of truth for what counts as internal
--------------------------------------------------
The workspace-path roots, the jargon token list and the agent-id shape are
imported from the sibling `audit.py`, which is the one file in this repository
allowed to name them. This script therefore removes exactly what the audit
flags: run `audit.py --project <out-dir>` afterwards to confirm a clean scrub.
If `audit.py` is unavailable the script still runs, with an empty jargon list
and the generic path fallback only, and says so.

Usage:
  python scrub_dprs.py --docs-dir <dir> --out-dir <dir> [--subs-map map.json]
  python scrub_dprs.py --docs-dir <dir> --out-dir <dir> --glob '*_DPR.md'

Part of the Anu Framework — see anu-publish/SKILL.md.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
from pathlib import Path


# ---------------------------------------------------------------------------
# Detector definitions, imported from the audit gate so the two never drift.
# ---------------------------------------------------------------------------

def _load_audit_module():
    path = Path(__file__).resolve().parent / "audit.py"
    if not path.is_file():
        return None
    try:
        spec = importlib.util.spec_from_file_location("anu_publish_audit", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    except Exception:                     # noqa: BLE001 — degrade, never crash
        return None


_AUDIT = _load_audit_module()

if _AUDIT is not None:
    PATH_ROOTS = tuple(_AUDIT.PATH_ROOTS_FAIL) + tuple(_AUDIT.PATH_ROOTS_WARN)
    JARGON_TOKENS = list(_AUDIT.DEFAULT_JARGON_TOKENS)
    AGENT_ID_RE = _AUDIT.AGENT_ID_RE
else:                                     # pragma: no cover — audit.py absent
    PATH_ROOTS = ()
    JARGON_TOKENS = []
    AGENT_ID_RE = re.compile(r"(?!x)x")   # matches nothing

AGENT_ID_REPL = "the Anu Framework pipeline"
JARGON_REPL_DEFAULT = "the source-reading protocol"
GENERIC_PATH_REPL = "internal source record"

# Specific internal artifacts -> plain-English source names. Written as
# (root, subpath-regex, replacement) triples rather than literal path strings so
# the shipped file never spells a workspace path itself; more specific rules run
# before the generic fallback.
SPECIFIC_SUBS_SPEC: list[tuple[str, str, str]] = [
    ("Technical", r"research/[\w.\-]+", "research dossier"),
    ("Technical", r"docs/chapters/[\w.\-/]+", "adequacy report"),
    ("Technical", r"docs/series/[\w.\-]+_EPR\.md", "extension provenance record"),
    ("Technical", r"docs/series/[\w.\-]+", "provenance record"),
    ("Technical", r"docs/figures/[\w.\-]+", "figure provenance record"),
    ("Technical", r"series_registry\.json", "series registry"),
    ("Technical", r"[\w.\-]+_METADATA\.json", "subsource registry"),
    ("Inputs", r"[\w.\-/]+", "source input"),
]


def _compile_specific(spec: list[tuple[str, str, str]]
                      ) -> list[tuple[re.Pattern, str]]:
    out = []
    for root, sub, repl in spec:
        out.append((re.compile(r"`?(?<![\w./\\-])" + re.escape(root) + "/"
                               + sub + "`?"), repl))
    return out


DEFAULT_SUBS = _compile_specific(SPECIFIC_SUBS_SPEC)

# Generic fallback for any remaining relative workspace path token. Uses the
# audit gate's own detector so the two agree on what a path-like token is.
if PATH_ROOTS and _AUDIT is not None:
    _core = _AUDIT.path_leak_regex(PATH_ROOTS).pattern
    GENERIC_PATH_RE: re.Pattern | None = re.compile("`?" + _core + "`?")
else:                                     # pragma: no cover
    GENERIC_PATH_RE = None

# HTML comments (possibly multi-line).
HTML_COMMENT_RE = re.compile(r"<!--.*?-->", re.DOTALL)

# Dedicated pipeline-stage header lines are dropped whole.
PHASE_LINE_RE = re.compile(r"^\s*\*\*(?:Phase|Pipeline stage)\*\*:.*$", re.MULTILINE)
PHASE_PHRASE_SUBS: list[tuple[re.Pattern, str]] = [
    (re.compile(r"\bPhase \d+\s+adequacy review\b"), "the adequacy review"),
    (re.compile(r"\bPhase \d+\s+adequacy\b"), "the adequacy step"),
    (re.compile(r"\s*\((?:Ingestion|Research|Adequacy|Extension|Replication)\)"), ""),
    (re.compile(r"\bPipeline stage\b"), "Processing step"),
    (re.compile(r"\*\*Phase\*\*:\s*\d+"), "**Step**"),
]


def load_user_subs(path: str | None) -> list[tuple[re.Pattern, str]]:
    if not path:
        return []
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return [(re.compile(k), v) for k, v in data.items()]


def jargon_patterns(tokens: list[str]) -> list[re.Pattern]:
    return [re.compile(r"\b" + re.escape(t) + r"[\w]*") for t in tokens if t]


def scrub_text(text: str, user_subs: list[tuple[re.Pattern, str]],
               tokens: list[str] | None = None,
               jargon_repl: str = JARGON_REPL_DEFAULT) -> str:
    """Apply all scrub transforms. Idempotent."""
    tokens = JARGON_TOKENS if tokens is None else tokens
    # 1. HTML comments.
    text = HTML_COMMENT_RE.sub("", text)
    # 2. User substitutions (win over defaults).
    for pat, repl in user_subs:
        text = pat.sub(repl, text)
    # 3. Specific default path substitutions.
    for pat, repl in DEFAULT_SUBS:
        text = pat.sub(repl, text)
    # 4. Generic remaining workspace paths.
    if GENERIC_PATH_RE is not None:
        text = GENERIC_PATH_RE.sub(GENERIC_PATH_REPL, text)
    # 5. Internal process jargon.
    for pat in jargon_patterns(tokens):
        text = pat.sub(jargon_repl, text)
    # 6. Authoring agent ids.
    text = AGENT_ID_RE.sub(AGENT_ID_REPL, text)
    # 7. Pipeline-stage jargon: drop dedicated header lines, then neutralise
    #    the remaining phrases.
    text = PHASE_LINE_RE.sub("", text)
    for pat, repl in PHASE_PHRASE_SUBS:
        text = pat.sub(repl, text)
    # Collapse the blank line a dropped header may leave in the header block
    # (idempotent — only collapses runs of 3+ newlines to 2).
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text


def scrub_dir(docs_dir: Path, out_dir: Path, glob: str,
              user_subs: list[tuple[re.Pattern, str]],
              tokens: list[str] | None = None,
              jargon_repl: str = JARGON_REPL_DEFAULT) -> list[tuple[str, bool]]:
    """Scrub every matching file; write to out_dir. Returns [(name, changed)]."""
    out_dir.mkdir(parents=True, exist_ok=True)
    results = []
    for src in sorted(docs_dir.glob(glob)):
        if not src.is_file():
            continue
        original = src.read_text(encoding="utf-8", errors="ignore")
        scrubbed = scrub_text(original, user_subs, tokens, jargon_repl)
        (out_dir / src.name).write_text(scrubbed, encoding="utf-8")
        results.append((src.name, scrubbed != original))
    return results


def main() -> int:
    p = argparse.ArgumentParser(description="Scrub per-series DPRs for publication")
    p.add_argument("--docs-dir", required=True, help="Directory of raw *_DPR.md files")
    p.add_argument("--out-dir", required=True, help="Directory for scrubbed copies")
    p.add_argument("--glob", default="*_DPR.md", help="Glob for files to scrub")
    p.add_argument("--subs-map", default=None,
                   help="JSON object {regex: replacement} — path -> plain-English names")
    p.add_argument("--jargon-replacement", default=JARGON_REPL_DEFAULT,
                   help="Text substituted for an internal process-jargon token")
    args = p.parse_args()

    docs_dir = Path(args.docs_dir).resolve()
    out_dir = Path(args.out_dir).resolve()
    if not docs_dir.is_dir():
        print(f"ERROR: docs-dir not found: {docs_dir}", file=sys.stderr)
        return 2
    if _AUDIT is None:
        print("[scrub_dprs] WARNING: audit.py not importable — jargon and "
              "workspace-path detectors are unarmed; the scrub is partial.",
              file=sys.stderr)
    user_subs = load_user_subs(args.subs_map)
    results = scrub_dir(docs_dir, out_dir, args.glob, user_subs,
                        JARGON_TOKENS, args.jargon_replacement)
    changed = sum(1 for _, c in results if c)
    print(f"[scrub_dprs] scrubbed {len(results)} file(s) "
          f"({changed} modified, {len(results) - changed} already clean) -> {out_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
