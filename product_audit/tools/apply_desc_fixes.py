"""Remove/soften risky claim sentences in x['merchant'] (and nothing else). Idempotent. Logs product_audit/data/verify_final/DESC_FIXES.csv"""
import json,glob,re,csv,sys
sys.path.insert(0,'product_audit/tools'); import desc_claims as dc
# sentence-level rules: (regex, action) action: 'drop' or replacement callable
DROP=[r'العبوة أصلية من|تُباع بعبوتها الأصلية|يقدَّم بعبوته الأصلية|المنتج أصلي|يتوفر المنتج من .* بعبوته الأصلية|يصل في عبوته الأصلية|اختُبر تحت إشراف أطباء|مجربة تحت إشراف طبي|تأتي بعبوتها الأصلية',
 r'يقوي مينا|يقوي صفيحة الظفر|تقوي الشعر وتغذيه|يقوي حاجزها|يقوي الخصلات']
SOFT=[(r'ومختبر جلدياً ونسائياً|مختبر جلدياً ونسائياً|ومختبر جلدياً|مختبر جلدياً','بحسب الماركة اختُبر جلدياً')]
SIZEFIX={2027:('50 مل','35 مل'),2099:('100 مل','100 جم'),2135:('100 مل','100 جم'),2183:('250 مل','250 غ'),2184:('250 مل','250 غ'),2185:('250 مل','250 غ'),1265:('150 جم','150 مل'),1438:('400 جم','600 جم'),1439:('400 جم','600 جم')}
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
# ---- page description (d, HTML): same rules + extra
DROPD=DROP+[r'اختباراً سريرياً|سريرياً|سريريا|تفتيح البشرة|تحت إشراف طبي|مجرب|بعض البائعين.*(يقوي|ينشط)|ينشط الجذور|يقوي الشعر|تقوي الشعر|يقوي مينا|يعزز مستويات الرطوبة']
import html as H
def clean_d(h):
    ch=[]
    for s in dc.sents(re.sub(r'<[^>]+>','\n',h)):
        s0=s; s=H.unescape(s).strip()
        drop=any(re.search(p,s) for p in DROPD)
        if re.search(r'(?<![ء-ي])يضمن(?![ء-ي])|(?<![ء-ي])مضمون(?![ء-ي])',s):
            s2=re.sub(r'فهذا يضمن|ما يضمن|يضمن لك|يضمن','يساعد على',s); s2=s2.replace('خيار مضمون','خيار مألوف').replace('اختيار مضمون بالمعنى العملي','اختيار مألوف').replace('مضمون','مألوف')
            if s2!=s and s0 in h: h=h.replace(s0,s2,1); ch.append(('soft',s)); continue
        if drop and s0 in h:
            n=h.replace(s0,'',1)
            n=re.sub(r'<(p|li)>\s*[.،]*\s*</\1>','',n)
            h=n; ch.append(('drop',s))
    return h,ch
log=[]
for f in sorted(glob.glob('product_audit/batches_v2/*.out.json')):
    d=json.load(open(f)); dirty=False
    for x in d:
        if x['n'] in (1949,1950,1951):
            keep=x.get('name_old'); js=json.dumps(x,ensure_ascii=False)
            ns=re.sub(r'BB(?=\s*لاب)','بي بي',js).replace('بي بي لاب بي بي لاب','بي بي لاب').replace('بي بي لاب، بي بي لاب','بي بي لاب')
            if ns!=js:
                x.clear(); x.update(json.loads(ns)); 
                if keep is not None: x['name_old']=keep
                dirty=True; log.append((x['n'],'bb-fix','all'))
        if x['n'] in SIZEFIX:
            keep=x.get('name_old'); js=json.dumps(x,ensure_ascii=False); o_,n_=SIZEFIX[x['n']]
            ns=js.replace(o_,n_)
            if ns!=js:
                x.clear(); x.update(json.loads(ns))
                if keep is not None: x['name_old']=keep
                dirty=True; log.append((x['n'],'size-fix',o_+'>'+n_))
        d0=x.get('d','')
        if d0:
            nd,chd=clean_d(d0)
            if chd and nd!=d0:
                x['d']=nd; dirty=True
                for a,s_ in chd: log.append((x['n'],'page-'+a,s_[:160]))
        m=x.get('merchant','')
        if not m: continue
        nm,ch=clean(m)
        if ch and nm!=m:
            x['merchant']=nm; dirty=True
            for a,s in ch: log.append((x['n'],a,s[:160]))
    if dirty: json.dump(d,open(f,'w'),ensure_ascii=False,indent=0)
import os
LP='product_audit/data/verify_final/DESC_FIXES.csv'
old=[tuple(r) for r in list(csv.reader(open(LP,encoding='utf-8-sig')))[1:]] if os.path.exists(LP) else []
log=old+[(str(a),b,c) for a,b,c in log]; log=list(dict.fromkeys(tuple(l) for l in log))
w=csv.writer(open(LP,'w',newline='',encoding='utf-8-sig')); w.writerow(['n','action','sentence']); w.writerows(log)
print(len(log),'changes',len({l[0] for l in log}),'products')
