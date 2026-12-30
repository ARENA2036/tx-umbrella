# Release notes — Tractus-X 26.12

| | |
|---|---|
| From | 25.09 |
| To | **26.12** |
| Official release notes | https://eclipse-tractusx.github.io/blog-changelog/release-26-12/ |
| Generated | 2026-12-30 11:42 UTC |

This document lists only **what changed with the release** and **what changed in your values files**. Checks, security findings and open items are in `CHECKS.md` next to this file.

## 1 · Release changes

**4 component(s)** moved to the versions of release 26.12; **1** not applied (bdrs-server-memory).

```mermaid
flowchart LR
    subgraph BEFORE["Before · 25.09"]
        direction TB
        b_bpdm["Golden Record Business Partner Number (BPN) Service<br/>6.2.0"]
        b_digital_twin_registry["Digital Twin Registry<br/>0.9.0"]
        b_tractusx_connector["Tractus-X Connector (Eclipse Dataspace Components Connector)<br/>0.11.1"]
        b_sdfactory["Self Description (SD) Factory<br/>2.1.34"]
        b_bdrs_server_memory["bdrs-server-memory<br/>0.5.7"]
    end
    subgraph AFTER["After · 26.12"]
        direction TB
        a_bpdm["Golden Record Business Partner Number (BPN) Service<br/><b>7.2.0</b>"]
        a_digital_twin_registry["Digital Twin Registry<br/><b>0.13.0</b>"]
        a_tractusx_connector["Tractus-X Connector (Eclipse Dataspace Components Connector)<br/><b>0.13.0</b>"]
        a_sdfactory["Self Description (SD) Factory<br/><b>2.1.35</b>"]
        a_bdrs_server_memory["bdrs-server-memory<br/><b>0.6.0</b>"]
    end
    b_bpdm -->|"updated"| a_bpdm
    style a_bpdm fill:#e6f4ea,stroke:#2e7d32
    b_digital_twin_registry -->|"updated"| a_digital_twin_registry
    style a_digital_twin_registry fill:#e6f4ea,stroke:#2e7d32
    b_tractusx_connector -->|"updated"| a_tractusx_connector
    style a_tractusx_connector fill:#e6f4ea,stroke:#2e7d32
    b_sdfactory -->|"updated"| a_sdfactory
    style a_sdfactory fill:#e6f4ea,stroke:#2e7d32
    b_bdrs_server_memory -->|"unresolved"| a_bdrs_server_memory
    style a_bdrs_server_memory fill:#fdecea,stroke:#c62828
```

| Component | Chart | File | Before | After | App version | Status | Source |
|---|---|---|---|---|---|---|---|
| Golden Record Business Partner Number (BPN) Service | `bpdm` | `charts/umbrella/Chart.yaml` | 6.2.0 | **7.2.0** | 7.6.0 | applied | https://eclipse-tractusx.github.io/blog-changelog/release-26-12/ |
| Digital Twin Registry | `digital-twin-registry` | `charts/digital-twin-bundle/Chart.yaml` | 0.9.0 | **0.13.0** | 0.13.0 | applied | https://eclipse-tractusx.github.io/blog-changelog/release-26-09 |
| Tractus-X Connector (Eclipse Dataspace Components Connector) | `tractusx-connector` | `charts/dataspace-connector-bundle/Chart.yaml` | 0.11.1 | **0.13.0** | 0.13.0 | applied | https://eclipse-tractusx.github.io/blog-changelog/release-26-09 |
| Self Description (SD) Factory | `sdfactory` | `charts/umbrella/Chart.yaml` | 2.1.34 | **2.1.35** | 2.1.26 | applied | https://eclipse-tractusx.github.io/blog-changelog/release-25-12 |
| bdrs-server-memory | `bdrs-server-memory` | `charts/umbrella/Chart.yaml` | 0.5.7 | **0.6.0** | — | unresolved | https://eclipse-tractusx.github.io/blog-changelog/release-26-06 |

The umbrella chart version (`charts/umbrella/Chart.yaml`) moved from 3.14.0 to **3.15.0** (applied).

### New components added (disabled)

