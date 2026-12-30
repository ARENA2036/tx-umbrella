# Checks and open items — Tractus-X 26.09 upgrade

⚠️ **Status: `COMPLETE_WITH_BLOCKERS`** — Everything was upgraded and checked, but some items need a person before you deploy.

- All 12 planned upgrade changes and 28 values migrations applied; validation passed (helm lint, template, kubeconform) and preservation check found no unplanned changes.
- Open blocker: BPDM 7.x data migration prerequisites (U003).
- Open high items: 13 bpdm settings per values file removed upstream without a proven successor (U006-U017); tractusx-connector 0.13.0 placeholder settings such as participant.contextId left unset (U010).
- Security review: 1 high finding (S001, participant.contextId unset).
- 12 blocker/high unresolved item(s)
- 1 critical/high security finding(s)

**Nothing was deployed.** The changes were linted, rendered and schema-validated only.

Tractus-X tested release 26.09 on Kubernetes 1.34.1 with PostgreSQL ≥ 15.4.0.

Releases between your baseline and the target, read for their versions: 25.12, 26.03, 26.06.

## Summary from the Release Planner

The charts were upgraded from release 25.09 to 26.09 (the releases 25.12, 26.03 and 26.06 were read too). The upgrade covers 12 planned chart changes. Among them are tractusx-connector 0.13.0, bpdm 7.1.0, digital-twin-registry 0.13.0 and bdrs-server-memory, plus an umbrella version bump. It also adds three new components, disabled: item-relationship-service, puris and industry-core-hub. 28 values migrations were applied across 11 files in 4 charts (12 files changed in total, including the Chart.yaml files). Helm dependency build, lint, template and kubeconform pass for all values files and overlays. No unplanned changes were found, and the patch reverses cleanly. Nothing was deployed.

**Do before deploying**
1. Check existing BPDM data against the 7.x prerequisites (U003). Alternative headquarters need remediation, site names must be unique per legal entity, and non-conforming script variants are deleted on upgrade. Back up the database first.
2. Re-map the removed bpdm settings in `values.yaml`, `values-prod.yaml`, `values-staging.yaml`, `values-edcs-*.yaml` and `values-tls.yaml`. The settings are `bpdm.postgres.*`, `bpdm.bpdm-orchestrator.postgres`, `bpdm.centralidp.enabled` and the `bpdm.*.applicationConfig` datasource and auth-server keys. Compare them with `helm show values bpdm --version 7.1.0`. Postgres now comes from a Cloudpirates subchart, so the old overrides may be ignored.
3. Set real values for the new tractusx-connector 0.13.0 placeholder settings. The settings are `participant.contextId`, `participant.bpnl` and `dcp.sts.oauth.*`. The default `UUID CHANGEME` is otherwise used (S001, U010). Find the places with `grep -rn "TODO(Tractus-X upgrade)" charts/`.
4. After the `dim`→`div` STS key rename, run `helm template` and check the connector's STS URL and secret alias. Use only the https overlays for deployed environments (S005).
5. Check your Kubernetes and PostgreSQL versions against the tested ones, Kubernetes 1.34.1 and PostgreSQL 15.4.0 (U019).
6. Read the connector migration guides for tractusx-edc 0.12 and 0.13 (U005), and the known issues of 25.12, 26.03 and 26.06.

**Can wait**
- DTR 0.13.0 and the connector and DTR bundles still use Bitnami subcharts and `bitnamilegacy` images, which get no security updates. The Cloudpirates migration is pending upstream (U004, S002, S003).
- The new components are disabled. Review their credentials, and note that IRS is not compatible with Saturn policies or later, before enabling any of them (S006).
- Identity Hub / Issuer Service v0.4.1 were not added, because no single chart clearly matches. Decide which charts to add (U001).
- Confirm that bdrs-server-memory is the intended BDRS chart (U002).
- Placeholder and plain-text credentials in the base values are not new. Make sure the prod and staging overlays override them (S004).

Deliberately not changed: third-party images (PostgreSQL, Keycloak and others) and all environment-specific settings (hostnames, IDs, secrets, enabled flags). No removed bpdm setting was dropped without a proven successor, because a person must decide.

