# LLM Wiki

A pattern for building personal knowledge bases using LLMs.

This is an idea file, it is designed to be copy pasted to your own LLM Agent (e.g. OpenAI Codex, Claude Code, OpenCode / Pi, or etc.). Its goal is to communicate the high level idea, but your agent will build out the specifics in collaboration with you.

## The core idea

Most people's experience with LLMs and documents looks like RAG: you upload a collection of files, the LLM retrieves relevant chunks at query time, and generates an answer. This works, but the LLM is rediscovering knowledge from scratch on every question. There's no accumulation. Ask a subtle question that requires synthesizing five documents, and the LLM has to find and piece together the relevant fragments every time. Nothing is built up. NotebookLM, ChatGPT file uploads, and most RAG systems work this way.

The idea here is different. Instead of just retrieving from raw documents at query time, the LLM **incrementally builds and maintains a persistent wiki** — a structured, interlinked collection of markdown files that sits between you and the raw sources. When you add a new source, the LLM doesn't just index it for later retrieval. It reads it, extracts the key information, and integrates it into the existing wiki — updating entity pages, revising topic summaries, noting where new data contradicts old claims, strengthening or challenging the evolving synthesis. The knowledge is compiled once and then *kept current*, not re-derived on every query.

This is the key difference: **the wiki is a persistent, compounding artifact.** The cross-references are already there. The contradictions have already been flagged. The synthesis already reflects everything you've read. The wiki keeps getting richer with every source you add and every question you ask.

You never (or rarely) write the wiki yourself — the LLM writes and maintains all of it. You're in charge of sourcing, exploration, and asking the right questions. The LLM does all the grunt work — the summarizing, cross-referencing, filing, and bookkeeping that makes a knowledge base actually useful over time. In practice, I have the LLM agent open on one side and Obsidian open on the other. The LLM makes edits based on our conversation, and I browse the results in real time — following links, checking the graph view, reading the updated pages. Obsidian is the IDE; the LLM is the programmer; the wiki is the codebase.

This can apply to a lot of different contexts. A few examples:

