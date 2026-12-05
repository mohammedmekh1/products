"""Content rebuild from pristine fields (data/content_orig/orig_fields.json) + current names/brands. Idempotent.
Rules (owner, 5 Dec): name first once; no Latin (except SPF/UV/PA/pH, codes, info brand); no source/store mentions; type-specific FAQ and tips;
no claims like '16 hours' (instructions kept); broken sentences repaired by clause removal or dropped; 1800-3000 chars (1500-1800 logged).
usage: python3 product_audit/tools/fix_content.py   (run after retitle/fix_titles/apply_titles)"""
import json,glob,re,sys,csv,collections
sys.path.insert(0,'product_audit/tools')
import render_desc as R
from retitle import BRAND_FIX
from tips_bank import T as TIPS, SHADE
BREN=json.load(open('product_audit/data/brands_en.json'))
ORIG=json.load(open('product_audit/data/content_orig/orig_fields.json'))
SZ=re.compile(r'\s[–-]\s(\d.*)$')
PRE='على|في|من|إلى|عن|مع|ب|ل|بين|حتى|و|أو|التي|الذي|لـ|ذات|ذو|هذا|هذه|ال|عند|خلال|ضد|حول'
BRK=re.compile(r'(?:^|\s)(?:'+PRE+r')\s*[.،,؟!]|\b(?:على|في|من|إلى|عن|مع)\s+(?:دون|على|في|من|إلى|عن|مع)\b|\b(\S{3,})\s+\1\b')
SRC=re.compile(r'أمازون|المتاجر|متاجر|متجر|الموزع|بحسب ما|حسب ما|وفق ما|المصدر|الموقع الرسمي|موقع الشركة|التجزئة|الصفحة الرسمية')
NUMCL=re.compile(r'\d+\s*(?:ساعة|ساعات|يوماً|يوما|أيام|أسبوع|أسابيع)|(?:ساعة|ساعات)\s*\d+|طوال اليوم|ليوم كامل')
INSTR=re.compile(r'اختبار|حساسية|قبل|بعد|انتظر|اترك|يُترك|يترك|كل |مرة|بين|تجربة')
LATW=re.compile(r"(?<![\w\u0621-\u064A])[A-Za-zÀ-ÿ][A-Za-zÀ-ÿ'’&.\-]*(?:\s+[A-Za-zÀ-ÿ][A-Za-zÀ-ÿ'’&.\-]*)*(?![\w\u0621-\u064A])")
ACR={'AHA':'إيه إتش إيه','BHA':'بي إتش إيه','BB':'بي بي','CC':'سي سي','PDRN':'بي دي آر إن','NAD':'إن إيه دي','AA':'إيه إيه'}
STATS=collections.Counter(); HOURS=[]
def al(w): return w[2:] if w.startswith('ال') and len(w)>3 else w
def first(s,mx=200):
    s=re.sub(r'\s+',' ',str(s)).strip(); m=re.match(r'(.+?[.!؟])(\s|$)',s)
    t=m.group(1) if m and len(m.group(1))>=25 else s
    return t[:mx].rstrip()
def brand_sub(t,x):
    ar=(x.get('brand') or '').strip(); ar=BRAND_FIX.get(ar,ar); en=BREN.get(ar,'')
    oi=dict((k.strip(),v) for k,v in ORIG[str(x['n'])]['info']).get('العلامة التجارية','')
    for e in {en,re.sub(r'[\u0621-\u064A()]+',' ',str(oi)).strip()}:
        if e and ar:
            pat=r'\s*'.join(re.escape(w) for w in e.split())
            t=re.sub(r'(?<![A-Za-z])'+pat+r'(?![A-Za-z])',ar,t,flags=re.I)
    return t
