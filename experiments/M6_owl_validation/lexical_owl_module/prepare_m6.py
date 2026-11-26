#!/usr/bin/env python3
"""Create controlled HermiT test files from GraphDB's Turtle export.
Streaming, preserving complete Turtle subject blocks; never changes input.
"""
import argparse, re, pathlib, sys, time
p=argparse.ArgumentParser()
p.add_argument('--data',required=True,help='GraphDB Turtle file')
p.add_argument('--schema',default='M6_schema.ttl')
p.add_argument('--out',required=True)
p.add_argument('--limit',type=int,default=50000,help='0 for complete dataset')
a=p.parse_args()
data=pathlib.Path(a.data)
schema=pathlib.Path(a.schema)
out=pathlib.Path(a.out)
if not data.is_file() or not schema.is_file(): sys.exit('ERROR: input Turtle file or schema not found')
print('Input bytes:', data.stat().st_size, flush=True)
# GraphDB emits prefixes at beginning and Turtle statements separated by blank lines.
# Keep all language/pivot blocks for the sample (small), plus exactly limit lexical entry subjects.
lexpat=re.compile(r'^prolex:LexicalEntry_[^\s]+\s')
selected=0
seen=0
with data.open('r',encoding='utf-8-sig',newline='') as f, out.open('w',encoding='utf-8',newline='\n') as w:
    w.write(schema.read_text(encoding='utf-8').rstrip()+'\n\n')
    block=[]
    def consume(block):
        global selected, seen
        if not block: return
        b=''.join(block)
        m=lexpat.match(b.lstrip())
        if m:
            seen+=1
            if a.limit==0 or selected<a.limit:
                selected+=1
                w.write(b+'\n')
        else:
            # Include prefix declarations and any non-entry subject blocks.
            # Language and pivot declarations are needed as named individuals.
            w.write(b+'\n')
    for line in f:
        if not line.strip():
            consume(block); block=[]
        else: block.append(line)
    consume(block)
print('Source lexical subjects:',seen,'exported:',selected,'output bytes:',out.stat().st_size, flush=True)
if seen!=770740: print('WARNING: source entry subject count differs from 770740. Check export!',file=sys.stderr)
if a.limit and selected!=min(a.limit,seen): sys.exit('ERROR: sample incomplete')
