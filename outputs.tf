# outputs.tf

output "argocd_url" {
  value = "https://argocd-txcd.test.tractus-x.com"
}

output "argocd_release" {
  value = {
    namespace = helm_release.argocd.namespace
    version   = helm_release.argocd.version
    status    = helm_release.argocd.status
  }
}

output "vault_release" {
  value = var.deploy_vault ? {
    url       = "https://vault-txcd.test.tractus-x.com"
    namespace = helm_release.vault[0].namespace
    version   = helm_release.vault[0].version
    status    = helm_release.vault[0].status
  } : null
}

output "vault_unsealer_release" {
  value = length(helm_release.vault_unsealer) > 0 ? helm_release.vault_unsealer[0].status : null
}