def dlat(t,x=None):
    t=str(t)
    if x is not None: t=brand_sub(t,x)
    for k,v in ACR.items(): t=re.sub(r'(?<![A-Za-z])'+k+r'(?![A-Za-z])',v,t)
    def rep(m):
        r=m.group(0)
        if re.search(r'\d',r): return r
        ws=r.split()
        if all(len(w)==1 or w.upper() in('SPF','UV','UVA','UVB','PA','PH') for w in ws): return r
        return ' '
    t=LATW.sub(rep,t)
    t=re.sub(r'\(\s*\)|\[\s*\]','',t); t=re.sub(r'\s+([،.؟!:])',r'\1',t); t=re.sub(r'\(\s+','(',t); t=re.sub(r'\s+\)',')',t)
    t=re.sub(r'[،,]\s*[،,]','،',t); t=re.sub(r'\.{2,}','.',t); t=re.sub(r'\s+',' ',t).strip(); t=re.sub(r'^[،\-–:\s]+','',t)
    return t
def sents(t): return [z for z in re.split(r'(?<=[.!؟])\s+',str(t).strip()) if z.strip()]
def fixsent(z):
    zz=z if z.rstrip()[-1:] in '.!؟' else z+'.'
    if not BRK.search(zz): return z,'ok'
    cl=[c.strip() for c in re.split(r'،',zz.rstrip('.!؟'))]
    good=[c for c in cl if c and not BRK.search(c+'.') and len(c.split())>=3]
    if good and len(' '.join(good))>=25 and len(good)<len(cl): return '، '.join(good)+'.','repaired'
    return '','dropped'
def clean_text(t,x,instr_ok=False):
    t=dlat(t,x); out=[]
    for z in sents(t):
        if SRC.search(z): continue
        if NUMCL.search(z) and not (instr_ok or INSTR.search(z)): STATS['claim_removed']+=1; continue
        z2,st=fixsent(z); STATS[st]+=1
        if z2: out.append(z2)
    return ' '.join(out).strip()
CLS=[('sun',r'واقي شمس|عامل حماية'),('toothpaste',r'معجون'),('brush',r'فرشاة أسنان|فرش أسنان|فرشاة'),('mouthwash',r'غسول فم|مضمضة'),('floss',r'خيط'),
('lips',r'شفاه|روج|ملمع'),('eyes',r'ماسكارا|آيلاينر|ظلال|حواجب|رموش|كحل'),('face',r'كونسيلر|أساس|بودرة|هايلايتر|أحمر خدود|برايمر|باليت|فاونديشن|مكياج'),
('deo',r'عرق|رول أون|تعرق'),('shampoo',r'شامبو'),('conditioner',r'بلسم|ماسك للشعر|ماسك شعر'),('hairdye',r'صبغة'),('hair',r'شعر|فروة'),
('perf',r'كولونيا|عطر|معطر'),('bodywash',r'غسول جسم|شاور|استحمام|صابون|حمام'),('bodycare',r'جسم|مقشر|يدين|قدمين|كعب|الأيدي'),
('facewash',r'غسول|ميسيلار|منظف|مزيل مكياج'),('serum',r'سيروم|أمبول|محلول|تونر|إسنس'),('facecare',r'كريم|لوشن|مرطب|بشرة|وجه'),('baby',r'أطفال|بيبي')]
def cls(x):
    for k,p in CLS:
        if re.search(p,x['name']): return k
    return 'other'
