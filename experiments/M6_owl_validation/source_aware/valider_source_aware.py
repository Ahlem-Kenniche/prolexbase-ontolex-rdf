from pathlib import Path
from rdflib import ConjunctiveGraph, Graph
from pyshacl import validate
import sys, zipfile, traceback
base=Path(__file__).resolve().parent
archives=sorted(base.glob('statements (2).zip')) or sorted(base.glob('*.trig'))
if not archives:
 print('ERREUR : placez statements (2).zip dans ce dossier.');sys.exit(2)
source=archives[0]
print('Chargement du graphe complet :', source.name,flush=True)
g=ConjunctiveGraph()
try:
 if source.suffix.lower()=='.zip':
  with zipfile.ZipFile(source) as z:
   names=[n for n in z.namelist() if n.lower().endswith('.trig')]
   if len(names)!=1:raise ValueError('Archive doit contenir un seul fichier .trig')
   # RDFLib accepte un flux binaire avec format explicite
   with z.open(names[0]) as f:g.parse(file=f,format='trig')
 else:g.parse(source,format='trig')
 print('Triplets du graphe parse :',len(g),flush=True)
 s=Graph();s.parse(base/'shapes_global_source_aware.ttl',format='turtle')
 print('Lancement officiel pySHACL sur le graphe complet, inference=none...',flush=True)
 conforms,rg,report=validate(data_graph=g,shacl_graph=s,inference='none',advanced=False,abort_on_first=False,allow_warnings=True)
 (base/'rapport_SHACL_SOURCE_AWARE.txt').write_text(report,encoding='utf-8')
 rg.serialize(destination=str(base/'rapport_SHACL_SOURCE_AWARE.ttl'),format='turtle')
 print(report[:3500]);print('CONFORME AUX VIOLATIONS BLOQUANTES:',conforms);print('Les avertissements restent des anomalies de completude et figurent dans le rapport.')
 sys.exit(0 if conforms else 1)
except MemoryError:
 print('MEMOIRE INSUFFISANTE: validation globale non executee.');sys.exit(3)
except Exception:
 traceback.print_exc();sys.exit(4)