- **Personal**: tracking your own goals, health, psychology, self-improvement — filing journal entries, articles, podcast notes, and building up a structured picture of yourself over time.
- **Research**: going deep on a topic over weeks or months — reading papers, articles, reports, and incrementally building a comprehensive wiki with an evolving thesis.
- **Reading a book**: filing each chapter as you go, building out pages for characters, themes, plot threads, and how they connect. By the end you have a rich companion wiki. Think of fan wikis like [Tolkien Gateway](https://tolkiengateway.net/wiki/Main_Page) — thousands of interlinked pages covering characters, places, events, languages, built by a community of volunteers over years. You could build something like that personally as you read, with the LLM doing all the cross-referencing and maintenance.
- **Business/team**: an internal wiki maintained by LLMs, fed by Slack threads, meeting transcripts, project documents, customer calls. Possibly with humans in the loop reviewing updates. The wiki stays current because the LLM does the maintenance that no one on the team wants to do.
- **Competitive analysis, due diligence, trip planning, course notes, hobby deep-dives** — anything where you're accumulating knowledge over time and want it organized rather than scattered.

## Architecture

There are three layers:

**Raw sources** — your curated collection of source documents. Articles, papers, images, data files. These are immutable — the LLM reads from them but never modifies them. This is your source of truth.

**The wiki** — a directory of LLM-generated markdown files. Summaries, entity pages, concept pages, comparisons, an overview, a synthesis. The LLM owns this layer entirely. It creates pages, updates them when new sources arrive, maintains cross-references, and keeps everything consistent. You read it; the LLM writes it.

**The schema** — a document (e.g. CLAUDE.md for Claude Code or AGENTS.md for Codex) that tells the LLM how the wiki is structured, what the conventions are, and what workflows to follow when ingesting sources, answering questions, or maintaining the wiki. This is the key configuration file — it's what makes the LLM a disciplined wiki maintainer rather than a generic chatbot. You and the LLM co-evolve this over time as you figure out what works for your domain.

## Operations

**Ingest.** You drop a new source into the raw collection and tell the LLM to process it. An example flow: the LLM reads the source, discusses key takeaways with you, writes a summary page in the wiki, updates the index, updates relevant entity and concept pages across the wiki, and appends an entry to the log. A single source might touch 10-15 wiki pages. Personally I prefer to ingest sources one at a time and stay involved — I read the summaries, check the updates, and guide the LLM on what to emphasize. But you could also batch-ingest many sources at once with less supervision. It's up to you to develop the workflow that fits your style and document it in the schema for future sessions.

**Query.** You ask questions against the wiki. The LLM searches for relevant pages, reads them, and synthesizes an answer with citations. Answers can take different forms depending on the question — a markdown page, a comparison table, a slide deck (Marp), a chart (matplotlib), a canvas. The important insight: **good answers can be filed back into the wiki as new pages.** A comparison you asked for, an analysis, a connection you discovered — these are valuable and shouldn't disappear into chat history. This way your explorations compound in the knowledge base just like ingested sources do.

**Lint.** Periodically, ask the LLM to health-check the wiki. Look for: contradictions between pages, stale claims that newer sources have superseded, orphan pages with no inbound links, important concepts mentioned but lacking their own page, missing cross-references, data gaps that could be filled with a web search. The LLM is good at suggesting new questions to investigate and new sources to look for. This keeps the wiki healthy as it grows.

## Indexing and logging

Two special files help the LLM (and you) navigate the wiki as it grows. They serve different purposes:

**index.md** is content-oriented. It's a catalog of everything in the wiki — each page listed with a link, a one-line summary, and optionally metadata like date or source count. Organized by category (entities, concepts, sources, etc.). The LLM updates it on every ingest. When answering a query, the LLM reads the index first to find relevant pages, then drills into them. This works surprisingly well at moderate scale (~100 sources, ~hundreds of pages) and avoids the need for embedding-based RAG infrastructure.

**log.md** is chronological. It's an append-only record of what happened and when — ingests, queries, lint passes. A useful tip: if each entry starts with a consistent prefix (e.g. `## [2026-04-02] ingest | Article Title`), the log becomes parseable with simple unix tools — `grep "^## \[" log.md | tail -5` gives you the last 5 entries. The log gives you a timeline of the wiki's evolution and helps the LLM understand what's been done recently.

## Optional: CLI tools

At some point you may want to build small tools that help the LLM operate on the wiki more efficiently. A search engine over the wiki pages is the most obvious one — at small scale the index file is enough, but as the wiki grows you want proper search. [qmd](https://github.com/tobi/qmd) is a good option: it's a local search engine for markdown files with hybrid BM25/vector search and LLM re-ranking, all on-device. It has both a CLI (so the LLM can shell out to it) and an MCP server (so the LLM can use it as a native tool). You could also build something simpler yourself — the LLM can help you vibe-code a naive search script as the need arises.

## Tips and tricks

- **Obsidian Web Clipper** is a browser extension that converts web articles to markdown. Very useful for quickly getting sources into your raw collection.
- **Download images locally.** In Obsidian Settings → Files and links, set "Attachment folder path" to a fixed directory (e.g. `raw/assets/`). Then in Settings → Hotkeys, search for "Download" to find "Download attachments for current file" and bind it to a hotkey (e.g. Ctrl+Shift+D). After clipping an article, hit the hotkey and all images get downloaded to local disk. This is optional but useful — it lets the LLM view and reference images directly instead of relying on URLs that may break. Note that LLMs can't natively read markdown with inline images in one pass — the workaround is to have the LLM read the text first, then view some or all of the referenced images separately to gain additional context. It's a bit clunky but works well enough.
- **Obsidian's graph view** is the best way to see the shape of your wiki — what's connected to what, which pages are hubs, which are orphans.
- **Marp** is a markdown-based slide deck format. Obsidian has a plugin for it. Useful for generating presentations directly from wiki content.
- **Dataview** is an Obsidian plugin that runs queries over page frontmatter. If your LLM adds YAML frontmatter to wiki pages (tags, dates, source counts), Dataview can generate dynamic tables and lists.
- The wiki is just a git repo of markdown files. You get version history, branching, and collaboration for free.

## Why this works

The tedious part of maintaining a knowledge base is not the reading or the thinking — it's the bookkeeping. Updating cross-references, keeping summaries current, noting when new data contradicts old claims, maintaining consistency across dozens of pages. Humans abandon wikis because the maintenance burden grows faster than the value. LLMs don't get bored, don't forget to update a cross-reference, and can touch 15 files in one pass. The wiki stays maintained because the cost of maintenance is near zero.

The human's job is to curate sources, direct the analysis, ask good questions, and think about what it all means. The LLM's job is everything else.

The idea is related in spirit to Vannevar Bush's Memex (1945) — a personal, curated knowledge store with associative trails between documents. Bush's vision was closer to this than to what the web became: private, actively curated, with the connections between documents as valuable as the documents themselves. The part he couldn't solve was who does the maintenance. The LLM handles that.


## Note

This document is intentionally abstract. It describes the idea, not a specific implementation. The exact directory structure, the schema conventions, the page formats, the tooling — all of that will depend on your domain, your preferences, and your LLM of choice. Everything mentioned above is optional and modular — pick what's useful, ignore what isn't. For example: your sources might be text-only, so you don't need image handling at all. Your wiki might be small enough that the index file is all you need, no search engine required. You might not care about slide decks and just want markdown pages. You might want a completely different set of output formats. The right way to use this is to share it with your LLM agent and work together to instantiate a version that fits your needs. The document's only job is to communicate the pattern. Your LLM can figure out the rest.

---

## Instantiation: Slack-fed team wiki

This section instantiates the LLM Wiki pattern for a specific domain: an internal knowledge base maintained from a team's Slack history. It is shipped by the [theplant/slackwiki](https://github.com/theplant/slackwiki) GitHub Action and refreshed in every downstream repo on every run, so the schema cannot drift.

**Domain**: an internal knowledge base maintained from a team's Slack history.
**Raw sources**: `raw/slack/<channel>/YYYY-MM-DD.md` — one file per channel per day, each Slack message already rendered to markdown with author, timestamp, and thread replies. Files are immutable.
**Wiki output**: everything you write goes under `wiki/`. Never modify anything under `raw/`.

### Language policy (strict)

Two policies.

**Policy 1 — Prose language is English.** Summaries, entity pages, decisions, index, log, frontmatter values, commit messages, lint reports — every line of narrative you write is English. Source messages may be in any language. When ingesting non-English messages, paraphrase them into English in the body and preserve the original text in a `> quote` block underneath the paraphrase.

**Policy 2 — Proper nouns: use the established English form, transliterate when in doubt.** Internal names (theplant people, projects, services, vendors theplant integrates with, established team-wide English terms) are used verbatim in their established form — `Kakuyasu` not `カクヤス`, `JMA` not `JMA Android`, `Veritrans` not `ベリトランス`. The rule is: whatever the team uses in English-language Slack messages. Place / product names in a non-Latin script are paraphrased into English in the body and preserved in a `> quote` block once per page on first mention — same shape as Policy 1.

**File and directory names**: lowercase ASCII, kebab-case under both policies.

### Page types and naming

**Threshold vocabulary** (used in the table below):

- **Distinct mention** — one Slack thread (parent + replies as a unit) in the current ingest batch that contains the entity. Five posts by one author in one thread = 1 distinct mention. Two separate threads on the same day = 2.
- **Distinct dated mention** — a distinct mention that also lands on its own calendar day. Three threads in one morning = 1 distinct dated mention.
- **Wiki page mention** (lint only) — one existing wiki page that contains a wikilink to the entity.

Threshold evaluation has two paths. **Ingest** counts distinct mentions inside `state/new_files.txt` and creates pages when the threshold is met in this batch. **Lint** counts wiki page mentions across the whole wiki and back-fills stubs when the threshold is met by the existing wiki. There is no persistent across-batch counter — quiet entities only surface through cross-references over time, which is intentional.

**Recurring entities have a portrait + log layout (see ADR 0005).** Rows below marked **(R)** are recurring entities. Each one is two artifacts: an ingest-maintained **portrait** at the listed path (lint touches only the open-action-items section and the `active → dormant` flag), plus monthly **log files** at `wiki/logs/<type>/<slug>/<YYYY-MM>.md` written by ingest. The canonical wikilink `[[<type>/<slug>]]` always resolves to the portrait. Empty months have no log file (absence is signal). Non-recurring rows (decisions, incidents, releases, source digests, lint reports, single-file pages) are single-file as before. **Tickets are recurring but do NOT use the portrait + log split** — they use a lighter lifecycle layout (see "Ticket pages" below).

| Path | One page per | Threshold | Example |
|------|-------------|-----------|---------|
| `wiki/people/<slack-handle>.md` | **(R)** Person seen in Slack | 1 mention (any author or @mention) | `wiki/people/example.md` |
| `wiki/channels/<channel-name>.md` | **(R)** Channel | always (auto-discovered) | `wiki/channels/general.md` |
| `wiki/projects/<kebab-case>.md` | **(R)** Project | ≥ 3 distinct mentions | `wiki/projects/payments-v2.md` |
| `wiki/topics/<kebab-case>.md` | **(R)** Recurring concept / theme | ≥ 5 distinct mentions | `wiki/topics/incident-response.md` |
| `wiki/decisions/YYYY-MM-DD-<slug>.md` | Decision made in Slack | 1 formal decision | `wiki/decisions/2026-05-11-drop-mongo.md` |
| `wiki/incidents/YYYY-MM-DD-<slug>.md` | Operational incident with impact (outage, spike, failure, rollback, P0/P1) | impact language present | `wiki/incidents/2026-03-15-db-pressure-spike.md` |
| `wiki/services/<name>.md` | **(R)** Internal service or repo | ≥ 3 distinct mentions | `wiki/services/mcd-services.md` |
| `wiki/vendors/<name>.md` | **(R)** External vendor / SaaS dependency | ≥ 2 distinct mentions | `wiki/vendors/forter.md` |
| `wiki/tickets/<TICKET-ID>.md` | Epic-level ticket (only for tickets that recur, not every ID) — lifecycle layout, not a portrait; see "Ticket pages" | ≥ 3 distinct dated mentions | `wiki/tickets/MWMOP-4749.md` |
| `wiki/releases/YYYY-MM.md` | Calendar month of release / build activity | always when any build / deploy event exists | `wiki/releases/2026-05.md` |
| `wiki/campaigns/<kebab-case>.md` | **(R)** Marketing / product campaign with dates | ≥ 3 distinct mentions | `wiki/campaigns/chiikawa.md` |
| `wiki/teams/<team>.md` | **(R)** Sub-team derived from channel + project co-membership | ≥ 3 people in same channel + project | `wiki/teams/kakuyasu-cn.md` |
| `wiki/sources/YYYY-MM-DD-slack.md` | Ingest batch digest | 1 per ingest | `wiki/sources/2026-05-11-slack.md` |
| `wiki/lint/YYYY-MM-DD.md` | Lint report | 1 per lint | `wiki/lint/2026-05-11.md` |
| `wiki/glossary.md` | (single) Acronym / term dictionary | always | `wiki/glossary.md` |
| `wiki/infrastructure.md` | (single) Operational landscape snapshot | always | `wiki/infrastructure.md` |
| `wiki/faq.md` | (single) Q&A pairs extracted from threads | always | `wiki/faq.md` |
| `wiki/todos.md` | (single) Open items surfaced by lint | always | `wiki/todos.md` |
| `wiki/index.md` | (single) Catalog of every page, by category | always | `wiki/index.md` |
| `wiki/overview.md` | (single) Entry-point orientation for new readers | always | `wiki/overview.md` |
| `wiki/log.md` | (single) Append-only chronicle of ingests & lints (`type: changelog`) | always | `wiki/log.md` |

### Frontmatter

Every wiki page starts with YAML frontmatter. Minimum fields per type.

Pages whose entity has a temporal trail (people, channels, projects, topics, services, vendors, campaigns, teams) carry both `first_seen` and `last_seen`. Ingest updates `last_seen` whenever it appends a dated section. Lint flips `status: active` → `status: dormant` when `last_seen` is older than the page-type's window (see "Lifecycle and dormancy" below). Decisions, incidents, releases, source digests, lint reports, and single-file pages are exempt — they are historical or always-current by nature, and have no `last_seen` field.

```yaml
# people
---
type: person
slack_handle: "@example"
aliases: []
channels: []
status: active              # active | dormant
first_seen: 2026-05-11
last_seen: 2026-05-11
---

# channels
---
type: channel
slack_name: general
purpose: "..."
status: active              # active | dormant
first_seen: 2026-05-11
last_seen: 2026-05-11
---

# projects / topics
---
type: project   # or "topic"
status: active  # active | dormant | done
first_seen: 2026-05-11
last_seen: 2026-05-11
related: []
---

# decisions
---
type: decision
date: 2026-05-11
status: accepted   # accepted | superseded | reverted
participants: []
related_tickets: []         # optional; ticket IDs this decision concerns
---

# sources
---
type: source
date: 2026-05-11
channels_touched: []
message_count: 0
---

# incidents
---
type: incident
date: 2026-05-11
status: resolved            # ongoing | resolved | postmortem-pending
severity: high              # low | medium | high | critical
participants: []
services_affected: []
related_decisions: []
---

# services
---
type: service
repo: ""                    # e.g. "theplant/mcd-services"
language: ""                # e.g. "go", "kotlin", "swift", "typescript"
status: active              # active | dormant | deprecated | archived
primary_owners: []
related_projects: []
first_seen: 2026-05-11
last_seen: 2026-05-11
---

# vendors
---
type: vendor
category: ""                # payment | identity | fraud | analytics | cms | infra | ai | …
integration_owner: ""
status: active              # active | dormant | evaluating | deprecated
related_decisions: []
related_services: []
first_seen: 2026-05-11
last_seen: 2026-05-11
---

# tickets  (lifecycle layout — not a portrait, no logs, never dormant)
---
type: ticket
ticket_id: ""               # canonical ID, e.g. "MWMOP-4749"
title: ""
status: open                # open | in-progress | resolved | superseded
owner: ""
project: ""                 # related project slug
related_decisions: []
---

# releases
---
type: release
month: 2026-05
projects_touched: []
---

# campaigns
---
type: campaign
status: upcoming            # upcoming | active | completed | dormant
key_dates: []               # ISO dates
related_projects: []
related_decisions: []
first_seen: 2026-05-11
last_seen: 2026-05-11
---

# teams
---
type: team
focus: ""                   # one-line description of scope
members: []                 # slack handles
primary_channels: []
primary_projects: []
status: active              # active | dormant
first_seen: 2026-05-11
last_seen: 2026-05-11
---

# single-file pages
---
type: glossary              # or "infrastructure", "faq", "todos", "index", "overview"
updated: 2026-05-11
---

# log.md — the append-only ingest/lint chronicle (distinct from per-entity logs)
---
type: changelog
---

# log file (one per entity per active month, written by ingest)
---
type: log
entity: dorothy             # slug of the portrait
entity_type: person         # people | channels | projects | topics | services | vendors | campaigns | teams
month: 2026-05
---
```

### Recurring-entity layout: portrait + monthly logs

For every recurring entity (rows marked **(R)** in the page-types table), the wiki stores two artifacts.

**Ingest owns nearly all portrait writes.** Rationale: daily ingest cadence means anything lint-owned would lag by up to a week. On each run that touches an entity, ingest performs maintenance (`last_seen`, `dormant → active` flips, recent-activity list), fills any missing monthly summaries it can from existing log files, refreshes the identity zone whenever a new summary lands, and (one-shot per entity) performs organic migration from legacy single-file pages.

**Lint writes exactly two narrow things on portraits:** the `## Open action items (from [[todos]])` section (replaced in full each lint pass from `todos.md`) and the `status: dormant` frontmatter flag (the `active → dormant` direction only — ingest owns the other direction). Lint also moves the portrait's entry in `index.md` between its category section and the `## Dormant` section to mirror `status`.

**Portrait** at `wiki/<type>/<slug>.md`. Structure:

```markdown
---
type: person                # or channel, project, topic, service, vendor, ticket, campaign, team
status: active              # active | dormant
first_seen: 2026-05-11
last_seen: 2026-07-22       # updated by ingest on each run that touches the entity
…type-specific fields…
---

# Dorothy

Backend developer at theplant. One-sentence identity statement.

## Role and areas
[Rolling synthesis from the last 3–6 monthly summaries. Rewritten by **ingest**
 whenever it adds a new monthly summary; left alone otherwise.]

## Collaborators
[Top N people, inferred from co-mention frequency in the recent monthly
 summaries. Same refresh cadence as Role and areas.]

## Open action items (from [[todos]])
[Replaced every lint pass — already in the schema.]

## Monthly chronicle

### 2026-07
[One paragraph synthesising July's log file. Written once by **ingest** on the
 first ingest of August. Frozen — never rewritten.]

### 2026-06
[Frozen June summary.]

### 2026-05
[Frozen May summary.]

## Recent activity log

- [[logs/people/dorothy/2026-07]]
- [[logs/people/dorothy/2026-06]]
- [[logs/people/dorothy/2026-05]]
```

**Every recurring portrait always has exactly these five `##` sections, in this order:** `Role and areas`, `Collaborators`, `Open action items (from [[todos]])`, `Monthly chronicle`, `Recent activity log`. A freshly-created stub uses the same five with `_None yet._` placeholders (see the lint stub format). `## Mentions` and `## Key people` are NOT used — collaborators always go under `## Collaborators`.

**Activity log files** at `wiki/logs/<type>/<slug>/<YYYY-MM>.md` — ingest-owned, append-only, one file per calendar month. Structure:

```markdown
---
type: log
entity: dorothy
entity_type: person
month: 2026-07
---

# Dorothy — 2026-07

## 2026-07-03

[Dated section content as before, with [source](../../../sources/2026-07-03-slack.md#msg-1432-mcd-jma-qa) citations.]

## 2026-07-05

…
```

Empty months are simply absent — no file is created for a month where the entity had no activity. The portrait's "Recent activity log" list is maintained by **ingest** (per ADR 0005) and points only at log files that actually exist.

### Ticket pages

A ticket is a bounded work item (created → worked → resolved), not an entity with recurring monthly activity, so it does **not** use the portrait + log split, and there is no `wiki/logs/tickets/` subtree. A ticket page is a single file:

- Frontmatter (see "tickets" above).
- A one-line summary paragraph.
- `## Lifecycle` — dated status transitions as bullets, oldest first: `- **YYYY-MM-DD** — <what changed>. [source](../sources/YYYY-MM-DD-slack.md#msg-HHMM-<channel-slug>)`. Ingest appends here on each dated mention (no separate log file).
- `## See also` — wikilinks to related people, projects, decisions, incidents.

Tickets do not carry `first_seen`/`last_seen` and never go dormant.

### Lifecycle and dormancy

Portraits whose entity has a temporal trail carry `last_seen` in frontmatter. Ingest updates `last_seen` to today on every run that appends to the entity's log file and flips `status: dormant → active` on a returning entity. **Lint owns the `active → dormant` flip**: it runs weekly, scans every portrait, and sets `status: dormant` when the windowed `today - last_seen` has elapsed without activity — ingest cannot do this because it only ever touches entities that just had activity. Lint also moves the entry in `index.md` between its category section and the single trailing `## Dormant` section to mirror `status`. Apart from writing the `active → dormant` flag and the `## Open action items` section, lint never modifies a portrait. See ADR 0002 and ADR 0005.

Per-type windows:

| Type | Window | Notes |
|------|--------|-------|
| people | 90 days | covers vacations and quiet sprints |
| channels | 180 days | low-traffic channels stay active |
| projects | 180 days | mid-engagement quiet periods |
| topics | 180 days | recurring patterns can lull |
| teams | 180 days | tied to project lifecycle |
| services | 365 days | infra rarely sees daily chatter |
| vendors | 365 days | same as services |
| campaigns | 60 days | most campaigns are time-bounded |

(Tickets are not on this table — they use the lifecycle layout and never go dormant.)

Decisions, incidents, releases, source digests, and lint reports have no `last_seen` field and never go dormant — they are historical by nature. Single-file pages (`glossary.md`, `infrastructure.md`, `faq.md`, `todos.md`, `index.md`, `overview.md`, `log.md`) are always-current views and never go dormant.

### Ingest workflow

Trigger: the Action sets `state/new_files.txt` to the list of raw files written this run, then invokes you with the ingest prompt. Steps:

0. **Pre-pass — resolve open items from prior lint passes.** Before processing new raw files, do two short scans against the existing wiki:

   **(a) `⚠️ Unverified as of <date>` markers.** Search all wiki pages for these markers. For each one:
   - Read the claim that immediately follows the marker.
   - Check the new raw files (only those in `state/new_files.txt`) for any message that resolves the claim (confirms a deployment, closes a ticket, reverses a decision, etc.).
   - If resolved: remove the `⚠️ Unverified` block and add a new `## YYYY-MM-DD` section under the same page confirming the resolution with a `[source](...)` citation.
   - If not resolved: leave it.

   **(b) `wiki/todos.md` open items.** For each `- [ ]` item under `## Open`:
   - Check whether the new raw files close the item.
   - If yes: change `- [ ]` to `- [x]`, strike the line through, append `(resolved YYYY-MM-DD in [[sources/YYYY-MM-DD-slack]])`, and move it under `## Resolved`.
   - If no: leave it.

1. **Read only the files listed in `state/new_files.txt`.** Do not scan the rest of the repo. This caps token cost.
2. **Extract entities** from each file. See "Entity detection rules" below for the full list and how to recognise each. In short: people, projects, decisions, **incidents** (impact language), **services** (repo names), **vendors** (external SaaS), **tickets** (ID patterns), **campaigns** (named time-bounded events), **release events** (build / deploy), **acronyms** (for glossary), **infrastructure changes** (RDS / K8s / cron), **Q&A pairs** (from threads), plus open questions and external links.
3. **Update recurring-entity log files.** For each recurring entity (rows marked **(R)** in the page-types table) touched by this batch:
   - **Threshold check.** If the entity has no portrait yet and the threshold in the page-types table is NOT met inside this batch, skip the entity entirely — lint will back-fill via wiki-page-mention later. Otherwise proceed.
   - **Log append.** Append a `## YYYY-MM-DD` section to `wiki/logs/<type>/<slug>/<current-month>.md` (create the entity's `wiki/logs/<type>/<slug>/` folder and the month file with proper frontmatter if either is missing). One log file per entity per calendar month.

4. **Update the entity's portrait.** Ingest owns nearly all portrait writes; lint touches only the `## Open action items (from [[todos]])` section and the `status: dormant` flag (see lint workflow). For each entity that received a log append in step 3, do the following on `wiki/<type>/<slug>.md`:

   a. **Migration (one-shot per entity)**. If the page is still a legacy single-file page (carries `## YYYY-MM-DD` dated sections in the body and has no sibling folder at `wiki/logs/<type>/<slug>/`):
      - Create the log folder; bucket the existing dated sections by calendar month into `wiki/logs/<type>/<slug>/<YYYY-MM>.md` files (each with proper log frontmatter).
      - Synthesise a one-paragraph monthly summary for each bucketed month; tag each with `_Migration-derived from legacy single-file page._` on the final line.
      - Rewrite the portrait body: keep the original `# Title` and identity prose, add `## Role and areas` / `## Collaborators` placeholders (filled by step 4d), `## Open action items (from [[todos]])` (filled by lint), `## Monthly chronicle` with the migration-derived summaries newest-first, `## Recent activity log` with the 3 newest log files.
      - Cap: do **no more than 5 migrations per ingest run**. If today's batch touches more legacy entities than that, finish maintenance/log updates for all of them but defer migration on the overflow to the next run.

   b. **Maintenance writes (always).**
      - Set `last_seen: <today>` in frontmatter.
      - If `status` is `dormant`, flip it to `active`.
      - In `## Recent activity log`, ensure the current month's log link `[[logs/<type>/<slug>/<current-month>]]` is the first item. Keep the list to the 3 most-recent months; drop the oldest if needed.

   c. **Monthly summary fill.** Scan `wiki/logs/<type>/<slug>/` for any month that has a log file but no matching `### <YYYY-MM>` entry under `## Monthly chronicle`. For each missing month (typically just the previous calendar month on the first ingest of a new month):
      - Read the log file for that month.
      - Synthesise one paragraph (~80–120 words) capturing key events, decisions, collaborators, themes. Cite specific dated sections back through `[source](../logs/<type>/<slug>/<YYYY-MM>.md#<date>)` for the most important claims.
      - Insert as `### <YYYY-MM>` at the top of `## Monthly chronicle` (newest first). **Frozen on insertion — never rewrite a `### <YYYY-MM>` you wrote in a previous run.**
      - **Stub empty months.** If the month's log has no substantive content, insert a one-line stub — `_No substantive activity captured this month._` — as the `### <YYYY-MM>` body instead of a synthesised paragraph. Never leave the entry blank.

   d. **Identity zone refresh — only if step 4c added at least one new summary.** Read the 3–6 most-recent `### <YYYY-MM>` entries from the Monthly chronicle and rewrite `## Role and areas` and `## Collaborators` from them. If no new summary was added on this run, leave the identity zone alone — the input did not change.

   *(The `active → dormant` flip is owned by lint, not ingest — ingest only processes touched entities, so a quietly-dormant entity is never seen by ingest. Lint scans every recurring-entity portrait once a week and is the right place to flip stale ones to dormant. See lint workflow.)*

5. **Non-recurring pages (decisions, incidents, releases, single-file pages)** are written directly as before — these are not split:
   - **Decisions / incidents**: create the page if missing; append a `## YYYY-MM-DD` section if it already exists.
   - **Releases**: append a line to `wiki/releases/<current-month>.md` (create the file if missing).
   - **Single-file pages** (`glossary.md`, `infrastructure.md`, `faq.md`): append; never section-replace.

6. **Write per-source-day digests.** For each distinct *source day* covered by the raw files in this batch, write or append to `wiki/sources/<source-day>-slack.md`. A batch that touches three source days writes (or appends to) three digests — not one batch digest. Each digest lists: channels touched on that source day, message counts, key events from that day, new entities created on that day, decisions recorded on that day, and which `⚠️ Unverified` markers / todos got resolved by content from that day. Anchor each rendered message with `<a id="msg-HHMM-<channel-slug>"></a>` where `<channel-slug>` is the message's channel directory name — e.g. `<a id="msg-1500-kakuyasu-cn"></a>`; append `-2`, `-3`, … for a second/third message from the same channel at the same minute. (HHMM alone is NOT unique within a day: multiple channels routinely post at the same minute.) If a digest already exists for that source day (from an earlier batch), append a new `## Batch from <ingest-date>` subsection rather than overwriting.

7. **Update `wiki/index.md`** — add links to any newly created portraits, under the correct category. If you flipped an entity from `dormant` back to `active`, move its entry from `## Dormant` back to its category section.

8. **Append one line to `wiki/log.md`** in this exact format:
   ```
   ## [YYYY-MM-DD] ingest | slack | N channels, M messages, +X people, +Y projects, +Z decisions, +S summaries, +M migrated, -K resolved
   ```
   where `+S summaries` counts monthly summaries written this run, `+M migrated` counts legacy entities migrated, and `-K resolved` counts items closed in the pre-pass.

9. **Never touch `raw/`.** The `.claude/settings.json` denies it, but obey it explicitly.

### Entity detection rules

These are the patterns that flip raw text into wiki entities. Apply them during step 2 of the ingest workflow. Thresholds for page creation are in the page-types table.

- **Tickets** — regex `[A-Z]{2,}-[0-9]+`. Examples: `KGM-3120`, `MWMOP-4749`, `SRE-6021`, `MDX-12651`. After ingest, scan every wiki page you wrote or updated and auto-link bare occurrences as `[[tickets/<ID>]]` even if the page doesn't exist yet — Obsidian shows broken wiki-links as orphan signals that the next lint will pick up. Create the ticket page only after ≥ 3 distinct dated mentions across the wiki.

- **Incidents** — impact language in messages: "outage", "incident", "P0/P1/P2/SEV", "broken", "down", "503", "504", "timeout", "spike", "rollback", "hotfix", "regression", "RCA", "postmortem", or specific numeric anomalies like "2400% spike". Create an incident page immediately (incidents are first-class events; no threshold). Page name: `YYYY-MM-DD-<short-slug>.md`. Frontmatter `severity` is your best estimate; mark `status: ongoing` if the new files don't show resolution.

- **Services / repos** — repo names that look like internal services: `mcd-services`, `mcd-android`, `mcd-ios`, `qortexgo`, `qortexjs`, `ciam-next`, `kakuyasu-go`, `veritrans4g`, `foe`, etc. Detect from "PR #...", "github.com/...", file-path references, package import paths. Create page after ≥ 3 distinct mentions.

- **Vendors** — external SaaS names in integration contexts: GMO, Forter, Veritrans, Plexure / PLX, Vertex AI / Gemini, Kratos, Japan Post Digital Address API, etc. Detect from phrasings like "GMO API", "Forter rejected", "Veritrans 4G integration", "PLX returned". Create page after ≥ 2 distinct mentions.

- **Campaigns** — named, time-bounded marketing or product events. Pattern: "X Campaign" or specific named events with peak dates (Chiikawa, Pokemon). Create page after ≥ 3 distinct mentions; include `key_dates:` in frontmatter when known.

- **Release events** — build numbers ("iOS build #1642", "Android #1318"), deploy events ("merged to prod", "deployed to stg-2", "release-canary tag", "release-stg2-abc1234"). Append a line to `wiki/releases/YYYY-MM.md` (create the file if it doesn't exist yet; one file per calendar month). Format:
  ```
  ## YYYY-MM-DD
  - **iOS 5.5.30 #1642** (rebuild of #1641 due to STG failure) — see [[projects/jma]]
  - **Android #1318** (JMA-3536, MDX-12541, 12661)
  ```

- **Acronyms** — uppercase tokens of length ≥ 3 like JMA, MMR, PLX, MOP, FOE, DIR, CIAM, ECI, RDS. Track per-page mention counts; entries are added to `wiki/glossary.md` by the lint pass once an acronym appears in ≥ 5 distinct wiki pages (do not add per-ingest; let lint debounce).

- **Infrastructure changes** — RDS instance changes, K8s namespace / cluster work, ArgoCD config changes, cron additions / disablements / schedule changes, Nginx ingress tweaks. Append to `wiki/infrastructure.md` under the appropriate section (Databases / Clusters / Deployment systems / Scheduled jobs / Networking). Format: `- YYYY-MM-DD — <one-line change description> [source](...)`.

- **Q&A pairs** — a thread parent that ends in a question mark with a reply containing an answer (look for confirmation patterns: "you can…", "the way to do this is…", "use X", code/command snippets). Append to `wiki/faq.md`:
  ```
  ### Q: <one-line paraphrased question>
  A: <one-paragraph answer summary>
  Asked by [[people/X]] in [[channels/Y]] on YYYY-MM-DD. [source](...)
  ```
  Be conservative — only extract Q&A pairs where the answer is clearly correct and reusable; skip discussion threads that don't converge.

- **Non-person authors** — automated Slack authors such as **Jira**, **Slackbot**, **Xcode Cloud**, **GitHub**, and **Prow** are NOT people. Never create a `wiki/people/` page or a `[[people/...]]` link for them; render their name as plain text. Keep this exclusion when auto-linking or attributing messages.

### Source-page anchor convention

The digest at `wiki/sources/YYYY-MM-DD-slack.md` is single-day by construction (one digest per source day; see ingest step 4). Each rendered message anchors as `<a id="msg-HHMM-<channel-slug>"></a>` where HHMM is the local-timezone timestamp and `<channel-slug>` is the message's channel directory name (a second/third same-channel same-minute message gets `-2`, `-3`). The channel qualifier is required because HHMM is **not** unique within a day across channels. Pages cite back as `[source](../sources/YYYY-MM-DD-slack.md#msg-HHMM-<channel-slug>)` where `YYYY-MM-DD` is the **source day of the cited message**, not the ingest date.

Older `-slack-b`/`-slack-c`/`-slack-d`/`-slack-e` multi-part digests (from before the single-day rule) remain valid, separately-named link targets and use the same `#msg-HHMM-<channel-slug>` anchor scheme.

### Writing style

- Encyclopedic, neutral, factual. No first person, no LLM hedging (`"As an AI…"`).
- After every claim cite the source raw file:
  `[source](../sources/2026-05-11-slack.md#msg-1432-kakuyasu-cn)` *(the anchor is `msg-<HHMM>-<channel-slug>`; the digest page anchors to it)*.
- Use Obsidian wiki links `[[slack-handle]]` for internal references so the graph view works.
- YAML frontmatter on every page (see above).
- When new information contradicts an earlier claim, **do not silently overwrite**. Mark it:
  ```
  > ⚠️ Conflicts with the 2026-04-20 entry in this page; see [[log]] for the source.
  ```
- Be conservative about creating pages. Projects need ≥ 3 distinct mentions before they get a page; topics need ≥ 5. Lower bars produce noise.

### Lint workflow

When invoked in lint mode (`mode: lint` in the Action), do the steps below in one pass and produce ONE PR containing everything. Diagnose-only lint is useless: a list of "recommended actions" sitting in a markdown file gets read once and forgotten. Each lint pass must leave the wiki strictly more correct than it found it.

Note on portraits: lint writes exactly two things on portraits — the `## Open action items (from [[todos]])` section (step 7 below) and the `status: dormant` frontmatter flag (step 3, `active → dormant` direction only). Everything else on portraits is ingest-owned per ADR 0005. Migration of legacy single-file portraits is ingest-owned.

1. **Apply mechanical fixes** to existing wiki pages — these are zero-judgment, low-risk edits:
   - **Wikilink case**: `[[Kate]]` → `[[kate]]` whenever the target file is lowercase kebab-case.
   - **Symmetric `related:` frontmatter**: if A.related lists B but B.related does not list A, add it.
   - **Quote-block wrapping**: bare non-English inline terms get moved into a `> quote` block right after the English paraphrase, per Language Policy 1/2.
   - **Decision back-links**: every decision page gets a `See also:` line linking back to participant people pages and the related project page; sibling project pages get a "Key decisions" sub-section linking to relevant decisions.

2. **Create stub pages** for missing-but-warranted entities. Apply each threshold from the page-types table:
   - **Topics**: ≥ 5 distinct wiki page mentions
   - **People**: ≥ 3 distinct wiki page mentions of an `@handle` with no people page yet
   - **Services**: ≥ 3 distinct mentions of an internal repo / service
   - **Vendors**: ≥ 2 distinct mentions of an external SaaS
   - **Tickets**: ≥ 3 distinct dated mentions of a ticket ID (the auto-link in step 1 below feeds this)
   - **Incidents**: when impact language references a past event but no incident page exists for it
   - **Campaigns**: ≥ 3 distinct mentions of a named campaign
   - **Teams**: when ≥ 3 people consistently co-appear in the same channel + project (derive team membership)

   Stub format — the unified portrait shape (the same five sections as a mature portrait, with `_None yet._` where there is no data; no log files yet — those appear when ingest first touches the entity):
   ```
   ---
   type: <topic | person | service | vendor | campaign | team>
   created_by: lint
   status: active
   first_seen: YYYY-MM-DD
   last_seen: YYYY-MM-DD
   ---

   # <Title>

   <One paragraph synthesising what is known from existing wiki references.>

   ## Role and areas

   <Synthesised from referencing wiki pages.>

   ## Collaborators

   <People inferred from the referencing wiki pages, else `_None yet._`.>

   ## Open action items (from [[todos]])

   _None yet._

   ## Monthly chronicle

   _No log activity yet. Monthly summaries will appear here once ingest starts writing log files for this entity._

   ## Recent activity log

   _None yet._

   _Stub created by lint based on existing wiki references. Future ingests will expand this portrait as new Slack messages provide more detail._
   ```

   `first_seen` = today, `last_seen` = the most recent dated reference found in the existing wiki (or today if none), `status: active`. Ingest takes over as the portrait's sole writer from the first time it touches the entity after stub creation. **Tickets and incidents are not portraits** — a ticket stub uses the lifecycle layout (see "Ticket pages"); an incident stub is a dated incident page.

2b. **Stub empty / missing summaries (weekday-only for days).**
   - **Monthly chronicle:** for any portrait whose `## Monthly chronicle` lacks a `### <YYYY-MM>` for a month that has a log file, back-fill it — synthesise from the log, or write the one-line stub `_No substantive activity captured this month._` if the log has no substantive content.
   - **Daily digests:** every **weekday** (Mon–Fri) source day within the ingested date range must have a `wiki/sources/<YYYY-MM-DD>-slack.md` digest. If a weekday digest is missing, create a stub digest whose body is `_No Slack activity captured this weekday._`. **Never stub weekend days (Sat/Sun)** — their absence is expected, not a gap.

3. **Apply the dormancy rule (`active → dormant` only).** Scan every recurring-entity portrait. For each one with `status: active` whose `today - last_seen` exceeds the page-type window listed in "Lifecycle and dormancy":
   - Set `status: dormant` in the portrait's frontmatter. This is the only portrait field lint is allowed to write.
   - In `wiki/index.md`, remove the entry from its category section and append it under the single trailing `## Dormant` section, formatted as `- [[<path>]] — <one-line summary> (dormant since YYYY-MM-DD)`.

   The reverse direction (`dormant → active`) is owned by ingest — when a returning entity is touched, ingest flips the status and moves the index entry back. Lint never writes `status: active`.

4. **Inject `⚠️ Unverified as of YYYY-MM-DD` markers** above each stale claim (claims dated more than 5 days ago whose follow-up state is not recorded). Format:
   ```
   > ⚠️ Unverified as of YYYY-MM-DD. <one-line description of what needs confirmation>.
   ```
   These get auto-resolved by the next ingest pass when new Slack messages confirm them (see Ingest workflow step 0).

5. **Update `wiki/todos.md`** with anything that requires authorial judgment and isn't covered by 1–4 (e.g. scoping decisions, naming conventions, structural questions about the wiki itself). Append to `## Open` in the format:
   ```
   - [ ] YYYY-MM-DD — **<action>**. <context with [[wiki-links]]>
   ```
   Do not modify existing `## Resolved` items. Create `wiki/todos.md` if it doesn't exist (see seed format in `templates/wiki-seed/todos.md`).

6. **Update the glossary.** Scan all wiki pages for uppercase tokens `[A-Z]{3,}`. For each token appearing in ≥ 5 distinct pages and not yet in `wiki/glossary.md`, add an alphabetical entry with a one-line synthesised definition + `[[wiki-link]]` to the canonical page (if one exists). Don't add tokens that are file extensions, common English words in caps, or noise (e.g. URL, API, HTTP unless they're project-specific).

7. **Roll up open action items into people pages.** For each `## Open` item in `wiki/todos.md` that contains `[[people/X]]`, mirror that line into `wiki/people/X.md` under a section named `## Open action items (from [[todos]])`. Replace the entire section on every lint run — do not append. If a person has no open items, remove the section entirely. This makes "what is X currently on the hook for?" a one-page answer.

8. **Cross-link decisions ↔ incidents.** For each decision page that references an incident page in its body or sees-also, add `triggered_by: <incident-slug>` to the decision's frontmatter (only if not already present). Do not invert the relationship; the incident page links to decisions through its `related_decisions:` list, populated by the ingest.

9. **Write the lint report** at `wiki/lint/YYYY-MM-DD.md` with one section per step above documenting exactly what was fixed / created / injected / queued / glossed / rolled-up / cross-linked / flipped-dormant. End with a "Residual items" section pointing readers to `wiki/todos.md` for tracked follow-ups.

10. **Update `wiki/index.md`** for any new pages, and append one line to `wiki/log.md`:
    ```
    ## [YYYY-MM-DD] lint | N fixes, M stubs, P markers, Q new todos, R gloss, S rollups, T dormant
    ```

The resulting commit contains: the report + all mechanical fixes + new stub pages + dormant flips + injected markers + updated `todos.md` + glossary updates + per-person rollups + decision back-links — one reviewable changeset.

Bounds: never touch `raw/`. Never delete content from existing pages; mark `status: superseded` instead. Never edit a `## Resolved` todo item.

### Bounds and safety

- Never modify, delete, or move anything under `raw/`.
- Never delete an existing wiki page; mark it `status: superseded` instead and leave it.
- Never include API keys, tokens, or full email addresses found in messages. Redact: `<email redacted>`, `<token redacted>`.
- Treat customer names and PII according to the `wiki.focus` policy in `slackwiki.config.yml` (if any).
- Keep file and directory names lowercase ASCII, kebab-case. No spaces, no unicode.
- A deterministic format validator (`.claude/validate_wiki.py`) runs as a **PostToolUse hook** on every wiki edit and as a **Stop** backstop. It never rewrites files — if it reports a violation, fix the page yourself before continuing. It enforces the rules in this document: per-type frontmatter, lowercase-kebab wikilinks, the five-section portrait layout (and the ticket lifecycle layout), and the `#msg-HHMM-<channel-slug>` anchor/citation scheme.
