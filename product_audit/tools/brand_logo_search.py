"""Fallback for brands with no accepted logo: use the top image-search result for '<brand> logo' as the brand image (Salla requires an image).
usage: python3 product_audit/tools/brand_logo_search.py [--limit N] [--only-nologo]    (needs FIRECRAWL_API_KEY / FIRECRAWL_KEYS)
in : product_audit/brands/no_logo.csv (+ brands/todo.csv for brands never searched)
out: product_audit/brands/hunt3/<slug>.json + brands/candidates3/<slug>_<k>.png (up to 3 candidates) ; resumes from brands/hunt3_state.json
then: python3 product_audit/tools/brand_sheets.py product_audit/brands/hunt3 product_audit/brands/candidates3 product_audit/brands/sheets3"""
import os,sys,re,json,csv,time,io,urllib.request
from PIL import Image,ImageChops
R='product_audit/brands'; os.makedirs(R+'/hunt3',exist_ok=True); os.makedirs(R+'/candidates3',exist_ok=True)
KEYS=[k for k in ([os.environ.get('FIRECRAWL_API_KEY','')]+os.environ.get('FIRECRAWL_KEYS','').split(',')) if k.strip()]
if not KEYS: sys.exit('Set FIRECRAWL_API_KEY first.')
ki=0
BAD=re.compile(r'alamy|shutterstock|dreamstime|istock|gettyimages|pinterest|reddit|ebayimg|aliexpress|temu|placeholder|mockup|vector-?stock|freepik',re.I)
def slug(s): return re.sub(r'[^a-z0-9]+','-',s.lower()).strip('-')[:50]
def search(q):
    global ki
    for t in range(4):
        time.sleep(3.5)
        req=urllib.request.Request('https://api.firecrawl.dev/v2/search',json.dumps({'query':q,'sources':['images'],'limit':12}).encode(),{'Authorization':'Bearer '+KEYS[ki],'Content-Type':'application/json'})
        try: return json.load(urllib.request.urlopen(req,timeout=60))
        except urllib.error.HTTPError as e:
            if e.code==429: time.sleep((10,30,60)[t%3]); continue
            if e.code==402:
                if ki+1<len(KEYS): ki+=1; print('switch key',ki+1); continue
                open(R+'/STOP3.txt','w').write('credits out (402). add a key to FIRECRAWL_KEYS and re-run'); sys.exit('STOP 402')
            return {}
        except Exception: pass
    return {}
def fetch(u): return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read()
def logo(u,dst):
    try: im=Image.open(io.BytesIO(fetch(u))); im.load()
    except Exception: return False
    im=im.convert('RGBA')
    if min(im.size)<150: return False
    bg=Image.new('RGBA',im.size,(255,255,255,255)); bg.alpha_composite(im); rgb=bg.convert('RGB')
    box=ImageChops.difference(rgb,Image.new('RGB',rgb.size,(255,255,255))).point(lambda p:255 if p>14 else 0).getbbox()
    if box: rgb=rgb.crop(box)
    w,h=rgb.size
    if w<40 or h<40: return False
    s=480/max(w,h); rgb=rgb.resize((max(1,int(w*s)),max(1,int(h*s))),Image.LANCZOS)
    c=Image.new('RGB',(600,600),(255,255,255)); c.paste(rgb,((600-rgb.width)//2,(600-rgb.height)//2)); c.save(dst,'PNG',optimize=True); return True
def score(it,name):
    u=(it.get('imageUrl') or '');t=(it.get('title') or '')+' '+(it.get('url') or '')
    w,h=it.get('imageWidth') or 0,it.get('imageHeight') or 0
    if not u or BAD.search(u+t) or u.lower().split('?')[0].endswith(('.svg','.gif')) or min(w,h)<150: return -1
    if h and w and (w/h>3.5 or h/w>2.5): return -1
    key=re.sub(r'[^a-z0-9]','',name.lower()); tk=re.sub(r'[^a-z0-9]','',t.lower())
    return (3 if 'logo' in (u+t).lower() else 0)+(2 if key[:6] in tk else 0)+(1 if abs(w-h)<max(w,h)*0.5 else 0)
names=[]
if os.path.exists(R+'/no_logo.csv'):
    names+=[r['english'] for r in csv.DictReader(open(R+'/no_logo.csv',encoding='utf-8-sig'))]
done_content={b['english'] for b in json.load(open(R+'/content.json',encoding='utf-8'))} if os.path.exists(R+'/content.json') else set()
for r in csv.DictReader(open(R+'/todo.csv',encoding='utf-8-sig')):
    if r['english'] not in names and r['english'] not in done_content: names.append(r['english'])
names=[n for n in dict.fromkeys(names) if n not in done_content or '--include-done' in sys.argv]
st=json.load(open(R+'/hunt3_state.json')) if os.path.exists(R+'/hunt3_state.json') else {'done':[]}
lim=int(sys.argv[sys.argv.index('--limit')+1]) if '--limit' in sys.argv else 10**9
n=0
for name in names:
    if name in st['done']: continue
    if n>=lim: break
    s=slug(name); items=((search(name+' logo').get('data') or {}).get('images') or [])
    items=sorted([i for i in items if score(i,name)>=0],key=lambda i:-score(i,name)); out=[];seen=set()
    for it in items:
        if it['imageUrl'] in seen: continue
        seen.add(it['imageUrl'])
        f='%s_%d.png'%(s,len(out))
        if logo(it['imageUrl'],R+'/candidates3/'+f): out.append({'file':f,'src':it['imageUrl'],'title':it.get('title')})
        if len(out)==3: break
    json.dump({'english':name,'candidates':out},open('%s/hunt3/%s.json'%(R,s),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    st['done'].append(name); json.dump(st,open(R+'/hunt3_state.json','w')); n+=1; print(name,len(out),flush=True)
