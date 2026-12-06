"""Full brands import (all 225 missing brands) -> deliverables_final/brands_import_new.xlsx, brands/logos/<slug>.jpg (800x800), brands/logo_weak.csv, brands/build_report.txt
Inputs (no Firecrawl): brands/todo.csv, content.json (143 with facts-based text), candidates/, candidates3/, hunt*/ (src urls), scratchpad orig downloads + picks (visual choice).
Run from repo root: python3 product_audit/tools/brand_build2.py <scratch_dir>   (scratch_dir holds orig/sizes.json, picks.json, review_cands.json, brand_inv.json, weak.json)"""
import csv,json,re,os,sys,glob,unicodedata,collections
import openpyxl
from PIL import Image,ImageChops,ImageDraw,ImageFont
S=sys.argv[1].rstrip('/')+'/'; R='product_audit/brands'; OUT='product_audit/deliverables_final/brands_import_new.xlsx'
RAW='https://raw.githubusercontent.com/mohammedmekh1/products/claude/adoring-darwin-2ctyd2/product_audit/brands/logos/'
slug=lambda s:re.sub(r'[^a-z0-9]+','-',s.lower()).strip('-')[:50]
key=lambda s:re.sub(r'[^a-z0-9؀-ۿ]','',unicodedata.normalize('NFKD',s or '').encode('ascii','ignore').decode().lower()) if re.search('[a-zA-Z]',s or '') else re.sub(r'\s','',s or '')
sizes={k:(u,v) for k,u,v in json.load(open(S+'orig/sizes.json'))}
picks=json.load(open(S+'picks.json')); byb=json.load(open(S+'review_cands.json')); W=json.load(open(S+'weak.json'))
weakset={e for e,_ in W['weak']}|set(W['nores'])
content={b['english']:b for b in json.load(open(R+'/content.json'))}
todo=[r for r in csv.DictReader(open(R+'/todo.csv',encoding='utf-8-sig'))]
# ---- brand list: 225 -> merge name-variants
ar_of={r['english']:r['arabic'] for r in todo}; cnt_of={r['english']:int(r['products']) for r in todo}
names=[]
for r in todo:
    e=r['english']
    if e=='Morcan Oil': e='Moroccanoil'; ar_of[e]='موروكان أويل'; cnt_of[e]=1
    names.append(e)
merge={'Jam':'JAM','Fair Lady':'Fairlady','Sebamed':'sebamed',"I'm Sorry For My Skin":"I'm Sorry for My Skin",'Princess Shamsi':'Princess Chamsy'}   # same brand, different spelling/case
names=[n for n in names if n not in merge]
for a,b in merge.items(): cnt_of[b]=cnt_of.get(b,0)+cnt_of.get(a,0)
names=list(dict.fromkeys(names))
# ---- picks (visual) with manual alias fixes
alias={'NYX Professional Makeup':'nyx-professional-mak','Lakmé':'lakm','Global Napi Pharmaceuticals':'Global Napi Pharmace','JAM':'jam','Fairlady':'Fair Lady'}
pk={}
for e,r in picks.items(): pk[e]=r
kn=lambda s:re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower())
rawpicks={}
for f in 'ABC':
    for r in csv.DictReader(open(S+'pick_%s.csv'%f,encoding='utf-8-sig')):
        o=rawpicks.get(kn(r['brand']))
        if not o or (o['kind']!='logo' and r['kind']=='logo'): rawpicks[kn(r['brand'])]=r
for en,al in alias.items(): pk[en]=rawpicks[kn(al)]
for en in list(ar_of)+list(merge.values()):
    if en not in pk and kn(en) in rawpicks: pk[en]=rawpicks[kn(en)]
def cands_for(en):
    if byb.get(en): return byb[en]
    for a,b in merge.items():
        if b==en and byb.get(a): return byb[a]
    return []
def orig_path(k): return S+'orig/'+k.replace('/','__')
def trimmed(im):
    bg=Image.new('RGBA',im.size,(255,255,255,255)); bg.alpha_composite(im); rgb=bg.convert('RGB')
    box=ImageChops.difference(rgb,Image.new('RGB',rgb.size,(255,255,255))).point(lambda p:255 if p>14 else 0).getbbox()
    return rgb.crop(box) if box else rgb