| Component | File | Added |
|---|---|---|
| puris | `charts/umbrella/Chart.yaml` | `dependencies[puris]` (applied) |
| puris | `charts/umbrella/values.yaml` | `puris.enabled` (applied) |
| item-relationship-service | `charts/umbrella/Chart.yaml` | `dependencies[item-relationship-service]` (applied) |
| item-relationship-service | `charts/umbrella/values.yaml` | `item-relationship-service.enabled` (applied) |
| industry-core-hub | `charts/umbrella/Chart.yaml` | `dependencies[industry-core-hub]` (applied) |
| industry-core-hub | `charts/umbrella/values.yaml` | `industry-core-hub.enabled` (applied) |
| tractusx-identityhub | `charts/umbrella/Chart.yaml` | `dependencies[tractusx-identityhub]` (applied) |
| tractusx-identityhub | `charts/umbrella/values.yaml` | `tractusx-identityhub.enabled` (applied) |
| tractusx-issuerservice | `charts/umbrella/Chart.yaml` | `dependencies[tractusx-issuerservice]` (applied) |
| tractusx-issuerservice | `charts/umbrella/values.yaml` | `tractusx-issuerservice.enabled` (applied) |

<details>
<summary><b>Also in release 26.12, not added - no Helm chart, chart unclear, or adding switched off (3)</b></summary>

| Component | Helm chart | Section |
|---|---|---|
| Tractus-X Software Development Kit (SDK) | no Helm chart | Updated |
| Tractus-X Testlab | no Helm chart | Updated |
| BPN DID Resolution Service (BDRS) | bdrs 0.6.0 | Updated |

</details>


## 2 · Changes in your values files

**9 values file(s)** changed. **28 block(s)** of settings were moved to new names — your own values (addresses, IDs, secrets) were kept, only the setting names changed.

### Tractus-X Connector (Eclipse Dataspace Components Connector) 0.11.1 → 0.13.0: renamed settings

```mermaid
flowchart LR
    o_iatp_id["iatp.id"] --> n_participant_id["participant.id"]
    style n_participant_id fill:#e6f4ea,stroke:#2e7d32
    o_iatp_sts_dim_url["iatp.sts.dim.url"] --> n_dcp_sts_div_url["dcp.sts.div.url"]
    style n_dcp_sts_div_url fill:#e6f4ea,stroke:#2e7d32
    o_iatp_sts_oauth_client_id["iatp.sts.oauth.client.id"] --> n_dcp_sts_oauth_client_id["dcp.sts.oauth.client.id"]
    style n_dcp_sts_oauth_client_id fill:#e6f4ea,stroke:#2e7d32
    o_iatp_sts_oauth_client_secret_alias["iatp.sts.oauth.client.secret_alias"] --> n_dcp_sts_oauth_client_secret_alias["dcp.sts.oauth.client.secret_alias"]
    style n_dcp_sts_oauth_client_secret_alias fill:#e6f4ea,stroke:#2e7d32
    o_iatp_sts_oauth_token_url["iatp.sts.oauth.token_url"] --> n_dcp_sts_oauth_token_url["dcp.sts.oauth.token_url"]
    style n_dcp_sts_oauth_token_url fill:#e6f4ea,stroke:#2e7d32
    o_iatp_trustedIssuers["iatp.trustedIssuers"] --> n_dcp_trustedIssuers["dcp.trustedIssuers"]
    style n_dcp_trustedIssuers fill:#e6f4ea,stroke:#2e7d32
    o_participant_id["participant.id"] --> n_participant_bpnl["participant.bpnl"]
    style n_participant_bpnl fill:#e6f4ea,stroke:#2e7d32
```

| Old setting (your value was here) | New setting (your value is now here) |
|---|---|
| `iatp.id` | `participant.id` |
| `iatp.sts.dim.url` | `dcp.sts.div.url` |
| `iatp.sts.oauth.client.id` | `dcp.sts.oauth.client.id` |
| `iatp.sts.oauth.client.secret_alias` | `dcp.sts.oauth.client.secret_alias` |
| `iatp.sts.oauth.token_url` | `dcp.sts.oauth.token_url` |
| `iatp.trustedIssuers` | `dcp.trustedIssuers` |
| `participant.id` | `participant.bpnl` |

Why the new names are certain (proof from the new chart):

- `participant.id` → `participant.bpnl`: upstream description of 'participant.id' changed ('BPN Number' -> 'Participant Id, resp. the Decentralized IDentifier (DID) of the connector'); 'participant.bpnl' now carries 'BPNL Number'
- `iatp.id` → `participant.id`: upstream description of 'iatp.id' ('Decentralized IDentifier (DID) of the connector') is now on 'participant.id' ('Participant Id, resp. the Decentralized IDentifier (DID) of the connector')
- `iatp` → `dcp`: 4 keys keep their sub-path under 'dcp'
- `dcp.sts.dim` → `dcp.sts.div`: identical upstream description: 'URL where connectors can request SI tokens'

