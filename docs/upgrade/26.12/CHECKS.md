# Checks and open items — Tractus-X 26.12 upgrade

⚠️ **Status: `COMPLETE_WITH_BLOCKERS`** — Everything was upgraded and checked, but some items need a person before you deploy.

- All planned changes applied (C001-C016, M001-M028); no unplanned changes; validation passed (helm lint, template, kubeconform) with no failures; patch present and reversible.
- High open items remain: bpdm 7.2.0 removed settings without successor (U007-U009, U011-U017), tractusx-connector 0.13.0 placeholder settings (U010), bpdm country catalogue data check (U002).
- Security report: 1 high finding (S008, plain-text credentials in values-prod.yaml, pre-existing).
- 12 blocker/high unresolved item(s)
- 1 critical/high security finding(s)

**Nothing was deployed.** The changes were linted, rendered and schema-validated only.

Tractus-X tested release 26.12 on Kubernetes 1.35.9 with PostgreSQL ≥ 15.4.0.

Releases between your baseline and the target, read for their versions: 25.12, 26.03, 26.06, 26.09.

## Summary from the Release Planner

## Summary: Tractus-X 25.09 → 26.12

The umbrella chart (3.14.0 → 3.15.0) was upgraded across the releases 25.12, 26.03, 26.06, 26.09 and 26.12: bpdm 6.2.0 → 7.2.0, digital-twin-registry 0.9.0 → 0.13.0, tractusx-connector 0.11.1 → 0.13.0 and sdfactory 2.1.35. Five new components (puris, item-relationship-service, industry-core-hub, tractusx-identityhub, tractusx-issuerservice) were added **disabled**. 28 settings moves (tractusx-connector 0.13.0 renames) were applied across 9 values files in 12 changed files. All planned changes were applied with no unplanned edits. Helm lint, template and kubeconform pass for every values file and overlay (nothing deployed). Status: **COMPLETE_WITH_BLOCKERS**.

### Do before deploying
1. bpdm 7.2.0 removed settings with no successor (`postgres.*`, `datasource.host`, `auth-server-url`/`issuer-uri`, `centralidp.enabled`) in `values.yaml`, `values-tls.yaml`, `values-prod.yaml`, `values-staging.yaml` and the three `values-edcs-*.yaml` files (U007–U009, U011–U017). Map them by hand and check the rendered bpdm manifests, especially the DB credential source.
2. Set the new tractusx-connector 0.13.0 placeholders in every values file: `participant.bpnl`, `participant.contextId` ("UUID CHANGEME"), `dcp.sts.oauth.*` (U010, S004).
3. Verify that every stored country exists in the bpdm country catalogue, or the bpdm migration fails (U002, data task).
4. Move the plain-text credentials and "changeme" placeholders in `values-prod.yaml` to secret references and rotate any real ones (S008, pre-existing).
5. Use `values-tls.yaml` or https for the STS/OAuth URLs in any shared environment (S001), and confirm the wallet-stub DIDs are intended for prod (S006).
6. Run PostgreSQL ≥ 15.4.0 (the repo pins 15.2.1) and Kubernetes 1.35.x. Bitnami images no longer get security updates (U004, S002).

### Can wait
- The BDRS bump (`bdrs-server-memory` 0.5.7 → 0.6.0) is unresolved: the release notes call it `bdrs`, the Helm repository `bdrs-server-memory` (U001).
- Before enabling tractusx-issuerservice, check the Vault KV path bug #323 (U003, U018). The new components are disabled.
- The Tractus-X SDK and Testlab have no Helm chart; there is no Identity Wallet in this release (U005, U006).

Not changed: environment settings (hosts, ingress, TLS, IDs, secrets, enabled flags) and third-party images such as PostgreSQL, because migrations move settings and never reset them to upstream defaults.

## What needs a person

### Before you deploy

1. **BPDM 7.x requires countries in catalogue before migration** — *high, U002*  
   Every stored country must exist in the country catalogue before upgrading or the migration fails; Gate changelog invalidEntries/errors deprecated (always 0/empty). Data migrations are out of scope.  
   ➜ **What to do:** Before deploying, verify all countries in the BPDM database exist in the country catalogue (existing deployments only).
2. **bpdm.postgres.* overrides have no successor in bpdm 7.2.0** — *high, U007*  
   Settings bpdm.postgres.fullnameOverride, .image.repository, .image.tag (15-debian-11, third-party image, not changed), .auth.password are removed upstream with no proven replacement. Set in charts/umbrella/values.yaml (fullnameOverride, auth.password) and values-edcs-dev-ap6.yaml, values-edcs-prod.yaml, values-edcs-staging.yaml, values-prod.yaml, values-staging.yaml. Secret values not shown.  
   ➜ **What to do:** Check the bpdm 7.2.0 chart values (helm show values) for how the database is configured and move these settings by hand; do not leave credentials unset.
