"""Controle de l'ensemble du depot par SPARQL (pas une execution SHACL)."""
import urllib.request,urllib.parse,json,sys
endpoint='http://localhost:7200/repositories/Prolexbase_IJITCS_TEST_235'
PREFIX='PREFIX prolex: <https://prolexbase.univ-oran.dz/ontology#>\nPREFIX ontolex: <http://www.w3.org/ns/lemon/ontolex#>\n'
checks={
 'LexicalEntry sans hasLanguage':'''SELECT (COUNT(DISTINCT ?x) AS ?n) WHERE { ?x a prolex:LexicalEntry . FILTER NOT EXISTS { ?x prolex:hasLanguage ?l } }''',
 'LexicalEntry sans canonicalForm ni otherForm':'''SELECT (COUNT(DISTINCT ?x) AS ?n) WHERE { ?x a prolex:LexicalEntry . FILTER NOT EXISTS { ?x ontolex:canonicalForm ?f } FILTER NOT EXISTS { ?x ontolex:otherForm ?f2 } }''',
 'Form sans writtenRep':'''SELECT (COUNT(DISTINCT ?x) AS ?n) WHERE { ?x a ontolex:Form . FILTER NOT EXISTS { ?x ontolex:writtenRep ?v } }''',
 'SourceDerivativeRecord sans provenance complete':'''SELECT (COUNT(DISTINCT ?x) AS ?n) WHERE { ?x a prolex:SourceDerivativeRecord . FILTER( NOT EXISTS { ?x prolex:sourceDerivativeCategoryId ?c } || NOT EXISTS { ?x prolex:sourceForm ?f } || NOT EXISTS { ?x prolex:sourceLexicalEntry ?e } || NOT EXISTS { ?x prolex:sourcePivot ?p } ) }''',
 'SourceDerivativeRecord explicitement LexicalEntry':'''SELECT (COUNT(DISTINCT ?x) AS ?n) WHERE { ?x a prolex:SourceDerivativeRecord, prolex:LexicalEntry }''',
 'TemporalFrequency sans yearValue ou categorie ou prolexeme':'''SELECT (COUNT(DISTINCT ?x) AS ?n) WHERE { ?x a prolex:TemporalFrequency . FILTER( NOT EXISTS { ?x prolex:yearValue ?y } || NOT EXISTS { ?x prolex:hasFrequencyCategory ?c } || NOT EXISTS { ?x prolex:observedProlexeme ?p } ) }'''
}
print('Depot:',endpoint)
results={}
for name,q in checks.items():
 try:
  url=endpoint+'?'+urllib.parse.urlencode({'query':PREFIX+q,'infer':'false'})
  req=urllib.request.Request(url,headers={'Accept':'application/sparql-results+json'})
  with urllib.request.urlopen(req,timeout=240) as r:data=json.load(r)
  n=int(data['results']['bindings'][0]['n']['value']); results[name]=n
  print(f'{name}: {n}')
 except Exception as e:
  print(name,'ERREUR:',e);results[name]=str(e)
with open('rapport_precontrole_graphdb.json','w',encoding='utf-8') as f:json.dump(results,f,ensure_ascii=False,indent=2)
print('Precontrole SPARQL termine. Ce n est PAS une validation officielle SHACL.')
