#!/usr/bin/env python3
"""Rebuild the instance & temporal frequency layers from the retained SQL dump.
Preserves non-target RDF. No fabricated source values. Python 3 stdlib only.
"""
import argparse, collections, csv, hashlib, io, json, re, time, zipfile
from pathlib import Path

LANGS=('arb','arz','deu','eng','fra','ita','kor','nld','pol','por','spa','srp','wol')
NS='https://prolexbase.univ-oran.dz/ontology#'
PREFIX='''@prefix ontolex: <http://www.w3.org/ns/lemon/ontolex#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix prolex: <https://prolexbase.univ-oran.dz/ontology#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
'''

def escaped(s):
    return json.dumps(s, ensure_ascii=False)

def parse_values(line):
    # Parses one phpMyAdmin INSERT tuple per line, including MySQL backslash escapes.
    text=line.strip().rstrip(',;').strip()
    if not (text.startswith('(') and text.endswith(')')):
        return None
    text=text[1:-1]; out=[]; cur=[]; quoted=False; i=0
    while i<len(text):
        c=text[i]
        if quoted:
            if c=='\\' and i+1<len(text):
                n=text[i+1];cur.append({'0':'\x00','n':'\n','r':'\r','t':'\t','b':'\b','Z':'\x1a'}.get(n,n));i+=2;continue
            if c=="'":
                if i+1<len(text) and text[i+1]=="'":cur.append("'");i+=2;continue
                quoted=False;i+=1;continue
            cur.append(c);i+=1;continue
        if c=="'":quoted=True;i+=1;continue
        if c==',':
            v=''.join(cur).strip();out.append(None if v=='NULL' else v);cur=[];i+=1;continue
        cur.append(c);i+=1
    v=''.join(cur).strip();out.append(None if v=='NULL' else v)
    if quoted:raise ValueError('Unterminated quoted tuple')
    return out

def stream_sql(sql_path):
    pat=re.compile(r'^INSERT INTO `([^`]+)` \((.*)\) VALUES$')
    cur_table=None; cols=[]; in_insert=False
    with open(sql_path,'r',encoding='utf-8',errors='strict') as f:
        for lineno,line in enumerate(f,1):
            m=pat.match(line.strip())
            if m:
                cur_table=m.group(1);cols=re.findall(r'`([^`]+)`',m.group(2));in_insert=True;continue
            if not in_insert:continue
            if line.lstrip().startswith('('):
                vals=parse_values(line)
                if vals is None or len(vals)!=len(cols):
                    raise ValueError(f'Columns mismatch {cur_table}:{lineno}: {len(vals) if vals else None} vs {len(cols)}')
                yield cur_table, dict(zip(cols,vals))
                if line.rstrip().endswith(';'):in_insert=False
            elif line.strip() and not line.lstrip().startswith('--'):
                in_insert=False

def analyse_sql(sql_path, out):
    stats=collections.Counter(); data={}; years={}; cats={}; missing=collections.Counter(); ids=set()
    db=out/'source_rows';db.mkdir(exist_ok=True)
    ofiles={};writers={}
    try:
        for table,row in stream_sql(sql_path):
            if table=='year_frequency':
                years[row['NUM_YEAR_FREQUENCY']]=row['YEARNB'];continue
            if table=='frequency':
                cats[row['NUM_FREQUENCY']]=row;continue
            if table in ('derivative_arb','prolexeme_arb'):
                stats[table]+=1; continue
            if not (table.startswith('instance_') or table.startswith('frequency_')):continue
            lang=table.split('_',1)[1]
            if lang not in LANGS:continue
            stats[table]+=1
            if table not in writers:
                fd=open(db/(table+'.csv'),'w',encoding='utf-8',newline='');ofiles[table]=fd
                wr=csv.DictWriter(fd,fieldnames=list(row));wr.writeheader();writers[table]=wr
            writers[table].writerow(row)
            if table.startswith('instance_'):
                if row['NUM_INSTANCE'] is None:missing['instance_missing_pk']+=1
                if row.get('NUM_PIVOT') is None:missing['instance_missing_pivot']+=1
                if row.get('LABEL_INSTANCE') is None:missing['instance_missing_label']+=1
            else:
                if row.get('NUM_FREQUENCY') is None:missing['frequency_missing_code']+=1
                if row.get('NUM_YEAR_FREQUENCY') is None:missing['frequency_missing_year']+=1
    finally:
        for f in ofiles.values():f.close()
    (out/'sql_audit.json').write_text(json.dumps({'rows':stats,'year_lookup':years,'frequency_categories':cats,'nulls':missing},ensure_ascii=False,indent=2),encoding='utf8')
    return stats,years,cats,missing

