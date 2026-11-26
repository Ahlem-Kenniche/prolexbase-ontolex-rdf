#!/usr/bin/env python3
"""IJITCS M7. Read-only GraphDB benchmark, Python standard library only."""
import argparse, csv, json, math, random, statistics, time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

PRE = 'PREFIX prolex: <https://prolexbase.univ-oran.dz/ontology#>\nPREFIX ontolex: <http://www.w3.org/ns/lemon/ontolex#>\n'
QUERIES = {
 'B1': ('Arabic–French common pivots', PRE + '''SELECT (COUNT(DISTINCT ?pivot) AS ?n) WHERE {
    ?ar a prolex:Prolexeme ; prolex:hasLanguage prolex:Language_arb ; ontolex:denotes ?pivot .
    ?fr a prolex:Prolexeme ; prolex:hasLanguage prolex:Language_fra ; ontolex:denotes ?pivot .
 }'''),
 'B2': ('Arabic derivatives grouped by category', PRE + '''SELECT ?category (COUNT(DISTINCT ?d) AS ?n) WHERE {
    ?d a prolex:Derivative ; prolex:hasLanguage prolex:Language_arb ; prolex:hasDerivativeCategory ?category .
 } GROUP BY ?category ORDER BY ?category'''),
 'B3': ('Explicit semantic relations grouped by predicate', PRE + '''SELECT ?predicate (COUNT(*) AS ?n) WHERE {
    VALUES ?predicate { prolex:accessibleVia prolex:hasMeronym prolex:hasSynonym }
    ?source ?predicate ?target .
 } GROUP BY ?predicate ORDER BY ?predicate'''),
 'B4': ('Canonical labels for Cairo pivot', PRE + '''SELECT DISTINCT ?lang ?written WHERE {
    ?entry a prolex:Prolexeme ; ontolex:denotes prolex:Pivot_46763 ;
           prolex:hasLanguage ?lang ; ontolex:canonicalForm ?form .
    ?form ontolex:writtenRep ?written .
 } ORDER BY ?lang'''),
 'B5': ('Three-language pivot lookup', PRE + '''SELECT DISTINCT ?pivot ?arName ?frName ?enName WHERE {
    ?ar a prolex:Prolexeme ; prolex:hasLanguage prolex:Language_arb ; ontolex:denotes ?pivot ; ontolex:canonicalForm ?arForm .
    ?arForm ontolex:writtenRep ?arName .
    ?fr a prolex:Prolexeme ; prolex:hasLanguage prolex:Language_fra ; ontolex:denotes ?pivot ; ontolex:canonicalForm ?frForm .
    ?frForm ontolex:writtenRep ?frName .
    ?en a prolex:Prolexeme ; prolex:hasLanguage prolex:Language_eng ; ontolex:denotes ?pivot ; ontolex:canonicalForm ?enForm .
    ?enForm ontolex:writtenRep ?enName .
 } ORDER BY ?pivot LIMIT 20'''),
}

def percentile(x, pct):
    data = sorted(x); pos=(len(data)-1)*pct/100.0
    low=int(math.floor(pos)); high=int(math.ceil(pos))
    return data[low] + (pos-low)*(data[high]-data[low])

def run(endpoint, text, timeout):
    payload=urlencode({'query':text,'infer':'false'}).encode('utf-8')
    req=Request(endpoint, data=payload, headers={'Accept':'application/sparql-results+json','Content-Type':'application/x-www-form-urlencoded; charset=utf-8','User-Agent':'IJITCS-M7-benchmark/1.0'},method='POST')
    start=time.perf_counter()
    with urlopen(req,timeout=timeout) as response:
        obj=json.loads(response.read().decode('utf-8'))
    elapsed=(time.perf_counter()-start)*1000
    rows=obj.get('results',{}).get('bindings',[])
    return elapsed, rows

