from pyshacl import validate
from rdflib import Graph
from pathlib import Path
base=Path(__file__).resolve().parent
g=Graph().parse(base/'projection_235.ttl',format='turtle')
s=Graph().parse(base/'shapes_235.ttl',format='turtle')
conforms,report_graph,report_text=validate(g,shacl_graph=s,inference='rdfs',abort_on_first=False)
print('CONFORMS:',conforms,'\n',report_text)
raise SystemExit(0 if conforms else 1)
