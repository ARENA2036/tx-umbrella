# Checks and open items — Tractus-X 26.09 upgrade

⚠️ **Status: `COMPLETE_WITH_BLOCKERS`** — Everything was upgraded and checked, but some items need a person before you deploy.

- All 40 planned changes (12 version/new-component changes, 28 values migrations) were applied; validation passed (helm lint, template, kubeconform for all values files and overlays); no unplanned changes; patch is present.
- Open blocker U001: BPDM 7.x data prerequisites (headquarter relations, unique site names, script variants) need a person and a database backup.
- Open high items: U002-U008 (80 BPDM settings removed upstream without a proven successor), U009 (tractusx-connector 0.13.0 needs new settings), U016 (known issues of skipped releases 25.12, 26.03, 26.06).
- Security review: no critical/high findings; 3 medium (S001 participant.contextId unset, S002 STS/DIM client settings to verify and wallet stub in prod/staging, S003 plain-HTTP STS endpoints in default values).
- 10 blocker/high unresolved item(s)

**Nothing was deployed.** The changes were linted, rendered and schema-validated only.

Tractus-X tested release 26.09 on Kubernetes 1.34.1 with PostgreSQL ≥ 15.4.0.

Releases between your baseline and the target, read for their versions: 25.12, 26.03, 26.06.

## Summary from the Release Planner

The umbrella chart was upgraded from Tractus-X 25.09 to 26.09 (umbrella chart version 3.14.0 → 3.15.0). Releases 25.12, 26.03 and 26.06 were read too. Upgraded components: digital-twin-registry 0.9.0 → 0.13.0, bpdm 6.2.0 → 7.1.0, tractusx-connector 0.11.1 → 0.13.0, bdrs-server-memory 0.5.7 → 0.6.0, sdfactory (alias selfdescription) 2.1.34 → 2.1.35. Three new components were added disabled: item-relationship-service 9.1.0, puris 7.2.0, industry-core-hub 0.5.0. 12 files were changed, including 28 values moves (tractusx-connector renames) across 9 values files. Helm lint, template and kubeconform pass for every values file and overlay, with no unplanned changes. Status: COMPLETE_WITH_BLOCKERS.

**Do before deploying**
1. BPDM (blocker U001): back up the database and meet the BPDM 7.x data prerequisites (headquarter relations, unique site names, script variants).
2. BPDM settings (U002–U008): 80 settings removed upstream have no proven successor, in values.yaml, values-edcs-*, values-prod, values-staging and values-tls. Map them to the bpdm 7.x layout by hand.
3. Connector (U009, S001): set `participant.bpnl` and `participant.contextId` for every tractusx-connector; the TODO markers are in all connector overrides.
4. Connector (S002): check `dcp.sts.div.url` and `dcp.sts.oauth.*` (token_url, client id, secret_alias) in prod and staging. Replace the ssi-dim-wallet-stub in production.
5. Deploy shared environments only with the https overlays (values-tls.yaml), because the default values use plain-HTTP STS endpoints (S003).
6. Review the known issues of 25.12, 26.03 and 26.06 (U016). Check Kubernetes 1.34.1 and PostgreSQL ≥ 15.4.0.

**Can wait**
- The new components (IRS, PURIS, Industry Core Hub) are disabled. Before enabling them, review their upstream default credentials and policy-profile compatibility with connector 0.13.0 (S004, U010, U014, U015).
- The DTR move from Bitnami to Cloudpirates is pending (U011). The Identity Hub chart name is ambiguous, so it was not added (U012).
- Old third-party images and charts (bpdm postgres 15-debian-11, bitnami postgresql, vault, keycloak) are a security debt that already existed (S005).

Not changed on purpose: third-party charts and pinned third-party images, and environment-specific settings (hostnames, IDs, secrets, enabled flags). Products without a Helm chart are only listed.

## What needs a person

### Before you deploy

1. **BPDM 7.x: data migration prerequisites** — *blocker, U001*  
   Known issues of 26.09 for Golden Record BPN Service (chart 6.2.0 -> 7.1.0, app 7.5.0): alternative headquarter relations must be remediated before upgrading (relation direction and ownership flags); site names must be unique per legal entity or the migration fails; non-conforming script variants are deleted on upgrade; v6 writes drop a partner's script variants and mixing v6/v7 is unsupported; a script variant can no longer translate only the address; ultimate owner uniqueness is checked against currently valid relations.  
   ➜ **What to do:** Before deploying, check the existing BPDM database for duplicate site names per legal entity and non-conforming headquarter relations, export script variants you need, and take a database backup. Data migrations are not part of this upgrade.
