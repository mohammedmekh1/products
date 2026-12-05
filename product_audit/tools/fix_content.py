"""Owner rules 5 Dec (audit phase): name consistency (title/info/intro/merchant), features filter, drop brand_note, new FAQ bank, re-render.
usage: python3 product_audit/tools/fix_content.py [A001 A002 ...]   (default: all). Run after retitle.py+fix_titles.py+apply_titles.py"""
import json,glob,re,sys
sys.path.insert(0,'product_audit/tools')
import render_desc as R
from retitle import BRAND_FIX
from tips_bank import T as TIPS, SHADE
BREN=json.load(open('product_audit/data/brands_en.json'))
KEEP_UP=re.compile(r'^[A-Z]{1,4}$')
SZ=re.compile(r'\s[–-]\s(\d.*)$')
def first(s,mx=200):
    s=re.sub(r'\s+',' ',str(s)).strip(); m=re.match(r'(.+?[.!؟])(\s|$)',s)
    t=m.group(1) if m and len(m.group(1))>=25 else s
    return t[:mx].rstrip()
CLS=[('lips',r'شفاه|روج|ملمع'),('eyes',r'ماسكارا|آيلاينر|ظلال|حواجب|رموش|كحل|عيون'),('face',r'كونسيلر|كريم أساس|بودرة|هايلايتر|أحمر خدود|برايمر|باليت|مكياج|فاونديشن'),
('sun',r'واقي شمس|حماية من الشمس'),('oral',r'أسنان|معجون|غسول فم|خيط'),('deo',r'عرق|رول أون|تعرق'),('hair',r'شعر|شامبو|بلسم|فروة|صبغة'),('perf',r'كولونيا|عطر|معطر'),
('body',r'جسم|استحمام|صابون|شاور|مقشر'),('skin',r'سيروم|كريم|لوشن|غسول|ماء ميسيلار|بشرة|وجه|محلول|مرطب')]
Q={'lips':('كيف أضع المنتج على الشفاه؟','ما الذي أنتبه له عند استخدامه؟','لمن يناسب هذا المنتج؟','ما حجم العبوة؟'),
'eyes':('كيف أطبّقه حول العينين؟','هل من تنبيه عند الاستخدام؟','لمن يناسب هذا المنتج؟','ما حجم العبوة؟'),
'face':('كيف أضعه على الوجه؟','ما الذي يجب الانتباه إليه؟','لمن يناسب هذا المنتج؟','ما حجم العبوة؟'),
'sun':('كيف أضع واقي الشمس؟','هل هناك تنبيه عند الاستخدام؟','لمن يناسب هذا المنتج؟','كم حجم العبوة؟'),
'oral':('كيف أستخدمه للعناية بالفم والأسنان؟','هل هناك تنبيه عند الاستخدام؟','لمن يناسب هذا المنتج؟','ما حجم العبوة؟'),
'deo':('كيف أستخدمه تحت الإبط؟','هل هناك تنبيه عند الاستخدام؟','لمن يناسب هذا المنتج؟','كم حجم العبوة؟'),
'hair':('كيف أستخدمه على الشعر؟','هل هناك تنبيه عند الاستخدام؟','لمن يناسب هذا المنتج؟','كم حجم العبوة؟'),
'perf':('كيف أستخدمه؟','هل هناك تنبيه عند الاستخدام؟','لمن يناسب هذا المنتج؟','كم حجم العبوة؟'),
'body':('كيف أستخدمه للجسم؟','هل هناك تنبيه عند الاستخدام؟','لمن يناسب هذا المنتج؟','ما حجم العبوة؟'),
'skin':('كيف أضيفه إلى روتين البشرة؟','ما الذي يجب الانتباه إليه؟','لمن يناسب هذا المنتج؟','ما حجم العبوة؟'),
'other':('كيف أستخدم المنتج؟','هل هناك تنبيه عند الاستخدام؟','لمن يناسب هذا المنتج؟','ما حجم العبوة؟')}
def cls(x):
    t=x['name']
    for k,p in CLS:
        if re.search(p,t): return k
    return 'other'
BADF=re.compile(r'^(حجم|الحجم|عبوة|بحجم|الدرجة|من خط|للوجه والجسم|مناسب للوجه والجسم)|أطباء|كما ورد|بحسب اسم|[A-Za-z]{3,}|\d+(?:[.,]\d+)?\s*(?:مل|جم|جرام|غرام|غ|لتر|قطعة|ظرف)')
def feats(x):
    out=[]
    for f in x.get('features',[]):
        f=re.sub(r'\s+',' ',f).strip()
        if BADF.search(f) or len(f)<18 or f.count(' ')<2: continue
        if R.BAD.search(f): continue
        out.append(f)
    return out if len(out)>=3 else []
