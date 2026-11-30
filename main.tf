# main.tf - second, independent Argo CD + Vault ("txcd") in the same cluster as the main ones.
# Terraform only installs the Helm releases; all configuration lives in the values files.

# ---------- Argo CD ----------

# Only when Terraform should own the namespace. If it already exists (e.g. created in
# Rancher), leave create_argocd_namespace = false: Terraform then installs into it and
# `terraform destroy` will not delete it.
resource "kubernetes_namespace_v1" "argocd" {
  count = var.create_argocd_namespace ? 1 : 0

  metadata {
    name = var.argocd_namespace
    labels = {
      "app.kubernetes.io/part-of" = "txcd-platform"
    }
  }
}

resource "helm_release" "argocd" {
  name       = var.argocd_release_name
  namespace  = var.argocd_namespace
  repository = "https://argoproj.github.io/argo-helm"
  chart      = "argo-cd"
  version    = var.argocd_chart_version

  # enable_avp = false adds the AVP-off override on top (drops sidecar, init containers,
  # volumes and the CMP ConfigMap); the AVP config itself stays in the main values file.
  values = concat(
    [file("${path.module}/${var.argocd_values_file}")],
    var.enable_avp ? [] : [file("${path.module}/values/argocd-txcd-avp-off.yaml")],
  )

  # Kept empty in the values file; injected here so it never lands in Git.
  set_sensitive = [{
    name  = "configs.secret.extra.oidc\\.keycloak\\.clientSecret"
    value = var.argocd_oidc_client_secret
  }]

  wait    = true
  timeout = var.helm_timeout

  depends_on = [kubernetes_namespace_v1.argocd]
}

# ---------- Vault (off unless deploy_vault = true) ----------
# Installed into the existing argocd-txcd namespace (no namespace of its own).

resource "helm_release" "vault" {
  count = var.deploy_vault ? 1 : 0

  name       = var.vault_release_name
  namespace  = var.vault_namespace
  repository = "https://helm.releases.hashicorp.com"
  chart      = "vault"
  version    = var.vault_chart_version

  values = [file("${path.module}/${var.vault_values_file}")]

  # A fresh Vault starts sealed, so its pod never becomes Ready until `vault operator init`
  # and unseal (see README). Waiting for readiness would time out on the first apply.
  wait    = false
  timeout = var.helm_timeout

  depends_on = [helm_release.argocd]
}

# Auto-unseal watcher (chart copied from github.com/ReDriveS/vault, vault-unsealer/).
# It reads Secret `vault-unseal-keys` (key keys.json = {"keys": [...]}), which vault-bootstrap.ps1
# creates right after `vault operator init`. Until then its unseal Job pod waits for that Secret.
resource "helm_release" "vault_unsealer" {
  count = var.deploy_vault && var.deploy_vault_unsealer ? 1 : 0

  name      = "${var.vault_release_name}-unsealer"
  namespace = var.vault_namespace
  chart     = "${path.module}/charts/vault-unsealer"

  set = [
    { name = "vault.namespace", value = var.vault_namespace },
    { name = "vault.service", value = var.vault_release_name },
    { name = "unsealer.keysSecretName", value = var.vault_unseal_keys_secret },
  ]

  wait    = true
  timeout = var.helm_timeout

  depends_on = [helm_release.vault]
}