### Changes per values file

| Values file | Blocks moved | Other changes | Lines + / − | Where in the file |
|---|---|---|---|---|
| `charts/dataspace-connector-bundle/values.yaml` | 1 | 0 | 7 / 6 | tractusx-connector |
| `charts/umbrella/values-edcs-dev-ap6.yaml` | 7 | 0 | 28 / 21 | connectorFour, connectorOne, connectorThree, connectorTwo, dataconsumerOne, dataconsumerTwo, tx-data-provider |
| `charts/umbrella/values-edcs-prod.yaml` | 3 | 0 | 12 / 9 | dataconsumerOne, dataconsumerTwo, tx-data-provider |
| `charts/umbrella/values-edcs-staging.yaml` | 3 | 0 | 12 / 9 | dataconsumerOne, dataconsumerTwo, tx-data-provider |
| `charts/umbrella/values-prod.yaml` | 3 | 0 | 12 / 9 | dataconsumerOne, dataconsumerTwo, tx-data-provider |
| `charts/umbrella/values-staging.yaml` | 3 | 0 | 12 / 9 | dataconsumerOne, dataconsumerTwo, tx-data-provider |
| `charts/umbrella/values-tls.yaml` | 3 | 0 | 6 / 6 | dataconsumerOne, dataconsumerTwo, tx-data-provider |
| `charts/umbrella/values.yaml` | 3 | 0 | 24 / 9 | dataconsumerOne, dataconsumerTwo, tx-data-provider |
| `charts/values-test-data-exchange.yaml` | 2 | 0 | 6 / 4 | dataconsumerOne, tx-data-provider |

<details>
<summary><b>Every moved block (28)</b></summary>

