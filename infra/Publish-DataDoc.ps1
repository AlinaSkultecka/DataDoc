# Run from DataDoc/infra after the first terraform apply.
# Windows PowerShell 5.1 or PowerShell 7; Docker Desktop must be running.
param([string]$Tag = "v1")
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
function Check-Exit($Step) {
    if ($LASTEXITCODE -ne 0) { throw "$Step failed (exit $LASTEXITCODE). Stop and fix the error." }
}
function Read-Output($Name) {
    $result = terraform output -raw $Name
    Check-Exit "terraform output $Name"
    return ($result | Out-String).Trim()
}
if (-not $env:TF_VAR_sql_admin_password) { throw 'Set TF_VAR_sql_admin_password to the same SQL password used for the first apply.' }
if ($Tag -notmatch '^[A-Za-z0-9_][A-Za-z0-9_.-]{0,127}$') { throw 'Invalid Docker image tag.' }
$vault = Read-Output 'key_vault_name'
$acr = Read-Output 'registry_name'
$registry = Read-Output 'registry_server'

# Keep external API keys out of Terraform state and command history.
# Azure CLI briefly receives the plaintext as a process argument.
foreach ($name in @('openai-api-key', 'pinecone-api-key', 'serpapi-key')) {
    $secure = Read-Host "Enter $name" -AsSecureString
    $plain = [System.Net.NetworkCredential]::new('', $secure).Password
    if ([string]::IsNullOrWhiteSpace($plain)) { throw "$name cannot be empty." }
    try {
        az keyvault secret set --vault-name $vault --name $name --value $plain --output none
        Check-Exit "Setting $name"
    } finally { Remove-Variable plain -ErrorAction SilentlyContinue }
}
az keyvault secret set --vault-name $vault --name sql-password --value $env:TF_VAR_sql_admin_password --output none
Check-Exit 'Setting SQL secret'

az acr login --name $acr
Check-Exit 'ACR login'
Push-Location ..
try {
    docker build --platform linux/amd64 -f backend/Dockerfile -t "${registry}/datadoc-backend:${Tag}" .
    Check-Exit 'Backend build'
    docker build --platform linux/amd64 -f frontend/Dockerfile.azure -t "${registry}/datadoc-frontend:${Tag}" frontend
    Check-Exit 'Frontend build'
    docker push "${registry}/datadoc-backend:${Tag}"
    Check-Exit 'Backend push'
    docker push "${registry}/datadoc-frontend:${Tag}"
    Check-Exit 'Frontend push'
} finally { Pop-Location }

# Do not create the app until both images and all secrets exist.
# Keep a single replica alive during the database setup.
$config = @{ deploy_app = $true; image_tag = $Tag; min_replicas = 1 }
$file = Join-Path $PSScriptRoot 'deployment.auto.tfvars.json'
[System.IO.File]::WriteAllText($file, ($config | ConvertTo-Json), [System.Text.UTF8Encoding]::new($false))
Write-Host 'Images published. Run terraform plan and terraform apply.'
