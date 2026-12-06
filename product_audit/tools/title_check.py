"""Automatic title checker: prints counts per problem + n list. usage: python3 product_audit/tools/title_check.py [A001 ...] [-v]"""
import json,glob,re,sys,collections
sys.path.insert(0,'product_audit/tools')
PREP={'من','في','مع','ل','لل','على','إلى','الى','عن','و','ب','بـ','ذو','ذات','ضد','بدون','للـ','لـ'}
HEADS={'أحمر':{'شفاه','خدود'},'كريم':{'أساس'},'ماء':{'ميسيلار','ورد'},'معجون':{'أسنان'},'فرشاة':{'أسنان'},'فرش':{'أسنان'},'مزيل':{'عرق'},'غسول':{'فم'},'خيط':{'أسنان'},'زيت':{'شعر'},'قلم':{'شفاه','حواجب','عيون','تحديد','كحل'},'ظل':{'عيون','خدود'},'أحمر شفاه':set()}
def norm(s): return re.sub(r'[أإآ]','ا',s).replace('ة','ه').replace('ى','ي').replace('أند','اند')
FRONT2={'أحمر شفاه','كريم أساس','مزيل عرق','معجون أسنان','فرشاة أسنان','ماء ميسيلار','غسول فم','خيط أسنان','أحمر خدود'}
def problems(x):
    t=norm(x['name']); b=norm((x.get('brand') or '').strip()); p=[]
    main=re.split(r'\s[–-]\s',t)[0].strip(); toks=main.split()
    if not toks: return ['empty']
    if toks[-1] in PREP or toks[-1].endswith(' من'): p.append('ends-prep')
    if '—' in t or ' - ' in t: p.append('dash')
    if re.search(r'[A-Za-z]{3,}',re.sub(r'\b(?:SPF|UV|BB|CC|AHA|BHA|PHA|PA|HR|SOS|XL|DHA|HA|UVA|UVB)\b','',t)): p.append('latin')
    lw=[w for w in toks if len(w)>2 and not w.isdigit()]
    if any(lw[i]==lw[i+1] for i in range(len(lw)-1)): p.append('dup-adj')
    c=collections.Counter(lw)
    if any(v>1 and k not in ('من','مع','للبشرة','بدون') for k,v in c.items()): p.append('dup-word')
    if len(t)>150: p.append('long')
    if ' – ' in t:
        tail=t.split(' – ',1)[1]
        if ' من ' in tail or not re.fullmatch(r'[\d.,+×x\s]*\d[\d.,+×x\s]*\S*(?:\s\S+){0,2}',tail) or len(tail.split())>5: p.append('size-before')
    for w1,w2 in [('ماء','ميسيلار'),('معجون','أسنان'),('مزيل','عرق'),('كريم','أساس'),('أحمر','شفاه'),('أحمر','خدود'),('فرشاة','أسنان'),('غسول','فم'),('خيط','أسنان'),('زيت','شعر')]:
        if toks and toks[0]==w1 and w2 in toks[2:7] and toks[1]!=w2 and not toks[1].startswith('و'): p.append('split-phrase')
    if any(w in ('حجم','بحجم','سعة') for w in toks[-2:]): p.append('dangling')
    if len(toks)<2: p.append('short')
    h=toks[0]
    if h in HEADS and (len(toks)<2 or toks[1] not in HEADS[h]) and False: pass
    if b:
        i=main.find(b)
        if i<0:
            if not re.search(r'\sمن\s\S+(?:\s\S+){0,3}$',main): p.append('no-brand')
        else:
            before=main[:i].split()
            after=main[i+len(b):].split()
            ok_end=(before and before[-1]=='من' and not after)
            ok_front=(len(before)<=3 and not ok_end and len(toks)-len(before)>=1 and (len(before)==1 or ' '.join(before) in {norm(z) for z in FRONT2}))
            if not (ok_end or ok_front): p.append('brand-mid')
            if ok_front and len(toks)-len(before)-len(b.split())>2: p.append('brand-front-long')
    # head word of a compound type left alone
    if toks[0] in ('أحمر','كريم','ماء','معجون','فرشاة','مزيل','غسول','خيط') and len(toks)>1:
        pass
    return p
def load(batches=None):
    for f in sorted(glob.glob('product_audit/batches_v2/*.out.json')):
        if batches and not any(f.split('/')[-1].startswith(b) for b in batches): continue
        for x in json.load(open(f)): yield f,x
if __name__=='__main__':
    a=[s for s in sys.argv[1:] if not s.startswith('-')]; v='-v' in sys.argv
    cnt=collections.Counter(); bad=[]; tot=0
    for f,x in load(a or None):
        tot+=1; pr=problems(x)
        for q in pr: cnt[q]+=1
        if pr: bad.append((x['n'],pr,x['name']))
    print(tot,'titles |',len(bad),'flagged |',dict(cnt))
    if v:
        for n,pr,t in bad[:40]: print(n,','.join(pr),t)