def faq(x):
    info=dict((k.strip(),v) for k,v in x['info']); nm=x['name']; main=nm.split(' – ')[0]
    size=str(info.get('الحجم','')).strip(); typ=str(info.get('النوع','')).strip(); br=x.get('brand','')
    usage=re.sub(r'\s+','',x.get('usage','')); out=[]
    def add(q,a):
        a=a.strip()
        if not a or len(a)<8: return
        k=re.sub(r'\s+','',a)
        if k in usage or (len(k)>25 and usage.startswith(k[:25])): return
        out.append([q,a])
    m=re.search(r'درجة\s+(.+?)(?:\s+من\s+|$)',main)
    if m and len(m.group(1))<40: add('ما الدرجة المتوفرة؟',f'الدرجة {m.group(1).strip()}.')
    m=re.search(r'عامل حماية\s*(\+?\d+\+?)',main)
    if m: add('ما عامل الحماية؟',f'عامل الحماية {m.group(1)}.')
    m=re.search(r'(بنكهة|برائحة|بعطر)\s+(\S+(?:\s\S+)?)',main)
    if m:
        _w=m.group(2).split()
        while len(_w)>1 and _w[-1] in ('من','مع','في','و','على','ل','ب'): _w.pop()
        m=re.match(r'(.+?) (.+)$',m.group(1)+' '+' '.join(_w))
        add('ما النكهة؟' if m.group(1)=='بنكهة' else 'ما الرائحة؟',f'{m.group(1)} {m.group(2)}.'.replace('بنكهة','النكهة:').replace('برائحة','الرائحة:').replace('بعطر','العطر:'))
    m=re.search(r'(?:للبشرة|للشعر|لفروة)(?:\s+(?!من\b)\S+){1,2}',main)
    if m: add('لأي نوع يناسب؟',f'مخصص {m.group(0)}.')
    m=re.search(r'(\d+)\s*(قطعة|ظرف|كيس|ورقة|حبة|منديل)',size or main)
    if m: add('كم عدد القطع في العبوة؟',f'تحتوي العبوة على {m.group(1)} {m.group(2)}.')
    if size: add('كم حجم العبوة؟',f'حجم العبوة {size}.')
    wh=(x.get('whom') or [''])[0]
    if wh: add('لمن يناسب هذا المنتج؟',wh)
    if x.get('features'): add('ما أبرز ما يقدمه هذا المنتج؟',x['features'][0])
    if typ and br: add('ما نوع هذا المنتج؟',f'هو {typ} من {br}.')
    ab=first((x.get('about') or [''])[0],220) if x.get('about') else ''
    if ab: add('ما الذي يميّز هذا المنتج؟',ab)
    return out[:4]
def tips(x):
    c=cls(x); pool=list(TIPS.get(c,[]))
    if not pool: return []
    off=int(x['n'])%len(pool); pool=pool[off:]+pool[:off]
    res=[SHADE] if c in('lips','eyes','face') and re.search(r'درجة',x['name']) else []
    base=re.sub(r'\s+','',x.get('usage','')+x.get('caution',''))
    x['tips']=res
    for t in pool:
        if R_len(x)>=1900 or len(x['tips'])>=5: break
        if re.sub(r'\s+','',t)[:25] in base: continue
        x['tips'].append(t)
    return x['tips']
def R_len(x): return len(re.sub('<[^>]+>','',R.render(x)))
def intro(n,x,S):
    S=first(S,260) if S else ''
    nt={al(w) for w in n.split(' – ')[0].split()}
    ws=S.rstrip('.').split()
    while ws and (re.fullmatch(r'[\d.,+×x]+|مل|جم|جرام|غرام|غ|لتر|كجم|أونصة|سائلة',ws[0]) or al(ws[0]) in nt or ws[0] in('من','في','هو','هي','بحجم','بوزن','بسعة','بحجمه')): ws.pop(0)
    R_=' '.join(ws).strip('،: ')
    if len(R_)<15: return n+'.'
    sep=' ' if re.match(r'^(ب|ل|ي|ت|ي|م)',R_) else '، '
    return n+sep+R_.rstrip('.')+'.'
