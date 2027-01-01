# Hello-UDI README

```yaml
udi: prismatasdk.hello-udi.readme.first
version: 1.0.1
source:
  created-by: Principal
  created-date: 2026-12-31
  last-modified-by: Principal
  last-modified-date: 2027-01-01
  path: apps/hello_udi_app/hello-udi.readme.md
app-version: 1.2.0
```

---

## Overview

A first-class reference application for the Prismata ecosystem

**Status:** MVP/MVI validation and development
**Role:** Reference application, capability showcase, and integration conformance exemplar
**Ecosystem:** PrismataCore · PrismataSDK · Prismata applications

Hello-UDI is a deliberately minimal, first-class Prismata application. It demonstrates how an ordinary application discovers, composes, and invokes capabilities through the same public interfaces available to every other Prismata application.

Hello-UDI is not a privileged test harness, a special-case UI implementation, or a substitute for shared framework functionality. It is a living reference implementation of the Prismata MVP/MVI model.

Its implementation remains small even as the number of supported demonstrations grows.

> **Core principle:** Hello-UDI may grow in what it demonstrates, but MUST NOT grow in framework functionality that it implements.

## Purpose

Hello-UDI exists to:

1. **Demonstrate** reusable PrismataSDK UI capabilities through realistic application workflows.
2. **Validate** UDI discovery, capability resolution, routing, and UI composition across architectural boundaries.
3. **Protect** against regressions through conformance, non-conformance, and integration scenarios.
4. **Document** how other Prismata applications can consume the same public contracts.
5. **Expose** gaps in shared infrastructure rather than hiding them behind application-local workarounds.

Hello-UDI is valuable as a working application, not because it contains unique product features, but because its behavior is reproducible by any conforming Prismata application.

## Architectural position

| Layer | Responsibility |
| --- | --- |
| **PrismataCore** | Foundational UDI, registry, validation, and capability mechanisms as defined by their public contracts. |
| **PrismataSDK** | Reusable application-facing APIs, UI framework components, rendering and integration interfaces. |
| **Hello-UDI** | Declarative example configuration, ordinary application entry point, example content, and validation scenarios. |
| **Other Prismata applications** | Consume the same public framework capabilities, without any disadvantage relative to Hello-UDI. |

Exact module boundaries and entry points must be confirmed against the current implementation; this README defines the intended application contract, not an assertion that every capability is already complete.

## HUDI-001: Application Parity and Minimalism

**Status:** Proposed architectural invariant, pending formal adoption.

The following normative requirements govern Hello-UDI:

1. **Public interface parity.** Hello-UDI **MUST** use only framework interfaces available to every other Prismata application. It **MUST NOT** receive privileged access, hidden hooks, application-specific routing exceptions, or special framework treatment.
2. **Minimal implementation.** Hello-UDI **MUST** remain intentionally minimal. It **MUST NOT** contain unique UI designer code, a private renderer, custom layout engine, or local implementations of shared UI capabilities.
3. **Registry-driven composition.** Hello-UDI **MUST** resolve supported UI objects through the same public registries and schemas as other applications. Demonstration-specific data and registry fixtures are permitted; demonstration-specific framework behavior is not.
4. **Framework ownership.** Missing general-purpose functionality **MUST** be implemented in the appropriate shared layer, not patched into Hello-UDI.
5. **Reproducibility.** Any demonstrated behavior **MUST** be reproducible in another Prismata application using the same public interfaces and equivalent configuration.
6. **Independent validation.** Tests **MUST** distinguish framework behavior from Hello-UDI fixture setup and application orchestration.

### Allowed in Hello-UDI

- Ordinary application bootstrap and entry point
- Declarative UI composition and configuration
- Example registry objects and demonstration content
- Public capability invocation and user workflows
- Example fixtures and application-level test scenarios
- Documentation showing how to reproduce a demonstration elsewhere

### Not allowed in Hello-UDI

- Privileged framework or registry access
- Hello-UDI-only UI designer code
- Hardcoded border drawing or raw ANSI styling in application logic
- Application-specific pane geometry or rendering algorithms
- Private capability resolution shortcuts
- Local workarounds for missing shared framework functionality

**Parity test:** Can another Prismata application reproduce this behaviour with the same public APIs and equivalent registry objects? If not, the design must be reviewed before promotion.

## Demonstration catalogue

Hello-UDI should offer small, independently selectable scenarios rather than a large custom application UI.

