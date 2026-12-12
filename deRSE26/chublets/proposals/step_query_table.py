"""Table for Listing 1: excerpt of the result of the query on the current demo.
Run: CHUBLETS_DEMO=/path/to/chublets-wikibase-demo python3 step_query_table.py
Reads docs/downloads/*.ttl of the demo, runs Listing 1, writes ../tables/table-query-result.{csv,tex}."""
import os, csv, rdflib
demo = os.environ["CHUBLETS_DEMO"]
g = rdflib.Graph(); g.parse(os.path.join(demo, "docs/downloads/n4o-rse.github.io-chublets-wikibase-demo.ttl"))
Q = """PREFIX chb: <https://n4o-rse.github.io/chublets-wikibase-demo/entity/>
PREFIX chbt: <https://n4o-rse.github.io/chublets-wikibase-demo/prop/direct/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
SELECT ?tool ?name ?repo WHERE {
  ?tool chbt:P117 chb:Q116 ; chbt:P2 chb:Q106 ; rdfs:label ?name .
  FILTER(lang(?name) = "en")
  OPTIONAL { ?tool chbt:P125 ?repo . }
} ORDER BY ?name"""
rows = {}
for r in g.query(Q):
    d = rows.setdefault(str(r.tool), {"name": str(r.name), "repos": []})
    if r.repo: d["repos"].append(str(r.repo))
tools = sorted(rows.values(), key=lambda d: d["name"])
n, nr = len(tools), sum(1 for d in tools if d["repos"])
pick = ["ARQUB", "Alligator - Allen Transformer", "BasicMapping", "CAseriation", "allen.archaeology", "tabula-rasa"]
sel = [d for p in pick for d in tools if d["name"] == p]
print(n, "tools,", nr, "with repository;", len(sel), "rows selected")
os.makedirs("../tables", exist_ok=True)
with open("../tables/table-query-result.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["tool", "repositories", "first_repository"])
    for d in tools: w.writerow([d["name"], len(d["repos"]), d["repos"][0] if d["repos"] else ""])
def short(u): return u.replace("https://github.com/", "")
with open("../tables/table-query-result.tex", "w") as f:
    f.write("\\begin{tabular}{@{}lrl@{}}\n\\toprule\nTool & Repositories & First repository \\\\\n\\midrule\n")
    for d in sel:
        f.write("%s & %d & %s \\\\\n" % (d["name"].replace("&", "\\&"), len(d["repos"]), ("\\emph{" + short(d["repos"][0]).replace("_", "\\_") + "}") if d["repos"] else "--"))
    f.write("\\bottomrule\n\\end{tabular}\n")
