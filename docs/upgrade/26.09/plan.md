# Upgrade plan: Tractus-X 25.09 -> 26.09

Baseline 25.09 (README badge). Releases 25.12, 26.03 and 26.06 lie between baseline and target and were read as well (check mode `full-path`). Runtime tested with Kubernetes 1.34.1, PostgreSQL >= 15.4.0.

## Components

| Component | Current | Target | Release | Status | Source |
|---|---|---|---|---|---|
| digital-twin-registry (digital-twin-bundle) | 0.9.0 | 0.13.0 | 26.09 | verified | https://eclipse-tractusx.github.io/blog-changelog/release-26-09/ |
| bpdm (umbrella) | 6.2.0 | 7.1.0 | 26.09 | verified | https://eclipse-tractusx.github.io/blog-changelog/release-26-09/ |
| tractusx-connector (dataspace-connector-bundle) | 0.11.1 | 0.13.0 | 26.09 | verified | https://eclipse-tractusx.github.io/blog-changelog/release-26-09/ |
| bdrs-server-memory (umbrella) | 0.5.7 | 0.6.0 | 26.06 | verified | https://eclipse-tractusx.github.io/blog-changelog/release-26-06 |
| sdfactory, alias selfdescription (umbrella) | 2.1.34 | 2.1.35 | 25.12 | verified | https://eclipse-tractusx.github.io/blog-changelog/release-25-12 |
| umbrella chart version | 3.14.0 | 3.15.0 | - | verified | internal:umbrella-version-bump |
| item-relationship-service (new, disabled) | - | 9.1.0 | 26.09 | verified | https://eclipse-tractusx.github.io/blog-changelog/release-26-09/ |
| puris (new, disabled) | - | 7.2.0 | 26.09 | verified | https://eclipse-tractusx.github.io/blog-changelog/release-26-09/ |
| industry-core-hub (new, disabled) | - | 0.5.0 | 26.03 | verified | https://eclipse-tractusx.github.io/blog-changelog/release-26-03 |
| Identity Hub (Holder Wallet / Issuer Service v0.4.1) | - | v0.4.1 | 26.09 | unresolved (chart name ambiguous) | https://eclipse-tractusx.github.io/blog-changelog/release-26-09/ |
| Testlab, SDK, KITs | - | - | - | no Helm chart, only listed | https://eclipse-tractusx.github.io/blog-changelog/release-26-09/ |

All targets confirmed with `helm show chart`. Third-party charts (postgresql, vault, observability, cert-manager, ...) are not part of the release and stay unchanged. Pinned third-party images (bpdm.postgres.image.tag) are not changed.

## Settings moves (28 proven `migrate` changes, all tractusx-connector 0.11.1 -> 0.13.0 renames)

Renames: `participant.id` -> `bpnl`, `iatp.id` -> `participant.id`, `iatp` -> `dcp`, `dcp.sts.dim` -> `div`.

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

digital-twin-registry, bdrs-server-memory and sdfactory: no settings moves needed.

## Open items (18, in plan.json)

- U001 (blocker): BPDM 7.x data prerequisites (headquarter relations, unique site names, script variants); backup the database.
- U002-U008 (high): 80 BPDM settings removed upstream without a proven successor, in values.yaml, values-edcs-dev-ap6/prod/staging, values-prod, values-staging, values-tls. Must be mapped to the bpdm 7.x layout by a person.
- U009 (high): Connector 0.13.0 needs new settings (`participant.bpnl`, `participant.contextId`, `dcp.sts.oauth.*`); catalog settings removed.
- U010 (medium): policy-profile compatibility of IRS/PURIS with connector 0.13.0.
- U011 (medium): DTR Bitnami to Cloudpirates migration pending.
- U012 (medium): Identity Hub chart not added (ambiguous chart name).
- U013 (info): BDRS chart name in the release notes vs chart in use.
- U014, U015: Industry Core Hub / PURIS known issues (added disabled).
- U016 (high): skipped releases 25.12, 26.03, 26.06 read; their known issues apply.
- U017 (medium): Kubernetes 1.34.1, PostgreSQL >= 15.4.0.
- U018 (info): products without Helm chart only listed.
