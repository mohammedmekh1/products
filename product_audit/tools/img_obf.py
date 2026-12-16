"""Barcode lookup in Open Beauty/Food Facts -> processed 1000x1000 jpg in images/files. usage: img_obf.py list.csv"""
import csv,json,sys,subprocess,urllib.request,concurrent.futures as cf,os,re
R='product_audit/'
mi={int(r['n']):r for r in csv.DictReader(open(R+'data/master_index.csv',encoding='utf-8-sig'))}
rows=list(csv.DictReader(open(sys.argv[1],encoding='utf-8-sig')))
def get(u):
    return json.loads(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'montnero-audit/1.0'}),timeout=20).read())
def one(r):
    n=int(r['n']); bc=re.sub(r'\D','',mi[n]['barcode'])
    if len(bc)<8: return n,None,'nobarcode'
    dst=f"{R}images/files/{n}_{bc}.jpg"
    if os.path.exists(dst): return n,dst,'exists'
    for host in ('openbeautyfacts','openfoodfacts'):
        try: d=get(f'https://world.{host}.org/api/v2/product/{bc}.json?fields=code,product_name,image_front_url,image_url')
        except Exception as e: continue
        p=d.get('product') or {}; u=p.get('image_front_url') or p.get('image_url')
        if not u: continue
        for uu in (u.replace('.400.jpg','.full.jpg'),u):
            x=subprocess.run(['python3',R+'tools/process_image.py',uu,dst],capture_output=True,text=True)
            if x.returncode==0: return n,dst,host+'|'+(p.get('product_name') or '')
    return n,None,'none'
res={}
with cf.ThreadPoolExecutor(8) as ex:
    for n,dst,note in ex.map(one,rows): res[n]=(dst,note)
json.dump({str(k):v for k,v in res.items()},open(R+'data/image_found_obf.json','w'),ensure_ascii=False)
print(len(res),'found',sum(1 for v in res.values() if v[0]))
