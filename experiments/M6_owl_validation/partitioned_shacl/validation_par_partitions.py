"""Validation SHACL par focus nodes, depuis GraphDB, bornée en mémoire.
Ce script est exact pour le fichier shapes_structurelles.ttl fourni : contraintes
locales basées sur les triples sortants des sujets ciblés, sans inférence.
"""
import argparse, csv, json, os, sys, time, urllib.parse, urllib.request
from pathlib import Path
from rdflib import Graph, URIRef, Literal, BNode
from rdflib.namespace import RDF
from pyshacl import validate

ROOT = Path(__file__).resolve().parent
PROLEX = 'https://prolexbase.univ-oran.dz/ontology#'
ONTOLEX = 'http://www.w3.org/ns/lemon/ontolex#'
CLASSES = [
 ('LexicalEntry', PROLEX+'LexicalEntry'),
 ('Form', ONTOLEX+'Form'),
 ('SourceDerivativeRecord', PROLEX+'SourceDerivativeRecord'),
 ('TemporalFrequency', PROLEX+'TemporalFrequency'),
]
SH = 'http://www.w3.org/ns/shacl#'


def ask(endpoint, query, timeout=180):
    data = urllib.parse.urlencode({'query': query, 'infer': 'false'}).encode('utf-8')
    req = urllib.request.Request(endpoint, data=data, headers={
        'Accept': 'application/sparql-results+json',
        'Content-Type': 'application/x-www-form-urlencoded; charset=utf-8',
    })
    for trial in range(3):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                result = json.loads(r.read().decode('utf-8'))
            return result['results']['bindings']
        except Exception as exc:
            if trial == 2:
                raise RuntimeError(f'Impossible de lire GraphDB: {exc}') from exc
            print(f'  Tentative {trial+1} echouee ({type(exc).__name__}); nouvelle tentative...', flush=True)
            time.sleep(3 * (trial+1))


def term(value):
    t=value['type']; val=value['value']
    if t == 'uri': return URIRef(val)
    if t == 'bnode': return BNode(val)
    if t in ('literal', 'typed-literal'):
        if 'xml:lang' in value: return Literal(val, lang=value['xml:lang'])
        if 'datatype' in value: return Literal(val, datatype=URIRef(value['datatype']), normalize=False)
        return Literal(val)
    raise ValueError('Terme SPARQL non reconnu : '+str(value))


def execute_batch(endpoint, names, shapes):
    values=' '.join('<'+uri+'>' for uri in names)
    q=f'SELECT ?s ?p ?o WHERE {{ VALUES ?s {{ {values} }} ?s ?p ?o }}'
    bindings=ask(endpoint, q)
    g=Graph()
    for b in bindings: g.add((term(b['s']),term(b['p']),term(b['o'])))
    # Controler que toutes les ressources sont presentes et typees comme attendu.
    # Pas de nouveaux focus nodes cibles crees artificiellement.
    for uri in names:
        if not any(g.predicate_objects(URIRef(uri))):
            raise RuntimeError('Sujet sans triplets dans le lot : '+uri)
    conforms, report_g, _ = validate(
        data_graph=g, shacl_graph=shapes, inference='none',
        advanced=False, abort_on_first=False, allow_warnings=False,
    )
    rows=[]
    for r in report_g.subjects(RDF.type, URIRef(SH+'ValidationResult')):
        get=lambda p: next(iter(report_g.objects(r,URIRef(SH+p))),None)
        rows.append({
            'focus':str(get('focusNode') or ''),
            'path':str(get('resultPath') or ''),
            'severity':str(get('resultSeverity') or ''),
            'component':str(get('sourceConstraintComponent') or ''),
            'message':str(get('resultMessage') or ''),
        })
    return conforms, len(g), rows


def save_atomic(path, obj):
    tmp=path.with_suffix('.tmp')
    tmp.write_text(json.dumps(obj,ensure_ascii=False),encoding='utf-8')
    os.replace(tmp,path)


