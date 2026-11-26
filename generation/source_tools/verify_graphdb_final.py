#!/usr/bin/env python3
"""Read-only validation against GraphDB; uses only Python standard library."""
import argparse,json,time,urllib.parse,urllib.request
from pathlib import Path
P='PREFIX prolex: <https://prolexbase.univ-oran.dz/ontology#>\nPREFIX ontolex: <http://www.w3.org/ns/lemon/ontolex#>\n'
QUERIES={
 'pivots':P+'SELECT (COUNT(DISTINCT ?s) AS ?n) WHERE {?s a prolex:Pivot}',
 'instances':P+'SELECT (COUNT(DISTINCT ?s) AS ?n) WHERE {?s a prolex:Instance}',
 'derives':P+'SELECT (COUNT(DISTINCT ?s) AS ?n) WHERE {?s a prolex:Derivative}',
 'prolexemes':P+'SELECT (COUNT(DISTINCT ?s) AS ?n) WHERE {?s a prolex:Prolexeme}',
 'lexical_entries':P+'SELECT (COUNT(DISTINCT ?s) AS ?n) WHERE {?s a prolex:LexicalEntry}',
 'temporal_frequency':P+'SELECT (COUNT(DISTINCT ?s) AS ?n) WHERE {?s a prolex:TemporalFrequency}',
 'arabic_instances':P+'SELECT (COUNT(DISTINCT ?s) AS ?n) WHERE {?s a prolex:Instance;prolex:hasLanguage prolex:Language_arb}',
 'arabic_derivatives':P+'SELECT (COUNT(DISTINCT ?s) AS ?n) WHERE {?s a prolex:Derivative;prolex:hasLanguage prolex:Language_arb}',
 'frequency_categories':P+'SELECT ?code (COUNT(?obs) AS ?n) WHERE {?obs a prolex:TemporalFrequency;prolex:sourceFrequencyCode ?code} GROUP BY ?code ORDER BY ?code',
 'instances_by_language':P+'SELECT ?lang (COUNT(DISTINCT ?s) AS ?n) WHERE {?s a prolex:Instance;prolex:hasLanguage ?lang} GROUP BY ?lang ORDER BY ?lang',
 'frequency_by_language':P+'SELECT ?lang (COUNT(DISTINCT ?s) AS ?n) WHERE {?s a prolex:TemporalFrequency;prolex:hasLanguage ?lang} GROUP BY ?lang ORDER BY ?lang',
}
def go(url,query):
 data=urllib.parse.urlencode({'query':query,'infer':'false','sameAs':'false'}).encode()
 req=urllib.request.Request(url,data=data,headers={'Accept':'application/sparql-results+json','Content-Type':'application/x-www-form-urlencoded'},method='POST')
 with urllib.request.urlopen(req,timeout=600) as r:return json.load(r)
def main():
 a=argparse.ArgumentParser();a.add_argument('--url',default='http://localhost:7200/repositories/Prolexbase_IJITCS_FINAL');a.add_argument('--out',default='graphdb_final_validation.json');args=a.parse_args()
 report={'endpoint':args.url,'infer':False,'queries':{}}
 for name,query in QUERIES.items():
  print('Checking',name,flush=True);t=time.perf_counter()
  try:
   answer=go(args.url,query);v=[{k:vv['value'] for k,vv in b.items()} for b in answer['results']['bindings']]
   report['queries'][name]={'results':v,'elapsed_ms':round((time.perf_counter()-t)*1000,2),'query':query}
  except Exception as e:report['queries'][name]={'error':str(e),'query':query}
 Path(args.out).write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf8')
 print('Saved',args.out)
if __name__=='__main__':main()
