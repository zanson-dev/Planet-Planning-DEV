$ErrorActionPreference = "Stop"

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$repoRoot = Resolve-Path (Join-Path $scriptDir "..\\..")
Set-Location $repoRoot

$flaskPort = if ($env:FLASK_PORT) { [int]$env:FLASK_PORT } else { 5000 }
$denoPort = if ($env:DENO_PORT) { [int]$env:DENO_PORT } else { 8000 }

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

function Matches-ExpectedProcess {
  param(
    [object]$proc,
    [string]$expectedPath,
    [string]$expectedFile,
    [string[]]$allowedNames
  )

  if (-not $proc) { return $false }
  $cmd = if ($proc.CommandLine) { $proc.CommandLine } else { "" }
  if ($cmd) {
    $cmdLower = $cmd.ToLowerInvariant()
    if ($expectedPath) {
      $expectedLower = $expectedPath.ToLowerInvariant()
      if ($cmdLower.Contains($expectedLower)) { return $true }
    }
    if ($expectedFile) {
      $expectedFileLower = $expectedFile.ToLowerInvariant()
      if ($cmdLower.Contains($expectedFileLower)) { return $true }
    }
  }

  $name = if ($proc.Name) { $proc.Name } else { "" }
  if (-not $name) {
    $name = (Get-Process -Id $proc.ProcessId -ErrorAction SilentlyContinue).Name
  }
  if ($name) {
    foreach ($allowed in $allowedNames) {
      if ($name -ieq $allowed) { return $true }
    }
  }
  return $false
}

$flaskConns = Get-ListeningConnections $flaskPort
$denoConns = Get-ListeningConnections $denoPort

$is_running = ($flaskConns.Count -gt 0) -or ($denoConns.Count -gt 0)

$wslRunning = $false
$wslExe = Get-Command wsl.exe -ErrorAction SilentlyContinue
if ($wslExe) {
  $wslDistro = if ($env:WSL_DISTRO) { $env:WSL_DISTRO } elseif ($env:PPP_WSL_DISTRO) { $env:PPP_WSL_DISTRO } else { "" }
  $wslArgs = @()
  if ($wslDistro) {
    $wslArgs += @("-d", $wslDistro)
  }
  $wslArgs += @("bash", "-lc", "pgrep -f 'run.py' >/dev/null && echo flask; pgrep -f 'deno_server.ts' >/dev/null && echo deno")
  try {
    $wslOutput = & wsl.exe @wslArgs 2>$null
    if ($wslOutput) { $wslRunning = $true }
  } catch {
    $wslRunning = $false
  }
}

$is_running = $is_running -or $wslRunning
if (-not $is_running) {
  Write-Host "No Flask/Deno servers running."
  exit 0
}

$expectedFlaskPath = Join-Path $repoRoot "run.py"
$expectedDenoPath = Join-Path $repoRoot "app\\deno_server.ts"

$targets = @()
foreach ($conn in $flaskConns) {
  $targets += [pscustomobject]@{ Role = "flask"; Pid = $conn.OwningProcess }
}
foreach ($conn in $denoConns) {
  $targets += [pscustomobject]@{ Role = "deno"; Pid = $conn.OwningProcess }
}

$targets = $targets | Sort-Object -Property Pid -Unique
foreach ($target in $targets) {
  $pid = [int]$target.Pid
  if ($pid -le 0) { continue }
  $proc = Get-ProcessInfo $pid
  if ($target.Role -eq "flask") {
    $expectedPath = $expectedFlaskPath
    $expectedFile = "run.py"
    $allowedNames = @("python", "python3", "pythonw")
  } else {
    $expectedPath = $expectedDenoPath
    $expectedFile = "deno_server.ts"
    $allowedNames = @("deno")
  }

  if (-not (Matches-ExpectedProcess -proc $proc -expectedPath $expectedPath -expectedFile $expectedFile -allowedNames $allowedNames)) {
    Write-Warning "Skipping PID $pid (unexpected process for $($target.Role))."
    continue
  }

  Write-Host "Stopping $($target.Role) PID $pid"
  Stop-Process -Id $pid -Force -ErrorAction SilentlyContinue
}

if ($wslRunning -and $wslExe) {
  $wslDistro = if ($env:WSL_DISTRO) { $env:WSL_DISTRO } elseif ($env:PPP_WSL_DISTRO) { $env:PPP_WSL_DISTRO } else { "" }
  $wslArgs = @()
  if ($wslDistro) {
    $wslArgs += @("-d", $wslDistro)
  }
  $wslArgs += @("bash", "-lc", "pkill -f 'run.py' || true; pkill -f 'deno_server.ts' || true")
  try {
    & wsl.exe @wslArgs | Out-Null
  } catch {
  }
}
