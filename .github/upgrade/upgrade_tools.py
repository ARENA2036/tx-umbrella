#!/usr/bin/env python3
"""Deterministic guards for the Tractus-X upgrade agents.

  plan-check    validate plan.json schema, evidence URL allowlist, and that every planned Tractus-X chart version
                exists in the official Helm repository (available-charts.json)
  preservation  every chart change vs base must be a `verified|applied` plan change;
                no unplanned key removals, additions, value changes or files
"""
import argparse
import json
import os
import re
import subprocess
import sys
from urllib.parse import urlparse

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from values_migration import apply_ops_data, umbrella_chart  # noqa: E402

# Allowed evidence sources: URL prefixes from the workflow setting EVIDENCE_PREFIXES (space-separated).
EVIDENCE_PREFIXES = os.environ.get("EVIDENCE_PREFIXES", "").split()
ACTIONS = {"set", "add", "remove", "migrate"}
STATUSES = {"verified", "unresolved", "reverted", "applied", "skipped"}
ACTIVE = {"verified", "applied"}
SEVERITIES = {"blocker", "high", "medium", "info"}
# Upgrade tooling and run outputs: never Helm configuration, may stay uncommitted.
TOOLING = re.compile(r"^(\.claude/|\.github/upgrade/|\.github/workflows/tractusx-(release-)?upgrade\.yml$|\.act/|docs/upgrade/|\.secrets$|\.gitignore$)|(__pycache__|__MACOSX)/|(^|/)\.DS_Store$")


def evidence_ok(url, change):
    if not url:
        return False
    if url == "internal:validation-repair":
        return change.get("kind") == "repair" and bool(change.get("error"))
    if url == "internal:upstream-values-diff":
        return change.get("action") == "migrate" and bool(change.get("ops"))
    if url == "internal:umbrella-version-bump":
        umb = umbrella_chart()
        return bool(umb) and change.get("file") == os.path.join(umb, "Chart.yaml") and change.get("path") == "version"
    if urlparse(url).scheme != "https":
        return False
    if not EVIDENCE_PREFIXES:            # no allowlist configured: any https source is accepted
        return True
    return any(url.startswith(pfx) for pfx in EVIDENCE_PREFIXES)


def _norm_ver(v):
    return str(v or "").strip().lstrip("vV")


def _helm_versions(plan_path):
    """{chart name: [versions]} from available-charts.json next to plan.json (written by the workflow from
    HELM_INDEX_URL with `helm search repo --versions -o json`); None when the file is missing"""
    f = os.path.join(os.path.dirname(os.path.abspath(plan_path)), "available-charts.json")
    if not os.path.exists(f):
        return None
    out = {}
    try:
        for e in json.load(open(f)):
            out.setdefault(str(e.get("name", "")).split("/")[-1], []).append(str(e.get("version", "")))
    except Exception:  # noqa: BLE001
        return None
    return out


def _helm_repo_url():
    idx = os.environ.get("HELM_INDEX_URL", "").strip()
    return idx.rsplit("/", 1)[0].rstrip("/") if idx else ""


def _dep_of(change):
    """(chart name, repository, version) for a planned dependency version change or a new dependency, else None"""
    path, to = str(change.get("path", "")), change.get("to")
    if change.get("action") == "add" and isinstance(to, dict) and to.get("version") and to.get("name"):
        return to.get("name"), str(to.get("repository", "")), str(to.get("version"))
    m = re.match(r"^dependencies\[(.+)\]\.version$", path)
    if change.get("action") == "set" and m:
        key, name, repo = m.group(1), m.group(1), ""
        try:
            for d in (yaml.safe_load(open(change.get("file", ""))) or {}).get("dependencies") or []:
                if key in (d.get("name"), d.get("alias")):
                    name, repo = d.get("name"), str(d.get("repository", ""))
                    break
        except Exception:  # noqa: BLE001
            pass
        return name, repo, str(to)
    return None


def check_chart_versions(plan, plan_path, fix=False):
    """Every planned Tractus-X chart version must exist in the official Helm repository (fixed check, not the
    agent's word). With fix=True such changes are set to 'unresolved' and an open item is added instead."""
    avail, repo = _helm_versions(plan_path), _helm_repo_url()
    if avail is None or not repo:                      # no chart list or no repository address: nothing to compare
        return []
    errors, demoted = [], []
    for c in plan.get("changes", []):
        if c.get("status") not in ACTIVE:
            continue
        dep = _dep_of(c)
        if not dep:
            continue
        name, drepo, ver = dep
        if drepo.rstrip("/") != repo:
            continue                                   # local or third-party chart: not ours to check
        known = avail.get(name, [])
        exact = [v for v in known if _norm_ver(v) == _norm_ver(ver)]
        if exact and exact[0] != ver:
            msg = f"{c.get('id')}: {name} version '{ver}' is published as '{exact[0]}' - use that exact string"
            if fix:                                    # same version, other spelling (e.g. v0.5.0 vs 0.5.0)
                if isinstance(c.get("to"), dict):
                    c["to"]["version"] = exact[0]
                else:
                    c["to"] = exact[0]
                print(f"FIXED {name}: version '{ver}' written as published: '{exact[0]}'")
                continue
        elif exact:
            continue
        else:
            newest = known[0] if known else "none"
            msg = (f"{c.get('id')}: {name} {ver} is not in the Tractus-X Helm repository (newest: {newest}) "
                   f"- mark the change 'unresolved' and add an open item")
        if fix and not exact:
            c["status"], c["skip_reason"] = "unresolved", msg.split(": ", 1)[1]
            demoted.append((name, ver, known[0] if known else None, c.get("evidence_url")))
        else:
            errors.append(msg)
    if fix and demoted:
        cur = plan.setdefault("unresolved", [])
        seen = {u.get("title") for u in cur}
        for name, ver, newest, ev in demoted:
            title = f"{name} {ver} is not published in the Tractus-X Helm repository"
            if title in seen:
                continue
            cur.append({"id": f"U{len(cur) + 1:03d}", "severity": "medium", "component": name, "title": title,
                        "detail": f"The release notes name {ver}; the Helm repository's newest version is {newest or 'none'}.",
                        "operator_action": f"Re-run the upgrade once {name} {ver} is published, or add {newest} by hand if needed.",
                        "evidence_url": ev or ""})
            print(f"FIXED {name} {ver}: not in the Helm repository - set to unresolved, open item added")
    return errors


