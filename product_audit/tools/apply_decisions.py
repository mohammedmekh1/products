"""Apply owner decisions on NEEDS_DECISION_A001_A006.csv: titles 1179/1164 and brand swaps (Move On->EXA/Tung, الذراع & هامر->آرم آند هامر, أزرق ماجيك->بلو ماجيك) in batches_v2 (name, brand, brand_en and every text field).
Idempotent; logs to APPLIED_HIGH.csv; removes applied rows from NEEDS_DECISION. Run from repo root, then tools/rebuild_all.sh."""
import csv,json,glob,re
V='product_audit/data/verify_final/'
nd=list(csv.DictReader(open(V+'NEEDS_DECISION_A001_A006.csv',encoding='utf-8-sig')))
SW={'Move On':None,'الذراع & هامر':'آرم آند هامر','أزرق ماجيك':'بلو ماجيك'}
OLDV={'الذراع & هامر':['الذراع & هامر','الذراع &amp; هامر','الذراع هامر']}
EN={'آرم آند هامر':'Arm & Hammer','بلو ماجيك':'Blue Magic','إكسا':'EXA','تونج':'Tung'}
todo={}; titles={}
for r in nd:
    if r['field']=='brand' and r['current'] in SW and r['correct'] in EN and r['n']!='956': todo[int(r['n'])]=(r['current'],r['correct'])
    if r['field']=='title' and r['n'] in ('1179','1164'): titles[int(r['n'])]=(r['current'],r['correct'])
def rep(o,pairs):
    if isinstance(o,str):
        for a,b in pairs: o=o.replace(a,b)
        return o
    if isinstance(o,list): return [rep(v,pairs) for v in o]
    if isinstance(o,dict): return {k:rep(v,pairs) for k,v in o.items()}
    return o
log=[];done=set()
for f in glob.glob('product_audit/batches_v2/*.out.json'):
    d=json.load(open(f)); ch=False
    for i,x in enumerate(d):
        n=x['n']; y=x
        if n in titles:
            o,nw=titles[n]; y=rep(y,[(o,nw)])
            if y!=x: log.append((n,'title',o,nw)); done.add(n)
        if n in todo:
            cur,new=todo[n]; en=EN[new]; before=json.dumps(x,ensure_ascii=False)
            pairs=[(v,new) for v in OLDV.get(cur,[cur])] if cur!='Move On' else [('Move On',en)]
            y=rep(y,pairs); y=dict(y); y['brand']=new; y['brand_en']=en
            if y!=x: log.append((n,'brand',x.get('brand_en') or x.get('brand') or cur,new+' / '+en)); done.add(n)
        if y!=x: d[i]=y; ch=True
    if ch: json.dump(d,open(f,'w'),ensure_ascii=False)
w=csv.writer(open(V+'APPLIED_HIGH.csv','a',newline='',encoding='utf-8'))
for n,fld,b,a in log: w.writerow([n,fld,b,a,'قرار المالك (NEEDS_DECISION)'])
keep=[r for r in nd if not ((r['field']=='brand' and int(r['n']) in done and r['n']!='956') or (r['field']=='title' and r['n'] in('1179','1164') and int(r['n']) in done))]
with open(V+'NEEDS_DECISION_A001_A006.csv','w',newline='',encoding='utf-8-sig') as fh:
    wr=csv.DictWriter(fh,fieldnames=list(nd[0].keys())); wr.writeheader(); wr.writerows(keep)
print('applied',len(log),'remaining decisions',len(keep),'of',len(nd))
