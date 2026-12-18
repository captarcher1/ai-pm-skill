#!/usr/bin/env python3
"""
spec_to_jira_csv.py — convert an ai-pm spec-by-example artifact into a
Jira-bulk-import CSV.

Input:  a markdown file following the §9 "Behaviour specifications" structure
        of assets/template-spec-by-example.md — one or more blocks shaped like:

            ### B1 — <behaviour, one line>
            Business need: <text>

            **Golden examples**
            | # | Input | Context available | Acceptable output / rubric | Rationale | SME validated? |
            |---|---|---|---|---|---|
            ...

            **Edge cases**
            | # | Input | Expected handling |
            |---|---|---|
            ...

            **Failure cases (must refuse or escalate)**
            | # | Input | Expected behaviour | What the user sees |
            |---|---|---|---|
            ...

            **Measurement**
            | Metric | Dataset | Threshold | Set by | Cadence | On breach |
            |---|---|---|---|---|---|
            ...

Output: a CSV with one row per behaviour (= one Jira story). Golden, edge and
        failure examples are assembled into that row's Acceptance Criteria
        field, each labelled by type, joined with " // " (same separator
        convention the pm-automation skill uses for its own CSV export, for
        consistency across the two skills).

Why this exists instead of reusing pm-automation's CSV export: pm-automation
exports generic "As a / I want / so that" stories decomposed from a PRD's
epics. This script is specific to AI behaviour specs — it is structured
around golden/edge/failure examples rather than epics, and it preserves the
SME-validation status and measurement plan, which a generic story format has
no field for. Use pm-automation for ordinary feature backlogs; use this only
when the input is a spec-by-example artifact this skill produced.

Usage:
    python3 spec_to_jira_csv.py path/to/spec.md -o path/to/output.csv
    python3 spec_to_jira_csv.py path/to/spec.md            # writes spec.csv next to it
    python3 spec_to_jira_csv.py path/to/spec.md --strict   # exit 1 if any warning fires

No third-party dependencies — standard library only (re, csv, argparse).
"""

import argparse
import csv
import re
import sys
from pathlib import Path

BEHAVIOUR_HEADER_RE = re.compile(r"^###\s+(B\d+)\s*[—-]\s*(.+?)\s*$", re.MULTILINE)
TOP_SECTION_RE = re.compile(r"^##\s+(?!#)", re.MULTILINE)
BUSINESS_NEED_RE = re.compile(r"Business need:\s*(.+)", re.IGNORECASE)
SUBSECTION_RE = re.compile(r"^\*\*(.+?)\*\*\s*$", re.MULTILINE)
DOC_TITLE_RE = re.compile(r"^#\s+.*?[—-]\s*(.+?)\s*$", re.MULTILINE)

SUBSECTION_ALIASES = {
    "golden examples": "golden",
    "edge cases": "edge",
    "failure cases (must refuse or escalate)": "failure",
    "measurement": "measurement",
}


def slugify(text):
    text = re.sub(r"[^a-zA-Z0-9]+", "-", text.strip()).strip("-").upper()
    return text[:24] if text else "SPEC"


def parse_markdown_table(block):
    """Parse a single markdown pipe table into a list of row dicts.
    Returns [] if no table is found."""
    lines = [l.strip() for l in block.splitlines() if l.strip().startswith("|")]
    if len(lines) < 2:
        return []
    header = [c.strip() for c in lines[0].strip("|").split("|")]
    rows = []
    for line in lines[2:]:  # skip header + separator row
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) < len(header):
            cells += [""] * (len(header) - len(cells))
        rows.append(dict(zip([h.lower() for h in header], cells)))
    return rows


def split_behaviour_blocks(text):
    """Return list of (behaviour_id, title, block_text)."""
    matches = list(BEHAVIOUR_HEADER_RE.finditer(text))
    blocks = []
    for i, m in enumerate(matches):
        start = m.end()
        # block ends at the next behaviour header, or the next top-level
        # "## " section, whichever comes first
        end_candidates = []
        if i + 1 < len(matches):
            end_candidates.append(matches[i + 1].start())
        next_top = TOP_SECTION_RE.search(text, start)
        if next_top:
            end_candidates.append(next_top.start())
        end = min(end_candidates) if end_candidates else len(text)
        blocks.append((m.group(1), m.group(2).strip(), text[start:end]))
    return blocks


def parse_subsections(block_text):
    """Split a behaviour block into {golden, edge, failure, measurement} raw text chunks."""
    matches = list(SUBSECTION_RE.finditer(block_text))
    out = {}
    for i, m in enumerate(matches):
        key = SUBSECTION_ALIASES.get(m.group(1).strip().lower())
        if not key:
            continue
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(block_text)
        out[key] = block_text[start:end]
    return out