def cmd_plan_check(a):
    errors = []
    try:
        plan = json.load(open(a.plan))
    except Exception as e:  # noqa: BLE001
        print(f"cannot load plan: {e}")
        return 1
    for key in ("release", "base_sha", "components", "changes", "unresolved"):
        if key not in plan:
            errors.append(f"missing top-level key: {key}")
    if a.release and plan.get("release") != a.release:
        errors.append(f"release must be '{a.release}' (got {plan.get('release')!r})")
    ids = set()
    for c in plan.get("changes", []):
        cid = c.get("id", "?")
        if cid in ids:
            errors.append(f"{cid}: duplicate id")
        ids.add(cid)
        for k in ("file", "path", "action", "status"):
            if not c.get(k):
                errors.append(f"{cid}: missing {k}")
        if c.get("action") not in ACTIONS:
            errors.append(f"{cid}: invalid action {c.get('action')}")
        if c.get("status") not in STATUSES:
            errors.append(f"{cid}: invalid status {c.get('status')}")
        if not str(c.get("file", "")).startswith("charts/"):
            errors.append(f"{cid}: file must be under charts/")
        if c.get("status") in ACTIVE:
            if not evidence_ok(c.get("evidence_url"), c):
                errors.append(f"{cid}: verified change needs allow-listed evidence_url (got {c.get('evidence_url')})")
            if c.get("action") in {"set", "add"} and c.get("to") in (None, ""):
                errors.append(f"{cid}: set/add needs 'to'")
            if c.get("action") == "migrate" and (not c.get("ops") or not isinstance(c.get("prefix"), list)):
                errors.append(f"{cid}: migrate needs 'prefix' (list) and 'ops'")
    errors += check_chart_versions(plan, a.plan, fix=getattr(a, "fix_missing_charts", False))
    if getattr(a, "fix_missing_charts", False):
        json.dump(plan, open(a.plan, "w"), indent=2)
    for u in plan.get("unresolved", []):
        if u.get("severity") not in SEVERITIES:
            errors.append(f"{u.get('id', '?')}: invalid severity")
        if not u.get("operator_action"):
            errors.append(f"{u.get('id', '?')}: missing operator_action")
    for e in errors:
        print(f"ERROR {e}")
    print("plan-check:", "OK" if not errors else f"{len(errors)} error(s)")
    return 1 if errors else 0


def flatten(node, prefix=""):
    out = {}
    if isinstance(node, dict):
        if not node and prefix:
            out[prefix] = {}
        for k, v in node.items():
            out.update(flatten(v, f"{prefix}.{k}" if prefix else str(k)))
    elif isinstance(node, list):
        if not node and prefix:
            out[prefix] = []
        for i, v in enumerate(node):
            key = (v.get("alias") or v.get("name")) if isinstance(v, dict) else None
            out.update(flatten(v, f"{prefix}[{key if key else i}]"))
    else:
        out[prefix] = node
    return out


def norm(v):
    return json.dumps(v, sort_keys=True, default=str) if isinstance(v, (dict, list)) else str(v)


def load_yaml_text(text):
    docs = [d for d in yaml.safe_load_all(text) if d is not None]
    return docs[0] if len(docs) == 1 else {f"__doc{i}": d for i, d in enumerate(docs)}


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True)


def cmd_preservation(a):
    plan = json.load(open(a.plan))
    planned = [c for c in plan.get("changes", []) if c.get("status") in ACTIVE]
    migrations = {}
    for c in planned:
        if c.get("action") == "migrate":
            migrations.setdefault(c["file"], []).append(c)
    planned = [c for c in planned if c.get("action") != "migrate"]
    by_loc = {}
    for c in planned:
        if c.get("action") == "add" and isinstance(c.get("to"), dict):
            # a whole block (new dependency entry or values section): expand to its leaf paths
            for leaf, val in flatten(c["to"], c["path"]).items():
                by_loc[(c["file"], leaf)] = {**c, "path": leaf, "to": val}
        else:
            by_loc[(c["file"], c["path"])] = c

    changed = set(git("diff", "--name-only", a.base).stdout.split())
    changed |= set(git("ls-files", "--others", "--exclude-standard").stdout.split())

    violations, applied, checked = [], set(), []
    for f in sorted(changed):
        if TOOLING.match(f) or f.endswith(".tgz") or f.endswith("Chart.lock"):
            continue
        if not f.startswith("charts/"):
            violations.append({"file": f, "kind": "file-outside-allowed-paths"})
            continue
        if "/templates/" in f or not f.endswith((".yaml", ".yml")):
            violations.append({"file": f, "kind": "unplanned-non-values-file-change"})
            continue
        checked.append(f)
        base = git("show", f"{a.base}:{f}")
        try:
            before_data = load_yaml_text(base.stdout) if base.returncode == 0 else {}
            for mc in migrations.get(f, []):
                before_data = apply_ops_data(before_data, mc["prefix"], mc["ops"])
                applied.add(mc["id"])
            before = flatten(before_data)
            after = flatten(load_yaml_text(open(f).read())) if os.path.exists(f) else {}
        except yaml.YAMLError as e:
            violations.append({"file": f, "kind": "yaml-parse-error", "detail": str(e)[:300]})
            continue

        for p in before.keys() - after.keys():
            c = by_loc.get((f, p))
            if c and c["action"] == "remove":
                applied.add(c["id"])
            else:
                violations.append({"file": f, "path": p, "kind": "unplanned-removal", "was": norm(before[p])})
        for p in after.keys() - before.keys():
            c = by_loc.get((f, p))
            if c and c["action"] == "add" and norm(c.get("to")) == norm(after[p]):
                applied.add(c["id"])
            else:
                violations.append({"file": f, "path": p, "kind": "unplanned-addition", "now": norm(after[p])})
        for p in before.keys() & after.keys():
            if norm(before[p]) == norm(after[p]):
                continue
            c = by_loc.get((f, p))
            if c and c["action"] == "set" and norm(c.get("to")) == norm(after[p]):
                applied.add(c["id"])
            else:
                violations.append({"file": f, "path": p, "kind": "unplanned-value-change",
                                   "was": norm(before[p]), "now": norm(after[p])})

    result = {"ok": not violations, "base": a.base, "checked_files": checked,
              "applied_change_ids": sorted(applied), "violations": violations}
    with open(a.out, "w") as fh:
        json.dump(result, fh, indent=2)
    print(json.dumps({"ok": result["ok"], "violations": len(violations), "applied": len(applied)}))
    return 1 if (violations and a.strict) else 0


