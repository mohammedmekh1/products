"""Clean customer-facing text of an Instinct package: drop source-voice phrases/sentences and internal notes.
usage: python3 cleanup_pkg200.py in.json out.json"""
import json,re,sys
TRAIL=re.compile(r'[\s،]*(?:كما\s+(?:تذكر|تصف|تصفها|تذكره|تصفه|تؤكد|تنشر|يذكر|يصف|يصفها|يذكره)(?:ه|ها)?|بحسب|حسب)\s*(?:(?:صفحة|موقع)\s+)?(?:(?:العلامة(?:\s+التجارية)?|المصدر|المصادر|المرجع|الإصدار|بيانات\s+المنتج|وصف\s+(?:المجموعة|الصانع|العلامة|البائع)|المورد|الشركة|مواصفات(?:\s+(?:العلامة|المنتج(?:\s+المنشورة)?))?|المواصفات(?:\s+المنشورة)?|البائع|المطابقة|المنتج|dm|Amazon|تسمية(?:\s+المورد)?|تخصيص\s+النسخة|وصف|بيانات)\b(?:\s+(?:الرسمية|البريطانية|الرسمي|المنشورة))?|\w+\s+(?:Amazon|dm)\b)')
LEAD=re.compile(r'^\s*و?(?:تذكر|تصف|تؤكد|تنشر|توثق)\s+(?:المواصفات|مواصفات)?\s*(?:العلامة|المنتج|الشركة)?\s*(?:المنشورة\s+)?(?:بأن(?:ه|ها)?\s+|أن(?:ه|ها)?\s+)?')
BADSENT=re.compile(r'البائع|Amazon|متجر آخر|المتجر السعودي|استُبعد|مسار رابط|المصدرين|المرجع|مرجع|صفحة|موقع|dm\b|تُعتمد|ملاحظة:|المصدر|المصادر|الرمز|الجرد|تسمية المورد|بيانات المنتج|كما تذكر|كما تؤكد')
SIZE=re.compile(r'\d+(?:\.\d+)?\s*(?:مل|جم|جرام|غ|أونصة|أونصات)')
def clean_sentence(s):
    t=s.strip()
    if not t:return ''
    m=LEAD.match(t)
    if m and len(t)>m.end()+8:
        t=re.sub(r'\s+بأن(?:ه|ها)\s+',' ',t[m.end():]).strip()
        t=re.sub(r'^،\s*','',t)
    if 'البائع' in t and SIZE.search(t) and len(t)<80: return re.sub(TRAIL,'',re.sub(r'\s*(?:حسب|بحسب)\s+(?:صفحة|وصف)\s+البائع','',t))
    t2=re.sub(TRAIL,'',t).strip()
    if BADSENT.search(t2):return ''
    return t2
def clean_plain(txt):
    parts=re.split(r'(?<=[.!؟])\s+',txt.strip());out=[]
    for p in parts:
        c=clean_sentence(p)
        if c:out.append(c if c[-1] in '.!؟' else c+'.')
    return ' '.join(out)
def clean_html(h):
    blocks=re.findall(r'<p>.*?</p>|<ul>.*?</ul>',h,flags=re.S);res=[]
    for b in blocks:
        if b.startswith('<ul>'):
            lis=[clean_sentence(re.sub(r'<[^>]+>','',l)) for l in re.findall(r'<li>(.*?)</li>',b,flags=re.S)]
            lis=[l.rstrip('.') for l in lis if l]
            res.append('<ul>'+''.join('<li>%s</li>'%l for l in lis)+'</ul>' if lis else '')
        elif b.startswith('<p><strong>'):
            res.append(b)
        else:
            txt=clean_plain(re.sub(r'<[^>]+>','',b));res.append('<p>%s</p>'%txt if txt else '')
    # drop headings with no content after them
    out=[]
    for i,b in enumerate(res):
        if not b:continue
        if b.startswith('<p><strong>'):
            nxt=next((x for x in res[i+1:] if x),'')
            if not nxt or nxt.startswith('<p><strong>'):continue
        out.append(b)
    return ''.join(out)
