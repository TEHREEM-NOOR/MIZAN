param(
    [string]$Milestone = 'M5',
    [string]$BaseBranch = 'main',
    [string]$OutDir = 'audit-reports',
    [switch]$SkipTests,
    [switch]$Full
)

$ErrorActionPreference = 'Continue'

$top = git rev-parse --show-toplevel 2>$null
if (-not $top) {
    Write-Host 'Run this script inside the MIZAN Git repository.' -ForegroundColor Red
    exit 1
}

Set-Location $top
$root = (Get-Location).Path
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'

New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
$OutFile = Join-Path (Join-Path $root $OutDir) "audit-$Milestone-$stamp.txt"
$lines = New-Object System.Collections.Generic.List[string]
$results = New-Object System.Collections.Generic.List[object]

function Write-Line([string]$t) {
    $lines.Add($t)
    Write-Host $t
}

function Write-Section([string]$t) {
    Write-Line ''
    Write-Line ('=' * 85)
    Write-Line $t
    Write-Line ('=' * 85)
}

function Add-Result([string]$name, [bool]$ok, [string]$detail) {
    $status = 'FAIL'
    if ($ok) { $status = 'PASS' }

    $results.Add([pscustomobject]@{
        Check = $name
        Status = $status
        Detail = $detail
    })
}

function Invoke-Step(
    [string]$Label,
    [scriptblock]$Block,
    [int]$Tail = 0
) {
    Write-Line ''
    Write-Line ">>> $Label"

    $global:LASTEXITCODE = 0
    $out = @(& $Block 2>&1 | ForEach-Object { "$_" })
    $code = $LASTEXITCODE

    $show = $out

    if (
        $Tail -gt 0 -and
        $code -eq 0 -and
        -not $Full -and
        $out.Count -gt $Tail
    ) {
        Write-Line "[trimmed: last $Tail of $($out.Count) lines; use -Full for everything]"
        $show = $out[($out.Count - $Tail)..($out.Count - 1)]
    }

    foreach ($l in $show) {
        Write-Line $l
    }

    Write-Line "[exit code: $code]"

    return [pscustomobject]@{
        Code = $code
        Output = $out
    }
}

