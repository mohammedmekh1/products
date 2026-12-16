"""Checker: Latin (>=2 letters; allowed SPF/UV/UVA/UVB/PA/pH, codes with digits, info brand row), source/store mentions, prep+punctuation (broken sentences), numeric-hour claims (non-instruction), FAQ answers repeating usage."""
import html,json,glob,re,collections
LAT=re.compile(r"(?<![\w\u0621-\u064A])[A-Za-zÀ-ÿ][A-Za-zÀ-ÿ'’&.\-]+")
OK={'SPF','UV','UVA','UVB','PA','PH'}
SRC=re.compile(r'أمازون|المتاجر|متاجر|الموزع|بحسب ما|حسب ما|وفق ما|المصدر|الموقع الرسمي')
PRE='على|في|من|إلى|عن|مع|ب|ل|بين|حتى|و|أو|التي|الذي|لـ|ذات|ذو|عند|خلال'
BRK=re.compile(r'(?:^|\s)(?:'+PRE+r')\s*[.،,؟!]')
NUM=re.compile(r'\d+\s*(?:ساعة|ساعات|يوماً|يوما|أيام)')
INSTR=re.compile(r'اختبار|حساسية|قبل|بعد|انتظر|اترك|يُترك|يترك|كل |مرة|بين|تجربة')
if __name__=='__main__':
    c=collections.Counter(); ex=collections.defaultdict(list); desc=collections.defaultdict(set)
    for f in sorted(glob.glob('product_audit/batches_v2/*.out.json')):
        for x in json.load(open(f)):
            t=re.sub(r'<p>معلومات المنتج:</p><ul>.*?</ul>','',x['d'])
            plain=html.unescape(re.sub(r'</(p|li)>','. ',t)); plain=re.sub('<[^>]+>',' ',plain)
            for w in LAT.findall(plain):
                if w.upper() in OK or re.search(r'\d',w): continue
                desc['latin'].add(x['n']); ex['latin'].append((x['n'],w)); break
            if SRC.search(plain): desc['src'].add(x['n']); ex['src'].append((x['n'],SRC.search(plain).group(0)))
            pl=plain.replace(x['name'],' ')
            if BRK.search(re.sub(r'\s+',' ',pl)): desc['broken'].add(x['n']); ex['broken'].append((x['n'],BRK.search(pl).group(0)))
            for z in re.split(r'(?<=[.!؟])\s+',pl):
                if NUM.search(z) and not INSTR.search(z): desc['num'].add(x['n']); ex['num'].append((x['n'],z[:70])); break
            us=re.sub(r'\s+','',x.get('usage',''))
            for q,a in x['faq']:
                k=re.sub(r'\s+','',a)
                if k in us or (len(k)>25 and us.startswith(k[:25])): desc['faq-usage'].add(x['n']); break
    print({k:len(v) for k,v in desc.items()})
    for k in ex: print(k,ex[k][:5])
