# Runtime policy of the ads-1-edc connector (KV v2 mount "agentic-dataspace", folder "ads-1-edc/runtime").
# The EDC HashiCorp Vault client calls:
#   GET/POST   /v1/agentic-dataspace/data/ads-1-edc/runtime/<alias>      resolve / store secrets
#   DELETE     /v1/agentic-dataspace/metadata/ads-1-edc/runtime/<alias>  delete transfer-process and EDR secrets
#   lookup-self / renew-self                                         periodic token renewal
path "agentic-dataspace/data/ads-1-edc/runtime/*" {
  capabilities = ["create", "read", "update"]
}

path "agentic-dataspace/metadata/ads-1-edc/runtime/transfer-process-*" {
  capabilities = ["delete"]
}

path "agentic-dataspace/metadata/ads-1-edc/runtime/edr--*" {
  capabilities = ["delete"]
}

path "auth/token/lookup-self" {
  capabilities = ["read"]
}

path "auth/token/renew-self" {
  capabilities = ["update"]
}