def fix(x):
    for k,v in ORIG[str(x['n'])].items():
        if k!='faq': x[k]=json.loads(json.dumps(v))
    n=x['name']; b=BRAND_FIX.get((x.get('brand') or '').strip(),(x.get('brand') or '').strip()); en=BREN.get(b,''); x['brand_en']=en
    m=SZ.search(n); size=m.group(1).strip() if m else ''
    info=[[k,v] for k,v in x['info']]; d={k.strip():i for i,(k,v) in enumerate(info)}
    if 'الأسم' in d: info[d['الأسم']][1]=n
    else: info.insert(0,['الأسم',n])
    d={k.strip():i for i,(k,v) in enumerate(info)}
    if size and 'الحجم' in d: info[d['الحجم']][1]=size
    if 'العلامة التجارية' in d: info[d['العلامة التجارية']][1]=en or b
    for i,(k,v) in enumerate(info):
        if k.strip() in('النوع','الحجم'): info[i][1]=dlat(v,x) or v
    x['info']=info
    for s_ in ('intro','merchant','about','features','whom','usage','caution'):
        v=x[s_]
        for z in (v if isinstance(v,list) else [v]):
            for q in sents(z):
                if NUMCL.search(q): HOURS.append((x['n'],n,s_,q,'مُبقى (تعليمات)' if INSTR.search(q) else 'محذوف (ادعاء)'))
    x['intro_src']=clean_text(x['intro'],x)
    x['about']=[clean_text(z,x) for z in x['about']]; x['about']=[z for z in x['about'] if z]
    x['features']=[clean_text(z,x) for z in x['features']]
    x['features']=[z for z in x['features'] if z and not re.search(r'^(حجم|الحجم|عبوة|بحجم|الدرجة|من خط|للوجه والجسم)|أطباء|كما ورد|بحسب اسم|\d+(?:[.,]\d+)?\s*(?:مل|جم|جرام|غرام|غ|لتر|قطعة|ظرف)',z) and len(z)>=18 and not R.BAD.search(z)]
    if len(x['features'])<3: x['features']=[]
    x['whom']=[clean_text(z,x) for z in x['whom']]; x['whom']=[z for z in x['whom'] if z] or ['لمن يبحث عن هذا النوع من المنتجات.']
    x['usage']=clean_text(x['usage'],x,True) or 'اتبع إرشادات الاستخدام المدونة على العبوة.'
    x['caution']=clean_text(x['caution'],x,True) or 'اقرأ ما على العبوة قبل الاستخدام وتوقف عند ظهور تهيج.'
    if not x['about']: x['about']=(x['whom']+x['features'])[:3]
    x['intro']=intro(n,x,x['intro_src']); x.pop('intro_src',None)
    mer=clean_text(x['merchant'],x)
    mer=(n+'. '+mer).strip()
    for z in x['about']+x['whom']+x['features']:
        if len(mer)>=520: break
        mer+=' '+z
    x['merchant']=mer[:1000].rsplit(' ',1)[0] if len(mer)>1000 else mer
    x['brand_note']=''; x['faq']=faq(x)
    if len(x['faq'])<3:
        extra=[('ما اسم الماركة؟',f'الماركة {b}.' if b else ''),('ما نوع هذا المنتج؟',f"هو {dict((k.strip(),v) for k,v in x['info']).get('النوع','')} من {b}.")]
        for q,a in extra:
            if len(x['faq'])<3 and a and a not in [y[1] for y in x['faq']]: x['faq'].append([q,a])
    x['tips']=[]; tips(x)
    return x
if __name__=='__main__':
    SHORT=[]; nof=0; tot=0
    for f in sorted(glob.glob('product_audit/batches_v2/*.out.json')):
        d=json.load(open(f))
        for x in d:
            fix(x); x['d']=R.render(x); tot+=1; nof+=not x['features']
            L=R_len(x)
            if L<1800: SHORT.append((x['n'],L))
        json.dump(d,open(f,'w'),ensure_ascii=False,indent=0)
    with open('product_audit/data/short_descriptions.csv','w',newline='',encoding='utf-8-sig') as o:
        w=csv.writer(o); w.writerow(['n','chars']); w.writerows(sorted(SHORT))
    with open('product_audit/data/hours_review.csv','w',newline='',encoding='utf-8-sig') as o:
        w=csv.writer(o); w.writerow(['n','name','field','sentence','action']); w.writerows(HOURS)
    print('items',tot,'| no features',nof,'| short<1800',len(SHORT),'| sentences',dict(STATS),'| hours rows',len(HOURS))