def write_nt(f,s,p,o):
    f.write(f'<{NS}{s}> <{p if p.startswith("http") else NS+p}> {o} .\n')

def uri(s):return '<'+NS+s+'>'

def typed_n(x,typ='integer'):return f'"{x}"^^<http://www.w3.org/2001/XMLSchema#{typ}>'

def make_new_nt(out,years,cats):
    nt=out/'instances_frequency_from_sql.nt'; st=collections.Counter(); observed=[]
    with open(nt,'w',encoding='utf8',buffering=1024*1024) as f:
        for lang in LANGS:
            fn=out/'source_rows'/f'instance_{lang}.csv'
            if not fn.exists():continue
            with open(fn,encoding='utf8',newline='') as inp:
                for row in csv.DictReader(inp):
                    idx=row['NUM_INSTANCE'];s=f'LexicalEntry_instance_{lang}_{idx}'; form=f'Form_instance_{lang}_{idx}'
                    write_nt(f,s,'http://www.w3.org/1999/02/22-rdf-syntax-ns#type',uri('LexicalEntry'))
                    write_nt(f,s,'http://www.w3.org/1999/02/22-rdf-syntax-ns#type',uri('Instance'))
                    write_nt(f,s,'hasLanguage',uri('Language_'+lang))
                    write_nt(f,s,'lexicalType',escaped('instance'))
                    write_nt(f,s,'http://www.w3.org/ns/lemon/ontolex#otherForm',uri(form))
                    write_nt(f,form,'http://www.w3.org/1999/02/22-rdf-syntax-ns#type','<http://www.w3.org/ns/lemon/ontolex#Form>')
                    write_nt(f,form,'formType',escaped('instance'))
                    for fk,prefix,prop in [('NUM_PIVOT','Pivot_','isLexicalEntryOf'),('NUM_PROLEXEME',f'LexicalEntry_prolexeme_{lang}_','sourceProlexeme'),('NUM_ALIAS',f'LexicalEntry_alias_{lang}_','sourceAlias'),('NUM_DERIVATIVE',f'LexicalEntry_derivative_{lang}_','sourceDerivative'),('NUM_MORPHOLOGY',f'Morphology_{lang}_','hasMorphology'),('NUM_PART_OF_SPEECH','PartOfSpeech_','sourcePartOfSpeech'),('NUM_SCRIPT','Script_','hasScript'),('NUM_DIALECT','Dialect_','hasDialect')]:
                        v=row.get(fk)
                        if v is not None and v!='':
                            write_nt(f,s,prop,uri(prefix+v));st[f'{lang}_{fk}_present']+=1
                            if fk=='NUM_PIVOT':write_nt(f,prefix+v,'hasLexicalEntry',uri(s))
                    if row.get('LABEL_INSTANCE') is not None:
                        label=row['LABEL_INSTANCE'];tag={'arb':'ar','arz':'arz','fra':'fr','eng':'en','srp':'sr','deu':'de','pol':'pl','nld':'nl','ita':'it','spa':'es','por':'pt','kor':'ko','wol':'wo'}.get(lang,lang)
                        write_nt(f,form,'http://www.w3.org/ns/lemon/ontolex#writtenRep',escaped(label)+'@'+tag)
                        write_nt(f,s,'http://www.w3.org/2000/01/rdf-schema#label',escaped(label)+'@'+tag)
                    st[f'instance_{lang}']+=1
            fn=out/'source_rows'/f'frequency_{lang}.csv'
            if not fn.exists():continue
            with open(fn,encoding='utf8',newline='') as inp:
                for row in csv.DictReader(inp):
                    prolexeme=row['NUM_PROLEXEME'];year_id=row['NUM_YEAR_FREQUENCY'];cat=row['NUM_FREQUENCY']
                    obs=f'TF_{lang}_{prolexeme}_{year_id}';entry=f'LexicalEntry_prolexeme_{lang}_{prolexeme}'
                    write_nt(f,obs,'http://www.w3.org/1999/02/22-rdf-syntax-ns#type',uri('TemporalFrequency'))
                    write_nt(f,obs,'hasLanguage',uri('Language_'+lang))
                    write_nt(f,obs,'observedProlexeme',uri(entry))
                    write_nt(f,entry,'hasTemporalFrequency',uri(obs))
                    write_nt(f,obs,'sourceYearFrequencyId',typed_n(year_id))
                    year=years.get(year_id)
                    if year is not None and year!='':write_nt(f,obs,'yearValue',typed_n(year))
                    else:st['frequency_unknown_year']+=1
                    if cat is not None and cat!='':
                        write_nt(f,obs,'sourceFrequencyCode',typed_n(cat))
                        write_nt(f,obs,'hasFrequencyCategory',uri(f'FrequencyCategory_{cat}'))
                    else:st['frequency_unknown_category']+=1
                    st[f'frequency_{lang}']+=1
        for cat,row in cats.items():
            src='FrequencyCategory_'+cat
            write_nt(f,src,'http://www.w3.org/1999/02/22-rdf-syntax-ns#type',uri('FrequencyCategory'))
            for key,lang in [('FRA_FREQUENCY','fr'),('ENG_FREQUENCY','en')]:
                if row.get(key):write_nt(f,src,'http://www.w3.org/2000/01/rdf-schema#label',escaped(row[key])+'@'+lang)
        for c in ('FrequencyCategory','TemporalFrequency'):
            write_nt(f,c,'http://www.w3.org/1999/02/22-rdf-syntax-ns#type','<http://www.w3.org/2002/07/owl#Class>')
        for p in ('observedProlexeme','hasFrequencyCategory','sourceProlexeme','sourceAlias','sourceDerivative','hasScript','hasDialect','sourcePartOfSpeech'):
            write_nt(f,p,'http://www.w3.org/1999/02/22-rdf-syntax-ns#type','<http://www.w3.org/2002/07/owl#ObjectProperty>')
        for p in ('sourceYearFrequencyId','sourceFrequencyCode'):
            write_nt(f,p,'http://www.w3.org/1999/02/22-rdf-syntax-ns#type','<http://www.w3.org/2002/07/owl#DatatypeProperty>')
    (out/'materialization_counts.json').write_text(json.dumps(st,indent=2),encoding='utf8')
    return nt,st