def main():
    ap=argparse.ArgumentParser(description='GraphDB M7 P50/P95 benchmark, read-only')
    ap.add_argument('--endpoint',default='http://localhost:7200/repositories/Prolexbase_IJITCS_TEST')
    ap.add_argument('--warmups',type=int,default=3)
    ap.add_argument('--runs',type=int,default=20)
    ap.add_argument('--timeout',type=int,default=300)
    ap.add_argument('--out',default='m7_results')
    args=ap.parse_args()
    if args.warmups<0 or args.runs<2: ap.error('warmups >=0, runs >=2 required')
    output=Path(args.out); output.mkdir(parents=True,exist_ok=True)
    for key,(name,q) in QUERIES.items(): (output/f'{key}.rq').write_text(q+'\n',encoding='utf-8')
    meta={'endpoint':args.endpoint,'include_inferred_requested':False,'warmups':args.warmups,'runs':args.runs,'timeout_seconds':args.timeout,'start_utc':datetime.now(timezone.utc).isoformat(),'percentile_method':'linear interpolation rank (n-1)*p; warmups excluded','timing_scope':'wall-clock HTTP round trip; NOT GraphDB engine-only time','python_standard_library':True}
    (output/'settings.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False),encoding='utf-8')
    records=[]; signatures={}; rng=random.Random(20261118)
    def execute(key,phase,round_num):
        label,q=QUERIES[key]
        try: duration,rows=run(args.endpoint,q,args.timeout)
        except (URLError,HTTPError,ValueError,TimeoutError) as e:
            print(f'ERREUR {key} {phase} tour {round_num}: {e}',flush=True)
            raise
        signature=json.dumps(rows,sort_keys=True,ensure_ascii=False)
        if key not in signatures: signatures[key]=signature
        elif signature!=signatures[key]: print(f'ATTENTION: resultat varie pour {key}',flush=True)
        records.append({'query':key,'phase':phase,'round':round_num,'elapsed_ms':round(duration,3),'result_rows':len(rows)})
        print(f'{phase:7} {key} {round_num:2}: {duration:.1f} ms | {len(rows)} ligne(s)',flush=True)
        if phase=='warmup' and round_num==1:
            (output/f'{key}_result_example.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False),encoding='utf-8')
    try:
        for i in range(1,args.warmups+1):
            ids=list(QUERIES);rng.shuffle(ids)
            for key in ids: execute(key,'warmup',i)
        for i in range(1,args.runs+1):
            ids=list(QUERIES);rng.shuffle(ids)
            for key in ids: execute(key,'measure',i)
    finally:
        with (output/'raw_timings.csv').open('w',newline='',encoding='utf-8-sig') as f:
            writer=csv.DictWriter(f,fieldnames=['query','phase','round','elapsed_ms','result_rows']); writer.writeheader();writer.writerows(records)
    summaries=[]
    for key,(label,q) in QUERIES.items():
        vals=[r['elapsed_ms'] for r in records if r['query']==key and r['phase']=='measure']
        if not vals: continue
        result={'id':key,'query':label,'n_measured':len(vals),'min_ms':min(vals),'mean_ms':statistics.mean(vals),'p50_ms':percentile(vals,50),'p95_ms':percentile(vals,95),'max_ms':max(vals),'rows_returned':next(r['result_rows'] for r in records if r['query']==key)}
        summaries.append(result)
    with (output/'summary.csv').open('w',newline='',encoding='utf-8-sig') as f:
        writer=csv.DictWriter(f,fieldnames=['id','query','n_measured','min_ms','mean_ms','p50_ms','p95_ms','max_ms','rows_returned']);writer.writeheader();writer.writerows(summaries)
    (output/'summary.json').write_text(json.dumps({'metadata':meta,'workloads':summaries},indent=2,ensure_ascii=False),encoding='utf-8')
    print('\nTERMINÉ. Envoyez summary.csv ET les fichiers B1_result_example.json, B2_result_example.json, B3_result_example.json.\n',flush=True)

if __name__=='__main__': main()
