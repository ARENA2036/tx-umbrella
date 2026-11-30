# vault-bootstrap.ps1 - one-time setup of the txcd Vault after deploy.ps1 installed it.
#  1. vault operator init (5 key shares, threshold 3)
#  2. stores the unseal keys in Secret vault-unseal-keys (keys.json) -> the vault-unsealer uses it
#  3. waits until Vault is unsealed (unseals itself if the unsealer has not done it yet)
#  4. configures what the Argo CD Vault Plugin (AVP) needs:
#       - KV v2 secrets engine at "secret/"
#       - Kubernetes auth, role "argocd" for ServiceAccount argocd-txcd-repo-server
#       - policy "argocd": read-only on secret/*
# The root token is shown ONCE in this terminal: store it in your password manager.
# Nothing is written to disk. Safe to re-run: init is skipped if Vault is already initialized
# (then it asks for a token to (re)apply step 4).
# Usage (from this folder):  & .\vault-bootstrap.ps1
#
# -RotateRoot: replace the root token. Builds a new one with `vault operator generate-root`
# from the unseal keys in Secret vault-unseal-keys, revokes every other root token, shows the
# new one ONCE (save it, press Enter, the screen is cleared). Needs no old token.
#   & .\vault-bootstrap.ps1 -RotateRoot

param(
  [switch]$RotateRoot,
  [string]$Namespace  = 'argocd-txcd',
  [string]$Pod        = 'vault-txcd-0',
  [string]$KeysSecret = 'vault-unseal-keys',
  [string]$KvMount    = 'secret',
  [string]$AvpSA      = 'argocd-txcd-repo-server',
  [string]$KubeConfig = '',
  [string]$Context    = 'alpha'
)
# 'Continue', not 'Stop': in Windows PowerShell 5.1, 'Stop' turns any stderr line of a native
# command into a terminating error (e.g. kubectl's "command terminated with exit code 2", which
# `vault status` returns while Vault is sealed). Failures are checked explicitly below instead.
$ErrorActionPreference = 'Continue'
# Kubeconfig: -KubeConfig, else kubeconfig_path from terraform.tfvars (git-ignored, same file
# Terraform uses), else $env:KUBECONFIG, else ~/.kube/config.
if (-not $KubeConfig) {
  $tfvars = Join-Path $PSScriptRoot 'terraform.tfvars'
  if (Test-Path $tfvars) {
    $m = Select-String -Path $tfvars -Pattern '^\s*kubeconfig_path\s*=\s*"([^"]+)"' | Select-Object -First 1
    if ($m) { $KubeConfig = $m.Matches[0].Groups[1].Value }
  }
}
if (-not $KubeConfig) { $KubeConfig = if ($env:KUBECONFIG) { $env:KUBECONFIG } else { Join-Path $HOME '.kube/config' } }
$k =@('--kubeconfig', $KubeConfig, '--context', $Context, '-n', $Namespace)

function Get-VaultStatus {
  $out = & kubectl @k exec $Pod -c vault -- vault status -format=json 2>$null | Out-String
  if (-not $out.Trim()) { throw "Cannot read Vault status from $Pod (is the pod Running?)" }
  $out | ConvertFrom-Json
}

# Runs a shell script inside the Vault container; the script (and any token in it) goes via stdin.
function Invoke-VaultShell([string]$Script) {
  $Script = $Script.Replace("`r`n", "`n") + "`nexit 0`n"
  $Script | & kubectl @k exec -i $Pod -c vault -- sh
  if ($LASTEXITCODE -ne 0) { throw "Command inside $Pod failed ($LASTEXITCODE)" }
}

# Same, but returns the script's stdout instead of printing it.
function Get-VaultShellOutput([string]$Script) {
  $Script = $Script.Replace("`r`n", "`n") + "`nexit 0`n"
  $out = $Script | & kubectl @k exec -i $Pod -c vault -- sh | Out-String
  if ($LASTEXITCODE -ne 0) { throw "Command inside $Pod failed ($LASTEXITCODE)" }
  $out
}