2. **BPDM 7.x: umbrella values no longer match the chart layout (overrides in values.yaml)** — *high, U002*  
   charts/umbrella/values.yaml sets bpdm settings removed upstream without a proven successor: bpdm.postgres.fullnameOverride, bpdm.postgres.auth.password, bpdm.centralidp.enabled, bpdm.bpdm-gate.applicationConfig.bpdm.datasource.host, bpdm.bpdm-gate.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-pool.applicationConfig.bpdm.datasource.host, bpdm.bpdm-pool.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-orchestrator.postgres.enabled, bpdm.bpdm-orchestrator.applicationConfig.bpdm.datasource.host, bpdm.bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-cleaning-service-dummy.applicationConfig.bpdm.client.orchestrator.provider.issuer-uri. See docs/upgrade/26.09/values-diff/umbrella__bpdm.diff.  
   ➜ **What to do:** Map each listed setting in charts/umbrella/values.yaml to the new bpdm 7.x values layout (see values-diff) or remove it; the secret setting bpdm.postgres.auth.password must be moved, not copied.
3. **BPDM 7.x: overrides in charts/umbrella/values-edcs-dev-ap6.yaml** — *high, U003*  
   Removed upstream, no proven successor: bpdm.postgres.fullnameOverride, bpdm.postgres.image.repository, bpdm.postgres.image.tag, bpdm.postgres.auth.password, bpdm.centralidp.enabled, bpdm.bpdm-gate.applicationConfig.bpdm.datasource.host, bpdm.bpdm-gate.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-pool.applicationConfig.bpdm.datasource.host, bpdm.bpdm-pool.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-orchestrator.postgres.enabled, bpdm.bpdm-orchestrator.applicationConfig.bpdm.datasource.host, bpdm.bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-cleaning-service-dummy.applicationConfig.bpdm.client.orchestrator.provider.issuer-uri. The pinned postgres image tag (third-party image) is not changed.  
   ➜ **What to do:** Move each listed setting in charts/umbrella/values-edcs-dev-ap6.yaml to the bpdm 7.x layout or remove it; do not copy the secret value of bpdm.postgres.auth.password.
4. **BPDM 7.x: overrides in charts/umbrella/values-edcs-prod.yaml** — *high, U004*  
   Removed upstream, no proven successor: bpdm.postgres.fullnameOverride, bpdm.postgres.image.repository, bpdm.postgres.image.tag, bpdm.postgres.auth.password, bpdm.centralidp.enabled, bpdm.bpdm-gate.applicationConfig.bpdm.datasource.host, bpdm.bpdm-gate.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-pool.applicationConfig.bpdm.datasource.host, bpdm.bpdm-pool.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-orchestrator.postgres.enabled, bpdm.bpdm-orchestrator.applicationConfig.bpdm.datasource.host, bpdm.bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-cleaning-service-dummy.applicationConfig.bpdm.client.orchestrator.provider.issuer-uri.  
   ➜ **What to do:** Move each listed setting in charts/umbrella/values-edcs-prod.yaml to the bpdm 7.x layout or remove it; do not copy the secret value of bpdm.postgres.auth.password.
5. **BPDM 7.x: overrides in charts/umbrella/values-edcs-staging.yaml** — *high, U005*  
   Removed upstream, no proven successor: bpdm.postgres.fullnameOverride, bpdm.postgres.image.repository, bpdm.postgres.image.tag, bpdm.postgres.auth.password, bpdm.centralidp.enabled, bpdm.bpdm-gate.applicationConfig.bpdm.datasource.host, bpdm.bpdm-gate.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-pool.applicationConfig.bpdm.datasource.host, bpdm.bpdm-pool.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-orchestrator.postgres.enabled, bpdm.bpdm-orchestrator.applicationConfig.bpdm.datasource.host, bpdm.bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-cleaning-service-dummy.applicationConfig.bpdm.client.orchestrator.provider.issuer-uri.  
   ➜ **What to do:** Move each listed setting in charts/umbrella/values-edcs-staging.yaml to the bpdm 7.x layout or remove it; do not copy the secret value of bpdm.postgres.auth.password.
