"""Image hunt via the Firecrawl REST API (no model per product).
Keys: env FIRECRAWL_API_KEY (+ FIRECRAWL_KEYS=comma list for rotation). Stops on 402/429/insufficient credits and writes data/IMAGE_STOP.txt.
Resumes from data/image_hunt_state.json (last n). Candidates -> product_audit/images/candidates/<n>_<k>.jpg (processed by process_image.py).
usage: python3 product_audit/tools/image_hunt.py [--limit N] [--batches A001,A002,...]   then  tools/image_sheets.py"""
import csv,json,os,re,sys,subprocess,urllib.request,urllib.parse,glob,time
R='product_audit/'; CAND=R+'images/candidates/'; os.makedirs(CAND,exist_ok=True)
keys=[k for k in [os.environ.get('FIRECRAWL_API_KEY','')]+os.environ.get('FIRECRAWL_KEYS','').split(',') if k.strip()]
if not keys: sys.exit('لا مفتاح: صدّر FIRECRAWL_API_KEY (و FIRECRAWL_KEYS اختيارياً) ثم أعد التشغيل.')
ki=0
BAD=re.compile(r'openbeautyfacts|openfoodfacts|reddit|pinterest|facebook|instagram|tiktok|twitter|youtube|alamy|shutterstock|dreamstime|istock|gettyimages|ebayimg|aliexpress|alibaba|temu|1688|\.svg|logo|placeholder|no-image|noimage',re.I)
GOOD=re.compile(r'walmartimages|ulta\.com|target\.scene7|sephora|boots\.com|amazon|media-amazon|cdn\.salla\.sa|salla|zid\.store|noon|iherb|ssl-images|eucerin|nivea|dove|colgate|loreal|garnier|maybelline|vaseline|dabur|himalaya|johnson|pantene|headandshoulders|sensodyne|oralb|listerine|vichy|bioderma|laroche|cerave|theordinary|skin1004|cosrx|nars|mac|hudabeauty|essence|rimmel|bourjois|dermazone|chemist|lookfantastic|cultbeauty|beautybay|superdrug|asos|jumia|nahdi|whites|sakhr|faces|bloomingdales|macys|kohls|cvs|walgreens',re.I)
def rest(q):
    global ki
    waits=[10,30,60]; tries=0
    while True:
        time.sleep(3.5)
        req=urllib.request.Request('https://api.firecrawl.dev/v2/search',data=json.dumps({'query':q,'sources':['images'],'limit':10}).encode(),headers={'Authorization':'Bearer '+keys[ki],'Content-Type':'application/json'})
        try: return json.loads(urllib.request.urlopen(req,timeout=40).read())
        except urllib.error.HTTPError as e:
            body=e.read().decode('utf8','ignore')
            if e.code==429 and not re.search('insufficient|credit',body,re.I):
                if tries<3: print('429: انتظار',waits[tries],'ث',flush=True); time.sleep(waits[tries]); tries+=1; continue
                open(R+'data/IMAGE_STOP.txt','w',encoding='utf-8').write('توقف: 429 (حد معدل) بعد 3 محاولات تراجع. أعد التشغيل لاحقاً؛ يستأنف من آخر منتج.'); raise SystemExit('STOP 429')
            if e.code==402 or re.search('insufficient|credit',body,re.I):
                if ki+1<len(keys): ki+=1; print('تبديل المفتاح إلى',ki+1,flush=True); continue
                open(R+'data/IMAGE_STOP.txt','w',encoding='utf-8').write(f'توقف: رصيد Firecrawl نفد ({e.code}). أحتاج مفتاحاً جديداً في FIRECRAWL_KEYS ثم أعد التشغيل.'); raise SystemExit('STOP '+str(e.code))
            return {}
        except Exception: time.sleep(3); return {}