| ID | File | Where | Steps | Status |
|---|---|---|---|---|
| M001 | `charts/dataspace-connector-bundle/values.yaml` | `tractusx-connector` | participant.id → bpnl; iatp.id → participant.id; iatp → dcp; dcp.sts.dim → div; TODO note | applied |
| M002 | `charts/umbrella/values-edcs-dev-ap6.yaml` | `connectorOne.dataspace-connector-bundle.tractusx-connector` | participant.id → bpnl; iatp.id → participant.id; iatp → dcp; dcp.sts.dim → div; TODO note | applied |
| M003 | `charts/umbrella/values-edcs-dev-ap6.yaml` | `connectorTwo.dataspace-connector-bundle.tractusx-connector` | participant.id → bpnl; iatp.id → participant.id; iatp → dcp; dcp.sts.dim → div; TODO note | applied |
| M004 | `charts/umbrella/values-edcs-dev-ap6.yaml` | `connectorThree.dataspace-connector-bundle.tractusx-connector` | participant.id → bpnl; iatp.id → participant.id; iatp → dcp; dcp.sts.dim → div; TODO note | applied |
| M005 | `charts/umbrella/values-edcs-dev-ap6.yaml` | `connectorFour.dataspace-connector-bundle.tractusx-connector` | participant.id → bpnl; iatp.id → participant.id; iatp → dcp; dcp.sts.dim → div; TODO note | applied |
| M006 | `charts/umbrella/values-edcs-dev-ap6.yaml` | `dataconsumerOne.dataspace-connector-bundle.tractusx-connector` | participant.id → bpnl; iatp.id → participant.id; iatp → dcp; dcp.sts.dim → div; TODO note | applied |
| M007 | `charts/umbrella/values-edcs-dev-ap6.yaml` | `tx-data-provider.dataspace-connector-bundle.tractusx-connector` | participant.id → bpnl; iatp.id → participant.id; iatp → dcp; dcp.sts.dim → div; TODO note | applied |
| M008 | `charts/umbrella/values-edcs-dev-ap6.yaml` | `dataconsumerTwo.dataspace-connector-bundle.tractusx-connector` | participant.id → bpnl; iatp.id → participant.id; iatp → dcp; dcp.sts.dim → div; TODO note | applied |
| M009 | `charts/umbrella/values-edcs-prod.yaml` | `dataconsumerOne.dataspace-connector-bundle.tractusx-connector` | participant.id → bpnl; iatp.id → participant.id; iatp → dcp; dcp.sts.dim → div; TODO note | applied |
| M010 | `charts/umbrella/values-edcs-prod.yaml` | `tx-data-provider.dataspace-connector-bundle.tractusx-connector` | participant.id → bpnl; iatp.id → participant.id; iatp → dcp; dcp.sts.dim → div; TODO note | applied |
| M011 | `charts/umbrella/values-edcs-prod.yaml` | `dataconsumerTwo.dataspace-connector-bundle.tractusx-connector` | participant.id → bpnl; iatp.id → participant.id; iatp → dcp; dcp.sts.dim → div; TODO note | applied |
| M012 | `charts/umbrella/values-edcs-staging.yaml` | `dataconsumerOne.dataspace-connector-bundle.tractusx-connector` | participant.id → bpnl; iatp.id → participant.id; iatp → dcp; dcp.sts.dim → div; TODO note | applied |
| M013 | `charts/umbrella/values-edcs-staging.yaml` | `tx-data-provider.dataspace-connector-bundle.tractusx-connector` | participant.id → bpnl; iatp.id → participant.id; iatp → dcp; dcp.sts.dim → div; TODO note | applied |
| M014 | `charts/umbrella/values-edcs-staging.yaml` | `dataconsumerTwo.dataspace-connector-bundle.tractusx-connector` | participant.id → bpnl; iatp.id → participant.id; iatp → dcp; dcp.sts.dim → div; TODO note | applied |
| M015 | `charts/umbrella/values-prod.yaml` | `dataconsumerOne.dataspace-connector-bundle.tractusx-connector` | participant.id → bpnl; iatp.id → participant.id; iatp → dcp; dcp.sts.dim → div; TODO note | applied |
| M016 | `charts/umbrella/values-prod.yaml` | `tx-data-provider.dataspace-connector-bundle.tractusx-connector` | participant.id → bpnl; iatp.id → participant.id; iatp → dcp; dcp.sts.dim → div; TODO note | applied |
| M017 | `charts/umbrella/values-prod.yaml` | `dataconsumerTwo.dataspace-connector-bundle.tractusx-connector` | participant.id → bpnl; iatp.id → participant.id; iatp → dcp; dcp.sts.dim → div; TODO note | applied |
| M018 | `charts/umbrella/values-staging.yaml` | `dataconsumerOne.dataspace-connector-bundle.tractusx-connector` | participant.id → bpnl; iatp.id → participant.id; iatp → dcp; dcp.sts.dim → div; TODO note | applied |
| M019 | `charts/umbrella/values-staging.yaml` | `tx-data-provider.dataspace-connector-bundle.tractusx-connector` | participant.id → bpnl; iatp.id → participant.id; iatp → dcp; dcp.sts.dim → div; TODO note | applied |
| M020 | `charts/umbrella/values-staging.yaml` | `dataconsumerTwo.dataspace-connector-bundle.tractusx-connector` | participant.id → bpnl; iatp.id → participant.id; iatp → dcp; dcp.sts.dim → div; TODO note | applied |
| M021 | `charts/umbrella/values-tls.yaml` | `dataconsumerOne.dataspace-connector-bundle.tractusx-connector` | iatp → dcp; dcp.sts.dim → div | applied |
| M022 | `charts/umbrella/values-tls.yaml` | `tx-data-provider.dataspace-connector-bundle.tractusx-connector` | iatp → dcp; dcp.sts.dim → div | applied |
| M023 | `charts/umbrella/values-tls.yaml` | `dataconsumerTwo.dataspace-connector-bundle.tractusx-connector` | iatp → dcp; dcp.sts.dim → div | applied |
| M024 | `charts/umbrella/values.yaml` | `dataconsumerOne.dataspace-connector-bundle.tractusx-connector` | participant.id → bpnl; iatp.id → participant.id; iatp → dcp; dcp.sts.dim → div; TODO note | applied |
| M025 | `charts/umbrella/values.yaml` | `tx-data-provider.dataspace-connector-bundle.tractusx-connector` | participant.id → bpnl; iatp.id → participant.id; iatp → dcp; dcp.sts.dim → div; TODO note | applied |
| M026 | `charts/umbrella/values.yaml` | `dataconsumerTwo.dataspace-connector-bundle.tractusx-connector` | participant.id → bpnl; iatp.id → participant.id; iatp → dcp; dcp.sts.dim → div; TODO note | applied |
| M027 | `charts/values-test-data-exchange.yaml` | `dataconsumerOne.dataspace-connector-bundle.tractusx-connector` | iatp.id → participant.id; iatp → dcp; dcp.sts.dim → div | applied |
| M028 | `charts/values-test-data-exchange.yaml` | `tx-data-provider.dataspace-connector-bundle.tractusx-connector` | iatp.id → participant.id; iatp → dcp; dcp.sts.dim → div | applied |

</details>

### New settings to fill in (23)

