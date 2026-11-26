import csv, json, time, statistics, urllib.request, urllib.parse, urllib.error, math, pathlib, datetime
P='PREFIX prolex: <https://prolexbase.univ-oran.dz/ontology#> PREFIX ontolex: <http://www.w3.org/ns/lemon/ontolex#> '
W='PREFIX wd: <http://www.wikidata.org/entity/> PREFIX wdt: <http://www.wikidata.org/prop/direct/> PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#> '
D='PREFIX dbr: <http://dbpedia.org/resource/> PREFIX dbo: <http://dbpedia.org/ontology/> PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#> '
L='"ar", "arz", "de", "en", "fr", "ko", "pl", "sr"'
endpoints={'Prolexbase':'http://localhost:7200/repositories/Prolexbase_IJITCS_TEST_235','Wikidata':'https://query.wikidata.org/sparql','DBpedia':'https://dbpedia.org/sparql'}
queries={
('A','Prolexbase'):P+'SELECT DISTINCT ?language ?written WHERE { ?entry a prolex:Prolexeme ; ontolex:denotes prolex:Pivot_46763 ; prolex:hasLanguage ?language ; ontolex:canonicalForm ?form . ?form ontolex:writtenRep ?written . } ORDER BY ?language',
('A','Wikidata'):W+'SELECT DISTINCT ?language ?label WHERE { wd:Q85 rdfs:label ?label . BIND(LANG(?label) AS ?language) FILTER(?language IN ('+L+')) } ORDER BY ?language',
('A','DBpedia'):D+'SELECT DISTINCT ?language ?label WHERE { dbr:Cairo rdfs:label ?label . BIND(LANG(?label) AS ?language) FILTER(?language IN ('+L+')) } ORDER BY ?language',
('B','Prolexbase'):P+'SELECT DISTINCT ?region ?label WHERE { prolex:Pivot_27 prolex:hasMeronym ?region . ?region prolex:hasType prolex:Type_28 . ?entry ontolex:denotes ?region ; ontolex:canonicalForm ?form . ?form ontolex:writtenRep ?label . FILTER(LANG(?label) = "fr") } ORDER BY ?label',
('B','Wikidata'):W+'SELECT DISTINCT ?region ?label WHERE { wd:Q142 wdt:P150 ?region . ?region rdfs:label ?label . FILTER(LANG(?label) = "fr") } ORDER BY ?label',
('B','DBpedia'):D+'SELECT DISTINCT ?region ?label WHERE { ?region dbo:country dbr:France ; a dbo:Region ; rdfs:label ?label . FILTER(LANG(?label) = "fr") } ORDER BY ?label',
('C','Prolexbase'):P+'SELECT DISTINCT ?entry ?language ?written WHERE { ?entry a prolex:Derivative ; prolex:isLexicalEntryOf prolex:Pivot_46763 ; prolex:hasLanguage ?language . ?entry (ontolex:canonicalForm|ontolex:otherForm) ?form . ?form ontolex:writtenRep ?written . } ORDER BY ?language ?written',
('C','Wikidata'):W+'SELECT DISTINCT ?language ?demonym WHERE { wd:Q85 wdt:P1549 ?demonym . BIND(LANG(?demonym) AS ?language) } ORDER BY ?language ?demonym',
('C','DBpedia'):D+'SELECT DISTINCT ?language ?demonym WHERE { dbr:Cairo dbo:demonym ?demonym . BIND(LANG(?demonym) AS ?language) } ORDER BY ?language ?demonym'}
REF=['Auvergne-Rhône-Alpes','Bourgogne-Franche-Comté','Bretagne','Centre-Val de Loire','Corse','Grand Est','Hauts-de-France','Île-de-France','Normandie','Nouvelle-Aquitaine','Occitanie','Pays de la Loire',"Provence-Alpes-Côte d'Azur",'Guadeloupe','Martinique','Guyane','La Réunion','Mayotte']
def pct(a,p):
    a=sorted(a); k=(len(a)-1)*p; i=math.floor(k); j=math.ceil(k); return a[i]+(a[j]-a[i])*(k-i)
def main():
    out=pathlib.Path('M2_benchmark_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S')); out.mkdir(); summaries=[]; coverage=[]
    with (out/'raw_timings.csv').open('w',newline='',encoding='utf-8') as f:
        writer=csv.writer(f); writer.writerow(['task','resource','phase','run','utc','elapsed_ms','status','rows','error']); f.flush()
        for (task,resource),query in queries.items():
            key=task+'_'+resource; (out/(key+'.rq')).write_text(query,encoding='utf-8'); times=[]; counts=[]; first=None
            for i in range(23):
                phase='warmup' if i<3 else 'measurement'; run=i+1 if i<3 else i-2; stamp=datetime.datetime.now(datetime.timezone.utc).isoformat(); start=time.perf_counter(); status='ok'; n=''; error=''
                try:
                    params={'query':query};
                    if resource=='Prolexbase': params['infer']='false'
                    req=urllib.request.Request(endpoints[resource]+'?'+urllib.parse.urlencode(params),headers={'Accept':'application/sparql-results+json','User-Agent':'Prolexbase-M2-academic-benchmark/1.0 (University of Oran 1; contact: kenniche.ahlem@univ-oran1.dz)'})
                    with urllib.request.urlopen(req,timeout=60) as response:
                        raw=response.read(); elapsed=(time.perf_counter()-start)*1000; headers=dict(response.headers.items()); data=json.loads(raw); bindings=data['results']['bindings']; n=len(bindings)
                    h={k.lower():v for k,v in headers.items()}
                    if h.get('x-sql-state','').upper() in ('S1TAT','S1T00') or any('timeout' in str(v).lower() or 'partial' in str(v).lower() for k,v in h.items() if k.startswith('x-sql') or k.startswith('x-sparql')): raise ValueError('Partial response / endpoint timeout: '+str(h))
                    (out/(key+'_'+phase+'_'+str(run)+'.json')).write_bytes(raw)
                    if phase=='measurement':
                        times.append(elapsed); counts.append(n)
                        if first is None: first=bindings
                except Exception as e:
                    elapsed=(time.perf_counter()-start)*1000; status='error'; error=str(e); n=''
                writer.writerow([task,resource,phase,run,stamp,round(elapsed,3),status,n,error]); f.flush(); print(key,phase,run,status,n,round(elapsed,2),'ms',flush=True)
                time.sleep(1 if resource=='Prolexbase' else 3)
            summaries.append([task,resource,len(times),20-len(times),min(counts) if counts else '',max(counts) if counts else '',statistics.mean(times) if times else '',statistics.stdev(times) if len(times)>1 else '',pct(times,.5) if times else '',pct(times,.95) if times else ''])
            if task=='B' and first is not None:
                for ref in REF:
                    hits=sorted({b['region']['value'] for b in first if b.get('label',{}).get('value','').casefold()==ref.casefold()}); coverage.append([resource,ref,bool(hits),' | '.join(hits)])
    for name,head,rows in [('summary.csv',['task','resource','successful','failed','min_rows','max_rows','mean_ms','sample_sd_ms','p50_ms','p95_ms'],summaries),('B_exact_coverage.csv',['resource','reference','found','entity_uris'],coverage)]:
        with (out/name).open('w',newline='',encoding='utf-8-sig') as f: w=csv.writer(f); w.writerow(head); w.writerows(rows)
    import shutil
    shutil.make_archive(str(out),'zip',root_dir=out); print('Results:',out.with_suffix('.zip').resolve())
if __name__=='__main__': main()
