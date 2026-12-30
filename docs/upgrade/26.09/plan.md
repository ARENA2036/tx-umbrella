# Upgrade plan: baseline 25.09 → 26.09

Skipped releases read: 25.12, 26.03, 26.06. Runtime: Kubernetes 1.34.1, PostgreSQL ≥ 15.4.0.

| Component | Current | Target | Release | Status | Source |
|---|---|---|---|---|---|
| bpdm (umbrella) | 6.2.0 | 7.1.0 | 26.09 | verified | https://eclipse-tractusx.github.io/blog-changelog/release-26-09/ |
| digital-twin-registry (digital-twin-bundle) | 0.9.0 | 0.13.0 | 26.09 | verified | release-26-09 |
| tractusx-connector (dataspace-connector-bundle) | 0.11.1 | 0.13.0 | 26.09 | verified | release-26-09 |
| bdrs-server-memory (umbrella) | 0.5.7 | 0.6.0 | 26.06 | verified | release-26-06 |
| sdfactory, alias selfdescription (umbrella) | 2.1.34 | 2.1.35 | 25.12 | verified | release-25-12 |
| umbrella chart version | 3.14.0 | 3.15.0 | – | verified | internal:umbrella-version-bump |
| item-relationship-service (new, disabled) | – | 9.1.0 | 26.09 | verified | release-26-09 |
| puris (new, disabled) | – | 7.2.0 | 26.09 | verified | release-26-09 |
| industry-core-hub (new, disabled) | – | v0.5.0 | 26.03 | verified | release-26-03 |
| Identity Hub (Holder Wallet / Issuer Service v0.4.1) | – | – | 26.09 | unresolved | chart names ambiguous (U001) |

Not added: Tractus-X Testlab, SDK, Geometry KIT (no Helm chart). No pinned Tractus-X image tags need changes (the bpdm Postgres tag 15-debian-11 is third-party).

## Settings moves (28 `migrate` changes)
| File | Moves |
|---|---|
| charts/dataspace-connector-bundle/values.yaml | 1 |
| charts/umbrella/values.yaml | 3 |
| charts/umbrella/values-tls.yaml | 3 |
| charts/umbrella/values-prod.yaml | 3 |
| charts/umbrella/values-staging.yaml | 3 |
| charts/umbrella/values-edcs-dev-ap6.yaml | 7 |
| charts/umbrella/values-edcs-prod.yaml | 3 |
| charts/umbrella/values-edcs-staging.yaml | 3 |
| charts/values-test-data-exchange.yaml | 2 |

Connector renames: `participant.id` → `bpnl`, `iatp.id` → `participant.id`, `iatp` → `dcp`, `dcp.sts.dim` → `div`.

## Open items
- U001 (medium): Identity Hub chart names not stated; several matching charts, not added.
- U002 (info): BDRS chart name ambiguous (bdrs-server vs bdrs-server-memory).
- U003 (blocker): BPDM 7.x data prerequisites (headquarters, unique site names, script variants).
- U004 (medium): DTR 0.13.0 still uses Bitnami subcharts.
- U005 (medium): Connector 0.11.1 → 0.13.0 migration guides.
- U006–U009 (high/medium): 80 bpdm overrides removed upstream without successor, grouped per file (values.yaml; values-prod/staging; values-edcs-*; values-tls).
