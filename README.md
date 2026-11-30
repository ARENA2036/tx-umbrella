# txcd platform: second Argo CD + Vault via Terraform

Installs an independent Argo CD and HashiCorp Vault for the **Keycloak B** users
(centralidp-txcd, realm CX-Central), in the same cluster as the main `argocd` / `vault`.
Both run in the existing namespace `argocd-txcd` (created in Rancher; Terraform does not own it).

| | Argo CD | Vault | Vault unsealer |
|---|---|---|---|
| URL | https://argocd-txcd.test.tractus-x.com | https://vault-txcd.test.tractus-x.com | – |
| Release | `argocd-txcd` | `vault-txcd` | `vault-txcd-unsealer` |
| Chart | `argo/argo-cd` 10.9.6 | `hashicorp/vault` 0.34.1 | local `charts/vault-unsealer` 0.3.0 |
| Values | `values/argocd-txcd.yaml` | `values/vault-txcd.yaml` | set in `main.tf` |

Vault values and the unsealer chart come from github.com/ReDriveS/vault; only namespace, URL,
issuer and injector differ (see the header of `values/vault-txcd.yaml`).
AppProjects for this instance: `projects/txcd-projects.yaml` (`kubectl apply -f`).

## Same-cluster rules (already in the values files, keep them)
- **Argo CD `crds.install: false`.** The CRDs belong to the main `argocd` release and are
  shared. Keep this chart version equal to the main release's version.
- **Argo CD `fullnameOverride: argocd-txcd`, `installationID`, `resourceTrackingMethod: annotation`.**
- **Vault `global.namespace` must equal `vault_namespace` (`argocd-txcd`).**
- **Vault `injector.enabled: false`** (the main Vault already runs an injector webhook).
- **One owner per namespace.** Every workload namespace must be managed by exactly one Argo CD.

## Run
```powershell
cd Catena-X/Testbed/vii-txcd/infra/argocd
& .\deploy.ps1            # asks for the Keycloak B argocd client secret; -PlanOnly to stop after plan
```
State is stored in the Secret `tfstate-default-txcd-platform` in namespace `default`.

## After the first Vault install (once)
A new Vault starts **sealed and uninitialised**. Run:
```powershell
& .\vault-bootstrap.ps1
```
It initialises Vault, puts the unseal keys in Secret `argocd-txcd/vault-unseal-keys` (read by the
unsealer, which re-unseals Vault after every restart), shows the **root token once** (save it in your
password manager) and configures the Argo CD Vault Plugin (AVP):
- KV v2 at `secret/`
- Kubernetes auth, role `argocd` for ServiceAccount `argocd-txcd-repo-server`
- policy `argocd`: read on `secret/*`

### Vault login with Keycloak B (OIDC)
```powershell
& .\vault-oidc.ps1      # asks for a Vault admin token and the Keycloak B "vault" client secret
```
Login page: method **OIDC** -> centralidp-txcd. Same groups as Argo CD: `argocd-admins` ->
policy `vault-admin` (all), `argocd-<team>` -> `team-<team>` (read/write `secret/<team>/*`).
Keycloak client `vault` needs redirect URI `https://vault-txcd.test.tractus-x.com/ui/vault/auth/oidc/oidc/callback`
(+ `http://localhost:8250/oidc/callback` for the CLI) and a `groups` mapper (full path off).

### Replace the root token
```powershell
& .\vault-bootstrap.ps1 -RotateRoot
```
Builds a new root token from the unseal keys in `vault-unseal-keys`, revokes all other root
tokens (the old one included) and shows the new one once. No old token needed.

## Argo CD Vault Plugin on/off
AVP is **off** by default (`enable_avp = false`): Terraform then adds
`values/argocd-txcd-avp-off.yaml`, which removes the sidecar, init containers, volumes and the
CMP ConfigMap from the repo-server, so the New App form behaves like a stock Argo CD.
The full AVP config stays in `values/argocd-txcd.yaml`. To turn it on:
```powershell
$env:TF_VAR_enable_avp = 'true'; & .\deploy.ps1     # or enable_avp = true in terraform.tfvars
```

## Using secrets in an app (AVP, when enabled)
The repo-server sidecar `avp-helm` reaches Vault in-cluster (`http://vault-txcd.argocd-txcd.svc.cluster.local:8200`).
1. Store a secret: `vault kv put secret/test-dev/db password=...` (UI or CLI with your token).
2. In the Helm chart, use a placeholder, e.g. `password: <path:secret/data/test-dev/db#password>`.
3. Create the Argo CD Application with plugin `argocd-vault-plugin-helm-args`
   (the chart dir must contain `Chart.yaml`). AVP replaces the placeholder while rendering.
Note: policy `argocd` lets every txcd app read all of `secret/*`. For per-team isolation, use
one path prefix per project and a role/policy per project.

## Remove
`terraform destroy` removes the three Helm releases (the Vault PVC stays; delete it by hand
if the data should go). The namespace is not deleted.
