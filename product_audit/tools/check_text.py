"""Checks description text: latin words in intro/d, numeric hour/day claims, broken sentences. Prints counts + first examples."""
import html,json,glob,re,collections
LAT=re.compile(r"(?<![\w؀-ۿ])[A-Za-z][A-Za-z'’&.\-]*(?:\s+[A-Za-z][A-Za-z'’&.\-]*)*(?![\w؀-ۿ])")
NUM=re.compile(r'\d+\s*(?:ساعة|ساعات|يوماً|يوما|أيام|أسبوع|أسابيع)|24\s*ساعة|طوال اليوم')
PP='على|في|من|إلى|عن|مع|ب|ل|بين|حتى'
BRK=[re.compile(r'\b(?:'+PP+r')\s+(?:دون|على|في|من|إلى|عن|مع|هذا|هذه)\b'),re.compile(r'(?:\s(?:'+PP+r'|و|أو|التي|الذي|لـ|ذات|ذو))\s*[.؟!]'),re.compile(r'\b(\S{3,})\s+\1\b'),re.compile(r'\b(?:فيتامين|زبدة|زيت|خلاصة|مستخلص)\s+(?:هذا|هذه|ذلك)')]
def sents(t): return [z for z in re.split(r'(?<=[.!؟])\s+',re.sub('<[^>]+>','. ',t)) if z.strip()]
if __name__=='__main__':
    c=collections.Counter(); ex=collections.defaultdict(list)
    for f in sorted(glob.glob('product_audit/batches_v2/*.out.json')):
        for x in json.load(open(f)):
            txt=re.sub(r'<p>معلومات المنتج:</p><ul>.*?</ul>','',x['d']); plain=html.unescape(re.sub('<[^>]+>',' ',txt))
            for m in LAT.finditer(plain):
                r=m.group(0)
                if re.search(r'\d',r) or (r.upper()==r and len(r.replace(' ',''))<=4): continue
                c['latin']+=1; ex['latin'].append((x['n'],r)); break
            if NUM.search(plain.replace(x['name'],'')): c['num']+=1; ex['num'].append(x['n'])
            for z in sents(txt.replace(x['name'],' ')):
                if any(b.search(z) for b in BRK): c['broken']+=1; ex['broken'].append((x['n'],z[:110])); break
    print(dict(c))
    for k in ex: print(k,ex[k][:6])
