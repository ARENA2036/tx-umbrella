# ADS connectors in namespace `agentic-dataspace`

ArgoCD source for the two Agentic Dataspace (ADS) Tractus-X EDC connectors on the `alpha` cluster.

| Path | Content |
|------|---------|
| `chart/tractusx-connector/` | tractusx-connector 0.13.0 with `hack/patches/tractusx-connector-0.13.0-secret-refs.patch` applied (`tokenSecretRef`, `authKeySecretRef`, `enableServiceLinks: false`). Byte-identical to the chart the ADS connectors run in `test-dev`. Vendored because ArgoCD cannot run `hack/helm-dependencies.bash`. |
| `values/` | Helm values. Order is defined by the `valueFiles` of each Application. |
| `applications/` | ArgoCD Applications `ads-1-edc`, `ads-2-edc` (namespace `argocd-txcd`, AppProject `agentic-dataspace`, manual sync). |
| `manifests/` | NetworkPolicies in `txcd-portal` (IdentityHub, BDRS). Applied with kubectl, outside the AppProject. |
| `policies/` | Vault ACL policies of the connector tokens on vault-txcd (entered through the Vault GUI). |
| `onboarding/` | ArgoCD Application `ads-onboarding` (automated sync): ConfigMap `ads-deg-approvals` (approved BPNs), CronJob `ads-deg-issuance` (DataExchangeGovernanceCredential for approved BPNs), CronJob `ads-vault-check` (hourly Vault token/policy guard). |

| Connector | BPN | Vault folder (KV v2 mount `agentic-dataspace`) | Token Secret |
|-----------|-----|-----------------------------------------------|--------------|
| ads-1-edc | BPNL000000000NPH | `ads-1-edc/runtime/` | `ads-1-edc-vault-token` |
| ads-2-edc | BPNL000000000OOS | `ads-2-edc/runtime/` | `ads-2-edc-vault-token` |

The step-by-step migration procedure (Vault GUI, Secrets, validation, sync, E2E) is kept with the operator
scripts in the `community-days-edc` workspace: `AGENTIC_DATASPACE_MIGRATION.md`.

Re-check that the vendored chart still matches the patch after changing either one:

```bash
helm template ads-1-edc chart/tractusx-connector -n agentic-dataspace \
  -f values/common.yaml -f values/token-signing.yaml -f values/database-1.yaml \
  -f values/auth-1.yaml -f values/vault-1.yaml -f values/ads-1.yaml
```
