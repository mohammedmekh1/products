import json,glob,re,sys
M={}
for l in open('tools/ar_words.txt',encoding='utf-8'):
    l=l.rstrip('\n')
    if '=' in l:
        k,v=l.split('=',1)
        if v: M[k.lower()]=v
R=re.compile(r"[A-Za-zÀ-ÖØ-öø-ÿ][A-Za-zÀ-ÖØ-öø-ÿ0-9'’&.\-]*")
def tr(w):
    lw=w.lower()
    if lw in M: return M[lw]
    if re.search(r'\d',w) or (w.isupper() and len(w)<=5): return w
    if '-' in w:
        parts=[tr(x) for x in w.split('-')]
        return ' '.join(parts)
    return w
AR=re.compile(r'[\u0600-\u06ff]{3,}')
SKIP={'غرام','جرام','لتر','قطعة'}
def norm(w):
    w=re.sub(r'^(وال|لل|بال|ال|و)','',w); return w
def dedupe(s):
    seen=set(); out=[]
    for w in s.split(' '):
        if AR.fullmatch(w) and w not in SKIP:
            k=norm(w)
            if k in seen: continue
            seen.add(k)
        out.append(w)
    return ' '.join(out)
def conv(s):
    s=re.sub(r'\bfl\.?\s*oz\b','أونصة سائلة',s,flags=re.I)
    s=re.sub(r'\boz\b','أونصة',s,flags=re.I)
    s=R.sub(lambda m:tr(m.group(0)),s)
    s=s.replace('+','+')
    return dedupe(re.sub(r'\s+',' ',s).strip())
if __name__=='__main__':
    ch=0
    for f in glob.glob('batches_v2/A0*_*.json'):
        d=json.load(open(f)); mod=False
        for p in d:
            if isinstance(p,dict) and isinstance(p.get('name'),str) and re.search('[A-Za-z]',p['name']):
                n=conv(p['name'])
                if n!=p['name']: p['name']=n; mod=True; ch+=1
        if mod and '--write' in sys.argv: json.dump(d,open(f,'w'),ensure_ascii=False,indent=0)
    print('changed',ch)