## What needs a person

### Before you deploy

1. **BPDM 7.x data migration prerequisites** — *blocker, U003*  
   Alternative headquarter remediation before upgrading; site names must be unique per legal entity; non-conforming script variants are deleted on upgrade. Data migrations are out of scope.  
   ➜ **What to do:** Check existing BPDM data against the known issues of 26.09 before deploying.
2. **BPDM settings removed upstream in charts/umbrella/values.yaml** — *high, U006*  
   bpdm.postgres.* (auth, fullnameOverride, image.repository/tag), bpdm.bpdm-orchestrator.postgres, bpdm.centralidp.enabled and bpdm.*.applicationConfig keys have no proven successor in bpdm 7.1.0 (Postgres moved to the Cloudpirates subchart). See values-diff/summary.json affected_overrides.  
   ➜ **What to do:** Compare these settings with 'helm show values bpdm --version 7.1.0' and re-map them.
3. **BPDM settings removed upstream in charts/umbrella/values-prod.yaml and values-staging.yaml** — *high, U007*  
   Same set of bpdm.postgres.*, bpdm.bpdm-orchestrator.postgres, bpdm.centralidp.enabled and bpdm.*.applicationConfig overrides as in values.yaml (one entry per setting in affected_overrides). The pinned image tag bpdm.postgres.image.tag 15-debian-11 is a third-party image and was not changed.  
   ➜ **What to do:** Re-map the settings per environment file; check the Postgres image and credentials of the new subchart.
4. **BPDM settings removed upstream in charts/umbrella/values-edcs-*.yaml (dev-ap6, staging, prod)** — *high, U008*  
   Same set of removed bpdm overrides in values-edcs-dev-ap6.yaml, values-edcs-staging.yaml and values-edcs-prod.yaml; pinned third-party tag bpdm.postgres.image.tag 15-debian-11 left unchanged.  
   ➜ **What to do:** Re-map the settings in each file; verify the Postgres secret references.
5. **tractusx-connector 0.13.0: new setting(s) with a placeholder default: dcp.sts.oauth.client.id, dcp.sts.oauth.client.secret_alias, dcp.sts.oauth.token_url, participant.bpnl, participant.contextId** — *high, U010*  
   Each place is marked with a TODO(Tractus-X upgrade) comment.  
   ➜ **What to do:** Set a real value for your environments (grep -rn "TODO(Tractus-X upgrade)" charts/).
6. **bpdm 7.1.0: 13 setting(s) in charts/umbrella/values-edcs-dev-ap6.yaml removed upstream without a proven successor** — *high, U011*  
   bpdm.postgres.fullnameOverride, bpdm.postgres.image.repository, bpdm.postgres.image.tag, bpdm.postgres.auth.password, bpdm.centralidp.enabled, bpdm.bpdm-gate.applicationConfig.bpdm.datasource.host, bpdm.bpdm-gate.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-pool.applicationConfig.bpdm.datasource.host, bpdm.bpdm-pool.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-orchestrator.postgres.enabled, bpdm.bpdm-orchestrator.applicationConfig.bpdm.datasource.host, bpdm.bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url …  
   ➜ **What to do:** Map these settings to bpdm 7.1.0 by hand (see docs/upgrade/26.09/values-diff/), or remove them.
7. **bpdm 7.1.0: 13 setting(s) in charts/umbrella/values-edcs-prod.yaml removed upstream without a proven successor** — *high, U012*  
   bpdm.postgres.fullnameOverride, bpdm.postgres.image.repository, bpdm.postgres.image.tag, bpdm.postgres.auth.password, bpdm.centralidp.enabled, bpdm.bpdm-gate.applicationConfig.bpdm.datasource.host, bpdm.bpdm-gate.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-pool.applicationConfig.bpdm.datasource.host, bpdm.bpdm-pool.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-orchestrator.postgres.enabled, bpdm.bpdm-orchestrator.applicationConfig.bpdm.datasource.host, bpdm.bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url …  
   ➜ **What to do:** Map these settings to bpdm 7.1.0 by hand (see docs/upgrade/26.09/values-diff/), or remove them.
