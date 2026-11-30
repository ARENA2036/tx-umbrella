# deploy.ps1 - deploy the txcd Argo CD (and Vault only if deploy_vault = true) into the alpha cluster.
#  1. Asks for the client secret of the `argocd` client in Keycloak B (centralidp-txcd, realm
#     CX-Central) unless TF_VAR_argocd_oidc_client_secret is already set. Input is hidden and
#     kept only in this process; nothing is printed or saved.
#  2. terraform init (state in the cluster), plan, apply that exact plan.
# Usage (from this folder):  & .\deploy.ps1            add -PlanOnly to stop after the plan

param([switch]$PlanOnly)
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot

if (-not (Test-Path backend.hcl)) { Copy-Item backend.hcl.example backend.hcl }

if (-not $env:TF_VAR_argocd_oidc_client_secret) {
  Write-Host 'Keycloak B > CX-Central > Clients > argocd > Credentials > Client secret'
  $sec = Read-Host 'Paste the Keycloak B argocd client secret' -AsSecureString
  $env:TF_VAR_argocd_oidc_client_secret = [Runtime.InteropServices.Marshal]::PtrToStringBSTR(
    [Runtime.InteropServices.Marshal]::SecureStringToBSTR($sec))
}
if (-not $env:TF_VAR_argocd_oidc_client_secret) { throw 'Keycloak B client secret is missing.' }

function Invoke-Tf { & terraform @args; if ($LASTEXITCODE -ne 0) { throw "terraform $($args[0]) failed ($LASTEXITCODE)" } }

try {
  Invoke-Tf init '-input=false' '-backend-config=backend.hcl'
  Invoke-Tf plan '-input=false' '-out=txcd.tfplan'
  if ($PlanOnly) { Write-Host 'Plan only - nothing applied.'; return }
  Invoke-Tf apply '-input=false' 'txcd.tfplan'
  Invoke-Tf output
} finally {
  Remove-Item Env:\TF_VAR_argocd_oidc_client_secret -ErrorAction SilentlyContinue
  Remove-Item txcd.tfplan -ErrorAction SilentlyContinue   # the plan file contains the secret
}
