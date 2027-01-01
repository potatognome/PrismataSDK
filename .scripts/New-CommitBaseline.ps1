#Requires -Version 5.1

[CmdletBinding()]
param(
    [string]$TargetPath,
    [string]$Application = "Hello-UDI",
    [string]$AppVersion = "PENDING",
    [string]$TemplatePath,
    [switch]$DryRun
)

$ErrorActionPreference = "Stop"

# ------------------------------------------------------------
# 1. Resolve paths and prerequisites
# ------------------------------------------------------------

$SDKRoot = Split-Path -Parent $PSScriptRoot
$ScriptVersion = "1.0.9"

if ([string]::IsNullOrWhiteSpace($TargetPath)) {
    $TargetPath = $SDKRoot
}

if ([string]::IsNullOrWhiteSpace($TemplatePath)) {
    $TemplatePath = Join-Path $SDKRoot `
        "docs\templates\commit-baseline.template.md"
}

if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    throw "Git executable not found."
}

$TargetPath = (Resolve-Path -LiteralPath $TargetPath).ProviderPath

if (-not (Test-Path -LiteralPath $TemplatePath -PathType Leaf)) {
    throw "Template file not found: $TemplatePath"
}

$TemplatePath = (Resolve-Path -LiteralPath $TemplatePath).ProviderPath

# ------------------------------------------------------------
# 2. Git helper
# ------------------------------------------------------------

function Get-GitValue {
    param(
        [string]$RepositoryPath,
        [string[]]$Arguments
    )

    $Result = & git -C $RepositoryPath @Arguments 2>&1

    if ($LASTEXITCODE -ne 0) {
        throw "Git command failed: $($Arguments -join ' ')`n$Result"
    }

    return ($Result -join "`n").Trim()
}

# ------------------------------------------------------------
# 3. Identify target repository
# ------------------------------------------------------------

$RepoRoot = Get-GitValue `
    -RepositoryPath $TargetPath `
    -Arguments @("rev-parse", "--show-toplevel")
$RepoRoot = (Resolve-Path -LiteralPath $RepoRoot).ProviderPath
$Repository = Split-Path -Leaf $RepoRoot
$Branch = Get-GitValue `
    -RepositoryPath $RepoRoot `
    -Arguments @(
        "symbolic-ref",
        "--quiet",
        "--short",
        "HEAD"
    )

# ------------------------------------------------------------
# 4. Enforce clean working tree
# ------------------------------------------------------------

$GitStatus = Get-GitValue `
    -RepositoryPath $RepoRoot `
    -Arguments @(
        "status",
        "--porcelain=v1",
        "--untracked-files=all"
    )

if (-not [string]::IsNullOrWhiteSpace($GitStatus)) {
    throw @"
BASELINE ABORTED: Dirty working tree.

Repository: $Repository
Branch: $Branch

Uncommitted changes:

$GitStatus

Commit, stash, or remove outstanding changes first.

No baseline has been created.
"@
}

# ------------------------------------------------------------
# 5. Capture commit metadata
# ------------------------------------------------------------

$CommitSHA = Get-GitValue `
    -RepositoryPath $RepoRoot `
    -Arguments @("rev-parse", "HEAD")

$CommitDate = Get-GitValue `
    -RepositoryPath $RepoRoot `
    -Arguments @("log", "-1", "--format=%cI")

$CommitMessage = Get-GitValue `
    -RepositoryPath $RepoRoot `
    -Arguments @("log", "-1", "--format=%s")


# ------------------------------------------------------------
# 6. Extract template content
# ------------------------------------------------------------

# Explicit UTF-8 decoding for PowerShell 5.1.
$Template = [System.IO.File]::ReadAllText(
    $TemplatePath,
    [System.Text.Encoding]::UTF8
)

# Locate the unique Template Content heading.
$HeadingPattern = '(?im)^[ \t]*##[ \t]+Template[ \t]+Content[ \t]*\r?$'

$Headings = [regex]::Matches(
    $Template,
    $HeadingPattern
)

if ($Headings.Count -ne 1) {
    throw "Expected exactly one Template Content heading; found $($Headings.Count)."
}

# Extract everything after the heading.
$StartIndex = $Headings[0].Index + $Headings[0].Length
$Content = $Template.Substring($StartIndex).TrimStart(
    [char[]]@("`r", "`n")
)

# Remove only the first text fence pair.
# Preserve all subsequent yaml fences.
$InitialFencePattern = '(?s)\A```text[ \t]*\r?\n(?<heading>.*?)\r?\n```[ \t]*(?:\r?\n|\z)'
$FenceMatch = [regex]::Match(
    $Content,
    $InitialFencePattern
)

if (-not $FenceMatch.Success) {
    throw "Expected an initial fenced text block in Template Content."
}

# Replace the fenced block with its literal heading.
$Heading = $FenceMatch.Groups["heading"].Value
$Content = $Heading + "`r`n" +
    $Content.Substring($FenceMatch.Length)

if ([string]::IsNullOrWhiteSpace($Content)) {
    throw "Extracted template content is empty."
}

