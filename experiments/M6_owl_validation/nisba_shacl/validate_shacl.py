from pathlib import Path
from rdflib import Dataset, Graph
from pyshacl import validate

base = Path(__file__).resolve().parent
src = base / 'arabic_derivative_export_slice.trig'
shapes = base / 'shapes_235.ttl'
print('Lecture du TriG extrait...')
ds = Dataset()
ds.parse(str(src), format='trig')
g = Graph()
for s, p, o, _ctx in ds.quads((None, None, None, None)):
    g.add((s,p,o))
print('Triplets distincts dans le graphe de validation :', len(g))
print('Chargement des contraintes SHACL...')
s = Graph().parse(str(shapes), format='turtle')
conforms, report_graph, report_text = validate(g, shacl_graph=s, inference='none', abort_on_first=False, advanced=False)
(base / 'rapport_pyshacl.txt').write_text(report_text, encoding='utf-8')
report_graph.serialize(destination=str(base / 'rapport_pyshacl.ttl'), format='turtle')
print(report_text[:4000])
print('RESULTAT :', 'CONFORME' if conforms else 'NON CONFORME')
print('Rapports : rapport_pyshacl.txt et rapport_pyshacl.ttl')
raise SystemExit(0 if conforms else 1)