The new version adds settings without a value for your setup. A `# TODO(Tractus-X upgrade)` comment marks each place (`grep -rn "TODO(Tractus-X upgrade)" charts/`).

| File | Line | Note |
|---|---|---|
| `charts/dataspace-connector-bundle/values.yaml` | 61 | tractusx-connector 0.13.0 adds 'participant.contextId' (upstream default 'UUID CHANGEME') - set it if your setup needs it |
| `charts/umbrella/values-edcs-dev-ap6.yaml` | 1197 | tractusx-connector 0.13.0 adds 'participant.contextId' (upstream default 'UUID CHANGEME') - set it if your setup needs it |
| `charts/umbrella/values-edcs-dev-ap6.yaml` | 1369 | tractusx-connector 0.13.0 adds 'participant.contextId' (upstream default 'UUID CHANGEME') - set it if your setup needs it |
| `charts/umbrella/values-edcs-dev-ap6.yaml` | 1541 | tractusx-connector 0.13.0 adds 'participant.contextId' (upstream default 'UUID CHANGEME') - set it if your setup needs it |
| `charts/umbrella/values-edcs-dev-ap6.yaml` | 1713 | tractusx-connector 0.13.0 adds 'participant.contextId' (upstream default 'UUID CHANGEME') - set it if your setup needs it |
| `charts/umbrella/values-edcs-dev-ap6.yaml` | 2221 | tractusx-connector 0.13.0 adds 'participant.contextId' (upstream default 'UUID CHANGEME') - set it if your setup needs it |
| `charts/umbrella/values-edcs-dev-ap6.yaml` | 2317 | tractusx-connector 0.13.0 adds 'participant.contextId' (upstream default 'UUID CHANGEME') - set it if your setup needs it |
| `charts/umbrella/values-edcs-dev-ap6.yaml` | 2490 | tractusx-connector 0.13.0 adds 'participant.contextId' (upstream default 'UUID CHANGEME') - set it if your setup needs it |
| `charts/umbrella/values-edcs-prod.yaml` | 1192 | tractusx-connector 0.13.0 adds 'participant.contextId' (upstream default 'UUID CHANGEME') - set it if your setup needs it |
| `charts/umbrella/values-edcs-prod.yaml` | 1288 | tractusx-connector 0.13.0 adds 'participant.contextId' (upstream default 'UUID CHANGEME') - set it if your setup needs it |
| `charts/umbrella/values-edcs-prod.yaml` | 1461 | tractusx-connector 0.13.0 adds 'participant.contextId' (upstream default 'UUID CHANGEME') - set it if your setup needs it |
| `charts/umbrella/values-edcs-staging.yaml` | 1190 | tractusx-connector 0.13.0 adds 'participant.contextId' (upstream default 'UUID CHANGEME') - set it if your setup needs it |
| `charts/umbrella/values-edcs-staging.yaml` | 1286 | tractusx-connector 0.13.0 adds 'participant.contextId' (upstream default 'UUID CHANGEME') - set it if your setup needs it |
| `charts/umbrella/values-edcs-staging.yaml` | 1459 | tractusx-connector 0.13.0 adds 'participant.contextId' (upstream default 'UUID CHANGEME') - set it if your setup needs it |
| `charts/umbrella/values-prod.yaml` | 1194 | tractusx-connector 0.13.0 adds 'participant.contextId' (upstream default 'UUID CHANGEME') - set it if your setup needs it |
| `charts/umbrella/values-prod.yaml` | 1290 | tractusx-connector 0.13.0 adds 'participant.contextId' (upstream default 'UUID CHANGEME') - set it if your setup needs it |
| `charts/umbrella/values-prod.yaml` | 1463 | tractusx-connector 0.13.0 adds 'participant.contextId' (upstream default 'UUID CHANGEME') - set it if your setup needs it |
| `charts/umbrella/values-staging.yaml` | 1194 | tractusx-connector 0.13.0 adds 'participant.contextId' (upstream default 'UUID CHANGEME') - set it if your setup needs it |
| `charts/umbrella/values-staging.yaml` | 1290 | tractusx-connector 0.13.0 adds 'participant.contextId' (upstream default 'UUID CHANGEME') - set it if your setup needs it |
| `charts/umbrella/values-staging.yaml` | 1463 | tractusx-connector 0.13.0 adds 'participant.contextId' (upstream default 'UUID CHANGEME') - set it if your setup needs it |
| `charts/umbrella/values.yaml` | 1087 | tractusx-connector 0.13.0 adds 'participant.contextId' (upstream default 'UUID CHANGEME') - set it if your setup needs it |
| `charts/umbrella/values.yaml` | 1179 | tractusx-connector 0.13.0 adds 'participant.contextId' (upstream default 'UUID CHANGEME') - set it if your setup needs it |
| `charts/umbrella/values.yaml` | 1346 | tractusx-connector 0.13.0 adds 'participant.contextId' (upstream default 'UUID CHANGEME') - set it if your setup needs it |

