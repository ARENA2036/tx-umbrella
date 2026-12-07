#!/usr/bin/env python3
"""Values migration tool for the Tractus-X upgrade agents (no AI, deterministic).

  values_migration.py plan  <DIR>         Release Planner: for every dependency version change in <DIR>/plan.json, compare
                                          the upstream chart values (helm show values, old vs new), find every place your
                                          values files set that subchart (at any depth, e.g.
                                          <instance>.<bundle>.<subchart>) and add one
                                          verified `migrate` change per place to plan.json. Writes <DIR>/values-diff/.
  values_migration.py umbrella            print the umbrella chart directory (env UMBRELLA_CHART, else detected)
  values_migration.py apply <plan.json>   Chart Updater: apply every verified `set` change (Chart.yaml versions, dependency
                                          versions, image tags) and every verified `migrate` change to the files in place
                                          (formatting and comments preserved) and set its status. Safe to run again:
                                          values already at the target are left alone; a value that is neither the
                                          planned `from` nor `to` is skipped and reported, never overwritten.

Renames are only proposed when the upstream chart itself proves them:
  * segment rename   - several keys keep their sub-path under a new parent (a.* -> b.*), or one key with an
                       identical upstream description
  * meaning change   - same key, new description; a new key carries the old description
  * description move - a removed key's description now sits on another key
Removed keys without such proof are reported in values-diff/summary.json, never changed.
New upstream keys whose default contains CHANGEME get a TODO comment in your file.
"""
import difflib
import glob
import json
import os
import re
import subprocess
import sys

import yaml

import copy

# ----------------------------------------------------------------------------- data level

def _get_parent(d, path):
    for k in path[:-1]:
        if not isinstance(d, dict) or k not in d or not isinstance(d[k], dict):
            return None
        d = d[k]
    return d if isinstance(d, dict) else None


def has_path(d, path):
    p = _get_parent(d, path)
    return p is not None and path[-1] in p


def apply_ops_data(data, prefix, ops):
    """Return a deep copy of data with ops applied at prefix (skips ops whose source is absent)."""
    data = copy.deepcopy(data)
    root = data
    for k in prefix:
        if not isinstance(root, dict) or k not in root:
            return data
        root = root[k]
    for op in ops:
        if op["op"] == "rename":
            parent = _get_parent(root, op["path"])
            if parent is not None and op["path"][-1] in parent and op["to"] not in parent:
                parent[op["to"]] = parent.pop(op["path"][-1])
        elif op["op"] == "move":
            sp = _get_parent(root, op["from"])
            if sp is None or op["from"][-1] not in sp:
                continue
            val = sp.pop(op["from"][-1])
            node = root
            for k in op["to"][:-1]:
                node = node.setdefault(k, {})
            node[op["to"][-1]] = val
    return data

# ----------------------------------------------------------------------------- text level

def _indent(line):
    return len(line) - len(line.lstrip(" "))


def _skip(line):
    s = line.strip()
    return s == "" or s.startswith("#")


def _key_re(key):
    return re.compile(r"^(\s*)([\"']?)" + re.escape(key) + r"\2\s*:(\s|$)")


def _block_end(lines, start, base):
    last, i = start, start + 1
    while i < len(lines):
        ln = lines[i]
        if ln.strip() == "":
            i += 1
            continue
        if _indent(ln) <= base and not (ln.lstrip().startswith("#") and _indent(ln) > base):
            break
        last = i
        i += 1
    return last + 1


def locate(lines, path, start=0, end=None, ind=-1):
    """Find the line of the mapping key at `path`. Returns (idx, indent, block_end) or None. Lists are not descended."""
    end = len(lines) if end is None else end
    found = None
    for seg in path:
        rx = _key_re(seg)
        child_ind, found, i = None, None, start
        while i < end:
            ln = lines[i]
            if _skip(ln):
                i += 1
                continue
            li = _indent(ln)
            if li <= ind:
                break
            if child_ind is None:
                child_ind = li
            if li == child_ind and not ln.lstrip().startswith("- ") and rx.match(ln):
                found = i
                break
            i += 1
        if found is None:
            return None
        ind = _indent(lines[found])
        start, end = found + 1, _block_end(lines, found, ind)
    return found, ind, end


