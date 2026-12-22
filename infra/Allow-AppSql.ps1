# Run after the Container App exists. This script writes Terraform inputs only.
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
$raw = terraform output -json outbound_ips
if ($LASTEXITCODE -ne 0) { throw 'Could not read Container App outbound IPs.' }
$ips = @((($raw | Out-String) | ConvertFrom-Json))
if ($ips.Count -eq 0) { throw 'No outbound IPs returned; confirm the app is provisioned.' }
$file = Join-Path $PSScriptRoot 'sql-firewall.auto.tfvars.json'
[System.IO.File]::WriteAllText($file, (@{sql_allowed_ips = $ips} | ConvertTo-Json), [System.Text.UTF8Encoding]::new($false))
Write-Host 'SQL firewall inputs updated. Run terraform plan and terraform apply.'
