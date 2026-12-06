"""Remove/soften risky claim sentences in x['merchant'] (and nothing else). Idempotent. Logs product_audit/data/verify_final/DESC_FIXES.csv"""
import json,glob,re,csv,sys
sys.path.insert(0,'product_audit/tools'); import desc_claims as dc
# sentence-level rules: (regex, action) action: 'drop' or replacement callable
DROP=[r'العبوة أصلية من|تُباع بعبوتها الأصلية|يقدَّم بعبوته الأصلية|المنتج أصلي|يتوفر المنتج من .* بعبوته الأصلية|يصل في عبوته الأصلية|اختُبر تحت إشراف أطباء|مجربة تحت إشراف طبي|تأتي بعبوتها الأصلية',
 r'يقوي مينا|يقوي صفيحة الظفر|تقوي الشعر وتغذيه|يقوي حاجزها|يقوي الخصلات']
SOFT=[(r'ومختبر جلدياً ونسائياً|مختبر جلدياً ونسائياً|ومختبر جلدياً|مختبر جلدياً','بحسب الماركة اختُبر جلدياً')]
def clean(m):
    ch=[]; out=[]
    for s in dc.sents(m):
        if any(re.search(p,s) for p in DROP): ch.append(('drop',s)); continue
        o=s
        for p,r in SOFT:
            if re.search(p,o) and 'بحسب الماركة اختُبر' not in o:
                o=re.sub(p,r,o,count=1); ch.append(('soft',s))
        out.append(o)
    r=' '.join(out)
    if ch and len(r)<500: r+=' يُنصح بقراءة تعليمات الاستخدام والمكونات على العبوة قبل الاستعمال، وبحفظه في مكان بارد وجاف بعيداً عن متناول الأطفال.'
    return r,ch
log=[]
for f in sorted(glob.glob('product_audit/batches_v2/*.out.json')):
    d=json.load(open(f)); dirty=False
    for x in d:
        m=x.get('merchant','')
        if not m: continue
        nm,ch=clean(m)
        if ch and nm!=m:
            x['merchant']=nm; dirty=True
            for a,s in ch: log.append((x['n'],a,s[:160]))
    if dirty: json.dump(d,open(f,'w'),ensure_ascii=False,indent=0)
w=csv.writer(open('product_audit/data/verify_final/DESC_FIXES.csv','w',newline='',encoding='utf-8-sig')); w.writerow(['n','action','sentence']); w.writerows(log)
print(len(log),'changes',len({l[0] for l in log}),'products')
