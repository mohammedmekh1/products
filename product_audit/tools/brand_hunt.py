"""Step 2: collect facts + logo candidates for every brand in brands/todo.csv (run on YOUR machine; needs FIRECRAWL_API_KEY / FIRECRAWL_KEYS).
usage: python3 product_audit/tools/brand_hunt.py [--limit N] [--start N]
 for each brand: Firecrawl search (official site) -> scrape homepage (about text + og:image/favicon) -> Wikipedia fallback (free)
 writes brands/hunt/<slug>.json (facts) and brands/candidates/<slug>_<k>.png (processed logo candidates)
 resumes from brands/hunt_state.json; stops on 402 (credits) and writes brands/STOP.txt; backs off on 429.
No model is used here. The Arabic text is written afterwards from the saved facts only."""
import os,sys,re,json,time,io,csv,urllib.request,urllib.parse
from PIL import Image,ImageChops
ROOT='product_audit/brands'; os.makedirs(ROOT+'/hunt',exist_ok=True); os.makedirs(ROOT+'/candidates',exist_ok=True)
KEYS=[k for k in ([os.environ.get('FIRECRAWL_API_KEY','')]+os.environ.get('FIRECRAWL_KEYS','').split(',')) if k.strip()]
if not KEYS: sys.exit('Set FIRECRAWL_API_KEY first (and optionally FIRECRAWL_KEYS=key2,key3).')
ki=0
BLOCK=('amazon.','noon.','facebook.','instagram.','twitter.','x.com','tiktok.','youtube.','pinterest.','linkedin.','ebay.','aliexpress.','sephora.','nykaa','jumia','namshi','wikipedia.org','fandom.','reddit.')
def slug(s): return re.sub(r'[^a-z0-9]+','-',s.lower()).strip('-')[:50]
def api(path,body):
    global ki
    for attempt in range(4):
        req=urllib.request.Request('https://api.firecrawl.dev/v2/'+path,json.dumps(body).encode(),{'Authorization':'Bearer '+KEYS[ki],'Content-Type':'application/json'})
        try: return json.load(urllib.request.urlopen(req,timeout=60))
        except urllib.error.HTTPError as e:
            if e.code==429: time.sleep((10,30,60)[attempt%3]); continue
            if e.code==402:
                if ki+1<len(KEYS): ki+=1; print('credits out, switching key',ki+1); continue
                open(ROOT+'/STOP.txt','w').write('Firecrawl credits exhausted (402). Add a key to FIRECRAWL_KEYS and re-run; it resumes.'); sys.exit('STOP 402')
            return {}
        except Exception: time.sleep(3)
    return {}
def fetch(url):
    return urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read()
def logo(src,dst):
    try:
        im=Image.open(io.BytesIO(fetch(src))); im.load()
    except Exception: return False
    im=im.convert('RGBA')
    if min(im.size)<90: return False
    bg=Image.new('RGBA',im.size,(255,255,255,255)); bg.alpha_composite(im); rgb=bg.convert('RGB')
    box=ImageChops.difference(rgb,Image.new('RGB',rgb.size,(255,255,255))).point(lambda p:255 if p>14 else 0).getbbox()
    if box: rgb=rgb.crop(box)
    w,h=rgb.size; s=480/max(w,h); rgb=rgb.resize((max(1,int(w*s)),max(1,int(h*s))),Image.LANCZOS)
    c=Image.new('RGB',(600,600),(255,255,255)); c.paste(rgb,((600-rgb.width)//2,(600-rgb.height)//2)); c.save(dst,'PNG',optimize=True); return True
def wiki(name):
    out={}
    for t in (name,name+' (brand)',name+' (company)'):
        try:
            d=json.loads(fetch('https://en.wikipedia.org/api/rest_v1/page/summary/'+urllib.parse.quote(t.replace(' ','_'))))
            if d.get('type')=='standard' and d.get('extract'):
                out={'about':d['extract'][:900],'img':(d.get('originalimage') or d.get('thumbnail') or {}).get('source'),'url':d.get('content_urls',{}).get('desktop',{}).get('page')}; break
        except Exception: pass
    return out
a=sys.argv[1:]; lim=int(a[a.index('--limit')+1]) if '--limit' in a else 10**9; start=int(a[a.index('--start')+1]) if '--start' in a else 0
rows=list(csv.DictReader(open(ROOT+'/todo.csv',encoding='utf-8-sig')))
st=json.load(open(ROOT+'/hunt_state.json')) if os.path.exists(ROOT+'/hunt_state.json') else {'done':[]}
n=0
for i,b in enumerate(rows):
    if i<start or b['english'] in st['done']: continue
    if n>=lim: break
    s=slug(b['english']); f={'english':b['english'],'arabic':b['arabic'],'products':b['products'],'example':b['example'],'sources':[]}
    r=api('search',{'query':b['english']+' official website beauty brand','limit':6}); time.sleep(3.5)
    res=[x for x in ((r.get('data') or {}).get('web') or r.get('data') or []) if isinstance(x,dict)]
    site=next((x for x in res if x.get('url') and not any(k in x['url'] for k in BLOCK)),None)
    cands=[]
    if site:
        f['site']=site['url']; f['sources'].append(site['url']); f['snippet']=(site.get('description') or '')[:400]
        sc=api('scrape',{'url':site['url'],'formats':['markdown'],'onlyMainContent':True}); time.sleep(3.5)
        d=sc.get('data') or {}; m=d.get('metadata') or {}
        f['site_title']=m.get('title'); f['site_desc']=(m.get('description') or '')[:400]; f['about']=(d.get('markdown') or '')[:900]
        cands+= [u for u in (m.get('ogImage'),m.get('og:image'),m.get('favicon')) if isinstance(u,str) and u.startswith('http')]
    w=wiki(b['english'])
    if w: f['wiki']=w; f['sources'].append(w.get('url')); cands.append(w.get('img'))
    ok=0
    for k,u in enumerate([c for c in cands if c]):
        if logo(u,'%s/candidates/%s_%d.png'%(ROOT,s,k)): ok+=1; f.setdefault('candidates',[]).append({'file':'%s_%d.png'%(s,k),'src':u})
    json.dump(f,open('%s/hunt/%s.json'%(ROOT,s),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    st['done'].append(b['english']); json.dump(st,open(ROOT+'/hunt_state.json','w')); n+=1
    print(i,b['english'],'| site' if site else '| no-site','| wiki' if w else '','| logos',ok)
