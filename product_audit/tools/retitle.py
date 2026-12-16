"""Rebuild product titles in the owner's format: <نوع المنتج + الصفة> من <الماركة بالعربي> - <الحجم أو الدرجة>
e.g. سيروم ريتينول للعناية المركزة من سوم باي مي - 30مل
Deterministic reformat of existing Arabic titles (no new facts). Flags uncertain ones for review."""
import json,glob,re,csv,sys
from difflib import SequenceMatcher
UNITS=r'(?:مل|ملل|جم|جرام|غرام|غ|لتر|كجم|كيلو|قطعة|قطع|لصقة|لصقات|حبة|حبات|وسادة|وسادات|كيس|أكياس|ورقة|مناديل|منديل|أونصة|oz|ml|g)'
SIZE=re.compile(r'(?:^|\s)((?:\d+(?:[.,]\d+)?\s*'+UNITS+r'(?:\s*(?:\+|و|x|×)\s*\d+(?:[.,]\d+)?\s*'+UNITS+r')?|\d+\s*(?:\+|×|x)\s*\d+\s*(?:قطعة|قطع|حبة)?)(?:\s*\([^)]*\))?)\s*$')
TYPES=['شامبو','بلسم','سيروم','كريم','لوشن','غسول','ماسكارا','أحمر شفاه','روج','كونسيلر','كريم أساس','أساس','بودرة','هايلايتر','برايمر','بخاخ','زيت','زبدة','مرطب','مقشر','ماسك','واقي','معجون','مزيل عرق','مزيل','صابون','جل','عطر','معطر','فرشاة','فرشة','قلم','ظلال','باليت','أيلاينر','آيلاينر','كحل','طلاء','مناديل','لصقات','تونر','تونيك','منظف','ميسيلار','مكثف','قناع','شريط','أمبولات','أمبول','حمام','معقم','مطهر','كولونيا','ديودرنت','رول','ستيك','أحمر خدود','بلاشر','صبغة','أكسجين','ماكينة','شفرات','غلوس','تينت','ليب','عدسات']
MULTI=sorted(['كريم أساس','أحمر شفاه','أحمر خدود','مزيل عرق','معجون أسنان','فرشاة أسنان','فرش أسنان','غسول فم','خيط أسنان','ماء ميسيلار','ماء ورد','زيت شعر','زيت جسم','كريم جسم','لوشن جسم','كريم وجه','كريم اليدين','كريم أيدي','كريم القدمين','صابون سائل','مزيل مكياج','واقي شمس','ظلال عيون','قلم تحديد','قلم عيون','قلم حواجب','جل حواجب','بخاخ تثبيت','بخاخ شعر','ماكينة حلاقة','ماكينات حلاقة','رول أون','مقشر جسم','مقشر وجه','مقشر شفاه','قناع وجه','قناع شعر','لصقات العين','لصقات عين','كريم العين','سيروم وجه','سيروم شعر','مرطب شفاه','بلسم شفاه','مرطب جسم','مرطب وجه','غسول وجه','غسول جسم','غسول نسائي','منظف وجه','واقي الشمس','كريم واقي','معطر جسم','معطر شعر','بودرة تثبيت','بودرة وجه','مثبت مكياج','مثبت شعر','زبدة الجسم','حمام زيت','أقلام تحديد','فرشاة مكياج','فرش مكياج','طقم فرش','صبغة شعر','ورق تجفيف'],key=len,reverse=True)
TECH=[(r'\b24-HR\b','24 ساعة'),(r'\bSPF\s?(\d+\+?)',r'عامل حماية \1'),(r'\bPA\+{1,4}',''),(r'\bUV\s?(\d+\+?)?',lambda m:'يو في'+(' '+m.group(1) if m.group(1) else '')),(r'\bBB\b','بي بي'),(r'\bAHA\.BHA\.PHA','إيه إتش إيه وبي إتش إيه وبي إتش إيه'),(r'\bBHA\b','بي إتش إيه'),(r'\bAHA\b','إيه إتش إيه'),(r'\bPHA\b','بي إتش إيه'),(r'\bLHA\b','إل إتش إيه'),(r'\bPDRN\b','بي دي آر إن'),(r'\bNAD\+','ناد بلس'),(r'\bH2O\b','إتش تو أو'),(r'\bQ10\b','كيو 10'),(r'\b(24|72)H\b',lambda m:m.group(1)+' ساعة'),(r'\bEGCG\b','إي جي سي جي'),(r'\bTXA\b','تي إكس إيه'),(r'\bSOS\b','إس أو إس'),(r'\bVC\b','فيتامين سي'),(r'\bSA\b','إس إيه'),(r'\bDD\b','دي دي'),(r'\bHR\b','إتش آر'),(r'\bAC\b','إيه سي'),(r'\bB(\d{1,2})\+?(?![0-9A-Za-z])',lambda m:'فيتامين ب'+m.group(1)),(r'\b24-HR\b','24 ساعة')]
LET={'بي':'B','دبليو':'W','إن':'N','سي':'C','دي':'D','إي':'E','إف':'F','جي':'G'}
def arabize_tech(t):
    t=re.sub(r'(بعامل|عامل)\s+حماية\s+SPF\s?',r'\1 حماية ',t)
    t=t.replace('فوكس فلتر','فو فلتر')
    t=re.sub(r'(?<![\w\u0600-\u06FF])(\d+)(بي|دبليو|إن|سي|دي|إي|إف|جي)(?![\u0600-\u06FF])',lambda m:m.group(1)+LET[m.group(2)],t)
    t=re.sub(r'(?<![\w\u0600-\u06FF])ب(\d{3})(?!\d)',r'B\1',t)
    t=re.sub(r'درجة\s+(?:[\u0600-\u06FF]+\s+){1,3}(?=\d+[A-Za-z]?(?:\s|$))','',t)
    for pat,rep in TECH: t=re.sub(pat,rep,t)
    return re.sub(r'\s+',' ',t).strip()