8. **bpdm 7.1.0: 13 setting(s) in charts/umbrella/values-edcs-staging.yaml removed upstream without a proven successor** — *high, U013*  
   bpdm.postgres.fullnameOverride, bpdm.postgres.image.repository, bpdm.postgres.image.tag, bpdm.postgres.auth.password, bpdm.centralidp.enabled, bpdm.bpdm-gate.applicationConfig.bpdm.datasource.host, bpdm.bpdm-gate.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-pool.applicationConfig.bpdm.datasource.host, bpdm.bpdm-pool.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-orchestrator.postgres.enabled, bpdm.bpdm-orchestrator.applicationConfig.bpdm.datasource.host, bpdm.bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url …  
   ➜ **What to do:** Map these settings to bpdm 7.1.0 by hand (see docs/upgrade/26.09/values-diff/), or remove them.
9. **bpdm 7.1.0: 13 setting(s) in charts/umbrella/values-prod.yaml removed upstream without a proven successor** — *high, U014*  
   bpdm.postgres.fullnameOverride, bpdm.postgres.image.repository, bpdm.postgres.image.tag, bpdm.postgres.auth.password, bpdm.centralidp.enabled, bpdm.bpdm-gate.applicationConfig.bpdm.datasource.host, bpdm.bpdm-gate.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-pool.applicationConfig.bpdm.datasource.host, bpdm.bpdm-pool.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-orchestrator.postgres.enabled, bpdm.bpdm-orchestrator.applicationConfig.bpdm.datasource.host, bpdm.bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url …  
   ➜ **What to do:** Map these settings to bpdm 7.1.0 by hand (see docs/upgrade/26.09/values-diff/), or remove them.
10. **bpdm 7.1.0: 13 setting(s) in charts/umbrella/values-staging.yaml removed upstream without a proven successor** — *high, U015*  
   bpdm.postgres.fullnameOverride, bpdm.postgres.image.repository, bpdm.postgres.image.tag, bpdm.postgres.auth.password, bpdm.centralidp.enabled, bpdm.bpdm-gate.applicationConfig.bpdm.datasource.host, bpdm.bpdm-gate.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-pool.applicationConfig.bpdm.datasource.host, bpdm.bpdm-pool.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-orchestrator.postgres.enabled, bpdm.bpdm-orchestrator.applicationConfig.bpdm.datasource.host, bpdm.bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url …  
   ➜ **What to do:** Map these settings to bpdm 7.1.0 by hand (see docs/upgrade/26.09/values-diff/), or remove them.
11. **bpdm 7.1.0: 4 setting(s) in charts/umbrella/values-tls.yaml removed upstream without a proven successor** — *high, U016*  
   bpdm.bpdm-gate.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-pool.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-cleaning-service-dummy.applicationConfig.bpdm.client.orchestrator.provider.issuer-uri  
   ➜ **What to do:** Map these settings to bpdm 7.1.0 by hand (see docs/upgrade/26.09/values-diff/), or remove them.
12. **bpdm 7.1.0: 11 setting(s) in charts/umbrella/values.yaml removed upstream without a proven successor** — *high, U017*  
   bpdm.postgres.fullnameOverride, bpdm.postgres.auth.password, bpdm.centralidp.enabled, bpdm.bpdm-gate.applicationConfig.bpdm.datasource.host, bpdm.bpdm-gate.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-pool.applicationConfig.bpdm.datasource.host, bpdm.bpdm-pool.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-orchestrator.postgres.enabled, bpdm.bpdm-orchestrator.applicationConfig.bpdm.datasource.host, bpdm.bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-cleaning-service-dummy.applicationConfig.bpdm.client.orchestrator.provider.issuer-uri  
   ➜ **What to do:** Map these settings to bpdm 7.1.0 by hand (see docs/upgrade/26.09/values-diff/), or remove them.
