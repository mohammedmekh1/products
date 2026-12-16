"""PASS 3 image hunt: Arabic name on Saudi/Arab stores (noon, nahdi, amazon.sa, watsons, khizana) + English name + Saudi/KSA.
Candidates -> product_audit/images/candidates3/<n>_<k>.jpg (<=3). Resume: data/image_hunt3_state.json. Stop file: data/IMAGE_STOP3.txt.
Keys: FIRECRAWL_API_KEY + FIRECRAWL_KEYS. usage: python3 product_audit/tools/image_hunt3.py [--limit N]"""
import csv,json,os,re,sys,subprocess,urllib.request,glob,time
R='product_audit/'; CAND=R+'images/candidates3/'; os.makedirs(CAND,exist_ok=True)
keys=list(dict.fromkeys(k.strip() for k in [os.environ.get('FIRECRAWL_API_KEY','')]+os.environ.get('FIRECRAWL_KEYS','').split(',') if k.strip()))
if not keys: sys.exit('no keys in env')
ki=0
BAD=re.compile(r'wholesale|openbeautyfacts|openfoodfacts|reddit|pinterest|facebook|instagram|tiktok|twitter|youtube|alamy|shutterstock|dreamstime|istock|gettyimages|ebayimg|aliexpress|alibaba|temu|1688|\.svg|logo|placeholder|no-image|noimage|banner|sprite|icon',re.I)
GOOD=re.compile(r'noon\.com|nahdionline|amazon\.sa|watsons|khizana|nahdi|amazon\.',re.I)
SITES="site:noon.com OR site:nahdionline.com OR site:amazon.sa OR site:sa.watsons.com OR site:khizana.com"
EXC={854,953,954,955,956,1598,1600,1949,1950,1951,2161,2162}
REG=['إكسا','لوكا','جولدن تاتش','جلوبال ستار','كوفيكس كير','كوزا','كلير','فريدا','دابر']
def stop(msg): open(R+'data/IMAGE_STOP3.txt','w',encoding='utf-8').write(msg); raise SystemExit(msg)
def rest(q):
    global ki; waits=[10,30,60]; tries=0
    while True:
        time.sleep(3.5)
        req=urllib.request.Request('https://api.firecrawl.dev/v2/search',data=json.dumps({'query':q,'sources':['images'],'limit':12}).encode(),headers={'Authorization':'Bearer '+keys[ki],'Content-Type':'application/json'})
        try: return json.loads(urllib.request.urlopen(req,timeout=40).read())
        except urllib.error.HTTPError as e:
            body=e.read().decode('utf8','ignore')
            if e.code==429 and not re.search('insufficient|credit',body,re.I):
                if tries<3: time.sleep(waits[tries]); tries+=1; continue
                stop('STOP 429 rate limit after 3 backoffs; re-run to resume.')
            if e.code==402 or re.search('insufficient|credit',body,re.I):
                if ki+1<len(keys): ki+=1; continue
                stop('STOP 402 credits exhausted on all keys; add a key to FIRECRAWL_KEYS and re-run.')
            return {}
        except Exception: time.sleep(3); return {}
def score(it):
    u=it.get('imageUrl','')+' '+it.get('url',''); w,h=it.get('imageWidth') or 0,it.get('imageHeight') or 0
    if BAD.search(u) or min(w,h)<500: return -1
    if w and h and (w/h>1.6 or h/w>1.6): return -1
    return (3 if GOOD.search(u) else 0)+(1 if abs(w-h)<w*0.15 else 0)+(1 if min(w,h)>=800 else 0)+min(min(w,h),3000)/10000
def en_name(o,be):
    info=dict((k.strip(),v) for k,v in o['info']); nm=str(info.get('الأسم',''))
    lat=' '.join(re.findall(r"[A-Za-z0-9][A-Za-z0-9'’&.\-+]*",nm))
    return (lat if be and be.lower() in lat.lower() else (be+' '+lat)).strip() if lat else ''
acc=set()
for f in glob.glob(R+'data/image_accept*.json'):
    for d in json.load(open(f)): acc.add(d['n'] if isinstance(d,dict) else d)
cur={x['n']:x for f in glob.glob(R+'batches_v2/*.out.json') for x in json.load(open(f))}
orig=json.load(open(R+'data/content_orig/orig_fields.json'))
rows=[r for r in csv.DictReader(open(R+'data/still_no_image.csv',encoding='utf-8-sig')) if r['id'] and int(r['n']) not in acc and int(r['n']) not in EXC and int(r['n']) in cur]
def pri(r):
    b=cur[int(r['n'])].get('brand','')
    return (REG.index(b) if b in REG else (len(REG) if b not in('',) else len(REG)+1), int(r['n']))
rows.sort(key=pri)
sp=R+'data/image_hunt3_state.json'; st=json.load(open(sp)) if os.path.exists(sp) else {'done':[],'found':{}}
lim=int(sys.argv[sys.argv.index('--limit')+1]) if '--limit' in sys.argv else 10**9
cnt=0
for r in rows:
    n=int(r['n'])
    if n in st['done']: continue
    if cnt>=lim: break
    x=cur[n]; br=x.get('brand',''); be=x.get('brand_en','')
    ar=re.sub(r'\s*–\s*[^–]*$','',x['name']); ar=re.sub(r'\s*من\s*'+re.escape(br)+r'\s*$','',ar).strip() if br else ar
    qs=[f'{ar} {br} ({SITES})'.strip()]
    en=en_name(orig[str(n)],be) if str(n) in orig else ''
    if en: qs.append(f'{en} Saudi KSA')
    items=[]
    for q in qs:
        d=rest(q); items+=(d.get('data') or {}).get('images',[]) or []
        if sum(1 for i in items if score(i)>=4)>=3: break
    items=sorted([i for i in items if score(i)>=0],key=lambda i:-score(i)); seen=set(); k=0
    for it in items:
        if it['imageUrl'] in seen: continue
        seen.add(it['imageUrl'])
        if subprocess.run(['python3',R+'tools/process_image.py',it['imageUrl'],f'{CAND}{n}_{k+1}.jpg'],capture_output=True,env=dict(os.environ,MIN_PX='500')).returncode==0:
            k+=1
            if k==3: break
    st['done'].append(n); st['found'][str(n)]=k; json.dump(st,open(sp,'w'))
    cnt+=1; print(n,k,flush=True)