if ($RotateRoot) {
  if ((Get-VaultStatus).sealed) { throw 'Vault is sealed - unseal it first.' }

  $b64 = & kubectl @k get secret $KeysSecret -o 'jsonpath={.data.keys\.json}'
  if ($LASTEXITCODE -ne 0 -or -not $b64) { throw "Cannot read Secret $Namespace/$KeysSecret" }
  $keys = @(([Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($b64)) | ConvertFrom-Json).keys)
  $b64 = $null

  Write-Host 'Generating a new root token from the unseal keys ...'
  Invoke-VaultShell 'vault operator generate-root -cancel >/dev/null 2>&1 || true'
  $gen = (Get-VaultShellOutput 'vault operator generate-root -init -format=json') | ConvertFrom-Json
  if (-not $gen.nonce -or -not $gen.otp) { throw 'generate-root -init returned no nonce/OTP.' }

  $encoded = $null
  foreach ($key in $keys) {
    $r = (Get-VaultShellOutput "vault operator generate-root -nonce='$($gen.nonce)' -format=json '$key'") | ConvertFrom-Json
    if ($r.complete) { $encoded = if ($r.encoded_token) { $r.encoded_token } else { $r.encoded_root_token }; break }
  }
  $keys = $null
  if (-not $encoded) {
    Invoke-VaultShell 'vault operator generate-root -cancel >/dev/null 2>&1 || true'
    throw 'Root token generation did not complete (not enough valid unseal keys?).'
  }
  $newToken = (Get-VaultShellOutput "vault operator generate-root -decode='$encoded' -otp='$($gen.otp)'").Trim()
  $gen = $null; $encoded = $null
  if ($newToken -notmatch '^hvs\.') { throw 'Could not decode the new root token.' }

  # Revoke every other root token (incl. the old one) - found by accessor, so no old token needed.
  $revoke = @'
set -e
export VAULT_TOKEN='__TOKEN__'
self=$(vault token lookup -format=json | sed -n 's/.*"accessor": *"\([^"]*\)".*/\1/p' | head -1)
n=0
for a in $(vault list -format=json auth/token/accessors | tr -d '[]", '); do
  [ -z "$a" ] && continue
  [ "$a" = "$self" ] && continue
  if vault token lookup -format=json -accessor "$a" | grep -q '"root"'; then
    vault token revoke -accessor "$a" >/dev/null
    n=$((n + 1))
  fi
done
echo "Revoked $n other root token(s)."
'@
  Invoke-VaultShell $revoke.Replace('__TOKEN__', $newToken)

  try {
    Write-Host ''
    Write-Host '============= NEW ROOT TOKEN - shown once, save it in your password manager =============' -ForegroundColor Yellow
    Write-Host $newToken
    Write-Host '=============================================================================================' -ForegroundColor Yellow
    Read-Host 'Press Enter after you saved the new root token (the screen will be cleared)' | Out-Null
  } finally {
    Clear-Host   # also runs on Ctrl+C
    $newToken = $null
  }
  Write-Host 'Root token rotated. The old root token no longer works.'
  return
}

$status = Get-VaultStatus
$token  = $null

if (-not $status.initialized) {
  Write-Host 'Initializing Vault ...'
  $initOut = & kubectl @k exec $Pod -c vault -- vault operator init -key-shares=5 -key-threshold=3 -format=json | Out-String
  if ($LASTEXITCODE -ne 0) { throw "vault operator init failed ($LASTEXITCODE)" }
  $init = $initOut | ConvertFrom-Json
  $initOut = $null
  if (-not $init.root_token) { throw 'vault operator init returned no root token.' }

  # Unseal keys -> Secret (kubectl create, not apply: no copy in a last-applied annotation)
  $keysJson = @{ keys = @($init.unseal_keys_b64) } | ConvertTo-Json -Compress
  $secret = @{
    apiVersion = 'v1'; kind = 'Secret'; type = 'Opaque'
    metadata   = @{ name = $KeysSecret; namespace = $Namespace }
    stringData = @{ 'keys.json' = $keysJson }
  } | ConvertTo-Json -Depth 5
  $secret | & kubectl @k create -f - | Out-Null
  if ($LASTEXITCODE -ne 0) { throw "Could not create Secret $KeysSecret" }
  Write-Host "Unseal keys stored in Secret $Namespace/$KeysSecret."

  Write-Host ''
  Write-Host '================ ROOT TOKEN - shown once, save it in your password manager ================' -ForegroundColor Yellow
  Write-Host $init.root_token
  Write-Host '=============================================================================================' -ForegroundColor Yellow
  Read-Host 'Press Enter after you saved the root token (the screen will be cleared)' | Out-Null
  Clear-Host
  $token = $init.root_token

  # Wait for the unsealer (up to 3 min), else unseal directly with the keys.
  Write-Host 'Waiting for the vault-unsealer to unseal Vault ...'
  for ($i = 0; $i -lt 36 -and (Get-VaultStatus).sealed; $i++) { Start-Sleep -Seconds 5 }
  if ((Get-VaultStatus).sealed) {
    Write-Host 'Unsealer did not finish yet - unsealing directly.'
    foreach ($key in ($init.unseal_keys_b64 | Select-Object -First 3)) {
      Invoke-VaultShell "vault operator unseal '$key' >/dev/null"
    }
  }
  $init = $null
} else {
  Write-Host 'Vault is already initialized - skipping init.'
  if ((Get-VaultStatus).sealed) { throw 'Vault is sealed. Check the vault-unsealer, then run this again.' }
  $sec   = Read-Host 'Paste a Vault token with admin rights (e.g. the root token)' -AsSecureString
  $token = [Runtime.InteropServices.Marshal]::PtrToStringBSTR([Runtime.InteropServices.Marshal]::SecureStringToBSTR($sec))
}

if ((Get-VaultStatus).sealed) { throw 'Vault is still sealed.' }
Write-Host 'Vault is unsealed. Configuring KV v2 + Kubernetes auth for the Argo CD Vault Plugin ...'

Invoke-VaultShell @"
set -e
export VAULT_TOKEN='$token'
vault secrets list -format=json | grep -q '"$KvMount/"' || vault secrets enable -path=$KvMount kv-v2
vault auth list -format=json | grep -q '"kubernetes/"' || vault auth enable kubernetes
vault write auth/kubernetes/config kubernetes_host=https://kubernetes.default.svc >/dev/null
printf 'path "$KvMount/data/*" { capabilities = ["read"] }\npath "$KvMount/metadata/*" { capabilities = ["read", "list"] }\n' | vault policy write argocd - >/dev/null
vault write auth/kubernetes/role/argocd bound_service_account_names=$AvpSA bound_service_account_namespaces=$Namespace policies=argocd ttl=1h >/dev/null
echo 'Done: kv-v2 at $KvMount/, auth/kubernetes, policy argocd, role argocd -> $Namespace/$AvpSA'
"@
$token = $null
