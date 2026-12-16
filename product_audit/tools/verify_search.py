"""Firecrawl /v2/search for every product in data/verify_search/remaining.csv (barcode first, then English name+size+brand).
Output: data/verify_search/<batch>.jsonl  {n,query,mode,results:[{url,title,snippet(300)}]}; resume state: data/verify_search_state.json.
Keys: FIRECRAWL_API_KEY and FIRECRAWL_KEYS (comma list). 3.5s between requests; 429 -> wait 10/30/60s; 402 -> rotate key, if none left write data/VERIFY_STOP.txt and exit.
usage: python3 product_audit/tools/verify_search.py [--limit N] [--credits]   (run from repo root)"""
import os,sys,csv,json,time,re,urllib.request,urllib.error
R='product_audit/data'
KEYS=[k.strip() for k in ([os.environ.get('FIRECRAWL_API_KEY','')]+os.environ.get('FIRECRAWL_KEYS','').split(',')) if k.strip()]
KEYS=list(dict.fromkeys(KEYS))
if not KEYS: sys.exit('Set FIRECRAWL_API_KEY / FIRECRAWL_KEYS first.')
def call(path,body=None,key=None):
    req=urllib.request.Request('https://api.firecrawl.dev'+path,data=json.dumps(body).encode() if body else None,headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'})
    return json.loads(urllib.request.urlopen(req,timeout=60).read())
if '--credits' in sys.argv:
    for i,k in enumerate(KEYS):
        try: print('key',i,call('/v2/team/credit-usage',key=k))
        except Exception as e: print('key',i,'ERR',getattr(e,'code',e))
    sys.exit()
lim=int(sys.argv[sys.argv.index('--limit')+1]) if '--limit' in sys.argv else 10**9
st=json.load(open(R+'/verify_search_state.json')) if os.path.exists(R+'/verify_search_state.json') else {'done':[]}
done=set(st['done'])
rows=[r for r in csv.DictReader(open(R+'/verify_search/remaining.csv',encoding='utf-8-sig')) if r['n'] not in done]
en={}  # English names from batches_v2 (brand_en + name_en if present)
import glob
for f in glob.glob('product_audit/batches_v2/*.out.json'):
    for x in json.load(open(f)): en[str(x['n'])]=x
ki=0
def search(q):
    global ki
    for wait in (10,30,60,None):
        try:
            d=call('/v2/search',{'query':q,'limit':3,'sources':['web']},KEYS[ki])
            w=d.get('data',{}); w=w.get('web',[]) if isinstance(w,dict) else w
            return [{'url':x.get('url'),'title':x.get('title'),'snippet':(x.get('description') or x.get('markdown') or '')[:300]} for x in w[:3]]
        except urllib.error.HTTPError as e:
            if e.code==402:
                ki+=1
                if ki>=len(KEYS): open(R+'/VERIFY_STOP.txt','w').write('Firecrawl credits exhausted (402). Add a key to FIRECRAWL_KEYS and re-run; it resumes.'); sys.exit('STOP 402')
                continue
            if e.code==429 and wait: time.sleep(wait); continue
            return None
        except (TimeoutError,OSError,urllib.error.URLError) as e:
            time.sleep(10); continue
    return None
cnt=0
for r in rows:
    if cnt>=lim: break
    x=en.get(r['n'],{}); brand=x.get('brand_en') or r['brand'] or ''
    size=''.join(re.findall(r'[–-]\s*([^–-]+)$',r['title']))
    out=None
    if r['gtin']:
        res=search(r['gtin']); time.sleep(3.5); out={'n':r['n'],'query':r['gtin'],'mode':'barcode','results':res or []}
    if (not out or not out['results']):
        name=x.get('name_en') or x.get('title_en') or r['title']
        res=search(' '.join(filter(None,[brand,name,size]))); time.sleep(3.5)
        out={'n':r['n'],'query':' '.join(filter(None,[brand,name,size])),'mode':'name','results':res or []}
    with open(R+'/verify_search/A%03d.jsonl'%int(r['batch']),'a',encoding='utf-8') as f: f.write(json.dumps(out,ensure_ascii=False)+'\n')
    done.add(r['n']); cnt+=1
    if cnt%10==0: json.dump({'done':sorted(done)},open(R+'/verify_search_state.json','w'))
json.dump({'done':sorted(done)},open(R+'/verify_search_state.json','w')); print('done',cnt)
