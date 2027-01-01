# Hello-UDI Acceptance Criteria - Interfaces: Pane Resizing

```yaml
udi: prismata.hello-udi.acceptance-criteria.pane-resizing
version: 1.0.1
source:
  created-by: Principal
  created-date: 2026-12-31
  last-modified-by: Principal
  last-modified-date: 2026-12-31
  path: docs/hello-udi/acceptance-criteria.d/AC-004A-interface-pane-resizing.md
```

---

## Purpose

Define the acceptance criteria for Hello-UDI as a minimal,
first-class Prismata application and reference implementation
of the PrismataSDK UI framework.

Acceptance criteria define expected behavior independently
of individual runtime observations.

## Status Legend

Refer to `docs/guides/status-legend.md`

## Validation Rules

1. Acceptance criteria MUST remain independent of
   individual sample runs.

2. Principal Findings SHOULD reference their corresponding
   acceptance criteria.

3. Historical sample evidence MUST NOT be overwritten
   when subsequent implementations change behavior.

4. A PASS result MUST be supported by observed or
   executable evidence.

5. Deferred functionality MUST NOT be treated as a
   failed requirement unless it is within the active
   acceptance scope.

6. Hello-UDI MUST NOT implement unique framework
   functionality to satisfy acceptance criteria.

7. Shared UI capabilities MUST be reproducible by
   other Prismata applications through public interfaces.

## Maintenance

- Criteria identifiers MUST remain stable.
- New criteria SHOULD receive new identifiers.
- Material requirement changes SHOULD trigger a
  document version update.
- Historical evidence SHOULD reference the applicable
  acceptance criteria version.
- Test results SHOULD remain in sample records rather
  than modifying the normative requirements.

---

## AC-004A: Pane Resizing

- **Domain:** ui
- **Area:** pane-resizing
- **Impact:** MEDIUM
- **Status:** ✅ PASS
- **Related Finding:** PF-004A

### Traceability

| Criterion | Finding | Domain | Area | Impact | Current Disposition | Status |
|---|---|---|---|---|---|---|
| AC-004A | PF-004A | UI | Interface Pane Resizing | MEDIUM | ✅ PASS | ✅ PASS |

### Requirement

The UI framework MUST recalculate pane geometry when
the available terminal dimensions change.

Resizing MUST be handled by reusable framework logic,
not by Hello-UDI-specific layout algorithms.

### Acceptance Conditions

- [x] Pane dimensions respond to terminal resizing.
- [x] Pane composition remains visually coherent.
- [ ] Menus remain correctly positioned after resizing.
- [ ] Content remains within its owning pane.
- [ ] Minimum supported terminal dimensions are tested.
- [ ] Equivalent behavior is available to other applications.

### Evidence

- Finding: PF-004A
- Sample: Separate validation run, reference pending.

### Disposition

Observed behavior is conformant.

Additional boundary and application-parity tests remain
recommended before declaring complete framework coverage.

---