3. **bpdm datasource.host overrides removed upstream** — *high, U008*  
   bpdm-gate, bpdm-pool and bpdm-orchestrator applicationConfig.bpdm.datasource.host (and bpdm-orchestrator.postgres.enabled) are removed with no proven successor. Files: charts/umbrella/values.yaml and values-edcs-dev-ap6/-edcs-prod/-edcs-staging/-prod/-staging.yaml.  
   ➜ **What to do:** Map to the new database settings of bpdm 7.2.0 by hand.
4. **bpdm auth-server-url / issuer-uri / centralidp.enabled overrides removed upstream** — *high, U009*  
   bpdm-gate/pool/orchestrator applicationConfig.bpdm.security.auth-server-url, bpdm-cleaning-service-dummy applicationConfig.bpdm.client.orchestrator.provider.issuer-uri and bpdm.centralidp.enabled have no proven successor. Files: charts/umbrella/values.yaml, values-tls.yaml (4 settings), values-edcs-dev-ap6/-edcs-prod/-edcs-staging/-prod/-staging.yaml.  
   ➜ **What to do:** Check how bpdm 7.2.0 configures the identity provider URL and re-apply the environment-specific URLs by hand.
5. **tractusx-connector 0.13.0: new setting(s) with a placeholder default: dcp.sts.oauth.client.id, dcp.sts.oauth.client.secret_alias, dcp.sts.oauth.token_url, participant.bpnl, participant.contextId** — *high, U010*  
   Each place is marked with a TODO(Tractus-X upgrade) comment.  
   ➜ **What to do:** Set a real value for your environments (grep -rn "TODO(Tractus-X upgrade)" charts/).
6. **bpdm 7.2.0: 13 setting(s) in charts/umbrella/values-edcs-dev-ap6.yaml removed upstream without a proven successor** — *high, U011*  
   bpdm.postgres.fullnameOverride, bpdm.postgres.image.repository, bpdm.postgres.image.tag, bpdm.postgres.auth.password, bpdm.centralidp.enabled, bpdm.bpdm-gate.applicationConfig.bpdm.datasource.host, bpdm.bpdm-gate.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-pool.applicationConfig.bpdm.datasource.host, bpdm.bpdm-pool.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-orchestrator.postgres.enabled, bpdm.bpdm-orchestrator.applicationConfig.bpdm.datasource.host, bpdm.bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url …  
   ➜ **What to do:** Map these settings to bpdm 7.2.0 by hand (see docs/upgrade/26.12/values-diff/), or remove them.
7. **bpdm 7.2.0: 13 setting(s) in charts/umbrella/values-edcs-prod.yaml removed upstream without a proven successor** — *high, U012*  
   bpdm.postgres.fullnameOverride, bpdm.postgres.image.repository, bpdm.postgres.image.tag, bpdm.postgres.auth.password, bpdm.centralidp.enabled, bpdm.bpdm-gate.applicationConfig.bpdm.datasource.host, bpdm.bpdm-gate.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-pool.applicationConfig.bpdm.datasource.host, bpdm.bpdm-pool.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-orchestrator.postgres.enabled, bpdm.bpdm-orchestrator.applicationConfig.bpdm.datasource.host, bpdm.bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url …  
   ➜ **What to do:** Map these settings to bpdm 7.2.0 by hand (see docs/upgrade/26.12/values-diff/), or remove them.
8. **bpdm 7.2.0: 13 setting(s) in charts/umbrella/values-edcs-staging.yaml removed upstream without a proven successor** — *high, U013*  
   bpdm.postgres.fullnameOverride, bpdm.postgres.image.repository, bpdm.postgres.image.tag, bpdm.postgres.auth.password, bpdm.centralidp.enabled, bpdm.bpdm-gate.applicationConfig.bpdm.datasource.host, bpdm.bpdm-gate.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-pool.applicationConfig.bpdm.datasource.host, bpdm.bpdm-pool.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-orchestrator.postgres.enabled, bpdm.bpdm-orchestrator.applicationConfig.bpdm.datasource.host, bpdm.bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url …  
   ➜ **What to do:** Map these settings to bpdm 7.2.0 by hand (see docs/upgrade/26.12/values-diff/), or remove them.
9. **bpdm 7.2.0: 13 setting(s) in charts/umbrella/values-prod.yaml removed upstream without a proven successor** — *high, U014*  
   bpdm.postgres.fullnameOverride, bpdm.postgres.image.repository, bpdm.postgres.image.tag, bpdm.postgres.auth.password, bpdm.centralidp.enabled, bpdm.bpdm-gate.applicationConfig.bpdm.datasource.host, bpdm.bpdm-gate.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-pool.applicationConfig.bpdm.datasource.host, bpdm.bpdm-pool.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-orchestrator.postgres.enabled, bpdm.bpdm-orchestrator.applicationConfig.bpdm.datasource.host, bpdm.bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url …  
   ➜ **What to do:** Map these settings to bpdm 7.2.0 by hand (see docs/upgrade/26.12/values-diff/), or remove them.