def make_final(output, complete):
    records=[]
    for p in sorted((output/'lots').glob('*.json')):
        records.append(json.loads(p.read_text(encoding='utf-8')))
    counts={name:{'resources':0,'batches':0,'violations':0} for name,_ in CLASSES}
    for item in records:
        v=counts[item['class']]
        v['resources']+=item['resources']
        v['batches']+=1
        v['violations']+=len(item['results'])
    with (output/'violations.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=['classe','focus','path','severity','component','message'])
        writer.writeheader()
        for item in records:
            for issue in item['results']:
                writer.writerow({'classe':item['class'],**issue})
    total=sum(v['violations'] for v in counts.values())
    lines=['RAPPORT SHACL STRUCTUREL PAR PARTITIONS','',
      'Methode : pySHACL avec les triplets sortants complets de chaque focus node.',
      'Referentiel : shapes_structurelles.ttl ; inference=none.',
      'Ne couvre PAS les contraintes SPARQL/globales, imports, inférences ou liens entrants.',
      'writtenRep non obligatoire dans ce profil ; audit strict distinct : 89 843 absences.',
      'Execution complete : '+('OUI' if complete else 'NON'),'',
      'Classe | Ressources examinees | Lots | Violations']
    for name, v in counts.items():
        lines.append(f"{name} | {v['resources']} | {v['batches']} | {v['violations']}")
    lines += ['',f'TOTAL VIOLATIONS : {total}',
      ('CONFORME AUX SHAPES TESTEES : '+('OUI' if total==0 else 'NON')) if complete else 'RESULTAT GLOBAL NON ETABLI : execution incomplete']
    (output/'rapport_SHACL_PARTITIONS.txt').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print('\n'.join(lines),flush=True)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--repository',default='Prolexbase_IJITCS_TEST_235')
    parser.add_argument('--batch-size',type=int,default=300)
    parser.add_argument('--max-batches',type=int,default=0,help='Mode essai : nombre total de lots avant arret volontaire')
    a=parser.parse_args()
    if not 1<=a.batch_size<=500: parser.error('batch-size doit etre entre 1 et 500 pour limiter la RAM')
    endpoint='http://localhost:7200/repositories/'+urllib.parse.quote(a.repository,safe='')
    shapes=Graph(); shapes.parse(ROOT/'shapes_structurelles.ttl',format='turtle')
    output=ROOT/'resultats_partitions'; (output/'lots').mkdir(parents=True,exist_ok=True)
    config_path=output/'configuration.json'
    config={'repository':a.repository,'batch_size':a.batch_size,'shapes_sha256':__import__('hashlib').sha256((ROOT/'shapes_structurelles.ttl').read_bytes()).hexdigest()}
    if config_path.exists():
        old=json.loads(config_path.read_text(encoding='utf-8'))
        if old!=config: raise RuntimeError('Configuration changee : ne pas melanger les resultats. Renommez resultats_partitions avant de relancer.')
    else:save_atomic(config_path,config)
    print('Depot :',a.repository,'| Taille de lot :',a.batch_size,flush=True)
    print('Le graphe TriG complet n est PAS charge dans Python.',flush=True)
    n_batches=0
    for name, cls_uri in CLASSES:
        offset=0
        while True:
            page_key=f'{name}_{offset:09d}'
            file=output/'lots'/(page_key+'.json')
            if file.exists():
                item=json.loads(file.read_text(encoding='utf-8'))
                if item['resources']<a.batch_size:
                    print(name,'termine (reprise).',flush=True);break
                offset+=a.batch_size
                continue
            q=(f'SELECT DISTINCT ?s WHERE {{ ?s a <{cls_uri}> }} '
               f'ORDER BY ?s LIMIT {a.batch_size} OFFSET {offset}')
            names=[x['s']['value'] for x in ask(endpoint,q)]
            if not names:
                # sentinelle fin de classe, permet une reprise rapide
                save_atomic(file, {'class':name,'offset':offset,'resources':0,'triples':0,'conforms':True,'results':[]})
                break
            conforms, triples, rows=execute_batch(endpoint,names,shapes)
            item={'class':name,'offset':offset,'resources':len(names),'triples':triples,'conforms':bool(conforms),'results':rows}
            save_atomic(file,item)
            offset+=len(names)
            n_batches+=1
            if n_batches%10==0 or rows:
                print(f'{name} : {offset} sujets traites, {triples} triplets dans le dernier lot, {len(rows)} violations dans ce lot.',flush=True)
            if len(names)<a.batch_size:break
            if a.max_batches and n_batches>=a.max_batches:
                make_final(output,False)
                print('Test limite volontairement atteint. Relancer sans --max-batches pour finir.',flush=True)
                return 0
        print('Classe terminee :',name,flush=True)
    make_final(output,True)
    return 0

if __name__=='__main__':
    try:sys.exit(main())
    except KeyboardInterrupt:
        print('\nInterrompu. Tous les lots termines sont enregistres. Relancer pour reprendre.',flush=True)
        sys.exit(130)
    except Exception as e:
        print('\nERREUR :',str(e),flush=True)
        sys.exit(2)