CNT={}
def faq(x):
    c=cls(x); q=Q[c]; info=dict((k.strip(),v) for k,v in x['info'])
    size=str(info.get('الحجم','')).strip()
    wh=x.get('whom') or ['']
    a=[first(x.get('usage',''))or 'اتبع طريقة الاستخدام المذكورة في الوصف.', first(x.get('caution','')) or 'اقرأ ما على العبوة وتوقف عن الاستخدام عند ظهور تهيج.', first(wh[0]) , f'يأتي بحجم {size}.' if size else '']
    out=[[q[i],a[i]] for i in range(4) if a[i] and not (i==1 and CNT.get(a[i],0)>3) and not (i==2 and CNT.get(a[i],0)>3)]
    if len(out)<3:
        u=re.sub(r'\s+',' ',str(x.get('usage',''))).strip(); sents=[t.strip() for t in re.split(r'(?<=[.!؟])\s+',u) if len(t.strip())>=20]
        if len(sents)>1: out.append(['هل هناك خطوة إضافية عند الاستخدام؟',sents[1][:220]])
    if len(out)<3 and info.get('النوع'): out.append(['ما نوع هذا المنتج؟',f"هو {info['النوع']} من {x.get('brand') or 'الماركة'}."])
    if len(out)<3 and len(wh)>1 and wh[1]: out.append(['هل يصلح لحالات أخرى؟',first(wh[1])])
    return out[:4]
LAT=re.compile(r"(?<![\w\u0600-\u06FF])[A-Za-z][A-Za-z'’&.\-]*(?:\s+[A-Za-z][A-Za-z'’&.\-]*)*(?![\w\u0600-\u06FF])")
def dlat(t):
    def rep(m):
        r=m.group(0)
        if re.search(r'\d',r) or (r.upper()==r and len(r.replace(' ',''))<=4): return r
        return ' '
    t=LAT.sub(rep,str(t))
    t=re.sub(r'\(\s*\)|\[\s*\]','',t); t=re.sub(r'\s+([،.؟!:])',r'\1',t); t=re.sub(r'([(])\s+',r'\1',t); t=re.sub(r'\s+([)])',r'\1',t)
    t=re.sub(r'،\s*،','،',t); t=re.sub(r'\s+',' ',t).strip(); t=re.sub(r'^[،\-–\s]+','',t)
    return t
NUMCL=re.compile(r'\d+\s*(?:ساعة|ساعات|يوماً|يوما|أيام|أسبوع|أسابيع)|(?:ساعة|ساعات)\s*\d+|24\s*ساعة|ليوم كامل|طوال اليوم')
def dclaim(t):
    sents=re.split(r'(?<=[.!؟])\s+',str(t)); keep=[z for z in sents if not NUMCL.search(z)]
    return ' '.join(keep).strip()
CLAIMLOG=[]
import check_text as CT
def dbroken(t):
    t=re.sub(r'\.{2,}','.',str(t))
    ss=re.split(r'(?<=[.!؟])\s+',t); keep=[z for z in ss if not any(b.search(z if z.rstrip()[-1:] in '.!؟' else z+'.') for b in CT.BRK) and (z.rstrip()[-1:] in '.!؟' or len(ss)==1 and len(z)<90)]
    return ' '.join(keep).strip()
def clean_all(x):
    n=x['n']
    for k in ('intro','merchant','usage','caution'):
        if k in x: x[k]=dlat(x[k])
    for k in ('about','features','whom'):
        if k in x: x[k]=[dlat(z) for z in x[k] if dlat(z)]
    for k in ('intro','merchant'):
        v=dclaim(dbroken(x[k])); x[k]=v
    x['about']=[dclaim(dbroken(z)) for z in x['about'] if dclaim(dbroken(z))]
    if not x['about']: x['about']=[z for z in (x['whom']+x['features'])[:3]]
    x['features']=[dbroken(z) for z in x['features'] if not NUMCL.search(z) and dbroken(z)]
    for k in ('usage','caution'):
        x[k]=dbroken(x[k]) or ('اقرأ ما على العبوة قبل الاستخدام وتوقف عند ظهور تهيج.' if k=='caution' else 'اتبع إرشادات الاستخدام المدونة على العبوة.')
    x['whom']=[dbroken(z) for z in x['whom'] if not NUMCL.search(z) and dbroken(z)] or ['لمن يبحث عن هذا النوع من المنتجات.']
    for k in ('usage','caution'):
        if NUMCL.search(x.get(k,'')): CLAIMLOG.append((n,k,x[k][:120]))
