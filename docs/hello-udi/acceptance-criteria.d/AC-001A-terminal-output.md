# Hello-UDI Acceptance Criteria - Terminal Output

```yaml
udi: prismata.hello-udi.acceptance-criteria.terminal-output
version: 1.0.1
source:
  created-by: Principal
  created-date: 2026-12-31
  last-modified-by: Principal
  last-modified-date: 2026-12-31
  path: docs/hello-udi/acceptance-criteria.d/AC-001A-terminal-output.md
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

## AC-001A: Terminal Output Scrolling

- **Domain:** ui
- **Area:** terminal-rendering
- **Impact:** LOW
- **Status:** ⏸️ DEFERRED
- **Related Finding:** PF-001A

### Traceability

| Criterion | Finding | Domain | Area | Impact | Current Disposition | Status |
|---|---|---|---|---|---|---|
| AC-001A | PF-001A | UI | Terminal Rendering | LOW | ⏸️ DEFERRED | ⏸️ DEFERRED |

### Requirement

Hello-UDI MUST preserve readable and traceable terminal
output during successive menu selections.

Fixed-screen backbuffering and screen recomposition are
optional capabilities for a future framework version.

### Acceptance Conditions

- [ ] Successive selections produce readable output.
- [ ] Previously generated output remains traceable.
- [ ] Output does not become corrupted during rendering.
- [ ] Fixed-screen recomposition is evaluated separately.

### Deferred Scope

- Terminal backbuffering
- Fixed-position screen recomposition
- Elimination of terminal scrolling

### Evidence

- Sample: sample-output.2026-12-31.md
- Finding: PF-001A

### Disposition

Current scrolling behavior is intentional and acceptable.

Backbuffering remains deferred and MUST NOT block
Hello-UDI MVP/MVI acceptance.

---
