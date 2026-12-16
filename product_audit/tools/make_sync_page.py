"""Build the Salla sync (update/create) HTML page for one batch.
usage: python3 product_audit/tools/make_sync_page.py A001 product_audit/batches/A001_p1.json [more.json ...]
Output: product_audit/pages/sync_<BATCH>.html  (published as an Artifact; data embedded)."""
import json,sys,csv
NEWOK={195,193,150,142,126,120,114,113,106,105,104}  # verified absent from the store (SKU/GTIN/name search); may be created hidden
import os
for _f in ('newok_r1','newok_r2','newok_r3'):
    if os.path.exists('product_audit/data/%s.json'%_f): NEWOK|=set(json.load(open('product_audit/data/%s.json'%_f)))
batch=sys.argv[1]; files=sys.argv[2:]
idx={int(r['n']):r for r in csv.DictReader(open('product_audit/data/master_index.csv',encoding='utf-8-sig'))}
skip=set(json.load(open('product_audit/data/skip_%s.json'%batch))) if __import__('os').path.exists('product_audit/data/skip_%s.json'%batch) else set()
items=[]
for f in files:
    for x in json.load(open(f)):
        if x['n'] in skip: continue
        r=idx[x['n']]
        qty=20 if int(r['target_price'])<=50 else 10
        items.append(dict(old=(r.get('range')=='old' and x['n'] not in NEWOK),images=[u for u in x.get('images',[]) if str(u).startswith('https://')][:5],alt=x.get('alt',''),qty=qty,n=x['n'],barcode=r['barcode'],gtin=r['gtin'],price=int(r['target_price']),name=x['name'],brand=(x.get('brand_en') or x.get('brand','')),brandAr=x.get('brand',''),
          description=x['d'],mt=x['mt'],md=x['md'],skus=[ 'MNT-'+r['barcode'], 'MNT-R%d'%x['n'], r['sku'] ]))
items.sort(key=lambda i:i['n'])
data=json.dumps(items,ensure_ascii=False).replace('<','\\u003c')
html=open('product_audit/tools/sync_template.html',encoding='utf8').read().replace('__BATCH__',batch).replace('__DATA__',data)
open('product_audit/pages/sync_%s.html'%batch,'w',encoding='utf8').write(html)
print(len(items),'items',len(html)//1024,'KB')
