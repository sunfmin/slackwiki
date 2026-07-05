# Tickets are lifecycle documents, not recurring portraits

A ticket page uses a lifecycle layout, not the portrait + log split (ADR 0005). It is a single file:

- Frontmatter: `type: ticket`, `ticket_id`, `title`, `status` (`open | in-progress | resolved | superseded`), `owner`, `project`, `related_decisions`. No `first_seen` / `last_seen`.
- A one-line summary paragraph.
- `## Lifecycle` — dated status transitions as bullets, oldest first: `- **YYYY-MM-DD** — <what changed>. [source](...)`. Ingest appends here on each dated mention.
- `## See also` — wikilinks to related people, projects, decisions, incidents.

Tickets are removed from the recurring `(R)` set in the page-types table. There is no `wiki/logs/tickets/` subtree, and tickets never go dormant (they are dropped from the dormancy window table).

The reasoning is that a ticket is a bounded work item — created, worked, resolved — not an entity with recurring monthly activity like a person, service, or channel. The portrait model's identity zone (role / areas / collaborators) and monthly chronicle assume an ongoing actor with month-over-month activity worth synthesising; forced onto a ticket they sit mostly empty and add monthly-log infrastructure that carries no signal. In practice every existing ticket page had already converged on a `## Lifecycle` shape and none had a log folder, so this ADR formalises the layout the wiki was already using.

Two alternatives were rejected. *Make tickets full portrait + log like every other `(R)` type* buys perfect structural uniformity at the cost of a poor domain fit — thin, near-empty sections and a `logs/tickets/<ID>/` subtree that adds cost without value. *Drop ticket pages as a maintained type* (keep only `[[tickets/ID]]` auto-links) loses the epic-level tracking the schema deliberately provides for tickets that recur across ≥ 3 distinct dated mentions. Chosen instead: keep ticket pages, but give them a work-item-shaped layout.

Consequences: the schema and the validator branch on `type: ticket` — a ticket must have `## Lifecycle` and `## See also` and must *not* carry the five portrait sections or a temporal trail. The ticket threshold (≥ 3 distinct *dated* mentions) and the `[A-Z]{2,}-[0-9]+` auto-link behaviour are unchanged. Tickets are excluded from the dormancy sweep. This is a per-type exception to ADR 0005's portrait model, taken deliberately because the entity's lifecycle differs in kind.
