# Hello-UDI MVP/MVI Architectural Review (Updated)

**Date:** 2027-01-01  
**Scope:** Post-remediation review of Hello-UDI runtime, registry composition, and conformance coverage in PrismataSDK.

## A. Implementation Inventory

| Component | Responsibility | Primary Files | Current State |
|---|---|---|---|
| Manifest discovery and capability declaration | Defines module, framework/menu links, capability set | `examples/manifests/hello_udi/manifest.yaml` | **Implemented and validated** |
| Shared registry discovery/resolution | Loads CMF objects by UDI/id/kind for runtime composition | `core/registry.py`, `ui/runtime.py` | **Implemented and validated** |
| Capability registry and routing | Registers capabilities, resolves by UDI, enforces uniqueness | `capabilities/registry.py`, `ui/runtime.py` | **Implemented and validated** |
| UI framework composition | Derives pane/menu routing from canonical bindings | `ui/frameworks.py`, `ui/runtime.py` | **Implemented and validated** |
| Menu and menu-item loading | Canonical `inject_into_pane`; deterministic routing fields | `ui/menus.py`, `examples/registry/menu.d/hello-udi.menu.object.yaml` | **Implemented and validated** |
| Border rendering | Resolves border pattern objects from registry; deterministic fallback diagnostics | `ui/runtime.py`, `core/border.py`, `examples/registry/border-pattern.d/*.yaml` | **Implemented and validated** |
| Terminal colour policy | Centralized colour mode handling with deterministic fallback | `ui/runtime.py`, `ui/terminal.py`, `tests/test_terminal_rendering.py` | **Implemented and validated** |
| Pane-relative layout and input focus | Active pane + single active input target; pane-local to terminal region mapping | `ui/runtime.py`, `tests/test_hello_udi_runtime.py` | **Implemented and validated** |
| Canonical docs and artifact placement | Migrated Hello-UDI milestone and registry objects to canonical locations | `evolution/milestones/hello-udi/hello-udi.milestone-plan.yaml`, `.github/copilot-instructions*.md` | **Implemented and validated** |

## B. Findings

| Finding ID | Severity | Repository | Files / Symbols | Current Behavior | Expected Behavior | Evidence | Architectural Impact |
|---|---|---|---|---|---|---|---|
| HUDI-F001 | High | PrismataSDK | `ui/runtime.py::select`, menu registry objects | Runtime had hardcoded quit path and menu-item schema conflict risk | Quit should be represented by canonical capability-backed menu item | Quit now declared as `prismata.example.capability.hello_udi_quit`; runtime routes by menu item action | Removes app-level hardcoding and restores schema-aligned control flow |
| HUDI-F002 | High | PrismataSDK | `core/registry.py`, `ui/runtime.py` | Runtime composition previously relied on direct/manual loading paths | Runtime should compose via shared registry discovery and typed resolution | `RegistryLoader.discover` + `resolve_payload(expected_kind)` integrated in runtime load path | Strengthens reuse and reduces drift from framework architecture |
| HUDI-F003 | Medium | PrismataSDK | `ui/frameworks.py`, `ui/menus.py` | Legacy/competing route fields could coexist with canonical fields | Route authority should be singular and deterministic | Non-canonical `content.menu_routes` and `target_pane` rejected | Prevents ambiguous routing and hidden precedence bugs |
| HUDI-F004 | Medium | PrismataSDK | `ui/runtime.py` | Focus semantics previously allowed ambiguous multi-target behavior | One active pane and one active input target | Focus and input region tests now enforce single active target | Enables deterministic pane-relative interaction behavior |
| HUDI-F005 | Medium | PrismataSDK | milestone and instruction docs | Canonical Hello-UDI milestone/document paths were inconsistent | Single canonical path/folder should be authoritative | References now aligned to `evolution/milestones/hello-udi/hello-udi.milestone-plan.yaml` | Prevents plan drift and migration tracking confusion |

## C. Proposed Changes (Residual)