def cmd_status(a):
    """Recompute the final status from the result files; the agent's status can only be made stricter."""
    import glob as _g
    d = a.dir

    def load(n, default):
        try:
            return json.load(open(os.path.join(d, n)))
        except Exception:  # noqa: BLE001
            return default
    plan, val, pres = load("plan.json", {}), load("validation.json", {}), load("preservation.json", {})
    helm, sec = load("update-result.json", {}), load("security-report.json", {})
    agent = load("status.json", {})
    pre = set(helm.get("pre_existing_failures", []))
    failing = [c["name"] for c in val.get("checks", []) if c.get("status") == "fail" and c["name"] not in pre]
    reasons, status = [], "COMPLETE"
    if not pres.get("ok", False):
        status = "FAILED"; reasons.append("preservation check not ok")
    if failing:
        status = "FAILED"; reasons.append(f"validation failures not pre-existing: {', '.join(failing)}")
    unapplied = [c["id"] for c in plan.get("changes", []) if c.get("action") in ("set", "migrate") and c.get("status") == "verified"]
    if unapplied:
        status = "FAILED"; reasons.append(f"planned changes not applied: {', '.join(unapplied)}")
    skipped = [f"{c['id']} ({c.get('skip_reason') or c.get('reason', '')})" for c in plan.get("changes", [])
               if c.get("action") == "set" and c.get("status") == "skipped"]
    if not os.path.exists(os.path.join(d, "upgrade.patch")):
        status = "FAILED"; reasons.append("upgrade.patch missing")
    if status != "FAILED":
        blockers = [u for u in plan.get("unresolved", []) if u.get("severity") in ("blocker", "high")]
        sf = [f for f in sec.get("findings", []) if f.get("severity") in ("critical", "high")]
        if not sec or sec.get("missing") or "wrote no report" in str(sec.get("note", "")):
            reasons.append("security review did not finish (no security report) - review the changes by hand or run again")
            status = "COMPLETE_WITH_BLOCKERS"
        if not plan.get("unresolved") and not os.path.exists(os.path.join(d, "open-items.json")):
            reasons.append("the Release Planner recorded no open items - check the release known issues by hand")
            status = "COMPLETE_WITH_BLOCKERS"
        if skipped:
            status = "COMPLETE_WITH_BLOCKERS"; reasons.append(f"planned version/tag changes skipped: {'; '.join(skipped)}")
        if blockers or sf:
            status = "COMPLETE_WITH_BLOCKERS"
            reasons += [f"{len(blockers)} blocker/high unresolved item(s)"] if blockers else []
            reasons += [f"{len(sf)} critical/high security finding(s)"] if sf else []
    rank = {"COMPLETE": 0, "COMPLETE_WITH_BLOCKERS": 1, "FAILED": 2}
    claimed = agent.get("status")
    final = status if rank.get(claimed, -1) < rank[status] else claimed
    if claimed and claimed != final:
        reasons.append(f"agent claimed {claimed}; recomputed {final}")
    result = {"status": final, "computed": status, "agent_status": claimed,
              "reasons": (agent.get("reasons") or []) + [r for r in reasons if r not in (agent.get("reasons") or [])]}
    json.dump(result, open(os.path.join(d, "status.json"), "w"), indent=2)
    print(f"TRACTUS-X UPGRADE STATUS: {final}")
    for r in result["reasons"]:
        print(f"  - {r}")
    return 1 if final == "FAILED" and a.strict else 0


def _mm(text):
    """safe Mermaid label text"""
    t = str(text if text is not None else "").replace('"', "'").replace("<", "‹").replace(">", "›")
    return t.replace("‹br/›", "<br/>")


def _mid(text, used):
    base = re.sub(r"[^A-Za-z0-9]", "_", str(text)) or "n"
    i, k = base, 1
    while i in used:
        k += 1
        i = f"{base}_{k}"
    used.add(i)
    return i


def _setting_map(d, entry):
    """old setting -> new setting for every leaf touched by the proven renames (applies the ops to the upstream values)."""
    old_file = os.path.join(d, "values-diff", f"{entry['chart_dir']}__{entry['dependency']}.old.yaml")
    try:
        old = yaml.safe_load(open(old_file)) or {}
    except Exception:  # noqa: BLE001
        return []
    ops = [{k: v for k, v in o.items() if k != "evidence"} for o in entry.get("proven_renames", [])]
    roots = {tuple(o["path"] if o["op"] == "rename" else o["from"]) for o in ops}

    def leaves(node, path=()):
        if isinstance(node, dict) and node:
            for k, v in node.items():
                yield from leaves(v, path + (str(k),))
        else:
            yield path
    marked = {}
    for lp in leaves(old):
        if any(lp[:len(r)] == r for r in roots):
            cur = marked
            for k in lp[:-1]:
                cur = cur.setdefault(k, {})
            cur[lp[-1]] = "@@" + ".".join(lp)
    after = apply_ops_data(marked, [], ops)
    out = []
    for lp in leaves(after):
        cur = after
        for k in lp:
            cur = cur[k]
        if isinstance(cur, str) and cur.startswith("@@") and cur[2:] != ".".join(lp):
            out.append((cur[2:], ".".join(lp)))
    return sorted(out)


def _details(w, title, lines):
    """collapsible section (GitHub renders <details>)"""
    w(f"<details>\n<summary><b>{title}</b></summary>\n")
    for ln in lines:
        w(ln)
    w("\n</details>\n")


def _cell(v):
    return str(v if v is not None else "").replace("|", "\\|").replace("\n", " ")