function Invoke-Scan(
    [string]$Label,
    [string[]]$Paths,
    [string]$Pattern,
    [string]$Filter = '*.py'
) {
    Write-Line ''
    Write-Line ">>> SCAN: $Label"
    Write-Line "Pattern: $Pattern"

    $files = @()

    foreach ($path in $Paths) {
        if (Test-Path $path -PathType Leaf) {
            $files += Get-Item $path
        }
        elseif (Test-Path $path -PathType Container) {
            $files += Get-ChildItem $path -Recurse -File -Filter $Filter -ErrorAction SilentlyContinue
        }
    }

    $hits = @($files | Select-String -Pattern $Pattern -ErrorAction SilentlyContinue)

    if ($hits.Count -eq 0) {
        Write-Line '(no matches)'
    }
    else {
        foreach ($h in ($hits | Select-Object -First 100)) {
            Write-Line ('{0}:{1}: {2}' -f
                $h.Path.Replace($root + '\', ''),
                $h.LineNumber,
                $h.Line.Trim()
            )
        }

        if ($hits.Count -gt 100) {
            Write-Line "... $($hits.Count - 100) additional matches"
        }
    }

    return $hits.Count
}

function Get-ExistingFiles([string[]]$Paths) {
    $found = @()

    foreach ($path in $Paths) {
        if (Test-Path $path -PathType Leaf) {
            $found += Get-Item $path
        }
        elseif (Test-Path $path -PathType Container) {
            $found += Get-ChildItem $path -Recurse -File -ErrorAction SilentlyContinue
        }
    }

    return $found
}

Write-Section "MIZAN $Milestone COMPREHENSIVE REPOSITORY AUDIT"

Write-Line "Repository : $root"
Write-Line "PowerShell : $($PSVersionTable.PSVersion)"
Write-Line "Machine    : $env:COMPUTERNAME"
Write-Line "Base branch: $BaseBranch"
Write-Line "Tests run  : $(-not $SkipTests)"
Write-Line "Timestamp  : $stamp"

# ------------------------------------------------------------
# 1. GIT AND REPOSITORY STATE
# ------------------------------------------------------------

Write-Section '1. GIT AND REPOSITORY STATE'

$branch = git branch --show-current
Write-Line "Current branch: $branch"

$null = Invoke-Step 'Git status' { git status }
$null = Invoke-Step 'Recent commits' { git log --oneline -25 }
$null = Invoke-Step "Commits since $BaseBranch" {
    git log --oneline "$BaseBranch..HEAD"
}
$null = Invoke-Step 'Branches' { git branch -a }
$null = Invoke-Step 'Tags' { git tag }
$null = Invoke-Step "Diff summary vs $BaseBranch" {
    git diff --stat "$BaseBranch...HEAD"
}

$dirty = @(git status --porcelain)
Add-Result 'Git status clean' ($dirty.Count -eq 0) "$($dirty.Count) uncommitted entries"

# ------------------------------------------------------------
# 2. CHANGED, NEW AND TRACKED M5 FILES
# ------------------------------------------------------------

Write-Section '2. CHANGED AND NEW FILES'

$changed = @(git diff --name-only "$BaseBranch...HEAD" 2>$null)
$untracked = @(git ls-files --others --exclude-standard)

foreach ($f in (($changed + $untracked) | Sort-Object -Unique)) {
    if ($f -and (Test-Path $f)) {
        $n = (Get-Content $f -ErrorAction SilentlyContinue | Measure-Object -Line).Lines
        Write-Line ('{0,6}  {1}' -f $n, $f)
    }
}

Write-Line "Changed vs base: $($changed.Count)"
Write-Line "Untracked files: $($untracked.Count)"

# ------------------------------------------------------------
# 3. M5 FILE DISCOVERY
# ------------------------------------------------------------

Write-Section '3. M5 FILE DISCOVERY'

$m5Paths = @(
    'backend\app\schemas',
    'backend\app\root_pattern',
    'backend\tests',
    'frontend\src',
    'docs'
)

$m5Files = Get-ExistingFiles $m5Paths

$m5Files = @(
    $m5Files |
    Where-Object {
        $_.FullName -match 'root.pattern|root_pattern|m5|progress|morpholog'
    } |
    Sort-Object FullName -Unique
)

foreach ($f in $m5Files) {
    $relative = $f.FullName.Replace($root + '\', '')
    $n = (Get-Content $f.FullName -ErrorAction SilentlyContinue | Measure-Object -Line).Lines

    Write-Line ('{0,6} lines  {1,10} bytes  {2}' -f
        $n,
        $f.Length,
        $relative
    )
}

Write-Line "Discovered relevant files: $($m5Files.Count)"

# ------------------------------------------------------------
# 4. EXPECTED M5 FILES
# ------------------------------------------------------------

Write-Section '4. EXPECTED M5 FILES'

$expectedFiles = @(
    'backend\app\schemas\root_pattern.py',
    'backend\app\schemas\root_classification.py',
    'backend\app\schemas\root_pattern_inventory.py',
    'backend\app\root_pattern\classification.py',
    'backend\app\root_pattern\measures.py',
    'backend\tests\test_root_pattern_schemas.py',
    'backend\tests\test_root_pattern_measures.py'
)

foreach ($f in $expectedFiles) {
    $ok = Test-Path $f
    $detail = 'MISSING'

    if ($ok) {
        $detail = "$((Get-Item $f).Length) bytes"
    }

    Write-Line ('{0,-8} {1}  {2}' -f
        $(if ($ok) { 'PRESENT' } else { 'MISSING' }),
        $f,
        $detail
    )

    Add-Result "M5 file: $f" $ok $detail
}

# ------------------------------------------------------------
# 5. BACKEND ARCHITECTURE
# ------------------------------------------------------------

Write-Section '5. BACKEND ARCHITECTURE'

$null = Invoke-Step 'Backend directory structure' {
    Get-ChildItem backend\app -Directory -ErrorAction SilentlyContinue |
        Select-Object Name, FullName
}

$null = Invoke-Step 'Backend application files' {
    Get-ChildItem backend\app -Recurse -File -Include *.py |
        Select-Object -ExpandProperty FullName
} 100

$null = Invoke-Step 'Backend dependencies' {
    Get-ChildItem backend -File -Include pyproject.toml,requirements*.txt,poetry.lock |
        ForEach-Object {
            Write-Output "FILE: $($_.FullName)"
            Get-Content $_.FullName
        }
} 100

$null = Invoke-Step 'Backend API routes' {
    Get-ChildItem backend\app -Recurse -File -Filter *.py |
        Select-String -Pattern 'APIRouter|@router\.|include_router|FastAPI\('
} 100

# ------------------------------------------------------------
# 6. M5 SCHEMA AND ENGINE SCANS
# ------------------------------------------------------------

Write-Section '6. M5 SCHEMA AND ENGINE SCANS'

$m5Code = @(
    'backend\app\schemas\root_pattern.py',
    'backend\app\schemas\root_classification.py',
    'backend\app\schemas\root_pattern_inventory.py',
    'backend\app\root_pattern'
)

$patterns = @(
    @{ Name = 'Root and radical definitions'; Pattern = 'class Root|radicals|root_class|RootClass' },
    @{ Name = 'Template and measure definitions'; Pattern = 'class StemTemplate|TemplateElement|MeasureDefinition|MeasureEntry' },
    @{ Name = 'Stem types'; Pattern = 'perfective_active|perfective_passive|imperfective_active|imperfective_passive|imperative' },
    @{ Name = 'Morphological operations'; Pattern = 'geminate|epenthesis|surface_operations|operation|vowel|affix' },
    @{ Name = 'Provenance and verification'; Pattern = 'Provenance|EvidenceStatus|VerificationStatus|source_checked|unverified' },
    @{ Name = 'Measure inventory'; Pattern = 'XI|XII|XIII|XIV|XV|QI|QII|QIII|QIV|measure_id' },
    @{ Name = 'Engine functions'; Pattern = 'def .*combine|def .*generate|def .*analy|def .*classif|def .*stem' }
)

foreach ($p in $patterns) {
    $c = Invoke-Scan $p.Name $m5Code $p.Pattern '*.py'
    Write-Line "Total matches: $c"
}

# ------------------------------------------------------------
# 7. MEASURE INVENTORY COUNTS
# ------------------------------------------------------------

Write-Section '7. MEASURE INVENTORY'

$measureFile = 'backend\app\root_pattern\measures.py'

if (Test-Path $measureFile) {
    $measureText = Get-Content $measureFile -Raw -Encoding UTF8

    $ids = @(
        'I','II','III','IV','V','VI','VII','VIII','IX','X',
        'XI','XII','XIII','XIV','XV',
        'QI','QII','QIII','QIV'
    )

    foreach ($id in $ids) {
        $escaped = [regex]::Escape($id)
        $count = [regex]::Matches(
            $measureText,
            "(?i)(?:measure_id\s*=\s*['""]$escaped['""]|['""]$escaped['""]\s*:)"
        ).Count

        Write-Line ("{0,-6} possible occurrences: {1}" -f $id, $count)
    }

    $templateCount = [regex]::Matches(
        $measureText,
        'TemplateElement\s*\('
    ).Count

    Write-Line "TemplateElement constructor occurrences: $templateCount"
    Write-Line 'NOTE: textual counts are discovery hints, not proof of actual inventory completeness.'
}
else {
    Write-Line 'Measure inventory file not found.'
}

# ------------------------------------------------------------
# 8. CLASSIFICATION AND FAILURE HANDLING
# ------------------------------------------------------------

Write-Section '8. CLASSIFICATION AND FAILURE-HANDLING REVIEW'

$c = Invoke-Scan 'Classification functions and result handling' @(
    'backend\app\root_pattern',
    'backend\app\schemas'
) 'apply_classification|classify_root|success|error|raise ' '*.py'

Write-Line "Classification-related matches: $c"

# ------------------------------------------------------------
# 9. TEST DISCOVERY
# ------------------------------------------------------------

Write-Section '9. M5 TEST DISCOVERY'

$m5Tests = @(
    Get-ChildItem backend\tests -Recurse -File -Filter '*root_pattern*.py' -ErrorAction SilentlyContinue
)

$m5Tests += @(
    Get-ChildItem backend\tests -Recurse -File -Filter '*root_classification*.py' -ErrorAction SilentlyContinue
)

$m5Tests = @($m5Tests | Sort-Object FullName -Unique)

foreach ($f in $m5Tests) {
    Write-Line $f.FullName.Replace($root + '\', '')
}

Write-Line "M5-related test files: $($m5Tests.Count)"

$null = Invoke-Step 'Pytest configuration' {
    Get-ChildItem backend -Recurse -File -Include pytest.ini,pyproject.toml,conftest.py |
        Select-Object -ExpandProperty FullName
} 50

# ------------------------------------------------------------
# 10. FRONTEND INTEGRATION
# ------------------------------------------------------------

Write-Section '10. FRONTEND INTEGRATION'

$null = Invoke-Step 'Frontend feature directories' {
    Get-ChildItem frontend\src\features -Directory -ErrorAction SilentlyContinue |
        Select-Object -ExpandProperty FullName
}

$null = Invoke-Step 'Frontend root-pattern references' {
    Get-ChildItem frontend\src -Recurse -File -Include *.ts,*.tsx |
        Select-String -Pattern 'root.pattern|rootPattern|RootPattern|morphology|measure'
} 100

$null = Invoke-Step 'Frontend API and hook conventions' {
    Get-ChildItem frontend\src -Recurse -File -Include *.ts,*.tsx |
        Select-String -Pattern 'useQuery|useMutation|fetch\(|axios|apiClient|createApi'
} 100

# ------------------------------------------------------------
# 11. SOURCE PROVENANCE AND LINGUISTIC SAFEGUARDS
# ------------------------------------------------------------

Write-Section '11. SOURCE PROVENANCE AND LINGUISTIC SAFEGUARDS'

$provenancePaths = @(
    'backend\app\schemas',
    'backend\app\root_pattern',
    'docs'
)

$c = Invoke-Scan 'Source verification declarations' $provenancePaths 'source_checked|verification|unverified' '*.*'
Write-Line "Verification matches: $c"

$c = Invoke-Scan 'Dialect and language-profile references' $provenancePaths 'MSA|Classical|Quranic|Cairene|San.?ani|Standard Arabic|archaic_poetic|rare_attested' '*.*'
Write-Line "Language-profile matches: $c"

$c = Invoke-Scan 'Potential placeholders and unresolved issues' $provenancePaths 'TODO|FIXME|XXX|UNVERIFIED|unresolved|not_established' '*.*'
Write-Line "Potential unresolved markers: $c"

$c = Invoke-Scan 'Potential encoding problems' $provenancePaths 'â€™|â€“|ï¿½|Ã' '*.*'
Add-Result 'No obvious encoding corruption' ($c -eq 0) "$c matches"

# ------------------------------------------------------------
# 12. DOCUMENTATION AND PROGRESS TRACKER
# ------------------------------------------------------------

Write-Section '12. DOCUMENTATION AND PROGRESS TRACKER'

$docFiles = @(
    'docs\progress.md',
    'docs\m5-root-pattern-morphology.md',
    'docs\specs',
    'docs\'
)

foreach ($f in $docFiles) {
    if (Test-Path $f) {
        Write-Line "PRESENT: $f"
    }
    else {
        Write-Line "NOT FOUND: $f"
    }
}

if (Test-Path 'docs\progress.md') {
    $null = Invoke-Step 'M5 progress tracker entries' {
        Get-Content docs\progress.md -Encoding UTF8 |
            Select-String -Pattern 'M5|Root-and-Pattern|T01|T02|T03|T04|T05|T06|T07|T08|T09'
    } 100
}

$null = Invoke-Step 'M5-related documentation files' {
    Get-ChildItem docs -Recurse -File -ErrorAction SilentlyContinue |
        Where-Object { $_.Name -match 'm5|root.pattern|morpholog' } |
        Select-Object FullName
}

# ------------------------------------------------------------
# 13. DOCKER ENVIRONMENT
# ------------------------------------------------------------

Write-Section '13. DOCKER ENVIRONMENT'

$docker = Invoke-Step 'Docker Compose services' {
    docker compose ps
}

Add-Result 'Docker compose command' ($docker.Code -eq 0) "exit $($docker.Code)"

$null = Invoke-Step 'Docker Compose configuration' {
    docker compose config --services
}

# ------------------------------------------------------------
# 14. TEST EXECUTION
# ------------------------------------------------------------

if (-not $SkipTests) {
    Write-Section '14. TEST EXECUTION'

    $r = Invoke-Step 'M5 backend schema and inventory tests' {
        docker compose exec -T mizan-backend pytest -q `
            tests/test_root_pattern_schemas.py `
            tests/test_root_pattern_measures.py
    } 30

    Add-Result 'M5 schema and inventory tests' ($r.Code -eq 0) "exit $($r.Code)"

    $r = Invoke-Step 'All backend tests' {
        docker compose exec -T mizan-backend pytest -q
    } 30

    $s = ($r.Output | Select-String -Pattern '\d+ passed|failed|error' | Select-Object -Last 1)
    Add-Result 'Full backend pytest' ($r.Code -eq 0) "$s"

    $r = Invoke-Step 'Frontend build' {
        docker compose exec -T mizan-frontend npm run build
    } 20

    Add-Result 'Frontend build' ($r.Code -eq 0) "exit $($r.Code)"

    $r = Invoke-Step 'Frontend lint' {
        docker compose exec -T mizan-frontend npm run lint
    } 30

    Add-Result 'Frontend lint' ($r.Code -eq 0) "exit $($r.Code)"

    $r = Invoke-Step 'Frontend tests' {
        docker compose exec -T mizan-frontend npm test
    } 30

    Add-Result 'Frontend tests' ($r.Code -eq 0) "exit $($r.Code)"
}
else {
    Write-Section '14. TEST EXECUTION SKIPPED'
    Write-Line 'Tests were skipped using -SkipTests.'
}

# ------------------------------------------------------------
# 15. COMPLETE REPOSITORY FILE INVENTORY
# ------------------------------------------------------------

if ($Full) {
    Write-Section '15. FULL REPOSITORY FILE INVENTORY'

    $null = Invoke-Step 'Tracked repository files' {
        git ls-files
    }
}

# ------------------------------------------------------------
# 16. SUMMARY
# ------------------------------------------------------------

Write-Section '16. AUDIT SUMMARY'

$table = ($results | Format-Table -AutoSize -Wrap | Out-String -Width 220)

foreach ($l in ($table -split "`r?`n")) {
    Write-Line $l
}

$failed = @($results | Where-Object { $_.Status -eq 'FAIL' }).Count
$passed = @($results | Where-Object { $_.Status -eq 'PASS' }).Count

Write-Line ''
Write-Line "PASSED CHECKS: $passed"
Write-Line "FAILED CHECKS: $failed"

Write-Line ''
Write-Line 'IMPORTANT AUDIT LIMITATIONS:'
Write-Line '- File existence does not prove implementation correctness.'
Write-Line '- Textual measure counts do not prove linguistic completeness.'
Write-Line '- Passing software tests do not prove linguistic source verification.'
Write-Line '- This report does not authorize changes to the repository.'
Write-Line '- Claude must inspect the actual source files before implementation.'

[System.IO.File]::WriteAllLines(
    $OutFile,
    $lines,
    (New-Object System.Text.UTF8Encoding($true))
)

Write-Host ''
Write-Host "Audit saved: $OutFile" -ForegroundColor Green
Write-Host 'Share this TXT report and your repository ZIP with Claude.' -ForegroundColor Green