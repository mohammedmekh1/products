"""Prepare verification batches (20 products). usage: python3 product_audit/tools/verify_prep.py A001
Writes data/verify_in/<B>_<k>.json: [{n,title,brand,brand_en,barcode,query,features,usage,caution,intro}]"""
import json,glob,csv,re,sys
R='product_audit/'; B=sys.argv[1]
mi={int(r['n']):r for r in csv.DictReader(open(R+'data/master_index.csv',encoding='utf-8-sig'))}
orig=json.load(open(R+'data/content_orig/orig_fields.json'))
S={}
for f in sorted(glob.glob(f'{R}batches_v2/{B}_*.out.json')):
    for x in json.load(open(f)): S[int(x['n'])]=x
def lat(o):
    info=dict((k.strip(),v) for k,v in o.get('info',[])); nm=str(info.get('الأسم',''))
    return ' '.join(re.findall(r"[A-Za-z0-9][A-Za-z0-9'’&.\-+]*",nm))
out=[]
for n in sorted(S):
    x=S[n]; bc=re.sub(r'\D','',mi[n]['barcode']); be=x.get('brand_en','')
    q=bc if len(bc)>=8 else (lat(orig[str(n)]) if be and be.lower() in lat(orig[str(n)]).lower() else (be+' '+lat(orig[str(n)]))).strip()
    t=lambda v:(' | '.join(v) if isinstance(v,list) else str(v or ''))[:260]
    out.append(dict(n=n,title=x['name'],brand=x.get('brand'),brand_en=be,query=q,en_hint=lat(orig[str(n)])[:80],features=t(x.get('features')),usage=t(x.get('usage'))[:160],caution=t(x.get('caution'))[:160]))
for i in range(0,len(out),20): json.dump(out[i:i+20],open(f'{R}data/verify_in/{B}_{i//20+1:02d}.json','w'),ensure_ascii=False,indent=0)
print(len(out),'products',-(-len(out)//20),'batches')