def _run_data(d):
    """Everything both documents need, read from the run's result files."""
    def load(n, default):
        try:
            return json.load(open(os.path.join(d, n)))
        except Exception:  # noqa: BLE001
            return default
    r = {"d": d}
    r["plan"], r["val"], r["pres"] = load("plan.json", {}), load("validation.json", {}), load("preservation.json", {})
    r["upd"], r["sec"], r["st"], r["rel"] = load("update-result.json", {}), load("security-report.json", {}), load("status.json", {}), load("release.json", {})
    r["summ"] = load(os.path.join("values-diff", "summary.json"), [])
    plan, rel = r["plan"], r["rel"]
    r["release"] = plan.get("release") or rel.get("release") or "?"
    r["baseline"] = plan.get("baseline_release") or "your current version"
    r["status"] = r["st"].get("status", "UNKNOWN")
    ch = plan.get("changes", [])
    r["changes"] = ch
    r["ver"] = [c for c in ch if c.get("action") == "set" and re.match(r"^dependencies\[.+\]\.version$", str(c.get("path", "")))]
    r["newc"] = [c for c in ch if c.get("kind") == "new-component"]
    r["mig"] = [c for c in ch if c.get("action") == "migrate"]
    r["vals"] = [c for c in ch if c.get("action") != "migrate" and c not in r["ver"] and c not in r["newc"]
                 and "values" in os.path.basename(str(c.get("file", "")))]
    r["chartother"] = [c for c in ch if c.get("action") != "migrate" and c not in r["ver"] and c not in r["newc"] and c not in r["vals"]]
    r["comp_name"] = {x.get("chart"): p_.get("component") for p_ in rel.get("products", []) for x in p_.get("charts", []) if x.get("chart")}
    r["app_ver"] = {x["chart"]: ", ".join(p_.get("app_versions", [])) for p_ in rel.get("products", []) for x in p_.get("charts", []) if x.get("chart")}
    files = {}
    patch = os.path.join(d, "upgrade.patch")
    if os.path.exists(patch):
        cur = None
        for ln in open(patch, errors="replace"):
            if ln.startswith("diff --git a/"):
                cur = ln.split(" b/")[-1].strip()
                files[cur] = [0, 0]
            elif cur and ln.startswith("+") and not ln.startswith("+++"):
                files[cur][0] += 1
            elif cur and ln.startswith("-") and not ln.startswith("---"):
                files[cur][1] += 1
    r["files"] = files
    todos = []
    for f in sorted({c.get("file") for c in r["mig"] if c.get("status") == "applied"} | {c.get("file") for c in r["vals"]}):
        try:
            for i, ln in enumerate(open(f), 1):
                if "TODO(Tractus-X upgrade)" in ln:
                    todos.append((f, i, ln.split("TODO(Tractus-X upgrade):", 1)[-1].strip()))
        except (OSError, TypeError):
            pass
    r["todos"] = todos
    return r


def _sources(r):
    srcs = [r["rel"].get("url")] + list(r["plan"].get("sources_consulted", [])) + [
        c.get("evidence_url") for c in r["changes"] if str(c.get("evidence_url", "")).startswith("http")] + [
        os.environ.get("HELM_INDEX_URL"), os.environ.get("PROJECT_URL")]
    return list(dict.fromkeys(x for x in srcs if x))


def _chart_list(product):
    parts = []
    for x in product.get("charts", []):
        t = f"{x.get('chart')} {x.get('version')}" if x.get("chart") else f"{x.get('version')} (chart name not in the release notes)"
        if t not in parts:
            parts.append(t)
    return ", ".join(parts) or "no Helm chart"


