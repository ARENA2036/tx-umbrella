# Security report — Tractus-X 26.09 upgrade

No secret values are reproduced. Evidence: `changes.diff`, `release.json`, grep of the values files (the full values files were only searched, not read line by line).

| ID | Severity | File | Setting | Finding | Recommendation |
|---|---|---|---|---|---|
| S001 | high | charts/umbrella/values-prod.yaml (and all overlays) | `tractusx-connector.participant.contextId` | New in 0.13.0, upstream placeholder `UUID CHANGEME`, only a TODO comment added | Set a real unique value in prod/staging, or confirm it is optional |
| S002 | medium | charts/umbrella/values*.yaml, bundles | `*.postgresql.image` (`bitnamilegacy/postgresql:15-debian-11`) | Frozen, unpatched third-party image; bpdm/DTR overrides may no longer apply after subchart changes | Migrate to a maintained image/chart; check the rendered manifests |
| S003 | medium | dataspace-connector-bundle, digital-twin-bundle Chart.yaml | postgresql dependency repository | Deprecated Bitnami chart repository; DTR Cloudpirates migration pending | Track the migration |
| S004 | medium | charts/umbrella/values.yaml | `clientSecret`, `password`, `adminPassword` | `changeme` and fixed plain-text credentials in the base values (pre-existing) | Override in prod/staging through secrets |
| S005 | medium | charts/umbrella/values.yaml, charts/values-test-data-exchange.yaml | `dcp.sts.div.url`, `oauth.token_url` | Plain HTTP in base/test values; the `dim`→`div` rename could fall back silently to defaults | Use the https overlays; verify with `helm template` |
| S006 | low | charts/umbrella/values.yaml | `item-relationship-service`, `puris`, `industry-core-hub` `.enabled` | Disabled as intended; IRS is not compatible with Saturn policies or later | Review before enabling |
| S007 | low | charts/umbrella/Chart.yaml | `bpdm` 7.1.0 | Destructive migration prerequisites; auth/DB subcharts changed | Back up and remediate before upgrading |
| S008 | info | charts/umbrella/Chart.yaml | identity-and-trust-bundle | Identity Hub known issue (API postponed to 26.12); no change here | None |
