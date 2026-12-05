"""Owner rules 5 Dec (audit phase): name consistency (title/info/intro/merchant), features filter, drop brand_note, new FAQ bank, re-render.
usage: python3 product_audit/tools/fix_content.py [A001 A002 ...]   (default: all). Run after retitle.py+fix_titles.py+apply_titles.py"""
import json,glob,re,sys
sys.path.insert(0,'product_audit/tools')
import render_desc as R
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
def fix(x):
    n=x['name']; b=(x.get('brand') or '').strip()
    m=SZ.search(n); size=m.group(1).strip() if m else ''
    info=[[k,v] for k,v in x['info']]
    d={k.strip():i for i,(k,v) in enumerate(info)}
    nm=info[d['الأسم']] if 'الأسم' in d else None
    old=str(info[d['الأسم']][1]) if 'الأسم' in d else ''
    if 'الأسم' in d: info[d['الأسم']][1]=n
    else: info.insert(0,['الأسم',n])
    d={k.strip():i for i,(k,v) in enumerate(info)}
    if b and 'العلامة التجارية' in d: info[d['العلامة التجارية']][1]=b
    if size and 'الحجم' in d: info[d['الحجم']][1]=size
    x['info']=info
    intro=re.sub(r'\s+',' ',x['intro']).strip()
    if old and intro.startswith(old+'. '): intro=intro[len(old)+2:]
    if not intro.startswith(n): intro=n+'. '+intro
    x['intro']=intro
    mer=re.sub(r'\s+',' ',x['merchant']).strip()
    if old and mer.startswith(old+'. '): mer=mer[len(old)+2:]
    if not mer.startswith(n): mer=n+'. '+mer
    x['merchant']=mer[:1000]
    x['features']=feats(x); x['brand_note']=''; x['faq']=faq(x)
    return x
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
            pr=R.check(x) if hasattr(R,'check') else []
            bad+=bool(pr); x['_pr']=pr
        for x in d: x.pop('_pr',None)
        json.dump(d,open(f,'w'),ensure_ascii=False,indent=0)
    print('items',tot,'| without features section',nof,'| with check problems',bad)