def build_criteria(golden_rows, edge_rows, failure_rows):
    criteria = []
    for r in golden_rows:
        criteria.append(
            "[GOLDEN] Given {inp} (context: {ctx}) THEN the system should: {out} "
            "— rationale: {rat}".format(
                inp=r.get("input", "").strip() or "(unspecified input)",
                ctx=r.get("context available", "").strip() or "(unspecified)",
                out=r.get("acceptable output / rubric", "").strip() or "(unspecified)",
                rat=r.get("rationale", "").strip() or "(none given)",
            )
        )
    for r in edge_rows:
        criteria.append(
            "[EDGE] Given {inp} (edge case) THEN {handling}".format(
                inp=r.get("input", "").strip() or "(unspecified input)",
                handling=r.get("expected handling", "").strip() or "(unspecified)",
            )
        )
    for r in failure_rows:
        criteria.append(
            "[FAILURE] Given {inp} THEN the system must refuse/escalate: {behav}. "
            "User sees: {sees}".format(
                inp=r.get("input", "").strip() or "(unspecified input)",
                behav=r.get("expected behaviour", "").strip() or "(unspecified)",
                sees=r.get("what the user sees", "").strip() or "(unspecified)",
            )
        )
    return " // ".join(criteria)


def summarize_measurement(rows):
    parts = []
    for r in rows:
        parts.append(
            "{metric} (dataset: {ds}, threshold: {th}, cadence: {cad}, on breach: {ob})".format(
                metric=r.get("metric", "").strip() or "unnamed metric",
                ds=r.get("dataset", "").strip() or "unspecified",
                th=r.get("threshold", "").strip() or "unspecified",
                cad=r.get("cadence", "").strip() or "unspecified",
                ob=r.get("on breach", "").strip() or "unspecified",
            )
        )
    return " | ".join(parts)


def sme_status(golden_rows):
    if not golden_rows:
        return "N/A — no golden examples"
    flags = [r.get("sme validated?", "").strip().lower() for r in golden_rows]
    if all(f in ("y", "yes") for f in flags):
        return "All golden examples SME-validated"
    unvalidated = sum(1 for f in flags if f not in ("y", "yes"))
    return f"NOT FULLY VALIDATED — {unvalidated}/{len(flags)} golden example(s) missing SME sign-off"


def convert(md_text, story_prefix):
    behaviours = split_behaviour_blocks(md_text)
    rows = []
    warnings = []

    if not behaviours:
        warnings.append(
            "No behaviour blocks found (expected headers like '### B1 — <title>'). "
            "Is this file built on assets/template-spec-by-example.md §9?"
        )
        return rows, warnings

    for behaviour_id, title, block_text in behaviours:
        need_match = BUSINESS_NEED_RE.search(block_text)
        business_need = need_match.group(1).strip() if need_match else ""
        if not business_need:
            warnings.append(f"{behaviour_id} ({title}): no 'Business need:' line found.")

        sub = parse_subsections(block_text)
        golden_rows = parse_markdown_table(sub.get("golden", ""))
        edge_rows = parse_markdown_table(sub.get("edge", ""))
        failure_rows = parse_markdown_table(sub.get("failure", ""))
        measurement_rows = parse_markdown_table(sub.get("measurement", ""))

        if not golden_rows:
            warnings.append(f"{behaviour_id} ({title}): no golden examples found.")
        if not failure_rows:
            warnings.append(
                f"{behaviour_id} ({title}): no failure cases found — per "
                f"references/evals.md §3, a behaviour without failure cases "
                f"usually means it isn't understood well enough to build yet."
            )
        if not measurement_rows:
            warnings.append(f"{behaviour_id} ({title}): no measurement plan found.")

        sme = sme_status(golden_rows)
        if sme.startswith("NOT FULLY"):
            warnings.append(f"{behaviour_id} ({title}): {sme}.")

        rows.append(
            {
                "Story Key": f"{story_prefix}-{behaviour_id}",
                "Epic Link": "",
                "Type": "Story",
                "Title": title,
                "Business Need": business_need,
                "Acceptance Criteria": build_criteria(golden_rows, edge_rows, failure_rows),
                "Golden / Edge / Failure Count": f"{len(golden_rows)} / {len(edge_rows)} / {len(failure_rows)}",
                "Measurement": summarize_measurement(measurement_rows),
                "SME Validation Status": sme,
            }
        )

    return rows, warnings


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("input", type=Path, help="Path to the spec-by-example markdown file")
    parser.add_argument("-o", "--output", type=Path, default=None, help="Output CSV path (default: <input>.csv)")
    parser.add_argument(
        "--strict", action="store_true", help="Exit with status 1 if any warning is raised (useful in CI)"
    )
    args = parser.parse_args()

    if not args.input.exists():
        print(f"error: input file not found: {args.input}", file=sys.stderr)
        sys.exit(2)

    text = args.input.read_text(encoding="utf-8")

    title_match = DOC_TITLE_RE.search(text)
    story_prefix = slugify(title_match.group(1)) if title_match else "SPEC"

    rows, warnings = convert(text, story_prefix)

    output_path = args.output or args.input.with_suffix(".csv")
    fieldnames = [
        "Story Key",
        "Epic Link",
        "Type",
        "Title",
        "Business Need",
        "Acceptance Criteria",
        "Golden / Edge / Failure Count",
        "Measurement",
        "SME Validation Status",
    ]
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Wrote {len(rows)} stor{'y' if len(rows) == 1 else 'ies'} to {output_path}", file=sys.stderr)
    if warnings:
        print(f"\n{len(warnings)} warning(s) — these rows still exported, but review before Jira import:", file=sys.stderr)
        for w in warnings:
            print(f"  - {w}", file=sys.stderr)
    else:
        print("No warnings.", file=sys.stderr)

    if args.strict and warnings:
        sys.exit(1)


if __name__ == "__main__":
    main()
