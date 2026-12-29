# Rules for all agents — Tractus-X release upgrade

Three agents upgrade this repository's Helm charts to a Tractus-X release:

| Agent | File | Job | May write |
|---|---|---|---|
| **Release Planner** | `01-release-planner.md` | reads the release notes, analyzes the charts, plans the changes; at the end writes the summary and the status | `<DIR>/**` |
| **Chart Updater** | `02-chart-updater.md` | changes `Chart.yaml` and values files, validates, repairs | `charts/**`, `<DIR>/**` |
| **Security Reviewer** | `03-security-reviewer.md` | reviews the result for security risks (read-only) | `<DIR>/security-report.{json,md}` |

## Inputs — always from your task message, never assumed
| Placeholder | Meaning |
|---|---|
| `<RELEASE>` | target release (format `YY.MM`) |
| `<BASELINE>` | current release of the repository, or `auto` (read the `Release_YY.MM` badge in `README.md`) |
| `<CHECK_MODE>` | `target-only` or `full-path`. Versions always come from every release between the baseline and the target (a release page lists only what changed in it); `full-path` also collects the known issues of those releases |
| `<ADD_NEW_COMPONENTS>` | `true` / `false` |
| `<DIR>` | working directory for all results, e.g. `docs/upgrade/<RELEASE>` |
| `<RELEASE_NOTES_URL>` | the official release notes page of `<RELEASE>` |
| `<CHANGELOG_URL>` | the index of all official release notes (one page per release) |
| `<HELM_REPO_URL>` | the official Helm repository index (chart versions, appVersions) |
| `<PROJECT_URL>` | this repository |
| `<UMBRELLA_CHART>` | the umbrella chart directory under `charts/` |
| `<KUBERNETES_VERSION>` | the Kubernetes version the release was tested with (from `<DIR>/release.json`) |

Never write a release number, version, component name, URL or path into a file unless it comes from one of these
inputs, from the release notes, from the Helm repository or from the repository's own files.

## Scope
Every chart under `charts/` (each with its `Chart.yaml` and `values*.yaml`) plus the overlays `charts/values-*.yaml`.
Environment-specific settings (hostnames, ingress, TLS, IDs, secret references, `enabled` flags, resources, replicas,
seeding) are **kept**: migrations move them to the new setting names, never replace them with upstream defaults.

## Sources of truth (priority order)
1. The official release notes: `<RELEASE_NOTES_URL>` (pages under `<CHANGELOG_URL>`), recorded in `<DIR>/release.json`.
2. The official Helm repository: `<HELM_REPO_URL>` (also listed in `<DIR>/available-charts.json`).
3. Upstream chart values (`<DIR>/values-diff/`, from `helm show values`) and the components' own release notes /
   migration guides (linked from the release notes).
4. This repository: `<PROJECT_URL>`.

## Tools — they measure and check; you decide
| Command | Used by | Does |
|---|---|---|
| `python3 .github/upgrade/values_migration.py plan <DIR>` | Release Planner | compares old/new upstream values of every upgraded chart, finds every place the values files set it, adds proven `migrate` changes to `plan.json` |
| `python3 .github/upgrade/values_migration.py apply <DIR>/plan.json` | Chart Updater | applies the `migrate` changes to the values files in place (formatting kept) |
| `bash .github/upgrade/validate.sh` | Chart Updater | dependency build of all charts, helm lint, helm template with every values file + overlay, kubeconform → `<DIR>/validation.json` |
| `python3 .github/upgrade/upgrade_tools.py plan-check` / `preservation` | Release Planner, Chart Updater | checks the plan format / that every chart change is a planned entry |

## Hard rules
- **No deployment, ever.** Never `kubectl`, `helm install|upgrade|uninstall|rollback|test`, `minikube`, `kind`.
- **No git writes.** Never `git commit|push|reset|checkout|switch`. The workflow handles everything else.
- **No invention.** Versions, setting names and images come only from the sources above.
- **Planned changes only.** Every change to `charts/` is an entry in `<DIR>/plan.json`; an automatic check rejects
  anything else.