| Scenario | Intended demonstration | Validation focus |
| --- | --- | --- |
| UDI resolution | Resolve registered UDI references | Valid, missing, malformed, and ambiguous references |
| Capability routing | Discover and invoke a capability | Successful dispatch and deterministic failure |
| Registry borders | Select a registered border object | Changing registry data changes the rendered border |
| Colour and themes | Render registered colour definitions | Supported colour output and predictable monochrome fallback |
| Pane composition | Compose and switch panes | Pane ownership, focus, geometry, and resizing |
| Menu and input | Render controls in an owning pane | Pane-relative positioning and correct focus routing |
| Error diagnostics | Display resolution and rendering failures | Clear, stable, actionable diagnostics |

These are **target validation scenarios**, not claims that every scenario currently passes.

## UI framework requirements

### Registered borders

The example registry should include representative border objects. Pane configuration references these objects; the shared renderer draws them. A missing or invalid reference must produce a deterministic diagnostic or documented fallback. Changing a registered border definition must not require modifying application source.

### Terminal colours

Colour values belong in declarative configuration or shared theme definitions. The renderer is responsible for terminal-specific encoding and capability handling. Hello-UDI must not directly embed ANSI escape sequences for application styling. Tests should separate generated output checks from visual verification in an actual terminal.

### Active-pane-relative layout

Menus and input controls belong to panes, not absolute terminal coordinates. The shared layout and focus systems determine their location and interaction target. Switching, moving, or resizing panes must preserve the intended ownership and positioning of their controls.

## Validation strategy

Every new PrismataSDK UI capability intended for general application use should have:

1. A documented public contract.
2. A minimal Hello-UDI demonstration using that contract.
3. Positive conformance tests.
4. Negative and boundary tests.
5. An equivalent-consumer parity test, where practical.
6. A clear distinction between automated checks and terminal-specific manual verification.

A demonstration alone does not prove conformance. A passing automated test alone does not prove correct visual rendering in all terminals.

### Minimum acceptance checklist

The active MVP/MVI acceptance checklist resides in `docs/hello-udi/mvp-checklist.md` within the PrismataSDK root folder.

## Development workflow

For each proposed UI capability:

1. **Define:** Document the public interface, registry shape, and expected behavior.
2. **Implement:** Add the reusable functionality to its rightful shared layer.
3. **Demonstrate:** Add only the minimum declarative fixture and application orchestration to Hello-UDI.
4. **Test:** Run conformance, negative, integration, and parity checks.
5. **Review:** Confirm that no application-only framework logic was introduced.
6. **Promote:** Mark the capability stable only after its acceptance criteria are met.

A capability may remain experimental while demonstrated. Hello-UDI must not imply stability merely by displaying it.

## Running Hello-UDI

The precise installation and launch commands depend on the checked-in project structure and are intentionally not invented here.

Before publishing this README in the application repository, populate and verify:

- Supported Python/runtime and terminal versions
- Required PrismataCore and PrismataSDK revisions
- Dependency installation command
- Hello-UDI launch command
- Example registry/configuration location
- Automated test command
- Manual colour and pane verification procedure

## Repository organization

Hello-UDI should follow the applicable Prismata repository conventions, including a required `tests/` directory. Conformance, non-conformance, and exploratory scenarios can be separated under `tests/` as appropriate. Registry fixtures and example configurations should remain distinct from shared framework implementation.

No directory layout in this document overrides the actual repository structure or the current canonical scaffold.

## Contribution rules

Changes to Hello-UDI should be rejected or redirected when they:

- Introduce behavior available only to Hello-UDI.
- Implement reusable UI logic inside the application.
- Bypass public UDI, registry, or capability contracts.
- Add a demonstration without a corresponding validation plan.
- Conceal a shared framework defect with an application-local workaround.

Changes that add small, declarative examples and stronger regression coverage are encouraged.

## Relationship to Vise and other applications

Vise, Vile, and future Prismata applications are peers of Hello-UDI as framework consumers. Hello-UDI may precede them as a validation target, but it must never gain superior framework access. Its success is meaningful only if its demonstrated capabilities are available to those applications on equal terms.

## Project maturity

Hello-UDI is an evolving reference application. Current implementation status, supported demonstrations, and validated environments should be recorded from actual test evidence. Proposed architectural requirements in this README must not be mistaken for completed implementation or adopted governance policy.

## Guiding statement

**Hello-UDI is a first-class Prismata application whose unique responsibility is to prove that no special application privileges are necessary.**
