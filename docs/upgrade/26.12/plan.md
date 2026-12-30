# Upgrade plan: Tractus-X 25.09 -> 26.12

Skipped releases read: 25.12, 26.03, 26.06, 26.09. Runtime: Kubernetes 1.35.9, PostgreSQL >= 15.4.0.

| Component | Current | Target | Release | Status | Source |
|---|---|---|---|---|---|
| bpdm | 6.2.0 | 7.2.0 | 26.12 | verified | https://eclipse-tractusx.github.io/blog-changelog/release-26-12/ |
| digital-twin-registry | 0.9.0 | 0.13.0 | 26.09 | verified | https://eclipse-tractusx.github.io/blog-changelog/release-26-09 |
| tractusx-connector | 0.11.1 | 0.13.0 | 26.09 | verified | https://eclipse-tractusx.github.io/blog-changelog/release-26-09 |
| sdfactory (selfdescription) | 2.1.34 | 2.1.35 | 25.12 | verified | https://eclipse-tractusx.github.io/blog-changelog/release-25-12 |
| bdrs-server-memory | 0.5.7 | 0.6.0 | 26.06 | unresolved (chart named `bdrs` in notes) | https://eclipse-tractusx.github.io/blog-changelog/release-26-06 |
| umbrella chart version | 3.14.0 | 3.15.0 | - | verified | internal:umbrella-version-bump |
| puris (new, disabled) | - | 7.3.0 | 26.12 | verified | release-26-12 |
| item-relationship-service (new, disabled) | - | 9.1.0 | 26.09 | verified | release-26-09 |
| industry-core-hub (new, disabled) | - | v0.5.0 | 26.03 | verified | release-26-03 |
| tractusx-identityhub (new, disabled) | - | v0.5.0 | 26.12 | verified | release-26-12 |
| tractusx-issuerservice (new, disabled) | - | v0.5.0 | 26.12 | verified | release-26-12 |

Not charts (listed only): Tractus-X SDK v0.8.5, Testlab v1-alpha24, KITs. Unchanged third-party images are not modified.

## Settings moves (28 migrate changes)
| File | Moves |
|---|---|
| charts/dataspace-connector-bundle/values.yaml | 1 |
| charts/umbrella/values.yaml | 3 |
| charts/umbrella/values-tls.yaml | 3 |
| charts/umbrella/values-prod.yaml | 3 |
| charts/umbrella/values-staging.yaml | 3 |
| charts/umbrella/values-edcs-prod.yaml | 3 |
| charts/umbrella/values-edcs-staging.yaml | 3 |
| charts/umbrella/values-edcs-dev-ap6.yaml | 7 |
| charts/values-test-data-exchange.yaml | 2 |

All concern tractusx-connector 0.13.0 (participant.id -> bpnl, iatp.id -> participant.id, iatp -> dcp, dcp.sts.dim -> div).

## Open items
- U001 (medium) BDRS chart name `bdrs` vs `bdrs-server-memory`; bump not applied.
- U002 (high) bpdm: all countries must exist in the catalogue before migrating.
- U003 (medium) Issuer Service Vault KV path bug #323 (component disabled).
- U004 (medium) Bitnami images -> bitnamilegacy; PostgreSQL >= 15.4.0.
- U005 (info) No Identity Wallet in the release.
- U006 (info) SDK / Testlab have no Helm chart.
- U007-U009 (high) 80 bpdm overrides removed upstream without successor (postgres.*, datasource.host, auth-server-url/issuer-uri, centralidp.enabled) across umbrella values files; manual mapping needed.
