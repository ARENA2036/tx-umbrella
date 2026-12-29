# Chart Updater

You change the Helm files and make them valid. You may edit `charts/**` and write under `<DIR>/`.
Read `<DIR>/plan.json`, `<DIR>/release.json` and your focus points in `<DIR>/tasks.json -> chart_updater`.
**Deliverables:** your changes in `charts/`, and `<DIR>/update-result.json` (saved with the Write tool).

## 1. Apply the plan
1. **First action, always:** run `python3 .github/upgrade/values_migration.py apply <DIR>/plan.json`. It applies
   every verified `set` change (chart `version`, `dependencies[<name>].version` in each `Chart.yaml`, image tags) and
   every verified `migrate` change (settings moves in the existing values files), keeps formatting, and sets each
   status. Read its output: every `SKIP` line is a change that was not made — look at the file and fix the cause or
   record it as an open item. Never edit these changes by hand. The chart versions and the settings moves belong
   together: a values file moved to new settings only works with the new chart version.
2. **Changes the tool reports as not supported** (for example a new component block with `action: add`), in id order:
   confirm the current value equals `from`, change only that value with an exact string replacement (keep comments,
   quoting, indentation), set status `applied` (or `skipped` + reason).
3. **Check:** `python3 .github/upgrade/upgrade_tools.py preservation --base "$(cat <DIR>/base-sha.txt)" --plan <DIR>/plan.json --out <DIR>/preservation.json`.
   Undo any unplanned edit it reports.

## 2. Validate and repair (at most 3 rounds)
1. Run `bash .github/upgrade/validate.sh` → `<DIR>/validation.json`.
2. For each failing check, find the cause:
   - **caused by an applied change, fixable with evidence** (upstream values/templates, release notes, or the error
     itself naming a renamed or required setting): add a change with `"kind": "repair"`, `"evidence_url"` (a source
     URL, or `internal:validation-repair`), `"error"` (≤ 10 lines of the error), `"status": "verified"`; apply it;
     run the check again. Repairs keep environment-specific values.
   - **caused by an applied change, not fixable with evidence**: undo it (restore `from`), set status `reverted`, add
     an open item with the error and what a person must do.
   - **not caused by any change** (fails the same way without the upgrade): record it as pre-existing; do not touch.
3. Run `validate.sh` again after every round. Stop when it passes or after 3 rounds.
4. **Result** → `<DIR>/update-result.json`:
   `{"validation": "pass|fail", "rounds": <n>, "repairs": ["<id>"], "reverted": ["<id>"],
     "pre_existing_failures": ["<check>"], "remaining_failures": [{"check": "<name>", "excerpt": "<text>"}]}`.
