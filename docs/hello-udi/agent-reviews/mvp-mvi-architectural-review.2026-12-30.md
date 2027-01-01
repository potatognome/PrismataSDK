# Hello-UDI MVP/MVI Architectural Review and Improvement Proposal

```yaml
udi: prismatasdk.hello-udi.reviews.2026-12-30
version: 1.0.1
source:
  created-by: Principal
  created-date: 2026-12-30
  last-modified-by: Principal
  last-modified-date: 2026-12-31
  path: docs/hello-udi/agent-reviews/mvp-mvi-architectural-review.2026-12-30.md
```

---

## Scope

This review evaluates the existing Hello-UDI implementation and proposes targeted improvements that strengthen its role as the reference implementation for the Prismata MVP/MVI architecture.

The review is audit-only. It does not modify implementation code.

Evidence comes from the local PrismataSDK checkout and the sibling PrismataCore checkout. PrismataCore's canonical schemas are treated as the authority for CMF object structure; PrismataSDK remains responsible for loading, resolution, composition, execution, rendering, and runtime behavior.

## A. Implementation Inventory

| Component | Current responsibility | Evidence |
|---|---|---|
| `apps/hello_udi_app/entrypoint.py` | Starts `HelloUDIRuntimeEngine` directly. | `apps/hello_udi_app/entrypoint.py:10-14` |
| `ui/runtime.py` | Loads framework, panes, menu, and capability from fixed files; handles the menu loop; injects output; renders two panes. | `ui/runtime.py:103-126`, `ui/runtime.py:176-225` |
| `ui/frameworks.py` | Defines framework composition and route resolution, including slot routes such as `slot:left`. | `ui/frameworks.py:49-57`, `ui/frameworks.py:77-106` |
| `ui/panes.py` | Defines pane loading, pane location resolution, and pane frame rendering. | `ui/panes.py:85-164`, `ui/panes.py:266-334` |
| `ui/menus.py` | Defines menu item parsing and routing, including `action`, `capability`, and `target_pane`. | `ui/menus.py:41-76` |
| `capabilities/registry.py` | Provides capability registration, UDI lookup, and manifest-aware resolution. | `capabilities/registry.py:80-124` |
| `core/cmf.py` | Loads CMF envelopes and builds plain-dict PSO runtime objects marked with `__pso__`. | `core/cmf.py:37-68` |
| `core/manifests.py` | Loads and discovers manifests and extracts declared capability UDIs. | `core/manifests.py:24-87` |
| `core/registry.py` | Indexes typed registry entries and builds PSO objects from CMF payloads. | `core/registry.py:10-81` |
| `core/schemas.py` | Resolves a canonical schema root and validates a limited SDK schema representation. File loading is JSON-only. | `core/schemas.py:31-116` |
| `examples/registry/border-pattern.d/` | Contains CMF-wrapped `single-line` and `double-line` border definitions with glyph maps. | `examples/registry/border-pattern.d/*.yaml` |
| `examples/registry/colour-scheme.d/` | Contains the default CMF-wrapped terminal colour scheme. | `examples/registry/colour-scheme.d/default.colour-scheme.object.yaml:27-51` |
| `examples/registry/ui-framework.d/` | Contains framework exemplars and pane/menu bindings. | `examples/registry/ui-framework.d/*.yaml` |
| PrismataCore canonical schemas | Defines pane, menu, menu-item, ui-framework, border-pattern, and colour-scheme contracts. | `PrismataCore/canonical/object.schemas/*.schema.yaml` |

### Existing runtime flow

The implemented flow is:

```text
fixed SDK example paths
  -> UIFrameworkLoader / PaneLoader / MenuLoader / Capability.load_from_file
  -> HelloUDIRuntimeEngine menu selection
  -> HelloUDICapability.execute
  -> PaneOutputInjector
  -> pane-local history
  -> PaneRuntime.render_frame
  -> plain terminal text
```

The reusable infrastructure's intended flow is broader:

```text
manifest
  -> capability registry and resolver
  -> framework composition
  -> menu and target-pane resolution
  -> capability invocation
  -> functional output
  -> pane injection
  -> renderer
```

### Existing validation coverage