def _write_release_notes(r):
    """RELEASE-NOTES.md: only the release changes and the values file changes (with diagrams)."""
    import datetime as _dt
    d, rel, release, baseline = r["d"], r["rel"], r["release"], r["baseline"]
    ver, newc, mig, vals, files, summ, comp_name = r["ver"], r["newc"], r["mig"], r["vals"], r["files"], r["summ"], r["comp_name"]
    mig_ok = [c for c in mig if c.get("status") == "applied"]
    value_files = [f for f in files if "values" in os.path.basename(f)]
    L = []
    w = L.append
    w(f"# Release notes — Tractus-X {release}\n")
    w(f"| | |\n|---|---|\n| From | {baseline} |\n| To | **{release}** |")
    if rel.get("url"):
        w(f"| Official release notes | {rel['url']} |")
    w(f"| Generated | {_dt.datetime.now(_dt.timezone.utc).strftime('%Y-%m-%d %H:%M UTC')} |\n")
    w("This document lists only **what changed with the release** and **what changed in your values files**. "
      "Checks, security findings and open items are in `CHECKS.md` next to this file.\n")

    # ================================================================ 1. release changes
    w("## 1 · Release changes\n")
    applied = [c for c in ver if c.get("status") == "applied"]
    undone = [c for c in ver if c.get("status") != "applied"]
    w(f"**{len(applied)} component(s)** moved to the versions of release {release}"
      + (f"; **{len(undone)}** not applied ({', '.join(str(c.get('component')) for c in undone)})." if undone else "."))
    w("")
    if ver:
        w("```mermaid\nflowchart LR")
        used = set()
        w(f'    subgraph BEFORE["Before · {_mm(baseline)}"]')
        w("        direction TB")
        pairs = []
        for c in ver:
            a_id, b_id = _mid("b_" + str(c.get("component")), used), _mid("a_" + str(c.get("component")), used)
            name = comp_name.get(c.get("component")) or c.get("component")
            w(f'        {a_id}["{_mm(name)}<br/>{_mm(c.get("from"))}"]')
            pairs.append((a_id, b_id, c, name))
        w("    end")
        w(f'    subgraph AFTER["After · {_mm(release)}"]')
        w("        direction TB")
        for a_id, b_id, c, name in pairs:
            w(f'        {b_id}["{_mm(name)}<br/><b>{_mm(c.get("to"))}</b>"]')
        w("    end")
        for a_id, b_id, c, name in pairs:
            w(f'    {a_id} -->|"{"updated" if c.get("status") == "applied" else _mm(c.get("status"))}"| {b_id}')
            w(f"    style {b_id} fill:{'#e6f4ea,stroke:#2e7d32' if c.get('status') == 'applied' else '#fdecea,stroke:#c62828'}")
        w("```\n")
        w("| Component | Chart | File | Before | After | App version | Status | Source |\n|---|---|---|---|---|---|---|---|")
        for c in ver:
            chn = c.get("component")
            w(f"| {_cell(comp_name.get(chn) or chn)} | `{_cell(chn)}` | `{_cell(c.get('file'))}` | {_cell(c.get('from'))} | "
              f"**{_cell(c.get('to'))}** | {_cell(r['app_ver'].get(chn, '—'))} | {_cell(c.get('status'))} | {_cell(c.get('evidence_url'))} |")
    else:
        w("No component versions changed.")
    for c in r["chartother"]:
        if str(c.get("path")) == "version":
            w(f"\nThe umbrella chart version (`{c.get('file')}`) moved from {c.get('from')} to **{c.get('to')}** ({c.get('status')}).")
    if newc:
        w("\n### New components added (disabled)\n")
        w("| Component | File | Added |\n|---|---|---|")
        for c in newc:
            w(f"| {_cell(c.get('component'))} | `{_cell(c.get('file'))}` | `{_cell(c.get('path'))}` ({_cell(c.get('status'))}) |")
    prods = rel.get("products", [])
    used_charts = ({c.get("chart") for c in r["plan"].get("components", [])} | {c.get("component") for c in ver}
                   | {c.get("component") for c in newc})
    others = [p_ for p_ in prods if not any(x.get("chart") in used_charts for x in p_.get("charts", []))]
    if others:
        w("")
        _details(w, f"Also in release {release}, not added - no Helm chart, chart unclear, or adding switched off ({len(others)})", [
            "| Component | Helm chart | Section |", "|---|---|---|"] + [
            f"| {_cell(p_.get('component'))} | {_cell(_chart_list(p_))} | {_cell(p_.get('section'))} |"
            for p_ in others])

    # ================================================================ 2. values file changes
    w("\n## 2 · Changes in your values files\n")
    if not (mig or vals or value_files):
        w("No values file was changed.\n")
    else:
        w(f"**{len(value_files)} values file(s)** changed. **{len(mig_ok)} block(s)** of settings were moved to new names "
          "— your own values (addresses, IDs, secrets) were kept, only the setting names changed.\n")
        renames = [e for e in summ if e.get("proven_renames")]
        for e in renames:
            w(f"### {comp_name.get(e['chart']) or e['chart']} {e['from']} → {e['to']}: renamed settings\n")
            smap = _setting_map(d, e)
            if smap:
                w("```mermaid\nflowchart LR")
                used = set()
                for src, dst in smap:
                    s_id, d_id = _mid("o_" + src, used), _mid("n_" + dst, used)
                    w(f'    {s_id}["{_mm(src)}"] --> {d_id}["{_mm(dst)}"]')
                    w(f"    style {d_id} fill:#e6f4ea,stroke:#2e7d32")
                w("```\n")
                w("| Old setting (your value was here) | New setting (your value is now here) |\n|---|---|")
                for src, dst in smap:
                    w(f"| `{src}` | `{dst}` |")
                w("")
            w("Why the new names are certain (proof from the new chart):\n")
            for o in e["proven_renames"]:
                src = ".".join(o["path"] if o["op"] == "rename" else o["from"])
                dst = ".".join(o["path"][:-1] + [o["to"]]) if o["op"] == "rename" else ".".join(o["to"])
                w(f"- `{src}` → `{dst}`: {o.get('evidence', '')}")
            w("")
        if mig or vals:
            w("### Changes per values file\n")
            per = {}
            for c in mig:
                per.setdefault(c.get("file"), [0, 0, set()])
                per[c.get("file")][0] += c.get("status") == "applied"
                per[c.get("file")][2].add(str(c.get("path")).split(".")[0])
            for c in vals:
                per.setdefault(c.get("file"), [0, 0, set()])
                per[c.get("file")][1] += 1
            w("| Values file | Blocks moved | Other changes | Lines + / − | Where in the file |\n|---|---|---|---|---|")
            for f, (m_, o_, where) in per.items():
                pl, mi = files.get(f, [0, 0])
                w(f"| `{f}` | {m_} | {o_} | {pl} / {mi} | {_cell(', '.join(sorted(where)) or '—')} |")
            w("")
        if vals:
            w("### Other values changes (e.g. image tags)\n")
            w("| File | Setting | Before | After | Status | Why |\n|---|---|---|---|---|---|")
            for c in vals:
                w(f"| `{_cell(c.get('file'))}` | `{_cell(c.get('path'))}` | {_cell(c.get('from'))} | {_cell(c.get('to'))} | "
                  f"{_cell(c.get('status'))} | {_cell(c.get('reason') or c.get('kind'))} |")
            w("")
        if mig:
            rows = ["| ID | File | Where | Steps | Status |", "|---|---|---|---|---|"]
            for c in mig:
                steps = []
                for o in c.get("ops", []):
                    if o["op"] == "rename":
                        steps.append(f"{'.'.join(o['path'])} → {o['to']}")
                    elif o["op"] == "move":
                        steps.append(f"{'.'.join(o['from'])} → {'.'.join(o['to'])}")
                    else:
                        steps.append("TODO note")
                rows.append(f"| {c.get('id')} | `{_cell(c.get('file'))}` | `{_cell(c.get('path'))}` | {_cell('; '.join(steps))} | {_cell(c.get('status'))} |")
            _details(w, f"Every moved block ({len(mig)})", rows)
        if r["todos"]:
            w(f"### New settings to fill in ({len(r['todos'])})\n")
            w("The new version adds settings without a value for your setup. A `# TODO(Tractus-X upgrade)` comment marks "
              "each place (`grep -rn \"TODO(Tractus-X upgrade)\" charts/`).\n")
            w("| File | Line | Note |\n|---|---|---|")
            for f, i, t in r["todos"]:
                w(f"| `{f}` | {i} | {_cell(t)} |")
            w("")
        aff = [(e, x) for e in summ for x in e.get("affected_overrides", [])]
        if aff:
            _details(w, f"Settings removed by the new version without a provable replacement — not changed ({len(aff)})", [
                "| Component | File | Your setting | Removed upstream key |", "|---|---|---|---|"] + [
                f"| {_cell(comp_name.get(e['chart']) or e['chart'])} {e['to']} | `{_cell(x['file'])}` | `{_cell(x['path'])}` | `{_cell(x['upstream_key'])}` |"
                for e, x in aff])

    w("## Sources\n")
    for u in _sources(r):
        w(f"- {u}")
    open(os.path.join(d, "RELEASE-NOTES.md"), "w").write("\n".join(L) + "\n")
    print(f"wrote {os.path.join(d, 'RELEASE-NOTES.md')} ({len(L)} lines)")


