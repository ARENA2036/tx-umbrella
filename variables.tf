# variables.tf

variable "kubeconfig_path" {
  description = "Kubeconfig used by the kubernetes and helm providers. Set your own path in terraform.tfvars (git-ignored)."
  type        = string
  default     = "~/.kube/config"
}

variable "kube_context" {
  description = "Context inside the kubeconfig."
  type        = string
  default     = "alpha"
}

# ---------- Argo CD ----------

variable "argocd_namespace" {
  type    = string
  default = "argocd-txcd"
}

variable "create_argocd_namespace" {
  description = "true: Terraform creates (and on destroy deletes) the Argo CD namespace. false: it must already exist."
  type        = bool
  default     = false # argocd-txcd was created in Rancher
}

variable "argocd_release_name" {
  type    = string
  default = "argocd-txcd"
}

variable "argocd_chart_version" {
  description = "argo/argo-cd chart version. Keep it equal to the main instance, which owns the shared CRDs."
  type        = string
  default     = "10.9.6"
}

variable "argocd_values_file" {
  description = "Helm values file for Argo CD (path relative to this folder)."
  type        = string
  default     = "values/argocd-txcd.yaml"
}

variable "enable_avp" {
  description = "Argo CD Vault Plugin in the repo-server. false = plugin off (values/argocd-txcd-avp-off.yaml is applied), default Argo CD app detection."
  type        = bool
  default     = false
}

variable "argocd_oidc_client_secret" {
  description = "Client secret of the `argocd` client in Keycloak B (centralidp-txcd, realm CX-Central). Set via TF_VAR_argocd_oidc_client_secret; never put it in a file."
  type        = string
  sensitive   = true

  validation {
    condition     = length(var.argocd_oidc_client_secret) > 0
    error_message = "argocd_oidc_client_secret must not be empty (an empty value would break SSO)."
  }
}

# ---------- Vault ----------

variable "deploy_vault" {
  description = "Install the txcd Vault Helm release (into vault_namespace, which must exist)."
  type        = bool
  default     = true
}

variable "vault_namespace" {
  description = "Existing namespace for Vault. Must match global.namespace in the Vault values file."
  type        = string
  default     = "argocd-txcd"
}

variable "vault_release_name" {
  type    = string
  default = "vault-txcd"
}

variable "deploy_vault_unsealer" {
  description = "Install the auto-unseal watcher. Until vault-bootstrap.ps1 creates the unseal-keys Secret, its unseal Job pod just waits for the Secret."
  type        = bool
  default     = true
}

variable "vault_unseal_keys_secret" {
  description = "Secret (in vault_namespace) with key keys.json = {\"keys\": [...]} read by the unsealer."
  type        = string
  default     = "vault-unseal-keys"
}

variable "vault_chart_version" {
  description = "hashicorp/vault chart version (same as the running main `vault` release)."
  type        = string
  default     = "0.34.1"
}

variable "vault_values_file" {
  description = "Helm values file for Vault (path relative to this folder)."
  type        = string
  default     = "values/vault-txcd.yaml"
}

variable "helm_timeout" {
  description = "Seconds Helm waits for each release to become ready."
  type        = number
  default     = 600
}
