# Hello_UDI Implementation Instructions

The Hello_UDI plan is `evolution/milestones/hello-udi/hello-udi.milestone-plan.yaml`.
It is the sequencing and acceptance reference for the SDK vertical slice.

## Active Sequence

- M0-M11: complete in the milestone plan
- Post-milestone P0 hardening: validate registry discovery, canonical object
  references, border/colour rendering, and pane-owned focus/layout before Vise.

Do not bypass manifest, capability, framework, menu, or pane ownership boundaries
when extending the runtime.

## Structural Path

```text
Manifest
  -> Capability
  -> Framework
  -> Menu
  -> Pane
  -> Functional Output
  -> Rendered Presentation
```

## Rules

- Every artifact used by Hello_UDI must be CMF-enveloped and UDI-compliant.
- Runtime objects must derive from validated Core definitions.
- Menu items resolve capabilities and target panes.
- Capabilities emit functional output, not presentation instructions.
- Pane injectors place output; renderers present it.
- Structural acceptance remains independent of styling; P0 hardening may cover
  deterministic border, colour, and focus behavior once the structural path is
  preserved.
