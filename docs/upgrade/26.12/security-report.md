# Security report — Tractus-X release 26.12

| ID | Severity | File | Setting | Finding | Recommendation |
|---|---|---|---|---|---|
| S008 | high | charts/umbrella/values-prod.yaml | clientSecret / adminPassword / DB passwords | Plain-text credentials and `changeme` placeholders in the prod values (predates the upgrade; values not shown) | Use secret references (Vault / External Secrets), rotate real ones, replace placeholders |
| S002 | medium | charts/umbrella/values-prod.yaml | bpdm.postgres.image.tag (15-debian-11) | Bitnami images get no security updates; postgresql 15.2.1 is below the required 15.4.0 (not changed here) | Move to a maintained PostgreSQL ≥ 15.4.0 |
| S003 | medium | charts/umbrella/values-prod.yaml | bpdm.postgres.auth.password | bpdm 7.2.0 removed `bpdm.postgres.*`, so the credential may be silently ignored | Check the rendered manifests for DB credentials |
| S004 | medium | values*.yaml | participant.contextId | New in tractusx-connector 0.13.0, upstream placeholder `UUID CHANGEME`, only a TODO left | Set it per connector or confirm it is not needed |
| S001 | medium | charts/umbrella/values.yaml | dcp.sts.div.url, oauth.token_url | STS/OAuth over http in default values | Use values-tls.yaml or https in deployed environments |
| S005 | low | charts/umbrella/Chart.yaml | tractusx-issuerservice | Vault KV path bug #323; all five new components are disabled by default | Check before enabling |
| S006 | low | dataspace-connector-bundle/values.yaml | dcp.sts.div | Migration kept DIDs, issuers and secret alias; test wallet stub DIDs also in prod overlays | Confirm secret reference resolves; confirm the stub is intended |
| S009 | low | charts/umbrella/values-prod.yaml | auth-server-url, issuer-uri | bpdm 7.2.0 removes auth-server-url; overrides unchanged | Verify the IdP URL still applies |
| S007 | info | charts/umbrella/Chart.yaml | bpdm | Country catalogue must contain all stored countries before migration (data migration) | Verify data before upgrading |
