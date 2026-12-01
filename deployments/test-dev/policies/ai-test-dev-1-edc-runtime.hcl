# Runtime policy of the ai-test-dev-1-edc connector (KV v2 mount "secret", folder "test-dev/ai-test-dev-1-edc/runtime").
# The EDC HashiCorp Vault client calls:
#   GET/POST   /v1/secret/data/test-dev/ai-test-dev-1-edc/runtime/<alias>      resolve / store secrets
#   DELETE     /v1/secret/metadata/test-dev/ai-test-dev-1-edc/runtime/<alias>  delete transfer-process and EDR secrets
#   lookup-self / renew-self                                         periodic token renewal
path "secret/data/test-dev/ai-test-dev-1-edc/runtime/*" {
  capabilities = ["create", "read", "update"]
}

path "secret/metadata/test-dev/ai-test-dev-1-edc/runtime/transfer-process-*" {
  capabilities = ["delete"]
}

path "secret/metadata/test-dev/ai-test-dev-1-edc/runtime/edr--*" {
  capabilities = ["delete"]
}

path "auth/token/lookup-self" {
  capabilities = ["read"]
}

path "auth/token/renew-self" {
  capabilities = ["update"]
}
