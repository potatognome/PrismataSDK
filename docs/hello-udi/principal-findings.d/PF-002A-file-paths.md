# Hello-UDI Principal Findings - File Paths

```yaml
udi: prismata.hello-udi.principal-finding.file-paths
version: 1.0.1
source:
  created-by: Principal
  created-date: 2026-12-31
  last-modified-by: Principal
  last-modified-date: 2026-12-31
  path: docs/hello-udi/principal-findings.d/PF-002A-file-paths.md
```

---

## Scope

- purpose:
  - exploratory-testing
- usage:
  - standard-use
- selections-executed: 2

## Testing

- domains:
  - ui
  - capability-resolution
- areas:
  - ui:
    - pane-composition
    - menu-relocation
    - pane-content-retention
    - text-wrapping
    - pane-resizing
  - capability-resolution:
    - capability-invocation
- acceptance-criteria:
  - AC-003
  - AC-004

> **Evidence note:** Text wrapping and terminal resizing were validated in separate test runs. Their results are recorded here as Principal observations pending links to those runs. Capability-resolution coverage is observational unless independently verified.

---

## Principal Notes & Findings

runtime-date: 2026-12-31  
app-version: 1.1.0

### Preconditions

- environment: VS Code PowerShell terminal
- application-state: initial-runtime
- configuration: default
- dependencies: available
- terminal-size: not-recorded

### Runtime Observations

- 2 test selections made during this run.
- Prior to first selection, menu appeared within the LH Pane `Left Test Pane`. **Conformant**
- First selection was **2) Test RH Pane**.
- Upon selection, *[Test Menu]* moved to the *[RH Pane]* along with the output produced by Hello-UDI. *Satisfactory*
- Text wrap successful within the pane. This was validated and tested on another test run. **Conformant**
- Pane auto-resizing successful between successive selections. This was validated and tested on another test run. **Conformant**
- Second selection was **1) Test LH Pane**.
- Upon second selection, *[Test Menu]* moved to the top of *[LH Pane]* along with the output produced by Hello-UDI underneath it. *Satisfactory*
- Upon second selection, output from the first selection stayed in the RH pane. **Conformant**

---

### PF-002A: Application File Paths

- **Impact:** LOW
- **Status:** 🟡 `CHANGE-REQ`
- **Domain:** application-structure
- **Area:** file-paths
- **Acceptance Criterion:** AC-002A

**Description:**

Application folder path is `PrismataSDK/apps/hello_udi_app/` with entrypoint `PrismataSDK/apps/hello_udi.py`.

Proposed changes:

- Remove `_app` from the application folder pathname.
- Replace `hello_udi` with `hello-udi` in filenames.

**Disposition:** Change requested. Implementation pending.

### Traceability

| ID | Finding | Impact | Status | Acceptance Criterion |
|---|---|---|---|---|
| PF-002A | Application file-paths | LOW | 🟡 `CHANGE-REQ` | AC-002 |

---