| Area | Existing coverage | Status |
|---|---|---|
| CMF loading | Required envelope fields and basic PSO construction | Implemented and tested |
| Capability registry | Registration, UDI resolution, missing capability, duplicate name | Implemented and tested in isolation |
| Hello-UDI execution | Ordered context, basic output, left/right routing, quit | Implemented and tested |
| Pane output injection | Other pane state is preserved | Implemented and tested |
| Framework routing | Direct route, split slot, grid slot, invalid slot target | Implemented and tested |
| Pane geometry | Fixed, relative, and split coordinate calculation | Implemented and tested in isolation |
| Border rendering | ASCII/character frame generation and direct `BorderSpec` application | Implemented and tested in isolation |
| Colour role resolution | Semantic role to hex palette resolution | Implemented and tested in isolation |
| Terminal colour emission | No ANSI output path or terminal capability test found | Unvalidated/missing |
| Focus/input layout | No explicit focus or pane-relative input model found | Missing |
| Hello-UDI registry conformance | No end-to-end manifest/UDI/schema-conformance path found | Unvalidated |

## B. Findings

### B.1 Findings table

| ID | Severity | Repository | Paths and symbols | Current behavior | Expected behavior | Supporting evidence | Architectural impact |
|---|---|---|---|---|---|---|---|
| **F-001** | High | PrismataSDK | `ui/runtime.py:HelloUDIRuntimeEngine._load` | Hello-UDI discovery is hardcoded to `two_pane.yaml`, `lh_test_pane.yaml`, `rh_test_pane.yaml`, `test_menu.yaml`, and `hello_udi.yaml`. | Resolve framework, panes, menu, manifest, and capability through registry entries and UDIs. | `ui/runtime.py:103-126` | The example claims UDI/registry architecture but does not demonstrate a complete registry-discovery path. |
| **F-002** | High | PrismataSDK | `ui/runtime.py:select`; `capabilities/registry.py:CapabilityResolver` | The capability file is loaded, but invocation bypasses `CapabilityRegistry` and `CapabilityResolver` by calling `HelloUDICapability.execute` directly. | Resolve the menu-referenced capability through the manifest declaration and invoke its registered execution handler. | `ui/runtime.py:125`, `ui/runtime.py:198-218`; `capabilities/registry.py:111-124` | Capability routing exists but is not validated in the Hello-UDI reference path. |
| **F-003** | High | PrismataSDK | `ui/runtime.py:render` | Runtime hardcodes left and right pane UDIs, widths, render order, and active menu ownership. | Framework composition should own pane membership, ordering, route targets, and layout. | `ui/runtime.py:222-249`; `ui/frameworks.py:49-70` | The demo demonstrates one layout rather than reusable dynamic composition. |
| **F-004 / UI-001** | High | PrismataSDK | `ui/panes.py:render_frame`; `ui/panes.py:apply_border`; border registry objects | Border registry objects contain glyph maps, but `render_frame` uses an internal fixed map for `single-line` and `double-line`. | Resolve a pane's border reference to a registered object and render from that object's `content.glyphs`. Missing or invalid references must produce deterministic diagnostics. | Registry: `examples/registry/border-pattern.d/single-line.border-pattern.object.yaml:26-38`; renderer: `ui/panes.py:115-134`; fallback: `ui/panes.py:134` | Borders look hardcoded because the active render path is hardcoded. |
| **F-005 / UI-002** | High | PrismataSDK | `ui/runtime.py:_load_default_chroma`; `ui/panes.py:render_frame` | Registry `ansi:rgb(...)` values are converted to hex and stored as resolved metadata, but the frame renderer emits plain strings and performs no terminal capability check. | A shared terminal renderer should resolve foreground/background/style, emit ANSI only when supported/configured, and use a predictable monochrome fallback. | Conversion: `ui/runtime.py:136-162`; plain frame output: `ui/panes.py:149-164`; palette source: `examples/registry/colour-scheme.d/default.colour-scheme.object.yaml:27-51` | This directly explains why colour data exists without visible terminal colour. |
| **F-006 / UI-003** | High | PrismataSDK | `ui/runtime.py:_terminal_layout/render`; `ui/panes.py:resolve_pane_location` | A pane location resolver exists but is not integrated with Hello-UDI. Runtime layout uses fixed pane constants and an `active_menu_pane` variable. | Each pane owns a region; focus selects the active pane; menus and inputs render in their owning pane's local coordinate context. | Resolver: `ui/panes.py:298-334`; resolver use limited to tests: `tests/test_ui_gate_acceptance.py:37-50`; fixed runtime IDs: `ui/runtime.py:222-249` | Pane ownership, focus, and layout topology are coupled incorrectly. |
| **F-007** | Medium | PrismataSDK | `core/schemas.py:SchemaLoader.load_from_file` | Canonical schema loading uses `json.loads`, while PrismataCore canonical object schemas are YAML envelopes. | Load and validate canonical YAML schemas, including content schema fields and richer rule semantics. | `core/schemas.py:45-50`; `PrismataCore/canonical/object.schemas/pane.schema.yaml`; `PrismataCore/canonical/object.schemas/ui-framework.schema.yaml` | The SDK can test synthetic JSON schemas but does not prove actual PrismataCore schema consumption. |
| **F-008** | Medium | PrismataSDK | `examples/registry/ui-framework.d/default.ui-framework.object.yaml` | The UI-framework example has a framework-like UDI/path but declares `kind: menu`. | Registry exemplars must have internally consistent `kind`, UDI, and content. | `examples/registry/ui-framework.d/default.ui-framework.object.yaml:1-3` | A misleading reference example weakens conformance and registry quality checks. |
| **F-009** | Medium | PrismataSDK | `ui/menus.py:MenuItem`; Hello-UDI menu examples; PrismataCore menu-item schema | SDK and Hello-UDI use `target_pane`; the canonical menu-item field is `inject_into_pane`. | Either adopt `inject_into_pane` directly or provide one explicit documented compatibility adapter owned by the SDK. | `ui/menus.py:15,68`; `examples/registry/menus/test_menu.yaml:22,29`; `PrismataCore/canonical/object.schemas/menu-item.schema.yaml:50-55` | Field drift obscures canonical schema conformance. |
| **F-010** | Medium | PrismataSDK | `ui/runtime.py:_load`; `examples` demos | Palette and registry loading helpers are duplicated between Hello-UDI and example scripts. | Reuse one typed registry-discovery and object-resolution service. | `ui/runtime.py:136-162`; `examples/simple_pane_demo.py:32-86` | Parallel loaders invite divergent behavior and diagnostics. |
| **F-011** | Medium | PrismataSDK | `core/registry.py:ObjectRegistry`; `CapabilityRegistry` | `CapabilityRegistry.resolve` supports exact/UDI lookup, but duplicate UDI detection is not implemented independently of registry name. | Enforce deterministic unique identity across both registry names and UDIs. | `capabilities/registry.py:80-105` | Ambiguous UDI resolution cannot currently be diagnosed as an explicit conformance error. |
| **F-012** | Medium | PrismataSDK | `ui/runtime.py:PaneOutputInjector` and pane histories | `pane_states` accepts a target UDI without verifying membership in the loaded framework; the history dictionary grows without bounds. | Validate target-pane membership before injection and define deterministic history retention behavior. | `ui/runtime.py:72-79`, `ui/runtime.py:165-170` | Invalid targets and unbounded history can corrupt long-running demos. |
| **F-013** | Medium | PrismataSDK | tests | Existing tests prioritize happy paths and direct unit contracts; no complete non-conformance suite exists for missing border/color objects, invalid focus, or terminal fallback. | Add deterministic conformance, negative, and integration tests around every claimed MVP/MVI contract. | `tests/test_hello_udi_runtime.py`; `tests/test_pane_colour_rendering.py`; `tests/test_ui_gate_acceptance.py`; `tests/test_capability_resolution.py` | Success remains dependent on untested assumptions. |

