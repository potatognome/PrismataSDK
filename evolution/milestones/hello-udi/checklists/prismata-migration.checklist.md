# PrismataSDK Migration Checklist

```yaml
udi: prismata.meta.checklist.prismata-migration
version: 1.0.2
source:
  created-by: Copilot
  created-date: 2026-12-14
  last-modified-by: Principal
  last-modified-date: 2026-12-31
  path: docs/plans/checklists/prismata-migration.checklist.md
```

---

## Purpose

This checklist tracks the execution status of the PrismataSDK migration against the authoritative migration plan in `docs/plans/prismata-migration.plan.md`. Items marked complete are verified against working scaffolding or tests. Items marked incomplete are still open migration work.

## Completed

- [x] Complete M0-M11 of the Hello_UDI structural runtime milestone.
- [x] Load the CMF/UDI Hello_UDI manifest and capability artifacts.
- [x] Resolve the two-pane framework, panes, menu items, and capability context.
- [x] Execute Hello_UDI output and inject it into left or right panes.
- [x] Implement and test the continuous runtime loop and quit behavior.
- [x] Confirm migration scope is focused on the UI layer and CMF + PSO architecture.
- [x] Create the authoritative migration plan document for PrismataSDK.
- [x] Create a repo-level migration scaffold for the SDK package layout.
- [x] Establish core CMF envelope and PSO builder primitives.
- [x] Establish object registry contracts for runtime registration.
- [x] Implement schema specification and rule loader contracts.
- [x] Implement manifest loader contracts for module and root manifests.
- [x] Implement the registry-driven CMF + PSO loader pipeline for runtime object registration.
- [x] Create UI framework, pane, and menu runtime contracts.
- [x] Implement UI framework composition and menu route resolution logic for the migrated runtime.
- [x] Extend framework routing for split-pane, multi-pane, and grid-pane layouts beyond the initial route-table scaffold.
- [x] Add slot-based framework route resolution for split/grid layouts with pane membership validation.
- [x] Add initial migration verification tests for core CMF, schema, manifest, registry, UI composition, and UI routing behavior.
- [x] Validate the migration scaffold with pytest in the workspace virtual environment (30 passing tests).
- [x] Move operational version/source-path scripts from PrismataCore validators into PrismataSDK core ops for SDK-local migration operations.
- [x] Align schema loading references to use /PrismataCore/canonical for canonical schema source.
- [x] Define canonical schema validation contracts for pane, menu, border, chroma, and framework objects beyond the current scaffold.
- [x] Expand the schema loader to support richer canonical validation and rule semantics for UI objects.
- [x] Define and implement explicit UI gate acceptance criteria for framework loading, pane location resolution, and menu routing before colour work.
- [x] Expand automated tests for loader correctness, rule validation, rendering, and framework routing.
- [x] Add multi-coloured pane rendering behavior and role-based colour resolution.
- [x] Add border-pattern resolution and chromascheme application flow in the pane runtime.
- [x] Populate `examples/registry` with initial exemplar objects (panes, menus, colour-schemes, colour-roles, chromaschemes, headers).
- [x] Align example object references to use /PrismataSDK/examples/registry as the migration reference set.
- [x] Add tests to consume `examples/registry` objects and validate CMF -> PSO conversion.
- [x] Add wrapped-archive review corpus tooling to inventory CMF artifacts, classify Core/SDK/Corp ownership, and emit a compatibility matrix for staged migration review.
- [x] Add staged migration corpus assembly tooling that routes wrapped artifacts into Core/SDK/Corp/Archive lanes and emits compatibility-gap reports for integration review.

## Incomplete

- [ ] Add preview engine integration for pane rendering, borders, and chroma composition.
- [ ] Add tenant override loading and resolution for panes, menus, borders, chroma, and frameworks.
- [ ] Add CLI commands for validate, build, preview, list, and inspect using CMF + PSO.
- [ ] Add examples for panes, menus, chroma, borders, and UI frameworks that match the migrated architecture.
- [ ] Add app migration tasks for Vile, Vise, and Universe integration.
- [ ] Review and resolve the 313 staged compatibility gaps (deprecated, historical, quarantine-only, and NeedsReview items).
- [ ] Approve PrismataCore-owned schema/law candidates and PrismataCorp-owned tenant/archive/policy candidates.
- [ ] Reconstruct approved legacy behavior through current canonical schemas, manifests, CMF-to-PSO loading, and SDK runtime contracts.
- [ ] Integrate the approved staged candidates into PrismataCore, PrismataSDK, and PrismataCorp.

## Execution Notes

- Repository instruction index: `.github/copilot-instructions.d/index.md`
- Architectural authority: *sibling* **PrismataCore** `evolution/kadd/`
- Developer guide: `docs/guides/prismata.sdk.dev-guide.md`
<<<<<<< HEAD:.github/checklists/prismatasdk-migration-checklist.md
- Hello_UDI plan: `evolution/milestones/hello-udi/hello-udi.milestone-plan.yaml`

- Source of truth: `.github/PrismataSDK-migration-plan.md`
=======
- Hello_UDI plan: `evolution/milestones/hello-udi.milestone-plan.yaml`
- Source of truth: `docs/plans/prismata-migration.plan.md`
>>>>>>> main:docs/plans/checklists/prismata-migration.checklist.md
- Execution tracker: this checklist should be updated as each migration phase is completed.
- Canonical schema source: *sibling* **PrismataCore** `canonical/core.schemas`
- Example reference source: `examples/registry`
- UI-first gate: framework loader + pane resolution + menu routing must remain complete and validated before chroma/border/ANSI work proceeds.
- Breaking changes remain acceptable and expected until migration is complete.
- Wrapped archive status: 791 artifacts inventoried, 505 review candidates staged, 286 ArchiveOnly workspace/runtime artifacts retained as quarantine-only report entries, 313 compatibility gaps open, and zero invalid or missing wrapped sources.
- Archive review implementation: PrismataSDK PR #3; staging is review evidence and remains non-canonical until approved and integrated.
