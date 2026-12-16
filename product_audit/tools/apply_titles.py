"""Apply data/titles_v2.csv to the content files and the Merchant csvs (name only; images/links untouched).
Run AFTER tools/retitle.py. Then rebuild the sync pages (make_sync_page.py) with a NEW db key and republish them on the same URLs."""
import csv,json,glob
MAN={953:'مشروب عشبة وزيت اليانسون – 25 ظرف',954:'مشروب عشبة وزيت الكركديه – 25 ظرف',955:'مشروب عشبة وزيت الشاي الأخضر – 25 ظرف',956:'مشروب عشبة وزيت البابونج – 25 ظرف',1391:'زيت السعد عشبة وزيت – 250 مل'}
new={}
for x in csv.DictReader(open('product_audit/data/titles_v2.csv',encoding='utf-8-sig')): new[int(x['n'])]=MAN.get(int(x['n']),x['new'])
import os
if os.path.exists('product_audit/data/title_overrides.json'):   # owner decisions: final titles (r12)
    for k,v in json.load(open('product_audit/data/title_overrides.json')).items(): new[int(k)]=v
ch=0;changed=[]
for f in sorted(glob.glob('product_audit/batches_v2/*.out.json')):
    d=json.load(open(f)); c=False
    for x in d:
        t=new.get(x['n'])
        if t and x['name']!=t: x.setdefault('name_old',x['name']); changed.append((x['n'],x['name'],t)); x['name']=t; c=True; ch+=1
    if c: json.dump(d,open(f,'w'),ensure_ascii=False,indent=0)
tot=0
for f in glob.glob('product_audit/merchant/MERCHANT_*.csv'):
    if 'VALIDATION' in f: continue
    rows=list(csv.DictReader(open(f,encoding='utf-8-sig'))); fl=list(rows[0].keys())
    for r in rows:
        t=new.get(int(r['n']))
        if t and r['title']!=t: r['title']=t; tot+=1
    with open(f,'w',newline='',encoding='utf-8-sig') as o:
        w=csv.DictWriter(o,fieldnames=fl);w.writeheader();w.writerows(rows)
with open('product_audit/data/titles_changed_last_apply.csv','w',newline='',encoding='utf-8-sig') as o:
    w=csv.writer(o);w.writerow(['n','قبل','بعد']);w.writerows(sorted(changed))
print('out.json names changed:',ch,'| merchant rows patched:',tot,'| list: data/titles_changed_last_apply.csv')
