import zipfile, json, collections, hashlib
from rdflib import Graph,URIRef,Namespace
from pathlib import Path
D=Path('/mnt/data'); changed=D/'IJITCS_TriG_235_migration_TEST_2026-11-22.zip'
delta=D/'IJITCS_validation_structurale_235_2026-11-22.zip'
with zipfile.ZipFile(delta) as z:
 rem=Graph();rem.parse(data=z.read('remove_235.nt'),format='nt')
 add=Graph();add.parse(data=z.read('add_235.nt'),format='nt')
PRO=Namespace('https://prolexbase.univ-oran.dz/ontology#')
ONTO=Namespace('http://www.w3.org/ns/lemon/ontolex#')
# Validate full ZIP can be read; locate every inserted N-triple as exact lines
expected={triple.encode('utf-8') for triple in add.serialize(format='nt').splitlines() if triple.strip()}
# The serialization from rdflib is not guaranteed to preserve literal lexical forms; use raw serialized add.nt instead
with zipfile.ZipFile(delta) as z:
 raw_added={x.strip() for x in z.read('add_235.nt').splitlines() if x.strip()}
raw_found=set(); close_count=0;total=0
with zipfile.ZipFile(changed) as z:
 assert z.testzip() is None
 with z.open('statements_235_TEST.trig') as f:
  for line in f:
   total+=1
   x=line.strip()
   if x == b'}':close_count+=1
   if x in raw_added:raw_found.add(x)
not_found=raw_added-raw_found
report={'archive_integrity':'PASS','graph_closing_braces':close_count,'lines':total,
'expected_new_triples':len(add),'unique_new_nt_lines':len(raw_added), 'new_nt_lines_found':len(raw_found), 'missing_new_nt_lines':len(not_found),
'full_graph_parsed':False,'shacl_engine_executed':False,'hermit_executed':False}
(D/'IJITCS_trig_235_postcheck.json').write_text(json.dumps(report,indent=2),encoding='utf8')
print(json.dumps(report,indent=2))
