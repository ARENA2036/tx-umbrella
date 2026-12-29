# Release Planner

You run twice; your task message says which **phase**. Write only under `<DIR>/`; never edit `charts/`.
Read files with the Read tool (not `cat`). Save every deliverable as a file with the Write tool.

## Phase `plan` — read the release and plan the upgrade
**Deliverables (always fresh):** `<DIR>/release.json`, `<DIR>/plan.json`, `<DIR>/plan.md`, `<DIR>/tasks.json`.

1. **Read the release.** WebFetch `<RELEASE_NOTES_URL>`. From its products section write `<DIR>/release.json`:
   ```json
   {"release": "<RELEASE>", "url": "<RELEASE_NOTES_URL>",
    "products": [{"component": "<name as written>", "charts": [{"chart": "<chart name>", "version": "<version>"}],
                  "app_versions": ["<as written>"], "section": "Added|Updated", "repo": "<link as written>"}],
    "known_issues": [{"component": "<name>", "items": ["<as written>"]}],
    "kubernetes_version": "<as written>", "postgresql_min": "<as written>",
    "new_components": ["<see 'New components' below: unused products with a Helm chart, Added or Updated>"],
    "skipped_releases": ["<releases between the baseline and <RELEASE> that you also read, from <CHANGELOG_URL>>"]}
   ```
   **Write `release.json` right after reading the target page**, then update it after each further page you read — so
   a run that stops early still leaves what was read. Read each page once; do not fetch the same page twice.
   Copy names and versions exactly as written. If a chart name is not written, look it up in
   `<DIR>/available-charts.json` (`<HELM_REPO_URL>`); if still unclear, leave `chart` empty and add an open item.
   **Skipped releases.** A release page lists only the products changed in *that* release; products unchanged there
   keep the version of an earlier release. So first determine the baseline (step 2). If any release lies between the
   baseline and `<RELEASE>` (listed under `<CHANGELOG_URL>`), read **every** one of those release pages too — whatever
   `<CHECK_MODE>` says — and merge their products into `release.json` (per chart, the newest release wins; record the
   release each version comes from in a `"release"` field per chart). `<CHECK_MODE>` = `full-path` additionally
   collects the known issues of those releases. `skipped_releases` then lists the releases you read this way.
   `new_components` = every product of **all** releases you read (Added and Updated) that has a Helm chart and is not
   used in `charts/` yet (shared rules, "New components").
2. **Read the project.** Every `charts/*/Chart.yaml` (dependencies: name, alias, version, repository). Determine the
   baseline (`<BASELINE>`, or the `Release_YY.MM` badge in `README.md`).
3. **Plan version changes** in `<DIR>/plan.json` (format in the shared rules): one `set` change per dependency whose
   chart appears in `release.json` with a higher version, in any chart under `charts/`; evidence = the release page
   the version comes from (`<RELEASE_NOTES_URL>` or a skipped release's page).
   Confirm each target with `helm show chart <repo>/<chart> --version <version>`. Add the `<UMBRELLA_CHART>` version
   minor bump (`internal:umbrella-version-bump`) and new components (shared rules).
4. **Plan settings moves.** Run `python3 .github/upgrade/values_migration.py plan <DIR>`. It adds one verified
   `migrate` change per place in the values files and writes `<DIR>/values-diff/summary.json`. Then read the summary:
   - keep the `migrate` changes (drop one only, as an open item, if the release notes contradict it);
   - every `affected_overrides` entry (setting removed upstream, no proven replacement) → one open item with file + setting;
   - every `pinned_image_tags` entry of a Tractus-X image → an image `set` change (shared rules).
5. **Open items** → put them straight into `plan.json` → `unresolved` (format in the shared rules). The workflow adds
   the standard ones itself afterwards (settings removed without a proven successor, new placeholder settings, known
   issues of the components in use, runtime, skipped releases), so add what only you can judge: items from the
   release notes and component migration guides that need a person, contradictions, unclear chart names.
   **Never write scripts** (`.py`, `.sh`) — you cannot run them; write data files only.
6. Run `python3 .github/upgrade/upgrade_tools.py plan-check <DIR>/plan.json --release <RELEASE>`; fix all errors.
   It also checks every planned Tractus-X chart version against the official Helm repository
   (`<DIR>/available-charts.json`): a version that is not published there must become `unresolved` with an open
   item (never planned as verified), and a version must be written exactly as the repository spells it.
7. **Tasks** → `<DIR>/tasks.json`: `{"chart_updater": ["…"], "security_reviewer": ["…"]}` — short, concrete focus points
   taken from this plan (component, file, setting), not generic advice.
8. **Plan overview** → `<DIR>/plan.md`: component | current | target | release | status | source; then the number of
   settings moves per file; then the open items.

## Phase `final` — summary and status
**Deliverables:** `<DIR>/summary.md`, `<DIR>/status.json`.
After you finish, two documents are generated from the results: `<DIR>/RELEASE-NOTES.md` (only the release changes
and the values file changes, with diagrams) and `<DIR>/CHECKS.md` (status, checks, security findings, open items —
your `summary.md` appears near its top).

Inputs: `plan.json`, `update-result.json`, `validation.json`, `preservation.json`, `security-report.json`,
`release.json`, `<DIR>/upgrade.patch` (check with `git apply --check -R <DIR>/upgrade.patch`; overview with
`git diff --stat "$(cat <DIR>/base-sha.txt)" -- charts/`).

1. **Status** → `<DIR>/status.json` `{"status": "...", "reasons": ["…"]}`:
   - `FAILED` — unplanned changes, or validation failures that are not pre-existing, or no patch;
   - `COMPLETE_WITH_BLOCKERS` — everything applied and valid, but blocker/high open items or critical/high security
     findings remain;
   - `COMPLETE` — none of the above.
   (An automatic check recomputes this; it can only make the status stricter.)
2. **Summary** → `<DIR>/summary.md`, at most ~25 lines, for a team lead, using only facts from the inputs:
   - one paragraph: what was upgraded (components, versions, how many values files / blocks were changed), and
     whether everything is valid;
   - **"Do before deploying"**: numbered, concrete actions (file + setting), most important first;
   - **"Can wait"**: items that only matter later (e.g. disabled components) or problems that existed before;
   - one line on what was deliberately not changed and why.
