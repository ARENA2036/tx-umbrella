# Checks and open items — Tractus-X 26.12 upgrade

⚠️ **Status: `COMPLETE_WITH_BLOCKERS`** — Everything was upgraded and checked, but some items need a person before you deploy.

- All planned changes applied (C001-C016, M001-M028); preservation check ok with no violations; validation passed (helm lint, template, kubeconform) with no failures; upgrade.patch applies cleanly in reverse.
- Blocker open items remain: U001 (bpdm country catalogue must match before upgrade) and U002 (bpdm alternative headquarter remediation / unique site names) are data migrations that a person must do.
- High open items remain: U003-U009 (bpdm 7.x removed settings still set in values.yaml and overlays) and U011 (connector 0.13.0 needs participant.bpnl, participant.contextId, dcp.sts.oauth.*).
- High security findings remain: S001 (test management API key on publicly exposed prod EDC management endpoint) and S002 (plain-text passwords and client secrets in prod overlays); both pre-date the upgrade.
- 10 blocker/high unresolved item(s)
- 2 critical/high security finding(s)

**Nothing was deployed.** The changes were linted, rendered and schema-validated only.

Tractus-X tested release 26.12 on Kubernetes 1.35.9 with PostgreSQL ≥ 15.4.0.

Releases between your baseline and the target, read for their versions: 25.12, 26.03, 26.06, 26.09.

## Summary from the Release Planner

## Summary: Tractus-X upgrade 25.09 → 26.12

Upgraded umbrella chart 3.14.0 → 3.15.0 and these components: bpdm 6.2.0 → 7.2.0, digital-twin-registry 0.9.0 → 0.13.0, tractusx-connector 0.11.1 → 0.13.0, sdfactory 2.1.34 → 2.1.35. Five new components were added **disabled**: puris 7.3.0, item-relationship-service 9.1.0, industry-core-hub v0.5.0, tractusx-identityhub v0.5.0, tractusx-issuerservice v0.5.0. 28 settings moves (connector `participant.id`→`participant.bpnl`, `iatp`→`dcp`, `dcp.sts.dim`→`dcp.sts.div`) were applied across 9 values files (12 files changed in total). All planned changes applied, no unplanned changes, helm lint / template / kubeconform pass for every values file and overlay. Nothing was deployed. Status: **COMPLETE_WITH_BLOCKERS**.

**Do before deploying**
1. bpdm data migrations (blockers U001, U002): align the country catalogue before upgrading; remediate alternative headquarters and make site names unique.
2. bpdm 7.x removed settings (U003–U009) are still set in `charts/umbrella/values.yaml` and the overlays dev-ap6, edcs-prod, edcs-staging, prod, staging (e.g. `bpdm.postgres.auth.password`, per-service `auth-server-url`). Move them to the new bpdm 7.2.0 names or remove them.
3. Connector 0.13.0 (U011): set `participant.contextId` (currently the upstream default `UUID CHANGEME`; only a TODO comment exists) and check `participant.bpnl` and `dcp.sts.oauth.*` in every EDC overlay.
4. Prod security (S001): `controlplane.endpoints.management.authKey` is the test value `TEST1` and the management endpoint is public. Remove it from the ingress or use a key from a secret.
5. Prod security (S002): plain-text passwords and client secrets in `values-prod.yaml` and related overlays. Move them to external secrets or rotate.
6. Check `values-tls.yaml` bpdm URLs (U010) and the runtime: Kubernetes 1.35.9, PostgreSQL ≥ 15.4.0 (the pinned `15-debian-11` tag needs a check).
7. Confirm the `bdrs-server-memory` 0.5.7 → 0.6.0 variant mapping (U012; the release says `bdrs`).