def shortfall(x):
    return len(re.sub('<[^>]+>','',R.render(x)))
def add_tips(x):
    c=cls(x); pool=list(TIPS[c]); off=int(x['n'])%max(1,len(pool)); pool=pool[off:]+pool[:off]
    base=(x.get('usage','')+x.get('caution','')).replace(' ','')
    tips=[]
    if c in('lips','face','eyes') and re.search(r'درجة|\d{2}',x['name']): tips.append(SHADE)
    x['tips']=tips
    i=0
    while shortfall(x)<1850 and i<len(pool) and len(x['tips'])<5:
        t=pool[i]; i+=1
        if t.replace(' ','')[:30] in base: continue
        x['tips'].append(t)
ORIG=json.load(open('product_audit/data/content_orig/orig_fields.json'))
def fix(x):
    for k,v in ORIG[str(x['n'])].items():
        if k not in('faq',): x[k]=json.loads(json.dumps(v))
    n=x['name']; b=(x.get('brand') or '').strip()
    m=SZ.search(n); size=m.group(1).strip() if m else ''
    info=[[k,v] for k,v in x['info']]
    d={k.strip():i for i,(k,v) in enumerate(info)}
    if 'الأسم' in d: info[d['الأسم']][1]=n
    else: info.insert(0,['الأسم',n])
    d={k.strip():i for i,(k,v) in enumerate(info)}
    if size and 'الحجم' in d: info[d['الحجم']][1]=size
    x['info']=info
    x['intro']=re.sub(r'\s+',' ',x['intro']).strip(); x['merchant']=re.sub(r'\s+',' ',x['merchant']).strip()
    clean_all(x)
    x['intro']=(n+'. '+x['intro']).strip()
    mer=(n+'. '+x['merchant']).strip()
    if len(mer)<520:
        for z in list(x['about'])+list(x['whom'])+list(x['features']):
            if len(mer)>=520: break
            mer+=' '+z
    x['merchant']=mer[:1000].rsplit(' ',1)[0] if len(mer)>1000 else mer
    x['features']=feats(x); x['brand_note']=''; x['faq']=faq(x)
    b=BRAND_FIX.get(b,b); en=BREN.get(b,'') ; x['brand_en']=en
    info=[[k,v] for k,v in x['info']]; d={k.strip():i for i,(k,v) in enumerate(info)}
    if 'العلامة التجارية' in d: info[d['العلامة التجارية']][1]=en or b
    for i,(k,v) in enumerate(info):
        if k.strip() in ('النوع','الحجم'): info[i][1]=dlat(v) or v
    x['info']=info
    add_tips(x)
    return x
SHORT=[]
if __name__=='__main__':
    sel=sys.argv[1:]; tot=0; nof=0; bad=0
    import collections
    cc=collections.Counter()
    for f in glob.glob('product_audit/batches_v2/*.out.json'):
        for x in json.load(open(f)): cc[first(x.get('caution',''))]+=1; cc[first((x.get('whom') or [''])[0])]+=1
    CNT.update(cc)
    for f in sorted(glob.glob('product_audit/batches_v2/*.out.json')):
        if sel and not any(f.split('/')[-1].startswith(b) for b in sel): continue
        d=json.load(open(f))
        for x in d:
            fix(x); tot+=1; nof+=not x['features']
            x['d']=R.render(x)
            L=len(re.sub('<[^>]+>','',x['d']))
            SHORT.append((x['n'],L)) if L<1800 else None
            pr=R.check(x) if hasattr(R,'check') else []
            bad+=bool(pr); x['_pr']=pr
        for x in d: x.pop('_pr',None)
        json.dump(d,open(f,'w'),ensure_ascii=False,indent=0)
    import csv
    with open('product_audit/data/short_descriptions.csv','w',newline='',encoding='utf-8-sig') as o:
        w=csv.writer(o); w.writerow(['n','chars']); w.writerows(sorted(SHORT))
    with open('product_audit/data/numeric_claims_review.csv','w',newline='',encoding='utf-8-sig') as o:
        w=csv.writer(o); w.writerow(['n','field','text']); w.writerows(CLAIMLOG)
    print('short(<1800):',len(SHORT),'claims in usage/caution:',len(CLAIMLOG))
    print('items',tot,'| without features section',nof,'| with check problems',bad)
