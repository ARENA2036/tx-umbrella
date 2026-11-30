# vault-oidc.ps1 - Vault UI/CLI login with Keycloak B (centralidp-txcd, realm CX-Central),
# same idea as the txcd Argo CD login: Keycloak groups decide what a user may do.
#
#   Keycloak group              Vault policy        Access
#   argocd-admins               vault-admin         everything
#   argocd-test-dev             team-test-dev       read/write secret/test-dev/*
#   argocd-gen-ai               team-gen-ai         read/write secret/gen-ai/*
#   argocd-agentic-dataspace    team-agentic-dataspace  read/write secret/agentic-dataspace/*
#   (anyone else who can log in gets only Vault's "default" policy = nothing)
#
# Configures in Vault: auth method oidc/ (shown on the login page), role "default", the four
# policies, and external identity groups mapped to the Keycloak "groups" claim.
# Asks (hidden) for a Vault admin token and the client secret of the Keycloak B Vault client;
# both go to the Vault pod via stdin only - nothing is printed or saved. Safe to re-run.
#
# Keycloak B client (CX-Central > Clients > <ClientId>) must have:
#   - Client authentication ON (confidential), Standard flow ON
#   - Valid redirect URIs:
#       https://vault-txcd.test.tractus-x.com/ui/vault/auth/oidc/oidc/callback
#       http://localhost:8250/oidc/callback            (only for `vault login -method=oidc`)
#   - Mapper "groups": Group Membership, claim name groups, Full group path OFF,
#     add to ID token ON  (same as the argocd client)
#
# Usage (from this folder):  & .\vault-oidc.ps1            (-ClientId if it is not "vault")

param(
  [string]$ClientId   = 'vault',
  [string]$Issuer     = 'https://centralidp-txcd.test.tractus-x.com/auth/realms/CX-Central',
  [string]$VaultUrl   = 'https://vault-txcd.test.tractus-x.com',
  [string]$AdminGroup = 'argocd-admins',
  [string[]]$Teams    = @('test-dev', 'gen-ai', 'agentic-dataspace'),   # Keycloak group = argocd-<team>
  [string]$KvMount    = 'secret',
  [string]$Namespace  = 'argocd-txcd',
  [string]$Pod        = 'vault-txcd-0',
  [string]$KubeConfig = '',
  [string]$Context    = 'alpha'
)
# 'Continue': see vault-bootstrap.ps1 (PS 5.1 + native stderr). Failures are checked explicitly.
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
$k = @('--kubeconfig', $KubeConfig, '--context', $Context, '-n', $Namespace)

function Read-Secret([string]$Prompt) {
  $s = Read-Host $Prompt -AsSecureString
  [Runtime.InteropServices.Marshal]::PtrToStringBSTR([Runtime.InteropServices.Marshal]::SecureStringToBSTR($s))
}

$token = Read-Secret 'Paste a Vault admin token (e.g. the root token)'
$csec  = Read-Secret "Paste the client secret of Keycloak B client '$ClientId'"
if (-not $token -or -not $csec) { throw 'Token and client secret are both required.' }

$teamList = ($Teams -join ' ')

$script = @'
set -e
export VAULT_TOKEN='__TOKEN__'

# --- auth method, visible as "OIDC" on the login page
vault auth list -format=json | grep -q '"oidc/"' || vault auth enable oidc
vault auth tune -listing-visibility=unauth -description="Keycloak B (centralidp-txcd)" oidc/ >/dev/null

vault write auth/oidc/config \
  oidc_discovery_url='__ISSUER__' \
  oidc_client_id='__CLIENT_ID__' \
  oidc_client_secret='__CLIENT_SECRET__' \
  default_role=default >/dev/null

vault write auth/oidc/role/default \
  role_type=oidc \
  user_claim=preferred_username \
  groups_claim=groups \
  oidc_scopes=openid,profile,email \
  allowed_redirect_uris='__VAULT_URL__/ui/vault/auth/oidc/oidc/callback' \
  allowed_redirect_uris='http://localhost:8250/oidc/callback' \
  token_policies=default \
  token_ttl=8h token_max_ttl=24h >/dev/null

# --- policies
printf 'path "*" { capabilities = ["create", "read", "update", "patch", "delete", "list", "sudo"] }\n' \
  | vault policy write vault-admin - >/dev/null

for t in __TEAMS__; do
  printf '%s\n' \
    "path \"__KV__/data/$t/*\"     { capabilities = [\"create\", \"read\", \"update\", \"patch\", \"delete\", \"list\"] }" \
    "path \"__KV__/metadata/$t/*\" { capabilities = [\"read\", \"list\", \"delete\"] }" \
    "path \"__KV__/metadata/$t\"   { capabilities = [\"read\", \"list\"] }" \
    "path \"__KV__/metadata/\"     { capabilities = [\"list\"] }" \
    "path \"sys/internal/ui/mounts/__KV__\" { capabilities = [\"read\"] }" \
    | vault policy write "team-$t" - >/dev/null
done

# --- Keycloak groups -> Vault external groups (alias name = value in the "groups" claim)
acc=$(vault auth list -format=json | sed -n '/"oidc\/"/,/"accessor"/ s/.*"accessor": *"\([^"]*\)".*/\1/p' | head -n 1)
[ -n "$acc" ] || { echo "oidc mount accessor not found" >&2; exit 1; }

map_group() {  # $1 = Keycloak group, $2 = policy
  vault write identity/group/name/"$1" type=external policies="$2" >/dev/null
  gid=$(vault read -field=id identity/group/name/"$1")
  if ! vault write -format=json identity/lookup/group alias_name="$1" alias_mount_accessor="$acc" 2>/dev/null | grep -q '"id"'; then
    vault write identity/group-alias name="$1" mount_accessor="$acc" canonical_id="$gid" >/dev/null
  fi
  echo "  $1 -> $2"
}

echo "Group mapping:"
map_group '__ADMIN_GROUP__' vault-admin
for t in __TEAMS__; do map_group "argocd-$t" "team-$t"; done

echo "Done: OIDC login at __VAULT_URL__ (method OIDC, role default) -> __ISSUER__"
'@

$script = $script.Replace('__TOKEN__', $token).Replace('__CLIENT_SECRET__', $csec).
  Replace('__CLIENT_ID__', $ClientId).Replace('__ISSUER__', $Issuer).Replace('__VAULT_URL__', $VaultUrl).
  Replace('__ADMIN_GROUP__', $AdminGroup).Replace('__TEAMS__', $teamList).Replace('__KV__', $KvMount).
  Replace("`r`n", "`n") + "`nexit 0`n"
$token = $null; $csec = $null

$script | & kubectl @k exec -i $Pod -c vault -- sh
$rc = $LASTEXITCODE
$script = $null
if ($rc -ne 0) { throw "Vault OIDC setup failed inside $Pod ($rc)" }