def _write_checks(r):
    """CHECKS.md: status, checks, security findings, open items, what to do (no diagrams)."""
    d, rel, release, status = r["d"], r["rel"], r["release"], r["status"]
    plan, val, pres, upd, sec = r["plan"], r["val"], r["pres"], r["upd"], r["sec"]
    checks = val.get("checks", [])
    pre = set(upd.get("pre_existing_failures", []))
    failed = [c for c in checks if c.get("status") == "fail"]
    real_failed = [c for c in failed if c["name"] not in pre]
    unres, findings = plan.get("unresolved", []), sec.get("findings", [])
    sev = ["blocker", "critical", "high", "medium", "low", "info"]
    rank = lambda x: sev.index(x) if x in sev else 9  # noqa: E731
    must = [u for u in unres if u.get("severity") in ("blocker", "high")] + [f for f in findings if f.get("severity") in ("critical", "high")]
    if not sec or sec.get("missing") or "wrote no report" in str(sec.get("note", "")):
        must.insert(0, {"id": "-", "severity": "high", "title": "The security review did not finish",
                        "detail": "The Security Reviewer wrote no report, so plain-text secrets, test keys, images and "
                                  "exposure were NOT checked in this run.",
                        "operator_action": "Run the upgrade again, or review the changes and values files by hand."})
    if not unres and not os.path.exists(os.path.join(d, "open-items.json")):
        must.insert(0, {"id": "-", "severity": "high", "title": "No open items were recorded",
                        "detail": "The Release Planner wrote no open items, so the release known issues were not "
                                  "turned into tasks.",
                        "operator_action": "Read the known issues in the release notes for the components you use."})
    later = [u for u in unres if u.get("severity") in ("medium", "low")] + [f for f in findings if f.get("severity") in ("medium", "low")]
    info = [u for u in unres if u.get("severity") == "info"] + [f for f in findings if f.get("severity") == "info"]
    icon = {"COMPLETE": "✅", "COMPLETE_WITH_BLOCKERS": "⚠️", "FAILED": "❌"}.get(status, "❔")
    meaning = {"COMPLETE": "Everything was upgraded and checked. Nothing needs a person before you deploy.",
               "COMPLETE_WITH_BLOCKERS": "Everything was upgraded and checked, but some items need a person before you deploy.",
               "FAILED": "The upgrade did not pass its checks. Do not use these changes yet."}.get(status, "See status.json.")
    L = []
    w = L.append
    w(f"# Checks and open items — Tractus-X {release} upgrade\n")
    w(f"{icon} **Status: `{status}`** — {meaning}\n")
    for x in r["st"].get("reasons", []):
        w(f"- {x}")
    w("\n**Nothing was deployed.** The changes were linted, rendered and schema-validated only.\n")
    if rel.get("kubernetes_version"):
        w(f"Tractus-X tested release {release} on Kubernetes {rel['kubernetes_version']}"
          + (f" with PostgreSQL ≥ {rel['postgresql_min']}" if rel.get("postgresql_min") else "") + ".\n")
    if rel.get("skipped_releases"):
        w(f"Releases between your baseline and the target, read for their versions: {', '.join(rel['skipped_releases'])}.\n")
    sm = os.path.join(d, "summary.md")
    if os.path.exists(sm) and os.path.getsize(sm):
        w("## Summary from the Release Planner\n")
        w(open(sm).read().strip() + "\n")
    w("## What needs a person\n")
    if must:
        w("### Before you deploy\n")
        for i, x in enumerate(sorted(must, key=lambda y: rank(y.get("severity"))), 1):
            act = x.get("operator_action") or x.get("recommendation") or ""
            where = f" (`{x['file']}`)" if x.get("file") else ""
            w(f"{i}. **{x.get('title')}**{where} — *{x.get('severity')}, {x.get('id')}*  ")
            if x.get("detail"):
                w(f"   {x['detail']}  ")
            if act:
                w(f"   ➜ **What to do:** {act}")
        w("")
    else:
        w("Nothing needs a person before you deploy.\n")
    if later:
        w("### Can wait\n")
        for x in sorted(later, key=lambda y: rank(y.get("severity"))):
            act = x.get("operator_action") or x.get("recommendation") or ""
            where = f" (`{x['file']}`)" if x.get("file") else ""
            w(f"- **{x.get('title')}**{where} — *{x.get('severity')}, {x.get('id')}*" + (f"  \n  ➜ {act}" if act else ""))
        w("")
    if info:
        w("### For information\n")
        for x in info:
            w(f"- {x.get('title')} — *{x.get('id')}*")
        w("")
    if findings:
        _details(w, f"All security findings ({len(findings)})", [
            "| ID | Severity | File | Setting | Finding | Detail | Recommendation |", "|---|---|---|---|---|---|---|"] + [
            f"| {x.get('id')} | {x.get('severity')} | `{_cell(x.get('file'))}` | `{_cell(x.get('path'))}` | {_cell(x.get('title'))} | "
            f"{_cell(x.get('detail'))} | {_cell(x.get('recommendation'))} |" for x in sorted(findings, key=lambda y: rank(y.get("severity")))])
    if unres:
        _details(w, f"All open items ({len(unres)})", [
            "| ID | Severity | Component | Item | Detail | What to do | Source |", "|---|---|---|---|---|---|---|"] + [
            f"| {u.get('id')} | {u.get('severity')} | {_cell(u.get('component'))} | {_cell(u.get('title'))} | {_cell(u.get('detail'))} | "
            f"{_cell(u.get('operator_action'))} | {_cell(u.get('evidence_url'))} |" for u in sorted(unres, key=lambda y: rank(y.get("severity")))])
    w("## Checks that were run\n")
    groups = {}
    for c in checks:
        g = c["name"].split(":")[0]
        g = {"helm-dependency-update": "Build every chart with its dependencies", "helm-lint": "Lint every chart",
             "template": "Render the umbrella with each values file", "kubeconform": "Validate the rendered Kubernetes files"}.get(g, g)
        ok_, all_ = groups.get(g, (0, 0))
        groups[g] = (ok_ + (c.get("status") == "pass"), all_ + 1)
    w("| Check | Passed |\n|---|---|")
    for g, (ok_, all_) in groups.items():
        w(f"| {g} | {'✅' if ok_ == all_ else '❌'} {ok_} / {all_} |")
    w(f"| Only planned changes, your settings kept | {'✅ yes' if pres.get('ok') else '❌ ' + str(len(pres.get('violations', []))) + ' violation(s)'} |")
    w(f"| Security review | {'❌ did not run' if (not sec or sec.get('missing') or 'wrote no report' in str(sec.get('note', ''))) else str(len(findings)) + ' finding(s)'} |")
    if real_failed:
        w("\n**Failed because of the upgrade:** " + ", ".join(f"`{c['name']}`" for c in real_failed))
    if failed and not real_failed:
        w("\n**Failed before the upgrade too (not caused by it):** " + ", ".join(f"`{c['name']}`" for c in failed))
    w("")
    if checks:
        _details(w, f"Every check ({len(checks)})", ["| Check | Result |", "|---|---|"] + [
            f"| `{_cell(c['name'])}` | {'✅ pass' if c.get('status') == 'pass' else '❌ fail'} |" for c in checks])
    for c in failed:
        tail = [x for x in str(c.get("log_tail", "")).splitlines() if x.strip() and "WARNING: Kubernetes configuration" not in x][-12:]
        _details(w, f"Error output of {c['name']}", ["```"] + tail + ["```"])
    if pres.get("violations"):
        _details(w, f"Unplanned changes found ({len(pres['violations'])})", ["| File | Setting | Kind | Before | After |", "|---|---|---|---|---|"] + [
            f"| `{_cell(v.get('file'))}` | `{_cell(v.get('path'))}` | {_cell(v.get('kind'))} | {_cell(v.get('was'))} | {_cell(v.get('now'))} |"
            for v in pres["violations"]])
    ids = set(upd.get("repairs", [])) | set(upd.get("reverted", []))
    if ids:
        w("### Repairs and undone changes by the Chart Updater\n")
        w("| ID | What | Where | Status | Why |\n|---|---|---|---|---|")
        for c in r["changes"]:
            if c.get("id") in ids or c.get("kind") == "repair" or c.get("status") == "reverted":
                w(f"| {c.get('id')} | `{_cell(c.get('path'))}` {_cell(c.get('from'))} → {_cell(c.get('to'))} | `{_cell(c.get('file'))}` | "
                  f"{_cell(c.get('status'))} | {_cell(c.get('error') or c.get('reason'))} |")
        w("")
    ki = rel.get("known_issues", [])
    if ki:
        _details(w, f"Known issues listed in the official {release} release notes ({sum(len(k.get('items', [])) for k in ki)})",
                 [f"- **{_cell(k.get('component'))}:** {_cell(i)}" for k in ki for i in k.get("items", [])])
    w("## How to use these changes\n")
    w("1. Handle every item under **Before you deploy**.")
    w("2. Fill in the new settings listed in `RELEASE-NOTES.md`.")
    w("3. Review the changes: `git diff -- charts/`, or apply them elsewhere with `git apply upgrade.patch`.")
    w("4. Test in a non-production cluster first.")
    w(f"5. After merging, update the `Release_YY.MM` badge in the repository README to `Release_{release}`.\n")
    w("## Sources\n")
    for u in _sources(r):
        w(f"- {u}")
    open(os.path.join(d, "CHECKS.md"), "w").write("\n".join(L) + "\n")
    print(f"wrote {os.path.join(d, 'CHECKS.md')} ({len(L)} lines)")


