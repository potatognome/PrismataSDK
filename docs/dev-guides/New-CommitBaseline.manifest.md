# New-CommitBaseline Developer Manifest

```yaml
udi: prismata.sdk.dev-guide.new-commit-baseline
version: 1.0.0
source:
  created-by: Principal
  created-date: 2026-12-31
  last-modified-by: Principal
  last-modified-date: 2026-12-31
  path: docs/dev-guides/New-CommitBaseline.manifest.md
```

## Purpose

Document the supported parameters and behavior of the PrismataSDK commit-baseline generator. The script captures a clean Git commit as a reproducible reference, populates a Markdown template, and optionally previews the result without writing files.

- **Script:** `.scripts/New-CommitBaseline.ps1`
- **Observed script version:** `1.0.9`
- **PowerShell requirement:** Windows PowerShell 5.1
- **Default template:** `docs/templates/commit-baseline.template.md`
- **Output convention:** `docs/<application>/baselines/commit-baseline.YYYY-MM-DD.NNN.md` in the target repository

## Parameters

| Parameter | Type | Default | Description |
|---|---|---|---|
| `-TargetPath` | String | PrismataSDK repository root, derived from the script location | Path inside the Git repository to capture. The script resolves its repository root and obtains Git metadata from that repository. |
| `-Application` | String | `Hello-UDI` | Application name inserted into `{{APPLICATION}}`. It is also normalized to lowercase, with spaces and underscores converted to hyphens, for the output directory. |
| `-AppVersion` | String | `PENDING` | Application version inserted into `{{APP_VERSION}}`. This is independent of the script, template, and generated-document versions. |
| `-TemplatePath` | String | `PrismataSDK/docs/templates/commit-baseline.template.md` | Alternate Markdown template file. The template must contain a unique `## Template Content` heading and the expected initial fenced `text` heading block. |
| `-DryRun` | Switch | Off | Performs Git checks, template extraction, and placeholder substitution, then prints the generated Markdown without creating files or directories. |

## Usage

Run from the PrismataSDK repository root:

### Preview the default Hello-UDI baseline

```powershell
.\.scripts\New-CommitBaseline.ps1 -AppVersion "1.1.0" -DryRun
```

### Create the baseline

```powershell
.\.scripts\New-CommitBaseline.ps1 -AppVersion "1.1.0"
```

### Select another application

```powershell
.\.scripts\New-CommitBaseline.ps1 -Application "Vise" -AppVersion "0.1.0" -DryRun
```

This targets `docs/vise/baselines/` within the selected repository.

### Select another Git repository

```powershell
.\.scripts\New-CommitBaseline.ps1 -TargetPath "C:\Repository\Daniel\dev_local\PrismataCore" -Application "Vise" -AppVersion "0.1.0" -DryRun
```

### Use a different template

```powershell
.\.scripts\New-CommitBaseline.ps1 -TemplatePath ".\docs\templates\alternate-baseline.template.md" -DryRun
```

Relative paths are resolved from the current PowerShell working directory, not automatically from the script directory. The default template path is resolved relative to the PrismataSDK script location.

## Generation behavior

1. Resolve the target repository and current branch.
2. Inspect tracked, staged, and untracked changes using Git porcelain status.
3. **Throw an exception if the working tree is dirty**, including in dry-run mode. Git-ignored files are not included in this check.
4. Capture the commit SHA, commit date, subject, and branch.
5. Read the template as UTF-8, locate `## Template Content`, remove the initial fenced `text` wrapper around the generated heading, and preserve the remaining Markdown, including `yaml` fences.
6. Substitute template placeholders.
7. Choose the next available date-based sequence number without overwriting an existing baseline.
8. Preview the Markdown when `-DryRun` is supplied, or create the file using exclusive creation when it is not.

### Supported placeholders

| Placeholder | Source |
|---|---|
| `{{REPOSITORY}}` | Target repository directory name |
| `{{APPLICATION}}` | `-Application` |
| `{{APP_VERSION}}` | `-AppVersion` |
| `{{BASELINE_ID}}` | Date plus sequence, e.g. `2026-12-31.002` |
| `{{DATE}}` | Local generation date |
| `{{OUTPUT_PATH}}` | Generated repository-relative path |
| `{{BRANCH}}` | Current Git branch |
| `{{COMMIT_SHA}}` | Full Git commit SHA |
| `{{COMMIT_DATE}}` | Git commit timestamp |
| `{{COMMIT_MESSAGE}}` | Latest commit subject |

The repository segment in the generated UDI is normalized to lowercase. This is a formatting rule, not a separate Git identity.

## Preconditions and failure conditions

| Condition | Behavior |
|---|---|
| Clean Git working tree | Generation may proceed |
| Modified, staged, or untracked files | Exception; no baseline created |
| Missing Git executable or template | Exception |
| Missing or ambiguous template heading / required fence | Exception |
| Invalid repository or application path segment | Exception |
| Unresolved template placeholders | Exception |
| Output filename already exists | Next available sequence selected |
| `-DryRun` supplied | Preview only; no filesystem changes |

**Note:** After a successful real generation, the new baseline file will itself make the repository dirty until committed. A baseline records the commit *before* the generated file is added to Git.

## Verified example

A successful Hello-UDI run on 2026-12-31 produced:

```yaml
repository: PrismataSDK
branch: main
commit-sha: ad8c7b2be337b1d1dc03f06a7df8697d4e7f0a97
application: Hello-UDI
application-version: 1.1.0
output: docs/hello-udi/baselines/commit-baseline.2026-12-31.002.md
```

This is a historical example, not a pointer to the current HEAD commit.

## Maintenance notes

- Update this manifest when parameters, defaults, path conventions, or extraction behavior change.
- Keep template identity metadata separate from generated baseline identity metadata.
- Do not confuse a successful baseline generation with successful application conformance testing. Acceptance results and runtime evidence are recorded separately.
- For repeatable evidence, retain the full SHA and the relevant runtime preconditions in associated sample-output records.