### B.2 MVP/MVI validation matrix

| Requirement | Status | Assessment |
|---|---|---|
| UDI discovery and resolution | **Partially implemented** | UDI fields and isolated resolution exist; Hello-UDI runtime loads fixed files. |
| Capability registration and routing | **Implemented but unvalidated in runtime** | Registry/resolver exists, but Hello-UDI bypasses it. |
| Separation of application and framework responsibilities | **Partially implemented** | Framework and pane primitives exist, but Hello-UDI still owns topology-specific behavior. |
| Registry-driven configuration | **Partially implemented** | Objects exist, but active runtime integration is incomplete. |
| Dynamic UI composition | **Partially implemented** | Slot routing is reusable; Hello-UDI renderer remains fixed to two named panes. |
| Pane management and injection | **Implemented and validated for the basic case** | Output can be injected and retained independently per pane. |
| Reusable framework interfaces | **Implemented but partially applied** | Interfaces exist but Hello-UDI is not a complete consumer. |
| Deterministic error handling | **Partially implemented** | Unknown and non-executable menu selections are handled; registry/schema errors are inconsistent. |
| Registry-driven borders | **Partially implemented** | Objects exist, direct specs can be applied, active renderer uses built-in glyphs. |
| Terminal colour rendering | **Partially implemented** | Role/palette resolution exists; ANSI rendering does not. |
| Active-pane-relative layout | **Partially implemented** | Coordinate resolver exists but is not integrated into the runtime. |
| Focus ownership and transitions | **Missing** | No separate focus/input abstraction found. |