10. **bpdm 7.2.0: 13 setting(s) in charts/umbrella/values-staging.yaml removed upstream without a proven successor** — *high, U015*  
   bpdm.postgres.fullnameOverride, bpdm.postgres.image.repository, bpdm.postgres.image.tag, bpdm.postgres.auth.password, bpdm.centralidp.enabled, bpdm.bpdm-gate.applicationConfig.bpdm.datasource.host, bpdm.bpdm-gate.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-pool.applicationConfig.bpdm.datasource.host, bpdm.bpdm-pool.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-orchestrator.postgres.enabled, bpdm.bpdm-orchestrator.applicationConfig.bpdm.datasource.host, bpdm.bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url …  
   ➜ **What to do:** Map these settings to bpdm 7.2.0 by hand (see docs/upgrade/26.12/values-diff/), or remove them.
11. **bpdm 7.2.0: 4 setting(s) in charts/umbrella/values-tls.yaml removed upstream without a proven successor** — *high, U016*  
   bpdm.bpdm-gate.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-pool.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-cleaning-service-dummy.applicationConfig.bpdm.client.orchestrator.provider.issuer-uri  
   ➜ **What to do:** Map these settings to bpdm 7.2.0 by hand (see docs/upgrade/26.12/values-diff/), or remove them.
12. **bpdm 7.2.0: 11 setting(s) in charts/umbrella/values.yaml removed upstream without a proven successor** — *high, U017*  
   bpdm.postgres.fullnameOverride, bpdm.postgres.auth.password, bpdm.centralidp.enabled, bpdm.bpdm-gate.applicationConfig.bpdm.datasource.host, bpdm.bpdm-gate.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-pool.applicationConfig.bpdm.datasource.host, bpdm.bpdm-pool.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-orchestrator.postgres.enabled, bpdm.bpdm-orchestrator.applicationConfig.bpdm.datasource.host, bpdm.bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-cleaning-service-dummy.applicationConfig.bpdm.client.orchestrator.provider.issuer-uri  
   ➜ **What to do:** Map these settings to bpdm 7.2.0 by hand (see docs/upgrade/26.12/values-diff/), or remove them.
13. **Plain-text credentials in prod values file** (`charts/umbrella/values-prod.yaml`) — *high, S008*  
   values-prod.yaml (and likely staging) hold database passwords, Keycloak admin passwords and many client secrets directly in the file, plus many 'changeme' placeholders (e.g. bpdm clientSecret entries). Values not touched by this upgrade, so this predates it. If they are the real production secrets, they are exposed to anyone with repo access. Values are not repeated here.  
   ➜ **What to do:** Move deployed-environment secrets to existing secret references (External Secrets / Vault) and rotate any that were real. Replace 'changeme' placeholders before deploying.

### Can wait

- **BDRS chart name differs between release notes and Helm repository** — *medium, U001*  
  ➜ Confirm bdrs-server-memory is the BDRS chart, then bump charts/umbrella/Chart.yaml dependency bdrs-server-memory to 0.6.0.