6. **BPDM 7.x: overrides in charts/umbrella/values-prod.yaml** — *high, U006*  
   Removed upstream, no proven successor: bpdm.postgres.fullnameOverride, bpdm.postgres.image.repository, bpdm.postgres.image.tag, bpdm.postgres.auth.password, bpdm.centralidp.enabled, bpdm.bpdm-gate.applicationConfig.bpdm.datasource.host, bpdm.bpdm-gate.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-pool.applicationConfig.bpdm.datasource.host, bpdm.bpdm-pool.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-orchestrator.postgres.enabled, bpdm.bpdm-orchestrator.applicationConfig.bpdm.datasource.host, bpdm.bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-cleaning-service-dummy.applicationConfig.bpdm.client.orchestrator.provider.issuer-uri.  
   ➜ **What to do:** Move each listed setting in charts/umbrella/values-prod.yaml to the bpdm 7.x layout or remove it; do not copy the secret value of bpdm.postgres.auth.password.
7. **BPDM 7.x: overrides in charts/umbrella/values-staging.yaml** — *high, U007*  
   Removed upstream, no proven successor: bpdm.postgres.fullnameOverride, bpdm.postgres.image.repository, bpdm.postgres.image.tag, bpdm.postgres.auth.password, bpdm.centralidp.enabled, bpdm.bpdm-gate.applicationConfig.bpdm.datasource.host, bpdm.bpdm-gate.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-pool.applicationConfig.bpdm.datasource.host, bpdm.bpdm-pool.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-orchestrator.postgres.enabled, bpdm.bpdm-orchestrator.applicationConfig.bpdm.datasource.host, bpdm.bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-cleaning-service-dummy.applicationConfig.bpdm.client.orchestrator.provider.issuer-uri.  
   ➜ **What to do:** Move each listed setting in charts/umbrella/values-staging.yaml to the bpdm 7.x layout or remove it; do not copy the secret value of bpdm.postgres.auth.password.
8. **BPDM 7.x: overrides in charts/umbrella/values-tls.yaml** — *high, U008*  
   Removed upstream, no proven successor: bpdm.bpdm-gate.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-pool.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-cleaning-service-dummy.applicationConfig.bpdm.client.orchestrator.provider.issuer-uri.  
   ➜ **What to do:** Move each listed setting in charts/umbrella/values-tls.yaml to the bpdm 7.x layout or remove it.
9. **Connector 0.13.0: new required settings and removed catalog settings** — *high, U009*  
   Chart 0.13.0 introduces settings that default to changeme: participant.bpnl, participant.contextId, dcp.sts.oauth.client.id, dcp.sts.oauth.client.secret_alias, dcp.sts.oauth.token_url. Removed without successor upstream: controlplane.catalog.* (enabled, crawler.*), controlplane.endpoints.catalog.* and postgresql.image.tag, postgresql.primary.persistence.enabled, postgresql.readReplicas.persistence.enabled. Proven renames (participant.id -> bpnl, iatp.id -> participant.id, iatp -> dcp, dcp.sts.dim -> div) are applied as migrations. See values-diff/dataspace-connector-bundle__tractusx-connector.diff.  
   ➜ **What to do:** Set participant.bpnl, participant.contextId and the dcp.sts.oauth.* settings for each connector (dataconsumerOne/Two, tx-data-provider and connectorOne-Four in the values-edcs-* files) after review; secret values must come from secret references.
10. **Skipped releases 25.12, 26.03 and 26.06 were included** — *high, U016*  
   The repository is at release 25.09; versions were collected from releases 25.12, 26.03, 26.06 and 26.09. Known issues of those releases: no Identity Wallet is included in releases 25.12 and 26.06 (a commercial bridge was used for testing); BPDM only tested with EDC 0.11.2 (26.06) and base-layer image vulnerabilities (26.03); Identity Hub not tested with a Tractus-X EDC (26.03).  
   ➜ **What to do:** Read the migration notes of releases 25.12, 26.03, 26.06 for the components upgraded here and test the combination before production.

### Can wait

- **Connector 0.13.0 and IRS/PURIS compatibility** — *medium, U010*  
  ➜ Verify policy profile compatibility before enabling item-relationship-service or puris together with connector 0.13.0.
- **Digital Twin Registry: Bitnami to Cloudpirates migration pending** — *medium, U011*  
  ➜ Check the digital-twin-registry 0.13.0 values for the postgresql sub-chart (charts/digital-twin-bundle/values.yaml) before deploying; follow the DTR release notes for the database change.
- **Identity Hub (Holder Wallet / Issuer Service v0.4.1) not added** — *medium, U012*  
  ➜ Decide which Identity Hub charts to add (tractusx-identityhub v0.4.1 / tractusx-issuerservice v0.4.1, persistent or memory variant) and add them disabled to charts/umbrella/Chart.yaml and values.yaml.
- **Industry Core Hub known issues (added disabled)** — *medium, U014*  
  ➜ Review known issues and required values before enabling industry-core-hub.