## C. Proposed Changes

### C.1 Change table

| Change ID | Architectural owner | Files or modules affected | Proposed implementation | Dependencies | Risks | Acceptance criteria |
|---|---|---|---|---|---|---|
| **C-001** | PrismataSDK registry/runtime | `ui/runtime.py`, `core/registry.py`, `core/manifests.py` | Discover Hello-UDI from a manifest and UDI-indexed registry entries; remove fixed runtime filenames. | None | Changes startup wiring. | Hello-UDI boots from a manifest and resolves framework/menu/pane/capability objects by UDI without hardcoded artifact paths. |
| **C-002** | PrismataSDK capability layer | `capabilities/registry.py`, `ui/runtime.py` | Route menu capability invocation through manifest validation, registry lookup, and a registered handler; detect missing, undeclared, duplicate, or ambiguous identity. | C-001 | Requires separating capability identity from Python handler registration. | Every execution is traceable from menu item to manifest declaration to resolved handler and functional output. |
| **C-003** | PrismataSDK UI framework | `ui/frameworks.py`, `ui/runtime.py` | Make framework composition authoritative for pane membership, route targets, menu bindings, render order, and geometry. Remove hardcoded left/right UDIs. | C-001 | May change layout behavior. | A valid arbitrary framework can be composed and rendered without Hello-UDI code changes. |
| **C-004 (UI-001)** | PrismataSDK UI registry/renderer | `core/border.py`, `ui/panes.py`, registry resolution service | Resolve border pattern references to registry objects; render object glyphs; validate shape; emit deterministic diagnostics for missing/invalid refs. | C-001, C-003 | Glyph width complexity for Unicode or multi-character edges. | Editing a border registry object changes pane output without application code changes. |
| **C-005 (UI-002)** | PrismataSDK terminal renderer | `core/chroma.py`, `ui/panes.py`, renderer module, runtime bootstrap | Centralize role/color resolution and terminal emission; model `ansi`, `limited`, and `monochrome` modes; detect/configure terminal capability; retain deterministic token-level tests. | C-003 | Terminal behavior varies across environments. | Supported mode emits correct ANSI; unsupported/disabled mode is visibly mono and emits no control sequences. |
| **C-006 (UI-003)** | PrismataSDK UI framework | `ui/panes.py`, `ui/frameworks.py`, `ui/runtime.py`, menu/input modules | Introduce explicit pane regions and focus state. Convert pane-local menu/input coordinates to terminal coordinates only at render time. Integrate `resolve_pane_location` into the live path. | C-003 | Requires a small shared state model. | Focus switches and pane resize/move update menu and input ownership and placement deterministically. |
| **C-007** | PrismataSDK schema loader, consuming PrismataCore contracts | `core/schemas.py`, schema integration tests | Parse canonical YAML envelopes and validate their `content` definitions; avoid re-declaring canonical schemas in SDK. | Can run in parallel with C-001 | Schema format complexity. | Real PrismataCore YAML schemas load and reject invalid SDK objects. |
| **C-008** | PrismataSDK examples | `examples/registry/*`, loader adapters | Correct inconsistent kinds, align menu injection fields, and make Hello-UDI use the same registry conventions as reusable examples. | C-001 | Compatibility decisions required. | The example registry passes kind/UDI/reference consistency checks. |
| **C-009** | PrismataSDK tests | `tests/` and reusable fixtures | Add deterministic conformance/non-conformance tests plus terminal-specific manual matrix. | C-001-C-008 | Test maintenance if behavior is underspecified. | Every claimed MVP/MVI behavior has at least one positive and one negative deterministic test. |

### C.2 Ownership rationale