- **Issuer Service Vault KV path bug (#323)** — *medium, U003*  
  ➜ Review Vault paths before enabling tractusx-issuerservice.
- **Bitnami images moved to bitnamilegacy; PostgreSQL minimum 15.4.0** — *medium, U004*  
  ➜ Check postgresql image repository/tag in values of digital-twin-bundle and dataspace-connector-bundle.
- **Identity Hub: Open bug #323: the issuerservice chart stores Vault secrets under a doubled KV path, inconsistent with the identityhub chart.** — *medium, U018*  
  ➜ Read this known issue and act on it before deploying.
- **Release tested with Kubernetes 1.35.9, PostgreSQL 15.4.0** — *medium, U019*  
  ➜ Check your clusters and databases against these versions.
- **STS/OAuth endpoints over plain HTTP in default values** (`charts/umbrella/values.yaml`) — *medium, S001*  
  ➜ Use values-tls.yaml (or https URLs) for any shared or deployed environment.
- **Bitnami PostgreSQL image without security updates** (`charts/umbrella/values-prod.yaml`) — *medium, S002*  
  ➜ Plan a move to a maintained PostgreSQL image/chart of at least 15.4.0 and verify whether bpdm.postgres.* overrides (including the credential setting) still have any effect.
- **bpdm 7.2.0 removed postgres settings: credential may be silently dropped** (`charts/umbrella/values-prod.yaml`) — *medium, S003*  
  ➜ Check the rendered bpdm manifests for prod, staging and edcs environments: confirm the DB credential comes from a secret reference and is not a chart default.
- **New participant.contextId setting unset (upstream placeholder 'UUID CHANGEME')** (`charts/umbrella/values-edcs-prod.yaml`) — *medium, S004*  
  ➜ Set a unique context ID for every connector in deployed environments, or confirm that the setting is not required.
- **bpdm identity provider URLs not touched by upgrade** (`charts/umbrella/values-prod.yaml`) — *low, S009*  
  ➜ Check in the rendered bpdm manifests that the identity provider URL is still applied.
- **Known bug #323 in the issuerservice chart: Vault KV path** (`charts/umbrella/Chart.yaml`) — *low, S005*  
  ➜ Before enabling tractusx-issuerservice, check the Vault paths and the upstream bug #323. Set secrets explicitly when enabling any new component.
- **Migrated DCP/STS settings: structure kept, secret references to confirm** (`charts/dataspace-connector-bundle/values.yaml`) — *low, S006*  
  ➜ Confirm that the sts.oauth secret reference still resolves with 0.13.0 and that the wallet stub DIDs are intended for prod.

### For information

- No Identity Wallet in the release — *U005*
- Products without Helm chart only listed — *U006*
- Releases between your baseline and the target were read: 25.12, 26.03, 26.06, 26.09 — *U020*
- Known issues of bpdm 7.2.0 with data impact — *S007*

<details>
<summary><b>All security findings (9)</b></summary>

| ID | Severity | File | Setting | Finding | Detail | Recommendation |
|---|---|---|---|---|---|---|
| S008 | high | `charts/umbrella/values-prod.yaml` | `clientSecret / adminPassword / postgres passwords (e.g. lines 40-43, 418, 577-622, 634)` | Plain-text credentials in prod values file | values-prod.yaml (and likely staging) hold database passwords, Keycloak admin passwords and many client secrets directly in the file, plus many 'changeme' placeholders (e.g. bpdm clientSecret entries). Values not touched by this upgrade, so this predates it. If they are the real production secrets, they are exposed to anyone with repo access. Values are not repeated here. | Move deployed-environment secrets to existing secret references (External Secrets / Vault) and rotate any that were real. Replace 'changeme' placeholders before deploying. |
| S001 | medium | `charts/umbrella/values.yaml` | `dataconsumerOne/tx-data-provider/dataconsumerTwo.dataspace-connector-bundle.tractusx-connector.dcp.sts.div.url` | STS/OAuth endpoints over plain HTTP in default values | The default umbrella values and charts/dataspace-connector-bundle/values.yaml use http:// for the STS URL and OAuth token URL (ssi-dim-wallet-stub.tx.test). Tokens would travel unencrypted. values-tls.yaml overrides these with https. Looks like a local test setup. | Use values-tls.yaml (or https URLs) for any shared or deployed environment. |
| S002 | medium | `charts/umbrella/values-prod.yaml` | `bpdm.postgres.image.tag` | Bitnami PostgreSQL image without security updates | Bitnami images moved to bitnamilegacy and receive no security updates (release notes). Third-party images are not changed by the upgrade (bpdm.postgres image 15-debian-11, postgresql 15.2.1 in digital-twin-bundle and dataspace-connector-bundle; the release requires PostgreSQL >= 15.4.0). Not changed in this diff. bpdm 7.2.0 removes bpdm.postgres.* upstream, so these overrides may be ignored. | Plan a move to a maintained PostgreSQL image/chart of at least 15.4.0 and verify whether bpdm.postgres.* overrides (including the credential setting) still have any effect. |
| S003 | medium | `charts/umbrella/values-prod.yaml` | `bpdm.postgres.auth.password` | bpdm 7.2.0 removed postgres settings: credential may be silently dropped | The bpdm bump 6.2.0->7.2.0 removes settings such as bpdm.postgres.*, datasource.host and auth-server-url. The diff does not change these overrides, so a password configured there may no longer be applied and the new chart defaults may be used instead. Not verified in the diff. | Check the rendered bpdm manifests for prod, staging and edcs environments: confirm the DB credential comes from a secret reference and is not a chart default. |
| S004 | medium | `charts/umbrella/values-edcs-prod.yaml` | `*.dataspace-connector-bundle.tractusx-connector.participant.contextId` | New participant.contextId setting unset (upstream placeholder 'UUID CHANGEME') | tractusx-connector 0.13.0 adds participant.contextId with upstream default 'UUID CHANGEME'. The upgrade only left TODO comments in all values files, including prod and staging. If the setting is needed it would run with a placeholder. | Set a unique context ID for every connector in deployed environments, or confirm that the setting is not required. |
| S009 | low | `charts/umbrella/values-prod.yaml` | `bpdm.*.auth-server-url, issuer-uri` | bpdm identity provider URLs not touched by upgrade | The auth-server-url and issuer-uri overrides (https, centralidp.prod) are unchanged in the diff. The bpdm 7.2.0 chart removes auth-server-url upstream, so these may no longer take effect. | Check in the rendered bpdm manifests that the identity provider URL is still applied. |
| S005 | low | `charts/umbrella/Chart.yaml` | `dependencies[tractusx-issuerservice]` | Known bug #323 in the issuerservice chart: Vault KV path | The issuerservice chart stores Vault secrets under a doubled KV path, inconsistent with the identityhub chart. The new tractusx-identityhub, tractusx-issuerservice, puris, item-relationship-service and industry-core-hub components are all added with enabled: false in charts/umbrella/values.yaml, so there is no exposure now. | Before enabling tractusx-issuerservice, check the Vault paths and the upstream bug #323. Set secrets explicitly when enabling any new component. |
| S006 | low | `charts/dataspace-connector-bundle/values.yaml` | `tractusx-connector.dcp.sts.div` | Migrated DCP/STS settings: structure kept, secret references to confirm | The migration moves iatp->dcp, sts.dim->div and participant.id->bpnl / iatp.id->participant.id. The diff shows DIDs, trusted issuers and URLs intact and the client secret alias (client-secret) unchanged. No secret values appear in the diff. Trusted issuer DIDs point to ssi-dim-wallet-stub hosts (test wallet stubs) even in prod/staging overlays. | Confirm that the sts.oauth secret reference still resolves with 0.13.0 and that the wallet stub DIDs are intended for prod. |
| S007 | info | `charts/umbrella/Chart.yaml` | `dependencies[bpdm]` | Known issues of bpdm 7.2.0 with data impact | The release notes say every stored country must exist in the country catalogue before upgrade or the migration fails. This is a data migration, out of scope for this change set. | Verify the country data before upgrading production databases. |

</details>

<details>
<summary><b>All open items (20)</b></summary>

| ID | Severity | Component | Item | Detail | What to do | Source |
|---|---|---|---|---|---|---|
| U002 | high | bpdm | BPDM 7.x requires countries in catalogue before migration | Every stored country must exist in the country catalogue before upgrading or the migration fails; Gate changelog invalidEntries/errors deprecated (always 0/empty). Data migrations are out of scope. | Before deploying, verify all countries in the BPDM database exist in the country catalogue (existing deployments only). | https://eclipse-tractusx.github.io/blog-changelog/release-26-12/ |
| U007 | high | bpdm | bpdm.postgres.* overrides have no successor in bpdm 7.2.0 | Settings bpdm.postgres.fullnameOverride, .image.repository, .image.tag (15-debian-11, third-party image, not changed), .auth.password are removed upstream with no proven replacement. Set in charts/umbrella/values.yaml (fullnameOverride, auth.password) and values-edcs-dev-ap6.yaml, values-edcs-prod.yaml, values-edcs-staging.yaml, values-prod.yaml, values-staging.yaml. Secret values not shown. | Check the bpdm 7.2.0 chart values (helm show values) for how the database is configured and move these settings by hand; do not leave credentials unset. | https://eclipse-tractusx.github.io/blog-changelog/release-26-12/ |
| U008 | high | bpdm | bpdm datasource.host overrides removed upstream | bpdm-gate, bpdm-pool and bpdm-orchestrator applicationConfig.bpdm.datasource.host (and bpdm-orchestrator.postgres.enabled) are removed with no proven successor. Files: charts/umbrella/values.yaml and values-edcs-dev-ap6/-edcs-prod/-edcs-staging/-prod/-staging.yaml. | Map to the new database settings of bpdm 7.2.0 by hand. | https://eclipse-tractusx.github.io/blog-changelog/release-26-12/ |
| U009 | high | bpdm | bpdm auth-server-url / issuer-uri / centralidp.enabled overrides removed upstream | bpdm-gate/pool/orchestrator applicationConfig.bpdm.security.auth-server-url, bpdm-cleaning-service-dummy applicationConfig.bpdm.client.orchestrator.provider.issuer-uri and bpdm.centralidp.enabled have no proven successor. Files: charts/umbrella/values.yaml, values-tls.yaml (4 settings), values-edcs-dev-ap6/-edcs-prod/-edcs-staging/-prod/-staging.yaml. | Check how bpdm 7.2.0 configures the identity provider URL and re-apply the environment-specific URLs by hand. | https://eclipse-tractusx.github.io/blog-changelog/release-26-12/ |
| U010 | high | tractusx-connector | tractusx-connector 0.13.0: new setting(s) with a placeholder default: dcp.sts.oauth.client.id, dcp.sts.oauth.client.secret_alias, dcp.sts.oauth.token_url, participant.bpnl, participant.contextId | Each place is marked with a TODO(Tractus-X upgrade) comment. | Set a real value for your environments (grep -rn "TODO(Tractus-X upgrade)" charts/). | internal:upstream-values-diff |
| U011 | high | bpdm | bpdm 7.2.0: 13 setting(s) in charts/umbrella/values-edcs-dev-ap6.yaml removed upstream without a proven successor | bpdm.postgres.fullnameOverride, bpdm.postgres.image.repository, bpdm.postgres.image.tag, bpdm.postgres.auth.password, bpdm.centralidp.enabled, bpdm.bpdm-gate.applicationConfig.bpdm.datasource.host, bpdm.bpdm-gate.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-pool.applicationConfig.bpdm.datasource.host, bpdm.bpdm-pool.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-orchestrator.postgres.enabled, bpdm.bpdm-orchestrator.applicationConfig.bpdm.datasource.host, bpdm.bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url … | Map these settings to bpdm 7.2.0 by hand (see docs/upgrade/26.12/values-diff/), or remove them. | internal:upstream-values-diff |
| U012 | high | bpdm | bpdm 7.2.0: 13 setting(s) in charts/umbrella/values-edcs-prod.yaml removed upstream without a proven successor | bpdm.postgres.fullnameOverride, bpdm.postgres.image.repository, bpdm.postgres.image.tag, bpdm.postgres.auth.password, bpdm.centralidp.enabled, bpdm.bpdm-gate.applicationConfig.bpdm.datasource.host, bpdm.bpdm-gate.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-pool.applicationConfig.bpdm.datasource.host, bpdm.bpdm-pool.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-orchestrator.postgres.enabled, bpdm.bpdm-orchestrator.applicationConfig.bpdm.datasource.host, bpdm.bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url … | Map these settings to bpdm 7.2.0 by hand (see docs/upgrade/26.12/values-diff/), or remove them. | internal:upstream-values-diff |
| U013 | high | bpdm | bpdm 7.2.0: 13 setting(s) in charts/umbrella/values-edcs-staging.yaml removed upstream without a proven successor | bpdm.postgres.fullnameOverride, bpdm.postgres.image.repository, bpdm.postgres.image.tag, bpdm.postgres.auth.password, bpdm.centralidp.enabled, bpdm.bpdm-gate.applicationConfig.bpdm.datasource.host, bpdm.bpdm-gate.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-pool.applicationConfig.bpdm.datasource.host, bpdm.bpdm-pool.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-orchestrator.postgres.enabled, bpdm.bpdm-orchestrator.applicationConfig.bpdm.datasource.host, bpdm.bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url … | Map these settings to bpdm 7.2.0 by hand (see docs/upgrade/26.12/values-diff/), or remove them. | internal:upstream-values-diff |
| U014 | high | bpdm | bpdm 7.2.0: 13 setting(s) in charts/umbrella/values-prod.yaml removed upstream without a proven successor | bpdm.postgres.fullnameOverride, bpdm.postgres.image.repository, bpdm.postgres.image.tag, bpdm.postgres.auth.password, bpdm.centralidp.enabled, bpdm.bpdm-gate.applicationConfig.bpdm.datasource.host, bpdm.bpdm-gate.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-pool.applicationConfig.bpdm.datasource.host, bpdm.bpdm-pool.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-orchestrator.postgres.enabled, bpdm.bpdm-orchestrator.applicationConfig.bpdm.datasource.host, bpdm.bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url … | Map these settings to bpdm 7.2.0 by hand (see docs/upgrade/26.12/values-diff/), or remove them. | internal:upstream-values-diff |
| U015 | high | bpdm | bpdm 7.2.0: 13 setting(s) in charts/umbrella/values-staging.yaml removed upstream without a proven successor | bpdm.postgres.fullnameOverride, bpdm.postgres.image.repository, bpdm.postgres.image.tag, bpdm.postgres.auth.password, bpdm.centralidp.enabled, bpdm.bpdm-gate.applicationConfig.bpdm.datasource.host, bpdm.bpdm-gate.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-pool.applicationConfig.bpdm.datasource.host, bpdm.bpdm-pool.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-orchestrator.postgres.enabled, bpdm.bpdm-orchestrator.applicationConfig.bpdm.datasource.host, bpdm.bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url … | Map these settings to bpdm 7.2.0 by hand (see docs/upgrade/26.12/values-diff/), or remove them. | internal:upstream-values-diff |
| U016 | high | bpdm | bpdm 7.2.0: 4 setting(s) in charts/umbrella/values-tls.yaml removed upstream without a proven successor | bpdm.bpdm-gate.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-pool.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-cleaning-service-dummy.applicationConfig.bpdm.client.orchestrator.provider.issuer-uri | Map these settings to bpdm 7.2.0 by hand (see docs/upgrade/26.12/values-diff/), or remove them. | internal:upstream-values-diff |
| U017 | high | bpdm | bpdm 7.2.0: 11 setting(s) in charts/umbrella/values.yaml removed upstream without a proven successor | bpdm.postgres.fullnameOverride, bpdm.postgres.auth.password, bpdm.centralidp.enabled, bpdm.bpdm-gate.applicationConfig.bpdm.datasource.host, bpdm.bpdm-gate.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-pool.applicationConfig.bpdm.datasource.host, bpdm.bpdm-pool.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-orchestrator.postgres.enabled, bpdm.bpdm-orchestrator.applicationConfig.bpdm.datasource.host, bpdm.bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-cleaning-service-dummy.applicationConfig.bpdm.client.orchestrator.provider.issuer-uri | Map these settings to bpdm 7.2.0 by hand (see docs/upgrade/26.12/values-diff/), or remove them. | internal:upstream-values-diff |
| U001 | medium | bdrs-server-memory | BDRS chart name differs between release notes and Helm repository | 26.06 notes list 'bdrs: 0.6.0'; repository has only bdrs-server-memory (0.6.0 and 0.7.0). Upgrade C005 not applied. | Confirm bdrs-server-memory is the BDRS chart, then bump charts/umbrella/Chart.yaml dependency bdrs-server-memory to 0.6.0. | https://eclipse-tractusx.github.io/blog-changelog/release-26-06 |
| U003 | medium | tractusx-issuerservice | Issuer Service Vault KV path bug (#323) | The issuerservice chart stores Vault secrets under a doubled KV path, inconsistent with the identityhub chart. Component added disabled. | Review Vault paths before enabling tractusx-issuerservice. | https://eclipse-tractusx.github.io/blog-changelog/release-26-12/ |
| U004 | medium | postgresql | Bitnami images moved to bitnamilegacy; PostgreSQL minimum 15.4.0 | Release notes: Bitnami images are under bitnamilegacy and get no security updates; charts using them may need image repository bitnami/<image> -> bitnamilegacy/<image>. PostgreSQL 15.4.0 or higher required. Bitnami postgresql 15.2.1 is used in digital-twin-bundle and dataspace-connector-bundle. | Check postgresql image repository/tag in values of digital-twin-bundle and dataspace-connector-bundle. | https://eclipse-tractusx.github.io/blog-changelog/release-26-12/ |
| U018 | medium | Identity Hub | Identity Hub: Open bug #323: the issuerservice chart stores Vault secrets under a doubled KV path, inconsistent with the identityhub chart. | Open bug #323: the issuerservice chart stores Vault secrets under a doubled KV path, inconsistent with the identityhub chart. | Read this known issue and act on it before deploying. | https://eclipse-tractusx.github.io/blog-changelog/release-26-12/ |
| U019 | medium | runtime | Release tested with Kubernetes 1.35.9, PostgreSQL 15.4.0 | Runtime used in the release's end-to-end test. | Check your clusters and databases against these versions. | https://eclipse-tractusx.github.io/blog-changelog/release-26-12/ |
| U005 | info | tractusx-identityhub | No Identity Wallet in the release | Release 26.12 does not include an Identity Wallet; testing used SSI DIM Middle Layer v2.2.3 and a commercial wallet. | Provide a wallet before enabling Identity Hub components. | https://eclipse-tractusx.github.io/blog-changelog/release-26-12/ |
| U006 | info | release | Products without Helm chart only listed | Tractus-X SDK v0.8.5 and Testlab v1-alpha24 (and KITs) have no Helm chart; Testlab needs tractusx-sdk >=0.8.5,<0.9 and Python 3.12+. | None for charts. | https://eclipse-tractusx.github.io/blog-changelog/release-26-12/ |
| U020 | info | release | Releases between your baseline and the target were read: 25.12, 26.03, 26.06, 26.09 | Their versions are included; read their known issues too. | Read the known issues of these releases for the components you use. | https://eclipse-tractusx.github.io/blog-changelog/release-26-12/ |

</details>

## Checks that were run

| Check | Passed |
|---|---|
| Build every chart with its dependencies | ✅ 7 / 7 |
| Lint every chart | ✅ 8 / 8 |
| Render the umbrella with each values file | ✅ 19 / 19 |
| Validate the rendered Kubernetes files | ✅ 19 / 19 |
| Only planned changes, your settings kept | ✅ yes |
| Security review | 9 finding(s) |

<details>
<summary><b>Every check (53)</b></summary>

| Check | Result |
|---|---|
| `helm-dependency-update:data-persistence-layer-bundle` | ✅ pass |
| `helm-dependency-update:dataspace-connector-bundle` | ✅ pass |
| `helm-dependency-update:digital-twin-bundle` | ✅ pass |
| `helm-dependency-update:identity-and-trust-bundle` | ✅ pass |
| `helm-dependency-update:tx-data-provider` | ✅ pass |
| `helm-dependency-update:umbrella` | ✅ pass |
| `helm-dependency-update:umbrella-infrastructure` | ✅ pass |
| `helm-lint:data-persistence-layer-bundle` | ✅ pass |
| `helm-lint:dataspace-connector-bundle` | ✅ pass |
| `helm-lint:digital-twin-bundle` | ✅ pass |
| `helm-lint:identity-and-trust-bundle` | ✅ pass |
| `helm-lint:simple-data-backend` | ✅ pass |
| `helm-lint:tx-data-provider` | ✅ pass |
| `helm-lint:umbrella-infrastructure` | ✅ pass |
| `helm-lint` | ✅ pass |
| `template:values-adopter-data-exchange-observability` | ✅ pass |
| `kubeconform:values-adopter-data-exchange-observability` | ✅ pass |
| `template:values-adopter-data-exchange` | ✅ pass |
| `kubeconform:values-adopter-data-exchange` | ✅ pass |
| `template:values-adopter-portal-dev` | ✅ pass |
| `kubeconform:values-adopter-portal-dev` | ✅ pass |
| `template:values-adopter-portal-prod` | ✅ pass |
| `kubeconform:values-adopter-portal-prod` | ✅ pass |
| `template:values-adopter-portal-staging` | ✅ pass |
| `kubeconform:values-adopter-portal-staging` | ✅ pass |
| `template:values-adopter-portal` | ✅ pass |
| `kubeconform:values-adopter-portal` | ✅ pass |
| `template:values-edcs-dev-ap6` | ✅ pass |
| `kubeconform:values-edcs-dev-ap6` | ✅ pass |
| `template:values-edcs-prod` | ✅ pass |
| `kubeconform:values-edcs-prod` | ✅ pass |
| `template:values-edcs-staging` | ✅ pass |
| `kubeconform:values-edcs-staging` | ✅ pass |
| `template:values-external-secrets` | ✅ pass |
| `kubeconform:values-external-secrets` | ✅ pass |
| `template:values-prod` | ✅ pass |
| `kubeconform:values-prod` | ✅ pass |
| `template:values-staging` | ✅ pass |
| `kubeconform:values-staging` | ✅ pass |
| `template:values-tls` | ✅ pass |
| `kubeconform:values-tls` | ✅ pass |
| `template:values` | ✅ pass |
| `kubeconform:values` | ✅ pass |
| `template:overlay:values-test-data-exchange` | ✅ pass |
| `kubeconform:overlay:values-test-data-exchange` | ✅ pass |
| `template:overlay:values-test-iam-init-container-1` | ✅ pass |
| `kubeconform:overlay:values-test-iam-init-container-1` | ✅ pass |
| `template:overlay:values-test-iam-init-container-2` | ✅ pass |
| `kubeconform:overlay:values-test-iam-init-container-2` | ✅ pass |
| `template:overlay:values-test-shared-services-1` | ✅ pass |
| `kubeconform:overlay:values-test-shared-services-1` | ✅ pass |
| `template:overlay:values-test-shared-services-2` | ✅ pass |
| `kubeconform:overlay:values-test-shared-services-2` | ✅ pass |

</details>

<details>
<summary><b>Known issues listed in the official 26.12 release notes (6)</b></summary>

- **Golden Record BPN Service:** Every country stored must exist in the country catalogue before upgrading, or the migration fails.
- **Golden Record BPN Service:** The seeded country catalogue is not ISO 3166-1 compliant and includes some unassigned codes.
- **Golden Record BPN Service:** Unsupported countries are only detected late, during the golden record process.
- **Golden Record BPN Service:** The Gate changelog search no longer reports unknown external IDs. invalidEntries and errors are deprecated and always return 0 and empty.
- **Golden Record BPN Service:** Ultimate owner uniqueness checks only consider currently valid relations, so multiple ultimate owners are possible.
- **Identity Hub:** Open bug #323: the issuerservice chart stores Vault secrets under a doubled KV path, inconsistent with the identityhub chart.

</details>

## How to use these changes

1. Handle every item under **Before you deploy**.
2. Fill in the new settings listed in `RELEASE-NOTES.md`.
3. Review the changes: `git diff -- charts/`, or apply them elsewhere with `git apply upgrade.patch`.
4. Test in a non-production cluster first.
5. After merging, update the `Release_YY.MM` badge in the repository README to `Release_26.12`.

## Sources

- https://eclipse-tractusx.github.io/blog-changelog/release-26-12/
- https://eclipse-tractusx.github.io/blog-changelog/release-26-09
- https://eclipse-tractusx.github.io/blog-changelog/release-26-06
- https://eclipse-tractusx.github.io/blog-changelog/release-26-03
- https://eclipse-tractusx.github.io/blog-changelog/release-25-12
- https://eclipse-tractusx.github.io/charts/dev/index.yaml
- https://github.com/ARENA2036/tx-umbrella
