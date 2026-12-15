# Upgrade plan: Tractus-X 26.09 (baseline 25.09)

Releases read: 26.09 (target) plus skipped 25.12, 26.03, 26.06. Runtime: Kubernetes 1.34.1, PostgreSQL >= 15.4.0.

## Components
| Component | Current | Target | Release | Status | Source |
|---|---|---|---|---|---|
| digital-twin-registry (digital-twin-bundle) | 0.9.0 | 0.13.0 | 26.09 | verified | https://eclipse-tractusx.github.io/blog-changelog/release-26-09/ |
| tractusx-connector (dataspace-connector-bundle) | 0.11.1 | 0.13.0 | 26.09 | verified | https://eclipse-tractusx.github.io/blog-changelog/release-26-09/ |
| bpdm (umbrella) | 6.2.0 | 7.1.0 | 26.09 | verified | https://eclipse-tractusx.github.io/blog-changelog/release-26-09/ |
| bdrs-server-memory (umbrella) | 0.5.7 | 0.6.0 | 26.06 | verified | https://eclipse-tractusx.github.io/blog-changelog/release-26-06 |
| sdfactory, alias selfdescription (umbrella) | 2.1.34 | 2.1.35 | 25.12 | verified | https://eclipse-tractusx.github.io/blog-changelog/release-25-12 |
| umbrella chart version | 3.14.0 | 3.15.0 | 26.09 | verified | internal:umbrella-version-bump |
| puris (new, disabled) | - | 7.2.0 | 26.09 | verified | https://eclipse-tractusx.github.io/blog-changelog/release-26-09/ |
| item-relationship-service (new, disabled) | - | 9.1.0 | 26.09 | verified | https://eclipse-tractusx.github.io/blog-changelog/release-26-09/ |
| tractusx-identityhub (new, disabled) | - | v0.4.1 | 26.09 | verified | https://eclipse-tractusx.github.io/blog-changelog/release-26-09/ |
| tractusx-issuerservice (new, disabled) | - | v0.4.1 | 26.09 | verified | https://eclipse-tractusx.github.io/blog-changelog/release-26-09/ |
| industry-core-hub (26.03: 0.5.0) | - | 0.5.0 | 26.03 | unresolved: not in Helm repo (newest 0.4.3) | https://eclipse-tractusx.github.io/blog-changelog/release-26-03 |

No chart: Tractus-X Testlab, Tractus-X SDK (listed only). Pinned Tractus-X image tags: none found.

## Settings moves (28 `migrate` changes, all tractusx-connector 0.11.1 -> 0.13.0)
| File | Moves |
|---|---|
| charts/dataspace-connector-bundle/values.yaml | 1 |
| charts/umbrella/values.yaml | 3 |
| charts/umbrella/values-edcs-dev-ap6.yaml | 7 |
| charts/umbrella/values-edcs-prod.yaml | 3 |
| charts/umbrella/values-edcs-staging.yaml | 3 |
| charts/umbrella/values-prod.yaml | 3 |
| charts/umbrella/values-staging.yaml | 3 |
| charts/umbrella/values-tls.yaml | 3 |
| charts/values-test-data-exchange.yaml | 2 |

Renames: participant.id -> participant.bpnl, iatp.id -> participant.id, iatp -> dcp, dcp.sts.dim -> dcp.sts.div.

## Open items (92: 1 blocker, 82 high, 4 medium, 5 info)
- **Blocker:** bpdm 7.x data migrations (alternative headquarter remediation, unique site names, script variants) before upgrading.
- **High:** bpdm 7.1.0 moved to cloudpirates postgres/keycloak subcharts; 80 per-file settings (bpdm.postgres.*, bpdm.centralidp.enabled, datasource host / auth-server-url of gate, pool, orchestrator, cleaning-service-dummy) in values-edcs-dev-ap6, values-edcs-prod, values-edcs-staging, values-prod, values-staging are removed upstream without a proven replacement.
- **High:** tractusx-connector 0.13.0 new settings participant.bpnl, participant.contextId, dcp.sts.oauth.* need environment values.
- **Medium:** DTR Bitnami -> Cloudpirates migration pending; industry-core-hub 0.5.0 not published; runtime requirements (Kubernetes 1.34.1, PostgreSQL >= 15.4.0); no Identity Wallet in the release.
- **Info:** products without chart; skipped releases read; BDRS chart name; new disabled components; third-party pinned postgres tags.