| Concern | Owner | Rationale |
|---|---|---|
| Canonical pane/menu/border/colour definitions | PrismataCore | Core owns identity, schemas, laws, and structure. |
| UDI and CMF semantics | PrismataCore, consumed by PrismataSDK | SDK must not redefine canonical envelope/schema rules. |
| Manifest/registry/object resolution | PrismataSDK | SDK owns loading, indexing, composition, and runtime discovery. |
| Capability invocation routing | PrismataSDK capability runtime | Menu activation and handler invocation are SDK behavior, not application behavior. |
| Framework topology and pane geometry | PrismataSDK UI framework | UI frameworks own presentation topology. |
| Pane output injection | PrismataSDK UI runtime | Injection is a runtime routing operation, not capability behavior. |
| Border glyph rendering | PrismataSDK UI renderer | Border objects define glyphs; renderer interprets them. |
| Terminal ANSI and capability fallback | PrismataSDK terminal renderer | Presentation technology belongs in the renderer, not application logic. |
| Example registry objects | Hello-UDI / PrismataSDK examples | Examples demonstrate shared SDK architecture but do not redefine it. |
| Hello-UDI-specific behavior | Hello-UDI | Only the reference capability's functional output and example activation flow remain app-specific. |
| Tenant override policy | PrismataCorp/tenant layer | Tenant governance and override policy remain outside Hello-UDI. |

### C.3 Proposed registry architecture for borders

```text
pane CMF object
  border_pattern: border UDI/id
          |
          v
object registry resolution
          |
          v
validated border-pattern PSO
  - glyphs
  - thickness
  - padding
  - optional border_role
          |
          v
PaneRuntime / frame composer
  - clips glyphs to region
  - reserves padding
  - handles renderer sizing semantics
          |
          v
terminal renderer
  - applies optional resolved border colour/style
  - emits final bytes
```

Required deterministic diagnostics include:

- `border-reference-not-found`
- `border-object-kind-mismatch`
- `border-glyph-map-invalid`
- `border-role-reference-not-found`
- `border-glyph-width-unsupported`

Hello-UDI's example registry should include at least:

- `single-line.border-pattern.object.yaml`
- `double-line.border-pattern.object.yaml`
- one pane referencing each pattern or a runtime-selectable border reference.

### C.4 Proposed terminal colour architecture

```text
colour-scheme CMF
  -> Chroma resolver
  -> role-to-colour/style values
  -> renderer span model
  -> terminal capability policy
       -> ANSI true-colour
       -> ANSI 256/16-color degradation
       -> monochrome
```

The application/capability layer should never emit raw escape sequences. The renderer should accept semantic spans:

| Span semantic role | Rendering concern |
|---|---|
| pane background | Apply configured `colour-scheme` role, if supported |
| menu/title text | Apply framework/menu role |
| border | Apply border role foreground/style |
| content/default | Apply pane content role |
| error/alert | Apply alert semantic role |

Terminal mode policy should support:

- explicit force-on;
- explicit force-off;
- environment auto-detection;
- `NO_COLOR` and equivalent override behavior if adopted;
- deterministic CI mode;
- documented degradation order.

## D. Dependency-Ordered Implementation Plan

### P0: Required to validate the MVP/MVI

1. **C-001 — Manifest/UDI registry discovery**
   - Prerequisite for every reusable UI and capability test.
2. **C-002 — Capability resolver integration**
   - Depends on C-001.
3. **C-003 — Framework-owned pane and menu composition**
   - Depends on C-001.
4. **C-004 — Registry-driven border rendering**
   - Depends on C-001 and C-003.
5. **C-005 — Central terminal colour rendering**
   - Depends on C-003.
6. **C-006 — Pane-relative layout and focus**
   - Depends on C-003.

### P1: Required for reusable UI framework maturity

1. **C-007 — Real canonical YAML schema integration**
   - Can proceed in parallel but should complete before the final conformance gate.
2. **C-008 — Example registry normalization**
   - Aligns Hello-UDI and reusable examples.
3. **C-009 — Full conformance/non-conformance suite**
   - Starts during P0 and completes after C-004 through C-007.

### P2: Optional enhancements

1. Tenant-specific color, border, and layout overrides after P0 behavior is stable.
2. Rich preview engine behavior after structural conformance is reliable.
3. Additional terminal color degradation modes.
4. Persisted pane/focus state or advanced history controls.
5. Conditional visibility/enabling expressions beyond MVP route behavior.

