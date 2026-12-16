"""ToTh 2027: does the SHACL gate catch what it claims to catch?

Seeded-fault test. The MBO thesaurus and the DCAT-AP catalogue conform on the published state. Each fault type is applied
to a fixed random sample of nodes (seed 2027) in a copy of the graph, the gate is run, and the injected nodes found in the
report are counted. Two fault types change the meaning but keep the form (a swapped label, a swapped parent): the gate is
not expected to see them, and the table shows that it does not.

Run (Windows cmd, one line):
  pip install rdflib pyshacl && python gate_faults.py C:\\git
Output: out/gate_faults.md and out/gate_faults.json
"""
import copy
import json
import random
import sys
from pathlib import Path

from pyshacl import validate
from rdflib import Graph, Literal, Namespace, RDF, URIRef
from rdflib.namespace import DCTERMS, SKOS, XSD

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/home/claude")
MBO = ROOT / "research-squirrel-engineers/minimal-brick-ontology"
MB = Namespace("https://w3id.org/mbo/")  # replaced below by the namespace used in the repo
DCAT = Namespace("http://www.w3.org/ns/dcat#")
SH = Namespace("http://www.w3.org/ns/shacl#")
N = 100
OUT = Path(__file__).parent / "out"


def load(*paths):
    g = Graph()
    for p in paths:
        g.parse(str(p))
    return g


def run(data, shapes, ont=None):
    conforms, rg, _ = validate(data, shacl_graph=shapes, ont_graph=ont, inference="none", advanced=True)
    viol, warn = set(), set()
    for r in rg.subjects(RDF.type, SH.ValidationResult):
        sev = rg.value(r, SH.resultSeverity)
        node = rg.value(r, SH.focusNode)
        (warn if sev == SH.Warning else viol).add(node)
    return conforms, viol, warn


def main():
    th = load(MBO / "dist/thesaurus.ttl", MBO / "dist/example-pyramid.ttl", MBO / "ontology/mbo.ttl")
    shapes = load(MBO / "shapes/mbo-shapes.ttl")
    base_conf, bv, bw = run(th, shapes)
    ns = {p: str(n) for p, n in th.namespaces()}
    mbo = Namespace(ns.get("mbo", "https://w3id.org/mbo/"))
    concepts = sorted(th.subjects(RDF.type, SKOS.Concept), key=str)
    colours = sorted(th.subjects(RDF.type, mbo.Colour), key=str)
    designs = sorted(th.subjects(RDF.type, mbo.ElementDesign), key=str)
    rnd = random.Random(2027)
    results = [{"fault": "(none) baseline", "kind": "baseline", "injected": 0, "found": 0,
                "note": f"conforms={base_conf}, violations={len(bv)}, warnings={len(bw)}"}]

    def trial(name, kind, pool, mutate, shapes_g=shapes, graph=th, ont=None):
        g = copy.deepcopy(graph)
        pick = rnd.sample(pool, min(N, len(pool)))
        for s in pick:
            mutate(g, s)
        conf, viol, warn = run(g, shapes_g, ont)
        found = sum(1 for s in pick if s in viol)
        found_w = sum(1 for s in pick if s in warn and s not in viol)
        results.append({"fault": name, "kind": kind, "injected": len(pick), "found": found, "found_as_warning": found_w})
        print(name, len(pick), found, found_w)

    def drop(p):
        return lambda g, s: g.remove((s, p, None))

    def label_en(g, s):
        for o in list(g.objects(s, SKOS.prefLabel)):
            if getattr(o, "language", None) == "en":
                g.remove((s, SKOS.prefLabel, o))

    trial("source removed (dct:source)", "form", concepts, drop(DCTERMS.source))
    trial("verification status removed", "form", concepts, drop(mbo.verification))
    trial("verification status outside the list", "form", concepts,
          lambda g, s: (g.remove((s, mbo.verification, None)), g.add((s, mbo.verification, Literal("probably")))))
    trial("English label removed", "form", concepts, label_en)
    trial("second English label added", "form", concepts, lambda g, s: g.add((s, SKOS.prefLabel, Literal("duplicate", lang="en"))))
    trial("concept scheme removed", "form", concepts, drop(SKOS.inScheme))
    trial("colour value malformed", "form", colours,
          lambda g, s: (g.remove((s, mbo.hexColour, None)), g.add((s, mbo.hexColour, Literal("#12G456")))))
    trial("part category removed from a design", "form", designs, drop(SKOS.broader))
    cats = sorted(th.subjects(RDF.type, mbo.PartCategory), key=str)

    def swap_parent(g, s):
        old = list(g.objects(s, SKOS.broader))
        g.remove((s, SKOS.broader, None))
        g.add((s, SKOS.broader, rnd.choice([c for c in cats if c not in old] or cats)))

    trial("parent swapped for another valid category", "meaning", designs, swap_parent)
    labels = [(s, o) for s in designs for o in th.objects(s, SKOS.prefLabel) if getattr(o, "language", None) == "en"]

    def swap_label(g, s):
        o = next(o for o in g.objects(s, SKOS.prefLabel) if getattr(o, "language", None) == "en")
        other = rnd.choice(labels)[1]
        g.remove((s, SKOS.prefLabel, o))
        g.add((s, SKOS.prefLabel, other))

    trial("English label swapped with another design's label", "meaning", designs, swap_label)

    # DCAT-AP subset on the catalogue (few records, so every one is hit)
    cat = load(MBO / "dist/catalogue.ttl")
    dshapes = load(MBO / "shapes/dcat-ap-subset-shapes.ttl")
    cconf, cv, cw = run(cat, dshapes)
    results.append({"fault": "(none) catalogue baseline", "kind": "baseline", "injected": 0, "found": 0,
                    "note": f"conforms={cconf}, violations={len(cv)}, warnings={len(cw)}"})
    agents = sorted(cat.subjects(RDF.type, URIRef("http://xmlns.com/foaf/0.1/Agent")), key=str)
    dsets = sorted(cat.subjects(RDF.type, DCAT.Dataset), key=str)
    dists = sorted(cat.subjects(RDF.type, DCAT.Distribution), key=str)
    for name, pool, mut in [
        ("dataset title removed", dsets, drop(DCTERMS.title)),
        ("dataset description removed", dsets, drop(DCTERMS.description)),
        ("dataset keywords removed", dsets, drop(DCAT.keyword)),
        ("distribution access URL removed", dists, drop(DCAT.accessURL)),
        ("distribution licence removed", dists, drop(DCTERMS.license)),
        ("agent name removed", agents, drop(URIRef("http://xmlns.com/foaf/0.1/name"))),
    ]:
        if pool:
            trial("catalogue: " + name, "form", pool, mut, dshapes, cat)
    OUT.mkdir(exist_ok=True)
    (OUT / "gate_faults.json").write_text(json.dumps(results, indent=1), encoding="utf-8")
    rows = ["| Seeded fault | kind | injected | caught as violation | caught as warning only |", "|---|---|---|---|---|"]
    for r in results:
        rows.append(f"| {r['fault']} | {r['kind']} | {r['injected']} | {r['found']} | {r.get('found_as_warning', '')} |" if r["injected"] else f"| {r['fault']} | {r['note']} | | | |")
    (OUT / "gate_faults.md").write_text("\n".join(rows) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