13. **New required connector setting participant.contextId unset (upstream placeholder 'UUID CHANGEME')** (`charts/umbrella/values-prod.yaml`) — *high, S001*  
   tractusx-connector 0.13.0 adds participant.contextId with upstream default 'UUID CHANGEME'. Only a TODO comment was added in all overlays (values.yaml, values-prod/staging, values-edcs-*, values-edcs-dev-ap6, dataspace-connector-bundle/values.yaml); no value is set, so deployed connectors would start with the placeholder.  
   ➜ **What to do:** Set a unique, non-placeholder participant.contextId per connector in prod/staging overlays before deploying, or confirm from the tractusx-edc 0.13.0 notes that it is optional.

### Can wait

- **Identity Hub chart names not stated in release notes** — *medium, U001*  
  ➜ Decide which Identity Hub / Issuer Service charts (v0.4.1) to add as disabled dependencies in charts/umbrella/Chart.yaml.
- **DTR chart 0.13.0 still depends on Bitnami subcharts** — *medium, U004*  
  ➜ Review image repositories in digital-twin-bundle values.
- **Connector 0.13.0 spans several minor versions** — *medium, U005*  
  ➜ Review connector migration guides of tractusx-edc 0.12 and 0.13.
- **BPDM applicationConfig overrides removed upstream in charts/umbrella/values-tls.yaml** — *medium, U009*  
  ➜ Check the TLS-related applicationConfig keys against the new bpdm values.
- **Digital Twin Registry: Migration from Bitnami to Cloudpirates is pending.** — *medium, U018*  
  ➜ Read this known issue and act on it before deploying.
- **Release tested with Kubernetes 1.34.1, PostgreSQL 15.4.0** — *medium, U019*  
  ➜ Check your clusters and databases against these versions.
- **Third-party database images from bitnamilegacy receive no security updates** (`charts/umbrella/values.yaml`) — *medium, S002*  
  ➜ Plan a migration to maintained PostgreSQL images/charts; verify bpdm.postgres.* and DTR postgres overrides still take effect in the rendered manifests.
- **Bitnami chart repository still used for postgresql dependencies** (`charts/dataspace-connector-bundle/Chart.yaml`) — *medium, S003*  
  ➜ Track the Cloudpirates migration and move to a maintained chart source.
- **Default/placeholder and plain-text credentials in values files** (`charts/umbrella/values.yaml`) — *medium, S004*  
  ➜ Ensure prod/staging overlays override all of these via existing secrets/external secret store; do not deploy with the base values.
- **Plain-HTTP STS and OAuth token endpoints in base values and test overlays** (`charts/umbrella/values.yaml`) — *medium, S005*  
  ➜ Use only the https overlays for deployed environments; verify rendered connector config contains the intended STS URL and secret alias (helm template) after the dim->div rename.
- **New components added disabled** (`charts/umbrella/values.yaml`) — *low, S006*  
  ➜ Review upstream credentials and policy compatibility before enabling any of them.
- **bpdm 7.1.0 upgrade carries destructive migration and auth/db changes** (`charts/umbrella/Chart.yaml`) — *low, S007*  
  ➜ Back up the database and complete the pre-upgrade remediation; verify bpdm credentials/secret references are honored by the new subcharts.

### For information

- BDRS chart name ambiguous — *U002*
- Releases between your baseline and the target were read: 25.12, 26.03, 26.06 — *U020*
- Identity Hub v0.4.1 and known issue — *S008*

<details>
<summary><b>All security findings (8)</b></summary>