def _auto_open_items(d, plan):
    """standard open items built from the tools' own results (no agent needed): settings removed without a proven
    successor, new placeholder settings, known issues of the components in use, runtime, skipped releases"""
    items = []
    summ_f, rel_f = os.path.join(d, "values-diff", "summary.json"), os.path.join(d, "release.json")
    summary = json.load(open(summ_f)) if os.path.exists(summ_f) else []
    rel = json.load(open(rel_f)) if os.path.exists(rel_f) else {}
    used = {e.get("chart") for e in summary} | {c.get("chart") for c in plan.get("components", [])} \
        | {c.get("component") for c in plan.get("changes", []) if c.get("status") in ACTIVE}
    for e in summary:
        name, to, ev = e.get("chart"), e.get("to"), e.get("evidence_url") or ""
        if e.get("error"):
            items.append({"component": name, "severity": "high", "title": f"{name} {to}: upstream values could not be compared",
                          "detail": str(e["error"])[:300], "evidence_url": ev,
                          "operator_action": f"Compare the values of {name} {e.get('from')} and {to} by hand."})
        by_file = {}
        for o in e.get("affected_overrides", []):
            by_file.setdefault(o.get("file"), []).append(o.get("path"))
        for f, paths in sorted(by_file.items()):
            items.append({"component": name, "severity": "high",
                          "title": f"{name} {to}: {len(paths)} setting(s) in {f} removed upstream without a proven successor",
                          "detail": ", ".join(paths[:12]) + (" …" if len(paths) > 12 else ""), "evidence_url": ev,
                          "operator_action": f"Map these settings to {name} {to} by hand (see {d}/values-diff/), or remove them."})
        if e.get("new_changeme_keys") and e.get("occurrences"):
            keys = e["new_changeme_keys"]
            items.append({"component": name, "severity": "high",
                          "title": f"{name} {to}: new setting(s) with a placeholder default: {', '.join(keys[:6])}",
                          "detail": "Each place is marked with a TODO(Tractus-X upgrade) comment.", "evidence_url": ev,
                          "operator_action": "Set a real value for your environments (grep -rn \"TODO(Tractus-X upgrade)\" charts/)."})
    names = {str(x).lower() for x in used if x}
    for ki in rel.get("known_issues", []):
        comp = str(ki.get("component", ""))
        prod = next((p for p in rel.get("products", []) if p.get("component") == comp), {})
        charts = {str(c.get("chart", "")).lower() for c in prod.get("charts", [])}
        if not (charts & names) and comp.lower() not in names:
            continue                                   # only components used in this repository
        for t in ki.get("items", []):
            txt = str(t)
            sev = "blocker" if re.search(r"before upgrad|remediat|data migration|backup|must exist .{0,60}before", txt, re.I) else "medium"
            items.append({"component": comp, "severity": sev, "title": f"{comp}: {txt[:140]}", "detail": txt,
                          "evidence_url": rel.get("url", ""), "operator_action": "Read this known issue and act on it before deploying."})
    if rel.get("kubernetes_version") or rel.get("postgresql_min"):
        items.append({"component": "runtime", "severity": "medium",
                      "title": f"Release tested with Kubernetes {rel.get('kubernetes_version') or '?'}, PostgreSQL {rel.get('postgresql_min') or '?'}",
                      "detail": "Runtime used in the release's end-to-end test.", "evidence_url": rel.get("url", ""),
                      "operator_action": "Check your clusters and databases against these versions."})
    if rel.get("skipped_releases"):
        items.append({"component": "release", "severity": "info",
                      "title": f"Releases between your baseline and the target were read: {', '.join(map(str, rel['skipped_releases']))}",
                      "detail": "Their versions are included; read their known issues too.", "evidence_url": rel.get("url", ""),
                      "operator_action": "Read the known issues of these releases for the components you use."})
    return items


