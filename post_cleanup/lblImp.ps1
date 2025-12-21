$ErrorActionPreference = "Stop"

$baseUrl = "https://gitlab.com/api/v4"
$projectId = 121242858
$token = $env:GITLAB_TOKEN
if (-not $token) { throw "Set GITLAB_TOKEN to a PAT with api scope." }

$headers = @{ "PRIVATE-TOKEN" = $token }
$labelsPath = Join-Path $PSScriptRoot "labels.csv"
$labels = Import-Csv -Path $labelsPath

try {
  Invoke-RestMethod -Method Get -Uri "$baseUrl/projects/$projectId" -Headers $headers | Out-Null
} catch {
  throw "GitLab token invalid or lacks access. Ensure PAT has api scope and user can access project $projectId."
}

foreach ($label in $labels) {
  $body = @{
    name = $label.Name
    color = $label.Color
    description = $label.Description
  } | ConvertTo-Json

  try {
    Invoke-RestMethod -Method Post -Uri "$baseUrl/projects/$projectId/labels" -Headers $headers -Body $body -ContentType "application/json"
    Write-Host "Created $($label.Name)"
  } catch {
    $resp = $_.Exception.Response
    if ($resp -and $resp.StatusCode.Value__ -eq 409) {
      $updateBody = @{
        name = $label.Name
        new_name = $label.Name
        color = $label.Color
        description = $label.Description
      } | ConvertTo-Json

      Invoke-RestMethod -Method Put -Uri "$baseUrl/projects/$projectId/labels" -Headers $headers -Body $updateBody -ContentType "application/json"
      Write-Host "Updated $($label.Name)"
    } else {
      throw
    }
  }
}