if __name__=='__main__':
    d=json.load(open(sys.argv[1],encoding='utf-8'))
    raw_first={x['n']:x['description_html'] for x in d if x.get('upload_ready')}
    for x in d:
        if not x.get('upload_ready'):continue
        x['description_html']=clean_html(x['description_html'])
        for k in('merchant_description','meta_description','short_desc'):
            x[k]=clean_plain(x[k]) if k=='merchant_description' else (re.sub(TRAIL,'',x[k]).strip().rstrip('،')+('' if x[k].strip().endswith('.') else '.') if x[k] else x[k])
        h=x['description_html']
        if LEAD.match(re.sub(r'<[^>]+>','',re.match(r'<p>(.*?)</p>',raw_first[x['n']]).group(1)) if raw_first.get(x['n']) else ''):
            h=re.sub(r'^<p>(.*?)</p>',lambda m:'<p>%s: %s</p>'%(x['name_ar'],m.group(1)),h,count=1)
        first=re.match(r'<p>(?!<strong>)(.*?)</p>',h)
        if not first or len(first.group(1))<40:
            m=re.split(r'(?<=[.!؟])\s+',x['merchant_description'])[0] if x['merchant_description'] else ''
            intro=m if len(m)>=40 else x['name_ar']+'.'
            h='<p>%s</p>'%intro+(h if not first else h[first.end():])
        x['description_html']=h.replace('المورد','').replace('&amp;','&')
        x['merchant_description']=x['merchant_description'].replace('مضاد تعرق المورد.','').strip()
        x['images']=[i for i in x.get('images',[]) if x['n'] not in (119,189)]
        if x['n'] in (119,189) and 'no_image' not in x['flags']:x['flags']=list(x['flags'])+['no_image']
    FX={54:dict(drop_section='لمن يناسب',drop_li='للشعر الجاف أو التالف أو المعالج كيميائيًا',meta='كريم شعر بالمرز بتركيبة زيت البرغموت ومزيج فيتامينات، بلسم مغذٍّ للشعر وفروة الرأس في عبوة 150 جم.'),
        100:dict(intro='مضاد تعرق صلب من آرم آند هامر ضمن مجموعة ألترا ماكس بإصدار غير معطر، بلا عطور مضافة، في عبوة 73 جم (2.6 أونصة).')}
    for x in d:
        f=FX.get(x['n'])
        if not f:continue
        h=x['description_html']
        if 'drop_section' in f:h=re.sub(r'<p><strong>%s</strong></p><ul>.*?</ul>'%f['drop_section'],'',h,flags=re.S)
        if 'drop_li' in f:h=re.sub(r'<li>[^<]*%s[^<]*</li>'%re.escape(f['drop_li']),'',h)
        if 'intro' in f:h=re.sub(r'^<p>.*?</p>','<p>%s</p>'%f['intro'],h,count=1,flags=re.S)
        if 'meta' in f:x['meta_description']=f['meta']
        x['description_html']=h
        if x['n']==100:x['merchant_description']=x['merchant_description'].replace('الطبيعية ','').replace('الطبيعية','')
    META={28:'خافي عيوب فيت مي من مايبيلين بدرجة 40 Caramel (كراميل) في عبوة 6.8 مل، بتغطية كاملة.',
     42:'كريم أساس لاستينج بيرفورمانس من ماكس فاكتور بدرجة 102 Pastelle (باستيل) في عبوة 35 مل.',
     44:'كريم أساس لاستينج بيرفورمانس من ماكس فاكتور بدرجة 100 Fair (فير) في عبوة 35 مل.',
     152:'كريم غني بزبدة الكاكاو من كوين هيلين في برطمان 425 جم، لاستخدامه على الوجه والجسم.',
     153:'بخاخ بانتين من خط Gold Series يُرش على الشعر قبل أدوات التصفيف الحرارية، في عبوة 190 مل (6.4 أونصة سائلة).',
     169:'مرطب شفاه فازلين ليب ثيرابي بإصدار زبدة الكاكاو (كوكوا بتر) في عبوة ميني 7 جم، بلسم هلامي.',
     174:'بخاخ أوسي توتال ميراكل بالمشمش للحماية من حرارة التصفيف في عبوة 252 مل، بزيت نواة المشمش وزيت المكاديميا.',
     160:'برايمر سوفت مات من نارس في عبوة 30 مل، بقوام جل مائي خفيف يتحول إلى لمسة مخملية مطفية مع تقنية للتحكم باللمعان.',
     176:'جل حواجب شفاف من بنفِت براو سيتر في عبوة 7 مل، بتركيبة مرنة سريعة الجفاف بلا قشور وعصا مزدوجة الجانبين.',
     175:'بخاخ أوسي ميراكل ريبيرر بالألوفيرا للحماية من حرارة التصفيف في عبوة 251 مل بصيغة غير مضغوطة.'}
    for x in d:
        if x['n'] in META:x['meta_description']=META[x['n']]
        if x['n']==55:x['merchant_description']=x['merchant_description'].replace(', وتنشر صفحة البائع قائمة مكوناته','').replace('، وتنشر صفحة البائع قائمة مكوناته','')
        if x['n']==100:x['description_html']=x['description_html'].replace('الطبيعية','')
        for k in('description_html','merchant_description','meta_description'):
            if x.get(k):x[k]=x[k].replace('ويُترك ليثبت','ويُترك ليجف').replace('يُترك لحظة ليثبت','يُترك لحظة ليجف').replace('ليثبت','ليجف')
    MID=re.compile(r'،\s*و?(?:تذكر|تصف)\s+(?:مواصفات|المواصفات)?\s*(?:العلامة|المنتج|العبوة)?\s*(?:المنشورة\s+)?(?:بأن(?:ه|ها)?\s+|أن(?:ه|ها)?\s+)?')
    START=re.compile(r'(^|[.!؟]\s+)(?:تذكر|تصف)\s+(?:مواصفات|المواصفات)?\s*(?:العلامة|المنتج|العبوة)?\s*(?:بأن(?:ه|ها)?\s+|أن(?:ه|ها)?\s+)?')
    for x in d:
        if not x.get('upload_ready'):continue
        for k in('description_html','merchant_description','meta_description','short_desc'):
            t=x.get(k) or ''
            t=MID.sub('، ',t);t=START.sub(lambda m:m.group(1),t)
            t=t.replace('، وأن ','، و').replace(': وأن ',': ').replace('. وأن ','. ').replace('.، ','. ')
            t=re.sub(r'\s+بأنه\s+',' ',t) if False else t
            x[k]=t
    json.dump(d,open(sys.argv[2],'w',encoding='utf-8'),ensure_ascii=False,indent=1)
