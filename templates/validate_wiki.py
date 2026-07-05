#!/usr/bin/env python3
"""Deterministic format validator for a slackwiki data repo.

This is the executable form of the "uniform format" defined in CLAUDE.md. It is
shipped into every data repo at `.claude/validate_wiki.py` (refreshed on every
run by the Action's init.py) and invoked by a PostToolUse hook so that any
Edit/Write which leaves a wiki page non-conformant is reported back to Claude to
fix in-loop. It never rewrites files — it only reports.

Modes
-----
  validate_wiki.py --check FILE [FILE ...]
        Validate the given files. Exit 1 if any violation. Used by the hook
        (the hook passes the single file the tool just touched). Only files
        under wiki/ are validated; anything else is ignored (exit 0).

  validate_wiki.py --report [--root DIR]
        Validate every page under wiki/. Print a grouped report. Exit 1 if any
        violation. Used in the verification phase.

  validate_wiki.py --links [--root DIR]
        Whole-wiki link-integrity pass: every [[wikilink]] resolves to a file
        and every [source](...#anchor) resolves to an anchor that exists.
        Exit 1 on any broken link.

No third-party dependencies (frontmatter is parsed by a minimal reader) so the
validator runs identically in CI, in the Action, and on a developer laptop.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


# --------------------------------------------------------------------------- #
# Schema constants — keep in sync with CLAUDE.md.
# --------------------------------------------------------------------------- #

# Recurring entity types that use the unified 5-section portrait layout.
# NOTE: tickets are intentionally NOT here — they use the lifecycle layout
# (see ADR 0008). teams is a latent type (no pages yet) but stays defined.
PORTRAIT_TYPES = {
    "person", "channel", "project", "topic",
    "service", "vendor", "campaign", "team",
}

# Portrait types carry a temporal trail (first_seen / last_seen / status).
TEMPORAL_TYPES = PORTRAIT_TYPES

# The five canonical portrait sections, matched by H2 heading prefix.
PORTRAIT_SECTIONS = [
    "Role and areas",
    "Collaborators",
    "Open action items",          # full heading: "Open action items (from [[todos]])"
    "Monthly chronicle",
    "Recent activity log",
]

# Tickets use this lighter, work-item-shaped layout.
TICKET_SECTIONS = ["Lifecycle", "See also"]

# Required frontmatter keys per type (presence + non-empty). Optional keys are
# not listed. Missing-but-required => violation.
REQUIRED_FIELDS = {
    "person":   ["type", "slack_handle", "status", "first_seen", "last_seen"],
    "channel":  ["type", "slack_name", "status", "first_seen", "last_seen"],
    "project":  ["type", "status", "first_seen", "last_seen"],
    "topic":    ["type", "status", "first_seen", "last_seen"],
    "service":  ["type", "status", "first_seen", "last_seen"],
    "vendor":   ["type", "category", "status", "first_seen", "last_seen"],
    "campaign": ["type", "status", "first_seen", "last_seen"],
    "team":     ["type", "focus", "status", "first_seen", "last_seen"],
    "ticket":   ["type", "ticket_id", "status"],
    "decision": ["type", "date", "status"],
    "incident": ["type", "date", "status", "severity"],
    "release":  ["type", "month"],
    "source":   ["type", "date"],
    "log":      ["type", "entity", "entity_type", "month"],
    "glossary":       ["type", "updated"],
    "infrastructure": ["type", "updated"],
    "faq":            ["type", "updated"],
    "todos":          ["type", "updated"],
    "index":          ["type", "updated"],
    "overview":       ["type", "updated"],
    "changelog":      ["type"],
}

# Single-file always-current views (no dormancy / temporal trail).
SINGLE_FILE_TYPES = {
    "glossary", "infrastructure", "faq", "todos",
    "index", "overview", "changelog",
}

# Directory (under wiki/) -> expected frontmatter type.
DIR_TYPE = {
    "people": "person", "channels": "channel", "projects": "project",
    "topics": "topic", "services": "service", "vendors": "vendor",
    "campaigns": "campaign", "teams": "team", "tickets": "ticket",
    "decisions": "decision", "incidents": "incident", "releases": "release",
    "sources": "source", "logs": "log", "lint": None,   # lint reports: loose
}

# Automated authors that must never be wikilinked as people.
KNOWN_BOTS = {"jira", "slackbot", "xcode-cloud", "github", "prow"}

ISO_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
ISO_MONTH = re.compile(r"^\d{4}-\d{2}$")

# Wikilink: [[target]] or [[target|alias]]. Capture target (before pipe).
WIKILINK = re.compile(r"\[\[([^\]|]+)(?:\|[^\]]*)?\]\]")

# Anchor emitted in a source digest.
ANCHOR = re.compile(r'<a id="(msg-[^"]+)">')
# Canonical anchor id: msg-HHMM-<channel-slug>[-N]
CANON_ANCHOR = re.compile(r"^msg-\d{4}-[a-z0-9-]+?(?:-\d+)?$")

# A [source](...) citation.
SOURCE_CITE = re.compile(r"\[source\]\(([^)]+)\)")
# Canonical citation target: (../)*sources/YYYY-MM-DD-slack[-x].md#msg-...
# Top-level pages (faq.md, glossary.md, …) correctly use `sources/…` with no `../`;
# nested pages use `../` … `../../../`. Link resolution is checked in --links.
CANON_CITE = re.compile(
    r"^(?:\.\./)*sources/(\d{4}-\d{2}-\d{2}-slack(?:-[a-z])?)\.md#(msg-\d{4}-[a-z0-9-]+?(?:-\d+)?)$"
)
# A wikilink-style citation *with an anchor* is the violation (Obsidian can't
# anchor-link a wikilink). A bare `[[sources/X]]` "see this digest" link is fine.
SOURCE_WIKILINK = re.compile(r"\[\[sources/[^\]]*#[^\]]+\]\]")

KEBAB = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


# --------------------------------------------------------------------------- #
# Minimal frontmatter reader (no yaml dependency).
# --------------------------------------------------------------------------- #

def split_frontmatter(text: str):
    """Return (frontmatter_dict_or_None, body). Missing fm -> (None, text)."""
    if not text.startswith("---"):
        return None, text
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", text, re.DOTALL)
    if not m:
        return None, text
    raw, body = m.group(1), m.group(2)
    fm = {}
    for line in raw.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        km = re.match(r"^([A-Za-z0-9_]+):\s*(.*)$", line)
        if not km:
            continue
        key, val = km.group(1), km.group(2).strip()
        fm[key] = val
    return fm, body


def fm_present_nonempty(fm: dict, key: str) -> bool:
    if key not in fm:
        return False
    v = fm[key].strip()
    if v == "" or v == '""' or v == "''":
        return False
    if v in ("[]", "{}"):
        return False
    return True


# --------------------------------------------------------------------------- #
# Per-file checks.
# --------------------------------------------------------------------------- #

class Ctx:
    def __init__(self, root: Path):
        self.root = root
        self.wiki = root / "wiki"
        self.channel_slugs = set()
        cdir = self.wiki / "channels"
        if cdir.is_dir():
            self.channel_slugs = {p.stem for p in cdir.glob("*.md")}
        # basename -> set(relative wikilink targets) for Obsidian-style bare-link resolution
        self.basenames = {}
        if self.wiki.is_dir():
            for p in self.wiki.rglob("*.md"):
                self.basenames.setdefault(p.stem, set()).add(
                    str(p.relative_to(self.wiki).with_suffix(""))
                )


def rel(path: Path, ctx: Ctx) -> str:
    try:
        return str(path.relative_to(ctx.root))
    except ValueError:
        return str(path)


def infer_type(path: Path, fm: dict | None, ctx: Ctx):
    """Best-effort (dir, expected_type)."""
    try:
        parts = path.relative_to(ctx.wiki).parts
    except ValueError:
        return None, None
    top = parts[0] if parts else None
    if top == "logs":
        return "logs", "log"
    if top in DIR_TYPE:
        return top, DIR_TYPE[top]
    # top-level single files: glossary.md, overview.md, etc.
    stem = path.stem
    if stem in SINGLE_FILE_TYPES:
        return None, ("changelog" if stem == "log" else stem)
    if stem == "log":
        return None, "changelog"
    if fm and "type" in fm:
        return None, fm["type"]
    return None, None


def check_frontmatter(path, fm, body, ctx, ptype):
    out = []
    if fm is None:
        out.append("missing YAML frontmatter")
        return out
    req = REQUIRED_FIELDS.get(ptype)
    if req:
        for key in req:
            if not fm_present_nonempty(fm, key):
                out.append(f"frontmatter missing/empty required field `{key}` (type {ptype})")
    # type must match directory expectation
    if "type" in fm and ptype and fm["type"] != ptype and ptype != "log":
        out.append(f"frontmatter type `{fm['type']}` != expected `{ptype}` for its location")
    # ISO date sanity
    for k in ("first_seen", "last_seen", "date", "updated"):
        if k in fm and fm[k] and not ISO_DATE.match(fm[k]):
            out.append(f"frontmatter `{k}: {fm[k]}` is not ISO YYYY-MM-DD")
    if "month" in fm and fm["month"] and not ISO_MONTH.match(fm["month"]):
        out.append(f"frontmatter `month: {fm['month']}` is not ISO YYYY-MM")
    return out


def check_sections(path, body, ptype):
    out = []
    headings = re.findall(r"^##\s+(.+?)\s*$", body, re.MULTILINE)
    hset = headings
    if ptype in PORTRAIT_TYPES:
        for sec in PORTRAIT_SECTIONS:
            if not any(h.startswith(sec) for h in hset):
                out.append(f"portrait missing canonical section `## {sec}`")
        for bad in ("Mentions", "Key people", "People", "Stakeholders"):
            if any(h == bad for h in hset):
                out.append(f"portrait uses abolished section `## {bad}` (use `## Collaborators`)")
    elif ptype == "ticket":
        for sec in TICKET_SECTIONS:
            if not any(h.startswith(sec) for h in hset):
                out.append(f"ticket missing section `## {sec}`")
    return out


def check_wikilinks(path, text, ctx):
    out = []
    for target in WIKILINK.findall(text):
        t = target.strip()
        if not t or t.startswith("http"):
            continue
        segs = t.split("/")
        # tickets: uppercase IDs allowed in the id segment
        if segs[0] == "tickets" and len(segs) == 2:
            continue
        # bot-as-person
        if segs[0] == "people" and len(segs) == 2 and segs[1].lower() in KNOWN_BOTS:
            out.append(f"non-person bot wikilinked as person: `[[{t}]]` (use plain text)")
            continue
        for seg in segs:
            if not KEBAB.match(seg):
                out.append(f"wikilink target not lowercase-kebab: `[[{t}]]`")
                break
    return out


def check_citations(path, text):
    out = []
    if SOURCE_WIKILINK.search(text):
        out.append("uses `[[sources/...]]` wikilink-style citation (use `[source](../sources/...#msg-...)`)")
    for tgt in SOURCE_CITE.findall(text):
        tgt = tgt.strip()
        if tgt.startswith("http"):
            out.append(f"`[source]` points to a raw URL, not a sources/ digest: {tgt}")
            continue
        if "#" not in tgt:
            out.append(f"`[source]` citation has no #msg anchor: {tgt}")
            continue
        if "/sources/" not in tgt and not tgt.startswith("sources/") and "sources/" not in tgt:
            out.append(f"`[source]` citation path is not under sources/: {tgt}")
            continue
        if not CANON_CITE.match(tgt):
            # distinguish bare-anchor (no channel slug) from other malformations
            frag = tgt.split("#", 1)[1] if "#" in tgt else ""
            if re.match(r"^msg-\d{4}$", frag):
                out.append(f"citation anchor is bare `#{frag}` (needs `-<channel-slug>`): {tgt}")
            else:
                out.append(f"citation not in canonical form `../sources/YYYY-MM-DD-slack.md#msg-HHMM-<slug>`: {tgt}")
    return out


def check_anchors(path, text, ctx):
    """Only source digests carry anchors."""
    out = []
    for aid in ANCHOR.findall(text):
        if not CANON_ANCHOR.match(aid):
            out.append(f'anchor id `{aid}` not canonical `msg-HHMM-<channel-slug>[-N]`')
    return out


def check_filename(path, ctx):
    out = []
    try:
        parts = path.relative_to(ctx.wiki).parts
    except ValueError:
        return out
    stem = path.stem
    if parts and parts[0] == "tickets":
        return out  # uppercase ticket IDs allowed
    if parts and parts[0] == "sources":
        # allow YYYY-MM-DD-slack[-x]
        if not re.match(r"^\d{4}-\d{2}-\d{2}-slack(-[a-z])?$", stem):
            out.append(f"source filename not `YYYY-MM-DD-slack[-x]`: {stem}")
        return out
    if not KEBAB.match(stem):
        out.append(f"filename not lowercase-kebab: {stem}.md")
    return out


def validate_file(path: Path, ctx: Ctx):
    """Return list of violation strings for one wiki file."""
    try:
        rp = path.relative_to(ctx.wiki)
    except ValueError:
        return []  # not a wiki file
    if path.suffix != ".md":
        return []
    text = path.read_text(encoding="utf-8")
    fm, body = split_frontmatter(text)
    _dir, ptype = infer_type(path, fm, ctx)

    out = []
    out += check_filename(path, ctx)
    # lint reports and the append-only source digests get lighter treatment
    is_source = _dir == "sources"
    if _dir == "lint":
        out += check_wikilinks(path, text, ctx)
        return [f"{rel(path, ctx)}: {m}" for m in out]

    out += check_frontmatter(path, fm, body, ctx, ptype)
    out += check_wikilinks(path, text, ctx)
    out += check_citations(path, text)
    if is_source:
        out += check_anchors(path, text, ctx)
    else:
        out += check_sections(path, body, ptype)
    return [f"{rel(path, ctx)}: {m}" for m in out]


# --------------------------------------------------------------------------- #
# Link-integrity (whole-wiki).
# --------------------------------------------------------------------------- #

def resolve_wikilink(target: str, ctx: Ctx) -> bool:
    t = target.strip()
    if not t or t.startswith("http"):
        return True
    if (ctx.wiki / (t + ".md")).exists():
        return True
    # Obsidian resolves a bare `[[name]]` by unique basename anywhere in the vault.
    if "/" not in t and t in ctx.basenames:
        return True
    return False


def check_links(ctx: Ctx):
    broken = []
    # cache anchors per source file
    anchors = {}
    for sp in (ctx.wiki / "sources").glob("*.md"):
        anchors[sp.name] = set(ANCHOR.findall(sp.read_text(encoding="utf-8")))
    for path in ctx.wiki.rglob("*.md"):
        text = path.read_text(encoding="utf-8")
        for target in WIKILINK.findall(text):
            tt = target.split("/")
            # sources/ links and tickets/ auto-links are allowed to be broken:
            # ingest auto-links every ticket ID even below the page-creation
            # threshold (see CLAUDE.md entity-detection); Obsidian shows those as
            # orphan signals by design.
            if tt and tt[0] in ("sources", "tickets"):
                continue
            if not resolve_wikilink(target, ctx):
                broken.append(f"{rel(path, ctx)}: broken wikilink `[[{target}]]`")
        for tgt in SOURCE_CITE.findall(text):
            m = CANON_CITE.match(tgt.strip())
            if not m:
                continue  # form problems are reported by --report
            fname, anchor = m.group(1) + ".md", m.group(2)
            if fname not in anchors:
                broken.append(f"{rel(path, ctx)}: citation to missing digest {fname}")
            elif anchor not in anchors[fname]:
                broken.append(f"{rel(path, ctx)}: citation anchor #{anchor} not found in {fname}")
    return broken


# --------------------------------------------------------------------------- #
# CLI.
# --------------------------------------------------------------------------- #

def find_root(start: Path) -> Path:
    p = start.resolve()
    for cand in [p] + list(p.parents):
        if (cand / "wiki").is_dir() and (cand / "CLAUDE.md").exists():
            return cand
    return Path.cwd()


def main() -> int:
    ap = argparse.ArgumentParser(description="Validate slackwiki uniform format.")
    ap.add_argument("--check", nargs="*", metavar="FILE", help="validate specific files (hook mode)")
    ap.add_argument("--report", action="store_true", help="validate the whole wiki")
    ap.add_argument("--links", action="store_true", help="whole-wiki link integrity")
    ap.add_argument("--root", default=None, help="repo root (defaults to auto-detect)")
    args = ap.parse_args()

    root = Path(args.root).resolve() if args.root else find_root(Path.cwd())
    ctx = Ctx(root)

    violations = []

    if args.check is not None:
        for f in args.check:
            fp = Path(f).resolve()
            if not fp.exists():
                continue
            violations += validate_file(fp, ctx)
    elif args.links:
        violations = check_links(ctx)
    elif args.report:
        for fp in sorted(ctx.wiki.rglob("*.md")):
            violations += validate_file(fp, ctx)
    else:
        ap.print_help()
        return 2

    if violations:
        print(f"FORMAT VIOLATIONS ({len(violations)}):", file=sys.stderr)
        for v in violations:
            print(f"  - {v}", file=sys.stderr)
        return 1
    print("format OK", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