def score(it):
    u=it.get('imageUrl','') ; w,h=it.get('imageWidth') or 0,it.get('imageHeight') or 0
    if BAD.search(u) or BAD.search(it.get('url','')) or min(w,h)<600: return -1
    if h and w and (w/h>1.6 or h/w>1.6): return -1
    return (3 if GOOD.search(u+it.get('url','')) else 0)+(1 if abs(w-h)<w*0.15 else 0)+(1 if min(w,h)>=800 else 0)+min(min(w,h),3000)/10000
def en_name(o,brand_en):
    info=dict((k.strip(),v) for k,v in o['info']); nm=str(info.get('الأسم',''))
    lat=' '.join(re.findall(r"[A-Za-z0-9][A-Za-z0-9'’&.\-+]*",nm))
    return (lat if brand_en and brand_en.lower() in lat.lower() else (brand_en+' '+lat)).strip()
mi={int(r['n']):r for r in csv.DictReader(open(R+'data/master_index.csv',encoding='utf-8-sig'))}
orig=json.load(open(R+'data/content_orig/orig_fields.json'))
cur={x['n']:x for f in glob.glob(R+'batches_v2/*.out.json') for x in json.load(open(f))}
rows=list(csv.DictReader(open(R+'data/no_image_from_sync.csv',encoding='utf-8-sig')))
prio=lambda r:(0 if r['result'] in('updated','noop') else 1,int(r['n']))
SKIP={101,104,105,113,114,120,126,142,150,193,274,310,311}
REJ={int(r['n']) for r in csv.DictReader(open(R+'data/image_findings.csv',encoding='utf-8-sig')) if r['n'].isdigit() and r['status'] in('مرفوض','لا صورة')}
BATCHES=set(sys.argv[sys.argv.index('--batches')+1].split(',')) if '--batches' in sys.argv else None
rows=[r for r in rows if r['id'] and not r['error'].startswith('غير موجود') and int(r['n']) not in SKIP and int(r['n']) not in REJ and (not BATCHES or r['batch'] in BATCHES)]; rows.sort(key=lambda r:(r['batch'],int(r['n'])))
sp=R+'data/image_hunt_state.json'; st=json.load(open(sp)) if os.path.exists(sp) else {'done':[]}
lim=int(sys.argv[sys.argv.index('--limit')+1]) if '--limit' in sys.argv else 10**9
n_done=0
for r in rows:
    n=int(r['n'])
    if n in st['done']: continue
    if n_done>=lim: break
    if glob.glob(f'{R}images/files/{n}_*.jpg'): st['done'].append(n); continue
    x=cur[n]; bc=re.sub(r'\D','',mi[n]['barcode']); be=x.get('brand_en','')
    qs=([bc] if len(bc)>=8 else [])+[en_name(orig[str(n)],be)+' '+(re.search(r'\d[\d.,]*\s*(?:مل|جم|جرام|غرام|غ|لتر)',x['name']).group(0).replace('مل','ml').replace('جم','g').replace('جرام','g').replace('غرام','g').replace('غ','g') if re.search(r'\d[\d.,]*\s*(?:مل|جم|جرام|غرام|غ)',x['name']) else '')]
    items=[]
    for q in qs:
        d=rest(q); items+=(d.get('data') or {}).get('images',[]) or []
        if any(score(i)>=4 for i in items): break
    items=sorted([i for i in items if score(i)>=0],key=lambda i:-score(i)); seen=set(); k=0
    for it in items:
        if it['imageUrl'] in seen: continue
        seen.add(it['imageUrl'])
        if subprocess.run(['python3',R+'tools/process_image.py',it['imageUrl'],f'{CAND}{n}_{k+1}.jpg'],capture_output=True).returncode==0:
            k+=1
            if k==2: break
    st['done'].append(n); json.dump(st,open(sp,'w'))
    open(R+'IMAGE_PROGRESS.md','w',encoding='utf-8').write(f'# تقدّم الصور\nآخر n مُعالَج: {n} | منتجات مبحوثة: {len(st["done"])}\nيُستأنف تلقائياً من data/image_hunt_state.json\n')
    n_done+=1; print(n,k,flush=True)
