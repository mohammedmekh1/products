"""Rebuild product titles in the owner's format: <نوع المنتج + الصفة> من <الماركة بالعربي> - <الحجم أو الدرجة>
e.g. سيروم ريتينول للعناية المركزة من سوم باي مي - 30مل
Deterministic reformat of existing Arabic titles (no new facts). Flags uncertain ones for review."""
import json,glob,re,csv,sys
from difflib import SequenceMatcher
UNITS=r'(?:مل|ملل|جم|جرام|غرام|غ|لتر|كجم|كيلو|قطعة|قطع|لصقة|لصقات|حبة|حبات|وسادة|وسادات|كيس|أكياس|ورقة|مناديل|منديل|أونصة|oz|ml|g)'
SIZE=re.compile(r'(?:^|\s)((?:\d+(?:[.,]\d+)?\s*'+UNITS+r'(?:\s*(?:\+|و|x|×)\s*\d+(?:[.,]\d+)?\s*'+UNITS+r')?|\d+\s*(?:\+|×|x)\s*\d+\s*(?:قطعة|قطع|حبة)?)(?:\s*\([^)]*\))?)\s*$')
TYPES=['شامبو','بلسم','سيروم','كريم','لوشن','غسول','ماسكارا','أحمر شفاه','روج','كونسيلر','كريم أساس','أساس','بودرة','هايلايتر','برايمر','بخاخ','زيت','زبدة','مرطب','مقشر','ماسك','واقي','معجون','مزيل عرق','مزيل','صابون','جل','عطر','معطر','فرشاة','فرشة','قلم','ظلال','باليت','أيلاينر','آيلاينر','كحل','طلاء','مناديل','لصقات','تونر','تونيك','منظف','ميسيلار','مكثف','قناع','شريط','أمبولات','أمبول','حمام','معقم','مطهر','كولونيا','ديودرنت','رول','ستيك','أحمر خدود','بلاشر','صبغة','أكسجين','ماكينة','شفرات','غلوس','تينت','ليب','عدسات']
def strip_al(w): return w[2:] if w.startswith('ال') and len(w)>3 else w
BRAND_FIX={'الذراع & هامر':'آرم آند هامر','الفم بي':'أورال بي','الصيف إيف':'سمرز إيف','أزرق ماجيك':'بلو ماجيك','أحمر فوكس':'ريد فوكس','هيرب & زيت':'عشبة وزيت','هيرب و زيت':'عشبة وزيت','جونسون بيبي':'جونسون'}
def retitle(x):
    name=re.sub(r'\s+',' ',x['name']).strip(); brand=(x.get('brand') or '').strip(); flags=[]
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
    if brand: new=f'{rest} من {brand}'
    else: new=rest; flags.append('no-brand')
    if size: new+=f' - {size}'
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
