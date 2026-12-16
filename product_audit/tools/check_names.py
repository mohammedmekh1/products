"""Name consistency: out.json name == merchant title == intro prefix == info 'الأسم'. Prints only mismatches."""
import json,glob,csv,re
m={}
for f in glob.glob('product_audit/merchant/MERCHANT_A0*.csv'):
    for r in csv.DictReader(open(f,encoding='utf-8-sig')): m[int(r['n'])]=r['title']
bad=0
for f in sorted(glob.glob('product_audit/batches_v2/*.out.json')):
    for x in json.load(open(f)):
        n=x['name']; i=dict((k.strip(),v) for k,v in x['info']); pr=[]
        if m.get(int(x['n']))!=n: pr.append('merchant')
        if not x['intro'].startswith(n): pr.append('intro')
        if i.get('الأسم')!=n: pr.append('info')
        if '—' in n or re.search(r'[A-Za-z]{3,}',re.sub(r'\b(SPF|UV|BB|CC)\b','',n)): pr.append('latin/dash')
        if pr: bad+=1; print(x['n'],pr)
print('mismatches',bad)