| ID | Severity | File | Setting | Finding | Detail | Recommendation |
|---|---|---|---|---|---|---|
| S001 | high | `charts/umbrella/values-prod.yaml` | `dataconsumerOne/tx-data-provider/dataconsumerTwo.*.tractusx-connector (participant.contextId)` | New required connector setting participant.contextId unset (upstream placeholder 'UUID CHANGEME') | tractusx-connector 0.13.0 adds participant.contextId with upstream default 'UUID CHANGEME'. Only a TODO comment was added in all overlays (values.yaml, values-prod/staging, values-edcs-*, values-edcs-dev-ap6, dataspace-connector-bundle/values.yaml); no value is set, so deployed connectors would start with the placeholder. | Set a unique, non-placeholder participant.contextId per connector in prod/staging overlays before deploying, or confirm from the tractusx-edc 0.13.0 notes that it is optional. |
| S002 | medium | `charts/umbrella/values.yaml` | `*.postgresql.image (bitnamilegacy/postgresql, tag 15-debian-11)` | Third-party database images from bitnamilegacy receive no security updates | bitnamilegacy/postgresql 15-debian-11 is used in values.yaml and overlays (prod, staging, edcs-*, adopter-portal-*), and in dataspace-connector-bundle and digital-twin-bundle values. Bitnami legacy images are frozen and unpatched. The upgrade did not change them. digital-twin-registry 0.13.0 and bpdm 7.1.0 changed their database/Keycloak subcharts (Cloudpirates migration pending for DTR), so old bpdm.postgres.* overrides may be ignored upstream and the default image used instead. | Plan a migration to maintained PostgreSQL images/charts; verify bpdm.postgres.* and DTR postgres overrides still take effect in the rendered manifests. |
| S003 | medium | `charts/dataspace-connector-bundle/Chart.yaml` | `dependencies[postgresql].repository` | Bitnami chart repository still used for postgresql dependencies | dataspace-connector-bundle and digital-twin-bundle Chart.yaml reference https://charts.bitnami.com/bitnami, whose catalog is deprecated/unmaintained; the known issue 'Migration from Bitnami to Cloudpirates is pending' for DTR applies. | Track the Cloudpirates migration and move to a maintained chart source. |
| S004 | medium | `charts/umbrella/values.yaml` | `centralidp/sharedidp/portal/bpdm/... clientSecret, password, adminPassword` | Default/placeholder and plain-text credentials in values files | Many settings use 'changeme' or fixed plain-text passwords (e.g. DB passwords, Keycloak admin passwords, clientSecretsAndBpn with fixed client secrets, 'tractusx-umbr3lla!'-style password). Mostly dev/test fixtures, but the same files are the base for prod/staging overlays. Values are not reproduced here. Not introduced by the upgrade. | Ensure prod/staging overlays override all of these via existing secrets/external secret store; do not deploy with the base values. |
| S005 | medium | `charts/umbrella/values.yaml` | `*.tractusx-connector.dcp.sts.div.url / oauth.token_url` | Plain-HTTP STS and OAuth token endpoints in base values and test overlays | Base values.yaml and values-test-data-exchange.yaml use http:// for the STS (dcp.sts.div.url) and oauth token_url of the wallet stub; client secret transport over HTTP. The prod/staging/edcs overlays use https. Also, the key was renamed dim->div; if the 0.13.0 chart expects a different key, the settings fall back to upstream defaults silently. | Use only the https overlays for deployed environments; verify rendered connector config contains the intended STS URL and secret alias (helm template) after the dim->div rename. |
| S006 | low | `charts/umbrella/values.yaml` | `item-relationship-service, puris, industry-core-hub .enabled` | New components added disabled | Confirmed enabled: false in values.yaml for the three new dependencies; they are not rendered. Their upstream default credentials/placeholders were not reviewed because they are inactive. IRS known issue: not compatible with Saturn connector policies or later (connector now 0.13.0). | Review upstream credentials and policy compatibility before enabling any of them. |
| S007 | low | `charts/umbrella/Chart.yaml` | `dependencies[bpdm].version` | bpdm 7.1.0 upgrade carries destructive migration and auth/db changes | Known issues: required remediation of alternative headquarters, unique site names, deletion of non-conforming script variants. Postgres/Keycloak are now Cloudpirates subcharts, so auth settings may differ. | Back up the database and complete the pre-upgrade remediation; verify bpdm credentials/secret references are honored by the new subcharts. |
| S008 | info | `charts/umbrella/Chart.yaml` | `identity-and-trust-bundle` | Identity Hub v0.4.1 and known issue | Identity Hub 26.09 is not consumed via a Helm chart here; the custom_attestation_claims REST API is postponed to 26.12. No change in this repo. | None required. |

</details>

<details>
<summary><b>All open items (20)</b></summary>

