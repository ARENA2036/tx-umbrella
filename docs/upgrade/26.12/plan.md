# Upgrade plan: Tractus-X 26.12 (baseline 25.09)

Releases read: 26.12 (target) and 25.12, 26.03, 26.06, 26.09 (between baseline and target). Check mode: full-path.
Newest version per chart wins; the release each version comes from is shown below.

## Components
| Component | Current | Target | Release | Status | Source |
|---|---|---|---|---|---|
| bpdm (umbrella) | 6.2.0 | 7.2.0 | 26.12 | verified | https://eclipse-tractusx.github.io/blog-changelog/release-26-12/ |
| digital-twin-registry (digital-twin-bundle) | 0.9.0 | 0.13.0 | 26.09 | verified | https://eclipse-tractusx.github.io/blog-changelog/release-26-09/ |
| tractusx-connector (dataspace-connector-bundle) | 0.11.1 | 0.13.0 | 26.09 | verified | https://eclipse-tractusx.github.io/blog-changelog/release-26-09/ |
| sdfactory / selfdescription (umbrella) | 2.1.34 | 2.1.35 | 25.12 | verified | https://eclipse-tractusx.github.io/blog-changelog/release-25-12/ |
| bdrs-server-memory (umbrella) | 0.5.7 | 0.6.0 | 26.06 | **unresolved** (release says `bdrs`; variant mapping unconfirmed) | https://eclipse-tractusx.github.io/blog-changelog/release-26-06/ |
| umbrella chart version | 3.14.0 | 3.15.0 | - | verified | internal:umbrella-version-bump |
| puris (new, disabled) | - | 7.3.0 | 26.12 | verified | https://eclipse-tractusx.github.io/blog-changelog/release-26-12/ |
| item-relationship-service (new, disabled) | - | 9.1.0 | 26.09 | verified | https://eclipse-tractusx.github.io/blog-changelog/release-26-09/ |
| industry-core-hub (new, disabled) | - | v0.5.0 | 26.06 | verified | https://eclipse-tractusx.github.io/blog-changelog/release-26-06/ |
| tractusx-identityhub (new, disabled) | - | v0.5.0 | 26.12 | verified | https://eclipse-tractusx.github.io/blog-changelog/release-26-12/ |
| tractusx-issuerservice (new, disabled) | - | v0.5.0 | 26.12 | verified | https://eclipse-tractusx.github.io/blog-changelog/release-26-12/ |

All targets confirmed with `helm show chart`. Only listed (no Helm chart): Tractus-X SDK v0.8.5, Tractus-X Testlab v1-alpha24, KITs.
No Tractus-X image pins to update (the only pinned tag, bpdm postgres `15-debian-11`, is third-party and unchanged).

## Settings moves (28 `migrate` changes)
| File | Moves |
|---|---|
| charts/dataspace-connector-bundle/values.yaml | 1 |
| charts/umbrella/values-edcs-dev-ap6.yaml | 7 |
| charts/umbrella/values-edcs-prod.yaml | 3 |
| charts/umbrella/values-edcs-staging.yaml | 3 |
| charts/umbrella/values-prod.yaml | 3 |
| charts/umbrella/values-staging.yaml | 3 |
| charts/umbrella/values-tls.yaml | 3 |
| charts/umbrella/values.yaml | 3 |
| charts/values-test-data-exchange.yaml | 2 |

Connector moves: `participant.id` -> `participant.bpnl`, `iatp.id` -> `participant.id`, `iatp` -> `dcp`, `dcp.sts.dim` -> `dcp.sts.div`.
Plus 5 `add` entries in charts/umbrella/values.yaml (`<new component>.enabled: false`).

## Open items (19)
- **Blockers:** U001 bpdm country catalogue must match before upgrade (data migration); U002 bpdm alternative headquarter remediation / unique site names (26.09).
- **High:** U003-U009 bpdm 7.x removed settings still set in values.yaml and the overlays dev-ap6, edcs-prod, edcs-staging, prod, staging; U011 connector 0.13.0 needs `participant.bpnl`, `participant.contextId`, `dcp.sts.oauth.*`.
- **Medium:** U010 values-tls.yaml bpdm URLs; U012 bdrs variant mapping; U014 runtime (Kubernetes 1.35.9, PostgreSQL >= 15.4.0); U016 issuer service Vault path bug #323.
- **Info:** U013 skipped releases, U015 IRS/Saturn incompatibility, U017 DTR Bitnami->Cloudpirates, U018 PURIS / ICH notes, U019 products without chart and third-party image.
