$sshDir = Join-Path $env:USERPROFILE ".ssh"
$configPath = Join-Path $sshDir "config"

New-Item -ItemType Directory -Force -Path $sshDir | Out-Null
if (-not (Test-Path $configPath)) {
  New-Item -ItemType File -Force -Path $configPath | Out-Null
}

$config = Get-Content $configPath -Raw
if ($config -notmatch "(?ms)^Host gitlab\.com\s") {
@"
Host gitlab.com
  HostName gitlab.com
  User git
  IdentityFile ~/.ssh/id_ed25519
  IdentitiesOnly yes
"@ | Add-Content -Path $configPath
}

Start-Service ssh-agent
ssh-add "$env:USERPROFILE\.ssh\id_ed25519"
ssh-add -l