| ID | Severity | Component | Item | Detail | What to do | Source |
|---|---|---|---|---|---|---|
| U003 | blocker | bpdm | BPDM 7.x data migration prerequisites | Alternative headquarter remediation before upgrading; site names must be unique per legal entity; non-conforming script variants are deleted on upgrade. Data migrations are out of scope. | Check existing BPDM data against the known issues of 26.09 before deploying. | https://eclipse-tractusx.github.io/blog-changelog/release-26-09/ |
| U006 | high | bpdm | BPDM settings removed upstream in charts/umbrella/values.yaml | bpdm.postgres.* (auth, fullnameOverride, image.repository/tag), bpdm.bpdm-orchestrator.postgres, bpdm.centralidp.enabled and bpdm.*.applicationConfig keys have no proven successor in bpdm 7.1.0 (Postgres moved to the Cloudpirates subchart). See values-diff/summary.json affected_overrides. | Compare these settings with 'helm show values bpdm --version 7.1.0' and re-map them. | internal:upstream-values-diff |
| U007 | high | bpdm | BPDM settings removed upstream in charts/umbrella/values-prod.yaml and values-staging.yaml | Same set of bpdm.postgres.*, bpdm.bpdm-orchestrator.postgres, bpdm.centralidp.enabled and bpdm.*.applicationConfig overrides as in values.yaml (one entry per setting in affected_overrides). The pinned image tag bpdm.postgres.image.tag 15-debian-11 is a third-party image and was not changed. | Re-map the settings per environment file; check the Postgres image and credentials of the new subchart. | internal:upstream-values-diff |
| U008 | high | bpdm | BPDM settings removed upstream in charts/umbrella/values-edcs-*.yaml (dev-ap6, staging, prod) | Same set of removed bpdm overrides in values-edcs-dev-ap6.yaml, values-edcs-staging.yaml and values-edcs-prod.yaml; pinned third-party tag bpdm.postgres.image.tag 15-debian-11 left unchanged. | Re-map the settings in each file; verify the Postgres secret references. | internal:upstream-values-diff |
| U010 | high | tractusx-connector | tractusx-connector 0.13.0: new setting(s) with a placeholder default: dcp.sts.oauth.client.id, dcp.sts.oauth.client.secret_alias, dcp.sts.oauth.token_url, participant.bpnl, participant.contextId | Each place is marked with a TODO(Tractus-X upgrade) comment. | Set a real value for your environments (grep -rn "TODO(Tractus-X upgrade)" charts/). | internal:upstream-values-diff |
| U011 | high | bpdm | bpdm 7.1.0: 13 setting(s) in charts/umbrella/values-edcs-dev-ap6.yaml removed upstream without a proven successor | bpdm.postgres.fullnameOverride, bpdm.postgres.image.repository, bpdm.postgres.image.tag, bpdm.postgres.auth.password, bpdm.centralidp.enabled, bpdm.bpdm-gate.applicationConfig.bpdm.datasource.host, bpdm.bpdm-gate.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-pool.applicationConfig.bpdm.datasource.host, bpdm.bpdm-pool.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-orchestrator.postgres.enabled, bpdm.bpdm-orchestrator.applicationConfig.bpdm.datasource.host, bpdm.bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url … | Map these settings to bpdm 7.1.0 by hand (see docs/upgrade/26.09/values-diff/), or remove them. | internal:upstream-values-diff |
| U012 | high | bpdm | bpdm 7.1.0: 13 setting(s) in charts/umbrella/values-edcs-prod.yaml removed upstream without a proven successor | bpdm.postgres.fullnameOverride, bpdm.postgres.image.repository, bpdm.postgres.image.tag, bpdm.postgres.auth.password, bpdm.centralidp.enabled, bpdm.bpdm-gate.applicationConfig.bpdm.datasource.host, bpdm.bpdm-gate.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-pool.applicationConfig.bpdm.datasource.host, bpdm.bpdm-pool.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-orchestrator.postgres.enabled, bpdm.bpdm-orchestrator.applicationConfig.bpdm.datasource.host, bpdm.bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url … | Map these settings to bpdm 7.1.0 by hand (see docs/upgrade/26.09/values-diff/), or remove them. | internal:upstream-values-diff |
| U013 | high | bpdm | bpdm 7.1.0: 13 setting(s) in charts/umbrella/values-edcs-staging.yaml removed upstream without a proven successor | bpdm.postgres.fullnameOverride, bpdm.postgres.image.repository, bpdm.postgres.image.tag, bpdm.postgres.auth.password, bpdm.centralidp.enabled, bpdm.bpdm-gate.applicationConfig.bpdm.datasource.host, bpdm.bpdm-gate.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-pool.applicationConfig.bpdm.datasource.host, bpdm.bpdm-pool.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-orchestrator.postgres.enabled, bpdm.bpdm-orchestrator.applicationConfig.bpdm.datasource.host, bpdm.bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url … | Map these settings to bpdm 7.1.0 by hand (see docs/upgrade/26.09/values-diff/), or remove them. | internal:upstream-values-diff |
| U014 | high | bpdm | bpdm 7.1.0: 13 setting(s) in charts/umbrella/values-prod.yaml removed upstream without a proven successor | bpdm.postgres.fullnameOverride, bpdm.postgres.image.repository, bpdm.postgres.image.tag, bpdm.postgres.auth.password, bpdm.centralidp.enabled, bpdm.bpdm-gate.applicationConfig.bpdm.datasource.host, bpdm.bpdm-gate.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-pool.applicationConfig.bpdm.datasource.host, bpdm.bpdm-pool.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-orchestrator.postgres.enabled, bpdm.bpdm-orchestrator.applicationConfig.bpdm.datasource.host, bpdm.bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url … | Map these settings to bpdm 7.1.0 by hand (see docs/upgrade/26.09/values-diff/), or remove them. | internal:upstream-values-diff |
| U015 | high | bpdm | bpdm 7.1.0: 13 setting(s) in charts/umbrella/values-staging.yaml removed upstream without a proven successor | bpdm.postgres.fullnameOverride, bpdm.postgres.image.repository, bpdm.postgres.image.tag, bpdm.postgres.auth.password, bpdm.centralidp.enabled, bpdm.bpdm-gate.applicationConfig.bpdm.datasource.host, bpdm.bpdm-gate.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-pool.applicationConfig.bpdm.datasource.host, bpdm.bpdm-pool.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-orchestrator.postgres.enabled, bpdm.bpdm-orchestrator.applicationConfig.bpdm.datasource.host, bpdm.bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url … | Map these settings to bpdm 7.1.0 by hand (see docs/upgrade/26.09/values-diff/), or remove them. | internal:upstream-values-diff |
| U016 | high | bpdm | bpdm 7.1.0: 4 setting(s) in charts/umbrella/values-tls.yaml removed upstream without a proven successor | bpdm.bpdm-gate.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-pool.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-cleaning-service-dummy.applicationConfig.bpdm.client.orchestrator.provider.issuer-uri | Map these settings to bpdm 7.1.0 by hand (see docs/upgrade/26.09/values-diff/), or remove them. | internal:upstream-values-diff |
| U017 | high | bpdm | bpdm 7.1.0: 11 setting(s) in charts/umbrella/values.yaml removed upstream without a proven successor | bpdm.postgres.fullnameOverride, bpdm.postgres.auth.password, bpdm.centralidp.enabled, bpdm.bpdm-gate.applicationConfig.bpdm.datasource.host, bpdm.bpdm-gate.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-pool.applicationConfig.bpdm.datasource.host, bpdm.bpdm-pool.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-orchestrator.postgres.enabled, bpdm.bpdm-orchestrator.applicationConfig.bpdm.datasource.host, bpdm.bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url, bpdm.bpdm-cleaning-service-dummy.applicationConfig.bpdm.client.orchestrator.provider.issuer-uri | Map these settings to bpdm 7.1.0 by hand (see docs/upgrade/26.09/values-diff/), or remove them. | internal:upstream-values-diff |
| U001 | medium | tractusx-identityhub | Identity Hub chart names not stated in release notes | 26.09 lists Holder Wallet v0.4.1 and Issuer Service v0.4.1. The repository has tractusx-identityhub, tractusx-identityhub-memory, tractusx-identityhub-bundle, tractusx-issuerservice and tractusx-issuerservice-memory, so no single chart clearly matches. Not added. | Decide which Identity Hub / Issuer Service charts (v0.4.1) to add as disabled dependencies in charts/umbrella/Chart.yaml. | https://eclipse-tractusx.github.io/blog-changelog/release-26-09/ |
| U004 | medium | digital-twin-registry | DTR chart 0.13.0 still depends on Bitnami subcharts | Release notes: migration from Bitnami to Cloudpirates is pending. Bitnami images may need bitnamilegacy repositories (no security updates). | Review image repositories in digital-twin-bundle values. | https://eclipse-tractusx.github.io/blog-changelog/release-26-09/ |
| U005 | medium | tractusx-connector | Connector 0.13.0 spans several minor versions | The jump from 0.11.1 to 0.13.0 may change settings; see the values migration summary. IRS is not compatible with Saturn policies or later (only relevant if IRS is enabled). | Review connector migration guides of tractusx-edc 0.12 and 0.13. | https://eclipse-tractusx.github.io/blog-changelog/release-26-09/ |
| U009 | medium | bpdm | BPDM applicationConfig overrides removed upstream in charts/umbrella/values-tls.yaml | bpdm.bpdm-cleaning-service-dummy, bpdm-gate, bpdm-orchestrator and bpdm-pool applicationConfig keys in values-tls.yaml have no proven successor in 7.1.0. | Check the TLS-related applicationConfig keys against the new bpdm values. | internal:upstream-values-diff |
| U018 | medium | Digital Twin Registry | Digital Twin Registry: Migration from Bitnami to Cloudpirates is pending. | Migration from Bitnami to Cloudpirates is pending. | Read this known issue and act on it before deploying. | https://eclipse-tractusx.github.io/blog-changelog/release-26-09/ |
| U019 | medium | runtime | Release tested with Kubernetes 1.34.1, PostgreSQL 15.4.0 | Runtime used in the release's end-to-end test. | Check your clusters and databases against these versions. | https://eclipse-tractusx.github.io/blog-changelog/release-26-09/ |
| U002 | info | bdrs-server-memory | BDRS chart name ambiguous | 26.06 writes 'bdrs: 0.6.0'. The repository has bdrs-server and bdrs-server-memory at 0.6.0; the in-use bdrs-server-memory was bumped. | Confirm bdrs-server-memory is the intended chart. | https://eclipse-tractusx.github.io/blog-changelog/release-26-06 |
| U020 | info | release | Releases between your baseline and the target were read: 25.12, 26.03, 26.06 | Their versions are included; read their known issues too. | Read the known issues of these releases for the components you use. | https://eclipse-tractusx.github.io/blog-changelog/release-26-09/ |

