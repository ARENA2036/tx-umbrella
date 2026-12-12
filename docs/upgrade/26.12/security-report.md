# Security report — Tractus-X 26.12

No secret values are reproduced here; findings refer to files and settings only.

| ID | Severity | File / setting | Finding | Recommendation |
|---|---|---|---|---|
| S001 | high | `values-edcs-prod.yaml` (and prod/staging overlays) `controlplane.endpoints.management.authKey` | Test key `TEST1` on a management endpoint exposed via the public ingress | Drop `management` from the public ingress or use a strong secret-backed key |
| S002 | high | `values-prod.yaml` passwords / `clientSecret`s / `bpdm.postgres.auth.password` | Plain-text passwords, `changeme` secrets, literal client secrets; bpdm 7.2.0 overrides need re-checking | Use external secrets, rotate, verify bpdm overrides map to the new chart |
| S003 | medium | `*.tractusx-connector` `participant.contextId` | New in 0.13.0, still `UUID CHANGEME` upstream default (TODO only); `EDC_IAM_DID_WEB_USE_HTTPS: false` in prod | Set it explicitly; use HTTPS did:web with a real wallet |
| S004 | medium | `values.yaml`, `values-test-data-exchange.yaml` `dcp.sts.div.url`, `oauth.token_url` | Plain HTTP STS/token URLs in defaults | Use TLS overlays outside local test |
| S005 | medium | `umbrella/Chart.yaml` `tractusx-issuerservice` | Known bug #323: doubled Vault KV path; component disabled | Keep disabled until fixed |
| S007 | medium | `values-prod.yaml` postgres tags, `latest` tags | `15-debian-11` and floating/`latest` tags; Bitnami postgresql 15.2.1 and vault unchanged; need PostgreSQL >= 15.4.0 | Verify the version, use maintained pinned tags |
| S006 | low | `values.yaml` new components | puris, IRS, industry-core-hub, identityhub, issuerservice all `enabled: false`; compatibility issues listed in release notes | Review before enabling |
| S008 | low | `values-prod.yaml` bpdm `auth-server-url` | HTTPS central IdP URLs kept; may be ignored after bpdm restructure | Verify against bpdm 7.2.0 values |
| S009 | info | prod ingresses | TLS with cert-manager enabled; nothing disabled by the upgrade | None |
