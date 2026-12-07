import json,glob,re,csv,collections,sys
sys.path.insert(0,'product_audit/tools'); import desc_claims as dc
V='product_audit/data/verify_final/'
it={}
for f in glob.glob('product_audit/batches_v2/*.out.json'):
    for x in json.load(open(f)): it[x['n']]=x
# supplements
SUP=re.compile(r'مكمل|كبسول|أقراص|حبوب|فيتامين(ات)?\b.*(يومي|حبة)|غذائي|جرعة|بروتين باودر|كولاجين.*(أكياس|مشروب)|مشروب عشبي|ظرف')
rows=[]
for n,x in sorted(it.items()):
    t=x.get('name','')+' '+x.get('merchant','')
    nm=x.get('name','')
    if re.search(r'مكمل|\d+\s*(حبة|قرص|كبسولة|كبسولات)|أقراص|حلوى|مشروب|ظرف|ساشيه|علكة',nm) and 'قطن' not in nm and not re.search(r'غسول|شامبو|كريم|سيروم|مقشر',nm):
        h=[w for w,_ in dc.hits(x.get('merchant',''))]
        rows.append([n,x.get('name',''),x.get('brand',''),';'.join(sorted(set(h))),'مراجعة يدوية: لا ادعاء صحي، العبارة "ليس دواءً" موجودة' if re.search(r'لا يُعد دواء|ليس دواء|لا يعد دواء|مكمل غذائي',x['merchant']) else 'أضف تنبيه: مكمل غذائي وليس دواءً'])
w=csv.writer(open(V+'SUPPLEMENTS_REVIEW.csv','w',newline='',encoding='utf-8-sig')); w.writerow(['n','name','brand','claim_words','note']); w.writerows(rows)
# dup phrases
c=collections.Counter(); who=collections.defaultdict(set)
for n,x in it.items():
    for s in dc.sents(x.get('merchant','')):
        if len(s)>25: c[s]+=1; who[s].add(n)
top=[(s,k) for s,k in c.most_common(20) if k>1]
w=csv.writer(open(V+'DUP_PHRASES.csv','w',newline='',encoding='utf-8-sig')); w.writerow(['count','sentence','example_ns'])
for s,k in top: w.writerow([k,s,' '.join(map(str,sorted(who[s])[:6]))])
# remaining claims
rem=[(n,wd,s[:140]) for n,x in sorted(it.items()) for wd,s in dc.hits(x.get('merchant',''))]
fx=list(csv.DictReader(open(V+'DESC_FIXES.csv',encoding='utf-8-sig')))
print(len(rows),'supp;',len(top),'dups; remaining',len(rem),len({r[0] for r in rem}),'; fixes',len(fx))
json.dump(rem,open('/tmp/claude-0/s/265432027801/scratchpad/rem.json','w'),ensure_ascii=False)