### Dependency graph

```text
C-001 Registry discovery
  |-- C-002 Capability routing
  `-- C-003 Framework composition
        |-- C-004 Border resolution
        |-- C-005 Terminal rendering
        `-- C-006 Pane-relative layout/focus

C-007 Canonical schema integration -----> C-009 conformance hardening
C-008 Example normalization ------------> C-009 conformance hardening
```

## E. Test Plan

### E.1 Automated conformance tests

| Area | Test | Expected result |
|---|---|---|
| UDI resolution | Resolve registered valid framework/menu/pane/capability UDIs | Correct PSO runtime object is returned |
| Capability routing | Manifest declares capability referenced by menu item | Resolved registered handler executes once |
| Framework composition | Framework references N panes and pane/menu bindings | Runtime contains only valid composed members |
| Pane injection | Menu item targets declared pane | Functional output appears only in target pane |
| Border resolution | Pane references valid border object UDI | Renderer uses registry glyph map |
| Runtime border selection | Select a different registered border | Pane output changes without app edit |
| Colour emission | Supported ANSI mode + valid palette | Expected escapes wrap intended semantic spans |
| Monochrome fallback | Color disabled or unsupported | No escape sequences; deterministic text output |
| Active pane | Switch focus to right pane | Right pane owns current menu/input coordinates |
| Pane resize | Change terminal/pane dimensions | Local-to-terminal coordinates recalculate |
| Menu coordinate | Menu bound to pane B | Menu origin equals pane B content origin + local offset |
| Input coordinate | Input belongs to pane B and B focused | Input target is pane B |

### E.2 Automated non-conformance tests

| Area | Invalid case | Expected diagnostic |
|---|---|---|
| UDI | Malformed UDI | `invalid-udi` with source/reference identity |
| UDI | Valid UDI not present in registry | `reference-not-found` |
| Capability | Menu refers to undeclared capability | `capability-not-declared-by-manifest` |
| Capability | Capability missing from registry | `capability-not-found` |
| Capability | Duplicate UDI/name mapping | `ambiguous-capability-identity` |
| Pane | Menu target does not belong to framework | `pane-not-in-framework` |
| Pane | Injection target is disabled/invisible | Policy-specific deterministic rejection or reroute decision |
| Border | Missing border object | `border-reference-not-found` |
| Border | Object kind is not border-pattern | `border-object-kind-mismatch` |
| Border | Missing/invalid glyph map | `border-glyph-map-invalid` |
| Colour | Missing role | `colour-role-not-found` or deterministic default with explicit fallback reason |
| Colour | Malformed ANSI RGB/colour value | `colour-value-invalid` |
| Focus | Input target references missing pane | `focus-target-not-found` |
| Geometry | Pane region out of terminal bounds | `pane-region-out-of-bounds` |
| History | Configured retention exceeded | Deterministic oldest-record eviction or explicit bounded-memory policy |

### E.3 Integration tests

1. Manifest to menu to capability to pane to renderer end-to-end path.
2. Valid framework with two panes and separate pane-bound menus.
3. Active pane switch followed by menu and input focus update.
4. Pane resize followed by coordinate recalculation and clipping.
5. Border registry change visible in the rendered frame.
6. Colour-scheme registry change visible in ANSI output tokens.
7. Unsupported terminal mode producing byte-identical monochrome output.

### E.4 Terminal-specific manual verification

Manual verification should remain separate from deterministic CI assertions.

| Manual check | Expected observation |
|---|---|
| True-colour terminal | Foreground/background match configured RGB values |
| 256/16-colour terminal under chosen degradation policy | Nearest supported color or documented monochrome fallback |
| `NO_COLOR` or configured force-off | No ANSI colors; readable text-only presentation |
| Non-interactive redirected output | Monochrome by default unless explicitly forced |
| Narrow terminal | Panes resize/clamp predictably and remain readable |
| Unicode-capable terminal | Registered border glyphs render as defined |
| ASCII-limited terminal | Renderer uses a documented compatible fallback |

## F. Architectural Decision Points

These decisions need human approval before implementation:

| Decision ID | Question | Recommended default | Why |
|---|---|---|---|
| AD-001 | Use canonical `inject_into_pane` directly or retain `target_pane` compatibility? | Adopt `inject_into_pane` in canonical payloads and keep one temporary SDK adapter if existing examples must continue loading. | Aligns runtime fields to PrismataCore without an unnecessary permanent parallel model. |
| AD-002 | How is terminal color mode chosen? | Auto-detect, allow force-on/force-off, and default redirected/CI output to monochrome. | Supports real terminals and deterministic automated tests. |
| AD-003 | Is `menu_routes` canonical, or only a convenience compatibility path? | Treat schema-native framework `pane_bindings` and menu composition as canonical; allow `menu_routes` only as an internal derived route table. | Avoids competing configuration models. |
| AD-004 | What is the active-focus model? | One active pane plus one focus target within it; pane ownership and focus are separate. | Prevents pane selection from being overloaded as an input/menu concern. |
| AD-005 | What diagnostic format is used? | Structured SDK diagnostic with stable `code`, `message`, `source_udi`, and optional `path`; string renderers may format it. | Enables deterministic tests and user-readable output. |
| AD-006 | Should existing legacy-like example directories remain supported? | Keep temporary aliases during migration, then remove or consolidate to the canonical `*.d` registry shape. | Avoids unnecessary breakage while preventing permanent duplicate registries. |
| AD-007 | Should a pane's missing color role inherit a default or fail? | Fail for explicitly configured invalid semantic refs; allow documented framework/default fallback only when no role was explicitly supplied. | Distinguishes configuration mistakes from intentional defaults. |

## Success Criteria Assessment

### 1. Does Hello-UDI currently implement the MVP/MVI model?

Not fully. The repository contains strong structural primitives and useful unit tests, but the Hello-UDI live path remains partially hardcoded and bypasses key manifest, registry, capability, and framework infrastructure.

### 2. Which architectural assumptions remain unvalidated?

- Manifest-to-registry-to-capability runtime discovery.
- Ambiguous or duplicate UDI/capability resolution.
- Invalid pane/menu/framework references.
- Registry-missing border and colour diagnostics.
- Terminal colour and monochrome behavior.
- Active focus and pane-relative menu/input placement.
- Pane resizing, clipping, and coordinate transitions.

### 3. Why are borders not visibly registry-driven?

`PaneRuntime.render_frame` renders from a built-in two-entry `glyphs` dictionary in `ui/panes.py:116-134`. Registry border objects already exist, but the active Hello-UDI renderer never resolves and consumes them.

### 4. Why do terminal colours fail to render?

`ui/runtime.py` converts `ansi:rgb(...)` values to hex and `PaneRuntime` resolves color roles. The frame renderer then writes only ordinary text. No code emits terminal escape sequences and no terminal capability policy was found.

### 5. Why are menu and input positions not pane-relative?

Hello-UDI does not invoke `resolve_pane_location`; it computes a single terminal-level left/right split and hardcodes which pane receives which column. It has no explicit input focus model, and `active_menu_pane` combines activation, target pane, and menu location semantics.

### 6. Which changes belong in shared infrastructure?

- Manifest/UDI registry discovery.
- Capability resolver invocation.
- Framework-owned pane/menu composition.
- Border object resolution and renderer glyph interpretation.
- Semantic color resolution and terminal emission.
- Pane geometry, focus state, and local coordinate transforms.
- Canonical schema validation.
- Reusable deterministic diagnostics.

### 7. Which changes must precede Vise?

The P0 set:

1. C-001 registry/UDI runtime loading.
2. C-002 capability resolver integration.
3. C-003 framework-owned composition/routing.
4. C-004 registry border rendering.
5. C-005 terminal color renderer.
6. Minimal C-006 pane geometry/focus model.

## Smallest trustworthy reference implementation

The smallest set of changes required to make Hello-UDI trustworthy as the Prismata application reference is:

1. Resolve everything through manifest/UDI/registry infrastructure.
2. Invoke the resolved capability through the capability registry.
3. Let the framework select panes and menu bindings rather than hardcoded runtime constants.
4. Resolve border objects through the registry and render their glyph payloads.
5. Move ANSI/color interpretation to a centralized terminal renderer.
6. Integrate pane regions and separate focus state into the existing runtime.
7. Add deterministic negative tests for every reference and rendering failure.

This is the minimum coherent vertical slice needed to demonstrate the canonical architectural path without introducing tenant or preview-engine complexity prematurely.
