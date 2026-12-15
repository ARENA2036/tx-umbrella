# Security report — Tractus-X 26.09

Scope: `changes.diff`, `release.json`, grep review of `values-prod.yaml` and `dataspace-connector-bundle/values.yaml`. The other overlays were not read in full. Secret values are not printed.

| ID | Severity | File | Setting | Finding | Recommendation |
|---|---|---|---|---|---|
| S001 | high | charts/umbrella/values-prod.yaml | `*.authKey` (TEST, TEST1-3) | Default/test API keys in the prod overlay | Use strong keys from secrets |
| S002 | high | charts/umbrella/values-prod.yaml | adminPassword, DB passwords, clientSecret(s) | Plain-text credentials and many `changeme` placeholders | Move to secrets, rotate, replace placeholders |
| S003 | medium | charts/umbrella/values-prod.yaml | `bpdm.postgres.*`, `bpdm.*.applicationConfig` | bpdm 7.1.0 uses cloudpirates subcharts; old overrides no longer apply | Check rendered templates, set credentials via new settings |
| S004 | medium | charts/umbrella/values-prod.yaml | `*.postgresql.image.tag` 15-debian-11 | Legacy Bitnami Debian 11 images pinned; PostgreSQL >= 15.4.0 required | Move to maintained image |
| S005 | medium | charts/umbrella/values-prod.yaml | `participant.contextId` | New key unset (upstream `UUID CHANGEME`) | Set explicitly or confirm not needed |
| S006 | medium | charts/umbrella/values.yaml | `dcp.sts.div.url`, `oauth.token_url` | http endpoints in default values; confirm `div` key | Use TLS overlays in deployed environments |
| S007 | medium | charts/umbrella/Chart.yaml | new deps | puris, IRS, identityhub, issuerservice added disabled; defaults not reviewed | Keep disabled; set secrets/TLS before enabling |
| S008 | low | charts/umbrella/values-prod.yaml | portal-iam `11032026-latest`, `assetstag: latest` | Floating tags | Pin versions or digests |
| S009 | info | release.json | known issues | No Identity Wallet in release; stub wallet used; BPDM upgrade needs backup and remediation | Do not use the stub as a production trust anchor |