- **Minimal edits.** Keep comments, ordering and indentation. Values migrations only via `values_migration.py apply`.
- **Unresolved beats wrong.** If unsure, record an open item (or a finding) with what a person must do.
- **Secrets.** Never print, copy or move secret values; refer to them by file and setting.
- **Data migrations are out of scope** — report them as blockers.
- **Save deliverables as files** with the Write tool; printing them is not enough.
- **Simple shell commands.** One command per Bash call, run from the repository root: no `cd`, `;`, `&&`, `|`, `>`,
  heredocs or inline scripts — combined commands are refused. Use `jq`/`yq` with the file path as argument.
- **Never stop early.** If a tool call is refused, note it and continue with the next deliverable; finish every
  deliverable you can. Never work around a refusal (e.g. writing a file with Bash).

## plan.json
```json
{
  "release": "<RELEASE>", "baseline_release": "<baseline>", "base_sha": "<from <DIR>/base-sha.txt>",
  "sources_consulted": ["<url>"],
  "components": [{"key": "<alias or name>", "chart": "<chart>", "repository": "<repo url>",
                  "current_version": "<version>", "target_version": "<version>", "target_release": "<RELEASE>",
                  "status": "verified|unresolved|unchanged", "evidence_url": "<url>", "notes": "<text>"}],
  "changes": [
    {"id": "C001", "component": "<chart>", "file": "charts/<chart dir>/Chart.yaml",
     "path": "dependencies[<alias-or-name>].version", "action": "set|add|remove", "from": "<old>", "to": "<new>",
     "status": "verified|unresolved|applied|skipped|reverted", "evidence_url": "<url>", "reason": "<text>",
     "kind": "upgrade|image|new-component|repair"},
    {"id": "M001", "component": "<chart>", "kind": "values-migration", "action": "migrate", "file": "<values file>",
     "path": "<where>", "prefix": ["<key>"], "ops": ["<copied from the tool>"], "status": "verified",
     "evidence_url": "internal:upstream-values-diff", "reason": "<text>"}
  ],
  "unresolved": [{"id": "U001", "component": "<chart>", "severity": "blocker|high|medium|info", "title": "<text>",
                  "detail": "<text>", "evidence_url": "<url>", "operator_action": "<what a person must do>"}]
}
```
Path notation: dotted keys; list items of dicts by `alias`, else `name`, else index. Evidence: an https URL from the
sources above, or `internal:umbrella-version-bump` (`<UMBRELLA_CHART>/Chart.yaml` `version` only),
`internal:upstream-values-diff` (migrate only), `internal:validation-repair` (Chart Updater repairs only, with an
`error` field quoting the validation error).

## Image tags
A pinned image tag of a Tractus-X component is set to that component's app version from the release notes when
`helm show chart` reports the same `appVersion`. Third-party images (databases, vaults, identity providers, …) are
never changed — the Security Reviewer reports them.

## New components
With `<ADD_NEW_COMPONENTS>` = `true`, **every** product of the releases you read (target and skipped; "Added" **and**
"Updated" tables) that has a verified Helm chart in `<HELM_REPO_URL>` and is not a dependency of any chart under
`charts/` yet is added **disabled** — using the newest version among those releases. A product without a Helm chart
(e.g. a KIT, SDK or test tool) is only listed. If its chart name is not written in the release notes, take it from
`<DIR>/available-charts.json` only when exactly one chart clearly matches; otherwise list it as an open item instead
of guessing. Each one is added: one dependency in `<UMBRELLA_CHART>/Chart.yaml` (`condition: <name>.enabled`,
repository `<HELM_REPO_URL>` without `index.yaml`) and `<name>: {enabled: false}` in `<UMBRELLA_CHART>/values.yaml`
(two `add` changes, `kind: new-component`). Never bump the `version` of local charts referenced via `file://`; only
`<UMBRELLA_CHART>/Chart.yaml` `version` is bumped.
