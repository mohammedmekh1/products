"""Apply high-confidence rows of data/verify_final/A00x_fc.csv: appends to data/verified_fixes.json (old->new), logs APPLIED_HIGH.csv,
routes low/medium -> NEEDS_DECISION_A001_A006.csv (medium+low), not_found -> NO_SOURCE_A001_A006.csv. Idempotent. Never touches price/qty/images/status."""
import csv,json,glob,re
V='product_audit/data/verify_final/'
it={}
for f in glob.glob('product_audit/batches_v2/*.out.json'):
    for x in json.load(open(f)): it[str(x['n'])]=x
fx=json.load(open('product_audit/data/verified_fixes.json')); have={(str(r['n']),r['old'],r['new']) for r in fx}
rows=[]
import sys
for f in ([sys.argv[1]] if len(sys.argv)>1 else sorted(glob.glob(V+'A00?_fc.csv'))): rows+=[dict(r,batch='A%03d'%int(r['batch']) if r['batch'].isdigit() else r['batch']) for r in csv.DictReader(open(f,encoding='utf-8-sig'))]
app=[];skip=[];nd=[];ns=[]
for r in rows:
    if r['field']=='not_found': ns.append(r); continue
    if r['confidence']!='high' or not r['correct'].strip(): nd.append(r); continue
    x=it.get(r['n']); cur=r['current'].strip(); new=r['correct'].strip()
    if not x or r['field']=='desc': nd.append(r); continue
    if r['field']=='brand':
        if cur and cur in json.dumps(x,ensure_ascii=False): pair=(cur,new)
        else: nd.append(dict(r,reason=r['reason']+' | brand text not found'));continue
    else:
        if cur==x['name']: pair=(cur,new)
        else: nd.append(dict(r,reason=r['reason']+' | current != live title'));continue
    if (r['n'],)+pair not in have: fx.append({'n':int(r['n']),'old':pair[0],'new':pair[1]})
    app.append(dict(n=r['n'],field=r['field'],before=pair[0],after=pair[1],source=r['source']))
json.dump(fx,open('product_audit/data/verified_fixes.json','w'),ensure_ascii=False,indent=0)
def wr(p,rs,fl):
    w=csv.DictWriter(open(p,'a' if 'a' else 'w',newline='',encoding='utf-8-sig'),fieldnames=fl,extrasaction='ignore')
    w.writerows(rs)
for p,rs,fl in((V+'APPLIED_HIGH.csv',app,['n','field','before','after','source']),(V+'NEEDS_DECISION_A001_A006.csv',nd,['batch','n','field','current','correct','source','confidence','reason']),(V+'NO_SOURCE_A001_A006.csv',ns,['batch','n','field','current','correct','source','confidence','reason'])):
    # append without duplicate BOM/header
    with open(p,'a',newline='',encoding='utf-8') as fh: w=csv.DictWriter(fh,fieldnames=fl,extrasaction='ignore'); w.writerows(rs)
print('applied',len(app),'needs_decision',len(nd),'no_source',len(ns))
