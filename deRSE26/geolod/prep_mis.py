"""Cuts the beginning of Marine Isotope Stage 5 out of the geo-lod graph into data/mis5_subset.ttl (small, so the figure runs without the project).
Read: ontology/vocab/mis.ttl and EPICA/rdf/epica_dome_c.ttl of Research-Squirrel-Engineers/GeoScience-FAIRification-LOD.
  cd /d C:\\git\\figures-tmp-help\\deRSE26\\geolod && pip install rdflib && python prep_mis.py C:\\git\\GeoScience-FAIRification-LOD"""
import os, sys, subprocess
from rdflib import Graph, URIRef, RDF
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = sys.argv[1]
P140, P141 = (URIRef('http://www.cidoc-crm.org/cidoc-crm/' + n) for n in ('P140_assigned_attribute_to', 'P141_assigned'))
MIS5 = URIRef('http://w3id.org/geo-lod/vocab/mis/MIS_5'); GL = 'http://w3id.org/geo-lod/'
BEGIN = (URIRef(GL + 'PeriodBeginning'), URIRef(GL + 'MISBoundaryDepth'))
src = Graph(); src.parse(os.path.join(SRC, 'ontology/vocab/mis.ttl')); src.parse(os.path.join(SRC, 'EPICA/rdf/epica_dome_c.ttl'))
out = Graph()
for p, n in src.namespaces(): out.bind(p, n)
keep = {MIS5}
for a in src.subjects(P140, MIS5):
    kind = src.value(a, URIRef('http://www.cidoc-crm.org/cidoc-crm/P177_assigned_property_of_type'))
    if kind not in BEGIN or 'begin' not in str(a) and 'boundary_5_6' not in str(a): continue
    keep.add(a)
    for v in src.objects(a, P141): keep.add(v)
for e in list(keep):
    for p, o in src.predicate_objects(e):
        if e == MIS5 and p not in (RDF.type, URIRef('http://www.w3.org/2004/02/skos/core#prefLabel')): continue
        out.add((e, p, o))
for s in (URIRef(GL + 'trs/' + t) for t in ('Railsback2015', 'LR04', 'EDC2-gas', 'EDC2-ice', 'EDC3-ice', 'AICC2023-ice', 'AICC2023-gas')):
    for p, o in src.predicate_objects(s): out.add((s, p, o))
out.serialize(os.path.join(HERE, 'data/mis5_subset.ttl'), format='turtle')
try: commit = subprocess.check_output(['git', '-C', SRC, 'rev-parse', '--short', 'HEAD'], text=True).strip()
except Exception: commit = '?'
open(os.path.join(HERE, 'data/mis5_subset.README.txt'), 'w').write(f'Subset of GeoScience-FAIRification-LOD, commit {commit}: beginning of MIS 5 (age assignments of Railsback et al. 2015 and LR04, boundary depth assignments on five EPICA timescales). CC BY 4.0.\n')
print(len(out), 'triples, commit', commit)
