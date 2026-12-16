"""Post-pass after retitle.py: repairs titles the checker flags (brand mid-phrase, duplicated type word, dash, trailing preposition).
Edits data/titles_v2.csv 'new' column. Run: retitle.py -> fix_titles.py -> apply_titles.py"""
import csv,json,glob,re,sys
sys.path.insert(0,'product_audit/tools')
import title_check as tc
from retitle import BRAND_FIX
norm=tc.norm
brand={}; isize={}
for f in glob.glob('product_audit/batches_v2/*.out.json'):
    for x in json.load(open(f)):
        brand[int(x['n'])]=BRAND_FIX.get((x.get('brand') or '').strip(),(x.get('brand') or '').strip())
        for k,v in x.get('info',[]):
            if k.strip()=='الحجم' and re.match(r'\d',str(v).strip()): isize[int(x['n'])]=str(v).strip()
PHRASES=[('ماء','ميسيلار'),('معجون','أسنان'),('مزيل','عرق'),('كريم','أساس'),('أحمر','شفاه'),('أحمر','خدود'),('فرشاة','أسنان'),('غسول','فم'),('خيط','أسنان'),('زيت','شعر'),('ظلال','عيون'),('واقي','شمس'),('كريم','أساس')]
MANUAL={418:'زبدة ألموند جاي لتصفيف الشعر من كاميل روز – 240 مل',859:'كريم يوريا ريبير بلس لليدين 5% من يوسيرين – 75 مل',910:'كريم يوريا ريبير وجه 5% من يوسيرين – 50 مل',106:'وسادات تنظيف الوجه ماكسيمم قوة بحمض الساليسيليك 2% من ستريديكس – 55 قطعة',190:'جل اللسان بنكهة النعناع المنعش من تونج – 85 غ',344:'سيروم حمض الهيالورونيك 2% + فيتامين ب5 للترطيب من ذا أورديناري – 30 مل',242:'واقي شمس بي بي سبورتس بعامل حماية 50+ درجة متوسط داكن 03 من شيسيدو – 30 مل',1028:'زيت أملا للشعر من دابر – 200 مل',1029:'زيت أملا للشعر من دابر – 300 مل',545:'زيت عطري للشعر كرونولوجيست لويل دي بارفان من كيراستاس – 75 مل',96:'مزيل عرق إسنشيالز فريش من آرم آند هامر – 71 جم',1583:'واقي شمس ماكس كريم جل عامل حماية 50 من ديسار – 50 جم',520:'واقي شمس أنثيليوس يو في ميون 400 فلويد عامل حماية 50+ من لاروش بوزيه – 50 مل'}
SIZE=re.compile(r'\s[–-]\s(\d.*)$')
def fix(n,t):
    b=brand.get(n,'')
    m=SIZE.search(t); size=''; main=t
    if m: size=m.group(1).strip(); main=t[:m.start()].strip()
    # dash inside main followed by a size-like tail (e.g. "... 16 - 0.4 أونصة سائلة من X")
    mm=re.search(r'\s[–-]\s(\d[\d.,]*\s*[^\d\s]+(?:\s+\S+)?)(?=\s+من\s|$)',main)
    if mm and not size: size=mm.group(1); main=(main[:mm.start()]+main[mm.end():]).strip()
    if size and ' من ' in size:
        size,rest=size.split(' من ',1); main=main+' من '+rest
    main=main.replace('—',' ').replace(' - ',' ')
    toks=main.split()
    if toks and toks[0]=='أحمر' and len(toks)>2 and toks[1] not in ('شفاه','خدود') and 'شفاه' in toks[2:]:
        toks.remove('شفاه'); toks.insert(1,'شفاه')
    if not size and isize.get(n) and len(isize[n])<25: size=isize[n]
    toks=[t for t in toks if t!='&']
    # fixed phrases must never be split: move the 2nd word right after the 1st
    for w1,w2 in PHRASES:
        if toks and toks[0]==w1 and len(toks)>2 and toks[1]!=w2 and not toks[1].startswith('و') and w2 in toks[2:7]:
            toks.remove(w2); toks.insert(1,w2)
    if len(toks)>3 and toks[0]=='مزيل' and toks[1]=='كريم' and toks[2]=='عرق': toks[1],toks[2]='عرق','كريم'
    # drop a later duplicate of the leading type word
    if toks and toks.count(toks[0])>1 and len(toks[0])>2:
        i=toks.index(toks[0],1); toks.pop(i)
    # brand: locate (normalised); move to the end as "من <brand>" unless it already is, or it sits directly after a short simple type
    nb=norm(b); txt=norm(' '.join(toks))
    if b and nb in txt:
        words=' '.join(toks); k=txt.find(nb)
        before=txt[:k].split(); after=txt[k+len(nb):].split()
        if not (before and before[-1]=='من' and not after):
            keep=(len(before)==1 or ' '.join(before) in {norm(z) for z in tc.FRONT2}) and len(after)<=2
            if not keep:
                # cut the brand words out of the original string by token alignment
                bt=len(b.split()); tl=len(before)
                toks=toks[:tl]+toks[tl+bt:]
                if toks and toks[-1]=='من': toks.pop()
                toks+=['من',b]
    DANG={'حجم','بحجم','سعة','بسعة','عبوة','بعبوة'}
    for i in range(len(toks)-1,-1,-1):
        if toks[i] in DANG and (i==len(toks)-1 or toks[i+1]=='من'): toks.pop(i)
    while toks and toks[-1] in tc.PREP: toks.pop()
    main=' '.join(toks)
    main=re.sub(r'\bمن\s+من\b','من',main)
    for _ in range(3): main=re.sub(r'(\sمن\s+(.+?))(?:\s+من\s+\2)+(?=\s|$)',r'\1',main)
    return main+(' – '+size if size else '')
p='product_audit/data/titles_v2.csv'
rows=list(csv.DictReader(open(p,encoding='utf-8-sig'))); fl=list(rows[0].keys()); ch=0
for r in rows:
    if r['n'] in ('953','954','955','956','1391'): continue
    n=int(r['n']); new=MANUAL.get(n) or fix(n,r['new'])
    if new!=r['new']: r['new']=new; ch+=1
w=csv.DictWriter(open(p,'w',newline='',encoding='utf-8-sig'),fieldnames=fl); w.writeheader(); w.writerows(rows)
print('fixed',ch)
