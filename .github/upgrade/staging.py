#!/usr/bin/env python3
"""Staging test deployment helper (no AI, deterministic). Used by .github/workflows/tractusx-staging.yml.

  staging.py hosts   <rendered.yaml>                       print every Ingress host the release would create
  staging.py rewrite --hosts <file> --tag <tx2609> --out <dir> <values.yaml>...
                                                           copy the values files to <dir>, giving every host of this
                                                           release its own name: a.staging.x.de -> a-tx2609.staging.x.de
                                                           (shared services the release only points to keep their names)
  staging.py catalog <values.yaml>...                      end-to-end test: every consumer connector asks every provider
                                                           connector for its catalog through the public addresses

The original values files are never changed: the rewritten copies live only on the runner.
"""
import json
import os
import re
import ssl
import sys
import urllib.error
import urllib.request

import yaml


def cmd_hosts(path):
    hosts = set()
    for doc in yaml.safe_load_all(open(path)):
        if not isinstance(doc, dict) or doc.get("kind") != "Ingress":
            continue
        spec = doc.get("spec") or {}
        for r in spec.get("rules") or []:
            if r.get("host"):
                hosts.add(r["host"])
        for t in spec.get("tls") or []:
            hosts.update(h for h in t.get("hosts") or [] if h)
    for h in sorted(hosts):
        print(h)
    return 0


def new_host(host, suffix):
    first, _, rest = host.partition(".")
    return f"{first}{suffix}.{rest}" if rest else f"{host}{suffix}"


def cmd_rewrite(argv):
    import argparse
    ap = argparse.ArgumentParser(prog="staging.py rewrite")
    ap.add_argument("--hosts", required=True)
    ap.add_argument("--tag", required=True, help="e.g. tx2609; hosts become <name>-<tag>.<domain>")
    ap.add_argument("--out", required=True)
    ap.add_argument("files", nargs="+")
    a = ap.parse_args(argv)
    if not re.fullmatch(r"[a-z0-9]{2,20}", a.tag):
        sys.exit(f"tag must look like tx2609 (got {a.tag!r})")
    hosts = [h.strip() for h in open(a.hosts) if h.strip()]
    os.makedirs(a.out, exist_ok=True)
    mapping = {h: new_host(h, "-" + a.tag) for h in hosts}
    for f in a.files:
        text = open(f).read()
        n = 0
        for old, new in sorted(mapping.items(), key=lambda x: -len(x[0])):
            text, k = re.subn(r"(?<![\w.-])" + re.escape(old) + r"(?![\w-])", new, text)
            n += k
        dst = os.path.join(a.out, os.path.basename(f))
        open(dst, "w").write(text)
        print(f"{f} -> {dst}: {n} address(es) changed")
    for old, new in mapping.items():
        print(f"  {old} -> {new}")
    return 0


def _connectors(files):
    """connectors in the values files: name, controlplane host, management key, participant ids"""
    merged = {}
    for f in files:
        for k, v in (yaml.safe_load(open(f)) or {}).items():
            if isinstance(v, dict):
                merged.setdefault(k, {}).update(v)
    out = []
    for name, inst in merged.items():
        if not inst.get("enabled"):
            continue
        c = (inst.get("dataspace-connector-bundle") or {}).get("tractusx-connector") or {}
        cp = c.get("controlplane") or {}
        ing = next((i for i in cp.get("ingresses") or [] if i.get("enabled") and i.get("hostname")), None)
        if not ing:
            continue
        p = c.get("participant") or {}
        out.append({"name": name, "host": ing["hostname"],
                    "key": ((cp.get("endpoints") or {}).get("management") or {}).get("authKey"),
                    "did": p.get("id"), "bpn": p.get("bpnl") or p.get("id")})
    return out


def _post(url, key, body):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json", "X-Api-Key": key or ""})
    try:
        with urllib.request.urlopen(req, timeout=60, context=ssl.create_default_context()) as r:
            return r.status, r.read().decode(errors="replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode(errors="replace")
    except Exception as e:  # noqa: BLE001
        return 0, str(e)


def cmd_catalog(files):
    cons = _connectors(files)
    if len(cons) < 2:
        print(f"catalog test skipped: found {len(cons)} connector(s) with a public address")
        return 0
    results = []
    for c in cons:
        for p in cons:
            if c is p or not c["key"]:
                continue
            ok = False
            for proto, path, party in (("dataspace-protocol-http:2025-1", "/api/v1/dsp/2025-1", p["did"]),
                                       ("dataspace-protocol-http", "/api/v1/dsp", p["bpn"])):
                body = {"@context": {"@vocab": "https://w3id.org/edc/v0.0.1/ns/"}, "@type": "CatalogRequest",
                        "counterPartyAddress": f"https://{p['host']}{path}", "counterPartyId": party,
                        "protocol": proto, "querySpec": {"offset": 0, "limit": 5}}
                code, text = _post(f"https://{c['host']}/management/v3/catalog/request", c["key"], body)
                if code == 200:
                    try:
                        ds = json.loads(text).get("dcat:dataset") or json.loads(text).get("dataset") or []
                        n = len(ds) if isinstance(ds, list) else 1
                    except ValueError:
                        n = "?"
                    results.append(("pass", c["name"], p["name"], f"{proto}: {n} offer(s)"))
                    ok = True
                    break
                last = f"{proto}: HTTP {code} {text[:160]!r}"
            if not ok:
                results.append(("fail", c["name"], p["name"], last))
    for st, a, b, d in results:
        print(f"{'PASS' if st == 'pass' else 'FAIL'}  {a} -> catalog of {b}: {d}")
    summ = os.environ.get("GITHUB_STEP_SUMMARY")
    if summ:
        with open(summ, "a") as s:
            s.write("\n### Data exchange test (catalog request through the public addresses)\n\n| | Consumer | Provider | Result |\n|---|---|---|---|\n")
            for st, a, b, d in results:
                s.write(f"| {'✅' if st == 'pass' else '❌'} | {a} | {b} | {d.replace('|', '/')} |\n")
    return 0 if all(r[0] == "pass" for r in results) else 1


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in ("hosts", "rewrite", "catalog"):
        sys.exit(__doc__)
    sys.exit({"hosts": lambda: cmd_hosts(sys.argv[2]), "rewrite": lambda: cmd_rewrite(sys.argv[2:]),
              "catalog": lambda: cmd_catalog(sys.argv[2:])}[sys.argv[1]]())