def _child_indent(lines, idx, ind, end):
    for j in range(idx + 1, end):
        if not _skip(lines[j]):
            return _indent(lines[j])
    return ind + 2


def _doc_start(lines, idx):
    """first index of the comment lines directly above idx at the same indent"""
    k = idx
    while k - 1 >= 0 and lines[k - 1].strip().startswith("#") and _indent(lines[k - 1]) == _indent(lines[idx]):
        k -= 1
    return k


def apply_ops_text(text, prefix, ops):
    """Apply ops in place on YAML text, preserving formatting and comments. Returns (text, applied_count)."""
    lines = text.split("\n")
    base = locate(lines, prefix) if prefix else (-1, -1, len(lines))
    if base is None:
        return text, 0
    applied = 0
    for op in ops:
        base = locate(lines, prefix) if prefix else (-1, -1, len(lines))
        b_idx, b_ind, b_end = base
        rs, re_ = b_idx + 1, b_end
        if op["op"] == "rename":
            hit = locate(lines, op["path"], rs, re_, b_ind)
            if hit is None or locate(lines, op["path"][:-1] + [op["to"]], rs, re_, b_ind) is not None:
                continue
            i = hit[0]
            lines[i] = _key_re(op["path"][-1]).sub(lambda m: f"{m.group(1)}{m.group(2)}{op['to']}{m.group(2)}:{m.group(3)}",
                                                   lines[i], count=1)
            applied += 1
        elif op["op"] == "move":
            src = locate(lines, op["from"], rs, re_, b_ind)
            if src is None:
                continue
            s_idx, s_ind, s_end = src
            m = re.match(r"^\s*[\"']?[^:]+[\"']?\s*:\s*(.*)$", lines[s_idx])
            value = m.group(1) if m else ""
            if value.strip() == "" or s_end - s_idx > 1:        # only scalar leaves
                continue
            ds = _doc_start(lines, s_idx)
            doc = [l.strip() for l in lines[ds:s_idx]]          # carry the doc comments along
            del lines[ds:s_idx + 1]
            # destination
            b_idx, b_ind, b_end = locate(lines, prefix) if prefix else (-1, -1, len(lines))
            rs, re_ = b_idx + 1, b_end
            dparent = locate(lines, op["to"][:-1], rs, re_, b_ind) if op["to"][:-1] else (b_idx, b_ind, b_end)
            if dparent is None:
                # create the parent chain right where the source's top-level block starts
                anchor = locate(lines, op["from"][:1], rs, re_, b_ind)
                at = _doc_start(lines, anchor[0]) if anchor else re_
                ind = _child_indent(lines, b_idx, b_ind, b_end) if b_idx >= 0 else 0
                new = []
                for d, k in enumerate(op["to"][:-1]):
                    new.append(" " * (ind + 2 * d) + f"{k}:")
                li = " " * (ind + 2 * len(op["to"][:-1]))
                new += [li + d for d in doc] + [li + f"{op['to'][-1]}: {value}"]
                lines[at:at] = new
            else:
                p_idx, p_ind, p_end = dparent
                ci = _child_indent(lines, p_idx, p_ind, p_end)
                # insert as first child (keeps it next to the parent key)
                lines[p_idx + 1:p_idx + 1] = [" " * ci + d for d in doc] + [" " * ci + f"{op['to'][-1]}: {value}"]
            applied += 1
        elif op["op"] == "todo":
            hit = locate(lines, op["path"], rs, re_, b_ind) if op["path"] else (b_idx, b_ind, b_end)
            if hit is None:
                continue
            p_idx, p_ind, p_end = hit
            comment = f"# TODO(Tractus-X upgrade): {op['text']}"
            if any(comment in lines[j] for j in range(p_idx, p_end)):
                continue
            ci = _child_indent(lines, p_idx, p_ind, p_end)
            last = p_end
            while last - 1 > p_idx and lines[last - 1].strip() == "":
                last -= 1
            lines.insert(last, " " * ci + comment)
            applied += 1
    return "\n".join(lines), applied