COMPL=re.compile(r'(?:ال|لل|ل)?(?:شفاه|جسم|وجه|شعر|يدين|أيدي|يد|عين|عيون|أسنان|قدمين|قدم|بشرة|رموش|حواجب|حاجب|أظافر|فم|لسان|أطفال|بشره|الجسم|الوجه|الشعر|الشفاه|الأسنان|العين|العيون)')
COMPL_WORDS={'أساس','عرق','ميسيلار','مكياج','خدود','سائل','سائلة','مضغوطة','سائبة','رول','أون','ستيك','حفاض'}
def strip_al(w): return w[2:] if w.startswith('ال') and len(w)>3 else w
BRAND_FIX={'الذراع & هامر':'آرم آند هامر','الفم بي':'أورال بي','الصيف إيف':'سمرز إيف','أزرق ماجيك':'بلو ماجيك','أحمر فوكس':'ريد فوكس','هيرب & زيت':'عشبة وزيت','هيرب و زيت':'عشبة وزيت','جونسون بيبي':'جونسون'}
def retitle(x):
    name=re.sub(r'\s+',' ',x.get('name_old') or x['name']).strip(); brand=(x.get('brand') or '').strip(); flags=[]
    name=name.replace('الذراع & هامر','آرم آند هامر').replace('الفم بي','أورال بي').replace('الصيف إيف','سمرز إيف').replace('أزرق ماجيك','بلو ماجيك').replace('أحمر فوكس','ريد فوكس')
    if brand in BRAND_FIX: brand=BRAND_FIX[brand]; flags.append('brand-fixed')
    rest=name
    if brand:
        if rest.startswith(brand): rest=rest[len(brand):].strip()
        elif brand in rest: rest=(rest.replace(brand,' ',1)).strip(); flags.append('brand-mid')
        else:
            tk=rest.split(' '); bn=len(brand.split()); done=False
            for k in (bn,bn+1,bn-1):
                if k<1 or k>len(tk): continue
                cand=' '.join(tk[:k])
                if SequenceMatcher(None,cand,brand).ratio()>=0.8: rest=' '.join(tk[k:]).strip(); done=True; flags.append('brand-fuzzy'); break
            if not done and tk and SequenceMatcher(None,tk[0],brand.split(' ')[0]).ratio()>=0.7:
                rest=' '.join(tk[1:]).strip(); done=True; flags.append('brand-fuzzy1')
            if not done: flags.append('brand-not-in-title')
    rest=re.sub(r'^[-–—:،,\s]+','',rest)
    size=''
    m=SIZE.search(rest)
    if m:
        size=m.group(1).strip(); rest=rest[:m.start(1)].strip()
        size=re.sub(r'(\d)\s+('+UNITS+')',r'\1\2',size)
    rest=re.sub(r'\s*[-–—]\s*$','',rest).strip()
    # move the product-type noun (first word of 'النوع') to the front
    typ=''
    for k,v in x.get('info',[]):
        if k.strip()=='النوع': typ=str(v).split(' ')[0].strip(); break
    toks=rest.split(' ')
    if typ and toks:
        tn=strip_al(typ)
        if strip_al(toks[0])==tn: pass
        else:
            idx=[i for i,t in enumerate(toks) if strip_al(t)==tn]
            if idx and idx[0]>0:
                i=idx[0]; t=toks.pop(i); toks.insert(0,t); rest=' '.join(toks); flags.append('type-moved')
            elif not idx: flags.append('type-not-in-title')
    elif not typ: flags.append('no-type-info')
    rest=arabize_tech(rest)
    # owner format (5 Dec 2026): <نوع المنتج> <الماركة بالعربي> <باقي الاسم> – <الحجم>   e.g. كريم أساس هدى بيوتي فو فلتر لومينوس مات 210B – 35 مل
    toks=rest.split(' '); typ_phrase=''
    for t in MULTI:
        if rest.startswith(t+' ') or rest==t: typ_phrase=t; break
    if not typ_phrase:
        # 1) the product type stated in the info block (النوع): longest word-prefix of the title that matches it
        tv=''
        for k,v in x.get('info',[]):
            if k.strip()=='النوع': tv=str(v); break
        tw=[strip_al(w) for w in tv.split()]
        for k in (3,2,1):
            if len(tw)>=k and len(toks)>=k and [strip_al(w) for w in toks[:k]]==tw[:k]: typ_phrase=' '.join(toks[:k]); break
    if not typ_phrase and toks:
        typ_phrase=toks[0]; flags.append('type-guess')
    # extend with its complement so the brand never splits the type (لوشن للجسم، ملمع شفاه، مرطب الشفاه، كريم فرد الشعر ...)
    tp=typ_phrase.split(' ') if typ_phrase else []
    for _ in range(2):
        nxt=toks[len(tp)] if len(toks)>len(tp) else ''
        if tp and nxt and len(tp)<4 and (COMPL.fullmatch(nxt) or nxt in COMPL_WORDS) and strip_al(nxt) not in [strip_al(w) for w in tp]:
            tp.append(nxt)
        else: break
    # a body-part complement followed by its adjective (للبشرة الجافة، البشرة الخشنة، للشعر الدهني) stays together
    if tp and len(tp)<6 and re.fullmatch(r'(?:ال|لل|ل)?(?:بشرة|بشره|شعر|وجه|جسم)',tp[-1]) and len(toks)>len(tp) and toks[len(tp)].startswith('ال') and toks[len(tp)] not in ('الأصلي','الأصلية'):
        tp.append(toks[len(tp)])
    typ_phrase=' '.join(tp)
    tail=rest[len(typ_phrase):].strip()
    tail=re.sub(r'\bدرجة\s+(?=\S*\d)','',tail)
    # hybrid format (owner decision, 5 Dec): brand right after a SIMPLE type (كريم أساس هدى بيوتي ...), but "من <brand>" at the end
    # when the type is compound/has a complement (كريم للجسم ... من بالمرز) or the brand and the next word both start with ب
    simple=(typ_phrase in MULTI) or (len(typ_phrase.split())==1)
    clash=bool(brand) and brand.startswith('ب') and tail.startswith('ب')
    short=len(tail.split())<=2   # owner rule 5 Dec (2): brand goes right after the type only for a short name; otherwise 'من <brand>' at the end
    if brand and simple and short and not clash: new=' '.join(p for p in (typ_phrase,brand,tail) if p)
    elif brand: new=' '.join(p for p in (typ_phrase,tail,'من',brand) if p); flags.append('min-form')
    else: new=' '.join(p for p in (typ_phrase,tail) if p)
    if not brand: flags.append('no-brand')
    if size:
        size=re.sub(r'(\d)('+UNITS+')',r'\1 \2',size); new+=f' – {size}'
    new=re.sub(r'\s+',' ',new).strip()
    if len(new)>150: flags.append('long')
    if re.search('[A-Za-z]',new): flags.append('latin')
    return new,flags
if __name__=='__main__':
    out=[];files=sorted(glob.glob('product_audit/batches_v2/*.out.json'))
    for f in files:
        for x in json.load(open(f)):
            new,fl=retitle(x); out.append((x['n'],x['name'],new,';'.join(fl),f))
    with open('product_audit/data/titles_v2.csv','w',newline='',encoding='utf-8-sig') as o:
        w=csv.writer(o);w.writerow(['n','old','new','flags','file']);w.writerows(sorted(out))
    import collections
    c=collections.Counter(fl for _,_,_,s,_ in out for fl in s.split(';') if fl)
    print(len(out),'titles',dict(c))
    dup=collections.Counter(n for _,_,n,_,_ in out); print('duplicate new titles:',sum(1 for v in dup.values() if v>1))
