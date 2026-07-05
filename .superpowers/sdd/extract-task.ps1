param(
  [Parameter(Mandatory=$true)][int]$N,
  [string]$Plan = "docs/superpowers/plans/2026-07-04-marketx.md",
  [string]$OutDir = ".superpowers/sdd"
)
$ErrorActionPreference = "Stop"
$lines = Get-Content -LiteralPath $Plan -Encoding UTF8
$startPattern = "^##\s+Task\s+$N\b"
$nextPattern = "^##\s+Task\s+\d"
$start = ($lines | Select-String -Pattern $startPattern | Select-Object -First 1).LineNumber
if (-not $start) { Write-Error "Task $N not found"; exit 3 }
$end = $lines.Count
for ($i = $start; $i -lt $lines.Count; $i++) {
  if ($lines[$i] -match $nextPattern -and $i -gt ($start - 1)) { $end = $i; break }
}
$body = $lines[($start - 1)..($end - 1)] -join "`n"
if (-not (Test-Path $OutDir)) { New-Item -ItemType Directory -Path $OutDir -Force | Out-Null }
$out = Join-Path $OutDir "task-$N-brief.md"
[System.IO.File]::WriteAllText((Resolve-Path ".").Path + "\" + $out, $body + "`n", (New-Object System.Text.UTF8Encoding $false))
Write-Output $out