<details>
<summary><b>Settings removed by the new version without a provable replacement — not changed (80)</b></summary>

| Component | File | Your setting | Removed upstream key |
|---|---|---|---|
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-edcs-dev-ap6.yaml` | `bpdm.postgres.fullnameOverride` | `postgres.fullnameOverride` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-edcs-dev-ap6.yaml` | `bpdm.postgres.image.repository` | `postgres.image.repository` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-edcs-dev-ap6.yaml` | `bpdm.postgres.image.tag` | `postgres.image.tag` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-edcs-dev-ap6.yaml` | `bpdm.postgres.auth.password` | `postgres.auth.password` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-edcs-dev-ap6.yaml` | `bpdm.centralidp.enabled` | `centralidp.enabled` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-edcs-dev-ap6.yaml` | `bpdm.bpdm-gate.applicationConfig.bpdm.datasource.host` | `bpdm-gate.applicationConfig.bpdm.datasource.host` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-edcs-dev-ap6.yaml` | `bpdm.bpdm-gate.applicationConfig.bpdm.security.auth-server-url` | `bpdm-gate.applicationConfig.bpdm.security.auth-server-url` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-edcs-dev-ap6.yaml` | `bpdm.bpdm-pool.applicationConfig.bpdm.datasource.host` | `bpdm-pool.applicationConfig.bpdm.datasource.host` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-edcs-dev-ap6.yaml` | `bpdm.bpdm-pool.applicationConfig.bpdm.security.auth-server-url` | `bpdm-pool.applicationConfig.bpdm.security.auth-server-url` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-edcs-dev-ap6.yaml` | `bpdm.bpdm-orchestrator.postgres.enabled` | `bpdm-orchestrator.postgres.enabled` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-edcs-dev-ap6.yaml` | `bpdm.bpdm-orchestrator.applicationConfig.bpdm.datasource.host` | `bpdm-orchestrator.applicationConfig.bpdm.datasource.host` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-edcs-dev-ap6.yaml` | `bpdm.bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url` | `bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-edcs-dev-ap6.yaml` | `bpdm.bpdm-cleaning-service-dummy.applicationConfig.bpdm.client.orchestrator.provider.issuer-uri` | `bpdm-cleaning-service-dummy.applicationConfig.bpdm.client.orchestrator.provider.issuer-uri` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-edcs-prod.yaml` | `bpdm.postgres.fullnameOverride` | `postgres.fullnameOverride` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-edcs-prod.yaml` | `bpdm.postgres.image.repository` | `postgres.image.repository` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-edcs-prod.yaml` | `bpdm.postgres.image.tag` | `postgres.image.tag` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-edcs-prod.yaml` | `bpdm.postgres.auth.password` | `postgres.auth.password` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-edcs-prod.yaml` | `bpdm.centralidp.enabled` | `centralidp.enabled` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-edcs-prod.yaml` | `bpdm.bpdm-gate.applicationConfig.bpdm.datasource.host` | `bpdm-gate.applicationConfig.bpdm.datasource.host` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-edcs-prod.yaml` | `bpdm.bpdm-gate.applicationConfig.bpdm.security.auth-server-url` | `bpdm-gate.applicationConfig.bpdm.security.auth-server-url` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-edcs-prod.yaml` | `bpdm.bpdm-pool.applicationConfig.bpdm.datasource.host` | `bpdm-pool.applicationConfig.bpdm.datasource.host` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-edcs-prod.yaml` | `bpdm.bpdm-pool.applicationConfig.bpdm.security.auth-server-url` | `bpdm-pool.applicationConfig.bpdm.security.auth-server-url` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-edcs-prod.yaml` | `bpdm.bpdm-orchestrator.postgres.enabled` | `bpdm-orchestrator.postgres.enabled` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-edcs-prod.yaml` | `bpdm.bpdm-orchestrator.applicationConfig.bpdm.datasource.host` | `bpdm-orchestrator.applicationConfig.bpdm.datasource.host` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-edcs-prod.yaml` | `bpdm.bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url` | `bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-edcs-prod.yaml` | `bpdm.bpdm-cleaning-service-dummy.applicationConfig.bpdm.client.orchestrator.provider.issuer-uri` | `bpdm-cleaning-service-dummy.applicationConfig.bpdm.client.orchestrator.provider.issuer-uri` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-edcs-staging.yaml` | `bpdm.postgres.fullnameOverride` | `postgres.fullnameOverride` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-edcs-staging.yaml` | `bpdm.postgres.image.repository` | `postgres.image.repository` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-edcs-staging.yaml` | `bpdm.postgres.image.tag` | `postgres.image.tag` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-edcs-staging.yaml` | `bpdm.postgres.auth.password` | `postgres.auth.password` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-edcs-staging.yaml` | `bpdm.centralidp.enabled` | `centralidp.enabled` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-edcs-staging.yaml` | `bpdm.bpdm-gate.applicationConfig.bpdm.datasource.host` | `bpdm-gate.applicationConfig.bpdm.datasource.host` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-edcs-staging.yaml` | `bpdm.bpdm-gate.applicationConfig.bpdm.security.auth-server-url` | `bpdm-gate.applicationConfig.bpdm.security.auth-server-url` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-edcs-staging.yaml` | `bpdm.bpdm-pool.applicationConfig.bpdm.datasource.host` | `bpdm-pool.applicationConfig.bpdm.datasource.host` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-edcs-staging.yaml` | `bpdm.bpdm-pool.applicationConfig.bpdm.security.auth-server-url` | `bpdm-pool.applicationConfig.bpdm.security.auth-server-url` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-edcs-staging.yaml` | `bpdm.bpdm-orchestrator.postgres.enabled` | `bpdm-orchestrator.postgres.enabled` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-edcs-staging.yaml` | `bpdm.bpdm-orchestrator.applicationConfig.bpdm.datasource.host` | `bpdm-orchestrator.applicationConfig.bpdm.datasource.host` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-edcs-staging.yaml` | `bpdm.bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url` | `bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-edcs-staging.yaml` | `bpdm.bpdm-cleaning-service-dummy.applicationConfig.bpdm.client.orchestrator.provider.issuer-uri` | `bpdm-cleaning-service-dummy.applicationConfig.bpdm.client.orchestrator.provider.issuer-uri` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-prod.yaml` | `bpdm.postgres.fullnameOverride` | `postgres.fullnameOverride` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-prod.yaml` | `bpdm.postgres.image.repository` | `postgres.image.repository` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-prod.yaml` | `bpdm.postgres.image.tag` | `postgres.image.tag` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-prod.yaml` | `bpdm.postgres.auth.password` | `postgres.auth.password` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-prod.yaml` | `bpdm.centralidp.enabled` | `centralidp.enabled` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-prod.yaml` | `bpdm.bpdm-gate.applicationConfig.bpdm.datasource.host` | `bpdm-gate.applicationConfig.bpdm.datasource.host` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-prod.yaml` | `bpdm.bpdm-gate.applicationConfig.bpdm.security.auth-server-url` | `bpdm-gate.applicationConfig.bpdm.security.auth-server-url` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-prod.yaml` | `bpdm.bpdm-pool.applicationConfig.bpdm.datasource.host` | `bpdm-pool.applicationConfig.bpdm.datasource.host` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-prod.yaml` | `bpdm.bpdm-pool.applicationConfig.bpdm.security.auth-server-url` | `bpdm-pool.applicationConfig.bpdm.security.auth-server-url` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-prod.yaml` | `bpdm.bpdm-orchestrator.postgres.enabled` | `bpdm-orchestrator.postgres.enabled` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-prod.yaml` | `bpdm.bpdm-orchestrator.applicationConfig.bpdm.datasource.host` | `bpdm-orchestrator.applicationConfig.bpdm.datasource.host` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-prod.yaml` | `bpdm.bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url` | `bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-prod.yaml` | `bpdm.bpdm-cleaning-service-dummy.applicationConfig.bpdm.client.orchestrator.provider.issuer-uri` | `bpdm-cleaning-service-dummy.applicationConfig.bpdm.client.orchestrator.provider.issuer-uri` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-staging.yaml` | `bpdm.postgres.fullnameOverride` | `postgres.fullnameOverride` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-staging.yaml` | `bpdm.postgres.image.repository` | `postgres.image.repository` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-staging.yaml` | `bpdm.postgres.image.tag` | `postgres.image.tag` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-staging.yaml` | `bpdm.postgres.auth.password` | `postgres.auth.password` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-staging.yaml` | `bpdm.centralidp.enabled` | `centralidp.enabled` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-staging.yaml` | `bpdm.bpdm-gate.applicationConfig.bpdm.datasource.host` | `bpdm-gate.applicationConfig.bpdm.datasource.host` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-staging.yaml` | `bpdm.bpdm-gate.applicationConfig.bpdm.security.auth-server-url` | `bpdm-gate.applicationConfig.bpdm.security.auth-server-url` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-staging.yaml` | `bpdm.bpdm-pool.applicationConfig.bpdm.datasource.host` | `bpdm-pool.applicationConfig.bpdm.datasource.host` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-staging.yaml` | `bpdm.bpdm-pool.applicationConfig.bpdm.security.auth-server-url` | `bpdm-pool.applicationConfig.bpdm.security.auth-server-url` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-staging.yaml` | `bpdm.bpdm-orchestrator.postgres.enabled` | `bpdm-orchestrator.postgres.enabled` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-staging.yaml` | `bpdm.bpdm-orchestrator.applicationConfig.bpdm.datasource.host` | `bpdm-orchestrator.applicationConfig.bpdm.datasource.host` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-staging.yaml` | `bpdm.bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url` | `bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-staging.yaml` | `bpdm.bpdm-cleaning-service-dummy.applicationConfig.bpdm.client.orchestrator.provider.issuer-uri` | `bpdm-cleaning-service-dummy.applicationConfig.bpdm.client.orchestrator.provider.issuer-uri` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-tls.yaml` | `bpdm.bpdm-gate.applicationConfig.bpdm.security.auth-server-url` | `bpdm-gate.applicationConfig.bpdm.security.auth-server-url` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-tls.yaml` | `bpdm.bpdm-pool.applicationConfig.bpdm.security.auth-server-url` | `bpdm-pool.applicationConfig.bpdm.security.auth-server-url` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-tls.yaml` | `bpdm.bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url` | `bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values-tls.yaml` | `bpdm.bpdm-cleaning-service-dummy.applicationConfig.bpdm.client.orchestrator.provider.issuer-uri` | `bpdm-cleaning-service-dummy.applicationConfig.bpdm.client.orchestrator.provider.issuer-uri` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values.yaml` | `bpdm.postgres.fullnameOverride` | `postgres.fullnameOverride` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values.yaml` | `bpdm.postgres.auth.password` | `postgres.auth.password` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values.yaml` | `bpdm.centralidp.enabled` | `centralidp.enabled` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values.yaml` | `bpdm.bpdm-gate.applicationConfig.bpdm.datasource.host` | `bpdm-gate.applicationConfig.bpdm.datasource.host` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values.yaml` | `bpdm.bpdm-gate.applicationConfig.bpdm.security.auth-server-url` | `bpdm-gate.applicationConfig.bpdm.security.auth-server-url` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values.yaml` | `bpdm.bpdm-pool.applicationConfig.bpdm.datasource.host` | `bpdm-pool.applicationConfig.bpdm.datasource.host` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values.yaml` | `bpdm.bpdm-pool.applicationConfig.bpdm.security.auth-server-url` | `bpdm-pool.applicationConfig.bpdm.security.auth-server-url` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values.yaml` | `bpdm.bpdm-orchestrator.postgres.enabled` | `bpdm-orchestrator.postgres.enabled` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values.yaml` | `bpdm.bpdm-orchestrator.applicationConfig.bpdm.datasource.host` | `bpdm-orchestrator.applicationConfig.bpdm.datasource.host` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values.yaml` | `bpdm.bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url` | `bpdm-orchestrator.applicationConfig.bpdm.security.auth-server-url` |
| Golden Record Business Partner Number (BPN) Service 7.2.0 | `charts/umbrella/values.yaml` | `bpdm.bpdm-cleaning-service-dummy.applicationConfig.bpdm.client.orchestrator.provider.issuer-uri` | `bpdm-cleaning-service-dummy.applicationConfig.bpdm.client.orchestrator.provider.issuer-uri` |

</details>

## Sources

- https://eclipse-tractusx.github.io/blog-changelog/release-26-12/
- https://eclipse-tractusx.github.io/blog-changelog/release-26-09
- https://eclipse-tractusx.github.io/blog-changelog/release-26-06
- https://eclipse-tractusx.github.io/blog-changelog/release-26-03
- https://eclipse-tractusx.github.io/blog-changelog/release-25-12
- https://eclipse-tractusx.github.io/charts/dev/index.yaml
- https://github.com/ARENA2036/tx-umbrella