SUBJ=re.compile(r'^prolex:([^\s]+)')
PIVOT_REF=re.compile(r'prolex:LexicalEntry_instance_(?:arb|arz|deu|eng|fra|ita|kor|nld|pol|por|spa|srp|wol)_\d+')
TF_REF=re.compile(r'prolex:TF_[a-z]{3}_\d+_\d+')
LINK_PRED=re.compile(r'(?ms)^    (prolex:hasLexicalEntry|prolex:hasTemporalFrequency) (.*?)([;.])(?=\n|$)')

def transform_block(block,counter):
    m=SUBJ.match(block)
    if m:
        sub=m.group(1)
        if sub.startswith(('LexicalEntry_instance_','Form_instance_','TF_')):
            counter['removed_blocks']+=1
            return ''
    def repl(m):
        prop,raw,term=m.groups()
        parts=[p.strip() for p in raw.split(',')]
        if prop=='prolex:hasLexicalEntry':kept=[x for x in parts if not PIVOT_REF.fullmatch(x)]
        else:kept=[x for x in parts if not TF_REF.fullmatch(x)]
        removed=len(parts)-len(kept)
        if removed:counter['old_backlinks_removed']+=removed
        if not removed:return m.group(0)
        if kept:return '    '+prop+' '+',\n        '.join(kept)+term
        # If the last predicate in block, replace preceding semicolon with period later.
        return ''
    transformed=LINK_PRED.sub(repl,block)
    if transformed!=block:
        transformed=re.sub(r';\s*$', '.',transformed.rstrip())+'\n'
    return transformed