# ------------------------------------------------------------
# 7. Prepare baseline identity and output paths
# ------------------------------------------------------------

$Date = Get-Date -Format "yyyy-MM-dd"
$RepositorySegment = $Repository.ToLowerInvariant()
$ApplicationSegment = $Application.Trim().ToLowerInvariant()
$ApplicationSegment = $ApplicationSegment -replace '[ _]+', '-'
$IdentifierPattern = '^[a-z0-9][a-z0-9._-]*$'

if ($RepositorySegment -notmatch $IdentifierPattern) {
    throw "Invalid repository identifier: $Repository"
}

if ($ApplicationSegment -notmatch $IdentifierPattern) {
    throw "Invalid application identifier: $Application"
}

$RelativeDir = "docs/$ApplicationSegment/baselines"
$OutputDir = Join-Path $RepoRoot `
    "docs\$ApplicationSegment\baselines"
# Generate unique sequential baseline filename.
$Sequence = 1

do {
    $BaselineID = "{0}.{1:D3}" -f $Date, $Sequence
    $FileName = "commit-baseline.$BaselineID.md"
    $OutputPath = Join-Path $OutputDir $FileName
    $Sequence++
} while (Test-Path -LiteralPath $OutputPath)

$RelativePath = "$RelativeDir/$FileName"

# ------------------------------------------------------------
# 8. Populate template placeholders
# ------------------------------------------------------------

$Values = @{
    "{{REPOSITORY}}"     = $Repository
    "{{APPLICATION}}"    = $Application
    "{{BASELINE_ID}}"    = $BaselineID
    "{{DATE}}"           = $Date
    "{{OUTPUT_PATH}}"    = $RelativePath
    "{{BRANCH}}"         = $Branch
    "{{COMMIT_SHA}}"     = $CommitSHA
    "{{COMMIT_DATE}}"    = $CommitDate
    "{{COMMIT_MESSAGE}}" = $CommitMessage
    "{{APP_VERSION}}"    = $AppVersion
    "{{SCRIPT_VERSION}}" = $ScriptVersion
}

# Normalize repository name within the generated UDI.
$Content = $Content.Replace(
    "prismata.{{REPOSITORY}}.commit-baseline",
    "prismata.$RepositorySegment.commit-baseline"
)

foreach ($Key in $Values.Keys) {
    $Content = $Content.Replace(
        $Key,
        [string]$Values[$Key]
    )
}

# Reject unresolved placeholders.
if ($Content -match '\{\{[A-Z_]+\}\}') {
    throw "Unresolved template placeholders detected."
}

# ------------------------------------------------------------
# 9. Dry-run preview
# ------------------------------------------------------------

if ($DryRun) {

    Write-Host ""
    Write-Host "New-CommitBaseline.ps1"
    Write-Host "Script Version: $ScriptVersion" `
        -ForegroundColor Blue
    Write-Host "[DRY RUN] No files will be created." `
        -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Repository:   $Repository"
    Write-Host "Branch:       $Branch"
    Write-Host "Commit SHA:   $CommitSHA"
    Write-Host "Working tree: clean" `
        -ForegroundColor Green
    Write-Host "Application:  $Application"
    Write-Host "Version:      $AppVersion"
    Write-Host "Output:       $RelativePath"

    Write-Host ""
    Write-Host "----- GENERATED MARKDOWN PREVIEW -----" `
        -ForegroundColor Cyan

    Write-Output $Content

    Write-Host "----- END PREVIEW -----" `
        -ForegroundColor Cyan

    return
}

# ------------------------------------------------------------
# 10. Create baseline file
# ------------------------------------------------------------

if (-not (Test-Path -LiteralPath $OutputDir)) {
    New-Item -ItemType Directory `
        -Path $OutputDir `
        -Force | Out-Null
}

$Utf8 = New-Object System.Text.UTF8Encoding($false)

$Stream = [System.IO.File]::Open(
    $OutputPath,
    [System.IO.FileMode]::CreateNew,
    [System.IO.FileAccess]::Write,
    [System.IO.FileShare]::None
)

try {
    $Writer = New-Object System.IO.StreamWriter(
        $Stream,
        $Utf8
    )

    try {
        $Writer.Write($Content)
        $Writer.Flush()
    }
    finally {
        $Writer.Dispose()
    }
}
finally {
    $Stream.Dispose()
}

# ------------------------------------------------------------
# 11. Summary
# ------------------------------------------------------------

Write-Host ""
Write-Host "New-CommitBaseline.ps1"
Write-Host "Script Version: $ScriptVersion" `
    -ForegroundColor Blue
Write-Host ""
Write-Host "Commit baseline created." `
    -ForegroundColor Green
Write-Host ""
Write-Host "Repository:   $Repository"
Write-Host "Branch:       $Branch"
Write-Host "Commit SHA:   $CommitSHA"
Write-Host "Working tree: clean" `
    -ForegroundColor Green
Write-Host "Application:  $Application"
Write-Host "Version:      $AppVersion"
Write-Host "Output:       $RelativePath"
Write-Host ""