| Change ID | Owner | Files/Modules | Proposed Implementation | Dependencies | Risks | Acceptance Criteria |
|---|---|---|---|---|---|---|
| HUDI-C001 | PrismataSDK UI framework | `ui/menus.py`, canonical menu-item contract usage sites | Add explicit loader validation requiring `capability` on all executable menu items (including control actions) | Existing menu fixtures remain canonical | Could require fixture updates in non-Hello examples | Non-canonical menu payloads fail with deterministic error |
| HUDI-C002 | PrismataSDK docs/checklists | `.github/checklists/prismatasdk-migration-checklist.md`, milestone notes | Reconcile milestone “completed” statements with post-milestone hardening already merged | None | Documentation-only drift risk | Checklist and milestone narrative match observed architecture |
| HUDI-C003 | PrismataSDK tests | `tests/*hello_udi*`, `tests/test_registry_loader_pipeline.py` | Expand negative tests for ambiguous/duplicate UDI discovery and malformed capability envelopes | Current loader/resolver behavior | Low | Deterministic failure assertions for malformed registry inputs |

## D. Dependency-Ordered Implementation Plan

| Priority | Work Item | Prerequisites |
|---|---|---|
| **P0** | Enforce capability presence for executable menu items (HUDI-C001) | None |
| **P0** | Keep runtime quit behavior capability-backed and menu-driven (already implemented baseline) | None |
| **P1** | Align migration checklist/milestone narrative (HUDI-C002) | P0 behavior finalized |
| **P1** | Add deeper non-conformance tests for registry ambiguity/malformed objects (HUDI-C003) | P0 loader contracts finalized |
| **P2** | Broader terminal-compatibility manual matrix for colour fallback | P0/P1 complete |

## E. Test Plan

### Conformance (Automated)

| Area | Test Intent | Current Coverage |
|---|---|---|
| UDI + capability routing | Valid capability resolution and execution routing | `tests/test_capability_resolution.py`, `tests/test_hello_udi_runtime.py` |
| Registry-driven UI | Framework/menu/pane object discovery and kind-checked resolution | `tests/test_registry_loader_pipeline.py`, `tests/test_ui_framework_composition.py` |
| Border rendering | Registered border resolution + deterministic fallback diagnostics | `tests/test_hello_udi_runtime.py`, `tests/test_pane_colour_rendering.py` |
| Terminal rendering | Colour mode policy and fallback behavior | `tests/test_terminal_rendering.py` |
| Pane layout/focus | Active pane/input target semantics and pane-relative regions | `tests/test_hello_udi_runtime.py` |

### Non-Conformance (Automated)

| Area | Required Negative Cases |
|---|---|
| UDI resolution | Missing/unknown capability UDI, duplicate capability UDI registration |
| Menu contracts | Reject non-canonical `target_pane`; reject competing route declarations |
| Framework routing | Reject legacy `menu_routes` configuration input |
| Registry payloads | Kind mismatch and ambiguous discovery rejection |

### Manual Integration Verification

| Area | Manual Check |
|---|---|
| Terminal colour | Validate supported vs unsupported colour modes in representative terminals |
| Interactive pane behavior | Verify menu/input movement after pane switch and resize in live session |

## F. Architectural Decision Points

| Decision ID | Question | Status |
|---|---|---|
| ADP-001 | Should quit remain a direct runtime key special-case or be capability-backed? | **Resolved:** capability-backed (`prismata.example.capability.hello_udi_quit`) |
| ADP-002 | Should route authority come from framework `pane_bindings` only? | **Resolved:** yes; `menu_routes` input rejected |
| ADP-003 | Should canonical path migration use compatibility shims? | **Resolved:** no shims; immediate canonical move |

## MVP/MVI Validation Summary

| Category | Status |
|---|---|
| Implemented and validated | UDI discovery/resolution, capability routing, registry-driven framework composition, border registry usage, pane-relative focus/layout, deterministic diagnostics |
| Implemented but unvalidated | Cross-terminal colour behavior matrix beyond current automated coverage |
| Partially implemented | Strict global loader contract for capability-required executable menu items |
| Missing | None required for MVP/MVI baseline confidence |
| Unnecessary for MVP/MVI | Compatibility layers for legacy paths and pre-canonical route aliases |