def compact_nt_line(line):
    # N-Triples statements are valid Turtle; avoid unsafe URI rewriting.
    return line

def rebuild(base_zip,out,nt,patch_zip):
    target=out/'prolexbase_sql_integral_frequency_model.ttl';ct=collections.Counter();begin=time.monotonic()
    marker=b'# Arabic derivative and instance resources from retained SQL export'
    with zipfile.ZipFile(base_zip) as z,z.open('prolexbase_final_arabic_retained.ttl') as src,open(target,'wb',buffering=1024*1024) as f:
        pending=b''
        found_marker=False
        while chunk:=src.read(2**20):
            blob=pending+chunk
            if marker in blob:
                blob,_after=blob.split(marker,1)
                found_marker=True
            parts=blob.split(b'\n\n')
            pending=parts.pop() if not found_marker else b''
            for b in parts:
                if b:
                    t=transform_block(b.decode('utf8'),ct)
                    if t:f.write(t.encode('utf8')+b'\n\n')
                    ct['processed_blocks']+=1
            if found_marker:
                if pending:
                    t=transform_block(pending.decode('utf8'),ct)
                    if t:f.write(t.encode('utf8')+b'\n')
                break
        if not found_marker:raise RuntimeError('Arabic patch marker not found; base may be incompatible')
        ct['arabic_patch_detected']=1
        f.write(b'\n# Retained Arabic derivatives and their pivot links\n')
        with zipfile.ZipFile(patch_zip) as az, az.open('arabic_derivative_instance_REPLACEMENT.nt') as patch:
            for line in patch:
                if b'_derivative_arb_' in line and b'_instance_arb_' not in line:
                    f.write(compact_nt_line(line))
                    ct['arabic_derivative_patch_triples']+=1
        f.write(b'\n# SQL instances and annual frequency observations, all languages\n')
        with open(nt,'rb') as s:
            while line:=s.readline():
                f.write(compact_nt_line(line))
                ct['sql_new_triples']+=1
    ct['elapsed_s']=round(time.monotonic()-begin,2);ct['bytes']=target.stat().st_size
    (out/'build_counts.json').write_text(json.dumps(ct,indent=2),encoding='utf8')
    return target,ct

def main():
    a=argparse.ArgumentParser();a.add_argument('--sql',required=True);a.add_argument('--rdf-zip',required=True);a.add_argument('--arabic-patch-zip',required=True);a.add_argument('--out',required=True);args=a.parse_args()
    out=Path(args.out);out.mkdir(parents=True,exist_ok=True)
    stat,years,cats,missing=analyse_sql(args.sql,out)
    nt,ns=make_new_nt(out,years,cats)
    ttl,ct=rebuild(args.rdf_zip,out,nt,args.arabic_patch_zip)
    manifest={'input_sql':str(args.sql),'base_rdf':str(args.rdf_zip),'sql_rows':dict(stat),'missing':dict(missing),'rdf_counts':dict(ns),'build':dict(ct),'file_size_bytes':ttl.stat().st_size}
    (out/'BUILD_MANIFEST.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf8')
    print(json.dumps({'sql_rows':stat,'build':ct,'ttl':str(ttl)},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
