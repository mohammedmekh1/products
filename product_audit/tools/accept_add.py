import csv,json,os,re,sys
R='product_audit/' if os.path.isdir('product_audit') else ''
m={int(r['n']):r for r in csv.DictReader(open(R+'data/still_no_image.csv',encoding='utf-8-sig'))}
p=R+'data/image_accept_r4.json'
acc=json.load(open(p)) if os.path.exists(p) else []
have={a['n'] for a in acc}
for t in sys.argv[1:]:
    n,k=(t.split(':')+['1'])[:2];n=int(n)
    if n in have: continue
    alt=re.sub(r'\s+',' ',re.sub(r'[^ء-ي ]',' ',m[n]['name'])).strip()[:100]
    acc.append({'n':n,'id':int(m[n]['id']),'files':[f'{n}_{k}.jpg'],'alt':alt})
json.dump(acc,open(p,'w'),ensure_ascii=False,indent=1);print(len(acc))