def find_occurrences(data, key, path=()):
    """All paths (tuples) where `key` maps to a dict, at any depth (lists not descended)."""
    out = []
    if isinstance(data, dict):
        for k, v in data.items():
            if k == key and isinstance(v, dict):
                out.append(path + (k,))          # do not look inside: the subchart's own keys may reuse the name
            elif isinstance(v, dict):
                out.extend(find_occurrences(v, key, path + (k,)))
    return out


# ---------------------------------------------------------------- analysis

VALUES_FILES = []


def vkey(v):
    return tuple(int(x) if x.isdigit() else x for x in str(v).lstrip("v").replace("-", ".").split("."))


def show_values(repo, chart, version):
    if str(repo).startswith("oci://"):
        cmd = ["helm", "show", "values", f"{repo.rstrip('/')}/{chart}", "--version", str(version)]
    else:
        cmd = ["helm", "show", "values", chart, "--repo", repo, "--version", str(version)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    return (r.stdout, None) if r.returncode == 0 else (None, (r.stderr or r.stdout).strip()[-400:])


def flatten(node, prefix=""):
    res = {}
    if isinstance(node, dict):
        if not node and prefix:
            res[prefix] = {}
        for k, v in node.items():
            res.update(flatten(v, f"{prefix}.{k}" if prefix else str(k)))
    else:
        res[prefix] = node
    return res


def descriptions(text):
    """helm-docs style: '# -- text' lines directly above a key. Returns {dotted.path: text}."""
    res, stack, pending = {}, [], []
    for ln in text.split("\n"):
        s = ln.strip()
        if s.startswith("# --"):
            pending.append(s[4:].strip())
            continue
        if s.startswith("#") or not s:
            if not s:
                pending = []
            continue
        m = re.match(r"^(\s*)([\"']?)([^\s\"':#][^:#\"']*)\2\s*:(\s|$)", ln)
        if not m or s.startswith("- "):
            pending = []
            continue
        ind = len(m.group(1))
        while stack and stack[-1][0] >= ind:
            stack.pop()
        stack.append((ind, m.group(3).strip()))
        if pending:
            res[".".join(k for _, k in stack)] = " ".join(pending)
        pending = []
    return res


def norm(t):
    return re.sub(r"[^a-z0-9 ]+", " ", (t or "").lower()).split()


def sim(a, b):
    return difflib.SequenceMatcher(None, " ".join(norm(a)), " ".join(norm(b))).ratio() if a and b else 0.0


def contains(a, b):
    na, nb = " ".join(norm(a)), " ".join(norm(b))
    return bool(na) and len(na) >= 12 and na in nb


def infer(old_f, new_f, old_d, new_d):
    removed = [k for k in old_f if k not in new_f and not any(n.startswith(k + ".") for n in new_f)]
    added = [k for k in new_f if k not in old_f and not any(o.startswith(k + ".") for o in old_f)]
    ops, mapped = [], {}

    # 1) meaning changes: same key, different description, an added key carries the old description
    for k in old_f:
        if k in new_f and old_d.get(k) and new_d.get(k) and sim(old_d[k], new_d[k]) < 0.6:
            cand = [(sim(old_d[k], new_d.get(a)), a) for a in added
                    if a.rsplit(".", 1)[0] == k.rsplit(".", 1)[0] and new_d.get(a)]
            cand = [c for c in cand if c[0] >= 0.85]
            if cand:
                a = max(cand)[1]
                ops.append({"op": "rename", "path": k.split("."), "to": a.rsplit(".", 1)[-1],
                            "evidence": f"upstream description of '{k}' changed ('{old_d[k]}' -> '{new_d[k]}'); "
                                        f"'{a}' now carries '{new_d[a]}'"})
                added.remove(a)
                mapped[k] = a

    # 2) segment renames (iterative): same path except one segment
    seg_ops, cur = [], {r: r for r in removed}
    for _ in range(3):
        cands = {}
        for r, cr in cur.items():
            rs = cr.split(".")
            for n in added:
                ns = n.split(".")
                if len(ns) != len(rs):
                    continue
                diff = [i for i in range(len(rs)) if rs[i] != ns[i]]
                if len(diff) == 1:
                    i = diff[0]
                    cands.setdefault((tuple(rs[:i]), rs[i], ns[i]), []).append((r, n))
        accepted = False
        for (parent, a, b), pairs in sorted(cands.items(), key=lambda x: -len(x[1])):
            same_desc = all(sim(old_d.get(r), new_d.get(n)) >= 0.9 for r, n in pairs)
            if len(pairs) >= 2 or same_desc:
                path = list(parent) + [a]
                if any(o["path"] == path for o in seg_ops):
                    continue
                why = (f"{len(pairs)} keys keep their sub-path under '{'.'.join(list(parent) + [b])}'"
                       if len(pairs) >= 2 else f"identical upstream description: '{new_d.get(pairs[0][1])}'")
                seg_ops.append({"op": "rename", "path": path, "to": b, "evidence": why})
                pre = ".".join(path)
                cur = {r: (".".join(list(parent) + [b]) + cr[len(pre):] if cr == pre or cr.startswith(pre + ".") else cr)
                       for r, cr in cur.items()}
                accepted = True
        if not accepted:
            break
    resolved = {r for r, cr in cur.items() if cr in new_f}

    # 3) description moves for the rest
    for r in removed:
        if r in resolved or not old_d.get(r):
            continue
        cand = [n for n in new_f if new_d.get(n) and contains(old_d[r], new_d[n])
                and (n in added or n in mapped)]
        if len(cand) == 1:
            n = cand[0]
            ops.append({"op": "move", "from": r.split("."), "to": n.split("."),
                        "evidence": f"upstream description of '{r}' ('{old_d[r]}') is now on '{n}' ('{new_d[n]}')"})
            resolved.add(r)
    unresolved = sorted(r for r in removed if r not in resolved)
    # order: meaning-change renames, moves, then segment renames (shallow first)
    ordered = [o for o in ops if o["op"] == "rename"] + [o for o in ops if o["op"] == "move"] + \
              sorted(seg_ops, key=lambda o: len(o["path"]))
    todos = sorted(k for k, v in new_f.items() if k not in old_f and isinstance(v, str) and "CHANGEME" in v.upper())
    return ordered, unresolved, todos, removed, added




def umbrella_chart(root="charts"):
    """The umbrella chart directory: env UMBRELLA_CHART, else the local chart that no other local chart depends on
    and that has the most local (file://) dependencies."""
    if os.environ.get("UMBRELLA_CHART"):
        return os.environ["UMBRELLA_CHART"].rstrip("/")
    deps, used = {}, set()
    for cy in glob.glob(os.path.join(root, "*", "Chart.yaml")):
        dname = os.path.basename(os.path.dirname(cy))
        try:
            c = yaml.safe_load(open(cy)) or {}
        except yaml.YAMLError:
            c = {}
        local = [os.path.basename(x["repository"][7:].rstrip("/")) for x in (c.get("dependencies") or [])
                 if str(x.get("repository", "")).startswith("file://")]
        deps[dname] = (local, len(c.get("dependencies") or []))
        used.update(local)
    roots = [n for n in deps if n not in used]
    if not roots:
        return ""
    best = max(roots, key=lambda n: (len(deps[n][0]), deps[n][1], n))
    return os.path.join(root, best)


def _dep_changes(plan):
    """dependency version changes from plan.json: (chart_dir, dep dict, from, to)"""
    out = []
    for c in plan.get("changes", []):
        m = re.match(r"^dependencies\[(.+)\]\.version$", str(c.get("path", "")))
        if not m or c.get("action") != "set" or c.get("status") not in ("verified", "applied"):
            continue
        f = c.get("file", "")
        if not (f.startswith("charts/") and f.endswith("Chart.yaml")) or not os.path.exists(f):
            continue
        chart = yaml.safe_load(open(f)) or {}
        dep = next((x for x in chart.get("dependencies") or [] if (x.get("alias") or x.get("name")) == m.group(1)
                    or x.get("name") == m.group(1)), None)
        if dep:
            out.append((os.path.basename(os.path.dirname(f)), dep, str(c.get("from") or dep.get("version")), str(c["to"])))
    return out


def cmd_plan(d):
    plan_path = os.path.join(d, "plan.json")
    plan = json.load(open(plan_path))
    out = os.path.join(d, "values-diff")
    os.makedirs(out, exist_ok=True)
    global VALUES_FILES
    VALUES_FILES = sorted(glob.glob("charts/*/values*.yaml") + glob.glob("charts/values-*.yaml"))
    deps_by_chart, target_by_chart = {}, {}
    for chartdir, dep, cur, new in _dep_changes(plan):
        deps_by_chart.setdefault(chartdir, []).append({**dep, "version": cur})
        target_by_chart[dep["name"]] = {"version": new, "evidence_url": "internal:upstream-values-diff"}
    summary, proposals = [], []
    for chartdir, deps in sorted(deps_by_chart.items()):
        for dep in deps or []:
            name, cur, repo = dep.get("name"), str(dep.get("version", "")), dep.get("repository", "")
            tgt = target_by_chart.get(name)
            if not tgt or str(repo).startswith("file://") or not cur or any(c in cur for c in "^~x*><"):
                continue
            new = str(tgt["version"])
            if vkey(new) <= vkey(cur):
                continue
            key = dep.get("alias") or name
            base = os.path.join(out, f"{chartdir}__{key}")
            old_txt, e1 = show_values(repo, name, cur)
            new_txt, e2 = show_values(repo, name, new)
            entry = {"chart_dir": chartdir, "dependency": key, "chart": name, "from": cur, "to": new,
                     "repository": repo, "evidence_url": tgt.get("evidence_url")}
            if e1 or e2:
                entry["error"] = e1 or e2
                summary.append(entry)
                continue
            open(base + ".old.yaml", "w").write(old_txt)
            open(base + ".new.yaml", "w").write(new_txt)
            open(base + ".diff", "w").writelines(difflib.unified_diff(
                old_txt.splitlines(True), new_txt.splitlines(True), f"{name}-{cur}/values.yaml", f"{name}-{new}/values.yaml"))
            old_f, new_f = flatten(yaml.safe_load(old_txt) or {}), flatten(yaml.safe_load(new_txt) or {})
            ops, unresolved, todos, removed, added = infer(old_f, new_f, descriptions(old_txt), descriptions(new_txt))

            occurrences, affected, pinned = [], [], []
            for vf in VALUES_FILES:
                try:
                    data = yaml.safe_load(open(vf)) or {}
                except yaml.YAMLError:
                    continue
                for occ in find_occurrences(data, key):
                    block = data
                    for k in occ:
                        block = block[k]
                    ov = flatten(block)
                    applicable, cur_block = [], block
                    for op in ops:                      # check each step on the block as it looks after the previous steps
                        src = op["path"] if op["op"] == "rename" else op["from"]
                        if has_path(cur_block, src):
                            clean = {k: v for k, v in op.items() if k != "evidence"}
                            applicable.append(clean)
                            cur_block = apply_ops_data(cur_block, [], [clean])
                    # TODO comments for new CHANGEME keys whose parent block exists after migration
                    after = apply_ops_data(block, [], applicable)
                    seen = set()
                    for t in todos:
                        parent = t.split(".")[:-1]
                        if parent and has_path(after, parent) and not has_path(after, t.split(".")) and ".".join(parent) not in seen:
                            applicable.append({"op": "todo", "path": parent,
                                               "text": f"{name} {new} adds '{t}' (upstream default '{new_f[t]}') - set it if your setup needs it"})
                            seen.add(".".join(parent))
                    for k in ov:
                        hit = next((r for r in unresolved if k == r or k.startswith(r + ".")), None)
                        if hit:
                            affected.append({"file": vf, "path": ".".join(occ) + "." + k, "upstream_key": hit, "reason": "removed upstream, no proven successor"})
                        if k.endswith(".tag") and "image" in k:
                            pinned.append({"file": vf, "path": ".".join(occ) + "." + k, "value": str(ov[k])})
                    occurrences.append({"file": vf, "prefix": list(occ), "migration_ops": len([o for o in applicable if o["op"] != "todo"])})
                    if applicable:
                        proposals.append({"file": vf, "path": ".".join(occ), "prefix": list(occ), "chart": name,
                                          "from": cur, "to": new, "ops": applicable})
            entry.update({"diff_file": base + ".diff", "removed_keys": removed, "added_keys_count": len(added),
                          "proven_renames": ops, "removed_without_successor": unresolved, "new_changeme_keys": todos,
                          "occurrences": occurrences, "affected_overrides": affected, "pinned_image_tags": pinned})
            summary.append(entry)

    # Overlays and environment files are layered on top of the umbrella chart's values.yaml: a TODO for a key that the
    # base file already sets (after its own migration) is noise - drop it.
    umb = umbrella_chart()
    base_f = os.path.join(umb, "values.yaml") if umb else ""
    if base_f and os.path.exists(base_f):
        base = yaml.safe_load(open(base_f)) or {}
        for p in proposals:
            if p["file"] == base_f:
                base = apply_ops_data(base, p["prefix"], [o for o in p["ops"] if o["op"] != "todo"])
        for p in proposals:
            if p["file"] == base_f or not (p["file"].startswith(umb + "/") or p["file"].startswith("charts/values-")):
                continue
            keep = []
            for o in p["ops"]:
                if o["op"] == "todo":
                    key = re.search(r"adds '([^']+)'", o["text"])
                    if key and has_path(base, list(p["prefix"]) + key.group(1).split(".")):
                        continue
                keep.append(o)
            p["ops"] = keep
        proposals[:] = [p for p in proposals if p["ops"]]
    json.dump(summary, open(os.path.join(out, "summary.json"), "w"), indent=2)
    json.dump(proposals, open(os.path.join(out, "proposed_migrations.json"), "w"), indent=2)

    # replace earlier migrate entries with the fresh ones (status verified)
    evidence = {e["chart"]: "; ".join(o["evidence"] for o in e.get("proven_renames", [])) for e in summary if "error" not in e}
    plan["changes"] = [c for c in plan.get("changes", []) if c.get("action") != "migrate"]
    for i, p in enumerate(proposals, 1):
        plan["changes"].append({
            "id": f"M{i:03d}", "component": p["chart"], "kind": "values-migration", "action": "migrate",
            "file": p["file"], "path": p["path"], "prefix": p["prefix"], "ops": p["ops"], "status": "verified",
            "evidence_url": "internal:upstream-values-diff",
            "reason": f"{p['chart']} {p['from']} -> {p['to']}: {evidence.get(p['chart'], '')}"[:600]})
    json.dump(plan, open(plan_path, "w"), indent=2)

    for e in summary:
        if "error" in e:
            print(f"{e['chart_dir']}/{e['dependency']}: {e['from']} -> {e['to']}  ERROR {e['error'][:120]}")
            continue
        print(f"{e['chart_dir']}/{e['dependency']}: {e['from']} -> {e['to']}  proven_renames={len(e['proven_renames'])} "
              f"places={len(e['occurrences'])} removed_without_successor={len(e['affected_overrides'])} "
              f"pinned_tags={len(e['pinned_image_tags'])}")
        for o in e["proven_renames"]:
            src = ".".join(o["path"] if o["op"] == "rename" else o["from"])
            dst = o["to"] if o["op"] == "rename" else ".".join(o["to"])
            print(f"    {o['op']:6} {src} -> {dst}   ({o['evidence']})")
    print(f"added {len(proposals)} migrate change(s) to {plan_path}; details in {out}/summary.json")


_SCALAR = re.compile(r"^(\s*(?:-\s+)?[\"']?[\w.\-/]+[\"']?\s*:\s*)([\"']?)([^\"'#\s]*)\2(\s*(?:#.*)?)$")


def _set_line(lines, i, frm, to):
    """replace the scalar on line i; returns 'set' | 'already' | 'mismatch:<value>'"""
    m = _SCALAR.match(lines[i].rstrip("\n"))
    if not m:
        return "mismatch:<not a scalar>"
    cur = m.group(3)
    if cur == str(to):
        return "already"
    if frm not in (None, "") and cur != str(frm):
        return f"mismatch:{cur}"
    nl = "\n" if lines[i].endswith("\n") else ""
    lines[i] = f"{m.group(1)}{m.group(2)}{to}{m.group(2)}{m.group(4)}{nl}"
    return "set"


def _find_dep_version(lines, name):
    """line index of `version:` of the dependency whose name or alias is `name` (top-level `dependencies:` list)"""
    top = next((i for i, l in enumerate(lines) if re.match(r"^dependencies\s*:", l)), None)
    if top is None:
        return None
    end = _block_end(lines, top, 0)
    items, cur = [], None
    for i in range(top + 1, end):
        s = lines[i].strip()
        if s.startswith("- "):
            cur = [i]
            items.append(cur)
        elif cur is not None:
            cur.append(i)
    for it in items:
        keys = {}
        for i in it:
            m = re.match(r"^\s*(?:-\s+)?([\w\-]+)\s*:\s*[\"']?([^\"'#\s]*)", lines[i])
            if m:
                keys.setdefault(m.group(1), (i, m.group(2)))
        if name in (keys.get("name", (0, None))[1], keys.get("alias", (0, None))[1]) and "version" in keys:
            return keys["version"][0]
    return None


def apply_set(c, dry=False):
    """apply one verified `set` change in place. Supports Chart.yaml `version`, `appVersion`,
    `dependencies[<name|alias>].version`, and dotted scalar paths in any YAML file (e.g. an image tag)."""
    f, path = c.get("file", ""), str(c.get("path", ""))
    if not os.path.exists(f):
        return "skipped", f"{f} not found"
    lines = open(f).read().splitlines(True)
    m = re.match(r"^dependencies\[(.+)\]\.version$", path)
    if m:
        idx = _find_dep_version(lines, m.group(1))
    elif "[" not in path:
        hit = locate(lines, path.split("."))
        idx = hit[0] if hit else None
    else:
        idx = None
    if idx is None:
        return "skipped", f"path '{path}' not found in {f}"
    r = _set_line(lines, idx, c.get("from"), c.get("to"))
    if r.startswith("mismatch"):
        return "skipped", f"current value '{r.split(':', 1)[1]}' is not the planned 'from' {c.get('from')!r}"
    if r == "set" and not dry:
        open(f, "w").write("".join(lines))
    return "applied", ("already at target" if r == "already" else "")


def cmd_apply(plan_path, dry=False):
    plan = json.load(open(plan_path))
    done = skipped = 0
    for c in plan.get("changes", []):
        if c.get("action") != "set" or c.get("status") not in ("verified", "applied"):
            continue
        st, why = apply_set(c, dry)
        if st == "applied":
            c["status"] = "applied"
            done += 1
            print(f"OK   {c['id']} {c['file']} {c['path']}: {c.get('from')} -> {c.get('to')} {why}".rstrip())
        else:
            c["status"], c["skip_reason"] = "skipped", why
            skipped += 1
            print(f"SKIP {c['id']} {c['file']} {c['path']}: {why}")
    print(f"version/tag changes applied: {done}, skipped: {skipped}{' (dry run)' if dry else ''}")
    done = skipped = 0
    for c in plan.get("changes", []):
        if c.get("action") != "migrate" or c.get("status") != "verified":
            continue
        f = c["file"]
        if not os.path.exists(f):
            c["status"], c["reason"] = "skipped", f"{f} not found"
            skipped += 1
            continue
        res, n = apply_ops_text(open(f).read(), c["prefix"], c["ops"])
        if n == 0:
            c["status"], c["reason"] = "skipped", "no operation applicable (sources not found at prefix)"
            skipped += 1
            print(f"SKIP {c['id']} {f} {'.'.join(c['prefix'])}")
            continue
        if not dry:
            open(f, "w").write(res)
        c["status"] = "applied"
        done += 1
        print(f"OK   {c['id']} {f} {'.'.join(c['prefix'])}: {n} op(s)")
    if not dry:
        json.dump(plan, open(plan_path, "w"), indent=2)
    print(f"migrations applied: {done}, skipped: {skipped}{' (dry run)' if dry else ''}")


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "umbrella":
        print(umbrella_chart())
        sys.exit(0)
    if len(sys.argv) < 3 or sys.argv[1] not in ("plan", "apply"):
        sys.exit("usage: values_migration.py plan <DIR> | apply <plan.json> [--dry-run] | umbrella")
    if sys.argv[1] == "plan":
        cmd_plan(sys.argv[2])
    else:
        cmd_apply(sys.argv[2], "--dry-run" in sys.argv)
