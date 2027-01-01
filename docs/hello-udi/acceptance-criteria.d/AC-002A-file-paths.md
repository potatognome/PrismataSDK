# Hello-UDI Acceptance Criteria - File Paths

```yaml
udi: prismata.hello-udi.acceptance-criteria.file-paths
version: 1.0.1
source:
  created-by: Principal
  created-date: 2026-12-31
  last-modified-by: Principal
  last-modified-date: 2026-12-31
  path: docs/hello-udi/acceptance-criteria.d/AC-002A-file-paths.md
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

## AC-002A: Application File Paths

- **Domain:** application-structure
- **Area:** file-paths
- **Impact:** LOW
- **Status:** 🟡 PENDING
- **Related Finding:** PF-002A

### Traceability

| Criterion | Finding | Domain | Area | Impact | Current Disposition | Status |
|---|---|---|---|---|---|---|
| AC-002A | PF-002A | Application file structure | File Paths | LOW | 🟡CHANGE-REQ | 🟡 PENDING |

### Requirement

Hello-UDI SHOULD follow consistent Prismata application
directory and filename conventions.

Application organization MUST NOT introduce privileged
framework behavior or application-specific infrastructure.

### Proposed Convention

Current:

- apps/hello_udi_app/
- apps/hello_udi.py

Proposed:

- apps/hello-udi/
- Application entrypoint naming to be finalized.

### Acceptance Conditions

- [ ] Application directory naming is standardized.
- [ ] Entrypoint naming is consistent with the runtime.
- [ ] Imports and execution paths remain functional.
- [ ] Existing application behavior is preserved.
- [ ] Relevant documentation paths are updated.

### Evidence

- Sample: sample-output.2026-12-31.md
- Finding: PF-002

### Disposition

Change requested.

Implementation pending.

---