**Can wait**
- New components stay disabled; before enabling any, review chart defaults. issuerservice has a Vault path bug (#323); IRS and Industry Core Hub are not compatible with Saturn connector policies.
- Pre-existing: floating or `latest` image tags, third-party images (Postgres, Vault), http STS URLs in default/test values, DTR Bitnami→Cloudpirates migration pending upstream.

Deliberately not changed: environment-specific settings (hostnames, ingress, TLS, IDs, secrets, `enabled` flags) and third-party images. Settings were moved, never replaced with upstream defaults.

## What needs a person

### Before you deploy

1. **BPDM 7.6.0: country catalogue must contain every stored country before upgrading (data migration)** — *blocker, U001*  
   Known issue of release 26.12: every stored country must exist in the country catalogue before upgrading, otherwise the migration fails. The seeded catalogue is not ISO 3166-1; unsupported countries surface late; Gate changelog search no longer reports unknown external IDs (invalidEntries/errors deprecated, always 0/empty); ultimate-owner uniqueness is only checked against currently valid relations. Data migrations are out of scope for this upgrade.  
   ➜ **What to do:** Before deploying bpdm 7.2.0 on any environment with existing data, check the stored countries against the new catalogue and fix mismatches.
2. **BPDM (26.09): alternative headquarter remediation and unique site names required before upgrading** — *blocker, U002*  
   Release 26.09: alternative headquarter remediation is mandatory before upgrading; site names must be unique per legal entity; non-conforming script variants are deleted on upgrade, so export them first if needed. Baseline is 25.09, so this upgrade crosses it.  
   ➜ **What to do:** Run the remediation and export non-conforming script variants on existing BPDM databases before the upgrade.
3. **bpdm chart 6.2.0 -> 7.2.0 is a restructured chart: removed settings are still set in values files** — *high, U003*  
   Upstream removed the bundled postgres/centralidp sub-settings and per-service datasource/auth settings; no successor was proven. The next items list the file and settings. The values files were not rewritten automatically.  
   ➜ **What to do:** Compare each listed override with `helm show values tx-dev/bpdm --version 7.2.0` and move or delete it by hand.
4. **charts/umbrella/values.yaml: bpdm settings removed upstream** — *high, U004*  
   Settings: bpdm.postgres.fullnameOverride, bpdm.postgres.auth.password, bpdm.centralidp.enabled, bpdm.bpdm-gate.applicationConfig.bpdm.datasource.host, bpdm.bpdm-gate.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-pool.applicationConfig.bpdm.datasource.host, bpdm.bpdm-pool.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-orchestrator.postgres.enabled, bpdm.bpdm-orchestrator.applicationConfig.bpdm.datasource.host, bpdm.bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-cleaning-service-dummy.applicationConfig.bpdm.client.orchestrator.provider.issuer-uri.  
   ➜ **What to do:** Find the 7.2.0 equivalent of each setting and move it by hand (secret values must not be copied into notes).
5. **charts/umbrella/values-edcs-dev-ap6.yaml: bpdm settings removed upstream** — *high, U005*  
   Settings: bpdm.postgres.fullnameOverride, bpdm.postgres.image.repository, bpdm.postgres.image.tag, bpdm.postgres.auth.password, bpdm.centralidp.enabled, bpdm.bpdm-gate / bpdm-pool / bpdm-orchestrator applicationConfig.bpdm.datasource.host and applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-orchestrator.postgres.enabled, bpdm.bpdm-cleaning-service-dummy.applicationConfig.bpdm.client.orchestrator.provider.issuer-uri.  
   ➜ **What to do:** Same as U004 for this overlay.
6. **charts/umbrella/values-edcs-prod.yaml: bpdm settings removed upstream** — *high, U006*  
   Same settings as U005 (postgres.fullnameOverride/image.repository/image.tag/auth.password, centralidp.enabled, gate/pool/orchestrator datasource.host and auth-server-url, orchestrator postgres.enabled, cleaning-service-dummy issuer-uri).  
   ➜ **What to do:** Same as U004 for this overlay.
7. **charts/umbrella/values-edcs-staging.yaml: bpdm settings removed upstream** — *high, U007*  
   Same settings as U005.  
   ➜ **What to do:** Same as U004 for this overlay.
8. **charts/umbrella/values-prod.yaml: bpdm settings removed upstream** — *high, U008*  
   Same settings as U005.  
   ➜ **What to do:** Same as U004 for this overlay.
9. **charts/umbrella/values-staging.yaml: bpdm settings removed upstream** — *high, U009*  
   Same settings as U005.  
   ➜ **What to do:** Same as U004 for this overlay.
10. **tractusx-connector 0.13.0: new keys that need environment values, removed catalog settings** — *high, U011*  
   Upstream added keys with placeholder values: participant.bpnl, participant.contextId, dcp.sts.oauth.client.id, dcp.sts.oauth.client.secret_alias, dcp.sts.oauth.token_url. Removed without successor: controlplane.catalog.* (crawler), controlplane.endpoints.catalog.*, postgresql.image.tag, postgresql.primary.persistence.enabled, postgresql.readReplicas.persistence.enabled. participant.id/iatp.* are moved by the migration (participant.id -> bpnl, iatp.id -> participant.id, iatp -> dcp, dcp.sts.dim -> div).  
   ➜ **What to do:** Set participant.bpnl, participant.contextId and the dcp.sts.oauth.* values for every connector (files: charts/dataspace-connector-bundle/values.yaml and the umbrella overlays) before deploying; review the moved settings.
11. **Test management API key on publicly exposed EDC management endpoint in prod** (`charts/umbrella/values-edcs-prod.yaml`) — *high, S001*  
   authKey is the test value 'TEST1'. The management endpoint is listed in the public ingress (endpoints: default, protocol, management) of the prod controlplane. Not introduced by the upgrade but unchanged by it; EDC 0.13.0 keeps API-key auth for management.  
   ➜ **What to do:** Remove 'management' from the public ingress endpoints or set a strong key from a Kubernetes secret / vault. Do not use a test key in prod.
12. **Plain-text passwords and client secrets in prod overlays** (`charts/umbrella/values-prod.yaml`) — *high, S002*  
   Prod overlays contain literal admin passwords, DB passwords (e.g. 'dbpassword...'), 'changeme' client secrets and what look like literal 32-char Keycloak client secrets (clientSecretsAndBpn). bpdm 7.2.0 restructure leaves bpdm.postgres.auth.password and per-service auth-server-url overrides in place (see U004-U010); they must still be consistent with the new chart. Values are not repeated here.  
   ➜ **What to do:** Move to external secrets (values-external-secrets.yaml) or rotate; replace 'changeme' before any real prod use; confirm the bpdm.postgres.* overrides still map to the bpdm 7.2.0 chart so the DB does not start with a default password.

### Can wait

- **charts/umbrella/values-tls.yaml: bpdm auth-server-url / issuer-uri settings removed upstream** — *medium, U010*  
  ➜ Same as U004 for this overlay (TLS URLs of the identity provider).
- **BDRS 0.6.0: chart mapping not stated in the release notes; version bump not planned as verified** — *medium, U012*  
  ➜ Confirm that bdrs-server-memory 0.6.0 is the intended target, then bump charts/umbrella/Chart.yaml dependencies[bdrs-server-memory].version.
- **Runtime requirements of release 26.12** — *medium, U014*  
  ➜ Verify the target cluster and the PostgreSQL versions (bitnami postgresql 15.2.1 chart in the bundles) meet these minimums.
- **Identity Hub issuer service: Vault secrets stored under a doubled KV path (bug #323)** — *medium, U016*  
  ➜ Review before enabling; configure secret paths explicitly.
- **tractusx-connector 0.13.0 new settings: contextId unset, wallet secret by alias only** (`charts/umbrella/values-edcs-prod.yaml`) — *medium, S003*  
  ➜ Set participant.contextId explicitly or confirm it is not needed; do not deploy with 'UUID CHANGEME'. Use a real wallet/DID with HTTPS did:web in prod instead of the stub with DID_WEB_USE_HTTPS=false.
- **Plain HTTP STS/token URLs in the default values** (`charts/umbrella/values.yaml`) — *medium, S004*  
  ➜ Ensure only the TLS overlays are used outside local test; keep dev-only defaults out of deployed environments.
- **Known issue #323: issuerservice stores Vault secrets under a doubled KV path** (`charts/umbrella/Chart.yaml`) — *medium, S005*  
  ➜ Keep disabled until #323 is fixed or the path is verified; review Vault policies before enabling.
- **Third-party and floating images not updated** (`charts/umbrella/values-prod.yaml`) — *medium, S007*  
  ➜ Verify the resolved Postgres version is >= 15.4.0, move to a maintained Debian 12-based and digest/patch-pinned tag, and pin 'latest' tags.
- **New components confirmed disabled** (`charts/umbrella/values.yaml`) — *low, S006*  
  ➜ Review the chart defaults (secrets, ingress) before enabling any of them.
- **bpdm identity-provider URLs left from the old structure** (`charts/umbrella/values-prod.yaml`) — *low, S008*  
  ➜ Verify against the bpdm 7.2.0 values that authentication still points to the central IdP; check known issue that Gate no longer checks countries on sharing and that the country catalogue migration was done.

### For information

- Skipped releases 25.12, 26.03, 26.06, 26.09 were read — *U013*
- IRS added disabled: incompatible with Saturn connector policies or later — *U015*
- DTR: migration from Bitnami to Cloudpirates pending — *U017*
- Added disabled: PURIS and Industry Core Hub compatibility notes — *U018*
- Products without a Helm chart are only listed; third-party postgres image tag left unchanged — *U019*
- TLS enabled on prod ingresses — *S009*

<details>
<summary><b>All security findings (9)</b></summary>

| ID | Severity | File | Setting | Finding | Detail | Recommendation |
|---|---|---|---|---|---|---|
| S001 | high | `charts/umbrella/values-edcs-prod.yaml` | `dataconsumerOne.dataspace-connector-bundle.tractusx-connector.controlplane.endpoints.management.authKey (also dataprovider / dataconsumerTwo, and values-prod.yaml, values-staging.yaml, values-edcs-staging.yaml)` | Test management API key on publicly exposed EDC management endpoint in prod | authKey is the test value 'TEST1'. The management endpoint is listed in the public ingress (endpoints: default, protocol, management) of the prod controlplane. Not introduced by the upgrade but unchanged by it; EDC 0.13.0 keeps API-key auth for management. | Remove 'management' from the public ingress endpoints or set a strong key from a Kubernetes secret / vault. Do not use a test key in prod. |
| S002 | high | `charts/umbrella/values-prod.yaml` | `centralidp.keycloak.auth.adminPassword, sharedidp adminPassword, *.postgresql.auth.password/postgresPassword, bpdm.postgres.auth.password, portal clientSecretsAndBpn[*].clientSecret` | Plain-text passwords and client secrets in prod overlays | Prod overlays contain literal admin passwords, DB passwords (e.g. 'dbpassword...'), 'changeme' client secrets and what look like literal 32-char Keycloak client secrets (clientSecretsAndBpn). bpdm 7.2.0 restructure leaves bpdm.postgres.auth.password and per-service auth-server-url overrides in place (see U004-U010); they must still be consistent with the new chart. Values are not repeated here. | Move to external secrets (values-external-secrets.yaml) or rotate; replace 'changeme' before any real prod use; confirm the bpdm.postgres.* overrides still map to the bpdm 7.2.0 chart so the DB does not start with a default password. |
| S003 | medium | `charts/umbrella/values-edcs-prod.yaml` | `*.tractusx-connector.dcp.sts.oauth.client / participant.contextId` | tractusx-connector 0.13.0 new settings: contextId unset, wallet secret by alias only | participant.contextId is new and has the upstream default 'UUID CHANGEME'; only a TODO comment was added in all overlays. dcp.sts.oauth.client.id/secret_alias/token_url were migrated and are set (secret_alias edc-wallet-secret, a reference, not a value). trustedIssuers and sts.div.url are set. Prod EDCs also set EDC_IAM_DID_WEB_USE_HTTPS: false and the DID host is a wallet stub. | Set participant.contextId explicitly or confirm it is not needed; do not deploy with 'UUID CHANGEME'. Use a real wallet/DID with HTTPS did:web in prod instead of the stub with DID_WEB_USE_HTTPS=false. |
| S004 | medium | `charts/umbrella/values.yaml` | `dataconsumerOne/tx-data-provider/dataconsumerTwo .dcp.sts.div.url and oauth.token_url; charts/dataspace-connector-bundle/values.yaml` | Plain HTTP STS/token URLs in the default values | Default values use http:// for the wallet-stub STS and OAuth token endpoints (and http vault URLs). values-tls.yaml and staging/prod overlays switch to https, but values-test-data-exchange.yaml uses http://ssi-dim-wallet-service. Acceptable for local test only. | Ensure only the TLS overlays are used outside local test; keep dev-only defaults out of deployed environments. |
| S005 | medium | `charts/umbrella/Chart.yaml` | `dependencies[tractusx-issuerservice]` | Known issue #323: issuerservice stores Vault secrets under a doubled KV path | New component tractusx-issuerservice v0.5.0 is added with enabled: false in charts/umbrella/values.yaml; no overlay enables it. Enabling it would hit open bug #323 (secret/data/<alias> doubled path, inconsistent with the identityhub chart), risking secrets stored/read at an unexpected path. | Keep disabled until #323 is fixed or the path is verified; review Vault policies before enabling. |
| S007 | medium | `charts/umbrella/values-prod.yaml` | `bpdm.postgres.image.tag / bpdm-*.postgres tags / portal tags` | Third-party and floating images not updated | PostgreSQL image tag '15-debian-11' (Debian 11 base, past regular support) is pinned in 5 overlays; release notes require PostgreSQL >= 15.4.0 and 15-debian-11 is a floating minor tag. Portal assets use tag 'latest' ('assetstag: latest'), and portaltag '11032026-latest' is floating. Bitnami postgresql 15.2.1 and the vault image are also unchanged (third-party, report only). The Bitnami-to-Cloudpirates migration is pending upstream (DTR known issue). | Verify the resolved Postgres version is >= 15.4.0, move to a maintained Debian 12-based and digest/patch-pinned tag, and pin 'latest' tags. |
| S006 | low | `charts/umbrella/values.yaml` | `puris.enabled, item-relationship-service.enabled, industry-core-hub.enabled, tractusx-identityhub.enabled, tractusx-issuerservice.enabled` | New components confirmed disabled | All five new dependencies are enabled: false and no overlay enables them. Known issues: IRS and Industry Core Hub are not compatible with Saturn connector policies; PURIS not integrated with connector 0.11.x+. | Review the chart defaults (secrets, ingress) before enabling any of them. |
| S008 | low | `charts/umbrella/values-prod.yaml` | `bpdm.bpdm-*.applicationConfig.bpdm.security.auth-server-url` | bpdm identity-provider URLs left from the old structure | auth-server-url remains set to https://centralidp.prod.arena2036-x.de/auth for gate/pool/orchestrator (HTTPS, correct host). The task flags these as open items since bpdm 7.2.0 restructured the settings; if the new chart ignores them, services may fall back to a different IdP or unauthenticated defaults. | Verify against the bpdm 7.2.0 values that authentication still points to the central IdP; check known issue that Gate no longer checks countries on sharing and that the country catalogue migration was done. |
| S009 | info | `charts/umbrella/values-prod.yaml` | `ingress.tls` | TLS enabled on prod ingresses | Prod overlays use TLS and cert-manager letsencrypt-prod for the EDC ingresses; no TLS-disabling setting was introduced by the upgrade. Known issue: no Identity Wallet in the release; the wallet stub is not a production component. | None for the upgrade. |

</details>

<details>
<summary><b>All open items (19)</b></summary>

| ID | Severity | Component | Item | Detail | What to do | Source |
|---|---|---|---|---|---|---|
| U001 | blocker | bpdm | BPDM 7.6.0: country catalogue must contain every stored country before upgrading (data migration) | Known issue of release 26.12: every stored country must exist in the country catalogue before upgrading, otherwise the migration fails. The seeded catalogue is not ISO 3166-1; unsupported countries surface late; Gate changelog search no longer reports unknown external IDs (invalidEntries/errors deprecated, always 0/empty); ultimate-owner uniqueness is only checked against currently valid relations. Data migrations are out of scope for this upgrade. | Before deploying bpdm 7.2.0 on any environment with existing data, check the stored countries against the new catalogue and fix mismatches. | https://eclipse-tractusx.github.io/blog-changelog/release-26-12/ |
| U002 | blocker | bpdm | BPDM (26.09): alternative headquarter remediation and unique site names required before upgrading | Release 26.09: alternative headquarter remediation is mandatory before upgrading; site names must be unique per legal entity; non-conforming script variants are deleted on upgrade, so export them first if needed. Baseline is 25.09, so this upgrade crosses it. | Run the remediation and export non-conforming script variants on existing BPDM databases before the upgrade. | https://eclipse-tractusx.github.io/blog-changelog/release-26-09/ |
| U003 | high | bpdm | bpdm chart 6.2.0 -> 7.2.0 is a restructured chart: removed settings are still set in values files | Upstream removed the bundled postgres/centralidp sub-settings and per-service datasource/auth settings; no successor was proven. The next items list the file and settings. The values files were not rewritten automatically. | Compare each listed override with `helm show values tx-dev/bpdm --version 7.2.0` and move or delete it by hand. | https://eclipse-tractusx.github.io/blog-changelog/release-26-12/ |
| U004 | high | bpdm | charts/umbrella/values.yaml: bpdm settings removed upstream | Settings: bpdm.postgres.fullnameOverride, bpdm.postgres.auth.password, bpdm.centralidp.enabled, bpdm.bpdm-gate.applicationConfig.bpdm.datasource.host, bpdm.bpdm-gate.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-pool.applicationConfig.bpdm.datasource.host, bpdm.bpdm-pool.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-orchestrator.postgres.enabled, bpdm.bpdm-orchestrator.applicationConfig.bpdm.datasource.host, bpdm.bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-cleaning-service-dummy.applicationConfig.bpdm.client.orchestrator.provider.issuer-uri. | Find the 7.2.0 equivalent of each setting and move it by hand (secret values must not be copied into notes). | https://eclipse-tractusx.github.io/blog-changelog/release-26-12/ |
| U005 | high | bpdm | charts/umbrella/values-edcs-dev-ap6.yaml: bpdm settings removed upstream | Settings: bpdm.postgres.fullnameOverride, bpdm.postgres.image.repository, bpdm.postgres.image.tag, bpdm.postgres.auth.password, bpdm.centralidp.enabled, bpdm.bpdm-gate / bpdm-pool / bpdm-orchestrator applicationConfig.bpdm.datasource.host and applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-orchestrator.postgres.enabled, bpdm.bpdm-cleaning-service-dummy.applicationConfig.bpdm.client.orchestrator.provider.issuer-uri. | Same as U004 for this overlay. | https://eclipse-tractusx.github.io/blog-changelog/release-26-12/ |
| U006 | high | bpdm | charts/umbrella/values-edcs-prod.yaml: bpdm settings removed upstream | Same settings as U005 (postgres.fullnameOverride/image.repository/image.tag/auth.password, centralidp.enabled, gate/pool/orchestrator datasource.host and auth-server-url, orchestrator postgres.enabled, cleaning-service-dummy issuer-uri). | Same as U004 for this overlay. | https://eclipse-tractusx.github.io/blog-changelog/release-26-12/ |
| U007 | high | bpdm | charts/umbrella/values-edcs-staging.yaml: bpdm settings removed upstream | Same settings as U005. | Same as U004 for this overlay. | https://eclipse-tractusx.github.io/blog-changelog/release-26-12/ |
| U008 | high | bpdm | charts/umbrella/values-prod.yaml: bpdm settings removed upstream | Same settings as U005. | Same as U004 for this overlay. | https://eclipse-tractusx.github.io/blog-changelog/release-26-12/ |
| U009 | high | bpdm | charts/umbrella/values-staging.yaml: bpdm settings removed upstream | Same settings as U005. | Same as U004 for this overlay. | https://eclipse-tractusx.github.io/blog-changelog/release-26-12/ |
| U011 | high | tractusx-connector | tractusx-connector 0.13.0: new keys that need environment values, removed catalog settings | Upstream added keys with placeholder values: participant.bpnl, participant.contextId, dcp.sts.oauth.client.id, dcp.sts.oauth.client.secret_alias, dcp.sts.oauth.token_url. Removed without successor: controlplane.catalog.* (crawler), controlplane.endpoints.catalog.*, postgresql.image.tag, postgresql.primary.persistence.enabled, postgresql.readReplicas.persistence.enabled. participant.id/iatp.* are moved by the migration (participant.id -> bpnl, iatp.id -> participant.id, iatp -> dcp, dcp.sts.dim -> div). | Set participant.bpnl, participant.contextId and the dcp.sts.oauth.* values for every connector (files: charts/dataspace-connector-bundle/values.yaml and the umbrella overlays) before deploying; review the moved settings. | https://eclipse-tractusx.github.io/blog-changelog/release-26-09/ |
| U010 | medium | bpdm | charts/umbrella/values-tls.yaml: bpdm auth-server-url / issuer-uri settings removed upstream | Settings: bpdm.bpdm-gate.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-pool.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-cleaning-service-dummy.applicationConfig.bpdm.client.orchestrator.provider.issuer-uri. | Same as U004 for this overlay (TLS URLs of the identity provider). | https://eclipse-tractusx.github.io/blog-changelog/release-26-12/ |
| U012 | medium | bdrs-server-memory | BDRS 0.6.0: chart mapping not stated in the release notes; version bump not planned as verified | Release 26.06 lists chart 'bdrs' 0.6.0. This repository uses the in-memory variant bdrs-server-memory (0.5.7); 0.6.0 exists in the Helm repository, but 0.7.0 also exists and the release notes do not name the variant. Change C005 is left unresolved. | Confirm that bdrs-server-memory 0.6.0 is the intended target, then bump charts/umbrella/Chart.yaml dependencies[bdrs-server-memory].version. | https://eclipse-tractusx.github.io/blog-changelog/release-26-06/ |
| U014 | medium | umbrella | Runtime requirements of release 26.12 | Kubernetes 1.35.9 (tested version); PostgreSQL 15.4.0 or higher; DTR 0.13.0. | Verify the target cluster and the PostgreSQL versions (bitnami postgresql 15.2.1 chart in the bundles) meet these minimums. | https://eclipse-tractusx.github.io/blog-changelog/release-26-12/ |
| U016 | medium | tractusx-issuerservice | Identity Hub issuer service: Vault secrets stored under a doubled KV path (bug #323) | Open bug #323: tractusx-issuerservice stores Vault secrets under secret/data/<alias> doubled, inconsistent with tractusx-identityhub. Both components are added disabled with no values beyond enabled: false. | Review before enabling; configure secret paths explicitly. | https://eclipse-tractusx.github.io/blog-changelog/release-26-12/ |
| U013 | info | umbrella | Skipped releases 25.12, 26.03, 26.06, 26.09 were read | Baseline 25.09 (README badge). Versions were merged from all releases between baseline and 26.12; per chart the newest release wins (e.g. digital-twin-registry and tractusx-connector from 26.09, sdfactory from 25.12). Releases 26.03 changed no chart used here except via later releases. | None; review the linked release pages if a component version looks lower than expected. | https://eclipse-tractusx.github.io/blog-changelog/release-26-09/ |
| U015 | info | item-relationship-service | IRS added disabled: incompatible with Saturn connector policies or later | Release 26.09: open issues #1039 and #1041; not compatible with Saturn Connector Policies or later; tested with Connector 0.12.2 and DTR 0.12.0. The component is added disabled. | Before enabling, check compatibility with the connector 0.13.0 used here. | https://eclipse-tractusx.github.io/blog-changelog/release-26-09/ |
| U017 | info | digital-twin-registry | DTR: migration from Bitnami to Cloudpirates pending | Releases 26.06 and 26.09 note the pending migration. The bundles still use the Bitnami postgresql chart. | Track for a later release; no action now. | https://eclipse-tractusx.github.io/blog-changelog/release-26-09/ |
| U018 | info | puris | Added disabled: PURIS and Industry Core Hub compatibility notes | PURIS 25.12: not integrated with Connector 0.11.x or Policy Profile CX25.09; 26.06: KICS and Trivy disabled. Industry Core Hub 26.06: notification API does not work with the Saturn connector (industry-core-hub#529). | Review before enabling puris or industry-core-hub. | https://eclipse-tractusx.github.io/blog-changelog/release-26-06/ |
| U019 | info | umbrella | Products without a Helm chart are only listed; third-party postgres image tag left unchanged | No chart: Tractus-X SDK v0.8.5 (PyPI), Tractus-X Testlab v1-alpha24 (PyPI; needs tractusx-sdk >=0.8.5,<0.9 and Python 3.12+), KITs. No Identity Wallet is included in the release (commercial bridging solution used for testing). The pinned postgres image tag 15-debian-11 for bpdm in values-edcs-dev-ap6.yaml, values-edcs-prod.yaml, values-edcs-staging.yaml, values-prod.yaml and values-staging.yaml is third-party and is not changed. | None for the planner; the Security Reviewer reports third-party images. | https://eclipse-tractusx.github.io/blog-changelog/release-26-12/ |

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
<summary><b>Known issues listed in the official 26.12 release notes (18)</b></summary>

- **Golden Record Business Partner Number (BPN) Service (26.12):** Every stored country must exist in the country catalogue before upgrading. Otherwise the migration fails.
- **Golden Record Business Partner Number (BPN) Service (26.12):** The seeded country catalogue is not ISO 3166-1.
- **Golden Record Business Partner Number (BPN) Service (26.12):** Unsupported countries surface late, since the Gate no longer checks countries on sharing.
- **Golden Record Business Partner Number (BPN) Service (26.12):** Gate changelog search no longer reports unknown external IDs. invalidEntries and errors are deprecated and always 0 and empty.
- **Golden Record Business Partner Number (BPN) Service (26.12):** Ultimate owner uniqueness is checked only against relations valid today, so future-dated relations can still produce more than one ultimate owner.
- **Golden Record BPN Service (26.09):** Alternative headquarter remediation is mandatory before upgrading.
- **Golden Record BPN Service (26.09):** Site names must be unique per legal entity. Non-conforming script variants are deleted on upgrade.
- **Golden Record BPN Service (26.06):** Only tested over EDC 0.11.2
- **Identity Hub:** Open bug #323: the issuerservice chart stores Vault secrets under a doubled KV path (secret/data/<alias>), inconsistent with the identityhub chart.
- **Identity Hub:** The REST API for the custom_attestation_claims table is postponed to 26.12 (26.09 note).
- **Digital Twin Registry:** Migration from Bitnami to Cloudpirates pending (26.06, 26.09)
- **Item Relationship Service (IRS):** Open issues #1039 and #1041. Not compatible with Saturn Connector Policies or later. Tested with Connector 0.12.2 (jupiter policy profile 24.05) and DTR 0.12.0 (26.09).
- **PURIS:** The PURIS FOSS has not been integrated with the Tractus-X Connector 0.11.x or the new Policy Profile (CX25.09) (25.12)
- **PURIS:** KICS and Trivy remain disabled (26.06)
- **Industry Core Hub:** Notification API does not work with the Saturn connector (industry-core-hub#529); notifications cannot be sent from the frontend (26.06)
- **General:** The release does not include an Identity Wallet; a temporary bridging solution based on a commercial application was used.
- **General:** E2E testing used SSI DIM Middle Layer 2.2.3 (FOSS), but the wallet it depends on is not.
- **General:** EDC 0.13.0 was not part of 26.06 (published separately).

</details>

## How to use these changes

1. Handle every item under **Before you deploy**.
2. Fill in the new settings listed in `RELEASE-NOTES.md`.
3. Review the changes: `git diff -- charts/`, or apply them elsewhere with `git apply upgrade.patch`.
4. Test in a non-production cluster first.
5. After merging, update the `Release_YY.MM` badge in the repository README to `Release_26.12`.

## Sources

- https://eclipse-tractusx.github.io/blog-changelog/release-26-12/
- https://eclipse-tractusx.github.io/blog-changelog/release-26-09/
- https://eclipse-tractusx.github.io/blog-changelog/release-26-06/
- https://eclipse-tractusx.github.io/blog-changelog/release-26-03/
- https://eclipse-tractusx.github.io/blog-changelog/release-25-12/
- https://eclipse-tractusx.github.io/charts/dev/index.yaml
- https://github.com/ARENA2036/tx-umbrella
