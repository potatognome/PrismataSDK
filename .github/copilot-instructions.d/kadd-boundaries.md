# KADD and Repository Boundaries

Last Updated: 2026-12-14

PrismataCore is the source of truth for canonical definitions and architectural
intent. Read KADD before making architectural decisions.

- Core defines identity, structure, schemas, laws, manifests, and validation.
- SDK implements loading, resolution, composition, execution, rendering, and tools.
- Corp governs tenants, workspaces, archives, policy, stewardship, and preservation.

SDK agents must not copy canonical definitions into SDK code or invent a competing
schema. Load and validate Core definitions, then construct SDK runtime objects.

SDK work must preserve the Core governance model: relationship records, requirement evidence envelopes, roadmap gates, post-implementation record identity, and reference provenance are authoritative constraints that shape SDK implementation and review expectations even when the SDK runtime is not the owner of the records themselves.

The former combined Prismata repository may provide migration context, examples,
and legacy behavior only. It has no normative architectural authority.
