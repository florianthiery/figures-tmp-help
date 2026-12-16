"""ToTh 2027: how much of a term's meaning is kept at the CIDOC CRM anchor?

For each station, count the source terms (classes or values), the CRM-family classes they reach through
rdfs:subClassOf, and how many distinct source terms share one CRM class (the collapse).
A term that reaches no CRM class keeps its meaning only as a label.

Run (Windows cmd, one line):
  pip install rdflib && python measure_retention.py C:\\git
where the argument is the folder that holds the cloned repositories (see REPOS below). Output: out/retention.md and out/retention.json
"""
import collections
import json
import sys
from pathlib import Path

from rdflib import Graph, Namespace, RDF, RDFS, URIRef

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/home/claude")
REPOS = {
    "ogham": ROOT / "linkedopenogham/tei--epidoc-crosswalk",
    "geolod": ROOT / "research-squirrel-engineers/geoscience-fairification-lod",
    "chublets": ROOT / "n4o-rse/chublets-wikibase-demo",
    "mbo": ROOT / "research-squirrel-engineers/minimal-brick-ontology",
}
CRM = ("http://www.cidoc-crm.org/cidoc-crm/", "http://www.ics.forth.gr/isl/CRMsci/", "http://www.ics.forth.gr/isl/CRMgeo/",
       "http://www.cidoc-crm.org/extensions/crmarchaeo/", "http://www.ics.forth.gr/isl/CRMdig/",
       "http://www.cidoc-crm.org/extensions/crmtex/", "http://www.cidoc-crm.org/extensions/crmba/",
       "http://www.cidoc-crm.org/extensions/crminf/", "http://www.ics.forth.gr/isl/CRMinf/")
OUT = Path(__file__).parent / "out"


def is_crm(u):
    return str(u).startswith(CRM)


def nearest_crm(g, c):
    """Nearest CRM-family ancestors (breadth first); the term itself counts when it is a CRM class."""
    if is_crm(c):
        return {c}
    seen, layer = {c}, [c]
    while layer:
        found, nxt = [], []
        for x in layer:
            for p in g.objects(x, RDFS.subClassOf):
                if isinstance(p, URIRef) and p not in seen:
                    seen.add(p)
                    (found if is_crm(p) else nxt).append(p)
        if found:
            return set(found)
        layer = nxt
    return set()


def short(u):
    return str(u).rstrip("/").split("/")[-1].split("#")[-1]


def summarise(name, terms, g, note=""):
    groups = collections.defaultdict(list)
    lost = []
    for t in sorted(terms, key=str):
        a = nearest_crm(g, t)
        if not a:
            lost.append(short(t))
        for x in a:
            groups[short(x)].append(short(t))
    return {
        "station": name, "terms": len(terms), "reach_crm": len(terms) - len(lost), "no_crm": len(lost),
        "distinct_crm_classes": len(groups), "largest_group": max((len(v) for v in groups.values()), default=0),
        "groups": {k: sorted(v) for k, v in sorted(groups.items())}, "lost": lost, "note": note,
    }


def load(paths):
    g = Graph()
    for p in paths:
        try:
            g.parse(str(p))
        except Exception as e:  # a file that does not parse is reported, not hidden
            print("skip", p, str(e)[:80])
    return g


def main():
    res = []
    # 1 Ogham: the classes of the Ogham ontology
    r = REPOS["ogham"]
    g = load([r / "ontologies/ogham.ttl", r / "ontologies/CIDOC_CRM_v7.1.3.rdf", r / "ontologies/CRMtex_v2.0.rdf"])
    classes = {s for s in g.subjects(RDF.type, URIRef("http://www.w3.org/2002/07/owl#Class"))
               if str(s).startswith("http://ontology.ogham.link/")}
    res.append(summarise("1 Ogham ontology (classes)", classes, g))
    # 2 geo-lod: types of the findspot instances, and the descriptive spatial types
    r = REPOS["geolod"]
    g = load(list((r / "ontology").glob("*.ttl")) + list((r / "ontology/vocab").glob("*.ttl")) + [r / "CI/rdf/ci_findspots.ttl"])
    inst = {o for s, o in g.subject_objects(RDF.type) if str(s).startswith("http://w3id.org/geo-lod/ci/") and isinstance(o, URIRef)}
    res.append(summarise("2a geo-lod CI (instance types)", inst, g))
    GL = Namespace("http://w3id.org/geo-lod/")
    vals = collections.Counter(o for s, o in g.subject_objects(GL.hasSpatialType))
    x = summarise("2b geo-lod CI (spatial type values)", set(vals), g, "values of geolod:hasSpatialType")
    x["findspots_per_value"] = {short(k): v for k, v in vals.most_common()}
    res.append(x)
    # 3 Chublets: classes of the demo and the rows of data/crm.csv
    import csv
    rows = list(csv.DictReader(open(REPOS["chublets"] / "data/crm.csv", encoding="utf-8")))
    res.append({"station": "3 Chublets demo (classes)", "terms": 7, "crm_rows": len(rows),
                "distinct_crm_classes": len({r_["crm_class"] for r_ in rows}),
                "note": "7 classes Q100-Q106; data/crm.csv maps 2 explicitly, the rest of the class tree inherits"})
    # 4 MBO: classes of the ontology and the types of the thesaurus concepts
    r = REPOS["mbo"]
    g = load([r / "ontology/mbo.ttl", r / "dist/thesaurus.ttl"])
    oc = {s for s in g.subjects(RDF.type, URIRef("http://www.w3.org/2002/07/owl#Class")) if "brick" in str(s).lower() or "mbo" in str(s).lower()}
    res.append(summarise("4a MBO ontology (classes)", oc, g))
    tc = collections.Counter(o for s, o in g.subject_objects(RDF.type) if isinstance(o, URIRef) and "skos" not in str(o).lower())
    res.append(summarise("4b MBO thesaurus (concept types)", set(tc), g, "concept counts: " + json.dumps({short(k): v for k, v in tc.most_common(8)})))
    OUT.mkdir(exist_ok=True)
    (OUT / "retention.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    lines = ["| Station | terms | reach a CRM class | no CRM class | distinct CRM classes | largest group |", "|---|---|---|---|---|---|"]
    for x in res:
        lines.append(f"| {x['station']} | {x['terms']} | {x.get('reach_crm', '')} | {x.get('no_crm', '')} | {x.get('distinct_crm_classes', '')} | {x.get('largest_group', '')} |")
    (OUT / "retention.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