- **Runtime requirements** — *medium, U017*  
  ➜ Make sure target clusters run Kubernetes 1.34 and databases run PostgreSQL 15.4.0 or higher.
- **New tractusx-connector 0.13.0 setting participant.contextId unset (upstream default 'UUID CHANGEME')** (`charts/umbrella/values.yaml`) — *medium, S001*  
  ➜ Set participant.contextId per connector (or confirm in the tractusx-edc 0.13.0 notes that it is optional) before deploying to staging/prod.
- **STS/DIM client settings must be verified after rename iatp->dcp, dim->div** (`charts/umbrella/values-prod.yaml`) — *medium, S002*  
  ➜ Verify rendered connector config for prod/staging contains real client id, secret alias and token URL; replace the wallet stub in production.
- **Plain-HTTP STS and token endpoints in default values** (`charts/umbrella/values.yaml`) — *medium, S003*  
  ➜ Always deploy shared environments with values-tls.yaml or the https overlays.
- **New components added disabled** (`charts/umbrella/values.yaml`) — *low, S004*  
  ➜ Before enabling, review upstream values for default credentials and set them via secret references.
- **Third-party PostgreSQL image outdated (task focus)** (`charts/umbrella/values.yaml`) — *low, S005*  
  ➜ Plan an update to a maintained postgres image and chart versions; not changed by this upgrade.

### For information

- BDRS chart name in release notes differs from the chart in use — *U013*
- PURIS known issues (added disabled) — *U015*
- Products without Helm chart only listed — *U018*
- Known issues with security relevance — *S006*

<details>
<summary><b>All security findings (6)</b></summary>

| ID | Severity | File | Setting | Finding | Detail | Recommendation |
|---|---|---|---|---|---|---|
| S001 | medium | `charts/umbrella/values.yaml` | `dataconsumerOne/tx-data-provider/dataconsumerTwo.dataspace-connector-bundle.tractusx-connector.participant.contextId` | New tractusx-connector 0.13.0 setting participant.contextId unset (upstream default 'UUID CHANGEME') | The upgrade added a TODO in all connector overrides (values.yaml, values-prod/staging, values-edcs-*, dataspace-connector-bundle/values.yaml) but contextId is not set, so the chart would render the placeholder 'UUID CHANGEME' if the setting is required by the connector. | Set participant.contextId per connector (or confirm in the tractusx-edc 0.13.0 notes that it is optional) before deploying to staging/prod. |
| S002 | medium | `charts/umbrella/values-prod.yaml` | `*.dataspace-connector-bundle.tractusx-connector.dcp.sts.oauth` | STS/DIM client settings must be verified after rename iatp->dcp, dim->div | The migrated dcp.sts.div.url / oauth.token_url / client.id / secret_alias must resolve to real values; upstream 0.13.0 uses changeme defaults for these. Prod values point to ssi-dim-wallet-stub hosts (a stub wallet) in prod/staging overlays. | Verify rendered connector config for prod/staging contains real client id, secret alias and token URL; replace the wallet stub in production. |
| S003 | medium | `charts/umbrella/values.yaml` | `dataconsumerOne/tx-data-provider/dataconsumerTwo...dcp.sts.div.url` | Plain-HTTP STS and token endpoints in default values | dcp.sts.div.url and oauth.token_url use http://ssi-dim-wallet-stub.tx.test (also values-test-data-exchange.yaml, http://ssi-dim-wallet-service). Acceptable for local test fixtures only; values-tls.yaml overrides to https. | Always deploy shared environments with values-tls.yaml or the https overlays. |
| S004 | low | `charts/umbrella/values.yaml` | `item-relationship-service.enabled, puris.enabled, industry-core-hub.enabled` | New components added disabled | All three new components are added with enabled: false and no credentials in the umbrella values. Their upstream defaults (secrets, DB passwords, example API keys) are not overridden and must be reviewed before enabling. | Before enabling, review upstream values for default credentials and set them via secret references. |
| S005 | low | `charts/umbrella/values.yaml` | `bpdm.postgres.image.*` | Third-party PostgreSQL image outdated (task focus) | bpdm 7.1.0 upgrade left the third-party postgres image pinned and unchanged (15-debian-11 per task notes); also bitnami postgresql 15.2.1, vault 0.27.0 and keycloak (centralidp 4.2.1) are old. Bitnami images no longer receive free security updates; release notes list base-layer vulnerabilities in BPDM Docker Hub images (26.03). | Plan an update to a maintained postgres image and chart versions; not changed by this upgrade. |
| S006 | info | `docs/upgrade/26.09/release.json` | `known_issues` | Known issues with security relevance | Releases do not include an Identity Wallet (commercial bridge/stub used for testing); Identity Hub not tested with Tractus-X EDC; IRS not compatible with Saturn policies; DTR Bitnami->Cloudpirates migration pending. | Keep wallet stub out of production; track these issues before enabling IRS or switching wallet. |

