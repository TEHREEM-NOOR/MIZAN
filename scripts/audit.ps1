param(
  [string]$Milestone = 'M4',
  [string]$BaseBranch = 'main',
  [string]$OutDir = 'audit-reports',
  [switch]$SkipTests,
  [switch]$Full,
  [string[]]$ExpectedFiles = @(
    'backend\app\schemas\phonotactics.py',
    'backend\app\schemas\syllable.py',
    'backend\app\schemas\syllabification.py',
    'backend\app\syllable\phonotactics.py',
    'backend\app\syllable\representation.py',
    'backend\app\syllable\input_reader.py',
    'backend\app\syllable\syllabifier.py',
    'backend\tests\test_phonotactics.py',
    'backend\tests\test_syllable_representation.py',
    'backend\tests\test_syllabification.py'
  )
)

$ErrorActionPreference = 'Continue'
$top = (git rev-parse --show-toplevel) 2>$null
if (-not $top) { Write-Host 'Run this inside the git repository.'; exit 1 }
Set-Location $top
$root = (Get-Location).Path
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
$OutFile = Join-Path $OutDir "audit-$Milestone-$stamp.txt"

$lines = New-Object System.Collections.Generic.List[string]
$results = New-Object System.Collections.Generic.List[object]

function Write-Line([string]$t) { $lines.Add($t); Write-Host $t }
function Write-Section([string]$t) {
  Write-Line ''; Write-Line ('=' * 78); Write-Line $t; Write-Line ('=' * 78)
}
function Add-Result([string]$name, [bool]$ok, [string]$detail) {
  $status = 'FAIL'; if ($ok) { $status = 'PASS' }
  $results.Add([pscustomobject]@{ Check = $name; Status = $status; Detail = $detail })
}
function Invoke-Step([string]$Label, [scriptblock]$Block, [int]$Tail = 0) {
  Write-Line ''; Write-Line ">>> $Label"
  $global:LASTEXITCODE = 0
  $out = @(& $Block 2>&1 | ForEach-Object { "$_" })
  $code = $LASTEXITCODE
  $show = $out
  if ($Tail -gt 0 -and $code -eq 0 -and -not $Full -and $out.Count -gt $Tail) {
    Write-Line "[trimmed: last $Tail of $($out.Count) lines; use -Full for everything]"
    $show = $out[($out.Count - $Tail)..($out.Count - 1)]
  }
  foreach ($l in $show) { Write-Line $l }
  Write-Line "[exit code: $code]"
  return [pscustomobject]@{ Code = $code; Output = $out }
}
function Invoke-Scan([string]$Label, [string[]]$Paths, [string]$Pattern, [string]$Filter = '*') {
  Write-Line ''; Write-Line ">>> scan: $Label  (pattern: $Pattern)"
  $files = @($Paths | ForEach-Object { Get-ChildItem $_ -Recurse -File -Filter $Filter -ErrorAction SilentlyContinue })
  $hits = @($files | Select-String -Pattern $Pattern)
  if ($hits.Count -eq 0) { Write-Line '(no matches)' }
  else {
    foreach ($h in ($hits | Select-Object -First 40)) {
      Write-Line ('{0}:{1}: {2}' -f $h.Path.Replace($root + '\', ''), $h.LineNumber, $h.Line.Trim())
    }
    if ($hits.Count -gt 40) { Write-Line "... $($hits.Count - 40) more" }
  }
  return $hits.Count
}

Write-Section "MIZAN AUDIT - $Milestone - $stamp"
Write-Line "Repository : $root"
Write-Line "PowerShell : $($PSVersionTable.PSVersion)"
Write-Line "Machine    : $env:COMPUTERNAME"
Write-Line "Base branch: $BaseBranch"
Write-Line "Tests run  : $(-not $SkipTests)"

Write-Section '1. GIT'
$branch = (git branch --show-current)
Write-Line "Current branch: $branch"
$null = Invoke-Step 'git status' { git status }
$null = Invoke-Step 'git log (15)' { git log --oneline -15 }
$null = Invoke-Step "commits since $BaseBranch" { git log --oneline "$BaseBranch..HEAD" }
$null = Invoke-Step 'tags' { git tag }
$null = Invoke-Step "diff stat vs $BaseBranch" { git diff --stat "$BaseBranch...HEAD" }
$dirty = @(git status --porcelain)
Add-Result 'working tree clean' ($dirty.Count -eq 0) "$($dirty.Count) uncommitted entries"

Write-Section '2. CHANGED AND NEW FILES (lines)'
$changed = @(git diff --name-only "$BaseBranch...HEAD" 2>$null)
$untracked = @(git ls-files --others --exclude-standard)
foreach ($f in (($changed + $untracked) | Sort-Object -Unique)) {
  if ($f -and (Test-Path $f)) {
    $n = (Get-Content $f -ErrorAction SilentlyContinue | Measure-Object -Line).Lines
    Write-Line ('{0,6}  {1}' -f $n, $f)
  }
}
Write-Line "changed vs base: $($changed.Count); untracked: $($untracked.Count)"

Write-Section '3. EXPECTED FILES'
foreach ($f in $ExpectedFiles) {
  $ok = Test-Path $f
  $size = ''; if ($ok) { $size = "$((Get-Item $f).Length) bytes" } else { $size = 'MISSING' }
  Write-Line ('{0,-7} {1}  {2}' -f $(if ($ok) { 'present' } else { 'MISSING' }), $f, $size)
  Add-Result "file: $f" $ok $size
}

Write-Section '4. SOURCE SCANS'
$m4code = @('backend\app\syllable', 'backend\app\schemas\phonotactics.py', 'backend\app\schemas\syllable.py', 'backend\app\schemas\syllabification.py')
$c = Invoke-Scan 'dialect or other-source leakage in M4 code' $m4code 'cairene|san.?ani|watson|fischer|classical|quranic' '*.py'
Add-Result 'no dialect leakage in M4 code' ($c -eq 0) "$c hits"
$c = Invoke-Scan 'records marked source_checked (should be 0 until owner verifies)' @('backend\app\phonology', 'backend\app\syllable', 'backend\app\knowledge') 'verification="source_checked"' '*.py'
Add-Result 'no source_checked claims' ($c -eq 0) "$c hits"
$c = Invoke-Scan 'JSX closing tags inside .ts files' @('frontend\src') '</[A-Za-z]+>' '*.ts'
Add-Result 'no JSX in .ts files' ($c -eq 0) "$c hits"
$c = Invoke-Scan 'TODO / FIXME / XXX in backend and frontend source' @('backend\app', 'frontend\src') 'TODO|FIXME|XXX'
Write-Line "TODO-style markers: $c"

Write-Section '5. DOCKER'
$null = Invoke-Step 'docker compose ps' { docker compose ps }

Write-Section '6. PROGRESS TRACKER (M4 lines)'
if (Test-Path 'docs\progress.md') {
  Get-Content 'docs\progress.md' -Encoding UTF8 | Select-String -Pattern 'M4|Milestone 4' | ForEach-Object { Write-Line $_.Line }
} else { Write-Line 'docs\progress.md not found' }

if (-not $SkipTests) {
  Write-Section '7. TESTS (inside Docker)'
  $r = Invoke-Step 'backend: pytest -q' { docker compose exec -T mizan-backend pytest -q } 20
  $s = ($r.Output | Select-String -Pattern '\d+ (passed|failed|error)' | Select-Object -Last 1)
  Add-Result 'backend pytest' ($r.Code -eq 0) "$s"
  $r = Invoke-Step 'frontend: npm run build' { docker compose exec -T mizan-frontend npm run build } 12
  Add-Result 'frontend build' ($r.Code -eq 0) "exit $($r.Code)"
  $r = Invoke-Step 'frontend: npm run lint' { docker compose exec -T mizan-frontend npm run lint } 30
  Add-Result 'frontend lint' ($r.Code -eq 0) "exit $($r.Code)"
  $r = Invoke-Step 'frontend: npm test' { docker compose exec -T mizan-frontend npm test } 25
  $s = ($r.Output | Select-String -Pattern 'Tests\s+\d+ passed' | Select-Object -Last 1)
  Add-Result 'frontend tests' ($r.Code -eq 0) "$s"
}

Write-Section 'SUMMARY'
$table = ($results | Format-Table -AutoSize -Wrap | Out-String -Width 200)
foreach ($l in ($table -split "`r?`n")) { Write-Line $l }
$failed = @($results | Where-Object { $_.Status -eq 'FAIL' }).Count
Write-Line "FAILED CHECKS: $failed"

[System.IO.File]::WriteAllLines((Join-Path $root $OutFile), $lines, (New-Object System.Text.UTF8Encoding($true)))
Write-Host ''
Write-Host "Saved: $OutFile  (share this file)" -ForegroundColor Green
