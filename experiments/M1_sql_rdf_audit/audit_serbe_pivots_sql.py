"""Audit reproductible des divergences de pivots dans l'export SQL Prolexbase.
Usage: python audit_serbe_pivots_sql.py '/chemin/vers/prolexkhadraoui.sql'
"""
import re, csv, json, sys
from collections import Counter
from pathlib import Path
source = Path(sys.argv[1])
output = Path(__file__).with_name('AUDIT_SERBE_3229_DIVERGENCES_SQL.csv')
pattern = re.compile(r"^\((\d+), (?:'(?:\\.|[^'\\])*'|NULL), (.*)\)[,;]?$",re.S)
prolexemes,derives,instances={}, {}, []
state=None
with source.open(encoding='utf-8',errors='replace') as stream:
    for raw in stream:
        if raw.startswith('INSERT INTO `prolexeme_srp` '): state='p';continue
        if raw.startswith('INSERT INTO `instance_srp` '): state='i';continue
        if raw.startswith('INSERT INTO `derivative_srp` '): state='d';continue
        if state is None:continue
        line=raw.rstrip('\r\n')
        if not line.startswith('('):
            if line.endswith(';'):state=None
            continue
        match=pattern.match(line)
        if not match:continue
        ident=int(match.group(1))
        elements=match.group(2).split(',')
        def nullable_int(x):return None if x.strip()=='NULL' else int(x.strip())
        if state=='p':prolexemes[ident]=nullable_int(elements[0])
        elif state=='d':derives[ident]=nullable_int(elements[0])
        else:
            if len(elements)!=8:raise ValueError(f'Unexpected instance columns: {ident}')
            instances.append((ident,[nullable_int(x) for x in elements]))
counts=Counter(); rows=[]; examples=[]
for ident,values in instances:
    morph,pos,pivot,prolexeme,alias,derivative,script,dialect=values
    counts['instances']+=1
    if prolexeme not in prolexemes:
        counts['source_missing']+=1
        continue
    prolex_pivot=prolexemes[prolexeme]
    if pivot==prolex_pivot:
        counts['same_pivot']+=1
        continue
    counts['pivot_different']+=1
    if derivative is None:counts['different_without_derivative']+=1
    else:counts['different_with_derivative']+=1
    deriv_pivot=derives.get(derivative) if derivative is not None else None
    if derivative is not None and pivot==deriv_pivot:counts['different_derivative_pivot_matches_instance']+=1
    rows.append([ident,pivot,prolexeme,prolex_pivot,derivative,deriv_pivot,alias,morph,pos])
with output.open('w',encoding='utf-8-sig',newline='') as fh:
    w=csv.writer(fh);w.writerow(['NUM_INSTANCE','NUM_PIVOT_instance','NUM_PROLEXEME','NUM_PIVOT_prolexeme','NUM_DERIVATIVE','NUM_PIVOT_derivative','NUM_ALIAS','NUM_MORPHOLOGY','NUM_PART_OF_SPEECH']);w.writerows(rows)
summary=Path(__file__).with_name('AUDIT_SERBE_3229_SYNTHESE.json')
summary.write_text(json.dumps({'source_filename':source.name,'counts':dict(counts),'output_csv':output.name,'comment':'Source SQL audit only; 3229 mismatches are SOURCE properties, not proved semantics of derivative.'},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(dict(counts),ensure_ascii=False,indent=2))
print(output)
