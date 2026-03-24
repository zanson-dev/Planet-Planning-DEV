$ErrorActionPreference = "Stop"

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$repoRoot = Resolve-Path (Join-Path $scriptDir "..\\..")
Set-Location $repoRoot

$flaskPort = if ($env:FLASK_PORT) { [int]$env:FLASK_PORT } else { 5000 }
<<<<<<< Updated upstream
<<<<<<< Updated upstream
$denoPort = if ($env:DENO_PORT) { [int]$env:DENO_PORT } else { 8000 }
=======
$flaskHost = if ($env:FLASK_HOST) { $env:FLASK_HOST } else { "127.0.0.1" }
>>>>>>> Stashed changes
=======
$flaskHost = if ($env:FLASK_HOST) { $env:FLASK_HOST } else { "127.0.0.1" }
>>>>>>> Stashed changes

function Get-ListeningConnections([int]$port) {
  if (Get-Command Get-NetTCPConnection -ErrorAction SilentlyContinue) {
    try {
      return @(Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue)
    } catch {
      return @()
    }
  }

  $results = @()
  $lines = netstat -ano -p tcp | Select-String -Pattern "LISTENING" | Select-String -Pattern (":$port\s")
  foreach ($line in $lines) {
    if ($line.Line -match "^\s*TCP\s+(\S+)\s+(\S+)\s+LISTENING\s+(\d+)\s*$") {
      $results += [pscustomobject]@{
        LocalAddress = $matches[1]
        RemoteAddress = $matches[2]
        State = "Listen"
        OwningProcess = [int]$matches[3]
      }
    }
  }
  return $results
}

function Get-ProcessInfo([int]$pid) {
  try {
    return Get-CimInstance Win32_Process -Filter "ProcessId=$pid"
  } catch {
    return $null
  }
}

function Truncate([string]$text, [int]$limit = 200) {
  if (-not $text) { return "" }
  if ($text.Length -le $limit) { return $text }
  return $text.Substring(0, $limit) + "..."
}

function Show-HealthSummary([string]$hostName, [int]$port) {
  $healthUrl = "http://$hostName`:$port/__health.json"
  try {
    $response = Invoke-RestMethod -Uri $healthUrl -Method Get -TimeoutSec 2
  } catch {
    return
  }

  $summary = if ($response.summary) { $response.summary } else { $null }
  $warnings = @()
  if ($response.warnings) {
    $warnings = @($response.warnings)
  }
  $components = ($warnings | ForEach-Object { $_.component } | Where-Object { $_ } | Sort-Object -Unique) -join ","
  if (-not $components) { $components = "-" }

  $ok = if ($null -ne $response.ok) { [string]$response.ok } else { "unknown" }
  $failedChecks = if ($summary) { $summary.failed_checks } else { 0 }
  $warningCount = if ($summary) { $summary.warning_count } else { $warnings.Count }
  Write-Host "Health: health.ok=$ok failed_checks=$failedChecks warnings=$warningCount warning_components=$components"
}

$flaskConns = Get-ListeningConnections $flaskPort
$denoConns = Get-ListeningConnections $denoPort

$is_running = ($flaskConns.Count -gt 0) -or ($denoConns.Count -gt 0)

Write-Host "Repo: $repoRoot"
Write-Host "Flask port: $flaskPort"
Write-Host "Deno port: $denoPort"
Write-Host "is_running=$is_running"

function Write-ConnReport {
  param(
    [string]$role,
    [object[]]$connections
  )
  if (-not $connections -or $connections.Count -eq 0) {
    Write-Host "$role: no listeners"
    return
  }
  foreach ($conn in $connections) {
    $pid = [int]$conn.OwningProcess
    $proc = Get-ProcessInfo $pid
    $name = if ($proc) { $proc.Name } else { "" }
    $cmd = if ($proc) { Truncate $proc.CommandLine } else { "" }
    Write-Host "$role: PID=$pid NAME=$name CMD=$cmd"
  }
  Show-HealthSummary -hostName $flaskHost -port $flaskPort
}

Write-ConnReport -role "Flask" -connections $flaskConns
Write-ConnReport -role "Deno" -connections $denoConns

$keywordMatches = @()
try {
  $keywordMatches = Get-CimInstance Win32_Process | Where-Object {
    $_.CommandLine -match "run\.py" -or $_.CommandLine -match "deno_server\.ts"
  }
} catch {
  $keywordMatches = @()
}

if ($keywordMatches.Count -gt 0) {
  Write-Host "Matched processes:"
  foreach ($proc in $keywordMatches) {
    $cmd = Truncate $proc.CommandLine
    Write-Host "PID=$($proc.ProcessId) NAME=$($proc.Name) CMD=$cmd"
  }
}

$wslExe = Get-Command wsl.exe -ErrorAction SilentlyContinue
if ($wslExe) {
  $wslDistro = if ($env:WSL_DISTRO) { $env:WSL_DISTRO } elseif ($env:PPP_WSL_DISTRO) { $env:PPP_WSL_DISTRO } else { "" }
  $wslArgs = @()
  if ($wslDistro) {
    $wslArgs += @("-d", $wslDistro)
  }
  $wslArgs += @("bash", "-lc", "pgrep -af 'run.py|deno_server.ts' || true")
  try {
    $wslOutput = & wsl.exe @wslArgs 2>$null
    if ($wslOutput) {
      Write-Host "WSL processes:"
      $wslOutput | ForEach-Object { Write-Host $_ }
      $is_running = $true
    }
  } catch {
  }
}
