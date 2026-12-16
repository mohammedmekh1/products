"""Apply verified text fixes to batches_v2/*.out.json (idempotent). Source: data/verified_fixes.json = [{"n":106|"*","old":"...","new":"..."}]
n="*" = every product (boilerplate removal). Replaces inside all string fields (recursively) of each item. Run after fix_content.py, before build_merchant."""
import json,glob,re
fx=json.load(open('product_audit/data/verified_fixes.json'))
def rep(o,pairs):
    if isinstance(o,str):
        for a,b in pairs: o=o.replace(a,b)
        return o
    if isinstance(o,list): return [rep(v,pairs) for v in o]
    if isinstance(o,dict): return {k:rep(v,pairs) for k,v in o.items()}
    return o
tot=0
for f in glob.glob('product_audit/batches_v2/*.out.json'):
    d=json.load(open(f)); ch=False
    for i,x in enumerate(d):
        pairs=[(r['old'],r['new']) for r in fx if str(r['n']) in ('*',str(x['n']))]
        if not pairs: continue
        y=rep(x,pairs)
        if y!=x: d[i]=y; ch=True; tot+=1
    if ch: json.dump(d,open(f,'w'),ensure_ascii=False)
print('verified fixes applied to',tot,'items')