</details>

<details>
<summary><b>All open items (18)</b></summary>

| ID | Severity | Component | Item | Detail | What to do | Source |
|---|---|---|---|---|---|---|
| U001 | blocker | bpdm | BPDM 7.x: data migration prerequisites | Known issues of 26.09 for Golden Record BPN Service (chart 6.2.0 -> 7.1.0, app 7.5.0): alternative headquarter relations must be remediated before upgrading (relation direction and ownership flags); site names must be unique per legal entity or the migration fails; non-conforming script variants are deleted on upgrade; v6 writes drop a partner's script variants and mixing v6/v7 is unsupported; a script variant can no longer translate only the address; ultimate owner uniqueness is checked against currently valid relations. | Before deploying, check the existing BPDM database for duplicate site names per legal entity and non-conforming headquarter relations, export script variants you need, and take a database backup. Data migrations are not part of this upgrade. | https://eclipse-tractusx.github.io/blog-changelog/release-26-09/ |
| U002 | high | bpdm | BPDM 7.x: umbrella values no longer match the chart layout (overrides in values.yaml) | charts/umbrella/values.yaml sets bpdm settings removed upstream without a proven successor: bpdm.postgres.fullnameOverride, bpdm.postgres.auth.password, bpdm.centralidp.enabled, bpdm.bpdm-gate.applicationConfig.bpdm.datasource.host, bpdm.bpdm-gate.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-pool.applicationConfig.bpdm.datasource.host, bpdm.bpdm-pool.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-orchestrator.postgres.enabled, bpdm.bpdm-orchestrator.applicationConfig.bpdm.datasource.host, bpdm.bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-cleaning-service-dummy.applicationConfig.bpdm.client.orchestrator.provider.issuer-uri. See docs/upgrade/26.09/values-diff/umbrella__bpdm.diff. | Map each listed setting in charts/umbrella/values.yaml to the new bpdm 7.x values layout (see values-diff) or remove it; the secret setting bpdm.postgres.auth.password must be moved, not copied. | https://eclipse-tractusx.github.io/blog-changelog/release-26-09/ |
| U003 | high | bpdm | BPDM 7.x: overrides in charts/umbrella/values-edcs-dev-ap6.yaml | Removed upstream, no proven successor: bpdm.postgres.fullnameOverride, bpdm.postgres.image.repository, bpdm.postgres.image.tag, bpdm.postgres.auth.password, bpdm.centralidp.enabled, bpdm.bpdm-gate.applicationConfig.bpdm.datasource.host, bpdm.bpdm-gate.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-pool.applicationConfig.bpdm.datasource.host, bpdm.bpdm-pool.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-orchestrator.postgres.enabled, bpdm.bpdm-orchestrator.applicationConfig.bpdm.datasource.host, bpdm.bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-cleaning-service-dummy.applicationConfig.bpdm.client.orchestrator.provider.issuer-uri. The pinned postgres image tag (third-party image) is not changed. | Move each listed setting in charts/umbrella/values-edcs-dev-ap6.yaml to the bpdm 7.x layout or remove it; do not copy the secret value of bpdm.postgres.auth.password. | https://eclipse-tractusx.github.io/blog-changelog/release-26-09/ |
| U004 | high | bpdm | BPDM 7.x: overrides in charts/umbrella/values-edcs-prod.yaml | Removed upstream, no proven successor: bpdm.postgres.fullnameOverride, bpdm.postgres.image.repository, bpdm.postgres.image.tag, bpdm.postgres.auth.password, bpdm.centralidp.enabled, bpdm.bpdm-gate.applicationConfig.bpdm.datasource.host, bpdm.bpdm-gate.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-pool.applicationConfig.bpdm.datasource.host, bpdm.bpdm-pool.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-orchestrator.postgres.enabled, bpdm.bpdm-orchestrator.applicationConfig.bpdm.datasource.host, bpdm.bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-cleaning-service-dummy.applicationConfig.bpdm.client.orchestrator.provider.issuer-uri. | Move each listed setting in charts/umbrella/values-edcs-prod.yaml to the bpdm 7.x layout or remove it; do not copy the secret value of bpdm.postgres.auth.password. | https://eclipse-tractusx.github.io/blog-changelog/release-26-09/ |
| U005 | high | bpdm | BPDM 7.x: overrides in charts/umbrella/values-edcs-staging.yaml | Removed upstream, no proven successor: bpdm.postgres.fullnameOverride, bpdm.postgres.image.repository, bpdm.postgres.image.tag, bpdm.postgres.auth.password, bpdm.centralidp.enabled, bpdm.bpdm-gate.applicationConfig.bpdm.datasource.host, bpdm.bpdm-gate.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-pool.applicationConfig.bpdm.datasource.host, bpdm.bpdm-pool.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-orchestrator.postgres.enabled, bpdm.bpdm-orchestrator.applicationConfig.bpdm.datasource.host, bpdm.bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-cleaning-service-dummy.applicationConfig.bpdm.client.orchestrator.provider.issuer-uri. | Move each listed setting in charts/umbrella/values-edcs-staging.yaml to the bpdm 7.x layout or remove it; do not copy the secret value of bpdm.postgres.auth.password. | https://eclipse-tractusx.github.io/blog-changelog/release-26-09/ |
| U006 | high | bpdm | BPDM 7.x: overrides in charts/umbrella/values-prod.yaml | Removed upstream, no proven successor: bpdm.postgres.fullnameOverride, bpdm.postgres.image.repository, bpdm.postgres.image.tag, bpdm.postgres.auth.password, bpdm.centralidp.enabled, bpdm.bpdm-gate.applicationConfig.bpdm.datasource.host, bpdm.bpdm-gate.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-pool.applicationConfig.bpdm.datasource.host, bpdm.bpdm-pool.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-orchestrator.postgres.enabled, bpdm.bpdm-orchestrator.applicationConfig.bpdm.datasource.host, bpdm.bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-cleaning-service-dummy.applicationConfig.bpdm.client.orchestrator.provider.issuer-uri. | Move each listed setting in charts/umbrella/values-prod.yaml to the bpdm 7.x layout or remove it; do not copy the secret value of bpdm.postgres.auth.password. | https://eclipse-tractusx.github.io/blog-changelog/release-26-09/ |
| U007 | high | bpdm | BPDM 7.x: overrides in charts/umbrella/values-staging.yaml | Removed upstream, no proven successor: bpdm.postgres.fullnameOverride, bpdm.postgres.image.repository, bpdm.postgres.image.tag, bpdm.postgres.auth.password, bpdm.centralidp.enabled, bpdm.bpdm-gate.applicationConfig.bpdm.datasource.host, bpdm.bpdm-gate.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-pool.applicationConfig.bpdm.datasource.host, bpdm.bpdm-pool.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-orchestrator.postgres.enabled, bpdm.bpdm-orchestrator.applicationConfig.bpdm.datasource.host, bpdm.bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-cleaning-service-dummy.applicationConfig.bpdm.client.orchestrator.provider.issuer-uri. | Move each listed setting in charts/umbrella/values-staging.yaml to the bpdm 7.x layout or remove it; do not copy the secret value of bpdm.postgres.auth.password. | https://eclipse-tractusx.github.io/blog-changelog/release-26-09/ |
| U008 | high | bpdm | BPDM 7.x: overrides in charts/umbrella/values-tls.yaml | Removed upstream, no proven successor: bpdm.bpdm-gate.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-pool.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-cleaning-service-dummy.applicationConfig.bpdm.client.orchestrator.provider.issuer-uri. | Move each listed setting in charts/umbrella/values-tls.yaml to the bpdm 7.x layout or remove it. | https://eclipse-tractusx.github.io/blog-changelog/release-26-09/ |
| U009 | high | tractusx-connector | Connector 0.13.0: new required settings and removed catalog settings | Chart 0.13.0 introduces settings that default to changeme: participant.bpnl, participant.contextId, dcp.sts.oauth.client.id, dcp.sts.oauth.client.secret_alias, dcp.sts.oauth.token_url. Removed without successor upstream: controlplane.catalog.* (enabled, crawler.*), controlplane.endpoints.catalog.* and postgresql.image.tag, postgresql.primary.persistence.enabled, postgresql.readReplicas.persistence.enabled. Proven renames (participant.id -> bpnl, iatp.id -> participant.id, iatp -> dcp, dcp.sts.dim -> div) are applied as migrations. See values-diff/dataspace-connector-bundle__tractusx-connector.diff. | Set participant.bpnl, participant.contextId and the dcp.sts.oauth.* settings for each connector (dataconsumerOne/Two, tx-data-provider and connectorOne-Four in the values-edcs-* files) after review; secret values must come from secret references. | https://eclipse-tractusx.github.io/blog-changelog/release-26-09/ |
| U016 | high | umbrella | Skipped releases 25.12, 26.03 and 26.06 were included | The repository is at release 25.09; versions were collected from releases 25.12, 26.03, 26.06 and 26.09. Known issues of those releases: no Identity Wallet is included in releases 25.12 and 26.06 (a commercial bridge was used for testing); BPDM only tested with EDC 0.11.2 (26.06) and base-layer image vulnerabilities (26.03); Identity Hub not tested with a Tractus-X EDC (26.03). | Read the migration notes of releases 25.12, 26.03, 26.06 for the components upgraded here and test the combination before production. | https://eclipse-tractusx.github.io/blog-changelog/release-26-06 |
| U010 | medium | tractusx-connector | Connector 0.13.0 and IRS/PURIS compatibility | IRS 9.1.0 is not compatible with Saturn Connector Policies or later (tested with Connector 0.12.2 and DTR 0.12.0). Release 25.12 states PURIS is not yet integrated with Connector 0.11.x / policy profile CX25.09. Release 26.06 notes that EDC 0.13.0 is not included in that release. | Verify policy profile compatibility before enabling item-relationship-service or puris together with connector 0.13.0. | https://eclipse-tractusx.github.io/blog-changelog/release-26-09/ |
| U011 | medium | digital-twin-registry | Digital Twin Registry: Bitnami to Cloudpirates migration pending | Known issue 26.09 and 26.06: the migration of the DTR chart from Bitnami to Cloudpirates is pending. digital-twin-bundle also uses the Bitnami postgresql 15.2.1 dependency. | Check the digital-twin-registry 0.13.0 values for the postgresql sub-chart (charts/digital-twin-bundle/values.yaml) before deploying; follow the DTR release notes for the database change. | https://eclipse-tractusx.github.io/blog-changelog/release-26-09/ |
| U012 | medium | identity-hub | Identity Hub (Holder Wallet / Issuer Service v0.4.1) not added | Release 26.09 lists Identity Hub charts 'Holder Wallet v0.4.1' and 'Issuer Service v0.4.1'. The Helm repository has tractusx-identityhub, tractusx-identityhub-memory, tractusx-identityhub-bundle, tractusx-issuerservice and tractusx-issuerservice-memory, so no single chart clearly matches. Not added. Known issues: custom_attestation_claims REST API postponed to 26.12; issuer service not integrated with the portal backend; wallet supports only one issuer; CX-0050 membership credential cannot be issued (26.03). | Decide which Identity Hub charts to add (tractusx-identityhub v0.4.1 / tractusx-issuerservice v0.4.1, persistent or memory variant) and add them disabled to charts/umbrella/Chart.yaml and values.yaml. | https://eclipse-tractusx.github.io/blog-changelog/release-26-09/ |
| U014 | medium | industry-core-hub | Industry Core Hub known issues (added disabled) | Release 26.03: Notification API does not work with the Saturn connector (bug #529); notifications cannot be sent from the frontend; DPP consumption can fail if the connector policy is misconfigured. Release 25.12: serialized part can be created with an empty partInstanceId (CXTPM-888). Added disabled with version 0.5.0 (Helm repo lists v0.5.0). | Review known issues and required values before enabling industry-core-hub. | https://eclipse-tractusx.github.io/blog-changelog/release-26-03 |
| U017 | medium | umbrella | Runtime requirements | Release 26.09 was tested with Kubernetes 1.34.1 and PostgreSQL 15.4.0 or higher. | Make sure target clusters run Kubernetes 1.34 and databases run PostgreSQL 15.4.0 or higher. | https://eclipse-tractusx.github.io/blog-changelog/release-26-09/ |
| U013 | info | bdrs-server-memory | BDRS chart name in release notes differs from the chart in use | Release 26.06 writes 'bdrs 0.6.0'; the chart in use is bdrs-server-memory, which has 0.6.0 (appVersion 0.6.0), so it was upgraded to 0.6.0. A newer 0.7.0 exists but is not part of a read release. | Confirm that bdrs-server-memory 0.6.0 is the intended BDRS chart; bdrs-server (persistent) is not used in this repository. | https://eclipse-tractusx.github.io/blog-changelog/release-26-06 |
| U015 | info | puris | PURIS known issues (added disabled) | Release 26.06: KICS and Trivy remain disabled for PURIS. Release 25.12: not integrated with Connector 0.11.x or policy profile CX25.09. Added disabled with version 7.2.0. | Review required values before enabling puris. | https://eclipse-tractusx.github.io/blog-changelog/release-26-06 |
| U018 | info | umbrella | Products without Helm chart only listed | Tractus-X Testlab (v1-alpha3, first alpha, may contain bugs), Tractus-X SDK (v0.8.2), Geometry KIT, Material Accounting KIT and Autonomous Operation and Remote Services KIT have no Helm chart and are not added. | None for the charts; use them separately if needed. | https://eclipse-tractusx.github.io/blog-changelog/release-26-09/ |

</details>

## Checks that were run

| Check | Passed |
|---|---|
| Build every chart with its dependencies | ✅ 7 / 7 |
| Lint every chart | ✅ 8 / 8 |
| Render the umbrella with each values file | ✅ 19 / 19 |
| Validate the rendered Kubernetes files | ✅ 19 / 19 |
| Only planned changes, your settings kept | ✅ yes |
| Security review | 6 finding(s) |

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
<summary><b>Known issues listed in the official 26.09 release notes (27)</b></summary>

- **Tractus-X Testlab:** First alpha version; may contain bugs.
- **Digital Twin Registry:** Migration from Bitnami to Cloudpirates is pending.
- **Golden Record BPN Service:** Alternative headquarter relations must be remediated before upgrading, including relation direction and ownership flags.
- **Golden Record BPN Service:** Site names must be unique per legal entity. The migration fails if duplicates exist.
- **Golden Record BPN Service:** Non-conforming script variants are deleted on upgrade, so export them first if needed.
- **Golden Record BPN Service:** v6 writes drop a partner's script variants, and mixing the two is unsupported.
- **Golden Record BPN Service:** A script variant can no longer translate only the address; the legal name must be transliterated too.
- **Golden Record BPN Service:** Ultimate owner uniqueness is checked against currently valid relations, so future-dated relations can produce multiple owners.
- **Golden Record BPN Service:** Consumers compiling against bpdm-pool-api must adjust (scriptVariants constructor parameter removed).
- **Identity Hub:** A REST API for the custom_attestation_claims table is postponed to 26.12.
- **Item Relationship Service (IRS):** Open issues 1039 and 1041. Not compatible with Saturn Connector Policies or later. Tested with Connector 0.12.2 (jupiter policy profile 24.05) and DTR 0.12.0.
- **Release 26.06 - Golden Record BPN Service:** Only tested over EDC 0.11.2.
- **Release 26.06 - release-wide:** The release does not include an Identity Wallet; a temporary commercial bridge was used for testing.
- **Release 26.06 - release-wide:** End-to-end testing used SSI DIM Middle Layer 2.2.3 (FOSS) which depends on a non-open wallet.
- **Release 26.06 - release-wide:** EDC 0.13.0 is not included and will be published separately.
- **Release 26.06 - PURIS:** KICS and Trivy remain disabled.
- **Release 26.03 - Industry Core Hub:** Notification API doesn't work with the Saturn connector due to bug #529.
- **Release 26.03 - Industry Core Hub:** Notifications can't be sent from the frontend.
- **Release 26.03 - Industry Core Hub:** Digital Product Passport consumption can fail if the connector policy is misconfigured.
- **Release 26.03 - Identity Hub:** Not yet tested with a Tractus-X EDC Connector.
- **Release 26.03 - Identity Hub:** Issuer service is not integrated with the portal backend.
- **Release 26.03 - Identity Hub:** Wallet supports only one issuer.
- **Release 26.03 - Identity Hub:** CX-0050 membership credential cannot be issued.
- **Release 26.03 - BPDM:** Base-layer vulnerabilities in Docker Hub images.
- **Release 25.12 - PURIS:** Not yet integrated with Tractus-X Connector 0.11.x or the new CX25.09 policy profile.
- **Release 25.12 - Industry Core Hub:** A serialized part can be created with an empty partInstanceId (CXTPM-888).
- **Release 25.12 - release-wide:** No Identity Wallet is included.

</details>

## How to use these changes

1. Handle every item under **Before you deploy**.
2. Fill in the new settings listed in `RELEASE-NOTES.md`.
3. Review the changes: `git diff -- charts/`, or apply them elsewhere with `git apply upgrade.patch`.
4. Test in a non-production cluster first.
5. After merging, update the `Release_YY.MM` badge in the repository README to `Release_26.09`.

## Sources

- https://eclipse-tractusx.github.io/blog-changelog/release-26-09/
- https://eclipse-tractusx.github.io/blog-changelog/release-26-06
- https://eclipse-tractusx.github.io/blog-changelog/release-26-03
- https://eclipse-tractusx.github.io/blog-changelog/release-25-12
- https://eclipse-tractusx.github.io/blog-changelog
- https://eclipse-tractusx.github.io/charts/dev/index.yaml
- https://github.com/ARENA2036/tx-umbrella
