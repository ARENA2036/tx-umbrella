#!/usr/bin/env bash
# Helm validation for the Tractus-X upgrade (used by the Chart Updater).
# Builds every local chart bottom-up, lints each chart, renders the umbrella with every values file and overlay,
# and checks the rendered manifests with kubeconform. Never talks to a Kubernetes API.
# Always exits 0; the result is written to $OUT (overall: pass|fail).
set -uo pipefail

CHART_DIR="${UMBRELLA_CHART:-$(python3 "$(dirname "$0")/values_migration.py" umbrella)}"   # env, else detected
[ -n "$CHART_DIR" ] || { echo "validate.sh: could not find the umbrella chart (set UMBRELLA_CHART)"; exit 1; }
UPGRADE_DIR="${UPGRADE_DIR:?set UPGRADE_DIR}"
OUT="${OUT:-$UPGRADE_DIR/validation.json}"
K8S_VERSION="${K8S_VERSION:-}"          # from the target release notes; empty = helm default
K8S_SCHEMA_VERSION="${K8S_SCHEMA_VERSION:-${K8S_VERSION:-master}}"
WORK="${TMPDIR:-/tmp}/tx-upgrade-validate"   # outside the repo: never committed, never trips the guard

export KUBECONFIG=/dev/null          # make any accidental cluster call fail fast
rm -rf "$WORK"; mkdir -p "$WORK/rendered" "$(dirname "$OUT")"

checks='[]'
record() {  # name status logfile
  local tail; tail=$(tail -n 60 "$3" | sed 's/\x1b\[[0-9;]*m//g')
  checks=$(jq --arg n "$1" --arg s "$2" --arg l "$tail" '. + [{name:$n,status:$s,log_tail:$l}]' <<<"$checks")
}
run_check() {  # name cmd...
  local name=$1; shift
  local log="$WORK/${name//[^a-zA-Z0-9_.-]/_}.log"
  if "$@" >"$log" 2>&1; then record "$name" pass "$log"; return 0
  else record "$name" fail "$log"; return 1; fi
}

# Register https dependency repositories of every chart so `helm dependency update` can resolve them.
i=0
while read -r repo; do
  [[ "$repo" == https://* ]] || continue
  i=$((i+1)); helm repo add "dep$i" "$repo" --force-update >/dev/null 2>&1 || true
done < <(for cy in charts/*/Chart.yaml; do yq -r '.dependencies[].repository // ""' "$cy"; done | sort -u)
helm repo update >/dev/null 2>&1 || true

# Build every local chart bottom-up (charts used by others first, the umbrella chart last), then lint each one.
ORDER=$(python3 - <<'PY'
import glob, os, yaml
deps = {}
for cy in glob.glob("charts/*/Chart.yaml"):
    d = os.path.basename(os.path.dirname(cy))
    c = yaml.safe_load(open(cy)) or {}
    deps[d] = [os.path.basename(x["repository"][7:].rstrip("/")) for x in (c.get("dependencies") or [])
               if str(x.get("repository", "")).startswith("file://")]
order, done = [], set()
def visit(n, stack=()):
    if n in done or n not in deps or n in stack:
        return
    for m in deps[n]:
        visit(m, stack + (n,))
    done.add(n); order.append(n)
for n in sorted(deps):
    visit(n)
print("\n".join(order))
PY
)
for c in $ORDER; do
  if [ "$(yq -r '.dependencies | length' "charts/$c/Chart.yaml")" != "0" ]; then
    run_check "helm-dependency-update:$c" helm dependency update "charts/$c"
  fi
done
for c in $ORDER; do
  [ "charts/$c" = "$CHART_DIR" ] && continue
  run_check "helm-lint:$c" helm lint "charts/$c"
done
run_check "helm-lint" helm lint "$CHART_DIR"

KV=(); [[ -n "$K8S_VERSION" ]] && KV=(--kube-version "$K8S_VERSION")
# Render-only placeholders for values supplied at install time (secrets) - validation only, never deployed.
OVR="$WORK/validation-overrides.yaml"
cat > "$OVR" <<'YAML'
external-secrets:
  vaultToken: "validation-placeholder"
YAML
KV+=(-f "$OVR")

shopt -s nullglob
for vf in "$CHART_DIR"/values*.yaml charts/values-*.yaml; do
  [ -f "$vf" ] || continue
  name=$(basename "$vf" .yaml)
  [[ "$vf" == charts/values-* ]] && name="overlay:$name"
  out="$WORK/rendered/$name.yaml"
  if [[ "$name" == "values" ]]; then
    run_check "template:$name" bash -c 'helm template umbrella "$1" "${@:3}" > "$2"' _ "$CHART_DIR" "$out" "${KV[@]}"
  else
    run_check "template:$name" bash -c 'helm template umbrella "$1" -f "$2" "${@:4}" > "$3"' _ "$CHART_DIR" "$vf" "$out" "${KV[@]}"
  fi
  if [[ -s "$out" ]]; then
    run_check "kubeconform:$name" kubeconform -kubernetes-version "$K8S_SCHEMA_VERSION" \
      -ignore-missing-schemas -summary -output text "$out"
  fi
done

jq -n --argjson c "$checks" --arg k "$K8S_VERSION" --arg chart "$CHART_DIR" '{
  generated_at: (now | todate),
  chart: $chart,
  kubernetes_version: $k,
  deployed: false,
  overall: (if ($c | map(select(.status == "fail")) | length) == 0 then "pass" else "fail" end),
  checks: $c
}' > "$OUT"

echo "validation: $(jq -r .overall "$OUT")  ($(jq '[.checks[]|select(.status=="fail")]|length' "$OUT") failing checks) -> $OUT"
exit 0