def _plan_md(d, plan):
    """plan.md from plan.json when the agent wrote none"""
    L = [f"# Upgrade plan: Tractus-X {plan.get('release', '?')} (baseline {plan.get('baseline_release', '?')})", "",
         "| Change | File | Setting | From | To | Status | Source |", "|---|---|---|---|---|---|---|"]
    for c in plan.get("changes", []):
        if c.get("action") == "migrate":
            continue
        to = c.get("to")
        to = to.get("version", "(new block)") if isinstance(to, dict) else to
        L.append(f"| {c.get('id')} | `{c.get('file')}` | `{c.get('path')}` | {c.get('from', '-')} | {to} | {c.get('status')} | {c.get('evidence_url', '')} |")
    mig = {}
    for c in plan.get("changes", []):
        if c.get("action") == "migrate":
            mig[c.get("file")] = mig.get(c.get("file"), 0) + 1
    L += ["", f"## Settings moves ({sum(mig.values())})", "", "| File | Moves |", "|---|---|"] + [f"| `{f}` | {n} |" for f, n in sorted(mig.items())]
    L += ["", f"## Open items ({len(plan.get('unresolved', []))})", ""] + \
         [f"- **{u.get('id')} {u.get('severity')}**: {u.get('title')}" for u in plan.get("unresolved", [])]
    open(os.path.join(d, "plan.md"), "w").write("\n".join(L) + "\n")


def cmd_open_items(a):
    """merge <DIR>/open-items.json (a JSON list of open items) into <DIR>/plan.json -> unresolved; safe to run again.
    --auto also adds the standard open items from the tools' results, and writes plan.md if it is missing."""
    plan_p, items_p = os.path.join(a.dir, "plan.json"), os.path.join(a.dir, "open-items.json")
    plan = json.load(open(plan_p))
    items = []
    if os.path.exists(items_p):
        try:
            items = json.load(open(items_p))
            items = items.get("unresolved", items.get("items", [])) if isinstance(items, dict) else items
        except Exception as e:  # noqa: BLE001
            print(f"open-items.json not readable ({e}) - skipped")
    if getattr(a, "auto", False):
        items = list(items) + _auto_open_items(a.dir, plan)
    cur = plan.setdefault("unresolved", [])
    seen = {(u.get("component"), u.get("title")) for u in cur}
    n = len(cur)
    for it in items:
        if not isinstance(it, dict) or not it.get("title") or (it.get("component"), it.get("title")) in seen:
            continue
        n += 1
        it = {"id": f"U{n:03d}", "severity": "info", **{k: v for k, v in it.items() if k != "id"}}
        if it["severity"] not in ("blocker", "high", "medium", "low", "info"):
            it["severity"] = "info"
        cur.append(it)
        seen.add((it.get("component"), it.get("title")))
    json.dump(plan, open(plan_p, "w"), indent=2)
    print(f"open items in plan.json: {len(cur)}")
    if getattr(a, "auto", False) and not os.path.exists(os.path.join(a.dir, "plan.md")):
        _plan_md(a.dir, plan)
        print("plan.md written from plan.json (the agent wrote none)")
    return 0


def cmd_release_notes(a):
    """Write RELEASE-NOTES.md (release + values changes, diagrams) and CHECKS.md (status, checks, open items) from the run's results."""
    r = _run_data(a.dir)
    _write_release_notes(r)
    _write_checks(r)
    return 0


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p1 = sub.add_parser("plan-check")
    p1.add_argument("plan")
    p1.add_argument("--release", help="expected target release, e.g. value of $RELEASE")
    p1.add_argument("--fix-missing-charts", action="store_true",
                    help="set planned chart versions that are not in the Helm repository to 'unresolved' (+ open item)")
    p2 = sub.add_parser("preservation")
    p2.add_argument("--base", required=True)
    p2.add_argument("--plan", required=True)
    p2.add_argument("--out", required=True)
    p2.add_argument("--strict", action="store_true")
    p3 = sub.add_parser("status")
    p3.add_argument("--dir", required=True)
    p3.add_argument("--strict", action="store_true")
    p4 = sub.add_parser("open-items")
    p4.add_argument("--dir", required=True)
    p4.add_argument("--auto", action="store_true", help="also add the standard open items and write plan.md if missing")
    p5 = sub.add_parser("release-notes")
    p5.add_argument("--dir", required=True)
    a = ap.parse_args()
    sys.exit({"plan-check": cmd_plan_check, "preservation": cmd_preservation, "status": cmd_status,
              "release-notes": cmd_release_notes, "open-items": cmd_open_items}[a.cmd](a))


if __name__ == "__main__":
    main()