def render(src,dst,allow_up):
    im=trimmed(Image.open(src).convert('RGBA')); w,h=im.size
    sc=min(640/w,640/h); sc=sc if allow_up else min(sc,1.0)
    im=im.resize((max(1,round(w*sc)),max(1,round(h*sc))),Image.LANCZOS)
    cv=Image.new('RGB',(800,800),(255,255,255)); cv.paste(im,((800-im.width)//2,(800-im.height)//2))
    for q in (92,88,84,80,75):
        cv.save(dst,'JPEG',quality=q)
        if os.path.getsize(dst)<300*1024: break
    return (w,h)
def text_card(name,dst):
    f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',72)
    cv=Image.new('RGB',(800,800),(255,255,255)); d=ImageDraw.Draw(cv)
    try: bb=d.textbbox((0,0),name,font=f,layout_engine=ImageFont.Layout.RAQM)
    except Exception: bb=d.textbbox((0,0),name,font=f)
    d.text(((800-(bb[2]-bb[0]))//2-bb[0],(800-(bb[3]-bb[1]))//2-bb[1]),name,font=f,fill=(40,40,40)); cv.save(dst,'JPEG',quality=92)
# ---- products per brand (for catalog-based descriptions)
rows=[]
for f in sorted(glob.glob('product_audit/merchant/MERCHANT_A0*.csv')): rows+=list(csv.DictReader(open(f,encoding='utf-8-sig')))
titles=collections.defaultdict(list)
for r in rows: titles[kn(r['brand']) or r['brand']].append(r['title'])
def brand_titles(en):
    t=list(titles.get(kn(en),[]))
    for v in (en,)+tuple(a for a,b in merge.items() if b==en):
        t+=titles.get(kn(v),[])
    ar=ar_of.get(en,'')
    if not t and ar: t=[r['title'] for r in rows if re.search(r'من\s+'+re.escape(ar)+r'(\s|$|–)',r['title'])]
    return list(dict.fromkeys(t))
CATS=[('عنايه','الشعر',r'شامبو|بلسم|شعر|صبغ|تصفيف|فروة|كيراتين|مكيف'),('منتج','المكياج',r'أحمر شفاه|ماسكارا|كونسيلر|كريم أساس|باودر|ظلال|آيلاينر|مكياج|بلاشر|كحل|طلاء أظافر|برايمر|هايلايتر|قلم'),
 ('عنايه','الشفاه',r'شفاه'),('عنايه','الوجه',r'غسول|سيروم|تونر|قناع|ماسك|واقي شمس|للوجه|تقشير|مرطب|ليلي|نهاري|باتشز|كريم'),
 ('عنايه','الجسم والاستحمام',r'لوشن|الجسم|جسم|استحمام|صابون|ملح|يدين|قدم|دش|ليفة|زبدة'),('منتج','العطور ومعطرات الجسم',r'عطر|معطر|بخاخ'),('عنايه','الفم والأسنان',r'معجون|أسنان|فم'),
 ('عنايه','الأطفال',r'أطفال|حفاض|طفل'),('منتج','الأعشاب والزيوت الطبيعية',r'عشبة|زيت|أعشاب|ينسون')]
def cats_of(ts):
    c=collections.Counter()
    for t in ts:
        h=t.split(' من ')[0]
        for kind,name,rx in CATS:
            if re.search(rx,h): c[(kind,name)]+=1; break
    return [k for k,_ in c.most_common(3)]
STOP={'ب','ل','و','من','في','مع','بـ','لـ'}
def examples(ts,ar):
    out=[]
    for t in ts:
        h=re.sub(r'\s*[–-]\s*[\d.,]+\s*\S+$','',t.split(' من ')[0]).strip(); ws_=h.split()[:3]
        while ws_ and (ws_[-1] in STOP or ws_[-1].startswith(('ب','ل')) and len(ws_[-1])>3 and len(ws_)>2): ws_.pop()
        h=' '.join(ws_)
        if re.search('[A-Za-z]',h) or len(h)<4 or h in out: continue
        out.append(h)
        if len(out)==2: break
    return out
def join_ar(xs): return xs[0] if len(xs)==1 else ('، '.join(xs[:-1])+' و'+xs[-1])
def cnt_ar(n): return 'منتج واحد' if n==1 else ('منتجان' if n==2 else ('%d منتجات'%n if n<=10 else '%d منتجاً'%n))
def kinds_phrase(cs):
    care=[n for k,n in cs if k=='عنايه']; oth=[n for k,n in cs if k=='منتج']; parts=[]
    if care: parts.append('للعناية ب'+join_ar(care))
    if oth: parts.append(join_ar(oth))
    return ('منتجات '+' و'.join(parts)) if parts else 'منتجات متنوعة للعناية الشخصية'
def gen_text(en):
    ar=ar_of[en]; ts=brand_titles(en); n=len(ts) or cnt_of.get(en,1); cs=cats_of(ts); ex=examples(ts,ar); kp=kinds_phrase(cs)
    short='%s ماركة تتوفر لها في متجر مونتنيرو %s.'%(ar,kp)+' يضم المتجر %s من %s.'%(cnt_ar(n),ar)+((' ومن منتجات %s: %s.'%(ar,join_ar(ex))) if ex else '')
    pd='تسوّق %s من %s المتوفرة في متجر مونتنيرو الإلكتروني واطلب بسهولة.'%(kp,ar)
    if len(pd)>160: pd='تسوّق منتجات %s المتوفرة في متجر مونتنيرو الإلكتروني واطلب بسهولة.'%ar
    return short,pd
# ---- build
os.makedirs(R+'/logos',exist_ok=True)
hdr=[c.value for c in openpyxl.load_workbook(R+'/export_2026-12-06.xlsx').active[1]]
have={}
for r in csv.DictReader(open(R+'/existing_unique.csv',encoding='utf-8-sig')): have[key(r['name'])]=r['name']
wb=openpyxl.Workbook(); ws=wb.active; ws.append(hdr); weak=[]; err=[]; seen={}; out=[]
for en in names:
    e=[]; slg=slug(en) or 'brand'
    if key(en) in have: e.append('exists in store: '+have[key(en)])
    if key(en) in seen: e.append('duplicate of '+seen[key(en)])
    # --- choose source image
    ch=None; kind='logo'; note=''
    if en in content and en not in pk:
        b=content[en]; ch=(b['dir']+'/'+b['candidate']);
    else:
        cs=cands_for(en); p=pk.get(en)
        cur=(content[en]['dir']+'/'+content[en]['candidate']) if en in content else None
        if p and p['pick'].isdigit() and int(p['pick'])<len(cs): ch=cs[int(p['pick'])][0]; kind=p['kind']; note=p['note']
        if en in content:   # weak content brand: keep new pick only if it is a real logo with better resolution, else existing
            cm=min(sizes[cur][1]) if cur in sizes and sizes[cur][1] else 0
            nm=min(sizes[ch][1]) if ch and ch in sizes and sizes[ch][1] else 0
            if not (ch and kind=='logo' and nm>cm): ch,kind,note=cur,'logo','kept existing (no better logo)'
        if not ch and cs: ch=cs[0][0]; kind='unclear'; note='no pick; largest candidate'
    # --- render
    dst=R+'/logos/%s.jpg'%slg; ow=None; reason=''
    if ch and ch in sizes and os.path.exists(orig_path(ch)):
        omin=min(sizes[ch][1]); tw,th=None,None
        im=trimmed(Image.open(orig_path(ch)).convert('RGBA')); tmax=max(im.size)
        adequate=not(omin<400 and tmax<640)
        render(orig_path(ch),dst,adequate); ow=sizes[ch][1]
        rs=[]
        if not adequate: rs.append('دقة الأصل منخفضة (أقصر ضلع %d، الشعار المقصوص %dpx) ولم يُكبَّر'%(omin,tmax))
        if kind!='logo': rs.append({'product':'صورة منتج لا شعار','banner':'بانر/لافتة','other_brand':'شعار ماركة أخرى مرجَّح','unclear':'غير مؤكد أنه شعار هذه الماركة','none':'لا شعار'}.get(kind,kind)+(' ('+note+')' if note else ''))
        reason='؛ '.join(rs)
    else:
        text_card(en,dst); ow=None; reason='لا توجد صورة مرشحة: بطاقة نصية باسم الماركة'
    if reason: weak.append((en,('%dx%d'%tuple(ow)) if ow else '-',reason))
    if en in content: short=content[en]['short']; pd=content[en]['page_desc']; ar=content[en].get('arabic') or ar_of.get(en,'')
    else: ar=ar_of[en]; short,pd=gen_text(en)
    title=(ar+' | '+en) if ar and ar!=en else en
    # checks
    if len(short)<80: e.append('short<80')
    if not 60<=len(pd)<=160: e.append('page_desc len %d'%len(pd))
    if re.search(r'<[^>]+>',short+pd): e.append('HTML')
    if en not in content and re.search('[A-Za-z]',(short+pd).replace(en,'').replace(ar,'')): e.append('latin in generated text')
    if not os.path.exists(dst): e.append('no logo file')
    else:
        if Image.open(dst).size!=(800,800): e.append('logo not 800x800')
        if os.path.getsize(dst)>=300*1024: e.append('logo >=300KB')
    if e: err.append((en,e)); continue
    seen[key(en)]=en; out.append((en,ar,short,pd,title,slg))
    ws.append([en,short.strip(),RAW+slg+'.jpg',None,title,'{Name}',pd])
# sentence uniqueness across generated brands
sent=collections.defaultdict(set)
for en,ar,short,pd,title,s in out:
    if en in content: continue
    for x in re.split(r'(?<=[.،]) ',short): sent[x].add(en)
dups=[(x,v) for x,v in sent.items() if len(v)>1]
os.makedirs('product_audit/deliverables_final',exist_ok=True); wb.save(OUT)
with open(R+'/logo_weak.csv','w',newline='',encoding='utf-8-sig') as fh:
    w=csv.writer(fh); w.writerow(['name','original_size','reason']); w.writerows(weak)
rep='rows written: %d\nrejected: %d\nweak logos: %d\nrepeated generated sentences: %d\n'%(len(out),len(err),len(weak),len(dups))+'\n'.join('%s: %s'%x for x in err)+'\n'.join(str(d) for d in dups[:5])
open(R+'/build_report.txt','w',encoding='utf-8').write(rep); print(rep[:2000])
