# Commit Baseline Template

```yaml
udi: prismata.sdk.template.commit-baseline
version: 1.1.0
source:
  created-by: Principal
  created-date: 2026-12-31
  last-modified-by: Principal
  last-modified-date: 2026-12-31
  path: docs/templates/commit-baseline.template.md
```

---

## Purpose

Prepares a commit baseline for a target repository or UDI scope and populates a template.

## Template Content

```text
# {{REPOSITORY}} Commit Baseline
```

```yaml
udi: prismata.{{REPOSITORY}}.commit-baseline.{{BASELINE_ID}}
version: 1.0.0
source:
  created-by: .scripts/New-CommitBaseline.ps1
  created-date: {{DATE}}
  last-modified-by: .scripts/New-CommitBaseline.ps1
  last-modified-date: {{DATE}}
  path: {{OUTPUT_PATH}}
```

---

## Repository Baseline

```yaml
repository: {{REPOSITORY}}
branch: {{BRANCH}}
commit-sha: {{COMMIT_SHA}}
commit-date: {{COMMIT_DATE}}
commit-message: {{COMMIT_MESSAGE}}
working-tree: clean

application: {{APPLICATION}}
application-version: {{APP_VERSION}}

baseline-status: 🟡 PENDING
```

---

## Validation Scope

```yaml
purpose:
  - integration-baseline
  - regression-reference

domains:
  - ui
  - capability-resolution
  - registry
  - runtime
```

---

## Acceptance Criteria

| ID | Criterion | Status | Evidence |
|---|---|---|---|
| AC-001 | Terminal Output Scrolling | ⏸️ DEFERRED | PENDING |
| AC-002 | Application File Paths | 🟡 PENDING | PENDING |
| AC-003 | Pane Text Wrapping | 🟡 PENDING | PENDING |
| AC-004 | Pane Resizing | 🟡 PENDING | PENDING |

---

## Runtime Evidence

| Run ID | Sample | Result |
|---|---|---|
| PENDING | PENDING | 🟡 PENDING |

---

## Principal Notes

-

---

## Baseline Disposition

```yaml
status: 🟡 PENDING
approved-by: Principal
approved-date: PENDING
```
