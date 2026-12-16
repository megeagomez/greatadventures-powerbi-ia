#!/usr/bin/env python3
"""Cliente mínimo de Azure DevOps (work items y pull requests). Solo librería estándar.
Necesita las variables de entorno ADO_ORG, ADO_PROJECT, ADO_REPO y ADO_PAT (PAT con permisos Work Items: lectura y escritura; Code: lectura y escritura).
Uso:
  python scripts/ado.py find "retraso medio"        # busca work items por título
  python scripts/ado.py get 12                      # título, descripción, criterios y comentarios
  python scripts/ado.py comment 12 "texto"
  python scripts/ado.py state 12 Active
  python scripts/ado.py create "Título" workitems/fichero.md [--type "User Story"]
  python scripts/ado.py pr develop main "Título" "Descripción" --work-item 12
"""
import base64, json, os, re, sys, urllib.parse, urllib.request, urllib.error
ORG, PROJ, REPO = (os.environ.get(k) or sys.exit(f"Falta la variable de entorno {k}") for k in ("ADO_ORG", "ADO_PROJECT", "ADO_REPO"))
BASE = f"https://dev.azure.com/{ORG}/{PROJ}/_apis"

sys.stdout.reconfigure(encoding="utf-8")

def call(method, url, body=None, ctype="application/json"):
    pat = os.environ.get("ADO_PAT") or sys.exit("Falta la variable de entorno ADO_PAT")
    req = urllib.request.Request(url, method=method, data=json.dumps(body).encode() if body is not None else None)
    req.add_header("Authorization", "Basic " + base64.b64encode((":" + pat).encode()).decode())
    req.add_header("Content-Type", ctype)
    try:
        with urllib.request.urlopen(req) as r: return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        sys.exit(f"HTTP {e.code}: {e.read().decode()[:500]}")

def txt(html): return re.sub(r"\n{3,}", "\n\n", re.sub(r"<[^>]+>", "\n", (html or "").replace("<br>", "\n").replace("</li>", "\n"))).strip()

def main(a):
    if not a: sys.exit(__doc__)
    c = a[0]
    if c == "find":
        q = {"query": f"SELECT [System.Id] FROM WorkItems WHERE [System.TeamProject]=@project AND [System.Title] CONTAINS '{a[1]}' ORDER BY [System.Id] DESC"}
        for w in call("POST", f"{BASE}/wit/wiql?api-version=7.1", q).get("workItems", []):
            f = call("GET", f"{BASE}/wit/workitems/{w['id']}?api-version=7.1")["fields"]
            print(w["id"], f["System.WorkItemType"], f["System.State"], f["System.Title"])
    elif c == "get":
        w = call("GET", f"{BASE}/wit/workitems/{a[1]}?api-version=7.1")["fields"]
        print(f"#{a[1]} [{w['System.WorkItemType']}/{w['System.State']}] {w['System.Title']}\n")
        print(txt(w.get("System.Description")), "\n\nCRITERIOS DE ACEPTACIÓN:\n", txt(w.get("Microsoft.VSTS.Common.AcceptanceCriteria")))
        for cm in call("GET", f"https://dev.azure.com/{ORG}/{PROJ}/_apis/wit/workItems/{a[1]}/comments?api-version=7.1-preview.4").get("comments", []):
            print(f"\n[{cm['createdBy']['displayName']}] {txt(cm['text'])}")
    elif c == "comment":
        call("POST", f"https://dev.azure.com/{ORG}/{PROJ}/_apis/wit/workItems/{a[1]}/comments?api-version=7.1-preview.4", {"text": a[2]}); print("ok")
    elif c == "state":
        call("PATCH", f"{BASE}/wit/workitems/{a[1]}?api-version=7.1", [{"op": "add", "path": "/fields/System.State", "value": a[2]}], "application/json-patch+json"); print("ok")
    elif c == "create":
        typ = a[a.index("--type") + 1] if "--type" in a else "User Story"
        md = open(a[2], encoding="utf-8").read()
        desc, _, crit = md.partition("## Criterios de aceptación")
        ops = [{"op": "add", "path": "/fields/System.Title", "value": a[1]},
               {"op": "add", "path": "/fields/System.Description", "value": desc.replace("\n", "<br>")}]
        if crit: ops.append({"op": "add", "path": "/fields/Microsoft.VSTS.Common.AcceptanceCriteria", "value": crit.replace("\n", "<br>")})
        r = call("POST", f"{BASE}/wit/workitems/${urllib.parse.quote(typ)}?api-version=7.1", ops, "application/json-patch+json"); print("creado #", r["id"])
    elif c == "pr":
        src, dst, title, desc = a[1:5]
        body = {"sourceRefName": f"refs/heads/{src}", "targetRefName": f"refs/heads/{dst}", "title": title, "description": desc}
        if "--work-item" in a:
            wid = a[a.index("--work-item") + 1]; body["workItemRefs"] = [{"id": wid}]
        r = call("POST", f"{BASE}/git/repositories/{REPO}/pullrequests?api-version=7.1", body)
        print("PR", r["pullRequestId"], f"https://dev.azure.com/{ORG}/{PROJ}/_git/{REPO}/pullrequest/{r['pullRequestId']}")
    else: sys.exit(__doc__)

main(sys.argv[1:])