</details>

## Checks that were run

| Check | Passed |
|---|---|
| Build every chart with its dependencies | ✅ 7 / 7 |
| Lint every chart | ✅ 8 / 8 |
| Render the umbrella with each values file | ✅ 19 / 19 |
| Validate the rendered Kubernetes files | ✅ 19 / 19 |
| Only planned changes, your settings kept | ✅ yes |
| Security review | 8 finding(s) |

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
<summary><b>Known issues listed in the official 26.09 release notes (10)</b></summary>

- **Tractus-X Testlab:** First alpha version; may contain bugs.
- **Digital Twin Registry:** Migration from Bitnami to Cloudpirates is pending.
- **BPN Service (BPDM):** Alternative headquarter remediation is required before upgrading, including re-creating relations and clearing ownership flags on alternative entities.
- **BPN Service (BPDM):** Site names must be unique per legal entity; the migration fails if duplicates exist.
- **BPN Service (BPDM):** Non-conforming script variants are deleted on upgrade, so export them first if needed.
- **BPN Service (BPDM):** A v6 write drops a partner's script variants, and mixing v6 writes with script variants is unsupported.
- **Identity Hub:** The REST API for the custom_attestation_claims table is postponed to 26.12.
- **IRS:** Open issues 1039 and 1041.
- **IRS:** Not compatible with Saturn Connector Policies or later.
- **IRS:** Tested with Connector 0.12.2 (jupiter policy profile 24.05) and DTR 0.12.0.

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
- https://eclipse-tractusx.github.io/charts/dev/index.yaml
- https://github.com/ARENA2036/tx-umbrella
