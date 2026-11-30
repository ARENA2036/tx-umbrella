# versions.tf - Terraform, providers and state backend for the "txcd" Argo CD + Vault pair.

terraform {
  required_version = ">= 1.5"

  required_providers {
    helm = {
      source  = "hashicorp/helm"
      version = "~> 3.0"
    }
    kubernetes = {
      source  = "hashicorp/kubernetes"
      version = "~> 3.2"
    }
  }

  # State lives in a Secret "tfstate-default-txcd-platform" in the cluster (with a Lease lock).
  # Backend blocks cannot use variables: pass kubeconfig/context/namespace with
  #   terraform init -backend-config=backend.hcl      (see backend.hcl.example)
  backend "kubernetes" {
    secret_suffix = "txcd-platform"
  }
}
